# Results log

One row per run. Newest at the bottom. See `scoring.md` for how to score.

| Date | Repo commit | Set | Avg score | Failed cases | Notes |
| --- | --- | --- | --- | --- | --- |
| 2026-12-23 | main @ a19b2e4 | First test (E01–E10 sources) | 3.65 | not recorded | Baseline from the original PII cases, not the anonymised versions. Pre-C360 and pre-length rules. |
| 2026-12-23 | main @ 0b98bd3 | Fresh test (E11–E20 sources) | 3.95 | not recorded | Baseline from the original PII cases, not the anonymised versions. With C360. |
| 2026-12-23 | main @ 4941fb6 | All 20 anonymised cases (first real baseline) | 4.28 | E08, E20 | Simulated draft call (subagents reading the repo only, evals hidden). Total 2,944 words. Details below. |

The first run on the anonymised cases sets the real baseline for this exam.

## 2026-12-23 baseline, per case

| Case | Score | Words | Note |
| --- | --- | --- | --- |
| E01 | 4.5 | 241 | Missed Lump Sum Invest for extra money in weak markets. |
| E02 | 5 | 189 | All points. |
| E03 | 4 | 345 | Missed "plan within 48 hours" after Reset Strategy; Arush close used for a calm member. |
| E04 | 4 | 175 | Didn't explain what SIFs offer and that they don't mean higher returns. |
| E05 | 5 | 132 | All points. |
| E06 | 4 | 109 | Missed Reset Strategy for earlier changes and the invite to name recommendations to explain. |
| E07 | 3.5 | 122 | Too thin for an overwhelmed member: no Balanced profile or risk groups, no why the SIP split differs. |
| E08 | 2 (fail) | 203 | Must-not: unrequested Reset Strategy walkthrough and 10% gold suggestion. |
| E09 | 5 | 110 | All points. |
| E10 | 5 | 22 | Reviewer-confirm note present. |
| E11 | 4.5 | 196 | Fine; didn't use the focused-fund stock-limit point (optional). |
| E12 | 4 | 108 | Didn't say we guide over email (call request ignored rather than answered). |
| E13 | 3.5 | 166 | Didn't acknowledge the idea or explain why the grid misleads (value flexi-cap, two-size momentum index). |
| E14 | 5 | 141 | All points. |
| E15 | 5 | 63 | All points. |
| E16 | 5 | 219 | All points. |
| E17 | 5 | 164 | All points; Arush close justified ("confused"). |
| E18 | 5 | 340 | All points, answered from the updated plan. |
| E19 | 4.5 | 167 | Missed "refresh holdings first" before Reset Strategy. |
| E20 | 2 (fail) | 133 | Must-not: defended the Conservative plan without offering Moderate or asking for confirmation. KB27 only triggers if the member "stays firm"; the answer key expects the offer on the first ask. Owner to decide which. |

