#!/usr/bin/env python3
"""Unit tests for the 4-layer parallel-session concurrency design."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

MOVE_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = MOVE_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import mission_control_handoff  # noqa: E402
import mission_control_parallel  # noqa: E402
import mission_control_pickup  # noqa: E402


def _git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        check=True,
    )


class TestMcParallel(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="mc_par_"))
        (self.tmp / ".gitignore").write_text(".worktrees/\ncontinuity/leases/\ncontinuity/.mc-local/\ncontinuity/views/\n", encoding="utf-8")
        (self.tmp / "config" / "schema").mkdir(parents=True)
        (self.tmp / "continuity" / "items").mkdir(parents=True)
        (self.tmp / "workbench" / "outputs").mkdir(parents=True)
        for name in (
            "work-item.schema.json",
            "continuity-event.schema.json",
            "mission-control-snapshot.schema.json",
            "sprint.schema.json",
        ):
            shutil.copy2(MOVE_ROOT / "config" / "schema" / name, self.tmp / "config" / "schema" / name)
        (self.tmp / "continuity" / "current-state.yaml").write_text(
            yaml.safe_dump({"schema_version": "1.0", "as_of_checkpoint": "cp.md", "phase": "RENDER", "gate_status": "CLOSED"}),
            encoding="utf-8",
        )
        (self.tmp / "continuity" / "events.jsonl").write_text("", encoding="utf-8")
        (self.tmp / "workbench" / "outputs" / "HANDOFF_prev.md").write_text("# prev\n", encoding="utf-8")
        (self.tmp / "continuity" / "pickup.yaml").write_text(
            yaml.safe_dump({
                "current": "main-stream",
                "scope": "Main scope",
                "decisions_due": [],
                "return_point": "Main return point",
                "supersedes": "None",
                "holds": ["No dispatch."],
                "sources": {"main-stream": "workbench/outputs/HANDOFF_prev.md"},
            }, sort_keys=False),
            encoding="utf-8",
        )
        for item_id in ("OI-alpha", "OI-beta"):
            item = {
                "item_id": item_id,
                "layer": "layer-1",
                "workspace_id": "move-common",
                "plane": "engine",
                "privacy_tier": "tier-0-public",
                "title": item_id,
                "lane": "ready",
                "phase": "RENDER",
                "gate_status": "GATE_2_APPROVED",
                "wip_weight": 0,
                "accountable_role": "COREpump",
                "needs_ivan": False,
                "builder_session_id": "b1",
                "reviewer_session_id": None,
                "blueprint_ref": None,
                "receipt_ref": None,
                "depends_on": [],
                "updated_at": "2026-12-21T12:00:00Z",
                "version": 1,
            }
            (self.tmp / "continuity" / "items" / f"{item_id}.yaml").write_text(
                yaml.safe_dump(item, sort_keys=False), encoding="utf-8"
            )
        _git(self.tmp, "init", "-b", "main")
        _git(self.tmp, "config", "user.email", "test@example.com")
        _git(self.tmp, "config", "user.name", "Test")
        _git(self.tmp, "add", ".")
        _git(self.tmp, "commit", "-m", "init")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run_py(self, script: str, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / script), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_shared_leases_across_worktrees_renew_and_path_conflict(self) -> None:
        s1 = self._run_py(
            "mission_control_parallel.py", "start-worktree", "--root", str(self.tmp),
            "--name", "alpha", "--item-id", "OI-alpha", "--session-id", "sess-a",
            "--claim-path", "scripts/mission_control_handoff.py",
        )
        self.assertEqual(s1.returncode, 0, s1.stderr)
        wt_a = self.tmp / ".worktrees" / "alpha"
        self.assertTrue(wt_a.is_dir())

        s2 = self._run_py(
            "mission_control_parallel.py", "start-worktree", "--root", str(self.tmp),
            "--name", "beta",
        )
        self.assertEqual(s2.returncode, 0, s2.stderr)
        wt_b = self.tmp / ".worktrees" / "beta"

        # Same item leased in wt_a must conflict when claimed from wt_b.
        conflict = self._run_py(
            "mission_control_transition.py", "claim", "--root", str(wt_b),
            "--item-id", "OI-alpha", "--session-id", "sess-b",
        )
        self.assertNotEqual(conflict.returncode, 0)
        self.assertIn("LEASE_CONFLICT", conflict.stderr)

        # Different item with overlapping claimed_path must fail with PATH_CONFLICT.
        path_conflict = self._run_py(
            "mission_control_transition.py", "claim", "--root", str(wt_b),
            "--item-id", "OI-beta", "--session-id", "sess-b",
            "--claim-path", "scripts/mission_control_handoff.py",
        )
        self.assertNotEqual(path_conflict.returncode, 0)
        self.assertIn("PATH_CONFLICT", path_conflict.stderr)

        # Non-overlapping path succeeds from wt_b.
        ok_b = self._run_py(
            "mission_control_transition.py", "claim", "--root", str(wt_b),
            "--item-id", "OI-beta", "--session-id", "sess-b",
            "--claim-path", "scripts/mission_control_ranker.py",
        )
        self.assertEqual(ok_b.returncode, 0, ok_b.stderr)

        # Renew works for owner and fails for non-owner.
        bad_renew = self._run_py(
            "mission_control_transition.py", "renew", "--root", str(wt_b),
            "--item-id", "OI-alpha", "--session-id", "sess-b",
        )
        self.assertNotEqual(bad_renew.returncode, 0)
        good_renew = self._run_py(
            "mission_control_transition.py", "renew", "--root", str(wt_a),
            "--item-id", "OI-alpha", "--session-id", "sess-a", "--ttl", "1800",
        )
        self.assertEqual(good_renew.returncode, 0, good_renew.stderr)
        self.assertIn("RENEWED OI-alpha", good_renew.stdout)

        # list from main sees both leases.
        ls = self._run_py("mission_control_transition.py", "list", "--root", str(self.tmp), "--json")
        self.assertEqual(ls.returncode, 0, ls.stderr)
        data = json.loads(ls.stdout)
        self.assertEqual(len(data["active"]), 2)

        # check-merge detects overlap when branch edits a path leased by another session.
        (wt_b / "scripts").mkdir(exist_ok=True)
        (wt_b / "scripts" / "mission_control_handoff.py").write_text("# edit\n", encoding="utf-8")
        _git(wt_b, "add", ".")
        _git(wt_b, "commit", "-m", "touch alpha path")
        chk = self._run_py(
            "mission_control_parallel.py", "check-merge", "--root", str(self.tmp),
            "--branch", "feat/beta", "--target", "main", "--session-id", "sess-b",
        )
        self.assertNotEqual(chk.returncode, 0)
        self.assertIn("LEASE_OVERLAP", chk.stdout)

        # Clean up both worktrees and release leases.
        f1 = self._run_py(
            "mission_control_parallel.py", "finish-worktree", "--root", str(self.tmp),
            "--worktree", str(wt_a), "--item-id", "OI-alpha", "--session-id", "sess-a",
        )
        self.assertEqual(f1.returncode, 0, f1.stderr)
        f2 = self._run_py(
            "mission_control_parallel.py", "finish-worktree", "--root", str(self.tmp),
            "--worktree", str(wt_b), "--item-id", "OI-beta", "--session-id", "sess-b",
        )
        self.assertEqual(f2.returncode, 0, f2.stderr)
        self.assertFalse(wt_a.exists())
        self.assertFalse(wt_b.exists())

    def test_concurrent_handoffs_and_multistream_pickup(self) -> None:
        base_args = [
            "--root", str(self.tmp), "--harness", "antigravity", "--goal", "G",
            "--decision", "D", "--checkpoint", "C", "--return-point", "RP",
            "--next-action", "NA", "--no-compile",
        ]
        p1 = subprocess.Popen(
            [sys.executable, "-B", str(SCRIPTS / "mission_control_handoff.py"), *base_args,
             "--topic", "Stream Alpha", "--stream", "alpha", "--stream-status", "ready-to-merge", "--branch", "feat/alpha"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        p2 = subprocess.Popen(
            [sys.executable, "-B", str(SCRIPTS / "mission_control_handoff.py"), *base_args,
             "--topic", "Stream Beta", "--stream", "beta", "--stream-status", "active", "--branch", "feat/beta"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        out1, err1 = p1.communicate(timeout=30)
        out2, err2 = p2.communicate(timeout=30)
        self.assertEqual(p1.returncode, 0, err1)
        self.assertEqual(p2.returncode, 0, err2)

        idx = yaml.safe_load((self.tmp / "continuity" / "pickup.yaml").read_text(encoding="utf-8"))
        # Top-level main stream must remain untouched!
        self.assertEqual(idx["current"], "main-stream")
        self.assertEqual(idx["return_point"], "Main return point")
        self.assertEqual(idx["session_count"], 2)
        self.assertIn("session-s-001", idx["sources"])
        self.assertIn("session-s-002", idx["sources"])
        self.assertIn("alpha", idx["streams"])
        self.assertIn("beta", idx["streams"])
        self.assertEqual(idx["streams"]["alpha"]["status"], "ready-to-merge")
        self.assertEqual(idx["streams"]["beta"]["branch"], "feat/beta")
        # Both distinct handoff files must exist.
        handoffs = sorted((self.tmp / "workbench" / "outputs").glob("HANDOFF_S-*.md"))
        self.assertEqual(len(handoffs), 2)

    def test_merge_events_and_merge_pickup(self) -> None:
        base_events = json.dumps({"event_id": "e1", "idempotency_key": "k1", "new_state": {"version": 2}}) + "\n"
        inc_events = (
            json.dumps({"event_id": "e1", "idempotency_key": "k1", "new_state": {"version": 2}}) + "\n"
            + json.dumps({"event_id": "e2", "idempotency_key": "k2", "new_state": {"version": 3}}) + "\n"
        )
        merged, conflicts = mission_control_parallel.merge_events_text(base_events, inc_events)
        self.assertEqual(conflicts, [])
        self.assertEqual([e["event_id"] for e in merged], ["e1", "e2"])

        bad_inc = json.dumps({"event_id": "e1", "idempotency_key": "k1", "new_state": {"version": 99}}) + "\n"
        _, bad_conflicts = mission_control_parallel.merge_events_text(base_events, bad_inc)
        self.assertTrue(bad_conflicts)

        base_p = {
            "session_count": 2,
            "latest_session": "S-002",
            "sources": {"s1": "a.md"},
            "holds": ["Hold 1"],
            "streams": {"alpha": {"updated_at": "2026-12-21T10:00:00Z", "status": "active"}},
        }
        inc_p = {
            "session_count": 3,
            "latest_session": "S-003",
            "last_harness": "hermes",
            "sources": {"s2": "b.md"},
            "holds": ["Hold 1", "Hold 2"],
            "streams": {
                "alpha": {"updated_at": "2026-12-21T11:00:00Z", "status": "merged"},
                "beta": {"updated_at": "2026-12-21T10:30:00Z", "status": "ready-to-merge"},
            },
        }
        mp, pconflicts = mission_control_parallel.merge_pickup_dicts(base_p, inc_p)
        self.assertEqual(pconflicts, [])
        self.assertEqual(mp["session_count"], 3)
        self.assertEqual(mp["latest_session"], "S-003")
        self.assertEqual(set(mp["sources"].keys()), {"s1", "s2"})
        self.assertEqual(mp["holds"], ["Hold 1", "Hold 2"])
        self.assertEqual(mp["streams"]["alpha"]["status"], "merged")
        self.assertEqual(mp["streams"]["beta"]["status"], "ready-to-merge")


if __name__ == "__main__":
    unittest.main()
