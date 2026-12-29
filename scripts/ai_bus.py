#!/usr/bin/env python3
"""Deterministic CLI for MOVE 2.0 Async AI Bus & Universal Intake Port.

Supports pluggable transport (GDriveTransport via verified `gdrive` CLI flags and
LocalTransport for local directories / offline runs / unit tests), split
tier-0-public and tier-1-personal-private lanes bound via ${VAR_NAME} env vars,
one-way Charter/Digest projection, immutable envelopes with sidecar claims, and
zero-trust deterministic intake vetting into <workspace>/workbench/inbox/ai-bus/.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Protocol

import yaml

_YAML_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def _yaml_load(text: str) -> Any:
    return yaml.load(text, Loader=_YAML_LOADER)


_VALIDATOR_CACHE: dict[Path, Any] = {}


def _get_validator(schema_path: Path) -> Any:
    import jsonschema

    cached = _VALIDATOR_CACHE.get(schema_path)
    if cached is not None:
        return cached
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    cls = jsonschema.validators.validator_for(schema)
    cls.check_schema(schema)
    validator = cls(schema)
    _VALIDATOR_CACHE[schema_path] = validator
    return validator


SCRIPT_DIR = Path(__file__).resolve().parent

REPO_ROOT = SCRIPT_DIR.parent
ENVELOPE_SCHEMA_PATH = REPO_ROOT / "config" / "schema" / "ai-bus-envelope.schema.json"
STAMP_SCHEMA_PATH = REPO_ROOT / "config" / "schema" / "ai-bus-stamp.schema.json"
BUS_AGENTS_PATH = REPO_ROOT / "docs" / "ai-bus" / "BUS_AGENTS.md"

MAX_DIGEST_BYTES = 65_536
DEFAULT_MAX_INTAKE_BYTES = 5_242_880
GOOGLE_DOC_MIME = "application/vnd.google-apps.document"
GOOGLE_FOLDER_MIME = "application/vnd.google-apps.folder"
BLOCKED_EXTENSIONS = {
    ".exe", ".dll", ".bat", ".cmd", ".ps1", ".vbs", ".msi", ".scr", ".com", ".sh",
}
PROHIBITED_AUTO_TARGETS = ["profile/", "continuity/", "governance/"]

PLACEHOLDER_RE = re.compile(r"^\$\{([A-Z0-9_]+)\}$")
RATE_LIMIT_RE = re.compile(r"rateLimitExceeded|RATE_LIMIT_EXCEEDED|Too Many Requests", re.IGNORECASE)

_REPO_SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9\-_]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"gho_[A-Za-z0-9]{20,}"),
    re.compile(r"ghs_[A-Za-z0-9]{20,}"),
    re.compile(r"ghr_[A-Za-z0-9]{20,}"),
    re.compile(r"https://[^@\s]+@github\.com"),
    re.compile(r"AIza[0-9A-Za-z\-_]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9\-]{10,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
]

EXTENDED_SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("REPO_SECRET_PATTERN", pat) for pat in _REPO_SECRET_PATTERNS
] + [
    ("GCP_BILLING_ID", re.compile(r"\b[0-9A-F]{6}-[0-9A-F]{6}-[0-9A-F]{6}\b")),
    ("GENERIC_TOKEN_ASSIGN", re.compile(r"(?i)\b(?:bearer|api[_-]?key|secret[_-]?key|access[_-]?token)\b\s*[:=]\s*[\"']?[A-Za-z0-9\-_.]{16,}")),
    ("CLOUDFLARE_TUNNEL_TOKEN", re.compile(r"eyJhIjoi[A-Za-z0-9_-]{20,}")),
]

TIER1_OUTBOUND_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("TIER1_PRIVACY_DECLARATION", re.compile(r"privacy_tier\s*:\s*[\"']?tier-1-(?:personal|org)-private", re.IGNORECASE)),
    ("TIER2_PRIVACY_DECLARATION", re.compile(r"privacy_tier\s*:\s*[\"']?tier-2-secrets", re.IGNORECASE)),
    ("LOCAL_USER_REPO_PATH", re.compile(r"[A-Za-z]:[/\\]src[/\\]users[/\\][a-z0-9][a-z0-9-]*", re.IGNORECASE)),
]


@dataclass
class RemoteItem:
    id: str
    name: str
    mime_type: str
    modified_time: str
    size: int


class BusTransport(Protocol):
    mode: str

    def list_folder(self, folder_ref: str) -> list[RemoteItem]: ...
    def ensure_subfolder(self, parent_ref: str, name: str) -> str: ...
    def upload_or_update(self, local_path: Path, parent_ref: str, remote_name: str) -> str: ...
    def download_file(self, item: RemoteItem, dest_path: Path) -> Path: ...


class GDriveTransport:
    """Google Drive transport backed strictly by verified `gdrive` CLI flags."""

    mode = "gdrive"

    def __init__(
        self,
        gdrive_bin: str = "gdrive",
        max_retries: int = 3,
        quota_project_id: str | None = None,
    ) -> None:
        self.gdrive_bin = gdrive_bin
        self.max_retries = max_retries
        self.quota_project_id = (
            quota_project_id
            if quota_project_id is not None
            else (os.environ.get("MOVE_GDRIVE_QUOTA_PROJECT_ID") or None)
        )

    def _run(self, args: list[str]) -> str:
        resolved_bin = shutil.which(self.gdrive_bin) or self.gdrive_bin
        cmd = [resolved_bin] + args
        if self.quota_project_id and "--quota_project_id" not in cmd:
            cmd.extend(["--quota_project_id", self.quota_project_id])
        last_err = ""
        for attempt in range(self.max_retries):
            res = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=False,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if res.returncode == 0:
                return res.stdout
            combined = f"{res.stderr}\n{res.stdout}".strip()
            last_err = combined
            if RATE_LIMIT_RE.search(combined) and attempt + 1 < self.max_retries:
                time.sleep(2 ** (attempt + 1))
                continue
            break
        raise RuntimeError(f"gdrive command failed ({' '.join(cmd)}): {last_err}")

    def _parse_id_or_refetch(
        self,
        raw: str,
        parent_ref: str,
        name: str,
        expect_folder: bool,
    ) -> str:
        text = raw.strip()
        if text:
            try:
                data = json.loads(text)
                if isinstance(data, dict) and data.get("id"):
                    return str(data["id"])
            except json.JSONDecodeError:
                pass
            match = re.search(r"(?:\bid[:=\s]+|\()([A-Za-z0-9_-]{15,})", text, re.IGNORECASE)
            if match:
                return match.group(1)

        for item in self.list_folder(parent_ref):
            is_folder = item.mime_type == GOOGLE_FOLDER_MIME
            if is_folder == expect_folder and item.name == name:
                return item.id
        raise RuntimeError(f"Unable to resolve Drive ID for '{name}' under '{parent_ref}' from output: {text}")

    def list_folder(self, folder_ref: str) -> list[RemoteItem]:
        raw = self._run(["readonly", "ls", folder_ref, "--json"])
        entries = json.loads(raw) if raw.strip() else []
        items: list[RemoteItem] = []
        for entry in entries:
            items.append(
                RemoteItem(
                    id=str(entry["id"]),
                    name=str(entry["name"]),
                    mime_type=str(entry.get("mimeType") or ""),
                    modified_time=str(entry.get("modifiedTime") or ""),
                    size=int(entry.get("size") or 0),
                )
            )
        return sorted(items, key=lambda x: (x.name.lower(), x.id))

    def ensure_subfolder(self, parent_ref: str, name: str) -> str:
        for item in self.list_folder(parent_ref):
            if item.mime_type == GOOGLE_FOLDER_MIME and item.name == name:
                return item.id
        raw = self._run(["mutate", "mkdir", name, "--parent", parent_ref, "--json"])
        return self._parse_id_or_refetch(raw, parent_ref, name, expect_folder=True)

    def upload_or_update(self, local_path: Path, parent_ref: str, remote_name: str) -> str:
        for item in self.list_folder(parent_ref):
            if item.mime_type != GOOGLE_FOLDER_MIME and item.name == remote_name:
                raw = self._run(["mutate", "update", item.id, str(local_path), "--json"])
                if not raw.strip():
                    return item.id
                return self._parse_id_or_refetch(raw, parent_ref, remote_name, expect_folder=False)

        with tempfile.TemporaryDirectory() as tmpdir:
            staged = Path(tmpdir) / remote_name
            shutil.copy2(local_path, staged)
            raw = self._run(["mutate", "upload", str(staged), "--parent", parent_ref, "--json"])
            return self._parse_id_or_refetch(raw, parent_ref, remote_name, expect_folder=False)

    def download_file(self, item: RemoteItem, dest_path: Path) -> Path:
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        if item.mime_type == GOOGLE_DOC_MIME:
            target = dest_path if dest_path.suffix.lower() == ".md" else dest_path.with_name(f"{dest_path.name}.md")
            self._run(["readonly", "export", item.id, str(target), "--format", "md"])
            return target
        self._run(["readonly", "download", item.id, "--out", str(dest_path)])
        return dest_path


class LocalTransport:
    """Filesystem transport for unit tests, offline workflows, and mounted local dirs."""

    mode = "local"

    def list_folder(self, folder_ref: str) -> list[RemoteItem]:
        base = Path(folder_ref)
        if not base.is_dir():
            return []
        items: list[RemoteItem] = []
        for entry in sorted(base.iterdir(), key=lambda p: p.name.lower()):
            st = entry.stat()
            mtime = datetime.fromtimestamp(st.st_mtime, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
            is_dir = entry.is_dir()
            items.append(
                RemoteItem(
                    id=str(entry.resolve()),
                    name=entry.name,
                    mime_type=GOOGLE_FOLDER_MIME if is_dir else "text/markdown",
                    modified_time=mtime,
                    size=0 if is_dir else int(st.st_size),
                )
            )
        return items

    def ensure_subfolder(self, parent_ref: str, name: str) -> str:
        sub = Path(parent_ref) / name
        sub.mkdir(parents=True, exist_ok=True)
        return str(sub.resolve())

    def upload_or_update(self, local_path: Path, parent_ref: str, remote_name: str) -> str:
        parent = Path(parent_ref)
        parent.mkdir(parents=True, exist_ok=True)
        target = parent / remote_name
        shutil.copy2(local_path, target)
        return str(target.resolve())

    def download_file(self, item: RemoteItem, dest_path: Path) -> Path:
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(Path(item.id), dest_path)
        return dest_path


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso_utc(ts: str) -> datetime:
    if ts.endswith("Z"):
        ts = ts[:-1] + "+00:00"
    dt = datetime.fromisoformat(ts)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def slugify(text: str, max_len: int = 40) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if not cleaned:
        cleaned = "task"
    return cleaned[:max_len].strip("-") or "task"


def sanitize_remote_filename(name: str) -> str:
    """Flatten untrusted remote Drive filenames to a single safe basename."""
    cleaned = name.replace("\\", "_").replace("/", "_")
    cleaned = re.sub(r"^[A-Za-z]:", "", cleaned)
    cleaned = cleaned.replace("..", "_")
    cleaned = re.sub(r"[\x00-\x1f<>:\"|?*]", "_", cleaned)
    cleaned = re.sub(r"_+", "_", cleaned).strip(" ._")
    return cleaned or "unnamed-drop"


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def atomic_write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp")
    tmp.write_text(content, encoding="utf-8")
    os.replace(tmp, path)


def parse_env_file(env_path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not env_path.is_file():
        return values
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
            val = val[1:-1]
        if key:
            values[key] = val
    return values


def resolve_placeholder(raw_value: str | None, env_map: dict[str, str]) -> str | None:
    if not raw_value:
        return None
    match = PLACEHOLDER_RE.match(raw_value.strip())
    if not match:
        return raw_value.strip() or None
    var_name = match.group(1)
    return os.environ.get(var_name) or env_map.get(var_name) or None


def resolve_runtime_context(args: argparse.Namespace) -> dict[str, Any]:
    root = Path(getattr(args, "root", None) or REPO_ROOT).resolve()
    descriptor_path = Path(args.workspace_descriptor).resolve() if getattr(args, "workspace_descriptor", None) else None
    descriptor: dict[str, Any] = {}
    if descriptor_path:
        if not descriptor_path.is_file():
            raise ValueError(f"Workspace descriptor not found: {descriptor_path}")
        loaded = _yaml_load(descriptor_path.read_text(encoding="utf-8"))
        if not isinstance(loaded, dict):
            raise ValueError(f"Workspace descriptor must be a YAML mapping: {descriptor_path}")
        descriptor = loaded

    env_map: dict[str, str] = {}
    secret_env_ref = descriptor.get("secret_env_path") or "${MOVE_PERSONAL_ENV_PATH}"
    resolved_env_path = resolve_placeholder(str(secret_env_ref), {})
    if resolved_env_path:
        env_map = parse_env_file(Path(resolved_env_path))

    ai_bus_cfg = descriptor.get("ai_bus", {}) if isinstance(descriptor.get("ai_bus"), dict) else {}

    cli_tier0 = getattr(args, "tier0_ref", None)
    cli_tier1 = getattr(args, "tier1_ref", None)

    tier0_drive_id = resolve_placeholder(ai_bus_cfg.get("tier0_bus_folder") or "${MOVE_AI_BUS_TIER0_FOLDER_ID}", env_map)
    tier0_local_dir = resolve_placeholder(ai_bus_cfg.get("tier0_local_dir") or "${MOVE_AI_BUS_TIER0_LOCAL_DIR}", env_map)

    tier1_drive_id = resolve_placeholder(
        ai_bus_cfg.get("tier1_intake_folder") or "${MOVE_PERSONAL_GDRIVE_TIER1_INTAKE_FOLDER_ID}", env_map
    )
    tier1_local_dir = resolve_placeholder(
        ai_bus_cfg.get("tier1_local_dir") or "${MOVE_PERSONAL_GDRIVE_TIER1_INTAKE_LOCAL_DIR}", env_map
    )

    requested_transport = getattr(args, "transport", "auto") or "auto"
    transport: BusTransport | None = None
    tier0_ref: str | None = None
    tier1_ref: str | None = None

    def _is_local_dir(ref: str | None) -> bool:
        return bool(ref and Path(ref).is_dir())

    quota_project_id = resolve_placeholder("${MOVE_GDRIVE_QUOTA_PROJECT_ID}", env_map)
    gdrive_bin = resolve_placeholder("${MOVE_GDRIVE_BIN}", env_map) or "gdrive"
    has_gdrive_bin = bool(shutil.which(gdrive_bin) or Path(gdrive_bin).is_file())

    if requested_transport == "local":
        tier0_ref = cli_tier0 or tier0_local_dir
        tier1_ref = cli_tier1 or tier1_local_dir
        if tier0_ref or tier1_ref:
            transport = LocalTransport()
    elif requested_transport == "gdrive":
        tier0_ref = cli_tier0 or tier0_drive_id
        tier1_ref = cli_tier1 or tier1_drive_id
        if (tier0_ref or tier1_ref) and has_gdrive_bin:
            transport = GDriveTransport(gdrive_bin=gdrive_bin, quota_project_id=quota_project_id)
    else:  # auto
        if _is_local_dir(cli_tier0) or _is_local_dir(tier0_local_dir) or _is_local_dir(cli_tier1) or _is_local_dir(tier1_local_dir):
            transport = LocalTransport()
            tier0_ref = cli_tier0 or tier0_local_dir
            tier1_ref = cli_tier1 or tier1_local_dir
        else:
            tier0_ref = cli_tier0 or tier0_drive_id
            tier1_ref = cli_tier1 or tier1_drive_id
            if (tier0_ref or tier1_ref) and has_gdrive_bin:
                transport = GDriveTransport(gdrive_bin=gdrive_bin, quota_project_id=quota_project_id)

    cli_staging = getattr(args, "staging_root", None)
    requested_lane = getattr(args, "lane", "all") or "all"
    workspace_id = str(descriptor.get("workspace_id") or "")
    requires_isolated_staging = bool(
        (descriptor_path and workspace_id != "move-common")
        or requested_lane == "tier1"
        or (bool(tier1_ref) and workspace_id in ("", "move-common") and requested_lane == "all")
    )
    if cli_staging:
        staging_root = Path(cli_staging).resolve()
    elif descriptor.get("external_repo_path") and ai_bus_cfg.get("staging_inbox_path"):
        repo_path = Path(str(descriptor["external_repo_path"])).resolve()
        if not repo_path.is_dir():
            raise ValueError(f"External workspace root does not exist: {repo_path}")
        staging_root = (repo_path / str(ai_bus_cfg["staging_inbox_path"])).resolve()
        if not staging_root.is_relative_to(repo_path):
            raise ValueError(f"staging_inbox_path escapes external_repo_path: {ai_bus_cfg['staging_inbox_path']}")
        if workspace_id != "move-common" and staging_root.is_relative_to(root):
            raise ValueError(
                f"Refusing to stage non-Common workspace '{workspace_id}' inside MOVE Common: {staging_root}"
            )
    elif requires_isolated_staging:
        raise ValueError(
            "Missing staging destination for private/non-Common workspace. "
            "Configure external_repo_path and ai_bus.staging_inbox_path or pass --staging-root. "
            "Refusing to fall back to MOVE Common."
        )
    else:
        staging_root = (root / "workbench" / "inbox" / "ai-bus").resolve()

    return {
        "root": root,
        "descriptor_path": descriptor_path,
        "descriptor": descriptor,
        "transport": transport,
        "tier0_ref": tier0_ref,
        "tier1_ref": tier1_ref,
        "staging_root": staging_root,
    }


def scan_secrets(text: str) -> list[str]:
    hits: list[str] = []
    for name, pat in EXTENDED_SECRET_PATTERNS:
        if pat.search(text):
            hits.append(name)
    return hits


def scan_tier0_outbound(text: str) -> list[str]:
    violations = [f"SECRET_DETECTED:{name}" for name in scan_secrets(text)]
    for name, pat in TIER1_OUTBOUND_PATTERNS:
        if pat.search(text):
            violations.append(f"TIER0_LEAK:{name}")
    return violations


def parse_markdown_frontmatter(text: str) -> tuple[dict[str, Any] | None, str | None]:
    if not text.startswith("---"):
        return None, None
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None, "Malformed YAML frontmatter"
    try:
        loaded = _yaml_load(parts[1])
    except Exception as exc:
        return None, f"YAML frontmatter parse error: {exc}"
    if not isinstance(loaded, dict):
        return None, "YAML frontmatter must be a mapping"
    return loaded, None


def build_core_digest(root: Path) -> str:
    manifest_path = root / "manifest.yaml"
    manifest = _yaml_load(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else {}
    reg_path = root / "capabilities" / "registry.yaml"
    reg = _yaml_load(reg_path.read_text(encoding="utf-8")) if reg_path.is_file() else {}
    caps = [c for c in reg.get("capabilities", []) if isinstance(c, dict) and c.get("status") == "active"]

    lines = [
        "---",
        f"generated_utc: \"{utc_now_iso()}\"",
        "privacy_tier: \"tier-0-public\"",
        f"move_version: \"{manifest.get('move_version', '2.0.0-alpha.1')}\"",
        "---",
        "",
        "# MOVE 2.0 Core Digest (Tier-0 Public)",
        "",
        "## Constitutional Guardrails",
        "- Strictly `tier-0-public` context only; zero private workspace dumps or secrets.",
        "- Harness-owned model routing (Privacy-First Compute Routing); `config/routing.yaml` prohibited.",
        "- Zero-trust intake (Untrusted External Input Rule): all dropped deliverables require human approval before promotion (Human Gate Approval Authority).",
        "",
        f"## Active Capabilities ({len(caps)})",
    ]
    for cap in caps:
        lines.append(f"- `{cap.get('id')}` (`{cap.get('name')}`): `{cap.get('path')}`")
    content = "\n".join(lines).rstrip() + "\n"
    if len(content.encode("utf-8")) > MAX_DIGEST_BYTES:
        raise ValueError("MOVE_CORE_DIGEST.md exceeded 64 KB limit")
    return content


def build_mission_control_summary(root: Path) -> str:
    import compile_mission_control

    snapshot = compile_mission_control.build_snapshot(root)
    board_md = compile_mission_control.render_board_md(snapshot)
    header = (
        "---\n"
        f"generated_utc: \"{utc_now_iso()}\"\n"
        "privacy_tier: \"tier-0-public\"\n"
        f"anchored_sha: \"{snapshot.get('anchored_sha', '0000000')}\"\n"
        f"projection_hash: \"{snapshot.get('projection_hash', '')}\"\n"
        "---\n\n"
    )
    content = header + board_md
    if len(content.encode("utf-8")) > MAX_DIGEST_BYTES:
        content = content.encode("utf-8")[: MAX_DIGEST_BYTES - 64].decode("utf-8", errors="ignore") + "\n\n_(truncated to 64 KB cap)_\n"
    return content


def build_outbox_index(transport: BusTransport, outbox_ref: str) -> str:
    items = transport.list_folder(outbox_ref)
    envelopes = [i for i in items if i.name.startswith("ENV-") and i.name.endswith(".md")]
    claims_by_env: dict[str, dict[str, Any]] = {}

    with tempfile.TemporaryDirectory() as tmpdir:
        for item in items:
            if item.name.endswith(".claim.yaml"):
                local_claim = transport.download_file(item, Path(tmpdir) / item.name)
                try:
                    data = _yaml_load(local_claim.read_text(encoding="utf-8"))
                    if isinstance(data, dict) and data.get("envelope_id"):
                        claims_by_env[str(data["envelope_id"])] = data
                except Exception:
                    continue

    now_dt = datetime.now(timezone.utc)
    lines = [
        "# MOVE AI Bus — 02_Outbox Index (Read-Only Derived View)",
        "",
        f"- **Updated UTC:** `{utc_now_iso()}`",
        f"- **Envelope Count:** `{len(envelopes)}`",
        "",
        "| Envelope | Claim Status | Claimed By | Expires UTC |",
        "| :--- | :--- | :--- | :--- |",
    ]
    if not envelopes:
        lines.append("| _Empty_ | - | - | - |")
    else:
        for env_item in envelopes:
            env_id = env_item.name[:-3]
            claim = claims_by_env.get(env_id)
            if not claim:
                lines.append(f"| `{env_id}` | `open` | - | - |")
            else:
                try:
                    claimed_at = parse_iso_utc(str(claim["claimed_at"]))
                    exp = claimed_at + timedelta(minutes=int(claim["ttl_minutes"]))
                    status = "claimed" if exp > now_dt else "claim_expired"
                    exp_str = exp.strftime("%Y-%m-%dT%H:%M:%SZ")
                except Exception:
                    status = "claim_invalid"
                    exp_str = "-"
                lines.append(f"| `{env_id}` | `{status}` | `{claim.get('claimed_by', '-')}` | `{exp_str}` |")
    return "\n".join(lines).rstrip() + "\n"


def ensure_tier0_structure(transport: BusTransport, tier0_ref: str) -> dict[str, str]:
    return {
        "digests": transport.ensure_subfolder(tier0_ref, "01_Digests"),
        "outbox": transport.ensure_subfolder(tier0_ref, "02_Outbox"),
        "inbox": transport.ensure_subfolder(tier0_ref, "03_Inbox"),
    }


def run_project(
    root: Path,
    transport: BusTransport,
    tier0_ref: str,
    dry_run: bool = False,
) -> dict[str, Any]:
    if not BUS_AGENTS_PATH.is_file():
        raise FileNotFoundError(f"Missing canonical charter: {BUS_AGENTS_PATH}")

    bus_agents_text = BUS_AGENTS_PATH.read_text(encoding="utf-8")
    core_digest_text = build_core_digest(root)
    mc_summary_text = build_mission_control_summary(root)

    for label, text in (
        ("BUS_AGENTS.md", bus_agents_text),
        ("MOVE_CORE_DIGEST.md", core_digest_text),
        ("MISSION_CONTROL_SUMMARY.md", mc_summary_text),
    ):
        violations = scan_tier0_outbound(text)
        if violations:
            raise ValueError(f"Pre-upload Tier-0 gate blocked {label}: {', '.join(violations)}")

    if dry_run:
        return {
            "status": "dry_run",
            "projected": ["AGENTS.md", "01_Digests/MOVE_CORE_DIGEST.md", "01_Digests/MISSION_CONTROL_SUMMARY.md", "02_Outbox/_INDEX.md"],
        }

    folders = ensure_tier0_structure(transport, tier0_ref)
    outbox_index_text = build_outbox_index(transport, folders["outbox"])
    idx_violations = scan_tier0_outbound(outbox_index_text)
    if idx_violations:
        raise ValueError(f"Pre-upload Tier-0 gate blocked _INDEX.md: {', '.join(idx_violations)}")

    with tempfile.TemporaryDirectory() as tmpdir:
        tdir = Path(tmpdir)
        agents_tmp = tdir / "AGENTS.md"
        agents_tmp.write_text(bus_agents_text, encoding="utf-8")
        digest_tmp = tdir / "MOVE_CORE_DIGEST.md"
        digest_tmp.write_text(core_digest_text, encoding="utf-8")
        mc_tmp = tdir / "MISSION_CONTROL_SUMMARY.md"
        mc_tmp.write_text(mc_summary_text, encoding="utf-8")
        idx_tmp = tdir / "_INDEX.md"
        idx_tmp.write_text(outbox_index_text, encoding="utf-8")

        transport.upload_or_update(agents_tmp, tier0_ref, "AGENTS.md")
        transport.upload_or_update(digest_tmp, folders["digests"], "MOVE_CORE_DIGEST.md")
        transport.upload_or_update(mc_tmp, folders["digests"], "MISSION_CONTROL_SUMMARY.md")
        transport.upload_or_update(idx_tmp, folders["outbox"], "_INDEX.md")

    return {
        "status": "projected",
        "folders": folders,
        "projected": ["AGENTS.md", "01_Digests/MOVE_CORE_DIGEST.md", "01_Digests/MISSION_CONTROL_SUMMARY.md", "02_Outbox/_INDEX.md"],
    }


def cmd_init(args: argparse.Namespace) -> int:
    ctx = resolve_runtime_context(args)
    if not ctx["transport"] or not ctx["tier0_ref"]:
        print("ERROR: Tier-0 bus transport/reference is not configured.", file=sys.stderr)
        return 2
    try:
        res = run_project(ctx["root"], ctx["transport"], ctx["tier0_ref"], dry_run=args.dry_run)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(res, indent=2))
    return 0


def cmd_project(args: argparse.Namespace) -> int:
    return cmd_init(args)


def cmd_dispatch(args: argparse.Namespace) -> int:
    ctx = resolve_runtime_context(args)
    if not ctx["transport"] or not ctx["tier0_ref"]:
        print("ERROR: Tier-0 bus transport/reference is not configured.", file=sys.stderr)
        return 2

    prompt_text = args.prompt
    if args.prompt_file:
        pfile = Path(args.prompt_file)
        if not pfile.is_file():
            print(f"ERROR: --prompt-file not found: {pfile}", file=sys.stderr)
            return 2
        prompt_text = pfile.read_text(encoding="utf-8")
    if not prompt_text or not prompt_text.strip():
        print("ERROR: --prompt or --prompt-file must be non-empty.", file=sys.stderr)
        return 2

    combined_outbound = f"{args.title}\n{args.objective}\n{prompt_text}"
    violations = scan_tier0_outbound(combined_outbound)
    if violations:
        print(f"ERROR: Outbound Tier-0 gate blocked dispatch: {', '.join(violations)}", file=sys.stderr)
        return 1

    now_dt = datetime.now(timezone.utc)
    created_at = now_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    date_tag = now_dt.strftime("%Y%m%d")
    base_id = f"ENV-{date_tag}-{slugify(args.title)}"

    transport: BusTransport = ctx["transport"]
    tier0_ref: str = ctx["tier0_ref"]
    envelope_id = base_id

    if not args.dry_run:
        folders = ensure_tier0_structure(transport, tier0_ref)
        existing_names = {i.name for i in transport.list_folder(folders["outbox"])}
        suffix = 2
        while f"{envelope_id}.md" in existing_names:
            envelope_id = f"{base_id}-{suffix}"
            suffix += 1
    else:
        folders = {"outbox": ""}

    envelope_meta: dict[str, Any] = {
        "schema_version": "1.0",
        "kind": "ai_bus_envelope",
        "envelope_id": envelope_id,
        "created_at": created_at,
        "privacy_tier": "tier-0-public",
        "target_role": args.target_role,
        "target_participant": args.target_participant,
        "title": args.title,
        "objective": args.objective,
        "expected_return_format": args.expected_return_format,
        "max_return_bytes": int(args.max_return_bytes),
        "status": "open",
        "item_id": args.item_id,
        "outbox_message_id": args.outbox_message_id,
        "digest_refs": ["01_Digests/MOVE_CORE_DIGEST.md", "01_Digests/MISSION_CONTROL_SUMMARY.md"],
        "due_by": None,
    }
    _get_validator(ENVELOPE_SCHEMA_PATH).validate(envelope_meta)

    frontmatter_yaml = yaml.safe_dump(envelope_meta, sort_keys=False).strip()
    stamp_snippet = yaml.safe_dump(
        {
            "ai_bus_stamp": {
                "schema_version": "1.0",
                "kind": "ai_bus_stamp",
                "producer": "<your-ai-tool-name>",
                "created_at": created_at,
                "privacy_tier": "tier-0-public",
                "intake_kind": "envelope_return",
                "envelope_id": envelope_id,
                "item_id": args.item_id,
                "summary": "<1-line summary of deliverable>",
            }
        },
        sort_keys=False,
    ).strip()

    envelope_md = (
        f"---\n{frontmatter_yaml}\n---\n\n"
        f"# {args.title} (`{envelope_id}`)\n\n"
        f"## Objective\n{args.objective}\n\n"
        f"## Prompt / Task\n{prompt_text.strip()}\n\n"
        f"## Context Digests\n- `01_Digests/MOVE_CORE_DIGEST.md`\n- `01_Digests/MISSION_CONTROL_SUMMARY.md`\n\n"
        f"## Privacy Guardrails (`tier-0-public` Only)\n"
        f"- Do not include private workspace details, personal data, or credentials.\n\n"
        f"## Return Stamp Block (Include at Top of Returned `.md` or as `<file>.stamp.yaml`)\n"
        f"```yaml\n---\n{stamp_snippet}\n---\n```\n"
    )

    if not args.dry_run:
        with tempfile.TemporaryDirectory() as tmpdir:
            env_path = Path(tmpdir) / f"{envelope_id}.md"
            env_path.write_text(envelope_md, encoding="utf-8")
            transport.upload_or_update(env_path, folders["outbox"], f"{envelope_id}.md")

            idx_text = build_outbox_index(transport, folders["outbox"])
            idx_path = Path(tmpdir) / "_INDEX.md"
            idx_path.write_text(idx_text, encoding="utf-8")
            transport.upload_or_update(idx_path, folders["outbox"], "_INDEX.md")

    if args.print_paste_bundle:
        print("=== MOVE AI BUS PASTE BUNDLE (tier-0-public) ===")
        print(envelope_md)
    else:
        print(json.dumps({"status": "dry_run" if args.dry_run else "dispatched", "envelope_id": envelope_id}, indent=2))
    return 0


def cmd_claim(args: argparse.Namespace) -> int:
    ctx = resolve_runtime_context(args)
    if not ctx["transport"] or not ctx["tier0_ref"]:
        print("ERROR: Tier-0 bus transport/reference is not configured.", file=sys.stderr)
        return 2

    transport: BusTransport = ctx["transport"]
    tier0_ref: str = ctx["tier0_ref"]
    if args.dry_run:
        outbox_entry = next(
            (i for i in transport.list_folder(tier0_ref) if i.mime_type == GOOGLE_FOLDER_MIME and i.name == "02_Outbox"),
            None,
        )
        if not outbox_entry:
            print("ERROR: 02_Outbox not found in Tier-0 bus.", file=sys.stderr)
            return 1
        outbox_ref = outbox_entry.id
    else:
        outbox_ref = ensure_tier0_structure(transport, tier0_ref)["outbox"]
    outbox_items = transport.list_folder(outbox_ref)

    env_filename = f"{args.envelope_id}.md"
    if not any(i.name == env_filename for i in outbox_items):
        print(f"ERROR: Envelope not found in 02_Outbox: {env_filename}", file=sys.stderr)
        return 1

    claim_filename = f"{args.envelope_id}.claim.yaml"
    existing_claim = next((i for i in outbox_items if i.name == claim_filename), None)
    now_dt = datetime.now(timezone.utc)

    if existing_claim and not args.force:
        with tempfile.TemporaryDirectory() as tmpdir:
            local_claim = transport.download_file(existing_claim, Path(tmpdir) / claim_filename)
            prev = _yaml_load(local_claim.read_text(encoding="utf-8"))
            if isinstance(prev, dict) and prev.get("claimed_at") and prev.get("ttl_minutes"):
                try:
                    exp = parse_iso_utc(str(prev["claimed_at"])) + timedelta(minutes=int(prev["ttl_minutes"]))
                    if exp > now_dt:
                        print(
                            f"ERROR: Envelope '{args.envelope_id}' already has active claim by '{prev.get('claimed_by')}' until {exp.strftime('%Y-%m-%dT%H:%M:%SZ')}. Use --force to override.",
                            file=sys.stderr,
                        )
                        return 1
                except Exception:
                    pass

    claim_data: dict[str, Any] = {
        "schema_version": "1.0",
        "kind": "ai_bus_claim",
        "envelope_id": args.envelope_id,
        "claimed_by": args.claimed_by,
        "claimed_at": now_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ttl_minutes": int(args.ttl_minutes),
    }
    if args.note:
        claim_data["note"] = args.note

    _get_validator(ENVELOPE_SCHEMA_PATH).validate(claim_data)

    if not args.dry_run:
        with tempfile.TemporaryDirectory() as tmpdir:
            cpath = Path(tmpdir) / claim_filename
            cpath.write_text(yaml.safe_dump(claim_data, sort_keys=False), encoding="utf-8")
            transport.upload_or_update(cpath, outbox_ref, claim_filename)

            idx_text = build_outbox_index(transport, outbox_ref)
            idx_path = Path(tmpdir) / "_INDEX.md"
            idx_path.write_text(idx_text, encoding="utf-8")
            transport.upload_or_update(idx_path, outbox_ref, "_INDEX.md")

    print(json.dumps({"status": "dry_run" if args.dry_run else "claimed", "envelope_id": args.envelope_id, "claimed_by": args.claimed_by}, indent=2))
    return 0


def load_intake_state(staging_root: Path) -> dict[str, Any]:
    state_path = staging_root / ".intake-state.json"
    if not state_path.is_file():
        return {"schema_version": "1.0", "processed": {}, "content_index": {}}
    try:
        data = load_json(state_path)
        if isinstance(data, dict) and isinstance(data.get("processed"), dict):
            if "content_index" not in data or not isinstance(data["content_index"], dict):
                data["content_index"] = {}
            return data
    except Exception:
        pass
    return {"schema_version": "1.0", "processed": {}, "content_index": {}}


def save_intake_state(staging_root: Path, state: dict[str, Any]) -> None:
    atomic_write_text(staging_root / ".intake-state.json", json.dumps(state, indent=2) + "\n")


def partition_inbox_items(items: list[RemoteItem]) -> tuple[list[RemoteItem], dict[str, RemoteItem]]:
    sidecars: dict[str, RemoteItem] = {}
    drops: list[RemoteItem] = []
    for item in items:
        if item.mime_type == GOOGLE_FOLDER_MIME:
            continue
        if item.name.endswith(".stamp.yaml"):
            parent_name = item.name[: -len(".stamp.yaml")]
            sidecars[parent_name] = item
        else:
            drops.append(item)
    return drops, sidecars


def count_local_staged(staging_root: Path) -> dict[str, int]:
    counts = {
        "vetted_clean": 0,
        "needs_stamp": 0,
        "quarantined": 0,
        "other_status": 0,
        "total": 0,
    }
    if not staging_root.is_dir():
        return counts
    for receipt_path in staging_root.rglob("INTAKE_RECEIPT.yaml"):
        try:
            data = _yaml_load(receipt_path.read_text(encoding="utf-8"))
            astatus = str(data.get("approval_status", "pending_human_review"))
            vstatus = str(data.get("vetting_status", ""))
            if astatus in ("archived", "rejected"):
                counts["other_status"] += 1
            elif vstatus in ("vetted_clean", "needs_stamp", "quarantined"):
                counts[vstatus] += 1
            else:
                counts["other_status"] += 1
        except Exception:
            counts["other_status"] += 1
    counts["total"] = (
        counts["vetted_clean"]
        + counts["needs_stamp"]
        + counts["quarantined"]
        + counts["other_status"]
    )
    return counts


def resolve_intake_folders_readonly(ctx: dict[str, Any]) -> dict[str, str]:
    transport: BusTransport | None = ctx["transport"]
    if not transport:
        return {}
    lanes: dict[str, str] = {}
    if ctx["tier0_ref"]:
        for item in transport.list_folder(ctx["tier0_ref"]):
            if item.mime_type == GOOGLE_FOLDER_MIME and item.name == "03_Inbox":
                lanes["tier0"] = item.id
                break
    if ctx["tier1_ref"]:
        lanes["tier1"] = ctx["tier1_ref"]
    return lanes


def collect_intake_status(ctx: dict[str, Any], lane_filter: str = "all") -> dict[str, Any]:
    staging_root: Path = ctx["staging_root"]
    state = load_intake_state(staging_root)
    processed = state.get("processed", {})
    staged_counts = count_local_staged(staging_root)

    if not ctx["transport"] or (not ctx["tier0_ref"] and not ctx["tier1_ref"]):
        return {
            "status": "unconfigured",
            "checked_at": utc_now_iso(),
            "transport": None,
            "staging_root": str(staging_root),
            "pending_remote": {"tier0": 0, "tier1": 0, "total": 0},
            "staged": staged_counts,
        }

    transport: BusTransport = ctx["transport"]

    def _check_lane(lane: str) -> int:
        if lane == "tier0":
            t0_ref = ctx.get("tier0_ref")
            if not t0_ref:
                return 0
            folder_ref = None
            for item in transport.list_folder(t0_ref):
                if item.mime_type == GOOGLE_FOLDER_MIME and item.name == "03_Inbox":
                    folder_ref = item.id
                    break
            if not folder_ref:
                raise RuntimeError("Configured tier0 inbox could not be resolved")
        else:
            folder_ref = ctx.get("tier1_ref")
            if not folder_ref:
                return 0
        if transport.mode == "local" and not Path(folder_ref).is_dir():
            raise RuntimeError(f"Configured {lane} inbox is unavailable")
        drops, _ = partition_inbox_items(transport.list_folder(folder_ref))
        cnt = 0
        for drop in drops:
            key = f"{lane}:{drop.id}:{drop.modified_time}"
            if key not in processed:
                cnt += 1
        return cnt

    active_lanes = [l for l in ("tier0", "tier1") if (lane_filter == "all" or lane_filter == l) and ctx.get(f"{l}_ref")]
    pending_counts = {"tier0": 0, "tier1": 0, "total": 0}
    if len(active_lanes) == 2 and transport.mode == "gdrive":
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            f0 = pool.submit(_check_lane, "tier0")
            f1 = pool.submit(_check_lane, "tier1")
            pending_counts["tier0"] = f0.result()
            pending_counts["tier1"] = f1.result()
    else:
        for lane in ("tier0", "tier1"):
            if lane_filter != "all" and lane_filter != lane:
                continue
            pending_counts[lane] = _check_lane(lane)
    pending_counts["total"] = pending_counts["tier0"] + pending_counts["tier1"]

    return {
        "status": "ok",
        "checked_at": utc_now_iso(),
        "transport": transport.mode,
        "staging_root": str(staging_root),
        "pending_remote": pending_counts,
        "staged": staged_counts,
    }


def _compute_cache_bindings(ctx: dict[str, Any]) -> dict[str, Any]:
    """Bindings that must match for a cached intake status to be reused."""
    return {
        "workspace_id": str(ctx.get("descriptor", {}).get("workspace_id", "")),
        "tier0_ref_hash": hashlib.sha256(str(ctx.get("tier0_ref") or "").encode("utf-8")).hexdigest()[:16],
        "tier1_ref_hash": hashlib.sha256(str(ctx.get("tier1_ref") or "").encode("utf-8")).hexdigest()[:16],
        "staging_root": str(ctx.get("staging_root", "")),
    }

def _load_cached_intake_status(
    status_path: Path, ttl_seconds: int, expected_bindings: dict[str, Any] | None = None
) -> dict[str, Any] | None:
    """Return cached intake-check JSON if valid, status=='ok', within ttl_seconds,
    and cache bindings match the current context."""
    if ttl_seconds <= 0 or not status_path.is_file():
        return None
    try:
        cached = load_json(status_path)
    except Exception:
        return None
    if (
        not isinstance(cached, dict)
        or cached.get("status") != "ok"
        or cached.get("pending_remote_known") is not True
        or not isinstance(cached.get("pending_remote"), dict)
        or not isinstance(cached.get("staged"), dict)
        or not isinstance(cached.get("checked_at"), str)
    ):
        return None
    if expected_bindings is not None:
        cached_bindings = cached.get("_cache_bindings")
        if cached_bindings != expected_bindings:
            return None
    try:
        checked_dt = parse_iso_utc(cached["checked_at"])
    except Exception:
        return None
    age = (datetime.now(timezone.utc) - checked_dt).total_seconds()
    if 0 <= age < ttl_seconds:
        return cached
    return None


def _emit_intake_check(summary: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(summary, indent=2))
        return
    p = summary["pending_remote"]
    s = summary["staged"]
    cache_tag = ", cached" if summary.get("cached") else ""
    remote = (f"{p['total']} (tier0={p['tier0']}, tier1={p['tier1']})"
              if summary["pending_remote_known"] else "unknown")
    print(
        f"AI_BUS_INTAKE [{summary['status']}{cache_tag}]: pending_remote={remote} | staged={s['total']} "
        f"(clean={s['vetted_clean']}, needs_stamp={s['needs_stamp']}, quarantined={s['quarantined']})"
    )


def cmd_intake_check(args: argparse.Namespace) -> int:
    ctx = resolve_runtime_context(args)
    ttl_seconds = getattr(args, "ttl_seconds", 0) or 0
    force = bool(getattr(args, "force", False))

    if ttl_seconds > 0 and not force:
        cache_path = (
            Path(args.write_status)
            if args.write_status
            else (Path(ctx.get("root") or REPO_ROOT) / "continuity" / "views" / "ai-bus-intake-status.json")
        )
        cache_bindings = _compute_cache_bindings(ctx)
        cached = _load_cached_intake_status(cache_path, ttl_seconds, cache_bindings)
        if cached is not None:
            summary = dict(cached)
            summary["staged"] = count_local_staged(ctx["staging_root"])
            summary["cached"] = True
            summary["pending_remote_known"] = True
            _emit_intake_check(summary, args.json)
            return 0

    try:
        summary = collect_intake_status(ctx)
    except Exception as exc:
        if args.allow_unconfigured:
            summary = {
                "status": "error_non_blocking",
                "checked_at": utc_now_iso(),
                "error": str(exc),
                "pending_remote": {"tier0": 0, "tier1": 0, "total": 0},
                "staged": count_local_staged(ctx["staging_root"]),
            }
        else:
            print(f"ERROR: intake-check failed: {exc}", file=sys.stderr)
            return 1

    # Preserve legacy numeric fields. Only successful remote observations are counts.
    summary["pending_remote_known"] = summary["status"] == "ok"
    if summary["status"] == "unconfigured" and not args.allow_unconfigured:
        print("ERROR: AI Bus transport/folder references are not configured.", file=sys.stderr)
        return 2

    if ttl_seconds > 0:
        summary["cached"] = False

    if args.write_status:
        summary["_cache_bindings"] = _compute_cache_bindings(ctx)
        atomic_write_text(Path(args.write_status), json.dumps(summary, indent=2) + "\n")

    _emit_intake_check(summary, args.json)
    return 0


def find_sidecar_for_drop(drop_name: str, sidecars: dict[str, RemoteItem]) -> RemoteItem | None:
    if drop_name in sidecars:
        return sidecars[drop_name]
    stem = Path(drop_name).stem
    if stem in sidecars:
        return sidecars[stem]
    return None


def cmd_ingest(args: argparse.Namespace) -> int:
    import jsonschema

    ctx = resolve_runtime_context(args)
    if not ctx["transport"] or (not ctx["tier0_ref"] and not ctx["tier1_ref"]):
        print("ERROR: AI Bus transport/folder references are not configured.", file=sys.stderr)
        return 2

    transport: BusTransport = ctx["transport"]
    staging_root: Path = ctx["staging_root"]
    state = load_intake_state(staging_root)
    processed: dict[str, Any] = state.setdefault("processed", {})
    stamp_validator = _get_validator(STAMP_SCHEMA_PATH)
    folders = resolve_intake_folders_readonly(ctx)
    max_bytes = int(args.max_bytes)

    ingested: list[dict[str, Any]] = []
    skipped = 0

    for lane in ("tier0", "tier1"):
        if args.lane != "all" and args.lane != lane:
            continue
        folder_ref = folders.get(lane)
        if not folder_ref:
            continue
        drops, sidecars = partition_inbox_items(transport.list_folder(folder_ref))
        for drop in drops:
            sidecar_item = sidecars.get(drop.name) or sidecars.get(Path(drop.name).stem)
            sidecar_sig = f":{sidecar_item.id}:{sidecar_item.modified_time}" if sidecar_item else ""
            state_key = f"{lane}:{drop.id}:{drop.modified_time}{sidecar_sig}"
            if state_key in processed:
                skipped += 1
                continue

            safe_drop_name = sanitize_remote_filename(drop.name)
            ts_slug = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            short_hash = hashlib.sha256(state_key.encode("utf-8")).hexdigest()[:8]
            drop_id = f"{ts_slug}-{slugify(Path(safe_drop_name).stem, 32)}-{short_hash}"
            drop_dir = staging_root / lane / drop_id

            violations: list[str] = []
            vetting_status = "vetted_clean"
            stamp_obj: dict[str, Any] | None = None
            sha256_hex: str | None = None
            actual_size = int(drop.size)
            staged_filename = safe_drop_name
            secret_hit = False

            raw_ext = Path(drop.name).suffix.lower()
            safe_ext = Path(safe_drop_name).suffix.lower()
            ext = safe_ext or raw_ext
            if raw_ext in BLOCKED_EXTENSIONS or safe_ext in BLOCKED_EXTENSIONS:
                vetting_status = "quarantined"
                violations.append(f"BLOCKED_EXTENSION:{ext}")
            elif drop.size > max_bytes:
                vetting_status = "quarantined"
                violations.append(f"SIZE_CAP_EXCEEDED:{drop.size}>{max_bytes}")
            else:
                with tempfile.TemporaryDirectory() as tmpdir:
                    tdir = Path(tmpdir).resolve()
                    dest_drop = (tdir / safe_drop_name).resolve()
                    if dest_drop.parent != tdir:
                        raise RuntimeError(f"Unsafe remote drop path escaped temp dir: {drop.name}")
                    downloaded = transport.download_file(drop, dest_drop)
                    staged_filename = sanitize_remote_filename(downloaded.name)
                    raw_bytes = downloaded.read_bytes()
                    actual_size = len(raw_bytes)

                    if actual_size > max_bytes:
                        vetting_status = "quarantined"
                        violations.append(f"SIZE_CAP_EXCEEDED:{actual_size}>{max_bytes}")
                    else:
                        text_for_scan = raw_bytes.decode("utf-8", errors="ignore")
                        sidecar_text: str | None = None
                        if sidecar_item:
                            safe_sc_name = sanitize_remote_filename(sidecar_item.name)
                            dest_sc = (tdir / safe_sc_name).resolve()
                            if dest_sc.parent != tdir:
                                raise RuntimeError(f"Unsafe sidecar path escaped temp dir: {sidecar_item.name}")
                            sc_path = transport.download_file(sidecar_item, dest_sc)
                            sidecar_text = sc_path.read_text(encoding="utf-8", errors="ignore")

                        secret_hits = scan_secrets(text_for_scan)
                        if sidecar_text:
                            secret_hits.extend(scan_secrets(sidecar_text))

                        if secret_hits:
                            vetting_status = "quarantined"
                            secret_hit = True
                            sha256_hex = None
                            for hit in sorted(set(secret_hits)):
                                violations.append(f"SECRET_DETECTED:{hit}")
                        else:
                            sha256_hex = hashlib.sha256(raw_bytes).hexdigest()
                            parse_err: str | None = None
                            if sidecar_text is not None:
                                try:
                                    loaded_sc = _yaml_load(sidecar_text)
                                    if isinstance(loaded_sc, dict):
                                        if "ai_bus_stamp" in loaded_sc:
                                            if isinstance(loaded_sc["ai_bus_stamp"], dict):
                                                stamp_obj = loaded_sc["ai_bus_stamp"]
                                            else:
                                                parse_err = "ai_bus_stamp sidecar must be a mapping"
                                        else:
                                            stamp_obj = loaded_sc
                                    else:
                                        parse_err = "Sidecar stamp must be a YAML mapping"
                                except Exception as exc:
                                    parse_err = f"Sidecar YAML error: {exc}"
                            elif staged_filename.lower().endswith((".md", ".markdown", ".txt", ".yaml", ".yml")):
                                fm, fm_err = parse_markdown_frontmatter(raw_bytes.decode("utf-8", errors="replace"))
                                if fm_err:
                                    parse_err = fm_err
                                elif fm and "ai_bus_stamp" in fm:
                                    if isinstance(fm["ai_bus_stamp"], dict):
                                        stamp_obj = fm["ai_bus_stamp"]
                                    else:
                                        parse_err = "ai_bus_stamp frontmatter must be a mapping"

                            if parse_err:
                                vetting_status = "quarantined"
                                violations.append(f"INVALID_STAMP:{parse_err}")
                            elif stamp_obj is not None:
                                if not isinstance(stamp_obj, dict) or stamp_obj.get("kind") != "ai_bus_stamp":
                                    vetting_status = "quarantined"
                                    violations.append("INVALID_STAMP:kind must be 'ai_bus_stamp'")
                                else:
                                    try:
                                        stamp_validator.validate(stamp_obj)
                                        if lane == "tier0" and stamp_obj.get("privacy_tier") != "tier-0-public":
                                            vetting_status = "quarantined"
                                            violations.append(
                                                f"TIER_MISMATCH:lane=tier0 cannot accept privacy_tier={stamp_obj.get('privacy_tier')}"
                                            )
                                    except jsonschema.ValidationError as exc:
                                        vetting_status = "quarantined"
                                        violations.append(f"INVALID_STAMP:{exc.message}")
                            else:
                                vetting_status = "needs_stamp"

                            if not args.dry_run and vetting_status in ("vetted_clean", "needs_stamp"):
                                payload_dir = drop_dir / "payload"
                                payload_dir.mkdir(parents=True, exist_ok=True)
                                shutil.copy2(downloaded, payload_dir / staged_filename)
                                if vetting_status == "needs_stamp":
                                    todo_stamp = {
                                        "schema_version": "1.0",
                                        "kind": "ai_bus_stamp",
                                        "producer": "<fill-external-ai-name>",
                                        "created_at": utc_now_iso(),
                                        "privacy_tier": "tier-0-public" if lane == "tier0" else "tier-1-personal-private",
                                        "intake_kind": "unsolicited_asset",
                                        "summary": f"<describe {staged_filename}>",
                                    }
                                    (payload_dir / f"{staged_filename}.stamp.yaml.todo").write_text(
                                        yaml.safe_dump(todo_stamp, sort_keys=False), encoding="utf-8"
                                    )
                    # Temp dir exits here; raw secret payloads are never persisted to workbench.

            # Cross-channel content dedup: flag identical sha256 seen in any prior drop.
            duplicate_of: str | None = None
            if sha256_hex is not None:
                existing = state.get("content_index", {}).get(sha256_hex)
                if existing:
                    duplicate_of = existing[0] if isinstance(existing, list) else existing
                    violations.append(f"DUPLICATE_CONTENT:{duplicate_of}")
                else:
                    state.setdefault("content_index", {})[sha256_hex] = drop_id

            receipt: dict[str, Any] = {
                "schema_version": "1.0",
                "kind": "intake_receipt",
                "drop_id": drop_id,
                "ingested_at": utc_now_iso(),
                "lane": lane,
                "remote_id": drop.id,
                "remote_name": drop.name,
                "remote_modified_time": drop.modified_time,
                "sha256": None if secret_hit else sha256_hex,
                "size_bytes": actual_size,
                "vetting_status": vetting_status,
                "violations": violations,
                "stamp": stamp_obj if (not secret_hit and isinstance(stamp_obj, dict)) else None,
                "approval_status": "pending_human_review",
                "prohibited_auto_targets": list(PROHIBITED_AUTO_TARGETS),
            }
            if duplicate_of is not None:
                pass  # duplicate_of captured in violations only; not a schema field
            stamp_validator.validate(receipt)

            if not args.dry_run:
                drop_dir.mkdir(parents=True, exist_ok=True)
                atomic_write_text(drop_dir / "INTAKE_RECEIPT.yaml", yaml.safe_dump(receipt, sort_keys=False))
                processed[state_key] = {
                    "drop_id": drop_id,
                    "lane": lane,
                    "remote_id": drop.id,
                    "remote_name": drop.name,
                    "vetting_status": vetting_status,
                    "ingested_at": receipt["ingested_at"],
                }

            ingested.append(
                {
                    "drop_id": drop_id,
                    "lane": lane,
                    "remote_name": drop.name,
                    "vetting_status": vetting_status,
                    "violations": violations,
                }
            )

    if not args.dry_run and ingested:
        save_intake_state(staging_root, state)

    result = {
        "status": "dry_run" if args.dry_run else "ok",
        "ingested_count": len(ingested),
        "skipped_count": skipped,
        "ingested": ingested,
    }
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"AI_BUS_INGEST [{result['status']}]: ingested={len(ingested)}, skipped={skipped}")
    return 0


def _load_receipt(staging_root: Path, lane: str, drop_id: str) -> dict[str, Any] | None:
    receipt_path = staging_root / lane / drop_id / "INTAKE_RECEIPT.yaml"
    if not receipt_path.is_file():
        return None
    try:
        data = _yaml_load(receipt_path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return data
    except Exception:
        pass
    return None


def _save_receipt(staging_root: Path, lane: str, drop_id: str, receipt: dict[str, Any]) -> None:
    receipt_path = staging_root / lane / drop_id / "INTAKE_RECEIPT.yaml"
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(receipt_path, yaml.safe_dump(receipt, sort_keys=False))


def _is_prohibited_target(dest: str | None) -> bool:
    if not dest:
        return False
    return any(prohibited in dest for prohibited in PROHIBITED_AUTO_TARGETS)


def cmd_dispose(args: argparse.Namespace) -> int:
    """Approve, reject, or archive a staged intake receipt."""
    ctx = resolve_runtime_context(args)
    staging_root: Path = ctx["staging_root"]
    state = load_intake_state(staging_root)

    lane = args.lane
    drop_id = args.drop_id
    receipt = _load_receipt(staging_root, lane, drop_id)
    if receipt is None:
        print(f"ERROR: Receipt not found: {lane}/{drop_id}", file=sys.stderr)
        return 2

    current_status = receipt.get("approval_status", "pending_human_review")
    if current_status != "pending_human_review":
        print(f"ERROR: Receipt already has status '{current_status}'", file=sys.stderr)
        return 2

    new_status = args.status
    disposition_dest = args.disposition_dest

    if new_status in ("approved", "rejected") and disposition_dest:
        print("ERROR: --disposition-dest only valid with --status archived", file=sys.stderr)
        return 2
    if new_status == "archived" and not disposition_dest:
        print("ERROR: --disposition-dest required with --status archived", file=sys.stderr)
        return 2
    if disposition_dest and _is_prohibited_target(disposition_dest):
        print(f"ERROR: Disposition destination '{disposition_dest}' is prohibited (profile/, continuity/, governance/)", file=sys.stderr)
        return 2

    receipt["approval_status"] = new_status
    receipt["disposition_at"] = utc_now_iso()
    receipt["disposition_by"] = args.disposition_by or "unknown"
    if disposition_dest:
        receipt["disposition_dest"] = disposition_dest

    _get_validator(STAMP_SCHEMA_PATH).validate(receipt)

    if not args.dry_run:
        _save_receipt(staging_root, lane, drop_id, receipt)
        processed = state.setdefault("processed", {})
        for key, val in processed.items():
            if isinstance(val, dict) and val.get("drop_id") == drop_id:
                val["approval_status"] = new_status
                val["disposition_at"] = receipt["disposition_at"]
                break
        save_intake_state(staging_root, state)

    print(json.dumps({
        "status": "dry_run" if args.dry_run else "ok",
        "drop_id": drop_id,
        "lane": lane,
        "approval_status": new_status,
        "disposition_at": receipt["disposition_at"],
        "disposition_by": receipt["disposition_by"],
        "disposition_dest": disposition_dest,
    }, indent=2))
    return 0


def cmd_reconcile(args: argparse.Namespace) -> int:
    """Re-check previously ingested items for updates (e.g., late-arriving sidecars)."""
    ctx = resolve_runtime_context(args)
    staging_root: Path = ctx["staging_root"]
    transport = ctx["transport"]
    if not transport:
        print("ERROR: AI Bus transport is not configured.", file=sys.stderr)
        return 2

    lanes: dict[str, str] = {}
    folders = resolve_intake_folders_readonly(ctx)
    lanes.update(folders)

    state = load_intake_state(staging_root)
    processed = state.setdefault("processed", {})
    stamp_validator = _get_validator(STAMP_SCHEMA_PATH)

    reconciled = 0
    for lane in ("tier0", "tier1"):
        if args.lane != "all" and args.lane != lane:
            continue
        folder_ref = lanes.get(lane)
        if not folder_ref:
            continue
        # Re-list the remote inbox to find drops that may have updated sidecars
        drops, sidecars = partition_inbox_items(transport.list_folder(folder_ref))
        for drop in drops:
            sidecar_item = sidecars.get(drop.name) or sidecars.get(Path(drop.name).stem)
            state_key = f"{lane}:{drop.id}:{drop.modified_time}"
            sidecar_sig = f":{sidecar_item.id}:{sidecar_item.modified_time}" if sidecar_item else ""
            full_key = f"{state_key}{sidecar_sig}"

            # Find the drop_id from processed state
            drop_id = None
            for key, val in processed.items():
                if isinstance(val, dict) and val.get("lane") == lane and val.get("remote_id") == drop.id:
                    drop_id = val.get("drop_id")
                    break
            if not drop_id:
                continue

            receipt = _load_receipt(staging_root, lane, drop_id)
            if not receipt:
                continue

            # If the drop was previously needs_stamp and now has a sidecar, re-vet
            if receipt.get("vetting_status") == "needs_stamp" and sidecar_item:
                with tempfile.TemporaryDirectory() as tmpdir:
                    tdir = Path(tmpdir).resolve()
                    dest_sc = (tdir / sanitize_remote_filename(sidecar_item.name)).resolve()
                    if dest_sc.parent != tdir:
                        continue
                    sc_path = transport.download_file(sidecar_item, dest_sc)
                    sidecar_text = sc_path.read_text(encoding="utf-8", errors="ignore")
                    try:
                        loaded_sc = _yaml_load(sidecar_text)
                        stamp_obj = None
                        if isinstance(loaded_sc, dict):
                            if "ai_bus_stamp" in loaded_sc and isinstance(loaded_sc["ai_bus_stamp"], dict):
                                stamp_obj = loaded_sc["ai_bus_stamp"]
                            elif loaded_sc.get("kind") == "ai_bus_stamp":
                                stamp_obj = loaded_sc
                        if stamp_obj and stamp_obj.get("kind") == "ai_bus_stamp":
                            stamp_validator.validate(stamp_obj)
                            receipt["stamp"] = stamp_obj
                            receipt["vetting_status"] = "vetted_clean"
                            receipt["violations"] = []
                            reconciled += 1
                    except Exception:
                        continue

                if not args.dry_run:
                    _save_receipt(staging_root, lane, drop_id, receipt)

    if not args.dry_run and reconciled:
        save_intake_state(staging_root, state)

    print(json.dumps({
        "status": "dry_run" if args.dry_run else "ok",
        "reconciled": reconciled,
    }, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="MOVE 2.0 Async AI Bus & Universal Intake Port CLI.")
    sub = parser.add_subparsers(dest="command", required=True)

    def add_common(p: argparse.ArgumentParser, include_tier1: bool = False) -> None:
        p.add_argument("--root", default=str(REPO_ROOT), help="Path to MOVE Common repo (default: C:\\src\\move)")
        p.add_argument("--workspace-descriptor", help="Path to workspace descriptor YAML")
        p.add_argument("--transport", default="auto", choices=["auto", "gdrive", "local"], help="Transport backend")
        p.add_argument("--tier0-ref", help="Override Tier-0 bus Drive folder ID or local directory")
        if include_tier1:
            p.add_argument("--tier1-ref", help="Override Tier-1 intake Drive folder ID or local directory")

    p_init = sub.add_parser("init", help="Ensure Tier-0 bus subfolders exist and project charter + digests")
    add_common(p_init)
    p_init.add_argument("--dry-run", action="store_true", help="Validate without uploading")

    p_proj = sub.add_parser("project", help="Project charter, digests, and read-only _INDEX.md to Tier-0 bus")
    add_common(p_proj)
    p_proj.add_argument("--dry-run", action="store_true", help="Validate without uploading")

    p_disp = sub.add_parser("dispatch", help="Dispatch an immutable tier-0-public task envelope to 02_Outbox")
    add_common(p_disp)
    p_disp.add_argument("--title", required=True, help="Task title")
    p_disp.add_argument("--objective", required=True, help="Concise objective")
    p_disp.add_argument("--prompt", help="Prompt/task body")
    p_disp.add_argument("--prompt-file", help="Path to prompt Markdown/text file")
    p_disp.add_argument("--item-id", default=None, help="Optional Mission Control item_id")
    p_disp.add_argument("--outbox-message-id", default=None, help="Optional Visualizer OutboxMessage ID")
    p_disp.add_argument("--target-role", default="researcher", help="Target role")
    p_disp.add_argument("--target-participant", default="any-external-ai", help="Target participant hint")
    p_disp.add_argument("--expected-return-format", default="markdown", choices=["markdown", "yaml", "json", "text"])
    p_disp.add_argument("--max-return-bytes", type=int, default=262144)
    p_disp.add_argument("--print-paste-bundle", action="store_true", help="Print copy-paste bundle to stdout")
    p_disp.add_argument("--dry-run", action="store_true", help="Validate without uploading")

    p_claim = sub.add_parser("claim", help="Write a conflict-free .claim.yaml sidecar for an envelope")
    add_common(p_claim)
    p_claim.add_argument("--envelope-id", required=True, help="Envelope ID (e.g. ENV-20261213-task)")
    p_claim.add_argument("--claimed-by", required=True, help="Claiming participant")
    p_claim.add_argument("--ttl-minutes", type=int, default=120, help="Claim TTL in minutes (5..1440)")
    p_claim.add_argument("--note", default="", help="Optional claim note")
    p_claim.add_argument("--force", action="store_true", help="Override active claim")
    p_claim.add_argument("--dry-run", action="store_true", help="Validate without uploading")

    p_chk = sub.add_parser("intake-check", help="Read-only check of pending remote drops and local staged packages")
    add_common(p_chk, include_tier1=True)
    p_chk.add_argument("--staging-root", help="Override local staging directory")
    p_chk.add_argument("--write-status", help="Write JSON status snapshot to path")
    p_chk.add_argument("--ttl-seconds", type=int, default=0, help="Reuse cached --write-status JSON when status=ok and age < TTL seconds (0=disabled)")
    p_chk.add_argument("--force", action="store_true", help="Bypass --ttl-seconds cache and force a live check")
    p_chk.add_argument("--json", action="store_true", help="Emit JSON output")
    p_chk.add_argument("--allow-unconfigured", action="store_true", help="Exit 0 with status=unconfigured if unbound")

    p_ing = sub.add_parser("ingest", help="Read-only fetch, deterministic vetting, and local staging of pending drops")
    add_common(p_ing, include_tier1=True)
    p_ing.add_argument("--lane", default="all", choices=["all", "tier0", "tier1"], help="Lane filter")
    p_ing.add_argument("--staging-root", help="Override local staging directory")
    p_ing.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_INTAKE_BYTES, help="Max intake byte cap")
    p_ing.add_argument("--dry-run", action="store_true", help="Vet without writing staging or state files")
    p_ing.add_argument("--json", action="store_true", help="Emit JSON output")

    p_dsp = sub.add_parser("dispose", help="Approve, reject, or archive a staged intake receipt")
    add_common(p_dsp)
    p_dsp.add_argument("--staging-root", help="Override local staging directory")
    p_dsp.add_argument("--lane", default="all", choices=["all", "tier0", "tier1"], help="Lane filter")
    p_dsp.add_argument("--drop-id", required=True, help="Drop ID from INTAKE_RECEIPT.yaml")
    p_dsp.add_argument("--status", required=True, choices=["approved", "rejected", "archived"], help="New approval status")
    p_dsp.add_argument("--disposition-dest", default=None, help="Destination path when archiving (prohibited: profile/, continuity/, governance/)")
    p_dsp.add_argument("--disposition-by", default=None, help="Who performed the disposition")
    p_dsp.add_argument("--dry-run", action="store_true", help="Validate without writing")
    p_dsp.add_argument("--json", action="store_true", help="Emit JSON output")

    p_rcn = sub.add_parser("reconcile", help="Re-check previously ingested items for updates (e.g., late sidecars)")
    add_common(p_rcn, include_tier1=True)
    p_rcn.add_argument("--staging-root", help="Override local staging directory")
    p_rcn.add_argument("--lane", default="all", choices=["all", "tier0", "tier1"], help="Lane filter")
    p_rcn.add_argument("--dry-run", action="store_true", help="Validate without writing")
    p_rcn.add_argument("--json", action="store_true", help="Emit JSON output")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    dispatch_map = {
        "init": cmd_init,
        "project": cmd_project,
        "dispatch": cmd_dispatch,
        "claim": cmd_claim,
        "intake-check": cmd_intake_check,
        "ingest": cmd_ingest,
        "dispose": cmd_dispose,
        "reconcile": cmd_reconcile,
    }
    try:
        return dispatch_map[args.command](args)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
