"""Run every rule over a whole file and count the results."""

from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date

from app.rules.dates import learn_orders
from app.rules.fixes import Fix, FixRule, house_fixes, row_fixes
from app.rules.limits import Level
from app.rules.merge import (
    House,
    MergedValue,
    Question,
    Rule,
    Status,
    distinct,
    fine,
    group_by_house,
    merge_house,
)
from app.rules.rows import Cell, CleanRow, Field, RejectedRow, read_row

# The five fields that decide whether a row was clean on arrival.
QUALITY_FIELDS = (Field.LIST_PRICE, Field.SQFT, Field.BEDS, Field.BATHS, Field.ZIP)
NO_SOURCE = "No source given"
# Row 1 of the spreadsheet is the header.
FIRST_ROW_NUMBER = 2


@dataclass(frozen=True)
class SourceCount:
    clean: int
    rows: int

    @property
    def percent(self) -> int:
        return round(100 * self.clean / self.rows) if self.rows else 0


@dataclass(frozen=True)
class Report:
    # Blank rows are counted here and nowhere else.
    blank_rows: int
    rows: int
    rejected: int
    merged: int
    # Rows that may be another house. Nobody has said they are merged yet.
    waiting: int
    houses: int
    complete: int
    gaps: int
    review: int
    # Rejected rows are in neither count, because they have no house to fix.
    problems_before: dict[Field, int]
    problems_after: dict[Field, int]
    conflicts: dict[Field, int]
    same_house_questions: int
    clean_on_arrival: SourceCount
    clean_by_source: dict[str, SourceCount]
    fixes: dict[FixRule, dict[str, int]]
    future_dates: int
    unrecognised_cities: int


@dataclass(frozen=True)
class CleanFile:
    rows: tuple[CleanRow, ...]
    houses: tuple[House, ...]
    rejected: tuple[RejectedRow, ...]
    report: Report


def clean_file(originals: Sequence[Mapping[str, str]], import_date: date) -> CleanFile:
    evidence = learn_orders(row.get("listed_date", "") for row in originals)
    accepted: list[CleanRow] = []
    rejected: list[RejectedRow] = []
    fixes: list[Fix] = []
    blank_rows = 0
    for number, original in enumerate(originals, start=FIRST_ROW_NUMBER):
        if not any(text.strip() for text in original.values()):
            blank_rows += 1
            continue
        row = read_row(number, original, evidence, import_date)
        if isinstance(row, RejectedRow):
            rejected.append(row)
            continue
        accepted.append(row)
        fixes.extend(row_fixes(original, row))
    houses = [merge_house(rows) for rows in group_by_house(accepted).values()]
    for house in houses:
        fixes.extend(house_fixes(house))
    report = make_report(blank_rows, accepted, rejected, houses, fixes)
    return CleanFile(tuple(accepted), tuple(houses), tuple(rejected), report)


def make_report(
    blank_rows: int,
    accepted: list[CleanRow],
    rejected: list[RejectedRow],
    houses: list[House],
    fixes: list[Fix],
) -> Report:
    statuses = Counter(house.status for house in houses)
    by_source = count_clean(accepted, rejected)
    undecided = [house for house in houses if may_be_two_houses(house)]
    # One row stands for the house itself, so only the others are waiting.
    waiting = sum(len(house.rows) - 1 for house in undecided)
    return Report(
        blank_rows=blank_rows,
        rows=len(accepted) + len(rejected),
        rejected=len(rejected),
        merged=len(accepted) - len(houses) - waiting,
        waiting=waiting,
        houses=len(houses),
        complete=statuses[Status.COMPLETE],
        gaps=statuses[Status.GAPS],
        review=statuses[Status.REVIEW],
        problems_before={
            field: sum(is_bad(row.cells[field]) for row in accepted)
            for field in QUALITY_FIELDS
        },
        problems_after={
            field: sum(is_still_bad(house.values[field]) for house in houses)
            for field in QUALITY_FIELDS
        },
        conflicts=count_conflicts(houses),
        same_house_questions=len(undecided),
        clean_on_arrival=SourceCount(
            clean=sum(count.clean for count in by_source.values()),
            rows=sum(count.rows for count in by_source.values()),
        ),
        clean_by_source=by_source,
        fixes=count_fixes(fixes),
        future_dates=sum(row.cells[Field.LISTED_DATE].is_future for row in accepted),
        unrecognised_cities=sum(not row.city.recognised for row in accepted),
    )


def may_be_two_houses(house: House) -> bool:
    return any(review.question == Question.SAME_HOUSE for review in house.reviews)


def is_bad(cell: Cell) -> bool:
    return cell.level in (Level.MISSING, Level.IMPOSSIBLE)


def is_still_bad(value: MergedValue) -> bool:
    return value.rule == Rule.ZIPS_DIFFER or all(is_bad(cell) for cell in value.cells)


def count_conflicts(houses: Iterable[House]) -> dict[Field, int]:
    return dict(
        Counter(
            review.field
            for house in houses
            for review in house.reviews
            if review.field and len(distinct(fine(review.cells))) > 1
        )
    )


def count_clean(
    accepted: Iterable[CleanRow], rejected: Iterable[RejectedRow]
) -> dict[str, SourceCount]:
    """Count a rejected row as not clean, so its source can't look better."""
    rows: Counter[str] = Counter()
    clean: Counter[str] = Counter()
    for row in accepted:
        source = row.origin.source or NO_SOURCE
        rows[source] += 1
        clean[source] += not any(is_bad(row.cells[field]) for field in QUALITY_FIELDS)
    for refused in rejected:
        rows[refused.source or NO_SOURCE] += 1
    return {source: SourceCount(clean[source], rows[source]) for source in rows}


def count_fixes(fixes: Iterable[Fix]) -> dict[FixRule, dict[str, int]]:
    counts: dict[FixRule, dict[str, int]] = defaultdict(dict)
    for rule, column in fixes:
        counts[rule][column] = counts[rule].get(column, 0) + 1
    return dict(counts)
