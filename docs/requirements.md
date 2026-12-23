# Requirements

## Problem
A property company gets listings from five sources: county records, partner feeds, agent spreadsheets, a legacy system and manual entry. The same house appears with different prices, so nobody trusts the numbers.

The app turns a messy CSV into data people can trust. A manager sees on one screen what arrived, what was fixed and what needs a decision.

The rules must also work on a file we have not seen. The reasons behind them are in [decisions.md](decisions.md).

## Functional requirements
1. **Import.** Upload a CSV and get a report, or a refusal that says what is wrong and what to do next.
2. **Report.** Show:
   - rows arrived, merged, and rejected with reasons
   - what each rule fixed
   - problem counts by type, before and after
   - clean on arrival, overall and by source
   - past imports
3. **Review.** Show every source's value side by side, with a suggestion and its reason. A person can approve, edit or reject.
4. **History.** For each house, show who or what changed a value, from what, to what, why and when.
5. **Export.** Download the clean data as a CSV. Say how many houses were left out because they are waiting for review.
6. **Clear demo data.** Delete everything after the user types `CLEAR`.

## Non-functional requirements
1. Each import and each review decision is one transaction: all saved or nothing.
2. Imports run one at a time. The database itself blocks duplicate rows, houses and open reviews.
3. A refresh at any point loses nothing saved. A second decision on the same review is told who decided first.
4. The 187-row challenge file imports in under 5 seconds on Render once the app is awake.
5. Every screen works from 360 px wide and has loading, empty and error states.
6. Rules are plain functions. Limits, spellings and source order live in one settings file.
7. The database URL is never printed, logged or committed.

## Input rules
- `.csv` only, UTF-8, up to 5 MB and 10,000 rows.
- Required columns: `address`, `city`, `state`, `list_price`, `sqft`, `source`.
- Other missing columns are left blank with a warning. Unknown columns are ignored with a warning.

## Out of scope
- Logins. Names in the history are typed, not verified.
- AI matching.
- Undoing a finished import.
- Checking that a 5-digit ZIP belongs to its city.

## Expected results for the challenge file
Measured from `data/messy-properties.csv` in the challenge repo. These are test expectations.

| Result | Count |
|---|---|
| Rows arrived | 187 |
| Rows rejected | 0 |
| Rows merged into another row's house | 67 |
| Houses | 120 |
| Houses complete | 68 |
| Houses with only a missing ZIP, beds or baths | 37 |
| Houses waiting for review | 15 |
| Houses in the first export | 105 |

| Problem | Before (rows) | After (houses) |
|---|---|---|
| Missing or impossible price | 10 | 5 |
| Price conflict | - | 3 |
| Missing or impossible sqft | 16 | 7 |
| Missing beds | 20 | 12 |
| Missing baths | 21 | 12 |
| Missing or 4-digit ZIP | 27 | 20 |

| Source | Clean on arrival |
|---|---|
| Partner feed | 21 of 31 (68%) |
| Agent spreadsheet | 23 of 37 (62%) |
| County records | 21 of 38 (55%) |
| Manual entry | 23 of 42 (55%) |
| Legacy | 18 of 39 (46%) |
| **All** | **106 of 187 (57%)** |

Other facts used in tests:
- 39 dates can be read two ways.
- With an import date of 23 December 2026, 4 dates are in the future: R0018, R0040, R0089 and R0140. Tests must fix the import date, because this count changes over time.

## The project is done when
- The messy file imports through the app, with problem counts by type, before and after.
- Approve, reject and edit survive a refresh and a redeploy.
- Refreshing on any screen or during any action never loses saved data, leaves a half import, or creates duplicates.
- Clean data exports, and the validation and duplicate tests pass.
- Every change shows who or what made it, from what, to what, and why.
- The public URL works on a laptop and a phone.
