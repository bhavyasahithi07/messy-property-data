# Plan

What to build is in [requirements.md](requirements.md). Why is in [decisions.md](decisions.md).

Time boxes are limits for focused time, not predictions. They total 5 h 45 min without phase 6. The challenge expects 4 to 6 hours.

**Every phase ends the same way:** explain each new file, run all the checks in `CLAUDE.md`, commit, redeploy, check the live URL, add a few lines to the AI and decision logs, and stop for Bhavya's OK.

## Status
- [x] 0. Plan
- [x] 1. Empty app live (45 min)
- [x] 2. Cleaning rules (60 min)
- [x] 3. Import and report (75 min)
- [x] 4. Review and history (75 min)
- [x] 5. Export and clear (30 min)
- [ ] 6. If time allows (skipped by Bhavya)
- [ ] 7. Finish (60 min)

Start of the 24 hours: _fill in, the submission asks for it_

## User flow
Upload, then report, then review, then export.

```
[ Report ] [ Review 15 ] [ Houses ]
-----------------------------------
[ Upload CSV ]      [ Export 105 ]

ARRIVED   DUPLICATES  NEED YOU
187 rows  67 merged   15 houses
0 rejected            [ Review > ]

Clean on arrival: 57%
  Partner 68  Agent 62  County 55
  Manual  55  Legacy 46

Problem      before   after
             (rows)   (houses)
Bad price      10        5
Bad sqft       16        7
No beds        20       12
No baths       21       12
Bad ZIP        27       20
```

- **Report:** the first screen. When there is no data, it invites an upload.
- **Review:** one card per question, price first, with every source's value and the suggestion marked. There are two kinds of question: "Which value is right?" and "Is this the same house?"
- **Houses:** a searchable list. Tapping a house shows its values and history.
- **Phone:** tables become stacked cards.

## Data model
- `imports`: file name, time, counts, problem totals before and after.
- `raw_rows`: original text as JSON, row number, unique fingerprint, result (used, rejected, waiting), reason, linked house.
- `properties`: address key plus a number for two buildings at one address (unique together), clean fields, status.
- `reviews`: question type, field, options, suggestion and its reason, decision, name, note. Only one open review per house and field.
- `changes`: house, field, from, to, rule or person, reason, source row, time.

## Phase 1: Empty app live
Node and Docker are installed. If a terminal can't find them, restart VS Code.

### Deployment rules
- Listen on `0.0.0.0` and use the `PORT` environment variable.
- Render's `DATABASE_URL` starts with `postgresql://`. Convert it to `postgresql+psycopg://` for SQLAlchemy, in one place, with a test.
- Read both `PORT` and `DATABASE_URL` from settings.
- Never print, log or commit the database URL.

| Step | Test |
|---|---|
| 1.1 Backend skeleton and `backend/app/settings.py` | The URL is converted once. An already converted URL is unchanged. A missing URL gives a clear error that never shows the value. |
| 1.2 Logging, request ID and shared error handler | An unexpected error returns `code`, `message` and `request_id`, with no stack trace. |
| 1.3 `/api/health` runs a simple database query | 200 with the database up, 503 with it down. |
| 1.4 React page that calls health | Vitest covers loading, ok and error. |
| 1.5 One Dockerfile that builds the frontend and serves it from FastAPI | The container runs locally with a different `PORT`. Refreshing `/review` doesn't give a 404. |
| 1.6 Render web service and Postgres | The public URL shows "connected" on a laptop and a phone. |

## Phase 2: Cleaning rules
Plain functions in `backend/app/rules/`, with no database or API code.

| Step | Test |
|---|---|
| 2.1 Format: numbers, text, state, ZIP | `"$144,000.0"`, `"2,630 sqft"`, `75236-9363`, `6414` and blanks. |
| 2.2 Address and city key | R0162 and R0075 match. The three P118 rows don't. "Unit A" and "# A" match, but A and B don't. |
| 2.3 Limits | Values on and either side of each limit. $9,999,999 is impossible. A missing ARV skips the comparison. |
| 2.4 Dates | Dashes are learned as day first and slashes as month first. Contradictions, or fewer than 3 clear dates, give a blank. R0018 is in the future. |
| 2.5 Merge and suggestions | R0094 gets ZIP 30346 and names its source row. The three price conflicts suggest $218,000, $106,000 and $322,000. Year built 1995 against 2019 needs a person. |
| 2.6 Whole-file run, with a copy of the messy CSV as test data | Matches every number in requirements.md. |
| 2.7 Unseen-file run, with a small invented CSV | Day-first slashes, a new city, a new source, a missing address and a $12 million house all follow the rules. |

## Phase 3: Import and report

| Step | Test |
|---|---|
| 3.1 All five tables and the first Alembic migration, run when the container starts | It migrates an empty Postgres. Running it again changes nothing. |
| 3.2 Import service: lock, check, clean and save in one transaction | A forced error halfway leaves every table unchanged. |
| 3.3 Skip known rows | A second import gives 0 new and 187 known, with still 120 houses. Two imports at once give the same result. |
| 3.4 File checks | A missing column, swapped columns, wrong type and too large a file each return the right status and message, and save nothing. |
| 3.5 Import and report API | Counts match phase 2. |
| 3.6 Report screen with upload | Vitest covers each state. Refreshing during an upload on the live site shows a full import or none. |

## Phase 4: Review and history

| Step | Test |
|---|---|
| 4.1 Queue API, price first | 15 open after the messy file. |
| 4.2 Approve, edit and reject, each in one transaction | Each saves the decision and its history. $12 without a reason is refused. Approve with no value is refused. |
| 4.3 Second decision on one review | Returns 409 and names who decided first. |
| 4.4 "Same house" and "Different houses" | Both answers give the right houses and history. |
| 4.5 Review screen, with the name remembered | Vitest covers each button and error. A decision survives a refresh and a redeploy. |
| 4.6 Houses list and history | Every change shows who or what, from, to and why. |

## Phase 5: Export and clear

| Step | Test |
|---|---|
| 5.1 Export API and button | 105 rows after import. `missing_fields` is right. Waiting and rejected houses are left out. Formula-like cells are safe. |
| 5.2 Clear demo data | Without `CLEAR`, it is refused and nothing is deleted. With it, all tables are empty and a new import works. |
| 5.3 Search and filter houses, added by Bhavya | Address or city, in any capitals. Complete, has gaps, needs review and rejected give 68, 37, 15 and 0 for the messy file. |

## Phase 6: If time allows
Start only if phase 5 is done by 4 h 30 min. Do them in this order.

| Step | Test |
|---|---|
| 6.1 Price-change reviews | $149,000 for 1525 Hickory Ln goes to review, and $156,000 stays in the export. $341,000 for 4347 Ash Ave isn't asked again. |
| 6.2 Close spellings | "5244 Sycamroe St" is flagged. 5246 against 5244 isn't. |

## Phase 7: Finish

| Step | Test |
|---|---|
| 7.1 Phone and laptop pass on the live site | The full flow works on both, including a refresh on each screen. |
| 7.2 README, one-page AI log and one-page decision log, from the challenge templates | Someone else can follow the README. |
| 7.3 Clear the live site, then record a 3 to 5 minute video | The public URL opens to the empty state. |

## Dependencies
Approved with this plan. Ask before adding others.
- **Backend:** fastapi, uvicorn, sqlalchemy, psycopg, pydantic-settings, python-multipart, alembic. For development: pytest, httpx, ruff, mypy.
- **Frontend:** react, react-router, zod, tailwindcss, vite, typescript. For development: vitest, testing-library, eslint, prettier.
- Tests use real Postgres in Docker, not SQLite, because the locks and unique rules depend on Postgres.

## Risks
- **Render's free plan:** the app sleeps after 15 idle minutes and takes about a minute to wake. The database expires 30 days after creation, so put that date in the README.
- **No logins:** anyone with the link can review or clear data, and names aren't verified.
- **Time:** the boxes leave only 15 minutes spare inside 6 hours. Cut 6.2 first, then 6.1.
