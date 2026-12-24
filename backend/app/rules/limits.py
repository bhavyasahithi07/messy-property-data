"""Judge whether a tidy value makes sense for a house.

Price and sqft get a verdict, because a person reviews them. The other checks
return the reason to treat a value as missing, or None when it is fine.
"""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum

from app.rules.config import (
    BATHS_STEP,
    PRICE_HIGH_SHARE_OF_ARV,
    PRICE_IMPOSSIBLE_FROM,
    PRICE_LOW_SHARE_OF_ARV,
    PRICE_MIN,
    ROOMS_MAX,
    ROOMS_MIN,
    SQFT_LARGE_FROM,
    SQFT_MAX,
    SQFT_MIN,
    SQFT_SMALL_UP_TO,
    YEAR_BUILT_MIN,
)

ZERO = Decimal(0)


class Level(StrEnum):
    FINE = "fine"
    SUSPICIOUS = "suspicious"
    IMPOSSIBLE = "impossible"
    MISSING = "missing"


@dataclass(frozen=True)
class Verdict:
    level: Level
    reason: str | None = None


def judge_price(price: Decimal, arv: Decimal | None) -> Verdict:
    reason = impossible_money("Price", price)
    if reason:
        return Verdict(Level.IMPOSSIBLE, reason)
    if arv is None or check_arv(arv):
        return Verdict(Level.FINE)
    # Multiplying instead of dividing by ARV means zero can never crash this.
    if price < arv * PRICE_LOW_SHARE_OF_ARV:
        share = f"under {PRICE_LOW_SHARE_OF_ARV:.0%}"
    elif price > arv * PRICE_HIGH_SHARE_OF_ARV:
        share = f"over {PRICE_HIGH_SHARE_OF_ARV:.0%}"
    else:
        return Verdict(Level.FINE)
    return Verdict(
        Level.SUSPICIOUS, f"Price {money(price)} is {share} of the {money(arv)} ARV"
    )


def judge_sqft(sqft: Decimal) -> Verdict:
    reason = outside("Sqft", sqft, SQFT_MIN, SQFT_MAX)
    if reason:
        return Verdict(Level.IMPOSSIBLE, reason)
    if sqft <= SQFT_SMALL_UP_TO:
        unusual = f"small ({SQFT_MIN:,} to {SQFT_SMALL_UP_TO:,})"
    elif sqft >= SQFT_LARGE_FROM:
        unusual = f"large ({SQFT_LARGE_FROM:,} to {SQFT_MAX:,})"
    else:
        return Verdict(Level.FINE)
    return Verdict(Level.SUSPICIOUS, f"Sqft {sqft:,} is unusually {unusual}")


def check_arv(arv: Decimal) -> str | None:
    return impossible_money("ARV", arv)


def check_beds(beds: Decimal) -> str | None:
    reason = outside("Beds", beds, ROOMS_MIN, ROOMS_MAX)
    return reason or not_whole("Beds", beds)


def check_baths(baths: Decimal) -> str | None:
    # The range comes first, because % fails on numbers over 28 digits.
    reason = outside("Baths", baths, ROOMS_MIN, ROOMS_MAX)
    if reason:
        return reason
    if baths % BATHS_STEP:
        return f"Baths {baths} is not a whole or half number"
    return None


def check_year_built(year: Decimal, import_date: date) -> str | None:
    latest = import_date.year + 1
    if year < YEAR_BUILT_MIN:
        return f"Year built {year} is below the {YEAR_BUILT_MIN} minimum"
    if year > latest:
        return f"Year built {year} is above the {latest} maximum"
    return not_whole("Year built", year)


def check_days_listed(days: Decimal) -> str | None:
    return f"Days listed {days} is below the 0 minimum" if days < ZERO else None


def check_repairs(repairs: Decimal) -> str | None:
    if repairs < ZERO:
        return f"Repairs {money(repairs)} is below the $0 minimum"
    return None


def check_rent(rent: Decimal) -> str | None:
    return f"Rent {money(rent)} is not above $0" if rent <= ZERO else None


def check_lot_size(lot_sqft: Decimal) -> str | None:
    return f"Lot size {lot_sqft:,} is not above 0" if lot_sqft <= ZERO else None


def impossible_money(name: str, amount: Decimal) -> str | None:
    if amount < PRICE_MIN:
        return f"{name} {money(amount)} is below the {money(PRICE_MIN)} minimum"
    if amount >= PRICE_IMPOSSIBLE_FROM:
        limit = money(PRICE_IMPOSSIBLE_FROM)
        return f"{name} {money(amount)} is at or above the {limit} limit"
    return None


def outside(name: str, value: Decimal, lowest: Decimal, highest: Decimal) -> str | None:
    if value < lowest:
        return f"{name} {value:,} is below the {lowest:,} minimum"
    if value > highest:
        return f"{name} {value:,} is above the {highest:,} maximum"
    return None


def not_whole(name: str, value: Decimal) -> str | None:
    if value != value.to_integral_value():
        return f"{name} {value} is not a whole number"
    return None


def money(amount: Decimal) -> str:
    sign = "-" if amount < ZERO else ""
    return f"{sign}${amount.copy_abs():,}"
