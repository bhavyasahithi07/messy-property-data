"""Clean a file and save everything about it, or nothing at all."""

from collections.abc import Mapping, Sequence
from datetime import date
from http import HTTPStatus

from psycopg.errors import LockNotAvailable
from sqlalchemy import Connection, Engine, insert, text
from sqlalchemy.exc import OperationalError

from app.database import Lock, wait_for_lock
from app.errors import ApiError
from app.import_details import make_details
from app.rules.address import HouseKey
from app.rules.clean_file import (
    FIRST_ROW_NUMBER,
    CleanFile,
    Report,
    clean_file,
    may_be_two_houses,
)
from app.rules.fingerprint import fingerprint
from app.rules.fixes import as_text
from app.rules.history import HistoryLine, house_history, row_history
from app.rules.merge import IDENTITY_FIELDS, House
from app.rules.merge import Review as HouseReview
from app.rules.rows import Cell, Field
from app.tables import Change, Import, Property, RawRow, Review, RowResult

# How long an import waits for the one before it.
LONGEST_WAIT = "30s"

# The untouched text of each row, by its number in the file.
type Originals = dict[int, Mapping[str, str]]
type HouseIds = dict[HouseKey, int]
# From a row's number in the file to its id in raw_rows.
type RowIds = dict[int, int]


def save_import(
    engine: Engine,
    file_name: str,
    rows: Sequence[Mapping[str, str]],
    import_date: date,
) -> int:
    originals = dict(enumerate(rows, start=FIRST_ROW_NUMBER))
    # Leaving this block by any error undoes everything saved inside it.
    with engine.begin() as connection:
        wait_for_turn(connection)
        file = clean_file(rows, import_date)
        import_id = save_counts(connection, file_name, import_date, file.report)
        house_ids = save_houses(connection, file)
        row_ids = save_raw_rows(connection, import_id, originals, file, house_ids)
        save_reviews(connection, file, house_ids, row_ids)
        save_changes(connection, originals, file, house_ids, row_ids)
    return import_id


def wait_for_turn(connection: Connection) -> None:
    connection.execute(
        text("SELECT set_config('lock_timeout', :wait, true)"), {"wait": LONGEST_WAIT}
    )
    try:
        wait_for_lock(connection, Lock.IMPORT)
    except OperationalError as error:
        if not isinstance(error.orig, LockNotAvailable):
            raise
        raise ApiError(
            HTTPStatus.SERVICE_UNAVAILABLE,
            "import_busy",
            "Another file is still being imported. Wait a minute and try again.",
        ) from error


def save_counts(
    connection: Connection, file_name: str, import_date: date, report: Report
) -> int:
    values = {
        "file_name": file_name,
        "import_date": import_date,
        "rows_arrived": report.rows,
        "houses_added": report.houses,
        "rows_merged": report.merged,
        "rows_waiting": report.waiting,
        "rows_rejected": report.rejected,
        "rows_known": 0,
        "rows_blank": report.blank_rows,
        "details": make_details(report).model_dump(),
    }
    return connection.scalars(insert(Import).values(values).returning(Import.id)).one()


def save_houses(connection: Connection, file: CleanFile) -> HouseIds:
    if not file.houses:
        return {}
    ids = connection.scalars(
        insert(Property).returning(Property.id, sort_by_parameter_order=True),
        [house_values(house) for house in file.houses],
    )
    return {house.key: id for house, id in zip(file.houses, ids, strict=True)}


def house_values(house: House) -> dict[str, object]:
    return {
        "street": house.key.street,
        "unit": house.key.unit,
        "city": house.key.city,
        "state": house.key.state,
        "status": house.status,
        **{column_name(field): value.value for field, value in house.values.items()},
    }


def column_name(field: Field) -> str:
    return "listing_status" if field == Field.STATUS else field.value


def save_raw_rows(
    connection: Connection,
    import_id: int,
    originals: Originals,
    file: CleanFile,
    house_ids: HouseIds,
) -> RowIds:
    results = row_results(file, house_ids)
    if not results:
        return {}
    ids = connection.scalars(
        insert(RawRow).returning(RawRow.id, sort_by_parameter_order=True),
        [
            {
                "import_id": import_id,
                "row_number": number,
                "original": dict(originals[number]),
                "fingerprint": fingerprint(originals[number]),
                **result,
            }
            for number, result in results.items()
        ],
    )
    return dict(zip(results, ids, strict=True))


def row_results(
    file: CleanFile, house_ids: HouseIds
) -> dict[int, dict[str, str | int | None]]:
    """What happened to each row, by its number in the file."""
    undecided = {house.key for house in file.houses if may_be_two_houses(house)}
    results: dict[int, dict[str, str | int | None]] = {}
    for row in file.rows:
        results[row.origin.number] = {
            "name": row.origin.name,
            "result": RowResult.WAITING if row.key in undecided else RowResult.USED,
            "reason": None,
            "property_id": house_ids[row.key],
        }
    for refused in file.rejected:
        results[refused.number] = {
            "name": refused.name,
            "result": RowResult.REJECTED,
            "reason": ". ".join(refused.reasons),
            "property_id": None,
        }
    return results


def save_reviews(
    connection: Connection, file: CleanFile, house_ids: HouseIds, row_ids: RowIds
) -> None:
    values = [
        {
            "property_id": house_ids[house.key],
            "question": review.question,
            "field": review.field,
            "reason": review.reason,
            "options": review_options(house, review, row_ids),
            "suggested_value": (
                as_text(review.suggestion.value) if review.suggestion else None
            ),
            "suggestion_reason": (
                review.suggestion.reason if review.suggestion else None
            ),
        }
        for house in file.houses
        for review in house.reviews
    ]
    if values:
        connection.execute(insert(Review), values)


def review_options(
    house: House, review: HouseReview, row_ids: RowIds
) -> list[dict[str, object]]:
    """Every row's value. To compare buildings, all that could tell them apart."""
    fields = [review.field] if review.field else IDENTITY_FIELDS
    return [
        review_option(field, cell, row_ids)
        for field in fields
        for cell in house.values[field].cells
    ]


def review_option(field: Field, cell: Cell, row_ids: RowIds) -> dict[str, object]:
    return {
        "raw_row_id": row_ids[cell.origin.number],
        "name": cell.origin.name,
        "source": cell.origin.source,
        "field": field,
        "original": cell.original,
        "value": None if cell.value is None else as_text(cell.value),
        "level": cell.level,
        "reason": cell.reason,
    }


def save_changes(
    connection: Connection,
    originals: Originals,
    file: CleanFile,
    house_ids: HouseIds,
    row_ids: RowIds,
) -> None:
    lines: list[tuple[HouseKey, HistoryLine]] = [
        (row.key, line)
        for row in file.rows
        for line in row_history(originals[row.origin.number], row)
    ]
    lines += [
        (house.key, line) for house in file.houses for line in house_history(house)
    ]
    values = [
        {
            "property_id": house_ids[key],
            "raw_row_id": row_ids[line.row_number] if line.row_number else None,
            "field": line.field,
            "from_value": line.from_value,
            "to_value": line.to_value,
            "rule": line.rule,
            "reason": line.reason,
        }
        for key, line in lines
    ]
    if values:
        connection.execute(insert(Change), values)
