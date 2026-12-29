"""Prime Mail Desk test server.

    python -m app.server

Opens on http://localhost:8000. Everyone signs up with a @powerup.money email and logs in.
With PMD_SHARE=1 in ~/.pmd/config.env it also listens on the office network (http://<this-mac>.local:8000).
"""
from __future__ import annotations

import datetime as dt
import os
import traceback

from flask import Flask, jsonify, request, send_from_directory, session as cookie

from . import analytics, c360, config, drafter, gmail, learn, store, users

config.load_env()
app = Flask(__name__, static_folder="static")
app.secret_key = users.secret_key()
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                  PERMANENT_SESSION_LIFETIME=dt.timedelta(days=30))
OPEN_PATHS = {"/", "/api/signup", "/api/login", "/api/me"}
INBOX_LABEL = config.setting("PMD_INBOX_LABEL", "Elite Prime Investor")


@app.before_request
def login_gate():
    if request.path in OPEN_PATHS or request.path.startswith("/static/"):
        return None
    if not cookie.get("user"):
        return fail("Please log in.", 401)
    return None


def me() -> str:
    return cookie["user"]["email"]


@app.post("/api/signup")
def signup():
    b = request.json or {}
    try:
        u = users.signup(b.get("email"), b.get("name"), b.get("password"))
    except ValueError as e:
        return fail(str(e))
    cookie.permanent = True
    cookie["user"] = u
    return jsonify({**u, "admin": users.is_admin(u["email"])})


@app.post("/api/login")
def login():
    b = request.json or {}
    try:
        u = users.login(b.get("email"), b.get("password"))
    except ValueError as e:
        return fail(str(e), 401)
    cookie.permanent = True
    cookie["user"] = u
    return jsonify({**u, "admin": users.is_admin(u["email"])})


@app.post("/api/logout")
def logout():
    cookie.clear()
    return jsonify({"ok": True})


@app.get("/api/me")
def whoami():
    u = cookie.get("user")
    return jsonify({**u, "admin": users.is_admin(u["email"])} if u else {})


def admin() -> bool:
    return users.is_admin(me())


def fail(msg: str, code: int = 400):
    return jsonify({"error": msg}), code


@app.errorhandler(Exception)
def on_error(e):
    traceback.print_exc()
    return fail(str(e) or e.__class__.__name__, 500)


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/status")
def status():
    from . import google_auth
    return jsonify({
        "api_key": bool(os.environ.get("ANTHROPIC_API_KEY")),
        "gmail": google_auth.token_path("gmail").exists(),
        "sheets": google_auth.token_path("sheets").exists(),
        "model": drafter.MODEL,
        "recent": store.recent(by=None if admin() else me()),
        "names": users.names(),
    })


@app.post("/api/find")
def find():
    subject = (request.json or {}).get("subject", "").strip()
    if not subject:
        return fail("Type the email subject.")
    threads = gmail.find_threads(gmail.service(), subject)
    return jsonify({"threads": threads})


@app.post("/api/open")
def open_thread():
    """Load one thread: its text, the C360 match, and other unread mail from the same member."""
    body = request.json or {}
    thread_id = body["thread_id"]
    svc = gmail.service()
    own = gmail.own_address(svc)
    t = gmail.get_thread(svc, thread_id)
    msgs = gmail.real_messages(t)
    if not msgs:
        return fail("That thread is empty.")
    text = gmail.thread_text(t, own)
    senders = gmail.member_senders(t, own)
    subject = gmail._headers(msgs[0]).get("subject", "")
    member_text = "\n".join(gmail.message_text(m) for m in msgs if not gmail.is_staff(m, own))

    match = {"matched_by": None, "matches": [], "error": None}
    try:
        match.update(c360.search(subject, member_text, senders, body.get("manual", "")))
    except Exception as e:  # C360 trouble should not block drafting
        traceback.print_exc()
        match["error"] = f"Customer 360 lookup failed: {e}"

    session = store.load(thread_id)
    session.update(subject=subject, senders=senders, last_message_id=msgs[-1]["id"])
    store.save(session)
    return jsonify({
        "thread_id": thread_id, "subject": subject, "thread_text": text,
        "last_message_id": msgs[-1]["id"], "last_is_ours": gmail.is_ours(msgs[-1], own),
        "c360": match, "others": gmail.other_unread_from(svc, senders, thread_id),
        "session": _session_view(session),
    })


@app.post("/api/c360")
def lookup_c360():
    """Manual C360 search (phone, email or user ID typed on the page)."""
    body = request.json or {}
    return jsonify(c360.search("", "", [], body.get("manual", "")))


@app.post("/api/draft")
def draft():
    body = request.json or {}
    thread_id = body["thread_id"]
    svc = gmail.service()
    own = gmail.own_address(svc)
    t = gmail.get_thread(svc, thread_id)
    msgs = gmail.real_messages(t)
    session = store.load(thread_id)

    c360_text = None
    match = body.get("match")
    if match:
        if session.get("c360_user") == match["user_id"] and session.get("c360_text"):
            c360_text = session["c360_text"]
        else:
            c360_text = c360.member_data(match)
            session["c360_user"], session["c360_text"] = match["user_id"], c360_text

    feedback = (body.get("feedback") or "").strip()
    edited = (body.get("current_email") or "").strip()
    source_fb = []
    if session["drafts"]:
        by_p = {s["p"]: s for s in session["drafts"][-1].get("sources", [])}
        for f in body.get("source_feedback") or []:
            comment = (f.get("comment") or "").strip()
            if comment:
                src = by_p.get(f.get("p"), {})
                source_fb.append({"p": f.get("p"), "comment": comment,
                                  "files": src.get("files", []), "data": src.get("data", "")})
    redraft = bool(feedback or source_fb)
    if session["drafts"] and redraft:
        last = session["drafts"][-1]
        last["feedback"] = feedback
        last["source_feedback"] = source_fb
        if edited and edited != last["email"].strip():
            last["edited_on_page"] = edited
    history = [{"draft": (d.get("edited_on_page") or d["raw"]), "feedback": d.get("feedback"),
                "source_feedback": d.get("source_feedback")}
               for d in session["drafts"] if d.get("feedback") or d.get("source_feedback")]
    if not redraft:  # a fresh draft starts a new chain
        history = []
        if session["drafts"]:
            session["drafts"][-1].setdefault("abandoned", True)

    result = drafter.run(drafter.build_case(gmail.thread_text(t, own), c360_text, history))
    session["drafts"].append({"at": store.now(), "by": me(), "on_message_id": msgs[-1]["id"], **result})
    session["last_message_id"] = msgs[-1]["id"]
    store.event(session, "draft", me(), round=len(session["drafts"]))
    store.save(session)
    return jsonify({**result, "round": len(session["drafts"]), "session": _session_view(session)})


@app.post("/api/save")
def save():
    body = request.json or {}
    thread_id = body["thread_id"]
    text = (body.get("email") or "").strip()
    if not text:
        return fail("The email is empty.")
    session = store.load(thread_id)
    if not session["drafts"]:
        return fail("Make a draft first.")
    last_ai = session["drafts"][-1]
    prev = session["saves"][-1] if session["saves"] else {}
    try:
        res = gmail.save_draft(gmail.service(), thread_id, last_ai["on_message_id"], text,
                               prev.get("draft_id"), prev.get("text"))
    except gmail.SaveBlocked as e:
        session.setdefault("blocked", []).append({"at": store.now(), "reason": str(e)})
        store.save(session)
        return fail(str(e), 409)
    session["saves"].append({
        "at": store.now(), "by": me(), "draft_id": res["draft_id"], "text": text,
        "edited_vs_ai": text != last_ai["email"].strip(), "ai_round": len(session["drafts"]),
        "why": (body.get("why") or "").strip() or None,
    })
    store.event(session, "save", me())
    store.save(session)
    return jsonify({"ok": True, **res, "gmail_url": f"https://mail.google.com/mail/#all/{thread_id}"})


@app.post("/api/mark")
def mark():
    """Mark as sent / Hold for later / Reopen. For 'sent', check Gmail first unless confirmed."""
    body = request.json or {}
    thread_id, state = body["thread_id"], body.get("state")
    if state not in ("sent", "held", "open"):
        return fail("Unknown state.")
    session = store.load(thread_id)
    if state == "sent" and not body.get("confirm"):
        if not gmail.reply_sent(gmail.service(), thread_id):
            return jsonify({"needs_confirm": True,
                            "message": "No reply found in Gmail for this thread yet. Mark as sent anyway?"})
    store.event(session, state, me())
    store.save(session)
    return jsonify({"ok": True, "state": state, "session": _session_view(session)})


@app.get("/api/held")
def held():
    names = users.names()
    rows = [{"thread_id": s["thread_id"], "subject": s.get("subject", ""), "by": names.get(s.get("state_by"), s.get("state_by")),
             "at": s.get("state_at")} for s in store.all_sessions()
            if s.get("state") == "held" and s.get("state_by") == me()]
    return jsonify({"held": sorted(rows, key=lambda r: r["at"] or "")})


@app.get("/api/analytics")
def stats():
    days = max(1, min(int(request.args.get("days", 14)), 60))
    try:
        inbox = analytics.inbox_counts(gmail.service(), days, INBOX_LABEL)
        inbox_error = None
    except Exception as e:  # Gmail trouble should not hide the people numbers
        traceback.print_exc()
        inbox, inbox_error = analytics.inbox_counts(None, days, INBOX_LABEL), str(e)
    people = analytics.people_by_day(days)
    if not admin():  # others see only their own numbers
        people = {d: {e: v for e, v in p.items() if e == me()} for d, p in people.items()}
    return jsonify({"label": INBOX_LABEL, "today": analytics.today().isoformat(), "inbox": inbox,
                    "inbox_error": inbox_error, "people": people, "names": users.names(), "admin": admin()})


@app.get("/api/admin")
def admin_view():
    if not admin():
        return fail("Admins only.", 403)
    names = users.names()
    held = [{"thread_id": s["thread_id"], "subject": s.get("subject", ""), "by": s.get("state_by"), "at": s.get("state_at")}
            for s in store.all_sessions() if s.get("state") == "held"]
    return jsonify({"activity": analytics.activity(), "held": sorted(held, key=lambda r: r["at"] or ""),
                    "users": [{"email": e, "name": n} for e, n in sorted(names.items())], "names": names})


# ---------- learning loop (admins only) ----------

@app.get("/api/learn")
def learn_view():
    if not admin():
        return fail("Admins only.", 403)
    return jsonify(learn.view())


@app.post("/api/learn/run")
def learn_run():
    if not admin():
        return fail("Admins only.", 403)
    try:
        svc = gmail.service()
    except Exception:  # without Gmail it still learns from what the tool saw
        svc = None
    summary = learn.run(me(), svc)
    return jsonify({"summary": summary, **learn.view()})


@app.post("/api/learn/decide")
def learn_decide():
    if not admin():
        return fail("Admins only.", 403)
    b = request.json or {}
    try:
        learn.decide(b.get("id", ""), b.get("status", ""), me(), b.get("text"))
    except ValueError as e:
        return fail(str(e))
    return jsonify(learn.view())


@app.post("/api/learn/answer")
def learn_answer():
    if not admin():
        return fail("Admins only.", 403)
    b = request.json or {}
    try:
        learn.answer(b.get("id", ""), b.get("answer"), me())
    except ValueError as e:
        return fail(str(e))
    return jsonify(learn.view())


@app.post("/api/learn/save")
def learn_save():
    if not admin():
        return fail("Admins only.", 403)
    try:
        res = learn.save(users.names().get(me(), me()))
    except (ValueError, RuntimeError) as e:
        return fail(str(e))
    return jsonify({"result": res, **learn.view()})


def _session_view(s: dict) -> dict:
    return {"drafts": len(s.get("drafts", [])), "saved": bool(s.get("saves")), "state": s.get("state", "open"),
            "cost_usd": round(sum(d.get("usage", {}).get("cost_usd", 0) for d in s.get("drafts", [])), 3)}


def main():
    share = config.setting("PMD_SHARE") in ("1", "true", "yes") or bool(config.setting("PMD_PASSWORD"))
    host = "0.0.0.0" if share else "127.0.0.1"
    port = int(config.setting("PMD_PORT", "8000"))
    print(f"Prime Mail Desk on http://localhost:{port}" + (" (office network on; everyone logs in)" if share
          else " (this Mac only; set PMD_SHARE=1 to share on the office Wi-Fi)"))
    app.run(host=host, port=port, threaded=True, debug=False)


if __name__ == "__main__":
    main()
