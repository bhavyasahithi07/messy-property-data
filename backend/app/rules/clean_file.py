"""Run every rule over a whole file and count the results."""

from collections import Counter, defaultdict
from collections.abc import Container, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date

from app.rules.address import HouseKey
from app.rules.dates import learn_orders
from app.rules.fixes import Fix, FixRule, house_fixes, row_fixes, value_fix
from app.rules.later import HouseUpdate, SavedHouse, update_address
from app.rules.merge import (
    House,
    MergedValue,
    Question,
    Rule,
    Status,
    distinct,
    fine,
    group_by_house,
    is_bad,
    merge_house,
)
from app.rules.rows import CleanRow, Field, RejectedRow, read_row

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
    # Rows we already have. Every number below leaves them out.
    known: int
    rejected: int
    merged: int
    # Rows that may be another house. Nobody has said they are merged yet.
    waiting: int
    # New houses. The next three also count saved houses this file has rows for.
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
    # New values that disagree with a saved one. The saved one stays.
    differs_from_saved: int


@dataclass(frozen=True)
class ReadFile:
    """Every row on its own, before rows are matched to houses."""

    rows: tuple[CleanRow, ...]
    rejected: tuple[RejectedRow, ...]
    # By row number.
    fixes: dict[int, list[Fix]]
    blank: int
    known: int = 0


@dataclass(frozen=True)
class CleanFile:
    rows: tuple[CleanRow, ...]
    houses: tuple[House, ...]
    updates: tuple[HouseUpdate, ...]
    rejected: tuple[RejectedRow, ...]
    report: Report


def clean_file(originals: Sequence[Mapping[str, str]], import_date: date) -> CleanFile:
    """Clean a file on its own, as if nothing was saved before it."""
    return match_houses(read_file(originals, import_date), {})


def read_file(
    originals: Sequence[Mapping[str, str]],
    import_date: date,
    problems: Mapping[int, str] | None = None,
) -> ReadFile:
    """Read every row. A row with a problem is rejected without reading it."""
    evidence = learn_orders(row.get("listed_date", "") for row in originals)
    accepted: list[CleanRow] = []
    rejected: list[RejectedRow] = []
    fixes: dict[int, list[Fix]] = {}
    blank_rows = 0
    for number, original in enumerate(originals, start=FIRST_ROW_NUMBER):
        problem = (problems or {}).get(number)
        if problem:
            rejected.append(RejectedRow(number, f"row {number}", None, (problem,)))
            continue
        if is_blank(original):
            blank_rows += 1
            continue
        row = read_row(number, original, evidence, import_date)
        if isinstance(row, RejectedRow):
            rejected.append(row)
            continue
        accepted.append(row)
        fixes[number] = row_fixes(original, row)
    return ReadFile(tuple(accepted), tuple(rejected), fixes, blank_rows)


def drop_known(file: ReadFile, known: Container[int]) -> ReadFile:
    """Leave out the rows we already have, and count them."""
    rows = tuple(row for row in file.rows if row.origin.number not in known)
    rejected = tuple(row for row in file.rejected if row.number not in known)
    dropped = len(file.rows) + len(file.rejected) - len(rows) - len(rejected)
    fixes = {row.origin.number: file.fixes[row.origin.number] for row in rows}
    return ReadFile(rows, rejected, fixes, file.blank, dropped)


def is_blank(original: Mapping[str, str]) -> bool:
    return not any(text.strip() for text in original.values())


def match_houses(
    file: ReadFile, saved: Mapping[HouseKey, Sequence[SavedHouse]]
) -> CleanFile:
    houses: list[House] = []
    updates: list[HouseUpdate] = []
    for key, rows in group_by_house(file.rows).items():
        if key in saved:
            updates.extend(update_address(rows, saved[key]))
        else:
            houses.append(merge_house(rows))
    report = make_report(file, houses, updates)
    return CleanFile(file.rows, tuple(houses), tuple(updates), file.rejected, report)


def make_report(
    file: ReadFile, houses: list[House], updates: list[HouseUpdate]
) -> Report:
    statuses = Counter[str](house.status for house in houses)
    statuses.update(update.status for update in updates)
    by_source = count_clean(file.rows, file.rejected)
    undecided = [house for house in houses if may_be_two_houses(house)]
    # One row stands for a new house itself, so only the others are waiting.
    waiting = sum(len(house.rows) - 1 for house in undecided)
    waiting += sum(len(update.placement.waiting) for update in updates)
    fixes = [
        *(fix for row_fixes in file.fixes.values() for fix in row_fixes),
        *(fix for house in houses for fix in house_fixes(house)),
        *(
            fix
            for update in updates
            for value in update.settled
            for fix in value_fix(value)
        ),
    ]
    return Report(
        blank_rows=file.blank,
        rows=len(file.rows) + len(file.rejected) + file.known,
        known=file.known,
        rejected=len(file.rejected),
        merged=len(file.rows) - len(houses) - waiting,
        waiting=waiting,
        houses=len(houses),
        complete=statuses[Status.COMPLETE],
        gaps=statuses[Status.GAPS],
        review=statuses[Status.REVIEW],
        problems_before={
            field: sum(is_bad(row.cells[field]) for row in file.rows)
            for field in QUALITY_FIELDS
        },
        problems_after={
            field: sum(is_still_bad(house.values[field]) for house in houses)
            + sum(update.is_still_bad(field) for update in updates)
            for field in QUALITY_FIELDS
        },
        conflicts=count_conflicts(houses, updates),
        same_house_questions=len(undecided)
        + sum(bool(update.placement.waiting) for update in updates),
        clean_on_arrival=SourceCount(
            clean=sum(count.clean for count in by_source.values()),
            rows=sum(count.rows for count in by_source.values()),
        ),
        clean_by_source=by_source,
        fixes=count_fixes(fixes),
        future_dates=sum(row.cells[Field.LISTED_DATE].is_future for row in file.rows),
        unrecognised_cities=sum(not row.city.recognised for row in file.rows),
        differs_from_saved=sum(update.differs for update in updates),
    )


def may_be_two_houses(house: House) -> bool:
    return any(review.question == Question.SAME_HOUSE for review in house.reviews)


def is_still_bad(value: MergedValue) -> bool:
    return value.rule == Rule.ZIPS_DIFFER or all(is_bad(cell) for cell in value.cells)


def count_conflicts(
    houses: Iterable[House], updates: Iterable[HouseUpdate]
) -> dict[Field, int]:
    questions = [
        (review.field, review.cells) for house in houses for review in house.reviews
    ]
    questions += [
        (field, review.cells[field])
        for update in updates
        for field, review in update.reviews.items()
        if field
    ]
    return dict(
        Counter(
            field
            for field, cells in questions
            if field and len(distinct(fine(cells))) > 1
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
