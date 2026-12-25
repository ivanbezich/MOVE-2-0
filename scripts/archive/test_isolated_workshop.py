"""Synthetic identities only. The Wasm processes and access checks are real."""
from dataclasses import replace
from datetime import timedelta
import unittest
from unittest.mock import patch

from scripts import isolated_workshop as iso
from scripts.participant_onboarding import Onboarding
from scripts.test_participant_onboarding import NOW, fixture


def records(p, now=NOW, gid="G1"):
    e, g = fixture(p.sid, gid, iso.HARNESS, checked=now)
    scope = replace(g.scope, snapshot=p.snapshot)
    return (replace(e, session=replace(e.session, scope=scope),
                    recognition=replace(e.recognition, scope=scope,
                                        accepted_snapshot=p.snapshot),
                    use=replace(e.use, scope=scope)), replace(g, scope=scope))


class Isolation(unittest.TestCase):
    def setUp(self):
        self.run = Onboarding("exercise", simulated=True)

    def connect(self, p):
        e, g = records(p)
        self.assertEqual(self.run.enroll(e.enrollment, NOW).outcome, "enrolled")
        self.assertEqual(self.run.connect(e, NOW).outcome, "connected")
        return e, g

    def test_reconnect(self):
        with iso.Probe() as first:
            e, old = self.connect(first)
            first.exercise(self.run, lambda t: records(first, t), lambda: NOW)
            self.assertEqual(first.events, ["started", "ready", "sent", "accepted", "closed"])
            with self.assertRaises(PermissionError):
                first.exercise(self.run, None, None)
        with iso.Probe() as second:
            self.assertNotEqual(first.sid, second.sid)
            self.assertNotEqual(first.snapshot, second.snapshot)
            fresh, unused = records(second, gid="G2")
            self.assertEqual(e.enrollment, fresh.enrollment)
            self.assertEqual(self.run.connect(fresh, NOW).outcome, "connected")
            replay = self.run.authorize(second.sid, fresh, old, NOW)
            self.assertIn("grant_replay", replay.reasons)
            self.assertEqual(self.run.authorize(second.sid, fresh, unused, NOW).outcome,
                             "authorized")
            self.assertEqual(self.run.close(second.sid, NOW).outcome, "closed")
        self.assertEqual(second.events, ["started", "ready", "closed"])

    def test_host_import_refused(self):
        # Add (import "env" "read" (func (type 0))) and shift reply index.
        raw = iso.PROBE
        module = raw[:16] + bytes.fromhex("020c0103656e7604726561640000") + raw[16:]
        module = module.replace(b"reply\x00\x00", b"reply\x00\x01")
        with patch.object(iso, "PROBE", module), self.assertRaises(PermissionError):
            with iso.Probe():
                self.fail("unexpected import accepted")

    def test_memory_cap(self):
        oversized = iso.PROBE.replace(bytes.fromhex("050401010101"),
                                      bytes.fromhex("050401010202"))
        with patch.object(iso, "PROBE", oversized), self.assertRaises(PermissionError):
            with iso.Probe():
                self.fail("oversized memory")

    def test_nonreturning_guest_terminated(self):
        # (loop (br 0)) unreachable
        looping = iso.PROBE[:-8] + bytes.fromhex("0a0a01080003400c000b000b")
        with patch.object(iso, "PROBE", looping), iso.Probe() as p:
            self.connect(p)
            with self.assertRaises(TimeoutError):
                p.exercise(self.run, lambda t: records(p, t), lambda: NOW)
        self.assertIsNotNone(p._process.poll())
        self.assertNotIn("accepted", p.events)

    def test_wrong_reply_rejected(self):
        short = iso.PROBE[:-3] + bytes.fromhex("41010b")
        with patch.object(iso, "PROBE", short), iso.Probe() as p:
            self.connect(p)
            with self.assertRaisesRegex(PermissionError, "return drift"):
                p.exercise(self.run, lambda t: records(p, t), lambda: NOW)
        self.assertNotIn("accepted", p.events)

    def test_revoke_before_delivery(self):
        with iso.Probe() as p:
            self.connect(p)
            p.revoke()
            with self.assertRaises(PermissionError):
                p.exercise(self.run, None, None)
        self.assertNotIn("sent", p.events)
        self.assertIsNotNone(p._process.poll())

    def test_boundaries(self):
        for case in ("expiry", "revoked", "wrong_session", "snapshot", "live"):
            with self.subTest(case=case), iso.Probe() as p:
                self.run = Onboarding("exercise", simulated=True)
                e, g = self.connect(p)
                if case == "snapshot":
                    e = replace(e, session=replace(e.session, scope=replace(g.scope, snapshot="x")))
                if case == "wrong_session":
                    e, g = fixture("other", harness=iso.HARNESS)
                if case == "live":
                    e = replace(e, session=replace(e.session,
                                proof=replace(e.session.proof, simulated=False)))
                if case == "revoked":
                    g = replace(g, revoked=True)
                ticks = iter([NOW, g.validity.end, g.validity.end])
                clock = ticks.__next__ if case == "expiry" else lambda: NOW
                with self.assertRaises(PermissionError):
                    p.exercise(self.run, lambda t: (e, g), clock)
                self.assertNotIn("sent", p.events)

    def test_return_rechecked(self):
        for case in ("revoked", "expired", "stop"):
            with self.subTest(case=case), iso.Probe() as p:
                self.run = Onboarding("exercise", simulated=True)
                self.connect(p)

                def refresh(t):
                    e, g = records(p, t)
                    if "sent" in p.events:
                        if case == "stop":
                            p.revoke()
                        if case == "revoked":
                            g = replace(g, revoked=True)
                    return e, g

                def clock():
                    if case == "expired" and "sent" in p.events:
                        return NOW + timedelta(minutes=5)
                    return NOW

                with self.assertRaises(PermissionError):
                    p.exercise(self.run, refresh, clock)
                self.assertIn("sent", p.events)
                self.assertNotIn("accepted", p.events)
                self.assertEqual(p.events[-1], "closed")
