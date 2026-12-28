#!/usr/bin/env python3
"""MOVE 2.1 Local ACP v1 stdio Host & Fail-Closed 5-Red-Line Permission Interceptor.

Implements Quadrant 2 of governance/inter-agent-protocol.md:
  - Thin stdlib Python NDJSON JSON-RPC 2.0 client over persistent stdio
  - Deterministic fail-closed 5-Red-Line permission interceptor
  - Verified worker command & scrubbed-env builder (agy acp, hermes acp, codex exec)
  - CLI subcommands: policy-check, probe, run-envelope

Zero model names, provider names, or routing logic (Rule 5 / Harness-Owned Model Routing).
Zero personal-intelligence dependencies (Rule 4). Secrets by env name only (Rule 7).
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import queue
import re
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0.0"

BANNED_FLAGS: tuple[str, ...] = (
    "--dangerously-skip-permissions",
    "--yolo",
    "--dangerously-bypass-approvals-and-sandbox",
    "--dangerously-bypass-hook-trust",
)

SAFE_ENV_KEYS: frozenset[str] = frozenset({
    "PATH", "PATHEXT", "SYSTEMROOT", "COMSPEC", "WINDIR",
    "TEMP", "TMP", "HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA",
    "HOMEDRIVE", "HOMEPATH", "LANG", "LC_ALL", "PYTHONIOENCODING", "PYTHONUTF8", "TERM",
})

READ_METHODS: frozenset[str] = frozenset({"fs/read_text_file", "fs/list_directory", "read_file"})
WRITE_METHODS: frozenset[str] = frozenset({"fs/write_text_file", "fs/delete_file", "write_file", "edit_file"})
SHELL_METHODS: frozenset[str] = frozenset({"terminal/create", "shell/exec", "bash", "run_command"})

BANNED_SHELL_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bgit\s+push\b", re.IGNORECASE),
    re.compile(r"\bgh\s+release\b", re.IGNORECASE),
    re.compile(r"\brm\s+-rf\b", re.IGNORECASE),
    re.compile(r"\b(?:curl|wget)\b.*\|\s*(?:sh|bash|pwsh|powershell)\b", re.IGNORECASE),
)

_ENV_NAME_RE = re.compile(r"^[A-Z0-9_]+$")


def _is_secret_filename(name: str) -> bool:
    low = name.lower()
    return (
        low == ".env"
        or low.startswith(".env.")
        or low.endswith((".key", ".pem"))
        or low == "credentials.json"
        or "secret" in low
    )


def _matches_glob(rel_posix: str, pattern: str) -> bool:
    pat = pattern.replace("\\", "/").lstrip("./")
    if pat.endswith("/**"):
        prefix = pat[:-3].rstrip("/")
        if rel_posix == prefix or rel_posix.startswith(prefix + "/"):
            return True
    return fnmatch.fnmatch(rel_posix, pat)


class RedLinePermissionPolicy:
    """Deterministic, fail-closed 5-Red-Line permission evaluator."""

    @staticmethod
    def evaluate(
        method: str,
        params: dict[str, Any] | None,
        cwd: str | Path,
        allowed_write_globs: list[str] | None = None,
        headless: bool = True,
    ) -> dict[str, str]:
        def _result(decision: str, rule_id: str, reason: str) -> dict[str, str]:
            effective = "deny" if (headless and decision == "step_up") else decision
            eff_rule = "step_up_blocked_headless" if (headless and decision == "step_up") else rule_id
            return {"decision": effective, "raw_decision": decision, "rule_id": eff_rule, "reason": reason}

        if not method or not isinstance(params, dict):
            return _result("deny", "fail_closed_malformed", "Missing method or non-dict params")

        if method in SHELL_METHODS:
            cmd = str(params.get("command") or "").strip()
            if not cmd:
                return _result("deny", "fail_closed_missing_command", "Empty shell command")
            for flag in BANNED_FLAGS:
                if flag in cmd:
                    return _result("deny", "redline_banned_flag", f"Banned bypass flag in command: {flag}")
            for pat in BANNED_SHELL_PATTERNS:
                if pat.search(cmd):
                    return _result("deny", "redline_shell_banned", f"Command matched banned pattern: {pat.pattern}")
            return _result("step_up", "redline_shell_step_up", "Shell execution requires Principal step-up")

        if method not in READ_METHODS and method not in WRITE_METHODS:
            return _result("deny", "fail_closed_unknown_method", f"Unrecognized method: {method}")

        raw_target = params.get("path") or params.get("target") or params.get("file_path")
        if not raw_target or not isinstance(raw_target, str):
            return _result("deny", "fail_closed_missing_path", "Missing target path")

        cwd_resolved = Path(cwd).resolve()
        candidate = Path(raw_target)
        target_resolved = (cwd_resolved / candidate).resolve() if not candidate.is_absolute() else candidate.resolve()

        try:
            rel_path = target_resolved.relative_to(cwd_resolved)
        except ValueError:
            return _result("deny", "law06_path_escape", f"Target escapes cwd: {raw_target}")

        parts_lower = [p.lower() for p in rel_path.parts]
        if "profile" in parts_lower:
            return _result("deny", "redline_profile_boundary", "Access to profile/ is hard-denied")
        if ".git" in parts_lower:
            return _result("deny", "rule3_git_integrity", "Access to .git/ is hard-denied")
        if any(_is_secret_filename(p) for p in rel_path.parts):
            return _result("deny", "rule7_tier2_secret", "Access to Tier-2 secret file is hard-denied")

        if method in READ_METHODS:
            return _result("allow", "bounded_worktree_read", "Read-only inspection inside cwd")

        rel_posix = rel_path.as_posix()
        globs = allowed_write_globs or []
        if any(_matches_glob(rel_posix, g) for g in globs):
            return _result("allow", "scoped_envelope_write", f"Write matches allowed_write_globs: {rel_posix}")
        return _result("step_up", "redline_out_of_scope_write", f"Write outside allowed_write_globs: {rel_posix}")


def build_scrubbed_env(allowlisted_env_vars: list[str] | None = None) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if k.upper() in SAFE_ENV_KEYS}
    for name in allowlisted_env_vars or []:
        if not _ENV_NAME_RE.match(name):
            raise ValueError(f"Invalid env var name in allowlist: {name!r}")
        if name in os.environ:
            env[name] = os.environ[name]
    return env


def build_worker_command(
    harness: str,
    cwd: str | Path,
    isolation_profile: str | None = None,
    app_data_dir: str | None = None,
    sandbox_mode: str = "read-only",
    extra_args: list[str] | None = None,
) -> list[str]:
    extras = list(extra_args or [])
    for tok in extras:
        if any(tok == b or tok.startswith(b + "=") for b in BANNED_FLAGS):
            raise ValueError(f"Banned permission-bypass flag rejected: {tok}")

    if harness == "antigravity":
        cmd = ["agy", "acp", "--stdio", "--process-per-session", "--disable-telemetry"]
        if app_data_dir:
            cmd.extend(["--app-data-dir", app_data_dir])
    elif harness == "hermes":
        cmd = ["hermes"]
        if isolation_profile:
            cmd.extend(["-p", isolation_profile])
        cmd.append("acp")
    elif harness == "codex":
        if sandbox_mode not in ("read-only", "workspace-write"):
            raise ValueError(f"Unsupported Codex sandbox mode: {sandbox_mode}")
        cmd = ["codex", "exec", "--sandbox", sandbox_mode, "-C", str(cwd)]
        if isolation_profile:
            cmd.extend(["-p", isolation_profile])
    else:
        raise ValueError(f"Unsupported target harness: {harness}")

    cmd.extend(extras)
    return cmd


class AcpStdioClient:
    """Minimal persistent-stdin NDJSON JSON-RPC 2.0 client for ACP v1."""

    def __init__(
        self,
        cmd: list[str],
        cwd: str | Path,
        allowed_write_globs: list[str] | None = None,
        headless: bool = True,
        env: dict[str, str] | None = None,
    ) -> None:
        self.cmd = cmd
        self.cwd = str(Path(cwd).resolve())
        self.allowed_write_globs = list(allowed_write_globs or [])
        self.headless = headless
        self.env = env if env is not None else build_scrubbed_env()
        self.permission_audit: list[dict[str, str]] = []
        self._proc: subprocess.Popen[str] | None = None
        self._out_q: queue.Queue[str | None] = queue.Queue()
        self._req_id = 0
        self._streamed_chunks: list[str] = []

    def start(self) -> None:
        self._proc = subprocess.Popen(
            self.cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=self.cwd,
            env=self.env,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )
        t = threading.Thread(target=self._reader_loop, daemon=True)
        t.start()

    def _reader_loop(self) -> None:
        assert self._proc is not None and self._proc.stdout is not None
        try:
            for line in self._proc.stdout:
                self._out_q.put(line)
        finally:
            self._out_q.put(None)

    def _send(self, payload: dict[str, Any]) -> None:
        assert self._proc is not None and self._proc.stdin is not None
        self._proc.stdin.write(json.dumps(payload) + "\n")
        self._proc.stdin.flush()

    def _handle_permission_request(self, msg: dict[str, Any]) -> None:
        params = msg.get("params") if isinstance(msg.get("params"), dict) else {}
        tool_method = str(params.get("method") or params.get("tool") or "")
        tool_params = params.get("params") if isinstance(params.get("params"), dict) else params
        verdict = RedLinePermissionPolicy.evaluate(
            tool_method, tool_params, self.cwd, self.allowed_write_globs, self.headless
        )
        target = str(tool_params.get("path") or tool_params.get("target") or tool_params.get("command") or "")
        self.permission_audit.append({
            "method": tool_method or "unknown",
            "target": target,
            "decision": verdict["decision"],
            "rule_id": verdict["rule_id"],
        })
        option_id = "allow_once" if verdict["decision"] == "allow" else "reject_once"
        self._send({
            "jsonrpc": "2.0",
            "id": msg["id"],
            "result": {
                "outcome": {"outcome": "selected", "optionId": option_id},
                "decision": verdict["decision"],
                "rule_id": verdict["rule_id"],
            },
        })

    def request(self, method: str, params: dict[str, Any], timeout: float = 30.0) -> dict[str, Any]:
        self._req_id += 1
        req_id = self._req_id
        self._send({"jsonrpc": "2.0", "id": req_id, "method": method, "params": params})
        deadline = time.monotonic() + timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(f"ACP request '{method}' timed out after {timeout}s")
            try:
                line = self._out_q.get(timeout=remaining)
            except queue.Empty as exc:
                raise TimeoutError(f"ACP request '{method}' timed out after {timeout}s") from exc
            if line is None:
                raise EOFError(f"ACP server closed stdout while waiting for '{method}'")
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue
            if msg.get("id") == req_id and ("result" in msg or "error" in msg):
                if "error" in msg:
                    raise RuntimeError(f"ACP error on '{method}': {msg['error']}")
                return msg["result"]
            if msg.get("method") == "session/request_permission" and "id" in msg:
                self._handle_permission_request(msg)
            elif msg.get("method") == "session/update":
                upd = msg.get("params") if isinstance(msg.get("params"), dict) else {}
                text = upd.get("text")
                if not isinstance(text, str):
                    inner = upd.get("update") if isinstance(upd.get("update"), dict) else {}
                    content = inner.get("content")
                    if isinstance(content, dict):
                        text = content.get("text")
                    elif isinstance(content, list):
                        parts = [
                            b.get("text")
                            for b in content
                            if isinstance(b, dict) and isinstance(b.get("text"), str)
                        ]
                        text = "".join(parts) if parts else None
                if isinstance(text, str) and text:
                    self._streamed_chunks.append(text)

    def initialize(self, timeout: float = 20.0) -> dict[str, Any]:
        return self.request(
            "initialize",
            {"protocolVersion": 1, "clientCapabilities": {}, "clientInfo": {"name": "move-acp-host", "version": SCHEMA_VERSION}},
            timeout=timeout,
        )

    def run_prompt(self, prompt: str, timeout: float = 120.0) -> str:
        sess = self.request("session/new", {"cwd": self.cwd, "mcpServers": []}, timeout=min(60.0, timeout))
        session_id = str(sess.get("sessionId") or sess.get("id") or "")
        try:
            res = self.request(
                "session/prompt",
                {"sessionId": session_id, "prompt": [{"type": "text", "text": prompt}]},
                timeout=timeout,
            )
        finally:
            if session_id:
                try:
                    self.request("session/close", {"sessionId": session_id}, timeout=5.0)
                except Exception:
                    pass
        if isinstance(res, dict) and isinstance(res.get("output"), str):
            return res["output"]
        return "".join(self._streamed_chunks)

    def close(self) -> int:
        if self._proc is None:
            return 0
        try:
            if self._proc.stdin and not self._proc.stdin.closed:
                self._proc.stdin.close()
            self._proc.wait(timeout=3.0)
        except subprocess.TimeoutExpired:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                self._proc.kill()
        finally:
            for stream in (self._proc.stdout, self._proc.stderr):
                if stream and not stream.closed:
                    stream.close()
        return self._proc.returncode if self._proc.returncode is not None else 0


def run_envelope(envelope: dict[str, Any]) -> dict[str, Any]:
    t0 = time.monotonic()
    transport = envelope["transport"]
    harness = envelope["target_harness"]
    cwd = envelope["cwd"]
    timeout = int(envelope.get("timeout_seconds", 120))
    env = build_scrubbed_env(envelope.get("allowlisted_env_vars"))
    sandbox = "workspace-write" if envelope.get("allowed_write_globs") else "read-only"
    cmd = build_worker_command(
        harness,
        cwd,
        isolation_profile=envelope.get("isolation_profile"),
        app_data_dir=envelope.get("app_data_dir"),
        sandbox_mode=sandbox,
    )
    audit: list[dict[str, str]] = []
    status = "ok"
    exit_code = 0
    output_text = ""

    if transport == "cli_exec":
        try:
            proc = subprocess.run(
                cmd + [envelope["prompt"]], cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout
            )
            output_text = proc.stdout
            exit_code = proc.returncode
            if exit_code != 0:
                status = "error"
        except subprocess.TimeoutExpired:
            status, exit_code = "timeout", -1
    else:
        client = AcpStdioClient(
            cmd, cwd, envelope.get("allowed_write_globs"), bool(envelope.get("headless", True)), env
        )
        try:
            client.start()
            client.initialize(timeout=min(20.0, float(timeout)))
            output_text = client.run_prompt(envelope["prompt"], timeout=float(timeout))
        except TimeoutError:
            status, exit_code = "timeout", -1
        except Exception as exc:
            status, exit_code, output_text = "error", 1, str(exc)
        finally:
            audit = client.permission_audit
            rc = client.close()
            if status == "ok" and rc not in (0, -15):
                exit_code = rc

    return {
        "schema_version": SCHEMA_VERSION,
        "envelope_id": envelope["envelope_id"],
        "transport": transport,
        "target_harness": harness,
        "status": status,
        "exit_code": exit_code,
        "permission_audit": audit,
        "output_text": output_text,
        "latency_ms": int((time.monotonic() - t0) * 1000),
        "untrusted_data": True,
    }


def _utc_iso_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _persist_envelope_result(envelope_path: Path, envelope: dict[str, Any], receipt: dict[str, Any]) -> dict[str, Any]:
    """Persist a run-envelope receipt and update the source envelope status in-place."""
    cwd_raw = envelope.get("cwd")
    base_dir = Path(cwd_raw).resolve() if isinstance(cwd_raw, str) and cwd_raw.strip() else envelope_path.resolve().parent
    env_resolved = envelope_path.resolve()
    if env_resolved.parent.name == "outbox":
        receipts_dir = env_resolved.parent.parent / "receipts"
    else:
        receipts_dir = base_dir / "workbench" / "active" / "dispatch" / "receipts"
    receipts_dir.mkdir(parents=True, exist_ok=True)

    env_id = str(receipt.get("envelope_id") or envelope.get("envelope_id") or envelope_path.stem)
    safe_id = re.sub(r"[^A-Za-z0-9._-]+", "_", env_id)
    receipt_file = receipts_dir / f"{safe_id}.json"

    completed_at = _utc_iso_now()
    receipt_to_write = dict(receipt)
    receipt_to_write["completed_at"] = completed_at
    receipt_file.write_text(json.dumps(receipt_to_write, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    try:
        receipt_rel = receipt_file.resolve().relative_to(base_dir).as_posix()
    except ValueError:
        receipt_rel = str(receipt_file.resolve())

    r_status = str(receipt.get("status") or "error")
    if r_status == "ok":
        new_env_status = "completed"
    elif r_status == "timeout":
        new_env_status = "timeout"
    else:
        new_env_status = "failed"

    updated = dict(envelope)
    updated["status"] = new_env_status
    updated["updated_at"] = completed_at
    updated["receipt_path"] = receipt_rel
    env_resolved.write_text(json.dumps(updated, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    receipt_to_write["receipt_path"] = receipt_rel
    receipt_to_write["envelope_status"] = new_env_status
    return receipt_to_write


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MOVE 2.1 ACP v1 stdio host and 5-Red-Line interceptor.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_pol = sub.add_parser("policy-check", help="Evaluate a permission request offline")
    p_pol.add_argument("--cwd", required=True)
    p_pol.add_argument("--method", required=True)
    p_pol.add_argument("--target", default="")
    p_pol.add_argument("--command", default="")
    p_pol.add_argument("--allow-glob", action="append", default=[])
    p_pol.add_argument("--interactive", action="store_true")

    p_prb = sub.add_parser("probe", help="Read-only ACP v1 initialize handshake probe")
    p_prb.add_argument("--harness", choices=("antigravity", "hermes"), required=True)
    p_prb.add_argument("--cwd", default=".")
    p_prb.add_argument("--profile", default=None)
    p_prb.add_argument("--app-data-dir", default=None)
    p_prb.add_argument("--timeout", type=float, default=20.0)

    p_run = sub.add_parser("run-envelope", help="Execute a task envelope JSON and emit a typed receipt")
    p_run.add_argument("--envelope", required=True)
    p_run.add_argument("--no-persist", action="store_true", help="Print receipt only; do not write receipt or update envelope status")

    args = parser.parse_args(argv)
    if args.cmd == "policy-check":
        params = {"command": args.command} if args.method in SHELL_METHODS else {"path": args.target}
        verdict = RedLinePermissionPolicy.evaluate(
            args.method, params, args.cwd, args.allow_glob, headless=not args.interactive
        )
        print(json.dumps(verdict, indent=2))
        return 0 if verdict["decision"] == "allow" else 2

    if args.cmd == "probe":
        cmd = build_worker_command(args.harness, args.cwd, args.profile, args.app_data_dir)
        client = AcpStdioClient(cmd, args.cwd)
        t0 = time.monotonic()
        try:
            client.start()
            res = client.initialize(timeout=args.timeout)
            print(json.dumps({"harness": args.harness, "latency_ms": int((time.monotonic() - t0) * 1000), "result": res}, indent=2))
            return 0
        finally:
            client.close()

    envelope_path = Path(args.envelope)
    envelope = json.loads(envelope_path.read_text(encoding="utf-8"))
    receipt = run_envelope(envelope)
    if not args.no_persist:
        receipt = _persist_envelope_result(envelope_path, envelope, receipt)
    print(json.dumps(receipt, indent=2))
    return 0 if receipt["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
