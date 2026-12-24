"""Read past imports, in the shape the API sends them."""

from collections.abc import Sequence
from datetime import datetime
from typing import Any

from pydantic import BaseModel
from sqlalchemy import Connection, Row, func, select

from app.import_details import (
    CleanCount,
    FixCount,
    ImportDetails,
    ProblemCount,
    SourceClean,
)
from app.rules.clean_file import SourceCount
from app.tables import Import, RawRow, Review, RowResult

IMPORTS_SHOWN = 50


class RowCounts(BaseModel):
    arrived: int
    new: int
    known: int
    merged: int
    waiting: int
    rejected: int
    blank: int


class HouseCounts(BaseModel):
    added: int
    complete: int
    has_gaps: int
    waiting_for_review: int


class NeedYou(BaseModel):
    """Houses with an open question right now."""

    total: int
    from_this_file: int


class CleanShare(CleanCount):
    # None when there were no new rows. That isn't the same as 0%.
    percent: int | None


class SourceShare(SourceClean):
    percent: int | None


class RejectedRow(BaseModel):
    row_number: int
    name: str
    reason: str


class ImportReport(BaseModel):
    id: int
    file_name: str
    imported_at: datetime
    rows: RowCounts
    houses: HouseCounts
    need_you: NeedYou
    fixed_total: int
    fixes: list[FixCount]
    problems: list[ProblemCount]
    clean_on_arrival: CleanShare
    clean_by_source: list[SourceShare]
    rejected_rows: list[RejectedRow]
    differs_from_saved: int
    future_dates: int
    unrecognised_cities: int
    skipped_columns: list[str]
    missing_columns: list[str]


class ImportSummary(BaseModel):
    id: int
    file_name: str
    imported_at: datetime
    rows_arrived: int
    rows_new: int
    rows_known: int
    rows_rejected: int
    houses_added: int


class ImportList(BaseModel):
    total: int
    imports: list[ImportSummary]


def read_report(connection: Connection, import_id: int) -> ImportReport | None:
    saved = connection.execute(
        select(Import).where(Import.id == import_id)
    ).one_or_none()
    if saved is None:
        return None
    details = ImportDetails.model_validate(saved.details)
    clean = details.clean_on_arrival
    return ImportReport(
        id=saved.id,
        file_name=saved.file_name,
        imported_at=saved.imported_at,
        rows=RowCounts(
            arrived=saved.rows_arrived,
            new=saved.rows_arrived - saved.rows_known,
            known=saved.rows_known,
            merged=saved.rows_merged,
            waiting=saved.rows_waiting,
            rejected=saved.rows_rejected,
            blank=saved.rows_blank,
        ),
        houses=HouseCounts(
            added=saved.houses_added,
            complete=details.complete,
            has_gaps=details.has_gaps,
            waiting_for_review=details.waiting_for_review,
        ),
        need_you=count_need_you(connection, import_id),
        fixed_total=sum(fix.count for fix in details.fixes),
        fixes=details.fixes,
        problems=details.problems,
        clean_on_arrival=CleanShare(**clean.model_dump(), percent=percent(clean)),
        clean_by_source=[
            SourceShare(**source.model_dump(), percent=percent(source))
            for source in details.clean_by_source
        ],
        rejected_rows=read_rejected_rows(connection, import_id),
        differs_from_saved=details.differs_from_saved,
        future_dates=details.future_dates,
        unrecognised_cities=details.unrecognised_cities,
        skipped_columns=details.skipped_columns,
        missing_columns=details.missing_columns,
    )


def percent(count: CleanCount) -> int | None:
    return SourceCount(count.clean, count.rows).percent if count.rows else None


def count_need_you(connection: Connection, import_id: int) -> NeedYou:
    houses = select(func.count(Review.property_id.distinct())).where(
        Review.decision.is_(None)
    )
    in_this_file = select(RawRow.property_id).where(
        RawRow.import_id == import_id, RawRow.property_id.is_not(None)
    )
    return NeedYou(
        total=connection.scalar(houses) or 0,
        from_this_file=connection.scalar(
            houses.where(Review.property_id.in_(in_this_file))
        )
        or 0,
    )


def read_rejected_rows(connection: Connection, import_id: int) -> list[RejectedRow]:
    rows = connection.execute(
        select(RawRow.row_number, RawRow.name, RawRow.reason)
        .where(RawRow.import_id == import_id, RawRow.result == RowResult.REJECTED)
        .order_by(RawRow.row_number)
    )
    return [
        RejectedRow(row_number=row.row_number, name=row.name, reason=row.reason)
        for row in rows
    ]


def read_imports(connection: Connection) -> ImportList:
    rows: Sequence[Row[Any]] = connection.execute(
        select(Import).order_by(Import.id.desc()).limit(IMPORTS_SHOWN)
    ).all()
    return ImportList(
        total=connection.scalar(select(func.count()).select_from(Import)) or 0,
        imports=[
            ImportSummary(
                id=row.id,
                file_name=row.file_name,
                imported_at=row.imported_at,
                rows_arrived=row.rows_arrived,
                rows_new=row.rows_arrived - row.rows_known,
                rows_known=row.rows_known,
                rows_rejected=row.rows_rejected,
                houses_added=row.houses_added,
            )
            for row in rows
        ],
    )
