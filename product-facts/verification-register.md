---
id: P-REG
title: Current product facts register
source: amee-repo guidance/current-verification-register.md @ e414467
updated: 2026-12-23
---

# Targeted current verification register

Checked during the 16 to 17 November 2026 review. These observations are bounded to the exact product and transaction type. Recheck when preparing a future execution answer.

1. ICICI Prudential Aggressive Hybrid Fund, ISIN INF109K01Y07: NSE-hosted AMC scheme summary dated September 2026 lists a monthly SIP minimum of Rs 100 in Rs 1 multiples with six instalments, separately from the Rs 1,000 additional lump-sum minimum. An October 2026 AMC factsheet corroborates the monthly minimum. Platform implementation can differ; no signed-in SIP registration was tested.
   Sources: https://nsearchives.nseindia.com/trading_security/mf/pdf/ICICI_01092026172905_AggressiveHybrid.pdf and https://www.icicipruamc.com/blob/downloads/Files/Historic%20Factsheets/2026-2027/Prudent%20October%202026.pdf
2. Old Bridge Focused Equity Fund: the AMC product page labels the scheme Very High risk. A portfolio construction bucket called Medium Risk must not be presented as its regulatory Riskometer rating.
   Source: https://oldbridgemf.com/focused-fund.html
3. Parag Parikh IFSC Nasdaq 100 Fund of Fund: the provider product page lists USD 500 as the minimum subscription. A fixed rupee equivalent, automatic monthly transfer, domestic MF purchase route or automatic app linking does not follow from that fact.
   Source: https://gift.ppfas.com/product/outbound/parag_parikh_ifsc_nasdaq_100_fof/

This register does not validate unrelated tax rates, eligibility, current registration availability on every platform or concierge service-level commitments.


## Reviewer-confirmed product status, 17 November 2026

Prime does not yet offer a member-controlled maximum fund-count setting. Source: Amee's explicit confirmation during an individual drafting review on 17 November 2026. This confirms current product status only, not the suitability of a smaller basket, a completed manual review or a future release date. Apply KB02's existing portfolio-construction rationale. Recheck if later product evidence indicates a change.


## Gold-parking product configuration, reviewer-confirmed 17 November 2026

Amee supplied the complete final in EX06 and confirmed it had been sent; the corresponding sent wording was independently read. The product explanation is that a specifically designated ISIN identifies and tracks gold-parking money within a predefined portfolio structure. Changing the fund may interfere with that tracking and later recommendations. Apply KB03 and preserve the selected structure when this constraint is relevant.

Evidence status: explicit reviewer-confirmed product explanation, not a code audit or execution test. The same accepted reply calls UTI Arbitrage well-rated and describes temporary gold-fund restrictions attributed to regulation. Those scheme- and date-dependent statements were recorded as sent wording, not independently reverified by this update. Check current AMC/regulatory evidence for the exact gold scheme and current rating evidence before applying them to a new case. A future recommendation to move money is not an automatic investment or redemption.


## Mutual-fund scope and wider-product roadmap, reviewer supplied 17 November 2026

Amee supplied a reusable earlier reply positioning asset allocation and disciplined long-term investing as Prime's foundation, with mutual funds as the current core investment vehicle. The NPS response approved in this chat says support for products such as NPS is being worked on, with no defined timeline. Account-aggregator access to stocks, ETFs and PPF is a future direction, not a verified live capability. Recheck actual implementation when relevant.

Infinite is described as a managed goal-planning offering, but the reviewer expressly restricts mentioning it to investors with a verified portfolio strictly above Rs 75 lakh. This is a communication rule, not an independently tested eligibility or onboarding rule. Do not mention it based on a hypothetical balance or at exactly the threshold.

The source is an inspiration/reference pattern rather than a universal template. See KB20 for the internal emergency-wording inconsistency and limits around external holdings, satellite recommendations and unread Elite Lens references.


## Additional Elite Prime positioning source, received 17 November 2026

Amee supplied future-tense positioning for an upgraded Elite tier covering risk, allocation, SIPs, consolidation, fresh lump sums, withdrawals, missing exposures and an AI instructor. The original source date is unknown. Do not infer current availability or launch timing from this wording. See knowledge/elite-prime-positioning-reference.md.

The source's approximately 0.2% to 0.3% AUM pricing and 1% to 1.5% market-fee comparison are unverified estimates, not a current tariff or established benchmark. Verify current pricing and the exact comparison before reuse. KB17 records active monitoring and the owner’s 27 November quarterly review update; promotional performance wording is not a guarantee.


## Global, tax and parking wording update, 19 November 2026

- The current PPFAS product page was rechecked for Parag Parikh IFSC Nasdaq 100 Fund of Fund and lists USD 500 minimum subscription: https://gift.ppfas.com/product/outbound/parag_parikh_ifsc_nasdaq_100_fof/ . This does not establish individual eligibility, platform execution, a fixed rupee cost or automatic app linking. Recheck future execution answers against current terms, rather than older offer documents with different minimums.
- The Income Tax Department's Section 112A amendment reference confirms the Rs 1.25 lakh aggregate eligible equity LTCG threshold: https://wmstatic-prd.incometaxindia.gov.in/web/guest/w/section-31-118 . Exact liability still depends on qualifying assets, realised gains, year, taxpayer facts and current law. No personalised tax calculation was executed by this wording update.
- Amee explicitly supplied Indian-core-first reasoning for Yes preference/core below Rs 5 lakh/no fresh global allocation, the currently recommended GIFT City fund discussion and conditional Aslam/Global Concierge routing. KB22 records the scope; a route discussion is not fresh investment approval.
- KB23 records Amee’s 2 December conditional tax-harvesting wording before the final quarter. Confirm current terms and the applicable member facts before quoting. This is product-process wording, not a receipt or evidence of a completed plan.
- Amee explicitly confirmed UTI Arbitrage's top-ranked description under PowerUp research and selection as designated parking. This is an attributed internal research statement, not a newly verified independent ranking. Exact gold-scheme restrictions and permissions for existing SIP instalments remain scheme- and transaction-specific checks under KB03/KB09.


## Gold and global SIP netting, 23 November 2026

- Pranshu explicitly supplied the app's rule for netting running gold and global SIPs against the SIP plan's parking target (KB24). This is a co-owner's process description, not an independent audit of the app's code.
- Checked against 12 current plan JSONs in the Customer 360 user files on 23 November 2026: every Yes gold preference put the gold SIP and lump-sum target in INF789FB1RG6, every Yes global preference put the global SIP target in INF251K01OT0 and the lump-sum target in INPPFASNDQ10, and the member's own gold or global funds showed 0% in the SIP plan. Names confirmed against the common file's ISIN's tab: UTI Arbitrage, Baroda BNP Paribas Arbitrage, Parag Parikh IFSC Nasdaq 100 Fund of Fund. Recheck if a plan shows a different parking ISIN.

## Direct GIFT City folios and app tracking, 11 December 2026

- Pranshu explicitly confirmed (D15) that a GIFT City folio opened directly with the fund house, not through the Global Concierge, cannot be tracked in the app, because the registrar does not share data for folios created through its portal and GIFT City investments are not tracked through MFCentral. A concierge investment is tracked. No manual add or update of unfetched holdings exists. This is a co-owner's product statement, not an independent test of the data feed. Reverify if tracking support or a manual-add feature is announced.
