"""Decide what new rows mean for a house that is already saved.

A saved value is never replaced, except by a newer listing. A new value can
fill a blank or answer an open question. Anything unclear goes to a person.
"""

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass

from app.rules.address import HouseKey
from app.rules.fixes import as_text
from app.rules.history import HistoryLine, history_line
from app.rules.limits import Level
from app.rules.merge import (
    GAP_FIELDS,
    IDENTITY_FIELDS,
    LISTING_FIELDS,
    REVIEWED_FIELDS,
    Choice,
    House,
    MergedValue,
    Question,
    Review,
    Rule,
    Status,
    choose,
    choose_listing_row,
    distinct,
    fine,
    is_bad,
    join_words,
    listed,
    same_house_review,
    value_review,
)
from app.rules.rows import Cell, CleanRow, Field, Origin, Value

REJECTED = "rejected"
# Saved values stand beside the rows in a question, but have no row number.
NO_ROW = 0


@dataclass(frozen=True)
class OpenReview:
    # None until it is saved.
    id: int | None
    question: Question
    field: Field | None
    reason: str
    cells: dict[Field, tuple[Cell, ...]]
    suggestion: Choice | None = None


@dataclass(frozen=True)
class ClosedReview:
    id: int
    answer: MergedValue


@dataclass(frozen=True)
class SavedHouse:
    id: int
    key: HouseKey
    building_number: int
    status: str
    values: dict[Field, Value | None]
    # By field. The same-house question has none.
    reviews: dict[Field | None, OpenReview]
    # An earlier file had different ZIPs, so no single ZIP can be trusted.
    zips_differ: bool

    @property
    def is_undecided(self) -> bool:
        """Its first rows may be two houses, so it has no values yet."""
        return None in self.reviews and not any(
            value is not None for value in self.values.values()
        )


@dataclass(frozen=True)
class Placement:
    """The new rows for one house, and those that may belong elsewhere."""

    house: SavedHouse
    used: tuple[CleanRow, ...]
    waiting: tuple[CleanRow, ...]


@dataclass(frozen=True)
class HouseUpdate:
    placement: Placement
    status: str
    values: dict[Field, Value | None]
    reviews: dict[Field | None, OpenReview]
    closed: tuple[ClosedReview, ...]
    filled: tuple[MergedValue, ...]
    history: tuple[HistoryLine, ...]
    differs: int

    @property
    def house(self) -> SavedHouse:
        return self.placement.house

    @property
    def changed_reviews(self) -> list[OpenReview]:
        return [
            review
            for field, review in self.reviews.items()
            if review is not self.house.reviews.get(field)
        ]

    def is_still_bad(self, field: Field) -> bool:
        if self.house.is_undecided or self.values[field] is not None:
            return False
        review = self.reviews.get(field)
        return all(is_bad(cell) for cell in (review.cells[field] if review else ()))


def update_address(
    rows: Sequence[CleanRow], buildings: Sequence[SavedHouse]
) -> list[HouseUpdate]:
    """Handle every new row for one address that is already saved."""
    return [
        update_house(placement, buildings) for placement in place_rows(rows, buildings)
    ]


# Which building a row belongs to


def place_rows(
    rows: Sequence[CleanRow], buildings: Sequence[SavedHouse]
) -> list[Placement]:
    used: dict[int, list[CleanRow]] = defaultdict(list)
    waiting: dict[int, list[CleanRow]] = defaultdict(list)
    for row in rows:
        house, is_certain = find_building(row, buildings)
        (used if is_certain else waiting)[house.id].append(row)
    return [
        make_placement(house, used[house.id], waiting[house.id])
        for house in buildings
        if used[house.id] or waiting[house.id]
    ]


def find_building(
    row: CleanRow, buildings: Sequence[SavedHouse]
) -> tuple[SavedHouse, bool]:
    """The building, and whether that is certain."""
    possible = [house for house in buildings if not clashes(row, house)]
    if len(possible) != 1:
        # Someone has to be asked, and a rejected house is the last place to ask.
        choices = possible or buildings
        return min(choices, key=lambda house: house.status == REJECTED), False
    [house] = possible
    if len(buildings) > 1:
        return house, agrees(row, house)
    return house, None not in house.reviews or settles_question(row, house)


def settles_question(row: CleanRow, house: SavedHouse) -> bool:
    """True if the row has the saved value for something still in question."""
    asked = house.reviews[None]
    return any(
        row.cells[field].value == house.values[field]
        for field in known_by_both(row, house)
        if len(distinct(fine(asked.cells[field]))) > 1
    )


def make_placement(
    house: SavedHouse, used: list[CleanRow], waiting: list[CleanRow]
) -> Placement:
    # Rows that fit the house can still be two buildings between themselves.
    if used and same_house_review(identity_cells(used)):
        return Placement(house, (), (*used, *waiting))
    return Placement(house, tuple(used), tuple(waiting))


def clashes(row: CleanRow, house: SavedHouse) -> bool:
    return any(
        row.cells[field].value != house.values[field]
        for field in known_by_both(row, house)
    )


def agrees(row: CleanRow, house: SavedHouse) -> bool:
    return any(
        row.cells[field].value == house.values[field]
        for field in known_by_both(row, house)
    )


def known_by_both(row: CleanRow, house: SavedHouse) -> list[Field]:
    return [
        field
        for field in IDENTITY_FIELDS
        if row.cells[field].value is not None and house.values[field] is not None
    ]


def identity_cells(rows: Sequence[CleanRow]) -> dict[Field, tuple[Cell, ...]]:
    return {field: tuple(row.cells[field] for row in rows) for field in IDENTITY_FIELDS}


# What the rows change


def update_house(placement: Placement, buildings: Sequence[SavedHouse]) -> HouseUpdate:
    house = placement.house
    reviews = dict(house.reviews)
    if placement.waiting:
        reviews[None] = ask_same_house(placement, buildings)
    # Waiting rows change nothing until a person answers.
    rows = () if house.status == REJECTED else placement.used
    results = settle_all(house, rows)
    answers = {f: r for f, r in results.items() if isinstance(r, MergedValue)}
    reviews.update({f: r for f, r in results.items() if isinstance(r, OpenReview)})
    reviews = {f: review for f, review in reviews.items() if f not in answers}
    listing = newer_listing(house, rows)
    new_values = {field: value.value for field, value in (answers | listing).items()}
    values = house.values | new_values
    return HouseUpdate(
        placement=placement,
        status=find_status(house, values, reviews),
        values=values,
        reviews=reviews,
        closed=closed_reviews(house, answers),
        filled=tuple(answers.values()),
        history=(
            *(history_line(answer) for answer in answers.values()),
            *listing_history(house, listing),
        ),
        differs=sum(
            differs_from_saved(house, field, row.cells[field])
            for row in rows
            for field in Field
            if field not in LISTING_FIELDS
        ),
    )


def closed_reviews(
    house: SavedHouse, answers: dict[Field, MergedValue]
) -> tuple[ClosedReview, ...]:
    return tuple(
        ClosedReview(review.id, answers[field])
        for field, review in house.reviews.items()
        if field in answers and review.id is not None
    )


def settle_all(
    house: SavedHouse, rows: Sequence[CleanRow]
) -> dict[Field, MergedValue | OpenReview]:
    results = {
        field: settle(house, field, tuple(row.cells[field] for row in rows))
        for field in Field
        if field not in LISTING_FIELDS
    }
    return {field: result for field, result in results.items() if result}


def differs_from_saved(house: SavedHouse, field: Field, cell: Cell) -> bool:
    if is_bad(cell):
        return False
    if field == Field.ZIP and house.zips_differ:
        return True
    saved = house.values[field]
    return saved is not None and cell.value != saved


def settle(
    house: SavedHouse, field: Field, cells: tuple[Cell, ...]
) -> MergedValue | OpenReview | None:
    """A value for a blank, a question for a person, or None to leave it."""
    new = tuple(cell for cell in cells if cell.value is not None)
    is_disputed_zip = field == Field.ZIP and house.zips_differ
    if not new or house.values[field] is not None or is_disputed_zip:
        return None
    asked = house.reviews.get(field)
    every = (*asked.cells[field], *new) if asked else new
    review = find_question(field, every)
    if review:
        return OpenReview(
            id=asked.id if asked else None,
            question=review.question,
            field=field,
            reason=review.reason,
            cells={field: every},
            suggestion=review.suggestion,
        )
    best = choose(field, fine(new))
    if asked:
        rule = Rule.CLOSED_LATER
        why = f"It answers the open review: {asked.reason}"
    else:
        rule, why = Rule.FILLED_LATER, "The saved value was blank"
    reason = f"Taken from {best.row}. {why}"
    return MergedValue(field, best.value, best.row, rule, reason, every)


def find_question(field: Field, cells: tuple[Cell, ...]) -> Review | None:
    if field in REVIEWED_FIELDS:
        return value_review(field, cells)
    usable = fine(cells)
    if len(distinct(usable)) == 1:
        return None
    reason = f"Rows disagree: {listed(field, usable)}"
    return Review(
        Question.WHICH_VALUE, field, reason, cells, suggestion=choose(field, usable)
    )


def newer_listing(
    house: SavedHouse, rows: Sequence[CleanRow]
) -> dict[Field, MergedValue]:
    """All three listing fields from one row, or nothing if it isn't newer."""
    if not rows:
        return {}
    dates = tuple(row.cells[Field.LISTED_DATE] for row in rows)
    origin, _, _ = choose_listing_row(dates)
    [row] = [row for row in rows if row.origin == origin]
    new, saved = row.cells[Field.LISTED_DATE].value, house.values[Field.LISTED_DATE]
    has_listing = any(house.values[field] is not None for field in LISTING_FIELDS)
    if has_listing and not is_later(new, saved):
        return {}
    reason = f"{origin.name} has the latest listing"
    return {
        field: MergedValue(
            field,
            row.cells[field].value,
            origin.name,
            Rule.LATEST_DATE,
            reason,
            (row.cells[field],),
        )
        for field in LISTING_FIELDS
    }


def is_later(new: Value | None, saved: Value | None) -> bool:
    if new is None:
        return False
    # Dates in this form sort in time order as text.
    return saved is None or as_text(new) > as_text(saved)


def listing_history(
    house: SavedHouse, listing: dict[Field, MergedValue]
) -> list[HistoryLine]:
    return [
        HistoryLine(
            field=field,
            from_value=text_or_none(house.values[field]),
            to_value=text_or_none(value.value),
            rule=value.rule,
            reason=value.reason,
            row_number=value.cells[0].origin.number,
        )
        for field, value in listing.items()
        if value.value != house.values[field]
    ]


def text_or_none(value: Value | None) -> str | None:
    return None if value is None else as_text(value)


def find_status(
    house: SavedHouse,
    values: dict[Field, Value | None],
    reviews: dict[Field | None, OpenReview],
) -> str:
    if house.status == REJECTED:
        return REJECTED
    # A question about a new row doesn't put a settled house on hold.
    if house.is_undecided or any(field is not None for field in reviews):
        return Status.REVIEW
    if any(values[field] is None for field in GAP_FIELDS):
        return Status.GAPS
    return Status.COMPLETE


# Is this the same house?


def ask_same_house(placement: Placement, buildings: Sequence[SavedHouse]) -> OpenReview:
    asked = placement.house.reviews.get(None)
    before = asked.cells if asked else saved_cells(buildings)
    new = identity_cells(placement.waiting)
    cells = {field: (*before[field], *new[field]) for field in IDENTITY_FIELDS}
    names = join_words(row.origin.name for row in placement.waiting)
    clash = same_house_review(cells)
    if len(buildings) > 1:
        verb = "belongs" if len(placement.waiting) == 1 else "belong"
        reason = (
            f"{len(buildings)} buildings are saved at this address, and it isn't "
            f"clear which one {names} {verb} to"
        )
    elif clash:
        reason = clash.reason
    else:
        reason = f"Nothing shows that {names} is the saved house"
    return OpenReview(
        id=asked.id if asked else None,
        question=Question.SAME_HOUSE,
        field=None,
        reason=reason,
        cells=cells,
    )


def saved_cells(buildings: Sequence[SavedHouse]) -> dict[Field, tuple[Cell, ...]]:
    return {
        field: tuple(
            Cell(
                Origin(NO_ROW, building_name(house, buildings), None),
                original=as_text(value),
                value=value,
                level=Level.FINE,
            )
            for house in buildings
            if (value := house.values[field]) is not None
        )
        for field in IDENTITY_FIELDS
    }


def building_name(house: SavedHouse, buildings: Sequence[SavedHouse]) -> str:
    if len(buildings) == 1:
        return "Saved house"
    return f"Building {house.building_number}"


def new_reviews(house: House) -> list[OpenReview]:
    """The questions about a house that isn't saved yet, in the same shape."""
    return [
        OpenReview(
            id=None,
            question=review.question,
            field=review.field,
            reason=review.reason,
            # To compare buildings, show everything that could tell them apart.
            cells={
                field: house.values[field].cells
                for field in ([review.field] if review.field else IDENTITY_FIELDS)
            },
            suggestion=review.suggestion,
        )
        for review in house.reviews
    ]
