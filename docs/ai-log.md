# AI log

Facts only. Phase 7 turns this into the one-page AI log for the submission.

## Tool
- Claude Code in VS Code, with Claude Opus 5.6. It is named in the commits it helped write.

## Full history
The full conversations, exported from the sessions Claude Code saved on Bhavya's computer.

| Session, 23 December 2026 | What it covers |
|---|---|
| [Project creation](../ai-history/1-project-creation.md) | Adding skills and project instructions |
| [Planning](../ai-history/2-planning.md) | Requirements, decisions and plan |
| [Phase 1](../ai-history/3-phase-1.md) | Empty app live |
| [Phase 2](../ai-history/4-phase-2.md) | Cleaning rules, and checking them again before phase 3 |
| [Phases 3 to 5](../ai-history/5-phases-3-to-5.md) | Building import, report, review and export, then the README and logs |
| [Diagrams](../ai-history/6-diagrams.md) | Drawing the system design pictures in the README |
| [Local test](../ai-history/7-local-test.md) | Running the app on Bhavya's laptop for a test by hand |
| [Final edits](../ai-history/8-final-edits.md) | Lowering the row limit and finishing the logs |

Each file has Bhavya's messages, Claude's replies, and the commands with their output. The top of each file says what was left out.

## Phase 1: Empty app live
- 23 December 2026, steps 1.1 to 1.6, commits `0050160` to `aeb4206`.
- Bhavya checked the live site on a phone.

## Phase 2: Cleaning rules
23 December 2026. For each step, Claude proposed a plan and questions, Bhavya answered and added cases, and the tests were written and seen failing before the code.

| Step | Commit | Cases Bhavya added | Backend tests after |
|---|---|---|---|
| 2.1 Format | `6c35ca7` | - | 78 |
| 2.2 Address and city key | `79cd149` | 6 | 134 |
| 2.3 Limits | `428c136` | 6 | 215 |
| 2.4 Dates | `05eec70` | 6 | 259 |
| 2.5 Merge and suggestions | `6760be3` | 5 | 317 |
| 2.6 Whole-file run | `e0d06f2` | 5 | 364 |
| 2.7 Unseen file | `447b347` | 4 | 398 |

How the results were checked:
- **Challenge file:** 187 rows, 120 houses, 68 complete, 37 with gaps and 15 for review. Every count matches `docs/requirements.md`.
- **Answer key:** the 30 repeated houses were compared with the challenge's `properties.csv` on address, ZIP, beds, baths, sqft, lot size, year built and price. The only differences are the 3 price conflicts that wait for a person, and their suggestions equal the key.
- **Fix counts:** the format, city and date fixes were also counted from the CSV text without using the app's rules. Both counts agree.
- **Row order:** shuffling the rows gives the same houses.
- **Unseen file:** Claude wrote the file and its expected results before the first run. All 12 tests passed on that run.
- **Every step:** ruff, mypy, pytest, eslint, prettier, tsc and vitest passed before each commit.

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
- **Tests:** 774 backend and 60 frontend tests pass.
- **Answer key:** 27 of the 30 repeated houses are in the first export, and their ZIP, beds, baths, sqft, year built and price equal the challenge's `properties.csv`. The other 3 wait for a person.
- **Browser:** in the Docker container, Chrome approved, edited and rejected questions, answered a same-house question, searched, filtered, exported and cleared, at phone and laptop size.
- **Looking at the screens** showed two problems the tests had missed: a removed space was invisible in the history, and rows with the same price could not be picked separately.
