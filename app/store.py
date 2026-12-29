"""Local learning log: one JSON file per thread in ~/.pmd/sessions (holds customer data, never in Git).

Each file keeps the whole chain: every AI draft, the corrections between them, what was saved
to Gmail (and how it differed from the AI text), and the optional reason for edits. The update
step (later) reads these and compares them with what was actually sent.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import threading

from . import config

_lock = threading.Lock()


def _path(thread_id: str):
    safe = re.sub(r"[^\w-]", "", thread_id)
    return config.SESSIONS / f"{safe}.json"


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec="seconds")


def load(thread_id: str) -> dict:
    p = _path(thread_id)
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {"thread_id": thread_id, "created_at": now(), "drafts": [], "saves": [], "events": [],
            "state": "open"}


def event(session: dict, kind: str, by: str, **extra) -> None:
    """Log what happened to a thread (draft, save, sent, held, reopened), by whom and when."""
    session.setdefault("events", []).append({"at": now(), "type": kind, "by": by, **extra})
    if kind in ("sent", "held", "open"):
        session["state"] = kind
        session["state_by"], session["state_at"] = by, session["events"][-1]["at"]


def touched_by(session: dict, email: str) -> bool:
    return any(x.get("by") == email for x in session.get("drafts", []) + session.get("events", []))


def all_sessions() -> list[dict]:
    if not config.SESSIONS.exists():
        return []
    return [json.loads(p.read_text(encoding="utf-8")) for p in config.SESSIONS.glob("*.json")]


def save(session: dict) -> None:
    with _lock:
        config.SESSIONS.mkdir(parents=True, exist_ok=True)
        p = _path(session["thread_id"])
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(session, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(p)
        p.chmod(0o600)


def recent(limit: int = 30, by: str | None = None) -> list[dict]:
    if not config.SESSIONS.exists():
        return []
    out = []
    for p in sorted(config.SESSIONS.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        if len(out) >= limit:
            break
        s = json.loads(p.read_text(encoding="utf-8"))
        if by and not touched_by(s, by):
            continue
        out.append({"thread_id": s["thread_id"], "subject": s.get("subject", ""),
                    "drafts": len(s.get("drafts", [])), "saved": bool(s.get("saves")),
                    "state": s.get("state", "open"), "by": s.get("state_by") or
                    next((d.get("by") for d in reversed(s.get("drafts", [])) if d.get("by")), None),
                    "cost_usd": round(sum(d.get("usage", {}).get("cost_usd", 0) for d in s.get("drafts", [])), 3),
                    "updated": dt.datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="minutes")})
    return out
