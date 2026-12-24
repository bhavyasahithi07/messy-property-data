from collections.abc import Sequence

from sqlalchemy import Connection, insert

from app.rules.history import HistoryLine
from app.saved_reviews import RowIds
from app.tables import Change


def save_lines(
    connection: Connection,
    lines: Sequence[tuple[int, HistoryLine]],
    row_ids: RowIds,
    person: str | None = None,
) -> None:
    """Each line comes with the id of its house. With a name, a person did it."""
    values = [
        {
            "property_id": house_id,
            "raw_row_id": row_ids[line.row_number] if line.row_number else None,
            "field": line.field,
            "from_value": line.from_value,
            "to_value": line.to_value,
            "rule": None if person else line.rule,
            "person": person,
            "reason": line.reason,
        }
        for house_id, line in lines
    ]
    if values:
        connection.execute(insert(Change), values)
