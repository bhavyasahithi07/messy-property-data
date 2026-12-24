"""Read saved houses, in the shape the API sends them."""

from collections.abc import Sequence
from datetime import datetime
from typing import Any, Literal, cast

from pydantic import BaseModel
from sqlalchemy import ColumnElement, Connection, Row, func, literal, or_, select

from app.rules.address import short_form
from app.rules.config import STREET_TYPES
from app.rules.fixes import FixRule, as_text
from app.rules.rows import Field
from app.saved_houses import column_name, to_value
from app.tables import Change, Import, Property, RawRow, Review

HOUSES_SHOWN = 100

type StatusFilter = Literal["complete", "has gaps", "needs review", "rejected"]
# The page groups these, so the important changes come first.
FORMAT_RULES = (FixRule.FORMAT, FixRule.CITY_SPELLING, FixRule.SOURCE_NAME)


class HouseSummary(BaseModel):
    id: int
    address: str
    status: str
    open_questions: int
    list_price: str | None
    sqft: str | None
    beds: str | None
    baths: str | None


class HouseList(BaseModel):
    total: int
    houses: list[HouseSummary]


class HouseValue(BaseModel):
    field: Field
    value: str | None


class HistoryEntry(BaseModel):
    field: str
    from_value: str | None
    to_value: str | None
    # A person's name, or the rule that did it.
    who: str
    is_person: bool
    reason: str
    row: str | None
    file_name: str | None
    changed_at: datetime


class HouseReport(BaseModel):
    id: int
    address: str
    status: str
    open_questions: int
    values: list[HouseValue]
    missing_fields: list[Field]
    history: list[HistoryEntry]
    format_fixes: list[HistoryEntry]


def street_line(house: Row[Any]) -> str:
    return f"{house.street} Unit {house.unit}" if house.unit else str(house.street)


def address_line(house: Row[Any]) -> str:
    number = house.building_number
    building = f" (building {number})" if number > 1 else ""
    return f"{street_line(house)}, {house.city}, {house.state}{building}"


def value_text(house: Row[Any], field: Field) -> str | None:
    value = to_value(getattr(house, column_name(field)))
    return None if value is None else as_text(value)


def blank_fields(house: Row[Any]) -> list[Field]:
    return [field for field in Field if value_text(house, field) is None]


def matches(search: str) -> list[ColumnElement[bool]]:
    """Every word has to be somewhere in the address."""
    # "Unit " joined to a blank unit is blank, and concat_ws skips it.
    address = func.concat_ws(
        " ",
        Property.street,
        literal("Unit ").concat(Property.unit),
        Property.city,
        Property.state,
    )
    # Saved streets are short, so "street" has to find "St" as well.
    return [
        or_(
            *(
                address.icontains(form, autoescape=True)
                for form in {word, short_form(word, STREET_TYPES) or word}
            )
        )
        for word in search.replace(",", " ").split()
    ]


def has_status(status: StatusFilter) -> ColumnElement[bool]:
    if status == "needs review":
        # Any open question, so this agrees with "15 houses need you".
        return Property.id.in_(
            select(Review.property_id).where(Review.decision.is_(None))
        )
    return Property.status == status


def list_houses(
    connection: Connection, search: str = "", status: StatusFilter | None = None
) -> HouseList:
    wanted = matches(search)
    if status:
        wanted.append(has_status(status))
    open_questions = (
        select(func.count(Review.id))
        .where(Review.property_id == Property.id, Review.decision.is_(None))
        .correlate(Property)
        .scalar_subquery()
    )
    found = connection.execute(
        select(Property, open_questions.label("open_questions"))
        .where(*wanted)
        .order_by(Property.city, Property.street, Property.unit, Property.id)
        .limit(HOUSES_SHOWN)
    ).all()
    rows = cast(Sequence[Row[Any]], found)
    return HouseList(
        total=connection.scalar(
            select(func.count()).select_from(Property).where(*wanted)
        )
        or 0,
        houses=[
            HouseSummary(
                id=row.id,
                address=address_line(row),
                status=row.status,
                open_questions=row.open_questions,
                list_price=value_text(row, Field.LIST_PRICE),
                sqft=value_text(row, Field.SQFT),
                beds=value_text(row, Field.BEDS),
                baths=value_text(row, Field.BATHS),
            )
            for row in rows
        ],
    )


def read_house(connection: Connection, house_id: int) -> HouseReport | None:
    house = connection.execute(
        select(Property).where(Property.id == house_id)
    ).one_or_none()
    if house is None:
        return None
    asked = connection.scalars(
        select(Review.field).where(
            Review.property_id == house_id, Review.decision.is_(None)
        )
    ).all()
    blanks = blank_fields(house)
    # With no values at all, the house is waiting for the same-house answer.
    is_undecided = len(blanks) == len(Field)
    found = connection.execute(
        select(Change, RawRow.name.label("row_name"), Import.file_name)
        .outerjoin(RawRow, RawRow.id == Change.raw_row_id)
        .outerjoin(Import, Import.id == RawRow.import_id)
        .where(Change.property_id == house_id)
        .order_by(Change.id.desc())
    ).all()
    lines = cast(Sequence[Row[Any]], found)
    return HouseReport(
        id=house.id,
        address=address_line(house),
        status=house.status,
        open_questions=len(asked),
        values=[HouseValue(field=f, value=value_text(house, f)) for f in Field],
        missing_fields=(
            [] if is_undecided else [field for field in blanks if field not in asked]
        ),
        history=[to_entry(line) for line in lines if line.rule not in FORMAT_RULES],
        format_fixes=[to_entry(line) for line in lines if line.rule in FORMAT_RULES],
    )


def to_entry(line: Row[Any]) -> HistoryEntry:
    return HistoryEntry(
        field=line.field,
        from_value=line.from_value,
        to_value=line.to_value,
        who=line.person or line.rule,
        is_person=line.person is not None,
        reason=line.reason,
        row=line.row_name,
        file_name=line.file_name,
        changed_at=line.changed_at,
    )
