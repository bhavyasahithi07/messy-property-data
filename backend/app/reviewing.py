"""Save a person's answer and everything it changes, or nothing at all."""

from collections.abc import Sequence
from dataclasses import dataclass, replace
from decimal import Decimal
from http import HTTPStatus
from typing import Any, Literal

from sqlalchemy import Connection, Engine, Row, func, select, update

from app.errors import ApiError
from app.importing import wait_for_turn
from app.rules.address import HouseKey
from app.rules.answers import UnusableAnswer, judge_answer
from app.rules.clean_file import may_be_two_houses
from app.rules.fixes import as_text
from app.rules.history import HistoryLine, house_history, unused_values
from app.rules.later import (
    REJECTED,
    OpenReview,
    Placement,
    SavedHouse,
    ask_same_house,
    find_status,
    new_reviews,
    update_house,
)
from app.rules.limits import Level
from app.rules.merge import House, MergedValue, Question, Rule, join_words, merge_house
from app.rules.rows import Cell, CleanRow, Field, Value
from app.saved_history import save_lines
from app.saved_houses import add_houses, load_houses, save_updates, set_values
from app.saved_reviews import add_reviews, extend_reviews
from app.tables import Property, Review, RowResult
from app.waiting_rows import load_waiting_rows, move_rows, split_rows

type Decision = Literal["approve", "edit", "reject", "same", "different"]

# As they are saved and shown.
DECISIONS: dict[Decision, str] = {
    "approve": "approved",
    "edit": "edited",
    "reject": "rejected",
    "same": "same house",
    "different": "different houses",
}
SAME_HOUSE_ANSWERS = ("same", "different")


@dataclass(frozen=True)
class PersonAnswer:
    decision: Decision
    name: str
    value: str
    note: str
    # Which building, when an address already has more than one.
    building: int | None


@dataclass(frozen=True)
class Asked:
    """The question, its house and everything else at that address."""

    review_id: int
    reason: str
    house: SavedHouse
    buildings: list[SavedHouse]
    row_ids: dict[int, int]


def refuse(code: str, message: str) -> ApiError:
    return ApiError(HTTPStatus.UNPROCESSABLE_ENTITY, code, message)


def answer_review(engine: Engine, review_id: int, answer: PersonAnswer) -> None:
    if not answer.name:
        raise refuse(
            "name_missing", "Enter your name, so the history can show who decided."
        )
    with engine.begin() as connection:
        # The same lock as imports, because both change houses and reviews.
        wait_for_turn(connection)
        saved = load_question(connection, review_id)
        is_same_house = saved.question == Question.SAME_HOUSE
        if is_same_house != (answer.decision in SAME_HOUSE_ANSWERS):
            raise refuse(
                "wrong_answer",
                "That answer doesn't fit this question. Refresh the page and try "
                "again.",
            )
        asked = load_asked(connection, saved)
        if answer.decision == "same":
            join_house(connection, asked, answer)
        elif answer.decision == "different":
            split_house(connection, asked, answer)
        elif answer.decision == "reject":
            reject_house(connection, asked, answer)
        else:
            save_value(connection, asked, Field(saved.field), answer)


def load_question(connection: Connection, review_id: int) -> Row[Any]:
    saved = connection.execute(
        select(Review).where(Review.id == review_id)
    ).one_or_none()
    if saved is None:
        raise ApiError(
            HTTPStatus.NOT_FOUND,
            "review_not_found",
            "This question doesn't exist. It may have been cleared. Refresh the page "
            "to see what is open.",
        )
    if saved.decision is not None:
        who = saved.decided_by or "A later file"
        raise ApiError(
            HTTPStatus.CONFLICT,
            "already_answered",
            f"{who} already answered this question ({saved.decision}). Your answer "
            "was not saved.",
        )
    return saved


def load_asked(connection: Connection, saved: Row[Any]) -> Asked:
    house = connection.execute(
        select(Property).where(Property.id == saved.property_id)
    ).one()
    key = HouseKey(house.street, house.unit, house.city, house.state)
    found = load_houses(connection, {key})
    buildings = found.by_address[key]
    [own] = [item for item in buildings if item.id == house.id]
    return Asked(saved.id, saved.reason, own, buildings, found.row_ids)


def close(
    connection: Connection,
    review_ids: Sequence[int],
    answer: PersonAnswer,
    note: str,
    value: str | None = None,
) -> None:
    connection.execute(
        update(Review)
        .where(Review.id.in_(review_ids))
        .values(
            decision=DECISIONS[answer.decision],
            decided_value=value,
            decided_by=answer.name,
            decided_at=func.now(),
            note=note,
        )
    )


# Which value is right?


def save_value(
    connection: Connection, asked: Asked, field: Field, answer: PersonAnswer
) -> None:
    house = asked.house
    cells = house.reviews[field].cells[field]
    if answer.decision == "approve":
        value, row, reason = approve(cells, answer)
    else:
        value, reason = edit(field, house, answer)
        row = None
    values = {**house.values, field: value}
    open_reviews = {f: review for f, review in house.reviews.items() if f != field}
    set_values(
        connection, [(house.id, find_status(house, values, open_reviews), values)]
    )
    text = as_text(value)
    close(connection, [asked.review_id], answer, reason, text)
    chosen = MergedValue(field, value, None, Rule.WAITING, reason, cells)
    line = HistoryLine(field, unused_values(chosen), text, "", reason, row)
    save_lines(connection, [(house.id, line)], asked.row_ids, answer.name)


def approve(cells: Sequence[Cell], answer: PersonAnswer) -> tuple[Value, int, str]:
    usable = [cell for cell in cells if cell.value is not None]
    if not usable or not answer.value:
        raise refuse(
            "value_missing",
            "There is no value to approve. Choose one, type the right one or reject "
            "the house.",
        )
    chosen = [cell for cell in usable if as_text(cell.value or "") == answer.value]
    if not chosen:
        raise refuse(
            "value_not_offered",
            "That value isn't one of the choices. To use another value, type it as "
            "an edit.",
        )
    best = chosen[0]
    if best.level == Level.IMPOSSIBLE and not answer.note:
        raise reason_needed(best.reason)
    names = join_words(cell.origin.name for cell in chosen)
    assert best.value is not None  # Only cells with a value are in `usable`.
    return (
        best.value,
        best.origin.number,
        answer.note or f"Approved the value from {names}",
    )


def edit(field: Field, house: SavedHouse, answer: PersonAnswer) -> tuple[Value, str]:
    arv = house.values[Field.ARV]
    try:
        typed = judge_answer(
            field, answer.value, arv if isinstance(arv, Decimal) else None
        )
    except UnusableAnswer as error:
        raise refuse("value_not_usable", str(error)) from error
    if typed.concern and not answer.note:
        raise reason_needed(typed.concern)
    return typed.value, answer.note or "Typed by hand"


def reason_needed(concern: str | None) -> ApiError:
    return refuse("reason_needed", f"{concern}. Write a reason to use it anyway.")


def reject_house(connection: Connection, asked: Asked, answer: PersonAnswer) -> None:
    house = asked.house
    note = answer.note or f"Rejected while answering: {asked.reason}"
    # A question about another building stays, because that one isn't rejected.
    ids = [r.id for f, r in house.reviews.items() if f is not None and r.id is not None]
    set_values(connection, [(house.id, REJECTED, house.values)])
    close(connection, ids, answer, note)
    line = HistoryLine("house", house.status, REJECTED, "", note, None)
    save_lines(connection, [(house.id, line)], {}, answer.name)


# Is this the same house?


def join_house(connection: Connection, asked: Asked, answer: PersonAnswer) -> None:
    house = choose_building(asked, answer)
    rows = load_waiting_rows(connection, asked.house.id)
    close_same_house(connection, asked, answer, [house.id])
    move_rows(connection, rows, house.id, RowResult.USED)
    if house.is_undecided:
        merged = merge_house(rows, is_one_house=True)
        save_merged(connection, house.id, merged, rows)
        return
    settled = replace(
        house, reviews={f: r for f, r in house.reviews.items() if f is not None}
    )
    result = update_house(Placement(settled, tuple(rows), ()), [settled])
    row_ids = {**asked.row_ids, **own_ids(rows)}
    save_updates(connection, [result], row_ids)
    save_lines(connection, [(house.id, line) for line in result.history], row_ids)


def choose_building(asked: Asked, answer: PersonAnswer) -> SavedHouse:
    if len(asked.buildings) == 1:
        return asked.house
    chosen = [h for h in asked.buildings if h.building_number == answer.building]
    if not chosen:
        raise refuse("building_missing", "Choose which building it is.")
    return chosen[0]


def split_house(connection: Connection, asked: Asked, answer: PersonAnswer) -> None:
    house = asked.house
    rows = load_waiting_rows(connection, house.id)
    first, second, unclear = split_rows(rows) if house.is_undecided else ([], rows, [])
    other = merge_house(second)
    number = max(item.building_number for item in asked.buildings) + 1
    other_id = add_houses(connection, [other], number)[other.key]
    close_same_house(connection, asked, answer, [house.id, other_id])
    save_merged(connection, other_id, other, second, is_new=True)
    if first:
        save_merged(connection, house.id, merge_house(first), first)
    if unclear:
        ask_about_rest(connection, house, unclear)


def close_same_house(
    connection: Connection, asked: Asked, answer: PersonAnswer, house_ids: list[int]
) -> None:
    note = answer.note or asked.reason
    close(connection, [asked.review_id], answer, note)
    decision = DECISIONS[answer.decision]
    line = HistoryLine("house", None, decision, "", note, None)
    save_lines(connection, [(id, line) for id in house_ids], {}, answer.name)


def save_merged(
    connection: Connection,
    house_id: int,
    merged: House,
    rows: Sequence[CleanRow],
    is_new: bool = False,
) -> None:
    result = RowResult.WAITING if may_be_two_houses(merged) else RowResult.USED
    move_rows(connection, rows, house_id, result)
    if not is_new:
        values = {field: value.value for field, value in merged.values.items()}
        set_values(connection, [(house_id, merged.status, values)])
    row_ids = own_ids(rows)
    reviews = [(house_id, review) for review in new_reviews(merged)]
    add_reviews(connection, reviews, row_ids)
    save_lines(
        connection, [(house_id, line) for line in house_history(merged)], row_ids
    )


def ask_about_rest(
    connection: Connection, house: SavedHouse, rows: Sequence[CleanRow]
) -> None:
    found = load_houses(connection, {house.key})
    buildings = found.by_address[house.key]
    [first] = [item for item in buildings if item.id == house.id]
    question: OpenReview = ask_same_house(Placement(first, (), tuple(rows)), buildings)
    row_ids = {**found.row_ids, **own_ids(rows)}
    if question.id is None:
        add_reviews(connection, [(house.id, question)], row_ids)
    else:
        extend_reviews(connection, [question], row_ids)


def own_ids(rows: Sequence[CleanRow]) -> dict[int, int]:
    """Waiting rows are numbered by their own id."""
    return {row.origin.number: row.origin.number for row in rows}
