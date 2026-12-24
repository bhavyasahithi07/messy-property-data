from datetime import date
from decimal import Decimal

import pytest

from app.rules.format import read_number
from app.rules.limits import (
    Level,
    Verdict,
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

IMPORT_DATE = date(2026, 12, 23)
FINE = Verdict(Level.FINE)


def number(text: str) -> Decimal:
    return Decimal(text)


def impossible(reason: str) -> Verdict:
    return Verdict(Level.IMPOSSIBLE, reason)


def suspicious(reason: str) -> Verdict:
    return Verdict(Level.SUSPICIOUS, reason)


# Price


@pytest.mark.parametrize(
    ("price", "expected"),
    [
        ("12", impossible("Price $12 is below the $5,000 minimum")),
        ("4999", impossible("Price $4,999 is below the $5,000 minimum")),
        ("4999.99", impossible("Price $4,999.99 is below the $5,000 minimum")),
        ("5000", FINE),
        ("5001", FINE),
        ("9999998", FINE),
        (
            "9999999",
            impossible("Price $9,999,999 is at or above the $9,999,999 limit"),
        ),
        (
            "10000000",
            impossible("Price $10,000,000 is at or above the $9,999,999 limit"),
        ),
        ("0", impossible("Price $0 is below the $5,000 minimum")),
    ],
)
def test_price_limits(price: str, expected: Verdict) -> None:
    assert judge_price(number(price), arv=None) == expected


@pytest.mark.parametrize(
    ("price", "expected"),
    [
        ("59999", suspicious("Price $59,999 is under 30% of the $200,000 ARV")),
        ("60000", FINE),
        ("60001", FINE),
        ("299999", FINE),
        ("300000", FINE),
        ("300001", suspicious("Price $300,001 is over 150% of the $200,000 ARV")),
    ],
)
def test_price_compared_with_arv(price: str, expected: Verdict) -> None:
    assert judge_price(number(price), arv=number("200000")) == expected


@pytest.mark.parametrize("cell", ["-144000", "-$144,000.0"])
def test_negative_price_stays_negative_and_is_impossible(cell: str) -> None:
    price = read_number(cell).value
    assert price is not None
    assert price == number("-144000")
    assert judge_price(price, arv=number("213000")) == impossible(
        "Price -$144,000 is below the $5,000 minimum"
    )


# ARV


@pytest.mark.parametrize(
    ("arv", "expected"),
    [
        ("-200000", "ARV -$200,000 is below the $5,000 minimum"),
        ("0", "ARV $0 is below the $5,000 minimum"),
        ("4999", "ARV $4,999 is below the $5,000 minimum"),
        ("5000", None),
        ("5001", None),
        ("9999998", None),
        ("9999999", "ARV $9,999,999 is at or above the $9,999,999 limit"),
        ("10000000", "ARV $10,000,000 is at or above the $9,999,999 limit"),
    ],
)
def test_arv_has_the_same_limits_as_price(arv: str, expected: str | None) -> None:
    assert check_arv(number(arv)) == expected


@pytest.mark.parametrize("arv", [None, "0", "-200000", "4999", "9999999"])
def test_missing_or_impossible_arv_skips_the_comparison(arv: str | None) -> None:
    # Each of these would fail or call the price suspicious if it were used.
    assert judge_price(number("144000"), number(arv) if arv else None) == FINE


def test_smallest_possible_arv_is_compared() -> None:
    assert judge_price(number("144000"), number("5000")) == suspicious(
        "Price $144,000 is over 150% of the $5,000 ARV"
    )


# Sqft


@pytest.mark.parametrize(
    ("sqft", "expected"),
    [
        ("-120", impossible("Sqft -120 is below the 300 minimum")),
        ("299", impossible("Sqft 299 is below the 300 minimum")),
        ("300", suspicious("Sqft 300 is unusually small (300 to 500)")),
        ("301", suspicious("Sqft 301 is unusually small (300 to 500)")),
        ("499", suspicious("Sqft 499 is unusually small (300 to 500)")),
        ("500", suspicious("Sqft 500 is unusually small (300 to 500)")),
        ("501", FINE),
        ("9999", FINE),
        ("10000", suspicious("Sqft 10,000 is unusually large (10,000 to 20,000)")),
        ("10001", suspicious("Sqft 10,001 is unusually large (10,000 to 20,000)")),
        ("19999", suspicious("Sqft 19,999 is unusually large (10,000 to 20,000)")),
        ("20000", suspicious("Sqft 20,000 is unusually large (10,000 to 20,000)")),
        ("20001", impossible("Sqft 20,001 is above the 20,000 maximum")),
    ],
)
def test_sqft_limits(sqft: str, expected: Verdict) -> None:
    assert judge_sqft(number(sqft)) == expected


# Beds, baths and year built


@pytest.mark.parametrize(
    ("beds", "expected"),
    [
        ("-1", "Beds -1 is below the 0 minimum"),
        ("0", None),  # A studio.
        ("1", None),
        ("19", None),
        ("20", None),
        ("21", "Beds 21 is above the 20 maximum"),
        ("2.5", "Beds 2.5 is not a whole number"),
    ],
)
def test_beds_limits(beds: str, expected: str | None) -> None:
    assert check_beds(number(beds)) == expected


@pytest.mark.parametrize(
    ("baths", "expected"),
    [
        ("-0.5", "Baths -0.5 is below the 0 minimum"),
        ("0", None),
        ("0.5", None),
        ("2", None),
        ("2.5", None),
        ("19.5", None),
        ("20", None),
        ("20.5", "Baths 20.5 is above the 20 maximum"),
        ("2.3", "Baths 2.3 is not a whole or half number"),
        ("2.25", "Baths 2.25 is not a whole or half number"),
    ],
)
def test_baths_limits(baths: str, expected: str | None) -> None:
    assert check_baths(number(baths)) == expected


@pytest.mark.parametrize(
    ("year", "expected"),
    [
        ("1699", "Year built 1699 is below the 1700 minimum"),
        ("1700", None),
        ("1701", None),
        ("2026", None),
        ("2027", None),
        ("2028", "Year built 2028 is above the 2027 maximum"),
        ("1995.5", "Year built 1995.5 is not a whole number"),
    ],
)
def test_year_built_limits(year: str, expected: str | None) -> None:
    assert check_year_built(number(year), IMPORT_DATE) == expected


def test_very_long_number_gets_a_reason_not_a_crash() -> None:
    reason = check_beds(number("9" * 60))
    assert reason is not None
    assert reason.endswith("is above the 20 maximum")


# Fields where only negatives or zero are wrong


@pytest.mark.parametrize(
    ("value", "expected"),
    [("-1", "Days listed -1 is below the 0 minimum"), ("0", None), ("1", None)],
)
def test_days_listed_can_be_zero(value: str, expected: str | None) -> None:
    assert check_days_listed(number(value)) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [("-1", "Repairs -$1 is below the $0 minimum"), ("0", None), ("1", None)],
)
def test_repairs_can_be_zero(value: str, expected: str | None) -> None:
    assert check_repairs(number(value)) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("-1", "Rent -$1 is not above $0"),
        ("0", "Rent $0 is not above $0"),
        ("1", None),
    ],
)
def test_rent_must_be_above_zero(value: str, expected: str | None) -> None:
    assert check_rent(number(value)) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("-1", "Lot size -1 is not above 0"),
        ("0", "Lot size 0 is not above 0"),
        ("1", None),
    ],
)
def test_lot_size_must_be_above_zero(value: str, expected: str | None) -> None:
    assert check_lot_size(number(value)) == expected
