#!/usr/bin/env python3
"""Deterministic contract verifier for MOVE 2.0 (C:\\src\\move\\)."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Iterator

import jsonschema
import yaml

_YAML_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def _yaml_load(text: str) -> Any:
    return yaml.load(text, Loader=_YAML_LOADER)


def _make_validator(schema: dict[str, Any]) -> Any:
    cls = jsonschema.validators.validator_for(schema)
    cls.check_schema(schema)
    return cls(schema)


REQUIRED_FILES = [
    "manifest.yaml",
    "AGENTS.md",
    "governance/core-lifecycle.md",
    "governance/data-classification.md",
    "governance/galileo-charter.md",
    "config/schema/workspace.schema.json",
    "capabilities/registry.yaml",
    "capabilities/skills/galileo/SKILL.md",
    "workspaces/_template/workspace.yaml",
    "workspaces/_template/profile/.gitkeep",
    "workspaces/_template/profile/identity/.gitkeep",
    "workspaces/_template/profile/memory/.gitkeep",
    "workspaces/_template/skills/.gitkeep",
    "workspaces/_template/staging/inbox/.gitkeep",
    "workspaces/_template/staging/active/.gitkeep",
    "workspaces/_template/staging/outputs/.gitkeep",
    "workspaces/_template/continuity/receipts/.gitkeep",
    "workspaces/descriptors/ivan-bezich.yaml",
    "workspaces/descriptors/opusmorph.yaml",
    "continuity/current-state.yaml",
]

NEGATED_POLICY_RE = re.compile(
    r"\b(zero|none|no|without|never|prohibit(?:ed)?|ban(?:ned)?|do\s+not|not)\b",
    re.IGNORECASE,
)

PI_ACTIVE_PATH_RE = re.compile(
    r"(?:[A-Za-z]:[/\\]|[/\\]|\.\.[/\\])[^\s\"']*personal[-_]intelligence",
    re.IGNORECASE,
)
PI_IMPORT_RE = re.compile(
    r"\b(?:import|from)\s+personal[-_]intelligence\b",
    re.IGNORECASE,
)
PI_DEP_RE = re.compile(
    r"(?:personal[-_]intelligence\s*:|(?:dependency|dependencies|depends_on|requires)\s*[:=].*personal[-_]intelligence)",
    re.IGNORECASE,
)

SECRET_PATTERNS = [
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

COMBINED_SECRET_RE = re.compile("|".join(f"(?:{pat.pattern})" for pat in SECRET_PATTERNS))


def parse_frontmatter(md_path: Path) -> dict[str, Any]:
    text = md_path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        raise ValueError(f"{md_path}: missing YAML frontmatter delimiter '---'")
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise ValueError(f"{md_path}: malformed YAML frontmatter")
    data = _yaml_load(parts[1])
    if not isinstance(data, dict):
        raise ValueError(f"{md_path}: frontmatter did not parse to a mapping")
    return data


def check_required_files(root: Path, errors: list[str]) -> None:
    for rel in REQUIRED_FILES:
        if not (root / rel).is_file():
            errors.append(f"[Check 1] Missing required file: {root / rel}")


def check_forbidden_files(root: Path, errors: list[str]) -> None:
    routing_yaml = root / "config" / "routing.yaml"
    if routing_yaml.exists():
        errors.append(f"[Check 2] Forbidden file exists: {routing_yaml}")

    for folder_name in ("config", "modules"):
        folder = root / folder_name
        if not folder.exists():
            continue
        for candidate in folder.rglob("routing_rules.yaml"):
            errors.append(f"[Check 2] Forbidden routing rules file exists (Rule 5 / Harness-Owned Model Routing): {candidate}")

    scopes_yaml = root / "config" / "delegation-scopes.yaml"
    if scopes_yaml.is_file():
        try:
            scopes_data = _yaml_load(scopes_yaml.read_text(encoding="utf-8")) or {}
            if not isinstance(scopes_data, dict):
                errors.append(f"[Check 2] Invalid delegation-scopes.yaml (expected mapping): {scopes_yaml}")
            else:
                forbidden_keys = {"model_pools", "providers", "fallback_chain", "api_key"}
                present = sorted(k for k in forbidden_keys if k in scopes_data)
                if present:
                    errors.append(
                        f"[Check 2] Forbidden concrete routing key(s) {present} in {scopes_yaml} (Rule 5 / Harness-Owned Model Routing)"
                    )
        except Exception as exc:
            errors.append(f"[Check 2] Failed to parse {scopes_yaml}: {exc}")


SCAN_SKIP_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "dist",
    "__pycache__",
    ".pytest_cache",
    ".worktrees",
}

BINARY_SKIP_SUFFIXES = frozenset({
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".ico",
    ".bmp",
    ".woff",
    ".woff2",
    ".ttf",
    ".eot",
    ".otf",
    ".pdf",
    ".zip",
    ".gz",
    ".tar",
    ".7z",
    ".pyc",
    ".pyd",
    ".so",
    ".dll",
    ".exe",
    ".db",
    ".sqlite",
    ".sqlite3",
})


def _read_utf8_if_text(path: Path) -> tuple[Path, str | None]:
    if path.suffix.lower() in BINARY_SKIP_SUFFIXES:
        return path, None
    try:
        return path, path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return path, None


def _scan_pi_in_text(path: Path, text: str, errors: list[str]) -> None:
    if "personal" not in text.lower():
        return
    for idx, line in enumerate(text.splitlines(), start=1):
        if "personal" not in line.lower():
            continue
        is_active_ref = (
            PI_ACTIVE_PATH_RE.search(line)
            or PI_IMPORT_RE.search(line)
            or PI_DEP_RE.search(line)
        )
        if is_active_ref:
            if NEGATED_POLICY_RE.search(line):
                continue
            errors.append(
                f"[Check 4] Active personal-intelligence reference at {path}:{idx}: {line.strip()}"
            )


def _scan_secrets_in_text(path: Path, text: str, errors: list[str]) -> None:
    if not COMBINED_SECRET_RE.search(text):
        return
    for pat in SECRET_PATTERNS:
        if pat.search(text):
            errors.append(f"[Check 5/SecretScan] Potential literal secret in {path}")


def _read_repo_texts_parallel(base: Path, self_path: Path) -> list[tuple[Path, str]]:
    if not base.exists():
        return []
    candidates = [p for p in _iter_repo_files(base) if p.resolve() != self_path and p.suffix.lower() not in BINARY_SKIP_SUFFIXES]
    if not candidates:
        return []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        return [(p, txt) for p, txt in pool.map(_read_utf8_if_text, candidates) if txt is not None]


def _iter_repo_files(base: Path) -> Iterator[Path]:
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = sorted(d for d in dirnames if d not in SCAN_SKIP_DIRS)
        root_dir = Path(dirpath)
        for filename in sorted(filenames):
            yield root_dir / filename


def check_nested_git(dirs_to_check: list[Path], errors: list[str]) -> None:
    skip_non_git = SCAN_SKIP_DIRS - {".git"}
    for base in dirs_to_check:
        if not base.exists():
            continue
        base_resolved = base.resolve()
        for dirpath, dirnames, filenames in os.walk(base):
            current = Path(dirpath)
            if ".git" in dirnames or ".git" in filenames:
                if current.resolve() != base_resolved:
                    errors.append(f"[Check 3] Nested .git found: {current / '.git'}")
            dirnames[:] = sorted(d for d in dirnames if d != ".git" and d not in skip_non_git)


def check_personal_intelligence_refs(
    root: Path,
    errors: list[str],
    _preloaded_texts: list[tuple[Path, str]] | None = None,
) -> None:
    self_path = Path(__file__).resolve()
    entries = _preloaded_texts if _preloaded_texts is not None else _read_repo_texts_parallel(root, self_path)
    for path, text in entries:
        _scan_pi_in_text(path, text, errors)


def check_workspace_schemas(root: Path, sibling_users_root: Path, errors: list[str]) -> None:
    schema_path = root / "config" / "schema" / "workspace.schema.json"
    if not schema_path.is_file():
        errors.append(f"[Check 5] Missing schema: {schema_path}")
        return
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    ws_validator = _make_validator(schema)

    targets: list[Path] = [
        root / "workspaces" / "_template" / "workspace.yaml",
    ]
    descriptors_dir = root / "workspaces" / "descriptors"
    if descriptors_dir.is_dir():
        descriptor_files = sorted(descriptors_dir.glob("*.yaml"))
        if not descriptor_files:
            errors.append(f"[Check 5] No workspace descriptors found in {descriptors_dir}")
        targets.extend(descriptor_files)
    else:
        errors.append(f"[Check 5] Missing descriptors directory: {descriptors_dir}")
    if sibling_users_root.is_dir():
        ivan_ws = sibling_users_root / "ivan-bezich" / "workspace.yaml"
        if ivan_ws.is_file():
            targets.append(ivan_ws)
        else:
            errors.append(f"[Check 5] Missing sibling workspace manifest: {ivan_ws}")

    manifest_path = root / "manifest.yaml"
    engine_version = "2.1.0"
    if manifest_path.is_file():
        try:
            mdata = _yaml_load(manifest_path.read_text(encoding="utf-8"))
            if isinstance(mdata, dict) and isinstance(mdata.get("move_version"), str):
                engine_version = mdata["move_version"].strip()
        except Exception:
            pass

    def _semver(v: str) -> tuple[int, int, int] | None:
        core = v.strip().split("-", 1)[0]
        parts = core.split(".")
        if len(parts) == 3 and all(p.isdigit() for p in parts):
            return (int(parts[0]), int(parts[1]), int(parts[2]))
        return None

    eng_tuple = _semver(engine_version)

    for target in targets:
        if not target.is_file():
            errors.append(f"[Check 5] Missing workspace manifest/descriptor: {target}")
            continue
        data = _yaml_load(target.read_text(encoding="utf-8"))
        try:
            ws_validator.validate(data)
        except jsonschema.ValidationError as exc:
            errors.append(f"[Check 5] Schema validation failed for {target}: {exc.message}")
            continue
        if isinstance(data, dict) and eng_tuple is not None:
            ws_eng = data.get("engine_version")
            if isinstance(ws_eng, str) and ws_eng.strip():
                ws_t = _semver(ws_eng)
                if ws_t is not None and ws_t[0] != eng_tuple[0]:
                    errors.append(
                        f"[Check 5/Version] {target}: engine_version '{ws_eng}' major mismatch with engine '{engine_version}'"
                    )
            min_eng = data.get("min_engine_version")
            if isinstance(min_eng, str) and min_eng.strip():
                min_t = _semver(min_eng)
                if min_t is not None and min_t > eng_tuple:
                    errors.append(
                        f"[Check 5/Version] {target}: min_engine_version '{min_eng}' exceeds engine '{engine_version}'"
                    )


def check_secret_scan(
    dirs_to_check: list[Path],
    errors: list[str],
    _preloaded_by_base: dict[Path, list[tuple[Path, str]]] | None = None,
) -> None:
    self_path = Path(__file__).resolve()
    for base in dirs_to_check:
        if not base.exists():
            continue
        entries = (
            _preloaded_by_base[base]
            if (_preloaded_by_base is not None and base in _preloaded_by_base)
            else _read_repo_texts_parallel(base, self_path)
        )
        for path, text in entries:
            _scan_secrets_in_text(path, text, errors)


def check_private_vault_remotes(root: Path, sibling_users_root: Path, errors: list[str]) -> None:
    candidate_dirs: list[Path] = [root]
    if root.parent.is_dir():
        for entry in root.parent.iterdir():
            if entry.is_dir() and (entry / "manifest.yaml").is_file() and entry not in candidate_dirs:
                candidate_dirs.append(entry)
    if sibling_users_root.is_dir():
        for entry in sibling_users_root.iterdir():
            if entry.is_dir() and (entry / "manifest.yaml").is_file() and entry not in candidate_dirs:
                candidate_dirs.append(entry)

    for repo_dir in candidate_dirs:
        manifest_path = repo_dir / "manifest.yaml"
        if not manifest_path.is_file():
            continue
        try:
            manifest = _yaml_load(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(manifest, dict) or manifest.get("mode") != "private-vault":
            continue
        if not (repo_dir / ".git").exists():
            continue
        res = subprocess.run(
            ["git", "-C", str(repo_dir), "remote"],
            capture_output=True,
            text=True,
            check=False,
        )
        remotes = [r.strip() for r in res.stdout.splitlines() if r.strip()]
        if remotes:
            errors.append(
                f"[Check 7/PrivateVault] Configured git remote forbidden on mode: private-vault repo {repo_dir}: {', '.join(remotes)}"
            )


def check_continuity_contracts(root: Path, errors: list[str]) -> None:
    state_path = root / "continuity" / "current-state.yaml"
    if state_path.is_file():
        state = _yaml_load(state_path.read_text(encoding="utf-8"))
        if not isinstance(state, dict):
            errors.append(f"[Check 6] {state_path} must be a YAML mapping")
        else:
            for key in ("approved_decisions", "open_items", "permitted_next"):
                if key not in state or not state[key]:
                    errors.append(f"[Check 6] {state_path} missing non-empty '{key}'")

    for receipt_path in sorted((root / "continuity" / "receipts").glob("RECEIPT_*.md")):
        try:
            fm = parse_frontmatter(receipt_path)
            fvd = fm.get("findings_vs_decisions", {})
            if not isinstance(fvd, dict):
                errors.append(f"[Check 6] {receipt_path}: 'findings_vs_decisions' must be a mapping")
            else:
                for key in ("findings", "approved_decisions", "open_items", "permitted_next"):
                    if key not in fvd or not fvd[key]:
                        errors.append(
                            f"[Check 6] {receipt_path}: 'findings_vs_decisions.{key}' missing or empty"
                        )
            if receipt_path.name != "RECEIPT_M01-galileo-007.md":
                harvest_status = fm.get("harvest_status")
                if harvest_status not in ("complete", "deferred", "none-needed"):
                    errors.append(
                        f"[Check 6] {receipt_path}: 'harvest_status' must be one of complete|deferred|none-needed"
                    )
                if not fm.get("lessons_learned"):
                    errors.append(
                        f"[Check 6] {receipt_path}: 'lessons_learned' missing or empty"
                    )
                legacy_no_harvest_audit = {
                    "RECEIPT_M07-system-evaluator-and-live-eval.md",
                    "RECEIPT_OI-davinci-holon-and-soul.md",
                    "RECEIPT_OI-galileo-holon-gdrive-index.md",
                }
                harvest_audit_keys = (
                    "skill_workflow",
                    "prompt_pattern",
                    "template_boilerplate",
                    "decision_lesson",
                    "identity_context",
                )
                if harvest_status == "complete" and receipt_path.name not in legacy_no_harvest_audit:
                    ha = fm.get("harvest_audit")
                    if not isinstance(ha, dict):
                        errors.append(
                            f"[Check 6] {receipt_path}: 'harvest_audit' mapping required when harvest_status is complete"
                        )
                    else:
                        for hkey in harvest_audit_keys:
                            hval = ha.get(hkey)
                            if not isinstance(hval, str) or not hval.strip():
                                errors.append(
                                    f"[Check 6] {receipt_path}: 'harvest_audit.{hkey}' must be a non-empty string"
                                )
                # Adoption Check (session-closeout-sync step 5): receipts closed on/after the
                # cutoff must record distributed / live_caller / routing_eval.
                closed_at = str(fm.get("closed_at") or "")
                if closed_at >= "2026-12-29T13:50:00Z" and str(fm.get("gate_status")) == "CLOSED":
                    adoption = fm.get("adoption")
                    if not isinstance(adoption, dict):
                        errors.append(
                            f"[Check 6/Adoption] {receipt_path}: 'adoption' mapping required "
                            "(distributed, live_caller, routing_eval)"
                        )
                    else:
                        for akey in ("distributed", "live_caller", "routing_eval"):
                            aval = adoption.get(akey)
                            if not isinstance(aval, str) or not aval.strip():
                                errors.append(
                                    f"[Check 6/Adoption] {receipt_path}: 'adoption.{akey}' must be a "
                                    "non-empty string (evidence, 'n/a: <reason>', or 'pending')"
                                )
                        dist_val = str(adoption.get("distributed") or "")
                        if "pushed to origin/main" in dist_val.lower():
                            origin_check = subprocess.run(
                                ["git", "-C", str(root), "rev-parse", "--verify", "origin/main"],
                                capture_output=True,
                                text=True,
                                check=False,
                            )
                            if origin_check.returncode == 0:
                                for clause in dist_val.split(";"):
                                    cl = clause.lower()
                                    if "pushed to origin/main" not in cl or any(
                                        neg in cl for neg in ("local-only", "unpushed", "not pushed", "pending")
                                    ):
                                        continue
                                    for tok in re.findall(r"\b[0-9a-f]{7,40}\b", cl):
                                        if tok.isdigit():
                                            continue
                                        anc = subprocess.run(
                                            ["git", "-C", str(root), "merge-base", "--is-ancestor", tok, "origin/main"],
                                            capture_output=True,
                                            check=False,
                                        )
                                        if anc.returncode != 0:
                                            errors.append(
                                                f"[Check 6/Adoption] {receipt_path}: 'adoption.distributed' "
                                                f"claims '{tok}' pushed to origin/main, but it is not reachable from origin/main"
                                            )
        except Exception as exc:
            errors.append(f"[Check 6] Failed to parse {receipt_path}: {exc}")

    # Independent Implementation Review enforcement on CLOSED blueprints and receipts
    review_targets = list((root / "docs" / "blueprints").glob("BLUEPRINT_*.md")) + list(
        (root / "continuity" / "receipts").glob("RECEIPT_*.md")
    )
    for item_path in sorted(review_targets):
        try:
            fm = parse_frontmatter(item_path)
        except Exception:
            continue
        cs = fm.get("corestream_state", {}) if isinstance(fm.get("corestream_state"), dict) else {}
        status = str(fm.get("status") or cs.get("gate_status") or "").upper()
        has_waiver = bool(
            fm.get("review_waiver")
            or cs.get("review_waiver")
            or fm.get("dec06_waiver")  # plain-language: allow-code
            or cs.get("dec06_waiver")  # plain-language: allow-code
        )
        if status == "CLOSED" and not has_waiver:
            builder_id = fm.get("builder_session_id") or cs.get("builder_session_id")
            reviewer_id = fm.get("reviewer_session_id") or cs.get("reviewer_session_id")
            if not builder_id or not reviewer_id or builder_id == reviewer_id:
                errors.append(
                    f"[Check 6/IndependentReview] {item_path}: CLOSED item requires distinct builder_session_id != reviewer_session_id (or explicit review_waiver)"
                )

    # M08 Mission Control Layer 1 items & append-only events validation
    work_item_schema_path = root / "config" / "schema" / "work-item.schema.json"
    event_schema_path = root / "config" / "schema" / "continuity-event.schema.json"
    items_dir = root / "continuity" / "items"
    if items_dir.is_dir() and work_item_schema_path.is_file():
        if __package__:
            from .mission_control_pickup import validate_receipt_ref
        else:
            from mission_control_pickup import validate_receipt_ref
        work_item_schema = json.loads(work_item_schema_path.read_text(encoding="utf-8"))
        work_item_validator = _make_validator(work_item_schema)
        for item_yaml in sorted(items_dir.glob("*.yaml")):
            try:
                item_data = _yaml_load(item_yaml.read_text(encoding="utf-8"))
                work_item_validator.validate(item_data)
            except Exception as exc:
                errors.append(f"[Check 6/MC] Invalid work item {item_yaml}: {exc}")
                continue
            if item_data.get("lane") != "done":
                for req_key in (
                    "domain_lead",
                    "execution_mode",
                    "impact_scope",
                    "appetite",
                    "consequence_of_waiting",
                    "track",
                    "summary",
                    "next_action",
                ):
                    val = item_data.get(req_key)
                    if not val or (isinstance(val, str) and not val.strip()):
                        errors.append(
                            f"[Check 6/Intake] {item_yaml}: active (non-done) work item requires non-empty '{req_key}'"
                        )
                if item_data.get("track") == "ops":
                    if item_data.get("sprint_id"):
                        errors.append(
                            f"[Check 6/Track] {item_yaml}: track='ops' cannot have sprint_id={item_data.get('sprint_id')!r}"
                        )
                    if item_data.get("milestone_id"):
                        errors.append(
                            f"[Check 6/Track] {item_yaml}: track='ops' cannot have milestone_id={item_data.get('milestone_id')!r}"
                        )
            item_has_waiver = bool(item_data.get("review_waiver") or item_data.get("dec06_waiver"))  # plain-language: allow-code
            if str(item_data.get("gate_status", "")).upper() == "CLOSED" and not item_has_waiver:
                b_id = item_data.get("builder_session_id")
                r_id = item_data.get("reviewer_session_id")
                if not b_id or not r_id or b_id == r_id:
                    errors.append(
                        f"[Check 6/IndependentReview] {item_yaml}: CLOSED work item requires distinct builder_session_id != reviewer_session_id"
                    )
            if item_data.get("lane") == "done" and item_data.get("receipt_ref"):
                _, receipt_err = validate_receipt_ref(
                    root,
                    item_data.get("receipt_ref"),
                    str(item_data.get("item_id", "")),
                    allow_absolute=False,
                )
                if receipt_err:
                    errors.append(f"[Check 6/Receipt] {item_yaml}: {receipt_err}")

    events_path = root / "continuity" / "events.jsonl"
    if events_path.is_file() and event_schema_path.is_file():
        event_schema = json.loads(event_schema_path.read_text(encoding="utf-8"))
        event_validator = _make_validator(event_schema)
        last_version_by_item: dict[str, int] = {}
        seen_keys: set[str] = set()
        for line_no, raw in enumerate(events_path.read_text(encoding="utf-8").splitlines(), start=1):
            stripped = raw.strip()
            if not stripped:
                continue
            try:
                evt = json.loads(stripped)
                event_validator.validate(evt)
            except Exception as exc:
                errors.append(f"[Check 6/MC] Invalid event at {events_path}:{line_no}: {exc}")
                continue
            ikey = evt.get("idempotency_key")
            if ikey in seen_keys:
                errors.append(f"[Check 6/MC] Duplicate idempotency_key '{ikey}' at {events_path}:{line_no}")
            seen_keys.add(str(ikey))
            item_id = str(evt.get("item_id"))
            new_ver = evt.get("new_state", {}).get("version")
            if isinstance(new_ver, int):
                prev_ver = last_version_by_item.get(item_id, 0)
                if new_ver < prev_ver:
                    errors.append(
                        f"[Check 6/MC] Non-monotonic version for '{item_id}' at {events_path}:{line_no}: {new_ver} < {prev_ver}"
                    )
                last_version_by_item[item_id] = new_ver


def check_registry_parity(root: Path, errors: list[str]) -> None:
    reg_path = root / "capabilities" / "registry.yaml"
    if not reg_path.is_file():
        return
    reg = _yaml_load(reg_path.read_text(encoding="utf-8"))
    caps = reg.get("capabilities", []) if isinstance(reg, dict) else []
    active_names = {
        c.get("name") for c in caps if isinstance(c, dict) and c.get("status") == "active" and c.get("name")
    }

    for cap in caps:
        if not isinstance(cap, dict):
            continue
        rel_path = cap.get("path")
        if not rel_path:
            errors.append(f"[Check 8/Registry] Capability {cap.get('id')} missing 'path'")
            continue
        skill_path = root / rel_path
        if not skill_path.is_file():
            errors.append(f"[Check 8/Registry] Missing SKILL.md for {cap.get('id')}: {skill_path}")
            continue
        try:
            fm = parse_frontmatter(skill_path)
        except Exception as exc:
            errors.append(f"[Check 8/Registry] Failed to parse frontmatter for {skill_path}: {exc}")
            continue

        if fm.get("name") != cap.get("name"):
            errors.append(f"[Check 8/Registry] {skill_path}: frontmatter name '{fm.get('name')}' != registry '{cap.get('name')}'")
        if fm.get("capability_id") != cap.get("id"):
            errors.append(f"[Check 8/Registry] {skill_path}: frontmatter capability_id '{fm.get('capability_id')}' != registry '{cap.get('id')}'")
        if fm.get("privacy_tier") != cap.get("privacy_tier"):
            errors.append(f"[Check 8/Registry] {skill_path}: frontmatter privacy_tier '{fm.get('privacy_tier')}' != registry '{cap.get('privacy_tier')}'")

        related = fm.get("metadata", {}).get("hermes", {}).get("related_skills", [])
        if isinstance(related, list):
            for rel_skill in related:
                if rel_skill not in active_names:
                    errors.append(f"[Check 8/Registry] {skill_path}: related_skill '{rel_skill}' not active in registry.yaml")


def _skill_refs(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def check_top_level_skill_references(root: Path, errors: list[str]) -> None:
    """Validate top-level related_skills / requires_skills on skill SKILL.md frontmatter
    and registry.yaml entries against the active capability registry."""
    reg_path = root / "capabilities" / "registry.yaml"
    if not reg_path.is_file():
        return
    try:
        reg = _yaml_load(reg_path.read_text(encoding="utf-8"))
    except Exception:
        return
    caps = reg.get("capabilities", []) if isinstance(reg, dict) else []
    active_names = {
        c.get("name") for c in caps if isinstance(c, dict) and c.get("status") == "active" and c.get("name")
    }

    def check_refs(
        skill_path: Path,
        source: str,
        refs: list[Any],
        *,
        path_check: bool,
    ) -> None:
        for ref in refs:
            if not isinstance(ref, str) or not ref.strip():
                errors.append(f"[Check 12/Registry] {skill_path}: {source} entry is not a non-empty string")
                continue
            name = ref.strip()
            if path_check and ("/" in name or "\\" in name or name.endswith(".md")):
                candidate = root / name
                if not candidate.is_file():
                    errors.append(f"[Check 12/Registry] {skill_path}: {source} path '{ref}' does not exist")
                    continue
                name = candidate.parent.name
            if name not in active_names:
                errors.append(f"[Check 12/Registry] {skill_path}: {source} '{ref}' is not an active capability in registry.yaml")

    for cap in caps:
        if not isinstance(cap, dict):
            continue
        rel_path = cap.get("path")
        if not rel_path:
            continue
        skill_path = root / rel_path
        if not skill_path.is_file():
            continue
        try:
            fm = parse_frontmatter(skill_path)
        except Exception:
            continue

        meta = fm.get("metadata")
        hermes = meta.get("hermes") if isinstance(meta, dict) else {}
        related = fm.get("related_skills")
        if related is None:
            related = hermes.get("related_skills", []) if isinstance(hermes, dict) else []
        check_refs(skill_path, "top-level related_skills", _skill_refs(related), path_check=False)

        requires = fm.get("requires_skills")
        check_refs(skill_path, "top-level requires_skills", _skill_refs(requires), path_check=True)

        for source, key in (
            ("registry related_skills", "related_skills"),
            ("registry requires_skills", "requires_skills"),
        ):
            check_refs(skill_path, source, _skill_refs(cap.get(key)), path_check=(key == "requires_skills"))


def check_g4b_drift(root: Path, errors: list[str]) -> None:
    g4b_dir = root / "templates" / "g4b"
    if not g4b_dir.is_dir():
        return
    banned_tokens = ("davinci_runtime.py", "S1_GROUND_TRUTH", "mission-control/state.md", "ORBIS")
    for md_path in sorted(g4b_dir.glob("*.md")):
        text = md_path.read_text(encoding="utf-8")
        for token in banned_tokens:
            if token in text:
                errors.append(f"[Check 9/Drift] {md_path} contains banned v0.12 token '{token}'")


def check_galileo_knowledge_index(root: Path, errors: list[str]) -> None:
    index_path = root / "docs" / "knowledge" / "galileo-index.json"
    if not index_path.is_file():
        return
    schema_path = root / "config" / "schema" / "knowledge-index.schema.json"
    if not schema_path.is_file():
        errors.append(f"[Check 10/GALILEO] Missing schema: {schema_path}")
        return
    try:
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        data = json.loads(index_path.read_text(encoding="utf-8"))
        _make_validator(schema).validate(data)
    except Exception as exc:
        errors.append(f"[Check 10/GALILEO] Invalid {index_path}: {exc}")
        return

    if data.get("index_privacy_tier") != "tier-0-public":
        errors.append(
            f"[Check 10/GALILEO] {index_path}: index_privacy_tier must be 'tier-0-public' in MOVE Common"
        )
    for entry in data.get("entries", []):
        eid = entry.get("entry_id", "<unknown>")
        if entry.get("privacy_tier") in ("tier-1-personal-private", "tier-1-org-private"):
            errors.append(
                f"[Check 10/GALILEO] {index_path}: {entry.get('privacy_tier')} entry '{eid}' forbidden in MOVE Common"
            )
        if entry.get("drive_folder_tier") in ("tier-1-personal-private", "tier-1-org-private"):
            errors.append(
                f"[Check 10/GALILEO] {index_path}: {entry.get('drive_folder_tier')} drive_folder_tier on '{eid}' forbidden in MOVE Common"
            )


def check_ai_bus_contracts(root: Path, errors: list[str]) -> None:
    schema_dir = root / "config" / "schema"
    for schema_name in ("ai-bus-envelope.schema.json", "ai-bus-stamp.schema.json"):
        spath = schema_dir / schema_name
        if not spath.is_file():
            errors.append(f"[Check 11/AI-Bus] Missing schema: {spath}")
            continue
        try:
            parsed = json.loads(spath.read_text(encoding="utf-8"))
            if not isinstance(parsed, dict):
                errors.append(f"[Check 11/AI-Bus] Schema must be a JSON object: {spath}")
                continue
            try:
                jsonschema.Draft202012Validator.check_schema(parsed)
            except jsonschema.SchemaError as exc:
                errors.append(f"[Check 11/AI-Bus] Schema invalid against Draft 2020-12: {spath}: {exc.message}")
        except Exception as exc:
            errors.append(f"[Check 11/AI-Bus] Invalid JSON in {spath}: {exc}")

    # Scan AI Bus skills for literal private workspace paths or Drive folder IDs
    skills_dir = root / "capabilities" / "skills"
    ai_bus_skills = sorted(skills_dir.glob("move-ai-bus-*")) if skills_dir.is_dir() else []
    for skill_dir in ai_bus_skills:
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            continue
        text = skill_md.read_text(encoding="utf-8")
        for forbidden in ("tier-1-personal-private", "tier-1-org-private", "tier-2-secrets"):
            if forbidden in text and "tier-0-public" not in text:
                errors.append(
                    f"[Check 11/AI-Bus] {skill_md} references elevated privacy tier '{forbidden}' "
                    f"without tier-0-public scoping"
                )
        if re.search(r"C:\\src\\users\\[a-z0-9-]+\\", text, re.IGNORECASE):
            errors.append(f"[Check 11/AI-Bus] {skill_md} contains literal user workspace path (use placeholder)")
        if re.search(r"drive\.google\.com/drive/folders/[A-Za-z0-9_-]{15,}", text):
            errors.append(f"[Check 11/AI-Bus] {skill_md} contains literal Google Drive folder ID")

    charter_path = root / "docs" / "ai-bus" / "BUS_AGENTS.md"
    if not charter_path.is_file():
        errors.append(f"[Check 11/AI-Bus] Missing canonical Bus Charter: {charter_path}")
        return
    charter_text = charter_path.read_text(encoding="utf-8")
    if not charter_text.strip():
        errors.append(f"[Check 11/AI-Bus] Empty Bus Charter: {charter_path}")
    for forbidden in ("tier-1-personal-private", "tier-1-org-private"):
        if forbidden in charter_text:
            errors.append(f"[Check 11/AI-Bus] {charter_path} must remain tier-0-public only (found '{forbidden}')")
    if re.search(r"drive\.google\.com/drive/folders/[A-Za-z0-9_-]{15,}", charter_text):
        errors.append(f"[Check 11/AI-Bus] {charter_path} must not contain literal Google Drive folder IDs")


def check_ipc_contracts(root: Path, errors: list[str]) -> None:
    for schema_name in ("upgrade-request.schema.json", "acp-task-envelope.schema.json"):
        schema_path = root / "config" / "schema" / schema_name
        if not schema_path.is_file():
            errors.append(f"[Check 12/IPC] Missing schema: {schema_path}")
            continue
        try:
            parsed = json.loads(schema_path.read_text(encoding="utf-8"))
            if not isinstance(parsed, dict):
                errors.append(f"[Check 12/IPC] Schema must be a JSON object: {schema_path}")
                continue
            if schema_name == "acp-task-envelope.schema.json":
                jsonschema.Draft202012Validator.check_schema(parsed)
        except Exception as exc:
            errors.append(f"[Check 12/IPC] Invalid JSON/schema in {schema_path}: {exc}")

    protocol_doc = root / "governance" / "inter-agent-protocol.md"
    if not protocol_doc.is_file():
        errors.append(f"[Check 12/IPC] Missing inter-agent protocol standard: {protocol_doc}")
        return
    doc_text = protocol_doc.read_text(encoding="utf-8")
    if not doc_text.strip():
        errors.append(f"[Check 12/IPC] Empty inter-agent protocol standard: {protocol_doc}")
    for forbidden in ("C:\\Users\\", "C:/Users/", "C:\\src\\users\\", "C:/src/users/", "model_pools", "routing_rules.yaml"):
        if forbidden in doc_text:
            errors.append(f"[Check 12/IPC] Forbidden token '{forbidden}' in {protocol_doc}")


LEGACY_BLUEPRINTS_NO_RESEARCH_GATE: frozenset[str] = frozenset(
    {
        "BLUEPRINT_M02-agy-core-wiring.md",
        "BLUEPRINT_M03-remaining-skills.md",
        "BLUEPRINT_M04-consolidate-and-clean.md",
        "BLUEPRINT_M05-capability-realignment-and-docs.md",
        "BLUEPRINT_M06-move-tuneup-and-onboarding.md",
        "BLUEPRINT_M07-system-evaluator-and-live-eval.md",
        "BLUEPRINT_M08-mission-control-and-continuity.md",
        "BLUEPRINT_M10-move-2-1-unification.md",
        "BLUEPRINT_M11-zero-tax-guardrails-ipc-cockpit.md",
        "BLUEPRINT_M12-real-holon-dogfooding-and-layer0.md",
        "BLUEPRINT_M16-dual-deck-session-control.md",
        "BLUEPRINT_OI-a2a-acp-inter-agent-protocol.md",
        "BLUEPRINT_OI-ai-bus-lifecycle-dispose-reconcile.md",
        "BLUEPRINT_OI-async-ai-bus.md",
        "BLUEPRINT_OI-backlog-intake-and-triage.md",
        "BLUEPRINT_OI-davinci-holon-and-soul.md",
        "BLUEPRINT_OI-documentation-system.md",
        "BLUEPRINT_OI-galileo-holon-gdrive-index.md",
        "BLUEPRINT_OI-governance-plain-language-naming.md",
        "BLUEPRINT_OI-internal-naming-phase-1.md",
        "BLUEPRINT_OI-internal-naming-phase-2-2.md",
        "BLUEPRINT_OI-internal-naming-phase-2-3.md",
        "BLUEPRINT_OI-internal-naming-phase-2-4.md",
        "BLUEPRINT_OI-internal-naming-phase-2-5.md",
        "BLUEPRINT_OI-internal-naming-phase-2-6-remediation.md",
        "BLUEPRINT_OI-internal-naming-phase-2-6.md",
        "BLUEPRINT_OI-internal-naming-phase-2.md",
        "BLUEPRINT_OI-mcp-router-model-rules-vetting.md",
        "BLUEPRINT_OI-move-maintenance-visualizer.md",
        "BLUEPRINT_OI-move-ui-module.md",
        "BLUEPRINT_OI-participant-onboarding.md",
        "BLUEPRINT_OI-routing-maintenance-and-resource-audit.md",
        "BLUEPRINT_OI-seed-migration-seed-onboarding.md",
        "BLUEPRINT_OI-sync-tower-dual-deck-alignment.md",
        "BLUEPRINT_OI-topic-handoff-pilot.md",
    }
)

RULE12_TRACKED_PREFIXES = (
    "docs/",
    "continuity/",
    "governance/",
    "capabilities/",
    "scripts/",
    "config/",
    "apps/",
)
RULE12_PLACEHOLDER_VALUES = frozenset(
    {"tbd", "todo", "n/a", "na", "none", "null", "pending", "unknown", "-"}
)
RULE12_UNVERIFIED_MARKERS = (
    "UNVERIFIED — EXTERNAL RESEARCH SKIPPED",
    "UNVERIFIED - EXTERNAL RESEARCH SKIPPED",
)


def _lookup_blueprint_field(fm: dict[str, Any], cs: dict[str, Any], key: str) -> Any:
    """Return a frontmatter field, preferring corestream_state over top-level."""
    if key in cs and cs[key] is not None:
        return cs[key]
    return fm.get(key)


def check_rule12_research_gate(root: Path, target: list[str]) -> None:
    """Enforce Rule 12 pre-design research_ref/spike_ref or explicit UNVERIFIED stamp on blueprints."""
    blueprints_dir = root / "docs" / "blueprints"
    if not blueprints_dir.is_dir():
        return

    for bp_path in sorted(blueprints_dir.glob("BLUEPRINT_*.md")):
        if bp_path.name in LEGACY_BLUEPRINTS_NO_RESEARCH_GATE:
            continue

        try:
            fm = parse_frontmatter(bp_path)
        except Exception as exc:
            target.append(f"[Strict/Rule12] {bp_path}: failed to parse YAML frontmatter: {exc}")
            continue

        cs = fm.get("corestream_state", {}) if isinstance(fm.get("corestream_state"), dict) else {}

        valid_ref = False
        had_specific_error = False
        for field in ("research_ref", "spike_ref"):
            raw_val = _lookup_blueprint_field(fm, cs, field)
            if raw_val is None:
                continue
            if not isinstance(raw_val, str):
                target.append(f"[Strict/Rule12] {bp_path}: {field} must be a non-empty relative path string")
                had_specific_error = True
                break
            stripped = raw_val.strip()
            if not stripped or stripped.lower() in RULE12_PLACEHOLDER_VALUES:
                target.append(f"[Strict/Rule12] {bp_path}: {field} cannot be empty or placeholder '{stripped}'")
                had_specific_error = True
                break
            norm = stripped.replace("\\", "/")
            if re.match(r"^[A-Za-z]:[/\\]", stripped) or norm.startswith("/") or ".." in Path(norm).parts:
                target.append(
                    f"[Strict/Rule12] {bp_path}: {field} '{stripped}' must be a repo-relative path without '..'"
                )
                had_specific_error = True
                break
            if norm.startswith(RULE12_TRACKED_PREFIXES):
                if not (root / norm).is_file():
                    target.append(f"[Strict/Rule12] {bp_path}: {field} '{stripped}' does not exist on disk")
                    had_specific_error = True
                    break
            valid_ref = True
            break

        if valid_ref or had_specific_error:
            continue

        valid_stamp = False
        for field in ("research_status", "research_waiver"):
            raw_val = _lookup_blueprint_field(fm, cs, field)
            if not isinstance(raw_val, str):
                continue
            upper_val = raw_val.upper()
            matched_marker = next((m for m in RULE12_UNVERIFIED_MARKERS if m in upper_val), None)
            if not matched_marker:
                continue

            idx = upper_val.find(matched_marker)
            inline_reason = raw_val[idx + len(matched_marker) :].strip(" :-\u2014()\t\r\n")
            fallback_reason = ""
            for reason_key in ("research_waiver_reason", "unverified_reason"):
                cand = _lookup_blueprint_field(fm, cs, reason_key)
                if isinstance(cand, str) and cand.strip():
                    fallback_reason = cand.strip()
                    break

            reason = inline_reason or fallback_reason
            if reason and reason.lower() not in RULE12_PLACEHOLDER_VALUES:
                valid_stamp = True
                break
            target.append(
                f"[Strict/Rule12] {bp_path}: UNVERIFIED stamp requires a non-empty reason (inline after marker or via research_waiver_reason)"
            )
            had_specific_error = True
            break

        if not valid_stamp and not had_specific_error:
            target.append(
                f"[Strict/Rule12] {bp_path}: non-legacy blueprint must declare non-empty research_ref or spike_ref (under corestream_state or top-level), or explicit 'UNVERIFIED — EXTERNAL RESEARCH SKIPPED' stamp with reason"
            )


ENFORCEMENT_GATE_CUTOFF = "2026-12-29T15:00:00Z"
ENFORCEMENT_LAYERS = ("script", "hook", "verifier", "prose-only")


def check_blueprint_enforcement_gate(root: Path, target: list[str]) -> None:
    """Enforce enforcement_map and live_smoke_cmd on Blueprints created at/after cutoff."""
    blueprints_dir = root / "docs" / "blueprints"
    if not blueprints_dir.is_dir():
        return

    for bp_path in sorted(blueprints_dir.glob("BLUEPRINT_*.md")):
        try:
            fm = parse_frontmatter(bp_path)
        except Exception:
            continue
        cs = fm.get("corestream_state", {}) if isinstance(fm.get("corestream_state"), dict) else {}
        created_at = str(_lookup_blueprint_field(fm, cs, "created_at") or "")
        if not created_at or created_at < ENFORCEMENT_GATE_CUTOFF:
            continue

        emap = _lookup_blueprint_field(fm, cs, "enforcement_map")
        if not isinstance(emap, dict) or not emap:
            target.append(
                f"[Strict/BlueprintGate2] {bp_path}: 'enforcement_map' mapping required "
                "(label each invariant: script | hook | verifier | prose-only)"
            )
        else:
            for k, v in emap.items():
                val_s = str(v or "").strip().lower()
                if not val_s or not any(
                    val_s == layer or val_s.startswith(f"{layer}:") or val_s.startswith(f"{layer} ")
                    for layer in ENFORCEMENT_LAYERS
                ):
                    target.append(
                        f"[Strict/BlueprintGate2] {bp_path}: 'enforcement_map.{k}' must start with "
                        "script | hook | verifier | prose-only"
                    )

        smoke = _lookup_blueprint_field(fm, cs, "live_smoke_cmd")
        if not isinstance(smoke, str) or not smoke.strip() or smoke.strip().lower() in RULE12_PLACEHOLDER_VALUES:
            target.append(
                f"[Strict/BlueprintGate2] {bp_path}: 'live_smoke_cmd' must be a non-empty command string "
                "(exact live-caller check before Gate 4)"
            )


def check_strict_skill_and_quarantine(root: Path, target: list[str]) -> None:
    """Enforce <150-line SKILL.md budget, <=250-char description budget, clean skill root layout, mirror parity, and quarantine seal schemas."""
    legacy_over_150: set[str] = set()
    legacy_layout = {
        "systematic-debugging",
        "test-driven-development",
        "security-audit",
    }
    allowed_subdirs = {"references", "scripts", "assets", "examples", "templates"}

    skills_dir = root / "capabilities" / "skills"
    if skills_dir.is_dir():
        for skill_dir in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
            skill_name = skill_dir.name
            skill_md = skill_dir / "SKILL.md"
            if skill_md.is_file() and skill_name not in legacy_over_150:
                line_count = len(skill_md.read_text(encoding="utf-8").splitlines())
                if line_count > 150:
                    target.append(
                        f"[Strict/SkillBudget] {skill_md}: {line_count} lines exceeds 150-line entry SKILL.md budget"
                    )
            if skill_md.is_file():
                try:
                    fm = parse_frontmatter(skill_md)
                    desc = fm.get("description")
                    if isinstance(desc, str) and len(desc) > 250:
                        target.append(
                            f"[Strict/SkillDescBudget] {skill_md}: description length {len(desc)} exceeds 250-char budget"
                        )
                except Exception:
                    pass  # Frontmatter parse errors are reported by Check 8
            if skill_name not in legacy_layout:
                for entry in sorted(skill_dir.iterdir()):
                    if entry.is_dir():
                        if entry.name not in allowed_subdirs:
                            target.append(
                                f"[Strict/SkillLayout] {skill_dir}: unexpected directory '{entry.name}' at skill root"
                            )
                    elif entry.name != "SKILL.md":
                        target.append(
                            f"[Strict/SkillLayout] {skill_dir}: unexpected file '{entry.name}' at skill root"
                        )

        # Enforce byte-for-byte mirror parity across harness skill mirrors (.agents/skills, .hermes/skills)
        resolved_canonical = skills_dir.resolve()
        non_junction_mirrors = []
        for mirror_rel in (".agents/skills", ".hermes/skills"):
            mirror_dir = root / mirror_rel
            if mirror_dir.is_dir() and mirror_dir.resolve() != resolved_canonical:
                non_junction_mirrors.append((mirror_rel, mirror_dir))
        if non_junction_mirrors:
            canonical_files: dict[str, bytes] = {}
            for f in sorted(skills_dir.rglob("*")):
                if f.is_file():
                    canonical_files[f.relative_to(skills_dir).as_posix()] = f.read_bytes()
            for mirror_rel, mirror_dir in non_junction_mirrors:
                mirror_files: dict[str, bytes] = {}
                for f in sorted(mirror_dir.rglob("*")):
                    if f.is_file():
                        mirror_files[f.relative_to(mirror_dir).as_posix()] = f.read_bytes()
                for rel_path, content in canonical_files.items():
                    if rel_path not in mirror_files:
                        target.append(
                            f"[Strict/SkillMirrorParity] Missing in {mirror_rel}: {rel_path}"
                        )
                    elif mirror_files[rel_path] != content:
                        target.append(
                            f"[Strict/SkillMirrorParity] Byte drift in {mirror_rel}: {rel_path}"
                        )
                for rel_path in sorted(set(mirror_files) - set(canonical_files)):
                    target.append(
                        f"[Strict/SkillMirrorParity] Orphaned file in {mirror_rel} (not in capabilities/skills): {rel_path}"
                    )

    quarantine_dir = root / "continuity" / "quarantine"
    q_schema_path = root / "config" / "schema" / "quarantine-seal.schema.json"
    if quarantine_dir.is_dir():
        if not q_schema_path.is_file():
            target.append(f"[Strict/Quarantine] Missing schema: {q_schema_path}")
        else:
            q_schema = json.loads(q_schema_path.read_text(encoding="utf-8"))
            q_validator = _make_validator(q_schema)
            for seal_path in sorted(quarantine_dir.glob("*.json")):
                try:
                    seal_data = json.loads(seal_path.read_text(encoding="utf-8"))
                    q_validator.validate(seal_data)
                except Exception as exc:
                    target.append(f"[Strict/Quarantine] Invalid quarantine seal {seal_path}: {exc}")


def check_open_item_role_routing(root: Path, errors: list[str]) -> None:
    """Ensure registry role_kind values are valid and open items use active cap-* IDs."""
    reg_path = root / "capabilities" / "registry.yaml"
    if not reg_path.is_file():
        return
    reg = _yaml_load(reg_path.read_text(encoding="utf-8"))
    caps = reg.get("capabilities", []) if isinstance(reg, dict) else []
    valid_role_kinds = {"captain", "advisory", "delivery", "verifier", "tool"}
    active_ids: set[str] = set()
    for cap in caps:
        if not isinstance(cap, dict):
            continue
        cid = cap.get("id")
        if cap.get("status") == "active" and cid:
            active_ids.add(str(cid))
        rk = cap.get("role_kind")
        if rk is not None and rk not in valid_role_kinds:
            errors.append(
                f"[RoleRouting] capabilities/registry.yaml: invalid role_kind {rk!r} on {cid!r} "
                f"(allowed: {sorted(valid_role_kinds)})"
            )

    items_dir = root / "continuity" / "items"
    if not items_dir.is_dir():
        return
    for item_path in sorted(items_dir.glob("*.yaml")):
        try:
            item = _yaml_load(item_path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(item, dict) or item.get("lane") == "done":
            continue
        for field in ("accountable_role", "domain_lead"):
            val = item.get(field)
            if val is not None and str(val) not in active_ids:
                errors.append(
                    f"[RoleRouting] {item_path.relative_to(root)}: {field}={val!r} is not an active "
                    f"capability ID in capabilities/registry.yaml"
                )


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify MOVE 2.0 contracts.")
    parser.add_argument("--root", required=True, help="Path to MOVE Common repo (e.g. C:\\src\\move)")
    parser.add_argument("--strict", action="store_true", help="Enable strict contract verification")
    parser.add_argument("--naming-report", action="store_true", help="Display advisory naming results")
    parser.add_argument("--naming-base", default="HEAD")
    parser.add_argument("--naming-target", default="worktree")
    args = parser.parse_args()

    root = Path(args.root)
    if not root.is_dir():
        print(f"ERROR: --root does not exist or is not a directory: {root}", file=sys.stderr)
        return 2

    sibling_users_root = root.parent / "users"
    sibling_ivan = sibling_users_root / "ivan-bezich"

    self_path = Path(__file__).resolve()
    root_texts = _read_repo_texts_parallel(root, self_path)
    preloaded_map: dict[Path, list[tuple[Path, str]]] = {root: root_texts}
    if sibling_ivan.exists():
        preloaded_map[sibling_ivan] = _read_repo_texts_parallel(sibling_ivan, self_path)

    errors: list[str] = []
    warnings: list[str] = []
    check_required_files(root, errors)
    check_forbidden_files(root, errors)
    check_nested_git([root, sibling_ivan], errors)
    check_personal_intelligence_refs(root, errors, _preloaded_texts=root_texts)
    check_workspace_schemas(root, sibling_users_root, errors)
    check_secret_scan([root, sibling_ivan], errors, _preloaded_by_base=preloaded_map)
    check_private_vault_remotes(root, sibling_users_root, errors)
    check_continuity_contracts(root, errors)
    check_registry_parity(root, errors)
    check_open_item_role_routing(root, errors)
    check_top_level_skill_references(root, errors)
    check_g4b_drift(root, errors)
    check_galileo_knowledge_index(root, errors)
    check_ai_bus_contracts(root, errors)
    check_ipc_contracts(root, errors)
    check_strict_skill_and_quarantine(root, errors if args.strict else warnings)
    check_rule12_research_gate(root, errors if args.strict else warnings)
    check_blueprint_enforcement_gate(root, errors if args.strict else warnings)

    lessons_path = root / "docs" / "knowledge" / "lessons.json"
    if lessons_path.is_file():
        try:
            if __package__:
                from . import lesson_store as ls_mod
            else:
                import lesson_store as ls_mod
            ls_data = ls_mod.load_store(lessons_path)
            for ls_err in ls_mod.validate_store(ls_data):
                errors.append(f"[Lessons] {lessons_path}: {ls_err}")
        except Exception as exc:
            errors.append(f"[Lessons] {lessons_path}: {type(exc).__name__}: {exc}")

    # Plain-language governance check (promoted to --strict error in Wave 3).
    try:
        if __package__:
            from . import lint_plain_language as pl_lint
        else:
            import lint_plain_language as pl_lint
        pl_res = pl_lint.scan_workspace(root)
        if pl_res["total_findings"] > 0:
            summary = ", ".join(f"{k}={v}" for k, v in list(pl_res["by_code"].items())[:5])
            target_list = errors if args.strict else warnings
            tag = "[PlainLanguage]" if args.strict else "[PlainLanguage/Advisory]"
            target_list.append(
                f"{tag} {pl_res['total_findings']} findings across "
                f"{pl_res['files_with_findings']} active files ({summary}). "
                f"Run 'py -3 -B scripts/lint_plain_language.py' for details."
            )
    except Exception as exc:
        target_list = errors if args.strict else warnings
        target_list.append(f"[PlainLanguage] skipped ({type(exc).__name__})")

    if args.naming_report:
        try:
            if __package__:
                from . import validate_internal_naming as naming
            else:
                import validate_internal_naming as naming
            result = naming.evaluate(root, args.naming_base, args.naming_target)
            print(naming.render(result, "text"))
            if result["issues"]:
                print("WARNING: incomplete naming comparison", file=sys.stderr)
        except Exception as exc:
            print(f"WARNING: naming report unavailable ({type(exc).__name__})", file=sys.stderr)

    if warnings and not args.strict:
        print("MOVE CONTRACT WARNINGS (non-strict):", file=sys.stderr)
        for warn in warnings:
            print(f"  - {warn}", file=sys.stderr)

    if errors:
        print("MOVE CONTRACT VERIFICATION FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("MOVE CONTRACT VERIFICATION PASSED (strict=" + str(args.strict) + ")")
    return 0


if __name__ == "__main__":
    sys.exit(main())
