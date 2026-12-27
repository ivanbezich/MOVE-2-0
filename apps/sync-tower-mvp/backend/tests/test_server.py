"""Unit & integration tests for Sync-Tower MVP stdlib backend."""

from __future__ import annotations

import json
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.config import MvpSettings  # noqa: E402
from app.server import SyncTowerMvpServer  # noqa: E402


class SyncTowerMvpBackendTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "continuity" / "views").mkdir(parents=True)
        (self.root / "continuity" / "quarantine").mkdir(parents=True)
        (self.root / "continuity" / "receipts").mkdir(parents=True)
        (self.root / "continuity" / "sprints").mkdir(parents=True)
        (self.root / "docs" / "blueprints").mkdir(parents=True)
        (self.root / "workbench" / "outputs").mkdir(parents=True)
        (self.root / "workspaces" / "descriptors").mkdir(parents=True)

        # Seed snapshot
        snapshot = {
            "schema_version": "1.0",
            "compiled_at": "2026-12-27T10:15:00Z",
            "anchored_sha": "0e03c5b",
            "projection_hash": "abc12345",
            "wip_limits": {"in-progress": 3, "review": 3},
            "wip_summary": {"in-progress": 1, "review": 0},
            "wip_warnings": [],
            "track_summary": {"ops": 1, "sprint": 1},
            "active_leases": [],
            "needs_ivan_queue": [{"item_id": "OI-alpha", "title": "Alpha Gate"}],
            "quarantine_summary": {
                "total_seals": 1,
                "pending_audit_count": 1,
                "pending_sessions": ["S-089"],
                "advisory": None,
            },
            "health_checks": [],
            "sprints": [],
            "ranking": {
                "ranked_queue": [
                    {
                        "rank": 1,
                        "item_id": "OI-alpha",
                        "title": "Alpha Sprint Item",
                        "lane": "backlog",
                        "phase": "ORGANIZE",
                        "gate_status": "AWAITING_GATE_2",
                        "band_label": "B3-medium",
                        "effective_priority": "P2-medium",
                        "leverage_score": 8,
                        "reasons": ["priority=P2-medium"],
                    },
                    {
                        "rank": 2,
                        "item_id": "OI-ops-one",
                        "title": "Ops Item",
                        "lane": "backlog",
                        "phase": "CONCEIVE",
                        "gate_status": "PENDING",
                        "band_label": "B4-low",
                        "effective_priority": "P3-low",
                        "leverage_score": 12,
                        "reasons": ["priority=P3-low"],
                    },
                ]
            },
            "items": [
                {
                    "item_id": "OI-alpha",
                    "title": "Alpha Sprint Item",
                    "lane": "backlog",
                    "phase": "ORGANIZE",
                    "gate_status": "AWAITING_GATE_2",
                    "track": "sprint",
                    "priority": "P2-medium",
                    "needs_ivan": True,
                    "builder_session_id": "sess-builder-1",
                    "reviewer_session_id": "sess-reviewer-2",
                },
                {
                    "item_id": "OI-ops-one",
                    "title": "Ops Item",
                    "lane": "backlog",
                    "phase": "CONCEIVE",
                    "gate_status": "PENDING",
                    "track": "ops",
                    "priority": "P3-low",
                    "needs_ivan": False,
                    "builder_session_id": "sess-same",
                    "reviewer_session_id": "sess-same",
                },
            ],
        }
        (self.root / "continuity" / "views" / "mission-control-snapshot.json").write_text(
            json.dumps(snapshot), encoding="utf-8"
        )
        (self.root / "continuity" / "pickup.yaml").write_text(
            "current: session-s-089\nlatest_session: S-089\nlast_harness: antigravity\nholds:\n  - No push\nsources:\n  session-s-089: workbench/outputs/HANDOFF_S-089_test.md\n",
            encoding="utf-8",
        )
        (self.root / "workbench" / "outputs" / "HANDOFF_S-089_test.md").write_text(
            "---\nsession_id: S-089\ntopic: test-topic\nharness: antigravity\nanchored_sha: 0e03c5b\ncreated_at: 2026-12-27T10:00:00Z\n---\n- **Goal** — Ship v0.2\n",
            encoding="utf-8",
        )
        (self.root / "docs" / "ROADMAP.md").write_text(
            "### Milestone `M13` — Cross-Harness Nervous System *(Active Sprint: SPRINT-M13)*\n*Goal:* Test goal.\n- **`M13.1` — Parity:** Done.\n",
            encoding="utf-8",
        )
        (self.root / "continuity" / "sprints" / "SPRINT-M13-test.yaml").write_text(
            "sprint_id: SPRINT-M13\ntitle: M13 Test Sprint\nmilestone_id: M13\nstatus: active\n",
            encoding="utf-8",
        )
        (self.root / "continuity" / "quarantine" / "S-089.json").write_text(
            json.dumps({"session_id": "S-089", "status": "pending_audit", "harness": "antigravity", "touched_paths": ["a.py"]}),
            encoding="utf-8",
        )
        (self.root / "continuity" / "events.jsonl").write_text(
            json.dumps({"event_id": "evt-1", "item_id": "OI-alpha", "event_type": "created", "timestamp": "2026-12-27T10:00:00Z"}) + "\n",
            encoding="utf-8",
        )
        (self.root / "docs" / "blueprints" / "BLUEPRINT_test.md").write_text("# Blueprint Test\n", encoding="utf-8")
        (self.root / "docs" / "blueprints" / "secret.py").write_text("print('nope')\n", encoding="utf-8")
        (self.root / ".env").write_text("SECRET=123\n", encoding="utf-8")

        app_root = BACKEND_ROOT.parent
        settings = MvpSettings(
            move_root=self.root,
            engine_root=self.root,
            app_root=app_root,
            frontend_dist=self.root / "dist_missing",
            host="127.0.0.1",
            port=0,  # OS-assigned ephemeral port
        )
        self.srv = SyncTowerMvpServer(settings)
        self.port = self.srv.server_address[1]
        self.base = f"http://127.0.0.1:{self.port}"
        self._thread = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self._thread.start()

    def tearDown(self) -> None:
        self.srv.shutdown()
        self.srv.server_close()
        self._tmp.cleanup()

    def _get_json(self, path: str) -> tuple[int, dict]:
        with urlopen(f"{self.base}{path}") as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))

    def test_health_endpoint(self) -> None:
        code, data = self._get_json("/api/health")
        self.assertEqual(code, 200)
        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["app"], "sync-tower-mvp")
        self.assertEqual(data["active_workspace_id"], "move-common")

    def test_overview_dual_deck_and_dec06_enrichment(self) -> None:
        code, data = self._get_json("/api/overview")
        self.assertEqual(code, 200)
        self.assertEqual(len(data["ranked_decks"]["mission_control"]), 1)
        self.assertEqual(len(data["ranked_decks"]["operations"]), 1)
        items = {it["item_id"]: it for it in data["items"]}
        self.assertTrue(items["OI-alpha"]["dec06_ready"])
        self.assertEqual(items["OI-alpha"]["deck"], "command")
        self.assertEqual(items["OI-alpha"]["rank"], 1)
        self.assertFalse(items["OI-ops-one"]["dec06_ready"])
        self.assertEqual(items["OI-ops-one"]["deck"], "ops")
        self.assertEqual(data["pickup"]["latest_session"], "S-089")

    def test_quarantine_and_events(self) -> None:
        code, q = self._get_json("/api/quarantine")
        self.assertEqual(code, 200)
        self.assertEqual(len(q["seals"]), 1)
        self.assertEqual(q["seals"][0]["session_id"], "S-089")

        code, ev = self._get_json("/api/events?item_id=OI-alpha")
        self.assertEqual(code, 200)
        self.assertEqual(len(ev["events"]), 1)
        self.assertEqual(ev["events"][0]["event_id"], "evt-1")

    def test_artifacts_allowlist_and_fail_closed(self) -> None:
        code, doc = self._get_json("/api/artifacts/read?path=docs/blueprints/BLUEPRINT_test.md")
        self.assertEqual(code, 200)
        self.assertIn("# Blueprint Test", doc["content"])

        # Reject non-allowlisted suffix (.py)
        with self.assertRaises(HTTPError) as ctx:
            urlopen(f"{self.base}/api/artifacts/read?path=docs/blueprints/secret.py")
        self.assertEqual(ctx.exception.code, 403)

        # Reject path traversal and root outside allowlist (.env)
        for bad in ("../.env", ".env", "docs/blueprints/../../.env"):
            with self.assertRaises(HTTPError) as ctx2:
                urlopen(f"{self.base}/api/artifacts/read?path={bad}")
            self.assertEqual(ctx2.exception.code, 403)

    def test_workspaces_list(self) -> None:
        code, data = self._get_json("/api/workspaces")
        self.assertEqual(code, 200)
        self.assertEqual(data["active_workspace_id"], "move-common")
        self.assertGreaterEqual(len(data["workspaces"]), 1)

    def test_invalid_transition_action_returns_400(self) -> None:
        req = Request(
            f"{self.base}/api/items/OI-alpha/transition",
            data=json.dumps({"action": "delete_everything"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(HTTPError) as ctx:
            urlopen(req)
        self.assertEqual(ctx.exception.code, 400)

    def test_roadmap_and_sessions_endpoints(self) -> None:
        code, rm = self._get_json("/api/roadmap")
        self.assertEqual(code, 200)
        self.assertEqual(len(rm["milestones"]), 1)
        self.assertEqual(rm["milestones"][0]["milestone_id"], "M13")
        self.assertEqual(rm["milestones"][0]["status"], "active")
        self.assertEqual(len(rm["sprints"]), 1)

        code, sess = self._get_json("/api/sessions")
        self.assertEqual(code, 200)
        self.assertEqual(sess["total"], 1)
        self.assertEqual(sess["sessions"][0]["session_id"], "S-089")
        self.assertEqual(sess["sessions"][0]["handoff_path"], "workbench/outputs/HANDOFF_S-089_test.md")
        self.assertEqual(sess["sessions"][0]["quarantine_status"], "pending_audit")

    def test_transition_cli_contract_per_action(self) -> None:
        from app.transition_service import TransitionService

        svc = TransitionService(self.srv.workspace_svc.active_settings)
        dummy_script = self.root / "scripts" / "mission_control_transition.py"

        # transition requires to_lane + expected_version and omits --note
        cmd, idem = svc.build_command(
            "OI-alpha",
            {"action": "transition", "to_lane": "ready", "expected_version": 2, "session_id": "s1"},
            dummy_script,
        )
        self.assertIn("--expected-version", cmd)
        self.assertIn("2", cmd)
        self.assertIn("--to-lane", cmd)
        self.assertIn("--idempotency-key", cmd)
        self.assertNotIn("--note", cmd)
        self.assertIsNotNone(idem)

        # claim omits --idempotency-key
        cmd_claim, idem_claim = svc.build_command("OI-alpha", {"action": "claim", "session_id": "s1"}, dummy_script)
        self.assertIn("claim", cmd_claim)
        self.assertNotIn("--idempotency-key", cmd_claim)
        self.assertIsNone(idem_claim)

        # release passes ONLY --root, --item-id, --session-id
        cmd_rel, idem_rel = svc.build_command("OI-alpha", {"action": "release", "session_id": "s1"}, dummy_script)
        self.assertIn("release", cmd_rel)
        self.assertNotIn("--harness", cmd_rel)
        self.assertNotIn("--actor-role", cmd_rel)
        self.assertNotIn("--idempotency-key", cmd_rel)
        self.assertIsNone(idem_rel)

        # Missing expected_version on HTTP POST returns 400
        req = Request(
            f"{self.base}/api/items/OI-alpha/transition",
            data=json.dumps({"action": "transition", "to_lane": "ready"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(HTTPError) as ctx:
            urlopen(req)
        self.assertEqual(ctx.exception.code, 400)

    def test_roadmap_and_sessions_endpoints(self) -> None:
        code, rm = self._get_json("/api/roadmap")
        self.assertEqual(code, 200)
        self.assertEqual(len(rm["milestones"]), 1)
        self.assertEqual(rm["milestones"][0]["milestone_id"], "M13")
        self.assertEqual(rm["milestones"][0]["status"], "active")
        self.assertEqual(len(rm["sprints"]), 1)

        code, sess = self._get_json("/api/sessions")
        self.assertEqual(code, 200)
        self.assertEqual(sess["total"], 1)
        self.assertEqual(sess["sessions"][0]["session_id"], "S-089")
        self.assertEqual(sess["sessions"][0]["handoff_path"], "workbench/outputs/HANDOFF_S-089_test.md")
        self.assertEqual(sess["sessions"][0]["quarantine_status"], "pending_audit")

    def test_outbox_dispatch_and_q3_privacy_guard(self) -> None:
        # Initial empty state lists all Q2/Q3 participants
        code, initial = self._get_json("/api/outbox")
        self.assertEqual(code, 200)
        ids = {p["id"] for p in initial["participants"]}
        self.assertEqual(ids, {"antigravity", "hermes", "codex", "gemini-web"})
        self.assertEqual(len(initial["messages"]), 0)

        # Q2 dispatch (hermes) creates immutable queued envelope with acp_host hint
        req_q2 = Request(
            f"{self.base}/api/outbox/dispatch",
            data=json.dumps(
                {
                    "target_harness": "hermes",
                    "target_role": "Independent Reviewer",
                    "item_id": "OI-alpha",
                    "prompt": "Audit Alpha Sprint Item.",
                }
            ).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(req_q2) as resp:
            self.assertEqual(resp.status, 201)
            body = json.loads(resp.read().decode("utf-8"))
        self.assertEqual(body["message"]["quadrant"], "Q2")
        self.assertIn("scripts/acp_host.py run-envelope", body["message"]["adapter_payload"]["command_hint"])
        self.assertEqual(len(body["messages"]), 1)

        # Q3 dispatch (gemini-web) rejects non-public privacy_tier
        req_bad_q3 = Request(
            f"{self.base}/api/outbox/dispatch",
            data=json.dumps(
                {
                    "target_harness": "gemini-web",
                    "target_role": "DAVINCI",
                    "prompt": "Private test",
                    "privacy_tier": "tier-1-personal-private",
                }
            ).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(HTTPError) as ctx:
            urlopen(req_bad_q3)
        self.assertEqual(ctx.exception.code, 400)

        # Q3 dispatch (gemini-web) succeeds with tier-0-public
        req_q3 = Request(
            f"{self.base}/api/outbox/dispatch",
            data=json.dumps(
                {
                    "target_harness": "gemini-web",
                    "target_role": "DAVINCI",
                    "prompt": "Critique Outbox contract.",
                }
            ).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(req_q3) as resp:
            self.assertEqual(resp.status, 201)
            body_q3 = json.loads(resp.read().decode("utf-8"))
        self.assertEqual(body_q3["message"]["quadrant"], "Q3")
        self.assertIn("scripts/ai_bus.py enqueue", body_q3["message"]["adapter_payload"]["command_hint"])
        self.assertEqual(len(body_q3["messages"]), 2)


if __name__ == "__main__":
    unittest.main()
