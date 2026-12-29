"""Prime Mail Desk test server.

    python -m app.server

Opens on http://localhost:8000. With PMD_PASSWORD set in ~/.pmd/config.env it also listens on the
office network (http://<this-mac>.local:8000) and asks everyone for that password.
"""
from __future__ import annotations

import hmac
import os
import traceback

from flask import Flask, Response, jsonify, request, send_from_directory

from . import c360, config, drafter, gmail, store

config.load_env()
app = Flask(__name__, static_folder="static")


@app.before_request
def password_gate():
    pw = config.setting("PMD_PASSWORD")
    if not pw:
        return None
    auth = request.authorization
    if auth and hmac.compare_digest(auth.password or "", pw):
        return None
    return Response("Password needed", 401, {"WWW-Authenticate": 'Basic realm="Prime Mail Desk"'})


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
        "recent": store.recent(),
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
    session["drafts"].append({"at": store.now(), "on_message_id": msgs[-1]["id"], **result})
    session["last_message_id"] = msgs[-1]["id"]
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
        "at": store.now(), "draft_id": res["draft_id"], "text": text,
        "edited_vs_ai": text != last_ai["email"].strip(), "ai_round": len(session["drafts"]),
        "why": (body.get("why") or "").strip() or None,
    })
    store.save(session)
    return jsonify({"ok": True, **res, "gmail_url": f"https://mail.google.com/mail/#all/{thread_id}"})


def _session_view(s: dict) -> dict:
    return {"drafts": len(s.get("drafts", [])), "saved": bool(s.get("saves")),
            "cost_usd": round(sum(d.get("usage", {}).get("cost_usd", 0) for d in s.get("drafts", [])), 3)}


def main():
    pw = config.setting("PMD_PASSWORD")
    host = "0.0.0.0" if pw else "127.0.0.1"
    port = int(config.setting("PMD_PORT", "8000"))
    print(f"Prime Mail Desk on http://localhost:{port}" + (" (office network on, password required)" if pw
          else " (this Mac only; set PMD_PASSWORD to share on the office Wi-Fi)"))
    app.run(host=host, port=port, threaded=True, debug=False)


if __name__ == "__main__":
    main()
