"""New rows for a house that is already saved."""

from collections.abc import Sequence
from datetime import date
from decimal import Decimal
from typing import Any

import pytest
from helpers import GOOD_ROW, IMPORT_DATE, to_csv
from sqlalchemy import Engine, Row, insert, select, update

from app.importing import import_csv
from app.rules.merge import Question, Rule
from app.tables import Change, Import, Property, RawRow, Review


def send(database: Engine, *changes: dict[str, str]) -> Row[Any]:
    rows = [{**GOOD_ROW, **change} for change in changes]
    import_id = import_csv(database, "file.csv", to_csv(rows), IMPORT_DATE)
    with database.connect() as connection:
        return connection.execute(select(Import).where(Import.id == import_id)).one()


def houses(database: Engine) -> Sequence[Row[Any]]:
    with database.connect() as connection:
        return connection.execute(
            select(Property).order_by(Property.building_number)
        ).all()


def the_house(database: Engine) -> Row[Any]:
    [house] = houses(database)
    return house


def reviews(database: Engine) -> Sequence[Row[Any]]:
    with database.connect() as connection:
        return connection.execute(select(Review).order_by(Review.id)).all()


def raw_row(database: Engine, name: str) -> Row[Any]:
    with database.connect() as connection:
        return connection.execute(select(RawRow).where(RawRow.name == name)).one()


def history(database: Engine, field: str) -> Sequence[Row[Any]]:
    with database.connect() as connection:
        return connection.execute(
            select(Change).where(Change.field == field).order_by(Change.id)
        ).all()


def change_house(database: Engine, **values: object) -> None:
    with database.begin() as connection:
        connection.execute(update(Property).values(**values))


def add_second_building(database: Engine, **values: object) -> None:
    with database.begin() as connection:
        connection.execute(
            insert(Property).values(
                street="12 Oak St",
                city="Dallas",
                state="TX",
                building_number=2,
                status="has gaps",
                **values,
            )
        )


# A new row, from another source so it isn't a known one.
NEW = {"record_id": "NEW", "source": "Legacy"}


# 1. Only a believable value fills a blank or closes a review


def test_a_believable_value_fills_a_blank(database: Engine) -> None:
    send(database, {"zip": ""})
    assert the_house(database).status == "has gaps"

    saved = send(database, NEW)

    house = the_house(database)
    assert (house.zip, house.status) == ("75236", "complete")
    assert (saved.houses_added, saved.rows_merged, saved.rows_waiting) == (0, 1, 0)
    assert {
        "rule": "filled from another row for the same house",
        "column": "zip",
        "count": 1,
    } in saved.details["fixes"]


def test_a_believable_price_closes_the_review(database: Engine) -> None:
    send(database, {"list_price": "12"})
    send(database, NEW)

    house = the_house(database)
    assert (house.list_price, house.status) == (Decimal(200_000), "complete")
    [review] = reviews(database)
    assert review.decision == Rule.CLOSED_LATER
    assert (review.decided_value, review.decided_by) == ("200000", None)
    assert review.decided_at is not None
    # The value that answered it is part of the evidence.
    assert [option["value"] for option in review.options] == ["12", "200000"]


@pytest.mark.parametrize(
    ("price", "level"), [("13", "impossible"), ("40000", "suspicious")]
)
def test_any_other_price_leaves_the_review_open(
    database: Engine, price: str, level: str
) -> None:
    send(database, {"list_price": "12"})
    send(database, {**NEW, "list_price": price})

    house = the_house(database)
    assert (house.list_price, house.status) == (None, "waiting for review")
    [review] = reviews(database)
    assert (review.decision, review.suggested_value) == (None, None)
    assert (review.options[1]["value"], review.options[1]["level"]) == (price, level)
    assert review.options[1]["raw_row_id"] == raw_row(database, "NEW").id
    assert history(database, "list_price") == []


def test_a_blank_adds_nothing_to_a_review(database: Engine) -> None:
    send(database, {"list_price": "12"})
    before = reviews(database)
    send(database, {**NEW, "list_price": ""})
    assert reviews(database) == before


def test_a_believable_price_does_not_overrule_a_suspicious_one(
    database: Engine,
) -> None:
    send(database, {"list_price": "40000"})
    send(database, NEW)
    # The same as when both are in one file (decision 9).
    [review] = reviews(database)
    assert (review.decision, review.suggested_value) == (None, "200000")


# 2. An open question gets the new value, not a second question


def test_a_new_price_joins_the_open_question(database: Engine) -> None:
    send(
        database,
        {"record_id": "A"},
        {"record_id": "B", "source": "Manual Entry", "list_price": "210000"},
    )
    [before] = reviews(database)
    assert before.suggested_value == "200000"

    send(database, {**NEW, "list_price": "210000"})

    [review] = reviews(database)
    assert (review.id, review.decision) == (before.id, None)
    assert [option["name"] for option in review.options] == ["A", "B", "NEW"]
    assert review.suggested_value == "210000"
    assert review.suggestion_reason == "$210,000 is in 2 of 3 rows"
    assert "NEW" in review.reason
    assert the_house(database).list_price is None


# 3. Different values for one blank


@pytest.mark.parametrize(
    ("field", "first", "second"),
    [
        ("list_price", "200000", "210000"),
        ("sqft", "1500", "1600"),
        ("beds", "3", "4"),
        ("baths", "2", "2.5"),
    ],
)
def test_two_new_values_for_one_blank_go_to_a_person(
    database: Engine, field: str, first: str, second: str
) -> None:
    send(database, {field: ""})
    send(database, {**NEW, field: first}, {**NEW, "record_id": "NEW2", field: second})

    house = the_house(database)
    assert (getattr(house, field), house.status) == (None, "waiting for review")
    [review] = reviews(database)
    assert (review.field, review.decision) == (field, None)
    # A blank price or size was already in question, so its row is listed too.
    assert [o["value"] for o in review.options if o["value"]] == [first, second]
    assert history(database, field) == []

    # A later value for the same field joins that question.
    send(database, {**NEW, "record_id": "NEW3", "source": "Zillow", field: second})
    [review] = reviews(database)
    values = [o["value"] for o in review.options if o["value"]]
    assert (values, review.suggested_value) == ([first, second, second], second)


def test_two_new_zips_for_a_blank_leave_it_blank(database: Engine) -> None:
    send(database, {"zip": ""})
    saved = send(database, NEW, {**NEW, "record_id": "NEW2", "zip": "75224"})

    house = the_house(database)
    assert (house.zip, house.status) == (None, "has gaps")
    assert reviews(database) == []
    [line] = history(database, "zip")
    assert (line.from_value, line.to_value) == ("75236 (NEW), 75224 (NEW2)", None)
    assert line.rule == Rule.ZIPS_DIFFER
    # Leaving a value blank is not a fix.
    assert "zip" not in {fix["column"] for fix in saved.details["fixes"]}

    # Nothing in a later file can settle it either.
    send(database, {**NEW, "record_id": "NEW3", "source": "Zillow"})
    assert the_house(database).zip is None


@pytest.mark.parametrize(
    "field", ["arv_estimate", "repair_estimate", "rent_estimate_monthly"]
)
@pytest.mark.parametrize(
    ("sources", "values", "best", "rule"),
    [
        (("Legacy", "Zillow", "Redfin"), (7000, 8000, 8000), 8000, Rule.MOST_COMMON),
        (("Legacy", "Manual Entry"), (7000, 8000), 8000, Rule.SOURCE_ORDER),
    ],
)
def test_different_estimates_for_a_blank_follow_the_usual_order(
    database: Engine,
    field: str,
    sources: tuple[str, ...],
    values: tuple[int, ...],
    best: int,
    rule: Rule,
) -> None:
    send(database, {field: ""})
    pairs = zip(sources, values, strict=True)
    rows = [{"source": source, field: str(value)} for source, value in pairs]
    saved = send(database, *rows)

    house = the_house(database)
    assert (getattr(house, field), house.status) == (best, "complete")
    assert reviews(database) == []
    [line] = history(database, field)
    assert (line.to_value, line.rule) == (str(best), rule)
    assert {
        "rule": "different estimates settled",
        "column": field,
        "count": 1,
    } in saved.details["fixes"]


def test_two_new_rows_that_agree_fill_the_blank(database: Engine) -> None:
    send(database, {"beds": ""})
    send(database, NEW, {**NEW, "source": "Zillow"})
    assert (the_house(database).beds, reviews(database)) == (3, [])


# 4. A row that may be another house


def test_a_waiting_row_fills_and_closes_nothing(database: Engine) -> None:
    send(database, {"zip": "", "list_price": "12"})
    before = the_house(database)

    saved = send(database, {**NEW, "year_built": "2019", "listed_date": "2026-12-01"})

    assert the_house(database) == before
    price, same_house = reviews(database)
    assert (price.decision, len(price.options)) == (None, 1)
    assert (same_house.question, same_house.decision) == (Question.SAME_HOUSE, None)
    assert "1995 (Saved house), 2019 (NEW)" in same_house.reason
    assert raw_row(database, "NEW").result == "waiting"
    assert (saved.houses_added, saved.rows_merged, saved.rows_waiting) == (0, 0, 1)
    assert history(database, "zip") == []


def test_a_settled_house_stays_settled_while_a_row_waits(database: Engine) -> None:
    send(database, {})
    before = the_house(database)
    send(database, {**NEW, "lot_sqft": "9000"})
    assert the_house(database) == before
    assert before.status == "complete"


def test_later_rows_join_the_open_same_house_question(database: Engine) -> None:
    send(
        database,
        {"record_id": "A"},
        {"record_id": "B", "source": "Manual Entry", "year_built": "2019"},
    )
    unclear = {"year_built": "", "lot_sqft": "", "property_type": ""}
    saved = send(database, NEW, {**NEW, "record_id": "NEW2", **unclear})

    [review] = reviews(database)
    names = {option["name"] for option in review.options}
    assert names == {"A", "B", "NEW", "NEW2"}
    assert review.decision is None
    assert (saved.rows_waiting, saved.rows_merged) == (2, 0)
    assert (the_house(database).zip, the_house(database).status) == (
        None,
        "waiting for review",
    )


@pytest.mark.parametrize(
    ("field", "other"),
    [("year_built", "2019"), ("lot_sqft", "9000"), ("property_type", "Townhouse")],
)
def test_new_rows_that_may_be_two_buildings_wait(
    database: Engine, field: str, other: str
) -> None:
    send(database, {field: "", "zip": ""})
    send(database, NEW, {**NEW, "record_id": "NEW2", field: other})
    [review] = reviews(database)
    assert (review.question, review.field) == (Question.SAME_HOUSE, None)
    house = the_house(database)
    assert (getattr(house, field), house.zip) == (None, None)


def test_a_row_that_fits_the_saved_house_is_not_held_up(database: Engine) -> None:
    send(database, {"zip": ""})
    send(database, {**NEW, "year_built": "2019"})
    send(database, {**NEW, "record_id": "FITS", "source": "Zillow"})
    assert raw_row(database, "FITS").result == "used"
    assert the_house(database).zip == "75236"


def test_a_row_that_does_not_answer_the_open_question_waits(
    database: Engine,
) -> None:
    send(database, {"zip": ""})
    send(database, {**NEW, "year_built": "2019"})
    # The same lot size and type as the house, but the question is the year.
    send(database, {**NEW, "record_id": "NO YEAR", "year_built": ""})
    assert raw_row(database, "NO YEAR").result == "waiting"
    assert the_house(database).zip is None
    [review] = reviews(database)
    assert "NO YEAR" in {option["name"] for option in review.options}


# 5. Two buildings at one address


def test_a_building_we_know_too_little_about_is_not_ruled_out(
    database: Engine,
) -> None:
    send(database, {"zip": ""})
    add_second_building(database, year_built=2019)
    # It fits building 1, but building 2 could have the same lot size.
    send(database, {**NEW, "year_built": ""})
    assert raw_row(database, "NEW").result == "waiting"
    assert [house.zip for house in houses(database)] == [None, None]


def test_a_row_finds_its_building(database: Engine) -> None:
    send(database, {"zip": ""})
    add_second_building(database, year_built=2019, lot_sqft=6000)

    send(database, {**NEW, "year_built": "2019"})

    first, second = houses(database)
    assert (first.zip, second.zip) == (None, "75236")
    assert raw_row(database, "NEW").property_id == second.id
    assert reviews(database) == []


@pytest.mark.parametrize(
    "unclear",
    [
        {"year_built": "", "property_type": ""},
        {"year_built": "2005"},
        {"year_built": "", "lot_sqft": "", "property_type": ""},
    ],
    ids=["fits both", "fits neither", "says nothing"],
)
def test_an_unclear_building_goes_to_a_person(
    database: Engine, unclear: dict[str, str]
) -> None:
    send(database, {"zip": ""})
    add_second_building(database, year_built=2019, lot_sqft=6000)

    send(database, {**NEW, **unclear})

    assert [house.zip for house in houses(database)] == [None, None]
    [review] = reviews(database)
    assert review.question == Question.SAME_HOUSE
    assert review.reason == (
        "2 buildings are saved at this address, and it isn't clear which one NEW "
        "belongs to"
    )
    names = {option["name"] for option in review.options}
    assert names == {"Building 1", "Building 2", "NEW"}
    assert raw_row(database, "NEW").result == "waiting"


# 6. A rejected house


def test_a_rejected_house_stays_rejected(database: Engine) -> None:
    send(database, {"zip": ""})
    change_house(database, status="rejected")
    before = the_house(database)

    saved = send(database, {**NEW, "list_price": "300000"})

    assert the_house(database) == before
    assert reviews(database) == []
    assert (saved.rows_merged, saved.houses_added) == (1, 0)
    assert history(database, "zip") == []


def test_a_different_building_at_a_rejected_address_is_asked_about(
    database: Engine,
) -> None:
    send(database, {})
    change_house(database, status="rejected")
    send(database, {**NEW, "year_built": "2019"})
    assert the_house(database).status == "rejected"
    [review] = reviews(database)
    assert review.question == Question.SAME_HOUSE


# 7. History


def test_a_fill_says_which_row_and_rule_did_it(database: Engine) -> None:
    send(database, {"zip": ""})
    send(database, NEW)
    [line] = history(database, "zip")
    assert (line.from_value, line.to_value) == (None, "75236")
    assert (line.rule, line.person) == ("filled by a later file", None)
    assert line.raw_row_id == raw_row(database, "NEW").id
    assert line.reason == "Taken from NEW. The saved value was blank"


def test_a_closed_review_says_which_row_and_rule_did_it(database: Engine) -> None:
    send(database, {"record_id": "A", "list_price": "12"})
    send(database, NEW)
    [line] = history(database, "list_price")
    assert (line.from_value, line.to_value) == ("12", "200000")
    assert (line.rule, line.person) == ("review closed by a later file", None)
    assert line.raw_row_id == raw_row(database, "NEW").id
    assert line.reason.startswith("Taken from NEW. It answers the open review: ")


# Saved values (decisions 9 and 16)


def test_a_different_value_is_counted_but_the_saved_one_stays(
    database: Engine,
) -> None:
    send(database, {})
    saved = send(database, {**NEW, "list_price": "210000", "beds": "4", "sqft": "9"})
    house = the_house(database)
    assert (house.list_price, house.beds, house.sqft) == (200_000, 3, 1500)
    # The impossible size doesn't question the good one.
    assert saved.details["differs_from_saved"] == 2
    assert reviews(database) == []


def test_a_newer_listing_replaces_all_three_fields(database: Engine) -> None:
    send(database, {})
    newer = {"listed_date": "2026-06-01", "status": "Sold", "days_listed": "2"}
    send(database, {**NEW, **newer})
    house = the_house(database)
    assert (house.listed_date, house.listing_status) == (date(2026, 6, 1), "Sold")
    assert house.days_listed == 2
    [line] = history(database, "listed_date")
    assert (line.from_value, line.to_value) == ("2026-05-01", "2026-06-01")
    assert (line.rule, line.raw_row_id) == (
        Rule.LATEST_DATE,
        raw_row(database, "NEW").id,
    )


@pytest.mark.parametrize("listed", ["2026-04-01", "2026-05-01", ""])
def test_any_other_listing_changes_nothing(database: Engine, listed: str) -> None:
    send(database, {})
    before = the_house(database)
    send(database, {**NEW, "listed_date": listed, "status": "Sold"})
    assert the_house(database) == before


def test_a_zip_left_blank_because_rows_differ_is_not_filled(database: Engine) -> None:
    send(database, {"zip": "75224"}, {"zip": "75230"})
    saved = send(database, {**NEW, "zip": "75224"})
    # Decision 9: a wrong ZIP is worse than a blank one.
    assert the_house(database).zip is None
    assert saved.details["differs_from_saved"] == 1


def test_the_report_describes_the_house_after_the_import(database: Engine) -> None:
    send(database, {"zip": "", "list_price": "12"})
    saved = send(database, {**NEW, "beds": ""})
    problems = {item["field"]: item for item in saved.details["problems"]}
    # The new row has no beds, but the house does.
    assert (problems["beds"]["before"], problems["beds"]["after"]) == (1, 0)
    assert problems["list_price"]["after"] == problems["zip"]["after"] == 0
    assert (saved.details["complete"], saved.details["waiting_for_review"]) == (1, 0)
