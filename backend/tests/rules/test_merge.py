import random
from datetime import date
from decimal import Decimal

import pytest
from helpers import clean, make_rows, read_file

from app.rules.merge import (
    House,
    Question,
    Review,
    Rule,
    group_by_house,
    merge_house,
)
from app.rules.rows import CleanRow, Field

PARTNER = {"source": "Partner Feed"}
AGENT = {"source": "agent spreadsheet"}
COUNTY = {"source": "county_records"}
LEGACY = {"source": "LEGACY"}


def merge(*changes: dict[str, str]) -> House:
    return merge_house(make_rows(*changes))


def only_review(house: House) -> Review:
    [review] = house.reviews
    return review


def real_houses(cells: list[dict[str, str]]) -> dict[str, House]:
    groups = group_by_house(clean(cells))
    return {
        f"{key.street}, {key.city}, {key.state}": merge_house(rows)
        for key, rows in groups.items()
    }


@pytest.fixture(scope="module")
def messy() -> list[dict[str, str]]:
    return read_file("messy-properties.csv")


# Agreeing and filling gaps


def test_agreeing_rows_need_no_history_for_facts() -> None:
    house = merge(PARTNER, COUNTY)
    beds = house.values[Field.BEDS]
    assert beds.value == 3
    assert (beds.rule, beds.row) == (Rule.ROWS_AGREE, "R2")
    assert house.reviews == ()


def test_r0094_gets_its_zip_from_a_named_row(messy: list[dict[str, str]]) -> None:
    house = real_houses(messy)["2881 Sycamore St, Atlanta, GA"]
    zip_code = house.values[Field.ZIP]
    assert zip_code.value == "30346"
    assert zip_code.rule == Rule.GAP_FILLED
    assert zip_code.row == "R0037"
    assert zip_code.reason == "Taken from R0037. Not usable: R0094 (blank)"
    assert zip_code in house.history


def test_impossible_value_never_questions_a_good_one() -> None:
    house = merge({"list_price": "12"}, {"list_price": "200000"})
    price = house.values[Field.LIST_PRICE]
    assert house.reviews == ()
    assert (price.value, price.row) == (Decimal(200000), "R2")
    # It is ignored, but not silently.
    assert price in house.history
    assert "R1 (Price $12 is below the $5,000 minimum)" in price.reason


@pytest.mark.parametrize("field", ["beds", "baths", "zip"])
def test_small_gap_is_marked_and_not_reviewed(field: str) -> None:
    house = merge({field: ""}, {field: ""})
    value = house.values[Field(field)]
    assert (value.value, value.rule) == (None, Rule.NO_VALUE)
    assert house.reviews == ()


# Reviews


@pytest.mark.parametrize("field", ["list_price", "sqft"])
def test_no_usable_price_or_sqft_needs_a_person(field: str) -> None:
    house = merge({field: ""}, {field: "120"})
    review = only_review(house)
    assert (review.question, review.field) == (Question.WHICH_VALUE, Field(field))
    assert review.suggestion is None
    assert [cell.original for cell in review.cells] == ["", "120"]
    assert house.values[Field(field)].rule == Rule.WAITING


@pytest.mark.parametrize(
    ("field", "one", "other"),
    [
        ("beds", "3", "4"),
        ("baths", "2", "2.5"),
        ("sqft", "1500", "1600"),
        ("list_price", "200000", "210000"),
    ],
)
def test_disagreeing_values_need_a_person(field: str, one: str, other: str) -> None:
    house = merge({field: one}, {field: other}, {field: other})
    review = only_review(house)
    assert review.field == Field(field)
    assert review.suggestion is not None
    assert review.suggestion.value == Decimal(other)
    assert review.suggestion.rule == Rule.MOST_COMMON
    assert house.values[Field(field)].value is None


def test_price_tie_uses_the_price_source_order() -> None:
    house = merge(
        {**COUNTY, "list_price": "210000"}, {**LEGACY, "list_price": "200000"}
    )
    suggestion = only_review(house).suggestion
    assert suggestion is not None
    assert (suggestion.value, suggestion.row) == (Decimal(200000), "R2")
    assert suggestion.rule == Rule.SOURCE_ORDER
    assert suggestion.reason == (
        "$210,000 and $200,000 are equally common. "
        "Legacy comes before County Records for this field"
    )


def test_fact_tie_uses_the_fact_source_order() -> None:
    house = merge({**LEGACY, "beds": "3"}, {**COUNTY, "beds": "4"})
    suggestion = only_review(house).suggestion
    assert suggestion is not None
    assert suggestion.value == 4


def test_unknown_source_ranks_last() -> None:
    house = merge(
        {"source": "Zillow", "list_price": "210000"},
        {**COUNTY, "list_price": "200000"},
    )
    suggestion = only_review(house).suggestion
    assert suggestion is not None
    assert suggestion.value == Decimal(200000)


def test_tie_within_one_source_uses_the_earliest_row() -> None:
    house = merge({"list_price": "210000"}, {"list_price": "200000"})
    suggestion = only_review(house).suggestion
    assert suggestion is not None
    assert (suggestion.value, suggestion.row) == (Decimal(210000), "R1")
    assert suggestion.rule == Rule.FILE_ORDER


def test_suspicious_price_is_shown_but_the_fine_one_is_suggested() -> None:
    house = merge(
        {"list_price": "50000"}, {"list_price": "50000"}, {"list_price": "200000"}
    )
    review = only_review(house)
    assert review.suggestion is not None
    assert review.suggestion.value == Decimal(200000)
    assert [cell.value for cell in review.cells] == [50000, 50000, 200000]
    assert "R1 (Price $50,000 is under 30% of the $250,000 ARV)" in review.reason


def test_suspicious_price_alone_has_no_suggestion() -> None:
    review = only_review(merge({"list_price": "50000"}))
    assert review.suggestion is None


# Is this the same house?


@pytest.mark.parametrize(
    ("field", "one", "other"),
    [
        ("year_built", "1995", "2019"),
        ("lot_sqft", "6000", "7000"),
        ("property_type", "Duplex", "Townhouse"),
    ],
)
def test_different_building_facts_ask_if_it_is_one_house(
    field: str, one: str, other: str
) -> None:
    # Price and ZIP differ too, but only one question is asked first.
    house = merge(
        {field: one, "list_price": "200000", "zip": ""},
        {field: other, "list_price": "210000"},
    )
    review = only_review(house)
    assert review.question == Question.SAME_HOUSE
    assert review.suggestion is None
    assert [cell.original for cell in review.cells] == [one, other]
    # Nothing is shared between the rows until a person answers.
    assert {value.rule for value in house.values.values()} == {Rule.WAITING}
    assert {value.value for value in house.values.values()} == {None}


def test_year_built_conflict_names_both_values() -> None:
    review = only_review(merge({"year_built": "1995"}, {"year_built": "2019"}))
    assert review.reason == "Year built differs: 1995 (R1), 2019 (R2)"


def test_blank_building_fact_does_not_clash() -> None:
    house = merge({"year_built": ""}, {"year_built": "1995"})
    assert house.reviews == ()
    assert house.values[Field.YEAR_BUILT].value == 1995


# Disagreements settled without a person


def test_different_zips_leave_a_blank_with_every_value_in_history() -> None:
    house = merge({"zip": "75236"}, {"zip": "75224"}, {"zip": "75236"})
    zip_code = house.values[Field.ZIP]
    assert zip_code.value is None
    assert zip_code.row is None
    assert zip_code.rule == Rule.ZIPS_DIFFER
    assert zip_code.reason == (
        "ZIPs differ: 75236 (R1), 75224 (R2), 75236 (R3). "
        "A wrong ZIP is worse than a blank one"
    )
    assert zip_code in house.history
    assert [cell.original for cell in zip_code.cells] == ["75236", "75224", "75236"]
    assert house.reviews == ()


@pytest.mark.parametrize(
    ("field", "shown"),
    [
        ("arv_estimate", ("$250,000", "$260,000")),
        ("repair_estimate", ("$250,000", "$260,000")),
        ("rent_estimate_monthly", ("$250,000", "$260,000")),
    ],
)
def test_different_estimates_use_the_most_common_and_keep_the_rest(
    field: str, shown: tuple[str, str]
) -> None:
    house = merge({field: "250000"}, {field: "260000"}, {field: "260000"})
    estimate = house.values[Field(field)]
    assert (estimate.value, estimate.row) == (Decimal(260000), "R2")
    assert estimate.rule == Rule.MOST_COMMON
    assert estimate.reason == f"{shown[1]} is in 2 of 3 rows"
    assert estimate in house.history
    assert [cell.value for cell in estimate.cells] == [250000, 260000, 260000]
    assert house.reviews == ()


def test_estimate_tie_uses_source_order() -> None:
    house = merge(
        {**COUNTY, "arv_estimate": "250000"}, {**AGENT, "arv_estimate": "260000"}
    )
    arv = house.values[Field.ARV]
    assert (arv.value, arv.rule) == (Decimal(260000), Rule.SOURCE_ORDER)
    assert arv in house.history


# Listed date, status and days listed


def test_listing_fields_come_from_the_latest_row() -> None:
    house = merge(
        {"listed_date": "2026-05-01", "status": "New", "days_listed": "1"},
        {"listed_date": "2026-06-01", "status": "Pending", "days_listed": "32"},
    )
    listing = [
        house.values[field]
        for field in (Field.LISTED_DATE, Field.STATUS, Field.DAYS_LISTED)
    ]
    assert [value.value for value in listing] == [date(2026, 6, 1), "Pending", 32]
    assert {value.row for value in listing} == {"R2"}
    assert {value.rule for value in listing} == {Rule.LATEST_DATE}


def test_blank_status_in_the_latest_row_is_not_borrowed() -> None:
    # An older status next to a newer date would describe two moments.
    house = merge(
        {"listed_date": "2026-05-01", "status": "New"},
        {"listed_date": "2026-06-01", "status": ""},
    )
    status = house.values[Field.STATUS]
    assert (status.value, status.row) == (None, "R2")


def test_future_date_cannot_be_the_latest() -> None:
    house = merge({"listed_date": "2026-05-01"}, {"listed_date": "2026-12-25"})
    assert house.values[Field.LISTED_DATE].value == date(2026, 5, 1)


@pytest.mark.parametrize("listed_date", ["2026-05-01", ""])
def test_same_or_no_date_uses_source_order(listed_date: str) -> None:
    same = {"listed_date": listed_date}
    house = merge(
        {**COUNTY, **same, "status": "New"}, {**PARTNER, **same, "status": "Pending"}
    )
    status = house.values[Field.STATUS]
    assert (status.value, status.rule) == ("Pending", Rule.SOURCE_ORDER)


def test_same_date_and_source_uses_the_earliest_row() -> None:
    house = merge({"status": "New"}, {"status": "Pending"})
    status = house.values[Field.STATUS]
    assert (status.value, status.rule) == ("New", Rule.FILE_ORDER)


# The whole real file


def test_every_value_names_its_row_and_rule(messy: list[dict[str, str]]) -> None:
    rows = {row.origin.name: row for row in clean(messy)}
    houses = real_houses(messy)
    assert len(houses) == 120
    for house in houses.values():
        assert set(house.values) == set(Field)
        for field, value in house.values.items():
            assert value.rule
            assert value.reason
            if value.value is None:
                continue
            assert value.row is not None
            assert rows[value.row].cells[field].value == value.value


def test_row_order_does_not_change_a_house() -> None:
    changes = [
        {**COUNTY, "list_price": "210000", "zip": "", "beds": ""},
        {**LEGACY, "list_price": "200000", "zip": "75236", "arv_estimate": "260000"},
        {**AGENT, "list_price": "12", "zip": "75236", "sqft": "400"},
    ]
    rows = make_rows(*changes)
    expected = merge_house(rows)
    assert len(expected.reviews) == 2
    for seed in range(20):
        shuffled: list[CleanRow] = random.Random(seed).sample(rows, len(rows))
        assert merge_house(shuffled) == expected


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_shuffled_file_gives_the_same_houses(
    messy: list[dict[str, str]], seed: int
) -> None:
    before = real_houses(messy)
    after = real_houses(random.Random(seed).sample(messy, len(messy)))
    assert before.keys() == after.keys()
    for name, house in before.items():
        other = after[name]
        for field, value in house.values.items():
            assert (other.values[field].value, other.values[field].rule) == (
                value.value,
                value.rule,
            )
            # Only two rows from one source can swap, as file order decides then.
            sources = {cell.origin.name: cell.origin.source for cell in value.cells} | {
                None: None
            }
            assert sources[value.row] == sources[other.values[field].row]
        assert [(r.question, r.field) for r in house.reviews] == [
            (r.question, r.field) for r in other.reviews
        ]
        assert [r.suggestion and r.suggestion.value for r in house.reviews] == [
            r.suggestion and r.suggestion.value for r in other.reviews
        ]


# The challenge's clean file as an answer key

ANSWER_FIELDS = [
    Field.ZIP,
    Field.BEDS,
    Field.BATHS,
    Field.SQFT,
    Field.LOT_SQFT,
    Field.YEAR_BUILT,
    Field.LIST_PRICE,
]
PRICE_CONFLICTS = {
    "5244 Sycamore St, Kansas City, MO": Decimal(218000),
    "7562 Magnolia Blvd, Atlanta, GA": Decimal(106000),
    "4347 Ash Ave, Indianapolis, IN": Decimal(322000),
}


def test_repeated_houses_match_the_answer_key(messy: list[dict[str, str]]) -> None:
    answers = {
        f"{row['address']}, {row['city']}, {row['state']}": row
        for row in read_file("properties.csv")
    }
    repeated = {
        name: house for name, house in real_houses(messy).items() if len(house.rows) > 1
    }
    assert len(answers) == 30
    # The names are the tidied addresses, so this compares every address.
    assert repeated.keys() == answers.keys()

    differences = []
    for name, house in repeated.items():
        for field in ANSWER_FIELDS:
            expected = answers[name][field.value]
            actual = house.values[field].value
            right = expected if field == Field.ZIP else Decimal(expected)
            if actual != right:
                differences.append((name, field))
    assert sorted(differences) == sorted(
        (name, Field.LIST_PRICE) for name in PRICE_CONFLICTS
    )


def test_price_conflicts_suggest_the_answer_key(messy: list[dict[str, str]]) -> None:
    answers = {
        f"{row['address']}, {row['city']}, {row['state']}": Decimal(row["list_price"])
        for row in read_file("properties.csv")
    }
    suggestions = {}
    for name, house in real_houses(messy).items():
        if len(house.rows) == 1:
            continue
        for review in house.reviews:
            assert review.field == Field.LIST_PRICE
            assert review.suggestion is not None
            suggestions[name] = review.suggestion.value
    assert suggestions == PRICE_CONFLICTS
    assert all(answers[name] == price for name, price in suggestions.items())
