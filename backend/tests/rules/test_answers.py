from decimal import Decimal

import pytest

from app.rules.answers import UnusableAnswer, judge_answer
from app.rules.rows import Field

ARV = Decimal(250_000)


@pytest.mark.parametrize(
    ("field", "text", "value"),
    [
        (Field.LIST_PRICE, "$200,000", 200_000),
        (Field.SQFT, "1,500 sqft", 1_500),
        (Field.BEDS, "0", 0),
        (Field.BATHS, "2.5", Decimal("2.5")),
    ],
)
def test_a_value_inside_the_limits_needs_no_reason(
    field: Field, text: str, value: Decimal
) -> None:
    answer = judge_answer(field, text, ARV)
    assert (answer.value, answer.concern) == (value, None)


@pytest.mark.parametrize(
    ("field", "text", "concern"),
    [
        (Field.LIST_PRICE, "12", "Price $12 is below the $5,000 minimum"),
        (Field.LIST_PRICE, "12000000", "Price $12,000,000 is at or above the"),
        (Field.LIST_PRICE, "20000", "Price $20,000 is under 30% of the $250,000 ARV"),
        (Field.SQFT, "45000", "Sqft 45,000 is above the 20,000 maximum"),
        (Field.BEDS, "25", "Beds 25 is above the 20 maximum"),
        (Field.BATHS, "2.3", "Baths 2.3 is not a whole or half number"),
    ],
)
def test_a_value_outside_the_limits_has_a_concern(
    field: Field, text: str, concern: str
) -> None:
    reason = judge_answer(field, text, ARV).concern
    assert reason is not None
    assert reason.startswith(concern)


@pytest.mark.parametrize(
    ("field", "text"),
    [
        (Field.LIST_PRICE, "call us"),
        (Field.LIST_PRICE, ""),
        (Field.LIST_PRICE, "-5"),
        (Field.LIST_PRICE, "1000000000"),
        (Field.BEDS, "2.5"),
    ],
)
def test_no_reason_can_save_a_value_that_makes_no_sense(
    field: Field, text: str
) -> None:
    with pytest.raises(UnusableAnswer):
        judge_answer(field, text, ARV)
