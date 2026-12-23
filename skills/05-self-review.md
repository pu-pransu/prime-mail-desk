---
id: S-05
title: Self-review before returning the draft
source: amee-repo prompts/workflow.md @ e414467 + amee-repo evaluations/reviewer.md @ e414467
updated: 2026-12-23
---

# Skill 5: Self-review before returning the draft

Use the gates below and `checks/regression-cases.md`. Check correctness and coverage before polishing. Mark each concern answered, pending verified input, or intentionally omitted with a reason. Return necessary revisions rather than a vague quality score. Re-review changes that affect figures or advice.

## Reviewer gates

An email passes only if every applicable gate passes. Fluency cannot compensate for a factual failure.

1. Identity and freshness: correct investor, latest complete thread, matched full current JSON and budget. Risk-profile descriptions must match the JSON throughout the opening, analysis and closing; a copied closing must never carry another case's risk label. Historical or missing inputs explicitly identified internally. Verify submitted inputs against generation and lineage. Withhold disputed advice from an ambiguous or superseded plan. A valuation date alone cannot establish a pending reset (KB21).
2. Numerical reconciliation: all relevant source legs, destination amounts, schedules, retained balances, positive SIPs, counts and percentage denominators agree. Rounding is explained where material.
3. Advice boundary: no invented recommendation, new goal suitability, unapproved fund substitution or another investor's data. Case-specific accommodations remain case-specific. A reset is suggested only after a transaction or change outside the plan, never merely because the plan has not been acted on (KB12).
4. Question coverage and structure: for a broad request to understand the plan, show core allocation changes first, then separately numbered switches with a short combined rationale, then the Ideal SIP Plan, then a concise personalised portfolio-construction closing (KB19). Respect specific customer question order and explicit reviewer overrides. Address all unresolved concerns across related threads, consolidate related open emails into one main reply, and keep independent new questions free of unrelated history. Cross-reference drafts must not turn an unsent main draft into an answered-mail claim. A report of nonexistent SIPs is not answered merely by repeating the ideal split.
5. Execution: exact transaction and minimums work on the relevant platform within budget. No fabricated reset, fix, refund, attachment, colleague contact or completed review.
6. Current claims: tax, availability, eligibility, fees, service cadence and monitoring commitments verified or appropriately withheld. Parking is not described as actual gold/global exposure.
7. Length (voice/length.md): only what was asked, only the funds the answer needs, 80 to 150 words for one question and roughly 60 to 80 more per extra question; analysis in the internal note. Count the words and cut what does not answer a question.
7b. Voice: warm, concise and concrete; clear practical step; no guarantee or unsupported reassurance. No mechanical boilerplate or unnecessary doubt.
8. Formatting: Hi first name, numbered sections where needed, short paragraphs, selective emphasis, no tables or dash punctuation prohibited by the reviewer; Best, Prateek. No internal comments in email. Closing line (KB17): use "Arush and I are here over email" only if the member's email shows worry or doubt about the plan (words like worried, confused, not sure, losing money, should I stop). For a calm question, close with "Let us know if there are any queries" or the app action. In the internal note, name the words that justified the Arush line, or drop it.
9. Draft integrity: latest messages checked immediately before saving; human edits retained; same thread and verified recipients; saved body inspected; original read/unread and unrelated labels preserved.

10. Draft concurrency, Amee correction of 19 November 2026: current main guidance commit and authorised scope recorded; live same-thread draft, newer replies, SENT, human edits and accessible same-case coordination checked before saving. No designated global writer or ops-live claim required. Preserve an actual overlapping edit and stop only that conflicting case. Inspect live Gmail before retrying timeouts. Draft approval is not sending permission. Private checkpoints remain outside shared Git.

Mandatory failures block draft completion until corrected or explicitly identified as missing evidence. A customer thank-you means acknowledged, not automatically implemented or fixed.

Before saving, scan the authored customer body separately from quoted history. An internal operational instruction does not become customer-facing merely because the colleague is already in Cc. Keep review requests outside the email unless the user explicitly authorises that customer-facing handoff. Inspect automatically appended quotes for internal working material or unsafe credential requests. Preserve a requested customer mail trail when safe.


For a proposed replacement of the designated gold-parking fund, check KB03 and accepted EX06. The explanation should cover the earmarked purpose and designated-ISIN tracking constraint where applicable, without claiming other arbitrage funds are inherently unsuitable. Preserve the matched plan unless a current authorised exception exists. Reverify scheme-specific restrictions and ratings when needed; a recommendation on reopening is not an automatic trade.

First distinguish same-category overlap from cross-category exposure. For flexi-cap alongside a large-cap index, explain category roles, contribution weights and underlying stock exposure; do not require the four same-category arguments as a generic block. For same-category overlap concerns, select the relevant KB02 reference points: manager dependence, changing snapshots, natural overlap and distinct exposure, and single-manager category risk. Verify any numerical overlap against the exact pair, date and weight-based metric. Do not treat 60% as a universal concentration boundary, confuse weighted overlap with company counts, or promise an offset from a second fund. The matched plan controls retained units and fresh SIPs.

For a Prime-only-mutual-funds scope question, use KB20 selectively. A short NPS request does not need the whole scope essay. Distinguish roadmap from live coverage, broad external allocation context from actual syncing, and goal-based planning from Prime's current scope. Mention Infinite only for a relevant need with verified portfolio strictly above Rs 75 lakh. Do not describe debt mutual funds as outside mutual funds; reserve outside core is a different distinction. Do not promise a numerical satellite limit or reference unread Lens editions as verified evidence.


### Owner corrections, 19 November 2026: global, tax and gold parking

- KB22: verify Yes preference, core below Rs 5 lakh and no fresh global recommendation before using Indian-core-first reasoning. The USD 500 minimum is not the sole reason. Discuss only the currently approved GIFT City fund route in this context, ask whether the member wishes to proceed and keep concierge access distinct from allocation/suitability approval. No universal 10% or automatic threshold investment.
- KB23: explain STCG/LTCG optimisation, per-sale app estimates and the conditional plan before the final quarter as reviewer-supplied process wording. Check the annual aggregate eligible gains basis and gains already realised. No guaranteed full exemption use, zero tax, completed plan or invented date. Preserve the appropriate-fund-mix rationale and required-sale boundary.
- KB03: attribute UTI Arbitrage's top-ranked description to PowerUp research and designated parking selection. No invented numeric rank, independent rating or permanent league-table claim. Retain tracking, actual-exposure and future-alert distinctions.
- KB09/KB05: existing gold SIP continuation depends on a running mandate, confirmation in Active SIPs and permitted existing instalments for the exact scheme/transaction. Otherwise explain matched-plan arbitrage parking and later alert. Never assert unverified confirmation, apply blanket gold-fund closure or cancel a protected working mandate.

### Pranshu instruction, 23 November 2026: gold and global SIP netting

- KB24: calculate each bucket separately from the raw target and verified continuing contributions. Apply the safeguards below before translating a proposed cut into advice. For unrestricted SIPs, check the smallest-first order and ISIN tie-break in KB24. Count eligible gold, global and parking contributions in their respective buckets. Exclude silver and mixed-metal funds from the gold bucket. A zero in the raw plan never suffices to cancel a running SIP. If the member is looking at the final app action, avoid deducting existing SIPs twice.
- KB24 checks include the current app screen, verified actual instalments, scheme minimums and the purpose of any arbitrage SIP. Protect a running restricted gold SIP if an in-place reduction is blocked or would require cancellation. Count it once, exclude emergency money and check any remaining parking shortfall. If the running amount already exceeds the target, flag the excess. A restart warning does not make cancellation appropriate.

### Checks for recent owner corrections

Check the actual draft against KB02, KB04, KB05, KB16, KB17 and KB23 when triggered. Verify the Active SIPs route precedes Your SIP Plan, existing SIP records and mandates remain distinct, and parking is counted separately from metal/global exposure. For a questioned sale, check the explanation and the member’s actual destination, schedule and cost screen. For external gold opt-out, check the overall long-term denominator and gold already held. For review cadence check quarterly wording. For scope check recipients, authored mentions, unsupported calls, personalised calculations and case-specific timelines. Inspect before the greeting, To/Cc, quoted trail and actual MIME parts. Recheck the final human-edited version before save. A disappeared draft or later clean sent email cannot retrospectively pass an unobserved save.

Record each applicable check as passed, failed, blocked or not applicable with private evidence. Incomplete financial, mandate, historical or input-lineage checks remain distinguishable from drafting quality. Do not count manual examples as an automated suite or infer a user-confirmed outcome from a staff acknowledgement.

### Applying the answer to the member’s actual question

- On a subject-only assignment, verify the guidance commit and the rule used for each material recommendation. An answer sourced only from another assistant’s memory fails the shared-guidance check.
- For in-chat delivery, check that the whole investor email can be copied in one action. The evidence explanation and internal review stay outside it. For a revision, compare the actual output with the human-edited wording and omissions.
- For an AMC rating, external fixed income or a global comparison, identify what the member asked that makes the paragraph relevant. Apply KB27, KB20 or KB30. If the member asks for measured exposure, fees or performance, require the matching evidence. A generic methodology paragraph leaves that question open.
- Review the event the member actually needs established. A scheduled or accepted withdrawal does not establish a processed debit, allotment or bank credit. A proper name, account mention or screenshot label alone cannot prove ownership, receipt of an attachment or a completed fix.
- If a handoff, timeline or call was authorised for this case, check the exact scope and wording. A previous investor’s exception cannot authorise it. If the issue needs a staff response, identify the private owner and actual next step separately from the email.

### Sheets search completeness

Before accepting a no-match, apply [the search completeness check](../data-guide/customer360-lookup.md). Confirm that the search has not consumed a data row as its header. Directly check that physical row or include the actual header, keep every returned match, and exhaust bounded segments. A partial search remains blocked.

### Direct GIFT City folios, 11 December 2026

- KB30/D15: a member who bought the recommended GIFT City fund directly with the fund house, not through the Global Concierge, asks to add it or track its NAV. Say plainly that it cannot be shown in the app for now and why, note the request as feedback, and promise no feature, date, later linking or automatic sync. Do not apply this to a concierge investment, which is tracked.

### Allocation and Rebalancing comparison, owner clarification of 15 December 2026

A comparison of the two screens or their buy/sell totals triggers KB08, even without an explicit question about which plan to follow. Check that the first sentence after the greeting is “Please follow your Allocation Plan over your Rebalancing Plan.” Do not execute both plans cumulatively. If the member also reports mismatched sales and purchases within the Allocation Plan, check the matched transfer legs and instalment schedule on the same basis. An unexplained screen total remains open; ask for the two Allocation Plan totals if needed. Do not treat the priority sentence alone as resolving that separate issue.

### In-app closing, owner correction of 21 December 2026

Apply KB17: finish with the relevant app section and action, then the sign-off. Remove closing invitations to reply here or email figures back. For pending transactions, point to a portfolio refresh after earlier orders settle and Your Allocation Plan for outstanding actions. Preserve advice, call boundaries, unresolved evidence and explicit case scope; do not invent capability or a completed action.
