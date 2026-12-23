"""Decide which house a row is about.

Two rows are the same house when their HouseKey is equal. When in doubt the
rules keep two houses apart, because a wrong merge can't be undone.
"""

import re
import string
from dataclasses import dataclass

from app.rules.config import (
    CITY_SPELLINGS,
    DIRECTIONS,
    STREET_TYPES,
    UNIT_WORDS,
)
from app.rules.format import Problem, Reading, read_text

# "12", "12B", "12-14" or "12.5". Not "42nd", which is a street name.
HOUSE_NUMBER = re.compile(r"[0-9]+(?:[A-Z]|[-/.][0-9A-Z]+)?", re.IGNORECASE)
# A dot between digits is kept, so unit 1.5 doesn't become unit 15.
DROPPED = re.compile(r"['’]|(?<![0-9])\.|\.(?![0-9])")
SPACED = re.compile(r"[^\w\s#/.-]|_")


@dataclass(frozen=True)
class Address:
    original: str
    street: str
    unit: str | None

    @property
    def text(self) -> str:
        return f"{self.street} Unit {self.unit}" if self.unit else self.street


@dataclass(frozen=True)
class City:
    name: str
    recognised: bool


@dataclass(frozen=True)
class HouseKey:
    street: str
    unit: str | None
    city: str
    state: str


def house_key(address: Address, city: City, state: str) -> HouseKey:
    return HouseKey(address.street, address.unit, city.name, state)


def read_address(cell: str) -> Reading[Address]:
    text = read_text(cell)
    if text.value is None:
        return Reading(None, text.problem)
    number, _, rest = drop_punctuation(text.value).partition(" ")
    if not HOUSE_NUMBER.fullmatch(number):
        return Reading(None, Problem.NO_HOUSE_NUMBER)
    words = rest.replace("-", " ").replace("#", " # ").split()
    if not words:
        return Reading(None, Problem.UNREADABLE)
    name, unit = split_unit(words)
    street = " ".join([number.upper(), *tidy_street_name(name)])
    return Reading(Address(original=cell, street=street, unit=unit))


def read_city(cell: str) -> Reading[City]:
    text = read_text(cell)
    if text.value is None:
        return Reading(None, text.problem)
    name = plain_name(text.value)
    if not name:
        return Reading(None, Problem.UNREADABLE)
    known = CITY_SPELLINGS.get(name.lower())
    if known:
        return Reading(City(known, recognised=True))
    return Reading(City(string.capwords(name), recognised=False))


def plain_name(text: str) -> str:
    return " ".join(drop_punctuation(text).replace("-", " ").split())


def drop_punctuation(text: str) -> str:
    return " ".join(SPACED.sub(" ", DROPPED.sub("", text)).split())


def split_unit(words: list[str]) -> tuple[list[str], str | None]:
    # Starts at the second word, because the first one names the street.
    for index in range(1, len(words)):
        if words[index].lower() not in UNIT_WORDS:
            continue
        unit = [word for word in words[index:] if word.lower() not in UNIT_WORDS]
        if unit:
            return words[:index], " ".join(unit).upper()
    return words, None


def tidy_street_name(words: list[str]) -> list[str]:
    """Shorten a direction at either end, then the street type.

    The last word goes first, so "North Ave West" keeps North as its name.
    """
    before: list[str] = []
    after: list[str] = []
    direction = short_form(words[-1], DIRECTIONS)
    if direction and has_a_name(words[:-1]):
        words, after = words[:-1], [direction]
    direction = short_form(words[0], DIRECTIONS)
    if direction and has_a_name(words[1:]):
        words, before = words[1:], [direction]
    street_type = short_form(words[-1], STREET_TYPES)
    if street_type and len(words) > 1:
        words, after = words[:-1], [street_type, *after]
    return [*before, *(word.capitalize() for word in words), *after]


def has_a_name(words: list[str]) -> bool:
    """False for "" and "St", so East St keeps its whole name."""
    if len(words) == 1:
        return short_form(words[0], STREET_TYPES) is None
    return bool(words)


def short_form(word: str, table: dict[str, str]) -> str | None:
    """Find a word's short form, whether it is written long or short."""
    for long, short in table.items():
        if word.lower() in (long, short.lower()):
            return short
    return None
