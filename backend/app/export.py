"""Write the houses that are ready as a CSV file."""

import csv
import io
from collections.abc import Sequence
from typing import Any, cast

from pydantic import BaseModel
from sqlalchemy import Connection, Row, func, select

from app.house_reports import blank_fields, street_line, value_text
from app.rules.merge import Status
from app.rules.rows import Field
from app.tables import Property

READY = (Status.COMPLETE, Status.GAPS)
COLUMNS = ("address", "city", "state", *Field, "missing_fields")
# A spreadsheet runs a cell that starts with one of these.
FORMULA_STARTS = ("=", "+", "-", "@")


class ExportCounts(BaseModel):
    ready: int
    left_out: int


def safe_cell(text: str) -> str:
    return f"'{text}" if text.startswith(FORMULA_STARTS) else text


def count_export(connection: Connection) -> ExportCounts:
    total = connection.scalar(select(func.count()).select_from(Property)) or 0
    ready = (
        connection.scalar(select(func.count()).where(Property.status.in_(READY))) or 0
    )
    return ExportCounts(ready=ready, left_out=total - ready)


def write_export(connection: Connection) -> bytes:
    found = connection.execute(
        select(Property)
        .where(Property.status.in_(READY))
        .order_by(Property.city, Property.street, Property.unit, Property.id)
    ).all()
    text = io.StringIO(newline="")
    writer = csv.writer(text)
    writer.writerow(COLUMNS)
    for house in cast(Sequence[Row[Any]], found):
        cells = [
            street_line(house),
            house.city,
            house.state,
            *(value_text(house, field) or "" for field in Field),
            "; ".join(blank_fields(house)),
        ]
        writer.writerow(safe_cell(cell) for cell in cells)
    # "sig" adds the hidden mark that Excel needs to read accents.
    return text.getvalue().encode("utf-8-sig")
