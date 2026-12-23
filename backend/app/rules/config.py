"""Every list and limit the cleaning rules use. Change a rule's values here.

This is apart from app/settings.py so the rules never touch the database URL.
"""

from decimal import Decimal

# Column names in a file. Capitals, spaces and underscores in them are ignored.
REQUIRED_COLUMNS = ("address", "city", "state", "list_price", "sqft", "source")
OPTIONAL_COLUMNS = (
    "record_id",
    "zip",
    "property_type",
    "beds",
    "baths",
    "year_built",
    "lot_sqft",
    "arv_estimate",
    "repair_estimate",
    "rent_estimate_monthly",
    "days_listed",
    "status",
    "listed_date",
)
# We know these but don't use them, so the report doesn't mention them.
UNUSED_COLUMNS = ("id",)

MAX_FILE_MB = 5
MAX_ROWS = 10_000
# Longer than any real value. Without this, a broken row could crash the import.
MAX_CELL_LENGTH = 300
# A file is refused when more than this share of its rows is bad.
MAX_BAD_SHARE = Decimal("0.30")
MIN_ROWS_TO_JUDGE_FILE = 10

# Cells that say "nothing here" in words. Compared in lower case.
BLANK_WORDS = frozenset({"n/a", "null", "none", "-"})

# The 50 states, DC and the five territories. A row whose state isn't here is
# rejected, so leaving out a real one would lose real houses.
STATE_CODES = {
    "alabama": "AL",
    "alaska": "AK",
    "arizona": "AZ",
    "arkansas": "AR",
    "california": "CA",
    "colorado": "CO",
    "connecticut": "CT",
    "delaware": "DE",
    "florida": "FL",
    "georgia": "GA",
    "hawaii": "HI",
    "idaho": "ID",
    "illinois": "IL",
    "indiana": "IN",
    "iowa": "IA",
    "kansas": "KS",
    "kentucky": "KY",
    "louisiana": "LA",
    "maine": "ME",
    "maryland": "MD",
    "massachusetts": "MA",
    "michigan": "MI",
    "minnesota": "MN",
    "mississippi": "MS",
    "missouri": "MO",
    "montana": "MT",
    "nebraska": "NE",
    "nevada": "NV",
    "new hampshire": "NH",
    "new jersey": "NJ",
    "new mexico": "NM",
    "new york": "NY",
    "north carolina": "NC",
    "north dakota": "ND",
    "ohio": "OH",
    "oklahoma": "OK",
    "oregon": "OR",
    "pennsylvania": "PA",
    "rhode island": "RI",
    "south carolina": "SC",
    "south dakota": "SD",
    "tennessee": "TN",
    "texas": "TX",
    "utah": "UT",
    "vermont": "VT",
    "virginia": "VA",
    "washington": "WA",
    "west virginia": "WV",
    "wisconsin": "WI",
    "wyoming": "WY",
    "district of columbia": "DC",
    "american samoa": "AS",
    "guam": "GU",
    "northern mariana islands": "MP",
    "puerto rico": "PR",
    "virgin islands": "VI",
}

# Every spelling of a city we know, and its proper name. Other cities are kept
# as they are and counted as unrecognised.
CITY_SPELLINGS = {
    "atlanta": "Atlanta",
    "dallas": "Dallas",
    "fort worth": "Fort Worth",
    "ft worth": "Fort Worth",
    "houston": "Houston",
    "indianapolis": "Indianapolis",
    "kansas city": "Kansas City",
    "kansas cty": "Kansas City",
    "memphis": "Memphis",
}

# Each type has its own short form. If two shared one, two streets would merge.
STREET_TYPES = {
    "avenue": "Ave",
    "boulevard": "Blvd",
    "circle": "Cir",
    "court": "Ct",
    "drive": "Dr",
    "highway": "Hwy",
    "lane": "Ln",
    "parkway": "Pkwy",
    "place": "Pl",
    "road": "Rd",
    "square": "Sq",
    "street": "St",
    "terrace": "Ter",
    "trail": "Trl",
}

DIRECTIONS = {
    "north": "N",
    "south": "S",
    "east": "E",
    "west": "W",
    "northeast": "NE",
    "northwest": "NW",
    "southeast": "SE",
    "southwest": "SW",
}

# Words that come before a unit. They all mean the same, so "Apt A" is "Unit A".
UNIT_WORDS = frozenset({"#", "apartment", "apt", "ste", "suite", "unit"})

# Price and ARV share these. $9,999,999 is itself impossible: it is a filler
# value, not a real price.
PRICE_MIN = Decimal(5_000)
PRICE_IMPOSSIBLE_FROM = Decimal(9_999_999)
# A price outside these shares of ARV is suspicious.
PRICE_LOW_SHARE_OF_ARV = Decimal("0.30")
PRICE_HIGH_SHARE_OF_ARV = Decimal("1.50")

# Outside MIN to MAX is impossible. The two ends of that range are suspicious.
SQFT_MIN = Decimal(300)
SQFT_SMALL_UP_TO = Decimal(500)
SQFT_LARGE_FROM = Decimal(10_000)
SQFT_MAX = Decimal(20_000)

# For beds and baths. Zero beds is a studio.
ROOMS_MIN = Decimal(0)
ROOMS_MAX = Decimal(20)
BATHS_STEP = Decimal("0.5")

# The latest year allowed is the year after the import.
YEAR_BUILT_MIN = Decimal(1700)

# How many clear dates with the same symbol it takes to trust their order.
CLEAR_DATES_NEEDED = 3

# Other names for a source we know, after tidying. We assume each pair is the
# same source. The raw row keeps the name the file used.
SOURCE_NAMES = {
    "Agent Listing": "Agent Spreadsheet",
    "Legacy System": "Legacy",
}

# Who to believe when values tie, best first. A source not listed ranks last.
# Agents and partners handle asking prices. The county records building facts.
PRICE_SOURCE_ORDER = (
    "Partner Feed",
    "Agent Spreadsheet",
    "Manual Entry",
    "Legacy",
    "County Records",
)
FACT_SOURCE_ORDER = (
    "County Records",
    "Partner Feed",
    "Agent Spreadsheet",
    "Manual Entry",
    "Legacy",
)
