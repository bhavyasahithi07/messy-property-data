"""Read an upload into rows, or refuse it with a message that says what to fix.

Nothing is cleaned here. The checks that need clean values are in
app/file_checks.py.
"""

import csv
import io
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from http import HTTPStatus

from app.errors import ApiError
from app.rules.config import (
    MAX_CELL_LENGTH,
    MAX_FILE_MB,
    MAX_ROWS,
    OPTIONAL_COLUMNS,
    REQUIRED_COLUMNS,
    UNUSED_COLUMNS,
)
from app.rules.merge import join_words

# How Excel files begin, new and old, whatever their name says.
EXCEL_STARTS = (b"PK\x03\x04", b"\xd0\xcf\x11\xe0")
OTHER_SEPARATORS = {";": "semicolons", "\t": "tabs"}
SAVE_AS_CSV = "In Excel, choose Save As, then CSV UTF-8, and upload that file."


@dataclass(frozen=True)
class CsvRow:
    # By our column names. Empty when the row has a problem.
    cells: dict[str, str]
    # Everything as it arrived, by the file's own column names.
    original: dict[str, object]
    problem: str | None = None
    has_wrong_length: bool = False

    @property
    def is_blank(self) -> bool:
        return self.problem is None and not any(
            text.strip() for text in self.cells.values()
        )


@dataclass(frozen=True)
class CsvFile:
    rows: list[CsvRow]
    # Columns the file has and we don't use, by their name in the file.
    skipped_columns: list[str]
    # Optional columns the file doesn't have.
    missing_columns: list[str]


def read_csv(file_name: str, content: bytes) -> CsvFile:
    check_type_and_size(file_name, content)
    records = read_records(decode(content))
    if not any(has_text(record) for record in records):
        raise no_rows()
    header = drop_empty_end(records[0])
    columns = [column_name(name) for name in header]
    check_header(header, columns)
    count = sum(has_text(record) for record in records[1:])
    if count == 0:
        raise no_rows()
    if count > MAX_ROWS:
        raise refuse(
            "too_many_rows",
            f"The file has {count:,} rows and the limit is {MAX_ROWS:,}. Split it "
            "into smaller files and upload each one.",
        )
    known = {*REQUIRED_COLUMNS, *OPTIONAL_COLUMNS, *UNUSED_COLUMNS}
    return CsvFile(
        rows=[make_row(header, columns, record) for record in records[1:]],
        skipped_columns=[
            name.strip()
            for name, column in zip(header, columns, strict=True)
            if column not in known
        ],
        missing_columns=[name for name in OPTIONAL_COLUMNS if name not in columns],
    )


# The file as a whole


def refuse(
    code: str, message: str, status: HTTPStatus = HTTPStatus.UNPROCESSABLE_ENTITY
) -> ApiError:
    return ApiError(status, code, message)


def no_rows() -> ApiError:
    return refuse(
        "no_rows",
        "The file has no rows to import. Check that you chose the right file.",
    )


def check_type_and_size(file_name: str, content: bytes) -> None:
    problem = None
    if not file_name.lower().endswith(".csv"):
        problem = "is not a CSV file"
    elif content.startswith(EXCEL_STARTS):
        problem = "is an Excel file with a .csv name"
    if problem:
        raise refuse(
            "not_csv",
            f"{file_name} {problem}. {SAVE_AS_CSV}",
            HTTPStatus.UNSUPPORTED_MEDIA_TYPE,
        )
    if len(content) > MAX_FILE_MB * 1024 * 1024:
        raise refuse(
            "file_too_large",
            f"The file is over the {MAX_FILE_MB} MB limit. Split it into smaller "
            "files and upload each one.",
            HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
        )


def decode(content: bytes) -> str:
    try:
        # "sig" drops the hidden mark Excel puts at the start.
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise unreadable_text() from error
    # Postgres can't store this character.
    if "\x00" in text:
        raise unreadable_text()
    return text


def unreadable_text() -> ApiError:
    return refuse(
        "not_utf8",
        "Some characters in the file can't be read. Save it as CSV UTF-8 and upload "
        "it again.",
    )


def read_records(text: str) -> list[list[str]]:
    # Strict, or a missing quote mark would silently swallow the rows after it.
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    records: list[list[str]] = []
    line = 1
    try:
        for record in reader:
            records.append(record)
            line = reader.line_num + 1
    except csv.Error as error:
        raise refuse(
            "unreadable_csv",
            f"The file can't be read near line {line}. Check for a missing quote "
            "mark, fix it and upload again.",
        ) from error
    return records


# Column names


def column_name(name: str) -> str:
    """Our name for a column, ignoring capitals, spaces and underscores."""
    plain = squash(name)
    known = (*REQUIRED_COLUMNS, *OPTIONAL_COLUMNS, *UNUSED_COLUMNS)
    return next((column for column in known if squash(column) == plain), plain)


def squash(name: str) -> str:
    return "".join(name.lower().replace("_", " ").split())


def check_header(header: Sequence[str], columns: Sequence[str]) -> None:
    for separator, name in OTHER_SEPARATORS.items():
        if len(header) == 1 and separator in header[0]:
            raise refuse(
                "unreadable_csv",
                f"The columns are separated by {name}. Save the file with commas "
                "between the columns and upload it again.",
            )
    first_names: dict[str, str] = {}
    for name, column in zip(header, columns, strict=True):
        if column and column in first_names:
            raise refuse(
                "repeated_columns",
                f'The columns "{first_names[column].strip()}" and "{name.strip()}" '
                "have the same name. Remove or rename one and upload again.",
            )
        first_names[column] = name
    missing = [name for name in REQUIRED_COLUMNS if name not in columns]
    if missing:
        nouns = ("column is", "it") if len(missing) == 1 else ("columns are", "them")
        raise refuse(
            "missing_columns",
            f"The {join_words(missing)} {nouns[0]} missing. Add {nouns[1]} and "
            "upload again.",
        )


# One row


def has_text(record: Sequence[str]) -> bool:
    return any(cell.strip() for cell in record)


def drop_empty_end(record: Sequence[str]) -> list[str]:
    """Excel often adds empty cells after the last column."""
    end = len(record)
    while end and not record[end - 1].strip():
        end -= 1
    return list(record[:end])


def make_row(
    header: Sequence[str], columns: Sequence[str], record: Sequence[str]
) -> CsvRow:
    if not has_text(record):
        return CsvRow(cells={}, original={})
    length = max(len(drop_empty_end(record)), min(len(record), len(header)))
    if length != len(header):
        advice = (
            "A value with a comma may need quotes"
            if length > len(header)
            else "A value may be missing"
        )
        return CsvRow(
            cells={},
            original={"cells": list(record)},
            problem=f"This row has {length} cells and the header has {len(header)}. "
            f"{advice}",
            has_wrong_length=True,
        )
    cells = dict(zip(columns, record, strict=False))
    original: dict[str, object] = dict(name_cells(header, record))
    for column in (*REQUIRED_COLUMNS, *OPTIONAL_COLUMNS):
        size = len(cells.get(column, ""))
        if size > MAX_CELL_LENGTH:
            return CsvRow(
                cells={},
                original=original,
                problem=f"The {column} has {size:,} characters and the limit is "
                f"{MAX_CELL_LENGTH}. A quote mark may be missing",
            )
    used = {*REQUIRED_COLUMNS, *OPTIONAL_COLUMNS, *UNUSED_COLUMNS}
    return CsvRow(
        cells={column: text for column, text in cells.items() if column in used},
        original=original,
    )


def name_cells(
    header: Sequence[str], record: Sequence[str]
) -> Iterator[tuple[str, str]]:
    for number, (name, text) in enumerate(zip(header, record, strict=False), start=1):
        yield name.strip() or f"column {number}", text
