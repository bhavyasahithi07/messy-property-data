"""Read listed dates, using the file itself to settle unclear ones.

"02-04-2026" can be 2 April or 4 February. If the clear dates with the same
symbol, such as "17-11-2026", all put the day first, this one does too.
"""

import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from enum import StrEnum

from app.rules.config import CLEAR_DATES_NEEDED
from app.rules.format import read_text

YEAR_FIRST = re.compile(r"([0-9]{4})([-/])([0-9]{1,2})\2([0-9]{1,2})")
YEAR_LAST = re.compile(r"([0-9]{1,2})([-/])([0-9]{1,2})\2([0-9]{4})")
LEARNED = "learned from"
SYMBOL_NAMES = {"-": "dashes", "/": "slashes"}


class Order(StrEnum):
    DAY_FIRST = "day first"
    MONTH_FIRST = "month first"


@dataclass(frozen=True)
class DateReading:
    """The original text, the date if there is one, and how or why not."""

    original: str
    value: date | None
    how: str | None = None
    problem: str | None = None


# For each symbol, how many clear dates use each order.
type Evidence = dict[str, Counter[Order]]


def learn_orders(cells: Iterable[str]) -> Evidence:
    evidence: Evidence = {symbol: Counter() for symbol in SYMBOL_NAMES}
    for cell in cells:
        match = YEAR_LAST.fullmatch(cell.strip())
        if not match:
            continue
        meanings = possible_meanings(match)
        # Two meanings prove nothing, and none means the date doesn't exist.
        if len(meanings) == 1:
            [order] = meanings
            evidence[match[2]][order] += 1
    return evidence


def read_date(cell: str, evidence: Evidence, import_date: date) -> DateReading:
    text = read_text(cell)
    if text.value is None:
        return DateReading(cell, None, problem=text.problem)
    if match := YEAR_FIRST.fullmatch(text.value):
        value = real_date(match[1], match[3], match[4])
        reading = DateReading(cell, value, how="year first")
    elif match := YEAR_LAST.fullmatch(text.value):
        reading = read_year_last(cell, match, evidence[match[2]])
    else:
        problem = f"{text.value} is not in a date style we read"
        return DateReading(cell, None, problem=problem)
    if reading.problem:
        return reading
    if reading.value is None:
        return DateReading(cell, None, problem=f"{text.value} is not a real date")
    if reading.value > import_date:
        problem = (
            f"{in_words(reading.value)} is after the import date, "
            f"{in_words(import_date)}"
        )
        return DateReading(cell, None, reading.how, problem)
    return reading


def order_was_learned(how: str | None) -> bool:
    return how is not None and LEARNED in how


def read_year_last(
    cell: str, match: re.Match[str], clear_dates: Counter[Order]
) -> DateReading:
    meanings = possible_meanings(match)
    if not meanings:
        return DateReading(cell, None)
    if len(meanings) == 1:
        order, value = next(iter(meanings.items()))
        return DateReading(cell, value, how=f"{order}, the only way to read it")
    day_first = meanings[Order.DAY_FIRST]
    month_first = meanings[Order.MONTH_FIRST]
    if day_first == month_first:
        return DateReading(cell, day_first, how="the same day first or month first")
    doubt = why_not_learned(clear_dates, SYMBOL_NAMES[match[2]])
    if doubt:
        choices = f"{in_words(day_first)} or {in_words(month_first)}"
        problem = f"{match[0]} could be {choices}. {doubt}"
        return DateReading(cell, None, problem=problem)
    order, count = clear_dates.most_common(1)[0]
    return DateReading(cell, meanings[order], how=f"{order}, {LEARNED} {count} dates")


def why_not_learned(clear_dates: Counter[Order], symbols: str) -> str | None:
    if len(clear_dates) > 1:
        counts = ", ".join(f"{clear_dates[order]} {order}" for order in Order)
        return f"Clear dates with {symbols} disagree: {counts}"
    total = clear_dates.total()
    if total < CLEAR_DATES_NEEDED:
        noun = "date" if total == 1 else "dates"
        return (
            f"The file has {total} clear {noun} with {symbols}, "
            f"and {CLEAR_DATES_NEEDED} are needed"
        )
    return None


def possible_meanings(match: re.Match[str]) -> dict[Order, date]:
    """The real dates that "a-b-year" can mean: none, one or two."""
    first, second, year = match[1], match[3], match[4]
    readings = {
        Order.DAY_FIRST: real_date(year, second, first),
        Order.MONTH_FIRST: real_date(year, first, second),
    }
    return {order: value for order, value in readings.items() if value}


def real_date(year: str, month: str, day: str) -> date | None:
    try:
        return date(int(year), int(month), int(day))
    except ValueError:
        return None


def in_words(value: date) -> str:
    return f"{value.day} {value:%b %Y}"
