"""Turn one messy cell into one tidy value, or say why it can't be done.

These rules only read what is written. Whether a value makes sense for a house
is decided by the limits.
"""

import re
import string
import unicodedata
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum

from app.rules.config import BLANK_WORDS, SOURCE_NAMES, STATE_CODES

# Commas must sit between groups of three, so "1,50" is not read as 150.
NUMBER = re.compile(
    r"(?P<sign>-?)\$?(?P<whole>[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)"
    r"(?:\.(?P<fraction>[0-9]+))?(?: ?sqft)?",
    re.IGNORECASE,
)
ZIP = re.compile(r"(?P<five>[0-9]{5})(?:-[0-9]{4})?")


class Problem(StrEnum):
    BLANK = "blank"
    UNREADABLE = "unreadable"
    NO_HOUSE_NUMBER = "no house number"


@dataclass(frozen=True)
class Reading[T]:
    """A tidy value, or no value and the reason."""

    value: T | None
    problem: Problem | None = None


def read_text(cell: str) -> Reading[str]:
    # NFC because some computers save "ñ" as two characters and others as one.
    text = " ".join(unicodedata.normalize("NFC", cell).split()).strip('" ')
    if not text or text.lower() in BLANK_WORDS:
        return Reading(None, Problem.BLANK)
    return Reading(text)


def read_label(cell: str) -> Reading[str]:
    """Give a source, status or property type one spelling."""
    text = read_text(cell.replace("_", " ").replace("-", " "))
    if text.value is None:
        return text
    return Reading(string.capwords(text.value))


def read_source(cell: str) -> Reading[str]:
    label = read_label(cell)
    if label.value is None:
        return label
    return Reading(SOURCE_NAMES.get(label.value, label.value))


def read_number(cell: str) -> Reading[Decimal]:
    text = read_text(cell)
    if text.value is None:
        return Reading(None, text.problem)
    match = NUMBER.fullmatch(text.value)
    if not match:
        return Reading(None, Problem.UNREADABLE)
    whole = match["sign"] + match["whole"].replace(",", "")
    # Without this, 144000.0 and 144000 would look like different values when
    # two rows are compared.
    fraction = (match["fraction"] or "").rstrip("0")
    return Reading(Decimal(f"{whole}.{fraction}" if fraction else whole))


def read_state(cell: str) -> Reading[str]:
    text = read_text(cell)
    if text.value is None:
        return text
    if text.value.upper() in STATE_CODES.values():
        return Reading(text.value.upper())
    code = STATE_CODES.get(text.value.lower())
    return Reading(code) if code else Reading(None, Problem.UNREADABLE)


def read_zip(cell: str) -> Reading[str]:
    text = read_text(cell)
    if text.value is None:
        return text
    match = ZIP.fullmatch(text.value)
    return Reading(match["five"]) if match else Reading(None, Problem.UNREADABLE)
