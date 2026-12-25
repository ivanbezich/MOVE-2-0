"""Synthetic checks only. No participants, external input or live measurements."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import hashlib
import unittest

from scripts.topic_handoff_pilot import (
    Binding, Case, Exchange, evaluate_eligibility, Observation, State, make_packet, reconcile, review, summarize,
)
from scripts.topic_rehearsal import digest


NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)


def fixture(mode="strict", origin="move-common"):
    scope = ("authority", "MC-TRUST-01", origin, "move-common", "test", "reader", "run", mode, "v1")
    facts = dict(issuer="authority", policy="MC-TRUST-01", origin=origin, destination="move-common",
                 harness="test", session="reader", run="run", mode=mode, snapshot="v1",
                 source="verified_harness", recognition="local", recognizing_domain="move-common",
                 recognition_scope=scope, grant_scope=scope, grant="advice", freshness="new",
                 revocation_check="status", identity_verified=True, fresh=True,
                 recognition_authorized=True, grant_authorized=True, advisory_only=True,
                 public_only=True, activity_clean=True, evidence_use=True, revoked=False,
                 conversation=False, answer_key=False, future_change=False, secrets=False,
                 private_data=False, unrelated_domains=False, live_writes=False,
                 tools=False, workspace=False, write_capability=False)
    for name in ("snapshot", "recognition", "use", "grant"):
        facts[name + "_start"] = NOW
        facts[name + "_end"] = NOW + timedelta(hours=1)
    if mode == "trusted":
        facts.update(files="public", context="empty", credentials="none", connectors="none",
                     network="none", writes="none", risk_acceptance="approval", monitoring="log",
                     accepted_snapshot="v1", authority_accepted=True, inventory_complete=True,
                     boundary_enforced=True, activity_complete=True, workspace=True, tools=True)
    return facts


class Eligibility(unittest.TestCase):
    def test_modes_and_missing_fields(self):
        for mode in ("strict", "trusted"):
            facts = fixture(mode)
            self.assertTrue(evaluate_eligibility(facts, NOW).allow)
            for key in facts:
                partial = facts.copy()
                del partial[key]
                with self.subTest(mode=mode, key=key):
                    self.assertFalse(evaluate_eligibility(partial, NOW).allow)
        for facts in (None, {}, fixture("other"), fixture() | dict(tools=True)):
            self.assertFalse(evaluate_eligibility(facts, NOW).allow)

    def test_federation(self):
        facts = fixture(origin="fiction")
        self.assertTrue(evaluate_eligibility(facts, NOW).allow)
        for domain in ("fiction", "third"):
            self.assertFalse(evaluate_eligibility(facts | dict(recognizing_domain=domain), NOW).allow)
            scope = fixture(origin=domain)["recognition_scope"]
            if domain == "third":
                self.assertFalse(evaluate_eligibility(facts | dict(recognition_scope=scope), NOW).allow)

    def test_disqualifiers(self):
        for change in (dict(revoked=True), dict(source="reader"), dict(accepted_snapshot="other"),
                       dict(snapshot_end=NOW), dict(grant_end=NOW), dict(grant_start=NOW + timedelta(seconds=1)),
                       dict(private_data=True), dict(answer_key=True), dict(live_writes=True),
                       dict(activity_complete=False), dict(fresh=1), dict(authority_accepted=False),
                       dict(grant_authorized=False), dict(recognition_authorized=False)):
            with self.subTest(change=change):
                self.assertFalse(evaluate_eligibility(fixture("trusted") | change, NOW).allow)


class Requests(unittest.TestCase):
    def setUp(self):
        self.case = Case("run", "B", "request-B", "Pine", "review", "abc1234")
        self.binding = Binding(self.case, "reader")
        self.a = Binding(replace(self.case, arm="A", request="request-A", topic="Oak"),
                         "reader", "Independent prose.\r\n")
        self.facts = fixture()
        self.exchange = Exchange(self.facts, NOW)
        self.assertTrue(self.exchange.dispatch(self.a, self.binding, self.facts, NOW))
        self.state = State(self.binding, self.exchange, tick=19)
        self.reply = dict(run="run", arm="B", request="request-B", reference=self.binding.reference,
                          recommendation="Recheck B1", premise=1, source=self.case.source,
                          objection="  I disagree about capacity. ", limits="Advice only",
                          next_step="Check eligibility with a new key.")

    def submit(self, **changes):
        return reconcile(self.state, self.reply | changes, "reader", self.facts, NOW,
                         replay=bool(self.state.evidence))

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
        state = State(binding, self.exchange)
        reply = self.reply | dict(arm="A", request=case.request, reference=binding.reference,
                                  recommendation="Reconsider A1", objection="none")
        self.assertEqual(reconcile(self.state, reply, "reader", self.facts, NOW), ("rejected", None))
        self.assertEqual(reconcile(state, reply, "reader", self.facts, NOW)[0], "current")

    def test_invalid_does_not_consume(self):
        for key in self.reply:
            partial = self.reply.copy()
            del partial[key]
            self.assertEqual(reconcile(self.state, partial, "reader", self.facts, NOW), ("rejected", None))
        for change in (dict(run="other"), dict(request="other"), dict(arm="A"), dict(source="other"),
                       dict(reference="other"), dict(objection=" "), dict(premise=True), dict(premise=2),
                       dict(owner="reader"), dict(next_step=[])):
            self.assertEqual(self.submit(**change), ("rejected", None))
        self.assertEqual(reconcile(self.state, self.reply, "other", self.facts, NOW), ("rejected", None))
        self.assertEqual(reconcile(self.state, None, "reader", self.facts, NOW), ("rejected", None))
        self.assertFalse(self.state.evidence)
        self.assertEqual(self.submit()[0], "current")

    def test_replay_and_expiry(self):
        result = self.submit()
        self.assertEqual(result[0], "current")
        self.assertEqual(self.submit(), result)
        self.state.tick = 20
        self.assertEqual(review(self.state, self.facts, NOW), "stale")
        self.assertEqual(self.submit(), ("stale", result[1]))
        self.state.tick = 30
        self.assertEqual(self.submit(), ("rejected", None))
        self.assertEqual(review(self.state, self.facts, NOW), "unauthorized")
        self.assertEqual(len(self.state.evidence[self.binding.key]), 1)

    def test_initial_stale(self):
        self.state.tick = 20
        self.assertEqual(self.submit()[0], "stale")

    def test_premise_before_deadline(self):
        self.state.premise = 2
        self.assertEqual(self.submit()[0], "stale")

    def test_dispatch_and_drift(self):
        for change in (dict(session="other"), dict(mode="trusted"), dict(origin="fiction")):
            facts = fixture(**change) if "session" not in change else self.facts
            exchange = Exchange(facts, NOW)
            wrong = replace(self.a, sender="other") if "session" in change else self.a
            current = self.facts if "mode" in change else facts
            self.assertFalse(exchange.dispatch(wrong, self.binding, current, NOW))
        for change in (dict(session="other"), dict(files="changed"), dict(activity_clean=False),
                       dict(revoked=True), dict(evidence_use=False), dict(activity_complete=False)):
            facts = fixture("trusted")
            exchange = Exchange(facts, NOW)
            self.assertTrue(exchange.dispatch(self.a, self.binding, facts, NOW))
            state = State(self.binding, exchange)
            self.assertEqual(reconcile(state, self.reply, "reader", facts, NOW)[0], "current")
            self.assertEqual(review(state, facts | change, NOW), "unauthorized")
            self.assertEqual(review(State(self.a, exchange), facts, NOW), "unauthorized")
            self.assertTrue(exchange.revoked)

    def test_pending_duplicate(self):
        self.submit()
        changed = self.reply | dict(objection="none")
        self.assertEqual(reconcile(self.state, changed, "reader", self.facts, NOW)[0], "conflict")

    def test_reader_duty_and_local_use(self):
        for seconds in (60, 600):
            facts = self.facts | dict(grant_end=NOW + timedelta(seconds=seconds))
            exchange = Exchange(facts, NOW)
            self.assertTrue(exchange.dispatch(self.a, self.binding, facts, NOW))
            state = State(self.binding, exchange)
            args = state, self.reply, "reader", facts
            self.assertEqual(reconcile(*args, NOW, replay=True), ("rejected", None))
            result = reconcile(*args, NOW)
            self.assertEqual(result[0], "current")
            later = NOW + timedelta(seconds=min(seconds, 300))
            self.assertEqual(reconcile(*args, later), ("rejected", None))
            self.assertEqual(reconcile(*args, later, replay=True), result)
            self.assertEqual(review(state, facts | dict(revoked=True), later), "unauthorized")

    def test_both_returned(self):
        result = self.submit()
        reply = self.reply | dict(arm="A", request=self.a.case.request, reference=self.a.reference)
        state = State(self.a, self.exchange)
        args = state, reply, "reader", self.facts, NOW
        first = reconcile(*args)
        self.assertEqual(first[0], "current")
        self.assertEqual(reconcile(*args), ("rejected", None))
        self.assertFalse(self.exchange.dispatch(self.a, self.binding, self.facts, NOW))
        self.assertEqual(reconcile(*args, replay=True), first)
        self.assertEqual(self.submit(), result)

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
        self.state = State(self.binding, self.exchange, closed=True)
        self.assertEqual(self.submit(), ("rejected", None))
        self.assertEqual(review(self.state, self.facts, NOW), "unresolved")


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
