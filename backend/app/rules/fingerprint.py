"""Recognise a row we already have, however it is written.

Only the format is tidied. A value the limits refuse stays in, and so does the
listed date as written. Its meaning depends on the rest of the file and on the
day of the import, so the same row could otherwise look new a year later.
"""

import hashlib
import json
from collections.abc import Callable, Container, Iterable, Mapping

from app.rules.address import read_address, read_city
from app.rules.format import (
    Reading,
    read_label,
    read_number,
    read_source,
    read_state,
    read_text,
    read_zip,
)


def tidy_address(cell: str) -> str | None:
    address = read_address(cell).value
    return address.text if address else None


def tidy_city(cell: str) -> str | None:
    city = read_city(cell).value
    return city.name if city else None


def tidy_with[T](read: Callable[[str], Reading[T]]) -> Callable[[str], str | None]:
    def tidy(cell: str) -> str | None:
        value = read(cell).value
        return None if value is None else str(value)

    return tidy


# record_id and id are left out: they don't say anything about the house.
COLUMNS: dict[str, Callable[[str], str | None]] = {
    "address": tidy_address,
    "city": tidy_city,
    "state": tidy_with(read_state),
    "zip": tidy_with(read_zip),
    "property_type": tidy_with(read_label),
    "beds": tidy_with(read_number),
    "baths": tidy_with(read_number),
    "sqft": tidy_with(read_number),
    "year_built": tidy_with(read_number),
    "lot_sqft": tidy_with(read_number),
    "list_price": tidy_with(read_number),
    "arv_estimate": tidy_with(read_number),
    "repair_estimate": tidy_with(read_number),
    "rent_estimate_monthly": tidy_with(read_number),
    "days_listed": tidy_with(read_number),
    "status": tidy_with(read_label),
    "source": tidy_with(read_source),
    "listed_date": tidy_with(read_text),
}


def fingerprint(original: Mapping[str, str]) -> str:
    values: list[str | None] = []
    for column, tidy in COLUMNS.items():
        cell = original.get(column, "")
        # Text we can't read is kept as it is, so two unreadable rows stay apart.
        values.append(tidy(cell) or read_text(cell).value)
    return hashlib.sha256(json.dumps(values).encode()).hexdigest()


def fingerprint_cells(cells: Iterable[str]) -> str:
    """For a row we can't match to its columns."""
    values = ["no columns", *(cell.strip() for cell in cells)]
    return hashlib.sha256(json.dumps(values).encode()).hexdigest()


def find_known(fingerprints: Mapping[int, str], saved: Container[str]) -> set[int]:
    """The numbers of the rows that are saved, or repeat a row above them."""
    seen: set[str] = set()
    known: set[int] = set()
    for number, value in fingerprints.items():
        if value in saved or value in seen:
            known.add(number)
        seen.add(value)
    return known
