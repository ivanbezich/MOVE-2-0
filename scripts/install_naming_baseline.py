"""Install the pinned 1.0.0 local naming baseline into an existing MOVE workspace."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

try:
    from . import check_application_naming as naming
except ImportError:  # pragma: no cover - direct script execution
    import check_application_naming as naming


def install_baseline(move_root: Path, dest_root: Path, *, dry_run: bool = False) -> dict:
    """Preflight the 1.0.0 bundle from move_root and install it into dest_root without overwriting."""
    src = naming.local_root(move_root)
    dst = naming.local_root(dest_root)
    bundle = naming.prepare_bundle(src)

    conflicts = [rel for rel in sorted(bundle) if (dst / rel).exists() or (dst / rel).is_symlink()]
    if conflicts:
        raise naming.Problem(f"existing_target:{conflicts[0]}", 1)

    if dry_run:
        return {
            "status": "dry_run",
            "dest": str(dst),
            "files": sorted(bundle),
            "count": len(bundle),
        }

    for rel, data in sorted(bundle.items()):
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    releases, default_release = naming.load_local(dst)
    return {
        "status": "installed",
        "dest": str(dst),
        "default_release": default_release,
        "releases": sorted(releases),
        "count": len(bundle),
    }


def main(argv: list[str] | None = None) -> int:
    parser = naming.Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument(
        "--move-root",
        default=str(Path(__file__).resolve().parent.parent),
        help="Path to MOVE Common root (defaults to repo root).",
    )
    parser.add_argument(
        "--dest",
        required=True,
        help="Existing target workspace root to install naming/ baseline into.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview files that would be installed without writing.",
    )
    try:
        args = parser.parse_args(argv)
        report = install_baseline(Path(args.move_root), Path(args.dest), dry_run=args.dry_run)
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0
    except Exception as exc:
        reason = exc.reason if isinstance(exc, naming.Problem) else (
            "missing_input" if isinstance(exc, FileNotFoundError) else "invalid_input"
        )
        print(json.dumps({"status": "error", "reason": reason}, indent=2, sort_keys=True))
        return exc.code if isinstance(exc, naming.Problem) else 2


if __name__ == "__main__":
    sys.exit(main())
