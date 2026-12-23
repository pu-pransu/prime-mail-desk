---
id: S-02
title: Read and reconcile the plan
source: amee-repo guidance/operating-guide.md @ e414467 + amee-repo guidance/json-review.md @ e414467 + Amee project instructions
updated: 2026-12-23
---

# Skill 2: Read and reconcile the plan

Use whenever the answer depends on the customer's plan or holdings. Data layout is in `data-guide/`.

## Read and reconcile the plan

Read the complete investor-matched source using the Sheets-first route in [Customer 360](../data-guide/customer360-lookup.md) and the version checks in plan reconciliation (this skill and [KB21](../answers/plans-and-execution/KB21-what-if-the-member-asks-for-advice-but.md)). Read both the exact row and JSON identity, all split content and the current included inputs. A confirmed supersession or ambiguous input lineage blocks the affected advice. Use independently verified parts of the case where they are sufficient.

Read existing-portfolio and SIP branches and all transfer legs. Reconcile repeated source outflows and retained amounts. Distinguish full exits, partial reductions, retained holdings, fresh contributions, core and excluded holdings. Deduplicate scheme variants deliberately; disclose whether counting positions, distinct schemes or positive SIP destinations. Keep the denominators for existing portfolio and monthly contributions separate.

Explain source, destination, amount, schedule and purpose of each relevant switch. Do not infer tax amounts or fund names from undocumented flags or ISINs. A risk grouping in a plan is not the same as an AMC scheme Riskometer. Do not call equity safe because it sits in a relative lower-risk group.

## Analyse

Read every relevant JSON branch and transfer leg. Reconcile source totals, retained balances, counts and SIP total. Identify the purpose supported by the plan. Distinguish evidence from interpretation. For implementation restrictions verify exact current requirements. Do not design a substitute portfolio merely to fill a missing plan.

## Plan and explanation (Amee project instructions)

Read full lumpsum/sip/recommendation, all legs/exclusions/schedules. Verify identity, plan/version, risk and budget. Reconcile outflows/inflows/retained balances, SIP totals and denominators, including cash already invested and net proceeds. Count existing holdings, post-transfer holdings, positive SIPs and their union separately. Separate core/excluded, targets/transfers and units/contributions. Zero SIP is not a sale. No guessed names/flags or historical maths from current data.
For broad plan questions explain before/after allocation, each relevant switch's source/destination/amount/schedule/purpose, combined effects/retained units, then Ideal SIP total/split and construction rationale. Explain fund count through roles/diversification, no false combined count or unsolicited four/five-fund coordinated revision. Overlap needs dated weighted evidence, no universal threshold. Risk-o-meter only if raised directly/indirectly. Use the relevant bank closing.

## Plan reconciliation checklist

1. Record the lookup source, user match, plan version/hash, snapshot, generated/updated time, risk and budget. Match complete submissions to the plan by identity and evidence of incorporation. A confirmed superseded plan cannot supply advice. A snapshot before submission, generation after submission or similar output does not alone prove inclusion. Hold the affected advice when lineage conflicts or cannot be resolved (KB21 and the existing decision workflow).
2. Parse the whole payload. Inspect allocationStrategy.lumpsum, allocationStrategy.sip, allocationStrategy.recommendation, every group/category/fund allocation, and every lumpsumRecommendations source and target leg. Include tags, reasons, notes, exclusions and restrictions.
3. Map scheme names through verified metadata. Keep Direct/Regular, Growth/IDCW and distinct ISIN positions clear. Never guess a scheme from an ISIN alone.
4. Compute each source's aggregate outflows across all records, each destination's inflows and the retained balance. A source repeated in several legs must not be sold twice. Reconcile one-time versus SWP portions and instalments against the total.
5. Keep core and excluded holdings separate. Confirm each percentage denominator. An excluded holding can have a weight relative to core value without belonging in the core 100% total.
6. Distinguish targets from the result of currently recommended transfers. Deferred sales and lock-ins can leave actual post-transfer weights above or below target. Explain the real transition, not an imaginary immediate target portfolio.
7. For counts, record existing positive holdings, post-transfer positive holdings, positive SIP destinations and the union. State whether counting positions or distinct schemes. Partial reductions remain holdings. Zero fresh SIP is not a redemption.
8. Reconcile all positive SIP rupees to the stated monthly budget. SIP percentages describe new contributions, not the existing corpus. Check current mandates and plan metadata separately, especially where a member disputes an active SIP.
9. Classify actual gold/global exposure separately from parking earmarked for them. A multi-asset fund is not wholly gold; category labels alone do not establish look-through market-cap exposure. For SIPs, net the member's running gold and global SIPs (Holdings) against the parking fund's monthly target before stating any gold or global SIP action (KB24). A 0% gold or global fund in allocationStrategy.sip is not by itself a stop instruction.
10. Verify execution constraints when material: scheme, platform, mode, transaction type, currency, initial/subsequent minimums, restriction, fees, schedule and budget. Protect grandfathered SIPs from unexecutable cancellation advice. Purchase availability is not approval of an advisory substitute.
11. Reconcile completed transactions and refreshed holdings before recommending outstanding actions. Do not repeat an action merely because an app banner remains visible.
12. Save calculations and unresolved issues privately. Produce a short internal explanation and a separate complete customer email. No internal comments or verification labels belong in the email body.

13. Reconcile source proceeds, earlier purchases, fresh cash, actual withdrawals and remaining balances to dated orders. Matching arithmetic alone cannot establish which cash funded a purchase. Preserve cash kept for expenses. Separate SWP registration, orders, units posted, withdrawals processed and bank receipt. A requested, accepted or staff-reported event cannot establish settlement.
14. For missing holdings or dashboard discrepancies, verify account/folio ownership, scope of the holding, category versus underlying market-cap exposure, same-screen numbers and the stated denominator. A mismatch supports reporting what differs; a backend cause, change of rank or affected allocation needs independent evidence.

15. Read numeric fields in their documented units. A stored fraction of 0.20 denotes 20%. Keep snapshot weight, target and permitted range distinct. Reconcile rupee amounts to each fund, source, category and the appropriate total. Track any rounding residual. A rounding-sized difference alone does not establish its cause. Use the fund master to distinguish a reporting count of schemes from the separate transaction positions.
16. A null destination provides no executable sell leg. An empty status or a zero SIP does not establish an explicit hold-by-preference instruction. A lock-in restricts execution. A false STCG flag cannot establish the tax on every unit. A review-after-completion flag or plan-duration field does not establish a future sale or a review date. Interpret undocumented flags only when supported by their current source.
17. For version conflicts, compare the changed questionnaire answer with the treatment of the affected holding in the generated plan. Record the valuation date, submission and generation separately. One matching output can corroborate a version. Multiple plausible submissions or conflicting exclusions keep applicability unresolved. A plan generated within a time window does not establish when the investor could see it.
