"""Disposable, synthetic tests. No provider, tracker or production state."""
import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from topic_rehearsal import Rehearsal, Refused, checksum, deliver, exercise


class Scenario(unittest.TestCase):
    def setUp(self):
        self.r = self.enterContext(Rehearsal())
        self.apply = self.r.apply

    def confirm(self, topic="T1"):
        self.r.capture([("start", topic)])
        self.apply("Principal", "confirm-" + topic, "confirm", topic, named={topic: "O"})

    def job(self, name="one", actor="A", objective="continuity", op=None, **kw):
        return self.apply("O", op or name, "dispatch", "T1", expected=1,
                          job=name, participant=actor, objective=objective, **kw)

    def submit(self, op="submit", job="one", actor="A", base=1, rid="r1", finding="cache", **kw):
        return self.apply(actor, op, "submit", "T1", job=job, base=base,
                          finding=finding, rid=rid, **kw)

    def view(self):
        return self.r.view("O", "T1")

    def test_capture_and_dispositions(self):
        r = self.r
        cues = [("a", "T1"), ("b", "T1"), ("c", "Second")]
        r.capture(cues)
        cues.append(("d", "Third"))
        self.assertEqual(r.capture(cues, True, False), (["T1", "Second", "Third"], False))
        self.assertEqual(r.scratch["Third"]["source"], "HARVEST")
        r.disposition("Principal", "Second", "ambiguous")
        with self.assertRaises(Refused):
            self.apply("Principal", "all", "confirm", "T1", named={"T1":"O","Second":"O"})
        self.assertEqual(r.head[0], 0)
        r.allow("Principal", "T1", "confirm")
        with self.assertRaises(Refused):
            self.apply("Principal", "confirm", "confirm", "T1", named={"T1":"O"})
        r.allow("Principal", "T1", "confirm appoint")
        for _ in range(2):
            self.apply("Principal", "confirm", "confirm", "T1", named={"T1":"O"})
        self.assertEqual(self.view()["origins"], ["a", "b"])
        self.assertEqual(self.view()["jobs"], {})
        r.disposition("Principal", "Second", "rejected")
        r.disposition("Principal", "Third", "deferred")
        r.reconnect()
        self.assertEqual(r.capture(cues, True)[0], [])
        self.assertEqual(r.head[0], 1)

    def test_parallel_capacity_and_revocation(self):
        self.confirm()
        self.job()
        self.job("two", "B", "permission")
        self.assertEqual(self.job("duplicate"), "one")
        self.job("three", objective="followup")
        self.assertEqual(self.view()["jobs"]["three"]["reason"], "capacity")
        self.submit()
        self.r.revoked.add("A-T1")
        self.job("three", objective="followup", op="retry")
        self.assertEqual(self.view()["jobs"]["three"]["reason"], "mandate")
        with self.assertRaises(Refused):
            self.r.packet("A", "T1", "one")
        with self.assertRaises(Refused):
            self.submit()
        self.assertEqual(self.r.head[0], 7)

    def test_overlap_alias_stays_reserved(self):
        self.confirm()
        self.job()
        self.assertEqual(self.job("two"), "one")
        self.r.reconnect()
        self.assertEqual(self.job("two"), "one")  # identical acknowledgement
        head = self.r.head
        for actor, objective in [("B", "permission"), ("A", "continuity")]:
            with self.assertRaises(Refused):
                self.job("two", actor, objective, op="other")
        self.assertEqual(head, self.r.head)
        self.submit()
        with self.assertRaises(Refused):
            self.job("two", "B", "permission", op="later")
        self.assertEqual(self.view()["jobs"]["one"]["overlap"], ["two"])

    def paired_fixture(self, hidden):
        r = self.enterContext(Rehearsal())
        r.capture([("first", "T1"), ("other", "Second")])
        r.apply("Principal", "confirm", "confirm", "T1",
                named={"T1": "NewOwner", "Second": "O"})
        self.assertFalse(r.permits("NewOwner", "Second", "read"))
        r.advance(20)
        if hidden:
            r.apply("O", "hidden", "dispatch", "Second", expected=1, job="prior",
                    participant="A", objective="continuity")
            self.assertEqual(r.packet("A", "Second", "prior")["topic"], "Second")
        return r

    def test_hidden_capacity_after_reconnect(self):
        def observe(hidden):
            r = self.paired_fixture(hidden)
            r.revoked.add("O-Second")
            r.reconnect()
            request = dict(expected=1, job="visible", participant="A", objective="continuity")
            ack = r.apply("NewOwner", "start", "dispatch", "T1", **request)
            retry = r.apply("NewOwner", "start", "dispatch", "T1", **request)
            result = r.view("NewOwner", "T1")
            try:
                packet = r.packet("A", "T1", "visible")
            except Refused as error:
                packet = str(error)
            return ack, retry, result, packet
        self.assertEqual(observe(False), observe(True))

    def test_hidden_operation_key_after_reconnect(self):
        for hidden in (False, True):
            r = self.paired_fixture(hidden)
            if hidden:
                r.apply("O", "same", "edit", "Second", expected=1, change="initiative")
            r.revoked.add("O-Second")
            r.reconnect()
            for _ in range(2):
                self.assertEqual(r.apply("NewOwner", "same", "edit", "T1", expected=1,
                                         change="initiative"), "T1")
            with self.assertRaises(Refused):
                r.apply("NewOwner", "same", "edit", "T1", expected=2, change="close")
            self.assertEqual(r.view("NewOwner", "T1")["rev"], 2)

    def test_local_labels_do_not_collide_across_topics(self):
        r = self.paired_fixture(True)
        r.apply("A", "return1", "submit", "Second", job="prior", rid="same",
                finding="cache", base=1)
        r.revoked.add("O-Second")
        r.advance(40)
        r.reconnect()
        r.apply("NewOwner", "start", "dispatch", "T1", expected=1, job="prior",
                participant="A", objective="continuity")
        r.apply("A", "return2", "submit", "T1", job="prior", rid="same",
                finding="cache", base=1)
        self.assertEqual(r.db.execute("SELECT COUNT(DISTINCT id) FROM returns").fetchone(), (2,))

    def test_staggered_slots_bound_capacity_and_allow_queued_work(self):
        self.confirm()
        self.confirm("Second")
        self.job(ttl=200)
        self.job("other", "B", "permission", ttl=200)
        self.r.advance(10)
        self.assertEqual(self.view()["jobs"]["other"]["status"], "expired")
        for actor, objective in [("A", "continuity"), ("B", "permission")]:
            self.apply("O", actor, "dispatch", "Second", expected=1, job=actor,
                       participant=actor, objective=objective, ttl=200)
        self.assertEqual(self.r.packet("A", "T1", "one")["expiry"], 20)
        self.assertEqual(self.r.packet("B", "Second", "B")["expiry"], 30)
        with self.assertRaises(Refused):
            self.r.packet("A", "Second", "A")
        self.r.advance(10)
        self.r.reconnect()
        self.apply("O", "release", "dispatch", "Second", expected=1, job="A",
                   participant="A", objective="continuity")
        self.assertEqual(self.r.packet("A", "Second", "A")["expiry"], 40)
        with self.assertRaises(Refused):
            self.r.packet("A", "T1", "one")
        with self.assertRaises(Refused):
            self.submit()
        active = [job["actor"] for t in ("T1", "Second")
                  for job in self.r.view("O", t)["jobs"].values() if job["reserved"]]
        self.assertCountEqual(active, ["A", "B"])

    def test_nonempty_histories_remain_separate_after_merge(self):
        for topic, outcome in [("T1", "summary"), ("Second", "disputed")]:
            self.confirm(topic)
            self.apply("O", "request", "dispatch", topic, expected=1, job="case",
                       participant="A", objective="continuity")
            self.apply("A", "reply", "submit", topic, job="case", base=1,
                       finding="cache", rid="observation")
            self.apply("O", "resolve", "resolve", topic, expected=1,
                       reviewed=["observation"], outcome=outcome)
            self.r.advance(20)
        before = {t: self.r.view("O", t)["history"] for t in ("T1", "Second")}
        self.assertNotEqual(before["T1"], before["Second"])
        self.apply("Principal", "merge", "merge", "T1", expected=2, other="Second",
                   other_rev=2, owner="O")
        self.r.reconnect()
        for topic, history in before.items():
            self.assertEqual(self.r.view("O", topic)["history"], history)

    def test_queue_dependency_and_age(self):
        self.confirm()
        self.job()
        self.job("two", "B", "permission", dependency="one")
        self.assertEqual(self.view()["jobs"]["two"]["reason"], "dependency")
        self.r.advance(3)
        self.submit()
        self.job("two", "B", "permission", dependency="one", op="release")
        j = self.view()["jobs"]["two"]
        self.assertEqual(j["issued"]-j["requested"], 3)
        self.assertEqual(self.r.packet("B", "T1", "two")["base"], 1)

    def test_closed_assignments(self):
        self.confirm()
        self.job(ttl=1)
        self.r.advance(1)
        self.assertEqual(self.view()["jobs"]["one"]["reserved"], 0)
        with self.assertRaises(Refused):
            self.submit()
        self.job("x")
        self.job("x", op="cancel", cancel=True)
        self.assertEqual(self.view()["jobs"]["x"]["reserved"], 0)
        with self.assertRaises(Refused):
            self.submit(job="x")
        self.job("y")
        self.submit(job="y")
        self.assertEqual(self.submit(job="y"), "r1")
        with self.assertRaises(Refused):
            self.submit(op="again", job="y", rid="different")

    def test_mandate_revocation(self):
        self.confirm()
        self.job()
        self.r.revoked.add("O-T1")
        with self.assertRaises(Refused):
            self.r.packet("A", "T1", "one")
        with self.assertRaises(Refused):
            self.submit()

    def test_reject_untrusted_input(self):
        self.confirm()
        self.job()
        for payload in ({"base": 9}, {"actor": "B"}, {"finding": "unknown"},
                        {"workspace": "other"}, {"path": "external"}, {"base": True}):
            with self.assertRaises(Refused):
                self.submit(**payload)
        self.assertEqual(self.view()["findings"], {})
        self.r.allow("A", "T1", "submit", workspace="foreign")
        with self.assertRaises(Refused):
            self.submit()

    def test_duty_rotation_while_owner_away(self):
        self.confirm()
        self.job()
        self.job("two", "B", "permission")
        self.apply("Principal", "rotate", "rotate", "T1", deputy="Deputy", expiry=5)
        self.submit()
        self.submit("reply2", "two", "B", rid="r2", finding="access")
        v = self.r.view("Deputy", "T1")
        self.assertEqual((v["owner"], v["rev"]), ("O", 1))
        self.assertNotIn("findings", v)
        self.assertEqual(len(self.view()["findings"]), 2)
        with self.assertRaises(Refused):
            self.apply("Deputy", "take", "transfer", "T1", expected=1,
                       previous="O", successor="Deputy")
        self.r.advance(5)
        with self.assertRaises(Refused):
            self.r.view("Deputy", "T1")
        self.apply("Principal", "change", "transfer", "T1", expected=1,
                   previous="O", successor="NewOwner")
        self.assertEqual(self.view()["owner"], "NewOwner")

    def test_coverage_and_visibility(self):
        self.confirm()
        ok = ("public", "fresh", 0)
        for checks, expected in [([], "unavailable"), ([ok], "verified empty"),
                                 ([("public","fresh",1)], "pending"),
                                 ([("public","stale",0)], "stale"),
                                 ([ok, ("public","missing",0)], "partial")]:
            result = self.r.inbox("Reader", checks)
            self.assertEqual(result[0], expected)
            self.assertEqual(result, self.r.inbox("Reader", checks+[("source","fresh",17)]))
        with self.assertRaises(Refused):
            self.r.view("Reader", "Unknown")

    def test_stale_conflict_and_replay(self):
        self.confirm()
        self.job()
        self.job("two", "B", "permission")
        self.r.advance(5)
        self.apply("O", "premise", "edit", "T1", expected=1, change="expired")
        self.submit()
        self.r.reconnect()  # Simulate a lost acknowledgement before retry.
        self.submit()
        with self.assertRaises(Refused):
            self.submit(rid="altered")
        head = self.r.head
        with self.assertRaises(Refused):
            self.submit("again", "two", "B", finding="access")
        self.assertEqual(self.r.head, head)
        self.assertEqual(self.view()["jobs"]["two"]["status"], "open")
        self.submit("reply2", "two", "B", rid="r2", finding="access")
        for expected in (1, 2, 3):
            if expected == 2:
                self.apply("O", "resolve", "resolve", "T1", expected=2,
                           reviewed=["r2","r1"], outcome="summary")
            else:
                with self.assertRaises(Refused):
                    self.apply("O", "resolve-other", "resolve", "T1", expected=expected,
                               reviewed=["r1"], outcome="summary")
        self.assertTrue(all(f["stale"] for f in self.view()["findings"].values()))
        self.assertEqual(len(self.view()["history"]), 1)
        self.assertEqual(self.view()["affected"], ["H1"])
        self.assertEqual(len(self.view()["positions"]), 2)

    def test_cold_resume_and_delivery(self):
        for blind in (False, True):
            packet = exercise(blind)
            self.assertEqual(packet, exercise(blind))
            self.assertEqual(packet, exercise(blind, restricted=True))
            self.assertIn(b"remains unauthorized", packet)
            self.assertIn(b"Revision: 3", packet)
            with self.assertRaises(Refused):
                deliver(packet+b"x", checksum(packet), "Reader")
            with self.assertRaises(Refused):
                deliver(packet, checksum(packet), "Deputy")

    def test_revocation_on_reconnect(self):
        self.confirm()
        self.r.view("Reader", "T1")
        self.r.revoked.add("Reader-T1")
        self.r.reconnect()
        for actor in ("Reader", "Unknown"):
            with self.assertRaisesRegex(Refused, "^unavailable$"):
                self.r.view(actor, "T1")

    def test_revision_and_late_evidence(self):
        self.confirm()
        self.job()
        self.job("two", "B", "permission")
        self.submit()
        self.apply("O", "decision", "resolve", "T1", expected=1,
                   reviewed=["r1"], outcome="disputed")
        self.submit("late", "two", "B", rid="r2", finding="access")
        self.assertTrue(self.view()["review_pending"])
        self.assertTrue(self.view()["findings"]["r2"]["stale"])
        self.r.advance(5)
        self.apply("O", "expiry", "edit", "T1", expected=2, change="expired")
        self.assertEqual(self.view()["outcome"], "pending")
        with self.assertRaises(Refused):
            self.r.summary("Reader")

    def test_overlap_and_missing_grant(self):
        self.confirm()
        self.job()
        self.r.grants.pop("B-T1")
        self.job("other", "B", "permission")
        self.assertEqual(self.view()["jobs"]["other"]["reason"], "mandate")
        with self.assertRaises(Refused):
            self.r.packet("B", "T1", "other")
        self.confirm("Second")
        with self.assertRaises(Refused):
            self.apply("Principal", "bad", "merge", "T1", expected=1, other="Second",
                       other_rev=1, owner="O")

    def test_replay_cannot_reveal_merged_link(self):
        self.confirm()
        self.confirm("Second")
        args = dict(expected=1, other="Second", other_rev=1, owner="O")
        self.apply("Principal", "merge", "merge", "T1", **args)
        self.assertEqual(self.view()["predecessors"], ["Second"])
        self.r.revoked.update(["Principal-Second", "O-Second"])
        self.assertNotIn("predecessors", self.view())
        with self.assertRaises(Refused):
            self.apply("Principal", "merge", "merge", "T1", **args)

    def test_reject_rollback_or_missing_trust(self):
        for mode in ("rollback", "substitution", "missing", "head", "clock", "schema", "corrupt"):
            with self.subTest(mode=mode), Rehearsal() as r:
                initial = r.path.read_bytes()
                r.capture([("origin","T1")])
                r.apply("Principal","confirm","confirm","T1",named={"T1":"O"})
                r.revoked.add("Reader-T1")
                r.advance(5)
                if mode == "schema":
                    r.db.execute("PRAGMA user_version=2")
                r.db.close()
                if mode == "rollback":
                    r.path.write_bytes(initial)
                elif mode == "substitution":
                    new = r.root / "copy"
                    new.write_bytes(r.path.read_bytes())
                    new.replace(r.path)
                elif mode == "missing":
                    r.path.unlink()
                elif mode == "head":
                    r.head = None
                elif mode == "clock":
                    r.now = 0
                elif mode == "corrupt":
                    r.path.write_bytes(b"not a database")
                with self.assertRaises(Refused):
                    r.reconnect()
                self.assertIsNone(r.head)
                if mode == "missing":
                    self.assertFalse(r.path.exists())

    def test_writer_contention(self):
        self.confirm()
        other = sqlite3.connect(self.r.path)
        try:
            other.execute("BEGIN IMMEDIATE")
            with self.assertRaisesRegex(Refused, "busy"):
                self.job()
        finally:
            other.close()
        self.job()

    def test_lineage(self):
        for topic in ("T1","Second","Third"):
            self.confirm(topic)
        self.apply("O","create","edit","T1",expected=1,change="initiative")
        self.apply("O","close","edit","Third",expected=1,change="close")
        self.assertEqual(self.r.view("O","Third")["status"], "closed")
        args = dict(expected=2, other="Second", other_rev=1, owner="O")
        with self.assertRaises(Refused):
            self.apply("O","merge","merge","T1",**args)
        self.apply("Principal","merge","merge","T1",**args)
        self.r.reconnect()
        self.assertEqual(self.r.view("O","Second")["successor"], "T1")
        self.assertTrue(self.r.view("O","Second")["rationale"])
        self.assertIn("Initiative", self.view()["affected"])
        with self.assertRaises(Refused):
            self.apply("Principal","cycle","merge","Second",expected=2,
                       other="T1",other_rev=3,owner="O")


if __name__ == "__main__":
    unittest.main()
