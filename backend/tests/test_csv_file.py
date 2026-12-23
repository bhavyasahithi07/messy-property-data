"""Reading an upload into rows, before any cleaning."""

import pytest

from app.csv_file import CsvFile, read_csv
from app.errors import ApiError
from app.rules.config import OPTIONAL_COLUMNS, REQUIRED_COLUMNS

HEADER = "address,city,state,list_price,sqft,source"
ROW = "12 Oak St,Dallas,TX,200000,1500,Legacy"


def read(*lines: str) -> CsvFile:
    return read_csv("houses.csv", "\n".join(lines).encode())


# Column names


@pytest.mark.parametrize(
    "header",
    [
        "Address,City,State,List Price,SQFT,Source",
        "ADDRESS , city,state,LIST_PRICE,Sq Ft,source",
        "address,city,state,listprice,sq_ft,source",
        '"address","city","state","list_price","sqft","source"',
    ],
)
def test_capitals_spaces_and_underscores_do_not_matter(header: str) -> None:
    [row] = read(header, ROW).rows
    assert row.cells["list_price"] == "200000"
    assert row.cells["sqft"] == "1500"


def test_columns_can_be_in_any_order() -> None:
    [row] = read(
        "source,sqft,city,address,list_price,state",
        "Legacy,1500,Dallas,12 Oak St,200000,TX",
    ).rows
    assert row.cells["address"] == "12 Oak St"
    assert row.cells["list_price"] == "200000"


def test_unknown_columns_are_named_and_kept_as_they_arrived() -> None:
    file = read(f"{HEADER},Agent Phone", f"{ROW},555-0100")
    assert file.skipped_columns == ["Agent Phone"]
    [row] = file.rows
    assert "Agent Phone" not in row.cells
    assert row.original["Agent Phone"] == "555-0100"


def test_missing_optional_columns_are_named() -> None:
    assert read(HEADER, ROW).missing_columns == list(OPTIONAL_COLUMNS)


def test_id_is_known_but_never_asked_for() -> None:
    file = read(f"id,{HEADER}", f"P118,{ROW}")
    assert file.skipped_columns == []
    assert "id" not in file.missing_columns


@pytest.mark.parametrize("name", REQUIRED_COLUMNS)
def test_a_missing_required_column_is_named(name: str) -> None:
    header = HEADER.replace(name, "something_else")
    with pytest.raises(ApiError) as refused:
        read(header, ROW)
    assert refused.value.code == "missing_columns"
    assert refused.value.message == (
        f"The {name} column is missing. Add it and upload again."
    )


def test_every_missing_column_is_named_at_once() -> None:
    with pytest.raises(ApiError) as refused:
        read("address,city,state,source", "12 Oak St,Dallas,TX,Legacy")
    assert refused.value.message == (
        "The list_price and sqft columns are missing. Add them and upload again."
    )


@pytest.mark.parametrize(
    ("first", "second", "message"),
    [
        (
            "List Price",
            "list_price",
            'The columns "List Price" and "list_price" have the same name. '
            "Remove or rename one and upload again.",
        ),
        (
            "Notes",
            "NOTES",
            'The columns "Notes" and "NOTES" have the same name. '
            "Remove or rename one and upload again.",
        ),
    ],
)
def test_two_headers_with_one_name_are_refused(
    first: str, second: str, message: str
) -> None:
    header = f"address,city,state,{first},sqft,source,{second}"
    if first == "Notes":
        header += ",list_price"
    with pytest.raises(ApiError) as refused:
        read(header, ROW)
    assert (refused.value.status, refused.value.code) == (422, "repeated_columns")
    assert refused.value.message == message


# Number of cells


def test_a_row_with_too_many_cells_has_a_problem() -> None:
    [row] = read(HEADER, "12 Oak St,Dallas,TX,$200,000,1500,Legacy").rows
    assert row.problem == (
        "This row has 7 cells and the header has 6. A value with a comma may need "
        "quotes"
    )
    # Nothing is read from it, but it is all kept.
    assert row.cells == {}
    assert row.original == {
        "cells": ["12 Oak St", "Dallas", "TX", "$200", "000", "1500", "Legacy"]
    }


def test_a_row_with_too_few_cells_has_a_problem() -> None:
    [row] = read(HEADER, "12 Oak St,Dallas,200000,1500,Legacy").rows
    assert row.problem == (
        "This row has 5 cells and the header has 6. A value may be missing"
    )


@pytest.mark.parametrize(
    ("header", "row"),
    [(HEADER, f"{ROW},,, "), (f"{HEADER},,", f"{ROW},,"), (f"{HEADER},,", ROW)],
    ids=["in the row", "in both", "in the header"],
)
def test_extra_empty_cells_are_fine(header: str, row: str) -> None:
    file = read(header, row)
    assert file.rows[0].problem is None
    assert file.rows[0].cells["source"] == "Legacy"
    assert file.skipped_columns == []


def test_a_value_under_an_empty_header_is_too_many_cells() -> None:
    [row] = read(f"{HEADER},,", f"{ROW},lost,").rows
    assert row.problem is not None
    assert "7 cells" in row.problem


def test_blank_lines_are_blank_rows_and_keep_their_place() -> None:
    file = read(HEADER, "", ",,", ROW)
    assert [row.is_blank for row in file.rows] == [True, True, False]
    assert file.rows[0].problem is file.rows[1].problem is None


def test_a_very_long_value_is_a_problem_with_its_row() -> None:
    long = "x" * 301
    rows = read(HEADER, f"12 {long} St,Dallas,TX,200000,1500,Legacy", ROW).rows
    assert rows[0].problem == (
        "The address has 307 characters and the limit is 300. A quote mark may be "
        "missing"
    )
    assert rows[1].problem is None


def test_a_long_value_in_a_skipped_column_is_fine() -> None:
    [row] = read(f"{HEADER},notes", f"{ROW},{'x' * 5000}").rows
    assert row.problem is None


# Files saved by Excel


def test_an_excel_csv_with_its_hidden_mark_and_accents_is_read() -> None:
    text = f"{HEADER}\r\n12 Oak St,Cañon City,CO,200000,1500,Legacy\r\n"
    file = read_csv("houses.csv", text.encode("utf-8-sig"))
    assert file.missing_columns == list(OPTIONAL_COLUMNS)
    [row] = file.rows
    # With the mark left in, the first column would not be "address".
    assert row.cells["address"] == "12 Oak St"
    assert row.cells["city"] == "Cañon City"


def test_quoted_commas_and_line_breaks_are_part_of_the_value() -> None:
    [row] = read(
        HEADER, '"12 Oak St, Unit 3","Dal\nlas",TX,"$200,000",1500,Legacy'
    ).rows
    assert row.cells["address"] == "12 Oak St, Unit 3"
    assert row.cells["city"] == "Dal\nlas"


def test_a_capital_file_ending_is_fine() -> None:
    assert len(read_csv("HOUSES.CSV", f"{HEADER}\n{ROW}".encode()).rows) == 1


def test_the_largest_allowed_files_are_read() -> None:
    file = read(HEADER, *[ROW] * 10_000, "", "")
    assert len([row for row in file.rows if not row.is_blank]) == 10_000
    padding = 5 * 1024 * 1024 - len(f"{HEADER},n\n{ROW},".encode())
    assert read_csv("a.csv", f"{HEADER},n\n{ROW},".encode() + b"\n" * padding)
