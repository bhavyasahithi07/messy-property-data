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
pip install -r requirements-dev.txt
cp .env.example .env               # sets DATABASE_URL and PORT for local work
python -m app                      # http://localhost:8000
```

**Page**, in a second terminal:

```bash
cd frontend
npm ci
npm run dev                        # open the address it prints
```

There is a file to try in `backend/tests/data/messy-properties.csv`.

To deploy your own copy, create a Blueprint on Render from [render.yaml](render.yaml). Render sets `PORT` and `DATABASE_URL` itself.

## Test it

The backend tests need the local Postgres running. They use their own database, `app_test`.

```bash
cd backend  && ruff check . && ruff format --check . && mypy . && pytest
cd frontend && npx eslint . && npx prettier --check . && npx tsc -b && npx vitest run
```

There are 774 backend tests and 60 frontend tests. They cover the cleaning rules, merging, imports, refused files, review answers, export, clear, search and every screen. The challenge's clean file is used as an answer key.

## Known limits

- **Large files are slow on the free plan.** 187 rows take about 1.5 seconds, 3,000 took 20 and 10,000, the current limit, took 78. Imports run one at a time.
- **The free database expires 30 days after it was created on 23 December 2026,** so around 22 January 2027.
- **No logins.** Anyone with the link can answer reviews or clear the data. Names in the history are typed, not checked.
- **Typos in street names are not caught.** "5244 Sycamroe St" would be a second house.
- **A later file with a new price for a known house** keeps the saved price. The report only counts the difference.
- **A believable but wrong price is not noticed.** ZIPs are not checked against their city.
- **Files must be UTF-8.** Excel's "CSV UTF-8" works. Re-saving a file in Excel can change its dates, and those rows then count as new.
- **A finished import can't be undone.**

## How AI was used

One page: [AI_LOG.md](AI_LOG.md). Facts for each phase: [docs/ai-log.md](docs/ai-log.md). The exported chats:

| Chat | What it was for |
|---|---|
| [Project creation](ai-history/1-project-creation.md) | Adding a planning skill and the coding rules |
| [Planning](ai-history/2-planning.md) | Turning the brief into requirements, decisions and a plan |
| [Phase 1](ai-history/3-phase-1.md) | Getting an empty app live on Render |
| [Phase 2](ai-history/4-phase-2.md) | Building and checking the cleaning rules |
| BHAVYA: export and add | Phases 3 to 5 and finishing: import, report, review, export |
