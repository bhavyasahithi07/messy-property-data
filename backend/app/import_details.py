"""The parts of a report that are lists. Saved as JSON with each import."""

from pydantic import BaseModel

from app.rules.clean_file import QUALITY_FIELDS, Report, SourceCount


class CleanCount(BaseModel):
    clean: int
    rows: int


class SourceClean(CleanCount):
    source: str


class FixCount(BaseModel):
    rule: str
    column: str
    count: int


class ProblemCount(BaseModel):
    field: str
    before: int
    after: int
    conflicts: int


class ImportDetails(BaseModel):
    complete: int
    has_gaps: int
    waiting_for_review: int
    fixes: list[FixCount]
    problems: list[ProblemCount]
    clean_on_arrival: CleanCount
    clean_by_source: list[SourceClean]
    future_dates: int
    unrecognised_cities: int
    differs_from_saved: int
    skipped_columns: list[str]
    missing_columns: list[str]


def make_details(
    report: Report, skipped_columns: list[str], missing_columns: list[str]
) -> ImportDetails:
    best_first = sorted(
        report.clean_by_source.items(), key=lambda item: share(item[1]), reverse=True
    )
    return ImportDetails(
        complete=report.complete,
        has_gaps=report.gaps,
        waiting_for_review=report.review,
        fixes=[
            FixCount(rule=rule, column=column, count=count)
            for rule, columns in report.fixes.items()
            for column, count in columns.items()
        ],
        problems=[
            ProblemCount(
                field=field,
                before=report.problems_before[field],
                after=report.problems_after[field],
                conflicts=report.conflicts.get(field, 0),
            )
            for field in QUALITY_FIELDS
        ],
        clean_on_arrival=CleanCount(
            clean=report.clean_on_arrival.clean, rows=report.clean_on_arrival.rows
        ),
        clean_by_source=[
            SourceClean(source=source, clean=count.clean, rows=count.rows)
            for source, count in best_first
        ],
        future_dates=report.future_dates,
        unrecognised_cities=report.unrecognised_cities,
        differs_from_saved=report.differs_from_saved,
        skipped_columns=skipped_columns,
        missing_columns=missing_columns,
    )


def share(count: SourceCount) -> float:
    return count.clean / count.rows
