"""Clean a file and save everything about it, or nothing at all."""

from collections.abc import Iterable, Mapping, Sequence
from datetime import date
from http import HTTPStatus

from psycopg.errors import LockNotAvailable
from sqlalchemy import Connection, Engine, insert, select, text
from sqlalchemy.exc import OperationalError

from app.database import Lock, wait_for_lock
from app.errors import ApiError
from app.import_details import make_details
from app.rules.address import HouseKey
from app.rules.clean_file import (
    FIRST_ROW_NUMBER,
    CleanFile,
    Report,
    is_blank,
    match_houses,
    may_be_two_houses,
    read_file,
)
from app.rules.fingerprint import find_known, fingerprint
from app.rules.history import HistoryLine, house_history, row_history
from app.rules.later import new_reviews
from app.saved_houses import add_houses, load_houses, save_updates
from app.saved_reviews import RowIds, add_reviews
from app.tables import Change, Import, RawRow, RowResult

# How long an import waits for the one before it.
LONGEST_WAIT = "30s"

# The untouched text of each row, by its number in the file.
type Originals = dict[int, Mapping[str, str]]
type HouseIds = dict[HouseKey, int]


def save_import(
    engine: Engine,
    file_name: str,
    rows: Sequence[Mapping[str, str]],
    import_date: date,
) -> int:
    originals = dict(enumerate(rows, start=FIRST_ROW_NUMBER))
    fingerprints = {
        number: fingerprint(original)
        for number, original in originals.items()
        if not is_blank(original)
    }
    # Leaving this block by any error undoes everything saved inside it.
    with engine.begin() as connection:
        wait_for_turn(connection)
        saved_rows = load_known(connection, fingerprints.values())
        read = read_file(rows, import_date, find_known(fingerprints, saved_rows))
        saved = load_houses(connection, {row.key for row in read.rows})
        file = match_houses(read, saved.by_address)

        import_id = save_counts(connection, file_name, import_date, file.report)
        house_ids = save_houses(connection, file)
        owners = find_owners(file, house_ids)
        new_ids = save_raw_rows(
            connection, import_id, originals, fingerprints, file, owners
        )
        row_ids = {**saved.row_ids, **new_ids}
        save_reviews(connection, file, house_ids, row_ids)
        save_updates(connection, file.updates, row_ids)
        save_changes(connection, originals, file, house_ids, owners, row_ids)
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


def load_known(connection: Connection, fingerprints: Iterable[str]) -> set[str]:
    return set(
        connection.scalars(
            select(RawRow.fingerprint).where(RawRow.fingerprint.in_(set(fingerprints)))
        )
    )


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
        "rows_known": report.known,
        "rows_blank": report.blank_rows,
        "details": make_details(report).model_dump(),
    }
    return connection.scalars(insert(Import).values(values).returning(Import.id)).one()


def save_houses(connection: Connection, file: CleanFile) -> HouseIds:
    return add_houses(connection, file.houses)


def find_owners(file: CleanFile, house_ids: HouseIds) -> dict[int, tuple[int, str]]:
    """The house of each accepted row, and whether the row is used or waiting."""
    undecided = {house.key for house in file.houses if may_be_two_houses(house)}
    owners: dict[int, tuple[int, str]] = {}
    for row in file.rows:
        if row.key in house_ids:
            result = RowResult.WAITING if row.key in undecided else RowResult.USED
            owners[row.origin.number] = house_ids[row.key], result
    for update in file.updates:
        for row in update.placement.used:
            owners[row.origin.number] = update.house.id, RowResult.USED
        for row in update.placement.waiting:
            owners[row.origin.number] = update.house.id, RowResult.WAITING
    return owners


def save_raw_rows(
    connection: Connection,
    import_id: int,
    originals: Originals,
    fingerprints: dict[int, str],
    file: CleanFile,
    owners: dict[int, tuple[int, str]],
) -> RowIds:
    results: dict[int, dict[str, str | int | None]] = {}
    for row in file.rows:
        house_id, result = owners[row.origin.number]
        results[row.origin.number] = {
            "name": row.origin.name,
            "result": result,
            "reason": None,
            "property_id": house_id,
        }
    for refused in file.rejected:
        results[refused.number] = {
            "name": refused.name,
            "result": RowResult.REJECTED,
            "reason": ". ".join(refused.reasons),
            "property_id": None,
        }
    if not results:
        return {}
    ids = connection.scalars(
        insert(RawRow).returning(RawRow.id, sort_by_parameter_order=True),
        [
            {
                "import_id": import_id,
                "row_number": number,
                "original": dict(originals[number]),
                "fingerprint": fingerprints[number],
                **result,
            }
            for number, result in results.items()
        ],
    )
    return dict(zip(results, ids, strict=True))


def save_reviews(
    connection: Connection, file: CleanFile, house_ids: HouseIds, row_ids: RowIds
) -> None:
    reviews = [
        (house_ids[house.key], review)
        for house in file.houses
        for review in new_reviews(house)
    ]
    add_reviews(connection, reviews, row_ids)


def save_changes(
    connection: Connection,
    originals: Originals,
    file: CleanFile,
    house_ids: HouseIds,
    owners: dict[int, tuple[int, str]],
    row_ids: RowIds,
) -> None:
    lines: list[tuple[int, HistoryLine]] = []
    for row in file.rows:
        house_id, _ = owners[row.origin.number]
        fixes = row_history(originals[row.origin.number], row)
        lines += [(house_id, line) for line in fixes]
    for house in file.houses:
        lines += [(house_ids[house.key], line) for line in house_history(house)]
    for update in file.updates:
        lines += [(update.house.id, line) for line in update.history]
    values = [
        {
            "property_id": house_id,
            "raw_row_id": row_ids[line.row_number] if line.row_number else None,
            "field": line.field,
            "from_value": line.from_value,
            "to_value": line.to_value,
            "rule": line.rule,
            "reason": line.reason,
        }
        for house_id, line in lines
    ]
    if values:
        connection.execute(insert(Change), values)
