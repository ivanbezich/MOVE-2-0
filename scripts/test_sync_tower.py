"""Unit tests for scripts/sync_tower.py."""

from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sync_tower  # noqa: E402


class _FakeResponse:
    def __init__(self, status: int, payload: dict[str, object]) -> None:
        self.status = status
        self._body = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._body

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, *_args: object) -> None:
        return None


class SyncTowerTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        app = self.root / "apps" / "sync-tower-mvp"
        self.backend = app / "backend"
        self.backend.mkdir(parents=True)
        self.index = app / "frontend" / "dist" / "index.html"
        self.index.parent.mkdir(parents=True)
        self.index.write_text("<html></html>", encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_check_health_success_and_failure(self) -> None:
        with mock.patch("sync_tower.urllib.request.urlopen", return_value=_FakeResponse(200, {"status": "ok"})):
            self.assertEqual(sync_tower.check_health("127.0.0.1", 8787), {"status": "ok"})

        with mock.patch("sync_tower.urllib.request.urlopen", side_effect=OSError("connection refused")):
            self.assertIsNone(sync_tower.check_health("127.0.0.1", 8787))

    def test_resolve_backend_python_prefers_venv(self) -> None:
        venv_py = sync_tower._venv_python(self.root)
        self.assertEqual(venv_py.parents[2], self.backend)
        venv_py.parent.mkdir(parents=True, exist_ok=True)
        venv_py.write_text("", encoding="utf-8")

        calls: list[list[str]] = []

        def fake_run(cmd: list[str], **_kwargs: object) -> mock.Mock:
            calls.append(cmd)
            return mock.Mock(returncode=0)

        with mock.patch("sync_tower.subprocess.run", side_effect=fake_run):
            resolved = sync_tower.resolve_backend_python(self.root)

        self.assertEqual(resolved, [str(venv_py)])
        self.assertEqual(calls[0][0], str(venv_py))

    def test_ensure_short_circuits_when_already_healthy(self) -> None:
        with (
            mock.patch("sync_tower.check_health", return_value={"status": "ok"}),
            mock.patch("sync_tower._spawn_detached_backend") as spawn_mock,
        ):
            rc = sync_tower.cmd_ensure(self.root, 8787, 2.0, strict=False, as_json=True)

        self.assertEqual(rc, 0)
        spawn_mock.assert_not_called()

    def test_ensure_missing_deps_non_fatal_by_default_and_fails_with_strict(self) -> None:
        with (
            mock.patch("sync_tower.check_health", return_value=None),
            mock.patch("sync_tower.resolve_backend_python", return_value=None),
        ):
            self.assertEqual(sync_tower.cmd_ensure(self.root, 8787, 1.0, strict=False, as_json=True), 0)
            self.assertEqual(sync_tower.cmd_ensure(self.root, 8787, 1.0, strict=True, as_json=True), 1)

    def test_build_child_env_strips_antigravity_port_and_ensure_writes_pid(self) -> None:
        with mock.patch.dict(os.environ, {"ANTIGRAVITY_SIDECAR_WEB_PORT": "9999"}, clear=False):
            child_env = sync_tower._build_child_env(self.root, 8787)
        self.assertNotIn("ANTIGRAVITY_SIDECAR_WEB_PORT", child_env)
        self.assertEqual(child_env["VISUALIZER_PORT"], "8787")
        self.assertEqual(child_env["VISUALIZER_HOST"], "127.0.0.1")

        fake_proc = mock.Mock(pid=42424)
        fake_proc.poll.return_value = None
        health_seq = [None, {"status": "ok"}]
        with (
            mock.patch("sync_tower.check_health", side_effect=health_seq),
            mock.patch("sync_tower.resolve_backend_python", return_value=["python"]),
            mock.patch("sync_tower._spawn_detached_backend", return_value=fake_proc),
            mock.patch("sys.stdout", new_callable=io.StringIO) as output,
        ):
            rc = sync_tower.cmd_ensure(self.root, 8787, 2.0, strict=True, as_json=True)

        self.assertEqual(rc, 0)
        self.assertIs(json.loads(output.getvalue())["frontend_dist_ready"], True)
        pid_file = sync_tower._pid_path(self.root)
        self.assertTrue(pid_file.is_file())
        pid_data = json.loads(pid_file.read_text(encoding="utf-8"))
        self.assertEqual(pid_data["pid"], 42424)
        self.assertEqual(pid_data["port"], 8787)

    def test_status_reports_frontend_readiness_independently_of_backend_health(self) -> None:
        for ready in (True, False):
            if not ready:
                self.index.unlink()
            with (
                self.subTest(ready=ready),
                mock.patch("sync_tower.check_health", return_value={"status": "ok"}),
                mock.patch("sync_tower.resolve_backend_python", return_value=["python"]),
                mock.patch("sys.stdout", new_callable=io.StringIO) as output,
            ):
                self.assertEqual(sync_tower.cmd_status(self.root, 8787, as_json=True), 0)
                self.assertIs(json.loads(output.getvalue())["frontend_dist_ready"], ready)

    def test_status_and_stop_lifecycle(self) -> None:
        sync_tower._write_pid_record(self.root, {"pid": 51515, "host": "127.0.0.1", "port": 8787})

        with (
            mock.patch("sync_tower.check_health", return_value={"status": "ok"}),
            mock.patch("sync_tower.resolve_backend_python", return_value=["python"]),
        ):
            self.assertEqual(sync_tower.cmd_status(self.root, 8787, as_json=True), 0)

        with (
            mock.patch("sync_tower.subprocess.run") as run_mock,
            mock.patch("sync_tower.os.kill") as kill_mock,
        ):
            rc = sync_tower.cmd_stop(self.root, 8787, as_json=True)

        self.assertEqual(rc, 0)
        self.assertFalse(sync_tower._pid_path(self.root).exists())
        if os.name == "nt":
            run_mock.assert_called_once()
        else:
            kill_mock.assert_called_once()

    def test_ensure_uses_sufficient_health_timeout_during_startup(self) -> None:
        fake_proc = mock.Mock(pid=43434)
        fake_proc.poll.return_value = None
        seen_timeouts: list[float] = []

        def fake_check(_host: str, _port: int, timeout: float = 2.0) -> dict[str, object] | None:
            seen_timeouts.append(timeout)
            return None if len(seen_timeouts) == 1 else {"status": "ok"}

        with (
            mock.patch("sync_tower.check_health", side_effect=fake_check),
            mock.patch("sync_tower.resolve_backend_python", return_value=["python"]),
            mock.patch("sync_tower._spawn_detached_backend", return_value=fake_proc),
        ):
            rc = sync_tower.cmd_ensure(self.root, 8787, 5.0, strict=True, as_json=True)

        self.assertEqual(rc, 0)
        self.assertGreaterEqual(len(seen_timeouts), 2)
        self.assertGreaterEqual(seen_timeouts[1], 1.5)

    def test_spawn_detached_backend_falls_back_when_breakaway_denied(self) -> None:
        seen_flags: list[int] = []
        fake_proc = mock.Mock(pid=55555)

        def fake_popen(_cmd: list[str], **kwargs: object) -> mock.Mock:
            flags = int(kwargs.get("creationflags", 0))
            seen_flags.append(flags)
            if len(seen_flags) == 1:
                raise PermissionError(5, "Access is denied")
            return fake_proc

        with (
            mock.patch("sync_tower.os.name", "nt"),
            mock.patch("sync_tower.subprocess.Popen", side_effect=fake_popen),
        ):
            proc = sync_tower._spawn_detached_backend(["python"], self.root, 8787)

        self.assertIs(proc, fake_proc)
        self.assertEqual(len(seen_flags), 2)
        breakaway_flag = getattr(sync_tower.subprocess, "CREATE_BREAKAWAY_FROM_JOB", 0x01000000)
        self.assertTrue(seen_flags[0] & breakaway_flag)
        self.assertFalse(seen_flags[1] & breakaway_flag)


if __name__ == "__main__":
    unittest.main()
