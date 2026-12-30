#!/usr/bin/env python3
"""Opt-in local deterministic Git Hook installer and <2s pre-commit / pre-push guardrails."""

from __future__ import annotations

import argparse
import fnmatch
import os
import re
import subprocess
import sys
from pathlib import Path

import yaml

_YAML_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

HOOK_MARKER = "# MOVE-MANAGED-HOOK"

LEGACY_OVER_150_SKILLS: set[str] = set()

BEHAVIORAL_PRE_COMMIT_PATTERNS = (
    "scripts/*.py",
    "scripts/*.ps1",
    "scripts/*.sh",
    "capabilities/skills/*/SKILL.md",
    "capabilities/skills/*/scripts/*.py",
    "governance/*.md",
    "governance/*.yaml",
    "governance/*.json",
    "config/schema/*.json",
)

SECRET_PATTERNS = (
    ("OpenAI-style key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("GitHub OAuth token", re.compile(r"\bgho_[A-Za-z0-9]{20,}\b")),
    ("GitHub PAT", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("GitHub App token", re.compile(r"\bgh[sr]_[A-Za-z0-9]{20,}\b")),
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private Key Block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
)


def _git(repo_root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo_root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def _render_shim(hook_mode: str, script_path: Path) -> str:
    script_posix = script_path.resolve().as_posix()
    return (
        "#!/usr/bin/env sh\n"
        f"{HOOK_MARKER}\n"
        "REPO_ROOT=\"$(git rev-parse --show-toplevel 2>/dev/null || pwd)\"\n"
        "if command -v py >/dev/null 2>&1; then\n"
        f"  exec py -3 -B \"{script_posix}\" --root \"$REPO_ROOT\" {hook_mode}\n"
        "elif command -v python3 >/dev/null 2>&1; then\n"
        f"  exec python3 -B \"{script_posix}\" --root \"$REPO_ROOT\" {hook_mode}\n"
        "else\n"
        "  echo \"ERROR: Python 3 not found for MOVE deterministic git hook.\" >&2\n"
        "  exit 1\n"
        "fi\n"
    )


def check_pre_commit(repo_root: Path) -> tuple[bool, list[str]]:
    """Run <2s deterministic pre-commit checks on staged files."""
    errors: list[str] = []
    res = _git(repo_root, "diff", "--cached", "--name-only", "--diff-filter=ACM")
    if res.returncode != 0:
        return False, [f"git diff --cached failed: {res.stderr.strip()}"]

    staged_paths = [line.strip() for line in res.stdout.splitlines() if line.strip()]
    profile_approved = os.environ.get("MOVE_PROFILE_WRITE_APPROVED") == "1"

    for rel_path in staged_paths:
        norm = rel_path.replace("\\", "/")
        if (norm.startswith("profile/") or "/profile/" in norm) and not profile_approved:
            errors.append(
                f"[profile_write] Staged edit to '{norm}' blocked: set MOVE_PROFILE_WRITE_APPROVED=1 after Principal approval."
            )

        blob_raw = subprocess.run(
            ["git", "-C", str(repo_root), "show", f":{rel_path}"],
            capture_output=True,
            check=False,
        )
        if blob_raw.returncode != 0 or not blob_raw.stdout:
            continue
        if norm.lower().endswith((".json", ".yaml", ".yml", ".md")) and blob_raw.stdout.startswith(b"\xef\xbb\xbf"):
            errors.append(
                f"[UTF8-BOM] Staged file '{norm}' starts with a UTF-8 BOM (EF BB BF). "
                "Rewrite without BOM (e.g. Python or UTF8Encoding($false))."
            )
        content = blob_raw.stdout.decode("utf-8", errors="replace")

        for label, pattern in SECRET_PATTERNS:
            if pattern.search(content):
                errors.append(f"[SecretScan] Possible {label} detected in staged file '{norm}'.")

        m = re.match(r"^capabilities/skills/([^/]+)/SKILL\.md$", norm)
        if m:
            skill_name = m.group(1)
            if skill_name not in LEGACY_OVER_150_SKILLS:
                line_count = len(content.splitlines())
                if line_count > 150:
                    errors.append(
                        f"[SkillBudget] '{norm}' has {line_count} lines (max 150 for entry SKILL.md)."
                    )

    # Blocking continuity ledger parity check when items or events.jsonl are staged (<2s)
    compiler_script = repo_root / "scripts" / "compile_mission_control.py"
    touches_ledger = any(
        p.replace("\\", "/") == "continuity/events.jsonl"
        or (p.replace("\\", "/").startswith("continuity/items/") and p.endswith((".yaml", ".yml")))
        for p in staged_paths
    )
    if touches_ledger and compiler_script.is_file():
        c_res = subprocess.run(
            [sys.executable, "-B", str(compiler_script), "--root", str(repo_root), "--verify"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if c_res.returncode != 0:
            raw_lines = [
                ln.strip().lstrip("- ").strip()
                for ln in (c_res.stdout + "\n" + c_res.stderr).splitlines()
                if ln.strip() and not ln.strip().startswith("MISSION CONTROL VERIFY FAILED")
            ]
            blocking_lines = [
                ln
                for ln in raw_lines
                if not ln.startswith("Missing compiled snapshot:")
                and not ln.startswith("Snapshot mismatch in fields:")
            ]
            for ln in blocking_lines:
                errors.append(f"[LedgerParity] {ln}")

    # Downstream impact + conditional behavioral gate:
    # - Non-behavioral commits (docs, staging, continuity) stay <2s advisory.
    # - Behavioral commits (scripts/, capabilities/skills/, governance/, config/schema/)
    #   block locally on verify_move_contracts --strict, smoke tests, and consumer alignment.
    gate_script = repo_root / "scripts" / "deployment_gate.py"
    dep_map = repo_root / "config" / "dependency-map.yaml"
    if staged_paths and gate_script.is_file() and dep_map.is_file():
        norm_staged = [p.replace("\\", "/").lstrip("./") for p in staged_paths]
        touches_behavioral = any(
            fnmatch.fnmatch(p, pat)
            for p in norm_staged
            for pat in BEHAVIORAL_PRE_COMMIT_PATTERNS
        )
        gate_args = [sys.executable, "-B", str(gate_script), "--root", str(repo_root), "--mode", "pre-commit"]
        if touches_behavioral:
            gate_args.append("--enforce-behavioral")
        else:
            gate_args.append("--skip-contracts")
        g_res = subprocess.run(
            gate_args,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        for line in (g_res.stdout + "\n" + g_res.stderr).splitlines():
            s = line.strip()
            if "WARN:" in s:
                print(line, file=sys.stderr)
            if touches_behavioral and g_res.returncode != 0 and s.startswith("FAIL:"):
                errors.append(f"[DeploymentGate] {s[5:].strip()}")
        if touches_behavioral and g_res.returncode != 0 and not any(
            e.startswith("[DeploymentGate]") for e in errors
        ):
            errors.append(f"[DeploymentGate] deployment_gate.py --enforce-behavioral failed (exit {g_res.returncode}).")

    return len(errors) == 0, errors


def check_pre_push(repo_root: Path) -> tuple[bool, list[str]]:
    """Run <2s deterministic pre-push checks (Private Vault Local-Only Boundary ban and remote credential check)."""
    errors: list[str] = []
    manifest_path = repo_root / "manifest.yaml"
    if manifest_path.is_file():
        try:
            manifest = yaml.load(manifest_path.read_text(encoding="utf-8"), Loader=_YAML_LOADER)
        except Exception as exc:
            errors.append(f"[PrivateVault] Failed to parse {manifest_path}: {exc}")
            manifest = None
        if isinstance(manifest, dict) and manifest.get("mode") == "private-vault":
            errors.append(
                f"[PrivateVault] Push blocked: '{repo_root}' has mode: private-vault and must remain local-only."
            )

    remote_res = _git(repo_root, "remote", "-v")
    if remote_res.returncode == 0:
        for line in remote_res.stdout.splitlines():
            if re.search(r"https?://[^/\s:@]+:[^/\s@]+@", line) or re.search(
                r"https?://(?:gh[oprs]_|github_pat_)[^/\s@]+@", line
            ):
                errors.append("[SecretScan] Embedded credential detected in git remote URL.")
                break

    # Blocking SCRIBA check: ensure HEAD (and any unpushed commits) carry Agent: and Item: trailers
    unpushed_res = _git(repo_root, "rev-list", "@{u}..HEAD")
    if unpushed_res.returncode == 0:
        commit_shas = [s.strip() for s in unpushed_res.stdout.splitlines() if s.strip()]
    else:
        head_sha = _git(repo_root, "rev-parse", "HEAD")
        commit_shas = [head_sha.stdout.strip()] if head_sha.returncode == 0 and head_sha.stdout.strip() else []
    for sha in commit_shas:
        msg_res = _git(repo_root, "log", "-1", "--format=%B", sha)
        if msg_res.returncode != 0 or not msg_res.stdout.strip():
            continue
        msg_text = msg_res.stdout
        missing_trailers = [t for t in ("Agent:", "Item:") if not re.search(rf"^{t}\s+\S+", msg_text, re.MULTILINE)]
        if missing_trailers:
            errors.append(
                f"[SCRIBA] Commit {sha[:7]} missing required trailer(s): {', '.join(missing_trailers)}."
            )

    # Blocking post-build deployment gate & downstream consumer sweep
    gate_script = repo_root / "scripts" / "deployment_gate.py"
    dep_map = repo_root / "config" / "dependency-map.yaml"
    if gate_script.is_file() and dep_map.is_file():
        g_res = subprocess.run(
            [sys.executable, "-B", str(gate_script), "--root", str(repo_root), "--mode", "pre-push"],
            capture_output=True,
            text=True,
            check=False,
        )
        if g_res.returncode != 0:
            for line in (g_res.stdout + "\n" + g_res.stderr).splitlines():
                s = line.strip()
                if s.startswith("FAIL:"):
                    errors.append(f"[DeploymentGate] {s[5:].strip()}")
            if not any(e.startswith("[DeploymentGate]") for e in errors):
                errors.append(f"[DeploymentGate] deployment_gate.py failed (exit {g_res.returncode}).")

    return len(errors) == 0, errors


def install_hooks(
    repo_root: Path,
    hooks_dir: Path | None = None,
    dry_run: bool = False,
) -> list[str]:
    target_dir = hooks_dir or (repo_root / ".git" / "hooks")
    script_path = Path(__file__).resolve()
    actions: list[str] = []

    if not dry_run:
        target_dir.mkdir(parents=True, exist_ok=True)

    for hook_name, flag in (("pre-commit", "--check-pre-commit"), ("pre-push", "--check-pre-push")):
        hook_file = target_dir / hook_name
        shim = _render_shim(flag, script_path)
        if dry_run:
            actions.append(f"[DRY-RUN] Would write {hook_file} ({hook_name} -> {flag})")
            continue
        hook_file.write_text(shim, encoding="utf-8", newline="\n")
        try:
            hook_file.chmod(0o755)
        except OSError:
            pass
        actions.append(f"Installed {hook_file}")

    return actions


def uninstall_hooks(
    repo_root: Path,
    hooks_dir: Path | None = None,
    dry_run: bool = False,
) -> list[str]:
    target_dir = hooks_dir or (repo_root / ".git" / "hooks")
    actions: list[str] = []

    for hook_name in ("pre-commit", "pre-push"):
        hook_file = target_dir / hook_name
        if not hook_file.is_file():
            actions.append(f"Skipped {hook_file} (not present)")
            continue
        text = hook_file.read_text(encoding="utf-8", errors="replace")
        if HOOK_MARKER not in text:
            actions.append(f"Skipped {hook_file} (not MOVE-managed)")
            continue
        if dry_run:
            actions.append(f"[DRY-RUN] Would remove {hook_file}")
            continue
        hook_file.unlink()
        actions.append(f"Removed {hook_file}")

    return actions


def main() -> int:
    parser = argparse.ArgumentParser(description="Install or run MOVE 2.1 local deterministic git hooks.")
    parser.add_argument(
        "--root",
        default=str(Path(__file__).resolve().parent.parent),
        help="Path to git repository root",
    )
    parser.add_argument("--hooks-dir", default=None, help="Optional override for .git/hooks directory")
    parser.add_argument("--dry-run", action="store_true", help="Print planned actions without writing")
    parser.add_argument("--uninstall", action="store_true", help="Remove MOVE-managed hooks")
    parser.add_argument("--check-pre-commit", action="store_true", help="Run pre-commit deterministic checks")
    parser.add_argument("--check-pre-push", action="store_true", help="Run pre-push deterministic checks")
    args = parser.parse_args()

    repo_root = Path(args.root).resolve()
    hooks_dir = Path(args.hooks_dir).resolve() if args.hooks_dir else None

    if args.check_pre_commit:
        ok, errs = check_pre_commit(repo_root)
        if not ok:
            print("MOVE PRE-COMMIT BLOCKED:", file=sys.stderr)
            for err in errs:
                print(f"  - {err}", file=sys.stderr)
            return 1
        return 0

    if args.check_pre_push:
        ok, errs = check_pre_push(repo_root)
        if not ok:
            print("MOVE PRE-PUSH BLOCKED:", file=sys.stderr)
            for err in errs:
                print(f"  - {err}", file=sys.stderr)
            return 1
        return 0

    if args.uninstall:
        for line in uninstall_hooks(repo_root, hooks_dir=hooks_dir, dry_run=args.dry_run):
            print(line)
        return 0

    for line in install_hooks(repo_root, hooks_dir=hooks_dir, dry_run=args.dry_run):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
