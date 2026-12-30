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
        (self.root / "staging" / "outputs").mkdir(parents=True)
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
            "current: session-s-089\nlatest_session: S-089\nlast_harness: antigravity\nholds:\n  - No push\nsources:\n  session-s-089: staging/outputs/HANDOFF_S-089_test.md\n",
            encoding="utf-8",
        )
        (self.root / "staging" / "outputs" / "HANDOFF_S-089_test.md").write_text(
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

    def test_discover_workspaces_extra_and_sibling_user_dirs(self) -> None:
        import os

        import yaml

        from app.workspace_service import WorkspaceService

        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            move_root = base / "move"
            (move_root / "workspaces" / "descriptors").mkdir(parents=True)

            # Sibling <parent>/users/<user>/staging/projects descriptor
            sibling_projects = base / "users" / "sample-user" / "staging" / "projects"
            sibling_projects.mkdir(parents=True)
            sibling_ws_root = base / "sibling-ws"
            sibling_ws_root.mkdir()
            (sibling_projects / "sibling-ws.yaml").write_text(
                yaml.safe_dump(
                    {
                        "workspace_id": "sibling-ws",
                        "display_name": "Sibling WS",
                        "privacy_tier": "tier-1-personal-private",
                        "root_path": str(sibling_ws_root),
                    }
                ),
                encoding="utf-8",
            )

            # Extra descriptor dir via MOVE_EXTRA_DESCRIPTOR_DIRS
            extra_dir = base / "external-descriptors"
            extra_dir.mkdir(parents=True)
            extra_ws_root = base / "extra-ws"
            (extra_ws_root / "continuity").mkdir(parents=True)
            (extra_dir / "extra-ws.yaml").write_text(
                yaml.safe_dump(
                    {
                        "workspace_id": "extra-ws",
                        "display_name": "Extra Private WS",
                        "privacy_tier": "tier-1-personal-private",
                        "root_path": str(extra_ws_root),
                    }
                ),
                encoding="utf-8",
            )

            # Verify workspaces/descriptors/ stays empty
            self.assertEqual(list((move_root / "workspaces" / "descriptors").iterdir()), [])

            prev_env = os.environ.get("MOVE_EXTRA_DESCRIPTOR_DIRS")

            def _restore_env() -> None:
                if prev_env is None:
                    os.environ.pop("MOVE_EXTRA_DESCRIPTOR_DIRS", None)
                else:
                    os.environ["MOVE_EXTRA_DESCRIPTOR_DIRS"] = prev_env

            self.addCleanup(_restore_env)

            # Include empty segment, non-existent path, and duplicate resolved path to verify dedup/filtering
            missing_dir = base / "does-not-exist"
            os.environ["MOVE_EXTRA_DESCRIPTOR_DIRS"] = os.pathsep.join(
                ["", str(missing_dir), str(extra_dir), str(sibling_projects)]
            )

            settings = MvpSettings(
                move_root=move_root,
                engine_root=move_root,
                app_root=BACKEND_ROOT.parent,
                frontend_dist=base / "dist_missing",
                host="127.0.0.1",
                port=0,
            )
            svc = WorkspaceService(settings)
            roots = svc._descriptor_roots()
            self.assertEqual(
                roots,
                [
                    (move_root / "workspaces" / "descriptors").resolve(),
                    sibling_projects.resolve(),
                    extra_dir.resolve(),
                ],
            )

            workspaces = svc.discover_workspaces()
            by_id = {ws["workspace_id"]: ws for ws in workspaces}
            self.assertIn("move-common", by_id)
            self.assertIn("sibling-ws", by_id)
            self.assertEqual(by_id["sibling-ws"]["display_name"], "Sibling WS")
            self.assertTrue(by_id["sibling-ws"]["exists"])
            self.assertFalse(by_id["sibling-ws"]["has_continuity"])
            self.assertIn("extra-ws", by_id)
            self.assertEqual(by_id["extra-ws"]["display_name"], "Extra Private WS")
            self.assertTrue(by_id["extra-ws"]["exists"])
            self.assertTrue(by_id["extra-ws"]["has_continuity"])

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
        self.assertEqual(sess["sessions"][0]["handoff_path"], "staging/outputs/HANDOFF_S-089_test.md")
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
        self.assertEqual(sess["sessions"][0]["handoff_path"], "staging/outputs/HANDOFF_S-089_test.md")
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
        hint_q3 = body_q3["message"]["adapter_payload"]["command_hint"]
        self.assertIn("scripts/ai_bus.py dispatch", hint_q3)
        self.assertIn("--outbox-message-id", hint_q3)
        self.assertEqual(len(body_q3["messages"]), 2)

        # GET /api/ai-bus/inbox returns structured read-only inbox state
        status_path = self.root / "continuity" / "views" / "ai-bus-intake-status.json"
        status_path.parent.mkdir(parents=True, exist_ok=True)
        staging = self.root / "staging-ai-bus"
        drop_dir = staging / "tier0" / "drop-001"
        drop_dir.mkdir(parents=True, exist_ok=True)
        (drop_dir / "INTAKE_RECEIPT.yaml").write_text(
            "drop_id: drop-001\n"
            "ingested_at: '2026-12-28T03:00:00Z'\n"
            "lane: tier0\n"
            "remote_name: example.md\n"
            "vetting_status: needs_stamp\n"
            "approval_status: pending_human_review\n"
            "violations: []\n",
            encoding="utf-8",
        )
        status_path.write_text(
            json.dumps(
                {
                    "status": "ok",
                    "checked_at": "2026-12-28T03:10:00Z",
                    "transport": "gdrive",
                    "staging_root": str(staging),
                    "pending_remote": {"tier0": 1, "tier1": 0, "total": 1},
                    "staged": {"vetted_clean": 0, "needs_stamp": 1, "quarantined": 0, "other_status": 0, "total": 1},
                    "pending_remote_known": True,
                }
            ),
            encoding="utf-8",
        )
        with urlopen(f"{self.base}/api/ai-bus/inbox") as resp:
            self.assertEqual(resp.status, 200)
            inbox = json.loads(resp.read().decode("utf-8"))
        self.assertEqual(inbox["status"], "ok")
        self.assertIsNone(inbox["staging_root"])
        self.assertEqual(inbox["pending_remote"]["total"], 1)
        self.assertEqual(inbox["staged"]["needs_stamp"], 1)
        self.assertEqual(len(inbox["receipts"]), 1)
        self.assertEqual(inbox["receipts"][0]["remote_name"], "example.md")

        # tier1 metadata is redacted and out-of-root staging_root is ignored
        tier1_dir = staging / "tier1" / "secret-drop-9"
        tier1_dir.mkdir(parents=True, exist_ok=True)
        (tier1_dir / "INTAKE_RECEIPT.yaml").write_text(
            "drop_id: secret-drop-9\n"
            "ingested_at: '2026-12-28T03:05:00Z'\n"
            "lane: tier1\n"
            "remote_name: private-tax-doc.pdf\n"
            "vetting_status: needs_stamp\n"
            "approval_status: pending_human_review\n"
            "violations: []\n",
            encoding="utf-8",
        )
        with urlopen(f"{self.base}/api/ai-bus/inbox") as resp:
            inbox_t1 = json.loads(resp.read().decode("utf-8"))
        t1_items = [r for r in inbox_t1["receipts"] if r["lane"] == "tier1"]
        self.assertEqual(len(t1_items), 1)
        self.assertEqual(t1_items[0]["remote_name"], "[redacted-tier1]")
        self.assertEqual(t1_items[0]["drop_id"], "tier1-redacted")

        # Q3 command hint uses --prompt-file for prompts containing $ or multiline
        req_q3_special = Request(
            f"{self.base}/api/outbox/dispatch",
            data=json.dumps(
                {
                    "target_harness": "gemini-web",
                    "target_role": "DAVINCI",
                    "prompt": "Line 1 with $HOME\nLine 2",
                }
            ).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(req_q3_special) as resp:
            self.assertEqual(resp.status, 201)
            body_sp = json.loads(resp.read().decode("utf-8"))
        hint_sp = body_sp["message"]["adapter_payload"]["command_hint"]
        self.assertIn("--prompt-file <path>", hint_sp)
        self.assertNotIn("ivan-bezich.yaml", hint_sp)

        # Out-of-root staging_root is never globbed
        status_path.write_text(
            json.dumps(
                {
                    "status": "ok",
                    "staging_root": str(self.root.parent / "outside-root"),
                    "pending_remote": {"tier0": 0, "tier1": 0, "total": 0},
                    "staged": {"vetted_clean": 0, "needs_stamp": 0, "quarantined": 0, "other_status": 0, "total": 0},
                    "pending_remote_known": True,
                }
            ),
            encoding="utf-8",
        )
        with urlopen(f"{self.base}/api/ai-bus/inbox") as resp:
            inbox_out = json.loads(resp.read().decode("utf-8"))
        self.assertEqual(inbox_out["receipts"], [])

    def test_outbox_status_update_endpoint(self) -> None:
        # Dispatch a Q2 envelope
        req_q2 = Request(
            f"{self.base}/api/outbox/dispatch",
            data=json.dumps(
                {
                    "target_harness": "hermes",
                    "target_role": "Builder",
                    "item_id": "OI-alpha",
                    "prompt": "Status transition test.",
                }
            ).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(req_q2) as resp:
            self.assertEqual(resp.status, 201)
            msg_id = json.loads(resp.read().decode("utf-8"))["message"]["message_id"]

        # Valid status transition -> 200 and persisted
        req_ok = Request(
            f"{self.base}/api/outbox/{msg_id}/status",
            data=json.dumps(
                {
                    "status": "completed",
                    "resolution_note": "Done in test",
                    "receipt_path": f"staging/active/dispatch/receipts/{msg_id}.json",
                }
            ).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(req_ok) as resp:
            self.assertEqual(resp.status, 200)
            body = json.loads(resp.read().decode("utf-8"))
        self.assertEqual(body["message"]["status"], "completed")
        self.assertEqual(body["message"]["resolution_note"], "Done in test")
        self.assertEqual(body["message"]["receipt_path"], f"staging/active/dispatch/receipts/{msg_id}.json")
        self.assertIn("updated_at", body["message"])

        # Invalid status -> 400
        req_bad = Request(
            f"{self.base}/api/outbox/{msg_id}/status",
            data=json.dumps({"status": "exploded"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(HTTPError) as ctx_bad:
            urlopen(req_bad)
        self.assertEqual(ctx_bad.exception.code, 400)

        # Missing message_id -> 404
        req_miss = Request(
            f"{self.base}/api/outbox/out-doesnotexist/status",
            data=json.dumps({"status": "cancelled"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(HTTPError) as ctx_miss:
            urlopen(req_miss)
        self.assertEqual(ctx_miss.exception.code, 404)

    def test_live_sessions_endpoint_joins_and_edge_cases(self) -> None:
        from datetime import datetime, timedelta, timezone
        from unittest.mock import patch

        from app.session_service import SessionService

        active_dir = self.root / "continuity" / ".mc-local" / "active-sessions"
        leases_dir = self.root / "continuity" / "leases"
        dispatch_dir = self.root / "staging" / "active" / "dispatch"
        active_dir.mkdir(parents=True, exist_ok=True)
        leases_dir.mkdir(parents=True, exist_ok=True)
        dispatch_dir.mkdir(parents=True, exist_ok=True)

        now = datetime.now(timezone.utc)
        fresh_ts = (now - timedelta(seconds=30)).isoformat().replace("+00:00", "Z")
        old_ts = (now - timedelta(hours=3)).isoformat().replace("+00:00", "Z")

        # S-103: active, drifted start_sha
        (active_dir / "S-103.json").write_text(
            json.dumps(
                {
                    "session_id": "S-103",
                    "harness": "antigravity",
                    "mode": "writer",
                    "branch": "main",
                    "start_sha": "oldsha1",
                    "handoff_ref": "staging/outputs/HANDOFF_S-089_test.md",
                    "active_lead": "davinci",
                    "active_items": ["OI-alpha"],
                    "resource_claims": ["pickup.yaml"],
                    "started_at": fresh_ts,
                    "heartbeat_at": fresh_ts,
                    "ttl_seconds": 3600,
                    "status": "active",
                }
            ),
            encoding="utf-8",
        )
        # S-104: awaiting_human even with old heartbeat
        (active_dir / "S-104.json").write_text(
            json.dumps(
                {
                    "session_id": "S-104",
                    "harness": "hermes",
                    "mode": "read_only",
                    "branch": "main",
                    "start_sha": "newsha2",
                    "started_at": old_ts,
                    "heartbeat_at": old_ts,
                    "ttl_seconds": 60,
                    "status": "awaiting_human",
                }
            ),
            encoding="utf-8",
        )
        # S-102: expired TTL -> stale
        (active_dir / "S-102.json").write_text(
            json.dumps(
                {
                    "session_id": "S-102",
                    "harness": "codex",
                    "mode": "worktree",
                    "branch": "feat/x",
                    "start_sha": "newsha2",
                    "started_at": old_ts,
                    "heartbeat_at": old_ts,
                    "ttl_seconds": 60,
                    "status": "active",
                }
            ),
            encoding="utf-8",
        )
        # S-101: closed
        (active_dir / "S-101.json").write_text(
            json.dumps(
                {
                    "session_id": "S-101",
                    "harness": "antigravity",
                    "mode": "writer",
                    "start_sha": "newsha2",
                    "started_at": old_ts,
                    "heartbeat_at": old_ts,
                    "ttl_seconds": 3600,
                    "status": "closed",
                }
            ),
            encoding="utf-8",
        )
        # S-105: 0-byte crash file -> stale with parse_error
        (active_dir / "S-105.json").write_bytes(b"")
        # S-106: corrupt JSON -> stale with parse_error
        (active_dir / "S-106.json").write_text("{corrupt", encoding="utf-8")

        # Leases
        (leases_dir / "OI-alpha.lease.json").write_text(
            json.dumps({"item_id": "OI-alpha", "session_id": "S-103", "harness": "antigravity"}),
            encoding="utf-8",
        )
        (leases_dir / "OI-other.lease.json").write_text(
            json.dumps({"item_id": "OI-other", "session_id": "S-999"}),
            encoding="utf-8",
        )

        # Routing telemetry delegations (with one malformed line)
        (dispatch_dir / "routing_telemetry.jsonl").write_text(
            "\n".join(
                [
                    json.dumps({"session_id": "S-103", "scope": "triage", "resource_id": "local-qwen", "ms": 42, "status": "valid"}),
                    "{not-json",
                    json.dumps({"session_id": "S-103", "scope": "code", "resource_id": "oracle-moe", "ms": 120, "status": "valid"}),
                    json.dumps({"session_id": "S-999", "scope": "other", "resource_id": "x", "ms": 10, "status": "valid"}),
                ]
            )
            + "\n",
            encoding="utf-8",
        )

        # Recent live signals (with one malformed line)
        (self.root / "continuity" / ".mc-local" / "session-events.jsonl").write_text(
            "\n".join(
                [
                    json.dumps({"ts": old_ts, "session_id": "S-102", "event_type": "started", "detail": "first"}),
                    "bad line",
                    json.dumps({"ts": fresh_ts, "session_id": "S-103", "event_type": "started", "detail": "second"}),
                    json.dumps({"ts": fresh_ts, "session_id": "S-103", "event_type": "delegation", "detail": "third"}),
                ]
            )
            + "\n",
            encoding="utf-8",
        )

        sig_before = SessionService(self.srv.workspace_svc.active_settings).live_state_signature()

        with patch("app.session_service.get_anchored_sha", return_value="newsha2"):
            code, data = self._get_json("/api/sessions/live?limit=2")

        self.assertEqual(code, 200)
        self.assertEqual(data["head_sha"], "newsha2")
        self.assertEqual(data["active_count"], 1)
        self.assertEqual(data["awaiting_human_count"], 1)
        self.assertEqual(data["stale_count"], 3)  # S-102 expired + S-105 0-byte + S-106 corrupt

        by_id = {s["session_id"]: s for s in data["sessions"]}
        self.assertEqual(by_id["S-103"]["live_status"], "active")
        self.assertTrue(by_id["S-103"]["drift"])
        self.assertEqual(len(by_id["S-103"]["leases"]), 1)
        self.assertEqual(by_id["S-103"]["leases"][0]["item_id"], "OI-alpha")
        self.assertEqual(len(by_id["S-103"]["delegations"]), 2)
        self.assertEqual(by_id["S-103"]["delegations"][0]["scope"], "code")  # newest first

        self.assertEqual(by_id["S-104"]["live_status"], "awaiting_human")
        self.assertFalse(by_id["S-104"]["drift"])
        self.assertEqual(by_id["S-102"]["live_status"], "stale")
        self.assertEqual(by_id["S-101"]["live_status"], "closed")
        self.assertEqual(by_id["S-105"]["live_status"], "stale")
        self.assertIn("parse_error", by_id["S-105"])
        self.assertEqual(by_id["S-106"]["live_status"], "stale")
        self.assertIn("parse_error", by_id["S-106"])

        # Active/awaiting_human/stale sorted ahead of closed
        self.assertEqual(data["sessions"][-1]["session_id"], "S-101")

        # recent_events capped by ?limit=2 and newest first
        self.assertEqual([e["detail"] for e in data["recent_events"]], ["third", "second"])

        # Signature changes when an active session file is modified
        (active_dir / "S-103.json").write_text(
            (active_dir / "S-103.json").read_text(encoding="utf-8") + " ",
            encoding="utf-8",
        )
        sig_after = SessionService(self.srv.workspace_svc.active_settings).live_state_signature()
        self.assertNotEqual(sig_before, sig_after)

    def test_sse_skips_transient_read_error_and_emits_live_change(self) -> None:
        import io
        from unittest.mock import patch

        from app.server import SyncTowerMvpHandler
        from app.session_service import SessionService

        handler = object.__new__(SyncTowerMvpHandler)
        handler.server = self.srv
        handler.headers = {}
        handler.wfile = io.BytesIO()
        handler.send_response = lambda *a, **kw: None
        handler.send_header = lambda *a, **kw: None
        handler.end_headers = lambda: None

        # Simulate 3 ticks:
        # 1) valid snapshot + initial live sig -> emits snapshot_changed (abc12345)
        # 2) transient JSON parse error on snapshot + unchanged live sig -> heartbeat (NO "" burst!)
        # 3) valid snapshot (abc12345) + changed live sig -> emits live_sessions_changed
        snap_path = self.root / "continuity" / "views" / "mission-control-snapshot.json"
        orig_read_text = Path.read_text
        snap_calls = {"n": 0}

        def flaky_read_text(self_path: Path, *args, **kwargs):
            if self_path == snap_path:
                snap_calls["n"] += 1
                if snap_calls["n"] == 2:
                    return "{partial write"
            return orig_read_text(self_path, *args, **kwargs)

        sigs = iter(["sig1", "sig1", "sig2"])
        sleeps = {"n": 0}

        def stop_after_3(_sec: float) -> None:
            sleeps["n"] += 1
            if sleeps["n"] >= 3:
                raise BrokenPipeError()

        with (
            patch.object(Path, "read_text", flaky_read_text),
            patch.object(SessionService, "live_state_signature", lambda _self: next(sigs)),
            patch("app.server.time.sleep", stop_after_3),
        ):
            handler._handle_sse()

        out = handler.wfile.getvalue().decode("utf-8")
        events = [json.loads(line[6:]) for line in out.splitlines() if line.startswith("data: ")]
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0], {"event": "snapshot_changed", "projection_hash": "abc12345"})
        self.assertEqual(events[1]["event"], "live_sessions_changed")
        self.assertIn("active_count", events[1])
        self.assertIn("stale_count", events[1])
        self.assertIn(": heartbeat", out)

    def test_night_crew_endpoints(self) -> None:
        code, state = self._get_json("/api/night-crew")
        self.assertEqual(code, 200)
        self.assertEqual(len(state["catalog"]), 7)
        self.assertIn("night_crew_runner.py", state["cron_command"])
        self.assertIn("--install-schtasks", state["schtasks_command"])

        # Valid config update
        req = Request(
            f"{self.base}/api/night-crew/config",
            data=json.dumps({"tasks": {"quarantine-prep": {"enabled": False, "frequency": "weekly"}}}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(req) as resp:
            self.assertEqual(resp.status, 200)
            updated = json.loads(resp.read().decode("utf-8"))
        self.assertFalse(updated["config"]["tasks"]["quarantine-prep"]["enabled"])
        self.assertEqual(updated["config"]["tasks"]["quarantine-prep"]["frequency"], "weekly")

        # Unknown task ID rejected with 400
        bad_req = Request(
            f"{self.base}/api/night-crew/config",
            data=json.dumps({"tasks": {"unknown-cmd": {"enabled": True}}}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(HTTPError) as ctx:
            urlopen(bad_req)
        self.assertEqual(ctx.exception.code, 400)

        # On-demand run for whitelisted quarantine-prep
        run_req = Request(
            f"{self.base}/api/night-crew/run",
            data=json.dumps({"task_ids": ["quarantine-prep"]}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(run_req) as resp:
            self.assertEqual(resp.status, 200)
            run_data = json.loads(resp.read().decode("utf-8"))
        self.assertEqual(len(run_data["run"]["results"]), 1)
        self.assertEqual(run_data["run"]["results"][0]["task_id"], "quarantine-prep")
        self.assertIn("# Morning Brief", run_data["latest_brief_markdown"])
        self.assertGreaterEqual(len(run_data["history"]), 1)

        run_id = run_data["run"]["run_id"]
        code, hist_run = self._get_json(f"/api/night-crew/history/{run_id}")
        self.assertEqual(code, 200)
        self.assertEqual(hist_run["run_id"], run_id)

        # Auto-schedule preview & apply
        prev_req = Request(
            f"{self.base}/api/night-crew/auto-schedule/preview",
            data=json.dumps({"quiet_hours_start": "01:00", "quiet_hours_end": "05:00"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(prev_req) as resp:
            self.assertEqual(resp.status, 200)
            prev_data = json.loads(resp.read().decode("utf-8"))
        self.assertIn("timeline", prev_data)
        self.assertIn("diff", prev_data)

        apply_req = Request(
            f"{self.base}/api/night-crew/auto-schedule/apply",
            data=json.dumps({"quiet_hours_start": "01:00", "quiet_hours_end": "05:00"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(apply_req) as resp:
            self.assertEqual(resp.status, 200)
            apply_data = json.loads(resp.read().decode("utf-8"))
        self.assertTrue(apply_data["schedule"]["applied"])
        self.assertEqual(apply_data["config"]["scheduler"]["quiet_hours_start"], "01:00")

    def test_get_anchored_sha_and_workspace_discovery_cache_invalidation(self) -> None:
        import os
        from unittest.mock import MagicMock, patch

        from app.config import get_anchored_sha
        from app.workspace_service import WorkspaceService

        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            git_dir = repo / ".git"
            refs_dir = git_dir / "refs" / "heads"
            refs_dir.mkdir(parents=True)
            head_file = git_dir / "HEAD"
            main_ref = refs_dir / "main"
            head_file.write_text("ref: refs/heads/main\n", encoding="utf-8")
            main_ref.write_text("1111111111111111111111111111111111111111\n", encoding="utf-8")

            res1 = MagicMock(returncode=0, stdout="1111111\n")
            res2 = MagicMock(returncode=0, stdout="2222222\n")
            with patch("app.config.subprocess.run", side_effect=[res1, res2]) as mock_git:
                self.assertEqual(get_anchored_sha(repo), "1111111")
                # Second call with unchanged HEAD/ref mtime uses cache (no git spawn)
                self.assertEqual(get_anchored_sha(repo), "1111111")
                self.assertEqual(mock_git.call_count, 1)

                # Advance ref mtime -> cache invalidates and re-runs git once
                st = main_ref.stat()
                main_ref.write_text("2222222222222222222222222222222222222222\n", encoding="utf-8")
                os.utime(main_ref, ns=(st.st_atime_ns, st.st_mtime_ns + 10_000_000))
                self.assertEqual(get_anchored_sha(repo), "2222222")
                self.assertEqual(mock_git.call_count, 2)

            # WorkspaceService mtime cache skips re-reading unchanged YAML descriptors
            desc_dir = repo / "workspaces" / "descriptors"
            desc_dir.mkdir(parents=True)
            desc_file = desc_dir / "alpha.yaml"
            desc_file.write_text("workspace_id: alpha\ndisplay_name: Alpha v1\n", encoding="utf-8")
            settings = MvpSettings(
                move_root=repo,
                engine_root=repo,
                app_root=BACKEND_ROOT.parent,
                frontend_dist=repo / "dist_missing",
                host="127.0.0.1",
                port=0,
            )
            svc = WorkspaceService(settings)
            first = {w["workspace_id"]: w for w in svc.discover_workspaces()}
            self.assertEqual(first["alpha"]["display_name"], "Alpha v1")
            with patch.object(Path, "read_text", side_effect=AssertionError("Should hit mtime cache")):
                cached = {w["workspace_id"]: w for w in svc.discover_workspaces()}
                self.assertEqual(cached["alpha"]["display_name"], "Alpha v1")

            st_d = desc_file.stat()
            desc_file.write_text("workspace_id: alpha\ndisplay_name: Alpha v2\n", encoding="utf-8")
            os.utime(desc_file, ns=(st_d.st_atime_ns, st_d.st_mtime_ns + 10_000_000))
            refreshed = {w["workspace_id"]: w for w in svc.discover_workspaces()}
            self.assertEqual(refreshed["alpha"]["display_name"], "Alpha v2")

    def test_item_boot_endpoint_and_glidepath_in_overview(self) -> None:
        (self.root / "continuity" / "items").mkdir(parents=True, exist_ok=True)
        (self.root / "continuity" / "items" / "OI-boot-test.yaml").write_text(
            "item_id: OI-boot-test\ntitle: Boot Test\nsummary: Verify boot endpoint.\n"
            "next_action: Run boot check.\nlane: backlog\nphase: CONCEIVE\ngate_status: PENDING\n"
            "track: sprint\n",
            encoding="utf-8",
        )
        code_ov, ov = self._get_json("/api/overview")
        self.assertEqual(code_ov, 200)
        self.assertIn("operations_glidepath", ov)

        code_boot, boot = self._get_json("/api/items/OI-boot-test/boot")
        self.assertEqual(code_boot, 200)
        self.assertEqual(boot["packet"]["item_id"], "OI-boot-test")
        self.assertIn("# Boot Primer — OI-boot-test", boot["markdown"])


    def test_sse_items_signature_and_recompile_on_change(self) -> None:
        import os
        from unittest.mock import patch

        from app.server import SyncTowerMvpHandler
        from app.snapshot_service import SnapshotService

        items_dir = self.root / "continuity" / "items"
        items_dir.mkdir(parents=True, exist_ok=True)
        # Missing dir returns ()
        self.assertEqual(SyncTowerMvpHandler._items_signature(self.root / "nonexistent"), ())
        sig0 = SyncTowerMvpHandler._items_signature(self.root)
        self.assertEqual(sig0, ())

        item_file = items_dir / "OI-sse-test.yaml"
        item_file.write_text("item_id: OI-sse-test\nlane: ready\n", encoding="utf-8")
        sig1 = SyncTowerMvpHandler._items_signature(self.root)
        self.assertIsNotNone(sig1)
        self.assertNotEqual(sig1, sig0)

        st = item_file.stat()
        item_file.write_text("item_id: OI-sse-test\nlane: in-progress\n", encoding="utf-8")
        os.utime(item_file, ns=(st.st_atime_ns, st.st_mtime_ns + 10_000_000))
        sig2 = SyncTowerMvpHandler._items_signature(self.root)
        self.assertNotEqual(sig2, sig1)

        # Verify SSE emits initial snapshot_changed, skips compile on connect, and recompiles on item change
        snap_path = self.root / "continuity" / "views" / "mission-control-snapshot.json"
        call_count = {"n": 0}

        def fake_compile(self_svc) -> None:
            call_count["n"] += 1
            data = json.loads(snap_path.read_text(encoding="utf-8"))
            data["projection_hash"] = "newhash999"
            snap_path.write_text(json.dumps(data), encoding="utf-8")

        def fake_sleep(_sec: float) -> None:
            # After tick 1, modify item file to trigger recompile on tick 2
            if call_count["n"] == 0:
                st2 = item_file.stat()
                item_file.write_text("item_id: OI-sse-test\nlane: review\n", encoding="utf-8")
                os.utime(item_file, ns=(st2.st_atime_ns, st2.st_mtime_ns + 20_000_000))
            else:
                raise BrokenPipeError("stop test stream")

        buf: list[bytes] = []

        class FakeWFile:
            def write(self, data: bytes) -> None:
                buf.append(data)

            def flush(self) -> None:
                pass

        handler = object.__new__(SyncTowerMvpHandler)
        handler.server = self.srv
        handler.wfile = FakeWFile()
        handler.send_response = lambda _code: None
        handler._set_cors = lambda: None
        handler.send_header = lambda _k, _v: None
        handler.end_headers = lambda: None

        with (
            patch.object(SnapshotService, "compile_snapshot", fake_compile),
            patch("app.server.time.sleep", fake_sleep),
        ):
            handler._handle_sse()

        self.assertEqual(call_count["n"], 1)
        joined = b"".join(buf).decode("utf-8")
        self.assertIn('"projection_hash": "abc12345"', joined)
        self.assertIn('"projection_hash": "newhash999"', joined)

        # Verify persistent compile error backs off instead of hammering subprocess every tick
        err_calls = {"n": 0}

        def failing_compile(self_svc) -> None:
            err_calls["n"] += 1
            raise RuntimeError("mid-write yaml")

        bad_sig = (("OI-sse-test.yaml", 999999, 10),)
        with patch.object(SnapshotService, "compile_snapshot", failing_compile):
            self.assertFalse(self.srv.maybe_compile_for_items(self.srv.workspace_svc.active_settings, bad_sig, retry_backoff_sec=60.0))
            self.assertFalse(self.srv.maybe_compile_for_items(self.srv.workspace_svc.active_settings, bad_sig, retry_backoff_sec=60.0))
        self.assertEqual(err_calls["n"], 1)


if __name__ == "__main__":
    unittest.main()
