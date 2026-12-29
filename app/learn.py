"""The learning loop: turn what people changed in the tool (and in Gmail) into proposed repo rules.

Flow (Learnings page, admins only):
    1. collect()  every thread worked on since the last run that has a real change: a correction
                  typed in the tool, a thumbs-down/comment on a source, an edit before saving, or a
                  sent reply that differs from our last draft.
    2. propose()  one API call reads those changes against the whole repo (skill 06) and returns
                  proposed rules, "why?" questions and one-off edits it will not turn into rules.
    3. decide()   a person picks Add to repo / This email only / Skip, and may edit the wording.
    4. save()     approved rules are written on a new branch in a separate git worktree (the running
                  app's own checkout is never touched), with a changelog line, then pushed.

State lives in ~/.pmd/learnings.json. It holds thread ids and short evidence, so it stays private.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import threading
import uuid

import anthropic

from . import config, drafter, gmail, store

_lock = threading.Lock()


def _state_path():
    return config.HOME / "learnings.json"


def worktree():
    return config.HOME / "learn-worktree"

MAX_CASES = 40  # one run looks at most this many threads (oldest first); the rest wait for the next run

SCHEMA = {
    "type": "object",
    "properties": {
        "proposals": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "file": {"type": "string"},
                "action": {"type": "string", "enum": ["replace", "append", "new_file"]},
                "find": {"type": "string"},
                "text": {"type": "string"},
                "why": {"type": "string"},
                "evidence": {"type": "array", "items": {"type": "string"}},
                "conflicts": {"type": "string"},
                "check_question": {"type": "string"},
            },
            "required": ["title", "file", "action", "find", "text", "why", "evidence", "conflicts",
                         "check_question"],
            "additionalProperties": False,
        }},
        "questions": {"type": "array", "items": {
            "type": "object",
            "properties": {"thread_id": {"type": "string"}, "question": {"type": "string"},
                           "context": {"type": "string"}},
            "required": ["thread_id", "question", "context"],
            "additionalProperties": False,
        }},
        "one_off": {"type": "array", "items": {
            "type": "object",
            "properties": {"thread_id": {"type": "string"}, "summary": {"type": "string"}},
            "required": ["thread_id", "summary"],
            "additionalProperties": False,
        }},
    },
    "required": ["proposals", "questions", "one_off"],
    "additionalProperties": False,
}

INSTRUCTIONS = """You are the Prime Mail Desk learning call. You do not draft emails.

Below are cases from the last few days. Each shows what our draft call wrote, what the reviewer
changed (corrections typed in the tool, comments on the sources of a paragraph, edits before saving,
and the reply Prateek actually sent from Gmail) and any reason they gave. Your job: find the changes
that should change how FUTURE emails are written, and propose exact edits to the repository, following
skills/06-learn-from-feedback.md (classify, find where it belongs, check conflicts and duplicates).

Rules:
- Propose a repo change only when the reviewer's change teaches something general: a fact, a rule,
  wording Prateek prefers, an app path, a routing decision. Fixes that only fit one customer (their
  numbers, a typo, their name, a one-off exception) go in one_off, never in proposals.
- If a change looks general but you cannot tell WHY the reviewer made it, ask in questions (one short
  plain-English question, with the context a person needs to answer without opening the email).
  Do not guess a rule.
- Each proposal edits one file inside: rules, voice, skills, product-facts, answers, data-guide,
  app-guide, routing, examples, open-questions, checks. Never SYSTEM.md, evals, app, tests or docs.
- action "replace": find = an exact passage that occurs once in that file today; text = what replaces it.
  action "append": find = ""; text is added at the end of the file. Prefer adding to the right section
  with "replace" (quote the section's last line and repeat it in text, followed by the new line).
  action "new_file": only for a question with no answer file (next free KB number, with front matter).
- Write the rule as a short instruction, in the repo's style, and end it with
  "(owner decision, via Learnings page, <date>)". Never put customer data in the text: no names,
  phones, emails, PANs, folios, amounts tied to a person. Use a generic example if needed.
- evidence = the thread ids the rule came from. conflicts = any existing passage that says something
  different (quote it), or "none". check_question = one question a correct future draft must pass.
- Do not repeat anything listed under already_decided.
- Empty lists are fine. Quality over quantity."""


# ---------- state ----------

def load_state() -> dict:
    path = _state_path()
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"last_run": None, "runs": [], "items": [], "questions": []}


def save_state(state: dict) -> None:
    with _lock:
        config.HOME.mkdir(parents=True, exist_ok=True)
        path = _state_path()
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(path)
        path.chmod(0o600)


# ---------- 1. collect ----------

def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "")).strip()


def _last_activity(s: dict) -> str:
    times = [x.get("at", "") for x in s.get("drafts", []) + s.get("saves", []) + s.get("events", [])]
    return max(times) if times else s.get("created_at", "")


def sent_reply(svc, thread_id: str, after_message_id: str | None) -> str | None:
    """Text of our reply in Gmail sent after the member message we drafted on, if any."""
    own = gmail.own_address(svc)
    msgs = gmail.real_messages(gmail.get_thread(svc, thread_id))
    ids = [m["id"] for m in msgs]
    start = ids.index(after_message_id) + 1 if after_message_id in ids else 0
    ours = [m for m in msgs[start:] if gmail.is_ours(m, own)]
    return gmail.message_text(ours[0]).strip() if ours else None


def case_packet(s: dict, svc=None) -> dict | None:
    """What changed in one thread, or None when nobody changed anything."""
    drafts = s.get("drafts", [])
    if not drafts:
        return None
    rounds = []
    for i, d in enumerate(drafts, 1):
        r = {"round": i, "ai_email": d.get("email", "")}
        if (d.get("feedback") or "").strip():
            r["correction"] = d["feedback"].strip()
        if d.get("source_feedback"):
            r["source_comments"] = [{"paragraph": f.get("p"), "sources": f.get("files", []),
                                     "comment": f.get("comment", "")} for f in d["source_feedback"]]
        if d.get("edited_on_page"):
            r["edited_on_page"] = d["edited_on_page"]
        rounds.append(r)
    final_ai = drafts[-1].get("email", "")
    saves = s.get("saves", [])
    saved = saves[-1] if saves else None
    packet = {"thread_id": s["thread_id"], "subject": s.get("subject", ""), "rounds": rounds}
    changed = any("correction" in r or "source_comments" in r for r in rounds)
    if saved and saved.get("edited_vs_ai"):
        packet["saved_to_gmail"] = saved["text"]
        changed = True
    if saved and saved.get("why"):
        packet["reason_given"] = saved["why"]
    sent = None
    if svc is not None:
        try:
            sent = sent_reply(svc, s["thread_id"], drafts[-1].get("on_message_id"))
        except Exception:  # Gmail trouble: learn from what the tool saw
            sent = None
    if sent and _norm(sent) != _norm(saved["text"] if saved else final_ai):
        packet["sent_from_gmail"] = sent
        changed = True
    if not changed:
        return None
    if svc is not None:
        try:
            t = gmail.get_thread(svc, s["thread_id"])
            packet["member_email"] = gmail.thread_text(t, gmail.own_address(svc))[-6000:]
        except Exception:
            pass
    return packet


def pending_sessions(state: dict) -> list[dict]:
    since = state.get("last_run") or ""
    asked = {q["thread_id"] for q in state.get("questions", []) if q.get("answer") and not q.get("used")}
    out = [s for s in store.all_sessions() if s.get("drafts") and (_last_activity(s) > since or s["thread_id"] in asked)]
    return sorted(out, key=_last_activity)


def count_new(state: dict | None = None) -> int:
    """Threads worked on since the last run (some may turn out to have no change)."""
    return len(pending_sessions(state or load_state()))


# ---------- 2. propose ----------

def _already_decided(state: dict) -> list[str]:
    return [f'{i["status"]}: {i["title"]} ({i["file"]})' for i in state["items"] if i["status"] != "pending"][-80:]


def build_request(packets: list[dict], state: dict) -> str:
    answers = [{"thread_id": q["thread_id"], "question": q["question"], "answer": q["answer"]}
               for q in state.get("questions", []) if q.get("answer") and not q.get("used")]
    return "\n\n".join([
        f"<today>{dt.date.today().isoformat()}</today>",
        "<already_decided>\n" + "\n".join(_already_decided(state)) + "\n</already_decided>",
        "<answers_to_earlier_questions>\n" + json.dumps(answers, ensure_ascii=False, indent=1)
        + "\n</answers_to_earlier_questions>",
        "<cases>\n" + json.dumps(packets, ensure_ascii=False, indent=1) + "\n</cases>",
        "Return the JSON now.",
    ])


def call_model(request_text: str, client: anthropic.Anthropic | None = None) -> tuple[dict, float]:
    client = client or anthropic.Anthropic()
    skill = (config.REPO / "skills" / "06-learn-from-feedback.md").read_text(encoding="utf-8")
    with client.beta.messages.stream(
        model=drafter.MODEL,
        max_tokens=32000,
        thinking={"type": "adaptive"},
        output_config={"effort": "high", "format": {"type": "json_schema", "schema": SCHEMA}},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=[
            {"type": "text", "text": INSTRUCTIONS + "\n\n" + skill},
            {"type": "text", "text": drafter.load_repo(), "cache_control": {"type": "ephemeral", "ttl": "1h"}},
        ],
        messages=[{"role": "user", "content": request_text}],
    ) as stream:
        msg = stream.get_final_message()
    if msg.stop_reason in ("refusal", "schema_enforcement_failed"):
        raise RuntimeError(f"The learning call stopped ({msg.stop_reason}). Try again.")
    text = "".join(b.text for b in msg.content if b.type == "text").strip()
    u = msg.usage
    p = drafter.PRICE
    cost = ((u.input_tokens or 0) * p["input"] + (u.cache_read_input_tokens or 0) * p["cache_read"]
            + (u.cache_creation_input_tokens or 0) * p["cache_write_1h"] + (u.output_tokens or 0) * p["output"]) / 1e6
    return json.loads(text), round(cost, 4)


_PII = re.compile(r"(?<!\d)[6-9]\d{9}(?!\d)|[\w.+-]+@(?!powerup\.money)[\w-]+\.[\w.]+|[A-Z]{5}\d{4}[A-Z]")


def run(by: str, svc=None, client=None) -> dict:
    """Collect, call the model, store the new proposals and questions. Returns the run summary."""
    state = load_state()
    waiting = pending_sessions(state)
    sessions = waiting[:MAX_CASES]
    packets = [p for p in (case_packet(s, svc) for s in sessions) if p]
    started = store.now()
    subjects = {s["thread_id"]: s.get("subject", "") for s in sessions}
    summary = {"at": started, "by": by, "threads_looked_at": len(sessions), "cases": len(packets),
               "proposals": 0, "questions": 0, "cost_usd": 0.0}
    if packets:
        out, cost = call_model(build_request(packets, state), client)
        summary["cost_usd"] = cost
        for prop in out.get("proposals", []):
            pii = bool(_PII.search(prop.get("text", "")))
            state["items"].append({**prop, "id": uuid.uuid4().hex[:10], "run": started, "status": "pending",
                                   "evidence_subjects": [subjects.get(t, t) for t in prop.get("evidence", [])],
                                   "warning": "Looks like it contains customer data. Edit before adding." if pii else ""})
            summary["proposals"] += 1
        for q in out.get("questions", []):
            state["questions"].append({**q, "id": uuid.uuid4().hex[:10], "run": started,
                                       "subject": subjects.get(q["thread_id"], ""), "answer": None, "used": False})
            summary["questions"] += 1
        state.setdefault("one_off", []).extend({**o, "run": started} for o in out.get("one_off", []))
    for q in state["questions"]:  # answers given before this run have now been read
        if q.get("answer"):
            q["used"] = True
    # if more were waiting than one run takes, the next run starts after the last thread read here
    state["last_run"] = _last_activity(sessions[-1]) if len(waiting) > MAX_CASES else started
    state["runs"].append(summary)
    save_state(state)
    return summary


# ---------- 3. decide ----------

def decide(item_id: str, status: str, by: str, text: str | None = None) -> dict:
    if status not in ("approved", "this_email", "skipped", "pending"):
        raise ValueError("Unknown choice.")
    state = load_state()
    item = next((i for i in state["items"] if i["id"] == item_id), None)
    if not item:
        raise ValueError("That learning is gone.")
    if item["status"] == "saved":
        raise ValueError("Already saved to a branch.")
    if text is not None and text.strip() and text.strip() != item["text"].strip():
        item["edited_text"] = text.strip()
    item.update(status=status, decided_by=by, decided_at=store.now())
    save_state(state)
    return item


def answer(question_id: str, text: str | None, by: str) -> dict:
    state = load_state()
    q = next((x for x in state["questions"] if x["id"] == question_id), None)
    if not q:
        raise ValueError("That question is gone.")
    if text and text.strip():
        q.update(answer=text.strip(), answered_by=by, answered_at=store.now(), used=False)
    else:  # skipped
        q.update(answer=None, skipped=True, used=True, answered_by=by)
    save_state(state)
    return q


# ---------- 4. save ----------

ALLOWED = set(drafter.KNOWLEDGE_DIRS)


def _git(*args, cwd=None) -> str:
    r = subprocess.run(["git", *args], cwd=cwd or config.REPO, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError((r.stderr or r.stdout).strip() or f"git {args[0]} failed")
    return r.stdout.strip()


def apply_edit(root, item: dict) -> None:
    rel = item["file"].strip().lstrip("/")
    parts = rel.split("/")
    if ".." in parts or parts[0] not in ALLOWED or not rel.endswith(".md"):
        raise ValueError(f"{rel}: learnings can only change knowledge files.")
    path = root / rel
    text = (item.get("edited_text") or item["text"]).rstrip() + "\n"
    if item["action"] == "new_file":
        if path.exists():
            raise ValueError(f"{rel} already exists.")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return
    if not path.exists():
        raise ValueError(f"{rel} does not exist.")
    cur = path.read_text(encoding="utf-8")
    if item["action"] == "append":
        path.write_text(cur.rstrip() + "\n\n" + text, encoding="utf-8")
        return
    find = item.get("find") or ""
    if cur.count(find) != 1:
        raise ValueError(f"{rel}: the passage to replace is no longer there exactly once. Skip it or edit the file by hand.")
    path.write_text(cur.replace(find, text.rstrip("\n")), encoding="utf-8")


def _changelog(root, items: list[dict], who: str) -> None:
    p = root / "changelog" / "CHANGELOG.md"
    cur = p.read_text(encoding="utf-8")
    lines = [f"- {i['file']}: {i['title']}" for i in items]
    entry = (f"## {dt.date.today().isoformat()} · Learnings from the tool\n\n" + "\n".join(lines)
             + f"\n- Approved by: {who} (Learnings page).\n\n")
    head, sep, rest = cur.partition("\n## ")
    p.write_text(head.rstrip() + "\n\n\n" + entry + ("## " + rest if sep else ""), encoding="utf-8")


def compare_url(branch: str) -> str | None:
    try:
        url = _git("remote", "get-url", "origin")
    except RuntimeError:
        return None
    m = re.search(r"github\.com[:/](.+?)(?:\.git)?$", url)
    return f"https://github.com/{m.group(1)}/compare/{branch}?expand=1" if m else None


def save(who: str, push: bool = True) -> dict:
    """Write every approved learning on a new branch (separate worktree), commit, push."""
    state = load_state()
    items = [i for i in state["items"] if i["status"] == "approved"]
    if not items:
        raise ValueError("Approve at least one learning first.")
    branch = "learn/" + dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    WORKTREE = worktree()
    _git("fetch", "origin", "main")
    _git("worktree", "prune")
    if WORKTREE.exists():
        _git("worktree", "remove", "--force", str(WORKTREE))
    _git("worktree", "add", "-b", branch, str(WORKTREE), "origin/main")
    errors = []
    done = []
    for i in items:
        try:
            apply_edit(WORKTREE, i)
            done.append(i)
        except ValueError as e:
            errors.append({"id": i["id"], "title": i["title"], "error": str(e)})
    if not done:
        _git("worktree", "remove", "--force", str(WORKTREE))
        _git("branch", "-D", branch)
        return {"ok": False, "errors": errors}
    _changelog(WORKTREE, done, who)
    _git("add", "-A", cwd=WORKTREE)
    _git("-c", "user.name=Prime Mail Desk", "-c", "user.email=noreply@powerup.money", "commit", "-m",
         f"Learnings from the tool ({len(done)})\n\nApproved by {who} on the Learnings page.", cwd=WORKTREE)
    pushed, push_error = False, None
    if push:
        try:
            _git("push", "-u", "origin", branch, cwd=WORKTREE)
            pushed = True
        except RuntimeError as e:
            push_error = str(e)
    for i in done:
        i.update(status="saved", branch=branch, saved_at=store.now())
    save_state(state)
    return {"ok": True, "branch": branch, "saved": len(done), "errors": errors, "pushed": pushed,
            "push_error": push_error, "push_command": f'git -C "{WORKTREE}" push -u origin {branch}',
            "compare_url": compare_url(branch)}


def view(state: dict | None = None) -> dict:
    state = state or load_state()
    return {"last_run": state.get("last_run"), "new_threads": count_new(state),
            "runs": state.get("runs", [])[-10:][::-1],
            "items": [i for i in state["items"] if i["status"] in ("pending", "approved")],
            "decided": [i for i in state["items"] if i["status"] not in ("pending", "approved")][-30:][::-1],
            "questions": [q for q in state.get("questions", []) if not q.get("answer") and not q.get("skipped")],
            "one_off": state.get("one_off", [])[-20:][::-1]}
