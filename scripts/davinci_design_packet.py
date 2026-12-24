"""Verify the local design roster and emit a read-only, public skill packet on stdout."""

import sys
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
ROLES = ("davinci", "solution-architect", "business-org-architect",
         "systems-analyst", "ai-systems-engineer", "product-manager")
REQUIRED = {"davinci", "business-org-architect", "ai-systems-engineer"}


def read_public(root, relative):
    source = root / relative
    if source.resolve(strict=True) != source:
        raise ValueError(f"Unexpected redirected path: {relative}")
    return source.read_text(encoding="utf-8")


def packet(root=ROOT):
    root = root.resolve()
    registry = "capabilities/registry.yaml"
    entries = yaml.safe_load(read_public(root, registry))["capabilities"]
    selected, files = [], {}
    roster = "capabilities/skills/davinci/references/primary-council-roster.md"
    menu = read_public(root, roster)
    for name in ROLES:
        cid = f"cap-{name}"
        path = f"capabilities/skills/{name}/SKILL.md"
        matches = [e for e in entries if e["id"] == cid or e["name"] == name]
        expected = dict(name=name, id=cid, status="active", path=path, privacy_tier="tier-0-public")
        if len(matches) != 1 or not expected.items() <= matches[0].items():
            raise ValueError(f"Missing, ambiguous or ineligible registry entry: {cid}")
        body = read_public(root, path)
        header, delimiter, _ = body.removeprefix("---\n").partition("\n---\n")
        if not body.startswith("---\n") or not delimiter:
            raise ValueError(f"Missing frontmatter: {cid}")
        meta = yaml.safe_load(header)
        if (meta["name"] != name
                or meta["capability_id"] != cid or meta["privacy_tier"] != "tier-0-public"
                or not meta.get("version")):
            raise ValueError(f"Invalid skill metadata: {cid}")
        if name in REQUIRED:
            if not {"codex", "hermes", "antigravity"}.issubset(meta["compatible_participants"]):
                raise ValueError(f"Incomplete participant coverage: {cid}")
            if name != "davinci" and cid not in menu:
                raise ValueError(f"Missing roster binding: {cid}")
        selected.append(expected)
        files[path] = body
    index = yaml.safe_dump({"capabilities": selected}, sort_keys=False)
    files[roster] = menu
    return f"--- {registry} (selected entries)\n{index}" + "".join(
        f"\n--- {path}\n{body}\n" for path, body in files.items()
    )


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(packet())
