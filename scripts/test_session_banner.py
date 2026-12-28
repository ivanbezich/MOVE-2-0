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


if __name__ == "__main__":
    unittest.main()
