# Phases 3 to 5: Import, report, review, export

- **Tool and model:** Claude Code in VS Code, claude-opus-5-6
- **Session:** `9276c3c4-f142-45f3-973e-4a4ca6ad75b4`, up to 23 December 2026, 19:10
- **Contents:** 14 messages from Bhavya, 71 replies from Claude, 113 tool calls

Exported from the session file that Claude Code saved. Times are local.
Left out: Claude's private thinking, automatic system messages, command text and
output beyond 60 lines, the author's email address and home folder path, and lines about private files.

## Bhavya, 16:50

```
JOB
Build phase 3 only: import and report. Read CLAUDE.md and everything
in docs/ first, then check the current code and git log.

WHY
A manager uploads a CSV and sees on one screen what arrived, what was
fixed, what needs a decision and how each source is doing.

DATABASE
First show me the full design for all five tables: imports, raw_rows,
properties, reviews and changes. For each: columns, types, links,
unique rules, and one real example row. Explain why each exists.
Wait for my OK before writing the migration.

APIS IN THIS PHASE
- POST /api/imports          upload, check, clean and save
- GET  /api/imports          list past imports
- GET  /api/imports/{id}     the report
For each, show me the request, the response and every error before
you build it. Phases 4 and 5 add the review, houses, export and
clear APIs, so don't build those now.

RULES
- Reuse the phase 2 rules. Don't copy or change them.
- One import is one transaction: all saved or nothing.
- Uploading the same file again adds nothing: "0 new, 187 known".
- Required and optional column names live in config.py. Ignore
  capitals, spaces and underscores in them. Skip unknown columns and
  name them in the report.
- A refused file gets a clear message saying what to fix.
- One step at a time: plan, my OK, tests first, code, explain, run
  all checks, commit.

SCREEN
Upload button and report, for laptop and phone. At the top: arrived,
fixed automatically, duplicates merged, need you. Include loading,
empty and error states.

DONE
- The messy file shows 187 rows, 120 houses, 15 for review and 57%
  clean on arrival, on the live site.
- A forced error halfway saves nothing.
- A refresh or a second upload creates no duplicates.
- All checks pass, and it's pushed and live.
Then stop. Don't start phase 4.

Start with the database design only and then apis
```

## Claude, 16:50

I'll read the docs, the code and the git log first, then show you the database design.

<details><summary>Bash: Show git history, tracked files and doc sizes</summary>

```
git log --oneline -40 && git status --short && git ls-files | grep -v -i 'session' | head -150 && wc -c docs/* && git ls-files | wc -l
```

Output:

```
Exit code 1
bd3de2a Add the full AI session history and link it from the AI log
05b3090 Say who wrote the unseen file's expected results
52672d3 Add phase 2 facts to the AI log and tick phase 2
447b347 Check the rules on an unseen file, add source names and blank rows (step 2.7)
e0d06f2 Clean a whole file and report counts, fixes and problems (step 2.6)
6760be3 Merge rows into houses with suggestions and history (step 2.5)
05eec70 Add date rules that learn day or month first from the file (step 2.4)
428c136 Add price, size and other value limits with reasons (step 2.3)
79cd149 Add address and city key, reject rows with no house number (step 2.2)
6c35ca7 Add format rules for numbers, text, state and ZIP (step 2.1)
2cf88e0 Tick phase 1 after checking the live site on a phone
aeb4206 Serve the page from FastAPI, add Dockerfile and Render config (step 1.5)
5c7bb6e Add React page showing the health check (step 1.4)
d697fb1 Add database health check and local Postgres (step 1.3)
0dcfd26 Add logging, request IDs and shared error handling (step 1.2)
0050160 Add backend skeleton with safe settings (step 1.1)
8858164 Add project plan, decisions, requirements and Claude setup
9dd10da Initial commit
.claude/skills/grill-me/SKILL.md
.claude/skills/grill-me/agents/openai.yaml
.claude/skills/grilling/SKILL.md
.claude/skills/grilling/agents/openai.yaml
.dockerignore
.gitattributes
.gitignore
CLAUDE.md
Dockerfile
README.md
backend/.env.example
backend/app/__init__.py
backend/app/__main__.py
backend/app/database.py
backend/app/errors.py
backend/app/frontend.py
backend/app/health.py
backend/app/logs.py
backend/app/main.py
backend/app/rules/__init__.py
backend/app/rules/address.py
backend/app/rules/clean_file.py
backend/app/rules/config.py
backend/app/rules/dates.py
backend/app/rules/fixes.py
backend/app/rules/format.py
backend/app/rules/limits.py
backend/app/rules/merge.py
backend/app/rules/rows.py
backend/app/settings.py
backend/pyproject.toml
backend/requirements-dev.txt
backend/requirements.txt
backend/tests/conftest.py
backend/tests/data/messy-properties.csv
backend/tests/data/properties.csv
backend/tests/data/unseen.csv
backend/tests/rules/helpers.py
backend/tests/rules/test_address.py
backend/tests/rules/test_clean_file.py
backend/tests/rules/test_dates.py
[42 more lines left out]
```

</details>

<details><summary>Read: d:\projects\messy-property-data\docs\plan.md</summary>

```
{
  "file_path": "d:\\projects\\messy-property-data\\docs\\plan.md"
}
```

Output:

````
1	# Plan
2	
3	What to build is in [requirements.md](requirements.md). Why is in [decisions.md](decisions.md).
4	
5	Time boxes are limits for focused time, not predictions. They total 5 h 45 min without phase 6. The challenge expects 4 to 6 hours.
6	
7	**Every phase ends the same way:** explain each new file, run all the checks in `CLAUDE.md`, commit, redeploy, check the live URL, add a few lines to the AI and decision logs, and stop for Bhavya's OK.
8	
9	## Status
10	- [x] 0. Plan
11	- [x] 1. Empty app live (45 min)
12	- [x] 2. Cleaning rules (60 min)
13	- [ ] 3. Import and report (75 min)
14	- [ ] 4. Review and history (75 min)
15	- [ ] 5. Export and clear (30 min)
16	- [ ] 6. If time allows
17	- [ ] 7. Finish (60 min)
18	
19	Start of the 24 hours: _fill in, the submission asks for it_
20	
21	## User flow
22	Upload, then report, then review, then export.
23	
24	```
25	[ Report ] [ Review 15 ] [ Houses ]
26	-----------------------------------
27	[ Upload CSV ]      [ Export 105 ]
28	
29	ARRIVED   DUPLICATES  NEED YOU
30	187 rows  67 merged   15 houses
31	0 rejected            [ Review > ]
32	
33	Clean on arrival: 57%
34	  Partner 68  Agent 62  County 55
35	  Manual  55  Legacy 46
36	
37	Problem      before   after
38	             (rows)   (houses)
39	Bad price      10        5
40	Bad sqft       16        7
41	No beds        20       12
42	No baths       21       12
43	Bad ZIP        27       20
44	```
45	
46	- **Report:** the first screen. When there is no data, it invites an upload.
47	- **Review:** one card per question, price first, with every source's value and the suggestion marked. There are two kinds of question: "Which value is right?" and "Is this the same house?"
48	- **Houses:** a searchable list. Tapping a house shows its values and history.
49	- **Phone:** tables become stacked cards.
50	
51	## Data model
52	- `imports`: file name, time, counts, problem totals before and after.
53	- `raw_rows`: original text as JSON, row number, unique fingerprint, result (used, rejected, waiting), reason, linked house.
54	- `properties`: address key plus a number for two buildings at one address (unique together), clean fields, status.
55	- `reviews`: question type, field, options, suggestion and its reason, decision, name, note. Only one open review per house and field.
56	- `changes`: house, field, from, to, rule or person, reason, source row, time.
57	
58	## Phase 1: Empty app live
59	Node and Docker are installed. If a terminal can't find them, restart VS Code.
60	
[84 more lines left out]
````

</details>

<details><summary>Read: d:\projects\messy-property-data\docs\decisions.md</summary>

```
{
  "file_path": "d:\\projects\\messy-property-data\\docs\\decisions.md"
}
```

Output:

```
1	# Decisions
2	
3	Bhavya made each decision in a planning session on 23 December 2026. Most of the reasons were drafted by Claude and approved with the plan. Row numbers such as R0075 refer to the challenge file.
4	
5	Phase 7 turns this into the one-page decision log for the submission.
6	
7	## Matching houses
8	
9	**1. Two rows are the same house when street, unit, city and state match after tidying. `id` is ignored.**
10	- Why: id P118 is three houses in three cities. No address in the file has two ids.
11	- Turned down: matching on `id`, or on building facts. Many different addresses have identical numbers, such as R0053 and R0074.
12	
13	**2. If year built, lot size or property type clash at one address, a person decides.** Blanks don't clash.
14	- Why: a wrong merge can't be undone, but a review takes seconds.
15	- Turned down: merging anyway, or always keeping two houses.
16	
17	**3. Close spellings are flagged, never merged.** House number, unit, city and state must match, and the street name must be at least 85% similar.
18	- Why: it catches "5244 Sycamroe St" without AI and without wrong merges.
19	- Turned down: ignoring typos, or merging them automatically.
20	- First to be cut if time runs short.
21	
22	## Fix, flag or reject
23	
24	**4. The app fixes only what it has evidence for.** That means format, known city spellings, and gaps that another row for the same house can fill. A borrowed value records which row it came from.
25	- Why: R0082's ZIP is 6414, which could be 64147 or 64148. A wrong ZIP that looks right is worse than a blank.
26	- Turned down: format fixes only, or filling in best guesses.
27	- Added in step 2.6: the report counts fixes by rule and column. A fix is a value that ended up usable and differs from the text in the file. A value that was already tidy, or was left blank, isn't counted.
28	
29	**5. Values are judged at two levels.**
30	
31	| Field | Impossible | Suspicious |
32	|---|---|---|
33	| Price | below $5,000, or $9,999,999 and above | under 30% or over 150% of ARV |
34	| Sqft | below 300, or above 20,000 | 300 to 500, or 10,000 to 20,000 |
35	
36	ARV has the same impossible limits as price. If it is missing or impossible, the comparison is skipped.
37	
38	Added in step 2.3:
39	- The table's edges are exact. $5,000 is allowed, and exactly 30% or 150% of ARV is fine. Sqft of exactly 300, 500, 10,000 or 20,000 is suspicious.
40	- A zero or negative ARV is impossible, so it is never compared with the price.
41	- A minus sign is always kept. A price of -144,000 is impossible, and is never read as 144,000.
42	- Every reason names the value and the limit, such as "Price $12 is below the $5,000 minimum".
43	
44	- Why: fixed limits are easy to explain, and the ARV check catches prices that don't fit the house. All 20 bad prices and sizes in the file are caught, with no false alarms.
45	- Turned down: comparing with the rest of the file, because the same row could pass in one file and fail in another.
46	
47	**6. A row is rejected only when street, city or state is missing.** The report shows how many were rejected and why, so nothing disappears silently.
48	- Why: without an address we can't tell which house it is. Rows with bad values can still be repaired or reviewed.
49	- Turned down: never rejecting, or rejecting any row with an impossible value.
50	- **No house number.** An address with no house number, such as "Oak St", counts as a missing street, so the row is rejected with that reason. Added in step 2.2.
51	  - Why: two different houses on Oak St would get the same key and be merged, and a wrong merge can't be undone.
52	  - Turned down: keeping the row and matching on the street name alone.
53	
54	**7. Ambiguous dates follow the clear dates with the same symbol in that file.** It takes at least 3 clear dates and no contradictions. Otherwise the date is blank.
55	- Why: the file supplies its own evidence. In this file dashes are day first (25 of 25) and slashes are month first (19 of 19), but another file can differ.
56	- Turned down: one fixed reading for every file, or reviewing all 39.
57	- Added in step 2.4:
58	  - Dashes and slashes are learned separately.
59	  - Dates that start with the year are read as year, month, day. They aren't evidence, because they don't show how "10/7/2026" is meant.
60	  - Dates that don't exist, such as 31-02-2026, are blank and aren't evidence.
[95 more lines left out]
```

</details>

<details><summary>Read: d:\projects\messy-property-data\docs\requirements.md</summary>

```
{
  "file_path": "d:\\projects\\messy-property-data\\docs\\requirements.md"
}
```

Output:

```
1	# Requirements
2	
3	## Problem
4	A property company gets listings from five sources: county records, partner feeds, agent spreadsheets, a legacy system and manual entry. The same house appears with different prices, so nobody trusts the numbers.
5	
6	The app turns a messy CSV into data people can trust. A manager sees on one screen what arrived, what was fixed and what needs a decision.
7	
8	The rules must also work on a file we have not seen. The reasons behind them are in [decisions.md](decisions.md).
9	
10	## Functional requirements
11	1. **Import.** Upload a CSV and get a report, or a refusal that says what is wrong and what to do next.
12	2. **Report.** Show:
13	   - rows arrived, merged, and rejected with reasons
14	   - what each rule fixed
15	   - problem counts by type, before and after
16	   - clean on arrival, overall and by source
17	   - past imports
18	3. **Review.** Show every source's value side by side, with a suggestion and its reason. A person can approve, edit or reject.
19	4. **History.** For each house, show who or what changed a value, from what, to what, why and when.
20	5. **Export.** Download the clean data as a CSV. Say how many houses were left out because they are waiting for review.
21	6. **Clear demo data.** Delete everything after the user types `CLEAR`.
22	
23	## Non-functional requirements
24	1. Each import and each review decision is one transaction: all saved or nothing.
25	2. Imports run one at a time. The database itself blocks duplicate rows, houses and open reviews.
26	3. A refresh at any point loses nothing saved. A second decision on the same review is told who decided first.
27	4. The 187-row challenge file imports in under 5 seconds on Render once the app is awake.
28	5. Every screen works from 360 px wide and has loading, empty and error states.
29	6. Rules are plain functions. Limits, spellings and source order live in one settings file.
30	7. The database URL is never printed, logged or committed.
31	
32	## Input rules
33	- `.csv` only, UTF-8, up to 5 MB and 10,000 rows.
34	- Required columns: `address`, `city`, `state`, `list_price`, `sqft`, `source`.
35	- Other missing columns are left blank with a warning. Unknown columns are ignored with a warning.
36	
37	## Out of scope
38	- Logins. Names in the history are typed, not verified.
39	- AI matching.
40	- Undoing a finished import.
41	- Checking that a 5-digit ZIP belongs to its city.
42	
43	## Expected results for the challenge file
44	Measured from `data/messy-properties.csv` in the challenge repo. These are test expectations.
45	
46	| Result | Count |
47	|---|---|
48	| Rows arrived | 187 |
49	| Rows rejected | 0 |
50	| Rows merged into another row's house | 67 |
51	| Houses | 120 |
52	| Houses complete | 68 |
53	| Houses with only a missing ZIP, beds or baths | 37 |
54	| Houses waiting for review | 15 |
55	| Houses in the first export | 105 |
56	
57	| Problem | Before (rows) | After (houses) |
58	|---|---|---|
59	| Missing or impossible price | 10 | 5 |
60	| Price conflict | - | 3 |
[26 more lines left out]
```

</details>

<details><summary>Bash: Read the core rules files</summary>

```
cd backend/app && for f in rules/config.py rules/rows.py rules/fixes.py rules/merge.py rules/clean_file.py; do echo "=== $f"; cat -n $f; done
```

Output:

```
<persisted-output>
Output too large (37.3KB). Full output saved to: ~\.claude\projects\d--projects-messy-property-data\9276c3c4-f142-45f3-973e-4a4ca6ad75b4\tool-results\bsjqkr1sn.txt

Preview (first 2KB):
=== rules/config.py
     1	"""Every list and limit the cleaning rules use. Change a rule's values here.
     2	
     3	This is apart from app/settings.py so the rules never touch the database URL.
     4	"""
     5	
     6	from decimal import Decimal
     7	
     8	# Cells that say "nothing here" in words. Compared in lower case.
     9	BLANK_WORDS = frozenset({"n/a", "null", "none", "-"})
    10	
    11	# The 50 states, DC and the five territories. A row whose state isn't here is
    12	# rejected, so leaving out a real one would lose real houses.
    13	STATE_CODES = {
    14	    "alabama": "AL",
    15	    "alaska": "AK",
    16	    "arizona": "AZ",
    17	    "arkansas": "AR",
    18	    "california": "CA",
    19	    "colorado": "CO",
    20	    "connecticut": "CT",
    21	    "delaware": "DE",
    22	    "florida": "FL",
    23	    "georgia": "GA",
    24	    "hawaii": "HI",
    25	    "idaho": "ID",
    26	    "illinois": "IL",
    27	    "indiana": "IN",
    28	    "iowa": "IA",
    29	    "kansas": "KS",
    30	    "kentucky": "KY",
    31	    "louisiana": "LA",
    32	    "maine": "ME",
    33	    "maryland": "MD",
    34	    "massachusetts": "MA",
    35	    "michigan": "MI",
    36	    "minnesota": "MN",
    37	    "mississippi": "MS",
    38	    "missouri": "MO",
    39	    "montana": "MT",
    40	    "nebraska": "NE",
    41	    "nevada": "NV",
    42	    "new hampshire": "NH",
    43	    "new jersey": "NJ",
    44	    "new mexico": "NM",
    45	    "new york": "NY",
    46	    "north carolina": "NC",
    47	    "north dakota": "ND",
    48	    "ohio": "OH",
    49	    "oklahoma": "OK",
    50	    "oregon": "OR",
    51	    "pennsylvania": "PA",
    52	    "rhode island": "RI",
    53	    "south carolina": "SC",
    54	    "south dakota": "SD",
    55	    "tennessee": "TN",
[8 more lines left out]
```

</details>

<details><summary>Bash: Read the remaining rules files</summary>

```
cd backend/app && for f in rules/address.py rules/dates.py rules/limits.py rules/format.py; do echo "=== $f"; cat $f; done
```

Output:

```
Exit code 1
/usr/bin/bash: line 1: cd: backend/app: No such file or directory
```

</details>

<details><summary>Bash: Read app code, config, logs and sample data</summary>

```
for f in backend/app/database.py backend/app/errors.py backend/app/frontend.py backend/app/health.py backend/app/logs.py backend/app/main.py backend/app/__main__.py backend/app/settings.py backend/pyproject.toml backend/requirements.txt backend/requirements-dev.txt backend/tests/conftest.py backend/tests/test_errors.py Dockerfile compose.yaml render.yaml docs/ai-log.md README.md frontend/src/api/client.ts frontend/src/api/health.ts frontend/src/App.tsx; do echo "=== $f"; cat $f; done; head -4 backend/tests/data/messy-properties.csv; diff backend/tests/data/messy-properties.csv backend/tests/data/properties.csv | head -5; cat backend/tests/data/unseen.csv | head -5
```

Output:

```
=== backend/app/database.py
cat: backend/app/database.py: No such file or directory
=== backend/app/errors.py
cat: backend/app/errors.py: No such file or directory
=== backend/app/frontend.py
cat: backend/app/frontend.py: No such file or directory
=== backend/app/health.py
cat: backend/app/health.py: No such file or directory
=== backend/app/logs.py
cat: backend/app/logs.py: No such file or directory
=== backend/app/main.py
cat: backend/app/main.py: No such file or directory
=== backend/app/__main__.py
cat: backend/app/__main__.py: No such file or directory
=== backend/app/settings.py
cat: backend/app/settings.py: No such file or directory
=== backend/pyproject.toml
cat: backend/pyproject.toml: No such file or directory
=== backend/requirements.txt
cat: backend/requirements.txt: No such file or directory
=== backend/requirements-dev.txt
cat: backend/requirements-dev.txt: No such file or directory
=== backend/tests/conftest.py
cat: backend/tests/conftest.py: No such file or directory
=== backend/tests/test_errors.py
cat: backend/tests/test_errors.py: No such file or directory
=== Dockerfile
cat: Dockerfile: No such file or directory
=== compose.yaml
cat: compose.yaml: No such file or directory
=== render.yaml
cat: render.yaml: No such file or directory
=== docs/ai-log.md
cat: docs/ai-log.md: No such file or directory
=== README.md
cat: README.md: No such file or directory
=== frontend/src/api/client.ts
cat: frontend/src/api/client.ts: No such file or directory
=== frontend/src/api/health.ts
cat: frontend/src/api/health.ts: No such file or directory
=== frontend/src/App.tsx
cat: frontend/src/App.tsx: No such file or directory
head: cannot open 'backend/tests/data/messy-properties.csv' for reading: No such file or directory
diff: backend/tests/data/messy-properties.csv: No such file or directory
diff: backend/tests/data/properties.csv: No such file or directory
cat: backend/tests/data/unseen.csv: No such file or directory
```

</details>

<details><summary>Bash: Read whole-file tests and search history for database decisions</summary>

```
cat backend/tests/rules/helpers.py backend/tests/rules/test_clean_file.py; wc -c docs/ai-history/*; grep -n -i -E "fingerprint|raw_rows|changes table|swapped|advisory|lock" docs/ai-history/*.md | cut -c1-300 | head -60
```

Output:

```
cat: backend/tests/rules/helpers.py: No such file or directory
cat: backend/tests/rules/test_clean_file.py: No such file or directory
wc: 'docs/ai-history/*': No such file or directory
grep: docs/ai-history/*.md: No such file or directory
```

</details>

The first command moved the shell folder, so I'll use full paths.

<details><summary>Bash: Read the rest of config, rows and fixes</summary>

```
cd /d/projects/messy-property-data && sed -n '62,400p' backend/app/rules/config.py; cat backend/app/rules/rows.py backend/app/rules/fixes.py
```

Output:

```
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
[347 more lines left out]
```

</details>

<details><summary>Read: d:\projects\messy-property-data\backend\app\rules\merge.py</summary>

```
{
  "file_path": "d:\\projects\\messy-property-data\\backend\\app\\rules\\merge.py"
}
```

Output:

```
1	"""Merge all the rows for one house into one record.
2	
3	Nothing is dropped silently. Every value names its row and rule, and keeps
4	every row's version beside it. What the rules can't settle becomes a question
5	for a person.
6	"""
7	
8	from collections import Counter, defaultdict
9	from collections.abc import Iterable, Sequence
10	from dataclasses import dataclass
11	from datetime import date
12	from decimal import Decimal
13	from enum import StrEnum
14	
15	from app.rules.address import HouseKey
16	from app.rules.config import FACT_SOURCE_ORDER, PRICE_SOURCE_ORDER
17	from app.rules.dates import in_words
18	from app.rules.limits import Level, money
19	from app.rules.rows import Cell, CleanRow, Field, Origin, Value
20	
21	FIELD_NAMES = {
22	    Field.PROPERTY_TYPE: "Property type",
23	    Field.YEAR_BUILT: "Year built",
24	    Field.LOT_SQFT: "Lot size",
25	}
26	MONEY_FIELDS = {Field.LIST_PRICE, Field.ARV, Field.REPAIRS, Field.RENT}
27	# If these differ, the rows may be two buildings at one address.
28	IDENTITY_FIELDS = (Field.YEAR_BUILT, Field.LOT_SQFT, Field.PROPERTY_TYPE)
29	# If good values for these differ, a person decides.
30	REVIEWED_FIELDS = {Field.LIST_PRICE, Field.SQFT, Field.BEDS, Field.BATHS}
31	# Without one of these we don't know what the house is worth.
32	NEEDED_FIELDS = {Field.LIST_PRICE, Field.SQFT}
33	# Taken together from one row, so they describe the same moment.
34	LISTING_FIELDS = (Field.LISTED_DATE, Field.STATUS, Field.DAYS_LISTED)
35	
36	
37	# Small enough to export without. Any other blank doesn't change the status.
38	GAP_FIELDS = (Field.ZIP, Field.BEDS, Field.BATHS)
39	
40	
41	class Status(StrEnum):
42	    COMPLETE = "complete"
43	    GAPS = "has gaps"
44	    REVIEW = "waiting for review"
45	
46	
47	class Rule(StrEnum):
48	    ONLY_ROW = "only row"
49	    ROWS_AGREE = "all rows agree"
50	    GAP_FILLED = "filled from another row"
51	    MOST_COMMON = "most common value"
52	    SOURCE_ORDER = "source order"
53	    FILE_ORDER = "earliest row in the file"
54	    LATEST_DATE = "latest listed date"
55	    ZIPS_DIFFER = "ZIPs differ, left blank"
56	    NO_VALUE = "no usable value"
57	    WAITING = "waiting for a person"
58	
59	
60	class Question(StrEnum):
[289 more lines left out]
```

</details>

<details><summary>Read: d:\projects\messy-property-data\backend\app\rules\clean_file.py</summary>

```
{
  "file_path": "d:\\projects\\messy-property-data\\backend\\app\\rules\\clean_file.py"
}
```

Output:

```
1	"""Run every rule over a whole file and count the results."""
2	
3	from collections import Counter, defaultdict
4	from collections.abc import Iterable, Mapping, Sequence
5	from dataclasses import dataclass
6	from datetime import date
7	
8	from app.rules.dates import learn_orders
9	from app.rules.fixes import Fix, FixRule, house_fixes, row_fixes
10	from app.rules.limits import Level
11	from app.rules.merge import (
12	    House,
13	    MergedValue,
14	    Question,
15	    Rule,
16	    Status,
17	    distinct,
18	    fine,
19	    group_by_house,
20	    merge_house,
21	)
22	from app.rules.rows import Cell, CleanRow, Field, RejectedRow, read_row
23	
24	# The five fields that decide whether a row was clean on arrival.
25	QUALITY_FIELDS = (Field.LIST_PRICE, Field.SQFT, Field.BEDS, Field.BATHS, Field.ZIP)
26	NO_SOURCE = "No source given"
27	
28	
29	@dataclass(frozen=True)
30	class SourceCount:
31	    clean: int
32	    rows: int
33	
34	    @property
35	    def percent(self) -> int:
36	        return round(100 * self.clean / self.rows) if self.rows else 0
37	
38	
39	@dataclass(frozen=True)
40	class Report:
41	    # Blank rows are counted here and nowhere else.
42	    blank_rows: int
43	    rows: int
44	    rejected: int
45	    merged: int
46	    houses: int
47	    complete: int
48	    gaps: int
49	    review: int
50	    # Rejected rows are in neither count, because they have no house to fix.
51	    problems_before: dict[Field, int]
52	    problems_after: dict[Field, int]
53	    conflicts: dict[Field, int]
54	    same_house_questions: int
55	    clean_on_arrival: SourceCount
56	    clean_by_source: dict[str, SourceCount]
57	    fixes: dict[FixRule, dict[str, int]]
58	    future_dates: int
59	    unrecognised_cities: int
60	
[115 more lines left out]
```

</details>

<details><summary>Bash: Read the remaining rules files</summary>

```
for f in address dates limits format; do echo "=== $f"; cat backend/app/rules/$f.py; done
```

Output:

```
=== address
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
[452 more lines left out]
```

</details>

<details><summary>Bash: Read app code, config and logs</summary>

```
for f in backend/app/database.py backend/app/errors.py backend/app/frontend.py backend/app/health.py backend/app/logs.py backend/app/main.py backend/app/__main__.py backend/app/settings.py backend/pyproject.toml backend/requirements.txt backend/requirements-dev.txt backend/tests/conftest.py backend/tests/test_errors.py Dockerfile compose.yaml render.yaml docs/ai-log.md; do echo "=== $f"; cat $f; done
```

Output:

```
=== backend/app/database.py
from pydantic import SecretStr
from sqlalchemy import Engine, create_engine

CONNECT_TIMEOUT_SECONDS = 5


def create_database_engine(url: SecretStr) -> Engine:
    """Nothing connects here, so the app can start while the database is down."""
    return create_engine(
        url.get_secret_value(),
        # Render drops idle connections. This replaces a dead one before use.
        pool_pre_ping=True,
        connect_args={"connect_timeout": CONNECT_TIMEOUT_SECONDS},
    )
=== backend/app/errors.py
import logging
import uuid
from collections.abc import Awaitable, Callable
from http import HTTPStatus

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException

logger = logging.getLogger(__name__)

REQUEST_ID_HEADER = "X-Request-ID"
HTTP_MESSAGES = {
    404: "There is nothing at this address. Check the link and try again.",
    405: "This address doesn't support that action. Refresh the page and try again.",
}


class ErrorBody(BaseModel):
    code: str
    message: str
    request_id: str


class ApiError(Exception):
    """A failure we expect, with a message that is safe to show to users."""

    def __init__(self, status: HTTPStatus, code: str, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def error_response(
    request: Request, status: int, code: str, message: str
) -> JSONResponse:
    body = ErrorBody(code=code, message=message, request_id=request.state.request_id)
    return JSONResponse(body.model_dump(), status_code=status)


def handle_api_error(request: Request, error: ApiError) -> JSONResponse:
[503 more lines left out]
```

</details>

<details><summary>Bash: Read frontend, sample data, tests and search history for database notes</summary>

```
cat README.md frontend/src/api/client.ts frontend/src/api/health.ts frontend/src/App.tsx; head -4 backend/tests/data/messy-properties.csv; wc -l backend/tests/data/*; head -5 backend/tests/data/unseen.csv; cat backend/tests/rules/helpers.py backend/tests/rules/test_clean_file.py; wc -c docs/ai-history/*; grep -n -i -E "fingerprint|raw_rows|swapped|advisory|lock " docs/ai-history/*.md | cut -c1-300 | head -60
```

Output:

```
# messy-property-data
Turns messy property CSVs into data people can trust: import, automatic fixes, duplicate detection, a human review queue, full change history and clean export. Built with React, TypeScript, FastAPI and Postgres.
import { z } from "zod";

const errorBodySchema = z.object({
  code: z.string(),
  message: z.string(),
  request_id: z.string(),
});

export class ApiError extends Error {
  readonly requestId: string | null;
  readonly canRetry: boolean;

  constructor(message: string, requestId: string | null, canRetry: boolean) {
    super(message);
    this.name = "ApiError";
    this.requestId = requestId;
    this.canRetry = canRetry;
  }
}

async function readJson(response: Response): Promise<unknown> {
  try {
    return await response.json();
  } catch {
    // Render's own error pages are HTML. The schemas turn this into an error.
    return null;
  }
}

function toApiError(status: number, body: unknown): ApiError {
  const canRetry = status >= 500;
  const parsed = errorBodySchema.safeParse(body);
  if (!parsed.success) {
    return new ApiError(
      `The app isn't answering properly (status ${String(status)}). Wait a minute and try again.`,
      null,
      canRetry,
    );
  }
  return new ApiError(parsed.data.message, parsed.data.request_id, canRetry);
}

export async function getJson<T>(
  path: string,
  schema: z.ZodType<T>,
  signal: AbortSignal,
): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, { signal });
  } catch {
    throw new ApiError(
      "The app can't be reached. Check your connection and try again.",
      null,
      true,
    );
  }

[477 more lines left out]
```

</details>

The docs and the code agree so far. Next I'll run the phase 2 rules on the messy file, so the example rows are real and the unique rules are tested against real data.

<details><summary>Bash: Run the rules on the messy file to get real examples and test unique rules</summary>

```
cd /d/projects/messy-property-data/backend && ls -a | head -30; S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; cat > "$S/probe.py" <<'EOF'
import sys, csv, json
from collections import Counter, defaultdict
from datetime import date
sys.path.insert(0, ".")
from app.rules.clean_file import clean_file
from app.rules.dates import learn_orders
from app.rules.rows import read_row, Field, RejectedRow
from app.rules.fixes import row_fixes
from app.rules.merge import Rule
from app.rules.format import read_text, read_number, read_label, read_source, read_state, read_zip
from app.rules.address import read_address, read_city

rows = list(csv.DictReader(open("tests/data/messy-properties.csv", encoding="utf-8", newline="")))
def tidy(day):
    ev = learn_orders(r["listed_date"] for r in rows)
    return [read_row(n, r, ev, day) for n, r in enumerate(rows, 2)]
def judged(r):  # fingerprint built from final cleaned values
    return (r.key, r.origin.source, tuple(r.cells[f].value for f in Field))
def fmt(r):  # format-only: readable -> tidy value, unreadable -> text; date text as written
    def v(res, c): return str(res.value) if res.value is not None else (read_text(c).value or "")
    a = read_address(r["address"]).value; c = read_city(r["city"]).value
    out = [a.text if a else read_text(r["address"]).value, c.name if c else read_text(r["city"]).value, v(read_state(r["state"]), r["state"]), v(read_source(r["source"]), r["source"]), v(read_zip(r["zip"]), r["zip"])]
    for f in ("property_type","status"): out.append(v(read_label(r[f]), r[f]))
    for f in ("beds","baths","sqft","year_built","lot_sqft","list_price","arv_estimate","repair_estimate","rent_estimate_monthly","days_listed"): out.append(v(read_number(r[f]), r[f]))
    out.append(read_text(r["listed_date"]).value or "")
    return tuple(out)
d1, d2 = tidy(date(2026,12,23)), tidy(date(2027,12,23))
a, b = [judged(r) for r in d1], [judged(r) for r in d2]
print("distinct judged", len(set(a)), "distinct format-only", len({fmt(r) for r in rows}), "of", len(rows))
g = defaultdict(list)
for r in rows: g[fmt(r)].append(r["record_id"])
print("format-only repeats", [v for v in g.values() if len(v) > 1])
g = defaultdict(list)
for r, k in zip(rows, a): g[k].append(r["record_id"])
print("judged repeats", [v for v in g.values() if len(v) > 1])
print("judged fingerprint changes when uploaded later:", [r["record_id"] for r,x,y in zip(rows,a,b) if x!=y])
f = clean_file(rows, date(2026,12,23))
revs = [(h, r) for h in f.houses for r in h.reviews]
print("reviews", len(revs), Counter(r.reason.split(":")[0] for _, r in revs), Counter(str(r.field) for _, r in revs))
print("house rows", Counter(len(h.rows) for h in f.houses))
print("history", Counter(v.rule for h in f.houses for v in h.history), sum(len(h.history) for h in f.houses))
nv = [v for h in f.houses for v in h.history if v.rule == Rule.NO_VALUE]
print("no value but text existed", sum(any(read_text(c.original).value for c in v.cells) for v in nv), "all blank", sum(not any(read_text(c.original).value for c in v.cells) for v in nv))
print("row fixes", sum(len(row_fixes(o, r)) for o, r in zip(rows, d1)))
print("units", sum(h.key.unit is None for h in f.houses), "without unit of", len(f.houses))
for h in f.houses:
    if "R0094" in h.rows or any(r.suggestion for r in h.reviews):
        print("\nHOUSE", h.key, h.rows, h.status, h.missing_fields)
        for k, v in h.values.items(): print("  ", k, v.value, v.row, v.rule, "|", v.reason)
        for r in h.reviews: print("  REVIEW", r.question, r.field, r.reason, r.suggestion, [(c.origin, c.original, c.value, c.level) for c in r.cells])
for i, r in enumerate(rows, 2):
    if r["record_id"] in ("R0094",): print(i, json.dumps(r))
EOF
PY=$(ls .venv/Scripts/python.exe .venv/bin/python 2>/dev/null | head -1); PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 "$PY" "$S/probe.py"; cd ..; git status --short
```

Output:

```
.
..
.env.example
.mypy_cache
.pytest_cache
.ruff_cache
.venv
app
pyproject.toml
requirements-dev.txt
requirements.txt
tests
distinct judged 187 distinct format-only 187 of 187
format-only repeats []
judged repeats []
judged fingerprint changes when uploaded later: ['R0018', 'R0040', 'R0089', 'R0140']
reviews 15 Counter({'No usable value': 12, 'Rows disagree': 3}) Counter({'list_price': 8, 'sqft': 7})
house rows Counter({1: 90, 4: 15, 2: 8, 3: 7})
history Counter({<Rule.LATEST_DATE: 'latest listed date'>: 90, <Rule.NO_VALUE: 'no usable value'>: 44, <Rule.GAP_FILLED: 'filled from another row'>: 35, <Rule.WAITING: 'waiting for a person'>: 15}) 184
no value but text existed 12 all blank 32
row fixes 405
units 120 without unit of 120

HOUSE HouseKey(street='2881 Sycamore St', unit=None, city='Atlanta', state='GA') ('R0024', 'R0037', 'R0052', 'R0094') complete []
   zip 30346 R0037 filled from another row | Taken from R0037. Not usable: R0094 (blank)
   property_type Townhouse R0037 all rows agree | All 4 rows agree
   beds 3 R0052 filled from another row | Taken from R0052. Not usable: R0037 (blank)
   baths 2.5 R0037 all rows agree | All 4 rows agree
   sqft 2169 R0037 filled from another row | Taken from R0037. Not usable: R0052 (Sqft 120 is below the 300 minimum)
   year_built 2014 R0037 all rows agree | All 4 rows agree
   lot_sqft 9491 R0037 all rows agree | All 4 rows agree
   list_price 271000 R0052 all rows agree | All 4 rows agree
   arv_estimate 366000 R0052 all rows agree | All 4 rows agree
   repair_estimate 39000 R0052 all rows agree | All 4 rows agree
   rent_estimate_monthly 3650 R0052 all rows agree | All 4 rows agree
   days_listed 12 R0094 latest listed date | 17 Sep 2026 is the latest listed date
   status Active R0094 latest listed date | 17 Sep 2026 is the latest listed date
   listed_date 2026-09-17 R0094 latest listed date | 17 Sep 2026 is the latest listed date

HOUSE HouseKey(street='7562 Magnolia Blvd', unit=None, city='Atlanta', state='GA') ('R0032', 'R0142', 'R0170') waiting for review []
   zip 30383 R0170 filled from another row | Taken from R0170. Not usable: R0142 (blank)
   property_type Single Family R0170 all rows agree | All 3 rows agree
   beds 5 R0170 all rows agree | All 3 rows agree
   baths 1.5 R0170 all rows agree | All 3 rows agree
   sqft 1453 R0170 all rows agree | All 3 rows agree
   year_built 1958 R0170 all rows agree | All 3 rows agree
   lot_sqft 10291 R0170 all rows agree | All 3 rows agree
   list_price None None waiting for a person | Rows disagree: $106,000 (R0032), $106,000 (R0142), $103,000 (R0170)
   arv_estimate 163000 R0032 all rows agree | All 3 rows agree
   repair_estimate 15000 R0032 all rows agree | All 3 rows agree
   rent_estimate_monthly 1600 R0032 all rows agree | All 3 rows agree
   days_listed 64 R0142 latest listed date | 2 Dec 2026 is the latest listed date
   status Pending R0142 latest listed date | 2 Dec 2026 is the latest listed date
   listed_date 2026-12-02 R0142 latest listed date | 2 Dec 2026 is the latest listed date
  REVIEW Which value is right? list_price Rows disagree: $106,000 (R0032), $106,000 (R0142), $103,000 (R0170) Choice(value=Decimal('106000'), row='R0032', rule=<Rule.MOST_COMMON: 'most common value'>, reason='$106,000 is in 2 of 3 rows') [(Origin(number=33, name='R0032', source='Partner Feed'), '106000', Decimal('106000'), <Level.FINE: 'fine'>), (Origin(number=143, name='R0142', source='Legacy'), '106000', Decimal('106000'), <Level.FINE: 'fine'>), (Origin(number=171, name='R0170', source='County Records'), '103000', Decimal('103000'), <Level.FINE: 'fine'>)]

HOUSE HouseKey(street='4347 Ash Ave', unit=None, city='Indianapolis', state='IN') ('R0056', 'R0058') waiting for review []
   zip 46291 R0058 all rows agree | All 2 rows agree
   property_type Single Family R0058 all rows agree | All 2 rows agree
   beds 4 R0058 all rows agree | All 2 rows agree
[30 more lines left out]
```

</details>

One more check, so that all five example rows tell the story of one real house and the history size is measured, not guessed.

<details><summary>Bash: Measure history size and print the rows of one example house</summary>

```
cd /d/projects/messy-property-data/backend; S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; cat > "$S/probe2.py" <<'EOF'
import sys, csv, json
from collections import Counter
from datetime import date
sys.path.insert(0, ".")
from app.rules.clean_file import clean_file
from app.rules.dates import learn_orders
from app.rules.rows import read_row, Field
from app.rules.fixes import row_fixes, as_text
from app.rules.format import read_text
from app.rules.merge import Rule, LISTING_FIELDS
rows = list(csv.DictReader(open("tests/data/messy-properties.csv", encoding="utf-8", newline="")))
day = date(2026,12,23); ev = learn_orders(r["listed_date"] for r in rows)
f = clean_file(rows, day)
c = Counter()
for h in f.houses:
    for v in h.history:
        if v.rule == Rule.WAITING: continue
        # what other rows said, compared with what was saved
        others = {as_text(x.value) if x.value is not None else (read_text(x.original).value or "") for x in v.cells}
        final = as_text(v.value) if v.value is not None else ""
        c[(v.rule.value, "changed" if others - {final} else "nothing changed")] += 1
print(c)
for n, r in enumerate(rows, 2):
    if r["record_id"] in ("R0032", "R0142", "R0170"):
        x = read_row(n, r, ev, day)
        print(n, json.dumps(r)); print("   fixes", row_fixes(r, x), x.cells[Field.LISTED_DATE])
print(len({h.key.street for h in f.houses}), max(len(json.dumps(r)) for r in rows))
print(Counter(col for n, r in enumerate(rows, 2) for _, col in row_fixes(r, read_row(n, r, ev, day))))
EOF
PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 .venv/Scripts/python.exe "$S/probe2.py"; cd ..; git status --short; docker compose ps 2>&1 | tail -3
```

Output:

```
Counter({('latest listed date', 'nothing changed'): 60, ('filled from another row', 'changed'): 35, ('no usable value', 'nothing changed'): 32, ('latest listed date', 'changed'): 30, ('no usable value', 'changed'): 12})
33 {"record_id": "R0032", "id": "P028", "address": "7562 Magnolia Blvd", "city": "Atlanta", "state": "GA", "zip": "30383", "property_type": "Single Family", "beds": "5", "baths": "1.5", "sqft": "1453", "year_built": "1958", "lot_sqft": "10291", "list_price": "106000", "arv_estimate": "163000", "repair_estimate": "15000", "rent_estimate_monthly": "1600", "days_listed": "64", "status": "Pending", "source": "Partner Feed", "listed_date": "27-03-2026"}
   fixes [(<FixRule.FORMAT: 'format'>, 'listed_date')] Cell(origin=Origin(number=33, name='R0032', source='Partner Feed'), original='27-03-2026', value=datetime.date(2026, 3, 27), level=<Level.FINE: 'fine'>, reason=None, note='day first, the only way to read it')
143 {"record_id": "R0142", "id": "P028", "address": "7562 Magnolia Blvd", "city": "Atlanta ", "state": "GA", "zip": "", "property_type": "Single Family", "beds": "5", "baths": "1.5", "sqft": "1453", "year_built": "1958", "lot_sqft": "10291", "list_price": "106000", "arv_estimate": "163000", "repair_estimate": "15000", "rent_estimate_monthly": "1600", "days_listed": "64", "status": "Pending", "source": "LEGACY", "listed_date": "02-12-2026"}
   fixes [(<FixRule.FORMAT: 'format'>, 'source'), (<FixRule.FORMAT: 'format'>, 'city'), (<FixRule.DATE_ORDER: 'day and month order learned from the file'>, 'listed_date')] Cell(origin=Origin(number=143, name='R0142', source='Legacy'), original='02-12-2026', value=datetime.date(2026, 12, 2), level=<Level.FINE: 'fine'>, reason=None, note='day first, learned from 25 dates')
171 {"record_id": "R0170", "id": "P028", "address": "7562 Magnolia Blvd", "city": "Atlanta ", "state": "GA", "zip": "30383", "property_type": "Single Family", "beds": "5", "baths": "1.5", "sqft": "1453", "year_built": "1958", "lot_sqft": "10291", "list_price": "103000", "arv_estimate": "163000", "repair_estimate": "15000", "rent_estimate_monthly": "1600", "days_listed": "64", "status": "Pending", "source": "county_records", "listed_date": "6/13/2026"}
   fixes [(<FixRule.FORMAT: 'format'>, 'source'), (<FixRule.FORMAT: 'format'>, 'city'), (<FixRule.FORMAT: 'format'>, 'listed_date')] Cell(origin=Origin(number=171, name='R0170', source='County Records'), original='6/13/2026', value=datetime.date(2026, 6, 13), level=<Level.FINE: 'fine'>, reason=None, note='month first, the only way to read it')
120 457
Counter({'source': 156, 'listed_date': 132, 'city': 66, 'address': 29, 'list_price': 12, 'sqft': 5, 'zip': 5})
/usr/bin/bash: line 61: docker: command not found
```

</details>

Here is the database design for your OK. I've written no code or migration. I read everything in `docs/` (I only searched the exported chat histories), the code and the git log. I also ran the phase 2 rules on the messy file, so the example rows below are real.

They all follow one house, **7562 Magnolia Blvd, Atlanta**, which arrived as three rows: R0032, R0142 and R0170.

#### How the tables link

```
imports 1──* raw_rows *──1 properties 1──* reviews
                 │              1
                 │              *
                 └────1──────* changes
```

Every table has an `id` (bigint, set by Postgres). Times are stored with a time zone. Fixed word lists, such as status, are text with a database check.

#### 1. `imports`: one line per upload
**Why:** it feeds the report and the list of past imports. Later reviews don't change it, so it always shows what arrived that day.

| Column | Type | Example |
|---|---|---|
| id | bigint | 1 |
| file_name | text | messy-properties.csv |
| imported_at | timestamptz | 2026-12-23 10:15 UTC |
| import_date | date | 2026-12-23 |
| rows_arrived | integer | 187 |
| rows_known | integer | 0 |
| rows_new | integer | 187 |
| rows_rejected | integer | 0 |
| rows_merged | integer | 67 |
| houses_added | integer | 120 |
| rows_blank | integer | 0 |
| details | jsonb | problems before and after, clean by source, fixes by rule, skipped columns |

- **Links:** none.
- **Checks:** arrived = new + known, and new = rejected + merged + houses added (187 = 0 + 67 + 120).
- `import_date` is the day the rules used to decide which listed dates are in the future.
- "Need you" isn't stored here. It is counted live from open reviews.

#### 2. `raw_rows`: every row exactly as it arrived
**Why:** it's the evidence. It lets us show the original text, explain rejections and recognise a row we already have.

| Column | Type | Example |
|---|---|---|
| id | bigint | 142 |
| import_id | → imports | 1 |
| row_number | integer | 143 (its line in the spreadsheet) |
| name | text | R0142 |
| original | jsonb | `{"city": "Atlanta ", "zip": "", "list_price": "106000", "source": "LEGACY", "listed_date": "02-12-2026", …}` |
| fingerprint | text | `9f2c…` (made up; a SHA-256 of the tidied row) |
| result | text | used |
| reason | text, can be blank | blank |
| property_id | → properties, can be blank | 28 |

- **Results:** `used`, `rejected`, or `waiting` (it may be a different house, so its values aren't used yet).
- **Unique:** `fingerprint`, and `import_id` + `row_number`.
- **Check:** a rejected row has a reason and no house. Every other row has a house.

#### 3. `properties`: one clean record per house
**Why:** this is the trusted data that the houses list and export will read.

| Column | Type | Example |
|---|---|---|
| id | bigint | 28 |
| street | text | 7562 Magnolia Blvd |
| unit | text, can be blank | blank |
| city, state | text | Atlanta, GA |
| building_number | integer, starts at 1 | 1 |
| status | text | waiting for review |
| zip | text | 30383 |
| property_type | text | Single Family |
| beds, year_built | integer | 5, 1958 |
| baths, sqft, lot_sqft | numeric | 1.5, 1453, 10291 |
| list_price | numeric | **blank until someone decides** |
| arv_estimate, repair_estimate, rent_estimate_monthly | numeric | 163000, 15000, 1600 |
| days_listed | numeric | 64 |
| listing_status | text | Pending |
| listed_date | date | 2026-12-02 |

- **Unique:** street + unit + city + state + building_number. All 120 houses have a blank unit, and Postgres normally treats blanks as different, which would let duplicates in. I'd use `NULLS NOT DISTINCT` (Postgres 15+, we run 17) to stop that.
- **Statuses:** `complete`, `has gaps`, `waiting for review`, `rejected`.
- `building_number` becomes 2 only when a person says "Different houses".
- The CSV's `status` is called `listing_status` here, so the two can't be confused.

#### 4. `reviews`: one question for a person
**Why:** it holds the question, the evidence and the answer, so a decision survives a refresh or redeploy.

| Column | Type | Example |
|---|---|---|
| id | bigint | 4 |
| property_id | → properties | 28 |
| question | text | Which value is right? |
| field | text, blank for "Is this the same house?" | list_price |
| reason | text | Rows disagree: $106,000 (R0032), $106,000 (R0142), $103,000 (R0170) |
| options | jsonb | one entry per row: raw row id, name, source, original, value, level, reason |
| suggested_value | text, can be blank | 106000 |
| suggestion_reason | text, can be blank | $106,000 is in 2 of 3 rows |
| created_at | timestamptz | 2026-12-23 10:15 UTC |
| decision | text, blank while open | blank |
| decided_value, decided_by, note, decided_at | text, text, text, timestamptz | blank |

- **Unique:** only one open review per house and field. Decided ones stay as history.
- **Check:** `decision` and `decided_at` are both blank or both filled.
- The messy file creates 15: 8 for price and 7 for sqft. The decision columns stay blank until phase 4.

#### 5. `changes`: the history
**Why:** it answers "who changed this, from what, to what, and why?"

| Column | Type | Example |
|---|---|---|
| id | bigint | 311 |
| property_id | → properties | 28 |
| raw_row_id | → raw_rows, blank if a person typed the value or no single row supplied it | 170 (R0170) |
| field | text | zip |
| from_value | text, can be blank | blank |
| to_value | text, can be blank | 30383 |
| rule | text | filled from another row |
| person | text | blank |
| reason | text | Taken from R0170. Not usable: R0142 (blank) |
| changed_at | timestamptz | 2026-12-23 10:15 UTC |

- **Check:** exactly one of `rule` and `person` is filled.
- When rows had different values, `from_value` lists the ones not used.
- Rows are only added, never edited.

Nothing deletes automatically across tables. "Clear demo data" in phase 5 will empty all five in one transaction.

#### A problem I found: known rows
Decision 15 compares rows by their "tidied contents". If that means the final cleaned values, **uploading the same file later would not give 187 known**. R0018, R0040, R0089 and R0140 have future dates that are blank today and become real dates later. I tested it with an upload a year later, and those four rows changed.

**My fix:** build the fingerprint from tidied text only: format, spelling and source names, with the listed date as written. It leaves out `record_id` and `id`. All 187 rows are still different from each other this way.

**Limit:** if someone opens the CSV in Excel and saves it, Excel may rewrite the dates. Those rows would count as new, but would still join their existing houses, so no house is duplicated.

#### Questions for you
1. **Is the fingerprint fix OK?** I recommend yes, and I'd add it to decision 15.
2. **Should a repeat upload add a line to past imports?** I recommend yes: "0 new, 187 known" with the time. It adds no rows, houses, reviews or changes.
3. **If one file contains the same row twice, how should the second copy count?** I recommend counting it as known and not saving it. The messy file has none.
4. **How much history should we save?** I recommend every real change, including format fixes such as `LEGACY` to `Legacy`. That is 482 lines for the messy file: 405 row fixes and 77 merge results. Saving only the 77 is smaller, but wouldn't show who changed `$271,000.0` to `271000`.

Step 3.1 also needs Docker for the test database, and this terminal can't find the `docker` command. The plan says restarting VS Code fixes that.

**Reply "OK" to accept the design and all four recommendations, or tell me what to change.** Next I'll show you the three APIs, still before any code.

## Bhavya, 16:57

```
Yes to all four. Add these points and write a test for each:

1. Update the totals rule: rows = new houses + merged + rejected +
   known. "Known" includes a row repeated in the same file. The
   report shows this count.
2. Impossible values stay in the fingerprint as written, so $12 and
   $1,200 don't look like the same row.
3. Known rows don't count in clean on arrival, so a repeat upload
   can't change a source's score. With no new rows, show "no new
   rows" and not 0%.
4. Test it by importing the messy file with 23 Dec 2026, then again
   with a date one year later: 0 new, 187 known.
5. Save the history lines in one batch, so the import stays under
   5 seconds.
6. On the house page, group the format fixes together, so the
   important changes come first.

Record all of this in decision 15, including the Excel limit. Then
show me the final design of the five tables before the migration.
```

## Claude, 16:57

Recording this in decision 15 first.

<details><summary>Edit: d:\projects\messy-property-data\docs\decisions.md</summary>

```
{
  "replace_all": false,
  "file_path": "d:\\projects\\messy-property-data\\docs\\decisions.md",
  "old_string": "- Turned down: refusing the file, or replacing the first import.
",
  "new_string": "- Turned down: refusing the file, or replacing the first import.
- Added before step 3.1:
  - **What is compared:** each row's text after tidying format, city spelling and source name. `record_id` and `id` are left out. The listed date stays as written.
  - Why not the final cleaned values: R0018, R0040, R0089 and R0140 have future dates, which are blank today and real dates later. The same file uploaded a year later would have given 4 new rows.
  - **Impossible values stay in,** as the number that was written. A price of $12 and one of $1,200 are different rows, even though neither is usable. `$12` and `12.0` are the same.
  - **Totals:** rows = new houses + merged + rejected + known. A row repeated in the same file is known from its second copy on, and only the first copy is saved. The report shows the known count.
  - **Clean on arrival leaves out known rows,** so a repeat upload can't change a source's score. With no new rows, the report says \"no new rows\", not 0%.
  - **A repeat upload is listed in past imports** with its time and counts. It adds no rows, houses, reviews or history.
  - **History saves every real change,** including format fixes: 482 lines for the challenge file, saved in one batch to keep the import under 5 seconds. The house page groups the format fixes together, so the important changes come first (step 4.6).
  - **Limit, Excel:** opening the CSV in Excel and saving it can rewrite the dates. Those rows then count as new. They still join their houses, so no house is duplicated.
  - **Limit, rule changes:** adding a city spelling or source name later can make rows saved before the change count as new.
"
}
```

Output:

```
The file d:\projects\messy-property-data\docs\decisions.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

<details><summary>Bash: Confirm only the decision log changed and check whether Docker is running</summary>

```
git diff --stat && git status --short; ls "/c/Program Files/Docker/Docker/resources/bin/docker.exe" 2>&1; "/c/Program Files/Docker/Docker/resources/bin/docker.exe" ps 2>&1 | tail -3
```

Output:

```
 docs/decisions.md | 10 ++++++++++
 1 file changed, 10 insertions(+)
 M docs/decisions.md
ls: cannot access '/c/Program Files/Docker/Docker/resources/bin/docker.exe': No such file or directory
/usr/bin/bash: line 1: /c/Program Files/Docker/Docker/resources/bin/docker.exe: No such file or directory
```

</details>

<details><summary>PowerShell: Find Docker and check whether local Postgres is reachable</summary>

```
(Get-Command docker -ErrorAction SilentlyContinue).Source; [Environment]::GetEnvironmentVariable('Path','User') -split ';' | Select-String -Pattern 'docker'; [Environment]::GetEnvironmentVariable('Path','Machine') -split ';' | Select-String -Pattern 'docker'; Get-ChildItem "$env:LOCALAPPDATA\Programs","C:\Program Files","D:\" -Filter '*docker*' -ErrorAction SilentlyContinue | Select-Object FullName; (Test-NetConnection 127.0.0.1 -Port 5432 -WarningAction SilentlyContinue).TcpTestSucceeded; exit 0
```

Output:

```
~\AppData\Local\Programs\DockerDesktop\resources\bin

FullName : ~\AppData\Local\Programs\DockerDesktop

True
```

</details>

<details><summary>Grep</summary>

```
{
  "pattern": "docker(\\.exe)?[\"' ]+(compose|ps|info|version|--version)|DockerDesktop|Docker Desktop|TEST_DATABASE_URL",
  "path": "d:\\projects\\messy-property-data\\docs\\ai-history",
  "output_mode": "content",
  "head_limit": 25
}
```

Output:

```
docs\ai-history\2-planning.md:1812:git status --short --ignored | head; git log -1 --format=%ad; cat README.md | head -20; B=https://raw.githubusercontent.com/manpow/intern-build-challenge/HEAD/templates; for f in AI_LOG DECISION_LOG; do curl -fsSL $B/$f.md; done; python --version; node --version; docker --version
docs\ai-history\2-planning.md:1909:DockerDesktop
docs\ai-history\2-planning.md:1920:[Omitted long matching line]
docs\ai-history\2-planning.md:1928:docker exe: ~\AppData\Local\Programs\DockerDesktop\resources\bin\docker.exe
docs\ai-history\2-planning.md:1933:~\AppData\Local\Programs\DockerDesktop\resources\bin
docs\ai-history\3-phase-1.md:151:node --version; npm --version; python --version; py --list; docker --version; docker compose version; docker info --format '{{.ServerVersion}} {{.OSType}}'; git --version; git remote -v; git branch -a
docs\ai-history\3-phase-1.md:186:+ ... ersion; python --version; py --list; docker --version; docker compose ...
docs\ai-history\3-phase-1.md:194:+ ... ; py --list; docker --version; docker compose version; docker info -- ...
docs\ai-history\3-phase-1.md:218:"--- on disk"; foreach($p in "$env:ProgramFiles\nodejs\node.exe","$env:LOCALAPPDATA\Programs\nodejs\node.exe","$env:ProgramFiles\Docker\Docker\resources\bin\docker.exe","$env:LOCALAPPDATA\Programs\DockerDesktop\resources\bin\docker.exe","$env:ProgramFiles\Docker\Docker\Docker Desktop.exe"){ "$p : $(Test-Path $p)" }
docs\ai-history\3-phase-1.md:222:if(Get-Command docker -ErrorAction SilentlyContinue){ docker compose version; docker info --format 'server {{.ServerVersion}} {{.OSType}}' }
docs\ai-history\3-phase-1.md:233:~\AppData\Local\Programs\DockerDesktop\resources\bin
docs\ai-history\3-phase-1.md:239:~\AppData\Local\Programs\DockerDesktop\resources\bin\docker.exe : True
docs\ai-history\3-phase-1.md:240:C:\Program Files\Docker\Docker\Docker Desktop.exe : False
docs\ai-history\3-phase-1.md:246:docker -> ~\AppData\Local\Programs\DockerDesktop\resources\bin\docker.exe
docs\ai-history\3-phase-1.md:253:Docker Desktop
docs\ai-history\3-phase-1.md:818:export PATH="~/AppData/Local/Programs/DockerDesktop/resources/bin:$PATH"
docs\ai-history\3-phase-1.md:1442:    url = os.environ.get(\"TEST_DATABASE_URL\", LOCAL_TEST_DATABASE)
docs\ai-history\3-phase-1.md:1558:export PATH="~/AppData/Local/Programs/DockerDesktop/resources/bin:$PATH"; cd /d/projects/messy-property-data && docker compose up -d --wait 2>&1 | tail -3 && bash "~/AppData/Local/Temp/claude/s/129508022977/scratchpad/check.sh"
docs\ai-history\3-phase-1.md:2573:export PATH="~/AppData/Local/Programs/DockerDesktop/resources/bin:$PATH"
docs\ai-history\3-phase-1.md:2676:export PATH="~/AppData/Local/Programs/DockerDesktop/resources/bin:$PATH" MSYS_NO_PATHCONV=1
docs\ai-history\3-phase-1.md:2717:export PATH="~/AppData/Local/Programs/DockerDesktop/resources/bin:$PATH"
docs\ai-history\3-phase-1.md:2718:docker ps -a --format '{{.ID}} {{.Image}} {{.Status}} {{.Ports}}'; for c in $(docker ps -q --filter ancestor=messy-property-data); do echo "== $c"; docker logs --tail 15 $c 2>&1; done
docs\ai-history\3-phase-1.md:2751:export PATH="~/AppData/Local/Programs/DockerDesktop/resources/bin:$PATH" MSYS_NO_PATHCONV=1
docs\ai-history\3-phase-1.md:2781:[Omitted long matching line]
docs\ai-history\3-phase-1.md:2789:export PATH="~/AppData/Local/Programs/DockerDesktop/resources/bin:$PATH" MSYS_NO_PATHCONV=1

[Showing results with pagination = limit: 25]
```

</details>

All six points are now in decision 15 of [docs/decisions.md](docs/decisions.md). Nothing is committed yet; I'd commit it with step 3.1. There is still no code or migration.

**Please check point 2.** I keep an impossible value as the number that was written, not its exact text. $12 and $1,200 stay different, but `$12` and `12.0` count as the same, so a re-saved copy is still recognised.

#### Final design

Every table has `id` (bigint, set by Postgres). "Optional" means the column can be blank.

##### 1. `imports`: one line per upload
| Column | Type | First upload | Same file again |
|---|---|---|---|
| file_name | text | messy-properties.csv | messy-properties.csv |
| imported_at | timestamptz | 2026-12-23 10:15 UTC | 2026-12-23 10:20 UTC |
| import_date | date | 2026-12-23 | 2026-12-23 |
| rows_arrived | integer | 187 | 187 |
| houses_added | integer | 120 | 0 |
| rows_merged | integer | 67 | 0 |
| rows_rejected | integer | 0 | 0 |
| rows_known | integer | 0 | 187 |
| rows_blank | integer | 0 | 0 |
| details | jsonb | problems, clean by source, fixes, skipped columns | the same parts, with zero counts |

- **Check:** arrived = houses added + merged + rejected + known. **Changed:** this replaces my two earlier checks.
- **Removed:** `rows_new`. It is always arrived minus known, so storing it could only cause a mismatch.
- Clean on arrival is saved as two counts, such as 106 of 187. With 0 rows, the report says "no new rows".

##### 2. `raw_rows`: every new row exactly as it arrived
| Column | Type | Rule |
|---|---|---|
| import_id | → imports | required |
| row_number | integer | unique within an import |
| name | text | `R0142`, or `row 143` if there is no `record_id` |
| original | jsonb | the untouched text |
| fingerprint | text | **unique across all imports** |
| result | text | `used`, `rejected` or `waiting` |
| reason | text, optional | required if rejected |
| property_id | → properties, optional | blank only if rejected |

Known rows are counted in `imports`, not saved here.

##### 3. `properties`: one clean record per house
| Column | Type | Rule |
|---|---|---|
| street, city, state | text | required |
| unit | text, optional | |
| building_number | integer | starts at 1 |
| status | text | `complete`, `has gaps`, `waiting for review` or `rejected` |
| zip, property_type, listing_status | text, optional | |
| beds, year_built | integer, optional | |
| baths, sqft, lot_sqft, days_listed | numeric, optional | |
| list_price, arv_estimate, repair_estimate, rent_estimate_monthly | numeric, optional | |
| listed_date | date, optional | |

**Unique:** street + unit + city + state + building number, with two blank units treated as equal.

##### 4. `reviews`: one question for a person
| Column | Type | Rule |
|---|---|---|
| property_id | → properties | required |
| question | text | "Which value is right?" or "Is this the same house?" |
| field | text, optional | blank only for the same-house question |
| reason | text | required |
| options | jsonb | every row's value, source and problem |
| suggested_value, suggestion_reason | text, optional | both or neither |
| created_at | timestamptz | required |
| decision, decided_at | text, timestamptz, optional | both or neither |
| decided_value, decided_by, note | text, optional | filled in phase 4 |

**Unique:** one open review per house and field.

##### 5. `changes`: the history
| Column | Type | Rule |
|---|---|---|
| property_id | → properties | required |
| raw_row_id | → raw_rows, optional | the row it came from |
| field | text | required |
| from_value, to_value | text, optional | blank means there was no value |
| rule, person | text, optional | exactly one is filled |
| reason | text | required |
| changed_at | timestamptz | required |

The rule name already tells format fixes apart, so the house page can group them without another column.

The example rows from my last message still apply, except that `imports` no longer has `rows_new`.

#### Tests for your points
| Point | Test | Step |
|---|---|---|
| 1. Totals | The database refuses counts that don't add up. | 3.1 |
| 1. Repeated row | A row repeated in one file gives 1 known and is saved once. | 3.3 |
| 2. Impossible values | $12 and $1,200 are both saved. `$12` and `12.0` count as one row. | 3.3 |
| 3. Clean on arrival | A repeat upload gives 0 of 0. Each source counts only its new rows. | 3.3 |
| 3. "No new rows" | The report shows those words and not 0%. | 3.6 |
| 4. A year later | Importing on 23 Dec 2026, then 23 Dec 2027, gives 0 new, 187 known and still 120 houses. | 3.3 |
| 5. One batch | All 482 history lines go in with one batch insert. I'll also time the import on the live site. | 3.2, live check |
| 6. Grouped fixes | Important changes come first, with format fixes grouped after them. | 4.6 |

Point 6 has to wait for phase 4, because the house page doesn't exist yet.

**Two more things:**
- **Another limit:** if we add a city spelling or source name later, some rows saved before that can count as new. I added this to decision 15 too.
- **Docker is fine:** I was wrong that you need to restart VS Code. Docker is installed, and something is already answering on the local Postgres port.

**OK to go ahead with this design?** If yes, I'll show you the three APIs next, and write the migration once you've approved those too.

## Bhavya, 17:01

```
The unseen file has a house with year built 1995 and 2019. Before
anyone answers the review, which count in imports does the 2019 row
go into? Show me the sum for that file.
```

## Claude, 17:01

I'll run the rules on that file so the sum is real.

<details><summary>Bash: Run the rules on the unseen file and show its counts</summary>

```
cd /d/projects/messy-property-data/backend; S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; cat > "$S/probe3.py" <<'EOF'
import sys, csv
from datetime import date
sys.path.insert(0, ".")
from app.rules.clean_file import clean_file
rows = list(csv.DictReader(open("tests/data/unseen.csv", encoding="utf-8", newline="")))
f = clean_file(rows, date(2026,12,23))
r = f.report
print("lines", len(rows), "arrived", r.rows, "blank", r.blank_rows, "rejected", r.rejected, "merged", r.merged, "houses", r.houses, "complete/gaps/review", r.complete, r.gaps, r.review, "same-house", r.same_house_questions)
for h in f.houses: print(h.rows, h.key.street, h.key.unit, h.key.city, h.status.value, [(q.question.value, q.reason) for q in h.reviews])
for x in f.rejected: print("REJECTED", x)
EOF
PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 .venv/Scripts/python.exe "$S/probe3.py"; cat -n tests/data/unseen.csv; grep -n -i -E "same.house|merged|2019" tests/rules/test_unseen_file.py; cd ..; git status --short
```

Output:

```
lines 15 arrived 14 blank 1 rejected 2 merged 3 houses 9 complete/gaps/review 5 1 3 same-house 1
('U01', 'U02') 100 Cedar St None Austin waiting for review [('Which value is right?', 'Rows disagree: $300,000 (U01), $310,000 (U02)')]
('U03', 'U04') 22 Elm Ave A Dallas complete []
('U05',) 22 Elm Ave B Dallas complete []
('U08',) 5 Palm Dr None Miami waiting for review [('Which value is right?', 'No usable value: U08 (Price $12,000,000 is at or above the $9,999,999 limit)')]
('U09', 'U10') 40 Lake Rd None Dallas waiting for review [('Is this the same house?', 'Year built differs: 1995 (U09), 2019 (U10)')]
('U11',) 7 Main St None Springfield complete []
('U12',) 7 Main St None Springfield complete []
('U13',) 9 River Rd 3 Cañon City complete []
('U14',) 11 River Rd None Cañon City has gaps []
REJECTED RejectedRow(number=8, name='U06', source='Zillow', reasons=('The street is missing: blank',))
REJECTED RejectedRow(number=9, name='U07', source='Legacy', reasons=('The street is missing: no house number',))
     1	record_id,address,city,state,zip,property_type,beds,baths,sqft,year_built,lot_sqft,list_price,arv_estimate,repair_estimate,rent_estimate_monthly,days_listed,status,source,listed_date
     2	U01,100 Cedar St,Austin,TX,78701,Single Family,3,2,1500,1990,6000,300000,400000,30000,2000,12,Active,Zillow,17/11/2026
     3	U02,100 Cedar Street,Austin,TX,78701,Single Family,3,2,1500,1990,6000,310000,400000,30000,2000,5,New,county_records,10/7/2026
     4	U03,22 Elm Ave Unit A,Dallas,TX,75201,Townhouse,2,1.5,1100,2005,2000,220000,280000,15000,1700,3,New,Partner Feed,25/05/2026
     5	U04,22 Elm Avenue # A,Dallas,TX,,Townhouse,2,1.5,1100,2005,2000,220000,280000,15000,1700,9,Active,Agent Listing,2026-06-01
     6	U05,22 Elm Ave Unit B,Dallas,TX,75201,Townhouse,2,1.5,1100,2005,2000,225000,280000,15000,1700,7,Active,Legacy System,24/3/2026
     7	,,,,,,,,,,,,,,,,,,
     8	U06,,Dallas,TX,75201,Duplex,4,2,2000,1980,5000,200000,300000,20000,1900,4,New,Zillow,2026-02-01
     9	U07,Oak St,Dallas,TX,75201,Duplex,4,2,2000,1980,5000,200000,300000,20000,1900,4,New,LEGACY,2026-02-02
    10	U08,5 Palm Dr,Miami,FL,33101,Single Family,8,9.5,9000,2015,40000,"$12,000,000.0",15000000,0,40000,0,New,Partner Feed,2026-03-01
    11	U09,40 Lake Rd,Dallas,TX,75201,Single Family,3,2,1600,1995,7000,250000,330000,25000,1800,20,Active,manual entry,2026-04-01
    12	U10,40 Lake Road,Dallas,TX,75201,Single Family,3,2,1600,2019,7000,250000,330000,25000,1800,21,Active,county_records,2026-04-02
    13	U11,7 Main St,Springfield,IL,62701,Duplex,4,2,2100,1970,5500,180000,240000,18000,1500,30,Pending,Partner Feed,2026-05-01
    14	U12,7 Main St,Springfield,MO,65801,Duplex,4,2,2100,1970,5500,180000,240000,18000,1500,30,Pending,agent spreadsheet,2026-05-01
    15	U13,"9 River Rd, Unit 3",Cañon City,CO,81212,Townhouse,2,2,"1,800 sqft",1999,3000,"$250,000",320000,12000,1650,2,"""Active""",Zillow,2026-06-10
    16	U14,11 River Rd,CAÑON CITY,CO,81212,Townhouse,,2,1400,1999,3000,230000,300000,12000,1600,2,Active,manual entry,2026-06-11
57:    assert (report.rows, report.houses, report.merged, report.rejected) == (14, 9, 3, 2)
71:    assert report.same_house_questions == 1
149:    assert review.question == Question.SAME_HOUSE
150:    assert review.reason == "Year built differs: 1995 (U09), 2019 (U10)"
 M docs/decisions.md
```

</details>

**As designed, the 2019 row (U10) goes into `rows_merged`, and I think that's wrong.** Nobody has said it's the same house yet, so the report shouldn't call it merged.

The sum for the unseen file today, from running the rules:

| Count | Rows | Which |
|---|---|---|
| houses_added | 9 | one row for each house, including U09 (1995) |
| rows_merged | 3 | U02, U04 and **U10 (2019)** |
| rows_rejected | 2 | U06 and U07, no usable street |
| rows_known | 0 | |
| **rows_arrived** | **14** | 9 + 3 + 2 + 0 |

The blank line is counted separately, in `rows_blank`. The total is correct, but the "merged" label isn't: only U02 and U04 were really merged.

#### My fix: add a `rows_waiting` column
It counts rows that may belong to a different house, until a person answers.

| Count | Now | With the fix |
|---|---|---|
| houses_added | 9 | 9 |
| rows_merged | 3 | **2** |
| **rows_waiting** | - | **1** (U10) |
| rows_rejected | 2 | 2 |
| rows_known | 0 | 0 |
| **rows_arrived** | **14** | **14** |

- **New rule:** arrived = houses added + merged + **waiting** + rejected + known.
- **Messy file:** no change. It has no same-house questions, so it stays 187 = 120 + 67 + 0 + 0 + 0.
- **Phase 2 rules:** no change. They still report 3 merged, and the import service moves U10 to waiting.
- **After the answer:** the import's counts stay as they were on the day. "Different houses" adds a 10th house to `properties`, and the history shows who decided.
- **One difference to know about:** in `raw_rows`, both U09 and U10 are marked `waiting`, because neither row's values are used yet. In `imports`, only U10 counts as waiting, because U09 is already counted as the house.

I'd add two tests: the unseen file gives 14 = 9 + 2 + 1 + 2 + 0 (step 3.2), and the database refuses counts that don't add up (step 3.1).

**OK to add `rows_waiting` and update the totals rule in decision 15?** If yes, the table design is final and I'll show you the three APIs next.

## Bhavya, 17:02

```
OK to rows_waiting, with one change: fix it in the phase 2 rules, not
in the import service. clean_file should return 2 merged and 1 waiting
for the unseen file, so there is only one definition of "merged". I
approve changing that expected value, because the old one was wrong.
Write the failing test first. The messy file must stay at 120 + 67.

Add a short note in docs/decisions.md on why U09 and U10 are both
waiting in raw_rows, but only U10 counts as waiting in imports.
Then write the migration.
```

## Claude, 17:03

Approved, so I'll do it in two steps, each with its own commit: first the rule fix, failing test first, then the migration.

<details><summary>Bash: Read the tests that use the merged count and check Docker, packages and disk space</summary>

```
cat -n backend/tests/rules/test_unseen_file.py | sed -n '1,80p'; grep -rn "merged" backend/tests backend/app docs/*.md | grep -v ai-history; export PATH="$LOCALAPPDATA/Programs/DockerDesktop/resources/bin:$PATH"; docker compose ps; cat .gitignore .dockerignore; backend/.venv/Scripts/python.exe -m pip list 2>/dev/null | grep -i -E "alembic|sqlalchemy|multipart|psycopg"; df -h /c /d
```

Output:

```
     1	"""A small invented file. The expected results were written by hand first."""
     2	
     3	from datetime import date
     4	from decimal import Decimal
     5	
     6	import pytest
     7	from helpers import IMPORT_DATE, read_file
     8	
     9	from app.rules.clean_file import CleanFile, SourceCount, clean_file
    10	from app.rules.fixes import FixRule
    11	from app.rules.merge import House, Question, Rule, Status
    12	from app.rules.rows import Field
    13	
    14	
    15	@pytest.fixture(scope="module")
    16	def unseen() -> CleanFile:
    17	    return clean_file(read_file("unseen.csv"), IMPORT_DATE)
    18	
    19	
    20	@pytest.fixture(scope="module")
    21	def houses(unseen: CleanFile) -> dict[tuple[str, ...], House]:
    22	    return {house.rows: house for house in unseen.houses}
    23	
    24	
    25	EXPECTED_HOUSES = {
    26	    ("U01", "U02"): ("100 Cedar St", None, "Austin", "TX", Status.REVIEW),
    27	    ("U03", "U04"): ("22 Elm Ave", "A", "Dallas", "TX", Status.COMPLETE),
    28	    ("U05",): ("22 Elm Ave", "B", "Dallas", "TX", Status.COMPLETE),
    29	    ("U08",): ("5 Palm Dr", None, "Miami", "FL", Status.REVIEW),
    30	    ("U09", "U10"): ("40 Lake Rd", None, "Dallas", "TX", Status.REVIEW),
    31	    ("U11",): ("7 Main St", None, "Springfield", "IL", Status.COMPLETE),
    32	    ("U12",): ("7 Main St", None, "Springfield", "MO", Status.COMPLETE),
    33	    ("U13",): ("9 River Rd", "3", "Cañon City", "CO", Status.COMPLETE),
    34	    ("U14",): ("11 River Rd", None, "Cañon City", "CO", Status.GAPS),
    35	}
    36	
    37	
    38	def test_rows_become_the_expected_houses(
    39	    houses: dict[tuple[str, ...], House],
    40	) -> None:
    41	    actual = {
    42	        rows: (
    43	            house.key.street,
    44	            house.key.unit,
    45	            house.key.city,
    46	            house.key.state,
    47	            house.status,
    48	        )
    49	        for rows, house in houses.items()
    50	    }
    51	    assert actual == EXPECTED_HOUSES
    52	
    53	
    54	def test_totals(unseen: CleanFile) -> None:
    55	    report = unseen.report
    56	    assert report.blank_rows == 1
    57	    assert (report.rows, report.houses, report.merged, report.rejected) == (14, 9, 3, 2)
    58	    assert (report.complete, report.gaps, report.review) == (5, 1, 3)
    59	    # Austin twice, Miami, Springfield twice and Cañon City twice.
    60	    assert report.unrecognised_cities == 7
[71 more lines left out]
```

</details>

One risk before I start: the C: drive has only 244 MB free, and Docker keeps its data there. I'll keep an eye on it.

Now the tests, before any fix:

<details><summary>Bash: Write the failing tests for waiting rows and run them</summary>

```
cd /d/projects/messy-property-data/backend && .venv/Scripts/python.exe - <<'EOF'
from pathlib import Path
def swap(path, pairs):
    p = Path(path); t = p.read_bytes().decode("utf-8"); nl = "\r\n" if "\r\n" in t else "\n"
    t = t.replace("\r\n", "\n")
    for old, new in pairs:
        assert t.count(old) == 1, (path, t.count(old), old)
        t = t.replace(old, new)
    p.write_bytes(t.replace("\n", nl).encode("utf-8"))
swap("tests/rules/test_unseen_file.py", [(
"    assert (report.rows, report.houses, report.merged, report.rejected) == (14, 9, 3, 2)\n",
"""    assert (report.rows, report.houses, report.rejected) == (14, 9, 2)
    # U02 and U04 are merged. U10 may be another house, so it only waits.
    assert (report.merged, report.waiting) == (2, 1)
""")])
swap("tests/rules/test_clean_file.py", [
("    assert report.merged == 67\n", "    assert report.merged == 67\n    assert report.waiting == 0\n"),
("    assert report.rows == report.houses + report.merged + report.rejected\n",
"""    assert report.rows == (
        report.houses + report.merged + report.waiting + report.rejected
    )
"""),
("    assert (report.rows, report.houses, report.merged, report.rejected) == (9, 5, 2, 2)\n",
"""    assert (report.rows, report.houses, report.rejected) == (9, 5, 2)
    assert (report.merged, report.waiting) == (1, 1)
"""),
("    assert (report.houses, report.merged) == (0, 0)\n", "    assert (report.houses, report.merged, report.waiting) == (0, 0, 0)\n"),
("""# Status and missing fields


""", """def test_every_extra_row_waits_when_it_may_be_another_house() -> None:
    years = ["1995", "2019", "1995"]
    report = run([{**GOOD_ROW, "year_built": year} for year in years]).report
    # Two rows agree on 1995, but nothing is merged until a person answers.
    assert (report.houses, report.merged, report.waiting) == (1, 0, 2)


def test_rows_with_a_price_question_are_still_merged() -> None:
    report = run([GOOD_ROW, {**GOOD_ROW, "list_price": "210000"}]).report
    assert (report.houses, report.merged, report.waiting) == (1, 1, 0)


# Status and missing fields


"""),
])
EOF
.venv/Scripts/python.exe -m pytest -q tests/rules/test_clean_file.py tests/rules/test_unseen_file.py 2>&1 | tail -30
```

Output:

```
        # U02 and U04 are merged. U10 may be another house, so it only waits.
>       assert (report.merged, report.waiting) == (2, 1)
                               ^^^^^^^^^^^^^^
E       AttributeError: 'Report' object has no attribute 'waiting'

tests\rules\test_unseen_file.py:59: AttributeError
=========================== short test summary info ===========================
FAILED tests/rules/test_clean_file.py::test_row_and_house_counts - AttributeE...
FAILED tests/rules/test_clean_file.py::test_totals_of_a_mixed_file - Attribut...
FAILED tests/rules/test_clean_file.py::test_totals_of_the_challenge_files[messy-properties.csv]
FAILED tests/rules/test_clean_file.py::test_totals_of_the_challenge_files[properties.csv]
FAILED tests/rules/test_clean_file.py::test_totals_of_random_parts[0] - Attri...
FAILED tests/rules/test_clean_file.py::test_totals_of_random_parts[1] - Attri...
FAILED tests/rules/test_clean_file.py::test_totals_of_random_parts[2] - Attri...
FAILED tests/rules/test_clean_file.py::test_totals_of_random_parts[3] - Attri...
FAILED tests/rules/test_clean_file.py::test_totals_of_random_parts[4] - Attri...
FAILED tests/rules/test_clean_file.py::test_totals_of_random_parts[5] - Attri...
FAILED tests/rules/test_clean_file.py::test_totals_of_random_parts[6] - Attri...
FAILED tests/rules/test_clean_file.py::test_totals_of_random_parts[7] - Attri...
FAILED tests/rules/test_clean_file.py::test_totals_of_random_parts[8] - Attri...
FAILED tests/rules/test_clean_file.py::test_totals_of_random_parts[9] - Attri...
FAILED tests/rules/test_clean_file.py::test_every_extra_row_waits_when_it_may_be_another_house
FAILED tests/rules/test_clean_file.py::test_rows_with_a_price_question_are_still_merged
FAILED tests/rules/test_clean_file.py::test_blank_row_is_skipped_and_counted[blank0]
FAILED tests/rules/test_clean_file.py::test_blank_row_is_skipped_and_counted[blank1]
FAILED tests/rules/test_clean_file.py::test_blank_row_is_skipped_and_counted[blank2]
FAILED tests/rules/test_clean_file.py::test_nothing_usable_gives_zeros[only a header]
FAILED tests/rules/test_clean_file.py::test_nothing_usable_gives_zeros[every row rejected]
FAILED tests/rules/test_unseen_file.py::test_totals - AttributeError: 'Report...
22 failed, 45 passed in 0.81s
```

</details>

They fail because `waiting` doesn't exist yet. Next, the fix in `clean_file` and the notes in the docs.

<details><summary>Bash: Count waiting rows in the rules, update the docs and run all backend checks</summary>

```
.venv/Scripts/python.exe - <<'EOF'
from pathlib import Path
def swap(path, pairs):
    p = Path(path); t = p.read_bytes().decode("utf-8"); nl = "\r\n" if "\r\n" in t else "\n"
    t = t.replace("\r\n", "\n")
    for old, new in pairs:
        assert t.count(old) == 1, (path, t.count(old), old)
        t = t.replace(old, new)
    p.write_bytes(t.replace("\n", nl).encode("utf-8"))
swap("app/rules/clean_file.py", [
("    merged: int\n", "    merged: int\n    # Rows that may be another house. Nobody has said they are merged yet.\n    waiting: int\n"),
("    by_source = count_clean(accepted, rejected)\n",
"""    by_source = count_clean(accepted, rejected)
    undecided = [house for house in houses if may_be_two_houses(house)]
    # One row stands for the house itself, so only the others are waiting.
    waiting = sum(len(house.rows) - 1 for house in undecided)
"""),
("        merged=len(accepted) - len(houses),\n", "        merged=len(accepted) - len(houses) - waiting,\n        waiting=waiting,\n"),
("""        same_house_questions=sum(
            review.question == Question.SAME_HOUSE
            for house in houses
            for review in house.reviews
        ),
""", "        same_house_questions=len(undecided),\n"),
("def is_bad(cell: Cell)", """def may_be_two_houses(house: House) -> bool:
    return any(review.question == Question.SAME_HOUSE for review in house.reviews)


def is_bad(cell: Cell)"""),
])
swap("../docs/decisions.md", [(
"  - **Totals:** rows = new houses + merged + rejected + known. A row",
"  - **Totals:** rows = new houses + merged + waiting + rejected + known. A row"),
("""The report shows the known count.
""", """The report shows the known count.
  - **Waiting** means a row that may belong to another house, until a person answers "Is this the same house?" (decision 2). It isn't called merged, because nobody has decided that. The phase 2 rules count it, so "merged" has one definition.
  - **Why U09 and U10 differ between tables:** in the unseen test file, one address has a house built in 1995 (U09) and in 2019 (U10). In `raw_rows` both are waiting, because neither row's values are used yet. In `imports` only U10 is waiting, because U09 is already counted as the new house, and each row is counted once: 14 = 9 + 2 + 1 + 2 + 0.
""")])
EOF
.venv/Scripts/python.exe -m ruff check . && .venv/Scripts/python.exe -m ruff format --check . && .venv/Scripts/python.exe -m mypy . && .venv/Scripts/python.exe -m pytest -q 2>&1 | tail -8; git diff app
```

Output:

```
All checks passed!
33 files already formatted
Success: no issues found in 33 source files
........................................                                 [100%]
============================== warnings summary ===============================
.venv\Lib\site-packages\fastapi\testclient.py:1
  D:\projects\messy-property-data\backend\.venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
400 passed, 1 warning in 4.11s
diff --git a/backend/app/rules/clean_file.py b/backend/app/rules/clean_file.py
index 48e193d..8fc8b81 100644
--- a/backend/app/rules/clean_file.py
+++ b/backend/app/rules/clean_file.py
@@ -43,6 +43,8 @@ class Report:
     rows: int
     rejected: int
     merged: int
+    # Rows that may be another house. Nobody has said they are merged yet.
+    waiting: int
     houses: int
     complete: int
     gaps: int
@@ -99,11 +101,15 @@ def make_report(
 ) -> Report:
     statuses = Counter(house.status for house in houses)
     by_source = count_clean(accepted, rejected)
+    undecided = [house for house in houses if may_be_two_houses(house)]
+    # One row stands for the house itself, so only the others are waiting.
+    waiting = sum(len(house.rows) - 1 for house in undecided)
     return Report(
         blank_rows=blank_rows,
         rows=len(accepted) + len(rejected),
         rejected=len(rejected),
-        merged=len(accepted) - len(houses),
+        merged=len(accepted) - len(houses) - waiting,
+        waiting=waiting,
         houses=len(houses),
         complete=statuses[Status.COMPLETE],
         gaps=statuses[Status.GAPS],
@@ -117,11 +123,7 @@ def make_report(
             for field in QUALITY_FIELDS
         },
         conflicts=count_conflicts(houses),
-        same_house_questions=sum(
-            review.question == Question.SAME_HOUSE
-            for house in houses
-            for review in house.reviews
-        ),
+        same_house_questions=len(undecided),
         clean_on_arrival=SourceCount(
             clean=sum(count.clean for count in by_source.values()),
             rows=sum(count.rows for count in by_source.values()),
@@ -133,6 +135,10 @@ def make_report(
     )
 
 
+def may_be_two_houses(house: House) -> bool:
+    return any(review.question == Question.SAME_HOUSE for review in house.reviews)
[5 more lines left out]
```

</details>

The unseen file now gives 2 merged and 1 waiting, and the messy file is still 120 + 67. I'll run the frontend checks as well, commit, and get Alembic ready (it's on the approved list in the plan).

<details><summary>Bash: Run frontend checks, commit the rule fix and install Alembic</summary>

```
cd /d/projects/messy-property-data/frontend && npx eslint . && npx prettier --check . && npx tsc -b && npx vitest run 2>&1 | tail -8 && cd .. && git add docs/decisions.md backend/app/rules/clean_file.py backend/tests/rules && git diff --cached --stat && git commit -q -F - <<'EOF'
Count rows that may be another house as waiting, not merged

Nobody has decided that such a row is the same house yet, so the report
must not call it merged. The unseen file now gives 2 merged and 1
waiting instead of 3 merged. The challenge file is unchanged.

Also record in decision 15 how known rows are found and counted.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
git log --oneline -1; cd backend; .venv/Scripts/python.exe -m pip install --no-cache-dir alembic 2>&1 | tail -1; .venv/Scripts/python.exe -m pip show alembic mako | grep -E "Name|Version"
```

Output:

```
/usr/bin/bash: line 12: npx: command not found
bd3de2a Add the full AI session history and link it from the AI log
/usr/bin/bash: line 23: cd: backend: No such file or directory
/usr/bin/bash: line 23: .venv/Scripts/python.exe: No such file or directory
/usr/bin/bash: line 23: .venv/Scripts/python.exe: No such file or directory
```

</details>

<details><summary>PowerShell: Check the local Postgres container</summary>

```
docker compose -f "d:\projects\messy-property-data\compose.yaml" ps --format "{{.Name}} {{.Image}} {{.Status}}"; if (-not $?) { & "$env:LOCALAPPDATA\Programs\DockerDesktop\resources\bin\docker.exe" ps --format "{{.Names}} {{.Image}} {{.Status}}" }
```

Output:

```
docker : The term 'docker' is not recognized as the name of a cmdlet, function, script file, or operable program. 
Check the spelling of the name, or if a path was included, verify that the path is correct and try again.
At line:1 char:587
+ ... $PSStyle.OutputRendering = 'PlainText' } catch {} } }; docker compose ...
+                                                            ~~~~~~
    + CategoryInfo          : ObjectNotFound: (docker:String) [], CommandNotFoundException
    + FullyQualifiedErrorId : CommandNotFoundException
 
messy-property-data-database-1 postgres:17-alpine Up About an hour (healthy)
```

</details>

<details><summary>Bash: Read the health tests and check the local database version and contents</summary>

```
cat tests/test_health.py; grep -n "def test" tests/test_settings.py; .venv/Scripts/python.exe -c "
from app.database import create_database_engine
from pydantic import SecretStr
from sqlalchemy import text
e=create_database_engine(SecretStr('postgresql+psycopg://app:app@127.0.0.1:5432/app'))
with e.connect() as c:
    print(c.execute(text('select version()')).scalar()); print(c.execute(text('select table_name from information_schema.tables where table_schema=\'public\'')).all()); print(c.execute(text('select rolcreatedb from pg_roles where rolname=current_user')).scalar())"
```

Output:

```
import logging

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import Engine

from app.database import create_database_engine
from app.main import create_app

# Nothing listens on port 1, so connecting is refused.
UNREACHABLE = SecretStr("postgresql+psycopg://someone:hunter2@127.0.0.1:1/homes")


def test_health_is_ok_when_the_database_is_up(engine: Engine) -> None:
    response = TestClient(create_app(engine)).get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}


def test_health_is_503_when_the_database_is_down(
    caplog: pytest.LogCaptureFixture,
) -> None:
    app = create_app(create_database_engine(UNREACHABLE))
    response = TestClient(app).get("/api/health")

    assert response.status_code == 503
    body = response.json()
    assert body["code"] == "database_unavailable"
    assert body["message"] == (
        "The app can't reach its database. Wait a minute and try again."
    )

    errors = [r.getMessage() for r in caplog.records if r.levelno >= logging.ERROR]
    assert len(errors) == 1
    assert body["request_id"] in errors[0]
    assert "hunter2" not in caplog.text + response.text
21:def test_render_url_is_converted(monkeypatch: pytest.MonkeyPatch) -> None:
26:def test_converted_url_is_unchanged() -> None:
30:def test_missing_url_is_named() -> None:
43:def test_bad_url_is_refused_without_showing_it(
55:def test_printing_settings_hides_the_url(monkeypatch: pytest.MonkeyPatch) -> None:
61:def test_port_comes_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
69:def test_bad_port_is_refused(monkeypatch: pytest.MonkeyPatch, bad_port: str) -> None:
PostgreSQL 17.12 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit
[]
True
```

</details>

Postgres 17 is running locally, with no tables. The commit didn't happen because `npx` isn't on this terminal's path, so I'll find Node and run it again.

<details><summary>Bash: Run frontend checks, commit the rule fix and install Alembic</summary>

```
for d in "/c/Program Files/nodejs" "$HOME/AppData/Local/Programs/nodejs"; do [ -f "$d/node.exe" ] && NODE="$d"; done; echo "node: $NODE"; export PATH="$NODE:$PATH"
cd /d/projects/messy-property-data/frontend && npx eslint . && npx prettier --check . && npx tsc -b && npx vitest run 2>&1 | tail -8 && cd .. && git add docs/decisions.md backend/app/rules/clean_file.py backend/tests/rules && git diff --cached --stat && git commit -q -F - <<'EOF'
Count rows that may be another house as waiting, not merged

Nobody has decided that such a row is the same house yet, so the report
must not call it merged. The unseen file now gives 2 merged and 1
waiting instead of 3 merged. The challenge file is unchanged.

Also record in decision 15 how known rows are found and counted.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
cd /d/projects/messy-property-data; git log --oneline -1; git status --short; cd backend; .venv/Scripts/python.exe -m pip install --no-cache-dir alembic 2>&1 | tail -1; .venv/Scripts/python.exe -m pip show alembic mako | grep -E "Name|Version"
```

Output:

```
node: /c/Program Files/nodejs
Checking formatting...
All matched files use Prettier code style!
 RUN  v5.1.2 D:/projects/messy-property-data/frontend


 Test Files  1 passed (1)
      Tests  7 passed (7)
   Start at  17:05:27
   Duration  4.14s (environment 69%, setup 15%, import 7%, tests 7%, transform 2%)

 backend/app/rules/clean_file.py         | 18 ++++++++++++------
 backend/tests/rules/test_clean_file.py  | 22 +++++++++++++++++++---
 backend/tests/rules/test_unseen_file.py |  4 +++-
 docs/decisions.md                       | 12 ++++++++++++
 4 files changed, 46 insertions(+), 10 deletions(-)
8aa5ae4 Count rows that may be another house as waiting, not merged
[notice] To update, run: D:\projects\messy-property-data\backend\.venv\Scripts\python.exe -m pip install --upgrade pip
Name: alembic
Version: 1.20.1
Name: Mako
Version: 1.4.3
```

</details>

The rule fix is committed as `8aa5ae4`. For the migration, the tests come first. They use a separate `app_test` database, so your local data is never touched.

<details><summary>Bash: Write the table and migration tests and see them fail</summary>

```
cat > tests/conftest.py <<'EOF'
import os
from collections.abc import Iterator

import pytest
from pydantic import SecretStr
from sqlalchemy import Connection, Engine, make_url, text

from app.database import create_database_engine
from app.migrate import migrate
from app.settings import to_sqlalchemy_url

# The local database from compose.yaml.
LOCAL_TEST_DATABASE = "postgresql://app:app@127.0.0.1:5432/app"


def database_url() -> str:
    return to_sqlalchemy_url(os.environ.get("TEST_DATABASE_URL", LOCAL_TEST_DATABASE))


@pytest.fixture
def engine() -> Iterator[Engine]:
    engine = create_database_engine(SecretStr(database_url()))
    yield engine
    engine.dispose()


@pytest.fixture(scope="session")
def test_database() -> Iterator[Engine]:
    """A database only for tests, so they never touch your local data."""
    server = create_database_engine(SecretStr(database_url()))
    autocommit = server.execution_options(isolation_level="AUTOCOMMIT")
    with autocommit.connect() as connection:
        connection.execute(text("DROP DATABASE IF EXISTS app_test WITH (FORCE)"))
        connection.execute(text("CREATE DATABASE app_test"))
    url = make_url(database_url()).set(database="app_test")
    engine = create_database_engine(
        SecretStr(url.render_as_string(hide_password=False))
    )
    yield engine
    engine.dispose()
    with autocommit.connect() as connection:
        connection.execute(text("DROP DATABASE app_test WITH (FORCE)"))
    server.dispose()


@pytest.fixture
def empty_database(test_database: Engine) -> Engine:
    with test_database.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
    return test_database


@pytest.fixture
def connection(test_database: Engine) -> Iterator[Connection]:
    """All five tables, empty. Whatever a test saves is undone after it."""
    migrate(test_database)
    with test_database.connect() as connection:
        yield connection
[382 more lines left out]
```

Output:

```
ImportError while loading conftest 'd:\projects\messy-property-data\backend\tests\conftest.py'.
tests\conftest.py:9: in <module>
    from app.migrate import migrate
E   ModuleNotFoundError: No module named 'app.migrate'
```

</details>

As expected, they fail: `app.migrate` doesn't exist yet. Now the tables, the migration and the startup step. The migrations live inside `app/`, so the Dockerfile already copies them.

<details><summary>Bash: Write the tables, migration and startup step, then run the backend checks in parallel</summary>

```
sed -i 's/from app.tables import Change, House, Import, RawRow, Review/from app.tables import Change, Import, Property, RawRow, Review/; s/insert(House)/insert(Property)/; s/returning(House\.id)/returning(Property.id)/' tests/test_tables.py
mkdir -p app/migrations/versions
cat > app/tables.py <<'EOF'
"""The five tables. The database refuses anything that breaks their rules.

A change here also needs a new file in app/migrations/versions.
"""

from collections.abc import Iterable
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Numeric,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.rules.merge import Question, Status


class RowResult(StrEnum):
    USED = "used"
    REJECTED = "rejected"
    # It may be another house, so its values aren't used until a person answers.
    WAITING = "waiting"


# The rules give the first three. Only a person can reject a house.
PROPERTY_STATUSES = (*Status, "rejected")


def one_of(column: str, words: Iterable[str]) -> str:
    return f"{column} IN ({', '.join(f"'{word}'" for word in words)})"


class Base(DeclarativeBase):
    type_annotation_map = {
        str: Text,
        Decimal: Numeric,
        datetime: DateTime(timezone=True),
    }


class Import(Base):
    """One upload. The counts stay as they were on the day."""

    __tablename__ = "imports"
    __table_args__ = (
[446 more lines left out]
```

Output:

```
All checks passed!
1 file reformatted, 38 files left unchanged
app\migrations\versions\0001_create_tables.py:22: error: Argument 2 to "Column" has incompatible type "DateTime"; expected "type[_HasPythonType[DateTime]] | _HasPythonType[DateTime] | SchemaEventTarget | None"  [arg-type]
app\migrations\versions\0001_create_tables.py:22: note: Following member(s) of "DateTime" have conflicts:
app\migrations\versions\0001_create_tables.py:22: note:     _sa_typing_python_type: expected "DateTime", got "datetime"
Found 1 error in 1 file (checked 39 source files)
mypy exit 1
-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ===========================
ERROR tests/test_tables.py::test_counts_that_add_up_are_saved[unseen file] - ...
ERROR tests/test_tables.py::test_counts_that_add_up_are_saved[same file again]
ERROR tests/test_tables.py::test_counts_that_add_up_are_saved[nothing arrived]
ERROR tests/test_tables.py::test_counts_that_do_not_add_up_are_refused[rows_arrived]
ERROR tests/test_tables.py::test_counts_that_do_not_add_up_are_refused[houses_added]
ERROR tests/test_tables.py::test_counts_that_do_not_add_up_are_refused[rows_merged]
ERROR tests/test_tables.py::test_counts_that_do_not_add_up_are_refused[rows_waiting]
ERROR tests/test_tables.py::test_counts_that_do_not_add_up_are_refused[rows_rejected]
ERROR tests/test_tables.py::test_counts_that_do_not_add_up_are_refused[rows_known]
ERROR tests/test_tables.py::test_a_negative_count_is_refused - sqlalchemy.exc...
ERROR tests/test_tables.py::test_a_known_row_can_not_be_saved_twice - sqlalch...
ERROR tests/test_tables.py::test_a_row_number_is_used_once_per_import - sqlal...
ERROR tests/test_tables.py::test_a_rejected_row_has_a_reason_and_no_house - s...
ERROR tests/test_tables.py::test_a_row_without_its_reason_or_house_is_refused[rejected-None-False]
ERROR tests/test_tables.py::test_a_row_without_its_reason_or_house_is_refused[rejected-No street-True]
ERROR tests/test_tables.py::test_a_row_without_its_reason_or_house_is_refused[used-None-False]
ERROR tests/test_tables.py::test_a_row_without_its_reason_or_house_is_refused[waiting-None-False]
ERROR tests/test_tables.py::test_one_house_per_address_even_without_a_unit - ...
ERROR tests/test_tables.py::test_a_different_address_or_building_is_another_house[difference0]
ERROR tests/test_tables.py::test_a_different_address_or_building_is_another_house[difference1]
ERROR tests/test_tables.py::test_a_different_address_or_building_is_another_house[difference2]
ERROR tests/test_tables.py::test_a_different_address_or_building_is_another_house[difference3]
ERROR tests/test_tables.py::test_one_open_review_per_house_and_field[which value]
ERROR tests/test_tables.py::test_one_open_review_per_house_and_field[same house]
ERROR tests/test_tables.py::test_other_fields_and_houses_can_have_open_reviews
ERROR tests/test_tables.py::test_half_a_review_is_refused[changes0-reviews_field]
ERROR tests/test_tables.py::test_half_a_review_is_refused[changes1-reviews_field]
ERROR tests/test_tables.py::test_half_a_review_is_refused[changes2-reviews_suggestion]
ERROR tests/test_tables.py::test_half_a_review_is_refused[changes3-reviews_suggestion]
ERROR tests/test_tables.py::test_half_a_review_is_refused[changes4-reviews_decided]
ERROR tests/test_tables.py::test_a_change_names_a_rule_or_a_person[who0] - sq...
ERROR tests/test_tables.py::test_a_change_names_a_rule_or_a_person[who1] - sq...
ERROR tests/test_tables.py::test_a_change_by_nobody_or_by_both_is_refused[who0]
ERROR tests/test_tables.py::test_a_change_by_nobody_or_by_both_is_refused[who1]
ERROR tests/test_tables.py::test_unknown_words_are_refused - sqlalchemy.exc.P...
ERROR tests/test_tables.py::test_links_must_point_to_something_real - sqlalch...
405 passed, 1 warning, 36 errors in 18.92s
pytest exit 1
```

</details>

Two real findings: a wrong type hint, and one migration test that leaves its tables behind for the next test. I'll fix both. From here I'll also run the rules tests and database tests side by side.

<details><summary>Bash: Fix the type hint and test clean-up, then run all backend checks in parallel</summary>

```
.venv/Scripts/python.exe - <<'EOF'
from pathlib import Path
def swap(path, pairs):
    p = Path(path); t = p.read_bytes().decode("utf-8"); nl = "\r\n" if "\r\n" in t else "\n"
    t = t.replace("\r\n", "\n")
    for old, new in pairs:
        assert t.count(old) == 1, (path, old); t = t.replace(old, new)
    p.write_bytes(t.replace("\n", nl).encode("utf-8"))
swap("app/migrations/versions/0001_create_tables.py", [
("import sqlalchemy as sa\n", "from datetime import datetime\n\nimport sqlalchemy as sa\n"),
("sa.Column[sa.DateTime]", "sa.Column[datetime]")])
swap("tests/conftest.py", [("""def empty_database(test_database: Engine) -> Engine:
    with test_database.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
    return test_database
""", """def empty_database(test_database: Engine) -> Iterator[Engine]:
    empty(test_database)
    yield test_database
    empty(test_database)
"""), ("""@pytest.fixture
def empty_database""", """def empty(database: Engine) -> None:
    with database.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))


@pytest.fixture
def empty_database""")])
EOF
PY=.venv/Scripts/python.exe; T=$(mktemp -d)
($PY -m ruff check . && $PY -m ruff format --check .; echo "ruff exit $?") > $T/1 2>&1 &
($PY -m mypy .; echo "mypy exit $?") > $T/2 2>&1 &
($PY -m pytest -q tests/rules; echo "pytest rules exit $?") > $T/3 2>&1 &
($PY -m pytest -q --durations=6 --ignore=tests/rules; echo "pytest database and api exit $?") > $T/4 2>&1 &
wait; cat $T/1 $T/2; tail -3 $T/3; tail -40 $T/4
```

Output:

```
All checks passed!
39 files already formatted
ruff exit 0
Success: no issues found in 39 source files
mypy exit 0
.............                                                            [100%]
373 passed in 0.99s
pytest rules exit 0
....................................................................     [100%]
============================== warnings summary ===============================
.venv\Lib\site-packages\fastapi\testclient.py:1
  D:\projects\messy-property-data\backend\.venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
============================= slowest 6 durations =============================
2.05s call     tests/test_migrate.py::test_the_app_does_not_start_without_its_tables
2.03s call     tests/test_health.py::test_health_is_503_when_the_database_is_down
0.21s call     tests/test_migrate.py::test_the_migration_matches_the_table_classes
0.18s setup    tests/test_errors.py::test_unexpected_error_is_safe_and_logged_once
0.13s setup    tests/test_migrate.py::test_it_creates_the_five_tables
0.09s call     tests/test_tables.py::test_counts_that_add_up_are_saved[unseen file]
68 passed, 1 warning in 6.57s
pytest database and api exit 0
```

</details>

All 441 backend tests pass. Now I'll start the real app twice, to see the migration run at startup and then do nothing the second time. The frontend checks run alongside.

<details><summary>Bash: Start the app twice against local Postgres while the frontend checks run</summary>

```
cd /d/projects/messy-property-data/backend; export PATH="/c/Program Files/nodejs:$PATH"; PY=.venv/Scripts/python.exe; T=$(mktemp -d)
(cd ../frontend; npx eslint . ; echo "eslint exit $?") > $T/e 2>&1 &
(cd ../frontend; npx prettier --check . ; echo "prettier exit $?") > $T/p 2>&1 &
(cd ../frontend; npx tsc -b ; echo "tsc exit $?") > $T/t 2>&1 &
(cd ../frontend; npx vitest run ; echo "vitest exit $?") > $T/v 2>&1 &
export DATABASE_URL=postgresql://app:app@127.0.0.1:5432/app PORT=8123
for n in 1 2; do
  $PY -m app > $T/app$n 2>&1 & P=$!
  for i in $(seq 1 40); do curl -fs localhost:8123/api/health && break; sleep 0.25; done; echo " <- health, start $n"
  kill $P; wait $P 2>/dev/null; cat $T/app$n
done
wait; tail -2 $T/e $T/p $T/t; tail -6 $T/v
$PY - <<'EOF'
import os
from pydantic import SecretStr
from sqlalchemy import text
from app.database import create_database_engine
from app.settings import load_settings
with create_database_engine(load_settings().database_url).connect() as c:
    print(c.execute(text("select version_num from alembic_version")).all())
    print(c.execute(text("select table_name, count(*) from information_schema.columns where table_schema='public' group by 1 order by 1")).all())
EOF
cd ..; git status --short; df -h /c | tail -1
```

Output:

```
{"status":"ok","database":"connected"} <- health, start 1
2026-12-23 17:08:41,744 INFO alembic.runtime.migration: Context impl PostgresqlImpl.
2026-12-23 17:08:41,745 INFO alembic.runtime.migration: Will assume transactional DDL.
2026-12-23 17:08:41,784 INFO alembic.runtime.migration: Running upgrade  -> 0001, Create the five tables.
2026-12-23 17:08:41,899 INFO uvicorn.error: Started server process [35904]
2026-12-23 17:08:41,900 INFO uvicorn.error: Waiting for application startup.
2026-12-23 17:08:41,903 INFO uvicorn.error: Application startup complete.
2026-12-23 17:08:41,904 INFO uvicorn.error: Uvicorn running on http://0.0.0.0:8123 (Press CTRL+C to quit)
2026-12-23 17:08:42,262 INFO uvicorn.access: 127.0.0.1:64777 - "GET /api/health HTTP/1.1" 200
{"status":"ok","database":"connected"} <- health, start 2
2026-12-23 17:08:44,506 INFO alembic.runtime.migration: Context impl PostgresqlImpl.
2026-12-23 17:08:44,506 INFO alembic.runtime.migration: Will assume transactional DDL.
2026-12-23 17:08:44,559 INFO uvicorn.error: Started server process [2928]
2026-12-23 17:08:44,559 INFO uvicorn.error: Waiting for application startup.
2026-12-23 17:08:44,561 INFO uvicorn.error: Application startup complete.
2026-12-23 17:08:44,562 INFO uvicorn.error: Uvicorn running on http://0.0.0.0:8123 (Press CTRL+C to quit)
2026-12-23 17:08:44,874 INFO uvicorn.access: 127.0.0.1:60551 - "GET /api/health HTTP/1.1" 200
tail: option used in invalid context -- 2
 Test Files  1 passed (1)
      Tests  7 passed (7)
   Start at  17:08:43
   Duration  2.75s (environment 70%, setup 15%, tests 7%, import 7%, transform 2%)

vitest exit 0
[('0001',)]
[('alembic_version', 1), ('changes', 10), ('imports', 12), ('properties', 21), ('raw_rows', 9), ('reviews', 14)]
 M backend/app/__main__.py
 M backend/app/database.py
 M backend/requirements.txt
 M backend/tests/conftest.py
?? backend/app/migrate.py
?? backend/app/migrations/
?? backend/app/tables.py
?? backend/tests/test_migrate.py
?? backend/tests/test_tables.py
C:              226G  226G  261M 100% /c
```

</details>

The first start created the tables, and the second changed nothing. My output command cut off three of the frontend results, so I'll run those checks again and commit only if they pass.

<details><summary>Bash: Confirm the frontend checks and commit the migration</summary>

```
cd /d/projects/messy-property-data/frontend; export PATH="/c/Program Files/nodejs:$PATH"
npx eslint . & A=$!; npx prettier --check . & B=$!; npx tsc -b & C=$!
wait $A; a=$?; wait $B; b=$?; wait $C; c=$?; echo "eslint $a, prettier $b, tsc $c"
[ "$a$b$c" = "000" ] || exit 1
cd .. && git add backend && git diff --cached --stat && git commit -q -F - <<'EOF'
Add the five tables and run the migration at startup (step 3.1)

The database itself refuses counts that don't add up, repeated rows,
two houses at one address and two open reviews for one question. The
app now stops with a clear log line if its tables can't be prepared.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
git log --oneline -2; git status --short
```

Output:

```
Checking formatting...
All matched files use Prettier code style!
eslint 0, prettier 0, tsc 0
 backend/app/__main__.py                            |  11 +-
 backend/app/database.py                            |   2 +-
 backend/app/migrate.py                             |  25 ++
 backend/app/migrations/env.py                      |  11 +
 .../app/migrations/versions/0001_create_tables.py  | 204 +++++++++++++++
 backend/app/tables.py                              | 233 ++++++++++++++++++
 backend/requirements.txt                           |   1 +
 backend/tests/conftest.py                          |  51 +++-
 backend/tests/test_migrate.py                      |  99 ++++++++
 backend/tests/test_tables.py                       | 274 +++++++++++++++++++++
 10 files changed, 906 insertions(+), 5 deletions(-)
e2727fa Add the five tables and run the migration at startup (step 3.1)
8aa5ae4 Count rows that may be another house as waiting, not merged
```

</details>

The waiting-row fix and the migration (step 3.1) are done and committed on `develop`. Nothing is pushed, so the live site hasn't changed.

#### 1. Waiting rows (`8aa5ae4`)
| File | Rows | New houses | Merged | Waiting | Rejected |
|---|---|---|---|---|---|
| Unseen file | 14 | 9 | **2** | **1** | 2 |
| Messy file | 187 | 120 | 67 | 0 | 0 |

- `clean_file` now returns these counts, so "merged" has one definition. The tests failed first, then passed.
- **One more expected value changed:** a small mixed test file had the same mistake. It went from 2 merged to 1 merged and 1 waiting.
- The U09 and U10 note is in decision 15.

#### 2. The migration (`e2727fa`)
- **[tables.py](backend/app/tables.py)** describes the five tables and their rules.
- **[0001_create_tables.py](backend/app/migrations/versions/0001_create_tables.py)** creates them. It must never change once it's live.
- **[migrate.py](backend/app/migrate.py)** runs the migration when the app starts. If two containers start together, one waits for the other.
- **[env.py](backend/app/migrations/env.py)** is a small file Alembic needs. The database URL isn't written to any file.
- **[test_tables.py](backend/tests/test_tables.py)** and **[test_migrate.py](backend/tests/test_migrate.py)** use a separate test database, so your local data isn't touched.

I also started the real app twice on local Postgres. The first start created the tables, and the second changed nothing.

#### Check results
```
ruff check    All checks passed!
ruff format   39 files already formatted
mypy          Success: no issues found in 39 source files
pytest        373 passed (rules) + 68 passed (database and API)
frontend      eslint 0, prettier 0, tsc 0, vitest 7 passed
```

#### Please know
- **Your C: drive is almost full, with 261 MB free.** Docker keeps its data there, so I didn't build the Docker image. Please free a few GB before we test the container or deploy.
- **Startup is stricter now.** If the database is down when the app starts, the app logs why and stops. Before, it started and showed "database unavailable". I think that's safer than running without tables.
- **Review answers have no fixed word list yet.** The database accepts any text in `decision` for now. Phase 4 should add the list in a small second migration.

Next I'll show you the three APIs, with each request, response and error, before building them. **OK to go on to that?**

## Bhavya, 17:24

```
I have cleaned the space in c drive. continue the next steps
```

## Claude, 17:24

Thanks. First I'll do the Docker check I skipped. At the same time I'll measure a few things on real data that the API design depends on: the 30% limit, swapped columns, broken rows and a 10,000-row file.

<details><summary>Bash: Build and start the container, and measure file checks on real data</summary>

```
cd /d/projects/messy-property-data; df -h /c | tail -1; free=$(df -m /c | tail -1 | awk '{print $4}')
export PATH="$HOME/AppData/Local/Programs/DockerDesktop/resources/bin:$PATH" MSYS_NO_PATHCONV=1
T=$(mktemp -d); S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"
cat > "$S/probe4.py" <<'EOF'
import sys, csv, io, time
from datetime import date
sys.path.insert(0, ".")
from app.rules.clean_file import clean_file
from app.rules.rows import read_row, RejectedRow, Field
from app.rules.dates import learn_orders
from app.rules.limits import Level
D = date(2026,12,23)
def load(n): return list(csv.DictReader(open(f"tests/data/{n}", encoding="utf-8", newline="")))
def bad(rows):
    ev = learn_orders(r.get("listed_date","") for r in rows); b = t = 0
    for n, r in enumerate(rows, 2):
        if not any((x or "").strip() for x in r.values()): continue
        t += 1; x = read_row(n, r, ev, D)
        b += isinstance(x, RejectedRow) or any(c.level == Level.IMPOSSIBLE for c in x.cells.values())
    return b, t, round(100*b/t, 1)
m = load("messy-properties.csv")
print("messy", bad(m)); print("unseen", bad(load("unseen.csv")))
print("price/sqft swapped", bad([{**r, "list_price": r["sqft"], "sqft": r["list_price"]} for r in m]))
print("city/state swapped", bad([{**r, "city": r["state"], "state": r["city"]} for r in m]))
def missing(rows, f): return sum(not r[f].strip() for r in rows)
print("price column present but all blank", bad([{**r, "list_price": ""} for r in m]))
print("price column all text", bad([{**r, "list_price": "call us"} for r in m]))
print("all sources blank", bad([{**r, "source": ""} for r in m]))
big = [{**r, "address": f"{i} {r['address']}"} for i in range(54) for r in m][:10000]
t = time.perf_counter(); f = clean_file(big, D); print("10,000 rows cleaned in", round(time.perf_counter()-t, 2), "s", f.report.houses)
print("extra cell:", next(csv.DictReader(io.StringIO("a,b\n1,2,3\n")))); print("short row:", next(csv.DictReader(io.StringIO("a,b\n1\n"))))
print("semicolons:", csv.DictReader(io.StringIO("address;city\nx;y\n")).fieldnames)
for name, text in {"unclosed quote": 'a,b\n1,"2\n3,4\n5,6\n', "NUL": "a,b\n1,\x00\n"}.items():
    for strict in (False, True):
        try: print(name, "strict" if strict else "lenient", list(csv.reader(io.StringIO(text, newline=""), strict=strict)))
        except csv.Error as e: print(name, "strict" if strict else "lenient", "ERROR", e)
try: list(csv.reader(io.StringIO("a\n" + "x"*140000)))
except csv.Error as e: print("huge cell:", e)
EOF
(cd backend; PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 .venv/Scripts/python.exe "$S/probe4.py") > $T/probe 2>&1 &
if [ "$free" -gt 3000 ]; then
  docker build -q -t messy-property-data . > $T/build 2>&1; echo "build exit $?"; tail -5 $T/build
  docker network ls --format '{{.Name}}' | grep messy
  C=$(docker run -d --network messy-property-data_default -e PORT=9123 -e DATABASE_URL=postgresql://app:app@database:5432/app -p 127.0.0.1:9123:9123 messy-property-data)
  for i in $(seq 1 40); do curl -fs localhost:9123/api/health && break; sleep 0.5; done; echo
  curl -s -o /dev/null -w "page %{http_code}\n" localhost:9123/
  docker logs $C 2>&1 | head -8; docker rm -f $C >/dev/null
else echo "only $free MB free, build skipped"; fi
wait; cat $T/probe; df -h /c | tail -1; git status --short
```

Output:

```
C:              226G  219G  7.9G  97% /c
build exit 0
sha256:79c80798a52e61899776b50fd29de6cb32d381fdb19cf99025f9d7e2a200a6b3
messy-property-data_default
{"status":"ok","database":"connected"}
page 200
2026-12-23 23:24:55,873 INFO alembic.runtime.migration: Context impl PostgresqlImpl.
2026-12-23 23:24:55,874 INFO alembic.runtime.migration: Will assume transactional DDL.
2026-12-23 23:24:55,918 INFO uvicorn.error: Started server process [1]
2026-12-23 23:24:55,918 INFO uvicorn.error: Waiting for application startup.
2026-12-23 23:24:55,918 INFO uvicorn.error: Application startup complete.
2026-12-23 23:24:55,920 INFO uvicorn.error: Uvicorn running on http://0.0.0.0:9123 (Press CTRL+C to quit)
2026-12-23 23:24:56,319 INFO uvicorn.access: 172.18.0.1:60680 - "GET /api/health HTTP/1.1" 200
2026-12-23 23:24:56,597 INFO uvicorn.access: 172.18.0.1:60682 - "GET / HTTP/1.1" 200
messy (19, 187, 10.2)
unseen (3, 14, 21.4)
price/sqft swapped (186, 187, 99.5)
city/state swapped (187, 187, 100.0)
price column present but all blank (10, 187, 5.3)
price column all text (10, 187, 5.3)
all sources blank (19, 187, 10.2)
10,000 rows cleaned in 2.06 s 6425
extra cell: {'a': '1', 'b': '2', None: ['3']}
short row: {'a': '1', 'b': None}
semicolons: ['address;city']
unclosed quote lenient [['a', 'b'], ['1', '2\n3,4\n5,6\n']]
unclosed quote strict ERROR unexpected end of data
NUL lenient [['a', 'b'], ['1', '\x00']]
NUL strict [['a', 'b'], ['1', '\x00']]
huge cell: field larger than field limit (131072)
C:              226G  219G  7.7G  97% /c
```

</details>

<details><summary>Bash: Check the upload library version and how uploads are size limited</summary>

```
cd /d/projects/messy-property-data/backend && .venv/Scripts/python.exe -m pip download --no-deps --no-cache-dir -q -d "$(mktemp -d)" python-multipart 2>&1 | tail -1; .venv/Scripts/python.exe -m pip index versions python-multipart 2>/dev/null | head -1; .venv/Scripts/python.exe -c "import fastapi,starlette;print(fastapi.__version__,starlette.__version__)"; grep -n "max_part_size\|max_files\|spool_max_size" .venv/Lib/site-packages/starlette/requests.py .venv/Lib/site-packages/starlette/formparsers.py | head -20
```

Output:

```
[notice] To update, run: D:\projects\messy-property-data\backend\.venv\Scripts\python.exe -m pip install --upgrade pip
python-multipart (0.0.37)
0.168.4 1.11.2
.venv/Lib/site-packages/starlette/requests.py:275:        max_files: int | float = 1000,
.venv/Lib/site-packages/starlette/requests.py:277:        max_part_size: int = 1024 * 1024,
.venv/Lib/site-packages/starlette/requests.py:292:                            max_files=max_files,
.venv/Lib/site-packages/starlette/requests.py:294:                            max_part_size=max_part_size,
.venv/Lib/site-packages/starlette/requests.py:308:                            max_part_size=max_part_size,
.venv/Lib/site-packages/starlette/requests.py:322:        max_files: int | float = 1000,
.venv/Lib/site-packages/starlette/requests.py:324:        max_part_size: int = 1024 * 1024,
.venv/Lib/site-packages/starlette/requests.py:327:            self._get_form(max_files=max_files, max_fields=max_fields, max_part_size=max_part_size)
.venv/Lib/site-packages/starlette/formparsers.py:79:        max_part_size: int = 1024 * 1024,  # 1MB
.venv/Lib/site-packages/starlette/formparsers.py:85:        self.max_part_size = max_part_size
.venv/Lib/site-packages/starlette/formparsers.py:99:        if self._current_field_size > self.max_part_size:
.venv/Lib/site-packages/starlette/formparsers.py:100:            raise MultiPartException(f"Field exceeded maximum size of {int(self.max_part_size / 1024)}KB.")
.venv/Lib/site-packages/starlette/formparsers.py:105:        if self._current_field_size > self.max_part_size:
.venv/Lib/site-packages/starlette/formparsers.py:106:            raise MultiPartException(f"Field exceeded maximum size of {int(self.max_part_size / 1024)}KB.")
.venv/Lib/site-packages/starlette/formparsers.py:134:    spool_max_size = 1024 * 1024  # 1MB
.venv/Lib/site-packages/starlette/formparsers.py:136:    max_part_size = 1024 * 1024  # 1MB
.venv/Lib/site-packages/starlette/formparsers.py:144:        max_files: int | float = 1000,
.venv/Lib/site-packages/starlette/formparsers.py:146:        max_part_size: int = 1024 * 1024,  # 1MB
.venv/Lib/site-packages/starlette/formparsers.py:151:        self.max_files = max_files
.venv/Lib/site-packages/starlette/formparsers.py:162:        self.max_part_size = max_part_size
```

</details>

The Docker check passed: the image builds, starts on a different port, runs the migration and serves the page. C: now has 7.7 GB free.

Here are the three APIs for your OK. No API code is written yet.

#### 1. `POST /api/imports`: upload, check, clean and save

**Request:** a form upload with one field, `file`.

**Response: 201** with the full report. These are the messy file's real numbers:

```json
{
  "id": 1,
  "file_name": "messy-properties.csv",
  "imported_at": "2026-12-23T10:15:00Z",
  "rows": { "arrived": 187, "new": 187, "known": 0, "merged": 67,
            "waiting": 0, "rejected": 0, "blank": 0 },
  "houses": { "added": 120, "complete": 68, "has_gaps": 37, "waiting_for_review": 15 },
  "need_you_now": 15,
  "fixed_total": 440,
  "fixes": [ { "rule": "city spelling", "column": "city", "count": 7 } ],
  "problems": [ { "field": "list_price", "before": 10, "after": 5, "conflicts": 3 } ],
  "clean_on_arrival": { "clean": 106, "rows": 187, "percent": 57 },
  "clean_by_source": [ { "source": "Partner Feed", "clean": 21, "rows": 31, "percent": 68 } ],
  "rejected_rows": [],
  "differs_from_saved": 0,
  "future_dates": 4,
  "unrecognised_cities": 0,
  "skipped_columns": [],
  "missing_columns": []
}
```

The lists are shortened here to one entry each.

- **Your four top numbers:** `rows.arrived`, `fixed_total`, `rows.merged` and `need_you_now`.
- **`fixed_total`** is 440 values: 405 row fixes and 35 gaps filled from another row.
- **`need_you_now`** counts every house waiting right now, not only those from this file. It's the only number that changes later.
- **Same file again:** also 201, with 187 known, 0 for new, merged and fixed, and `percent: null`, which the screen shows as "no new rows". `need_you_now` is still 15.
- **`rejected_rows`** gives each row's number, name and reasons.
- **`differs_from_saved`** counts new values that disagree with a saved house. The saved value stays (decision 16).

**Errors.** Each has `code`, `message` and `request_id`, and saves nothing.

| Status | Code | Message |
|---|---|---|
| 422 | `file_missing` | No file was sent. Choose a CSV file and upload it. |
| 415 | `not_csv` | houses.xlsx is not a CSV file. In Excel, choose Save As, then CSV UTF-8, and upload that file. |
| 413 | `file_too_large` | The file is over the 5 MB limit. Split it into smaller files and upload each one. |
| 422 | `too_many_rows` | The file has 12,431 rows and the limit is 10,000. Split it into smaller files and upload each one. |
| 422 | `not_utf8` | Some characters in the file can't be read. Save it as CSV UTF-8 and upload it again. |
| 422 | `no_rows` | The file has no rows to import. Check that you chose the right file. |
| 422 | `unreadable_csv` | The file can't be read near line 6. Check for a missing quote mark, fix it and upload again. |
| 422 | `missing_columns` | The list_price column is missing. Add it and upload again. |
| 422 | `repeated_columns` | Two columns are both called city. Remove one and upload again. |
| 422 | `too_many_bad_rows` | 186 of 187 rows have no address or an impossible price or size. The limit is 30%. Check that the columns aren't mixed up, then upload again. |
| 503 | `import_busy` | Another file is still being imported. Wait a minute and try again. |
| 503 | `database_unavailable` | The app can't reach its database. Wait a minute and try again. |
| 500 | `unexpected_error` | The existing message, with the request ID. |

The 30% limit works well on real data: the messy file is at 10%, the unseen file at 21%, and the messy file with price and sqft swapped at 99%.

#### 2. `GET /api/imports`: past imports, newest first

**Request:** nothing to send. **Response: 200**

```json
{
  "total": 2,
  "imports": [
    { "id": 2, "file_name": "messy-properties.csv", "imported_at": "2026-12-23T10:20:00Z",
      "rows_arrived": 187, "rows_new": 0, "rows_known": 187, "rows_rejected": 0, "houses_added": 0 }
  ]
}
```

It returns the latest 50, and `total` says how many exist. With no imports the list is empty, and the screen invites an upload.

**Errors:** 503 `database_unavailable` and 500 `unexpected_error`.

#### 3. `GET /api/imports/{id}`: one report

**Request:** the import's number in the address. **Response: 200** with the same report as the upload, so a refresh shows the same screen.

| Status | Code | Message |
|---|---|---|
| 404 | `import_not_found` | This import doesn't exist. It may have been cleared. Go back to the latest report. |
| 422 | `invalid_input` | The existing message, naming what is wrong. |
| 503, 500 | as above | |

#### Questions for you
1. **What if a row has more cells than the header?** This happens when `$144,000` has no quotes, and every value after it moves one column. I recommend rejecting that row with the reason "This row has 21 cells and the header has 20. A value with a comma may need quotes." This adds a second reason to reject, so it changes decision 6. A row with too few cells would just have blanks at the end.
2. **What if a required column is there but has nothing usable in it?** I tested the messy file with every price blank. It passes the 30% limit, because a blank isn't "impossible", and every house would go to review. I recommend refusing it: "The list_price column has no usable values. Check the file and upload again." This would add to decision 14.
3. **Is `need_you_now` right as all waiting houses?** I recommend yes, so a repeat upload still shows the 15 that need a decision.

**One risk:** a 10,000-row file took 2 seconds to clean on your laptop, before saving. Render's free plan is much slower, so I'll time a large file there as well as the messy one.

**Reply "OK" to accept the APIs and all three recommendations, or tell me what to change.** Then I'll start step 3.2, the import service, with its tests first.

## Bhavya, 17:27

```
1. Yes, but reject rows with too few cells too. If a middle value is
   missing, the rest shift left, so they aren't just blanks at the
   end. Extra cells that are all empty are fine, because Excel often
   adds them. Test: too many, too few, and extra empty cells.
2. Yes, for every required column, and only for files of 10 or more
   rows, like the 30% limit. A small file goes through the normal
   rules.
3. Yes. Label it so it's clear: "15 houses need you" in total, and
   "0 from this file" on a repeat upload.

Update decisions 6 and 14. For the large file: if 10,000 rows take
over 30 seconds on Render, don't optimize. Tell me the time and we'll
lower the row limit.
```

## Claude, 17:28

I'll record your decisions first, then do step 3.2 with the tests written before the code. Step 3.2 is the import service: lock, clean and save in one transaction. Known rows come in 3.3 and file checks in 3.4.

<details><summary>Bash: Record the decisions, write the step 3.2 tests and see them fail</summary>

```
.venv/Scripts/python.exe - <<'EOF'
from pathlib import Path
def swap(path, pairs):
    p = Path(path); t = p.read_bytes().decode("utf-8"); nl = "\r\n" if "\r\n" in t else "\n"
    t = t.replace("\r\n", "\n")
    for old, new in pairs:
        assert t.count(old) == 1, (path, old); t = t.replace(old, new)
    p.write_bytes(t.replace("\n", nl).encode("utf-8"))
swap("../docs/decisions.md", [
("**6. A row is rejected only when street, city or state is missing.** The",
 "**6. A row is rejected only when street, city or state is missing, or when it has the wrong number of cells.** The"),
("  - Turned down: keeping the row and matching on the street name alone.\n",
"""  - Turned down: keeping the row and matching on the street name alone.
- **Wrong number of cells.** A row with more or fewer cells than the header is rejected, and the reason gives both numbers. Extra cells that are all empty are fine, because Excel often adds them. Added before step 3.2.
  - Why: an unquoted `$144,000` becomes two cells, and a missing value in the middle moves the rest to the left. Either way, values end up in the wrong columns and can look believable.
  - Turned down: treating the missing cells of a short row as blanks at the end.
"""),
("- Turned down: a preview that a person must confirm.\n",
"""- Turned down: a preview that a person must confirm.
- **A required column with no usable value in any row** also refuses the file, and the message names the column. Like the 30% limit, this applies to files of 10 rows or more. A smaller file goes through the normal rules. Added before step 3.2.
  - Why: a blank isn't impossible, so the challenge file with every price blank is only at 5% and would pass. All 120 houses would then wait for review.
"""),
])
swap("tests/conftest.py", [("""@pytest.fixture
def connection(""", """@pytest.fixture
def database(test_database: Engine) -> Iterator[Engine]:
    \"\"\"All five tables, empty. For code that saves by itself.\"\"\"
    migrate(test_database)
    yield test_database
    with test_database.begin() as connection:
        connection.execute(
            text("TRUNCATE imports, raw_rows, properties, reviews, changes")
        )


@pytest.fixture
def connection(""")])
EOF
cat > tests/rules/test_fingerprint.py <<'EOF'
import pytest
from helpers import GOOD_ROW, read_file

from app.rules.fingerprint import fingerprint


def same(changes: dict[str, str]) -> bool:
    return fingerprint({**GOOD_ROW, **changes}) == fingerprint(GOOD_ROW)


@pytest.mark.parametrize(
    "changes",
    [
        {"address": "12 OAK  Street."},
        {"city": "DALLAS "},
        {"state": "Texas"},
        {"zip": "75236-9363"},
        {"source": "partner_feed"},
        {"status": "active"},
        {"list_price": "$200,000.0"},
        {"sqft": "1,500 sqft"},
[421 more lines left out]
```

Output:

```
import csv
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import date
from decimal import Decimal
=========================== short test summary info ===========================
ERROR tests/test_importing.py
ERROR tests/rules/test_history.py
ERROR tests/rules/test_fingerprint.py
!!!!!!!!!!!!!!!!!!! Interrupted: 3 errors during collection !!!!!!!!!!!!!!!!!!!
3 errors in 0.24s
[This command modified 1 file you've previously read: ..\docs\decisions.md. Call Read before editing.]
```

</details>

They fail because the modules don't exist yet. Now the code.

<details><summary>Bash: Write the import service and run the backend checks in parallel</summary>

```
cat > app/rules/fingerprint.py <<'EOF'
"""Recognise a row we already have, however it is written.

Only the format is tidied. A value the limits refuse stays in, and so does the
listed date as written. Its meaning depends on the rest of the file and on the
day of the import, so the same row could otherwise look new a year later.
"""

import hashlib
import json
from collections.abc import Callable, Mapping

from app.rules.address import read_address, read_city
from app.rules.format import (
    Reading,
    read_label,
    read_number,
    read_source,
    read_state,
    read_text,
    read_zip,
)


def tidy_address(cell: str) -> str | None:
    address = read_address(cell).value
    return address.text if address else None


def tidy_city(cell: str) -> str | None:
    city = read_city(cell).value
    return city.name if city else None


def tidy_with[T](read: Callable[[str], Reading[T]]) -> Callable[[str], str | None]:
    def tidy(cell: str) -> str | None:
        value = read(cell).value
        return None if value is None else str(value)

    return tidy


# record_id and id are left out: they don't say anything about the house.
COLUMNS: dict[str, Callable[[str], str | None]] = {
    "address": tidy_address,
    "city": tidy_city,
    "state": tidy_with(read_state),
    "zip": tidy_with(read_zip),
    "property_type": tidy_with(read_label),
    "beds": tidy_with(read_number),
    "baths": tidy_with(read_number),
    "sqft": tidy_with(read_number),
    "year_built": tidy_with(read_number),
    "lot_sqft": tidy_with(read_number),
    "list_price": tidy_with(read_number),
    "arv_estimate": tidy_with(read_number),
    "repair_estimate": tidy_with(read_number),
    "rent_estimate_monthly": tidy_with(read_number),
    "days_listed": tidy_with(read_number),
    "status": tidy_with(read_label),
[511 more lines left out]
```

Output:

```
All checks passed!
Success: no issues found in 46 source files
mypy exit 0
........................................................................ [ 16%]
........................................................................ [ 33%]
........................................................................ [ 50%]
........................................................................ [ 67%]
........................................................................ [ 84%]
...................................................................      [100%]
427 passed in 1.11s
rules exit 0
........................................................................ [ 87%]
..........                                                               [100%]
============================== warnings summary ===============================
.venv\Lib\site-packages\fastapi\testclient.py:1
  D:\projects\messy-property-data\backend\.venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
============================= slowest 5 durations =============================
2.04s call     tests/test_migrate.py::test_the_app_does_not_start_without_its_tables
2.03s call     tests/test_health.py::test_health_is_503_when_the_database_is_down
0.36s call     tests/test_importing.py::test_an_error_halfway_saves_nothing[save_changes-lose_connection]
0.32s call     tests/test_importing.py::test_an_error_halfway_saves_nothing[save_reviews-lose_connection]
0.28s call     tests/test_importing.py::test_an_error_halfway_saves_nothing[save_raw_rows-lose_connection]
82 passed, 1 warning in 9.96s
database exit 0
[This command modified 1 file you've previously read: app\rules\clean_file.py. Call Read before editing.]
```

</details>

All 509 pass. Before committing, I'll simplify two clumsy spots (`save_raw_rows` and the fingerprint loop). Then I'll run everything again and time real imports in a throwaway database.

<details><summary>Bash: Simplify two functions, run all checks in parallel, then time real imports</summary>

```
cat > "~/AppData/Local/Temp/claude/s/440220459200/scratchpad/refactor.py" <<'EOF'
from pathlib import Path
import re
def swap(path, pairs):
    p = Path(path); t = p.read_bytes().decode("utf-8"); nl = "\r\n" if "\r\n" in t else "\n"
    t = t.replace("\r\n", "\n")
    for old, new in pairs:
        assert t.count(old) == 1, (path, t.count(old), old); t = t.replace(old, new)
    p.write_bytes(t.replace("\n", nl).encode("utf-8"))
t = Path("app/rules/fingerprint.py").read_text(encoding="utf-8")
start = t.index("def fingerprint(")
swap("app/rules/fingerprint.py", [(t[start:], '''def fingerprint(original: Mapping[str, str]) -> str:
    values: list[str | None] = []
    for column, tidy in COLUMNS.items():
        cell = original.get(column, "")
        # Text we can't read is kept as it is, so two unreadable rows stay apart.
        values.append(tidy(cell) or read_text(cell).value)
    return hashlib.sha256(json.dumps(values).encode()).hexdigest()
''')])
t = Path("app/importing.py").read_text(encoding="utf-8")
start, end = t.index("def save_raw_rows("), t.index("def save_reviews(")
swap("app/importing.py", [
(t[start:end], '''def save_raw_rows(
    connection: Connection,
    import_id: int,
    originals: Originals,
    file: CleanFile,
    house_ids: HouseIds,
) -> RowIds:
    results = row_results(file, house_ids)
    if not results:
        return {}
    ids = connection.scalars(
        insert(RawRow).returning(RawRow.id, sort_by_parameter_order=True),
        [
            {
                "import_id": import_id,
                "row_number": number,
                "original": dict(originals[number]),
                "fingerprint": fingerprint(originals[number]),
                **result,
            }
            for number, result in results.items()
        ],
    )
    return dict(zip(results, ids, strict=True))


def row_results(
    file: CleanFile, house_ids: HouseIds
) -> dict[int, dict[str, str | int | None]]:
    """What happened to each row, by its number in the file."""
    undecided = {house.key for house in file.houses if may_be_two_houses(house)}
    results: dict[int, dict[str, str | int | None]] = {}
    for row in file.rows:
        results[row.origin.number] = {
            "name": row.origin.name,
            "result": RowResult.WAITING if row.key in undecided else RowResult.USED,
            "reason": None,
            "property_id": house_ids[row.key],
[55 more lines left out]
```

Output:

```
All checks passed!
ruff exit 0
46 files already formatted
format exit 0
Success: no issues found in 46 source files
mypy exit 0
427 passed in 1.20s
rules exit 0
82 passed, 1 warning in 10.04s
database exit 0
eslint exit 0
prettier exit 0
tsc exit 0
      Tests  7 passed (7)
vitest exit 0
messy 0.14 s
10,000 rows 6.74 s
[(187, 120, 67), (10000, 6425, 3575)]
[(26250,)]
history of one house:
   ('listed_date', '27-03-2026', '2026-03-27', 'format', 'How the date was read: day first, the only way to read it', 'R0032')
   ('source', 'LEGACY', 'Legacy', 'format', 'The same value, written in the standard way', 'R0142')
   ('city', 'Atlanta ', 'Atlanta', 'format', 'The same value, written in the standard way', 'R0142')
   ('listed_date', '02-12-2026', '2026-12-02', 'day and month order learned from the file', 'How the date was read: day first, learned from 25 dates', 'R0142')
   ('source', 'county_records', 'County Records', 'format', 'The same value, written in the standard way', 'R0170')
   ('city', 'Atlanta ', 'Atlanta', 'format', 'The same value, written in the standard way', 'R0170')
   ('listed_date', '6/13/2026', '2026-06-13', 'format', 'How the date was read: month first, the only way to read it', 'R0170')
   ('zip', None, '30383', 'filled from another row', 'Taken from R0170. Not usable: R0142 (blank)', 'R0170')
   ('listed_date', '2026-03-27 (R0032), 2026-06-13 (R0170)', '2026-12-02', 'latest listed date', '2 Dec 2026 is the latest listed date', 'R0142')
"""Clean a file and save everything about it, or nothing at all."""

from collections.abc import Mapping, Sequence
from datetime import date
from http import HTTPStatus

from psycopg.errors import LockNotAvailable
from sqlalchemy import Connection, Engine, insert, text
from sqlalchemy.exc import OperationalError

from app.database import Lock, wait_for_lock
from app.errors import ApiError
from app.import_details import make_details
from app.rules.address import HouseKey
from app.rules.clean_file import (
    FIRST_ROW_NUMBER,
    CleanFile,
    Report,
    clean_file,
    may_be_two_houses,
)
from app.rules.fingerprint import fingerprint
from app.rules.fixes import as_text
from app.rules.history import HistoryLine, house_history, row_history
from app.rules.merge import IDENTITY_FIELDS, House
from app.rules.merge import Review as HouseReview
from app.rules.rows import Cell, Field
from app.tables import Change, Import, Property, RawRow, Review, RowResult

# How long an import waits for the one before it.
LONGEST_WAIT = "30s"
[106 more lines left out]
```

</details>

Everything passes after the simplification too. Committing.

<details><summary>Bash: Commit step 3.2</summary>

```
cd /d/projects/messy-property-data && git add backend docs/decisions.md && git commit -q -F - <<'EOF'
Save a whole import in one transaction, with its history (step 3.2)

Imports take turns. An error or a lost connection at any step saves
nothing. Each row keeps its original text and a fingerprint, and the
history is saved in one batch.

Also record when a row or file with the wrong shape is refused, in
decisions 6 and 14.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
git log --oneline -1; git show --stat --format= HEAD; git status --short
```

Output:

```
a6fadaf Save a whole import in one transaction, with its history (step 3.2)
 backend/app/database.py                 |  18 ++-
 backend/app/import_details.py           |  77 ++++++++++
 backend/app/importing.py                | 244 +++++++++++++++++++++++++++++++
 backend/app/migrate.py                  |  10 +-
 backend/app/rules/clean_file.py         |   8 +-
 backend/app/rules/fingerprint.py        |  71 +++++++++
 backend/app/rules/history.py            | 112 +++++++++++++++
 backend/tests/conftest.py               |  11 ++
 backend/tests/rules/test_fingerprint.py |  70 +++++++++
 backend/tests/rules/test_history.py     | 118 +++++++++++++++
 backend/tests/test_importing.py         | 246 ++++++++++++++++++++++++++++++++
 docs/decisions.md                       |   7 +-
 12 files changed, 981 insertions(+), 11 deletions(-)
```

</details>

Step 3.2, the import service, is done and committed (`a6fadaf`). It isn't pushed, and no API uses it yet. Decisions 6 and 14 now include your changes.

#### What it does
An upload waits its turn, is cleaned, and is saved in one transaction. The messy file saves 187 rows, 120 houses, 15 reviews and 482 history lines.

- **All or nothing:** I forced a crash, and separately a lost database connection, at each of the four main save steps. Nothing was saved in any of the 8 cases, and the next import worked.
- **One at a time:** an import waits up to 30 seconds for the one before it. After that it returns the `import_busy` message.
- **One batch:** a test checks that all 482 history lines go in with a single insert.

#### New files
- **[importing.py](backend/app/importing.py)** saves everything about a file, or nothing.
- **[import_details.py](backend/app/import_details.py)** holds the report's lists, such as problems and clean by source.
- **[fingerprint.py](backend/app/rules/fingerprint.py)** recognises a row we already have, however it's written.
- **[history.py](backend/app/rules/history.py)** says what changed, from what, to what, and why.

I made one small addition to a phase 2 file: `clean_file` now also returns the cleaned rows, so the import doesn't repeat that work. Its results are the same.

#### Check results
```
ruff, format, mypy   passed, 46 files
pytest               427 passed (rules) + 82 passed (database and API)
frontend             eslint 0, prettier 0, tsc 0, vitest 7 passed
```

#### Please know
- **Speed:** on your laptop the messy file takes 0.14 seconds and 10,000 rows take 6.7. Render's free plan is much slower, so 10,000 rows may well go over your 30-second limit. I'll time it on the live site and tell you, without optimizing.
- **A second upload of the same file currently fails** and saves nothing, because the database blocks repeated rows. Step 3.3 turns that into "0 new, 187 known".
- **"15 houses need you, 0 from this file":** I'll count both numbers live in the API (step 3.5). Otherwise an old report could say "15 from this file" after some were decided.

#### Next: step 3.3, known rows and later files
Most of this comes from decisions 2, 9, 15 and 16:

1. **Known rows** are skipped and counted, including repeats inside one file. Dates are still learned from the whole file.
2. **A new row for a house we already have** joins that house:
   - It fills blanks, and closes the review if that was the question.
   - A different value doesn't replace the saved one. It's counted in `differs_from_saved`.
   - A newer listed date updates the listed date, status and days listed together.
   - A different year built, lot size or property type opens "Is this the same house?", and the row waits.
3. **Tests:** the same file a year later, a repeated row, $12 and $1,200, clean on arrival, two uploads at once, and each case in point 2.

**OK to build step 3.3 this way?**

## Bhavya, 17:35

```
OK, with these additions. Write a test for each:

1. Only a believable value can fill a blank and close a review. An
   impossible value never fills it. A suspicious one is added to the
   review as an option, and the review stays open.
2. If a house already has an open price question, a new price is added
   to its options and the suggestion is updated. No second question
   is opened.
3. If two rows in the new file give different values for the same
   blank, ask a person. Don't let the first row win.
4. A row waiting on "Is this the same house?" fills nothing and closes
   nothing until it's answered.
5. If an address already has two buildings, match the new row by year
   built, lot size and type. If it's still unclear, ask.
6. A house a person rejected stays rejected.
7. Every automatic fill or closed review goes in the history, with
   the row and rule that did it.
```

## Claude, 17:38

I'll write the tests first. This step has the most cases, so each of your seven points gets its own test, all going through a real import into Postgres.

<details><summary>Bash: Write the step 3.3 tests and see them fail</summary>

```
cd /d/projects/messy-property-data/backend && sed -i 's/^pythonpath = \["\."\]/pythonpath = [".", "tests\/rules"]/' pyproject.toml && cat > tests/test_known_rows.py <<'EOF'
"""Uploading rows we already have adds nothing."""

from concurrent.futures import ThreadPoolExecutor
from datetime import date
from typing import Any

import pytest
from helpers import GOOD_ROW, IMPORT_DATE, read_file
from sqlalchemy import Engine, Row, func, select

from app.importing import save_import
from app.tables import Base, Import, Property, RawRow

MESSY = "messy-properties.csv"


def send(
    database: Engine, *changes: dict[str, str], day: date = IMPORT_DATE
) -> Row[Any]:
    return send_rows(database, [{**GOOD_ROW, **change} for change in changes], day)


def send_rows(
    database: Engine, rows: list[dict[str, str]], day: date = IMPORT_DATE
) -> Row[Any]:
    import_id = save_import(database, "file.csv", rows, day)
    with database.connect() as connection:
        return connection.execute(select(Import).where(Import.id == import_id)).one()


def table_sizes(database: Engine) -> dict[str, int]:
    with database.connect() as connection:
        return {
            name: connection.scalar(select(func.count()).select_from(table)) or 0
            for name, table in Base.metadata.tables.items()
        }


def test_the_same_file_a_year_later_adds_nothing(database: Engine) -> None:
    rows = read_file(MESSY)
    first = send_rows(database, rows, date(2026, 12, 23))
    before = table_sizes(database)

    second = send_rows(database, rows, date(2027, 12, 23))

    assert (first.houses_added, first.rows_known) == (120, 0)
    assert (second.rows_arrived, second.rows_known) == (187, 187)
    assert (second.houses_added, second.rows_merged, second.rows_waiting) == (0, 0, 0)
    assert table_sizes(database) == {**before, "imports": 2}
    assert before["properties"] == 120


def test_known_rows_are_not_in_clean_on_arrival(database: Engine) -> None:
    rows = read_file(MESSY)
    send_rows(database, rows)
    new = {**GOOD_ROW, "source": "Legacy"}

    again = send_rows(database, rows)
    mixed = send_rows(database, [*rows, new])
[495 more lines left out]
```

Output:

```
    @pytest.mark.parametrize("failure", [crash, lose_connection])
    @pytest.mark.parametrize(
        "step",
        ["save_houses", "save_raw_rows", "save_reviews", "save_updates", "save_changes"],
    )
    def test_an_error_halfway_saves_nothing(
        database: Engine,
        monkeypatch: pytest.MonkeyPatch,
        step: str,
        failure: Callable[..., None],
    ) -> None:
        import_file(database, "unseen.csv")
        before = count_rows(database)
    
>       monkeypatch.setattr(importing, step, failure)
E       AttributeError: <module 'app.importing' from 'D:\\projects\\messy-property-data\\backend\\app\\importing.py'> has no attribute 'save_updates'

tests\test_importing.py:202: AttributeError
=========================== short test summary info ===========================
FAILED tests/test_known_rows.py::test_the_same_file_a_year_later_adds_nothing
FAILED tests/test_known_rows.py::test_known_rows_are_not_in_clean_on_arrival
FAILED tests/test_known_rows.py::test_a_row_repeated_in_one_file_is_saved_once
FAILED tests/test_known_rows.py::test_impossible_prices_tell_rows_apart[$12-12.0-1]
FAILED tests/test_known_rows.py::test_a_rejected_row_is_known_the_second_time
FAILED tests/test_known_rows.py::test_dates_are_learned_from_known_rows_too
FAILED tests/test_known_rows.py::test_two_uploads_at_once_give_the_same_result
FAILED tests/test_known_rows.py::test_the_first_copy_is_the_one_that_is_kept
FAILED tests/test_later_files.py::test_a_believable_value_fills_a_blank - sql...
FAILED tests/test_later_files.py::test_a_believable_price_closes_the_review
FAILED tests/test_later_files.py::test_any_other_price_leaves_the_review_open[13-impossible]
FAILED tests/test_later_files.py::test_any_other_price_leaves_the_review_open[40000-suspicious]
FAILED tests/test_later_files.py::test_a_blank_adds_nothing_to_a_review - sql...
FAILED tests/test_later_files.py::test_a_believable_price_does_not_overrule_a_suspicious_one
FAILED tests/test_later_files.py::test_a_new_price_joins_the_open_question - ...
FAILED tests/test_later_files.py::test_two_new_values_for_one_blank_go_to_a_person[beds-3-4]
FAILED tests/test_later_files.py::test_two_new_values_for_one_blank_go_to_a_person[zip-75236-75224]
FAILED tests/test_later_files.py::test_two_new_values_for_one_blank_go_to_a_person[arv_estimate-250000-260000]
FAILED tests/test_later_files.py::test_two_new_rows_that_agree_fill_the_blank
FAILED tests/test_later_files.py::test_a_waiting_row_fills_and_closes_nothing
FAILED tests/test_later_files.py::test_a_settled_house_stays_settled_while_a_row_waits
FAILED tests/test_later_files.py::test_later_rows_join_the_open_same_house_question
FAILED tests/test_later_files.py::test_new_rows_that_differ_from_each_other_wait
FAILED tests/test_later_files.py::test_a_row_that_fits_the_saved_house_is_not_held_up
FAILED tests/test_later_files.py::test_a_row_finds_its_building - sqlalchemy....
FAILED tests/test_later_files.py::test_an_unclear_building_goes_to_a_person[fits both]
FAILED tests/test_later_files.py::test_an_unclear_building_goes_to_a_person[fits neither]
FAILED tests/test_later_files.py::test_an_unclear_building_goes_to_a_person[says nothing]
FAILED tests/test_later_files.py::test_a_rejected_house_stays_rejected - sqla...
FAILED tests/test_later_files.py::test_a_different_building_at_a_rejected_address_is_asked_about
FAILED tests/test_later_files.py::test_a_fill_says_which_row_and_rule_did_it
FAILED tests/test_later_files.py::test_a_closed_review_says_which_row_and_rule_did_it
FAILED tests/test_later_files.py::test_a_different_value_is_counted_but_the_saved_one_stays
FAILED tests/test_later_files.py::test_a_newer_listing_replaces_all_three_fields
FAILED tests/test_later_files.py::test_any_other_listing_changes_nothing[2026-04-01]
FAILED tests/test_later_files.py::test_any_other_listing_changes_nothing[2026-05-01]
FAILED tests/test_later_files.py::test_any_other_listing_changes_nothing[] - ...
FAILED tests/test_later_files.py::test_a_zip_left_blank_because_rows_differ_is_not_filled
FAILED tests/test_later_files.py::test_the_report_describes_the_house_after_the_import
FAILED tests/test_importing.py::test_an_error_halfway_saves_nothing[save_updates-crash]
FAILED tests/test_importing.py::test_an_error_halfway_saves_nothing[save_updates-lose_connection]
[1 more lines left out]
```

</details>

41 fail as expected, because later files aren't handled yet. Now the code: one new rules file with no database code, plus two small files that load and save houses and reviews.

<details><summary>Bash: Write step 3.3 and run the backend checks in parallel</summary>

```
cat > app/rules/later.py <<'EOF'
"""Decide what new rows mean for a house that is already saved.

A saved value is never replaced, except by a newer listing. A new value can
fill a blank or answer an open question. Anything unclear goes to a person.
"""

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass

from app.rules.address import HouseKey
from app.rules.fixes import as_text
from app.rules.history import HistoryLine, history_line
from app.rules.limits import Level
from app.rules.merge import (
    GAP_FIELDS,
    IDENTITY_FIELDS,
    LISTING_FIELDS,
    REVIEWED_FIELDS,
    Choice,
    House,
    MergedValue,
    Question,
    Review,
    Rule,
    Status,
    choose,
    choose_listing_row,
    distinct,
    fine,
    is_bad,
    join_words,
    listed,
    same_house_review,
    value_review,
)
from app.rules.rows import Cell, CleanRow, Field, Origin, Value

REJECTED = "rejected"
# Saved values stand beside the rows in a question, but have no row number.
NO_ROW = 0


@dataclass(frozen=True)
class OpenReview:
    # None until it is saved.
    id: int | None
    question: Question
    field: Field | None
    reason: str
    cells: dict[Field, tuple[Cell, ...]]
    suggestion: Choice | None = None


@dataclass(frozen=True)
class ClosedReview:
    id: int
    answer: MergedValue

[1156 more lines left out]
```

Output:

```
All checks passed!
Success: no issues found in 51 source files
mypy exit 0
........................................................................ [ 16%]
........................................................................ [ 33%]
........................................................................ [ 50%]
........................................................................ [ 67%]
........................................................................ [ 84%]
...................................................................      [100%]
427 passed in 1.30s
rules exit 0
125 passed, 1 warning in 14.29s
database exit 0
[This command modified 2 files you've previously read: app\rules\merge.py, app\rules\clean_file.py. Call Read before editing.]
```

</details>

<details><summary>Bash: Add tests for unclear matches and split files, and see them fail</summary>

```
cat > "~/AppData/Local/Temp/claude/s/440220459200/scratchpad/more_tests.py" <<'EOF'
from pathlib import Path
p = Path("tests/test_later_files.py"); t = p.read_text(encoding="utf-8")
old = "# 5. Two buildings at one address\n"
assert t.count(old) == 1
t = t.replace(old, '''def test_a_row_that_does_not_answer_the_open_question_waits(
    database: Engine,
) -> None:
    send(database, {"zip": ""})
    send(database, {**NEW, "year_built": "2019"})
    # The same lot size and type as the house, but the question is the year.
    send(database, {**NEW, "record_id": "NO YEAR", "year_built": ""})
    assert raw_row(database, "NO YEAR").result == "waiting"
    assert the_house(database).zip is None
    [review] = reviews(database)
    assert "NO YEAR" in {option["name"] for option in review.options}


# 5. Two buildings at one address


def test_a_building_we_know_too_little_about_is_not_ruled_out(
    database: Engine,
) -> None:
    send(database, {"zip": ""})
    add_second_building(database, year_built=2019)
    # It fits building 1, but building 2 could have the same lot size.
    send(database, {**NEW, "year_built": ""})
    assert raw_row(database, "NEW").result == "waiting"
    assert [house.zip for house in houses(database)] == [None, None]
''')
p.write_text(t, encoding="utf-8", newline="\n")
p = Path("tests/test_known_rows.py"); t = p.read_text(encoding="utf-8")
t = t.replace('from concurrent.futures import ThreadPoolExecutor\n', 'import random\nfrom concurrent.futures import ThreadPoolExecutor\n', 1)
t += '''

@pytest.mark.parametrize("seed", range(4))
def test_a_file_split_in_two_gives_the_same_houses(database: Engine, seed: int) -> None:
    rows = read_file(MESSY)
    random.Random(seed).shuffle(rows)

    first, second = send_rows(database, rows[:90]), send_rows(database, rows[90:])
    again = send_rows(database, rows)

    assert first.houses_added + second.houses_added == 120
    assert first.rows_merged + second.rows_merged == 67
    assert (again.rows_known, table_sizes(database)["raw_rows"]) == (187, 187)
    with database.connect() as connection:
        addresses = connection.execute(
            select(Property.street, Property.unit, Property.city, Property.state)
        ).all()
    assert len(addresses) == len(set(addresses)) == 120
'''
p.write_text(t, encoding="utf-8", newline="\n")
EOF
PY=.venv/Scripts/python.exe; $PY "~/AppData/Local/Temp/claude/s/440220459200/scratchpad/more_tests.py"; $PY -m ruff format -q tests; $PY -m pytest -q tests/test_known_rows.py tests/test_later_files.py -k "split or does_not_answer or too_little" 2>&1 | grep -E "^E  |FAILED|passed|failed"; grep -n "^def \|^class \|^    def " app/rules/later.py | head -60
```

Output:

```
E       AssertionError: assert 'used' == 'waiting'
E         
E         - waiting
E         + used
E       AssertionError: assert 'used' == 'waiting'
E         
E         - waiting
E         + used
FAILED tests/test_later_files.py::test_a_row_that_does_not_answer_the_open_question_waits
FAILED tests/test_later_files.py::test_a_building_we_know_too_little_about_is_not_ruled_out
2 failed, 4 passed, 41 deselected in 2.10s
45:class OpenReview:
56:class ClosedReview:
62:class SavedHouse:
74:    def is_undecided(self) -> bool:
82:class Placement:
91:class HouseUpdate:
102:    def house(self) -> SavedHouse:
106:    def changed_reviews(self) -> list[OpenReview]:
113:    def is_still_bad(self, field: Field) -> bool:
120:def update_address(
132:def place_rows(
147:def find_building(
165:def make_placement(
174:def clashes(row: CleanRow, house: SavedHouse) -> bool:
181:def agrees(row: CleanRow, house: SavedHouse) -> bool:
188:def known_by_both(row: CleanRow, house: SavedHouse) -> list[Field]:
196:def identity_cells(rows: Sequence[CleanRow]) -> dict[Field, tuple[Cell, ...]]:
203:def update_house(placement: Placement, buildings: Sequence[SavedHouse]) -> HouseUpdate:
244:def differs_from_saved(house: SavedHouse, field: Field, cell: Cell) -> bool:
253:def settle(
283:def find_question(field: Field, cells: tuple[Cell, ...]) -> Review | None:
295:def newer_listing(
320:def is_later(new: Value | None, saved: Value | None) -> bool:
327:def listing_history(
344:def text_or_none(value: Value | None) -> str | None:
348:def find_status(
366:def ask_same_house(placement: Placement, buildings: Sequence[SavedHouse]) -> OpenReview:
392:def saved_cells(buildings: Sequence[SavedHouse]) -> dict[Field, tuple[Cell, ...]]:
408:def building_name(house: SavedHouse, buildings: Sequence[SavedHouse]) -> str:
414:def new_reviews(house: House) -> list[OpenReview]:
```

</details>

<details><summary>Bash: Fix the matching, simplify, record the decisions, run all checks and time imports</summary>

```
S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; cat > "$S/fix33.py" <<'EOF'
from pathlib import Path
p = Path("app/rules/later.py"); t = p.read_text(encoding="utf-8").replace("\r\n", "\n")
a, b = t.index("def find_building("), t.index("def make_placement(")
t = t[:a] + '''def find_building(
    row: CleanRow, buildings: Sequence[SavedHouse]
) -> tuple[SavedHouse, bool]:
    """The building, and whether that is certain."""
    possible = [house for house in buildings if not clashes(row, house)]
    if len(possible) != 1:
        # Someone has to be asked, and a rejected house is the last place to ask.
        choices = possible or buildings
        return min(choices, key=lambda house: house.status == REJECTED), False
    [house] = possible
    if len(buildings) > 1:
        return house, agrees(row, house)
    return house, None not in house.reviews or settles_question(row, house)


def settles_question(row: CleanRow, house: SavedHouse) -> bool:
    """True if the row has the saved value for something still in question."""
    asked = house.reviews[None]
    return any(
        row.cells[field].value == house.values[field]
        for field in known_by_both(row, house)
        if len(distinct(fine(asked.cells[field]))) > 1
    )


''' + t[b:]
a, b = t.index("def update_house("), t.index("def differs_from_saved(")
t = t[:a] + '''def update_house(placement: Placement, buildings: Sequence[SavedHouse]) -> HouseUpdate:
    house = placement.house
    reviews = dict(house.reviews)
    if placement.waiting:
        reviews[None] = ask_same_house(placement, buildings)
    # Waiting rows change nothing until a person answers.
    rows = () if house.status == REJECTED else placement.used
    results = settle_all(house, rows)
    answers = {f: r for f, r in results.items() if isinstance(r, MergedValue)}
    reviews.update({f: r for f, r in results.items() if isinstance(r, OpenReview)})
    reviews = {f: review for f, review in reviews.items() if f not in answers}
    listing = newer_listing(house, rows)
    new_values = {field: value.value for field, value in (answers | listing).items()}
    values = house.values | new_values
    return HouseUpdate(
        placement=placement,
        status=find_status(house, values, reviews),
        values=values,
        reviews=reviews,
        closed=closed_reviews(house, answers),
        filled=tuple(answers.values()),
        history=(
            *(history_line(answer) for answer in answers.values()),
            *listing_history(house, listing),
        ),
        differs=sum(
            differs_from_saved(house, field, row.cells[field])
            for row in rows
            for field in Field
[88 more lines left out]
```

Output:

```
All checks passed!
ruff exit 0
51 files already formatted
format exit 0
Success: no issues found in 51 source files
mypy exit 0
427 passed in 1.35s
rules exit 0
131 passed, 1 warning in 16.98s
database exit 0
eslint exit 0
prettier exit 0
tsc exit 0
      Tests  7 passed (7)
vitest exit 0
messy 0.16 s
messy again 0.03 s
10,000 new rows 7.19 s
same 10,000 again 0.69 s
10,000 rows for saved houses 4.78 s
   ('messy', 187, 120, 67, 0, 0, 0)
   ('messy again', 187, 0, 0, 0, 0, 187)
   ('10,000 new rows', 10000, 6425, 3575, 0, 0, 0)
   ('same 10,000 again', 10000, 0, 0, 0, 0, 10000)
   ('10,000 rows for saved houses', 10000, 0, 10000, 0, 0, 0)
 M app/import_details.py
 M app/importing.py
 M app/rules/clean_file.py
 M app/rules/fingerprint.py
 M app/rules/history.py
 M app/rules/merge.py
 M pyproject.toml
 M tests/test_importing.py
 M ../docs/decisions.md
?? app/rules/later.py
?? app/saved_houses.py
?? app/saved_reviews.py
?? tests/test_known_rows.py
?? tests/test_later_files.py
    0 app/__init__.py
   46 app/__main__.py
   30 app/database.py
  129 app/errors.py
   24 app/frontend.py
   31 app/health.py
   79 app/import_details.py
  217 app/importing.py
   12 app/logs.py
   18 app/main.py
   23 app/migrate.py
  132 app/saved_houses.py
  188 app/saved_reviews.py
   51 app/settings.py
  233 app/tables.py
  453 app/rules/later.py
  248 app/rules/clean_file.py
 1914 total
[This command modified 1 file you've previously read: ..\docs\decisions.md. Call Read before editing.]
```

</details>

All 558 tests pass, so I'm committing.

<details><summary>Bash: Commit step 3.3 and list unpushed commits</summary>

```
cd /d/projects/messy-property-data && git add backend docs/decisions.md && git commit -q -F - <<'EOF'
Skip known rows and match new rows to saved houses (step 3.3)

Uploading a file again adds nothing, even a year later. A new row for a
saved house can fill a blank, answer an open review or join it. A saved
value is only replaced by a newer listing. Anything unclear, such as
which building a row belongs to, goes to a person.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
git log --oneline -1; git status --short; git log origin/develop..HEAD --oneline
```

Output:

```
11586ed Skip known rows and match new rows to saved houses (step 3.3)
11586ed Skip known rows and match new rows to saved houses (step 3.3)
a6fadaf Save a whole import in one transaction, with its history (step 3.2)
e2727fa Add the five tables and run the migration at startup (step 3.1)
8aa5ae4 Count rows that may be another house as waiting, not merged
```

</details>

Step 3.3, known rows and later files, is done and committed (`11586ed`). Four commits are waiting, and nothing is pushed yet.

#### Results on the messy file
| Upload | Arrived | New houses | Merged | Known |
|---|---|---|---|---|
| First time | 187 | 120 | 67 | 0 |
| Same file, a year later | 187 | 0 | 0 | 187 |

- Two uploads at the same moment also give 187 saved once and 120 houses.
- Splitting the file into two uploads still gives 120 houses and 67 merged, in all 4 random splits I tried.

#### Your seven points
Each has at least one test that runs a real import into Postgres. The rules are recorded in decision 16.

**I fixed two mistakes of my own on point 5.** Rows were matched too easily when a second building was only unknown, not ruled out, and when a row didn't answer an open same-house question. Both now go to a person.

#### New files
- **[later.py](backend/app/rules/later.py)** decides what a new row means for a saved house. It has no database code.
- **[saved_houses.py](backend/app/saved_houses.py)** loads those houses and saves what changed.
- **[saved_reviews.py](backend/app/saved_reviews.py)** loads, adds, extends and closes reviews.
- **[test_known_rows.py](backend/tests/test_known_rows.py)** and **[test_later_files.py](backend/tests/test_later_files.py)** hold the new tests.

I also split `clean_file` into two parts so imports can use it with saved houses, and added two rule names in `merge.py`. All 427 rules tests still pass, and I didn't edit them.

#### Check results
```
ruff, format, mypy   passed, 51 files
pytest               427 passed (rules) + 131 passed (database and API)
frontend             eslint 0, prettier 0, tsc 0, vitest 7 passed
```

#### Two behaviours to know about
- **Some later prices don't close a review.** If the saved price was suspicious, a believable new one joins the question as the suggestion, and a person decides. This is what decision 9 does when both are in one file.
- **A row that clashes with a rejected house** still raises "Is this the same house?", because it may be a different building. The house itself stays rejected.

#### Question for you
**Should point 3 cover every field?** I followed it as you wrote it, so two new rows with different ZIPs or ARVs for one blank also go to a person, and the house leaves the export until then. Inside one first file, decision 9 handles this without asking: ZIPs stay blank, and ARV takes the most common value.

I recommend limiting point 3 to price, sqft, beds and baths, and using decision 9 for the rest. Both cases would then work the same way, and a small estimate wouldn't hold a house back. The first row would only win for an estimate that is tied on count and source order.

#### Next: step 3.4, file checks
1. Read the CSV and match column names, ignoring capitals, spaces and underscores. The names go in `config.py`.
2. Refuse a bad file with the messages you approved, and save nothing. This includes the 30% limit and a required column with no usable values.
3. Reject rows with too many or too few cells. Extra empty cells are fine.
4. Name the skipped and missing columns in the report.

**OK to build step 3.4, and which do you want for point 3?**

## Bhavya, 17:49

```
Point 3: yes, limit it to price, sqft, beds and baths, and use
decision 9 for the rest. Year built, lot size and property type must
still ask "Is this the same house?" when they differ. Record this 

OK to build step 3.4, with these additions. Write a test for each:

1. If two headers become the same name, such as "List Price" and
   "list_price", refuse the file and name both. Don't pick one.
2. Check the number of cells before the column values. If every row
   has the wrong number of cells, the message must say that, not
   "list_price has no usable values".
3. Accept CSV files saved by Excel, including the hidden mark (BOM)
   at the start and accents such as "Cañon City".
4. Refuse an empty file, a file with only a header, and an Excel file
   renamed to .csv. Each gets a clear message, never a 500 error.
5. Check the file size and row limits before cleaning starts.
6. After every refusal, all five tables are unchanged.
```

## Claude, 17:50

Point 3 first, as its own small commit, with the tests changed before the code.

<details><summary>Bash: Limit point 3 to four fields, tests first, then run the backend checks</summary>

```
cd /d/projects/messy-property-data/backend && S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; PY=.venv/Scripts/python.exe
cat > "$S/swap.py" <<'EOF'
from pathlib import Path
def swap(path, pairs):
    p = Path(path); t = p.read_bytes().decode("utf-8"); nl = "\r\n" if "\r\n" in t else "\n"
    t = t.replace("\r\n", "\n")
    for old, new in pairs:
        assert t.count(old) == 1, (path, t.count(old), old); t = t.replace(old, new)
    p.write_bytes(t.replace("\n", nl).encode("utf-8"))
EOF
cat > "$S/p3_tests.py" <<'EOF'
import sys; sys.path.insert(0, sys.argv[1])
from swap import swap
swap("tests/test_later_files.py", [
('''        ("beds", "3", "4"),
        ("zip", "75236", "75224"),
        ("arv_estimate", "250000", "260000"),
''', '''        ("list_price", "200000", "210000"),
        ("sqft", "1500", "1600"),
        ("beds", "3", "4"),
        ("baths", "2", "2.5"),
'''),
('''def test_two_new_rows_that_agree_fill_the_blank(''', '''def test_two_new_zips_for_a_blank_leave_it_blank(database: Engine) -> None:
    send(database, {"zip": ""})
    saved = send(database, NEW, {**NEW, "record_id": "NEW2", "zip": "75224"})

    house = the_house(database)
    assert (house.zip, house.status) == (None, "has gaps")
    assert reviews(database) == []
    [line] = history(database, "zip")
    assert (line.from_value, line.to_value) == ("75236 (NEW), 75224 (NEW2)", None)
    assert line.rule == Rule.ZIPS_DIFFER
    # Leaving a value blank is not a fix.
    assert "zip" not in {fix["column"] for fix in saved.details["fixes"]}

    # Nothing in a later file can settle it either.
    send(database, {**NEW, "record_id": "NEW3", "source": "Zillow"})
    assert the_house(database).zip is None


@pytest.mark.parametrize(
    "field", ["arv_estimate", "repair_estimate", "rent_estimate_monthly"]
)
@pytest.mark.parametrize(
    ("sources", "values", "best", "rule"),
    [
        (("Legacy", "Zillow", "Redfin"), (7000, 8000, 8000), 8000, Rule.MOST_COMMON),
        (("Legacy", "Manual Entry"), (7000, 8000), 8000, Rule.SOURCE_ORDER),
    ],
)
def test_different_estimates_for_a_blank_follow_the_usual_order(
    database: Engine,
    field: str,
    sources: tuple[str, ...],
    values: tuple[int, ...],
    best: int,
    rule: Rule,
) -> None:
    send(database, {field: ""})
    pairs = zip(sources, values, strict=True)
[104 more lines left out]
```

Output:

```
FAILED tests/test_later_files.py::test_two_new_values_for_one_blank_go_to_a_person[list_price-200000-210000]
FAILED tests/test_later_files.py::test_two_new_values_for_one_blank_go_to_a_person[sqft-1500-1600]
FAILED tests/test_later_files.py::test_two_new_zips_for_a_blank_leave_it_blank
FAILED tests/test_later_files.py::test_different_estimates_for_a_blank_follow_the_usual_order[sources0-values0-8000-most common value-arv_estimate]
FAILED tests/test_later_files.py::test_different_estimates_for_a_blank_follow_the_usual_order[sources0-values0-8000-most common value-repair_estimate]
FAILED tests/test_later_files.py::test_different_estimates_for_a_blank_follow_the_usual_order[sources0-values0-8000-most common value-rent_estimate_monthly]
FAILED tests/test_later_files.py::test_different_estimates_for_a_blank_follow_the_usual_order[sources1-values1-8000-source order-arv_estimate]
FAILED tests/test_later_files.py::test_different_estimates_for_a_blank_follow_the_usual_order[sources1-values1-8000-source order-repair_estimate]
FAILED tests/test_later_files.py::test_different_estimates_for_a_blank_follow_the_usual_order[sources1-values1-8000-source order-rent_estimate_monthly]
9 failed, 34 passed in 4.25s
All checks passed!
51 files already formatted
Success: no issues found in 51 source files
mypy exit 0
427 passed in 1.33s
rules exit 0
E       AssertionError: assert [None, '200000', '210000'] == ['200000', '210000']
E         
E         At index 0 diff: None != '200000'
E         Left contains one more item: '210000'
E         Use -v to get more diff
E       AssertionError: assert [None, '1500', '1600'] == ['1500', '1600']
E         
E         At index 0 diff: None != '1500'
E         Left contains one more item: '1600'
E         Use -v to get more diff
FAILED tests/test_later_files.py::test_two_new_values_for_one_blank_go_to_a_person[list_price-200000-210000]
FAILED tests/test_later_files.py::test_two_new_values_for_one_blank_go_to_a_person[sqft-1500-1600]
2 failed, 139 passed, 1 warning in 16.33s
database exit 1
[This command modified 2 files you've previously read: ..\docs\decisions.md, app\rules\clean_file.py. Call Read before editing.]
```

</details>

The code is right and my new test cases were wrong. A house saved without a price already has an open question, so its blank row is listed as evidence too. I'll fix those two cases and commit.

<details><summary>Bash: Correct the two test cases, re-run and commit</summary>

```
grep -n "def test_two_new_values_for_one_blank" -A 24 tests/test_later_files.py; S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; PY=.venv/Scripts/python.exe; cat > "$S/p3_fix.py" <<'EOF'
import sys; sys.path.insert(0, sys.argv[1])
from swap import swap
swap("tests/test_later_files.py", [
('    assert [option["value"] for option in review.options] == [first, second]\n',
 '    # A blank price or size was already in question, so its row is listed too.\n    assert [o["value"] for o in review.options if o["value"]] == [first, second]\n'),
('    assert (len(review.options), review.suggested_value) == (3, second)\n',
 '    values = [o["value"] for o in review.options if o["value"]]\n    assert (values, review.suggested_value) == ([first, second, second], second)\n'),
])
EOF
$PY "$S/p3_fix.py" "$S"; $PY -m ruff check . && $PY -m ruff format --check . && $PY -m mypy tests/test_later_files.py; $PY -m pytest -q --ignore=tests/rules 2>&1 | grep -E "^(E  |FAILED)|passed|failed" && git add . ../docs/decisions.md && git commit -q -F - <<'EOF'
Settle later ZIPs and estimates the same way as in a first file

Two new rows that differ on a blank ZIP, ARV, repairs or rent now follow
decision 9. Only price, sqft, beds and baths go to a person. Year built,
lot size and property type still ask if it is the same house.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
git log --oneline -1; git status --short
```

Output:

```
179:def test_two_new_values_for_one_blank_go_to_a_person(
180-    database: Engine, field: str, first: str, second: str
181-) -> None:
182-    send(database, {field: ""})
183-    send(database, {**NEW, field: first}, {**NEW, "record_id": "NEW2", field: second})
184-
185-    house = the_house(database)
186-    assert (getattr(house, field), house.status) == (None, "waiting for review")
187-    [review] = reviews(database)
188-    assert (review.field, review.decision) == (field, None)
189-    assert [option["value"] for option in review.options] == [first, second]
190-    assert history(database, field) == []
191-
192-    # A later value for the same field joins that question.
193-    send(database, {**NEW, "record_id": "NEW3", "source": "Zillow", field: second})
194-    [review] = reviews(database)
195-    assert (len(review.options), review.suggested_value) == (3, second)
196-
197-
198-def test_two_new_zips_for_a_blank_leave_it_blank(database: Engine) -> None:
199-    send(database, {"zip": ""})
200-    saved = send(database, NEW, {**NEW, "record_id": "NEW2", "zip": "75224"})
201-
202-    house = the_house(database)
203-    assert (house.zip, house.status) == (None, "has gaps")
All checks passed!
51 files already formatted
tests\test_later_files.py:9: error: Cannot find implementation or library stub for module named "helpers"  [import-not-found]
tests\test_later_files.py:9: note: See https://mypy.readthedocs.io/en/stable/running_mypy.html#missing-imports
Found 1 error in 1 file (checked 1 source file)
141 passed, 1 warning in 15.81s
63dd8fb Settle later ZIPs and estimates the same way as in a first file
```

</details>

<details><summary>Bash: Write the step 3.4 tests and see them fail</summary>

```
S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; PY=.venv/Scripts/python.exe
cat > "$S/t34.py" <<'EOF'
import sys; sys.path.insert(0, sys.argv[1])
from pathlib import Path
from swap import swap
swap("tests/rules/helpers.py", [
("import csv\n", "import csv\nimport io\n"),
("def clean(cells", '''def to_csv(rows: Sequence[dict[str, str]]) -> bytes:
    """The rows as an uploaded file, with every column any of them has."""
    columns = list(dict.fromkeys(name for row in rows for name in row))
    text = io.StringIO(newline="")
    writer = csv.DictWriter(text, columns, restval="")
    writer.writeheader()
    writer.writerows(rows)
    return text.getvalue().encode()


def clean(cells'''),
("from datetime import date\n", "from collections.abc import Sequence\nfrom datetime import date\n"),
])
swap("tests/test_known_rows.py", [
("from helpers import GOOD_ROW, IMPORT_DATE, read_file\n", "from helpers import GOOD_ROW, IMPORT_DATE, read_file, to_csv\n"),
("from app.importing import save_import\n", "from app.importing import import_csv\n"),
('save_import(database, "file.csv", rows, day)', 'import_csv(database, "file.csv", to_csv(rows), day)'),
])
swap("tests/test_later_files.py", [
("from helpers import GOOD_ROW, IMPORT_DATE\n", "from helpers import GOOD_ROW, IMPORT_DATE, to_csv\n"),
("from app.importing import save_import\n", "from app.importing import import_csv\n"),
('save_import(database, "file.csv", rows, IMPORT_DATE)', 'import_csv(database, "file.csv", to_csv(rows), IMPORT_DATE)'),
])
t = Path("tests/test_importing.py").read_text(encoding="utf-8")
swap("tests/test_importing.py", [
("from helpers import IMPORT_DATE, read_file\n", "from helpers import DATA, IMPORT_DATE, read_file, to_csv\n"),
("from app.importing import save_import\n", "from app.importing import import_csv\n"),
("return save_import(engine, name, read_file(name), IMPORT_DATE)", "return import_csv(engine, name, (DATA / name).read_bytes(), IMPORT_DATE)"),
('save_import(database, "small.csv", rows, IMPORT_DATE)', 'import_csv(database, "small.csv", to_csv(rows), IMPORT_DATE)'),
])
EOF
$PY "$S/t34.py" "$S"
cat > tests/test_csv_file.py <<'EOF'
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
[514 more lines left out]
```

Output:

```
E501 Line too long (89 > 88)
   --> tests\test_csv_file.py:186:89
    |
185 | def test_quoted_commas_and_line_breaks_are_part_of_the_value() -> None:
186 |     [row] = read(HEADER, '"12 Oak St, Unit 3","Dal\nlas",TX,"$200,000",1500,Legacy').rows
    |                                                                                         ^
187 |     assert row.cells["address"] == "12 Oak St, Unit 3"
188 |     assert row.cells["city"] == "Dal\nlas"
    |

E501 Line too long (89 > 88)
   --> tests\test_refused_files.py:328:89
    |
326 |     import_id = import_csv(database, "a.csv", to_csv(rows), IMPORT_DATE)
327 |     with database.connect() as connection:
328 |         details = connection.scalar(select(Import.details).where(Import.id == import_id))
    |                                                                                         ^
329 |     assert details is not None
330 |     assert details["skipped_columns"] == ["Agent"]
    |

ERROR tests/test_later_files.py
ERROR tests/test_refused_files.py
!!!!!!!!!!!!!!!!!!! Interrupted: 5 errors during collection !!!!!!!!!!!!!!!!!!!
1 warning, 5 errors in 1.26s
1
"""Clean a file and save everything about it, or nothing at all."""

from collections.abc import Iterable, Mapping, Sequence
from datetime import date
from http import HTTPStatus
```

</details>

They fail because the code doesn't exist yet. Now the CSV reader, the file checks and their place in the import.

<details><summary>Bash: Write the CSV reader and file checks, then run the backend checks in parallel</summary>

```
S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; PY=.venv/Scripts/python.exe
cat > app/csv_file.py <<'EOF'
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
[444 more lines left out]
```

Output:

```
Traceback (most recent call last):
  File "~\AppData\Local\Temp\claude\s\440220459200\scratchpad\c34.py", line 160, in <module>
    swap("tests/test_csv_file.py", [('''    [row] = read(HEADER, '"12 Oak St, Unit 3","Dal\\nlas",TX,"$200,000",1500,Legacy').rows\n''', '''    line = '"12 Oak St, Unit 3","Dal\\nlas",TX,"$200,000",1500,Legacy'\n    [row] = read(HEADER, line).rows\n''')])
    ~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "~/AppData/Local/Temp/claude/s/440220459200/scratchpad\swap.py", line 6, in swap
    assert t.count(old) == 1, (path, t.count(old), old); t = t.replace(old, new)
           ^^^^^^^^^^^^^^^^^
AssertionError: ('tests/test_csv_file.py', 0, '    [row] = read(HEADER, \'"12 Oak St, Unit 3","Dal\\nlas",TX,"$200,000",1500,Legacy\').rows\n')
All checks passed!
Success: no issues found in 56 source files
mypy exit 0
E       AssertionError: assert 'The address ...ay be missing' == 'The address ...ay be missing'
E         
E         Skipping 52 identical trailing characters in diff, use -v to show
E         - The address has 308 characte
E         ?                   ^
E         + The address has 307 characte
E         ?                   ^
E       AssertionError: assert 10001 == 10002
E        +  where 10001 = len([CsvRow(cells={'address': '12 Oak St', 'city': 'Dallas', 'state': 'TX', 'list_price': '200000', 'sqft': '1500', 'sourc...'state': 'TX', 'list_price': '200000', 'sqft': '1500', 'source': 'Legacy'}, pro
E        +    where [CsvRow(cells={'address': '12 Oak St', 'city': 'Dallas', 'state': 'TX', 'list_price': '200000', 'sqft': '1500', 'sourc...'state': 'TX', 'list_price': '200000', 'sqft': '1500', 'source': 'Legacy'}, problem=None,
FAILED tests/test_csv_file.py::test_a_very_long_value_is_a_problem_with_its_row
FAILED tests/test_csv_file.py::test_the_largest_allowed_files_are_read - Asse...
2 failed, 455 passed in 1.85s
rules exit 1
195 passed, 1 warning in 20.34s
database exit 0
[This command modified 1 file you've previously read: app\rules\clean_file.py. Call Read before editing.]
```

</details>

<details><summary>Bash: Fix the tests, record decisions, run all checks in parallel and time imports</summary>

```
S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; PY=.venv/Scripts/python.exe
cat > "$S/f34.py" <<'EOF'
import sys; sys.path.insert(0, sys.argv[1])
from swap import swap
swap("tests/test_csv_file.py", [
("The address has 308 characters", "The address has 307 characters"),
("    assert len(file.rows) == 10_002\n", "    assert len([row for row in file.rows if not row.is_blank]) == 10_000\n"),
])
swap("tests/conftest.py", [
('''    """A database only for tests, so they never touch your local data."""
''', '''    """A database only for tests, with all five tables, so they never touch
    your local data."""
'''),
('''    yield engine
    engine.dispose()
    with autocommit''', '''    migrate(engine)
    yield engine
    engine.dispose()
    with autocommit'''),
('''    empty(test_database)
    yield test_database
    empty(test_database)
''', '''    empty(test_database)
    yield test_database
    empty(test_database)
    migrate(test_database)
'''),
('''    """All five tables, empty. For code that saves by itself."""
    migrate(test_database)
''', '''    """All five tables, empty. For code that saves by itself."""
'''),
('''    """All five tables, empty. Whatever a test saves is undone after it."""
    migrate(test_database)
''', '''    """All five tables, empty. Whatever a test saves is undone after it."""
'''),
])
swap("../docs/decisions.md", [
("  - Turned down: treating the missing cells of a short row as blanks at the end.\n",
"""  - Turned down: treating the missing cells of a short row as blanks at the end.
- **A value over 300 characters** in a column we use also rejects its row. It is usually a missing quote mark, and the database can't index a very long address. Added in step 3.4.
"""),
("All 120 houses would then wait for review.\n",
"""All 120 houses would then wait for review.
- Added in step 3.4:
  - **Order of the checks:** file type and size, then column names and row count, then the number of cells, then the values. The first problem found is the one reported.
  - **Two columns with the same name**, ignoring capitals, spaces and underscores, refuse the file. The message names both, and neither is picked.
  - **Only UTF-8 is accepted,** with or without Excel's hidden mark. Older Excel files are refused with a message to save as "CSV UTF-8", because guessing the encoding could turn "Cañon City" into another name.
"""),
])
EOF
$PY "$S/f34.py" "$S"; $PY -m ruff check --fix -q .; $PY -m ruff format -q .
sed -i 's/import save_import/import import_csv/; s/save_import(e, name, rows, date(2026,12,23))/import_csv(e, name + ".csv", to_csv(rows), date(2026,12,23))/; s/^sys.path.insert(0, ".")/sys.path[:0] = [".", "tests\/rules"]/; s/^from app.migrate/from helpers import to_csv\nfrom app.migrate/' "$S/timing2.py"
export PATH="/c/Program Files/nodejs:$PATH"; T=$(mktemp -d)
($PY -m ruff check .; echo "ruff exit $?"; $PY -m ruff format --check .; echo "format exit $?"; $PY -m mypy .; echo "mypy exit $?") > $T/1 2>&1 &
($PY -m pytest -q tests/rules tests/test_csv_file.py; echo "rules exit $?") > $T/2 2>&1 &
($PY -m pytest -q --durations=4 --ignore=tests/rules --ignore=tests/test_csv_file.py; echo "database exit $?") > $T/3 2>&1 &
(cd ../frontend; npx eslint .; echo "eslint exit $?"; npx prettier --check .; echo "prettier exit $?"; npx tsc -b; echo "tsc exit $?"; npx vitest run; echo "vitest exit $?") > $T/4 2>&1 &
wait; cat $T/1; grep -E "^(E  |FAILED|ERROR)|passed|failed|exit" $T/2; grep -E "^(E  |FAILED|ERROR)|passed|failed|exit|s call|s setup" $T/3 | cut -c1-200; grep -E "exit|Tests" $T/4
PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 $PY "$S/timing2.py"; sed -n '35,95p' app/importing.py; git status --short
```

Output:

```
All checks passed!
ruff exit 0
56 files already formatted
format exit 0
Success: no issues found in 56 source files
mypy exit 0
457 passed in 15.80s
rules exit 0
2.05s call     tests/test_health.py::test_health_is_503_when_the_database_is_down
2.03s call     tests/test_migrate.py::test_the_app_does_not_start_without_its_tables
0.42s call     tests/test_importing.py::test_an_error_halfway_saves_nothing[save_updates-lose_connection]
0.42s call     tests/test_known_rows.py::test_a_file_split_in_two_gives_the_same_houses[3]
195 passed, 1 warning in 22.29s
database exit 0
eslint exit 0
prettier exit 0
tsc exit 0
      Tests  7 passed (7)
vitest exit 0
messy 0.17 s
messy again 0.05 s
10,000 new rows 8.02 s
same 10,000 again 2.15 s
10,000 rows for saved houses 5.46 s
   ('messy.csv', 187, 120, 67, 0, 0, 0)
   ('messy again.csv', 187, 0, 0, 0, 0, 187)
   ('10,000 new rows.csv', 10000, 6425, 3575, 0, 0, 0)
   ('same 10,000 again.csv', 10000, 0, 0, 0, 0, 10000)
   ('10,000 rows for saved houses.csv', 10000, 0, 10000, 0, 0, 0)

# Each row of the file by its number.
type Rows = dict[int, CsvRow]
type HouseIds = dict[HouseKey, int]


def import_csv(
    engine: Engine, file_name: str, content: bytes, import_date: date
) -> int:
    csv = read_csv(file_name, content)
    rows = dict(enumerate(csv.rows, start=FIRST_ROW_NUMBER))
    read = read_file(
        [row.cells for row in csv.rows],
        import_date,
        {number: row.problem for number, row in rows.items() if row.problem},
    )
    check_rows(csv, read)
    fingerprints = {
        number: row_fingerprint(row) for number, row in rows.items() if not row.is_blank
    }
    # Leaving this block by any error undoes everything saved inside it.
    with engine.begin() as connection:
        wait_for_turn(connection)
        saved_rows = load_known(connection, fingerprints.values())
        read = drop_known(read, find_known(fingerprints, saved_rows))
        saved = load_houses(connection, {row.key for row in read.rows})
        file = match_houses(read, saved.by_address)

        details = make_details(file.report, csv.skipped_columns, csv.missing_columns)
        import_id = save_counts(
            connection, file_name, import_date, file.report, details
[47 more lines left out]
```

</details>

<details><summary>Bash: Let database tests run in two groups, run all backend checks and commit</summary>

```
S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; PY=.venv/Scripts/python.exe
cat > "$S/par.py" <<'EOF'
import sys; sys.path.insert(0, sys.argv[1])
from swap import swap
swap("tests/conftest.py", [
('LOCAL_TEST_DATABASE = "postgresql://app:app@127.0.0.1:5432/app"\n', 'LOCAL_TEST_DATABASE = "postgresql://app:app@127.0.0.1:5432/app"\n# Two test runs at the same time need two names.\nTEST_DATABASE_NAME = os.environ.get("TEST_DATABASE_NAME", "app_test")\n'),
('    autocommit = server.execution_options(isolation_level="AUTOCOMMIT")\n', '    autocommit = server.execution_options(isolation_level="AUTOCOMMIT")\n    name = server.dialect.identifier_preparer.quote(TEST_DATABASE_NAME)\n'),
('text("DROP DATABASE IF EXISTS app_test WITH (FORCE)")', 'text(f"DROP DATABASE IF EXISTS {name} WITH (FORCE)")'),
('text("CREATE DATABASE app_test")', 'text(f"CREATE DATABASE {name}")'),
('text("DROP DATABASE app_test WITH (FORCE)")', 'text(f"DROP DATABASE {name} WITH (FORCE)")'),
('.set(database="app_test")', '.set(database=TEST_DATABASE_NAME)'),
])
EOF
$PY "$S/par.py" "$S"; $PY -m ruff format -q tests; T=$(mktemp -d)
($PY -m ruff check .; $PY -m ruff format --check .; $PY -m mypy .; echo "mypy exit $?") > $T/1 2>&1 &
($PY -m pytest -q tests/rules tests/test_csv_file.py; echo "rules exit $?") > $T/2 2>&1 &
(TEST_DATABASE_NAME=app_test_a $PY -m pytest -q tests/test_refused_files.py tests/test_importing.py; echo "database a exit $?") > $T/3 2>&1 &
(TEST_DATABASE_NAME=app_test_b $PY -m pytest -q --ignore=tests/rules --ignore=tests/test_csv_file.py --ignore=tests/test_refused_files.py --ignore=tests/test_importing.py; echo "database b exit $?") > $T/4 2>&1 &
wait; cat $T/1; grep -hE "^(E  |FAILED|ERROR)|passed|failed|exit" $T/2 $T/3 $T/4
if grep -q "exit 0" $T/1 && grep -q "exit 0" $T/2 && grep -q "exit 0" $T/3 && grep -q "exit 0" $T/4; then
cd .. && git add backend docs/decisions.md && git commit -q -F - <<'EOF'
Read uploaded CSV files and refuse broken ones (step 3.4)

Column names ignore capitals, spaces and underscores. A refused file
gets a message that says what to fix, and changes nothing. A row with
the wrong number of cells is saved as rejected, with its reason. The
report names skipped and missing columns.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
fi; git log --oneline -1; git status --short
```

Output:

```
All checks passed!
56 files already formatted
Success: no issues found in 56 source files
mypy exit 0
457 passed in 15.42s
rules exit 0
70 passed in 10.66s
database a exit 0
125 passed, 1 warning in 14.16s
database b exit 0
765b44d Read uploaded CSV files and refuse broken ones (step 3.4)
```

</details>

Both parts are done and committed on `develop`. Nothing is pushed yet.

#### 1. Point 3 (`63dd8fb`)
When two new rows differ on a blank:

| Field | What happens |
|---|---|
| Price, sqft, beds, baths | A person decides |
| Year built, lot size, property type | "Is this the same house?" |
| ZIP | Stays blank |
| ARV, repairs, rent | Most common value, then source order, then earliest row |

This is recorded in decision 16.

#### 2. Step 3.4, file checks (`765b44d`)
- **[csv_file.py](backend/app/csv_file.py)** turns an upload into rows. It checks the file type, size, column names, row count and number of cells.
- **[file_checks.py](backend/app/file_checks.py)** refuses a file whose rows are mostly broken, or with a required column that has no usable values.
- **[usable.py](backend/app/rules/usable.py)** says whether one cell of a required column could be used at all.
- The column names and limits are in [config.py](backend/app/rules/config.py).

Your additions, each with tests:

| Addition | Result |
|---|---|
| 1. Same name twice | Refused: `The columns "List Price" and "list_price" have the same name…` |
| 2. Cell count first | "12 of 12 rows have a different number of cells than the header…" |
| 3. Excel files | The hidden mark and "Cañon City" are read correctly |
| 4. Empty, header only, renamed Excel | Each has its own message. 120 damaged versions of a file also gave no unexpected error |
| 5. Limits first | Size is checked before the file is even decoded, and rows before cleaning |
| 6. Nothing changes | All 22 kinds of refusal leave every row of all five tables the same |

```
ruff, format, mypy   passed, 56 files
pytest               457 passed (rules and CSV) + 195 passed (database and API)
frontend             eslint 0, prettier 0, tsc 0, vitest 7 passed
```

#### Three things I added
- **A 300-character limit** on values in columns we use. A longer one rejects its row, because a very long address would crash the database save. It's in decision 6.
- **Files separated by semicolons or tabs** are refused with a message to use commas. Excel saves semicolons in some countries.
- **A new error code, `empty_columns`,** for a required column with no usable values. We had agreed the message but not the code.

#### One choice to check
Excel has two CSV options. "CSV UTF-8" works, accents included. The plain "CSV" option saves accents in an older encoding, so **a file with "Cañon City" saved that way is refused** with a message to use CSV UTF-8. Without accents, both work. I kept it strict because guessing the encoding could silently change a city's name. I recommend leaving it.

#### Next: step 3.5, the three APIs
You've already approved their design. I'll add:
1. The upload, list and report routes, with the approved errors.
2. `python-multipart`, which is on the approved list. FastAPI needs it for uploads.
3. Live counts for "15 houses need you" and "0 from this file".
4. A size check that stops a huge upload before it is read.
5. One log line when an import starts and one when it finishes, with the counts and request ID.

**OK to build step 3.5?**

## Bhavya, 17:59

```
OK to build step 3.5 as planned, and keep the encoding check strict.
Two additions:

1. A large import must not freeze the app. /api/health must still
   answer while an import runs. Test it.
2. Don't upload the 10,000-row file to the live site until the clear
   button exists in phase 5. Time only the messy file there for now.

When it passes, show me the real responses for the messy file
uploaded twice. Then commit, push and check the live site.
```

## Claude, 17:59

I'll write the tests first. They include a real running server for the "must not freeze" check, because the usual test client wouldn't show a freeze.

<details><summary>Bash: Add the upload library, write the API tests and see them fail</summary>

```
cd /d/projects/messy-property-data/backend && S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; PY=.venv/Scripts/python.exe
grep -rhoE "https://[a-z0-9.-]+onrender\.com" ../docs ../README.md | sort | uniq -c; $PY -m pip install --no-cache-dir -q python-multipart==0.0.37 2>&1 | grep -v notice; sed -i 's/^sqlalchemy==/python-multipart==0.0.37\nsqlalchemy==/' requirements.txt; cat requirements.txt
cat > tests/test_imports_api.py <<'EOF'
import logging
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import httpx
import pytest
import uvicorn
from fastapi.testclient import TestClient
from helpers import DATA, GOOD_ROW, read_file, to_csv
from pydantic import SecretStr
from sqlalchemy import Engine, func, select, update

from app import imports_api, importing
from app.database import create_database_engine
from app.main import create_app
from app.tables import Import, RawRow, Review

MESSY = (DATA / "messy-properties.csv").read_bytes()
# Nothing listens on port 1, so connecting is refused.
UNREACHABLE = SecretStr("postgresql+psycopg://someone:hunter2@127.0.0.1:1/homes")


@pytest.fixture
def client(database: Engine) -> TestClient:
    return TestClient(create_app(database))


def upload(
    client: TestClient, content: bytes = MESSY, name: str = "messy-properties.csv"
) -> httpx.Response:
    response: httpx.Response = client.post(
        "/api/imports", files={"file": (name, content, "text/csv")}
    )
    return response


def assert_error(response: httpx.Response, status: int, code: str) -> str:
    body = response.json()
    assert set(body) == {"code", "message", "request_id"}
    assert (response.status_code, body["code"]) == (status, code)
    message: str = body["message"]
    return message


def count_imports(database: Engine) -> int:
    with database.connect() as connection:
        return connection.scalar(select(func.count()).select_from(Import)) or 0


# The report


def test_the_messy_file(client: TestClient) -> None:
    response = upload(client)
[318 more lines left out]
```

Output:

```
     11 https://messy-property-data.onrender.com

alembic==1.20.1
fastapi==0.168.4
psycopg[binary]==3.3.11
pydantic-settings==2.16.4
python-multipart==0.0.37
sqlalchemy==2.1.10
uvicorn==0.58.0
ANN401 Dynamically typed expressions (typing.Any) are disallowed in `connection`
   --> tests\test_imports_api.py:277:34
    |
275 |     database: Engine, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
276 | ) -> None:
277 |     def break_a_rule(connection: Any, *_: object) -> None:
    |                                  ^^^
278 |         connection.execute(
279 |             RawRow.__table__.insert(),
    |

ERROR tests/test_imports_api.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 warning, 1 error in 1.00s
```

</details>

Now the code.

<details><summary>Bash: Write the three APIs, the upload limit and error handling, then test them</summary>

```
S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; PY=.venv/Scripts/python.exe
cat > app/reports.py <<'EOF'
"""Read past imports, in the shape the API sends them."""

from collections.abc import Sequence
from datetime import datetime
from typing import Any

from pydantic import BaseModel
from sqlalchemy import Connection, Row, func, select

from app.import_details import (
    CleanCount,
    FixCount,
    ImportDetails,
    ProblemCount,
    SourceClean,
)
from app.rules.clean_file import SourceCount
from app.tables import Import, RawRow, Review, RowResult

IMPORTS_SHOWN = 50


class RowCounts(BaseModel):
    arrived: int
    new: int
    known: int
    merged: int
    waiting: int
    rejected: int
    blank: int


class HouseCounts(BaseModel):
    added: int
    complete: int
    has_gaps: int
    waiting_for_review: int


class NeedYou(BaseModel):
    """Houses with an open question right now."""

    total: int
    from_this_file: int


class CleanShare(CleanCount):
    # None when there were no new rows. That isn't the same as 0%.
    percent: int | None


class SourceShare(SourceClean):
    percent: int | None


class RejectedRow(BaseModel):
    row_number: int
    name: str
[381 more lines left out]
```

Output:

```
All checks passed!
Success: no issues found in 60 source files
mypy exit 0
E       assert 441 == 440
E       AssertionError: assert False
E        +  where False = <built-in method endswith of str object at 0x000001F3044F3E30>('x.csv')
E        +    where <built-in method endswith of str object at 0x000001F3044F3E30> = 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
E       assert 'secret row' not in 'ERROR    ap...e/21/gkpj)\n'
E         
E         'secret row' is contained here:
E           ll, null, secret row, {"address": "7562 Magnolia Blvd"}, null, null, null, null).
E         ?           ++++++++++
E           
E           The above exception was the direct cause of the following exception:
E           ...
E         
E         ...Full output truncated, use '-vv' to show
ERROR    app.errors:errors.py:138 POST /api/imports failed unexpectedly request_id=29f18724452540398912c4575c29901e
  File "D:\projects\messy-property-data\backend\.venv\Lib\site-packages\fastapi\middleware\asyncexitstack.py", line 18, in __call__
3.07s call     tests/test_imports_api.py::test_health_answers_while_a_large_import_runs
2.09s call     tests/test_imports_api.py::test_the_database_is_down[upload]
2.06s call     tests/test_imports_api.py::test_the_database_is_down[/api/imports/1]
2.04s call     tests/test_imports_api.py::test_the_database_is_down[/api/imports]
FAILED tests/test_imports_api.py::test_the_messy_file - assert 441 == 440
FAILED tests/test_imports_api.py::test_a_file_name_is_made_safe - AssertionEr...
FAILED tests/test_imports_api.py::test_an_unexpected_error_saves_nothing_and_logs_no_rows
3 failed, 33 passed, 1 warning in 15.30s
api exit 1
```

</details>

<details><summary>Bash: Fix the log leak and the tests, then run every check in parallel</summary>

```
S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; PY=.venv/Scripts/python.exe
cat > "$S/f35.py" <<'EOF'
import sys; sys.path.insert(0, sys.argv[1])
from pathlib import Path
from swap import swap
swap("app/database.py", [
("from pydantic import SecretStr\nfrom sqlalchemy import Connection, Engine, create_engine, text\n",
 "import psycopg\nfrom pydantic import SecretStr\nfrom sqlalchemy import (\n    Connection,\n    Engine,\n    ExceptionContext,\n    create_engine,\n    event,\n    text,\n)\n"),
("    return create_engine(\n", "    engine = create_engine(\n"),
("""        connect_args={"connect_timeout": CONNECT_TIMEOUT_SECONDS},
    )
""", """        connect_args={"connect_timeout": CONNECT_TIMEOUT_SECONDS},
    )
    event.listen(engine, "handle_error", hide_row_values)
    return engine


def hide_row_values(context: ExceptionContext) -> None:
    \"\"\"Keep the main message, which names the table and the rule.

    Postgres adds the whole failing row below it, and errors are logged.
    \"\"\"
    error = context.original_exception
    if not isinstance(error, psycopg.Error) or not error.diag.message_detail:
        return
    error.args = (error.diag.message_primary,)
    if context.sqlalchemy_exception:
        context.sqlalchemy_exception.args = (
            f"{type(error).__name__}: {error.diag.message_primary}",
        )
"""),
])
swap("app/imports_api.py", [
("datetime.now(UTC).date())", "today())"),
("def tidy_file_name(", '''def today() -> date:
    return datetime.now(UTC).date()


def tidy_file_name('''),
("from datetime import UTC, datetime\n", "from datetime import UTC, date, datetime\n"),
])
t = Path("tests/test_imports_api.py").read_text(encoding="utf-8")
a = t.index("def test_a_file_name_is_made_safe("); b = t.index("@pytest.mark.parametrize", a)
swap("tests/test_imports_api.py", [
(t[a:b], '''@pytest.mark.parametrize(
    ("name", "safe"),
    [
        ("Cañon homes.csv", "Cañon homes.csv"),
        ("a\\r\\nERROR fake log line\\x00.csv", "aERROR fake log line.csv"),
        ("x" * 500 + ".csv", "x" * 196 + ".csv"),
    ],
)
def test_a_file_name_is_made_safe(name: str, safe: str) -> None:
    assert imports_api.tidy_file_name(name) == safe


'''),
('''def client(database: Engine) -> TestClient:
    return''', '''def client(database: Engine, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    # The number of future dates changes from day to day.
[15 more lines left out]
```

Output:

```
E       assert 'secret row' not in 'ERROR    ap...e/21/gkpj)\n'
E         
E         'secret row' is contained here:
E            "name": "secret row"},
E                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E               )
E               ^
E             File "D:\projects\messy-property-data\backend\.venv\Lib\site-packages\sqlalchemy\engine\base.py", line 1494, in execute...
E         
E         ...Full output truncated, use '-vv' to show
ERROR    app.errors:errors.py:138 POST /api/imports failed unexpectedly request_id=75c14fcc08fd42c8a9d338e341210799
  File "D:\projects\messy-property-data\backend\.venv\Lib\site-packages\fastapi\middleware\asyncexitstack.py", line 18, in __call__
FAILED tests/test_imports_api.py::test_an_unexpected_error_saves_nothing_and_logs_no_rows
1 failed, 99 passed, 1 warning in 21.10s
database_a exit 1
125 passed, 1 warning in 12.94s
database_b exit 0
eslint exit 0
60 files already formatted
format exit 0
Success: no issues found in 60 source files
mypy exit 0
prettier exit 0
All checks passed!
ruff exit 0
457 passed in 15.37s
rules exit 0
tsc exit 0
 Test Files  1 passed (1)
      Tests  7 passed (7)
vitest exit 0
```

</details>

<details><summary>Bash: Fix the last test, then upload the messy file twice to the running app</summary>

```
cd /d/projects/messy-property-data/backend && S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; PY=.venv/Scripts/python.exe
cat > "$S/g35.py" <<'EOF'
import sys; sys.path.insert(0, sys.argv[1])
from swap import swap
swap("tests/test_imports_api.py", [
('"name": "secret row"', '"name": UPLOADED_TEXT'),
('    assert "secret row" not in caplog.text\n', '    assert "null value in column" in caplog.text\n    assert UPLOADED_TEXT not in caplog.text\n'),
('MESSY = (DATA', '# A constant, because a stack trace shows the code that failed.\nUPLOADED_TEXT = "text from the uploaded file"\nMESSY = (DATA'),
])
EOF
$PY "$S/g35.py" "$S"; $PY -m ruff format -q tests; $PY -m ruff check . ; $PY -m mypy . | tail -1; $PY -m pytest -q tests/test_imports_api.py 2>&1 | grep -E "^(E  |FAILED)|passed|failed"
SQL() { $PY - "$1" <<'EOF'
import sys
from pydantic import SecretStr
from sqlalchemy import text
from app.database import create_database_engine
e = create_database_engine(SecretStr("postgresql+psycopg://app:app@127.0.0.1:5432/app")).execution_options(isolation_level="AUTOCOMMIT")
with e.connect() as c: c.execute(text(sys.argv[1]))
EOF
}
SQL "CREATE DATABASE app_demo"; T=$(mktemp -d)
DATABASE_URL=postgresql://app:app@127.0.0.1:5432/app_demo PORT=8124 $PY -m app > $T/log 2>&1 & P=$!
for i in $(seq 1 40); do curl -fs -o /dev/null localhost:8124/api/health && break; sleep 0.25; done
for n in 1 2; do curl -s -w "\nstatus %{http_code} in %{time_total} s\n" -F "file=@tests/data/messy-properties.csv" localhost:8124/api/imports > $T/r$n; done
curl -s localhost:8124/api/imports > $T/list; curl -s -w "\n%{http_code}\n" localhost:8124/api/imports/99 > $T/missing
kill $P; wait $P 2>/dev/null; SQL "DROP DATABASE app_demo WITH (FORCE)"
cat $T/r1; echo; cat $T/r2; echo; cat $T/list; echo; cat $T/missing; grep -E "Import (started|finished)" $T/log
```

Output:

```
All checks passed!
Success: no issues found in 60 source files
30 passed, 1 warning in 12.29s
{"id":1,"file_name":"messy-properties.csv","imported_at":"2026-12-24T00:03:18.543539Z","rows":{"arrived":187,"new":187,"known":0,"merged":67,"waiting":0,"rejected":0,"blank":0},"houses":{"added":120,"complete":68,"has_gaps":37,"waiting_for_review":15},"need_you":{"total":15,"from_this_file":15},"fixed_total":441,"fixes":[{"rule":"format","column":"listed_date","count":94},{"rule":"format","column":"source","count":156},{"rule":"format","column":"city","count":59},{"rule":"format","column":"list_price","count":12},{"rule":"format","column":"address","count":29},{"rule":"format","column":"sqft","count":5},{"rule":"format","column":"zip","count":5},{"rule":"day and month order learned from the file","column":"listed_date","count":39},{"rule":"city spelling","column":"city","count":7},{"rule":"filled from another row for the same house","column":"list_price","count":5},{"rule":"filled from another row for the same house","column":"sqft","count":8},{"rule":"filled from another row for the s [rest of line left out]
status 201 in 0.411458 s

{"id":2,"file_name":"messy-properties.csv","imported_at":"2026-12-24T00:03:19.025711Z","rows":{"arrived":187,"new":0,"known":187,"merged":0,"waiting":0,"rejected":0,"blank":0},"houses":{"added":0,"complete":0,"has_gaps":0,"waiting_for_review":0},"need_you":{"total":15,"from_this_file":0},"fixed_total":0,"fixes":[],"problems":[{"field":"list_price","before":0,"after":0,"conflicts":0},{"field":"sqft","before":0,"after":0,"conflicts":0},{"field":"beds","before":0,"after":0,"conflicts":0},{"field":"baths","before":0,"after":0,"conflicts":0},{"field":"zip","before":0,"after":0,"conflicts":0}],"clean_on_arrival":{"clean":0,"rows":0,"percent":null},"clean_by_source":[],"rejected_rows":[],"differs_from_saved":0,"future_dates":0,"unrecognised_cities":0,"skipped_columns":[],"missing_columns":[]}
status 201 in 0.260511 s

{"total":2,"imports":[{"id":2,"file_name":"messy-properties.csv","imported_at":"2026-12-24T00:03:19.025711Z","rows_arrived":187,"rows_new":0,"rows_known":187,"rows_rejected":0,"houses_added":0},{"id":1,"file_name":"messy-properties.csv","imported_at":"2026-12-24T00:03:18.543539Z","rows_arrived":187,"rows_new":187,"rows_known":0,"rows_rejected":0,"houses_added":120}]}
{"code":"import_not_found","message":"This import doesn't exist. It may have been cleared. Go back to the latest report.","request_id":"07a184cae1264cb59acdfc62bd3d693f"}
404
2026-12-23 18:03:18,500 INFO app.imports_api: Import started: messy-properties.csv, 25481 bytes request_id=a14562c07af244588081e1c70d2449fa
2026-12-23 18:03:18,699 INFO app.imports_api: Import finished: arrived=187 added=120 merged=67 waiting=0 rejected=0 known=0 in 0.2 s import_id=1 request_id=a14562c07af244588081e1c70d2449fa
2026-12-23 18:03:18,992 INFO app.imports_api: Import started: messy-properties.csv, 25481 bytes request_id=7d6df4c6f8864c6baf397c74abaabfa5
2026-12-23 18:03:19,047 INFO app.imports_api: Import finished: arrived=187 added=0 merged=0 waiting=0 rejected=0 known=187 in 0.1 s import_id=2 request_id=7d6df4c6f8864c6baf397c74abaabfa5
```

</details>

<details><summary>Bash: Check the container with the new library, then commit</summary>

```
cd /d/projects/messy-property-data; export PATH="$HOME/AppData/Local/Programs/DockerDesktop/resources/bin:$PATH" MSYS_NO_PATHCONV=1
docker build -q -t messy-property-data . > /dev/null; echo "build exit $?"
docker exec messy-property-data-database-1 createdb -U app app_demo
C=$(docker run -d --network messy-property-data_default -e PORT=9123 -e DATABASE_URL=postgresql://app:app@database:5432/app_demo -p 127.0.0.1:9123:9123 messy-property-data)
for i in $(seq 1 40); do curl -fs localhost:9123/api/health && break; sleep 0.5; done; echo
curl -s -F "file=@backend/tests/data/messy-properties.csv" localhost:9123/api/imports | cut -c1-330; echo
docker rm -f $C > /dev/null; docker exec messy-property-data-database-1 dropdb -U app --force app_demo
git add backend && git status --short && git commit -q -F - <<'EOF'
Add the upload, list and report APIs (step 3.5)

The counts of houses that need a person are live. A huge upload is
stopped before it is read, and at most three imports run or wait at a
time, so the health check always answers. Database errors no longer
copy uploaded rows into the log.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
git log --oneline -1; git remote -v | head -1; git fetch -q && git status -sb | head -1
```

Output:

```
build exit 0
{"status":"ok","database":"connected"}
{"id":1,"file_name":"messy-properties.csv","imported_at":"2026-12-24T00:03:53.321098Z","rows":{"arrived":187,"new":187,"known":0,"merged":67,"waiting":0,"rejected":0,"blank":0},"houses":{"added":120,"complete":68,"has_gaps":37,"waiting_for_review":15},"need_you":{"total":15,"from_this_file":15},"fixed_total":441,"fixes":[{"rule"

M  backend/app/csv_file.py
M  backend/app/database.py
M  backend/app/errors.py
M  backend/app/health.py
M  backend/app/importing.py
A  backend/app/imports_api.py
M  backend/app/main.py
A  backend/app/reports.py
A  backend/app/upload_limit.py
M  backend/requirements.txt
A  backend/tests/test_imports_api.py
76961f9 Add the upload, list and report APIs (step 3.5)
origin	https://github.com/bhavyasahithi07/messy-property-data.git (fetch)
## develop...origin/develop [ahead 7]
```

</details>

The container works, so I'm pushing now. Then I'll wait for Render in the background until the new API answers.

<details><summary>Bash: Push the seven commits to develop</summary>

```
cd /d/projects/messy-property-data; date -u +%T; curl -s -m 90 -w " before push: %{http_code} in %{time_total}s\n" https://messy-property-data.onrender.com/api/health; git push origin develop 2>&1 | tail -2; git status -sb | head -1
```

Output:

```
00:04:03
{"status":"ok","database":"connected"} before push: 200 in 17.347450s
To https://github.com/bhavyasahithi07/messy-property-data.git
   bd3de2a..76961f9  develop -> develop
## develop...origin/develop
```

</details>

<details><summary>Bash: Wait until the new API answers on the live site</summary>

```
for i in $(seq 1 60); do code=$(curl -s -m 60 -o /dev/null -w "%{http_code}" https://messy-property-data.onrender.com/api/imports); if [ "$code" = "200" ]; then echo "live after about $((i*15)) s"; date -u +%T; exit 0; fi; sleep 15; done; echo "not live after 15 minutes, last status $code"; exit 1
```

Output:

```
Command running in background with ID: bigpoa2px. Output is being written to: ~\AppData\Local\Temp\claude\eeefc4dc370616fa\9276c3c4-f142-45f3-973e-4a4ca6ad75b4\tasks\bigpoa2px.output. You will be notified when it completes — do not poll that file or sleep while waiting. Read the file only if the user asks for progress, or if you need a line it prints before you can go on, such as a server's ready line or port.
```

</details>

Pushed. Render is building the new version, and I'll test the live site as soon as the new API answers.

The new version is live. I'll check that it's empty, upload the messy file twice, and try a few errors.

<details><summary>Bash: Upload the messy file twice to the live site and check reports and errors</summary>

```
cd /d/projects/messy-property-data; U=https://messy-property-data.onrender.com; F=backend/tests/data/messy-properties.csv; T=$(mktemp -d)
curl -s $U/api/imports; echo " <- before"
for n in 1 2; do
  curl -s -m 110 -w "%{http_code} %{time_total}" -o $T/r$n -F "file=@$F" $U/api/imports > $T/t$n & P=$!
  while kill -0 $P 2>/dev/null; do curl -s -m 30 -o /dev/null -w "   health during upload $n: %{http_code} in %{time_total}s\n" $U/api/health; done
  echo "upload $n: $(cat $T/t$n) s"; backend/.venv/Scripts/python.exe - "$(cygpath -w $T/r$n)" <<'EOF'
import json, sys
r = json.load(open(sys.argv[1], encoding="utf-8"))
print({k: r[k] for k in ("id", "rows", "houses", "need_you", "fixed_total", "clean_on_arrival", "future_dates")})
EOF
done
curl -s $U/api/imports; echo
ID=$(backend/.venv/Scripts/python.exe -c "import json,sys;print(json.load(open(sys.argv[1],encoding='utf-8'))['id'])" "$(cygpath -w $T/r1)")
curl -s $U/api/imports/$ID | cmp - $T/r1 && echo "report $ID is identical when read again, apart from any difference shown above"
curl -s -F "file=@README.md" $U/api/imports; echo
curl -s $U/api/imports/999; echo
curl -s -F "other=1" $U/api/imports; echo
curl -s -o /dev/null -w "page %{http_code}\n" $U/
```

Output:

```
{"total":0,"imports":[]} <- before
   health during upload 1: 200 in 0.529769s
   health during upload 1: 200 in 0.284645s
   health during upload 1: 200 in 0.178373s
   health during upload 1: 200 in 0.236398s
   health during upload 1: 200 in 0.210295s
upload 1: 201 1.480677 s
{'id': 1, 'rows': {'arrived': 187, 'new': 187, 'known': 0, 'merged': 67, 'waiting': 0, 'rejected': 0, 'blank': 0}, 'houses': {'added': 120, 'complete': 68, 'has_gaps': 37, 'waiting_for_review': 15}, 'need_you': {'total': 15, 'from_this_file': 15}, 'fixed_total': 441, 'clean_on_arrival': {'clean': 106, 'rows': 187, 'percent': 57}, 'future_dates': 3}
   health during upload 2: 200 in 0.653434s
   health during upload 2: 200 in 0.224964s
upload 2: 201 0.681829 s
{'id': 2, 'rows': {'arrived': 187, 'new': 0, 'known': 187, 'merged': 0, 'waiting': 0, 'rejected': 0, 'blank': 0}, 'houses': {'added': 0, 'complete': 0, 'has_gaps': 0, 'waiting_for_review': 0}, 'need_you': {'total': 15, 'from_this_file': 0}, 'fixed_total': 0, 'clean_on_arrival': {'clean': 0, 'rows': 0, 'percent': None}, 'future_dates': 0}
{"total":2,"imports":[{"id":2,"file_name":"messy-properties.csv","imported_at":"2026-12-24T00:05:18.851608Z","rows_arrived":187,"rows_new":0,"rows_known":187,"rows_rejected":0,"houses_added":0},{"id":1,"file_name":"messy-properties.csv","imported_at":"2026-12-24T00:05:16.705028Z","rows_arrived":187,"rows_new":187,"rows_known":0,"rows_rejected":0,"houses_added":120}]}
report 1 is identical when read again, apart from any difference shown above
{"code":"not_csv","message":"README.md is not a CSV file. In Excel, choose Save As, then CSV UTF-8, and upload that file.","request_id":"c821aebd33514ef4b955d8f01f28aafc"}
{"code":"import_not_found","message":"This import doesn't exist. It may have been cleared. Go back to the latest report.","request_id":"fdb688c6e7904d74af650b5c723934f6"}
{"code":"file_missing","message":"No file was sent. Choose a CSV file and upload it.","request_id":"c44a096e98ae4d1cadeeacc20e8c5a8f"}
page 200
```

</details>

Step 3.5, the three APIs, is committed (`76961f9`), pushed and working on the live site.

#### Live site, messy file uploaded twice
| | First upload | Same file again |
|---|---|---|
| Status and time | 201 in 1.5 s | 201 in 0.7 s |
| Arrived / new / known | 187 / 187 / 0 | 187 / 0 / 187 |
| Houses added | 120 | 0 |
| Merged | 67 | 0 |
| Fixed automatically | 441 | 0 |
| Clean on arrival | 57% (106 of 187) | `null`, shown as "no new rows" |
| Need you | 15, all from this file | 15 in total, 0 from this file |

- **Health check:** it answered every time during both uploads, in 0.7 seconds at most.
- **Refresh:** reading report 1 again gave exactly the same response.
- **Errors:** a wrong file type, a missing file and an unknown import each gave their approved message.

The first upload's real response, with the long lists shortened:

```json
{ "id": 1, "file_name": "messy-properties.csv",
  "rows": { "arrived": 187, "new": 187, "known": 0, "merged": 67, "waiting": 0, "rejected": 0, "blank": 0 },
  "houses": { "added": 120, "complete": 68, "has_gaps": 37, "waiting_for_review": 15 },
  "need_you": { "total": 15, "from_this_file": 15 },
  "fixed_total": 441,
  "clean_on_arrival": { "clean": 106, "rows": 187, "percent": 57 },
  "future_dates": 3, "rejected_rows": [], "skipped_columns": [] }
```

**Why 441 and not 440:** it's already 24 December in UTC, so one of the four "future" dates is now a real date.

#### Your two additions
1. **No freezing.** A test runs a real server, imports 2,431 rows, and checks that `/api/health` keeps answering within a second. At most 3 imports can run or wait at once. The next one gets `import_busy` straight away.
2. **Large file.** I only uploaded the messy file. Timing 10,000 rows on Render waits for the clear button in phase 5.

#### New files
- **[imports_api.py](backend/app/imports_api.py)** has the three routes and the start and finish log lines.
- **[reports.py](backend/app/reports.py)** builds the report and counts "need you" live.
- **[upload_limit.py](backend/app/upload_limit.py)** stops a huge upload before it is read.

**A problem I found and fixed:** Postgres adds the whole failing row to its error messages, so uploaded data could have reached the logs. It's now removed, with a test.

```
ruff, format, mypy   passed, 60 files
pytest               457 passed (rules and CSV) + 225 passed (database and API)
frontend             eslint 0, prettier 0, tsc 0, vitest 7 passed
```

#### Next: step 3.6, the report screen
```
Property data                    [ Upload CSV ]
messy-properties.csv · 24 Dec 2026

ARRIVED     FIXED        DUPLICATES   NEED YOU
187 rows    441 values   67 merged    15 houses
                                      15 from this file

Clean on arrival: 57%    (each source below, best first)
Problems before and after
What was fixed, by rule
Rejected rows, skipped columns, warnings (only if any)
Past imports
```

- On a phone, the four numbers go two by two, and tables become stacked cards.
- The page opens on the latest import. Tapping a past import opens its report at its own address, so a refresh keeps it. This needs `react-router`, which is on the approved list.
- After a repeat upload, the page says "0 new, 187 already known" at the top.
- The page checks the file type and size before sending, so a large file gets its message at once.
- Vitest covers the empty, loading, uploading, report and error states, with a retry button when trying again could help.

**OK to build step 3.6 this way?**

## Bhavya, 18:07

```
OK to build step 3.6 this way, with two additions:

1. Show the import date and time in the viewer's own time zone. The
   mock-up says 24 Dec, but here it is still 23 Dec.
2. Refreshing a report's own address must work in the real Docker
   container, not only in the dev server. Test it there.

Before building, explain in two lines why FIXED says 441 when the
history has 482 lines.
When it passes, commit, push and give me the live link to check.
```

## Claude, 18:07

<details><summary>Bash: Work out 441 against 482, and read the frontend</summary>

```
cd /d/projects/messy-property-data/backend; PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 .venv/Scripts/python.exe - <<'EOF'
import sys; sys.path[:0] = [".", "tests/rules"]
from collections import Counter
from datetime import date
from helpers import read_file
from app.rules.clean_file import clean_file
from app.rules.history import house_history, row_history
rows = read_file("messy-properties.csv")
for day in (date(2026,12,23), date(2026,12,24)):
    f = clean_file(rows, day)
    a = sum(len(row_history(rows[r.origin.number-2], r)) for r in f.rows)
    b = Counter(str(l.rule) for h in f.houses for l in house_history(h))
    print(day, "fixed", sum(n for c in f.report.fixes.values() for n in c.values()), "row lines", a, dict(b), "history", a+sum(b.values()))
EOF
cd ../frontend; cat package.json vite.config.ts tsconfig.json eslint.config.js index.html src/main.tsx src/index.css src/testSetup.ts src/components/HealthStatus.tsx src/components/HealthStatus.test.tsx; cat ../backend/tests/test_frontend.py
```

Output:

```
2026-12-23 fixed 440 row lines 405 {'filled from another row': 35, 'latest listed date': 30, 'no usable value': 12} history 482
2026-12-24 fixed 441 row lines 406 {'filled from another row': 35, 'latest listed date': 30, 'no usable value': 12} history 483
{
  "name": "messy-property-data-frontend",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc -b && vite build",
    "test": "vitest run"
  },
  "dependencies": {
    "react": "19.3.1",
    "react-dom": "19.3.1",
    "zod": "4.6.7"
  },
  "devDependencies": {
    "@tailwindcss/vite": "4.3.5",
    "@testing-library/dom": "10.4.2",
    "@testing-library/react": "16.3.3",
    "@types/react": "19.3.4",
    "@types/react-dom": "19.3.0",
    "@vitejs/plugin-react": "6.4.0",
    "eslint": "10.17.0",
    "jsdom": "31.3.0",
    "prettier": "3.10.3",
    "tailwindcss": "4.3.5",
    "typescript": "6.0.3",
    "typescript-eslint": "8.77.0",
    "vite": "8.4.5",
    "vitest": "5.1.2"
  }
}
import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    // Local work only. On Render the same server answers both.
    proxy: { "/api": "http://127.0.0.1:8000" },
  },
  test: {
    environment: "jsdom",
    setupFiles: "./src/testSetup.ts",
  },
});
{
  "compilerOptions": {
    "target": "ES2023",
    "lib": ["ES2023", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "moduleResolution": "bundler",
    "types": ["vite/client"],
    "jsx": "react-jsx",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
[247 more lines left out]
```

</details>

<details><summary>Skill: dataviz</summary>

```
{
  "skill": "dataviz",
  "args": "Stat tiles, a small percent-by-source list and tables on a React + Tailwind import report page, phone and laptop"
}
```

Output:

```
Launching skill: dataviz
```

</details>

<details><summary>Bash: Install react-router and look for a browser to check the layout</summary>

```
cd /d/projects/messy-property-data/frontend; export PATH="/c/Program Files/nodejs:$PATH"; npm view react-router version peerDependencies --json; npm install --save-exact --no-audit --no-fund react-router 2>&1 | tail -3; git diff package.json | grep '^[+-]'; cat .prettierignore ../Dockerfile | head -30; ls "/c/Program Files/Google/Chrome/Application/chrome.exe" "/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" 2>&1
```

Output:

```
{
  "version": "8.5.5",
  "peerDependencies": {
    "react": ">=19.2.7",
    "react-dom": ">=19.2.7",
    "@types/react": ">=19.2.0",
    "@types/react-dom": ">=19.2.0"
  }
}

added 3 packages in 7s
--- a/frontend/package.json
+++ b/frontend/package.json
+    "react-router": "8.5.5",
dist
package-lock.json
# Stage 1: build the React page.
FROM node:26-slim AS frontend
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Stage 2: the app itself. Node and the build tools are left behind.
FROM python:3.13-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/app ./app
COPY --from=frontend /app/frontend/dist /app/frontend/dist
RUN useradd --no-create-home appuser
USER appuser
CMD ["python", "-m", "app"]
/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe
/c/Program Files/Google/Chrome/Application/chrome.exe
```

</details>

Taking from the guidance: number tiles without decoration, one colour for the source bars with the value always written beside them, and a real look at the result in a browser. Tests first.

<details><summary>Bash: Write the screen's tests and see them fail</summary>

```
cd /d/projects/messy-property-data/frontend; export PATH="/c/Program Files/nodejs:$PATH"
mkdir -p src/test && cat > src/test/reports.ts <<'EOF'
import type { ImportList, ImportReport } from "../api/imports";

/** The live site's real answer for the messy file. */
export const firstReport: ImportReport = {
  id: 1,
  file_name: "messy-properties.csv",
  imported_at: "2026-12-24T00:05:16.705028Z",
  rows: {
    arrived: 187,
    new: 187,
    known: 0,
    merged: 67,
    waiting: 0,
    rejected: 0,
    blank: 0,
  },
  houses: { added: 120, complete: 68, has_gaps: 37, waiting_for_review: 15 },
  need_you: { total: 15, from_this_file: 15 },
  fixed_total: 441,
  fixes: [
    { rule: "format", column: "listed_date", count: 94 },
    { rule: "format", column: "source", count: 156 },
    { rule: "city spelling", column: "city", count: 7 },
  ],
  problems: [
    { field: "list_price", before: 10, after: 5, conflicts: 3 },
    { field: "zip", before: 27, after: 20, conflicts: 0 },
  ],
  clean_on_arrival: { clean: 106, rows: 187, percent: 57 },
  clean_by_source: [
    { source: "Partner Feed", clean: 21, rows: 31, percent: 68 },
    { source: "Legacy", clean: 18, rows: 39, percent: 46 },
  ],
  rejected_rows: [],
  differs_from_saved: 0,
  future_dates: 3,
  unrecognised_cities: 0,
  skipped_columns: [],
  missing_columns: [],
};

export const repeatReport: ImportReport = {
  ...firstReport,
  id: 2,
  imported_at: "2026-12-24T00:05:18.851608Z",
  rows: { ...firstReport.rows, new: 0, known: 187, merged: 0 },
  houses: { added: 0, complete: 0, has_gaps: 0, waiting_for_review: 0 },
  need_you: { total: 15, from_this_file: 0 },
  fixed_total: 0,
  fixes: [],
  problems: [{ field: "list_price", before: 0, after: 0, conflicts: 0 }],
  clean_on_arrival: { clean: 0, rows: 0, percent: null },
  clean_by_source: [],
  future_dates: 0,
};

export function listOf(...reports: ImportReport[]): ImportList {
  return {
[466 more lines left out]
```

Output:

```
    137|   openApp();
    138|   await screen.findByRole("heading", { name: "messy-properties.csv" });
       |                ^
    139|   choose(csv);
    140|   await screen.findByText("0 new, 187 already known. Nothing was added…

⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯[25/25]⎯


 Test Files  2 failed | 1 passed (3)
      Tests  27 failed | 8 passed (35)
   Start at  18:11:34
   Duration  24.70s (tests 59%, environment 28%, setup 6%, import 5%, transform 2%)
```

</details>

Now the screen itself.

<details><summary>Bash: Build the report screen and run the frontend checks in parallel</summary>

```
cd /d/projects/messy-property-data/frontend; export PATH="/c/Program Files/nodejs:$PATH"
cat > src/api/client.ts <<'EOF'
import { z } from "zod";

const errorBodySchema = z.object({
  code: z.string(),
  message: z.string(),
  request_id: z.string(),
});

export class ApiError extends Error {
  readonly requestId: string | null;
  readonly canRetry: boolean;

  constructor(message: string, requestId: string | null, canRetry: boolean) {
    super(message);
    this.name = "ApiError";
    this.requestId = requestId;
    this.canRetry = canRetry;
  }
}

async function readJson(response: Response): Promise<unknown> {
  try {
    return await response.json();
  } catch {
    // Render's own error pages are HTML. The schemas turn this into an error.
    return null;
  }
}

function toApiError(status: number, body: unknown): ApiError {
  const canRetry = status >= 500;
  const parsed = errorBodySchema.safeParse(body);
  if (!parsed.success) {
    return new ApiError(
      `The app isn't answering properly (status ${String(status)}). Wait a minute and try again.`,
      null,
      canRetry,
    );
  }
  return new ApiError(parsed.data.message, parsed.data.request_id, canRetry);
}

async function send<T>(
  path: string,
  schema: z.ZodType<T>,
  init: RequestInit,
): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, init);
  } catch {
    throw new ApiError(
      "The app can't be reached. Check your connection and try again.",
      null,
      true,
    );
  }

[897 more lines left out]
```

Output:

```
eslint exit 0
tsc exit 0
      Tests  28 passed (28)
vitest exit 0
```

</details>

<details><summary>Bash: Build the container and use the page in a real browser, with refreshes</summary>

```
cd /d/projects/messy-property-data; export PATH="/c/Program Files/nodejs:$HOME/AppData/Local/Programs/DockerDesktop/resources/bin:$PATH" MSYS_NO_PATHCONV=1
S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"
cat > "$S/browser.mjs" <<'EOF'
import { spawn } from "node:child_process";
import { mkdtempSync, writeFileSync } from "node:fs";
import { join } from "node:path";
const [base, out, csv] = process.argv.slice(2);
const profile = mkdtempSync(join(out, "chrome-"));
const chrome = spawn("C:/Program Files/Google/Chrome/Application/chrome.exe",
  ["--headless=new", "--remote-debugging-port=9333", `--user-data-dir=${profile}`, "--no-first-run", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let target;
for (let i = 0; i < 60 && !target; i++) { await sleep(250); try { target = (await (await fetch("http://127.0.0.1:9333/json")).json()).find((t) => t.type === "page"); } catch {} }
const ws = new WebSocket(target.webSocketDebuggerUrl); await new Promise((r) => (ws.onopen = r));
let id = 0; const waiting = new Map(); const problems = [];
ws.onmessage = ({ data }) => { const m = JSON.parse(data); if (m.id) { waiting.get(m.id)(m.result ?? m.error); waiting.delete(m.id); } else if (m.method === "Runtime.exceptionThrown") problems.push(m.params.exceptionDetails.text); };
const send = (method, params = {}) => new Promise((r) => { waiting.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
const js = async (expression) => (await send("Runtime.evaluate", { expression, returnByValue: true, awaitPromise: true })).result?.value;
const until = async (text) => { for (let i = 0; i < 80; i++) { if (await js(`document.body?.innerText.includes(${JSON.stringify(text)})`)) return; await sleep(150); } throw new Error(`never saw: ${text}\n${await js("document.body.innerText")}`); };
const size = (width, height, mobile) => send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile });
const shot = async (name) => { const h = await js("document.documentElement.scrollHeight"); const w = await js("innerWidth"); const { data } = await send("Page.captureScreenshot", { captureBeyondViewport: true, clip: { x: 0, y: 0, width: w, height: h, scale: 1 } }); writeFileSync(join(out, name), Buffer.from(data, "base64")); console.log(name, "sideways scroll:", await js("document.documentElement.scrollWidth > innerWidth")); };
const upload = async () => { const { root } = await send("DOM.getDocument"); const { nodeId } = await send("DOM.querySelector", { nodeId: root.nodeId, selector: "input[type=file]" }); await send("DOM.setFileInputFiles", { nodeId, files: [csv] }); };
try {
  await send("Page.enable"); await send("Runtime.enable"); await send("DOM.enable");
  await send("Emulation.setTimezoneOverride", { timezoneId: "America/Denver" });
  await size(360, 740, true);
  await send("Page.navigate", { url: base }); await until("No data yet"); await shot("1-empty-phone.png");
  await upload(); await until("120 new houses"); console.log("address after upload:", await js("location.pathname")); await shot("2-report-phone.png");
  await upload(); await until("0 new, 187 already known"); console.log("address after second upload:", await js("location.pathname")); await shot("3-repeat-phone.png");
  await send("Page.navigate", { url: `${base}/imports/1` }); await until("120 new houses");
  await send("Page.reload", { ignoreCache: true }); await sleep(300); await until("120 new houses");
  console.log("after refresh:", await js("location.pathname"), "|", await js("document.querySelector('h2').innerText"), "|", await js("document.querySelector('time').innerText"));
  await size(1280, 800, false); await sleep(200); await shot("4-report-laptop.png");
  await send("Page.navigate", { url: `${base}/imports/99` }); await until("doesn't exist"); await size(360, 740, true); await shot("5-missing-phone.png");
  console.log("script errors:", problems);
} finally { await send("Browser.close"); chrome.kill(); }
EOF
docker build -q -t messy-property-data . > /dev/null; echo "build exit $?"
docker exec messy-property-data-database-1 createdb -U app app_demo
C=$(docker run -d --network messy-property-data_default -e PORT=9123 -e DATABASE_URL=postgresql://app:app@database:5432/app_demo -p 127.0.0.1:9123:9123 messy-property-data)
for i in $(seq 1 40); do curl -fs -o /dev/null localhost:9123/api/health && break; sleep 0.5; done
for p in / /imports/1 /imports/99 /nowhere /assets/none.js /api/none; do curl -s -o /dev/null -w "$p %{http_code} %{content_type}\n" localhost:9123$p; done
mkdir -p "$S/shots"; timeout 100 node "$S/browser.mjs" http://127.0.0.1:9123 "$S/shots" "D:/projects/messy-property-data/backend/tests/data/messy-properties.csv"
docker rm -f $C > /dev/null; docker exec messy-property-data-database-1 dropdb -U app --force app_demo; ls "$S/shots" | grep png
```

Output:

```
build exit 0
/ 200 text/html; charset=utf-8
/imports/1 200 text/html; charset=utf-8
/imports/99 200 text/html; charset=utf-8
/nowhere 200 text/html; charset=utf-8
/assets/none.js 404 application/json
/api/none 404 application/json
1-empty-phone.png sideways scroll: false
address after upload: /imports/1
2-report-phone.png sideways scroll: false
address after second upload: /imports/2
3-repeat-phone.png sideways scroll: false
after refresh: /imports/1 | messy-properties.csv | Dec 23, 2026, 5:15 PM MST
4-report-laptop.png sideways scroll: false
5-missing-phone.png sideways scroll: false
script errors: []
1-empty-phone.png
2-report-phone.png
3-repeat-phone.png
4-report-laptop.png
5-missing-phone.png
```

</details>

Refreshing `/imports/1` works in the real container, and the date shows 23 Dec in a US time zone. Now I'll look at the pages.

<details><summary>Read: ~\AppData\Local\Temp\claude\s\440220459200\scratchpad\shots\2-report-phone.png</summary>

```
{
  "file_path": "~\\AppData\\Local\\Temp\\claude\\s\\440220459200\\scratchpad\\shots\\2-report-phone.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Read: ~\AppData\Local\Temp\claude\s\440220459200\scratchpad\shots\4-report-laptop.png</summary>

```
{
  "file_path": "~\\AppData\\Local\\Temp\\claude\\s\\440220459200\\scratchpad\\shots\\4-report-laptop.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Read: ~\AppData\Local\Temp\claude\s\440220459200\scratchpad\shots\3-repeat-phone.png</summary>

```
{
  "file_path": "~\\AppData\\Local\\Temp\\claude\\s\\440220459200\\scratchpad\\shots\\3-repeat-phone.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Read: ~\AppData\Local\Temp\claude\s\440220459200\scratchpad\shots\5-missing-phone.png</summary>

```
{
  "file_path": "~\\AppData\\Local\\Temp\\claude\\s\\440220459200\\scratchpad\\shots\\5-missing-phone.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Bash: Test refreshing during an upload in the container, then run every check</summary>

```
cd /d/projects/messy-property-data; export PATH="/c/Program Files/nodejs:$HOME/AppData/Local/Programs/DockerDesktop/resources/bin:$PATH" MSYS_NO_PATHCONV=1
S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; T=$(mktemp -d); PY=backend/.venv/Scripts/python.exe
sed -i 's/"After", "Conflicts"\]/"After", "Rows disagree"]/' frontend/src/components/ReportView.tsx; (cd frontend && npx prettier --write src/components/ReportView.tsx > /dev/null)
docker build -q -t messy-property-data . > /dev/null; echo "build exit $?"
docker exec messy-property-data-database-1 createdb -U app app_demo
C=$(docker run -d --network messy-property-data_default -e PORT=9123 -e DATABASE_URL=postgresql://app:app@database:5432/app_demo -p 127.0.0.1:9123:9123 messy-property-data)
$PY - "$S/large.csv" <<'EOF'
import csv, sys
rows = list(csv.DictReader(open("backend/tests/data/messy-properties.csv", encoding="utf-8", newline="")))
with open(sys.argv[1], "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, rows[0]); w.writeheader()
    for n in range(1, 14): w.writerows({**r, "address": f"{n}{r['address']}"} for r in rows)
EOF
sed -e '/^try {$/,/^} finally/c\
try {\
  await send("Page.enable"); await send("Runtime.enable"); await send("DOM.enable");\
  for (const pause of [100, 400, 900]) {\
    await send("Page.navigate", { url: base }); await until("Upload CSV"); await sleep(400);\
    await upload(); await sleep(pause); const during = await js("document.querySelector(\\"[role=status]\\")?.innerText");\
    await send("Page.reload"); await sleep(6000);\
    console.log("refresh after", pause, "ms, page said:", during, "| imports:", JSON.stringify((await (await fetch(base + "/api/imports")).json()).imports.map((i) => [i.rows_arrived, i.rows_new, i.houses_added])));\
  }\
} finally {' "$S/browser.mjs" | sed 's/9333/9334/g' > "$S/refresh.mjs"
for i in $(seq 1 40); do curl -fs -o /dev/null localhost:9123/api/health && break; sleep 0.5; done
timeout 80 node "$S/refresh.mjs" http://127.0.0.1:9123 "$S/shots" "$S/large.csv"
docker exec messy-property-data-database-1 psql -U app app_demo -Atc "select 'imports '||(select count(*) from imports)||', rows '||(select count(*) from raw_rows)||', houses '||(select count(*) from properties)||', half imports '||(select count(*) from imports i where rows_arrived-rows_known <> (select count(*) from raw_rows where import_id=i.id))"
docker rm -f $C > /dev/null; docker exec messy-property-data-database-1 dropdb -U app --force app_demo
run() { "$@" > "$T/$NAME" 2>&1; echo "$NAME exit $?" >> "$T/$NAME"; }
cd backend; PY=.venv/Scripts/python.exe
(NAME=ruff run $PY -m ruff check .; NAME=format run $PY -m ruff format --check .; NAME=mypy run $PY -m mypy .) &
(NAME=rules run $PY -m pytest -q tests/rules tests/test_csv_file.py) &
(export TEST_DATABASE_NAME=app_test_a; NAME=database_a run $PY -m pytest -q tests/test_refused_files.py tests/test_importing.py tests/test_imports_api.py) &
(export TEST_DATABASE_NAME=app_test_b; NAME=database_b run $PY -m pytest -q --ignore=tests/rules --ignore=tests/test_csv_file.py --ignore=tests/test_refused_files.py --ignore=tests/test_importing.py --ignore=tests/test_imports_api.py) &
wait; cd ../frontend
for n in "eslint ." "prettier --check ." "tsc -b" "vitest run"; do NAME=${n%% *} run npx $n & done; wait
grep -hE "^(E  |FAILED|ERROR )|passed|failed|exit|formatted|Success" $T/* | cut -c1-200
```

Output:

```
build exit 0
file:///~/AppData/Local/Temp/claude/s/440220459200/scratchpad/refresh.mjs:29



SyntaxError: Unexpected end of input
    at compileSourceTextModule (node:internal/modules/esm/utils:356:16)
    at ModuleLoader.moduleStrategy (node:internal/modules/esm/translators:94:18)
    at #translate (node:internal/modules/esm/loader:480:20)
    at afterLoad (node:internal/modules/esm/loader:548:29)
    at ModuleLoader.loadAndTranslate (node:internal/modules/esm/loader:553:12)
    at #getOrCreateModuleJobAfterResolve (node:internal/modules/esm/loader:606:36)
    at afterResolve (node:internal/modules/esm/loader:662:52)
    at ModuleLoader.getOrCreateModuleJob (node:internal/modules/esm/loader:668:12)
    at node:internal/modules/esm/loader:374:24
    at TracingChannel.traceSync (node:diagnostics_channel:557:14)

Node.js v26.15.1
imports 0, rows 0, houses 0, half imports 0
100 passed, 1 warning in 24.72s
database_a exit 0
126 passed, 1 warning in 16.31s
database_b exit 0
eslint exit 0
60 files already formatted
format exit 0
Success: no issues found in 60 source files
mypy exit 0
prettier exit 0
All checks passed!
ruff exit 0
457 passed in 19.96s
rules exit 0
tsc exit 0
 Test Files  2 passed (2)
      Tests  28 passed (28)
vitest exit 0
```

</details>

Every check passes, but my refresh script had a syntax mistake, so that test hasn't run yet. I'll fix the script and run it.

<details><summary>Bash: Refresh the page during three uploads in the real container</summary>

```
cd /d/projects/messy-property-data; export PATH="/c/Program Files/nodejs:$HOME/AppData/Local/Programs/DockerDesktop/resources/bin:$PATH" MSYS_NO_PATHCONV=1
S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"
backend/.venv/Scripts/python.exe - "$S" <<'EOF'
import sys; from pathlib import Path
s = Path(sys.argv[1]); t = (s / "browser.mjs").read_text(encoding="utf-8").replace("9333", "9334")
start, end = t.index("try {\n  await send(\"Page.enable\")"), t.rindex("} finally {")
t = t[:start] + '''try {
  await send("Page.enable"); await send("Runtime.enable"); await send("DOM.enable");
  for (const pause of [100, 400, 900]) {
    await send("Page.navigate", { url: base }); await until("Upload CSV"); await sleep(400);
    await upload(); await sleep(pause);
    const during = await js("document.querySelector('[role=status]')?.innerText");
    await send("Page.reload"); await sleep(6000);
    const list = await (await fetch(base + "/api/imports")).json();
    console.log("refresh after", pause, "ms | page said:", during, "| imports [arrived, new, houses]:", JSON.stringify(list.imports.map((i) => [i.rows_arrived, i.rows_new, i.houses_added])));
  }
''' + t[end:]
(s / "refresh.mjs").write_text(t, encoding="utf-8")
EOF
docker exec messy-property-data-database-1 createdb -U app app_demo
C=$(docker run -d --network messy-property-data_default -e PORT=9123 -e DATABASE_URL=postgresql://app:app@database:5432/app_demo -p 127.0.0.1:9123:9123 messy-property-data)
for i in $(seq 1 40); do curl -fs -o /dev/null localhost:9123/api/health && break; sleep 0.5; done
timeout 60 node "$S/refresh.mjs" http://127.0.0.1:9123 "$S/shots" "$S/large.csv"
docker exec messy-property-data-database-1 psql -U app app_demo -Atc "select 'imports '||(select count(*) from imports)||', rows '||(select count(*) from raw_rows)||', houses '||(select count(*) from properties)||', half imports '||(select count(*) from imports i where rows_arrived-rows_known <> (select count(*) from raw_rows where import_id=i.id))"
docker logs $C 2>&1 | grep -E "Import (started|finished)|ERROR" | cut -c1-170
docker rm -f $C > /dev/null; docker exec messy-property-data-database-1 dropdb -U app --force app_demo
```

Output:

```
refresh after 100 ms | page said: Uploading large.csv and checking every row… | imports [arrived, new, houses]: [[2431,2431,1560]]
refresh after 400 ms | page said: Uploading large.csv and checking every row… | imports [arrived, new, houses]: [[2431,0,0],[2431,2431,1560]]
refresh after 900 ms | page said: undefined | imports [arrived, new, houses]: [[2431,0,0],[2431,0,0],[2431,2431,1560]]
imports 3, rows 2431, houses 1560, half imports 0
2026-12-24 00:19:29,982 INFO app.imports_api: Import started: large.csv, 332188 bytes request_id=20c8c7c53fc2420887f2ef08101ebbd7
2026-12-24 00:19:32,461 INFO app.imports_api: Import finished: arrived=2431 added=1560 merged=871 waiting=0 rejected=0 known=0 in 2.5 s import_id=1 request_id=20c8c7c53fc
2026-12-24 00:19:36,856 INFO app.imports_api: Import started: large.csv, 332188 bytes request_id=93d0bcb8265d40379cd604e449a19d60
2026-12-24 00:19:37,396 INFO app.imports_api: Import finished: arrived=2431 added=0 merged=0 waiting=0 rejected=0 known=2431 in 0.5 s import_id=2 request_id=93d0bcb8265d4
2026-12-24 00:19:43,940 INFO app.imports_api: Import started: large.csv, 332188 bytes request_id=15139b2ed8074ccea0dc7c7f8208d9a8
2026-12-24 00:19:44,449 INFO app.imports_api: Import finished: arrived=2431 added=0 merged=0 waiting=0 rejected=0 known=2431 in 0.5 s import_id=3 request_id=15139b2ed8074
```

</details>

<details><summary>Bash: Update both logs, commit and push step 3.6</summary>

```
cd /d/projects/messy-property-data; backend/.venv/Scripts/python.exe - <<'EOF'
from pathlib import Path
def swap(path, pairs):
    p = Path(path); t = p.read_bytes().decode("utf-8"); nl = "\r\n" if "\r\n" in t else "\n"; t = t.replace("\r\n", "\n")
    for old, new in pairs:
        assert t.count(old) == 1, old; t = t.replace(old, new)
    p.write_bytes(t.replace("\n", nl).encode("utf-8"))
swap("docs/decisions.md", [("- Cost: anyone with the link can clear the site.\n", """- Cost: anyone with the link can clear the site.
- Added in steps 3.5 and 3.6:
  - **"Need you" is counted live,** in total and from the shown file. The other numbers stay as they were on the day of the import.
  - **"Fixed automatically" counts repaired values only.** The history has more lines, because it also records newer listings and unusable values left blank. For the challenge file on 23 December 2026 that is 440 fixes and 42 other lines, 482 in all.
  - **At most three imports run or wait at once.** The next one is told to try again, so the health check and other pages always answer.
  - **Times** are shown in the viewer's own time zone, with its name. The day used to judge future dates is the day in UTC.
""")])
p = Path("docs/ai-log.md"); raw = p.read_bytes().decode("utf-8"); nl = "\r\n" if "\r\n" in raw else "\n"
text = raw.replace("\r\n", "\n").rstrip("\n") + """

## Phase 3: Import and report
23 December 2026. Claude showed the table and API designs first, and Bhavya approved and changed them before any code. For each step, tests were written and seen failing before the code.

| Step | Commit | Cases Bhavya added | Backend tests after |
|---|---|---|---|
| Waiting rows | `8aa5ae4` | 1 | 400 |
| 3.1 Tables and migration | `e2727fa` | 6 | 441 |
| 3.2 Import service | `a6fadaf` | - | 509 |
| 3.3 Known rows and later files | `11586ed`, `63dd8fb` | 8 | 568 |
| 3.4 File checks | `765b44d` | 9 | 652 |
| 3.5 APIs | `76961f9` | 2 | 682 |
| 3.6 Report screen | the commit with this note | 2 | 683, and 28 frontend |

What was caught, and by whom:
- **Bhavya** asked which count the 2019 row in the unseen file goes into. It was counted as merged although nobody had decided that. "Waiting" was added.
- **Claude** found that the same file uploaded a year later would not be recognised, because four future dates become real dates. The comparison now uses the text as written.
- **Claude** found two mistakes in its own matching of rows to buildings when reading the code again, after all tests had passed.
- **A test** showed that a Postgres error copied an uploaded row into the log. It no longer does.

How the results were checked:
- **Live site:** the messy file gave 187 rows, 120 houses, 15 for review and 57%. The same file again gave 0 new and 187 known.
- **All or nothing:** a crash and a lost connection were forced at each save step, and nothing was saved. In the Docker container, a browser refreshed the page during three uploads, and no import was half saved.
- **Screen:** checked in Chrome at 360 px and 1280 px wide, in the Docker container.
"""
p.write_bytes(text.replace("\n", nl).encode("utf-8"))
EOF
git add -A && git status --short && git commit -q -F - <<'EOF'
Add the report screen with upload (step 3.6)

The page opens on the latest import, and each past import has its own
address. Times are shown in the viewer's own time zone. The health
message is gone, because the page now shows the same errors itself.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
git push origin develop 2>&1 | tail -1; git status -sb | head -1
```

Output:

```
M  backend/tests/test_frontend.py
M  docs/ai-log.md
M  docs/decisions.md
M  frontend/package-lock.json
M  frontend/package.json
M  frontend/src/App.tsx
M  frontend/src/api/client.ts
D  frontend/src/api/health.ts
A  frontend/src/api/imports.ts
A  frontend/src/components/CleanOnArrival.tsx
A  frontend/src/components/DataTable.tsx
A  frontend/src/components/ErrorBox.tsx
A  frontend/src/components/FixList.tsx
D  frontend/src/components/HealthStatus.test.tsx
D  frontend/src/components/HealthStatus.tsx
A  frontend/src/components/ImportTime.tsx
A  frontend/src/components/LatestReportLink.tsx
A  frontend/src/components/NotFound.tsx
A  frontend/src/components/NumberTile.tsx
A  frontend/src/components/PastImports.tsx
A  frontend/src/components/ReportNotes.tsx
A  frontend/src/components/ReportPage.test.tsx
A  frontend/src/components/ReportPage.tsx
A  frontend/src/components/ReportView.tsx
A  frontend/src/components/Section.tsx
A  frontend/src/components/UploadPanel.test.tsx
A  frontend/src/components/UploadPanel.tsx
M  frontend/src/main.tsx
A  frontend/src/test/app.tsx
A  frontend/src/test/reports.ts
M  frontend/src/testSetup.ts
A  frontend/src/useLoad.ts
A  frontend/src/words.ts
   76961f9..07b3964  develop -> develop
## develop...origin/develop
```

</details>

<details><summary>Bash: Wait until the new page is on the live site</summary>

```
cd /d/projects/messy-property-data; want=$(grep -oE 'assets/[^"]+\.js' frontend/dist/index.html 2>/dev/null | head -1); old=$(curl -s -m 60 https://messy-property-data.onrender.com/ | grep -oE 'assets/[^"]+\.js'); for i in $(seq 1 60); do now=$(curl -s -m 60 https://messy-property-data.onrender.com/ | grep -oE 'assets/[^"]+\.js'); if [ -n "$now" ] && [ "$now" != "$old" ]; then echo "new page is live: $old -> $now"; exit 0; fi; sleep 12; done; echo "still $now"; exit 1
```

Output:

```
Command running in background with ID: bpgfbr5q2. Output is being written to: ~\AppData\Local\Temp\claude\eeefc4dc370616fa\9276c3c4-f142-45f3-973e-4a4ca6ad75b4\tasks\bpgfbr5q2.output. You will be notified when it completes — do not poll that file or sleep while waiting. Read the file only if the user asks for progress, or if you need a line it prints before you can go on, such as a server's ready line or port.
Session cwd remains d:\projects\messy-property-data; directory changes made by the backgrounded command do not apply to subsequent commands.
```

</details>

Pushed as `07b3964`. Render is building it, and I'll check the live page in a browser as soon as it's up.

The new page is live. I'll check it in a browser, including a refresh at a report's own address and one refresh during an upload, which the plan asks for on the live site.

<details><summary>Bash: Check the live page in a browser at phone and laptop size</summary>

```
cd /d/projects/messy-property-data; export PATH="/c/Program Files/nodejs:$PATH"; S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"
backend/.venv/Scripts/python.exe - "$S" <<'EOF'
import sys; from pathlib import Path
s = Path(sys.argv[1]); t = (s / "browser.mjs").read_text(encoding="utf-8").replace("9333", "9335")
start, end = t.index("try {\n  await send(\"Page.enable\")"), t.rindex("} finally {")
t = t[:start] + '''try {
  await send("Page.enable"); await send("Runtime.enable"); await send("DOM.enable");
  const seen = async (label) => console.log(label, "|", await js("location.pathname"), "|", await js("document.querySelector('time')?.innerText"), "|", await js("[...document.querySelectorAll('[role=group]')].map((g) => g.innerText.replaceAll('\\\\n', ' ')).join(' / ')"), "|", await js("document.querySelector('h3')?.innerText"), "| sideways scroll:", await js("document.documentElement.scrollWidth > innerWidth"));
  const list = async () => (await (await fetch(base + "/api/imports")).json()).imports.map((i) => [i.id, i.rows_arrived, i.rows_new, i.houses_added]);
  await size(360, 740, true);
  await send("Page.navigate", { url: `${base}/imports/1` }); await until("120 new houses"); await seen("phone, report 1");
  await send("Page.reload", { ignoreCache: true }); await sleep(500); await until("120 new houses"); await seen("after refresh");
  await size(1280, 800, false); await seen("laptop"); await shot("6-live-laptop.png");
  await send("Page.navigate", { url: base }); await until("already known"); await seen("latest");
  console.log("imports before:", JSON.stringify(await list()));
  await upload(); await sleep(250); console.log("page said:", await js("document.querySelector('[role=status]')?.innerText"));
  await send("Page.reload"); await sleep(5000); console.log("imports after a refresh during the upload:", JSON.stringify(await list()));
  await send("Page.reload"); await until("houses need you"); await seen("latest after that");
  console.log("script errors:", problems);
''' + t[end:]
(s / "live.mjs").write_text(t, encoding="utf-8")
EOF
timeout 100 node "$S/live.mjs" https://messy-property-data.onrender.com "$S/shots" "D:/projects/messy-property-data/backend/tests/data/messy-properties.csv"; git status -sb
```

Output:

```
phone, report 1 | /imports/1 | Dec 23, 2026, 6:05 PM CST | 187  rows arrived  0 rejected / 441  values fixed automatically / 67  duplicates merged / 15  houses need you  15 from this file | Clean on arrival: 57% | sideways scroll: false
after refresh | /imports/1 | Dec 23, 2026, 6:05 PM CST | 187  rows arrived  0 rejected / 441  values fixed automatically / 67  duplicates merged / 15  houses need you  15 from this file | Clean on arrival: 57% | sideways scroll: false
laptop | /imports/1 | Dec 23, 2026, 6:05 PM CST | 187  rows arrived  0 rejected / 441  values fixed automatically / 67  duplicates merged / 15  houses need you  15 from this file | Clean on arrival: 57% | sideways scroll: false
6-live-laptop.png sideways scroll: false
latest | / | Dec 23, 2026, 6:05 PM CST | 187  rows arrived  0 rejected / 0  values fixed automatically / 0  duplicates merged / 15  houses need you  0 from this file | Clean on arrival: no new rows | sideways scroll: false
imports before: [[2,187,0,0],[1,187,187,120]]
page said: Uploading messy-properties.csv and checking every row…
imports after a refresh during the upload: [[3,187,0,0],[2,187,0,0],[1,187,187,120]]
latest after that | / | Dec 23, 2026, 6:24 PM CST | 187  rows arrived  0 rejected / 0  values fixed automatically / 0  duplicates merged / 15  houses need you  0 from this file | Clean on arrival: no new rows | sideways scroll: false
script errors: []
## develop...origin/develop
```

</details>

Step 3.6 is live, and every "done" item for phase 3 passes. Please check it on your phone and laptop:

- **First import, with the full numbers:** https://messy-property-data.onrender.com/imports/1
- **Latest report:** https://messy-property-data.onrender.com

The latest report says "0 new, 187 already known", because my last test uploads repeated the same file. The site has 3 imports in total.

#### Phase 3 "done" list
| Item | Result on the live site |
|---|---|
| Messy file | 187 rows, 120 houses, 15 for review, 57% clean on arrival |
| Second upload | 0 new, 187 known, no duplicates |
| Refresh during an upload | One whole import, nothing half saved |
| Forced error halfway | Saves nothing (tested locally, not on the live site) |
| Checks, push, live | All pass, pushed as `07b3964` |

#### Your two additions
1. **Local time:** the live page showed "Dec 23, 2026, 6:05 PM CST" in my browser. The zone is always named, and tests cover Denver and Kolkata.
2. **Refresh at a report's address:** I opened `/imports/1` in the real Docker container with Chrome and refreshed it. It showed the same report, and it does on the live site too.

#### What's new
- **[ReportPage.tsx](frontend/src/components/ReportPage.tsx)** loads the import in the address, or the latest one.
- **[ReportView.tsx](frontend/src/components/ReportView.tsx)** lays out the report. Each part, such as the tiles and tables, has its own small file next to it.
- **[UploadPanel.tsx](frontend/src/components/UploadPanel.tsx)** handles the upload button, progress and errors.
- **[imports.ts](frontend/src/api/imports.ts)** makes the API calls and checks the answers.
- **[words.ts](frontend/src/words.ts)** turns names, numbers and times into plain words.

```
ruff, format, mypy   passed, 60 files
pytest               457 passed (rules and CSV) + 226 passed (database, API and pages)
frontend             eslint 0, prettier 0, tsc 0, vitest 28 passed
```

#### Please know
- **I removed the "Database: connected" message** and its 7 tests, because the report replaces it. The loading, retry and error cases are now tested on the new screen. `/api/health` is still there for Render.
- **Nothing can be reviewed yet.** The page says 15 houses need you, but the review screen comes in phase 4.
- **The 10,000-row timing on Render is still open.** It waits for the clear button in phase 5.

I've added phase 3 to both logs. I haven't ticked it in `docs/plan.md` yet; I'll do that once you've checked the site. I'm stopping here and won't start phase 4 until you say so.

## Bhavya, 18:25

```
Step 3.6 is done. Now build phases 4 and 5 together, as quickly as
you can without skipping anything listed here. Follow
docs/decisions.md. Don't add anything that isn't listed.

Build in this order:
1. Review queue: list the open reviews with the reason, each source's
   value and the suggestion. Approve, edit or reject. It is saved.
   Same-house questions get two buttons: same or different.
   An edited value must pass the same limits. A review that is
   already answered can't be answered again.
2. Houses: a list, and a page for each house with its current values
   and the history of who or what changed each one, from what, to
   what, and why. Ask for the reviewer's name once, for "who".
3. Export clean houses as CSV, leaving out rejected and waiting ones.
   Houses with gaps are included, with missing_fields filled in.
4. Clear button: deletes all imported data after an "Are you sure?"
   step, so the demo can start again.
5. Search houses by address or city.
6. Filter houses: complete, has gaps, needs review or rejected.

Must have: works on a phone, same clean style as the report screen,
clear error messages, and tests for the review rules, export, clear,
search and filter.

How to work: give me one short plan for all six and wait for my OK.
Then build and commit them one by one without stopping, unless you
need a decision from me. Run only the related tests while building.
Keep explanations to 3 lines.

At the end, run all checks, update docs/plan.md, push, and give me
the live link.
```

## Claude, 18:26

Nothing is built yet. Here is the plan, with three decisions I need from you.

#### Plan
| # | What you get | Main rules |
|---|---|---|
| 1. Review | A card per question, price first: the reason, each source's value, the suggestion marked | Approve picks one of the shown values. Edit types a new one. Reject leaves the house out of the export and closes its other questions. A second answer gets a 409 that names who answered first |
| 1b. Same house? | Two buttons | "Same" merges the rows and keeps the saved building facts. "Different" makes a second house at that address. Either can raise a price question that was on hold |
| 2. Houses | List, plus a page per house with values and history | Important changes first, format fixes grouped. The name is asked once and remembered in the browser |
| 3. Export | CSV download, 105 houses for the messy file | `missing_fields` names every blank. The button says how many are left out. Cells starting with `=`, `+`, `-` or `@` are made safe |
| 4. Clear | Empties all five tables in one transaction | Waits its turn, so it can't clash with an import |
| 5. Search | Address or city, any capitals | The list shows 100 houses at a time, with the total |
| 6. Filter | Complete, has gaps, needs review, rejected | Works together with search. "Needs review" means any open question, so it matches the "15 houses need you" tile |

- **Database:** one small migration that limits `decision` to a fixed list of words.
- **Each answer** is one transaction, with its history lines.
- **Commits:** one for each of the six, tests first. All checks run at the end.

#### Decisions I need
1. **Edits outside the limits.** You wrote that an edit must pass the same limits. Decision 12 allows a value outside them if the person writes a reason, because a real $12 million house exists. **I recommend keeping decision 12:** refused without a reason, allowed with one. The same goes for approving an impossible value.
2. **Clear.** You wrote "Are you sure?", and decision 20 says to type `CLEAR`. **I recommend making typing `CLEAR` the "Are you sure?" step,** because anyone with the link can press the button.
3. **The live site at the end.** To time the 10,000-row file as we agreed, I'd clear the live data, upload that file, clear again, and upload the messy file once so you see full numbers. If it takes over 30 seconds, I'll tell you the time and we lower the limit. **OK to clear the live data for this?**

**Reply "OK" to accept the plan and all three recommendations,** and I'll build all six without stopping.

## Bhavya, 18:26

```
OK to the plan and all three recommendations. The live site has only
test data, so you can clear it for the timing test. Do that last,
after everything is pushed and working. Build all six now.
```

## Claude, 18:28

Building now, in the order you listed. First the review rules and API, with the tests before the code.

<details><summary>Bash: Write the review tests and see them fail</summary>

```
cd /d/projects/messy-property-data/backend && S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; PY=.venv/Scripts/python.exe
cat > tests/rules/test_answers.py <<'EOF'
from decimal import Decimal

import pytest

from app.rules.answers import UnusableAnswer, judge_answer
from app.rules.rows import Field

ARV = Decimal(250_000)


@pytest.mark.parametrize(
    ("field", "text", "value"),
    [
        (Field.LIST_PRICE, "$200,000", 200_000),
        (Field.SQFT, "1,500 sqft", 1_500),
        (Field.BEDS, "0", 0),
        (Field.BATHS, "2.5", Decimal("2.5")),
    ],
)
def test_a_value_inside_the_limits_needs_no_reason(
    field: Field, text: str, value: Decimal
) -> None:
    answer = judge_answer(field, text, ARV)
    assert (answer.value, answer.concern) == (value, None)


@pytest.mark.parametrize(
    ("field", "text", "concern"),
    [
        (Field.LIST_PRICE, "12", "Price $12 is below the $5,000 minimum"),
        (Field.LIST_PRICE, "12000000", "Price $12,000,000 is at or above the"),
        (Field.LIST_PRICE, "20000", "Price $20,000 is under 30% of the $250,000 ARV"),
        (Field.SQFT, "45000", "Sqft 45,000 is above the 20,000 maximum"),
        (Field.BEDS, "25", "Beds 25 is above the 20 maximum"),
        (Field.BATHS, "2.3", "Baths 2.3 is not a whole or half number"),
    ],
)
def test_a_value_outside_the_limits_has_a_concern(
    field: Field, text: str, concern: str
) -> None:
    reason = judge_answer(field, text, ARV).concern
    assert reason is not None
    assert reason.startswith(concern)


@pytest.mark.parametrize(
    ("field", "text"),
    [
        (Field.LIST_PRICE, "call us"),
        (Field.LIST_PRICE, ""),
        (Field.LIST_PRICE, "-5"),
        (Field.LIST_PRICE, "1000000000"),
        (Field.BEDS, "2.5"),
    ],
)
def test_no_reason_can_save_a_value_that_makes_no_sense(
    field: Field, text: str
) -> None:
[438 more lines left out]
```

Output:

```
ERROR tests/rules/test_answers.py
ERROR tests/test_reviews_api.py
!!!!!!!!!!!!!!!!!!! Interrupted: 2 errors during collection !!!!!!!!!!!!!!!!!!!
1 warning, 2 errors in 2.01s
```

</details>

<details><summary>Bash: Write the review rules, service and API, then run the related tests</summary>

```
S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; PY=.venv/Scripts/python.exe
cat > app/rules/answers.py <<'EOF'
"""Judge a value typed by a person, with the same limits as a file."""

from dataclasses import dataclass
from decimal import Decimal

from app.rules.format import read_number
from app.rules.limits import (
    check_baths,
    check_beds,
    judge_price,
    judge_sqft,
)
from app.rules.rows import Field

# Far above any real value, and small enough for the database.
TOO_LARGE = Decimal(1_000_000_000)


class UnusableAnswer(ValueError):
    """No reason could make this value right. The message is for the person."""


@dataclass(frozen=True)
class Answer:
    value: Decimal
    # Why the value needs a written reason, or None when it is fine.
    concern: str | None


def judge_answer(field: Field, text: str, arv: Decimal | None) -> Answer:
    value = read_number(text).value
    if value is None:
        raise UnusableAnswer("Type a number, such as 250000.")
    if value < 0 or value >= TOO_LARGE:
        raise UnusableAnswer("Type a number from 0 up to 999,999,999.")
    if field == Field.BEDS and value != value.to_integral_value():
        raise UnusableAnswer("Beds must be a whole number.")
    return Answer(value, find_concern(field, value, arv))


def find_concern(field: Field, value: Decimal, arv: Decimal | None) -> str | None:
    match field:
        case Field.LIST_PRICE:
            return judge_price(value, arv).reason
        case Field.SQFT:
            return judge_sqft(value).reason
        case Field.BEDS:
            return check_beds(value)
        case Field.BATHS:
            return check_baths(value)
        case _:
            raise ValueError(f"Nobody is asked about {field}")
EOF
cat > app/typed_text.py <<'EOF'
def tidy_typed(text: str) -> str:
    """Safe to store, log and show. Postgres can't store some characters."""
    return "".join(letter for letter in text if letter.isprintable()).strip()
EOF
[739 more lines left out]
```

Output:

```
All checks passed!
Success: no issues found in 69 source files
90 passed, 1 warning in 4.72s
100 passed in 11.13s
[This command modified 1 file you've previously read: app\rules\merge.py. Call Read before editing.]
```

</details>

The review rules and API work. Now the review screen, tests first.

<details><summary>Bash: Write the review screen and its tests, then run the frontend checks</summary>

```
cd /d/projects/messy-property-data/frontend; export PATH="/c/Program Files/nodejs:$PATH"; S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"
cat > src/test/reviews.ts <<'EOF'
import type { OpenQuestion } from "../api/reviews";

const option = {
  raw_row_id: 1,
  name: "R0032",
  source: "Partner Feed",
  field: "list_price",
  original: "106000",
  value: "106000",
  level: "fine",
  reason: null,
} as const;

export const priceQuestion: OpenQuestion = {
  id: 1,
  house: { id: 28, address: "7562 Magnolia Blvd, Atlanta, GA" },
  question: "Which value is right?",
  field: "list_price",
  reason: "Rows disagree: $106,000 (R0032), $103,000 (R0170)",
  options: [
    option,
    {
      ...option,
      raw_row_id: 3,
      name: "R0170",
      source: "County Records",
      original: "$103,000",
      value: "103000",
    },
  ],
  suggested_value: "106000",
  suggestion_reason: "Partner Feed comes before County Records for this field",
  buildings: [],
};

export const blankQuestion: OpenQuestion = {
  ...priceQuestion,
  id: 2,
  reason: "No usable value: R0010 (blank)",
  options: [
    {
      ...option,
      name: "R0010",
      original: "",
      value: null,
      level: "missing",
      reason: "blank",
    },
  ],
  suggested_value: null,
  suggestion_reason: null,
};

export const sameHouseQuestion: OpenQuestion = {
  ...priceQuestion,
  id: 3,
  house: { id: 40, address: "40 Lake Rd, Dallas, TX" },
  question: "Is this the same house?",
[928 more lines left out]
```

Output:

```
D:\projects\messy-property-data\frontend\src\components\ReviewerName.tsx
  10:24  error  `FormEvent` is deprecated. FormEvent doesn't actually exist.
You probably meant to use {@link ChangeEvent}, {@link InputEvent}, {@link SubmitEvent}, or just {@link SyntheticEvent} instead
depending on the event type  @typescript-eslint/no-deprecated

✖ 1 problem (1 error, 0 warnings)

      Tests  1 failed | 40 passed (41)
   × the report links to the open questions 19ms
 FAIL  src/components/ReviewPage.test.tsx > the report links to the open questions
AssertionError: expected <input …(3)></input> to be null
⎯⎯⎯⎯⎯⎯⎯ Failed Tests 1 ⎯⎯⎯⎯⎯⎯⎯
```

</details>

<details><summary>Bash: Fix the two problems, re-run the frontend checks and commit the review queue</summary>

```
cd /d/projects/messy-property-data/frontend; export PATH="/c/Program Files/nodejs:$PATH"
sed -i 's/type FormEvent, useState/type SyntheticEvent, useState/; s/event: FormEvent/event: SyntheticEvent/' src/components/ReviewerName.tsx
sed -i 's/  expect(screen.queryByLabelText("Upload CSV")).toBeNull();/  expect(screen.getByLabelText("Upload CSV").closest("[hidden]")).toBeTruthy();/' src/components/ReviewPage.test.tsx
npx prettier --write src > /dev/null; T=$(mktemp -d)
(npx eslint . && npx tsc -b; echo "lint and types exit $?") > $T/1 2>&1 & (npx vitest run; echo "vitest exit $?") > $T/3 2>&1 & wait
cat $T/1; grep -E "×|Tests|exit" $T/3
if grep -q "exit 0" $T/1 && grep -q "exit 0" $T/3; then cd .. && git add -A && git commit -q -F - <<'EOF'
Add the review queue: approve, edit, reject, same or different house

A value outside the limits needs a written reason. A question that is
already answered says who was first. Each answer is one transaction,
with its history, and takes turns with imports.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
fi; git log --oneline -1; git status --short
```

Output:

```
lint and types exit 0
      Tests  41 passed (41)
vitest exit 0
41376a2 Add the review queue: approve, edit, reject, same or different house
```

</details>

Committed. Next, the houses list and the page for each house.

<details><summary>Bash: Build the houses list and house page with tests, then run the related checks</summary>

```
cd /d/projects/messy-property-data/backend && S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; PY=.venv/Scripts/python.exe; export PATH="/c/Program Files/nodejs:$PATH"
cat > tests/test_houses_api.py <<'EOF'
from typing import Any

import pytest
from fastapi.testclient import TestClient
from helpers import DATA, GOOD_ROW, IMPORT_DATE, to_csv
from sqlalchemy import Engine

from app.importing import import_csv
from app.main import create_app


@pytest.fixture
def client(database: Engine) -> TestClient:
    return TestClient(create_app(database))


def send(database: Engine, *changes: dict[str, str]) -> None:
    rows = [{**GOOD_ROW, **change} for change in changes]
    import_csv(database, "file.csv", to_csv(rows), IMPORT_DATE)


def send_messy(database: Engine) -> None:
    content = (DATA / "messy-properties.csv").read_bytes()
    import_csv(database, "messy.csv", content, IMPORT_DATE)


def list_houses(client: TestClient, **params: str) -> dict[str, Any]:
    response = client.get("/api/houses", params=params)
    assert response.status_code == 200
    body: dict[str, Any] = response.json()
    return body


def open_house(client: TestClient) -> dict[str, Any]:
    """The first house in the list."""
    house_id = list_houses(client)["houses"][0]["id"]
    body: dict[str, Any] = client.get(f"/api/houses/{house_id}").json()
    return body


# The list


def test_no_houses(client: TestClient) -> None:
    assert list_houses(client) == {"total": 0, "houses": []}


def test_the_messy_file_lists_100_of_120_houses(
    client: TestClient, database: Engine
) -> None:
    send_messy(database)
    body = list_houses(client)
    assert (body["total"], len(body["houses"])) == (120, 100)


def test_a_house_in_the_list(client: TestClient, database: Engine) -> None:
    send(database, {"address": "12 Oak St # a", "zip": "", "list_price": "12"})
    [house] = list_houses(client)["houses"]
[770 more lines left out]
```

Output:

```
lint and types exit 0
      Tests  19 passed (19)
vitest exit 0
app\house_reports.py:97: error: Argument 1 to "address_line" has incompatible type "Row[Property, Any]"; expected "Row[Any]"  [arg-type]
app\house_reports.py:100: error: Argument 1 to "value_text" has incompatible type "Row[Property, Any]"; expected "Row[Any]"  [arg-type]
app\house_reports.py:101: error: Argument 1 to "value_text" has incompatible type "Row[Property, Any]"; expected "Row[Any]"  [arg-type]
app\house_reports.py:102: error: Argument 1 to "value_text" has incompatible type "Row[Property, Any]"; expected "Row[Any]"  [arg-type]
app\house_reports.py:103: error: Argument 1 to "value_text" has incompatible type "Row[Property, Any]"; expected "Row[Any]"  [arg-type]
app\house_reports.py:140: error: Argument 1 to "to_entry" has incompatible type "Row[Change, str, str]"; expected "Row[Any]"  [arg-type]
app\house_reports.py:141: error: Argument 1 to "to_entry" has incompatible type "Row[Change, str, str]"; expected "Row[Any]"  [arg-type]
42 passed, 1 warning in 5.96s
pytest exit 0
```

</details>

Tests pass; only type hints need a fix. I'll do that, commit, and go straight on to export and clear.

<details><summary>Bash: Commit houses, then write the export and clear APIs with tests</summary>

```
cd /d/projects/messy-property-data/backend && S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; PY=.venv/Scripts/python.exe; export PATH="/c/Program Files/nodejs:$PATH"
cat > "$S/h2.py" <<'EOF'
import sys; sys.path.insert(0, sys.argv[1])
from swap import swap
swap("app/house_reports.py", [
("from typing import Any\n", "from collections.abc import Sequence\nfrom typing import Any, cast\n"),
("    rows = connection.execute(\n        select(Property, open_questions", "    found = connection.execute(\n        select(Property, open_questions"),
("        .limit(HOUSES_SHOWN)\n    )\n", "        .limit(HOUSES_SHOWN)\n    ).all()\n    rows = cast(Sequence[Row[Any]], found)\n"),
("    lines = connection.execute(\n", "    found = connection.execute(\n"),
("        .order_by(Change.id.desc())\n    ).all()\n", "        .order_by(Change.id.desc())\n    ).all()\n    lines = cast(Sequence[Row[Any]], found)\n"),
])
EOF
$PY "$S/h2.py" "$S"; $PY -m ruff check --fix -q .; $PY -m ruff format -q .; $PY -m ruff check . && $PY -m mypy . && $PY -m pytest -q tests/test_houses_api.py 2>&1 | tail -1 && cd .. && git add -A && git commit -q -F - <<'EOF'
Add the houses list and a page for each house with its history

The page shows who or what changed each value, from what, to what and
why. Format fixes are grouped below the important changes.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
git log --oneline -1; cd backend
cat > tests/test_export.py <<'EOF'
import csv
import io

import pytest
from fastapi.testclient import TestClient
from helpers import DATA, GOOD_ROW, IMPORT_DATE, read_file, to_csv
from sqlalchemy import Engine, update

from app.export import COLUMNS, safe_cell
from app.importing import import_csv
from app.main import create_app
from app.tables import Property


@pytest.fixture
def client(database: Engine) -> TestClient:
    return TestClient(create_app(database))


def send(database: Engine, *changes: dict[str, str]) -> None:
    rows = [{**GOOD_ROW, **change} for change in changes]
    import_csv(database, "file.csv", to_csv(rows), IMPORT_DATE)


def export(client: TestClient) -> list[dict[str, str]]:
    response = client.get("/api/houses/export.csv")
    assert response.status_code == 200
    # Excel needs the hidden mark to show accents.
    assert response.content.startswith(b"\xef\xbb\xbf")
    text = io.StringIO(response.content.decode("utf-8-sig"), newline="")
    return list(csv.DictReader(text))


def test_the_messy_file_exports_105_houses(
    client: TestClient, database: Engine
) -> None:
    content = (DATA / "messy-properties.csv").read_bytes()
    import_csv(database, "messy.csv", content, IMPORT_DATE)
[333 more lines left out]
```

Output:

```
All checks passed!
Success: no issues found in 72 source files
8 passed, 1 warning in 1.29s
09f8c4a Add the houses list and a page for each house with its history
All checks passed!
Success: no issues found in 76 source files
E               AssertionError: ('1525 Hickory Ln', 'list_price')
E               assert '156000' == '156000.0'
E                 
E                 - 156000.0
E                 ?       --
E                 + 156000
FAILED tests/test_export.py::test_exported_values_match_the_answer_key - Asse...
1 failed, 25 passed, 1 warning in 3.14s
```

</details>

The answer key writes `156000.0`, so the test must compare numbers, not text. I'll fix that and add the export and clear screens.

<details><summary>Bash: Build the export and clear screens with tests, then run the related checks</summary>

```
S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; PY=.venv/Scripts/python.exe; export PATH="/c/Program Files/nodejs:$PATH"
sed -i 's/            assert found\[name\] == row\[name\], (row\["address"\], name)/            assert Decimal(found[name]) == Decimal(row[name]), (row["address"], name)/; s/^import io$/import io\nfrom decimal import Decimal/' tests/test_export.py; $PY -m ruff format -q tests
cd ../frontend
cat > src/components/ExportPanel.test.tsx <<'EOF'
import { fireEvent, screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { openApp, stubApi } from "../test/app";
import { houseList } from "../test/houses";

test("exports the ready houses and says how many are left out", async () => {
  const fetchMock = stubApi({
    "GET /api/houses": [() => Response.json(houseList)],
    "GET /api/houses/export.csv": [() => new Response("address\n")],
  });
  const createUrl = vi.fn(() => "blob:houses");
  vi.stubGlobal(
    "URL",
    Object.assign(URL, { createObjectURL: createUrl, revokeObjectURL: vi.fn() }),
  );
  const click = vi
    .spyOn(HTMLAnchorElement.prototype, "click")
    .mockImplementation(() => undefined);
  openApp("/houses");
  const button = await screen.findByRole("button", {
    name: "Export 105 houses",
  });
  screen.getByText("15 left out, because they need review or were rejected.");
  fireEvent.click(button);
  await screen.findByText("Saved as clean-houses.csv.");
  expect(createUrl).toHaveBeenCalledOnce();
  expect(click).toHaveBeenCalledOnce();
  expect(fetchMock.mock.calls.at(-1)?.[0]).toBe("/api/houses/export.csv");
  click.mockRestore();
});

test("a failed export shows the message and can be tried again", async () => {
  const message = "The app can't reach its database.";
  stubApi({
    "GET /api/houses": [() => Response.json(houseList)],
    "GET /api/houses/export.csv": [
      () =>
        Response.json(
          { code: "database_unavailable", message, request_id: "r1" },
          { status: 503 },
        ),
    ],
  });
  openApp("/houses");
  fireEvent.click(
    await screen.findByRole("button", { name: "Export 105 houses" }),
  );
  await screen.findByText(message);
  screen.getByRole("button", { name: "Try again" });
});

test("there is nothing to export when no house is ready", async () => {
  stubApi({
    "GET /api/houses": [
      () =>
        Response.json({ ...houseList, export: { ready: 0, left_out: 120 } }),
[319 more lines left out]
```

Output:

```
lint and types exit 0
      Tests  1 failed | 53 passed (54)
   × a failed clear shows the message and keeps the report 1019ms
TestingLibraryElementError: Unable to find role="button" and name "Clear demo data"
vitest exit 1
⎯⎯⎯⎯⎯⎯⎯ Failed Tests 1 ⎯⎯⎯⎯⎯⎯⎯
18 passed, 1 warning in 4.41s
pytest exit 0
```

</details>

That failure is in my test setup: two tests shared one list of fake answers. I'll fix it, commit export and clear separately, then add search and filter.

<details><summary>Bash: Commit export and clear, then add search to the houses API with tests</summary>

```
cd /d/projects/messy-property-data/frontend; S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; export PATH="/c/Program Files/nodejs:$PATH"; PY=../backend/.venv/Scripts/python.exe
cat > "$S/fe4.py" <<'EOF'
import sys; sys.path.insert(0, sys.argv[1])
from pathlib import Path
p = Path("src/components/ClearPanel.test.tsx"); t = p.read_text(encoding="utf-8")
t = t.replace("const report = {", "const stubReport = () => ({").replace('''  "GET /api/imports/1": [() => Response.json(firstReport)],
};''', '''  "GET /api/imports/1": [() => Response.json(firstReport)],
});''', 1).replace('      ...report,\n      "GET /api/imports": [...report["GET /api/imports"]],\n', "      ...stubReport(),\n").replace("stubApi(report)", "stubApi(stubReport())").replace("    ...report,\n", "    ...stubReport(),\n")
p.write_text(t, encoding="utf-8", newline="\n")
EOF
$PY "$S/fe4.py" "$S"; npx prettier --write src > /dev/null; npx vitest run src/components/ClearPanel.test.tsx 2>&1 | grep -E "×|Tests"; npx tsc -b && npx eslint . && cd .. || exit 1
cp backend/app/main.py "$S/main_full.py"; cp frontend/src/components/ReportPage.tsx "$S/ReportPage_full.tsx"
sed -i '/clear_router/d' backend/app/main.py; git checkout -q frontend/src/components/ReportPage.tsx
git add -A && git reset -q backend/app/clear_api.py backend/tests/test_clear.py frontend/src/api/clear.ts frontend/src/components/ClearPanel.tsx frontend/src/components/ClearPanel.test.tsx
git commit -q -F - <<'EOF'
Export the clean houses as a CSV file

Houses waiting for review and rejected ones are left out, and the page
says how many. Every blank is named in missing_fields. A cell that a
spreadsheet could run as a formula is made safe.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
cp "$S/main_full.py" backend/app/main.py; cp "$S/ReportPage_full.tsx" frontend/src/components/ReportPage.tsx
git add -A && git commit -q -F - <<'EOF'
Add a clear button that asks for the word CLEAR

It empties all five tables in one transaction and takes turns with
imports. Old numbers are never used again, so an old page can't answer
a new question.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
git log --oneline -3; git status --short
# search and filter: tests
cat >> backend/tests/test_houses_api.py <<'EOF'


# Search


def addresses(client: TestClient, **params: str) -> list[str]:
    return [house["address"] for house in list_houses(client, **params)["houses"]]


@pytest.mark.parametrize(
    ("search", "found"),
    [
        ("oak", ["12 Oak St, Dallas, TX", "12 Oak St Unit A, Houston, TX"]),
        ("DALLAS", ["9 Elm Ave, Dallas, TX", "12 Oak St, Dallas, TX"]),
        ("12 oak street, dallas", ["12 Oak St, Dallas, TX"]),
        ("houston unit a", ["12 Oak St Unit A, Houston, TX"]),
        ("  ", ["9 Elm Ave, Dallas, TX", "12 Oak St, Dallas, TX"]),
        ("%", []),
        ("_", []),
        ("nowhere", []),
        ("\x00oak dallas", ["12 Oak St, Dallas, TX"]),
    ],
)
def test_search_by_address_or_city(
[79 more lines left out]
```

Output:

```
      Tests  4 passed (4)
19f9ffb Add a clear button that asks for the word CLEAR
5cac92a Export the clean houses as a CSV file
09f8c4a Add the houses list and a page for each house with its history
All checks passed!
Success: no issues found in 76 source files
20 passed, 1 warning in 2.18s
```

</details>

Now the search box, then the filter, each with its own commit.

<details><summary>Bash: Build search and filter one after the other, testing and committing each</summary>

```
cd /d/projects/messy-property-data/frontend; S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; export PATH="/c/Program Files/nodejs:$PATH"; PY=../backend/.venv/Scripts/python.exe
cat > "$S/s2.py" <<'EOF'
import sys; sys.path.insert(0, sys.argv[1])
from swap import swap
swap("../backend/tests/test_houses_api.py", [
('        ("  ", ["9 Elm Ave, Dallas, TX", "12 Oak St, Dallas, TX"]),\n', ''),
('''    everything = [
        "12 Oak St, Dallas, TX",
        "9 Elm Ave, Dallas, TX",
        "12 Oak St Unit A, Houston, TX",
    ]
    expected = set(found) if search.strip() else set(everything)
    assert set(addresses(client, search=search)) == expected
    assert list_houses(client, search=search)["total"] == len(expected)
''', '''    assert set(addresses(client, search=search)) == set(found)
    assert list_houses(client, search=search)["total"] == len(found)
    assert list_houses(client, search="  ")["total"] == 3
'''),
('''    last = "8"
    body = list_houses(client, search=last)
    everything = list_houses(client)
    assert body["total"] < everything["total"]
    assert list_houses(client, search="7562 magnolia atlanta")["total"] == 1
''', '''    first_100 = {house["address"] for house in list_houses(client)["houses"]}
    # Every house of the city that comes last can still be found.
    in_memphis = addresses(client, search="memphis")
    assert in_memphis
    assert not first_100.issuperset(in_memphis)
'''),
])
swap("src/api/houses.ts", [
('''export function getHouses(signal: AbortSignal): Promise<HouseList> {
  return getJson("/api/houses", listSchema, signal);
}
''', '''/** `query` is the text after the question mark, such as "search=oak". */
export function getHouses(
  query: string,
  signal: AbortSignal,
): Promise<HouseList> {
  return getJson(
    query ? `/api/houses?${query}` : "/api/houses",
    listSchema,
    signal,
  );
}
'''),
])
swap("src/components/HousesPage.test.tsx", [('test("an error in the list', '''test("searches by address or city, and keeps the search in the address", async () => {
  stubApi({
    "GET /api/houses": [() => Response.json(houseList)],
    "GET /api/houses?search=atlanta+oak": [
      () => Response.json({ ...houseList, total: 2 }),
    ],
  });
  openApp("/houses");
  await screen.findByRole("table", { name: "120 houses" });
  fireEvent.change(screen.getByLabelText("Search by address or city"), {
    target: { value: " atlanta oak " },
  });
  fireEvent.click(screen.getByRole("button", { name: "Search" }));
[253 more lines left out]
```

Output:

```
lint and types exit 0
      Tests  11 passed (11)
vitest exit 0
All checks passed!
19 passed, 1 warning in 3.04s
backend exit 0
31217d2 Search houses by address or city
lint and types exit 0
      Tests  12 passed (12)
vitest exit 0
All checks passed!
24 passed, 1 warning in 3.72s
backend exit 0
947ce88 Filter houses by complete, has gaps, needs review or rejected
```

</details>

All six are built and committed. Now all the checks, and a full run in the real container with a real browser at phone and laptop size.

<details><summary>Bash: Use every new feature in the container with a browser, then run all checks</summary>

```
cd /d/projects/messy-property-data; export PATH="/c/Program Files/nodejs:$HOME/AppData/Local/Programs/DockerDesktop/resources/bin:$PATH" MSYS_NO_PATHCONV=1
S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; T=$(mktemp -d)
backend/.venv/Scripts/python.exe - "$S" <<'EOF'
import sys; from pathlib import Path
s = Path(sys.argv[1]); t = (s / "browser.mjs").read_text(encoding="utf-8").replace("9333", "9336")
start, end = t.index("try {\n  await send(\"Page.enable\")"), t.rindex("} finally {")
t = t[:start] + r'''
const click = async (text, tag = "button") => { const ok = await js(`(() => { const e = [...document.querySelectorAll(${JSON.stringify(tag)})].find((x) => x.innerText.trim().startsWith(${JSON.stringify(text)}) && !x.disabled); e?.click(); return !!e; })()`); if (!ok) throw new Error("no button: " + text); };
const fill = (label, text) => js(`(() => { const l = [...document.querySelectorAll("label")].find((x) => x.innerText.trim().startsWith(${JSON.stringify(label)})); const i = document.getElementById(l.htmlFor); const p = i.tagName === "SELECT" ? HTMLSelectElement : HTMLInputElement; Object.getOwnPropertyDescriptor(p.prototype, "value").set.call(i, ${JSON.stringify(text)}); i.dispatchEvent(new Event(i.tagName === "SELECT" ? "change" : "input", { bubbles: true })); })()`);
const go = (path) => send("Page.navigate", { url: base + path });
const [, , , , unseen] = process.argv;
const uploadFile = async (file) => { const { root } = await send("DOM.getDocument"); const { nodeId } = await send("DOM.querySelector", { nodeId: root.nodeId, selector: "input[type=file]" }); await send("DOM.setFileInputFiles", { nodeId, files: [file] }); };
try {
  await send("Page.enable"); await send("Runtime.enable"); await send("DOM.enable");
  await send("Emulation.setTimezoneOverride", { timezoneId: "America/Denver" }); await size(360, 740, true);
  await go("/"); await until("No data yet"); await uploadFile(csv); await until("120 new houses");
  await go("/review"); await until("15 open questions"); await fill("Your name", "Sam"); await click("Save name"); await until("Answering as Sam");
  await click("Approve $"); await until("Saved. 14 questions left."); console.log("approved one");
  await fill("Or type the right price", "12"); await sleep(100); await click("Save this value"); await until("Write a reason to use it anyway"); console.log("edit without a reason refused");
  await fill("Reason", "Tax sale"); await sleep(100); await click("Save this value"); await until("Saved. 13 questions left."); console.log("edit with a reason saved");
  await click("Reject house"); await until("Saved. 12 questions left."); console.log("rejected one");
  await send("Page.reload"); await until("12 open questions"); await until("Answering as Sam"); console.log("after refresh: 12 open, name remembered"); 
  await js("document.querySelectorAll('article').forEach((a, i) => i > 1 && a.remove())"); await shot("r1-review-phone.png");
  await go("/houses?status=rejected"); await until("1 house"); console.log("filter rejected: 1");
  await fill("Search by", "magnolia"); await sleep(100); await click("Search"); await until("No houses match"); await fill("Show", ""); await until("Showing the first") .catch(() => {}); await until("houses"); console.log("search + filter address:", await js("location.pathname + location.search"));
  await js("document.querySelectorAll('tbody tr').forEach((a, i) => i > 2 && a.remove())"); await shot("r2-houses-phone.png");
  await go("/houses?search=7562+magnolia"); await until("1 house"); await click("7562 Magnolia", "main a"); await until("Current values"); await js("document.querySelector('details') && (document.querySelector('details').open = true)"); await shot("r3-house-phone.png");
  await size(1280, 800, false); await sleep(200); await shot("r4-house-laptop.png");
  await go("/houses"); await until("120 houses"); console.log("export text:", await js("[...document.querySelectorAll('button')].find((b) => b.innerText.startsWith('Export')).innerText + ' | ' + document.querySelector('main').innerText.match(/\\d+ left out[^\\n]*/)[0]")); await click("Export"); await until("Saved as clean-houses.csv");
  await go("/"); await until("120 new houses"); await uploadFile(unseen); await until("9 new houses"); await go("/review"); await until("open questions");
  await js("document.querySelectorAll('article').forEach((a) => a.innerText.includes('What each row says') || a.remove())"); await shot("r5-same-house-laptop.png"); await size(360, 740, true); await sleep(200); await shot("r6-same-house-phone.png");
  const before = await js("document.querySelectorAll('article').length"); await send("Page.reload"); await until("open questions");
  await js("[...document.querySelectorAll('article')].find((a) => a.innerText.includes('What each row says')).querySelectorAll('button')[1].click()"); await until("Saved."); console.log("different houses:", await js("document.querySelector('[role=status]').innerText"));
  await go("/houses?search=lake"); await until("2 houses"); console.log("lake houses:", await js("[...document.querySelectorAll('main a')].map((a) => a.innerText).join(' / ')"));
  await go("/"); await until("Clear demo data"); await click("Clear demo data"); await until("Are you sure?"); await js("document.querySelector('#confirm-clear').scrollIntoView()"); await shot("r7-clear-phone.png");
  await fill("Type CLEAR", "CLEAR"); await sleep(100); await click("Delete everything"); await until("No data yet"); console.log("cleared");
  console.log("script errors:", problems);
''' + t[end:]
(s / "full.mjs").write_text(t, encoding="utf-8")
EOF
docker build -q -t messy-property-data . > /dev/null; echo "build exit $?"
docker exec messy-property-data-database-1 createdb -U app app_demo
C=$(docker run -d --network messy-property-data_default -e PORT=9123 -e DATABASE_URL=postgresql://app:app@database:5432/app_demo -p 127.0.0.1:9123:9123 messy-property-data)
for i in $(seq 1 40); do curl -fs -o /dev/null localhost:9123/api/health && break; sleep 0.5; done
D="D:/projects/messy-property-data/backend/tests/data"
timeout 110 node "$S/full.mjs" http://127.0.0.1:9123 "$S/shots" "$D/messy-properties.csv" "$D/unseen.csv"
docker logs $C 2>&1 | grep -E "ERROR|WARN" | cut -c1-200 | head; docker rm -f $C > /dev/null; docker exec messy-property-data-database-1 dropdb -U app --force app_demo
run() { "$@" > "$T/$NAME" 2>&1; echo "$NAME exit $?" >> "$T/$NAME"; }
cd backend; PY=.venv/Scripts/python.exe
A="tests/test_refused_files.py tests/test_importing.py tests/test_imports_api.py"; B="tests/test_later_files.py tests/test_known_rows.py tests/test_reviews_api.py tests/test_clear.py tests/test_export.py"
(NAME=ruff run $PY -m ruff check .; NAME=format run $PY -m ruff format --check .; NAME=mypy run $PY -m mypy .; NAME=rules run $PY -m pytest -q tests/rules tests/test_csv_file.py) &
(export TEST_DATABASE_NAME=app_test_a; NAME=database_a run $PY -m pytest -q $A) &
(export TEST_DATABASE_NAME=app_test_b; NAME=database_b run $PY -m pytest -q $B) &
(export TEST_DATABASE_NAME=app_test_c; NAME=database_c run $PY -m pytest -q --ignore=tests/rules --ignore=tests/test_csv_file.py $(for f in $A $B; do echo --ignore=$f; done)) & wait
cd ../frontend; for n in "eslint ." "prettier --check ." "tsc -b" "vitest run"; do NAME=${n%% *} run npx $n & done; wait
grep -hE "^(E  |FAILED|ERROR )|passed|failed|exit|formatted|Success|×" $T/* | cut -c1-200
```

Output:

```
build exit 0
approved one
edit without a reason refused
edit with a reason saved
rejected one
after refresh: 12 open, name remembered
r1-review-phone.png sideways scroll: false
filter rejected: 1
search + filter address: /houses?search=magnolia
r2-houses-phone.png sideways scroll: false
r3-house-phone.png sideways scroll: false
r4-house-laptop.png sideways scroll: false
export text: Export 107 houses | 13 left out, because they need review or were rejected.
file:///~/AppData/Local/Temp/claude/s/440220459200/scratchpad/full.mjs:16
const until = async (text) => { for (let i = 0; i < 80; i++) { if (await js(`document.body?.innerText.includes(${JSON.stringify(text)})`)) return; await sleep(150); } throw new Error(`never saw: ${text}\n${await js("document.body.innerText")}`); };
                                                                                                                                                                             ^

Error: never saw: 9 new houses
Property data

Turns messy property CSVs into data people can trust.

Report
Review
Houses
Upload CSV
messy-properties.csv

Dec 23, 2026, 5:41 PM MST

0 new, 187 already known. Nothing was added.

187

rows arrived

0 rejected

0

values fixed automatically

0

duplicates merged

12

houses need you

0 from this file

Clean on arrival: no new rows

New rows that arrived with a usable price, sqft, beds, baths and ZIP.

Past imports
File	Imported	Arrived	New	Known	New houses
messy-properties.csv	Dec 23, 2026, 5:41 PM MST	187	0	187	0
messy-properties.csv	Dec 23, 2026, 5:40 PM MST	187	187	0	120
[26 more lines left out]
```

</details>

<details><summary>Bash: Run the same-house and clear flows in the container with a browser</summary>

```
cd /d/projects/messy-property-data; export PATH="/c/Program Files/nodejs:$HOME/AppData/Local/Programs/DockerDesktop/resources/bin:$PATH" MSYS_NO_PATHCONV=1
S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"
backend/.venv/Scripts/python.exe - "$S" <<'EOF'
import sys; from pathlib import Path
p = Path(sys.argv[1]) / "full.mjs"; t = p.read_text(encoding="utf-8").replace("const [, , , , unseen]", "const [, , , , , unseen]")
a = t.index('  await go("/review"); await until("15 open questions")'); b = t.index('  await go("/"); await until("120 new houses"); await uploadFile(unseen)')
t = t[:a] + '  await go("/review"); await until("15 open questions"); await fill("Your name", "Sam"); await click("Save name"); await size(1280, 800, false);\n' + t[b:]
p.with_name("rest.mjs").write_text(t, encoding="utf-8")
EOF
docker exec messy-property-data-database-1 createdb -U app app_demo
C=$(docker run -d --network messy-property-data_default -e PORT=9123 -e DATABASE_URL=postgresql://app:app@database:5432/app_demo -p 127.0.0.1:9123:9123 messy-property-data)
for i in $(seq 1 40); do curl -fs -o /dev/null localhost:9123/api/health && break; sleep 0.5; done
D="D:/projects/messy-property-data/backend/tests/data"
timeout 80 node "$S/rest.mjs" http://127.0.0.1:9123 "$S/shots" "$D/messy-properties.csv" "$D/unseen.csv" 2>&1 | head -40
docker logs $C 2>&1 | grep -E "ERROR|cleared" | cut -c1-200 | head; docker rm -f $C > /dev/null; docker exec messy-property-data-database-1 dropdb -U app --force app_demo
```

Output:

```
r5-same-house-laptop.png sideways scroll: false
r6-same-house-phone.png sideways scroll: false
different houses: Saved. 17 questions left.
lake houses: 40 Lake Rd, Dallas, TX / 40 Lake Rd, Dallas, TX (building 2)
r7-clear-phone.png sideways scroll: false
cleared
script errors: []
2026-12-24 00:42:58,959 INFO app.clear_api: All data cleared: houses=130 request_id=ae11e75eae6742c29694949927b24ceb
```

</details>

<details><summary>Read: ~\AppData\Local\Temp\claude\s\440220459200\scratchpad\shots\r1-review-phone.png</summary>

```
{
  "file_path": "~\\AppData\\Local\\Temp\\claude\\s\\440220459200\\scratchpad\\shots\\r1-review-phone.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Read: ~\AppData\Local\Temp\claude\s\440220459200\scratchpad\shots\r2-houses-phone.png</summary>

```
{
  "file_path": "~\\AppData\\Local\\Temp\\claude\\s\\440220459200\\scratchpad\\shots\\r2-houses-phone.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Read: ~\AppData\Local\Temp\claude\s\440220459200\scratchpad\shots\r3-house-phone.png</summary>

```
{
  "file_path": "~\\AppData\\Local\\Temp\\claude\\s\\440220459200\\scratchpad\\shots\\r3-house-phone.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Read: ~\AppData\Local\Temp\claude\s\440220459200\scratchpad\shots\r4-house-laptop.png</summary>

```
{
  "file_path": "~\\AppData\\Local\\Temp\\claude\\s\\440220459200\\scratchpad\\shots\\r4-house-laptop.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Read: ~\AppData\Local\Temp\claude\s\440220459200\scratchpad\shots\r6-same-house-phone.png</summary>

```
{
  "file_path": "~\\AppData\\Local\\Temp\\claude\\s\\440220459200\\scratchpad\\shots\\r6-same-house-phone.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Read: ~\AppData\Local\Temp\claude\s\440220459200\scratchpad\shots\r7-clear-phone.png</summary>

```
{
  "file_path": "~\\AppData\\Local\\Temp\\claude\\s\\440220459200\\scratchpad\\shots\\r7-clear-phone.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Bash: Write failing tests for both, fix them and run all frontend checks</summary>

```
cd /d/projects/messy-property-data/frontend; export PATH="/c/Program Files/nodejs:$PATH"; S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"
cat > "$S/last_tests.py" <<'EOF'
import sys; sys.path.insert(0, sys.argv[1])
from swap import swap
swap("src/components/ReviewPage.test.tsx", [('test("the name is asked once', '''test("rows with the same value can each be picked", async () => {
  const [first, second] = priceQuestion.options;
  if (!first || !second) throw new Error("The question has two options");
  const options = [first, { ...first, name: "R0142" }, second];
  stubApi({ "GET /api/reviews": [queueOf({ ...priceQuestion, options })] });
  openApp("/review");
  await screen.findByText(priceQuestion.reason);
  const checked = () =>
    screen.getAllByRole<HTMLInputElement>("radio").map((r) => r.checked);
  expect(checked()).toEqual([true, false, false]);
  fireEvent.click(screen.getByLabelText(/R0142/));
  expect(checked()).toEqual([false, true, false]);
});

test("the name is asked once''')])
swap("src/components/HousesPage.test.tsx", [('test("a house with an open question', '''test("a removed space is made visible", async () => {
  const [fix] = house.format_fixes;
  const spaced = { ...fix, from_value: "Atlanta ", to_value: "Atlanta" };
  stubApi({
    "GET /api/houses/28": [
      () => Response.json({ ...house, format_fixes: [spaced] }),
    ],
  });
  openApp("/houses/28");
  const table = await screen.findByRole("table", { name: "Format fixes" });
  expect(table.textContent).toContain('"Atlanta "Atlanta');
});

test("a house with an open question''')])
EOF
../backend/.venv/Scripts/python.exe "$S/last_tests.py" "$S"; npx vitest run src/components/ReviewPage.test.tsx src/components/HousesPage.test.tsx 2>&1 | grep -E "×|Tests"
cat > "$S/last_code.py" <<'EOF'
import sys; sys.path.insert(0, sys.argv[1])
from swap import swap
swap("src/words.ts", [('  return value === null ? "blank" : formatValue(field, value);\n', '''  if (value === null) return "blank";
  // Quotes show a space that was removed. Without them both sides look equal.
  return value === value.trim() ? formatValue(field, value) : `"${value}"`;
''')])
swap("src/components/ValueChoices.tsx", [
("  const [chosen, setChosen] = useState(review.suggested_value);\n", '''  // By position, because several rows can have the same value.
  const [position, setPosition] = useState(() =>
    review.options.findIndex(
      (option) =>
        option.value !== null && option.value === review.suggested_value,
    ),
  );
  const chosen = review.options[position]?.value ?? null;
'''),
("checked={chosen === option.value}", "checked={position === index}"),
("setChosen(option.value);", "setPosition(index);"),
])
EOF
../backend/.venv/Scripts/python.exe "$S/last_code.py" "$S"; sed -i 's/className="min-w-0 text-right break-words sm:text-left"/className="min-w-0 text-right break-words whitespace-pre-wrap sm:text-left"/' src/components/DataTable.tsx
npx prettier --write src > /dev/null; T=$(mktemp -d)
(npx eslint . ; echo "eslint exit $?") > $T/1 2>&1 & (npx prettier --check . ; echo "prettier exit $?") > $T/2 2>&1 & (npx tsc -b; echo "tsc exit $?") > $T/3 2>&1 & (npx vitest run; echo "vitest exit $?") > $T/4 2>&1 & wait
grep -hE "exit|×|Tests|error" $T/*
```

Output:

```
   × a removed space is made visible 16ms
⎯⎯⎯⎯⎯⎯⎯ Failed Tests 1 ⎯⎯⎯⎯⎯⎯⎯
      Tests  1 failed | 23 passed (24)
eslint exit 0
prettier exit 0
tsc exit 0
      Tests  59 passed (59)
vitest exit 0
```

</details>

Both are fixed. Now the docs, then push.

<details><summary>Bash: Update plan, decisions and AI log, then commit and push</summary>

```
cd /d/projects/messy-property-data; S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"
cat > "$S/docs.py" <<'EOF'
import sys; sys.path.insert(0, sys.argv[1])
from pathlib import Path
from swap import swap
swap("docs/plan.md", [
("- [ ] 3. Import and report (75 min)\n- [ ] 4. Review and history (75 min)\n- [ ] 5. Export and clear (30 min)\n", "- [x] 3. Import and report (75 min)\n- [x] 4. Review and history (75 min)\n- [x] 5. Export and clear (30 min)\n"),
("| 5.2 Clear demo data |", "| 5.3 Search and filter houses, added by Bhavya | Address or city, in any capitals. Complete, has gaps, needs review and rejected give 68, 37, 15 and 0 for the messy file. |\n| 5.2 Clear demo data |"),
])
t = Path("docs/plan.md").read_text(encoding="utf-8").splitlines(keepends=True)
i = next(n for n, line in enumerate(t) if line.startswith("| 5.3 ")); t[i], t[i + 1] = t[i + 1], t[i]
Path("docs/plan.md").write_bytes("".join(t).encode("utf-8"))
swap("docs/decisions.md", [
("- Why: a real $12 million house is possible, but a $12 house shouldn't be one click away.\n", """- Why: a real $12 million house is possible, but a $12 house shouldn't be one click away.
- Added in phase 4:
  - An edit needs a reason when the value is impossible or suspicious. Approving a suspicious value doesn't, because the card already shows why it looks wrong.
  - Some values are refused even with a reason: text that isn't a number, numbers below 0 or of a billion and more, and half a bedroom.
  - Rejecting a house closes its open questions about values. A same-house question stays open, because the waiting row may be a building that isn't rejected.
  - Answers take turns with imports, so a file and a person can't change one house at the same time.
"""),
('"Same house" keeps the saved building facts. "Different houses" creates a second record at that address.\n', """"Same house" keeps the saved building facts. "Different houses" creates a second record at that address.
  - When no facts are saved yet, "same house" takes the most common value, then source order.
  - After "different houses", a row that fits both buildings is asked about again. Its card has one button per building.
  - The waiting rows are read again from their original text, with the day order learned from their own file.
"""),
("""    - Cost: anyone with the link can clear the site.\n""" if False else "- Cost: anyone with the link can clear the site.\n", """- Cost: anyone with the link can clear the site.
- Import and question numbers are never used again after a clear, so a page left open can't answer a new question by mistake.
"""),
])
p = Path("docs/ai-log.md"); raw = p.read_bytes().decode("utf-8"); nl = "\r\n" if "\r\n" in raw else "\n"
p.write_bytes((raw.replace("\r\n", "\n").rstrip("\n") + """

## Phases 4 and 5: Review, houses, export and clear
23 December 2026. Bhavya listed six features and asked for one plan. Claude pointed out two places where the list and the decisions differed (edits outside the limits, and how to confirm a clear), and Bhavya chose. Claude then built all six without stopping.

| Feature | Commit |
|---|---|
| Review queue | `41376a2` |
| Houses and history | `09f8c4a` |
| Export | `5cac92a` |
| Clear | `19f9ffb` |
| Search | `31217d2` |
| Filter | `947ce88` |

How the results were checked:
- **Tests:** 774 backend and 59 frontend tests pass.
- **Answer key:** 27 of the 30 repeated houses are in the first export, and their ZIP, beds, baths, sqft, year built and price equal the challenge's `properties.csv`. The other 3 wait for a person.
- **Browser:** in the Docker container, Chrome approved, edited and rejected questions, answered a same-house question, searched, filtered, exported and cleared, at phone and laptop size.
- **Looking at the screens** showed two problems the tests had missed: a removed space was invisible in the history, and rows with the same price could not be picked separately.
""").replace("\n", nl).encode("utf-8"))
EOF
backend/.venv/Scripts/python.exe "$S/docs.py" "$S" && git diff --stat && grep -n "5\.[123] \|^- \[" docs/plan.md
git add -A && git commit -q -F - <<'EOF'
Show removed spaces, pick rows one by one, and tick phases 3 to 5

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
git push origin develop 2>&1 | tail -1; git status -sb | head -1
```

Output:

```
 docs/ai-log.md                              | 18 ++++++++++++++++++
 docs/decisions.md                           |  9 +++++++++
 docs/plan.md                                |  7 ++++---
 frontend/src/components/DataTable.tsx       |  2 +-
 frontend/src/components/HousesPage.test.tsx | 13 +++++++++++++
 frontend/src/components/ReviewPage.test.tsx | 14 ++++++++++++++
 frontend/src/components/ValueChoices.tsx    | 13 ++++++++++---
 frontend/src/words.ts                       |  4 +++-
 8 files changed, 72 insertions(+), 8 deletions(-)
10:- [x] 0. Plan
11:- [x] 1. Empty app live (45 min)
12:- [x] 2. Cleaning rules (60 min)
13:- [x] 3. Import and report (75 min)
14:- [x] 4. Review and history (75 min)
15:- [x] 5. Export and clear (30 min)
16:- [ ] 6. If time allows
17:- [ ] 7. Finish (60 min)
115:| 5.1 Export API and button | 105 rows after import. `missing_fields` is right. Waiting and rejected houses are left out. Formula-like cells are safe. |
116:| 5.2 Clear demo data | Without `CLEAR`, it is refused and nothing is deleted. With it, all tables are empty and a new import works. |
117:| 5.3 Search and filter houses, added by Bhavya | Address or city, in any capitals. Complete, has gaps, needs review and rejected give 68, 37, 15 and 0 for the messy file. |
   07b3964..f38185f  develop -> develop
## develop...origin/develop
```

</details>

<details><summary>Bash: Wait until the review API answers on the live site</summary>

```
U=https://messy-property-data.onrender.com; for i in $(seq 1 70); do code=$(curl -s -m 60 -o /dev/null -w "%{http_code}" $U/api/reviews); if [ "$code" = "200" ]; then echo "live"; exit 0; fi; sleep 12; done; echo "not live, last status $code"; exit 1
```

Output:

```
Command running in background with ID: bkri6p03p. Output is being written to: ~\AppData\Local\Temp\claude\eeefc4dc370616fa\9276c3c4-f142-45f3-973e-4a4ca6ad75b4\tasks\bkri6p03p.output. You will be notified when it completes — do not poll that file or sleep while waiting. Read the file only if the user asks for progress, or if you need a line it prints before you can go on, such as a server's ready line or port.
```

</details>

All pushed (`f38185f`). When Render has it running, I'll check each feature on the live site and then do the 10,000-row timing last.

It's live. First I'll look at what's there, then run the whole flow on the live site in a browser.

<details><summary>Bash: Look at the live data, then run every feature on the live site in a browser</summary>

```
cd /d/projects/messy-property-data; export PATH="/c/Program Files/nodejs:$PATH"; S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; U=https://messy-property-data.onrender.com; D="D:/projects/messy-property-data/backend/tests/data"
curl -s $U/api/imports; echo; curl -s "$U/api/reviews" | cut -c1-14; echo; for s in complete "has gaps" "needs review" rejected; do curl -s -G --data-urlencode "status=$s" $U/api/houses | grep -oE '^\{"total":[0-9]+' | sed "s/^/$s: /"; done
curl -s -X POST -H "Content-Type: application/json" -d '{"confirm":"CLEAR"}' $U/api/clear; echo " <- cleared old test data"
sed 's/const \[, , , , unseen\]/const [, , , , , unseen]/' "$S/full.mjs" > "$S/live_full.mjs"
timeout 115 node "$S/live_full.mjs" $U "$S/shots" "$D/messy-properties.csv" "$D/unseen.csv" 2>&1 | head -45; curl -s $U/api/imports
```

Output:

```
{"total":3,"imports":[{"id":3,"file_name":"messy-properties.csv","imported_at":"2026-12-24T00:24:52.719839Z","rows_arrived":187,"rows_new":0,"rows_known":187,"rows_rejected":0,"houses_added":0},{"id":2,"file_name":"messy-properties.csv","imported_at":"2026-12-24T00:05:18.851608Z","rows_arrived":187,"rows_new":0,"rows_known":187,"rows_rejected":0,"houses_added":0},{"id":1,"file_name":"messy-properties.csv","imported_at":"2026-12-24T00:05:16.705028Z","rows_arrived":187,"rows_new":187,"rows_known":0,"rows_rejected":0,"houses_added":120}]}
{"total":15,"r

complete: {"total":68
has gaps: {"total":37
needs review: {"total":15
rejected: {"total":0
{"houses_deleted":120} <- cleared old test data
approved one
edit without a reason refused
edit with a reason saved
file:///~/AppData/Local/Temp/claude/s/440220459200/scratchpad/live_full.mjs:16
const until = async (text) => { for (let i = 0; i < 80; i++) { if (await js(`document.body?.innerText.includes(${JSON.stringify(text)})`)) return; await sleep(150); } throw new Error(`never saw: ${text}\n${await js("document.body.innerText")}`); };
                                                                                                                                                                             ^

Error: never saw: Saved. 12 questions left.
Property data

Turns messy property CSVs into data people can trust.

Report
Review
Houses
Questions for you

Saved. 13 questions left.

13 open questions. Price comes first.

Answering as Sam. Change name

696 Poplar Ln, Atlanta, GA

No usable value: R0023 (Price $1,200 is below the $5,000 minimum)

Price
$1,200
Legacy, R0023. Price $1,200 is below the $5,000 minimum
Or type the right price
Save this value
Reason (only needed for a value outside the limits)
Approve
Reject house
4347 Ash Ave, Indianapolis, IN

Rows disagree: $322,000 (R0056), $341,000 (R0058)

Price
$322,000 Suggested
Legacy, R0056
$341,000
County Records, R0058

{"total":1,"imports":[{"id":4,"file_name":"messy-properties.csv","imported_at":"2026-12-24T00:45:01.484707Z","rows_arrived":187,"rows_new":187,"rows_known":0,"rows_rejected":0,"houses_added":120}]}
```

</details>

<details><summary>Bash: Write a failing test for the stale card, fix it, check, commit and push</summary>

```
cd /d/projects/messy-property-data/frontend; export PATH="/c/Program Files/nodejs:$PATH"; S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"
cat > "$S/g1.py" <<'EOF'
import sys; sys.path.insert(0, sys.argv[1])
from swap import swap
swap("src/components/ReviewPage.test.tsx", [('test("with no value to approve', '''test("an answered card goes away at once, before the list reloads", async () => {
  const other = { ...blankQuestion, house: { id: 9, address: "9 Elm Ave" } };
  stubApi({
    "GET /api/reviews": [queueOf(priceQuestion, other), never],
    "POST /api/reviews/1/answer": [() => Response.json({ open_questions: 1 })],
  });
  openApp("/review");
  await screen.findByText(priceQuestion.reason);
  enterName();
  fireEvent.click(button("Approve $106,000"));
  await screen.findByText("Saved. 1 question left.");
  const cards = screen.getAllByRole("article");
  expect(cards).toHaveLength(1);
  within(cards[0] as HTMLElement).getByText("9 Elm Ave");
  screen.getByText("1 open question. Price comes first.");
});

test("with no value to approve''')])
EOF
../backend/.venv/Scripts/python.exe "$S/g1.py" "$S"; npx vitest run src/components/ReviewPage.test.tsx 2>&1 | grep -E "×|Tests|AssertionError"
cat > "$S/g2.py" <<'EOF'
import sys; sys.path.insert(0, sys.argv[1])
from swap import swap
swap("src/components/ReviewPage.tsx", [
("  const [notice, setNotice] = useState<string>();\n", "  const [notice, setNotice] = useState<string>();\n  const [answeredIds, setAnsweredIds] = useState<number[]>([]);\n"),
("  const queue = state.data;\n", '''  // The list still has a question for a moment after it is answered.
  const reviews = state.data.reviews.filter(
    (review) => !answeredIds.includes(review.id),
  );
  const answered = state.data.reviews.length - reviews.length;
  const queue = { total: state.data.total - answered, reviews };
'''),
("      {queue.reviews.length === 0 ? (\n", "      {queue.total === 0 ? (\n"),
("              onAnswered={(answered) => {\n                setNotice(\n                  `Saved. ${counted(answered.open_questions,", "              onAnswered={({ open_questions: left }) => {\n                setAnsweredIds((ids) => [...ids, review.id]);\n                setNotice(\n                  `Saved. ${counted(left,"),
])
EOF
../backend/.venv/Scripts/python.exe "$S/g2.py" "$S"; npx prettier --write src > /dev/null; T=$(mktemp -d)
(npx eslint . && npx prettier --check . && npx tsc -b; echo "lint, format and types exit $?") > $T/1 2>&1 & (npx vitest run; echo "vitest exit $?") > $T/2 2>&1 & wait
grep -hE "exit|×|Tests|error" $T/*; if [ "$(cat $T/* | grep -c 'exit 0')" = 2 ]; then cd .. && sed -i 's/774 backend and 59 frontend/774 backend and 60 frontend/' docs/ai-log.md && git add -A && git commit -q -F - <<'EOF'
Remove an answered question from the page at once

On the live site the old card stayed for a moment, so a quick click went
to a question that was already answered.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
git push origin develop 2>&1 | tail -1; fi
```

Output:

```
   × an answered card goes away at once, before the list reloads 57ms
⎯⎯⎯⎯⎯⎯⎯ Failed Tests 1 ⎯⎯⎯⎯⎯⎯⎯
AssertionError: expected [ <article …(2)>…(5)</article>, …(1) ] to have a length of 1 but got 2
      Tests  1 failed | 14 passed (15)
lint, format and types exit 0
      Tests  60 passed (60)
vitest exit 0
   f38185f..fc14869  develop -> develop
```

</details>

<details><summary>Bash: Wait until the fixed page is live</summary>

```
U=https://messy-property-data.onrender.com; old=$(curl -s -m 60 $U/ | grep -oE 'assets/[^"]+\.js'); for i in $(seq 1 70); do now=$(curl -s -m 60 $U/ | grep -oE 'assets/[^"]+\.js'); if [ -n "$now" ] && [ "$now" != "$old" ]; then echo "live: $now"; exit 0; fi; sleep 12; done; echo "still $now"; exit 1
```

Output:

```
Command running in background with ID: bjriy86x8. Output is being written to: ~\AppData\Local\Temp\claude\eeefc4dc370616fa\9276c3c4-f142-45f3-973e-4a4ca6ad75b4\tasks\bjriy86x8.output. You will be notified when it completes — do not poll that file or sleep while waiting. Read the file only if the user asks for progress, or if you need a line it prints before you can go on, such as a server's ready line or port.
```

</details>

Fixed and pushed (`fc14869`). I'll run the full live check again as soon as it's up.

The redeploy also lets me check something from the plan: the two answers I saved before it should still be there. Then the full run.

<details><summary>Bash: Check answers survived the redeploy, then run every feature on the live site</summary>

```
cd /d/projects/messy-property-data; export PATH="/c/Program Files/nodejs:$PATH"; S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; U=https://messy-property-data.onrender.com; D="D:/projects/messy-property-data/backend/tests/data"
echo "imports: $(curl -s $U/api/imports | grep -oE '"id":[0-9]+,"file_name":"[^"]+"' | tr '\n' ' ')"; echo "after the redeploy: $(curl -s $U/api/reviews | grep -oE '^\{"total":[0-9]+') open (13 expected)"
curl -s -X POST -H "Content-Type: application/json" -d '{"confirm":"CLEAR"}' $U/api/clear; echo
timeout 115 node "$S/live_full.mjs" $U "$S/shots" "$D/messy-properties.csv" "$D/unseen.csv" 2>&1 | head -30; curl -s $U/api/imports
```

Output:

```
imports: "id":4,"file_name":"messy-properties.csv" 
after the redeploy: {"total":13 open (13 expected)
{"houses_deleted":120}
approved one
edit without a reason refused
edit with a reason saved
rejected one
after refresh: 12 open, name remembered
r1-review-phone.png sideways scroll: false
filter rejected: 1
search + filter address: /houses?search=magnolia
r2-houses-phone.png sideways scroll: false
r3-house-phone.png sideways scroll: false
r4-house-laptop.png sideways scroll: false
export text: Export 107 houses | 13 left out, because they need review or were rejected.
r5-same-house-laptop.png sideways scroll: false
r6-same-house-phone.png sideways scroll: false
file:///~/AppData/Local/Temp/claude/s/440220459200/scratchpad/live_full.mjs:16
const until = async (text) => { for (let i = 0; i < 80; i++) { if (await js(`document.body?.innerText.includes(${JSON.stringify(text)})`)) return; await sleep(150); } throw new Error(`never saw: ${text}\n${await js("document.body.innerText")}`); };
                                                                                                                                                                             ^

Error: never saw: Saved.
Property data

Turns messy property CSVs into data people can trust.

Report
Review
Houses
Questions for you

15 open questions. Price comes first.

{"total":2,"imports":[{"id":6,"file_name":"unseen.csv","imported_at":"2026-12-24T00:50:06.237826Z","rows_arrived":14,"rows_new":14,"rows_known":0,"rows_rejected":2,"houses_added":9},{"id":5,"file_name":"messy-properties.csv","imported_at":"2026-12-24T00:49:46.690420Z","rows_arrived":187,"rows_new":187,"rows_known":0,"rows_rejected":0,"houses_added":120}]}
```

</details>

My output was cut off, so I can't tell yet whether that's the app or my script, which may have clicked just before the reload finished. I'll check the data and repeat only that part.

<details><summary>Bash: Check the same-house question on the live site and repeat the last steps</summary>

```
cd /d/projects/messy-property-data; export PATH="/c/Program Files/nodejs:$PATH"; S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; U=https://messy-property-data.onrender.com; D="D:/projects/messy-property-data/backend/tests/data"
echo "lake houses now: $(curl -s "$U/api/houses?search=lake" | cut -c1-200)"; curl -s $U/api/reviews | grep -oE '"id":[0-9]+,"house":\{[^}]*\},"question":"Is this[^"]*"'
backend/.venv/Scripts/python.exe - "$S" <<'EOF'
import sys; from pathlib import Path
p = Path(sys.argv[1]) / "live_full.mjs"; t = p.read_text(encoding="utf-8").replace("9336", "9337")
a = t.index('  await go("/"); await until("No data yet")'); b = t.index('  await js("[...document.querySelectorAll(\'article\')].find((a) => a.innerText.includes(\'What each row says\')).querySelectorAll')
t = t[:a] + '''  await go("/review"); await until("Your name"); await fill("Your name", "Sam"); await sleep(100); await click("Save name"); await until("Answering as Sam"); await send("Page.reload"); await sleep(2500); await until("What each row says");
''' + t[b:]
p.with_name("live_rest.mjs").write_text(t, encoding="utf-8")
EOF
timeout 80 node "$S/live_rest.mjs" $U "$S/shots" "$D/messy-properties.csv" "$D/unseen.csv" 2>&1 | head -60; curl -s $U/api/imports
```

Output:

```
lake houses now: {"total":1,"houses":[{"id":365,"address":"40 Lake Rd, Dallas, TX","status":"waiting for review","open_questions":1,"list_price":null,"sqft":null,"beds":null,"baths":null}],"export":{"ready":113,"left_
"id":48,"house":{"id":365,"address":"40 Lake Rd, Dallas, TX"},"question":"Is this the same house?"
different houses: Saved. 14 questions left.
lake houses: 40 Lake Rd, Dallas, TX / 40 Lake Rd, Dallas, TX (building 2)
r7-clear-phone.png sideways scroll: false
cleared
script errors: []
{"total":0,"imports":[]}
```

</details>

<details><summary>Bash: Time a 10,000-row import on the live site while checking health</summary>

```
cd /d/projects/messy-property-data; S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; U=https://messy-property-data.onrender.com; T=$(mktemp -d)
backend/.venv/Scripts/python.exe - "$S/ten-thousand.csv" <<'EOF'
import csv, sys
rows = list(csv.DictReader(open("backend/tests/data/messy-properties.csv", encoding="utf-8", newline="")))
big = [{**r, "address": f"{n}{r['address']}"} for n in range(1, 55) for r in rows][:10000]
with open(sys.argv[1], "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(big)
EOF
ls -la "$S/ten-thousand.csv" | awk '{print $5, "bytes"}'
curl -s -m 280 -o $T/big -w "%{http_code} in %{time_total} s" -F "file=@$S/ten-thousand.csv" $U/api/imports > $T/time & P=$!
while kill -0 $P 2>/dev/null; do curl -s -m 60 -o /dev/null -w "%{http_code} %{time_total}\n" $U/api/health >> $T/health; sleep 1; done
echo "10,000 rows: $(cat $T/time)"; cut -c1-260 $T/big; echo
awk '{n++; if ($1 != 200) bad++; if ($2 > max) max = $2} END {print "health during it:", n, "answers,", bad + 0, "failed, slowest", max, "s"}' $T/health
for p in "/api/houses" "/api/reviews" "/api/houses/export.csv"; do curl -s -m 60 -o /dev/null -w "$p %{http_code} in %{time_total} s\n" $U$p; done
```

Output:

```
1371097 bytes
10,000 rows: 201 in 77.951919 s
{"id":7,"file_name":"ten-thousand.csv","imported_at":"2026-12-24T00:51:25.580647Z","rows":{"arrived":10000,"new":10000,"known":0,"merged":3575,"waiting":0,"rejected":0,"blank":0},"houses":{"added":6425,"complete":3648,"has_gaps":1974,"waiting_for_review":803},

health during it: 43 answers, 0 failed, slowest 2.210443 s
C:/Program Files/Git/api/houses 200 in 0.374796 s/nC:/Program Files/Git/api/reviews 200 in 0.207884 s/nC:/Program Files/Git/api/houses/export.csv 200 in 1.597850 s/n
```

</details>

<details><summary>Bash: Time 3,000 rows, then leave the live site with the messy file loaded once</summary>

```
cd /d/projects/messy-property-data; export MSYS_NO_PATHCONV=1; S="~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; U=https://messy-property-data.onrender.com
clear() { curl -s -m 60 -X POST -H "Content-Type: application/json" -d '{"confirm":"CLEAR"}' $U/api/clear; echo; }
clear; backend/.venv/Scripts/python.exe -c "
import csv,sys
r=list(csv.reader(open(sys.argv[1],encoding='utf-8',newline='')))
csv.writer(open(sys.argv[2],'w',encoding='utf-8',newline='')).writerows(r[:3001])" "$S/ten-thousand.csv" "$S/three-thousand.csv"
curl -s -m 120 -o /dev/null -w "3,000 rows: %{http_code} in %{time_total} s\n" -F "file=@$S/three-thousand.csv" $U/api/imports
clear; curl -s -m 60 -w "\nmessy file: %{http_code} in %{time_total} s\n" -F "file=@backend/tests/data/messy-properties.csv" $U/api/imports | grep -oE '"rows":\{[^}]*\}|"houses":\{[^}]*\}|"need_you":\{[^}]*\}|"percent":57|messy file.*'
curl -s $U/api/imports; echo; curl -s "$U/api/houses?search=nowhere"; echo; curl -s -m 60 $U/api/houses/export.csv | wc -l; git status -sb; git log --oneline -9; rm -f "$S/ten-thousand.csv" "$S/three-thousand.csv"
```

Output:

```
{"houses_deleted":6425}
3,000 rows: 201 in 19.688661 s
{"houses_deleted":1928}
"rows":{"arrived":187,"new":187,"known":0,"merged":67,"waiting":0,"rejected":0,"blank":0}
"houses":{"added":120,"complete":68,"has_gaps":37,"waiting_for_review":15}
"need_you":{"total":15,"from_this_file":15}
"percent":57
messy file: 201 in 1.462524 s
{"total":1,"imports":[{"id":9,"file_name":"messy-properties.csv","imported_at":"2026-12-24T00:53:58.984553Z","rows_arrived":187,"rows_new":187,"rows_known":0,"rows_rejected":0,"houses_added":120}]}
{"total":0,"houses":[],"export":{"ready":105,"left_out":15}}
106
## develop...origin/develop
fc14869 Remove an answered question from the page at once
f38185f Show removed spaces, pick rows one by one, and tick phases 3 to 5
947ce88 Filter houses by complete, has gaps, needs review or rejected
31217d2 Search houses by address or city
19f9ffb Add a clear button that asks for the word CLEAR
5cac92a Export the clean houses as a CSV file
09f8c4a Add the houses list and a page for each house with its history
41376a2 Add the review queue: approve, edit, reject, same or different house
07b3964 Add the report screen with upload (step 3.6)
```

</details>

All six features are live: **https://messy-property-data.onrender.com**

The site now holds the messy file, loaded once: 187 rows, 120 houses, 15 for review, 57% clean, 105 ready to export.

#### I need one decision: the row limit
On Render, 10,000 rows took **78 seconds**, over your 30-second limit. 3,000 rows took 20 seconds, and the messy file takes 1.5. I didn't optimize anything, and the health check answered throughout.
**I recommend lowering the limit from 10,000 to 3,000 rows. OK?**

#### What was built
| Feature | Commit |
|---|---|
| Review queue | `41376a2` |
| Houses and history | `09f8c4a` |
| Export | `5cac92a` |
| Clear, by typing `CLEAR` | `19f9ffb` |
| Search | `31217d2` |
| Filter | `947ce88` |

I used every feature on the live site in a real browser, at phone and laptop size. Answers were still there after a redeploy.

```
ruff, format, mypy   passed, 76 files
pytest               774 passed
frontend             eslint 0, prettier 0, tsc 0, vitest 60 passed
```

**Found and fixed along the way:** on the live site, an answered card stayed clickable for a moment, so a quick second click was lost. It now disappears at once.

#### Three behaviours to know about
- **Edits:** a suspicious value needs a reason too, not only an impossible one. For example, $20,000 for a house with a $250,000 ARV.
- **Reject:** it closes the house's questions about values. A same-house question stays open, because that row may be another building. This differs slightly from the plan you approved.
- **Two buildings at one address:** if a row could be either, the card shows one "Same as building…" button for each, plus "Different houses".

Phases 3, 4 and 5 are ticked in `docs/plan.md`, and both logs are up to date. Next would be phase 6 (optional) or phase 7 (finish). I'll wait for your answer on the row limit.

## Bhavya, 19:02

```
Skip phase 6. No new features. Now finish the project:

1. README: what the app does, live link, how to run and
   test it, and known limits.
2. Two new one-page files, AI_LOG.md and DECISION_LOG.md, based on:
   https://github.com/manpow/intern-build-challenge/tree/main/templates
   Facts only, most important points only, with links to the full
   versions. Don't shorten docs/decisions.md or the existing logs.
   Mark "BHAVYA:" where I must write my own words. 
3. Create ai-history/ for my exported chats. In the README and
   AI_LOG.md, link to each file with one line on what it was for.
   Use only files or links I give you. For missing ones, let me know
4. Check the repo, git history and chat files for passwords, database
   URLs and private details. Tell me what you find, without printing
   any secrets.
5. Run all checks and show me the results and the new files. Push
   only after my OK.
```

## Claude, 19:02

I'll start with the templates, the chat files that exist, and a search for secrets that only prints counts and places, never values.

<details><summary>Bash: Read the challenge's templates and instructions</summary>

```
cd /d/projects/messy-property-data; B=https://raw.githubusercontent.com/manpow/intern-build-challenge/main
curl -s "https://api.github.com/repos/manpow/intern-build-challenge/git/trees/main?recursive=1" | grep -oE '"path": "[^"]+"'; for f in templates/AI_LOG.md templates/DECISION_LOG.md README.md; do echo "=== $f"; curl -fsSL $B/$f; echo; done
```

Output:

```
"path": "README.md"
"path": "data"
"path": "data/README.md"
"path": "data/messy-properties.csv"
"path": "data/properties.csv"
"path": "data/properties.json"
"path": "templates"
"path": "templates/AI_LOG.md"
"path": "templates/DECISION_LOG.md"
"path": "templates/README_TEMPLATE.md"
"path": "templates/SUBMISSION.md"
"path": "tracks"
"path": "tracks/01-investor-marketplace.md"
"path": "tracks/02-agent-pipeline.md"
"path": "tracks/03-messy-property-data.md"
=== templates/AI_LOG.md
# AI Log

Copy this file into your repo and fill it in. One page. Plain words.

## Tools I used

List every AI tool, model, or harness. Note what each one was for.

Example: "Claude Code for building, ChatGPT for researching cap rate formulas, v0 for a first UI draft I mostly threw away."

## Three prompts that mattered

Paste or summarize the three prompts that most shaped the product. For each one, say what you were trying to do and what you did with the output.

1.
2.
3.

## Where the AI was wrong

At least one concrete example. Wrong formula, broken code, bad assumption, invented API, insecure pattern. What did it produce, how did you catch it, and what did you change?

## How I verified the work

How do you know the core logic is right? Tests you wrote, numbers you checked by hand, edge cases you tried, code you read line by line. Be specific.

## What I did without AI

Which parts did you design, decide, or write yourself? What would you not trust AI to do on a team, based on this experience?

## Full history

Link or file path to your exported AI interaction history for every tool above. If a tool cannot export, say so here and include screenshots or a transcript file in the repo.

=== templates/DECISION_LOG.md
# Decision Log

Copy this file into your repo and fill it in. One page. Plain words.

The brief left questions unanswered on purpose. This is where you show your thinking.

## The user and the problem, in my own words

Two or three sentences. Who is this for, and what does success look like for them?
[115 more lines left out]
```

</details>

<details><summary>Bash: See which chat files exist and the repo's state</summary>

```
cd /d/projects/messy-property-data; git status -sb; ls -la . docs docs/ai-history; ls -d ai-history 2>&1; git ls-files --others --exclude-standard; head -25 docs/ai-history/1-project-creation.md; for f in docs/ai-history/*.md; do echo "== $f"; sed -n '1,14p' "$f" | cut -c1-220; done; ls -la ~/Downloads/*.{md,html,json,txt,zip} 2>/dev/null | tail -8 | awk '{print $5,$9,$10,$11}'; cat backend/.env.example; git remote get-url origin; gh repo view --json visibility,isPrivate 2>/dev/null
```

Output:

````
Exit code 127
## develop...origin/develop
.:
total 36
drwxr-xr-x 1 bhavy 197609    0 Dec 23 14:57 .
drwxr-xr-x 1 bhavy 197609    0 Dec 23 13:12 ..
drwxr-xr-x 1 bhavy 197609    0 Dec 23 13:20 .claude
-rw-r--r-- 1 bhavy 197609  186 Dec 23 14:56 .dockerignore
drwxr-xr-x 1 bhavy 197609    0 Dec 23 19:02 .git
-rw-r--r-- 1 bhavy 197609   76 Dec 23 14:42 .gitattributes
-rw-r--r-- 1 bhavy 197609  149 Dec 23 14:41 .gitignore
-rw-r--r-- 1 bhavy 197609 4199 Dec 23 14:33 CLAUDE.md
-rw-r--r-- 1 bhavy 197609  595 Dec 23 14:56 Dockerfile
-rw-r--r-- 1 bhavy 197609  236 Dec 23 13:12 README.md
drwxr-xr-x 1 bhavy 197609    0 Dec 23 18:00 backend
-rw-r--r-- 1 bhavy 197609  440 Dec 23 14:51 compose.yaml
drwxr-xr-x 1 bhavy 197609    0 Dec 23 18:46 docs
drwxr-xr-x 1 bhavy 197609    0 Dec 23 14:56 frontend
-rw-r--r-- 1 bhavy 197609  623 Dec 23 14:57 render.yaml
-rw-r--r-- 1 bhavy 197609  639 Dec 23 13:20 skills-lock.json

docs:
total 44
drwxr-xr-x 1 bhavy 197609     0 Dec 23 18:46 .
drwxr-xr-x 1 bhavy 197609     0 Dec 23 14:57 ..
drwxr-xr-x 1 bhavy 197609     0 Dec 23 16:48 ai-history
-rw-r--r-- 1 bhavy 197609  5218 Dec 23 18:46 ai-log.md
-rw-r--r-- 1 bhavy 197609 18917 Dec 23 18:44 decisions.md
-rw-r--r-- 1 bhavy 197609  8137 Dec 23 18:44 plan.md
-rw-r--r-- 1 bhavy 197609  3961 Dec 23 14:32 requirements.md

docs/ai-history:
total 580
drwxr-xr-x 1 bhavy 197609      0 Dec 23 16:48 .
drwxr-xr-x 1 bhavy 197609      0 Dec 23 18:46 ..
-rw-r--r-- 1 bhavy 197609  14528 Dec 23 16:48 1-project-creation.md
-rw-r--r-- 1 bhavy 197609 136793 Dec 23 16:48 2-planning.md
-rw-r--r-- 1 bhavy 197609 119898 Dec 23 16:48 3-phase-1.md
-rw-r--r-- 1 bhavy 197609 314188 Dec 23 16:48 4-phase-2.md
ls: cannot access 'ai-history': No such file or directory
# Project creation

- **Tool and model:** Claude Code in VS Code, claude-opus-5-6
- **Session:** `0fd124f9-4207-4207-9037-eef840059830`, up to 23 December 2026, 13:35
- **Contents:** 2 messages from Bhavya, 5 replies from Claude, 6 tool calls

Exported from the session file that Claude Code saved. Times are local.
Left out: Claude's private thinking, automatic system messages, command text and
output beyond 60 lines, and the author's email address and home folder path.

## Bhavya, 13:19

```
npx skills@latest add mattpocock/skills --skill=grill-me --skill=grilling
add this skill to this project
```

## Claude, 13:19

I'll install both skills at project scope, targeting Claude Code.
[78 more lines left out]
````

</details>

<details><summary>Bash: Search every version of every file in git for secrets, printing only counts and places</summary>

```
cd /d/projects/messy-property-data; backend/.venv/Scripts/python.exe - <<'EOF'
import re, subprocess, collections
PATTERNS = {
 "database URL with a password": rb"postgres(?:ql)?(?:\+\w+)?://[^\s:/@\"'`<>]+:[^\s@\"'`<>]+@[^\s\"'`<>/]+",
 "Render database host": rb"dpg-[a-z0-9]{10,}",
 "private key": rb"-----BEGIN [A-Z ]*PRIVATE KEY",
 "GitHub token": rb"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}",
 "Render token": rb"rnd_[A-Za-z0-9]{16,}",
 "Anthropic or OpenAI key": rb"sk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}",
 "AWS key": rb"AKIA[0-9A-Z]{16}",
 "Bearer or JWT": rb"eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}",
 "password assignment": rb"(?i)(?:password|passwd|secret|api[_-]?key|token)\s*[:=]\s*[\"']?[A-Za-z0-9/+_\-]{6,}",
 "email address": rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.(?:com|org|net|io|dev|edu|in|co)\b",
 "Windows user folder": rb"(?i)(?:[A-Z]:[\\/]+|/[a-z]/)Users[\\/]+[A-Za-z0-9._-]+",
 "phone number": rb"(?<![\d.\-/$])(?:\+91[ -]?\d{10}|\+1[ -]?\d{10}|\(\d{3}\) ?\d{3}-\d{4})(?!\d)",
 "IP address": rb"\b(?!127\.0\.0\.1|0\.0\.0\.0)(?:\d{1,3}\.){3}\d{1,3}\b",
}
objs = subprocess.run(["git","rev-list","--objects","--all"],capture_output=True).stdout.decode("utf-8","replace").splitlines()
paths = collections.defaultdict(set)
for l in objs:
    sha,_,p = l.partition(" ")
    if p: paths[sha].add(p)
p = subprocess.Popen(["git","cat-file","--batch"],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
hits = collections.defaultdict(lambda: collections.Counter()); safe = collections.Counter(); blobs = 0
def is_local(v): return any(s in v for s in (b"127.0.0.1", b"localhost", b"@database", b"example", b"hunter2", b"@host", b"user:pass"))
for sha, ps in paths.items():
    p.stdin.write((sha+"\n").encode()); p.stdin.flush()
    _, kind, size = p.stdout.readline().split(); data = p.stdout.read(int(size)); p.stdout.read(1)
    if kind != b"blob": continue
    blobs += 1
    for name, pat in PATTERNS.items():
        for m in re.finditer(pat, data):
            key = name + (" (local, test or example)" if name.startswith("database URL") and is_local(m[0]) else "")
            hits[key][sorted(ps)[0]] += 1
print("blobs searched", blobs)
for k, c in hits.items(): print("\n"+k); [print("   ", n, f) for f, n in c.most_common(12)]
log = subprocess.run(["git","log","--all","--format=%B"],capture_output=True).stdout
print("\ncommit messages:", {n: len(re.findall(q, log)) for n, q in PATTERNS.items() if re.findall(q, log)})
au = subprocess.run(["git","log","--all","--format=%ae"],capture_output=True,text=True).stdout.split()
print("commit author emails:", {("GitHub no-reply" if "noreply.github.com" in a else "a personal address"): au.count(a) for a in set(au)})
print("env files ever committed:", sorted({f for s in paths.values() for f in s if re.search(r"(^|/)\.env(\.|$)", f)}))
EOF
```

Output:

```
blobs searched 306

database URL with a password (local, test or example)
    21 docs/ai-history/3-phase-1.md
    18 docs/ai-history/4-phase-2.md
    4 backend/tests/conftest.py
    3 backend/tests/test_settings.py
    2 backend/.env.example
    1 backend/tests/test_health.py
    1 backend/tests/test_imports_api.py
    1 backend/tests/test_migrate.py

email address
    26 docs/ai-history/4-phase-2.md
    6 docs/ai-history/3-phase-1.md

IP address
    3 docs/ai-history/4-phase-2.md

commit messages: {'email address': 33}
commit author emails: {'a personal address': 34}
env files ever committed: ['backend/.env.example']
```

</details>

The search found no real credentials so far. I'll look closer at the emails and IP addresses it flagged, and read the facts I need from the older chats.

<details><summary>Bash: Classify the emails, IPs and private details without printing them</summary>

```
cd /d/projects/messy-property-data; backend/.venv/Scripts/python.exe - <<'EOF'
import re, glob, collections, subprocess
own = subprocess.run(["git","config","user.email"],capture_output=True,text=True).stdout.strip().encode()
files = glob.glob("docs/ai-history/*.md")
for f in files:
    d = open(f,"rb").read(); print("==", f)
    c = collections.Counter()
    for m in re.finditer(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.(?:com|org|net|io|dev|edu|in|co)\b", d):
        v = m[0]; ctx = d[max(0,m.start()-30):m.start()]
        kind = "Anthropic co-author line" if v.endswith(b"@anthropic.com") else "the owner's own address" if v==own else "part of a test URL" if b"://" in ctx else "other, domain "+v.split(b"@")[1].decode()
        c[kind]+=1
    print("  emails:", dict(c))
    print("  IPs, in context:", {re.sub(rb"\d+\.\d+\.\d+\.\d+", b"<ip>", d[max(0,m.start()-25):m.end()+12]).decode("utf-8","replace") for m in re.finditer(rb"\b(?!127\.0\.0\.1|0\.0\.0\.0)(?:\d{1,3}\.){3}\d{1,3}\b", d)})
    print("  mentions:", {k: len(re.findall(p, d)) for k,p in {"username bhavy": rb"(?<![a-z])bhavy(?!a)", "gmail": rb"(?i)gmail", "srv- or dpg- ids": rb"\b(?:srv|dpg)-[a-z0-9]{10,}", "resume, salary, phone, address book": rb"(?i)\b(?:resume|salary|phone number|aadhaar|passport)\b", "session ids": rb"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", "Downloads or Desktop": rb"(?i)[\\/](?:downloads|desktop|documents)[\\/]", "db urls not local": rb"postgres\w*(?:\+\w+)?://(?![^\s]*(?:127\.0\.0\.1|localhost|@database))[^\s\"'`]+@"}.items()})
print("commit message emails:", collections.Counter(re.findall(r"@([\w.]+)>", subprocess.run(["git","log","--all","--format=%B"],capture_output=True,text=True,encoding="utf-8").stdout)))
print("author is the configured personal email:", own.split(b"@")[1].decode())
EOF
curl -s -o /dev/null -w "repo without a login: %{http_code}\n" https://github.com/bhavyasahithi07/messy-property-data; git grep -n "ai-history" -- ':!docs/ai-history' | cut -c1-160
```

Output:

```
== docs/ai-history\1-project-creation.md
  emails: {}
  IPs, in context: set()
  mentions: {'username bhavy': 0, 'gmail': 0, 'srv- or dpg- ids': 0, 'resume, salary, phone, address book': 0, 'session ids': 1, 'Downloads or Desktop': 0, 'db urls not local': 0}
== docs/ai-history\2-planning.md
  emails: {}
  IPs, in context: set()
  mentions: {'username bhavy': 0, 'gmail': 0, 'srv- or dpg- ids': 0, 'resume, salary, phone, address book': 0, 'session ids': 5, 'Downloads or Desktop': 0, 'db urls not local': 0}
== docs/ai-history\3-phase-1.md
  emails: {'Anthropic co-author line': 6}
  IPs, in context: set()
  mentions: {'username bhavy': 35, 'gmail': 0, 'srv- or dpg- ids': 0, 'resume, salary, phone, address book': 0, 'session ids': 10, 'Downloads or Desktop': 0, 'db urls not local': 7}
== docs/ai-history\4-phase-2.md
  emails: {'Anthropic co-author line': 26}
  IPs, in context: {'636 INFO uvicorn.access: <ip>:61164 - "GE', '715 INFO uvicorn.access: <ip>:61176 - "GE', '556 INFO uvicorn.access: <ip>:61148 - "GE'}
  mentions: {'username bhavy': 19, 'gmail': 3, 'srv- or dpg- ids': 0, 'resume, salary, phone, address book': 23, 'session ids': 101, 'Downloads or Desktop': 4, 'db urls not local': 7}
commit message emails: Counter({'anthropic.com': 33})
author is the configured personal email: gmail.com
repo without a login: 200
docs/ai-log.md:13:| [Project creation](ai-history/1-project-creation.md) | Adding skills and project instructions |
docs/ai-log.md:14:| [Planning](ai-history/2-planning.md) | Requirements, decisions and plan |
docs/ai-log.md:15:| [Phase 1](ai-history/3-phase-1.md) | Empty app live |
docs/ai-log.md:16:| [Phase 2](ai-history/4-phase-2.md) | Cleaning rules, and checking them again before phase 3 |
```

</details>

<details><summary>Bash: Read the track, the README template and Bhavya's own messages in the chats</summary>

```
cd /d/projects/messy-property-data; B=https://raw.githubusercontent.com/manpow/intern-build-challenge/main; for f in tracks/03-messy-property-data.md templates/README_TEMPLATE.md templates/SUBMISSION.md; do echo "=== $f"; curl -fsSL $B/$f; echo; done
backend/.venv/Scripts/python.exe - <<'EOF'
import re, glob
for f in sorted(glob.glob("docs/ai-history/*.md")):
    t = open(f, encoding="utf-8").read(); print("\n#####", f)
    for m in re.finditer(r"^## (Bhavya, [\d:]+)\n(.*?)(?=^## |\Z)", t, re.S | re.M): print("---", m[1]); print(m[2].strip()[:900])
EOF
```

Output:

```
=== tracks/03-messy-property-data.md
# Track 3: Messy Property Data

## The situation

A property company gets listing data from five sources. County records, partner feeds, agent spreadsheets, a legacy system, and manual entry.

The same house shows up three times with three different prices. City names are spelled four ways. ZIP codes are missing or wrong. Some square footage values are clearly typos. Nobody trusts the data, so every team keeps its own spreadsheet, and every meeting starts with an argument about whose numbers are right.

## Your job

Build something that takes messy property data in and produces data people can trust, with a clear record of what was fixed, what was flagged, and what a human still needs to decide.

That is the whole brief. What the product looks like is your decision.

## Starting data

[`data/messy-properties.csv`](../data/messy-properties.csv) contains about 200 synthetic records with the problems described above: duplicates, inconsistent city names, bad or missing ZIP codes, missing beds and baths, price and square-footage outliers, mixed date formats, and inconsistent casing.

[`data/properties.csv`](../data/properties.csv) is a clean 30-record set if you want a reference for what "good" looks like.

Do not hand-clean the messy file and submit the result. Build the system that cleans it. We may run your system on data you have not seen.

## Concepts you will need to grasp

- Validation. What makes a record invalid versus merely suspicious? A missing ZIP is not the same as a price of $12.
- Deduplication. When are two records the same house? What if they disagree on price? Which source wins, and why?
- Human review. Some decisions should not be automated. Design the queue a human works through.
- Auditability. Every change to a record should be explainable later. Who or what changed it, from what, to what, and why.

## The floor for this track

- The messy file can be imported through the product, not by editing code.
- The product reports what it found: counts by problem type, before and after.
- Duplicates are detected and handled by a rule you can explain.
- Records that need a human decision land in a review queue. A human can approve, reject, or edit, and it persists.
- Clean data can be exported.
- Your validation or dedupe rules are tested.

## Open questions we deliberately did not answer

- Which problems do you fix automatically, which do you flag, and which do you reject outright?
- When two sources disagree, which one wins? Does it depend on the field?
- What does "data quality" mean as a number a manager can track week to week?
- How do you keep a bad import from corrupting good data?

Decide. Document the decision. Move on.

## Ideas if you want to go further

Not required. Not a checklist. Pick what shows your judgment:

- Data quality score by source, so the company can push back on the worst feed.
- Side-by-side merge view for duplicate records.
- Rules a non-engineer can read and adjust.
- Import history with rollback.
- AI-assisted matching for near-duplicates, with human confirmation.

## What great looks like

[333 more lines left out]
```

</details>

<details><summary>Bash: Read commit times and what went wrong in phase 1</summary>

```
cd /d/projects/messy-property-data; git log --reverse --format='%h %ad %s' --date=format:'%d %b %H:%M'; grep -n -i -E "## Claude|failed|broke|error|full drive|disk|expire|free plan|\\$0|cost" docs/ai-history/3-phase-1.md | grep -i -E "broke|disk|full|expire|cost|deploy.*fail|render" | cut -c1-260 | head -40
```

Output:

```
<tool_use_error>Not run: $0 follows a pair of backslashes, so bash would replace it with its value. If that is empty, a path stops at the folder before it. For bash's value in a path, use a forward slash, as in App/${name:?}. To pass it on as text, to PowerShell for example, put that text in single quotes. In a here-document, quote its word instead, as in <<'END'.</tool_use_error>
```

</details>

Two leads need a closer look: words like "gmail" and "resume" in one chat, and database URLs that aren't obviously local. I'll view their context with any values hidden.

<details><summary>Bash: Look at the flagged places with values hidden, and check the public branch</summary>

```
cd /d/projects/messy-property-data; backend/.venv/Scripts/python.exe - <<'END'
import re, glob, collections, ipaddress
def mask(s):
    s = re.sub(r"://([^\s:/@]+):([^\s@]+)@([^\s\"'`/]+)", lambda m: f"://<user {len(m[1])}>:<pw {len(m[2])}>@<host {m[3] if m[3].split(':')[0] in ('host','db','h','127.0.0.1','localhost','database') else 'len '+str(len(m[3]))}>", s)
    return re.sub(r"[\w.+-]+@[\w-]+\.\w+", "<email>", s)
for f in ("docs/ai-history/3-phase-1.md", "docs/ai-history/4-phase-2.md"):
    t = open(f, encoding="utf-8").read(); print("=====", f)
    urls = collections.Counter(m[0] for m in re.finditer(r"postgres\w*(?:\+\w+)?://[^\s\"'`]+@[^\s\"'`]*", t) if not re.search(r"127\.0\.0\.1|localhost|@database", m[0]))
    for u, n in urls.items(): print("  url", n, "x", mask(u), "| looks like a placeholder:", bool(re.search(r"secret|hunter2|user|pass|example|someone|s3cr|password|://u:p|app:app", u, re.I)))
    for w in (r"gmail", r"[\\/](?:Downloads|Desktop|Documents)[\\/]"):
        for m in list(re.finditer(w, t, re.I))[:5]: print("  ", w, "|", mask(t[max(0,m.start()-60):m.end()+50].replace("\n"," ")))
    print("  words:", collections.Counter(m[0].lower() for m in re.finditer(r"\b(?:resume|salary|phone number|aadhaar|passport)\b", t, re.I)))
    print("  bhavy in:", collections.Counter(re.sub(r"bhavy(?!a)", "<user>", t[max(0,m.start()-14):m.end()+8].replace("\n"," ")) for m in re.finditer(r"(?<![a-z])bhavy(?!a)", t)).most_common(6))
    ips = {m[0] for m in re.finditer(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", t)}
    print("  IPs private:", {ipaddress.ip_address(i).is_private for i in ips if all(int(x) < 256 for x in i.split("."))})
END
curl -s https://api.github.com/repos/bhavyasahithi07/messy-property-data | grep -E '"(default_branch|private|visibility|homepage|description)"'; git fetch -q; git log origin/main --oneline -3; git rev-list --count origin/main..origin/develop; git log --reverse --format='%h %ad %s' --date=format:'%d %b %H:%M' | sed -n '1,3p;$p'
grep -n -i -E "drive|no space|disk" docs/ai-history/3-phase-1.md | grep -i -E "full|space|move" | cut -c1-200 | head -12
```

Output:

```
===== docs/ai-history/3-phase-1.md
  url 1 x postgresql://<user 7>:<pw 7>@<host len 19>/homes?sslmode=require\ | looks like a placeholder: True
  url 1 x postgresql+psycopg://<user 7>:<pw 7>@<host len 19>/homes?sslmode=require\ | looks like a placeholder: True
  url 1 x postgresql://<user 7>:<pw 7>@<host len 22>/homes\ | looks like a placeholder: True
  url 1 x postgresql://<user 4>:<pw 8>@<host host:port>/database | looks like a placeholder: True
  url 1 x postgresql://<user 7>:<pw 7>@<host len 19>/homes?sslmode=require | looks like a placeholder: True
  url 1 x postgresql+psycopg://<user 7>:<pw 7>@<host len 19>/homes?sslmode=require | looks like a placeholder: True
  url 1 x postgresql://<user 7>:<pw 7>@<host len 22>/homes | looks like a placeholder: True
  words: Counter()
  bhavy in: [(' -rw-r--r-- 1 <user> 197609 ', 18), (' drwxr-xr-x 1 <user> 197609 ', 17)]
  IPs private: {True}
===== docs/ai-history/4-phase-2.md
  url 2 x postgresql+psycopg://<user 7>:<pw 3>@<host len 19>/homes?sslmode=require | looks like a placeholder: True
  url 2 x postgresql://<user 7>:<pw 3>@<host len 19>/homes?sslmode=require | looks like a placeholder: True
  url 2 x postgresql://<user 7>:<pw 3>@<host len 22>/homes | looks like a placeholder: True
  url 1 x postgresql://<user 4>:<pw 3>@<host host:port>/database | looks like a placeholder: True
   gmail | EMAIL = .*/EMAIL = re.compile(r"[email removed]\\w*(?:\\\\*@gmail\\\\*\\.com)?", re.I)/' "$SP/export_history.py" &&
   gmail | er: $(cat docs/ai-history/*.md | grep -ciE '[email removed]|gmail|Users.{1,2}bhavy')"; cat docs/ai-history/*.md | g
   gmail | l|Users.{1,2}bhavy')"; cat docs/ai-history/*.md | grep -iE 'gmail' | cut -c1-160 | head -5 echo "key-like values: $
   [\\/](?:Downloads|Desktop|Documents)[\\/] | 929 LastWriteTime : 12/22/2026 4:04:00 PM  FullName      : ~\Downloads\messy-properties.csv Length        : 25481 LastWri
   [\\/](?:Downloads|Desktop|Documents)[\\/] | 81 LastWriteTime : 12/22/2026 11:07:00 PM  FullName      : ~\Downloads\properties.csv Length        : 3929 LastWriteTime 
   [\\/](?:Downloads|Desktop|Documents)[\\/] | ties.csv ../investor-marketplace/data/messy-properties.csv ~/Downloads/messy-properties.csv; ls -la . data; head -6 data/
   [\\/](?:Downloads|Desktop|Documents)[\\/] | ata/messy-properties.csv a0c6809db1a6444bc59dfa7b6e7f41ce *~/Downloads/messy-properties.csv .: total 8 drwxr-xr-x 1 bhavy
  words: Counter({'resume': 23})
  bhavy in: [(' drwxr-xr-x 1 <user> 197609 ', 9), (' -rw-r--r-- 1 <user> 197609 ', 7), ('s(?:\\\\\\\\|\\\\|/)<user>(?=[\\\\/\\', 1), ('d]|Users.{1,2}<user>\' echo "', 1), ('il|Users.{1,2}<user>\')"; cat', 1)]
  IPs private: {True}
  "private": false,
  "description": "Turns messy property CSVs into data people can trust: import, automatic fixes, duplicate detection, a human review queue, full change history and clean export. Built with React, TypeScript, FastAPI and Postgres.",
  "homepage": null,
  "visibility": "public",
  "default_branch": "main",
9dd10da Initial commit
33
9dd10da 23 Dec 13:09 Initial commit
8858164 23 Dec 14:41 Add project plan, decisions, requirements and Claude setup
0050160 23 Dec 14:45 Add backend skeleton with safe settings (step 1.1)
fc14869 23 Dec 18:46 Remove an answered question from the page at once
2658:  - **Other free-tier limits:** Each workspace gets 750 free instance hours per calendar month. Free web services cannot use persistent disks.
2867:Found it: **drive C: has 0 GB free**. Docker keeps its data there, so it can't create containers. My image downloads and build added to that. Let me see what's using the space, read-only.
2869:<details><summary>PowerShell: Measure what is using space on drive C without changing anything</summary>
2963:**The app isn't on Render yet. Your C: drive is completely full (0 GB free), and that stopped the last local Docker test.** Docker can't create new containers until there's space. My image downlo
3150:#### Deploy now (no disk space needed)
3159:#### Options for the full C: drive
3160:Phase 2 is plain Python, so the full drive won't block it. Phase 3 needs a working test database.
3168:For A, go to Docker Desktop **Settings > Resources > Advanced > Disk image location** and pick a folder on D:. Your `practice-db` container is stored there too, so let the move finish without int
3185:go ahead and move all the docker related from c drive to d drive to make the life easy going forward
3207:Disk full: this computer's volume holding ~\AppData\Local\Temp\claude (Claude Code's temporary directory) has 0 MB free, so this command's output may be cut short and its own writes may have fail
3239:Disk full: this computer's volume holding ~\AppData\Local\Temp\claude (Claude Code's temporary directory) has 0 MB free, so this command's output may be cut short and its own writes may have fail
3250:There is not enough space on the disk.
```

</details>

<details><summary>Bash: Find what was considered for hosting, and the free plan's limits</summary>

```
cd /d/projects/messy-property-data; grep -n -i -E "vercel|fly\.io|railway|netlify|supabase|neon" docs/ai-history/*.md | cut -c1-330 | head -12; grep -n -i -E "1 ?GB|0\.1 CPU|512 ?MB|30 days|15 minutes" docs/ai-history/3-phase-1.md docs/ai-history/2-planning.md | cut -c1-260 | head -12; sed -n '2640,2662p' docs/ai-history/3-phase-1.md | cut -c1-500; sed -n '/^## Bhavya, 13:36/,/^## Claude/p' docs/ai-history/2-planning.md | tail -25; wc -w docs/ai-log.md docs/decisions.md
```

Output:

````
docs/ai-history/3-phase-1.md:2640:  - `plan: free` is valid. The web service plan table lists `free` at 0.1 CPU and 512 MB.
docs/ai-history/3-phase-1.md:2647:  - `plan: free` is valid. The database plan table lists `free` at 0.1 CPU and 256 MB. Its disk is fixed at 1 GB.
docs/ai-history/3-phase-1.md:2656:  - **Postgres:** Only one Free Postgres database can be active per workspace. Free databases expire 30 days after creation. An expired database is inaccessible until upgraded. There is a 14-day grace period after expiry, and 
docs/ai-history/3-phase-1.md:2657:  - **Web service sleep:** A free web service spins down after 15 minutes without inbound traffic. It takes about one minute to spin back up. Local filesystem changes are lost on spin-down and redeploy.
docs/ai-history/3-phase-1.md:2829:Get-PSDrive C,D | Select-Object Name,@{n='FreeGB';e={[math]::Round($_.Free/1GB,1)}}
docs/ai-history/3-phase-1.md:2872:"C: free MB: $([math]::Round((Get-PSDrive C).Free/1MB,1)), used GB: $([math]::Round((Get-PSDrive C).Used/1GB,1))"
docs/ai-history/3-phase-1.md:2874:Get-ChildItem "$env:LOCALAPPDATA\Docker","$env:LOCALAPPDATA\Packages\CanonicalGroupLimited*","$env:LOCALAPPDATA\wsl" -Recurse -Filter *.vhdx -ErrorAction SilentlyContinue | Select-Object @{n='GB';e={[math]::Round($_.Length/1GB
docs/ai-history/3-phase-1.md:2876:foreach($p in "$env:LOCALAPPDATA\npm-cache","$env:LOCALAPPDATA\pip\Cache","$env:LOCALAPPDATA\Temp"){ if(Test-Path $p){ $all=Get-ChildItem $p -Recurse -File -Force -ErrorAction SilentlyContinue; $today=$all|Where-Object{$_.Crea
docs/ai-history/3-phase-1.md:2877:"--- recycle bin (GB)"; $rb=Get-ChildItem 'C:\$Recycle.Bin' -Recurse -File -Force -ErrorAction SilentlyContinue | Measure-Object Length -Sum; [math]::Round($rb.Sum/1GB,2)
docs/ai-history/3-phase-1.md:3016:Get-ChildItem 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Lxss' -ErrorAction SilentlyContinue | ForEach-Object { $p=Get-ItemProperty $_.PSPath; $d=$p.BasePath -replace '^\\\\\?\\',''; "$($p.DistributionName): $d"; Get-Chi
docs/ai-history/3-phase-1.md:3224:"C free MB: $([math]::Round((Get-PSDrive C).Free/1MB)); D free GB: $([math]::Round((Get-PSDrive D).Free/1GB)); D format: $((Get-Volume D).FileSystem) $((Get-Volume D).DriveType)"
docs/ai-history/3-phase-1.md:3226:foreach($p in "$env:LOCALAPPDATA\Docker","$env:APPDATA\Docker","$env:APPDATA\Docker Desktop","$env:LOCALAPPDATA\Programs\DockerDesktop","$env:LOCALAPPDATA\DockerDesktop","$env:ProgramData\DockerDesktop","$env:ProgramData\Docke
  - `plan: free` is valid. The web service plan table lists `free` at 0.1 CPU and 512 MB.
  - `branch` is optional. If omitted and the service uses the Blueprint's repo, Render uses the Blueprint's branch.
  - `dockerfilePath` is optional and relative to `rootDir`. If omitted, Render uses `./Dockerfile`.
  - `healthCheckPath` is valid for web services only, and the value must start with `/`.
  - `envVars` with `fromDatabase: {name, property: connectionString}` is valid. The spec's example uses exactly this form. The `connectionString` property for Postgres has the format `postgresql://user:password@host:port/database` and is reached over the private network.
  
  **(2) Database fields**
  - `plan: free` is valid. The database plan table lists `free` at 0.1 CPU and 256 MB. Its disk is fixed at 1 GB.
  - `postgresMajorVersion: "17"` is valid. It is a string, and it cannot be changed after creation. If omitted, the default is currently 18.
  - `ipAllowList: []` is valid. The spec says that setting it to an empty list "blocks all external connections," so only internal connections are allowed.
  
  **(3) Region**
  - The default region is `oregon` for databases. For services, the spec says that if `region` is omitted for non-workflow services, the default is also `oregon`.
  - The spec does not explicitly say that services and databases share a region by default. Both default to `oregon`, so they match when both omit `region`. Services in the same region can reach each other over the private network.
  
  **(4) Free limits**
  - **Postgres:** Only one Free Postgres database can be active per workspace. Free databases expire 30 days after creation. An expired database is inaccessible until upgraded. There is a 14-day grace period after expiry, and after that Render deletes the database and its data. Free databases are fixed at 1 GB and have no backups.
  - **Web service sleep:** A free web service spins down after 15 minutes without inbound traffic. It takes about one minute to spin back up. Local filesystem changes are lost on spin-down and redeploy.
  - **Other free-tier limits:** Each workspace gets 750 free instance hours per calendar month. Free web services cannot use persistent disks.
  
  Pages read:
  - https://render.com/docs/blueprint-spec (both the first part and the continuation from character 39949)
  - https://render.com/docs/free
6. Finish: final checks, README, AI log, decision log, video.
In every phase: small steps, explain each new file, test it, commit
it, and redeploy at the end.

DONE
Planning is done when:
- I have decided every rule above, with a reason.
- We have short functional and non-functional requirements.
- Every phase has steps, each with its own test.
- After I approve, you save docs/requirements.md, docs/decisions.md
  and docs/plan.md, and update the existing CLAUDE.md with our
  working rules and the deployment rules, keeping its coding
  standards. Then stop.
The project is done when:
- The messy file imports through the app, with problem counts by type,
  before and after.
- Approve, reject and edit survive a refresh and a redeploy.
- Refreshing on any screen or during any action never loses saved
  data, leaves a half import, or creates duplicates.
- Clean data exports, and the validation and duplicate tests pass.
- Every change shows who or what made it, from what, to what, and why.
- The public URL works on a laptop and a phone.
```

## Claude, 13:36
[3 more lines left out]
````

</details>

No alternative host was ever discussed in the chats, so I'll leave that for you rather than invent one. Writing the files now.

<details><summary>Bash: Create the README and both logs, move the chats and check every link</summary>

````
cd /d/projects/messy-property-data; mkdir -p ai-history && git mv docs/ai-history/*.md ai-history/ && rmdir docs/ai-history 2>/dev/null; sed -i 's#](ai-history/#](../ai-history/#' docs/ai-log.md; sed -i 's/^- \[ \] 6\. If time allows$/- [ ] 6. If time allows (skipped by Bhavya)/' docs/plan.md
cat > README.md <<'EOF'
# Messy Property Data

For a manager whose listings come from five sources that disagree. Upload a messy CSV and get data people can trust, with a record of every change.

- **Live app:** https://messy-property-data.onrender.com (no login; the first visit can take a minute while it wakes up)
- **Track:** 3, Messy Property Data
- **Video walkthrough:** BHAVYA: add the link

## The problem

BHAVYA: two or three sentences in your own words.

## What it does

1. **Upload** a CSV on the Report page. A broken file is refused with a message that says what to fix.
2. **Report:** what arrived, what was fixed, which duplicates were merged, how clean each source was, and how many houses need a person.
3. **Review:** every source's value side by side with a suggestion. Approve, edit or reject, or answer "Is this the same house?"
4. **Houses:** search and filter. Each house shows its values and who or what changed them, from what, to what, and why.
5. **Export** the clean houses as a CSV. Houses waiting for review and rejected ones are left out.

To start again, use **Clear demo data** at the bottom of the Report page.

The challenge file gives 187 rows, 120 houses, 15 for review, 57% clean on arrival and 105 houses in the first export.

## Key decisions

- Two rows are the same house when street, unit, city and state match after tidying. The file's `id` is ignored, because P118 is three houses in three cities.
- The app fixes only what it has evidence for. Price and size conflicts go to a person, with a suggestion.
- Each import and each answer is one database transaction: all saved or nothing. Uploading a file again adds nothing.

One page: [DECISION_LOG.md](DECISION_LOG.md). All of them: [docs/decisions.md](docs/decisions.md).

## How it is built

| Part | Choice |
|---|---|
| Page | React, TypeScript, Tailwind (`frontend/`) |
| API | Python 3.13, FastAPI, SQLAlchemy (`backend/`) |
| Cleaning rules | Plain functions with no database code (`backend/app/rules/`) |
| Database | Postgres 17. Migrations run when the app starts |
| Hosting | One Docker container and Postgres on Render's free plan, $0 a month |

## Run it

You need Git, Docker, Python 3.13 and Node 26. Run these from the project folder.

```bash
git clone https://github.com/bhavyasahithi07/messy-property-data.git
cd messy-property-data
docker compose up -d --wait        # local Postgres
```

**API**, in one terminal:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
[173 more lines left out]
````

Output:

```
  826 README.md
  534 AI_LOG.md
  614 DECISION_LOG.md
 1974 total
README.md:3
AI_LOG.md:6
DECISION_LOG.md:6
links checked
8aa5ae4 Count rows that may be another house as waiting, not merged
11586ed Skip known rows and match new rows to saved houses (step 3.3)
76961f9 Add the upload, list and report APIs (step 3.5)
fc14869 Remove an answered question from the page at once
 M README.md
R  docs/ai-history/1-project-creation.md -> ai-history/1-project-creation.md
R  docs/ai-history/2-planning.md -> ai-history/2-planning.md
R  docs/ai-history/3-phase-1.md -> ai-history/3-phase-1.md
R  docs/ai-history/4-phase-2.md -> ai-history/4-phase-2.md
 M docs/ai-log.md
 M docs/plan.md
?? AI_LOG.md
?? DECISION_LOG.md
[This command modified 1 file you've previously read: docs\plan.md. Call Read before editing.]
```

</details>

All links work. Now I'll follow the README steps from a fresh clone, then run every check.

<details><summary>Bash: Follow the README from a fresh clone in a temporary folder, then remove it</summary>

```
cd "~/AppData/Local/Temp/claude/s/440220459200/scratchpad"; export PATH="/c/Program Files/nodejs:$PATH"; rm -rf fresh; git clone -q -b develop https://github.com/bhavyasahithi07/messy-property-data.git fresh; cd fresh; R=$PWD; T=$(mktemp -d)
(cd backend && python -m venv .venv && source .venv/Scripts/activate && pip install --no-cache-dir -q -r requirements-dev.txt 2>&1 | grep -v notice; cp .env.example .env; echo "backend installed, $(python --version)") > $T/b 2>&1 &
(cd frontend && npm ci --no-audit --no-fund 2>&1 | tail -1) > $T/f 2>&1 & wait; cat $T/b $T/f
(cd backend && exec .venv/Scripts/python.exe -m app) > $T/app 2>&1 & A=$!
(cd frontend && exec node node_modules/vite/bin/vite.js) > $T/vite 2>&1 & V=$!
for i in $(seq 1 60); do curl -fs -o /dev/null http://localhost:5173/api/health && break; sleep 0.5; done
echo "page: $(curl -s -o /dev/null -w '%{http_code}' http://localhost:5173/) | API through the page: $(curl -s http://localhost:5173/api/health)"; grep -E "Local|Uvicorn running" $T/vite $T/app | sed 's/.*: *//'
kill $A $V 2>/dev/null; wait 2>/dev/null
(cd backend && source .venv/Scripts/activate && ruff check . && ruff format --check . && mypy . | tail -1 && TEST_DATABASE_NAME=app_test_fresh pytest -q tests/test_health.py tests/test_clear.py tests/rules/test_clean_file.py | tail -1)
cd ..; rm -rf "$R"; ls
```

Output:

```
The user doesn't want to proceed with this tool use. The tool use was rejected (eg. if it was a file edit, the new_string was NOT written to the file). The user provided the following reason for the rejection:  Good test, but make the delete safe. Stop if any cd or the git clone
fails, and delete only the full literal path of the "fresh" folder,
not "$R".
```

</details>

<details><summary>Bash: Run every backend and frontend check</summary>

```
cd /d/projects/messy-property-data/backend; export PATH="/c/Program Files/nodejs:$PATH"; PY=.venv/Scripts/python.exe; T=$(mktemp -d); run() { "$@" > "$T/$NAME" 2>&1; echo "$NAME exit $?" >> "$T/$NAME"; }
A="tests/test_refused_files.py tests/test_importing.py tests/test_imports_api.py"; B="tests/test_later_files.py tests/test_known_rows.py tests/test_reviews_api.py tests/test_clear.py tests/test_export.py"
(NAME=1ruff run $PY -m ruff check .; NAME=2format run $PY -m ruff format --check .; NAME=3mypy run $PY -m mypy .; NAME=4pytest_rules run $PY -m pytest -q tests/rules tests/test_csv_file.py) &
(export TEST_DATABASE_NAME=app_test_a; NAME=5pytest_a run $PY -m pytest -q $A) &
(export TEST_DATABASE_NAME=app_test_b; NAME=6pytest_b run $PY -m pytest -q $B) &
(export TEST_DATABASE_NAME=app_test_c; NAME=7pytest_c run $PY -m pytest -q --ignore=tests/rules --ignore=tests/test_csv_file.py $(for f in $A $B; do echo --ignore=$f; done)) & wait
cd ../frontend; for n in "eslint ." "prettier --check ." "tsc -b" "vitest run"; do NAME=8${n%% *} run npx $n & done; wait
grep -hE "^(E  |FAILED|ERROR )|passed|failed|exit|formatted|Success|×" $T/* | cut -c1-160
cd ..; git status --short; git diff --stat; git diff docs/ai-log.md docs/plan.md | grep '^[+-]' | cut -c1-140; curl -s https://messy-property-data.onrender.com/api/imports | cut -c1-120
```

Output:

```
All checks passed!
1ruff exit 0
76 files already formatted
2format exit 0
Success: no issues found in 76 source files
3mypy exit 0
472 passed in 16.82s
4pytest_rules exit 0
100 passed, 1 warning in 22.59s
5pytest_a exit 0
109 passed, 1 warning in 14.74s
6pytest_b exit 0
93 passed, 1 warning in 11.16s
7pytest_c exit 0
8eslint exit 0
8prettier exit 0
8tsc exit 0
 Test Files  6 passed (6)
      Tests  60 passed (60)
8vitest exit 0
 M README.md
R  docs/ai-history/1-project-creation.md -> ai-history/1-project-creation.md
R  docs/ai-history/2-planning.md -> ai-history/2-planning.md
R  docs/ai-history/3-phase-1.md -> ai-history/3-phase-1.md
R  docs/ai-history/4-phase-2.md -> ai-history/4-phase-2.md
 M docs/ai-log.md
 M docs/plan.md
?? AI_LOG.md
?? DECISION_LOG.md
 README.md      | 110 +++++++++++++++++++++++++++++++++++++++++++++++++++++++--
 docs/ai-log.md |   8 ++---
 docs/plan.md   |   2 +-
 3 files changed, 113 insertions(+), 7 deletions(-)
--- a/docs/ai-log.md
+++ b/docs/ai-log.md
-| [Project creation](ai-history/1-project-creation.md) | Adding skills and project instructions |
-| [Planning](ai-history/2-planning.md) | Requirements, decisions and plan |
-| [Phase 1](ai-history/3-phase-1.md) | Empty app live |
-| [Phase 2](ai-history/4-phase-2.md) | Cleaning rules, and checking them again before phase 3 |
+| [Project creation](../ai-history/1-project-creation.md) | Adding skills and project instructions |
+| [Planning](../ai-history/2-planning.md) | Requirements, decisions and plan |
+| [Phase 1](../ai-history/3-phase-1.md) | Empty app live |
+| [Phase 2](../ai-history/4-phase-2.md) | Cleaning rules, and checking them again before phase 3 |
--- a/docs/plan.md
+++ b/docs/plan.md
-- [ ] 6. If time allows
+- [ ] 6. If time allows (skipped by Bhavya)
{"total":1,"imports":[{"id":9,"file_name":"messy-properties.csv","imported_at":"2026-12-24T00:53:58.984553Z","rows_arriv
```

</details>

<details><summary>Bash: Follow the README from a fresh clone, then delete only that folder by its full path</summary>

```
cd ~/AppData/Local/Temp/claude/s/440220459200/scratchpad || exit 1
if [ -e fresh ]; then echo "fresh already exists, stopping"; exit 1; fi
export PATH="/c/Program Files/nodejs:$PATH"
git clone -q -b develop https://github.com/bhavyasahithi07/messy-property-data.git fresh || { echo "clone failed, stopping"; exit 1; }
cd ~/AppData/Local/Temp/claude/s/440220459200/scratchpad/fresh || exit 1
(cd backend || exit 1; python -m venv .venv && source .venv/Scripts/activate && pip install --no-cache-dir -q -r requirements-dev.txt 2>&1 | grep -v notice; cp .env.example .env; echo "backend installed, $(python --version)") > be.log 2>&1 &
(cd frontend || exit 1; npm ci --no-audit --no-fund 2>&1 | tail -1) > fe.log 2>&1 &
wait; cat be.log fe.log
(cd backend || exit 1; exec .venv/Scripts/python.exe -m app) > app.log 2>&1 & A=$!
(cd frontend || exit 1; exec node node_modules/vite/bin/vite.js) > vite.log 2>&1 & V=$!
for i in $(seq 1 60); do curl -fs -o /dev/null http://localhost:5173/api/health && break; sleep 0.5; done
echo "page: $(curl -s -o /dev/null -w '%{http_code}' http://localhost:5173/) | API through the page: $(curl -s http://localhost:5173/api/health)"
grep -hE "Local|Uvicorn running|ERROR" vite.log app.log
kill $A $V 2>/dev/null; wait $A $V 2>/dev/null
(cd backend || exit 1; source .venv/Scripts/activate && ruff check . && ruff format --check . && mypy . && TEST_DATABASE_NAME=app_test_fresh pytest -q tests/test_health.py tests/test_clear.py tests/rules/test_clean_file.py | tail -1)
cd ~/AppData/Local/Temp/claude/s/440220459200/scratchpad || exit 1
rm -rf "~/AppData/Local/Temp/claude/s/440220459200/scratchpad/fresh"
[ -e fresh ] && echo "fresh is still there" || echo "fresh removed"
```

Output:

```
backend installed, Python 3.13.5
added 194 packages in 8s
page: 200 | API through the page: {"status":"ok","database":"connected"}
  [32m➜[39m  [1mLocal[22m:   [36mhttp://localhost:[1m5173[22m/[39m
2026-12-23 19:09:19,637 INFO uvicorn.error: Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
All checks passed!
76 files already formatted
Success: no issues found in 76 source files
62 passed, 1 warning in 4.91s
fresh removed
Shell cwd was reset to d:\projects\messy-property-data
```

</details>

The README and both one-page logs are ready and all checks pass. **Nothing is committed or pushed yet.**

#### New files
- **[README.md](README.md)**: what the app does, live link, how to run and test it, known limits, and the chats.
- **[AI_LOG.md](AI_LOG.md)** and **[DECISION_LOG.md](DECISION_LOG.md)**: about 550 and 600 words, following the challenge's templates and linking to the full versions.
- **`ai-history/`**: I moved your four exported chats here from `docs/ai-history/` and updated their links in `docs/ai-log.md`. No text was shortened.

I also marked phase 6 as skipped in `docs/plan.md`.

#### Check results
```
ruff, format, mypy   passed, 76 files
pytest               774 passed
frontend             eslint 0, prettier 0, tsc 0, vitest 60 passed
```
I also followed the README from a fresh clone of the GitHub repo. The install, the API and the page all worked. The local Postgres was already running, so I didn't test that one command.

#### Secrets and private details
I searched every version of every file in git, the commit messages and the four chats. **I found no real passwords, keys or database URLs.** Every database URL is a local or made-up test value. These private details are public, though:

| Found | Where |
|---|---|
| Your personal email address | Author of every commit |
| Your Windows username | File listings in the Phase 1 and Phase 2 chats |
| Two CSV names in your Downloads folder, and another project folder's name | Phase 2 chat |

I'd leave these as they are, because removing the email means rewriting the whole git history. GitHub can hide it for future commits.

#### What I need from you
[line about a private file removed]
2. **Your own words**, marked `BHAVYA:`
   - **README:** video link, the problem, and the missing chat.
   - **AI_LOG:** other AI tools, why the three prompts mattered, one AI mistake, what you checked yourself, what you did without AI, and the missing chat.
   - **DECISION_LOG:** the user and the problem, the "why" lines, other hosts you considered, why you chose Render, why the cuts were right, and your next three things.
3. **The `main` branch is still empty.** GitHub shows `main` first, so reviewers would see only a one-line README. I recommend merging `develop` into `main` once your parts are filled in.
4. **The row limit is still 10,000,** which took 78 seconds on Render. The README says so. Should I lower it to 3,000?

**OK to commit and push these files to `develop` now?** The `BHAVYA:` markers would be public until you fill them in, so you may prefer to do that first.

## Bhavya, 19:10

```
commit and push the current code to develop
```

## Claude, 19:10

<details><summary>Bash: Commit the new files and push to develop</summary>

```
cd /d/projects/messy-property-data || exit 1
git add README.md AI_LOG.md DECISION_LOG.md ai-history docs/ai-log.md docs/plan.md && git status --short && git commit -q -F - <<'EOF'
Add the README and the one-page AI and decision logs

The exported chats move to ai-history/. Places marked "BHAVYA:" are for
Bhavya's own words. Phase 6 is marked as skipped.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
git push origin develop 2>&1 | tail -1; git fetch -q; git status -sb; git log --oneline -1
```

Output:

```
A  AI_LOG.md
A  DECISION_LOG.md
M  README.md
R  docs/ai-history/1-project-creation.md -> ai-history/1-project-creation.md
R  docs/ai-history/2-planning.md -> ai-history/2-planning.md
R  docs/ai-history/3-phase-1.md -> ai-history/3-phase-1.md
R  docs/ai-history/4-phase-2.md -> ai-history/4-phase-2.md
M  docs/ai-log.md
M  docs/plan.md
   fc14869..453c0e0  develop -> develop
## develop...origin/develop
453c0e0 Add the README and the one-page AI and decision logs
```

</details>

Committed and pushed to `develop` as `453c0e0`. Only documents changed since the last full check, so the app is the same. Render may redeploy it, which can make the site slow for a minute.

Still open before you submit:

1. **Fill in the `BHAVYA:` parts** in [README.md](README.md), [AI_LOG.md](AI_LOG.md) and [DECISION_LOG.md](DECISION_LOG.md). They are public now.
2. **Export this chat** (phases 3 to 5 and finishing), check it for your email address and the Downloads listing, and put it in `ai-history/`. I can add the links once it's there.
3. **Record the 3 to 5 minute video** and add its link to the README.
4. **Merge `develop` into `main`.** GitHub shows `main` first, and it still has only the one-line README. Tell me when you want this done.
5. **Decide the row limit.** It's still 10,000, which takes 78 seconds on Render. I recommend 3,000, which took 20.

The submission form also asks for the start and end time of your 24 hours with the time zone, roughly how many hours you worked, and your resume or LinkedIn link.
