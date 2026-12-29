"""Dashboard numbers.

Per person per day: emails drafted (threads with at least one draft by them that day), marked sent,
put on hold. Read from the session log.
Per day: Elite Prime Investor emails that came in. Counted from Gmail only for days that have ended,
so late tagging is included, then frozen in ~/.pmd/inbox_counts.json.
"""
from __future__ import annotations

import datetime as dt
import json
from collections import defaultdict

from . import config, store

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def ist_day(iso: str) -> str:
    return dt.datetime.fromisoformat(iso).astimezone(IST).date().isoformat()


def today() -> dt.date:
    return dt.datetime.now(IST).date()


def people_by_day(days: int) -> dict:
    """{day: {email: {"drafted": n, "sent": n, "held": n}}} for the last `days` days."""
    since = (today() - dt.timedelta(days=days - 1)).isoformat()
    out: dict = defaultdict(lambda: defaultdict(lambda: {"drafted": 0, "sent": 0, "held": 0}))
    for s in store.all_sessions():
        drafted = set()
        for d in s.get("drafts", []):
            if d.get("by"):
                drafted.add((ist_day(d["at"]), d["by"]))
        for day, by in drafted:
            if day >= since:
                out[day][by]["drafted"] += 1
        for e in s.get("events", []):
            if e.get("type") in ("sent", "held") and e.get("by"):
                day = ist_day(e["at"])
                if day >= since:
                    out[day][e["by"]][e["type"]] += 1
    return {d: dict(v) for d, v in out.items()}


def _cache_path():
    return config.HOME / "inbox_counts.json"


def inbox_counts(svc, days: int, label: str) -> dict:
    """{day: count or None}. None = today (counted tomorrow). Ended days are fetched once, then frozen."""
    p = _cache_path()
    cache = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    key = lambda d: f"{label}|{d}"  # noqa: E731
    out, changed = {}, False
    for i in range(days):
        day = today() - dt.timedelta(days=i)
        ds = day.isoformat()
        if day >= today():
            out[ds] = None
            continue
        if key(ds) not in cache and svc is not None:
            cache[key(ds)] = count_label_messages(svc, label, day)
            changed = True
        out[ds] = cache.get(key(ds))
    if changed:
        config.HOME.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(cache, indent=1), encoding="utf-8")
    return out


def count_label_messages(svc, label: str, day: dt.date) -> int:
    """Member emails with the label that arrived on this IST day (our own sent mail excluded)."""
    start = int(dt.datetime.combine(day, dt.time(), IST).timestamp())
    end = start + 86400
    q = f'label:"{label}" after:{start} before:{end} -in:sent -from:me'
    n, token = 0, None
    while True:
        res = svc.users().messages().list(userId="me", q=q, maxResults=500, pageToken=token).execute()
        n += len(res.get("messages", []))
        token = res.get("nextPageToken")
        if not token:
            return n


def activity(limit: int = 200) -> list[dict]:
    """Everyone's actions, newest first: who, what, which thread, when (admin view)."""
    rows = []
    for s in store.all_sessions():
        for e in s.get("events", []):
            rows.append({"at": e["at"], "by": e.get("by"), "type": e["type"], "thread_id": s["thread_id"],
                         "subject": s.get("subject", ""), "round": e.get("round")})
    rows.sort(key=lambda r: r["at"], reverse=True)
    return rows[:limit]
