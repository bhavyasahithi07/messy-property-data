"""List what the rules fixed, for the report.

A fix is a value that ended up usable and is not what the file said. A value
that was already tidy, or that had to be left blank, is not a fix.
"""

from collections.abc import Mapping
from datetime import date
from enum import StrEnum

from app.rules.address import plain_name
from app.rules.dates import order_was_learned
from app.rules.format import read_label, read_text
from app.rules.limits import Level
from app.rules.merge import LISTING_FIELDS, House, MergedValue, Rule
from app.rules.rows import Cell, CleanRow, Value


class FixRule(StrEnum):
    FORMAT = "format"
    CITY_SPELLING = "city spelling"
    SOURCE_NAME = "source name"
    DATE_ORDER = "day and month order learned from the file"
    GAP_FILLED = "filled from another row for the same house"
    ESTIMATE_SETTLED = "different estimates settled"


type Fix = tuple[FixRule, str]


def row_fixes(original: Mapping[str, str], row: CleanRow) -> list[Fix]:
    fixes: list[Fix] = []
    tidy = {
        "address": row.address.text,
        "state": row.key.state,
    }
    for column, value in tidy.items():
        if value != original.get(column, ""):
            fixes.append((FixRule.FORMAT, column))
    source = original.get("source", "")
    if read_label(source).value != row.origin.source:
        fixes.append((FixRule.SOURCE_NAME, "source"))
    elif row.origin.source and source != row.origin.source:
        fixes.append((FixRule.FORMAT, "source"))
    city = original.get("city", "")
    if plain_name(read_text(city).value or "").lower() != row.city.name.lower():
        fixes.append((FixRule.CITY_SPELLING, "city"))
    elif city != row.city.name:
        fixes.append((FixRule.FORMAT, "city"))
    for field, cell in row.cells.items():
        rule = cell_fix(cell)
        if rule:
            fixes.append((rule, field.value))
    return fixes


def cell_fix(cell: Cell) -> FixRule | None:
    if cell.value is None or cell.level == Level.IMPOSSIBLE:
        return None
    if order_was_learned(cell.note):
        return FixRule.DATE_ORDER
    return FixRule.FORMAT if as_text(cell.value) != cell.original else None


def house_fixes(house: House) -> list[Fix]:
    fixes: list[Fix] = []
    # The listing fields are chosen together from one row, not fixed.
    settled = {
        field: value
        for field, value in house.values.items()
        if field not in LISTING_FIELDS
    }
    for value in settled.values():
        fixes.extend(value_fix(value))
    return fixes


def value_fix(value: MergedValue) -> list[Fix]:
    """The fix that chose this value for its house, if it was one."""
    if value.rule in (Rule.GAP_FILLED, Rule.FILLED_LATER, Rule.CLOSED_LATER):
        return [(FixRule.GAP_FILLED, value.field.value)]
    if value.rule in (Rule.MOST_COMMON, Rule.SOURCE_ORDER, Rule.FILE_ORDER):
        return [(FixRule.ESTIMATE_SETTLED, value.field.value)]
    return []


def as_text(value: Value) -> str:
    return value.isoformat() if isinstance(value, date) else str(value)
