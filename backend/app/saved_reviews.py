"""Load, add, extend and close review questions."""

from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal

from pydantic import BaseModel
from sqlalchemy import Connection, bindparam, func, insert, select, update

from app.rules.fixes import as_text
from app.rules.later import NO_ROW, ClosedReview, OpenReview
from app.rules.limits import Level
from app.rules.merge import Question
from app.rules.rows import Cell, Field, Origin, Value
from app.tables import Review

TEXT_FIELDS = {Field.ZIP, Field.PROPERTY_TYPE}

# From the number a rule uses for a row to its id in raw_rows.
type RowIds = Mapping[int, int]


class ReviewOption(BaseModel):
    """One row's value, as it is saved with the question."""

    # None for a value that comes from a saved house.
    raw_row_id: int | None
    name: str
    source: str | None
    field: Field
    original: str
    value: str | None
    level: Level
    reason: str | None


@dataclass(frozen=True)
class SavedReviews:
    by_house: dict[int, dict[Field | None, OpenReview]]
    row_ids: dict[int, int]


def load_open_reviews(connection: Connection, house_ids: Sequence[int]) -> SavedReviews:
    rows = connection.execute(
        select(
            Review.id,
            Review.property_id,
            Review.question,
            Review.reason,
            Review.field,
            Review.options,
        ).where(Review.property_id.in_(house_ids), Review.decision.is_(None))
    ).all()
    options = {
        row.id: [ReviewOption.model_validate(option) for option in row.options]
        for row in rows
    }
    ids = sorted(
        {o.raw_row_id for every in options.values() for o in every if o.raw_row_id}
    )
    # Below zero, so saved rows come before every row of the new file.
    numbers = {id: index - len(ids) for index, id in enumerate(ids)}
    by_house: dict[int, dict[Field | None, OpenReview]] = defaultdict(dict)
    for row in rows:
        field = Field(row.field) if row.field else None
        by_house[row.property_id][field] = OpenReview(
            id=row.id,
            question=Question(row.question),
            field=field,
            reason=row.reason,
            cells=to_cells(options[row.id], numbers),
        )
    return SavedReviews(by_house, {number: id for id, number in numbers.items()})


def to_cells(
    options: Sequence[ReviewOption], numbers: Mapping[int, int]
) -> dict[Field, tuple[Cell, ...]]:
    cells: dict[Field, list[Cell]] = defaultdict(list)
    for option in options:
        number = numbers[option.raw_row_id] if option.raw_row_id else NO_ROW
        cells[option.field].append(
            Cell(
                origin=Origin(number, option.name, option.source),
                original=option.original,
                value=to_value(option.field, option.value),
                level=option.level,
                reason=option.reason,
            )
        )
    return {field: tuple(every) for field, every in cells.items()}


def to_value(field: Field, text: str | None) -> Value | None:
    if text is None or field in TEXT_FIELDS:
        return text
    return Decimal(text)


def to_options(review: OpenReview, row_ids: RowIds) -> list[dict[str, object]]:
    return [
        make_option(field, cell, row_ids)
        for field, cells in review.cells.items()
        for cell in cells
    ]


def make_option(field: Field, cell: Cell, row_ids: RowIds) -> dict[str, object]:
    return ReviewOption(
        raw_row_id=row_ids.get(cell.origin.number),
        name=cell.origin.name,
        source=cell.origin.source,
        field=field,
        original=cell.original,
        value=None if cell.value is None else as_text(cell.value),
        level=cell.level,
        reason=cell.reason,
    ).model_dump(mode="json")


def add_reviews(
    connection: Connection,
    reviews: Sequence[tuple[int, OpenReview]],
    row_ids: RowIds,
) -> None:
    """Each review comes with the id of its house."""
    values = [
        {
            "property_id": house_id,
            "question": review.question,
            "field": review.field,
            **review_values(review, row_ids),
        }
        for house_id, review in reviews
    ]
    if values:
        connection.execute(insert(Review), values)


def review_values(review: OpenReview, row_ids: RowIds) -> dict[str, object]:
    best = review.suggestion
    return {
        "reason": review.reason,
        "options": to_options(review, row_ids),
        "suggested_value": as_text(best.value) if best else None,
        "suggestion_reason": best.reason if best else None,
    }


def extend_reviews(
    connection: Connection, reviews: Sequence[OpenReview], row_ids: RowIds
) -> None:
    """Save the new options, reason and suggestion of open reviews."""
    values = [
        {"review_id": review.id, **review_values(review, row_ids)} for review in reviews
    ]
    if values:
        connection.execute(
            update(Review).where(Review.id == bindparam("review_id")), values
        )


def close_reviews(
    connection: Connection, reviews: Sequence[ClosedReview], row_ids: RowIds
) -> None:
    values = [
        {
            "review_id": review.id,
            "options": [
                make_option(review.answer.field, cell, row_ids)
                for cell in review.answer.cells
            ],
            "decision": review.answer.rule,
            "decided_value": (
                None if review.answer.value is None else as_text(review.answer.value)
            ),
            "note": review.answer.reason,
        }
        for review in reviews
    ]
    if values:
        connection.execute(
            update(Review)
            .where(Review.id == bindparam("review_id"))
            .values(decided_at=func.now()),
            values,
        )
