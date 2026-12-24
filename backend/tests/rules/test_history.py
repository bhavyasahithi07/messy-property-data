from collections import Counter

from helpers import GOOD_ROW, IMPORT_DATE, make_rows, read_file

from app.rules.clean_file import clean_file
from app.rules.fixes import FixRule
from app.rules.history import HistoryLine, house_history, row_history
from app.rules.merge import Rule, merge_house


def house_lines(*changes: dict[str, str]) -> dict[str, HistoryLine]:
    house = merge_house(make_rows(*changes))
    return {line.field: line for line in house_history(house)}


def row_lines(**change: str) -> list[HistoryLine]:
    [row] = make_rows(change)
    return row_history({**GOOD_ROW, **change}, row)


# One row


def test_a_tidy_row_has_no_history() -> None:
    assert row_lines() == []


def test_a_format_fix_says_from_what_to_what() -> None:
    [line] = row_lines(list_price="$200,000.0")
    assert (line.field, line.from_value, line.to_value) == (
        "list_price",
        "$200,000.0",
        "200000",
    )
    assert line.rule == FixRule.FORMAT
    assert line.row_number == 2
    assert line.reason


def test_fixes_outside_the_value_columns_are_there_too() -> None:
    lines = row_lines(
        address="12 Oak Street", city="Ft. Worth", state="Texas", source="Legacy System"
    )
    assert {(line.field, line.from_value, line.to_value) for line in lines} == {
        ("address", "12 Oak Street", "12 Oak St"),
        ("city", "Ft. Worth", "Fort Worth"),
        ("state", "Texas", "TX"),
        ("source", "Legacy System", "Legacy"),
    }


def test_a_date_says_how_it_was_read() -> None:
    [line] = row_lines(listed_date="5/25/2026")
    assert line.to_value == "2026-05-25"
    assert "month first, the only way to read it" in line.reason


# One house


def test_rows_that_agree_have_no_history() -> None:
    assert house_lines({}, {}) == {}


def test_a_filled_gap_names_the_row_it_came_from() -> None:
    line = house_lines({"zip": ""}, {})["zip"]
    assert (line.from_value, line.to_value) == (None, "75236")
    assert (line.rule, line.row_number) == (Rule.GAP_FILLED, 3)
    assert "R2" in line.reason


def test_an_impossible_value_is_shown_when_it_is_replaced() -> None:
    line = house_lines({"sqft": "120"}, {})["sqft"]
    assert (line.from_value, line.to_value) == ("120", "1500")


def test_a_value_that_was_left_out_is_shown() -> None:
    line = house_lines({"zip": "6414"})["zip"]
    assert (line.from_value, line.to_value) == ("6414", None)
    assert (line.rule, line.row_number) == (Rule.NO_VALUE, 2)


def test_a_blank_that_stays_blank_is_not_a_change() -> None:
    assert house_lines({"zip": ""}) == {}


def test_every_unused_value_names_its_row() -> None:
    line = house_lines({"zip": "75224"}, {"zip": "75230"})["zip"]
    assert line.from_value == "75224 (R1), 75230 (R2)"
    assert (line.to_value, line.row_number) == (None, None)


def test_a_value_waiting_for_a_person_is_not_a_change() -> None:
    assert house_lines({"list_price": "12"}) == {}
    assert house_lines({"year_built": "1995"}, {"year_built": "2019"}) == {}


def test_the_source_row_is_right_when_two_rows_share_a_name() -> None:
    line = house_lines({"zip": "", "record_id": "R1"}, {"record_id": "R1"})["zip"]
    assert line.row_number == 3


def test_history_of_the_challenge_file() -> None:
    originals = read_file("messy-properties.csv")
    file = clean_file(originals, IMPORT_DATE)
    rows = [
        line
        for row in file.rows
        for line in row_history(originals[row.origin.number - 2], row)
    ]
    houses = [line for house in file.houses for line in house_history(house)]
    assert len(rows) == 405
    assert Counter(line.rule for line in houses) == {
        Rule.GAP_FILLED: 35,
        Rule.LATEST_DATE: 30,
        Rule.NO_VALUE: 12,
    }
    assert all(line.from_value != line.to_value for line in [*rows, *houses])
