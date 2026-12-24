# Messy Property Data

For a manager whose listings come from five sources that disagree. Upload a messy CSV and get data people can trust, with a record of every change.

- **Live app:** https://messy-property-data.onrender.com (no login; the first visit can take a minute while it wakes up)
- **Track:** 3, Messy Property Data
- **Started:** 23 December 2026, 1:09 pm CST
- **Videos:** [full walkthrough with voice and camera](https://www.loom.com/share/9faee2f84eb44cde963f9a4c8168c127) (9:35) and [silent screen demo](https://www.loom.com/share/7c9a8f988b334b3694010cc243734930) (4:09)

## The problem

A property company gets listings from five sources. The same house appears with different prices, so nobody trusts the numbers. A manager should see on one screen what arrived, what was fixed and what needs a decision.

## What it does

1. **Upload** a CSV on the Report page. A broken file is refused with a message that says what to fix.
2. **Report:** what arrived, what was fixed, which duplicates were merged, how clean each source was, and how many houses need a person.
3. **Review:** every source's value side by side with a suggestion. Approve, edit or reject, or answer "Is this the same house?"
4. **Houses:** search and filter. Each house shows its values and who or what changed them, from what, to what, and why.
5. **Export** the clean houses as a CSV. Houses waiting for review and rejected ones are left out.

To start again, use **Clear demo data** at the bottom of the Report page.

The challenge file gives 187 rows, 120 houses, 15 for review, 57% clean on arrival and 105 houses in the first export.

## Video demo

The [silent screen demo](https://www.loom.com/share/7c9a8f988b334b3694010cc243734930) shows only the app. The [full walkthrough](https://www.loom.com/share/9faee2f84eb44cde963f9a4c8168c127) also explains why and how it was built.

| Step | What you see |
|---|---|
| 1. CSV upload | Importing a property CSV file |
| 2. Invalid data | Uploading a CSV with no price column |
| 3. API response | The Network tab, with the API call and its HTTP 422 response |
| 4. Valid CSV upload | Uploading a correctly formatted file |
| 5. Data processing | The property data, with repeated rows merged |
| 6. App sections | The Report, Review and Houses pages |
| 7. Merge | Real property records being merged |

What the demo covers:

- **CSV import:** accepts property files.
- **Validation:** finds missing required columns and invalid data.
- **Cleaning:** tidies values that are written in different ways.
- **Duplicate detection:** finds rows that describe the same house.
- **Merging:** combines those rows into one record.
- **Human review:** a person settles the conflicts before those houses are exported.
- **Change history:** records every change to a house.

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

## System design

Each picture has its source file beside it in [docs/diagrams/](docs/diagrams/).

### The whole system

![A React page in the browser sends requests to FastAPI, which runs in one Docker container on Render. FastAPI serves the built page, reads from Postgres, and calls the import and review steps. Those steps call the cleaning rules and save to Postgres.](docs/diagrams/architecture.png)

One container on Render serves both the page and the API, so there is only one thing to deploy.
The cleaning rules never touch the database, so they can be tested on their own.
Imports and review answers save through one path, and each is a single transaction.

### Upload a CSV and see the report

![The page posts the CSV to FastAPI. FastAPI checks the file and the rules clean each row. In one transaction it takes a lock, finds rows it already has, matches rows to houses and saves everything. The page then asks for the report and shows it.](docs/diagrams/upload-sequence.png)

The file is checked and cleaned before anything is saved, so a broken file changes nothing.
The lock makes imports take turns, and rows we already have are skipped.
If any step fails, the whole transaction is undone.

### Answer a review, then export

![The page loads the open questions and posts an answer. In one transaction FastAPI takes a lock, reads the question, asks the rules for the house's new status and saves the answer with its history. The page then downloads the ready houses as clean-houses.csv.](docs/diagrams/review-export-sequence.png)

This shows a "Which value is right?" question being approved or edited.
The answer, the house and the history line are saved together, or not at all.
The export holds only houses that are ready, so unanswered questions never leak into it.

### The five tables

![Five tables. An import has many raw rows. A raw row is about one property, or none if it was rejected. A property has many reviews and many changes. A change can name the raw row its new value came from.](docs/diagrams/data-model.png)

`properties` holds one clean record per house, and `raw_rows` keeps every new row exactly as it arrived.
`reviews` holds the questions and answers, and `changes` is the history of each house.
The database itself blocks a repeated row, a repeated house and a second open question about the same thing.

### Tech stack

![In the browser: TypeScript, React 19, Tailwind CSS and Zod. On Render: one Docker container with Python 3.13, FastAPI, SQLAlchemy, Pydantic and Alembic, next to PostgreSQL 17. For building and checking: Vite, Vitest, ESLint, Prettier, pytest, Ruff and mypy.](docs/diagrams/tech-stack.png)

The blue line is the path of a request, from the page to the database.
Alembic brings the tables up to date each time the app starts.
The bottom row builds and checks the code, and none of it runs in the live app.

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

- **A file can have at most 3,000 rows.** On the free plan, 187 rows take about 1.5 seconds and 3,000 took 20. 10,000 took 78, so larger files must be split. Imports run one at a time.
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
| [Phases 3 to 5](ai-history/5-phases-3-to-5.md) | Building import, report, review and export, then the README and logs |
| [Diagrams](ai-history/6-diagrams.md) | Drawing the system design pictures in the README |
| [Local test](ai-history/7-local-test.md) | Running the app on my laptop so I could test it myself |
