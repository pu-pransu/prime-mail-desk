# Evals: the PMD exam

Twenty anonymised customer emails with the points a correct reply must make. After any knowledge change, re-run PMD on each case and check the draft against its expected points. If the score drops, the change made drafts worse.

The draft call never reads this folder (`evals/` is not in `KNOWLEDGE_DIRS` in `tools/draft.py`). Keep it that way, or the drafts would see the answers.

## What is here

| Path | What it holds |
| --- | --- |
| `cases/E01-…` to `cases/E28-…` | One case each: front matter, anonymised email, anonymised plan facts (when needed), must include, must not, length band, reference paraphrase |
| `scoring.md` | How to score a draft (0 to 5, pass/fail rules) |
| `results.md` | Results log: one row per run |

E01 to E10 come from the first PMD test (23 Dec 2026), E11 to E20 from the fresh test the same day, E21 to E23 from the style test, E24 to E25 from round 1 and E26 to E28 from round 2 (29 Dec 2026). Expected points follow the current repo where owner decisions after those tests differ from Prateek's original reply (closing line, risk-profile confirmation, 48-hour first plan, older-plan emails, reviewer confirmation of colleagues).

## How to run it

For each case:

1. Make a case folder **outside Git**, e.g. `~/pmd-evals/E01/`.
2. Copy the text inside the **Customer email** block into `thread.txt`.
3. If the case has a **Plan facts** block, copy its text into `c360.txt`. Otherwise leave `c360.txt` out.
4. Run `python tools/draft.py ~/pmd-evals/E01/ --out ~/pmd-evals/E01/draft.md` from the repo root.
5. Score the draft with `scoring.md` and add a row to `results.md`.

A quick way to build all folders (run from the repo root):

```
python - <<'PY'
import pathlib, re
out = pathlib.Path.home() / "pmd-evals"
for f in sorted(pathlib.Path("evals/cases").glob("E*.md")):
    text = f.read_text(encoding="utf-8")
    blocks = dict(re.findall(r"## (Customer email|Plan facts)[^\n]*\n\n```text\n(.*?)```", text, re.S))
    d = out / f.stem[:3]
    d.mkdir(parents=True, exist_ok=True)
    (d / "thread.txt").write_text(blocks["Customer email"], encoding="utf-8")
    if "Plan facts" in blocks:
        (d / "c360.txt").write_text(blocks["Plan facts"], encoding="utf-8")
    elif (d / "c360.txt").exists():
        (d / "c360.txt").unlink()
PY
for c in ~/pmd-evals/E*; do python tools/draft.py "$c" --out "$c/draft.md"; done
```

The plan facts are a short summary, not real Customer 360 rows. A draft may note in its internal note that detail is missing (fund ISINs, dates); that is not a failure unless the email itself goes wrong.

## When to run it

- After every knowledge PR, before merging. Record the run in `results.md`.
- After a model change in `tools/draft.py`.
- Compare with the last row. A case that used to pass and now fails needs a look before the PR merges.

## Adding a case

Take a real email where the reviewer's correction taught something new. Write it as a new `E29-<slug>.md` (next free number) in the same format. Anonymise first.

## Privacy

Real customer cases never go in this repo. Every case here is rewritten: placeholder first names, no phones, emails, PANs, folios, dates of birth, raw emails or plan JSONs, and rupee amounts changed or rounded. Before committing a new case, grep it for 10-digit numbers, `@`, `PAN`, the real member's name and the exact rupee amounts from the source.
