"""Every list and limit the cleaning rules use. Change a rule's values here.

This is apart from app/settings.py so the rules never touch the database URL.
"""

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
