---
id: S-02
title: Read and reconcile the plan
source: amee-repo guidance/operating-guide.md + json-review.md @ e414467 + Amee project instructions; merged 23 Dec 2026
updated: 2026-12-23
---

# Skill 2: Read and reconcile the plan

Use whenever the answer depends on the member's plan or holdings. How the data is laid out: `data-guide/customer360-lookup.md`. Older-plan emails: `routing/handoffs.md`.

## Checklist

1. **Right plan.** Note the user match, plan date (allocationSnapshotDate), generated time, risk profile and budget. Match submissions to the plan. A confirmed superseded plan cannot supply advice. A snapshot before a submission or a generation time after it does not alone prove the submission was included. If lineage conflicts or can't be resolved, hold the affected advice (KB21) and answer the independent questions.
2. **Whole payload.** Read allocationStrategy.lumpsum, .sip and .recommendation, every group/category/fund allocation and every lumpsumRecommendations source and target leg, with tags, reasons, notes, exclusions and restrictions.
3. **Names.** Map schemes through the Funds/ISIN data. Keep Direct/Regular, Growth/IDCW and distinct ISINs apart. Never guess a scheme from an ISIN or a fund name or tax amount from an undocumented flag.
4. **Money flows.** Add up each source's outflows across all legs, each destination's inflows and the retained balance. A source repeated in several legs is not sold twice. Reconcile one-time versus SWP portions and instalments to the total.
5. **Core vs excluded.** Keep them separate and confirm each percentage's denominator. An excluded holding can have a weight relative to core value without being in the core 100%.
6. **Targets vs transition.** Deferred sales and lock-ins can leave actual weights above or below target. Explain the real transition, not an imaginary immediate target portfolio.
7. **Counts.** Count existing holdings, post-transfer holdings, positive SIP destinations and their union separately; say which you are counting. A partial reduction is still a holding. A zero SIP is not a sale.
8. **SIP budget.** Positive SIP rupees must add up to the monthly budget. SIP percentages describe new contributions, not the existing corpus. Check running mandates separately, especially when a member disputes an SIP.
9. **Gold and global.** Actual gold/global exposure is separate from parking earmarked for them. A multi-asset fund is not wholly gold. Net running gold and global SIPs against the parking target before stating any action (KB24); a 0% in allocationStrategy.sip is not a stop instruction.
10. **Executable.** When it matters, check scheme, platform, mode, transaction type, minimums, restrictions, fees and budget. Protect grandfathered SIPs from cancellation advice. Being purchasable does not make a fund an approved substitute.
11. **Already done.** Reconcile completed transactions and refreshed holdings before recommending outstanding actions. A banner still showing is not a reason to repeat an action.
12. **Cash and settlement.** Separate SWP registration, orders, units posted, withdrawals processed and bank receipt. Requested or accepted does not mean settled. Matching arithmetic alone doesn't prove which cash funded a purchase.
13. **Discrepancies.** For missing holdings or dashboard mismatches, check account/folio ownership, the holding's scope, category versus underlying exposure and the denominator. A mismatch supports reporting what differs; a backend cause needs evidence.
14. **Units.** A stored fraction of 0.20 means 20%. Keep snapshot weight, target and permitted range apart. A rounding-sized difference doesn't prove its cause.
15. **Flags.** A null destination is no sell leg. An empty status or zero SIP is not a hold instruction. A lock-in restricts execution. A false STCG flag doesn't establish the tax on every unit. A review flag or plan-duration field doesn't set a review date.
16. **Version conflicts.** Compare the changed questionnaire answer with how the plan treats the affected holding. Keep valuation date, submission and generation separate.

## Explaining it

- A plan risk group is not the AMC Risk-o-meter. Don't call equity safe because it sits in a lower-risk group. Mention the Risk-o-meter only if the member raises it (KB27).
- Explain fund count through roles and diversification. Overlap claims need dated, weighted evidence; there is no universal threshold.
- Don't design a substitute portfolio to fill a missing plan. No historical maths from today's holdings.
- Calculations and unresolved issues go in the internal note, never the email.
