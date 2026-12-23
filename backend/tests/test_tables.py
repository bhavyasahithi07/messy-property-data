"""The database itself refuses data that breaks our rules."""

from datetime import date, datetime

import pytest
from sqlalchemy import Connection, insert, select, update
from sqlalchemy.exc import IntegrityError

from app.rules.merge import Question
from app.tables import Change, Import, Property, RawRow, Review

FILE_COUNTS = {
    "rows_arrived": 14,
    "houses_added": 9,
    "rows_merged": 2,
    "rows_waiting": 1,
    "rows_rejected": 2,
    "rows_known": 0,
}


def add_import(connection: Connection, **changes: object) -> int:
    values = {
        "file_name": "unseen.csv",
        "import_date": date(2026, 12, 23),
        "rows_blank": 1,
        "details": {},
        **FILE_COUNTS,
        **changes,
    }
    return connection.execute(
        insert(Import).values(values).returning(Import.id)
    ).scalar_one()


def add_house(connection: Connection, **changes: object) -> int:
    values = {
        "street": "12 Oak St",
        "city": "Dallas",
        "state": "TX",
        "status": "complete",
        **changes,
    }
    return connection.execute(
        insert(Property).values(values).returning(Property.id)
    ).scalar_one()


def add_row(connection: Connection, import_id: int, **changes: object) -> int:
    values = {
        "import_id": import_id,
        "row_number": 2,
        "name": "R0001",
        "original": {"city": "Dallas "},
        "fingerprint": "a",
        "result": "used",
        **changes,
    }
    return connection.execute(
        insert(RawRow).values(values).returning(RawRow.id)
    ).scalar_one()


def add_review(connection: Connection, house_id: int, **changes: object) -> int:
    values = {
        "property_id": house_id,
        "question": Question.WHICH_VALUE,
        "field": "list_price",
        "reason": "Rows disagree",
        "options": [],
        **changes,
    }
    return connection.execute(
        insert(Review).values(values).returning(Review.id)
    ).scalar_one()


def add_change(connection: Connection, house_id: int, **changes: object) -> int:
    values = {
        "property_id": house_id,
        "field": "zip",
        "to_value": "30383",
        "rule": "filled from another row",
        "reason": "Taken from R0170",
        **changes,
    }
    return connection.execute(
        insert(Change).values(values).returning(Change.id)
    ).scalar_one()


# imports


@pytest.mark.parametrize(
    "counts",
    [
        FILE_COUNTS,
        {**dict.fromkeys(FILE_COUNTS, 0), "rows_arrived": 187, "rows_known": 187},
        dict.fromkeys(FILE_COUNTS, 0),
    ],
    ids=["unseen file", "same file again", "nothing arrived"],
)
def test_counts_that_add_up_are_saved(
    connection: Connection, counts: dict[str, int]
) -> None:
    import_id = add_import(connection, **counts)
    saved = connection.execute(select(Import).where(Import.id == import_id)).one()
    assert {name: getattr(saved, name) for name in counts} == counts
    assert saved.imported_at.tzinfo is not None


@pytest.mark.parametrize("name", FILE_COUNTS)
def test_counts_that_do_not_add_up_are_refused(
    connection: Connection, name: str
) -> None:
    with pytest.raises(IntegrityError, match="imports_rows_add_up"):
        add_import(connection, **{name: FILE_COUNTS[name] + 1})


def test_a_negative_count_is_refused(connection: Connection) -> None:
    # These still add up to 14.
    with pytest.raises(IntegrityError, match="imports_counts_not_negative"):
        add_import(connection, rows_merged=-1, rows_waiting=4)


# raw_rows


def test_a_known_row_can_not_be_saved_twice(connection: Connection) -> None:
    house = add_house(connection)
    add_row(connection, add_import(connection), property_id=house)
    with pytest.raises(IntegrityError, match="raw_rows_fingerprint_key"):
        add_row(connection, add_import(connection), property_id=house)


def test_a_row_number_is_used_once_per_import(connection: Connection) -> None:
    house = add_house(connection)
    first, second = add_import(connection), add_import(connection)
    add_row(connection, first, property_id=house, fingerprint="a")
    add_row(connection, second, property_id=house, fingerprint="b")
    with pytest.raises(IntegrityError, match="raw_rows_import_id_row_number_key"):
        add_row(connection, first, property_id=house, fingerprint="c")


def test_a_rejected_row_has_a_reason_and_no_house(connection: Connection) -> None:
    add_row(connection, add_import(connection), result="rejected", reason="No street")


@pytest.mark.parametrize(
    ("result", "reason", "has_house"),
    [
        ("rejected", None, False),
        ("rejected", "No street", True),
        ("used", None, False),
        ("waiting", None, False),
    ],
)
def test_a_row_without_its_reason_or_house_is_refused(
    connection: Connection, result: str, reason: str | None, has_house: bool
) -> None:
    house = add_house(connection) if has_house else None
    import_id = add_import(connection)
    with pytest.raises(IntegrityError, match="raw_rows_rejected"):
        add_row(connection, import_id, result=result, reason=reason, property_id=house)


# properties


def test_one_house_per_address_even_without_a_unit(connection: Connection) -> None:
    add_house(connection)
    with pytest.raises(IntegrityError, match="properties_address_key"):
        add_house(connection)


@pytest.mark.parametrize(
    "difference",
    [{"unit": "A"}, {"city": "Houston"}, {"state": "OK"}, {"building_number": 2}],
)
def test_a_different_address_or_building_is_another_house(
    connection: Connection, difference: dict[str, object]
) -> None:
    assert add_house(connection) != add_house(connection, **difference)


# reviews


@pytest.mark.parametrize(
    "question",
    [{}, {"question": Question.SAME_HOUSE, "field": None}],
    ids=["which value", "same house"],
)
def test_one_open_review_per_house_and_field(
    connection: Connection, question: dict[str, object]
) -> None:
    house = add_house(connection)
    first = add_review(connection, house, **question)
    connection.execute(
        update(Review)
        .where(Review.id == first)
        .values(decision="approved", decided_at=datetime.fromisoformat("2026-12-23"))
    )
    # The first one is decided, so it no longer blocks a new question.
    add_review(connection, house, **question)
    with pytest.raises(IntegrityError, match="reviews_one_open"):
        add_review(connection, house, **question)


def test_other_fields_and_houses_can_have_open_reviews(connection: Connection) -> None:
    house = add_house(connection)
    add_review(connection, house)
    add_review(connection, house, field="sqft")
    add_review(connection, add_house(connection, unit="A"))


@pytest.mark.parametrize(
    ("changes", "rule"),
    [
        ({"field": None}, "reviews_field"),
        ({"question": Question.SAME_HOUSE}, "reviews_field"),
        ({"suggested_value": "106000"}, "reviews_suggestion"),
        ({"suggestion_reason": "In 2 of 3 rows"}, "reviews_suggestion"),
        ({"decision": "approved"}, "reviews_decided"),
    ],
)
def test_half_a_review_is_refused(
    connection: Connection, changes: dict[str, object], rule: str
) -> None:
    house = add_house(connection)
    with pytest.raises(IntegrityError, match=rule):
        add_review(connection, house, **changes)


# changes


@pytest.mark.parametrize("who", [{}, {"rule": None, "person": "Sam"}])
def test_a_change_names_a_rule_or_a_person(
    connection: Connection, who: dict[str, object]
) -> None:
    add_change(connection, add_house(connection), **who)


@pytest.mark.parametrize("who", [{"rule": None}, {"person": "Sam"}])
def test_a_change_by_nobody_or_by_both_is_refused(
    connection: Connection, who: dict[str, object]
) -> None:
    house = add_house(connection)
    with pytest.raises(IntegrityError, match="changes_made_by"):
        add_change(connection, house, **who)


# Word lists and links


def test_unknown_words_are_refused(connection: Connection) -> None:
    house, import_id = add_house(connection), add_import(connection)
    with connection.begin_nested() as attempt:
        with pytest.raises(IntegrityError, match="properties_status"):
            add_house(connection, unit="A", status="perfect")
        attempt.rollback()
    with connection.begin_nested() as attempt:
        with pytest.raises(IntegrityError, match="raw_rows_result"):
            add_row(connection, import_id, property_id=house, result="lost")
        attempt.rollback()
    with pytest.raises(IntegrityError, match="reviews_question"):
        add_review(connection, house, question="Why?")


def test_links_must_point_to_something_real(connection: Connection) -> None:
    with pytest.raises(IntegrityError, match="changes_property_id_fkey"):
        add_change(connection, house_id=0)
