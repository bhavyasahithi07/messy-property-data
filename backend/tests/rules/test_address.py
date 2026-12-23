import pytest

from app.rules.address import (
    Address,
    City,
    HouseKey,
    house_key,
    read_address,
    read_city,
)
from app.rules.format import Problem, Reading


def key(address: str, city: str = "Dallas", state: str = "TX") -> HouseKey:
    read = read_address(address).value
    town = read_city(city).value
    assert read is not None
    assert town is not None
    return house_key(read, town, state)


# Real rows from the messy file


def test_r0162_and_r0075_are_one_house() -> None:
    r0162 = key("5244 Sycamore Street", "Kansas City", "MO")
    r0075 = key("5244 Sycamore St", "Kansas Cty", "MO")
    assert r0162 == r0075


def test_the_three_p118_rows_are_three_houses() -> None:
    keys = {
        key("5085 Poplar Blvd", "ATLANTA", "GA"),
        key("3466 Willow Ct", "DALLAS", "TX"),
        key("894 Oak St", "HOUSTON", "TX"),
    }
    assert len(keys) == 3


# Street


@pytest.mark.parametrize(
    ("one", "other"),
    [
        ("12 OAK ST", "12 oak st"),
        ("12 Oak St.", "12  Oak Street"),
        ("12 O'Brien Ln", "12 OBrien Lane"),
        ("12 Oak Avenue", "12 Oak Ave"),
        ("12 St. Charles Avenue", "12 St Charles Ave"),
        ("12b Oak St", "12B Oak St"),
    ],
)
def test_same_street_written_differently_matches(one: str, other: str) -> None:
    assert key(one) == key(other)


def test_street_type_is_shortened_only_as_the_last_word() -> None:
    # "St" is Saint here, so it must not match a "Street Charles".
    assert key("12 St Charles Ave") != key("12 Street Charles Ave")
    assert key("12 St Charles Ave").street == "12 St Charles Ave"
    assert key("12 Court Street").street == "12 Court St"


def test_different_street_types_never_match() -> None:
    types = ["St", "Ave", "Dr", "Ct", "Ln", "Blvd", "Rd", "Pl", "Way", "Cir"]
    assert len({key(f"12 Oak {street_type}") for street_type in types}) == len(types)


@pytest.mark.parametrize(
    ("one", "other"),
    [("12 Oak St", "14 Oak St"), ("12-14 Oak St", "1214 Oak St")],
)
def test_different_house_numbers_do_not_match(one: str, other: str) -> None:
    assert key(one) != key(other)


# Direction


@pytest.mark.parametrize(
    ("one", "other"),
    [
        ("12 North Oak St", "12 N Oak St"),
        ("12 N. Oak St", "12 N Oak St"),
        ("12 Northeast Oak St", "12 NE Oak St"),
        ("12 Oak St North", "12 Oak St N"),
        ("12 Oak Street North", "12 Oak St N"),
    ],
)
def test_direction_first_or_last_is_shortened(one: str, other: str) -> None:
    assert key(one) == key(other)


@pytest.mark.parametrize(
    ("one", "other"),
    [
        ("12 East St", "12 E St"),
        ("12 East Street", "12 E Street"),
        ("12 North", "12 N"),
        # The street is North Avenue, and West is the direction.
        ("12 North Ave West", "12 N Ave West"),
        # Avenue E is a lettered street.
        ("12 Avenue East", "12 Avenue E"),
    ],
)
def test_direction_that_is_the_whole_name_is_kept(one: str, other: str) -> None:
    assert key(one) != key(other)


@pytest.mark.parametrize("other", ["12 Oak St", "12 S Oak St", "12 Oak St N"])
def test_direction_separates_streets(other: str) -> None:
    assert key("12 N Oak St") != key(other)


def test_direction_in_the_middle_is_kept() -> None:
    assert key("12 Old North Church Rd") != key("12 Old N Church Rd")


# Unit


@pytest.mark.parametrize(
    "address",
    [
        "12 Oak St # A",
        "12 Oak St #a",
        "12 Oak St, Unit #A",
        "12 Oak St Apt A",
        "12 Oak St Apt. A",
        "12 Oak St Apartment A",
        "12 Oak St Suite A",
        "12 Oak St - Ste A",
        "12 Oak Street Unit A",
    ],
)
def test_same_unit_written_differently_matches(address: str) -> None:
    assert key(address) == key("12 Oak St Unit A")


def test_different_units_do_not_match() -> None:
    assert key("12 Oak St Unit A") != key("12 Oak St # B")
    assert key("12 Oak St Unit 1-2") != key("12 Oak St Unit 12")
    assert key("12 Oak St Unit 1.5") != key("12 Oak St Unit 15")


def test_unit_does_not_match_the_address_without_one() -> None:
    assert key("12 Oak St Unit A") != key("12 Oak St")


def test_unit_word_can_be_a_street_name() -> None:
    assert key("12 Unit St").unit is None


# What is kept


def test_original_address_is_kept_beside_the_tidy_one() -> None:
    cell = " 5244  SYCAMORE Street, # a "
    assert read_address(cell) == Reading(
        Address(original=cell, street="5244 Sycamore St", unit="A")
    )


# Addresses that can't identify a house


@pytest.mark.parametrize("cell", ["Oak St", "42nd St", "1st Ave", "PO Box 12"])
def test_address_without_a_house_number_is_refused(cell: str) -> None:
    assert read_address(cell) == Reading(None, Problem.NO_HOUSE_NUMBER)


@pytest.mark.parametrize("cell", ["", "N/A"])
def test_blank_address_is_blank(cell: str) -> None:
    assert read_address(cell) == Reading(None, Problem.BLANK)


@pytest.mark.parametrize("cell", ["12", "12 -"])
def test_house_number_alone_is_unreadable(cell: str) -> None:
    assert read_address(cell) == Reading(None, Problem.UNREADABLE)


# City and state


@pytest.mark.parametrize(
    ("cell", "expected"),
    [
        ("Kansas Cty", "Kansas City"),
        ("KANSAS CITY ", "Kansas City"),
        ("Ft. Worth", "Fort Worth"),
        ("fort worth", "Fort Worth"),
    ],
)
def test_known_city_gets_its_proper_spelling(cell: str, expected: str) -> None:
    assert read_city(cell) == Reading(City(expected, recognised=True))


@pytest.mark.parametrize(
    "cell", ["Ca\u00f1on City", "CA\u00d1ON CITY", "Can\u0303on City"]
)
def test_accents_are_kept(cell: str) -> None:
    assert read_city(cell) == Reading(City("Ca\u00f1on City", recognised=False))


def test_name_without_the_accent_is_another_city() -> None:
    assert key("12 Oak St", "Ca\u00f1on City") != key("12 Oak St", "Canon City")


def test_unknown_city_is_tidied_and_marked() -> None:
    assert read_city(" st. LOUIS ") == Reading(City("St Louis", recognised=False))


@pytest.mark.parametrize(
    ("cell", "problem"),
    [("", Problem.BLANK), ("N/A", Problem.BLANK), ("???", Problem.UNREADABLE)],
)
def test_missing_city_has_a_reason(cell: str, problem: Problem) -> None:
    assert read_city(cell) == Reading(None, problem)


def test_same_city_name_in_another_state_does_not_match() -> None:
    assert key("12 Oak St", "Fort Worth", "TX") != key("12 Oak St", "Fort Worth", "GA")
