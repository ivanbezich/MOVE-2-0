#!/usr/bin/env python3
"""Unit tests for Slice 1 live session coordination primitives."""

from __future__ import annotations

import io
import json
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

import yaml

MOVE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MOVE_ROOT / "scripts"))

import mission_control_handoff as mch  # noqa: E402
import mission_control_storage as mcs  # noqa: E402
import session_banner  # noqa: E402


def _git(root: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(root), *args],
        stderr=subprocess.DEVNULL,
        text=True,
    ).strip()


def _seed_workspace(root: Path, *, with_git: bool = False) -> None:
    (root / "continuity").mkdir(parents=True, exist_ok=True)
    (root / "workbench" / "outputs").mkdir(parents=True, exist_ok=True)
    pickup = {
        "session_count": 100,
        "latest_session": "S-100",
        "current": "session-s-100",
        "scope": "Live session coordination test",
        "decisions_due": [],
        "return_point": "Test return point",
        "supersedes": "None",
        "holds": [],
        "sources": {},
    }
    (root / "continuity" / "pickup.yaml").write_text(
        yaml.safe_dump(pickup, sort_keys=False),
        encoding="utf-8",
    )
    if with_git:
        _git(root, "init")
        _git(root, "config", "user.email", "test@move.local")
        _git(root, "config", "user.name", "MOVE Test")
        _git(root, "add", ".")
        _git(root, "commit", "-m", "init")


class TestLiveSessions(unittest.TestCase):
    def test_concurrent_init_session_allocates_distinct_consecutive_ids(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_workspace(root, with_git=True)

            def _claim(idx: int) -> dict:
                return mch.init_session(
                    root=root,
                    harness=f"harness-{idx}",
                    mode="writer",
                    resource_claims=[f"res-{idx}"],
                )

            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(_claim, [1, 2]))

            ids = sorted(r["session_id"] for r in results)
            self.assertEqual(ids, ["S-101", "S-102"])

            active_dir = mcs.shared_mc_local_dir(root) / "active-sessions"
            for sid in ids:
                path = active_dir / f"{sid}.json"
                self.assertTrue(path.is_file())
                data = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(data["session_id"], sid)
                self.assertEqual(data["status"], "active")
                self.assertEqual(data["ttl_seconds"], 3600)

            events_file = mcs.shared_mc_local_dir(root) / "session-events.jsonl"
            self.assertTrue(events_file.is_file())
            events = [json.loads(line) for line in events_file.read_text(encoding="utf-8").splitlines() if line.strip()]
            started_ids = sorted(e["session_id"] for e in events if e["event_type"] == "started")
            self.assertEqual(started_ids, ["S-101", "S-102"])

    def test_linked_worktrees_share_registry_fencing_and_out_of_order_closeout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            main_root = base / "main"
            wt1 = base / "wt1"
            wt2 = base / "wt2"
            main_root.mkdir()
            _seed_workspace(main_root, with_git=True)
            _git(main_root, "worktree", "add", "-b", "feat/one", str(wt1))
            _git(main_root, "worktree", "add", "-b", "feat/two", str(wt2))

            try:
                # Commit a distinct change in wt1 so start_sha differs from wt2
                (wt1 / "w1.txt").write_text("from wt1\n", encoding="utf-8")
                _git(wt1, "add", "w1.txt")
                _git(wt1, "commit", "-m", "wt1 base")
                wt1_sha = _git(wt1, "rev-parse", "--short", "HEAD")

                (wt2 / "w2.txt").write_text("from wt2\n", encoding="utf-8")
                _git(wt2, "add", "w2.txt")
                _git(wt2, "commit", "-m", "wt2 base")
                wt2_sha = _git(wt2, "rev-parse", "--short", "HEAD")

                def _init_wt(args: tuple[Path, str, str]) -> dict:
                    wroot, harness, claim = args
                    return mch.init_session(
                        root=wroot,
                        harness=harness,
                        mode="worktree",
                        resource_claims=[claim],
                    )

                with ThreadPoolExecutor(max_workers=2) as pool:
                    res1, res2 = list(
                        pool.map(
                            _init_wt,
                            [
                                (wt1, "antigravity", "pickup.yaml"),
                                (wt2, "codex", "ollama-queue"),
                            ],
                        )
                    )

                # Both live in common_root's active-sessions/
                self.assertEqual(
                    mcs.shared_mc_local_dir(wt1),
                    mcs.shared_mc_local_dir(main_root),
                )
                self.assertEqual(
                    mcs.shared_mc_local_dir(wt2),
                    mcs.shared_mc_local_dir(main_root),
                )
                ids = sorted([res1["session_id"], res2["session_id"]])
                self.assertEqual(ids, ["S-101", "S-102"])

                # Mutual visibility via check_fencing()
                fence_wt1 = mch.check_fencing(wt1, res1["session_id"], resource="ollama-queue")
                self.assertFalse(fence_wt1["ok"])
                self.assertEqual(fence_wt1["conflicts"][0]["session_id"], res2["session_id"])

                fence_wt2 = mch.check_fencing(wt2, res2["session_id"], resource="pickup.yaml")
                self.assertFalse(fence_wt2["ok"])
                self.assertEqual(fence_wt2["conflicts"][0]["session_id"], res1["session_id"])

                # Identify higher (S-102) and lower (S-101)
                if res1["session_id"] > res2["session_id"]:
                    hi_root, hi_res, hi_sha = wt1, res1, wt1_sha
                    lo_root, lo_res, lo_sha = wt2, res2, wt2_sha
                else:
                    hi_root, hi_res, hi_sha = wt2, res2, wt2_sha
                    lo_root, lo_res, lo_sha = wt1, res1, wt1_sha

                # Close S-102 BEFORE S-101 (out-of-order closeout)
                closed_hi = mch.create_handoff(
                    root=hi_root,
                    session_id=hi_res["session_id"],
                    topic="Close higher first",
                    harness=hi_res["harness"],
                    goal="G",
                    decision="D",
                    checkpoint="C",
                    return_point="RP",
                    next_action="NA",
                    compile_snapshot=False,
                )
                self.assertEqual(closed_hi["session_id"], "S-102")
                self.assertEqual(closed_hi["start_sha"], hi_sha)
                self.assertTrue((hi_root / "workbench" / "outputs").glob("HANDOFF_S-102_*.md"))

                # S-101 must STILL be active with its original start_sha and session-start.json intact
                active_left = mch.list_active_sessions(lo_root, include_closed=False)
                self.assertEqual([s["session_id"] for s in active_left], ["S-101"])
                self.assertEqual(active_left[0]["start_sha"], lo_sha)
                self.assertTrue((lo_root / "continuity" / ".mc-local" / "session-start.json").is_file())

                # Now close S-101 using its claimed ID
                closed_lo = mch.create_handoff(
                    root=lo_root,
                    session_id=lo_res["session_id"],
                    topic="Close lower second",
                    harness=lo_res["harness"],
                    goal="G",
                    decision="D",
                    checkpoint="C",
                    return_point="RP",
                    next_action="NA",
                    compile_snapshot=False,
                )
                self.assertEqual(closed_lo["session_id"], "S-101")
                self.assertEqual(closed_lo["start_sha"], lo_sha)
                self.assertEqual(mch.list_active_sessions(main_root, include_closed=False), [])
            finally:
                subprocess.run(["git", "-C", str(main_root), "worktree", "remove", "--force", str(wt1)], check=False)
                subprocess.run(["git", "-C", str(main_root), "worktree", "remove", "--force", str(wt2)], check=False)

    def test_ttl_expiry_awaiting_human_and_corrupt_json_tolerance(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_workspace(root, with_git=False)
            active_dir = mcs.shared_mc_local_dir(root) / "active-sessions"
            active_dir.mkdir(parents=True, exist_ok=True)

            # Drop a 0-byte corrupt crash file at S-105.json
            (active_dir / "S-105.json").write_bytes(b"")

            # Allocation must NOT crash and must skip past S-105 -> S-106
            s_active = mch.init_session(root=root, harness="antigravity", ttl_seconds=60)
            self.assertEqual(s_active["session_id"], "S-106")

            s_await = mch.init_session(root=root, harness="hermes", ttl_seconds=60)
            self.assertEqual(s_await["session_id"], "S-107")
            mch.update_session(root=root, session_id=s_await["session_id"], status="awaiting_human")

            # Simulate 2 hours passing
            future = datetime.now(timezone.utc) + timedelta(hours=2)
            sessions = {s["session_id"]: s for s in mch.list_active_sessions(root, now=future)}
            self.assertTrue(sessions["S-105"]["corrupt"])
            self.assertEqual(sessions["S-105"]["live_status"], "stale")
            self.assertEqual(sessions["S-106"]["live_status"], "stale")
            self.assertEqual(sessions["S-107"]["live_status"], "awaiting_human")

    def test_check_fencing_sha_drift_and_resource_conflict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_workspace(root, with_git=True)
            s1 = mch.init_session(
                root=root,
                harness="antigravity",
                resource_claims=["pickup.yaml", "branch:main"],
                ttl_seconds=3600,
            )
            s2 = mch.init_session(
                root=root,
                harness="codex",
                resource_claims=["docs"],
                ttl_seconds=3600,
            )

            # Matching SHA and non-conflicting resource -> OK
            ok = mch.check_fencing(root, s2["session_id"], expected_sha=s2["start_sha"], resource="ollama-queue")
            self.assertTrue(ok["ok"])
            self.assertEqual(ok["conflicts"], [])

            # Conflicting resource -> FAIL
            conflict = mch.check_fencing(root, s2["session_id"], resource="pickup.yaml")
            self.assertFalse(conflict["ok"])
            self.assertEqual(conflict["conflicts"][0]["type"], "resource_conflict")
            self.assertEqual(conflict["conflicts"][0]["session_id"], s1["session_id"])

            # Make a new commit so HEAD drifts
            (root / "drift.txt").write_text("moved\n", encoding="utf-8")
            _git(root, "add", "drift.txt")
            _git(root, "commit", "-m", "drift")

            drift = mch.check_fencing(root, s2["session_id"], expected_sha=s2["start_sha"])
            self.assertFalse(drift["ok"])
            self.assertEqual(drift["conflicts"][0]["type"], "sha_drift")

            # Closed session no longer conflicts
            mch.close_session(root=root, session_id=s1["session_id"])
            after_close = mch.check_fencing(root, s2["session_id"], resource="pickup.yaml")
            self.assertTrue(after_close["ok"])

    def test_replace_bytes_retries_permission_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dest = root / "target.json"
            state = root / "state"
            calls = {"count": 0}
            real_replace = mcs.os.replace

            def _flaky_replace(src, dst):
                calls["count"] += 1
                if calls["count"] < 3:
                    raise PermissionError(32, "sharing violation")
                return real_replace(src, dst)

            with mock.patch.object(mcs.os, "replace", side_effect=_flaky_replace), mock.patch.object(
                mcs.time, "sleep"
            ):
                mcs.replace_bytes(state, dest, b'{"ok": true}\n')

            self.assertEqual(calls["count"], 3)
            self.assertEqual(dest.read_text(encoding="utf-8"), '{"ok": true}\n')

    def test_session_banner_shows_active_sessions_above_leases_with_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_workspace(root, with_git=True)
            s1 = mch.init_session(
                root=root,
                harness="antigravity",
                mode="writer",
                active_lead="davinci",
                resource_claims=["pickup.yaml"],
            )
            # Move HEAD so drift warning triggers
            (root / "move.txt").write_text("move\n", encoding="utf-8")
            _git(root, "add", "move.txt")
            _git(root, "commit", "-m", "advance")
            new_head = _git(root, "rev-parse", "--short", "HEAD")

            banner = session_banner.build_banner(root, harness="antigravity")
            idx_sessions = banner.find("ACTIVE SESSIONS (live)")
            idx_leases = banner.find("ACTIVE LEASES (who is working on what)")
            self.assertGreater(idx_sessions, -1)
            self.assertGreater(idx_leases, idx_sessions)
            self.assertIn(s1["session_id"], banner)
            self.assertIn("antigravity", banner)
            self.assertIn("davinci", banner)
            self.assertIn("pickup.yaml", banner)
            self.assertIn(f"[DRIFT: HEAD={new_head}]", banner)

    def test_cli_lifecycle_flags(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_workspace(root, with_git=True)

            out = io.StringIO()
            with redirect_stdout(out):
                rc = mch.main([
                    "--root", str(root),
                    "--init",
                    "--harness", "antigravity",
                    "--mode", "writer",
                    "--lead", "davinci",
                    "--items", "OI-1,OI-2",
                    "--claims", "pickup.yaml",
                    "--conversation-id", "conv-123",
                    "--ttl-seconds", "1800",
                ])
            self.assertEqual(rc, 0)
            init_data = json.loads(out.getvalue())
            sid = init_data["session_id"]
            self.assertEqual(sid, "S-101")
            self.assertEqual(init_data["active_items"], ["OI-1", "OI-2"])
            self.assertEqual(init_data["resource_claims"], ["pickup.yaml"])
            self.assertEqual(init_data["ttl_seconds"], 1800)

            out2 = io.StringIO()
            with redirect_stdout(out2):
                rc2 = mch.main([
                    "--root", str(root),
                    "--update-session",
                    "--session-id", sid,
                    "--status", "awaiting_human",
                    "--heartbeat",
                ])
            self.assertEqual(rc2, 0)
            self.assertEqual(json.loads(out2.getvalue())["status"], "awaiting_human")

            out3, err3 = io.StringIO(), io.StringIO()
            with redirect_stdout(out3), redirect_stderr(err3):
                rc3 = mch.main([
                    "--root", str(root),
                    "--check-fencing",
                    "--session-id", "S-999",
                    "--resource", "pickup.yaml",
                ])
            self.assertEqual(rc3, 1)
            self.assertIn("FENCING CONFLICT [resource_conflict]", err3.getvalue())

            out4 = io.StringIO()
            with redirect_stdout(out4):
                rc4 = mch.main([
                    "--root", str(root),
                    "--close-session",
                    "--session-id", sid,
                ])
            self.assertEqual(rc4, 0)
            self.assertEqual(json.loads(out4.getvalue())["status"], "closed")


if __name__ == "__main__":
    unittest.main()
