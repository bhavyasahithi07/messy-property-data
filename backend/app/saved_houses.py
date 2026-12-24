"""Load the houses a file has new rows for, and save what the rows change."""

from collections import defaultdict
from collections.abc import Collection, Sequence
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from sqlalchemy import Connection, Row, bindparam, insert, select, update

from app.rules.address import HouseKey
from app.rules.later import HouseUpdate, SavedHouse
from app.rules.merge import House, Rule
from app.rules.rows import Field, Value
from app.saved_reviews import (
    RowIds,
    add_reviews,
    close_reviews,
    extend_reviews,
    load_open_reviews,
)
from app.tables import Change, Property


@dataclass(frozen=True)
class SavedHouses:
    by_address: dict[HouseKey, list[SavedHouse]]
    # The rows behind their open reviews.
    row_ids: dict[int, int]


def column_name(field: Field) -> str:
    return "listing_status" if field == Field.STATUS else field.value


def add_houses(
    connection: Connection, houses: Sequence[House], building_number: int = 1
) -> dict[HouseKey, int]:
    if not houses:
        return {}
    ids = connection.scalars(
        insert(Property).returning(Property.id, sort_by_parameter_order=True),
        [
            {
                "street": house.key.street,
                "unit": house.key.unit,
                "city": house.key.city,
                "state": house.key.state,
                "building_number": building_number,
                "status": house.status,
                **{
                    column_name(field): value.value
                    for field, value in house.values.items()
                },
            }
            for house in houses
        ],
    )
    return {house.key: id for house, id in zip(houses, ids, strict=True)}


def load_houses(connection: Connection, keys: Collection[HouseKey]) -> SavedHouses:
    # Streets narrow it down. The full address is compared here, because in SQL
    # two blank units are not equal.
    found = [
        row
        for row in connection.execute(
            select(Property)
            .where(Property.street.in_({key.street for key in keys}))
            .order_by(Property.building_number)
        )
        if to_key(row) in keys
    ]
    ids = [row.id for row in found]
    reviews = load_open_reviews(connection, ids)
    disputed = set(
        connection.scalars(
            select(Change.property_id).where(
                Change.property_id.in_(ids), Change.rule == Rule.ZIPS_DIFFER
            )
        )
    )
    by_address: dict[HouseKey, list[SavedHouse]] = defaultdict(list)
    for row in found:
        by_address[to_key(row)].append(
            SavedHouse(
                id=row.id,
                key=to_key(row),
                building_number=row.building_number,
                status=row.status,
                values={
                    field: to_value(getattr(row, column_name(field))) for field in Field
                },
                reviews=reviews.by_house.get(row.id, {}),
                zips_differ=row.id in disputed and row.zip is None,
            )
        )
    return SavedHouses(dict(by_address), reviews.row_ids)


def to_key(row: Row[Any]) -> HouseKey:
    return HouseKey(row.street, row.unit, row.city, row.state)


def to_value(value: Value | int | None) -> Value | None:
    return Decimal(value) if isinstance(value, int) else value


def set_values(
    connection: Connection,
    houses: Sequence[tuple[int, str, dict[Field, Value | None]]],
) -> None:
    """Save the id, new status and every value of each house."""
    if not houses:
        return
    connection.execute(
        update(Property).where(Property.id == bindparam("house_id")),
        [
            {
                "house_id": house_id,
                "status": status,
                **{column_name(field): value for field, value in values.items()},
            }
            for house_id, status, values in houses
        ],
    )


def save_updates(
    connection: Connection, updates: Sequence[HouseUpdate], row_ids: RowIds
) -> None:
    changed = [
        (item.house.id, item.status, item.values)
        for item in updates
        if (item.values, item.status) != (item.house.values, item.house.status)
    ]
    set_values(connection, changed)
    reviews = [(item.house.id, r) for item in updates for r in item.changed_reviews]
    add_reviews(connection, [pair for pair in reviews if pair[1].id is None], row_ids)
    extend_reviews(connection, [r for _, r in reviews if r.id is not None], row_ids)
    close_reviews(connection, [r for item in updates for r in item.closed], row_ids)
