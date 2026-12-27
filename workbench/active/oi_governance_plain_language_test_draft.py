import pathlib
import unittest
import yaml


ROOT = pathlib.Path(__file__).resolve().parents[1]
GLOSSARY_PATH = ROOT / "governance" / "plain-language-glossary.yaml"

CANONICAL_CODES = (
    "DEC-06",
    "LAW-01",
    "LAW-02",
    "LAW-03",
    "LAW-04",
    "LAW-05",
    "LAW-06",
    "MC-TOPIC-01",
    "MC-TRUST-01",
    "MC-IDENTITY-01",
    "P-02",
    "G4b",
)


class PlainLanguageGlossaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = yaml.safe_load(GLOSSARY_PATH.read_text(encoding="utf-8"))

    def test_entries_present_and_non_empty(self) -> None:
        self.assertIsInstance(self.data, dict)
        entries = self.data.get("entries")
        self.assertIsInstance(entries, list)
        self.assertGreater(len(entries), 0)

    def test_unique_codes_and_required_fields(self) -> None:
        seen: set[str] = set()
        for entry in self.data["entries"]:
            code = entry.get("code")
            plain_name = entry.get("plain_name")
            meaning = entry.get("meaning")
            self.assertIsInstance(code, str)
            self.assertTrue(code.strip(), "code must be non-empty")
            self.assertNotIn(code, seen, f"Duplicate glossary code: {code}")
            seen.add(code)
            self.assertIsInstance(plain_name, str)
            self.assertTrue(plain_name.strip(), f"plain_name missing for {code}")
            self.assertIsInstance(meaning, str)
            self.assertTrue(meaning.strip(), f"meaning missing for {code}")

    def test_canonical_codes_and_law01_mapping(self) -> None:
        by_code = {entry["code"]: entry for entry in self.data["entries"]}
        for code in CANONICAL_CODES:
            self.assertIn(code, by_code, f"Missing canonical governance code: {code}")
        self.assertEqual(
            by_code["LAW-01"]["plain_name"],
            "Human Gate Approval Authority",
        )


if __name__ == "__main__":
    unittest.main()
