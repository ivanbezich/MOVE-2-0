"""Unit tests for cap-devops-pod skill contracts and coordinated seat parity."""

from __future__ import annotations

import unittest
from pathlib import Path

import yaml


MOVE_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = MOVE_ROOT / "capabilities" / "skills" / "devops-pod"
SKILL_MD = SKILL_DIR / "SKILL.md"
REGISTRY_YAML = MOVE_ROOT / "capabilities" / "registry.yaml"

REQUIRED_SEATS = (
    "cap-devops-pod",
    "cap-ux-ui-engineer",
    "cap-deployment-operations",
    "cap-solution-architect",
    "cap-implementation-guard",
    "cap-test-driven-development",
    "cap-systematic-debugging",
    "cap-git-worktree-isolation",
    "cap-completion-verifier",
    "cap-security-audit",
    "cap-scriba",
)


class TestDevopsPod(unittest.TestCase):
    def test_skill_md_line_budget_and_frontmatter(self) -> None:
        self.assertTrue(SKILL_MD.is_file(), f"Missing {SKILL_MD}")
        text = SKILL_MD.read_text(encoding="utf-8")
        lines = text.splitlines()
        self.assertLess(len(lines), 150, f"SKILL.md must be <150 lines, got {len(lines)}")
        self.assertIn("capability_id: cap-devops-pod", text)
        self.assertIn("privacy_tier: tier-0-public", text)
        self.assertIn("zero personal-intelligence dependency", text)

    def test_references_present_and_complete(self) -> None:
        ref = SKILL_DIR / "references" / "stage-handoff-contracts.md"
        self.assertTrue(ref.is_file(), f"Missing {ref}")
        body = ref.read_text(encoding="utf-8")
        for token in (
            "Policy-Before-Action",
            "Spec-Grounded CIV",
            "GitOps Safety Anchor",
            "Rollback Plan",
            "Agent Intent Logs",
        ):
            self.assertIn(token, body)

    def test_coordinated_seats_active_in_registry(self) -> None:
        data = yaml.safe_load(REGISTRY_YAML.read_text(encoding="utf-8"))
        active_ids = {
            entry["id"]
            for entry in data.get("capabilities", [])
            if entry.get("status") == "active"
        }
        for seat in REQUIRED_SEATS:
            self.assertIn(seat, active_ids, f"Missing active seat {seat} in registry.yaml")


if __name__ == "__main__":
    unittest.main()
