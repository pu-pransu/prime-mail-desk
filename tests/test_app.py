"""Offline tests for the test app (fictional data only). Run: python -m unittest discover tests"""
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["PMD_HOME"] = tempfile.mkdtemp()

from app import c360, drafter, gmail  # noqa: E402
from tests.fakes import FakeGmail, _b64  # noqa: E402


class SplitOutput(unittest.TestCase):
    def test_note_and_email(self):
        text = ("**Internal note**\n- Questions: why small caps cut\n- Files: KB05\n\n**Email:**\n\n"
                "Hi Asha,\n\nYour plan trims small caps because...\n\nBest,\nPrateek\n")
        note, email = drafter.split_output(text)
        self.assertTrue(note.startswith("**Internal note**"))
        self.assertNotIn("Email:", note)
        self.assertTrue(email.startswith("Hi Asha,"))
        self.assertTrue(email.endswith("Prateek"))

    def test_hi_inside_note_uses_last(self):
        note, email = drafter.split_output("Note: member wrote 'Hi team'\nHi there\n\nHi Ravi,\nBody\nBest,\nPrateek")
        self.assertTrue(email.startswith("Hi Ravi,"))


class Sources(unittest.TestCase):
    TEXT = ("**Internal note**\n- Files: KB05 (see ## Sources below)\n\nHi Asha,\n\nPara one.\n\nPara two.\n\nBest,\nPrateek\n\n"
            "## Sources\n\nP1 | answers/funds/KB05-x.md; voice/length.md | data: Allocation.riskProfile | profile explains the cut\n"
            "`P2 | none | data: none | general closing step`\n")

    def test_parse(self):
        src = drafter.parse_sources(self.TEXT)
        self.assertEqual([s["p"] for s in src], ["P1", "P2"])
        self.assertEqual(src[0]["files"], ["answers/funds/KB05-x.md", "voice/length.md"])
        self.assertEqual(src[0]["data"], "Allocation.riskProfile")
        self.assertEqual(src[1]["files"], [])

    def test_email_excludes_sources(self):
        note, email = drafter.split_output(self.TEXT)
        self.assertTrue(email.endswith("Prateek"))
        self.assertNotIn("P1 |", note + email)

    def test_feedback_text(self):
        t = drafter.feedback_text({"feedback": "Shorter.", "source_feedback": [
            {"p": "P1", "files": ["answers/funds/KB05-x.md"], "comment": "wrong profile"}]})
        self.assertIn("Shorter.", t)
        self.assertIn("On P1 (sources: answers/funds/KB05-x.md): wrong profile", t)
        case = drafter.build_case("t", None, [{"draft": "D", "source_feedback": [{"p": "P2", "files": [], "comment": "x"}]}])
        self.assertIn("On P2 (sources: none): x", case)


class Phones(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(c360.phones_in("Plan query +91 98765 43210 and 09123456789"), ["9876543210", "9123456789"])
        self.assertEqual(c360.phones_in("folio 123456789012"), [])


class FormatTab(unittest.TestCase):
    def test_content_join_and_filter(self):
        rows = [["USER_ID", "CONTENT", "CONTENT_2", "UPDATED"],
                ["U1", '{"a":', '1}', "x"], ["U2", "other", "", "y"]]
        out = c360.format_tab("Allocation", rows, "U1")
        self.assertIn('{"a":1}', out)
        self.assertNotIn("other", out)

    def test_is_latest(self):
        rows = [["USER_ID", "IS_LATEST", "AMT"], ["U1", "FALSE", "1"], ["U1", "TRUE", "2"]]
        out = c360.format_tab("Lumpsum", rows, "U1")
        self.assertIn("\t2", out)
        self.assertNotIn("\t1\n", out + "\n")

    def test_frozen_refused(self):
        with self.assertRaises(RuntimeError):
            c360._file_id("https://docs.google.com/spreadsheets/d/1lNcSo76abc/edit")


class Search(unittest.TestCase):
    def setUp(self):
        hdr = ["USER_ID", "PU_USER_ID", "PHONE", "EMAIL", "FETCH_DATE", "FILE", "FILE_LINK"]
        rows = [["U1", "P1", "919876543210", "asha@example.com", "2026-12-01", "f1", "https://x/d/abc/edit"],
                ["U2", "P2", "9000000000", "Asha@Example.com", "2026-12-02", "f2", "https://x/d/def/edit"]]
        self.p = mock.patch.object(c360, "mapping", return_value=(hdr, rows))
        self.p.start()

    def tearDown(self):
        self.p.stop()

    def test_order(self):
        r = c360.search("Plan 98765 43210", "", ["asha@example.com"])
        self.assertEqual(r["matched_by"], "phone in subject")
        self.assertEqual([m["user_id"] for m in r["matches"]], ["U1"])
        r = c360.search("Plan", "call me on 9000000000", ["asha@example.com"])
        self.assertEqual(r["matched_by"], "phone in email body")
        r = c360.search("Plan", "", ["asha@example.com"])
        self.assertEqual(r["matched_by"], "sender email")
        self.assertEqual(len(r["matches"]), 2)  # several matches: the page asks which one
        self.assertEqual(c360.search("x", "", ["nobody@example.com"])["matches"], [])


class GmailFlow(unittest.TestCase):
    def setUp(self):
        self.g = FakeGmail()

    def test_thread_text_and_find(self):
        t = gmail.get_thread(self.g, "T1")
        text = gmail.thread_text(t, self.g.OWN)
        self.assertIn("Member", text)
        self.assertIn("Why did my plan cut small caps?", text)
        found = gmail.find_threads(self.g, "Re: Plan query 9876543210")
        self.assertEqual(found[0]["thread_id"], "T1")
        others = gmail.other_unread_from(self.g, ["asha@example.com"], "T1")
        self.assertEqual([o["thread_id"] for o in others], ["T2"])

    def test_save_create_then_update(self):
        r1 = gmail.save_draft(self.g, "T1", "m1", "Hi Asha,\n\nFirst.\n\nBest,\nPrateek", None, None)
        d = self.g.drafts_db[r1["draft_id"]]["message"]["raw_headers"]
        self.assertEqual(d["Subject"], "Re: Plan query 9876543210")
        self.assertIn("asha@example.com", d["To"])
        self.assertEqual(d["In-Reply-To"], "<m1@mail.example>")
        self.assertIn("arush.kapoor@powerup.money", d["Cc"])  # Arush is copied on every reply
        r2 = gmail.save_draft(self.g, "T1", "m1", "Hi Asha,\n\nSecond.\n\nBest,\nPrateek", r1["draft_id"],
                              "Hi Asha,\n\nFirst.\n\nBest,\nPrateek")
        self.assertEqual(r1["draft_id"], r2["draft_id"])
        self.assertEqual(len(self.g.drafts_db), 1)
        self.assertEqual(self.g.threads_db["T1"][0]["labelIds"], ["INBOX", "UNREAD"])  # still unread

    def test_always_cc_no_duplicate_and_override(self):
        import os
        from tests.fakes import msg
        self.g.threads_db["T1"][0] = msg("m1", "Asha Member <asha@example.com>", self.g.OWN, "Plan query",
                                         "Hi", 1766400000000, ["INBOX", "UNREAD"], cc="Arush <Arush.Kapoor@powerup.money>")
        r = gmail.save_draft(self.g, "T1", "m1", "Hi Asha,\n\nOk.\n\nBest,\nPrateek", None, None)
        cc = self.g.drafts_db[r["draft_id"]]["message"]["raw_headers"]["Cc"]
        self.assertEqual(cc.lower().count("arush.kapoor@powerup.money"), 1)
        os.environ["PMD_ALWAYS_CC"] = ""
        try:
            self.assertEqual(gmail.always_cc(), [])
        finally:
            del os.environ["PMD_ALWAYS_CC"]

    def test_blocks_human_edit(self):
        r1 = gmail.save_draft(self.g, "T1", "m1", "Hi Asha,\n\nFirst.\n\nBest,\nPrateek", None, None)
        self.g.drafts_db[r1["draft_id"]]["message"]["payload"]["body"]["data"] = _b64("Hi Asha, edited by Prateek")
        with self.assertRaises(gmail.SaveBlocked):
            gmail.save_draft(self.g, "T1", "m1", "new", r1["draft_id"], "Hi Asha,\n\nFirst.\n\nBest,\nPrateek")

    def test_blocks_newer_message_and_foreign_draft(self):
        from tests.fakes import msg
        self.g.threads_db["T1"].append(msg("m2", "Asha <asha@example.com>", self.g.OWN, "Re: Plan", "Also SIP?",
                                           1766410000000, ["UNREAD"]))
        with self.assertRaises(gmail.SaveBlocked):
            gmail.save_draft(self.g, "T1", "m1", "x", None, None)
        gmail.save_draft(self.g, "T1", "m2", "Hi Asha,\nok\nBest,\nPrateek", None, None)
        with self.assertRaises(gmail.SaveBlocked):  # a draft this session did not make
            gmail.save_draft(self.g, "T1", "m2", "again", None, None)

    def test_blocks_after_reply(self):
        from tests.fakes import msg
        self.g.threads_db["T1"].append(msg("m3", self.g.OWN, "asha@example.com", "Re: Plan", "Done",
                                           1766420000000, ["SENT"]))
        with self.assertRaises(gmail.SaveBlocked):
            gmail.save_draft(self.g, "T1", "m1", "x", None, None)


class BuildCase(unittest.TestCase):
    def test_history(self):
        case = drafter.build_case("thread", None, [{"draft": "D1", "feedback": "shorter"}])
        self.assertIn("Not supplied", case)
        self.assertIn('<reviewer_feedback round="1">\nshorter', case)

    def test_repo_excludes_evals_and_docs(self):
        repo = drafter.load_repo()
        self.assertNotIn('path="evals/', repo)
        self.assertNotIn('path="docs/', repo)
        self.assertNotIn('path="app/', repo)


if __name__ == "__main__":
    unittest.main()
