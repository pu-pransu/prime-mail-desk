"""Offline tests for logins, sent/hold and the dashboard (fictional data only)."""
import datetime as dt
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.setdefault("PMD_HOME", tempfile.mkdtemp())

from app import analytics, config, store, users  # noqa: E402
from tests.fakes import FakeGmail  # noqa: E402


def fresh_home():
    d = tempfile.mkdtemp()
    config.HOME = __import__("pathlib").Path(d)
    config.SESSIONS = config.HOME / "sessions"
    return d


class Users(unittest.TestCase):
    def setUp(self):
        fresh_home()

    def test_signup_and_login(self):
        users.signup("Riya.S@powerup.money", "Riya", "longpassword")
        self.assertEqual(users.login("riya.s@powerup.money", "longpassword")["name"], "Riya")
        with self.assertRaises(ValueError):
            users.login("riya.s@powerup.money", "wrongpass1")
        raw = (config.HOME / "users.json").read_text()
        self.assertNotIn("longpassword", raw)

    def test_rules(self):
        for email, pw in [("a@gmail.com", "longpassword"), ("a@powerup.money.evil.com", "longpassword"),
                          ("b@powerup.money", "short")]:
            with self.assertRaises(ValueError):
                users.signup(email, "X", pw)
        users.signup("c@powerup.money", "C", "longpassword")
        with self.assertRaises(ValueError):
            users.signup("c@powerup.money", "C", "longpassword")


class Analytics(unittest.TestCase):
    def setUp(self):
        fresh_home()

    def test_people_by_day(self):
        s = store.new("T9") if hasattr(store, "new") else store.load("T9")
        now = store.now()
        s["drafts"] = [{"at": now, "by": "a@powerup.money"}, {"at": now, "by": "a@powerup.money"},
                       {"at": now, "by": "b@powerup.money"}]
        store.event(s, "held", "a@powerup.money")
        store.event(s, "sent", "b@powerup.money")
        store.save(s)
        day = analytics.today().isoformat()
        p = analytics.people_by_day(7)[day]
        self.assertEqual(p["a@powerup.money"], {"drafted": 1, "sent": 0, "held": 1})
        self.assertEqual(p["b@powerup.money"], {"drafted": 1, "sent": 1, "held": 0})
        self.assertEqual(s["state"], "sent")

    def test_inbox_counts_frozen(self):
        calls = []

        class Svc:
            def users(self): return self
            def messages(self): return self
            def list(self, **k):
                calls.append(k["q"])
                return mock.Mock(execute=lambda: {"messages": [{"id": "1"}, {"id": "2"}]})

        out = analytics.inbox_counts(Svc(), 3, "Elite Prime Investor")
        days = sorted(out)
        self.assertIsNone(out[days[-1]])          # today: counted tomorrow
        self.assertEqual(out[days[0]], 2)
        self.assertEqual(len(calls), 2)
        self.assertIn('label:"Elite Prime Investor"', calls[0])
        analytics.inbox_counts(Svc(), 3, "Elite Prime Investor")
        self.assertEqual(len(calls), 2)           # frozen: no new Gmail calls


class Server(unittest.TestCase):
    def setUp(self):
        fresh_home()
        from app import server
        self.server = server
        server.app.secret_key = b"test"
        self.c = server.app.test_client()
        self.g = FakeGmail()

    def test_gate_signup_mark(self):
        self.assertEqual(self.c.get("/api/status").status_code, 401)
        r = self.c.post("/api/signup", json={"email": "riya@powerup.money", "name": "Riya", "password": "longpassword"})
        self.assertEqual(r.status_code, 200)
        with mock.patch("app.gmail.service", return_value=self.g):
            r = self.c.post("/api/mark", json={"thread_id": "T1", "state": "sent"}).get_json()
            self.assertTrue(r["needs_confirm"])     # no reply in Gmail yet
            r = self.c.post("/api/mark", json={"thread_id": "T1", "state": "sent", "confirm": True}).get_json()
            self.assertEqual(r["state"], "sent")
            self.c.post("/api/mark", json={"thread_id": "T2", "state": "held"})
            held = self.c.get("/api/held").get_json()["held"]
            self.assertEqual([h["thread_id"] for h in held], ["T2"])
            self.assertEqual(held[0]["by"], "Riya")
            st = self.c.get("/api/analytics?days=2").get_json()
            today = st["people"][st["today"]]["riya@powerup.money"]
            self.assertEqual((today["sent"], today["held"]), (1, 1))
        self.c.post("/api/logout")
        self.assertEqual(self.c.get("/api/held").status_code, 401)
        self.c.post("/api/signup", json={"email": "amit@powerup.money", "name": "Amit", "password": "longpassword"})
        self.assertEqual(self.c.get("/api/held").get_json()["held"], [])   # each person sees only their own holds
        self.c.post("/api/logout")
        self.assertEqual(self.c.post("/api/login", json={"email": "riya@powerup.money", "password": "x"}).status_code, 401)


class Admin(unittest.TestCase):
    def setUp(self):
        fresh_home()
        from app import server
        server.app.secret_key = b"test"
        self.c = server.app.test_client()
        os.environ["PMD_ADMINS"] = "boss@powerup.money"
        self.g = FakeGmail()

    def tearDown(self):
        os.environ.pop("PMD_ADMINS", None)

    def test_admin_sees_all_others_see_own(self):
        with mock.patch("app.gmail.service", return_value=self.g):
            self.c.post("/api/signup", json={"email": "riya@powerup.money", "name": "Riya", "password": "longpassword"})
            self.c.post("/api/mark", json={"thread_id": "T2", "state": "held"})
            self.assertEqual(self.c.get("/api/admin").status_code, 403)
            self.assertFalse(self.c.get("/api/me").get_json()["admin"])
            self.c.post("/api/logout")
            self.c.post("/api/signup", json={"email": "boss@powerup.money", "name": "Boss", "password": "longpassword"})
            self.assertTrue(self.c.get("/api/me").get_json()["admin"])
            a = self.c.get("/api/admin").get_json()
            self.assertEqual([h["by"] for h in a["held"]], ["riya@powerup.money"])
            self.assertEqual(a["activity"][0]["type"], "held")
            st = self.c.get("/api/analytics?days=1").get_json()
            self.assertIn("riya@powerup.money", st["people"][st["today"]])
            self.assertEqual(len(self.c.get("/api/status").get_json()["recent"]), 1)
            self.c.post("/api/logout")
            self.c.post("/api/signup", json={"email": "amit@powerup.money", "name": "Amit", "password": "longpassword"})
            st = self.c.get("/api/analytics?days=1").get_json()
            self.assertNotIn("riya@powerup.money", st["people"].get(st["today"], {}))
            self.assertEqual(self.c.get("/api/status").get_json()["recent"], [])


if __name__ == "__main__":
    unittest.main()
