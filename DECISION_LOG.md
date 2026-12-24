# Decision Log

The five that matter most. All 20, with reasons, are in [docs/decisions.md](docs/decisions.md).

## The user and the problem, in my own words

This is for a manager at a property company that gets listings from five sources. The same house appears with different prices, so nobody trusts the numbers. Success is one screen that shows what arrived, what was fixed and what needs a decision, with a reason for every change.

## Five decisions I made

1. **Decision (product):** two rows are the same house when street, unit, city and state match after tidying.
   **Options:** match on the file's `id`, or on building facts.
   **Why:** `id` P118 is three houses in three cities, and different houses can have identical numbers. If year built, lot size or type clash at one address, a person decides, because a wrong merge can't be undone.
2. **Decision (product):** fix only what there is evidence for, and ask a person about price and size.
   **Options:** format fixes only, or best guesses.
   **Why:** the ZIP 6414 could be 64147 or 64148, and a wrong ZIP that looks right is worse than a blank. Asking about price and size only gives 15 reviews instead of 52.
3. **Decision (product):** the quality number is "clean on arrival", overall and by source.
   **Options:** share of complete houses, share of filled cells, or a weighted score.
   **Why:** it shows which source to call, and uploading a file again can't change it. The challenge file scores 57%.
4. **Decision (technical):** each import is one transaction, imports take turns, and known rows are skipped.
   **Options:** refuse a repeated file, or replace the first import.
   **Why:** one rule covers double clicks, refreshes and re-saved copies. A bad file is refused whole, so it can't damage good data.
5. **Decision (hosting):** one Docker container and Postgres on Render's free plan.
   **Options:** separate hosts for the page, the API and the database.
   **Why:** Render builds my Dockerfile straight from GitHub, hosts the app and Postgres in one place, and gives a public link for free. That meant less setup.

## Assumptions

- "Agent Listing" is the same source as "Agent Spreadsheet", and "Legacy System" is the same as "Legacy". If not, the scores by source change.
- Dates like 02-04-2026 follow the clear dates in the same file. In this file, dashes put the day first and slashes put the month first.
- Prices from $5,000 up to $9,999,999 are possible. A house outside that needs a person and a written reason.

## What I cut

- Catching typos in street names, and asking about a new price in a later file. Both were planned as "if time allows".
- Logins, AI matching and undoing a finished import. They were out of scope from the start.

With 24 hours, the full path from upload to export had to work first. Nothing in that path depends on the two I cut. The cost is that a typo in a street name makes a second house, and a new price in a later file is counted but not asked about. The README lists both.

## What broke

- **A full disk:** the C: drive had 0 GB free, so Docker couldn't start containers during phase 1.
- **Large files:** 10,000 rows took 78 seconds on Render, against a goal of 30. I lowered the limit to 3,000, which took 20.
- **A lost click:** on the live site, an answered card stayed clickable for a moment. A failing test came first, then the fix.

## Hosting and cost

Render's free plan: $0 a month, with 0.1 CPU for the app and 1 GB of storage for Postgres. The app sleeps after 15 idle minutes, and the free database expires after 30 days. Large files are slow. That is fine for a demo, but I would pay for a bigger plan for real users.

**With 1,000 people tomorrow, imports break first.** They run one at a time, and only three can run or wait at once. The rest are asked to try again.

## If I had one more week

1. **Reviews for price changes in later files.** Prices change all the time, and today the saved one stays until someone notices.
2. **Catching typos in street names.** Today one house can appear twice.
3. **Logins.** Anyone with the link can answer reviews or clear the data, and the names in the history aren't checked.
