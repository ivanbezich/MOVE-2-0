#!/usr/bin/env python3
"""Unit tests for scripts/session_banner.py (read-only deterministic banner)."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import session_banner  # noqa: E402


class SessionBannerTests(unittest.TestCase):
    def _write_fixture(self, root: Path) -> None:
        (root / "continuity" / "views").mkdir(parents=True)
        (root / "continuity" / "leases").mkdir(parents=True)
        (root / "continuity" / "sprints").mkdir(parents=True)

        (root / "continuity" / "pickup.yaml").write_text(
            "current: session-s-077\nlast_harness: hermes\nholds:\n- Hold push\ndecisions_due: []\n",
            encoding="utf-8",
        )
        (root / "continuity" / "sprints" / "SPRINT-M13.yaml").write_text(
            "sprint_id: SPRINT-M13\nstatus: active\nmilestone_id: M13\n",
            encoding="utf-8",
        )
        (root / "continuity" / "leases" / "OI-active.lease.json").write_text(
            json.dumps(
                {
                    "item_id": "OI-active",
                    "session_id": "s-077",
                    "harness": "antigravity",
                    "actor_role": "COREpump",  # plain-language: allow-code
                    "expires_at": "2026-12-27T00:00:00Z",
                }
            ),
            encoding="utf-8",
        )
        (root / "continuity" / "leases" / "OI-expired.lease.json").write_text(
            json.dumps(
                {
                    "item_id": "OI-expired",
                    "session_id": "s-076",
                    "harness": "hermes",
                    "actor_role": "COREpump",  # plain-language: allow-code
                    "expires_at": "2026-12-25T00:00:00Z",
                }
            ),
            encoding="utf-8",
        )
        snapshot = {
            "anchored_sha": "abc1234",
            "health_checks": {"items_count": 3},
            "items": [
                {
                    "item_id": "OI-mc",
                    "track": "sprint",
                    "plane": "engine",
                    "workspace_id": "move-common",
                    "milestone_id": "M16",
                    "execution_mode": "governed",
                },
                {
                    "item_id": "OI-ops",
                    "track": "ops",
                    "plane": "organization",
                    "workspace_id": "move-common",
                },
                {
                    "item_id": "OI-active",
                    "track": "runtime",
                    "plane": "engine",
                    "workspace_id": "move-common",
                },
            ],
            "ranking": {
                "ranked_queue": [
                    {
                        "rank": 1,
                        "item_id": "OI-mc",
                        "band_label": "B3-medium",
                        "lane": "backlog",
                        "effective_priority": "P2-medium",
                        "title": "Sync-Tower refactor",
                    },
                    {
                        "rank": 2,
                        "item_id": "OI-ops",
                        "band_label": "B4-low",
                        "lane": "backlog",
                        "effective_priority": "P3-low",
                        "title": "Intake curation",
                    },
                ],
                "waiting_on_upstream": [
                    {"item_id": "OI-wait", "blocked_by": ["OI-mc"]},
                ],
                "critical_holds": [],
                "stale_alerts": [],
            },
        }
        (root / "continuity" / "views" / "mission-control-snapshot.json").write_text(
            json.dumps(snapshot),
            encoding="utf-8",
        )

    def test_banner_joins_items_tracks_leases_and_routing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_fixture(root)
            now = datetime(2026, 12, 26, 19, 0, tzinfo=timezone.utc)
            out = session_banner.build_banner(root, harness="antigravity", now=now)

            self.assertIn("Default speaker:        antigravity (until a lead enters)", out)
            self.assertIn("Last recorded harness:  hermes", out)
            self.assertIn("Active milestone(s):    M13", out)
            self.assertIn("OI-active: leased by s-077", out)
            self.assertIn("Expired lease files (1): OI-expired", out)
            self.assertIn("[1] OI-mc  (B3-medium, backlog, sprint, P2-medium)", out)
            self.assertIn("[2] OI-ops  (B4-low, backlog, ops, P3-low)", out)
            self.assertNotIn("Unassigned (no track)", out)
            self.assertIn("OI-wait: OI-mc", out)
            self.assertIn("Stamp (emit):           [Speaking: antigravity", out)
            self.assertIn("INVENTORY: 3 work items tracked · leases: 1 active", out)

    def test_banner_does_not_pretend_last_harness_is_live(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_fixture(root)
            now = datetime(2026, 12, 26, 19, 0, tzinfo=timezone.utc)
            out = session_banner.build_banner(root, now=now)

            self.assertIn("Default speaker:        <active harness> (until a lead enters)", out)
            self.assertIn("Last recorded harness:  hermes", out)

    def test_banner_surfaces_weighted_in_flight_and_ops_empty_note(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_fixture(root)
            snap_path = root / "continuity" / "views" / "mission-control-snapshot.json"
            snap = json.loads(snap_path.read_text(encoding="utf-8"))
            snap["items"].append(
                {
                    "item_id": "OI-ops-review",
                    "track": "ops",
                    "lane": "review",
                    "phase": "CONCEIVE",
                    "gate_status": "PENDING",
                    "priority": "P3-low",
                    "domain_lead": "cap-galileo",
                    "title": "Seven-layer AI OS concern",
                }
            )
            snap["items"].append(
                {
                    "item_id": "OI-ops-blocked",
                    "track": "ops",
                    "lane": "blocked",
                    "phase": "CONCEIVE",
                    "gate_status": "PENDING",
                    "priority": "P3-low",
                    "title": "Blocked ops item",
                }
            )
            snap["ranking"]["ranked_queue"] = [
                e for e in snap["ranking"]["ranked_queue"] if e["item_id"] != "OI-ops"
            ]
            snap_path.write_text(json.dumps(snap), encoding="utf-8")

            now = datetime(2026, 12, 26, 19, 0, tzinfo=timezone.utc)
            out = session_banner.build_banner(root, harness="antigravity", now=now)

            self.assertIn("IN-FLIGHT ITEMS (1: in-progress / review) — weighted", out)
            self.assertIn("OI-ops-review  (review, ops, CONCEIVE/PENDING, P3-low, lead=cap-galileo)", out)
            self.assertIn("none actionable (1 in-flight above, 1 blocked)", out)

    def test_hud_surfaces_alerts_legend_and_omits_weighted_matrix(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_fixture(root)
            q_dir = root / "continuity" / "quarantine"
            q_dir.mkdir(parents=True)
            for idx in range(3):
                (q_dir / f"S-0{idx}.json").write_text(
                    json.dumps({"session_id": f"S-0{idx}", "harvest_status": "pending_audit"}),
                    encoding="utf-8",
                )
            snap_path = root / "continuity" / "views" / "mission-control-snapshot.json"
            snap = json.loads(snap_path.read_text(encoding="utf-8"))
            snap["items"][0]["gate_status"] = "AWAITING_G2"
            snap_path.write_text(json.dumps(snap), encoding="utf-8")

            (root / "continuity" / "views" / "ai-bus-intake-status.json").write_text(
                json.dumps(
                    {
                        "pending_remote_known": True,
                        "pending_remote": {"total": 1},
                        "staged": {"needs_stamp": 2, "quarantined": 1},
                    }
                ),
                encoding="utf-8",
            )
            (root / "workbench" / "inbox").mkdir(parents=True)
            (root / "workbench" / "inbox" / "SPARK_demo.md").write_text("hi", encoding="utf-8")

            now = datetime(2026, 12, 26, 19, 0, tzinfo=timezone.utc)
            out = session_banner.build_hud(
                root,
                harness="antigravity",
                now=now,
                supply_line="Q1: local✓ | Q2: hermes✓",
                hud_format="md",
            )
            self.assertIn("[Open Sync-Tower](http://127.0.0.1:8787)", out)
            self.assertIn("> [!WARNING]", out)
            self.assertIn("`harvest_due=3_seals`", out)
            self.assertIn("`gates_waiting=1`", out)
            self.assertIn("`aibus_stamp=2`", out)
            self.assertIn("`aibus_quar=1`", out)
            self.assertIn("**SUPPLY** Q1: local✓ | Q2: hermes✓", out)
            self.assertIn("**INBOX** `aibus(rem=1 stamp=2 quar=1)` · `outbox=0` · `wb=1`", out)
            self.assertIn("**MODES** `Express (<=2f)`", out)
            self.assertIn("**ROLES** `davinci`", out)
            self.assertIn("[S.E.E.D.](http://127.0.0.1:8787/?view=seed)", out)
            self.assertIn("onboarding-projects.md", out)
            self.assertIn("http://127.0.0.1:8787/?view=operations", out)
            self.assertIn("`[Speaking: Antigravity · Lead: none (awaiting task)", out)
            self.assertIn("\n\n**HEALTH**", out)
            self.assertNotIn("TOP RANKED NEXT TOPICS", out)

            ansi_out = session_banner.build_hud(root, harness="antigravity", now=now, hud_format="ansi")
            self.assertIn("\x1b[1;38;2;212;132;74mMOVE HUD", ansi_out)
            self.assertIn("INBOX   ", ansi_out)
            self.assertIn("ALERTS", ansi_out)

            plain_out = session_banner.build_hud(root, harness="antigravity", now=now, hud_format="plain")
            self.assertIn("HEALTH   live=", plain_out)
            self.assertIn("INBOX    aibus(", plain_out)
            self.assertNotIn("\x1b[", plain_out)

            no_legend = session_banner.build_hud(root, harness="antigravity", now=now, show_legend=False)
            self.assertNotIn("MODES", no_legend)
            self.assertNotIn("ROLES", no_legend)
            self.assertNotIn("MODULES", no_legend)

    def test_help_menu_lists_commands_modes_and_roles(self) -> None:
        out = session_banner.build_help_menu()
        self.assertIn("[Open Sync-Tower](http://127.0.0.1:8787)", out)
        self.assertIn("FAST-TRACK MODES + GOVERNED LANE", out)
        self.assertIn("DAVINCI Takeover", out)
        self.assertIn("ENTRY-POINT ROLES", out)
        self.assertIn("ai-systems-engineer", out)
        self.assertIn("MODULES", out)
        self.assertIn("Onboard Project", out)

    def test_build_hud_html_has_split_chips_and_clipboard_fallback(self) -> None:
        now = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_fixture(root)
            html_out = session_banner.build_hud(
                root,
                harness="antigravity",
                now=now,
                probe_supply=False,
                hud_format="html",
            )
            self.assertIn("tailwindcss.min.js", html_out)
            self.assertIn('data-copy="Call davinci. "', html_out)
            self.assertIn('execCommand("copy")', html_out)
            self.assertIn("✓ Copied", html_out)
            self.assertIn("http://127.0.0.1:8787/?view=seed", html_out)
            self.assertNotIn("h-screen", html_out)
            self.assertNotIn("100vh", html_out)

    def test_git_tree_status_uses_single_porcelain_v2_call(self) -> None:
        from unittest import mock

        sample_out = (
            "# branch.oid 783882e082adbdb97e77e2d447347f09a5232677\n"
            "# branch.head feat/opt\n"
            "# branch.upstream origin/feat/opt\n"
            "# branch.ab +3 -1\n"
            "1 .M N... 100644 100644 100644 aaa bbb scripts/foo.py\n"
            "? workbench/new.md\n"
        )
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(
            session_banner.subprocess, "check_output", return_value=sample_out
        ) as mock_co:
            info = session_banner._git_tree_status(Path(tmp))
            self.assertEqual(mock_co.call_count, 1)
            self.assertEqual(info["branch"], "feat/opt")
            self.assertEqual(info["sha"], "783882e")
            self.assertEqual(info["dirty_count"], 2)
            self.assertEqual(info["ahead"], 3)


if __name__ == "__main__":
    unittest.main()
