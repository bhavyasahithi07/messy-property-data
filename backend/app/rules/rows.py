"""Turn one CSV row into tidy, judged values, or say why it is rejected."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum

from app.rules.address import (
    Address,
    City,
    HouseKey,
    house_key,
    read_address,
    read_city,
)
from app.rules.dates import Evidence, read_date
from app.rules.format import (
    Reading,
    read_label,
    read_number,
    read_source,
    read_state,
    read_zip,
)
from app.rules.limits import (
    Level,
    check_arv,
    check_baths,
    check_beds,
    check_days_listed,
    check_lot_size,
    check_rent,
    check_repairs,
    check_year_built,
    judge_price,
    judge_sqft,
)

type Value = str | Decimal | date


class Field(StrEnum):
    """The fields a house has besides its address, named as in the CSV."""

    ZIP = "zip"
    PROPERTY_TYPE = "property_type"
    BEDS = "beds"
    BATHS = "baths"
    SQFT = "sqft"
    YEAR_BUILT = "year_built"
    LOT_SQFT = "lot_sqft"
    LIST_PRICE = "list_price"
    ARV = "arv_estimate"
    REPAIRS = "repair_estimate"
    RENT = "rent_estimate_monthly"
    DAYS_LISTED = "days_listed"
    STATUS = "status"
    LISTED_DATE = "listed_date"


# Price, sqft and year built are missing here because they need more than the
# value itself to be judged.
SIMPLE_CHECKS: dict[Field, Callable[[Decimal], str | None]] = {
    Field.BEDS: check_beds,
    Field.BATHS: check_baths,
    Field.LOT_SQFT: check_lot_size,
    Field.ARV: check_arv,
    Field.REPAIRS: check_repairs,
    Field.RENT: check_rent,
    Field.DAYS_LISTED: check_days_listed,
}


@dataclass(frozen=True)
class Origin:
    """Where a value came from."""

    number: int
    name: str
    source: str | None


@dataclass(frozen=True)
class Cell:
    """One tidy value with its original text.

    The value is None when it is missing. A suspicious or impossible price or
    sqft keeps its value, so a person can see it.
    """

    origin: Origin
    original: str
    value: Value | None
    level: Level
    reason: str | None = None
    note: str | None = None

    @property
    def is_future(self) -> bool:
        """A date that was read, but is blank because it is after the import."""
        return self.value is None and self.note is not None


@dataclass(frozen=True)
class CleanRow:
    origin: Origin
    key: HouseKey
    address: Address
    city: City
    cells: dict[Field, Cell]


@dataclass(frozen=True)
class RejectedRow:
    number: int
    name: str
    source: str | None
    reasons: tuple[str, ...]


def read_row(
    number: int, cells: Mapping[str, str], evidence: Evidence, import_date: date
) -> CleanRow | RejectedRow:
    name = cells.get("record_id") or f"row {number}"
    source = read_source(cells.get("source", "")).value
    address = read_address(cells.get("address", ""))
    city = read_city(cells.get("city", ""))
    state = read_state(cells.get("state", ""))
    if address.value is None or city.value is None or state.value is None:
        places = {
            "street": address.problem,
            "city": city.problem,
            "state": state.problem,
        }
        reasons = tuple(
            f"The {place} is missing: {problem}"
            for place, problem in places.items()
            if problem
        )
        return RejectedRow(number, name, source, reasons)
    origin = Origin(number, name, source)
    return CleanRow(
        origin=origin,
        key=house_key(address.value, city.value, state.value),
        address=address.value,
        city=city.value,
        cells=read_cells(origin, cells, evidence, import_date),
    )


def read_cells(
    origin: Origin, cells: Mapping[str, str], evidence: Evidence, import_date: date
) -> dict[Field, Cell]:
    texts = {field: cells.get(field.value, "") for field in Field}

    def simple(field: Field, reading: Reading[str]) -> Cell:
        return text_cell(origin, texts[field], reading)

    result = {
        Field.ZIP: simple(Field.ZIP, read_zip(texts[Field.ZIP])),
        Field.PROPERTY_TYPE: simple(
            Field.PROPERTY_TYPE, read_label(texts[Field.PROPERTY_TYPE])
        ),
        Field.STATUS: simple(Field.STATUS, read_label(texts[Field.STATUS])),
        Field.LIST_PRICE: price_cell(
            origin, texts[Field.LIST_PRICE], read_number(texts[Field.ARV]).value
        ),
        Field.SQFT: sqft_cell(origin, texts[Field.SQFT]),
        Field.YEAR_BUILT: number_cell(
            origin,
            texts[Field.YEAR_BUILT],
            lambda year: check_year_built(year, import_date),
        ),
        Field.LISTED_DATE: date_cell(
            origin, texts[Field.LISTED_DATE], evidence, import_date
        ),
    }
    for field, check in SIMPLE_CHECKS.items():
        result[field] = number_cell(origin, texts[field], check)
    return result


def text_cell(origin: Origin, text: str, reading: Reading[str]) -> Cell:
    if reading.value is None:
        return Cell(origin, text, None, Level.MISSING, reading.problem)
    return Cell(origin, text, reading.value, Level.FINE)


def number_cell(
    origin: Origin, text: str, check: Callable[[Decimal], str | None]
) -> Cell:
    number = read_number(text)
    if number.value is None:
        return Cell(origin, text, None, Level.MISSING, number.problem)
    reason = check(number.value)
    if reason:
        return Cell(origin, text, None, Level.MISSING, reason)
    return Cell(origin, text, number.value, Level.FINE)


def price_cell(origin: Origin, text: str, arv: Decimal | None) -> Cell:
    price = read_number(text)
    if price.value is None:
        return Cell(origin, text, None, Level.MISSING, price.problem)
    verdict = judge_price(price.value, arv)
    return Cell(origin, text, price.value, verdict.level, verdict.reason)


def sqft_cell(origin: Origin, text: str) -> Cell:
    sqft = read_number(text)
    if sqft.value is None:
        return Cell(origin, text, None, Level.MISSING, sqft.problem)
    verdict = judge_sqft(sqft.value)
    return Cell(origin, text, sqft.value, verdict.level, verdict.reason)


def date_cell(origin: Origin, text: str, evidence: Evidence, import_date: date) -> Cell:
    listed = read_date(text, evidence, import_date)
    level = Level.MISSING if listed.value is None else Level.FINE
    return Cell(origin, text, listed.value, level, listed.problem, listed.how)
