# Changelog

Every knowledge change: date, files, what and why, who approved.


## 2026-12-29 · Learnings page runs skill 06

- skills/06-learn-from-feedback.md: new section 6, the test app's Learnings page runs this skill in bulk and saves approved changes to a branch for a person to merge.
- Approved by: Pransu (thread reply, 29 Dec 2026: "we should build this so that the repo learns from these iterations").

## 2026-12-29 · Timing worry gets the Arush line

- KB17, skills/05-self-review.md: a member worried about timing ("I keep buying at market peaks", "should I wait for a dip") counts as worried and gets the Arush closing line.
- Approved by: Pransu (thread reply, 29 Dec 2026).

## 2026-12-29 · Round 2 answers (with Customer 360)

- KB04, regression 52: gold and US held outside the app: about 10% gold and 5% global of the overall portfolio, same split of the monthly SIP, rest through the Ideal SIP Plan (SIP Plan → Ideal SIPs → Edit). Fixed rule. Eval E26.
- KB19: exact % per category → explain ranges first, post-switch mix only as reference (eval E27). Overlap → Portfolio Overlap feature at the bottom of the Portfolio page, no figure of our own (eval E28).
- app-guide/app-paths.md: Ideal SIPs → Edit; Portfolio Overlap; new investment not showing → refresh, then email us. Lump sum tool is always called Lump Sum Invest.
- KB26: money received at once → lump sum through Lump Sum Invest.
- KB17, regression 50, routing/handoffs.md: Arush is copied on every reply; a looped-in colleague is copied too. The test app adds Arush to every Gmail draft (PMD_ALWAYS_CC).
- voice/voice-and-format.md: answer "how are you" in one line.
- Approved by: Pransu (thread replies, 29 Dec 2026). Merged in PR #21; this entry was missed there.

## 2026-12-29 · Outside money and zero categories

- KB20: money outside mutual funds (EPFO, PPF, FDs) is not tracked; members tell us through the questionnaire (Reset Strategy), new plan within 48 hours.
- skills/05: "why is category X at 0%" checks both the Allocation Plan and the SIP Plan before answering.
- KB25 cap table stays as is until the advisory team sends a new one.
- Approved by: Pransu (29 Dec 2026).

## 2026-12-29 · Round 1 answers (10 blind drafts vs sent replies)

- KB11: short-term goal money: Prime is for long-term wealth creation; keep it separate in top-ranked debt or arbitrage funds from the app; no colleague handoff.
- KB16: reason for staggering switches over 3 to 5 months = market timing and volatility (not tax or exit load).
- app-guide: offer Replace a Fund only when the member insists after the explanation, or the first email firmly says they want to change.
- KB25: mention concentration only when the plan data carries the (NEAR_)CONCENTRATION_RISK tag; quote the fund's actual share, not the cap table.
- KB03: only UTI Arbitrage (gold) and Baroda BNP Paribas Arbitrage (global SIP) are parking; other arbitrage funds are just arbitrage and not recommended in the plan.
- voice: "Welcome to Prime!" only when the member stresses being new and compliments Prime.
- skills/05: checks for the 48-hour line after any Reset Strategy, and for "my plan looks Balanced" emails.
- Arush close unchanged (Pransu: worried or confused members should get it; the sent replies that left it out were the miss).
- evals: E24, E25.
- Evidence: round 1, 29 Dec 2026 (anonymised here; side-by-side kept outside Git).
- Approved by: Pransu (item-by-item answers, 29 Dec 2026).

## 2026-12-29 · Prateek's phrasing, Replace a Fund, Family Portfolio

- voice/voice-and-format.md: several questions open with "Let me take your questions one by one" + bold numbered headings; "I understand your concern about…" opener; "Yes, …"/"No, …" for yes/no questions; first-person advice with the why ("I would recommend… / I would not suggest… Let me explain why"); handoffs as "I am looping in @Full Name from our team…"; both closing lines are fine.
- KB17, skills/05-self-review.md: "Let us know if you have any other questions" accepted alongside "...if there are any queries".
- app-guide/app-paths.md: Replace a Fund (bottom of Your Allocation Plan) for members who still prefer a different fund after the explanation; Add Family Member path.
- product-facts/positioning.md: no Prime family plan (Prime is per person; family members don't get it through you), but the app's Family Portfolio lets members track family portfolios.
- evals: E22 (family portfolio), E23 (two questions + fund swap). Spot check 5.0 on E02, E21-E23.
- Not adopted: "As an Elite Prime member, you have access to…" framing (Pransu: rare, ignore). Arush close rule unchanged (Pransu: any worried member).
- Evidence: style test 29 Dec 2026 (10 blind drafts vs Prateek's sent replies, anonymised here).
- Approved by: Pransu (item-by-item replies, 29 Dec 2026).

## 2026-12-29 · Withdrawal "which fund to sell" goes to Sujeet

- routing/handoffs.md: a member who wants to take out an amount and asks which fund to sell gets a short reply looping in @Sujeet Yadav; no fund-level sell advice in the draft. Evidence: style test 29 Dec (anonymised), where the draft worked out the sale and Prateek's sent reply looped in Sujeet.
- evals/cases/E21 added.
- Approved by: Pransu ("that mail should have been passed to sujeet ... ingest that", 29 Dec 2026).

## 2026-12-29 · Admin view

- app/: admins (PMD_ADMINS in ~/.pmd/config.env) see everyone's dashboard numbers, everyone's On hold and an activity log. Others see only their own numbers, On hold and Recent.
- No knowledge content changed.
- Approved by: Pransu (asked for an admin view for two people, 29 Dec 2026).

## 2026-12-29 · Logins, sent/hold and dashboard

- app/: sign up with a @powerup.money email + password (hashed in ~/.pmd/users.json), then log in; this replaces the shared password. Every draft, save, sent and hold is logged with who did it.
- Mark as sent (checks Gmail first, asks to confirm if no reply is found) and Hold for later, with an On hold side list; each person sees only the threads they held (Pransu, 29 Dec).
- Dashboard: per person per day drafted / sent / on hold; daily count of "Elite Prime Investor" emails, counted the next day and frozen.
- No knowledge content changed.
- Approved by: Pransu (asked for logins and analytics, 29 Dec 2026).

## 2026-12-29 · Source log per paragraph

- SYSTEM.md: after the email, the draft call writes a `## Sources` block: one line per email paragraph with the repo files used, the Customer 360 fields used and why. Feedback that names a paragraph or source is treated as feedback on that source.
- app/: the page shows the sources table under the draft with a comment box per row; comments go back with the sources they point at on redraft; every round's sources and source feedback are logged in ~/.pmd/sessions, so the learning step can group feedback by file.
- Approved by: Pransu (asked for a log of what each answer referred to, 29 Dec 2026).

## 2026-12-23 · Test web app

- app/ (new): local web page for testing. Subject → Gmail thread (unread, earliest first) → Customer 360 match → draft → corrections → save as a Gmail draft. Safety checks from docs/server-requirements.md are in code. Every draft chain is logged in ~/.pmd/sessions for learning (outside Git).
- tools/draft.py now uses the same draft call (app/drafter.py). The repo cache lasts 1 hour instead of 5 minutes.
- docs/test-setup.md: setup steps (API key, Google sign-in, sharing on the office Wi-Fi). tests/: offline tests with fictional data.
- No knowledge content changed.
- Approved by: Pransu ("lets make it then", 23 Dec 2026).

## 2026-12-23 · Eval baseline and E20 answer key

- evals/results.md: first baseline on the anonymised set, 4.43/5, one must-not fail (E08).
- evals/cases/E20: answer key follows Pransu's decision (decision card, 23 Dec 2026): offer a different risk profile and ask for the confirmation email only if the member insists; a first ask gets the explanation of the current profile. KB27 already says this.
- Approved by: Pransu (23 Dec 2026).

## 2026-12-23 · Evals (the exam)

- evals/ (new): 20 anonymised test cases (E01–E10 from the first PMD test, E11–E20 from the fresh test), each with the email, plan facts where needed, must-include and must-not points, and a length band; evals/README.md (how and when to run), evals/scoring.md (0 to 5, fail on any must-not), evals/results.md (baselines 3.65 and 3.95 from the original PII cases).
- Expected points follow current owner decisions where they differ from Prateek's original reply (closing line, risk-profile confirmation, 48-hour first plan, older-plan emails, reviewer confirmation of colleagues).
- Not added to KNOWLEDGE_DIRS in tools/draft.py: the draft call must not see the answers.
- Why: a fixed test set to check whether each knowledge change makes drafts better or worse.
- KB17, skills/05, regression case 47, eval E01: "quarterly" and "periodically" both allowed for review timing (Pransu, 23 Dec 2026).
- Approved by: Pransu (asked for the evals folder, 23 Dec 2026).

## 2026-12-23 · Brain clean-up

- Removed operations text from Amee's setup that the draft call never does (Gmail saving, MIME parts, draft concurrency, ops-live, nightly review, chat widgets, sheet-search mechanics): rules/, skills/04-05, routing/handoffs.md, checks/regression-cases.md (9 cases dropped, renumbered), open-questions/flags.md (F024, F028, DOC-001 dropped; F029 resolved).
- Moved, not deleted: C360 lookup steps to docs/customer360-lookup.md; Gmail safety checks to docs/server-requirements.md (the server enforces them; docs/ is not read by the draft call).
- Merged duplicates: format and tone into voice/voice-and-format.md (was split across hard rules, voice and skills/04); the three overlapping plan checklists in skills/02 into one; the broad-plan order now lives only in skills/01; KB17 rewritten without the superseded Amee paragraphs; skills/05 owner-correction blocks replaced by pointers to the answer files that already hold them; repeated data notes in the data guide.
- Fixed conflicts: regression case on Arush and the old in-app closing now follow Pransu's 23 Dec closing rule. routing/handoffs.md: Strategy (risk answers) has no history in C360; only Preferences do.
- Fixed a broken link in KB20.
- No advice or answer content changed.
- Approved by: Pransu ("remove what you think needs to be removed, merge duplicates", 23 Dec 2026).

## 2026-12-23 · Closing-line check

- skills/05 gate 8: the "Arush and I" close needs words of worry or doubt in the member's email, quoted in the internal note; otherwise "Let us know if there are any queries".
- Why: fresh test, where one draft used the Arush close for a calm member. No new rule; this enforces Pransu's 23 Dec decision.
- Approved by: Pransu's existing closing decision (23 Dec 2026).

## 2026-12-23 · Member writes about an older plan

- routing/handoffs.md: when the member's email is about an older plan. If they ask why the plan changed, compare old and new questionnaire answers. Changed answers mean we explain. Identical answers with an unexplained fund difference mean the reviewer tags Sujeet. Missing older answers mean the reviewer checks them. Any other question about an older plan: answer from the latest plan.
- Why: fresh test, where plans newer than the email confused drafts.
- Approved by: Pransu (23 Dec 2026).

## 2026-12-23 · Risk-profile change requests

- KB27: a member who insists on a different risk profile can have it, but only after they confirm by email (audit trail for why the profile was chosen). Check question added.
- Why: fresh test case 10, where Prateek asked for this confirmation and PMD had no rule.
- Approved by: Pransu (23 Dec 2026).

## 2026-12-23 · Length rules

- voice/length.md (new): Pransu's length rules from the User Replies project plus test findings (answer only what was asked, name only needed funds, 80 to 150 words per simple question, analysis in the internal note, word count before finishing).
- examples/EX08-short-replies.md (new): three anonymised Prateek replies at target length.
- skills/05 gate 7 and SYSTEM.md steps 4 and 5 point to the length rules.
- Why: with C360 data, drafts ran 1.4x to 2.2x Prateek's length.
- Approved by: Pransu (rules from his project, 23 Dec 2026).

## 2026-12-26 · Fixes from the 10-email test

- KB17, voice/voice-and-format.md: owner decision on the closing line. "Arush and I are here over email" only for worried or unsure members; otherwise "Let us know if there are any queries" or the app action. Replaces Amee's "omit Arush" and "no invitation to reply" for PMD. Check questions added to KB17.
- app-guide/app-paths.md: added Profile → Power Age and Refresh Portfolio; noted Lump Sum Invest = Lump Sum Advisor.
- rules/authority-and-sources.md: this repo is the only source; removed the instruction to read Amee's live repo.
- Links that pointed to Amee-repo files missing here (qa.md, customer360-data.md, json-review.md, sheet-search-completeness.md, last-run.md) now point to PMD files (skills 02, 04, 05, KB21, data guide, checks).
- data-guide/customer360-lookup.md: added Pransu's working guide from the User Replies project (Part A building the C360 input, Part B reading it). Approved by Pransu (decision card, 23 Dec 2026).
- routing/handoffs.md: "is this person from PowerUp" questions go to the reviewer to confirm; draft a one-line confirmation, no added security warning.
- KB21, flags TIME-001: first plan after a first submission = within 48 hours (Pransu, 23 Dec 2026).
- Approved by: Pransu (closing rule and Power Age path, 23 Dec 2026).

## 2026-12-26 · v1 seed

- Seeded from Amee's repo main @ e414467 and Amee's Claude project export (23 Dec 2026). Text copied verbatim and rearranged into PMD's folders.
- Amee's project memory "Decisions that change the answer" (8 items) added to KB16, KB05, KB01, KB02, KB03, KB12, KB29 and KB17.
- Not carried over (v1 is kept lean on Pransu's instruction): Prime Reply System bank, casebook batches, Saurav reconciliation and topic index, historical folder, ghostwriting, Gmail sync and batch operations, shared ownership, onboarding, review queue.
- EX04 left out: quarantined in the source and never to be used as a template.
- Approved by: Pransu (structure and sources, 23 Dec 2026).
