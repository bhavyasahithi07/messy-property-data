"""Read rows again that waited for "Is this the same house?"."""

from collections.abc import Mapping, Sequence

from sqlalchemy import Connection, select, update

from app.csv_file import column_name
from app.rules.dates import Evidence, learn_orders
from app.rules.merge import clashing_rows
from app.rules.rows import CleanRow, Field, RejectedRow, read_row
from app.tables import Change, Import, RawRow, RowResult


def load_waiting_rows(connection: Connection, house_id: int) -> list[CleanRow]:
    """Each row's number is its id here, so rows of two files can't be mixed up."""
    found = connection.execute(
        select(RawRow, Import.import_date)
        .join(Import, Import.id == RawRow.import_id)
        .where(RawRow.property_id == house_id, RawRow.result == RowResult.WAITING)
        .order_by(RawRow.id)
    ).all()
    evidence: dict[int, Evidence] = {}
    rows: list[CleanRow] = []
    for saved in found:
        if saved.import_id not in evidence:
            evidence[saved.import_id] = learn_dates(
                connection, saved.import_id, saved.original
            )
        cells = {column_name(name): text for name, text in saved.original.items()}
        row = read_row(
            saved.id,
            {**cells, "record_id": saved.name},
            evidence[saved.import_id],
            saved.import_date,
        )
        if isinstance(row, RejectedRow):
            raise RuntimeError(f"Row {saved.id} was accepted before and isn't now")
        rows.append(row)
    return rows


def learn_dates(
    connection: Connection, import_id: int, original: Mapping[str, object]
) -> Evidence:
    """The file's own clear dates decide, as they did on the day."""
    name = next((n for n in original if column_name(n) == Field.LISTED_DATE), None)
    if name is None:
        return learn_orders([])
    cells = connection.scalars(
        select(RawRow.original[name].astext).where(RawRow.import_id == import_id)
    )
    return learn_orders(cell or "" for cell in cells)


def split_rows(
    rows: Sequence[CleanRow],
) -> tuple[list[CleanRow], list[CleanRow], list[CleanRow]]:
    """Two houses, and the rows that fit both and prove nothing."""
    anchor = next(row for row in rows if clashing_rows(row, rows))
    second = clashing_rows(anchor, rows)
    others = [row for row in rows if row not in second and row is not anchor]
    first = [anchor, *(row for row in others if clashing_rows(row, second))]
    return first, second, [row for row in others if row not in first]


def move_rows(
    connection: Connection, rows: Sequence[CleanRow], house_id: int, result: RowResult
) -> None:
    """Give rows to a house, together with the history of their own fixes."""
    ids = [row.origin.number for row in rows]
    connection.execute(
        update(RawRow)
        .where(RawRow.id.in_(ids))
        .values(property_id=house_id, result=result)
    )
    connection.execute(
        update(Change).where(Change.raw_row_id.in_(ids)).values(property_id=house_id)
    )
