"""Synthetic checks only. No participants, external input or live measurements."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import hashlib
import unittest

from scripts.topic_handoff_pilot import (
    Binding, Case, Observation, State, make_packet, reconcile, review, summarize,
)
from scripts.topic_rehearsal import digest


class Requests(unittest.TestCase):
    def setUp(self):
        self.case = Case("run", "B", "request-B", "Pine", "review", "abc1234")
        self.binding = Binding(self.case, "reader")
        self.state = State(self.binding, tick=19)
        self.reply = dict(run="run", arm="B", request="request-B", reference=self.binding.reference,
                          recommendation="Recheck B1", premise=1, source=self.case.source,
                          objection="  I disagree about capacity. ", limits="Advice only",
                          next_step="Check eligibility with a new key.")

    def submit(self, **changes):
        return reconcile(self.state, self.reply | changes, "reader")

    def test_scope_cannot_be_overridden(self):
        for name in ("workspace", "owner", "reader_role", "limits", "source", "excerpt",
                     "tick", "premise", "deadline", "grant_expiry"):
            with self.subTest(name=name), self.assertRaises(TypeError):
                Case("run", "B", "request-B", "Pine", "review", "abc1234", **{name: "changed"})

    def test_snapshot(self):
        packet = make_packet(self.case)
        self.assertEqual(packet.pop("packet_hash"), self.binding.reference)
        self.assertEqual(digest(packet), self.binding.reference)
        for key in packet:
            self.assertNotEqual(digest(packet | {key: None}), self.binding.reference)
        packet["topic"] = "tampered"
        self.assertEqual(self.submit(reference=digest(packet)), ("rejected", None))
        self.assertEqual(make_packet(self.case)["topic"], "Pine")

    def test_manual_exact_bytes(self):
        case = replace(self.case, arm="A", request="request-A", topic="Oak")
        text = "Independent prose.\r\n"
        binding = Binding(case, "reader", text)
        self.assertEqual(binding.reference, hashlib.sha256(text.encode()).hexdigest())
        self.assertNotEqual(binding.reference, Binding(case, "reader", text.strip()).reference)
        state = State(binding)
        reply = self.reply | dict(arm="A", request=case.request, reference=binding.reference,
                                  recommendation="Reconsider A1", objection="none")
        self.assertEqual(reconcile(self.state, reply, "reader"), ("rejected", None))
        self.assertEqual(reconcile(state, reply, "reader")[0], "current")

    def test_invalid_does_not_consume(self):
        for key in self.reply:
            partial = self.reply.copy()
            del partial[key]
            self.assertEqual(reconcile(self.state, partial, "reader"), ("rejected", None))
        for change in (dict(run="other"), dict(request="other"), dict(arm="A"), dict(source="other"),
                       dict(reference="other"), dict(objection=" "), dict(premise=True), dict(premise=2),
                       dict(owner="reader"), dict(next_step=[])):
            self.assertEqual(self.submit(**change), ("rejected", None))
        self.assertEqual(reconcile(self.state, self.reply, "other"), ("rejected", None))
        self.assertEqual(reconcile(self.state, None, "reader"), ("rejected", None))
        self.assertFalse(self.state.evidence)
        self.assertEqual(self.submit()[0], "current")

    def test_replay_and_expiry(self):
        result = self.submit()
        self.assertEqual(result[0], "current")
        self.assertEqual(self.submit(), result)
        self.state.tick = 20
        self.assertEqual(review(self.state), "stale")
        self.assertEqual(self.submit(), ("stale", result[1]))
        self.state.tick = 30
        self.assertEqual(self.submit(), ("rejected", None))
        self.assertEqual(review(self.state), "unauthorized")
        self.assertEqual(len(self.state.evidence[self.binding.key]), 1)

    def test_initial_stale(self):
        self.state.tick = 20
        self.assertEqual(self.submit()[0], "stale")
        self.state = State(self.binding, tick=19, premise=2)
        self.assertEqual(self.submit()[0], "stale")

    def test_conflict_is_sticky(self):
        _, first = self.submit()
        self.assertEqual(self.submit(objection="none")[0], "conflict")
        self.assertEqual(self.submit(), ("conflict", first))
        records = self.state.evidence[self.binding.key]
        self.assertEqual(len(records), 2)
        self.assertEqual(records[first].objection, self.reply["objection"])

    def test_revocation_and_timeout(self):
        self.state.revoked = True
        self.assertEqual(self.submit(), ("rejected", None))
        self.state = State(self.binding, closed=True)
        self.assertEqual(self.submit(), ("rejected", None))
        self.assertEqual(review(self.state), "unresolved")


class Measurement(unittest.TestCase):
    def setUp(self):
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.a = Observation(*(start + timedelta(seconds=n) for n in (0, 20, 24, 60, 75)),
                             preparation=10, correction=4, repeated_facts=0,
                             prompts=1, disputes=0, accepted=1)
        self.b = replace(self.a, start=start + timedelta(seconds=10), prompts=0)

    def compare(self, **changes):
        return summarize(self.a, replace(self.b, **changes), checks_passed=True)

    def test_elapsed_and_effort(self):
        result = self.compare()
        self.assertEqual(result["overall_seconds"], 75)
        self.assertEqual((self.a.elapsed, self.b.elapsed), (75, 65))
        self.assertTrue(result["further_trials"])
        self.assertTrue(self.compare(prompts=1, correction=3)["further_trials"])
        for change in (dict(prompts=1), dict(prompts=2, correction=0), dict(correction=5),
                       dict(preparation=None), dict(prompts=None)):
            self.assertFalse(self.compare(**change)["further_trials"])

    def test_missing_early_and_late(self):
        for receipt in (None, self.b.dispatch, self.b.change, self.b.dispatch + timedelta(minutes=5)):
            self.assertEqual(self.compare(receipt=receipt, usable=None)["verdict"], "inconclusive")
        self.assertFalse(self.compare(receipt=self.b.dispatch)["further_trials"])
        self.assertIsNone(summarize(Observation(), Observation())["overall_seconds"])
        self.assertEqual(summarize(self.a, self.b)["verdict"], "inconclusive")

    def test_failure(self):
        self.assertEqual(summarize(self.a, self.b, checks_passed=False)["verdict"], "fail")
        self.assertEqual(self.compare(accepted=2)["verdict"], "fail")
        with self.assertRaises(ValueError):
            self.compare(correction=-1)


if __name__ == "__main__":
    unittest.main()
