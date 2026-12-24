"""Say whether one cell of a required column could be used at all."""

from decimal import Decimal

from app.rules.fingerprint import COLUMNS
from app.rules.limits import Level, judge_price, judge_sqft


def is_usable(column: str, cell: str) -> bool:
    value = COLUMNS[column](cell)
    if value is None:
        return False
    if column == "list_price":
        return judge_price(Decimal(value), arv=None).level != Level.IMPOSSIBLE
    if column == "sqft":
        return judge_sqft(Decimal(value)).level != Level.IMPOSSIBLE
    return True
