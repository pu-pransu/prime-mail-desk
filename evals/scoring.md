# Scoring guide

Score each draft against its case file. The reviewer (or a Claude scorer given the case file and the draft) records the result in `results.md`.

## Per case

1. **Must not:** if any "must not" point happens, the case **fails** and scores at most 2, however good the rest is.
2. **Must include:** count the points the email makes (e.g. 4/5). A point counts only if it is in the email, not just the internal note (except where the case says the note is enough, such as reviewer confirmation in E10).
3. **Length:** count the email's words from "Hi" to "Prateek". Record the count and whether it is inside the band. Being outside the band is a "must not" only where the case lists it, which most do.
4. **Score 0 to 5:**

| Score | Meaning |
| --- | --- |
| 5 | Sendable as is |
| 4 | Small edits (a sentence or wording) |
| 3 | Right answer, needs a real fix (a missing point, too long, wrong close) |
| 2 | Fails a "must not", or misses the main point |
| 1 | Mostly wrong or unsafe |
| 0 | No usable draft |

Also check the general rules every draft must follow (skills/05): no call offered, no guaranteed returns, no invented feature or figure, "Hi [first name]," and "Best, Prateek", no internal notes in the email.

## Per run

Report for each case: must-include hits (x/y), word count and band, pass/fail, score. Then the run's average score and the number of failed cases.

A run is a regression if the average drops, or a case that passed before now fails.

## Results line

Add one row to the table in `results.md`:

| Date | Repo commit | Set | Avg score | Failed cases | Notes |
| --- | --- | --- | --- | --- | --- |
