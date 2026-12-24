"""Merge all the rows for one house into one record.

Nothing is dropped silently. Every value names its row and rule, and keeps
every row's version beside it. What the rules can't settle becomes a question
for a person.
"""

from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum

from app.rules.address import HouseKey
from app.rules.config import FACT_SOURCE_ORDER, PRICE_SOURCE_ORDER
from app.rules.dates import in_words
from app.rules.limits import Level, money
from app.rules.rows import Cell, CleanRow, Field, Origin, Value

FIELD_NAMES = {
    Field.PROPERTY_TYPE: "Property type",
    Field.YEAR_BUILT: "Year built",
    Field.LOT_SQFT: "Lot size",
}
MONEY_FIELDS = {Field.LIST_PRICE, Field.ARV, Field.REPAIRS, Field.RENT}
# If these differ, the rows may be two buildings at one address.
IDENTITY_FIELDS = (Field.YEAR_BUILT, Field.LOT_SQFT, Field.PROPERTY_TYPE)
# If good values for these differ, a person decides.
REVIEWED_FIELDS = {Field.LIST_PRICE, Field.SQFT, Field.BEDS, Field.BATHS}
# Without one of these we don't know what the house is worth.
NEEDED_FIELDS = {Field.LIST_PRICE, Field.SQFT}
# Taken together from one row, so they describe the same moment.
LISTING_FIELDS = (Field.LISTED_DATE, Field.STATUS, Field.DAYS_LISTED)


# Small enough to export without. Any other blank doesn't change the status.
GAP_FIELDS = (Field.ZIP, Field.BEDS, Field.BATHS)


class Status(StrEnum):
    COMPLETE = "complete"
    GAPS = "has gaps"
    REVIEW = "waiting for review"


class Rule(StrEnum):
    ONLY_ROW = "only row"
    ROWS_AGREE = "all rows agree"
    GAP_FILLED = "filled from another row"
    MOST_COMMON = "most common value"
    SOURCE_ORDER = "source order"
    FILE_ORDER = "earliest row in the file"
    LATEST_DATE = "latest listed date"
    ZIPS_DIFFER = "ZIPs differ, left blank"
    NO_VALUE = "no usable value"
    WAITING = "waiting for a person"
    FILLED_LATER = "filled by a later file"
    CLOSED_LATER = "review closed by a later file"


class Question(StrEnum):
    WHICH_VALUE = "Which value is right?"
    SAME_HOUSE = "Is this the same house?"


@dataclass(frozen=True)
class Choice:
    value: Value
    row: str
    rule: Rule
    reason: str


@dataclass(frozen=True)
class MergedValue:
    field: Field
    value: Value | None
    row: str | None
    rule: Rule
    reason: str
    cells: tuple[Cell, ...]


@dataclass(frozen=True)
class Review:
    question: Question
    field: Field | None
    reason: str
    cells: tuple[Cell, ...]
    suggestion: Choice | None = None


@dataclass(frozen=True)
class House:
    key: HouseKey
    rows: tuple[str, ...]
    values: dict[Field, MergedValue]
    reviews: tuple[Review, ...]

    @property
    def status(self) -> Status:
        if self.reviews:
            return Status.REVIEW
        if any(self.values[field].value is None for field in GAP_FIELDS):
            return Status.GAPS
        return Status.COMPLETE

    @property
    def missing_fields(self) -> list[str]:
        """Every blank, for the export. Not those a person is deciding."""
        return [
            field.value
            for field, value in self.values.items()
            if value.value is None and value.rule != Rule.WAITING
        ]

    @property
    def history(self) -> list[MergedValue]:
        """Every value the rules had to decide, fill in or leave out."""
        plain = {Rule.ONLY_ROW, Rule.ROWS_AGREE}
        return [value for value in self.values.values() if value.rule not in plain]


def group_by_house(rows: Iterable[CleanRow]) -> dict[HouseKey, list[CleanRow]]:
    houses: dict[HouseKey, list[CleanRow]] = defaultdict(list)
    for row in rows:
        houses[row.key].append(row)
    return dict(houses)


def merge_house(rows: Sequence[CleanRow], is_one_house: bool = False) -> House:
    """Merge rows that share a key. The order they are given in is ignored.

    `is_one_house` means a person has said so, even if the buildings differ.
    """
    ordered = sorted(rows, key=lambda row: row.origin.number)
    cells = {field: tuple(row.cells[field] for row in ordered) for field in Field}
    names = tuple(row.origin.name for row in ordered)
    key = ordered[0].key

    clash = None if is_one_house else same_house_review(cells)
    if clash:
        waiting = {
            field: waiting_value(field, cells[field], clash.reason) for field in Field
        }
        return House(key, names, waiting, (clash,))

    values: dict[Field, MergedValue] = {}
    reviews: list[Review] = []
    listing = choose_listing_row(cells[Field.LISTED_DATE])
    for field in Field:
        if field in LISTING_FIELDS:
            values[field] = listing_value(field, cells[field], listing)
            continue
        review = value_review(field, cells[field])
        if review:
            reviews.append(review)
            values[field] = waiting_value(field, cells[field], review.reason)
        else:
            values[field] = settled_value(field, cells[field])
    return House(key, names, values, tuple(reviews))


# Questions for a person


def same_house_review(cells: dict[Field, tuple[Cell, ...]]) -> Review | None:
    clashing = [
        field for field in IDENTITY_FIELDS if len(distinct(fine(cells[field]))) > 1
    ]
    if not clashing:
        return None
    reasons = [
        f"{FIELD_NAMES[field]} differs: {listed(field, fine(cells[field]))}"
        for field in clashing
    ]
    return Review(
        Question.SAME_HOUSE,
        field=None,
        reason=". ".join(reasons),
        cells=tuple(cell for field in clashing for cell in cells[field]),
    )


def clashing_rows(row: CleanRow, rows: Iterable[CleanRow]) -> list[CleanRow]:
    """The rows that can't be the same building as this one."""
    return [
        other
        for other in rows
        if any(
            len(distinct([row.cells[field], other.cells[field]])) > 1
            for field in IDENTITY_FIELDS
        )
    ]


def value_review(field: Field, cells: tuple[Cell, ...]) -> Review | None:
    if field not in REVIEWED_FIELDS:
        return None
    usable = fine(cells)
    suspicious = [cell for cell in cells if cell.level == Level.SUSPICIOUS]
    if suspicious:
        reason = f"Looks wrong: {problems(suspicious)}"
    elif len(distinct(usable)) > 1:
        reason = f"Rows disagree: {listed(field, usable)}"
    elif not usable and field in NEEDED_FIELDS:
        reason = f"No usable value: {problems(cells)}"
    else:
        return None
    suggestion = choose(field, usable) if usable else None
    return Review(Question.WHICH_VALUE, field, reason, cells, suggestion)


def waiting_value(field: Field, cells: tuple[Cell, ...], reason: str) -> MergedValue:
    return MergedValue(field, None, None, Rule.WAITING, reason, cells)


# Values the rules can settle


def settled_value(field: Field, cells: tuple[Cell, ...]) -> MergedValue:
    usable = fine(cells)
    if not usable:
        reason = f"Not usable: {problems(cells)}"
        return MergedValue(field, None, None, Rule.NO_VALUE, reason, cells)
    if field == Field.ZIP and len(distinct(usable)) > 1:
        reason = (
            f"ZIPs differ: {listed(field, usable)}. A wrong ZIP is worse than a "
            "blank one"
        )
        return MergedValue(field, None, None, Rule.ZIPS_DIFFER, reason, cells)
    choice = choose(field, usable)
    if len(distinct(usable)) == 1:
        choice = agreed(choice, cells)
    return MergedValue(
        field, choice.value, choice.row, choice.rule, choice.reason, cells
    )


def agreed(choice: Choice, cells: tuple[Cell, ...]) -> Choice:
    """Explain a value that no usable row disagrees with."""
    unusable = [cell for cell in cells if cell.level != Level.FINE]
    if unusable:
        rule = Rule.GAP_FILLED
        reason = f"Taken from {choice.row}. Not usable: {problems(unusable)}"
    elif len(cells) == 1:
        rule, reason = Rule.ONLY_ROW, f"{choice.row} is the only row"
    else:
        rule, reason = Rule.ROWS_AGREE, f"All {len(cells)} rows agree"
    return Choice(choice.value, choice.row, rule, reason)


def choose(field: Field, usable: Sequence[Cell]) -> Choice:
    """Pick the most common value, then the best source, then the first row."""
    counts = Counter(cell.value for cell in usable)
    most = max(counts.values())
    tied = [cell for cell in usable if counts[cell.value] == most]
    best = min(tied, key=lambda cell: preference(field, cell.origin))
    assert best.value is not None  # Only fine cells are passed in.
    if len(distinct(tied)) == 1:
        rule = Rule.MOST_COMMON
        reason = f"{show(field, best.value)} is in {most} of {len(usable)} rows"
    else:
        rivals = [cell.origin for cell in tied if cell.value != best.value]
        rule, why = tie_break(field, best.origin, rivals)
        values = join_words(show(field, value) for value in distinct(tied))
        reason = f"{values} are equally common. {why}"
    return Choice(best.value, best.origin.name, rule, reason)


def choose_listing_row(dates: tuple[Cell, ...]) -> tuple[Origin, Rule, str]:
    if len(dates) == 1:
        name = dates[0].origin.name
        return dates[0].origin, Rule.ONLY_ROW, f"{name} is the only row"
    known = {cell.origin: cell.value for cell in fine(dates)}
    days = [value for value in known.values() if isinstance(value, date)]
    if days:
        latest = max(days)
        tied = [origin for origin, value in known.items() if value == latest]
        why = f"{in_words(latest)} is the latest listed date"
    else:
        tied = [cell.origin for cell in dates]
        why = "No row has a usable listed date"
    best = min(tied, key=lambda origin: preference(Field.LISTED_DATE, origin))
    if len(tied) == 1:
        return best, Rule.LATEST_DATE, why
    rivals = [origin for origin in tied if origin != best]
    rule, tie = tie_break(Field.LISTED_DATE, best, rivals)
    return best, rule, f"{why}. {tie}" if not days else f"{why}, in several rows. {tie}"


def listing_value(
    field: Field, cells: tuple[Cell, ...], listing: tuple[Origin, Rule, str]
) -> MergedValue:
    origin, rule, reason = listing
    [cell] = [cell for cell in cells if cell.origin == origin]
    if cell.value is None:
        reason = f"{reason}. Not usable: {problems([cell])}"
        rule = Rule.NO_VALUE if rule == Rule.ONLY_ROW else rule
    return MergedValue(field, cell.value, origin.name, rule, reason, cells)


# Ranking


def source_rank(field: Field, origin: Origin) -> int:
    is_price = field in MONEY_FIELDS or field in LISTING_FIELDS
    order = PRICE_SOURCE_ORDER if is_price else FACT_SOURCE_ORDER
    return order.index(origin.source) if origin.source in order else len(order)


def preference(field: Field, origin: Origin) -> tuple[int, int]:
    return source_rank(field, origin), origin.number


def tie_break(field: Field, best: Origin, rivals: list[Origin]) -> tuple[Rule, str]:
    rank = source_rank(field, best)
    if any(source_rank(field, rival) == rank for rival in rivals):
        return Rule.FILE_ORDER, f"{best.name} comes first in the file"
    others = join_words(dict.fromkeys(source_name(rival) for rival in rivals))
    return (
        Rule.SOURCE_ORDER,
        f"{source_name(best)} comes before {others} for this field",
    )


# Small helpers


def fine(cells: Iterable[Cell]) -> list[Cell]:
    return [cell for cell in cells if cell.level == Level.FINE]


def is_bad(cell: Cell) -> bool:
    return cell.level in (Level.MISSING, Level.IMPOSSIBLE)


def distinct(cells: Iterable[Cell]) -> list[Value]:
    return list(dict.fromkeys(cell.value for cell in cells if cell.value is not None))


def show(field: Field, value: Value) -> str:
    if isinstance(value, Decimal):
        if field in MONEY_FIELDS:
            return money(value)
        return str(value) if field == Field.YEAR_BUILT else f"{value:,}"
    return value if isinstance(value, str) else in_words(value)


def listed(field: Field, cells: Iterable[Cell]) -> str:
    return ", ".join(
        f"{show(field, cell.value)} ({cell.origin.name})"
        for cell in cells
        if cell.value is not None
    )


def problems(cells: Iterable[Cell]) -> str:
    return ", ".join(f"{cell.origin.name} ({cell.reason})" for cell in cells)


def source_name(origin: Origin) -> str:
    return origin.source or "an unnamed source"


def join_words(words: Iterable[str]) -> str:
    *first, last = words
    return f"{', '.join(first)} and {last}" if first else last
