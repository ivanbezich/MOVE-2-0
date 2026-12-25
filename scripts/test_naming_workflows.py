"""Read-only Phase 2.3 instruction checks. These do not execute a harness."""
from pathlib import Path
import re
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]
STANDARD = ROOT / "governance/internal-naming.md"
LINK = re.compile(r"\[internal naming standard\]\(([^)]+)\)")

# Each group describes a separate obligation, not the entire prose of a skill.
GUIDANCE = {
    "systems-analyst": ("siblings", "inputs", "outputs", "authority", "routine edits"),
    "solution-architect": ("ownership", "native paths", "labels", "compatibility"),
    "ai-systems-engineer": ("authoritative declaration", "drift", "consumers", "advisory"),
    "business-org-architect": ("decision authority", "assignments", "no permissions"),
    "author-skill": ("proposed slug", "sibling", "complete draft", "explicit user approval"),
    "import-skill": ("upstream id", "local slug", "unverified", "explicit approval"),
    "execution-blueprint-planner": ("omit this line", "rollback", "native representation"),
    "implementation-guard": ("--naming-report", "--naming-target index", "--naming-base",
                          "advisory", "unverified", "strict failures", "routine edits"),
    "system-evaluator": ("comprehension", "semantic judgment", "unverified", "walkthroughs"),
    "harvest": ("synonyms", "existing topics", "approval", "never promote vocabulary"),
    "davinci": ("skip naming calls", "one redirect", "per output", "atomic skills",
                "without invoking", "no implementation authority"),
}


def path_for(slug):
    return ROOT / "capabilities/skills" / slug / "SKILL.md"


def check_skill(slug, text, entry):
    header, body = text.split("---\n", 2)[1:]
    meta = yaml.safe_load(header)
    errors = set()
    if (entry["status"] != "active" or meta["name"] != slug or
            meta["capability_id"] != entry["id"] or ROOT / entry["path"] != path_for(slug)):
        errors.add("registration")
    if len(text.splitlines()) >= 150:
        errors.add("line budget")
    if meta.get("requires_skills"):
        errors.add("child dependency")
    links = LINK.findall(body)
    if not links or not STANDARD.is_file() or any(
            (path_for(slug).parent / link).resolve() != STANDARD.resolve() for link in links):
        errors.add("policy link")
    normalized = " ".join(body.casefold().split())
    for concept in GUIDANCE[slug]:
        if concept not in normalized:
            errors.add(concept)
    if slug in ("author-skill", "import-skill"):
        approval = r"explicit (?:user )?approval"
        if not any("draft" in line and re.search(approval, line)
                   for line in body.casefold().splitlines()):
            errors.add("draft approval")
    return errors


class WorkflowGuidanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = yaml.safe_load(
            (ROOT / "capabilities/registry.yaml").read_text(encoding="utf-8"))["capabilities"]

    def check(self, slug, mutate=lambda s: s):
        entry, = [item for item in self.registry if item["name"] == slug]
        text = path_for(slug).read_text(encoding="utf-8")
        return check_skill(slug, mutate(text), entry)

    def test_coverage(self):
        self.assertEqual(len(GUIDANCE), 11)
        for slug in GUIDANCE:
            with self.subTest(skill=slug):
                self.assertEqual(self.check(slug), set())

    def test_missing_policy_link(self):
        errors = self.check("systems-analyst", lambda text: LINK.sub("the policy", text))
        self.assertIn("policy link", errors)

    def test_forbidden_child(self):
        errors = self.check("ai-systems-engineer", lambda text: text.replace(
            "---\n", "---\nrequires_skills: [internal-naming]\n", 1))
        self.assertIn("child dependency", errors)

    def test_missing_draft_approval(self):
        for slug in ("author-skill", "import-skill"):
            with self.subTest(skill=slug):
                errors = self.check(slug, lambda text: re.sub(
                    r"explicit (?:user )?approval", "notification", text, flags=re.I))
                self.assertIn("draft approval", errors)


if __name__ == "__main__":
    unittest.main()
