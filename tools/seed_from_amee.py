"""Build the Prime Mail Desk knowledge base from Amee's repo + Amee's project export.

Usage: python3 build_pmd.py <amee_repo_dir> <transfer_dir> <out_dir> <amee_commit>
Text is copied verbatim from the sources; only the arrangement changes.
"""
import json, os, re, sys

AMEE, XFER, OUT, COMMIT = sys.argv[1:5]
SHORT = COMMIT[:7]
TODAY = "2026-12-23"


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def write(rel, text):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text.rstrip() + "\n")


def sections(text, level="## "):
    """Return {heading: body} for headings at the given level, in order."""
    out, cur, buf = {}, None, []
    for line in text.splitlines():
        if line.startswith(level) and not line.startswith(level + "#"):
            if cur is not None:
                out[cur] = "\n".join(buf).strip()
            cur, buf = line[len(level):].strip(), []
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        out[cur] = "\n".join(buf).strip()
    return out


def body_after_title(text):
    """Drop the first '# ' title line."""
    lines = text.splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    return "\n".join(lines).strip()


def fm(**kw):
    lines = ["---"]
    for k, v in kw.items():
        if isinstance(v, list):
            v = "[" + ", ".join(v) + "]"
        lines.append(f"{k}: {v}")
    lines.append("---")
    return "\n".join(lines) + "\n\n"


def src(path):
    return f"amee-repo {path} @ {SHORT}"


def slug(s):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return "-".join(s.split("-")[:8])


A = lambda p: read(os.path.join(AMEE, p))
og = sections(A("guidance/operating-guide.md"))
wf = sections(A("prompts/workflow.md"))
instr = read(os.path.join(XFER, "Project_Instructions.txt"))
memory = read(os.path.join(XFER, "Project_Memory.md"))
mem = sections(memory)

# Project instructions use CAPS headings on their own line.
ins, cur = {}, "PREAMBLE"
for line in instr.splitlines():
    if re.fullmatch(r"[A-Z ,&]+", line.strip()) and len(line.strip()) > 3:
        cur = line.strip()
        ins[cur] = []
    else:
        ins.setdefault(cur, []).append(line)
ins = {k: "\n".join(v).strip() for k, v in ins.items()}

index = []


def add_index(kind, id_, title, path, topic=""):
    index.append({"kind": kind, "id": id_, "title": title, "path": path, "topic": topic})


# ---------------------------------------------------------------- rules
write("rules/hard-rules.md", fm(id="R-HARD", title="Hard rules for every draft", source="Amee project instructions (23 Dec) + " + src("guidance/operating-guide.md"), updated=TODAY) +
      "# Hard rules for every draft\n\nThese apply to every reply, whatever the topic.\n\n"
      "## Default output and voice (Amee project instructions)\n\n" + ins["DEFAULT AND VOICE"] + "\n\n"
      "## Draft only (operating guide)\n\nDraft only, never send without explicit instruction. Do not execute investments, reset preferences, contact colleagues or claim attachments have been added without the corresponding authorised action.\n\n"
      "## Customer data\n\nPrivate investor data stays outside Git. Never put raw emails, phone numbers, full JSONs, secrets or identifiable customer cases in this repo. Customer data arrives with each draft call and is not stored.\n")
add_index("rule", "R-HARD", "Hard rules for every draft", "rules/hard-rules.md")

auth_pre = ins["PREAMBLE"].split("\n")
write("rules/authority-and-sources.md", fm(id="R-AUTH", title="Which source wins", source=src("guidance/source-authority.md") + " + operating guide + Amee project instructions", updated=TODAY) +
      "# Which source wins\n\n"
      "## Startup and authority (Amee project instructions)\n\n" + ins["STARTUP AND AUTHORITY"] + "\n\n"
      "## Authority and evidence (operating guide)\n\n" + og["Authority and evidence"] + "\n\n"
      "## Source authority and freshness\n\n" + body_after_title(A("guidance/source-authority.md")).replace("\n## ", "\n### ") + "\n")
add_index("rule", "R-AUTH", "Which source wins", "rules/authority-and-sources.md")

write("rules/topic-boundaries.md", fm(id="R-TOPIC", title="Topic boundaries", source="Amee project instructions (23 Dec)", updated=TODAY) +
      "# Topic boundaries\n\n" + ins["TOPIC BOUNDARIES"] + "\n")
add_index("rule", "R-TOPIC", "Topic boundaries", "rules/topic-boundaries.md")

# ---------------------------------------------------------------- voice
write("voice/voice-and-format.md", fm(id="V-01", title="How Prateek writes", source=src("guidance/operating-guide.md") + " + Amee project memory (23 Dec)", updated=TODAY) +
      "# How Prateek writes\n\n"
      "## Voice and formatting (operating guide)\n\n" + og["Voice and formatting"] + "\n\n"
      "## How Amee reviews a reply (Amee project memory)\n\n" + mem["How Amee reviews a reply"] + "\n")
add_index("voice", "V-01", "How Prateek writes", "voice/voice-and-format.md")

# ---------------------------------------------------------------- skills
wf1 = wf["1. Assemble the case"].split("\n\n")
wf1_keep = "\n\n".join(p for p in wf1[2:])  # para 1 duplicates the operating guide; para 2 is Gmail/subject ops
write("skills/01-understand-the-email.md", fm(id="S-01", title="Understand the email", source=src("guidance/operating-guide.md") + " + " + src("prompts/workflow.md"), updated=TODAY) +
      "# Skill 1: Understand the email\n\nUse first on every case. Output: the questions in customer order, what is already answered, and what each one needs.\n\n"
      "## Understand the request\n\n" + og["Understand the request"] + "\n\n"
      "## Assemble the case\n\n" + wf1_keep + "\n")
write("skills/02-read-the-plan.md", fm(id="S-02", title="Read and reconcile the plan", source=src("guidance/operating-guide.md") + " + " + src("guidance/json-review.md") + " + Amee project instructions", updated=TODAY) +
      "# Skill 2: Read and reconcile the plan\n\nUse whenever the answer depends on the customer's plan or holdings. Data layout is in `data-guide/`.\n\n"
      "## Read and reconcile the plan\n\n" + og["Read and reconcile the plan"] + "\n\n"
      "## Analyse\n\n" + wf["2. Analyse"] + "\n\n"
      "## Plan and explanation (Amee project instructions)\n\n" + ins["PLAN AND EXPLANATION"] + "\n\n"
      "## Plan reconciliation checklist\n\n" + body_after_title(A("guidance/json-review.md")).replace("\n## ", "\n### ") + "\n")
write("skills/03-implementation-checks.md", fm(id="S-03", title="Implementation checks", source=src("guidance/operating-guide.md"), updated=TODAY) +
      "# Skill 3: Implementation checks\n\nUse when the customer cannot execute something, or the answer involves SIPs, parking, tax or an emergency corpus.\n\n"
      "## Implementation checks\n\n" + og["Implementation checks"] + "\n\n"
      "## Emergency corpus guidance\n\n" + og["Emergency corpus guidance"] + "\n")
write("skills/04-write-the-reply.md", fm(id="S-04", title="Write the reply", source=src("prompts/workflow.md"), updated=TODAY) +
      "# Skill 4: Write the reply\n\nFollow `voice/` and `rules/hard-rules.md`. Use the cross-topic decisions in `answers/cross-topic/reply-decisions.md`.\n\n" + wf["3. Write"] + "\n")
write("skills/05-self-review.md", fm(id="S-05", title="Self-review before returning the draft", source=src("prompts/workflow.md") + " + " + src("evaluations/reviewer.md"), updated=TODAY) +
      "# Skill 5: Self-review before returning the draft\n\n" + wf["4. Review independently of the prose"].replace("Use `evaluations/reviewer.md`.", "Use the gates below and `checks/regression-cases.md`.") + "\n\n"
      "## Reviewer gates\n\n" + body_after_title(A("evaluations/reviewer.md")).replace("\n## ", "\n### ") + "\n")
for i, t in [("S-01", "Understand the email"), ("S-02", "Read and reconcile the plan"), ("S-03", "Implementation checks"), ("S-04", "Write the reply"), ("S-05", "Self-review before returning the draft")]:
    pass
skills_files = sorted(f for f in os.listdir(os.path.join(OUT, "skills")))
for f in skills_files:
    t = read(os.path.join(OUT, "skills", f))
    add_index("skill", re.search(r"id: (\S+)", t).group(1), re.search(r"title: (.+)", t).group(1), "skills/" + f)

# ---------------------------------------------------------------- product facts
write("product-facts/verification-register.md", fm(id="P-REG", title="Current product facts register", source=src("guidance/current-verification-register.md"), updated=TODAY) + A("guidance/current-verification-register.md"))
write("product-facts/positioning.md", fm(id="P-POS", title="Elite Prime positioning", source=src("knowledge/elite-prime-positioning-reference.md"), updated=TODAY) + A("knowledge/elite-prime-positioning-reference.md"))
add_index("fact", "P-REG", "Current product facts register", "product-facts/verification-register.md")
add_index("fact", "P-POS", "Elite Prime positioning", "product-facts/positioning.md")

# ---------------------------------------------------------------- answers
TOPICS = {
    "plans-and-execution": ["KB01", "KB08", "KB12", "KB15", "KB19", "KB21", "KB26", "KB28", "KB29", "KB32", "KB34"],
    "sips": ["KB05", "KB09"],
    "funds": ["KB02", "KB10", "KB13", "KB16", "KB25", "KB27", "KB31"],
    "gold-and-global": ["KB03", "KB04", "KB22", "KB24", "KB30"],
    "tax": ["KB23"],
    "emergency-and-other-assets": ["KB11", "KB18", "KB20", "KB36"],
    "membership-and-support": ["KB06", "KB07", "KB14", "KB17", "KB33", "KB35"],
}
topic_of = {kb: t for t, kbs in TOPICS.items() for kb in kbs}

# Amee project memory: "Decisions that change the answer" -> the KB they refine.
MEM_TO_KB = {1: "KB16", 2: "KB05", 3: "KB01", 4: "KB02", 5: "KB03", 6: "KB12", 7: "KB29", 8: "KB17"}
mem_items = re.findall(r"^(\d+)\. (.+)$", mem["Decisions that change the answer"], re.M)
mem_by_kb = {}
for n, txt in mem_items:
    mem_by_kb.setdefault(MEM_TO_KB[int(n)], []).append(txt)
assert len(mem_items) == 8, len(mem_items)

qa = sections(A("knowledge/qa.md"))
seen = set()
for head, body in qa.items():
    m = re.match(r"(KB\d+) (.+)", head)
    if not m:
        continue
    kb, title = m.groups()
    topic = topic_of[kb]
    seen.add(kb)
    extra = ""
    if kb in mem_by_kb:
        extra = "\n\n## Reviewer decision (Amee project memory, 23 Dec 2026)\n\n" + "\n\n".join(mem_by_kb[kb])
    rel = f"answers/{topic}/{kb}-{slug(title)}.md"
    write(rel, fm(id=kb, title=json.dumps(title), topic=topic, status="current", source=src("knowledge/qa.md"), updated=TODAY) +
          f"# {kb} · {title}\n\n" + body + extra +
          "\n\n## Checks\n\nNone recorded yet. The learning step adds a check question here when a reviewer correction touches this answer.\n")
    add_index("answer", kb, title, rel, topic)
missing = set(topic_of) - seen
assert not missing, missing

write("answers/cross-topic/reply-decisions.md", fm(id="X-01", title="Reply decisions that apply across topics", topic="cross-topic", status="current", source=src("knowledge/qa.md"), updated=TODAY) +
      "# Reply decisions that apply across topics\n\n" + qa["Reply decisions that apply across topics"] + "\n")
add_index("answer", "X-01", "Reply decisions that apply across topics", "answers/cross-topic/reply-decisions.md", "cross-topic")
qa_intro = A("knowledge/qa.md").split("\n## ")[0]

# ---------------------------------------------------------------- data guide
write("data-guide/customer360-lookup.md", fm(id="D-01", title="Customer 360: where data lives and how to read it", source="Amee project instructions (23 Dec, latest) + " + src("guidance/customer360-data.md") + " + " + src("guidance/sheet-search-completeness.md"), updated=TODAY) +
      "# Customer 360: where data lives and how to read it\n\nIn the draft API, the matched customer's Customer 360 rows are supplied with the call. Use this guide to read them correctly. Where two sections differ, the first (Amee project instructions, 23 Dec) is newer.\n\n"
      "## Current data (Amee project instructions)\n\n" + ins["CURRENT DATA, SUPERSEDES ALL OLD LINKS"] + "\n\n"
      "## Customer 360 guide\n\n" + body_after_title(A("guidance/customer360-data.md")).replace("\n## ", "\n### ") + "\n\n"
      "## Sheets search completeness\n\n" + body_after_title(A("guidance/sheet-search-completeness.md")) + "\n")
add_index("data", "D-01", "Customer 360: where data lives and how to read it", "data-guide/customer360-lookup.md")

# ---------------------------------------------------------------- app guide
paths = set()
for p in ["knowledge/qa.md", "evaluations/reviewer.md", "guidance/operating-guide.md", "casebook/complete-reply-examples.md"]:
    for m in re.finditer(r"\*\*([^*]*→[^*]*)\*\*", A(p)):
        paths.add(m.group(1).strip())
paths.update(re.findall(r"\*\*([^*]*→[^*]*)\*\*", memory))
write("app-guide/app-paths.md", fm(id="APP-01", title="App paths named in the guidance", source="extracted from Amee repo and project memory", updated=TODAY) +
      "# App paths named in the guidance\n\nScreens and paths as members see them in the PowerUp app. This is a starter list taken from existing answers; add screens as they are confirmed.\n\n"
      + "\n".join(f"- **{p}**" for p in sorted(paths)) +
      "\n\nOther screen names used in answers: **Your Allocation Plan**, **Your SIP Plan** (Ideal SIP Plan), **Reset Strategy**, **Lump Sum Invest**.\n\n"
      "Closing rule (owner correction, 21 Dec 2026): whenever the next step is in the app, end with the exact screen and action.\n")
add_index("app", "APP-01", "App paths named in the guidance", "app-guide/app-paths.md")

# ---------------------------------------------------------------- routing
write("routing/handoffs.md", fm(id="RT-01", title="Who handles what and when to hand off", source=src("guidance/operating-guide.md"), updated=TODAY) +
      "# Who handles what and when to hand off\n\n"
      "## Global Concierge introductions\n\n" + og["Global Concierge introductions"] + "\n\n"
      "## Customer support, drafts and handoffs\n\n" + og["Customer support, drafts and handoffs"] + "\n")
add_index("routing", "RT-01", "Who handles what and when to hand off", "routing/handoffs.md")

# ---------------------------------------------------------------- examples
ex = sections(A("casebook/complete-reply-examples.md"))
ex_intro = body_after_title(A("casebook/complete-reply-examples.md")).split("\n## ")[0]
for head, body in ex.items():
    m = re.match(r"(EX\d+) (.+)", head)
    if not m:
        continue
    exid, title = m.groups()
    if exid == "EX04":  # quarantined in the source: never a template
        continue
    rel = f"examples/{exid}-{slug(title)}.md"
    write(rel, fm(id=exid, title=json.dumps(title), source=src("casebook/complete-reply-examples.md"), updated=TODAY) +
          f"# {exid} · {title}\n\n" + ex_intro + "\n\n" + body + "\n\n## Editing rule\n\n" + ex["Editing rule for every example"] + "\n")
    add_index("example", exid, title, rel)
write("examples/practice-patterns.md", fm(id="EX-PRACTICE", title="Illustrative reply patterns (fictional)", source=src("casebook/complete-reply-examples.md"), updated=TODAY) +
      "# Illustrative reply patterns (fictional)\n\n" + ex["Illustrative reply patterns for practice"] + "\n")
add_index("example", "EX-PRACTICE", "Illustrative reply patterns (fictional)", "examples/practice-patterns.md")

# ---------------------------------------------------------------- open questions, checks
write("open-questions/flags.md", fm(id="OQ-FLAGS", title="Flags: not settled, do not reuse automatically", source=src("decisions/flags.md"), updated=TODAY) + A("decisions/flags.md"))
add_index("open", "OQ-FLAGS", "Flags: not settled, do not reuse automatically", "open-questions/flags.md")
write("checks/regression-cases.md", fm(id="CHK-REG", title="Regression cases", source=src("evaluations/regression-cases.md"), updated=TODAY) + A("evaluations/regression-cases.md"))
add_index("check", "CHK-REG", "Regression cases", "checks/regression-cases.md")

with open(os.path.join(OUT, "index.json"), "w", encoding="utf-8") as f:
    json.dump({"built": TODAY, "sources": {"amee_repo_commit": COMMIT, "amee_project_export": "2026-12-23"}, "entries": index}, f, indent=1, ensure_ascii=False)
print(len(index), "index entries")
