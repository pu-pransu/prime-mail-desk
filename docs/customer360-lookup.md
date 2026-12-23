# Customer 360 lookup (for the server or a person building the case input)

Not read by the draft call. These steps find the member and collect their rows; the draft call only reads what it is given (data-guide/customer360-lookup.md). Moved here from the data guide on 23 Dec 2026.

## Building the C360 input
1. Read the whole thread first. Note the sender's email, any phone number or user ID, the funds named and the app screen meant. Members often call the Allocation Plan the "lump sum plan"; don't assume they mean the Lump Sum Advisor tool.
2. Open the common file (link under Current data below). Tabs: Mapping, Funds, ISIN's, Meta, Lumpsum Plans, Lumpsum Meta. Meta!B1 = last sync time (IST); data refreshes from Snowflake every 3 hours. Never use the frozen sheet starting 1lNcSo76, even as a fallback.
3. Find the member in Mapping (USER_ID, PU_USER_ID, PHONE, EMAIL, FETCH_DATE, FILE, FILE_LINK). Search by phone (last 10 digits), email (lowercase) or USER_ID / PU_USER_ID. Mapping has 40k+ rows: fetch column ranges (e.g. C2001:C20000) and search the saved output with a script.
   - Several matches (e.g. spouses on one email): pick the right one from the thread. Never merge accounts.
   - No match on email: try the name and the part before the @. If nothing beyond the name links them, don't guess; the reply asks for their registered mobile number or email.
   - No match at all: say so in the case input.
4. Open FILE_LINK fresh every time (32 user files). Fastest: download the file as xlsx and parse every tab in one pass, filtered by USER_ID. Use only rows with that USER_ID. If the file won't open, report it; don't guess.
5. Include every tab for that USER_ID: Allocation, Strategy, Preferences, Holdings, Lumpsum (IS_LATEST = TRUE), Journey. Plus the FETCH_DATE from Mapping and Meta!B1.
6. Never commit any of this to Git.


## Current data (Amee project instructions)

The old workbook starting 1lNcSo76 is frozen after 19 Nov 2026. Never use it for investor lookups or fallback.
Read-only common: https://docs.google.com/spreadsheets/d/1h1RnNdoFDI2CR8dvM1SscUh1Xb0_nogICZfJwLmlLCk using authorised work Drive. Common plus 32 user files refresh every three hours. Read live metadata/headers/Meta (B1 successful sync IST, B2 run, B3 status).
Identify the original investor. Search Mapping in bounded identity ranges under 50,000 cells: own phone last 10 digits, trimmed lowercase email, verified USER_ID (starts U) or PU_USER_ID. No staff identities or guessed aliases; preserve all matches. Multiple matches can be separate accounts: resolve from the thread, never merge. Complete no-match means not in current data; incomplete search is blocked.
Read the exact matched Mapping row and take FILE_LINK fresh, never a cached or inferred shard. Open that file, read metadata/headers and only rows for the same verified USER_ID. Match row USER_ID/JSON userId and identity/version fields. Array offsets are not rows.
Join all ordered CONTENT through CONTENT_8 before parsing Allocation, Strategy or Preferences. With multiple allocation rows use the latest allocationSnapshotDate among complete matched versions; unresolved ties/conflicts block advice. Join questionnaire submissions by USER_ID; Funds and ISIN's are in the common file.
Allocation is a plan-date snapshot; Holdings is the current fetched portfolio. Say which basis figures use. FETCH_DATE is last MF Central fetch, so old fetches can mean outdated holdings despite sync OK. Empty idealSipAmount uses the app's Rs 1,00,000 default, not a confirmed budget or mandate; zero is not automatically empty. JSON dates are UTC milliseconds, converted to IST.
Compare submitted inputs, generated/updated time and input lineage. Confirmed superseded plans cannot supply advice. Ambiguous snapshot-versus-generation/input lineage stays blocked in the existing decision workflow; never invent incorporated inputs. State exact access blocks; no old-sheet fallback. Apps Script is secondary only when separately authorised and verified, never a prerequisite. Sheets remain read-only.


## Customer 360 guide

Updated 19 November 2026 (Pranshu). Operational data-location fact, not advisory policy.

The single Customer 360 sheet (`Elite_Prime_Strategy_Preferences_Allocation_Base`, ID beginning `1lNcSo76`) hit Google's size limit on 19 November 2026 and is **frozen**: it receives no updates after that date. Do not use it as a current plan source. It remains only as a historical backup.

The data now lives in a common file plus 32 user files, refreshed every 3 hours from Snowflake by the GitLab job `customer360_sync`. The tab names and columns are the same as in the old sheet.

### Start here (this link does not change)

Common file: https://docs.google.com/spreadsheets/d/1h1RnNdoFDI2CR8dvM1SscUh1Xb0_nogICZfJwLmlLCk

| Tab | Contents |
|---|---|
| Mapping | One row per investor: USER_ID, PU_USER_ID, PHONE, EMAIL, FETCH_DATE, FILE, FILE_LINK |
| Funds | Fund master per ISIN: name, category, AMC, minimum SIP, exit-load rules, benchmark |
| ISIN's | ISIN to fund name |
| Meta | B1 last successful sync (IST), B2 last run, B3 OK or FAILED, then row counts and file sizes |
| Files | The list of the 32 user files |

### Looking up an investor

Google Sheets is the primary read-only source. Use the authorised work Drive connection.

1. Read live common-file metadata, exact headers and Meta before lookup. Common tabs are Mapping, Funds, ISIN's, Meta and Files. Meta B1 is last successful sync in IST, B2 last run and B3 status. A successful sync is not proof of a fresh individual plan or fresh MF Central holdings.
2. Identify the original investor from their complete current thread and relevant earlier correspondence, excluding support/colleague/forwarder identities. Search Mapping using their own phone's last 10 digits, trimmed lowercase email, verified USER_ID starting with U or PU_USER_ID. No guessed alternate address or guessed user ID. Search bounded identity-column ranges under 50,000 cells per request and exhaust applicable ranges; preserve all returned matches and exact physical row numbers.
3. Mapping headers are USER_ID, PU_USER_ID, PHONE, EMAIL, FETCH_DATE, FILE and FILE_LINK. Multiple matches can represent distinct accounts: resolve the intended account against the thread and never merge them. If no match exists after the complete bounded search, report that the user is not present in the current data. An interrupted or incomplete search is a lookup block, not proof of absence.
4. Read the chosen Mapping row and obtain FILE_LINK fresh for this lookup. Do not reuse an earlier chat's link, infer a shard from a user ID, or use Files as a substitute for the investor's Mapping match. Files is an inventory, not an investor-identity authority.
5. Open that exact linked user file, read live metadata and headers, and filter every Allocation, Strategy, Preferences and Holdings query by the verified USER_ID. Each file contains many users. Read exact physical rows and match row USER_ID to JSON userId plus available email/phone/PU_USER_ID and version evidence. Do not treat an array offset as a physical row number.
6. Allocation contains the plan. Concatenate CONTENT, CONTENT_2 through CONTENT_8 in order before parsing; apply the same complete-segment rule to Strategy and Preferences. When several allocation rows match, parse each complete candidate and select the greatest allocationSnapshotDate in the JSON, subject to identity, completeness and supersession checks. Tied/conflicting versions remain unresolved rather than being selected arbitrarily.
7. Join Strategy and Preferences by the same verified USER_ID and compare submitted input versions, timestamps, plan generated/updated time and available lineage. A confirmed newer submission can supersede a plan. Preserve the blocked snapshot-versus-generation/input-lineage decision workflow where incorporation is ambiguous; never invent which inputs were used. KB21 remains scoped to an actually submitted reset awaiting a recreated plan.
8. Holdings is the current fetched portfolio; Allocation amounts and percentages are the plan-date snapshot. State the basis when quoting figures and never compare them as though they represented one unchanged date. FETCH_DATE is the last MF Central fetch, not the plan date or automatic proof of fresh holdings. Do not reconstruct historical plan calculations from today's Holdings.
9. If idealSipAmount is empty, the app uses Rs 1,00,000 as its default monthly SIP amount. Label this as an app fallback, not a customer-confirmed budget, actual mandate or permission to increase contributions. An explicit zero is not automatically an empty field.
10. JSON timestamps are UTC milliseconds; convert to Asia/Kolkata before quoting dates. Read Funds and ISIN's in the common file for exact scheme metadata as needed. Do not guess scheme names, minimums or tax treatment from an ISIN or flag.
11. If the common file, Mapping, FILE_LINK target or required tab is inaccessible, report the exact missing access/source. Do not silently substitute the frozen workbook or cached old JSON. Customer360/Apps Script remains secondary only when separately authorised and verified; it is not a prerequisite for the Sheets route.


## Sheets search completeness

A search tool may treat the first row of the requested range as its header. Starting an identity search at the first data row can hide that row from the reported matches. A zero-match count from that range alone does not establish that the investor or submission is absent.

Read the live column header first. Include that actual header in each bounded identity-column search when the tool uses a header row. If the output instead displays an investor identifier as the header, directly read that physical row or repeat the search with the real header included. Reconcile the result against the exact physical rows before recording a complete no-match. For later bounded segments, check any first row consumed as a header separately, without shifting returned row numbers.

Keep every request within the existing cell bound, exhaust the live tab bounds and preserve all matches. This check changes search completeness only. It does not relax account identity, duplicate resolution, fresh Mapping routing, complete JSON, input lineage or historical-evidence checks.
