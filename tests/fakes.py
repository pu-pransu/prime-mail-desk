"""Fake Gmail service with fictional data, for offline tests. No real customer data."""
import base64
import copy
import email


def _b64(s):
    return base64.urlsafe_b64encode(s.encode()).decode()


def msg(mid, frm, to, subject, body, ts, labels=(), cc="", msgid=None):
    headers = [{"name": "From", "value": frm}, {"name": "To", "value": to}, {"name": "Subject", "value": subject},
               {"name": "Message-ID", "value": msgid or f"<{mid}@mail.example>"}]
    if cc:
        headers.append({"name": "Cc", "value": cc})
    return {"id": mid, "threadId": "T1", "internalDate": str(ts), "labelIds": list(labels),
            "payload": {"mimeType": "multipart/alternative", "headers": headers, "parts": [
                {"mimeType": "text/plain", "body": {"data": _b64(body)}},
                {"mimeType": "text/html", "body": {"data": _b64("<p>" + body.replace("\n", "<br>") + "</p>")}}]}}


class _Req:
    def __init__(self, fn):
        self.fn = fn

    def execute(self):
        return self.fn()


class FakeGmail:
    OWN = "prateek@powerup.money"

    def __init__(self):
        self.threads_db = {"T1": [
            msg("m1", "Asha Member <asha@example.com>", self.OWN, "Plan query 9876543210",
                "Hi Prateek,\nWhy did my plan cut small caps?\nThanks", 1766400000000, ["INBOX", "UNREAD"]),
        ], "T2": [
            msg("m9", "Asha Member <asha@example.com>", self.OWN, "SIP date", "Can I change my SIP date?",
                1766480000000, ["INBOX", "UNREAD"]),
        ]}
        self.drafts_db = {}
        self.sent_calls = 0

    # resource chain
    def users(self):
        return self

    def getProfile(self, userId):
        return _Req(lambda: {"emailAddress": self.OWN})

    def threads(self):
        return _Threads(self)

    def drafts(self):
        return _Drafts(self)

    def messages(self):
        return _Messages()


class _Messages:
    """Only listing (for the dashboard count) is allowed: no send, no label change."""

    def list(self, userId, q, maxResults=500, pageToken=None):
        return _Req(lambda: {"messages": [{"id": "x1"}]})

    def __getattr__(self, name):
        raise AssertionError(f"the app must not call messages().{name} (no send, no label change)")


class _Threads:
    def __init__(self, g):
        self.g = g

    def get(self, userId, id, format="full"):
        def run():
            msgs = copy.deepcopy(self.g.threads_db[id])
            for d in self.g.drafts_db.values():
                if d["message"]["threadId"] == id:
                    msgs.append(d["message"])
            return {"id": id, "messages": msgs}
        return _Req(run)

    def list(self, userId, q, maxResults=25):
        def run():
            if "from:" in q:
                return {"threads": [{"id": "T1"}, {"id": "T2"}]}
            return {"threads": [{"id": "T1"}]}
        return _Req(run)


class _Drafts:
    def __init__(self, g):
        self.g = g

    def _store(self, did, body):
        raw = base64.urlsafe_b64decode(body["message"]["raw"])
        m = email.message_from_bytes(raw)
        plain = next(p.get_payload(decode=True).decode() for p in m.walk() if p.get_content_type() == "text/plain")
        self.g.drafts_db[did] = {"id": did, "message": {
            "id": "dm-" + did, "threadId": body["message"]["threadId"], "internalDate": "1766490000000",
            "labelIds": ["DRAFT"], "raw_headers": dict(m.items()),
            "payload": {"mimeType": "text/plain", "headers": [{"name": k, "value": v} for k, v in m.items()],
                        "body": {"data": _b64(plain)}}}}
        return {"id": did, "message": {"id": "dm-" + did}}

    def create(self, userId, body):
        return _Req(lambda: self._store(f"d{len(self.g.drafts_db) + 1}", body))

    def update(self, userId, id, body):
        return _Req(lambda: self._store(id, body))

    def get(self, userId, id, format="full"):
        return _Req(lambda: copy.deepcopy(self.g.drafts_db[id]))

    def list(self, userId, maxResults=500, q=None):
        return _Req(lambda: {"drafts": [{"id": d["id"], "message": {"id": d["message"]["id"]}}
                                        for d in self.g.drafts_db.values()]})

    def send(self, *a, **k):
        raise AssertionError("send must never be called")
