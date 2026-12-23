---
id: KB24
title: "How do existing gold or global SIPs fit the Ideal SIP Plan's parking target?"
topic: gold-and-global
status: current
source: amee-repo knowledge/qa.md @ e414467
updated: 2026-12-23
---

# KB24 · How do existing gold or global SIPs fit the Ideal SIP Plan's parking target?

Pranshu's explicit instruction, 23 November 2026, describing how the app applies the Ideal SIP Plan. Process description supplied by a co-owner and checked against 12 current plan JSONs; not an independent code audit of the app.

**What the JSON shows.** When the gold preference is Yes, the SIP plan puts the whole gold target in the designated gold-parking fund, UTI Arbitrage (INF789FB1RG6, category COMMODITY_GOLD_OTHERS, group SILVER_AND_GOLD). When the global preference is Yes, the SIP plan puts the whole global target in Baroda BNP Paribas Arbitrage (INF251K01OT0, category GLOBAL_OTHER, group GLOBAL_US). The lump-sum global target uses Parag Parikh IFSC Nasdaq 100 Fund of Fund (INPPFASNDQ10). The member's own gold or global funds show 0% in allocationStrategy.sip. That 0% alone does **not** mean "stop this SIP".

**How the app treats running SIPs.** For each bucket, compare the plan's monthly target (the parking fund's share of the SIP amount, rounded to Rs 100 as the app shows it) with the total of the member's running SIPs in that bucket (Holdings tab, SIP_AMOUNT per fund, SIP_ACTIVE true):
1. Target higher than running SIPs: keep the existing SIPs and put only the shortfall into the parking fund.
2. Equal (difference under Rs 1): no change, and no new parking SIP.
3. Target lower than running SIPs: the calculation proposes a reduction. Apply the mandate and minimum checks below before giving instructions. For unrestricted, modifiable SIPs, reduce the excess starting from the fund with the smallest SIP. If the cut is larger than that SIP, cancel it and take the remainder from the next smallest. Compare per fund (all SIPs in one fund added together). Where two funds have the same SIP amount, the one whose ISIN sorts first (A to Z) goes first.

**What counts in each bucket.**
- Gold: gold funds only (category COMMODITY_GOLD). Silver and combined gold-and-silver funds are not gold; the plan normally gives silver 0%, and the member is guided not to invest further in silver.
- Global: any fund identified as global (GLOBAL_* or GIFT_* categories, including global non-core funds such as a Europe fund).
- A running SIP in the parking fund itself counts toward its bucket, whether or not other gold or global SIPs exist.
- A gold or global preference of No gives a target of 0, so the whole excess is reduced under rule 3.

First establish what the quoted number represents. Apply netting to the raw target once. If the member is reading a final app instruction which already accounts for a running SIP, do not subtract the SIP again. Compare amounts for the same month, bucket and screen. A missing instalment, a mixed metal fund and an emergency arbitrage SIP each require a separate check.

**Worked example (illustrative numbers, all mandates confirmed, unrestricted and executable).** Gold target Rs 10,000 a month. Running gold SIPs: Fund A Rs 5,000, Fund B Rs 5,000, Fund C Rs 3,000, Fund D Rs 8,000, total Rs 21,000, excess Rs 11,000. Cancel C (Rs 3,000, remaining cut Rs 8,000). A and B tie at Rs 5,000; the one with the earlier ISIN goes first and is cancelled (remaining Rs 3,000). The other is reduced from Rs 5,000 to Rs 2,000. D stays at Rs 8,000. New total Rs 10,000; no UTI Arbitrage SIP.
If instead the running gold SIPs were Rs 3,000 and Rs 4,000, both stay and a Rs 3,000 SIP starts in UTI Arbitrage.

**Boundaries.** Use today's Holdings SIPs; if they changed after the plan date, the current SIPs are what count. No minimum-SIP adjustment is applied to the surplus or to a reduced SIP for now; if a resulting amount is below the fund's minimum, flag it internally rather than inventing a fix. KB09's checks still apply before advising any cancellation: a restricted or grandfathered gold or global mandate may not be restartable. KB03 still applies: parking is not actual gold or global exposure, and we will alert the member when it can be moved. The Customer 360 tool's SIP plan view shows these per-bucket results (summary box plus per-fund actions) from 23 November 2026; the sheets carry only the raw JSON and Holdings, so apply this rule when reading them directly.

**Safeguards before using a KB24 result in a customer email.**
- The app screen wins on timing. Holdings is synced from the app's own portfolio table every 3 hours, so SIPs the member adds or edits in-app appear there after the next sync. If the member quotes or screenshots a SIP plan that differs from your calculation, follow the screen and flag the difference internally.
- SIP identification can be wrong (KB05). Holdings SIP_ACTIVE comes from MF Central data. Before telling a member to keep, reduce or cancel a specific SIP, ask them to check it in Active SIPs; do not assert it is running.
- Emergency money is not parking. A running SIP in UTI Arbitrage or Baroda BNP Paribas Arbitrage counts toward gold or global only when it is not the member's emergency corpus (KB18). If the plan lists that fund under segment EMERGENCY, or the member has said it is their reserve, leave it out of the bucket and flag the case.
- Never ask the member to start or keep a SIP below the fund's minimum. Small surpluses happen (for example a Rs 85 gap after rounding). If the shortfall or a reduced SIP is below the scheme's current minimum, do not put that amount in the email; flag it for a human decision.
- A working restricted gold SIP takes precedence over the calculated cut. First look for an in-place reduction on its original platform. If a reduction is blocked or requires cancelling and registering again, keep the working SIP, count its actual continuing contribution once, and fund only an executable positive parking shortfall. If that leaves contributions above target, flag the excess for review. Never recommend cancellation solely to make the calculation balance. For a restricted global SIP verify modification and replacement first under KB09. A stale entry or failed debit needs separate verification. The 30 November owner correction supersedes the 23 November cancellation wording for a working gold SIP.

## Checks

None recorded yet. The learning step adds a check question here when a reviewer correction touches this answer.
