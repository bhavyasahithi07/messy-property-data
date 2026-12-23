"""A refused file gets a clear message and changes nothing."""

import io
import random
import zipfile
from collections.abc import Callable

import pytest
from helpers import DATA, GOOD_ROW, IMPORT_DATE, read_file, to_csv
from sqlalchemy import Engine, select

from app import csv_file, importing
from app.errors import ApiError
from app.importing import import_csv
from app.tables import Base, Import, RawRow

HEADER = ",".join(GOOD_ROW)
LINE = ",".join(GOOD_ROW.values())


def everything(database: Engine) -> dict[str, list[tuple[object, ...]]]:
    """Every row of every table."""
    with database.connect() as connection:
        return {
            name: [
                tuple(row)
                for row in connection.execute(select(table).order_by(table.c.id))
            ]
            for name, table in Base.metadata.tables.items()
        }


def messy(change: Callable[[dict[str, str]], dict[str, str]]) -> bytes:
    return to_csv([{**row, **change(row)} for row in read_file("messy-properties.csv")])


def excel_file() -> bytes:
    content = io.BytesIO()
    with zipfile.ZipFile(content, "w") as archive:
        archive.writestr("xl/workbook.xml", "<workbook/>")
    return content.getvalue()


def unquoted_prices() -> bytes:
    """Every price as $200,000 without quotes, so every row has a cell too many."""
    line = LINE.replace("200000", "$200,000")
    rows = [line.replace("12 Oak", f"{number} Oak") for number in range(1, 13)]
    return "\n".join([HEADER, *rows]).encode()


REFUSED = {
    "wrong ending": (
        "houses.xlsx",
        excel_file,
        415,
        "not_csv",
        "houses.xlsx is not a CSV file. In Excel, choose Save As, then CSV UTF-8, "
        "and upload that file.",
    ),
    "renamed Excel file": (
        "houses.csv",
        excel_file,
        415,
        "not_csv",
        "houses.csv is an Excel file with a .csv name. In Excel, choose Save As, "
        "then CSV UTF-8, and upload that file.",
    ),
    "renamed old Excel file": (
        "houses.csv",
        lambda: b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\x00" * 100,
        415,
        "not_csv",
        "houses.csv is an Excel file with a .csv name. In Excel, choose Save As, "
        "then CSV UTF-8, and upload that file.",
    ),
    "too large": (
        "houses.csv",
        lambda: b"x" * (5 * 1024 * 1024 + 1),
        413,
        "file_too_large",
        "The file is over the 5 MB limit. Split it into smaller files and upload "
        "each one.",
    ),
    "too many rows": (
        "houses.csv",
        lambda: "\n".join([HEADER, *[LINE] * 10_001]).encode(),
        422,
        "too_many_rows",
        "The file has 10,001 rows and the limit is 10,000. Split it into smaller "
        "files and upload each one.",
    ),
    "empty": (
        "houses.csv",
        lambda: b"",
        422,
        "no_rows",
        "The file has no rows to import. Check that you chose the right file.",
    ),
    "only spaces": (
        "houses.csv",
        lambda: b"\xef\xbb\xbf \r\n\r\n",
        422,
        "no_rows",
        "The file has no rows to import. Check that you chose the right file.",
    ),
    "only a header": (
        "houses.csv",
        lambda: f"{HEADER}\n".encode(),
        422,
        "no_rows",
        "The file has no rows to import. Check that you chose the right file.",
    ),
    "a header and blank rows": (
        "houses.csv",
        lambda: f"{HEADER}\n,,,\n\n".encode(),
        422,
        "no_rows",
        "The file has no rows to import. Check that you chose the right file.",
    ),
    "older Excel encoding": (
        "houses.csv",
        lambda: f"{HEADER}\n{LINE.replace('Dallas', 'Cañon City')}".encode("cp1252"),
        422,
        "not_utf8",
        "Some characters in the file can't be read. Save it as CSV UTF-8 and upload "
        "it again.",
    ),
    "a character Postgres can't store": (
        "houses.csv",
        lambda: f"{HEADER}\n{LINE.replace('Dallas', 'Dal\x00las')}".encode(),
        422,
        "not_utf8",
        "Some characters in the file can't be read. Save it as CSV UTF-8 and upload "
        "it again.",
    ),
    "missing quote mark": (
        "houses.csv",
        lambda: f'{HEADER}\n{LINE}\n"{LINE}\n{LINE}\n'.encode(),
        422,
        "unreadable_csv",
        "The file can't be read near line 3. Check for a missing quote mark, fix it "
        "and upload again.",
    ),
    "semicolons": (
        "houses.csv",
        lambda: f"{HEADER}\n{LINE}".replace(",", ";").encode(),
        422,
        "unreadable_csv",
        "The columns are separated by semicolons. Save the file with commas between "
        "the columns and upload it again.",
    ),
    "missing column": (
        "houses.csv",
        lambda: to_csv([{k: v for k, v in GOOD_ROW.items() if k != "list_price"}]),
        422,
        "missing_columns",
        "The list_price column is missing. Add it and upload again.",
    ),
    "repeated column": (
        "houses.csv",
        lambda: f"List Price,{HEADER}\n1,{LINE}".encode(),
        422,
        "repeated_columns",
        'The columns "List Price" and "list_price" have the same name. Remove or '
        "rename one and upload again.",
    ),
    "price and sqft swapped": (
        "houses.csv",
        lambda: messy(
            lambda row: {"list_price": row["sqft"], "sqft": row["list_price"]}
        ),
        422,
        "too_many_bad_rows",
        "186 of 187 rows have no address or an impossible price or size. The limit "
        "is 30%. Check that the columns aren't mixed up, then upload again.",
    ),
    "every row has a cell too many": (
        "houses.csv",
        unquoted_prices,
        422,
        "too_many_bad_rows",
        "12 of 12 rows have a different number of cells than the header. The limit "
        "is 30%. Check for commas inside values without quotes, then upload again.",
    ),
    **{
        f"nothing usable in {column}": (
            "houses.csv",
            lambda column=column, text=text: messy(lambda _: {column: text}),
            422,
            "empty_columns",
            f"The {column} column has no usable values. Check the file and upload "
            "again.",
        )
        for column, text in {
            "address": "Oak St",
            "city": " ",
            "state": "Texs",
            "list_price": "call us",
            "sqft": "n/a",
            "source": "",
        }.items()
    },
}


@pytest.mark.parametrize("reason", REFUSED)
def test_a_refused_file_says_why_and_changes_nothing(
    database: Engine, reason: str
) -> None:
    name, content, status, code, message = REFUSED[reason]
    import_csv(database, "u.csv", (DATA / "unseen.csv").read_bytes(), IMPORT_DATE)
    before = everything(database)

    with pytest.raises(ApiError) as refused:
        import_csv(database, name, content(), IMPORT_DATE)

    assert refused.value.message == message
    assert (refused.value.status, refused.value.code) == (status, code)
    assert everything(database) == before


@pytest.mark.parametrize("reason", ["too large", "too many rows"])
def test_the_limits_are_checked_before_cleaning(
    database: Engine, monkeypatch: pytest.MonkeyPatch, reason: str
) -> None:
    def clean_too_early(*_: object) -> None:
        raise AssertionError("cleaning started")

    monkeypatch.setattr(importing, "read_file", clean_too_early)
    if reason == "too large":
        # Too large a file isn't even decoded.
        monkeypatch.setattr(csv_file, "decode", clean_too_early)
    name, content, *_ = REFUSED[reason]
    with pytest.raises(ApiError):
        import_csv(database, name, content(), IMPORT_DATE)


@pytest.mark.parametrize("seed", range(20))
def test_junk_never_causes_an_unexpected_error(database: Engine, seed: int) -> None:
    picker = random.Random(seed)
    good = (DATA / "unseen.csv").read_bytes()
    start = picker.randrange(len(good))
    junk = [
        picker.randbytes(500),
        good[:start] + picker.randbytes(5) + good[start:],
        good[:start],
        good[start:],
        good[:start] + b'"' + good[start:],
        good[:start] + b"," * 3 + good[start:],
    ]
    for content in junk:
        try:
            import_csv(database, "junk.csv", content, IMPORT_DATE)
        except ApiError as refused:
            assert refused.message.endswith(".")


# The 30% limit


def file_with(bad: int, good: int, change: dict[str, str]) -> bytes:
    rows = [{**GOOD_ROW, "address": f"{n} Oak St"} for n in range(1, good + 1)]
    rows += [
        {**GOOD_ROW, "address": f"{n} Elm St", **change} for n in range(1, bad + 1)
    ]
    return to_csv(rows)


@pytest.mark.parametrize("change", [{"list_price": "12"}, {"sqft": "9"}, {"city": ""}])
def test_exactly_30_percent_is_accepted_and_more_is_not(
    database: Engine, change: dict[str, str]
) -> None:
    # The price keeps the rows apart when the address can't.
    import_csv(database, "ok.csv", file_with(3, 7, change), IMPORT_DATE)
    with pytest.raises(ApiError, match="4 of 10 rows"):
        import_csv(database, "bad.csv", file_with(4, 6, change), IMPORT_DATE)


@pytest.mark.parametrize(
    "change", [{"list_price": "12"}, {"list_price": ""}, {"address": "Oak St"}]
)
def test_a_file_under_10_rows_goes_through_the_normal_rules(
    database: Engine, change: dict[str, str]
) -> None:
    import_csv(database, "small.csv", file_with(9, 0, change), IMPORT_DATE)
    with pytest.raises(ApiError):
        import_csv(database, "ten.csv", file_with(10, 0, change), IMPORT_DATE)


def test_rows_of_the_wrong_length_count_toward_the_limit(database: Engine) -> None:
    lines = file_with(2, 8, {"list_price": "12"}).decode().splitlines()
    lines[1:3] = [f"{line},extra" for line in lines[1:3]]
    with pytest.raises(ApiError) as refused:
        import_csv(database, "a.csv", "\n".join(lines).encode(), IMPORT_DATE)
    assert refused.value.message.startswith(
        "4 of 10 rows have no address, an impossible price or size, or the wrong "
        "number of cells. The limit is 30%."
    )


# Rows of the wrong length in a file that is accepted


def test_a_row_of_the_wrong_length_is_saved_as_rejected(database: Engine) -> None:
    content = "\n".join([HEADER, LINE, f"{LINE},extra", LINE[LINE.index(",") + 1 :]])
    first = import_csv(database, "a.csv", content.encode(), IMPORT_DATE)
    again = import_csv(database, "a.csv", content.encode(), IMPORT_DATE)

    with database.connect() as connection:
        rows = connection.execute(select(RawRow).order_by(RawRow.row_number)).all()
        reports = {row.id: row for row in connection.execute(select(Import)).all()}
    assert [row.result for row in rows] == ["used", "rejected", "rejected"]
    assert [row.name for row in rows] == ["row 2", "row 3", "row 4"]
    assert "19 cells" in rows[1].reason
    assert "17 cells" in rows[2].reason
    assert rows[1].original["cells"][-1] == "extra"
    assert (reports[first].rows_arrived, reports[first].rows_rejected) == (3, 2)
    # A rejected row is recognised the next time too.
    assert (reports[again].rows_known, reports[again].rows_rejected) == (3, 0)


def test_the_report_names_skipped_and_missing_columns(database: Engine) -> None:
    rows = [{k: v for k, v in GOOD_ROW.items() if k != "zip"} | {"Agent": "Sam"}]
    import_id = import_csv(database, "a.csv", to_csv(rows), IMPORT_DATE)
    with database.connect() as connection:
        details = connection.scalar(
            select(Import.details).where(Import.id == import_id)
        )
    assert details is not None
    assert details["skipped_columns"] == ["Agent"]
    assert details["missing_columns"] == ["record_id", "zip"]
