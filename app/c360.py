"""Customer 360: find the member and collect their rows (docs/customer360-lookup.md).

Read-only. Order: phone in the subject, then phone in the member's messages, then the member's email.
Nothing is written anywhere except the local session log.
"""
from __future__ import annotations

import io
import re
import threading
import time

import openpyxl
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaIoBaseDownload

from . import config, google_auth

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
_PHONE = re.compile(r"(?<!\d)(?:\+?91[\s-]?|0)?([6-9]\d{2}[\s-]?\d{3}[\s-]?\d{4}|[6-9]\d{4}[\s-]?\d{5})(?!\d)")
_mapping_cache = {"at": 0.0, "rows": None, "header": None}
_lock = threading.Lock()


def _sheets():
    return build("sheets", "v4", credentials=google_auth.credentials("sheets"), cache_discovery=False)


def _drive():
    return build("drive", "v3", credentials=google_auth.credentials("sheets"), cache_discovery=False)


def phones_in(text: str) -> list[str]:
    out = []
    for m in _PHONE.finditer(text or ""):
        d = re.sub(r"\D", "", m.group(1))[-10:]
        if len(d) == 10 and d not in out:
            out.append(d)
    return out


def _last10(v) -> str:
    return re.sub(r"\D", "", str(v or ""))[-10:]


def mapping() -> tuple[list[str], list[list[str]]]:
    """The Mapping tab (header, rows), cached for 15 minutes."""
    with _lock:
        if _mapping_cache["rows"] is None or time.time() - _mapping_cache["at"] > 900:
            res = _sheets().spreadsheets().values().get(
                spreadsheetId=config.C360_COMMON_ID, range="Mapping!A1:Z").execute()
            values = res.get("values", [])
            _mapping_cache.update(at=time.time(), header=[h.strip().upper() for h in values[0]], rows=values[1:])
        return _mapping_cache["header"], _mapping_cache["rows"]


def _row_dict(header, row) -> dict:
    return {h: (row[i] if i < len(row) else "") for i, h in enumerate(header)}


def search(subject: str, member_text: str, senders: list[str], manual: str = "") -> dict:
    """Find candidate accounts. Returns {"matched_by": ..., "matches": [...]}."""
    header, rows = mapping()
    recs = [_row_dict(header, r) for r in rows]

    def by_phone(phones):
        return [r for r in recs if _last10(r.get("PHONE")) in phones]

    def by_email(emails):
        emails = {e.strip().lower() for e in emails if e}
        return [r for r in recs if str(r.get("EMAIL", "")).strip().lower() in emails]

    steps = []
    if manual:
        m = manual.strip()
        if "@" in m:
            steps.append(("email you typed", lambda: by_email([m])))
        elif re.fullmatch(r"[A-Za-z]\S+", m):
            steps.append(("user ID you typed",
                          lambda: [r for r in recs if m in (str(r.get("USER_ID")), str(r.get("PU_USER_ID")))]))
        else:
            steps.append(("phone you typed", lambda: by_phone(phones_in(m) or [_last10(m)])))
    else:
        steps += [
            ("phone in subject", lambda: by_phone(phones_in(subject))),
            ("phone in email body", lambda: by_phone(phones_in(member_text))),
            ("sender email", lambda: by_email(senders)),
        ]
    for label, fn in steps:
        found = fn()
        if found:
            seen, uniq = set(), []
            for r in found:
                if r.get("USER_ID") not in seen:
                    seen.add(r.get("USER_ID"))
                    uniq.append(r)
            return {"matched_by": label, "matches": [_public(r) for r in uniq]}
    return {"matched_by": None, "matches": []}


def _public(r: dict) -> dict:
    phone = _last10(r.get("PHONE"))
    return {
        "user_id": r.get("USER_ID", ""), "pu_user_id": r.get("PU_USER_ID", ""),
        "email": r.get("EMAIL", ""), "phone_last4": phone[-4:] if phone else "",
        "fetch_date": r.get("FETCH_DATE", ""), "file": r.get("FILE", ""), "file_link": r.get("FILE_LINK", ""),
    }


def _file_id(link: str) -> str:
    m = re.search(r"/d/([\w-]+)", link or "")
    if not m:
        raise RuntimeError("The member's FILE_LINK in Mapping is not a spreadsheet link.")
    fid = m.group(1)
    if fid.startswith(config.FROZEN_PREFIX):
        raise RuntimeError("FILE_LINK points to the frozen sheet; refusing to read it.")
    return fid


def _tabs_via_xlsx(file_id: str) -> dict[str, list[list]]:
    buf = io.BytesIO()
    dl = MediaIoBaseDownload(buf, _drive().files().export_media(fileId=file_id, mimeType=XLSX))
    done = False
    while not done:
        _, done = dl.next_chunk()
    wb = openpyxl.load_workbook(io.BytesIO(buf.getvalue()), read_only=True, data_only=True)
    return {ws.title: [list(r) for r in ws.iter_rows(values_only=True)] for ws in wb.worksheets}


def _tabs_via_sheets(file_id: str) -> dict[str, list[list]]:
    svc = _sheets()
    meta = svc.spreadsheets().get(spreadsheetId=file_id, fields="sheets.properties.title").execute()
    titles = [s["properties"]["title"] for s in meta["sheets"]]
    res = svc.spreadsheets().values().batchGet(spreadsheetId=file_id, ranges=[f"'{t}'" for t in titles]).execute()
    return {t: vr.get("values", []) for t, vr in zip(titles, res.get("valueRanges", []))}


def _cell(v) -> str:
    return "" if v is None else str(v).strip()


def format_tab(name: str, rows: list[list], user_id: str) -> str | None:
    if not rows:
        return None
    header = [_cell(h).upper() for h in rows[0]]
    if "USER_ID" not in header:
        return None
    ui = header.index("USER_ID")
    mine = [r for r in rows[1:] if ui < len(r) and _cell(r[ui]) == user_id]
    if "IS_LATEST" in header:
        li = header.index("IS_LATEST")
        mine = [r for r in mine if li < len(r) and _cell(r[li]).upper() == "TRUE"] or mine
    if not mine:
        return f"## {name}\n(no rows for this USER_ID)"
    content_cols = [i for i, h in enumerate(header) if re.fullmatch(r"CONTENT(_\d+)?", h)]
    if content_cols:
        content_cols.sort(key=lambda i: int(header[i].split("_")[1]) if "_" in header[i] else 1)
        blocks = []
        for r in mine:
            lines = [f"{header[i]}: {_cell(r[i])}" for i in range(len(header))
                     if i not in content_cols and i < len(r) and _cell(r[i])]
            joined = "".join(_cell(r[i]) for i in content_cols if i < len(r))
            lines.append(f"CONTENT (CONTENT..CONTENT_8 joined): {joined}")
            blocks.append("\n".join(lines))
        return f"## {name} ({len(mine)} row{'s' if len(mine) > 1 else ''})\n" + "\n\n".join(blocks)
    lines = ["\t".join(header)] + ["\t".join(_cell(c) for c in r) for r in mine]
    return f"## {name} ({len(mine)} rows)\n" + "\n".join(lines)


def member_data(match: dict) -> str:
    """Every tab's rows for this USER_ID, as text for the draft call."""
    user_id = match["user_id"]
    file_id = _file_id(match["file_link"])
    try:
        tabs = _tabs_via_xlsx(file_id)
    except HttpError:  # e.g. the file is too big to export; read the tabs directly
        tabs = _tabs_via_sheets(file_id)
    try:
        meta = _sheets().spreadsheets().values().get(spreadsheetId=config.C360_COMMON_ID,
                                                    range="Meta!B1:B3").execute().get("values", [])
        sync = " / ".join(v[0] for v in meta if v)
    except HttpError:
        sync = "unknown"
    parts = [f"USER_ID: {user_id}", f"PU_USER_ID: {match.get('pu_user_id', '')}",
             f"FETCH_DATE (last MF Central fetch): {match.get('fetch_date', '')}",
             f"Customer 360 last sync (Meta B1/B2/B3): {sync}"]
    for name, rows in tabs.items():
        block = format_tab(name, rows, user_id)
        if block:
            parts.append(block)
    return "\n\n".join(parts)
