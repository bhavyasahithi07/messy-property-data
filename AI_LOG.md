# AI Log

Facts only. The full version is in [docs/ai-log.md](docs/ai-log.md).

## Tools I used

- **Claude Code in VS Code, with Claude Opus 5.6.** It planned with me, wrote the code and tests, and ran the checks. The commits it helped write name it.
- **`grill-me`, a Claude Code skill.** It questioned me one decision at a time during planning.

BHAVYA: add any other AI tool you used, or write "No others".

## Three prompts that mattered

1. **Planning:** "Ask one question at a time. Don't assume, and challenge weak or vague answers. Let me answer before you give your recommendation." It became [20 decisions](docs/decisions.md), the requirements and the plan, before any app code. ([chat](ai-history/2-planning.md))
2. **Answer key:** "Use data/properties.csv from the challenge repo as an answer key... Show me any difference before changing a rule." The 30 repeated houses match it. The only differences are 3 price conflicts, and those wait for a person. ([chat](ai-history/4-phase-2.md))
3. **The 2019 house:** "Before anyone answers the review, which count in imports does the 2019 row go into?" The row was counted as merged although nobody had decided that. It became a separate "waiting" count. (chat not added yet)

BHAVYA: check that these are your three, and say in your own words why each one mattered.

## Where the AI was wrong

Facts to choose from:

- **Merged too early:** see prompt 3. I found it with a question, and the expected test result was corrected. (`8aa5ae4`)
- **Unclear rows matched to a building:** a row could join building 1 when building 2 was only unknown. The tests passed. Claude found it when reading its own code again. (`11586ed`)
- **Uploaded data in the log:** a database error copied a whole row into the log. A test caught it. (`76961f9`)
- **A lost click:** an answered card stayed clickable for a moment. It showed up on the live site, not in the tests. (`fc14869`)

BHAVYA: pick at least one and write what happened, how it was caught and what changed.

## How I verified the work

- 774 backend and 60 frontend tests. From phase 2 on, tests were written before the code for almost every step.
- The challenge's clean file as an answer key, and a second file with expected results written before the first run.
- A forced crash and a lost connection at each save step. Nothing was half saved.
- A real browser on the live site at phone and laptop size: upload, review, search, filter, export and clear.

BHAVYA: add what you checked yourself, by hand or on your phone.

## What I did without AI

BHAVYA: what you designed, decided or wrote yourself, and what you would not trust AI to do on a team.

## Full history

| Chat | What it was for |
|---|---|
| [Project creation](ai-history/1-project-creation.md) | Adding a planning skill and the coding rules |
| [Planning](ai-history/2-planning.md) | Turning the brief into requirements, decisions and a plan |
| [Phase 1](ai-history/3-phase-1.md) | Getting an empty app live on Render |
| [Phase 2](ai-history/4-phase-2.md) | Building and checking the cleaning rules |
| BHAVYA: export and add | Phases 3 to 5 and finishing |
