# Decisions

Bhavya made each decision in a planning session on 23 December 2026. Most of the reasons were drafted by Claude and approved with the plan. Row numbers such as R0075 refer to the challenge file.

Phase 7 turns this into the one-page decision log for the submission.

## Matching houses

**1. Two rows are the same house when street, unit, city and state match after tidying. `id` is ignored.**
- Why: id P118 is three houses in three cities. No address in the file has two ids.
- Turned down: matching on `id`, or on building facts. Many different addresses have identical numbers, such as R0053 and R0074.

**2. If year built, lot size or property type clash at one address, a person decides.** Blanks don't clash.
- Why: a wrong merge can't be undone, but a review takes seconds.
- Turned down: merging anyway, or always keeping two houses.

**3. Close spellings are flagged, never merged.** House number, unit, city and state must match, and the street name must be at least 85% similar.
- Why: it catches "5244 Sycamroe St" without AI and without wrong merges.
- Turned down: ignoring typos, or merging them automatically.
- First to be cut if time runs short.

## Fix, flag or reject

**4. The app fixes only what it has evidence for.** That means format, known city spellings, and gaps that another row for the same house can fill. A borrowed value records which row it came from.
- Why: R0082's ZIP is 6414, which could be 64147 or 64148. A wrong ZIP that looks right is worse than a blank.
- Turned down: format fixes only, or filling in best guesses.
- Added in step 2.6: the report counts fixes by rule and column. A fix is a value that ended up usable and differs from the text in the file. A value that was already tidy, or was left blank, isn't counted.

**5. Values are judged at two levels.**

| Field | Impossible | Suspicious |
|---|---|---|
| Price | below $5,000, or $9,999,999 and above | under 30% or over 150% of ARV |
| Sqft | below 300, or above 20,000 | 300 to 500, or 10,000 to 20,000 |

ARV has the same impossible limits as price. If it is missing or impossible, the comparison is skipped.

Added in step 2.3:
- The table's edges are exact. $5,000 is allowed, and exactly 30% or 150% of ARV is fine. Sqft of exactly 300, 500, 10,000 or 20,000 is suspicious.
- A zero or negative ARV is impossible, so it is never compared with the price.
- A minus sign is always kept. A price of -144,000 is impossible, and is never read as 144,000.
- Every reason names the value and the limit, such as "Price $12 is below the $5,000 minimum".

- Why: fixed limits are easy to explain, and the ARV check catches prices that don't fit the house. All 20 bad prices and sizes in the file are caught, with no false alarms.
- Turned down: comparing with the rest of the file, because the same row could pass in one file and fail in another.

**6. A row is rejected only when street, city or state is missing, or when it has the wrong number of cells.** The report shows how many were rejected and why, so nothing disappears silently.
- Why: without an address we can't tell which house it is. Rows with bad values can still be repaired or reviewed.
- Turned down: never rejecting, or rejecting any row with an impossible value.
- **No house number.** An address with no house number, such as "Oak St", counts as a missing street, so the row is rejected with that reason. Added in step 2.2.
  - Why: two different houses on Oak St would get the same key and be merged, and a wrong merge can't be undone.
  - Turned down: keeping the row and matching on the street name alone.
- **Wrong number of cells.** A row with more or fewer cells than the header is rejected, and the reason gives both numbers. Extra cells that are all empty are fine, because Excel often adds them. Added before step 3.2.
  - Why: an unquoted `$144,000` becomes two cells, and a missing value in the middle moves the rest to the left. Either way, values end up in the wrong columns and can look believable.
  - Turned down: treating the missing cells of a short row as blanks at the end.
- **A value over 300 characters** in a column we use also rejects its row. It is usually a missing quote mark, and the database can't index a very long address. Added in step 3.4.

**7. Ambiguous dates follow the clear dates with the same symbol in that file.** It takes at least 3 clear dates and no contradictions. Otherwise the date is blank.
- Why: the file supplies its own evidence. In this file dashes are day first (25 of 25) and slashes are month first (19 of 19), but another file can differ.
- Turned down: one fixed reading for every file, or reviewing all 39.
- Added in step 2.4:
  - Dashes and slashes are learned separately.
  - Dates that start with the year are read as year, month, day. They aren't evidence, because they don't show how "10/7/2026" is meant.
  - Dates that don't exist, such as 31-02-2026, are blank and aren't evidence.
  - Other styles, such as "17 Nov 2026", are blank with a reason.
  - If the learned order gives a future date, it stays blank. Day and month are never swapped to make it fit.
  - The original text is kept, with how it was read, such as "day first, learned from 25 dates".

**8. A date after the import day is left blank and counted.**
- Why: a listing can't start in the future, and a date isn't worth a review.

## When sources disagree

**9. It depends on the field.** For price and building facts, a person decides with the help of a suggestion. For listed date, status and days listed, the row with the latest valid date wins.
- Why: all 30 repeated houses differ on listed date, but only 3 have a real price conflict. Taking all three listing fields from one row means they describe the same moment.
- Turned down: a person deciding everything, or a source winning automatically.
- Added in step 2.5:
  - Beds, baths and sqft are building facts here. Good values that disagree go to review.
  - **Different ZIPs:** the ZIP is left blank, because a wrong ZIP is worse than none.
  - **Different ARV, repairs or rent:** the most common value is used, then source order (the price order).
  - Both are recorded in the history with every value, the rule and the reason.
  - **One fine price and one suspicious price:** the house goes to review. Both are shown, and only the fine one is suggested.
  - **It might not be the same house (decision 2):** that question is asked first, on its own. No values are shared between the rows until it is answered.
  - **Still a tie, or no valid listed date:** source order decides, then the earliest row in the file. Listed date, status and days listed use the price order.
  - Every merged value names its source row and the rule that chose it.

**10. The suggestion is the value most rows agree on. Source order breaks ties.**
- Price: partner feed, agent, manual, legacy, county.
- Building facts: county, partner feed, agent, manual, legacy.
- Why: agents and partners handle asking prices, while county records hold ownership and tax facts. In all three price conflicts, the suggestion matches the challenge's clean reference file. Three cases is thin evidence, so it stays a suggestion.

## Human review

**11. The queue holds price and sqft problems, suspicious values, and conflicts in building facts.** Missing beds, baths or ZIP are only marked on the record.
- Why: price and sqft decide what a house is worth. This gives 15 reviews instead of 52.
- Turned down: reviewing everything, or price only.

**12. Approving an impossible value needs a written reason.** An edit outside the limits needs one too. Approve is switched off when there is no value at all.
- Why: a real $12 million house is possible, but a $12 house shouldn't be one click away.
- Added in phase 4:
  - An edit needs a reason when the value is impossible or suspicious. Approving a suspicious value doesn't, because the card already shows why it looks wrong.
  - Some values are refused even with a reason: text that isn't a number, numbers below 0 or of a billion and more, and half a bedroom.
  - Rejecting a house closes its open questions about values. A same-house question stays open, because the waiting row may be a building that isn't rejected.
  - Answers take turns with imports, so a file and a person can't change one house at the same time.

**13. History shows a typed name for people and the rule name for automatic changes.**
- Why: it tells people apart without logins. Names are not verified, and real use would need logins.

## Importing safely

**14. A file is refused if a required column is missing, or if over 30% of its rows are impossible or rejected.** The 30% limit applies to files of 10 rows or more.
- Why: a limit works even when nobody reads a preview. The challenge file is at 10%. If price and sqft were swapped, it would be near 100%.
- Turned down: a preview that a person must confirm.
- **A required column with no usable value in any row** also refuses the file, and the message names the column. Like the 30% limit, this applies to files of 10 rows or more. A smaller file goes through the normal rules. Added before step 3.2.
  - Why: a blank isn't impossible, so the challenge file with every price blank is only at 5% and would pass. All 120 houses would then wait for review.
- Added in step 3.4:
  - **Order of the checks:** file type and size, then column names and row count, then the number of cells, then the values. The first problem found is the one reported.
  - **Two columns with the same name**, ignoring capitals, spaces and underscores, refuse the file. The message names both, and neither is picked.
  - **Only UTF-8 is accepted,** with or without Excel's hidden mark. Older Excel files are refused with a message to save as "CSV UTF-8", because guessing the encoding could turn "Cañon City" into another name.
- **A file can have at most 3,000 rows.** Lowered from 10,000 on 23 December 2026.
  - Why: on Render's free plan 10,000 rows took 78 seconds, against a goal of 30. 3,000 took 20.
  - Cost: a larger file must be split. Each part is then checked on its own, for the 30% limit and for the order of its dates (decision 7).

**15. Importing the same file again is allowed, but known rows are skipped.** The report says "0 new, 187 already known". Rows are compared by their tidied contents, not `record_id`.
- Why: one mechanism covers double clicks, refreshes and re-saved copies. Another partner's file could also start at R0001.
- Turned down: refusing the file, or replacing the first import.
- Added before step 3.1:
  - **What is compared:** each row's text after tidying format, city spelling and source name. `record_id` and `id` are left out. The listed date stays as written.
  - Why not the final cleaned values: R0018, R0040, R0089 and R0140 have future dates, which are blank today and real dates later. The same file uploaded a year later would have given 4 new rows.
  - **Impossible values stay in,** as the number that was written. A price of $12 and one of $1,200 are different rows, even though neither is usable. `$12` and `12.0` are the same.
  - **Totals:** rows = new houses + merged + waiting + rejected + known. A row repeated in the same file is known from its second copy on, and only the first copy is saved. The report shows the known count.
  - **Waiting** means a row that may belong to another house, until a person answers "Is this the same house?" (decision 2). It isn't called merged, because nobody has decided that. The phase 2 rules count it, so "merged" has one definition.
  - **Why U09 and U10 differ between tables:** in the unseen test file, one address has a house built in 1995 (U09) and in 2019 (U10). In `raw_rows` both are waiting, because neither row's values are used yet. In `imports` only U10 is waiting, because U09 is already counted as the new house, and each row is counted once: 14 = 9 + 2 + 1 + 2 + 0.
  - **Clean on arrival leaves out known rows,** so a repeat upload can't change a source's score. With no new rows, the report says "no new rows", not 0%.
  - **A repeat upload is listed in past imports** with its time and counts. It adds no rows, houses, reviews or history.
  - **History saves every real change,** including format fixes: 482 lines for the challenge file, saved in one batch to keep the import under 5 seconds. The house page groups the format fixes together, so the important changes come first (step 4.6).
  - **Limit, Excel:** opening the CSV in Excel and saving it can rewrite the dates. Those rows then count as new. They still join their houses, so no house is duplicated.
  - **Limit, rule changes:** adding a city spelling or source name later can make rows saved before the change count as new.

**16. When a later file has a new value for a known house, only values not already ruled out go to review.** The saved price stays in place, and in the export, until someone decides.
- Why: real price cuts get through, and nobody is asked the same question twice.
- Turned down: the new file always winning, or never winning.
- Until this is built, the saved price stays and the report counts the new one as "differs from saved record". Second to be cut if time runs short.
- Added in step 3.3, for a new row about a saved house:
  - **Filling a blank:** only a believable value can fill a blank or close a review. An impossible value never does. A suspicious one joins the review as an option.
  - **Open question:** a new value joins its options and the suggestion is worked out again. No second question is opened. The question closes only if the same rows in one file would not have raised it.
  - **Two new rows with different values for one blank:** the same as when both are in the first file.
    - Price, sqft, beds and baths: a person decides, and the house waits for review until then.
    - Year built, lot size and property type: "Is this the same house?" is asked, and the rows wait.
    - ZIP stays blank. ARV, repairs and rent take the most common value, then source order, then the earliest row (decision 9).
  - **ZIPs that differed in an earlier file** stay blank (decision 9). A new ZIP is only counted as different.
  - **Listing fields:** a newer listed date replaces listed date, status and days listed together (decision 9).
  - **Maybe another house:** the row waits, and fills and closes nothing. A house that was already settled keeps its values and its place in the export.
  - **Two buildings at one address:** the row must match one by year built, lot size or type, and clash with every other. Otherwise a person decides.
  - **Rejected house:** it stays rejected and nothing is filled. A row that clashes with it still raises the same-house question, because it may be another building.
  - **History:** every automatic fill, closed review and newer listing names its row and rule.

## Results

**17. The quality number is clean on arrival.** It is the share of new rows with no missing or impossible price, sqft, beds, baths or ZIP, shown overall and by source.
- Why: it measures the cause, so the manager knows which source to call. Re-importing a file can't move it.
- Turned down: share of complete houses, share of filled cells, or a weighted score.
- Limit: it can't see a wrong price that looks believable.
- Added in step 2.6:
  - A rejected row counts as not clean, so a source sending rows without addresses can't look better than it is.
  - A suspicious price or size counts as clean on arrival, but still goes to review.

**18. The export holds complete houses and those with only small gaps, with a `missing_fields` column.** Houses waiting for review are left out, and the button says how many.
- Why: useful data isn't held back, and unsettled prices don't leak out.
- Turned down: complete houses only, everything with a status, or no export until the queue is empty.
- Added in step 2.6: only a missing ZIP, beds or baths makes a house "has gaps". A house missing something else, such as rent, is complete, but `missing_fields` still names every blank.

## Building and showing it

**19. After the live app and the rules, each feature is built fully: tables, API and screen.**
- Why: there is something to click from phase 3 onward. The first plan had no usable screen until phase 5.

**20. The report is the first screen. The live site starts empty and has a "Clear demo data" button.** Clearing needs `CLEAR` typed.
- Why: known rows are skipped, so without a reset a second evaluator would only see "0 new".
- Cost: anyone with the link can clear the site.
- Import and question numbers are never used again after a clear, so a page left open can't answer a new question by mistake.
- Added in steps 3.5 and 3.6:
  - **"Need you" is counted live,** in total and from the shown file. The other numbers stay as they were on the day of the import.
  - **"Fixed automatically" counts repaired values only.** The history has more lines, because it also records newer listings and unusable values left blank. For the challenge file on 23 December 2026 that is 440 fixes and 42 other lines, 482 in all.
  - **At most three imports run or wait at once.** The next one is told to try again, so the health check and other pages always answer.
  - **Times** are shown in the viewer's own time zone, with its name. The day used to judge future dates is the day in UTC.

## Smaller defaults
- State must be a US code or full state name. Anything else counts as missing.
- Beds or baths outside 0 to 20, and year built outside 1700 to next year, are treated as missing and logged.
- Beds and year built must be whole numbers. Baths must be whole or half. Anything else, such as 2.3 baths, is treated as missing.
- Zero is allowed for beds (a studio), repairs and days listed. Zero rent or lot size is treated as missing.
- Negative repairs, rent, lot size or days listed are treated as missing.
- ZIP+4 is stored as 5 digits. The original is kept.
- A city not on the spelling list is tidied, kept and counted as "unrecognised".
- An unknown source is kept and ranked last.
- **Assumption:** "Agent Listing" is the same source as "Agent Spreadsheet", and "Legacy System" is the same as "Legacy". This affects clean on arrival by source as well as ties. The raw row keeps the original name. The list is in `backend/app/rules/config.py`. Added in step 2.7.
- A blank row is skipped and counted on its own. It isn't one of the rows that arrived.
- Extra quotes around a value are ignored. Accents are kept, so "Cañon City" and "Canon City" are different cities.
- A later file with a good value fills a gap and closes that review. A new impossible value never questions a good one.
- "Same house" keeps the saved building facts. "Different houses" creates a second record at that address.
  - When no facts are saved yet, "same house" takes the most common value, then source order.
  - After "different houses", a row that fits both buildings is asked about again. Its card has one button per building.
  - The waiting rows are read again from their original text, with the day order learned from their own file.
- A house rejected by a person stays rejected if it appears in a later file.
- Exported cells starting with `=`, `+`, `-` or `@` are made safe so a spreadsheet can't run them.
