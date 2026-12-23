"""Refuse a file that is probably broken, once its rows have been read.

These limits need enough rows to mean something, so a small file goes through
the normal rules.
"""

from app.csv_file import CsvFile, refuse
from app.rules.clean_file import ReadFile
from app.rules.config import (
    MAX_BAD_SHARE,
    MIN_ROWS_TO_JUDGE_FILE,
    REQUIRED_COLUMNS,
)
from app.rules.limits import Level
from app.rules.rows import CleanRow
from app.rules.usable import is_usable


def check_rows(file: CsvFile, read: ReadFile) -> None:
    rows = [row for row in file.rows if not row.is_blank]
    if len(rows) < MIN_ROWS_TO_JUDGE_FILE:
        return
    limit = f"The limit is {MAX_BAD_SHARE:.0%}."

    # First, because the values of these rows were never read.
    wrong_length = sum(row.has_wrong_length for row in rows)
    if wrong_length > len(rows) * MAX_BAD_SHARE:
        raise refuse(
            "too_many_bad_rows",
            f"{wrong_length:,} of {len(rows):,} rows have a different number of "
            f"cells than the header. {limit} Check for commas inside values without "
            "quotes, then upload again.",
        )
    for column in REQUIRED_COLUMNS:
        if not any(is_usable(column, row.cells.get(column, "")) for row in rows):
            raise refuse(
                "empty_columns",
                f"The {column} column has no usable values. Check the file and "
                "upload again.",
            )
    bad = len(read.rejected) + sum(has_impossible_value(row) for row in read.rows)
    if bad > len(rows) * MAX_BAD_SHARE:
        problems = (
            "no address, an impossible price or size, or the wrong number of cells"
            if wrong_length
            else "no address or an impossible price or size"
        )
        raise refuse(
            "too_many_bad_rows",
            f"{bad:,} of {len(rows):,} rows have {problems}. {limit} Check that the "
            "columns aren't mixed up, then upload again.",
        )


def has_impossible_value(row: CleanRow) -> bool:
    return any(cell.level == Level.IMPOSSIBLE for cell in row.cells.values())
