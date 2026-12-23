# Prime Mail Desk (PMD)

The knowledge base and drafting system for PowerUp Elite Prime customer emails, written in Prateek's voice.

Every draft is a fresh API call that reads **this whole repo** plus the customer's thread and Customer 360 data, so every team member gets the same quality from day one. Reviewer feedback goes back in through the update step, which proposes a knowledge change for a person to approve.

## Folders

| Folder | What it holds |
| --- | --- |
| `rules/` | Hard rules for every draft, which source wins, topic boundaries |
| `voice/` | How Prateek writes and how Amee reviews |
| `skills/` | Step-by-step procedures: understand the email, read the plan, implementation checks, write, self-review, learn from feedback |
| `product-facts/` | Current product facts and positioning. Each fact lives in one place |
| `answers/<topic>/` | One file per customer question (KB01 to KB36), plus cross-topic reply decisions |
| `data-guide/` | How to read Customer 360 and the plan JSON. No customer data |
| `app-guide/` | App screens and paths, from the customer's view |
| `routing/` | Who handles what and when to hand off to a person |
| `examples/` | Model replies with names and numbers removed |
| `open-questions/` | Flags: things not settled, never reused automatically |
| `checks/` | Regression cases the self-review step tests against |
| `changelog/` | Every knowledge change: what, why, who approved |
| `index.json` | List of every entry (id, title, path, topic) |
| `docs/` | Notes for the server and people (C360 lookup, Gmail safety). Not read by the draft call |
| `app/` | The test web app (subject → draft → corrections → Gmail draft). See docs/test-setup.md. Not read by the draft call |
| `evals/` | The exam: 20 anonymised test cases with expected points, a scoring guide and a results log. Run after every knowledge PR. Not read by the draft call |

`SYSTEM.md` is the instruction the draft call starts from.

## Rules for this repo

- Never commit customer data: no names, phones, emails, PANs, folios, raw emails or plan JSONs.
- Change knowledge through a branch and PR. Every change gets a changelog line.
- One customer question per answer file. Update the existing file rather than adding a near-duplicate.

## Sources (v1, 23 Dec 2026)

Seeded from Amee's repo (`ameegupta-sketch/prateek-email-assistant`, main @ e414467) and Amee's Claude project export (instructions and memory, 23 Dec 2026). Text was copied verbatim and rearranged; `tools/seed_from_amee.py` reproduces the seed. Amee's repo itself is untouched.

## Drafting a reply

The easy way is the web page: see `docs/test-setup.md` (`python -m app.server`). From the command line:

```
pip install -r requirements.txt
ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
python tools/draft.py ~/pmd-cases/<case>/ --out draft.md
```

The case folder lives outside Git (it holds customer data): `thread.txt` (required), `c360.txt`, and for a re-draft `previous.md` + `feedback.txt`. The repo (~57k tokens) is cached, so repeat calls within a few minutes read it at a tenth of the price. Model: Claude Opus 5.6, which needs 30-day data retention on the API account.
