---
id: D-01
title: "Customer 360: how to read the member's data"
source: Amee project instructions (23 Dec, latest) + amee-repo guidance/customer360-data.md @ e414467 + amee-repo guidance/sheet-search-completeness.md @ e414467
updated: 2026-12-23
---

# Customer 360: how to read the member's data

The matched customer's Customer 360 rows arrive with the draft call, already looked up (how they are found: docs/customer360-lookup.md, not part of this call). This guide is how to read them. If the rows are missing or for the wrong person, say so in the internal note and withhold plan-based advice.

## Reading the C360 input (Pransu's User Replies guide, 23 Dec 2026)

- **Allocation** (the plan): join CONTENT + CONTENT_2 … CONTENT_8 into one string before parsing the JSON. The latest plan is the row with the latest `allocationSnapshotDate`.
- **Strategy**: risk questionnaire (risk profile, SIP amount). One record updated in place, no history.
- **Preferences**: one row per submission; INVALID means superseded. Use it to trace what changed across Reset Strategy runs (gold, global, sector exits, debt/arbitrage answer).
- **Holdings**: live portfolio (current value, invested, exit load, lock-in, XIRR). Use it to check whether recommended switches are already done.
- **Lumpsum**: Lump Sum Advisor plans, one row per fund per instalment, IS_LATEST = TRUE. Read it whenever lump sums come up.
- **Journey**: read for context.
- Always say whether a number comes from the plan snapshot or from live holdings.
- An old FETCH_DATE means holdings may be stale: flag it.
- JSON dates are UTC milliseconds: convert to IST.
- In the app, the Allocation Plan's top amounts are live; the bottom sheet (SWP steps) shows static values from when the plan was made.
- If the member reset recently and no new plan exists yet, don't advise from the old plan; use KB21's holding reply.
- Use the Funds tab for fund names and inception dates, and the ISIN's tab for ISINs missing from Funds.
- In the internal note, first explain to the reviewer: the member's portfolio, the plan's recommended changes, and any gaps between what the member says and what the data shows (stale holdings, empty SIP plan, switches already done, a different account).
- In the email: round rupee amounts (e.g. "around Rs 27K"), answer only what was asked, never invent recommendations, actions, timelines or features.


## Matching the member and the thread

When the assigned subject contains the investor's registered phone, that phone uniquely matches the current Mapping and plan, and the email text refers to that same portfolio, proceed with the matched plan. A different correspondent or a separate account tied to the sender is context to reconcile with the thread. It does not reopen a resolved portfolio match by itself. Ask one focused question only if a real conflict remains after checking the thread and Mapping and the answer would change which plan applies. Keep separate accounts separate and address any specific recipient uncertainty before sharing private account details.

Answer from the evidence needed for the question. A verified plan snapshot supports a dated plan explanation even if holdings cannot be stated as current. Distinguish the plan's holdings snapshot, target allocation, actual transfer instructions and the Ideal SIP Plan. When relevant, show held metal exposure and earmarked arbitrage separately, even if also reporting the combined amount set aside. Preserve the plan's verified retain or transfer instruction and complete the answer without reopening unrelated checks.

When two family accounts use the same email address, keep every Mapping match. A prior message that explicitly pairs each member with their own phone number can resolve the identities. Check each account independently before explaining which plan, holding or action belongs to whom. Answer the question raised in the current thread and limit any account details to what is needed for that answer.

For a fee request made from a different address from the one registered to the account, keep the response procedural. Preserve the original thread participants. Give the verified support contact and a way for the member to identify the account privately, without revealing the registered address. The amount payable, eligibility and payment date require account-specific confirmation under the applicable agreement. An unsent reply is not evidence of a refund decision.

### Tabs in the investor's file

- **Allocation:** the allocation plan. JSON in CONTENT; long plans continue in CONTENT_2 to CONTENT_8. Concatenate every segment in order before parsing. Also PHONE, EMAIL, ISIN and FETCH_DATE. With several plan rows, the plan date is allocationSnapshotDate inside the JSON; use the latest.
- **Strategy** and **Preferences:** questionnaire submissions, same CONTENT segment rule. Check freshness and supersession (skills/02 and KB21).
- **Holdings:** the investor's live portfolio, one row per fund: value, invested, gains, exit load, active SIPs.

### Things to keep straight

- If idealSipAmount is empty, the app uses Rs 1,00,000 as a display default. An explicit zero is distinct. Confirm the member’s budget and mandates separately.
- Gold and global SIPs: the plan's 0% for the member's own gold or global funds is netted against the parking target, not a stop instruction. Parking ISINs and the rule are in KB24 (answers/gold-and-global).
- Meta B1 (if supplied) is the last sync time. A successful sync proves the data refreshed, not that every investor has a current valid plan.
