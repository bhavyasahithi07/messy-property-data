"""Shared by the row, merge and whole-file tests."""

import csv
import io
from collections.abc import Sequence
from datetime import date
from pathlib import Path

from app.rules.dates import learn_orders
from app.rules.rows import CleanRow, RejectedRow, read_row

DATA = Path(__file__).parent.parent / "data"
IMPORT_DATE = date(2026, 12, 23)

GOOD_ROW = {
    "address": "12 Oak St",
    "city": "Dallas",
    "state": "TX",
    "zip": "75236",
    "property_type": "Duplex",
    "beds": "3",
    "baths": "2",
    "sqft": "1500",
    "year_built": "1995",
    "lot_sqft": "6000",
    "list_price": "200000",
    "arv_estimate": "250000",
    "repair_estimate": "20000",
    "rent_estimate_monthly": "1800",
    "days_listed": "10",
    "status": "Active",
    "source": "Partner Feed",
    "listed_date": "2026-05-01",
}


def read_file(name: str) -> list[dict[str, str]]:
    with (DATA / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def to_csv(rows: Sequence[dict[str, str]]) -> bytes:
    """The rows as an uploaded file, with every column any of them has."""
    columns = list(dict.fromkeys(name for row in rows for name in row))
    text = io.StringIO(newline="")
    writer = csv.DictWriter(text, columns, restval="")
    writer.writeheader()
    writer.writerows(rows)
    return text.getvalue().encode()


def clean(cells: list[dict[str, str]]) -> list[CleanRow]:
    """Read rows that must all be accepted."""
    evidence = learn_orders(row["listed_date"] for row in cells)
    rows = [
        read_row(number, row, evidence, IMPORT_DATE)
        for number, row in enumerate(cells, start=2)
    ]
    accepted = [row for row in rows if not isinstance(row, RejectedRow)]
    assert len(accepted) == len(cells)
    return accepted


def make_rows(*changes: dict[str, str]) -> list[CleanRow]:
    """One good row per argument, named R1, R2 and so on, with its changes."""
    return clean(
        [
            {"record_id": f"R{number}", **GOOD_ROW, **change}
            for number, change in enumerate(changes, start=1)
        ]
    )
