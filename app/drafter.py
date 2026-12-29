"""The draft call: one stateless API call that reads the whole repo plus one case.

Shared by the web app and tools/draft.py.
"""
from __future__ import annotations

import re

import anthropic

from .config import REPO

MODEL = "claude-opus-5-6"
KNOWLEDGE_DIRS = [
    "rules", "voice", "skills", "product-facts", "answers", "data-guide",
    "app-guide", "routing", "examples", "open-questions", "checks",
]
# Approximate Opus 5.6 prices, USD per million tokens (1-hour cache writes cost 2x input).
PRICE = {"input": 4.00, "output": 20.00, "cache_read": 0.20, "cache_write_1h": 8.00}


def load_repo() -> str:
    """Every knowledge file, in a fixed order so the prompt cache stays valid."""
    parts = []
    for d in KNOWLEDGE_DIRS:
        for p in sorted((REPO / d).rglob("*.md")):
            rel = p.relative_to(REPO).as_posix()
            parts.append(f'<file path="{rel}">\n{p.read_text(encoding="utf-8").strip()}\n</file>')
    return "<repository>\n" + "\n\n".join(parts) + "\n</repository>"


def build_case(thread: str, c360: str | None, history: list[dict] | None = None) -> str:
    """history: earlier rounds of this case, each {"draft": text, "feedback": text}."""
    out = [f"<thread>\n{thread.strip()}\n</thread>"]
    out.append(f"<customer360>\n{c360.strip()}\n</customer360>" if c360 else
               "<customer360>Not supplied. If an answer depends on the plan, say so in the internal note.</customer360>")
    rounds = [h for h in (history or []) if h.get("feedback") or h.get("source_feedback")]
    if rounds:
        for i, h in enumerate(rounds, 1):
            out.append(f'<previous_draft round="{i}">\n{h["draft"].strip()}\n</previous_draft>\n'
                       f'<reviewer_feedback round="{i}">\n{feedback_text(h)}\n</reviewer_feedback>')
        out.append("Re-draft the whole reply applying all reviewer feedback above (the latest round wins "
                   "where they differ). Keep everything the reviewer did not ask to change.")
    out.append("Draft the reply now, following SYSTEM.md.")
    return "\n\n".join(out)


def run(case: str, client: anthropic.Anthropic | None = None) -> dict:
    client = client or anthropic.Anthropic()
    with client.beta.messages.stream(
        model=MODEL,
        max_tokens=32000,
        thinking={"type": "adaptive"},
        output_config={"effort": "high"},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=[
            {"type": "text", "text": (REPO / "SYSTEM.md").read_text(encoding="utf-8")},
            # The whole repo is identical on every call: cache it for an hour, since drafts come in bursts.
            {"type": "text", "text": load_repo(), "cache_control": {"type": "ephemeral", "ttl": "1h"}},
        ],
        messages=[{"role": "user", "content": case}],
    ) as stream:
        msg = stream.get_final_message()

    if msg.stop_reason == "refusal":
        raise RuntimeError("The request was declined; check the case input.")
    text = "\n".join(b.text for b in msg.content if b.type == "text").strip()
    u = msg.usage
    usage = {
        "input": u.input_tokens or 0,
        "cache_read": u.cache_read_input_tokens or 0,
        "cache_write": u.cache_creation_input_tokens or 0,
        "output": u.output_tokens or 0,
        "model": msg.model,
        "stop_reason": msg.stop_reason,
    }
    usage["cost_usd"] = round(
        (usage["input"] * PRICE["input"] + usage["cache_read"] * PRICE["cache_read"]
         + usage["cache_write"] * PRICE["cache_write_1h"] + usage["output"] * PRICE["output"]) / 1e6, 4)
    note, email = split_output(text)
    return {"raw": text, "note": note, "email": email, "sources": parse_sources(text), "usage": usage}


def feedback_text(h: dict) -> str:
    """General feedback plus feedback on specific paragraphs and the sources they came from."""
    lines = []
    if (h.get("feedback") or "").strip():
        lines.append(h["feedback"].strip())
    for f in h.get("source_feedback") or []:
        src = "; ".join(f.get("files") or []) or "none"
        lines.append(f'On {f["p"]} (sources: {src}): {f["comment"].strip()}')
    return "\n".join(lines)


_SRC_HEAD = re.compile(r"^\s*#+\s*Sources\s*$", re.M | re.I)
_SRC_LINE = re.compile(r"^\s*[-*]?\s*`?\s*(P\d+)\s*\|(.*)$", re.M)


def _sources_heading(text: str):
    found = list(_SRC_HEAD.finditer(text))
    return found[-1] if found else None  # the block after the email, not a mention in the note


def parse_sources(text: str) -> list[dict]:
    """The '## Sources' block: one entry per email paragraph with files, data used and the reason."""
    m = _sources_heading(text)
    if not m:
        return []
    out = []
    for line in _SRC_LINE.finditer(text[m.end():]):
        parts = [x.strip().strip("`").strip() for x in line.group(2).rstrip("`").split("|")]
        files = [f.strip().strip("`") for f in (parts[0] if parts else "").split(";") if f.strip()]
        files = [f for f in files if f.lower() != "none"]
        data = parts[1] if len(parts) > 1 else ""
        data = re.sub(r"^data:\s*", "", data, flags=re.I)
        why = " | ".join(parts[2:]) if len(parts) > 2 else ""
        out.append({"p": line.group(1).upper(), "files": files, "data": data, "why": why})
    return out


_HI = re.compile(r"^\s*Hi\b", re.M)


def split_output(text: str) -> tuple[str, str]:
    """Split the model output into (internal note, email). The email starts at the last 'Hi ...' line."""
    m = _sources_heading(text)
    if m:  # the sources block comes after the email; keep it out of both parts
        text = text[: m.start()]
    starts = [m.start() for m in _HI.finditer(text)]
    if not starts:
        return text.strip(), ""
    i = starts[-1]
    note = text[:i]
    email = text[i:]
    # Drop a trailing heading like "**Email:**" or "## Email" left at the end of the note.
    note = re.sub(r"(?:\n|^)\s*(?:#+\s*|\*\*)?\d*\.?\s*Email:?\**\s*:?\s*$", "", note.rstrip()).strip()
    email = email.strip().strip("`").strip()
    # End the email at the sign-off.
    m = re.search(r"^Prateek\s*$", email, re.M)
    if m:
        email = email[: m.end()]
    return note, email
