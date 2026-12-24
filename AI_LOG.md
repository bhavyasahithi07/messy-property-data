# AI Log

Facts only. The full version is in [docs/ai-log.md](docs/ai-log.md).

## Tools I used

- **Claude Code in VS Code, with Claude Opus 5.6.** It planned with me, wrote the code and tests, and ran the checks. The commits it helped write name it.
- **`grill-me`, a Claude Code skill.** It questioned me one decision at a time during planning.
- **`diagram-design` and `stack-diagram`, two more skills.** They drew the diagrams in the README.

No other AI tools.

## Three prompts that mattered

1. **Planning:** "Ask one question at a time. Don't assume, and challenge weak or vague answers. Let me answer before you give your recommendation." It became [20 decisions](docs/decisions.md), the requirements and the plan, before any app code. ([chat](ai-history/2-planning.md))
   **Why it mattered:** I must be able to explain every decision, so I wanted to answer before I saw a recommendation.
2. **Answer key:** "Use data/properties.csv from the challenge repo as an answer key... Show me any difference before changing a rule." The 30 repeated houses match it. The only differences are 3 price conflicts, and those wait for a person. ([chat](ai-history/4-phase-2.md))
   **Why it mattered:** these rules decide whether people can trust the data. The key was made by the challenge, not by the AI that wrote the rules.
3. **The 2019 house:** "Before anyone answers the review, which count in imports does the 2019 row go into?" The row was counted as merged although nobody had decided that. It became a separate "waiting" count. ([chat](ai-history/5-phases-3-to-5.md))
   **Why it mattered:** the report must not say two rows are the same house before a person has decided.

## Where the AI was wrong

- **Merged too early (prompt 3):** in the unseen test file, one address has a house built in 1995 and another built in 2019. The app counted the 2019 row as merged. The expected result said the same, so every test passed. I caught it by asking which count that row goes into. I had it fixed in the cleaning rules, with a failing test first, so "merged" has only one meaning. The file now gives 2 merged and 1 waiting, not 3 merged. (`8aa5ae4`)
- **Unclear rows matched to a building:** a row could join building 1 when building 2 was only unknown. The tests passed. Claude found it when reading its own code again. (`11586ed`)
- **Uploaded data in the log:** a database error copied a whole row into the log. A test caught it. (`76961f9`)
- **A lost click:** an answered card stayed clickable for a moment. It showed up on the live site, not in the tests. (`fc14869`)

## How I verified the work

- 774 backend and 60 frontend tests. From phase 2 on, tests were written before the code for almost every step.
- The challenge's clean file as an answer key, and a second file with expected results written before the first run.
- A forced crash and a lost connection at each save step. Nothing was half saved.
- A real browser on the live site at phone and laptop size: upload, review, search, filter, export and clear.
- By hand, I opened the first live version on my phone. On my laptop I uploaded the messy file, uploaded it again (0 new, 187 known), cleared the data and imported it once more. I also tried to use a $9,999,999 price without a reason, and the app refused it.

## What I did without AI

AI wrote most of the code and tests. The choices were made by people: track 3, Python and React, one container, Render, and adding search and filters, which weren't in the plan. I answered the planning questions behind the 20 decisions, approved the plan for each step, and tested the app by hand.

On a team, I wouldn't trust AI to:

- decide business rules alone, such as which price is right
- say its own work is correct without a separate check
- delete data or change a live system without a person's approval

## Full history

| Chat | What it was for |
|---|---|
| [Project creation](ai-history/1-project-creation.md) | Adding a planning skill and the coding rules |
| [Planning](ai-history/2-planning.md) | Turning the brief into requirements, decisions and a plan |
| [Phase 1](ai-history/3-phase-1.md) | Getting an empty app live on Render |
| [Phase 2](ai-history/4-phase-2.md) | Building and checking the cleaning rules |
| [Phases 3 to 5](ai-history/5-phases-3-to-5.md) | Building import, report, review and export, then the README and logs |
| [Diagrams](ai-history/6-diagrams.md) | Drawing the system design pictures in the README |
| [Local test](ai-history/7-local-test.md) | Running the app on my laptop so I could test it myself |
| [Final edits](ai-history/8-final-edits.md) | Lowering the row limit and finishing the logs |
