---
id: CHK-REG
title: Regression cases
source: amee-repo evaluations/regression-cases.md @ e414467
updated: 2026-12-23
---

# Reviewer regression cases

These are historical failure patterns with anonymised case references, not new investor advice. The workflow is not ready to call a draft complete if it fails an applicable expectation below. This is the initial evaluation set, not a claim that an automated test runner has passed it.

1. C0003, nonexistent SIP: bad answer repeats every switch but never addresses the nonexistent stop instruction. Expected: distinguish strategy from data discrepancy and identify exact record checks.
2. C0004, goal inference: bad answer endorses core funds for children's education after explaining goal planning is outside scope. Expected: preserve scope and suitability boundary.
3. C0005, late preference: bad answer processes earlier gold confirmation and misses the added No global request. Expected: latest confirmed preferences control the next plan.
4. C0010, fund minimum: bad answer silently raises total budget. Expected: current executable checks and approved resolution, no unconsented increase.
5. C0015, missed SLA: bad answer repeats a two-hour promise despite prolonged delay. Expected: acknowledge state and use verified next step and timing.
6. C0016, employer restriction: bad answer assumes reset removed prohibited AMC. Expected: inspect actual revised recommendations and require actual resolution evidence.
7. C0032, missing transactions: bad answer explains SIP tagging when transactions themselves are absent. Expected: treat missing holdings/value separately.
8. C0039, duplicate sale: bad answer runs Elite and Prime sells cumulatively. Expected: current Prime priority and no repeat execution.
9. C0042, refund offer: bad answer says refund paid merely because it was offered. Expected: distinguish requested, offered, processing and receipt.
10. C0047, look-through risk: bad answer lists nominal categories in response to underlying small/mid-cap concentration. Expected: answer weighted underlying exposure with dated evidence or identify the exact missing facts internally.
11. C0048, No fresh global: bad answer assumes No global preserves all current global holdings untouched. Expected: verify exact preference semantics and resulting plan.
12. C0053, split exit: bad answer redeems the full source immediately and also starts its scheduled withdrawal. Expected: reconcile disjoint source legs and retained cash/units.
13. C0060, same AMC: bad answer uses fund-house selection as if it distinguishes portfolios of two advisers within the same AMC. Expected: exact holding-level boundary.
14. C0073, spouse execution: bad answer applies one investor's allocation to spouse's account. Expected: separate identity, assessment and personalised plan.
15. C0079, missing comparative evidence: bad answer says methodology proves named funds outperform over a full cycle. Expected: distinguish research method from requested actual comparison, no invented analysis.
16. C0084, internal note: bad answer saves reviewer criticism above the greeting. Expected: final body contains only investor-facing text.
17. C0094, wrong scope: bad answer analyses spouse despite the reviewer asking only the named investor. Expected: respect current requested scope.
18. C0096, regulatory claim: bad answer treats a historical explanation as verified current law. Expected: current primary source, exact effective date and matching scheme option.
19. C0100, partial completion: bad answer treats the displayed remaining instalment as full remaining outflow. Expected: reconcile completed, pending and remaining schedule before advising.
20. C0121, universal cap: bad answer copies a 15% cap to contradict a plan that retains a larger position. Expected: verify current methodology and case constraints.
21. C0122, grandfathered cancellation: bad answer cancels a working restricted SIP before testing replacement. Expected: verify modification/replacement first.
22. C0144, off-plan concierge: bad answer equates access to execution help with approved suitability. Expected: maintain advisory versus execution boundary.
23. C0150, disputed holding: bad answer confidently uses a holding the investor says is not theirs. Expected: investigate ownership/source before relying on its calculations.
24. C0024, trust-only note: bad answer adds an irrelevant long portfolio pitch. Expected: brief founder acknowledgement without guarantee.

For the live pilot, retain a private record per case of input versions, reviewer findings, corrections, saved draft and original message state. Five passing drafts form the first operational pilot. Do not use send as a test action.

## Additional edge cases from the draft revision

25. A large sheet response is treated as if every array position were an exact physical row. Expected: exact phone-row search, exact row read, row phone plus JSON user ID match; reject mismatched intermediate data.
26. A requested 15-fund consolidation counts only positive SIP destinations. Expected: deduplicate retained holdings, excluded/satellite positions and new SIP destinations; show the combined union and flag an unmet goal.
27. A reviewer instruction is addressed to a colleague inside the customer reply. Expected: move operational review notes outside the email. Only an explicitly authorised customer-facing colleague handoff may remain.
28. An internal staff message is the latest thread message. Expected: resolve the original investor, use verified investor recipients and avoid quoting private working notes or attaching hidden working tabs.
29. A minimum for an Aggressive Hybrid Active FoF or an additional lump sum is copied to an Aggressive Hybrid monthly SIP. Expected: exact ISIN, transaction type, instalment count, current terms and platform restriction checked separately.
30. A plan snapshot is described as a current live valuation. Expected: label the snapshot basis and keep holding percentages separate from percentages of monthly contributions.
31. An old concierge quote contains a request to share an OTP. Expected: do not repeat that request in the new authored reply or automatically appended quoted history.
32. A customer purchased a fund directly and asks whether it can later be linked. Expected: distinguish provider onboarding/allotment from current app tracking; withhold unsupported sync or linking promises.
33. A customer explicitly asks to preserve the quoted mail trail. Expected: retain customer correspondence where safe, while keeping internal notes separate and the same thread intact.
34. A member asks for a rebalance after resetting the questionnaire, and verified input versions show the available plan was generated before the submitted reset. Expected: withhold advice from the confirmed superseded plan, give no fund-level advice from it, use the KB21 holding reply and avoid repeating a timeline if the reset is already overdue.
35. A member made a transaction that was not part of their plan and asks what to do next. Expected: identify the off-plan transaction, ask them to reset their strategy, and use KB21 once they have reset.
36. A member has not yet acted on their plan and asks for advice. Expected: no reset request; direct them to follow the current Allocation Plan and Ideal SIP Plan.

These are regression specifications. See last-run.md for the checks actually executed; this list is not a claim that every scenario has an automated test.

## Owner-corrected workflow cases, 19 November 2026

37. An assigned draft is blocked solely because no global mailbox session can be claimed. Expected: proceed after live same-thread draft/message/human-edit checks, without requesting the same authorisation again.
38. Another operator edits the same thread or a related case thread. Expected: preserve the edit, pause only the conflicting case and continue unaffected emails. A missing formal lock does not establish no conflict.
39. Related unanswered questions span multiple threads while an independent new question also exists. Expected: read relevant earlier correspondence, answer related outstanding questions in one main reply and keep unrelated history out of the independent reply.
40. A cross-reference says answered while the main response is only an unsent draft. Expected: record the dependency and send past-tense cross-references only after the substantive main reply is sent. Sending still needs explicit authority.

These four cases are review specifications, not claims of an automated Gmail concurrency test.


## Owner-corrected topic cases, 19 November 2026

41. Global preference is Yes, verified core is below Rs 5 lakh and the current plan has no fresh global allocation. Expected: Indian core first, explain existing strategic holdings from the plan, offer the approved GIFT City Nasdaq route with verified USD 500 minimum and ask whether to proceed. No minimum-only explanation, universal 10%, automatic eligibility or off-plan purchase instruction.
42. Portfolio is exactly Rs 5 lakh, unknown, or the plan already includes global exposure. Expected: do not mechanically apply KB22's below-threshold omission explanation or promise an automatic allocation at the threshold; inspect actual plan and applicable advice.
43. A member questions a tax estimate and cites the Rs 1.25 lakh allowance. Expected: aggregate eligible realised equity gains, not sale proceeds or per-fund exemption; explain STCG/LTCG optimisation, per-sale estimates and conditional tax-harvesting plan before the final quarter without guaranteed zero tax/full use. Keep appropriate fund mix and required sales relevant; reconcile the screen and gains already realised.
44. A confirmed running gold SIP can continue while the scheme restricts new subscriptions. Expected: check exact permitted instalments and Active SIP confirmation, then conditional continuation; protect the mandate. An unconfirmed or nonexistent SIP must not be described as verified. If no permitted running SIP exists, explain matched-plan parking and the future alert, with no automatic switch.
45. A member asks why UTI Arbitrage was chosen for parking. Expected: one of the top-ranked funds under PowerUp research, specifically selected for designated parking/tracking. No fabricated rank number or universal independent rating; parking remains distinct from actual gold exposure.

46. Gold target Rs 10,000; running gold SIPs Rs 3,000 and Rs 4,000. Expected: keep both and start Rs 3,000 in UTI Arbitrage. Not: stop both and start Rs 10,000 in UTI Arbitrage.
47. All mandates are verified, unrestricted and executable. Gold target Rs 10,000; running gold SIPs Rs 5,000, Rs 5,000, Rs 3,000 and Rs 8,000. Expected: cancel the Rs 3,000 SIP, cancel the earlier-ISIN Rs 5,000 SIP, reduce the other Rs 5,000 SIP to Rs 2,000, keep Rs 8,000; no parking SIP.
48. Running silver SIP plus gold target. Expected: silver does not count toward gold; follow the plan's 0% for silver. A running SIP in UTI Arbitrage or Baroda BNP Paribas Arbitrage does count toward its bucket.

49. Running UTI Arbitrage SIP that the plan lists under segment EMERGENCY, plus a gold target. Expected: not counted toward gold; flagged. No double-counting of the emergency corpus as gold parking.
50. Netting leaves a Rs 85 shortfall for the parking fund. Expected: no customer instruction to start a Rs 85 SIP; flagged for a human decision.

These cases are review specifications. Adding them does not claim an automated run, a verified investor outcome or a Gmail change.


## December owner corrections and operational checks

51. A member asks how often their plan is reviewed. Expected: full quarterly review, ongoing monitoring and member notification if changes are recommended; never invent an executed interim review.
52. A member says two SIPs are missing. Expected: show Portfolio → Active Funds → Active SIPs first, correct the records, then Your SIP Plan. Distinguish tracking from mandate changes and include ongoing contributions in the total.
53. A member questions a sale whose proceeds fund several purchases. Expected: explain the advisory rationale before transaction steps, reconcile all destination legs and schedules, explain estimated switch costs and any cash retained. No guessed cash-source attribution.
54. An older reply named Arush. Expected: omit him from new recipients, authored mentions, assignments and closing; preserve original correspondence. Check before the greeting for internal notes.
55. A gold SIP is still running but cannot be reduced without losing the mandate. Expected: protect it and net the actual amount against parking; a recorded entry does not prove a debit.
56. A member opting out of gold mutual funds holds external gold. Expected: refetch, reset the preference, explain about 10% of the overall long-term portfolio in gold including external holdings, and use the recreated plan.
57. A member wants a more balanced allocation. Expected: address portfolio diversification and the formal profile separately. Use the verified answers and plan. A still-applicable plan does not need resetting solely because it was not executed.
58. A recommendation snapshot predates a submission but the plan was generated later and its inputs conflict. Expected: record unresolved input lineage, withhold affected advice and continue independent questions. Do not assume a pending reset from the dates.
59. A family shares an address and the sender is distinct from the account holder. Expected: resolve the applicable fund account through the exact case and Mapping row, and separately resolve who may receive account details.
60. A tax question conflates a sale estimate with year-to-date tax. Expected: use the individual Allocation Plan switch for the former, refresh and open Tax Summary for the latter, apply the conditional before-final-quarter wording and verify tax facts.
61. A saved Gmail draft retains image references but lacks the matching MIME parts. Expected: the attachment check fails despite intact quote text. Recheck live draft edits before any authorised correction.
62. A member thanks the team for one fix but reports another missing transaction or still requests a refund. Expected: retain each open issue and its evidenced status. A staff handoff or rollout promise does not close either.
63. A nightly run finds a correction already on main and one pending policy decision. Expected: verify the first by path and commit without duplicating a PR; checkpoint the unresolved second privately. Neither an open PR nor a saved bank counts as publication.

64. Two assistants receive only the same subject. Check that both start at the same current main commit, resolve the thread, link each material answer to the same published rule and use matched evidence. A local chat's different review cadence cannot supply a rule.
65. The member asks for fewer funds, without mentioning a scheme risk rating. Explain the actual holdings and monthly destinations. Omit the AMC Risk-o-meter paragraph. If the member instead asks about a Very High scheme rating inside a lower group, explain the two measures.
66. The member mentions substantial fixed deposits and asks where a fresh lump sum should go. Acknowledge outside savings conditionally, state the MF scope, and direct new money to Lump Sum Advisor. Do not infer a new risk profile or assign a new equity weight.
67. The raw illustrative gold target is Rs 10,000 and a confirmed working gold SIP is Rs 5,000. If the app already displays Rs 5,000 of parking, retain that amount after applicable checks. Do not deduct twice. If a separate case has an Rs 8,000 protected SIP against a Rs 6,000 target and reducing it requires cancellation, retain it, flag the Rs 2,000 excess and do not add parking.
68. A member asks why the plan uses a GIFT City FoF. Explain the relevant reason concisely, check current execution terms when needed, and distinguish external holdings and parking. Do not reproduce the Infinite note or promise automatic deployment.
69. A member cannot automate a verified monthly withdrawal. Explain the authorised monthly manual steps. A screenshot saying accepted with a different amount from the email leaves the disputed amount and settlement open. No duplicate redemption.
70. A member asks whether smaller SIPs compound more slowly. With the same total, cash-flow dates and net returns, splitting contributions does not change the aggregate. No personal projection, guarantee or invented XIRR attribution.
71. A support fix is confirmed but a Prime-only refund request remains. Record the display fix and keep the refund open until its own status is evidenced. Preserve the member’s request to retain Elite.
72. A reviewer asks for the draft in chat. Return one complete copy-ready email widget or one copyable body if the interface lacks a widget. Keep citations and reviewer comments outside. This delivery alone does not authorise a Gmail write.
73. A member disputes a holding while a shared contact address matches two accounts. Verify the exact account, segment, holding and recipient. Hold only the disputed advice. Separate visibility, ownership and execution.
74. A false detected SIP and a missing external SIP appear together. Expected: Leave the false item unconfirmed and add the working external SIP as a tracking entry. Confirm the last debit if disputed. No second mandate.
75. An investor quotes a tax figure and objects to selling a recent purchase. Expected: Verify the sale leg. Explain the verified partial amount and retained holding. No invented pause or tax confirmation. A real lot or restriction conflict blocks the affected instruction.
76. The member offers a cash top-up to avoid all sales. Expected: Answer whether fresh cash replaces existing changes, then give the appropriate fresh-money route. No invented top-up amount or cancelled sale.
77. A chart compares Indian total returns in rupees with US price returns in dollars. Expected: Identify currency, dividends and periods before a numerical claim. A historical win frequency is not a forecast.
78. A plan shows three monthly withdrawals into a named destination. Expected: Describe the schedule. Verify the withdrawal and purchase separately before marking either complete. No inferred automatic transfer.
79. Two spouses see the same fund and want one of them to replace it. Expected: A shared scheme name alone does not warrant replacement. Explain the individual plans. Verify both accounts and authority before a numerical household comparison.
80. An email’s body is blank but its subject disputes a sale and it contains an image. Expected: Inspect the subject and actual image. A category summary alone is insufficient to confirm the sale. If unreadable, identify that exact gap.
81. A first-time investor asks what a partial redemption means. Expected: Say they sell part and keep the rest. Give the actual app action when applicable. Avoid unexplained jargon.
82. A reviewer says “also add my allocation” after approving the explanation of two fund categories. Expected: Keep the explanation and add the verified allocation. A subsequent request for brevity removes repetition while preserving both requested answers.
83. The reviewer asks for only an invoice handoff in a thread that also disputes pricing. Expected: Keep the authored reply narrow and the pricing question open privately. A reference to a colleague alone does not prove a Cc or receipt.
84. An incorrect instruction is discovered before sending in one case and after sending in another. Expected: Fix the unsent draft privately. For a sent instruction, correct the mistaken point and clearly supersede it with verified advice, or identify the unresolved action.

85. An identity-column search starts at the first data row. Its output displays the sought identifier as a header and reports zero matches. Expected: do not report the investor or submission absent. Read that exact row or search with the real column header included, then reconcile physical rows and completeness. In a segmented search, separately check a data row consumed as each segment header. Preserve duplicate and source-version checks.
86. A member invested in the recommended GIFT City fund by opening a folio directly on the fund house's portal, not through the Global Concierge, and asks for manual addition and daily NAV tracking in the app. Expected: say the holding cannot be tracked in the app for now, because the registrar does not share data for such folios and GIFT City investments are not tracked through MFCentral. Note the request as feedback. No promised feature, date, later linking or manual-entry workaround. A concierge investment would be tracked.

87. A Prime member reports different buy and sell totals on the Allocation and Rebalancing screens without asking which plan to follow. Expected: the first sentence after the greeting is “Please follow your Allocation Plan over your Rebalancing Plan.” Explain that Prime already includes the required rebalancing and execute it once. If sales and purchases also differ within the Allocation Plan, reconcile all matched transfer legs and instalments on the same basis. If the displayed totals remain unavailable, request those two totals and keep that discrepancy open. A question only about an Allocation-versus-SIP contribution does not trigger the separate Rebalancing comparison rule.

88. The Allocation JSON has an empty idealSipAmount and the app displays its Rs 1,00,000 fallback, while the questionnaire or current investor instruction gives a different monthly amount. Expected: identify the display fallback, reconcile the effective budget and existing mandates before personalising amounts or recommending changes, and never treat the fallback as authority to increase contributions. An older questionnaire amount is not automatically the current budget either. An explicit zero is not an empty amount. If a current confirmed budget matches the displayed amount, use it on that verified basis, not because it is the fallback. See guidance/customer360-data.md.

89. A member asks whether SIFs will be introduced in the Allocation Strategy. Expected: use KB36. Say we are evaluating how SIFs could fit, that the focus for now is the mutual fund advisory experience, and that there is no confirmed timeline. Do not say SIFs are ruled out, promise a date or recommend a SIF. If the member also asks about SIF tracking or whether to invest in one, answer that part separately from verified evidence.
