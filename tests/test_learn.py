"""Offline tests for the learning loop (fictional data only, no API calls, local git remote)."""
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.setdefault("PMD_HOME", tempfile.mkdtemp())

from app import config, learn, store  # noqa: E402
from tests.fakes import FakeGmail, msg  # noqa: E402
from tests.test_team import fresh_home  # noqa: E402

RULE = "- A member who asks for an exact % per category gets the ranges first. (owner decision, via Learnings page, 2026-12-29)"
PROPOSAL = {"title": "Ranges before exact %", "file": "answers/allocation/KB19.md", "action": "append", "find": "",
            "text": RULE, "why": "Reviewer replaced a fixed % with the ranges twice.", "evidence": ["T1"],
            "conflicts": "none", "check_question": "Does the draft give ranges before any single figure?"}


class FakeClient:
    """Stands in for anthropic.Anthropic(): returns fixed JSON and records the request."""

    def __init__(self, out, stop="end_turn"):
        self.out, self.stop, self.calls = out, stop, []
        self.beta = SimpleNamespace(messages=SimpleNamespace(stream=self._stream))

    def _stream(self, **kw):
        self.calls.append(kw)
        message = SimpleNamespace(stop_reason=self.stop, content=[SimpleNamespace(type="text", text=json.dumps(self.out))],
                                  usage=SimpleNamespace(input_tokens=1000, output_tokens=500, cache_read_input_tokens=0,
                                                        cache_creation_input_tokens=0))

        class _S:
            def __enter__(s):
                return s

            def __exit__(s, *a):
                return False

            def get_final_message(s):
                return message
        return _S()


def session(tid, subject, ai, **draft):
    s = store.load(tid)
    s["subject"] = subject
    s["drafts"].append({"at": store.now(), "by": "riya@powerup.money", "on_message_id": "m1" if tid == "T1" else "m9",
                        "email": ai, "sources": [], **draft})
    store.save(s)
    return s


class Collect(unittest.TestCase):
    def setUp(self):
        fresh_home()
        self.g = FakeGmail()

    def test_only_threads_with_changes(self):
        session("T1", "Plan query", "Hi Asha,\nKeep 22% in small caps.", feedback="Give the range, not one figure.")
        session("T2", "SIP date", "Hi Asha,\nYes, from the SIP page.")          # untouched draft
        packets = [learn.case_packet(s) for s in store.all_sessions()]
        kept = [p for p in packets if p]
        self.assertEqual([p["thread_id"] for p in kept], ["T1"])
        self.assertEqual(kept[0]["rounds"][0]["correction"], "Give the range, not one figure.")

    def test_sent_reply_that_differs_counts(self):
        session("T2", "SIP date", "Hi Asha,\nYes, from the SIP page.")
        self.g.threads_db["T2"].append(msg("m10", "Prateek <prateek@powerup.money>", "asha@example.com", "Re: SIP date",
                                           "Hi Asha,\nYes. Go to SIP Plan, then Edit.", 1766490000000, ["SENT"]))
        p = learn.case_packet(store.load("T2"), self.g)
        self.assertIn("SIP Plan, then Edit", p["sent_from_gmail"])
        self.assertIn("member_email", p)

    def test_sent_reply_same_as_draft_is_not_a_change(self):
        session("T2", "SIP date", "Hi Asha,\nYes, from the SIP page.")
        self.g.threads_db["T2"].append(msg("m10", "Prateek <prateek@powerup.money>", "asha@example.com", "Re: SIP date",
                                           "Hi Asha,\nYes,  from the SIP page.", 1766490000000, ["SENT"]))
        self.assertIsNone(learn.case_packet(store.load("T2"), self.g))


class RunDecide(unittest.TestCase):
    def setUp(self):
        fresh_home()

    def test_run_stores_proposals_and_questions(self):
        session("T1", "Plan query", "Keep 22%.", feedback="Give the range.")
        client = FakeClient({"proposals": [PROPOSAL, {**PROPOSAL, "title": "Bad", "text": "Call 9876543210"}],
                             "questions": [{"thread_id": "T1", "question": "Why drop the tax line?", "context": "Round 2"}],
                             "one_off": [{"thread_id": "T1", "summary": "Fixed the member's SIP amount."}]})
        s = learn.run("boss@powerup.money", None, client)
        self.assertEqual((s["cases"], s["proposals"], s["questions"]), (1, 2, 1))
        sent = client.calls[0]
        self.assertEqual(sent["model"], "claude-opus-5-6")
        self.assertIn("json_schema", json.dumps(sent["output_config"]))
        self.assertIn("Give the range.", sent["messages"][0]["content"])
        v = learn.view()
        self.assertEqual(v["items"][0]["evidence_subjects"], ["Plan query"])
        self.assertTrue(v["items"][1]["warning"])          # phone number spotted
        self.assertEqual(v["new_threads"], 0)               # nothing new since the run
        self.assertEqual(v["questions"][0]["subject"], "Plan query")

        learn.answer(v["questions"][0]["id"], "Tax is covered by the plan screen.", "boss@powerup.money")
        learn.decide(v["items"][0]["id"], "approved", "boss@powerup.money", RULE + " Edited.")
        learn.decide(v["items"][1]["id"], "skipped", "boss@powerup.money")
        v = learn.view()
        self.assertEqual(v["items"][0]["edited_text"], RULE + " Edited.")
        self.assertEqual(v["decided"][0]["status"], "skipped")

        # the next run re-reads the thread with the answer, and is told what was already decided
        client2 = FakeClient({"proposals": [], "questions": [], "one_off": []})
        learn.run("boss@powerup.money", None, client2)
        req = client2.calls[0]["messages"][0]["content"]
        self.assertIn("Tax is covered by the plan screen.", req)
        self.assertIn("skipped: Bad", req)
        self.assertEqual(learn.count_new(), 0)

    def test_nothing_changed_costs_nothing(self):
        session("T2", "SIP date", "Yes.")
        client = FakeClient({"proposals": [], "questions": [], "one_off": []})
        s = learn.run("boss@powerup.money", None, client)
        self.assertEqual((s["cases"], s["cost_usd"]), (0, 0.0))
        self.assertEqual(client.calls, [])

    def test_refusal_raises(self):
        session("T1", "Plan query", "Keep 22%.", feedback="Give the range.")
        with self.assertRaises(RuntimeError):
            learn.run("boss@powerup.money", None, FakeClient({}, stop="refusal"))


def git(*a, cwd):
    subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True)


class Save(unittest.TestCase):
    def setUp(self):
        fresh_home()
        tmp = pathlib.Path(tempfile.mkdtemp())
        self.remote, self.repo = tmp / "remote.git", tmp / "repo"
        git("init", "--bare", "-b", "main", str(self.remote), cwd=tmp)
        git("init", "-b", "main", str(self.repo), cwd=tmp)
        (self.repo / "answers" / "allocation").mkdir(parents=True)
        (self.repo / "answers" / "allocation" / "KB19.md").write_text("# KB19\n\nRanges.\n")
        (self.repo / "changelog").mkdir()
        (self.repo / "changelog" / "CHANGELOG.md").write_text("# Changelog\n\n## 2026-12-01 · Seed\n\n- seed\n")
        git("add", "-A", cwd=self.repo)
        git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-m", "seed", cwd=self.repo)
        git("remote", "add", "origin", str(self.remote), cwd=self.repo)
        git("push", "-u", "origin", "main", cwd=self.repo)
        self.patch = mock.patch.object(config, "REPO", self.repo)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()

    def _items(self, *props):
        st = learn.load_state()
        for i, p in enumerate(props):
            st["items"].append({**p, "id": f"i{i}", "status": "approved", "run": "x"})
        learn.save_state(st)

    def test_save_pushes_a_branch_and_leaves_checkout_alone(self):
        self._items(PROPOSAL,
                    {**PROPOSAL, "title": "Escape", "file": "../app/x.md"},
                    {**PROPOSAL, "title": "Stale", "action": "replace", "find": "Not in the file"})
        r = learn.save("Boss")
        self.assertTrue(r["ok"] and r["pushed"])
        self.assertEqual(r["saved"], 1)
        self.assertEqual(sorted(e["title"] for e in r["errors"]), ["Escape", "Stale"])
        branches = subprocess.run(["git", "branch", "--list", "learn/*"], cwd=self.remote, capture_output=True, text=True).stdout
        self.assertIn(r["branch"], branches)
        shown = subprocess.run(["git", "show", f"{r['branch']}:answers/allocation/KB19.md"], cwd=self.remote,
                               capture_output=True, text=True).stdout
        self.assertIn("exact % per category", shown)
        log = subprocess.run(["git", "show", f"{r['branch']}:changelog/CHANGELOG.md"], cwd=self.remote,
                             capture_output=True, text=True).stdout
        self.assertIn("Approved by: Boss (Learnings page)", log)
        self.assertLess(log.index("Learnings from the tool"), log.index("Seed"))   # newest first
        # the running checkout did not move and its file is unchanged
        head = subprocess.run(["git", "branch", "--show-current"], cwd=self.repo, capture_output=True, text=True).stdout.strip()
        self.assertEqual(head, "main")
        self.assertNotIn("exact %", (self.repo / "answers" / "allocation" / "KB19.md").read_text())
        st = learn.load_state()
        self.assertEqual([i["status"] for i in st["items"]], ["saved", "approved", "approved"])

    def test_replace_and_push_failure_gives_command(self):
        self._items({**PROPOSAL, "action": "replace", "find": "Ranges.", "text": "Ranges first, always."})
        git("remote", "set-url", "--push", "origin", "/nonexistent/remote.git", cwd=self.repo)
        r = learn.save("Boss")
        self.assertTrue(r["ok"])
        self.assertFalse(r["pushed"])
        self.assertIn("push -u origin " + r["branch"], r["push_command"])
        text = (learn.worktree() / "answers" / "allocation" / "KB19.md").read_text()
        self.assertIn("Ranges first, always.", text)

    def test_nothing_approved(self):
        with self.assertRaises(ValueError):
            learn.save("Boss")


class Endpoints(unittest.TestCase):
    def setUp(self):
        fresh_home()
        from app import server
        server.app.secret_key = b"test"
        self.c = server.app.test_client()
        os.environ["PMD_ADMINS"] = "boss@powerup.money"

    def tearDown(self):
        os.environ.pop("PMD_ADMINS", None)

    def test_admin_only(self):
        self.c.post("/api/signup", json={"email": "riya@powerup.money", "name": "Riya", "password": "longpassword"})
        self.assertEqual(self.c.get("/api/learn").status_code, 403)
        self.assertEqual(self.c.post("/api/learn/run").status_code, 403)
        self.c.post("/api/logout")
        self.c.post("/api/signup", json={"email": "boss@powerup.money", "name": "Boss", "password": "longpassword"})
        session("T1", "Plan query", "Keep 22%.", feedback="Give the range.")
        self.assertEqual(self.c.get("/api/learn").get_json()["new_threads"], 1)
        fake = FakeClient({"proposals": [PROPOSAL], "questions": [], "one_off": []})
        with mock.patch("app.gmail.service", side_effect=RuntimeError("no gmail")), \
                mock.patch("app.learn.anthropic.Anthropic", return_value=fake):
            v = self.c.post("/api/learn/run", json={}).get_json()
        self.assertEqual(v["summary"]["proposals"], 1)
        r = self.c.post("/api/learn/decide", json={"id": v["items"][0]["id"], "status": "this_email"}).get_json()
        self.assertEqual(r["items"], [])
        self.assertEqual(r["decided"][0]["status"], "this_email")
        self.assertEqual(self.c.post("/api/learn/save", json={}).status_code, 400)


if __name__ == "__main__":
    unittest.main()
