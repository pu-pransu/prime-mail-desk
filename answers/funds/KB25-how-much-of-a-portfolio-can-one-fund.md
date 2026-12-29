---
id: KB25
title: "How much of a portfolio can one fund hold before the plan trims it?"
topic: funds
status: current
source: amee-repo knowledge/qa.md @ e414467
updated: 2026-12-23
---

# KB25 · How much of a portfolio can one fund hold before the plan trims it?

Pranshu's instruction, 25 November 2026, from a table the advisory team supplied that day ("Portfolio Amt Bkt" to "Base fund high exposure"). Process description of the plan engine's single-fund cap; checked against one current plan JSON, not an independent code audit.

**The cap by core portfolio size:**
- Below Rs 1 lakh: Rs 25,000 in one fund.
- Rs 1 lakh to Rs 2 lakh: Rs 50,000.
- Rs 2 lakh to Rs 2 crore: 22.5% of the portfolio or Rs 20 lakh, whichever is lower.
- Rs 2 crore to Rs 10 crore: 10%.
- Above Rs 10 crore: 5% or Rs 1 crore, whichever is lower.

**How it shows in the plan JSON.** A fund above the cap carries the sell tag CONCENTRATION_RISK and a highExposureTargetPercentage below the cap, with transfer legs (often an SWP) that bring it down to that target. A fund close to the cap can carry NEAR_CONCENTRATION_RISK without any transfer; that tag alone is not a sell instruction. Read the actual target and legs from the matched plan rather than computing a target from this table.

**How to say it (owner practice, Pransu, 29 Dec 2026).** Mention concentration only when the plan data carries the CONCENTRATION_RISK or NEAR_CONCENTRATION_RISK tag for that fund. Then give the fund's actual share of the portfolio from the data, for example "this fund already makes up about 22% of your portfolio, nearing concentration risk, so your new SIP money goes into other funds in the same category". Don't quote the cap table to the member. Without the tag, don't use concentration as the reason.

**Customer wording.** When a member asks why a large holding is being reduced, state the cap for their portfolio size in plain words, for example: "For a portfolio of your size, we don't let a single fund go above 22.5% of the portfolio." Then give the plan's target, the amount moving out and the amount retained. Do not present the cap as a SEBI rule or a guarantee, and do not imply every fund below it is automatically suitable.

**Relationship to other guidance.** The ghostwriting playbook's 15%/20% single-fund thresholds are a separate founder framing and are not the plan rule (flag CONC-001). Use KB25 in investor emails. KB16 still applies: explain each destination's role, and consider exit load and tax without inventing exact savings.

At a portfolio size on an ambiguous band boundary (including exactly Rs 2 lakh), use the matched plan’s actual instructions. Keep the boundary interpretation in CONC-001 until the owner resolves it. An advisory playbook’s separate warning/review thresholds do not set the plan engine’s limit.

## Checks

None recorded yet. The learning step adds a check question here when a reviewer correction touches this answer.
