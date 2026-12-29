---
id: S-06
title: Learn from reviewer feedback
source: PMD design (23 Dec 2026), principles from Amee repo guidance/operating-guide.md (Learning loop, Human review and adoption)
updated: 2026-12-23
---

# Skill 6: Learn from reviewer feedback

Used by the update call. Input: the case, the draft, and the reviewer's feedback. Output: a proposed change for a person to approve, then a new draft.

## 1. Classify each piece of feedback

- **This draft only:** a fix specific to this customer (their numbers, their situation, a one-off exception). Re-draft with the feedback; change nothing in the repo.
- **Knowledge change:** a correction that should apply to future customers too.

When unsure, treat it as "this draft only" and say why. Do not promote a customer's proposed investment or a one-off accommodation into advice for others. A reviewer edit updates wording; it does not on its own verify a product capability, tax rule or new investment recommendation.

## 2. For a knowledge change, find where it belongs

Follow the existing structure. Never create a new folder.

| Feedback is about | Change goes in |
| --- | --- |
| How to answer a specific question | that file in `answers/` |
| A question with no answer file | a new file in the right `answers/<topic>/`, next free KB number |
| A product fact (price, minimum, feature, policy) | `product-facts/` |
| Tone, length, structure | `voice/` |
| A rule for every email | `rules/` |
| How to think through a case | the matching `skills/` file |
| Where something is in the app | `app-guide/` |
| Who handles what | `routing/` |
| Something not yet settled | `open-questions/flags.md` |

## 3. Check before proposing

Read the whole repo and report:
- **Conflict:** an existing entry says something different. Quote both and ask which wins.
- **Duplicate:** the point already exists elsewhere. Propose updating that one place instead.
- **Mismatch:** the change does not fit where it is going.

## 4. Propose

Return: the scope (this draft only, this question, this topic, or every email), the exact files and diff, the conflicts or duplicates found, one check question with the points a correct answer must make (added under `## Checks` in the answer file), and a changelog line. Nothing is written until a person approves.

## 5. After approval

Apply the change, add the changelog line, re-draft the case, and re-run the check questions in the same topic folder.

## 6. In the test app

The Learnings page (admins only) runs this skill in bulk: it collects every correction, source comment, edit before saving and sent-reply difference since the last run, proposes changes in this format, asks "why?" when the reason is unclear, and saves approved changes to a new branch with a changelog line. A person merges the branch. See docs/test-setup.md, "Learnings".

