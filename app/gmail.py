"""Gmail: find the email, read the thread, save the reply as a draft.

Safety (docs/server-requirements.md), enforced here in code:
- Never sends. There is no send call anywhere in this app.
- Re-reads the thread before saving; stops if a newer message or a sent reply exists.
- Never overwrites a draft a person edited, and never touches a draft it did not create.
- Reading uses format=full via the API, which does not mark mail as read; labels are not changed.
"""
from __future__ import annotations

import base64
import datetime as dt
import email.utils
import html
import re
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from googleapiclient.discovery import build

from . import config, google_auth

# Always copied on every reply (owner decision, Pransu, 29 Dec 2026). Override with PMD_ALWAYS_CC (comma list; empty = none).
DEFAULT_ALWAYS_CC = "Arush Kapoor <arush.kapoor@powerup.money>"


def always_cc() -> list:
    raw = config.setting("PMD_ALWAYS_CC", DEFAULT_ALWAYS_CC)
    return [a for a in email.utils.getaddresses([raw]) if a[1]]

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
STAFF_DOMAIN = "@powerup.money"


class SaveBlocked(Exception):
    """Saving was stopped by a safety check. The message says why."""


def service():
    return build("gmail", "v1", credentials=google_auth.credentials("gmail"), cache_discovery=False)


def own_address(svc) -> str:
    return svc.users().getProfile(userId="me").execute()["emailAddress"].lower()


# ---------- reading ----------

def _headers(msg) -> dict:
    return {h["name"].lower(): h["value"] for h in msg.get("payload", {}).get("headers", [])}


def _walk(part):
    yield part
    for p in part.get("parts", []) or []:
        yield from _walk(p)


def _decode(data: str) -> str:
    return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4)).decode("utf-8", errors="replace")


def _bodies(msg) -> tuple[str, str]:
    """(plain text, html) of a message; either may be empty."""
    plain, htm = "", ""
    for p in _walk(msg.get("payload", {})):
        data = (p.get("body") or {}).get("data")
        if not data or p.get("filename"):
            continue
        if p.get("mimeType") == "text/plain" and not plain:
            plain = _decode(data)
        elif p.get("mimeType") == "text/html" and not htm:
            htm = _decode(data)
    return plain, htm


def html_to_text(h: str) -> str:
    h = re.sub(r"(?is)<(script|style).*?</\1>", "", h)
    h = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</tr>|</h\d>", "\n", h)
    h = re.sub(r"(?s)<[^>]+>", "", h)
    h = html.unescape(h)
    return re.sub(r"\n{3,}", "\n\n", h).strip()


_QUOTE_START = re.compile(
    r"^(On .{5,200}wrote:\s*$|-{2,}\s*Original Message\s*-{2,}|From: .+\n(Sent|Date): )", re.M | re.I)


def strip_quoted(text: str) -> str:
    """Drop the quoted trail; every earlier message is already in the thread text."""
    m = _QUOTE_START.search(text)
    if m:
        text = text[: m.start()]
    lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith(">")]
    return "\n".join(lines).strip()


def message_text(msg) -> str:
    plain, htm = _bodies(msg)
    return strip_quoted(plain or html_to_text(htm))


def _date(msg) -> dt.datetime:
    return dt.datetime.fromtimestamp(int(msg["internalDate"]) / 1000, IST)


def is_ours(msg, own: str) -> bool:
    frm = email.utils.parseaddr(_headers(msg).get("from", ""))[1].lower()
    return "SENT" in msg.get("labelIds", []) or frm == own


def is_staff(msg, own: str) -> bool:
    frm = email.utils.parseaddr(_headers(msg).get("from", ""))[1].lower()
    return is_ours(msg, own) or frm.endswith(STAFF_DOMAIN)


def get_thread(svc, thread_id: str) -> dict:
    return svc.users().threads().get(userId="me", id=thread_id, format="full").execute()


def real_messages(thread) -> list:
    """Messages in date order, without drafts."""
    msgs = [m for m in thread.get("messages", []) if "DRAFT" not in m.get("labelIds", [])]
    return sorted(msgs, key=lambda m: int(m["internalDate"]))


def thread_text(thread, own: str) -> str:
    """The thread as plain text for the draft call, oldest first."""
    out = []
    for m in real_messages(thread):
        h = _headers(m)
        who = "PowerUp (us)" if is_staff(m, own) else "Member"
        out.append(
            f"--- Message ({who}) ---\nFrom: {h.get('from', '')}\nTo: {h.get('to', '')}\n"
            + (f"Cc: {h['cc']}\n" if h.get("cc") else "")
            + f"Date: {_date(m):%d %b %Y, %I:%M %p} IST\nSubject: {h.get('subject', '')}\n\n{message_text(m)}\n")
    return "\n".join(out)


def member_senders(thread, own: str) -> list[str]:
    seen = []
    for m in real_messages(thread):
        if not is_staff(m, own):
            addr = email.utils.parseaddr(_headers(m).get("from", ""))[1].lower()
            if addr and addr not in seen:
                seen.append(addr)
    return seen


def clean_subject(subject: str) -> str:
    s = subject.strip()
    while True:
        new = re.sub(r"^(re|fwd?|fw)\s*:\s*", "", s, flags=re.I)
        if new == s:
            return s
        s = new


def _summary(svc, thread_id: str, own: str) -> dict:
    t = get_thread(svc, thread_id)
    msgs = real_messages(t)
    unread = [m for m in msgs if "UNREAD" in m.get("labelIds", []) and not is_ours(m, own)]
    first_unread = unread[0] if unread else msgs[-1]
    last = msgs[-1]
    h = _headers(msgs[0])
    return {
        "thread_id": thread_id,
        "subject": h.get("subject", "(no subject)"),
        "from": _headers(first_unread).get("from", ""),
        "first_unread_at": _date(first_unread).isoformat(),
        "first_unread_ts": int(first_unread["internalDate"]),
        "messages": len(msgs),
        "last_is_ours": is_ours(last, own),
        "senders": member_senders(t, own),
    }


def find_threads(svc, subject: str) -> list[dict]:
    """Unread threads whose subject matches, earliest unread message first."""
    own = own_address(svc)
    words = clean_subject(subject).replace('"', " ")
    res = svc.users().threads().list(userId="me", q=f'is:unread subject:"{words}"', maxResults=25).execute()
    out = [_summary(svc, t["id"], own) for t in res.get("threads", [])]
    want = re.sub(r"\s+", " ", clean_subject(subject)).lower()
    for s in out:
        s["exact"] = re.sub(r"\s+", " ", clean_subject(s["subject"])).lower() == want
    return sorted(out, key=lambda s: (not s["exact"], s["first_unread_ts"]))


def other_unread_from(svc, senders: list[str], exclude_thread: str) -> list[dict]:
    """Other unread threads from the same member, earliest first."""
    if not senders:
        return []
    own = own_address(svc)
    q = "is:unread (" + " OR ".join(f"from:{s}" for s in senders) + ")"
    res = svc.users().threads().list(userId="me", q=q, maxResults=10).execute()
    out = [_summary(svc, t["id"], own) for t in res.get("threads", []) if t["id"] != exclude_thread]
    return sorted(out, key=lambda s: s["first_unread_ts"])


def reply_sent(svc, thread_id: str) -> bool:
    """True if the last real message in the thread is our sent reply."""
    own = own_address(svc)
    msgs = real_messages(get_thread(svc, thread_id))
    return bool(msgs) and is_ours(msgs[-1], own)


# ---------- saving ----------

def _draft_body_text(draft) -> str:
    plain, htm = _bodies(draft["message"])
    return strip_quoted(plain or html_to_text(htm))


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def build_reply(last_msg, own: str, body: str, thread_id: str) -> dict:
    """A reply-all to the last message, with the original quoted below, as a raw MIME draft."""
    h = _headers(last_msg)
    reply_to = h.get("reply-to") or h.get("from", "")
    to_addrs = [a for a in email.utils.getaddresses([reply_to]) if a[1]]
    cc_addrs = [a for a in email.utils.getaddresses([h.get("to", ""), h.get("cc", "")]) if a[1]]
    taken = {own} | {a[1].lower() for a in to_addrs}
    cc_final = []
    for a in cc_addrs + always_cc():
        if a[1].lower() not in taken:
            taken.add(a[1].lower())
            cc_final.append(a)

    subject = h.get("subject", "")
    if not re.match(r"^re\s*:", subject, re.I):
        subject = "Re: " + subject

    plain_orig, html_orig = _bodies(last_msg)
    when = f"{_date(last_msg):%a, %d %b %Y at %I:%M %p}"
    attribution = f"On {when}, {h.get('from', '')} wrote:"
    if html_orig:
        quoted_html = re.sub(r'(?i)<img[^>]+src=["\']cid:[^>]*>', "", html_orig)  # inline images are not re-attached
    else:
        quoted_html = "<br>".join(html.escape(x) for x in plain_orig.splitlines())
    body_html = "".join(f"<p>{html.escape(p).replace(chr(10), '<br>')}</p>"
                        for p in re.split(r"\n\s*\n", body.strip()))
    full_html = (f'<div dir="ltr">{body_html}</div><br><div class="gmail_quote">'
                 f'<div dir="ltr" class="gmail_attr">{html.escape(attribution)}<br></div>'
                 f'<blockquote class="gmail_quote" style="margin:0 0 0 .8ex;border-left:1px #ccc solid;'
                 f'padding-left:1ex">{quoted_html}</blockquote></div>')
    quoted_plain = "\n".join("> " + x for x in (plain_orig or html_to_text(html_orig)).splitlines())
    full_plain = f"{body.strip()}\n\n{attribution}\n{quoted_plain}\n"

    mime = MIMEMultipart("alternative")
    mime.attach(MIMEText(full_plain, "plain", "utf-8"))
    mime.attach(MIMEText(full_html, "html", "utf-8"))
    mime["To"] = ", ".join(email.utils.formataddr(a) for a in to_addrs)
    if cc_final:
        mime["Cc"] = ", ".join(email.utils.formataddr(a) for a in cc_final)
    mime["Subject"] = subject
    if h.get("message-id"):
        mime["In-Reply-To"] = h["message-id"]
        mime["References"] = (h.get("references", "") + " " + h["message-id"]).strip()
    raw = base64.urlsafe_b64encode(mime.as_bytes()).decode()
    return {"message": {"raw": raw, "threadId": thread_id}}


def save_draft(svc, thread_id: str, drafted_on_msg_id: str, body: str,
               our_draft_id: str | None, our_last_saved: str | None) -> dict:
    """Create or update our draft reply in the thread, after the safety checks."""
    own = own_address(svc)
    thread = get_thread(svc, thread_id)
    msgs = real_messages(thread)
    if not msgs:
        raise SaveBlocked("The thread is empty or was deleted.")
    last = msgs[-1]
    if last["id"] != drafted_on_msg_id:
        if is_ours(last, own):
            raise SaveBlocked("Someone already replied in this thread after the draft was made. Nothing saved.")
        raise SaveBlocked("A newer message arrived in this thread. Redraft so the reply covers it. Nothing saved.")
    if is_ours(last, own):
        raise SaveBlocked("The last message in this thread is already our reply. Nothing saved.")

    drafts_in_thread = [m["id"] for m in thread.get("messages", []) if "DRAFT" in m.get("labelIds", [])]
    existing = None
    if drafts_in_thread:
        all_drafts = svc.users().drafts().list(userId="me", maxResults=500).execute().get("drafts", [])
        ids_here = {d["id"] for d in all_drafts if d["message"]["id"] in drafts_in_thread}
        if our_draft_id and our_draft_id in ids_here:
            existing = svc.users().drafts().get(userId="me", id=our_draft_id, format="full").execute()
            if our_last_saved is not None and _norm(_draft_body_text(existing)) != _norm(our_last_saved):
                raise SaveBlocked("The draft in Gmail was edited by a person after it was saved. "
                                  "Their version is kept. Nothing saved.")
            if len(ids_here) > 1:
                raise SaveBlocked("This thread has another draft that this app did not make. Nothing saved.")
        else:
            raise SaveBlocked("This thread already has a draft that this app did not make "
                              "(or it was replaced in Gmail). Nothing saved.")
    elif our_draft_id:
        # Our earlier draft is gone (sent or deleted by a person). Don't recreate it silently.
        raise SaveBlocked("The draft saved earlier is no longer in Gmail (sent or deleted). Nothing saved.")

    payload = build_reply(last, own, body, thread_id)
    if existing:
        d = svc.users().drafts().update(userId="me", id=existing["id"], body=payload).execute()
    else:
        d = svc.users().drafts().create(userId="me", body=payload).execute()
    return {"draft_id": d["id"], "message_id": d["message"]["id"]}
