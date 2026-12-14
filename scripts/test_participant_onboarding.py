"""Fictional coordinator attestations only. No reader, launch or I/O."""
from dataclasses import fields, replace
from datetime import datetime, timedelta, timezone
import unittest
from unittest.mock import patch

from scripts import participant_onboarding as ob
from scripts.topic_handoff_pilot import evaluate_eligibility

NOW = datetime(2030, 1, 1, tzinfo=timezone.utc)
MINUTE = timedelta(minutes=1)
VALID = ob.Window(NOW, NOW + 10 * MINUTE)


def fixture(sid="S1", gid="G1", harness="fiction-A", mode="strict", at=NOW,
            checked=NOW, simulated=True):
    def proof(source, ref):
        return ob.Proof("verified_" + source, ref, simulated, checked)

    key = ob.Identity("move-common", "A", "reader")
    binding = ob.Binding(key, harness, sid)
    scope = ob.Scope(binding, "move-common", "standing-v1", "advisory", "workshop",
                     "DAVINCI", "exercise", mode, "snapshot-" + sid)
    access = ob.Access(
        freshness="observed-" + sid, identity_verified=True, fresh=True,
        tools=mode == "trusted", workspace=False, write_capability=False,
        conversation=False, answer_key=False, future_change=False, secrets=False,
        private_data=False, unrelated_domains=False, live_writes=False,
        files="none", context="public", credentials="none", connectors="none",
        network="none", writes="none", inventory_complete=True, boundary_enforced=True,
        monitoring="log-" + sid, activity_complete=True, activity_clean=True)
    evidence = ob.Evidence(
        ob.Enrollment(proof("origin", "issued"), key, "Reader", VALID, True),
        proof("origin", "association-" + sid), binding,
        ob.Session(proof("harness", sid), scope, VALID, access),
        ob.Policy(proof("destination", "recognition-" + sid), scope, "move-common",
                  VALID, True, scope.snapshot, "exposure", True),
        ob.Permission(proof("destination", "use-" + sid), scope, VALID, True))
    grant = ob.Grant(proof("delegator", gid), gid, scope, ob.Window(at, at + 5 * MINUTE),
                     "mandate", VALID, True, True, True, "checked", False)
    return evidence, grant


def change(record, path, value):
    name, _, rest = path.partition(".")
    if rest:
        value = change(getattr(record, name), rest, value)
    return replace(record, **{name: value})


class Tests(unittest.TestCase):
    def setUp(self):
        self.run = ob.Onboarding("exercise", simulated=True)
        self.e, self.g = fixture()
        self.expect(self.run.enroll(self.e.enrollment, NOW), "enrolled")

    def expect(self, result, outcome="denied"):
        self.assertEqual(result.outcome, outcome, result)
        self.assertTrue(result.authority and result.next_step)
        self.assertEqual(bool(result.reasons), outcome == "denied")

    def start(self, e, g, now=NOW):
        self.expect(self.run.connect(e, now), "connected")
        self.expect(self.run.authorize(e.origin_binding.session, e, g, now), "authorized")

    def reply(self, e, g, now=NOW):
        return self.run.accept_return(e.origin_binding.session, e, g, e.origin_binding, now)

    def test_reconnect_and_harness_switch(self):
        for harness in ("fiction-A", "fiction-B"):
            with self.subTest(harness=harness):
                self.setUp()
                self.start(self.e, self.g)
                later = NOW + MINUTE
                e, g = fixture(checked=later)
                self.expect(self.reply(e, g, later), "accepted")
                self.expect(self.reply(e, g, later))
                self.expect(self.run.close("S1", later), "closed")
                self.expect(self.run.connect(e, later))
                second, unused = fixture("S2", "G2", harness, at=later, checked=later)
                self.expect(self.run.connect(second, later), "connected")
                self.expect(self.run.authorize("S2", second, g, later))
                self.expect(self.run.authorize("S2", second, unused, later), "authorized")
                self.expect(self.run.close("S2", later), "closed")
                self.expect(self.reply(second, unused, later))

    def test_independent_projection_and_trusted_mode(self):
        e, g = fixture(mode="trusted")
        e = replace(e, recognition=replace(e.recognition, scope=replace(g.scope)))
        with patch.object(ob, "evaluate_eligibility", wraps=evaluate_eligibility) as check:
            self.start(e, g)
            self.expect(self.reply(e, g), "accepted")
            self.assertEqual(check.call_count, 2)
            for call in check.call_args_list:
                facts, instant = call.args
                self.assertEqual(instant, NOW)
                expected = ("A", "standing-v1", "move-common", "move-common", "fiction-A",
                            "S1", "exercise", "trusted", "snapshot-S1")
                self.assertEqual(facts["recognition_scope"], expected)
                self.assertEqual(facts["grant_scope"], expected)
                self.assertEqual(facts["recognition"], "recognition-S1")
                self.assertEqual(facts["grant"], "G1")

    def test_scope_substitution_before_evaluation(self):
        paths = ["binding.identity." + f.name for f in fields(ob.Identity)]
        paths += ["binding.session", "binding.harness"]
        paths += [f.name for f in fields(ob.Scope) if f.name != "binding"]
        with patch.object(ob, "evaluate_eligibility") as check:
            for path in paths:
                with self.subTest(path=path):
                    self.setUp()
                    self.expect(self.run.connect(change(self.e, "recognition.scope." + path, "other"), NOW))
                    self.expect(self.run.connect(self.e, NOW), "connected")
                    self.expect(self.run.authorize("S1", self.e, change(self.g, "scope." + path, "other"), NOW))
            check.assert_not_called()

    def test_enrollment(self):
        record = self.e.enrollment
        self.expect(self.run.enroll(record, NOW), "enrolled")
        self.expect(self.run.enroll(replace(record, display_name="other"), NOW))
        self.expect(self.run.enroll(change(record, "proof.source", "login"), NOW))
        for field in ("issuer", "participant"):
            key = replace(record.identity, **{field: "other"})
            self.expect(self.run.connect(change(self.e, "enrollment.identity", key), NOW))
        self.start(self.e, self.g)
        self.expect(self.run.enroll(replace(record, active=False), NOW))
        self.expect(self.run.enroll(record, NOW))
        self.expect(self.reply(self.e, self.g))

    def test_demonstration_rules_on_fictional_state(self):
        allowed = self.run._demonstration_allowed
        self.assertTrue(allowed(self.g.scope))
        self.assertFalse(allowed(replace(self.g.scope, owner="other")))
        self.assertFalse(allowed(replace(self.g.scope, purpose="other")))
        self.start(self.e, self.g)
        second, grant = fixture("S2", "G2")
        self.assertFalse(allowed(grant.scope))
        self.expect(self.reply(self.e, self.g), "accepted")
        self.assertFalse(allowed(change(grant.scope, "binding.harness", "fiction-B")))
        self.assertTrue(allowed(grant.scope))
        self.start(second, grant)
        self.expect(self.run.close("S2", NOW), "closed")
        self.assertFalse(allowed(grant.scope))

    def test_strict_has_no_trusted_exposure_decision(self):
        e = self.e
        for path in ("recognition.accepted_snapshot", "recognition.authority_accepted",
                     "recognition.risk_acceptance", "session.access.monitoring",
                     "session.access.activity_complete"):
            e = change(e, path, None)
        self.start(e, self.g)
        self.expect(self.reply(e, self.g), "accepted")

    def test_missing_malformed_or_incompatible(self):
        stale = ob.Window(NOW - MINUTE, NOW)
        for path, bad in (
                ("origin_proof.source", "login"), ("origin_binding.session", "other"),
                ("session.proof.source", ""), ("session.validity", stale),
                ("session.access.fresh", False), ("session.access.secrets", 0),
                ("session.access.inventory_complete", None), ("session.access.tools", True),
                ("session.access.answer_key", True), ("session.access.future_change", True),
                ("session.access.private_data", True), ("session.access.live_writes", True),
                ("recognition.recognizing_domain", "origin"), ("recognition.validity", stale),
                ("recognition.proof.source", "verified_harness"), ("use.evidence_use", False),
                ("use.validity", ob.Window(NOW + MINUTE, VALID.end)),
                ("enrollment.validity", stale), ("session.access.files", [])):
            with self.subTest(path=path):
                self.expect(self.run.connect(change(self.e, path, bad), NOW))
        self.expect(self.run.connect("authorize", NOW))

    def test_trusted_controls(self):
        e, _ = fixture(mode="trusted")
        for path, bad in (("recognition.accepted_snapshot", "different"),
                          ("recognition.authority_accepted", False),
                          ("session.access.activity_complete", False),
                          ("session.access.monitoring", "")):
            self.expect(self.run.connect(change(e, path, bad), NOW))

    def test_drift_cannot_be_undone_and_other_session_survives(self):
        for path, value in (("session.access.files", "expanded"),
                            ("session.access.activity_clean", False),
                            ("use.evidence_use", False), ("recognition.recognition_authorized", False)):
            with self.subTest(path=path):
                self.setUp()
                self.start(self.e, self.g)
                second, grant = fixture("S2", "G2")
                self.start(second, grant)
                self.expect(self.reply(change(self.e, path, value), self.g))
                self.expect(self.reply(self.e, self.g))
                self.expect(self.reply(second, grant), "accepted")

    def test_sender_restart_and_revocation(self):
        self.start(self.e, self.g)
        other = change(self.e.origin_binding, "identity.participant", "other")
        self.expect(self.run.accept_return("S1", self.e, self.g, other, NOW))
        self.expect(self.reply(self.e, replace(self.g, revoked=True)))
        self.expect(self.reply(self.e, self.g))
        self.run = ob.Onboarding("fresh", simulated=True)
        self.expect(self.reply(self.e, self.g))

    def test_deadline_and_rollback(self):
        self.start(self.e, self.g)
        self.expect(self.reply(self.e, self.g, NOW - MINUTE))
        self.expect(self.reply(self.e, self.g, NOW.replace(tzinfo=None)))
        expiry = self.g.validity.end
        e, g = fixture(checked=expiry)
        self.expect(self.reply(e, g, expiry))
        self.expect(self.run.enroll(self.e.enrollment, NOW))

    def test_grant_limits(self):
        for path, value in (("validity", VALID), ("revoked", True), ("grant_authorized", False),
                            ("mandate_validity", ob.Window(NOW, NOW + MINUTE)),
                            ("advisory_only", False), ("public_only", False),
                            ("proof.source", "verified_destination"), ("revocation_check", "")):
            with self.subTest(path=path):
                self.setUp()
                self.expect(self.run.connect(self.e, NOW), "connected")
                self.expect(self.run.authorize("S1", self.e, change(self.g, path, value), NOW))

    def test_live_rejects_simulated_evidence(self):
        live = ob.Onboarding("exercise")
        self.expect(live.enroll(self.e.enrollment, NOW))
        # Exercise the mixed-provenance guard without issuing any live grant.
        self.assertFalse(live._verified(self.g.proof, "delegator", NOW))

    def test_evaluator_veto(self):
        self.start(self.e, self.g)
        with patch.object(ob, "evaluate_eligibility", return_value=evaluate_eligibility({}, NOW)):
            self.expect(self.reply(self.e, self.g))


if __name__ == "__main__":
    unittest.main()
