"""Say what changed: from what, to what, by which rule and why.

A value that was already right, or a blank that stays blank, is not a change.
Neither is a value a person still has to decide.
"""

from collections.abc import Mapping
from dataclasses import dataclass

from app.rules.fixes import FixRule, as_text, row_fixes
from app.rules.format import read_text
from app.rules.merge import House, MergedValue, Rule
from app.rules.rows import Cell, CleanRow, Field


@dataclass(frozen=True)
class HistoryLine:
    field: str
    from_value: str | None
    to_value: str | None
    rule: str
    reason: str
    # The row the value came from. None when no single row supplied it.
    row_number: int | None


def row_history(original: Mapping[str, str], row: CleanRow) -> list[HistoryLine]:
    return [
        HistoryLine(
            field=column,
            from_value=original[column],
            to_value=tidy_text(row, column),
            rule=rule,
            reason=fix_reason(rule, row, column),
            row_number=row.origin.number,
        )
        for rule, column in row_fixes(original, row)
    ]


def tidy_text(row: CleanRow, column: str) -> str | None:
    places = {
        "address": row.address.text,
        "city": row.city.name,
        "state": row.key.state,
        "source": row.origin.source,
    }
    if column in places:
        return places[column]
    return cell_text(row.cells[Field(column)])


def fix_reason(rule: FixRule, row: CleanRow, column: str) -> str:
    if column == Field.LISTED_DATE:
        return f"How the date was read: {row.cells[Field.LISTED_DATE].note}"
    if rule == FixRule.CITY_SPELLING:
        return f"A known spelling of {row.city.name}"
    if rule == FixRule.SOURCE_NAME:
        return f"Another name for {row.origin.source}"
    return "The same value, written in the standard way"


def house_history(house: House) -> list[HistoryLine]:
    return [
        history_line(value)
        for value in house.history
        if value.rule != Rule.WAITING
        and any(cell_text(cell) != final_text(value) for cell in value.cells)
    ]


def history_line(value: MergedValue) -> HistoryLine:
    return HistoryLine(
        field=value.field,
        from_value=unused_values(value),
        to_value=final_text(value),
        rule=value.rule,
        reason=value.reason,
        row_number=source_row(value),
    )


def unused_values(value: MergedValue) -> str | None:
    unused = [
        (text, cell.origin.name)
        for cell in value.cells
        if (text := cell_text(cell)) not in (None, final_text(value))
    ]
    if len(unused) == 1:
        return unused[0][0]
    return ", ".join(f"{text} ({name})" for text, name in unused) or None


def source_row(value: MergedValue) -> int | None:
    if len(value.cells) == 1:
        return value.cells[0].origin.number
    # A file can use one record_id twice, so the value has to match as well.
    return next(
        (
            cell.origin.number
            for cell in value.cells
            if cell.origin.name == value.row and cell.value == value.value
        ),
        None,
    )


def final_text(value: MergedValue) -> str | None:
    return None if value.value is None else as_text(value.value)


def cell_text(cell: Cell) -> str | None:
    """The tidy value, or what the file said when there is none."""
    if cell.value is None:
        return read_text(cell.original).value
    return as_text(cell.value)
