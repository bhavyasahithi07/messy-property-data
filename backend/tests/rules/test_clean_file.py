import random
from collections.abc import Mapping, Sequence

import pytest
from helpers import GOOD_ROW, IMPORT_DATE, read_file

from app.rules.clean_file import CleanFile, SourceCount, clean_file
from app.rules.fixes import FixRule
from app.rules.merge import Status
from app.rules.rows import Field


def run(rows: Sequence[Mapping[str, str]]) -> CleanFile:
    return clean_file(rows, IMPORT_DATE)


def fixes(*changes: dict[str, str]) -> dict[FixRule, dict[str, int]]:
    return run([{**GOOD_ROW, **change} for change in changes]).report.fixes


@pytest.fixture(scope="module")
def messy() -> CleanFile:
    return run(read_file("messy-properties.csv"))


# The challenge file, against docs/requirements.md


def test_row_and_house_counts(messy: CleanFile) -> None:
    report = messy.report
    assert report.rows == 187
    assert report.rejected == 0
    assert report.merged == 67
    assert report.waiting == 0
    assert report.houses == 120
    assert (report.complete, report.gaps, report.review) == (68, 37, 15)


def test_problems_before_and_after(messy: CleanFile) -> None:
    assert messy.report.problems_before == {
        Field.LIST_PRICE: 10,
        Field.SQFT: 16,
        Field.BEDS: 20,
        Field.BATHS: 21,
        Field.ZIP: 27,
    }
    assert messy.report.problems_after == {
        Field.LIST_PRICE: 5,
        Field.SQFT: 7,
        Field.BEDS: 12,
        Field.BATHS: 12,
        Field.ZIP: 20,
    }


def test_only_price_has_conflicts(messy: CleanFile) -> None:
    assert messy.report.conflicts == {Field.LIST_PRICE: 3}
    assert messy.report.same_house_questions == 0


def test_clean_on_arrival_overall_and_by_source(messy: CleanFile) -> None:
    report = messy.report
    assert report.clean_on_arrival == SourceCount(clean=106, rows=187)
    assert report.clean_on_arrival.percent == 57
    assert report.clean_by_source == {
        "Partner Feed": SourceCount(21, 31),
        "Agent Spreadsheet": SourceCount(23, 37),
        "County Records": SourceCount(21, 38),
        "Manual Entry": SourceCount(23, 42),
        "Legacy": SourceCount(18, 39),
    }
    percents = {name: count.percent for name, count in report.clean_by_source.items()}
    assert percents == {
        "Partner Feed": 68,
        "Agent Spreadsheet": 62,
        "County Records": 55,
        "Manual Entry": 55,
        "Legacy": 46,
    }


def test_future_dates_and_cities(messy: CleanFile) -> None:
    assert messy.report.future_dates == 4
    assert messy.report.unrecognised_cities == 0


def test_only_future_dates_count_as_future() -> None:
    dates = ["2026-12-24", "2026-13-01", "02-04-2026", "soon", "", "2026-12-23"]
    rows = [{**GOOD_ROW, "listed_date": text} for text in dates]
    assert run(rows).report.future_dates == 1


def test_fixes_by_rule(messy: CleanFile) -> None:
    # Row fixes were counted from the CSV text on its own, without these rules.
    assert messy.report.fixes == {
        FixRule.FORMAT: {
            "address": 29,
            "city": 59,
            "source": 156,
            "zip": 5,
            "list_price": 12,
            "sqft": 5,
            # 134 are not year-month-day. 39 of them count under DATE_ORDER,
            # and 2 are in the future, so they end up blank.
            "listed_date": 93,
        },
        FixRule.CITY_SPELLING: {"city": 7},
        FixRule.DATE_ORDER: {"listed_date": 39},
        FixRule.GAP_FILLED: {
            "zip": 7,
            "beds": 8,
            "baths": 7,
            "sqft": 8,
            "list_price": 5,
        },
    }


# Counting only real changes


def test_tidy_row_has_no_fixes() -> None:
    assert fixes({}) == {}


@pytest.mark.parametrize(
    ("column", "messy_text", "same_text"),
    [
        ("address", "12 Oak Street", "12 Oak St"),
        ("address", "12 Oak St # a", "12 Oak St Unit A"),
        ("city", "DALLAS ", "Dallas"),
        ("state", "Texas", "TX"),
        ("zip", "75236-9363", "75236"),
        ("source", "LEGACY", "Legacy"),
        ("status", "active", "Active"),
        ("list_price", "$200,000.0", "200000"),
        ("baths", "2.50", "2.5"),
        ("listed_date", "5/25/2026", "2026-05-25"),
    ],
)
def test_format_counts_only_a_changed_value(
    column: str, messy_text: str, same_text: str
) -> None:
    assert fixes({column: messy_text}) == {FixRule.FORMAT: {column: 1}}
    assert fixes({column: same_text}) == {}


@pytest.mark.parametrize("cell", ["Kansas Cty", "Ft. Worth", "FT WORTH "])
def test_city_spelling_is_counted_once_and_not_as_format(cell: str) -> None:
    assert fixes({"city": cell}) == {FixRule.CITY_SPELLING: {"city": 1}}


def test_value_that_could_not_be_fixed_is_not_a_fix() -> None:
    changes = {"zip": "6414", "beds": "25", "listed_date": "27-12-2026"}
    assert fixes(changes) == {}


def test_filled_gap_is_counted_once_per_house_value() -> None:
    assert fixes({"zip": ""}, {}, {"zip": ""}) == {FixRule.GAP_FILLED: {"zip": 1}}


def test_settled_estimate_is_counted() -> None:
    assert fixes({"arv_estimate": "240000"}, {}, {}) == {
        FixRule.ESTIMATE_SETTLED: {"arv_estimate": 1}
    }


# Totals


def odd_rows() -> list[dict[str, str]]:
    """Every kind of result in one small file."""
    changes: list[dict[str, str]] = [
        {},
        {"list_price": "210000"},
        {"address": "14 Oak St", "zip": ""},
        {"address": "16 Oak St", "year_built": "1995"},
        {"address": "16 Oak St", "year_built": "2019"},
        {"address": "18 Oak St", "rent_estimate_monthly": ""},
        {"address": "Oak St"},
        {"city": ""},
        {"address": "20 Oak St", "city": "Paris"},
    ]
    return [{**GOOD_ROW, **change} for change in changes]


def assert_totals_add_up(file: CleanFile) -> None:
    report = file.report
    assert report.rows == (
        report.houses + report.merged + report.waiting + report.rejected
    )
    assert report.houses == report.complete + report.gaps + report.review
    assert report.houses == len(file.houses)
    assert report.rejected == len(file.rejected)
    assert report.rows == sum(c.rows for c in report.clean_by_source.values())
    assert report.clean_on_arrival.clean == sum(
        c.clean for c in report.clean_by_source.values()
    )


def test_totals_of_a_mixed_file() -> None:
    file = run(odd_rows())
    report = file.report
    assert (report.rows, report.houses, report.rejected) == (9, 5, 2)
    assert (report.merged, report.waiting) == (1, 1)
    assert (report.complete, report.gaps, report.review) == (2, 1, 2)
    assert report.same_house_questions == 1
    assert report.unrecognised_cities == 1
    assert_totals_add_up(file)


@pytest.mark.parametrize("name", ["messy-properties.csv", "properties.csv"])
def test_totals_of_the_challenge_files(name: str) -> None:
    assert_totals_add_up(run(read_file(name)))


@pytest.mark.parametrize("seed", range(10))
def test_totals_of_random_parts(seed: int) -> None:
    rows = [*read_file("messy-properties.csv"), *odd_rows()]
    picker = random.Random(seed)
    assert_totals_add_up(run(picker.sample(rows, picker.randint(1, len(rows)))))


def test_every_extra_row_waits_when_it_may_be_another_house() -> None:
    years = ["1995", "2019", "1995"]
    report = run([{**GOOD_ROW, "year_built": year} for year in years]).report
    # Two rows agree on 1995, but nothing is merged until a person answers.
    assert (report.houses, report.merged, report.waiting) == (1, 0, 2)


def test_rows_with_a_price_question_are_still_merged() -> None:
    report = run([GOOD_ROW, {**GOOD_ROW, "list_price": "210000"}]).report
    assert (report.houses, report.merged, report.waiting) == (1, 1, 0)


# Status and missing fields


def test_complete_house_names_its_other_blanks() -> None:
    [house] = run([{**GOOD_ROW, "rent_estimate_monthly": ""}]).houses
    assert house.status == Status.COMPLETE
    assert house.missing_fields == ["rent_estimate_monthly"]


def test_house_with_gaps_names_every_blank() -> None:
    [house] = run([{**GOOD_ROW, "zip": "6414", "year_built": ""}]).houses
    assert house.status == Status.GAPS
    assert house.missing_fields == ["zip", "year_built"]


def test_value_waiting_for_a_person_is_not_called_missing() -> None:
    [house] = run([{**GOOD_ROW, "list_price": "12", "beds": ""}]).houses
    assert house.status == Status.REVIEW
    assert house.missing_fields == ["beds"]


# Clean on arrival


def test_rejected_row_is_not_clean_for_its_source() -> None:
    report = run([GOOD_ROW, {**GOOD_ROW, "address": ""}]).report
    assert report.clean_by_source == {"Partner Feed": SourceCount(clean=1, rows=2)}


def test_suspicious_value_is_clean_on_arrival_but_reviewed() -> None:
    report = run([{**GOOD_ROW, "sqft": "400"}]).report
    assert report.clean_on_arrival == SourceCount(1, 1)
    assert report.review == 1


def test_row_without_a_source_is_still_counted() -> None:
    report = run([{**GOOD_ROW, "source": ""}]).report
    assert report.clean_by_source == {"No source given": SourceCount(1, 1)}


def test_different_zips_count_as_missing_after() -> None:
    report = run([GOOD_ROW, {**GOOD_ROW, "zip": "75224"}]).report
    assert report.problems_before[Field.ZIP] == 0
    assert report.problems_after[Field.ZIP] == 1
    assert report.gaps == 1


# Source names


def test_second_name_for_a_source_counts_as_that_source() -> None:
    rows = [
        {**GOOD_ROW, "source": "Agent Listing"},
        {**GOOD_ROW, "source": "agent spreadsheet", "zip": ""},
        {**GOOD_ROW, "source": "Legacy System"},
    ]
    report = run(rows).report
    assert report.clean_by_source == {
        "Agent Spreadsheet": SourceCount(1, 2),
        "Legacy": SourceCount(1, 1),
    }
    assert report.fixes[FixRule.SOURCE_NAME] == {"source": 2}
    assert report.fixes[FixRule.FORMAT] == {"source": 1}
    # The raw row still has the name the file used.
    assert rows[0]["source"] == "Agent Listing"


def test_answer_key_sources_use_the_known_names() -> None:
    report = run(read_file("properties.csv")).report
    assert report.clean_by_source == {
        "Partner Feed": SourceCount(9, 9),
        "Agent Spreadsheet": SourceCount(6, 6),
        "County Records": SourceCount(10, 10),
        "Legacy": SourceCount(5, 5),
    }


# Blank rows


@pytest.mark.parametrize("blank", [{}, dict.fromkeys(GOOD_ROW, ""), {"city": "  "}])
def test_blank_row_is_skipped_and_counted(blank: dict[str, str]) -> None:
    file = run([GOOD_ROW, blank, {**GOOD_ROW, "address": ""}])
    assert file.report.blank_rows == 1
    assert (file.report.rows, file.report.rejected) == (2, 1)
    # It still takes up a row, so row numbers match the spreadsheet.
    assert file.rejected[0].number == 4
    assert_totals_add_up(file)


def test_file_without_blank_rows_counts_none(messy: CleanFile) -> None:
    assert messy.report.blank_rows == 0


# Files with nothing usable


@pytest.mark.parametrize(
    "rows",
    [[], [{**GOOD_ROW, "address": ""}, {**GOOD_ROW, "state": "Texs"}]],
    ids=["only a header", "every row rejected"],
)
def test_nothing_usable_gives_zeros(rows: list[dict[str, str]]) -> None:
    file = run(rows)
    report = file.report
    assert report.rows == report.rejected == len(rows)
    assert file.houses == ()
    assert (report.houses, report.merged, report.waiting) == (0, 0, 0)
    assert (report.complete, report.gaps, report.review) == (0, 0, 0)
    assert set(report.problems_before.values()) == {0}
    assert set(report.problems_after.values()) == {0}
    assert report.clean_on_arrival == SourceCount(0, len(rows))
    assert report.clean_on_arrival.percent == 0
    assert report.fixes == {}
    assert_totals_add_up(file)


# The clean challenge file


def test_answer_key_alone_is_already_clean() -> None:
    report = run(read_file("properties.csv")).report
    assert (report.rows, report.houses, report.complete) == (30, 30, 30)
    assert (report.merged, report.rejected, report.gaps, report.review) == (0, 0, 0, 0)
    assert report.clean_on_arrival == SourceCount(30, 30)
    assert report.clean_on_arrival.percent == 100
    assert set(report.problems_after.values()) == {0}
