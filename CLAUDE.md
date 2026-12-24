# CLAUDE.md

## Project
Turns messy property CSVs into data people can trust.
backend/ is Python 3.13 + FastAPI + SQLAlchemy + Postgres.
frontend/ is React + TypeScript + Tailwind.
Read docs/plan.md and docs/decisions.md before starting work.
Read docs/requirements.md for what the app must do and the expected
results for the messy file.

## Principles
- Clear over clever. Small functions, early returns, no deep nesting.
- Extract shared logic only once it's used twice.
- Validate input where it enters the app. Never hide an error.
- No TODOs or stubs. Build a smaller step completely instead.
- Ask before adding a dependency or changing a decision in docs/.

## Python
- Type hints on every function signature. Use `list[str]`, `X | None`.
- Pydantic v2 for API input, output and settings.
- Cleaning rules live in backend/app/rules/ as plain functions with
  no database or API code. Routes stay thin and call them.
- Use normal `def` routes with sync SQLAlchemy. Don't mix in async.
- Each import and each review decision is one database transaction.
- Catch specific exceptions. A bad CSV row is recorded, not a crash.
- Docstrings only where the reason isn't obvious. Explain why.

## TypeScript
- `strict` and `noUncheckedIndexedAccess` on. Never use `any`.
- All API calls live in frontend/src/api/. Check responses with Zod
  and get the types from the schemas.
- `const` by default. Don't mutate React state.
- One component per file. Every screen handles loading, empty and
  error states.
- camelCase for variables, PascalCase for components and types.

## Errors and logging
- Use Python's `logging`, set up in one place and written to stdout so
  Render shows it. Each file uses `logging.getLogger(__name__)`. No
  `print`.
- Log every error once, where it is handled. Say what failed, why, and
  the request ID, plus the import ID or row number if there is one.
- Levels: `info` for import started and finished with counts,
  `warning` for bad user input, `logger.exception` for unexpected
  errors so the stack trace is kept.
- Save each bad CSV row in the database with its row number and
  reason. Log one summary per import, not one line per row.
- Every API error has the same JSON shape: `code`, `message` and
  `request_id`. One shared handler catches unexpected errors.
- Messages for users say what went wrong and what to do next, in plain
  words. Good: "The price column is missing. Add it and upload again."
  Bad: "Something went wrong."
- Never show users a stack trace or SQL. Never log secrets, the
  database URL or whole uploaded files.
- The frontend shows the API's message and request ID, and a retry
  button when trying again could help.

## Security
- No secrets in code or git. Read them from environment variables.
- No SQL built from strings. Limit upload size and file type.

## Deployment
- One Docker container on Render, with Render Postgres.
- The app must listen on 0.0.0.0 and use the PORT environment
  variable.
- Render's DATABASE_URL starts with postgresql://. Convert it to
  postgresql+psycopg:// for SQLAlchemy, in one place, with a test.
- Read both PORT and DATABASE_URL from settings.
- Never print, log or commit the database URL.

## Workflow
- One small step at a time. Say what and why, then wait for my OK.
- After coding, explain each new file in simple words.
- Flag risks or shortcuts right away and suggest a better option.
- Follow the phases in docs/plan.md in order. Test and commit each
  step.
- At the end of a phase: redeploy, check the live URL, add a few lines
  to the AI and decision logs, tick the phase in docs/plan.md, then
  stop and wait for my OK.
- Keep it simple: no logins, no AI matching, no undoing of a finished
  import.

## A step is done when
- New logic has tests: pytest for backend, Vitest for frontend.
- Each new error case has a test for its status code and message.
- For a bug, a failing test comes first, then the fix.
- These pass, and you show me the real output:
  backend:  ruff check . && ruff format --check . && mypy . && pytest
  frontend: npx eslint . && npx prettier --check . && npx tsc -b
            && npx vitest run
- No test was skipped, weakened or deleted to make it pass.
