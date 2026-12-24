"""Judge a value typed by a person, with the same limits as a file."""

from dataclasses import dataclass
from decimal import Decimal

from app.rules.format import read_number
from app.rules.limits import (
    check_baths,
    check_beds,
    judge_price,
    judge_sqft,
)
from app.rules.rows import Field

# Far above any real value, and small enough for the database.
TOO_LARGE = Decimal(1_000_000_000)


class UnusableAnswer(ValueError):
    """No reason could make this value right. The message is for the person."""


@dataclass(frozen=True)
class Answer:
    value: Decimal
    # Why the value needs a written reason, or None when it is fine.
    concern: str | None


def judge_answer(field: Field, text: str, arv: Decimal | None) -> Answer:
    value = read_number(text).value
    if value is None:
        raise UnusableAnswer("Type a number, such as 250000.")
    if value < 0 or value >= TOO_LARGE:
        raise UnusableAnswer("Type a number from 0 up to 999,999,999.")
    if field == Field.BEDS and value != value.to_integral_value():
        raise UnusableAnswer("Beds must be a whole number.")
    return Answer(value, find_concern(field, value, arv))


def find_concern(field: Field, value: Decimal, arv: Decimal | None) -> str | None:
    match field:
        case Field.LIST_PRICE:
            return judge_price(value, arv).reason
        case Field.SQFT:
            return judge_sqft(value).reason
        case Field.BEDS:
            return check_beds(value)
        case Field.BATHS:
            return check_baths(value)
        case _:
            raise ValueError(f"Nobody is asked about {field}")
