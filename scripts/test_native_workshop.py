import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from scripts.native_workshop import Artifact, preflight


class ArtifactTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.model = self.make("synthetic", b"GGUF\x03\0\0\0fixture")
        self.library = self.make("library", b"MZfixture")

    def make(self, name, payload):
        path = self.root / name
        path.write_bytes(payload)
        return Artifact(path, hashlib.sha256(payload).hexdigest())

    def test_missing_abi(self):
        gaps = preflight(self.model, self.library)
        self.assertIn("missing_interface", gaps)
        self.assertIn("missing_dependency_inventory", gaps)

    def test_matching_bytes_never_authorize(self):
        gaps = preflight(self.model, self.library, self.make("header", b"fixture"),
                         [self.make("dep", b"MZfixture")])
        self.assertEqual(gaps, ("unverified_abi", "unverified_worker_boundary"))

    def test_changed_artifact(self):
        self.library.path.write_bytes(b"MZmodified")
        with self.assertRaisesRegex(ValueError, "drift"):
            preflight(self.model, self.library)

    def test_invalid_model(self):
        with self.assertRaisesRegex(ValueError, "format"):
            preflight(self.library, self.library)


@unittest.skipUnless(sys.platform == "win32", "Windows token checks")
class WindowsTests(unittest.TestCase):
    def test_failed_token_query_does_not_resume(self):
        from scripts import native_workshop_windows as win
        with patch.object(win, "verify", side_effect=OSError("unknown restrictions")), \
                patch.object(win.k, "ResumeThread") as resume:
            with self.assertRaises(OSError):
                win.run_canary(None, None, None, None, None)
            resume.assert_not_called()

    def test_unexpected_sid_denied(self):
        from scripts import native_workshop_windows as win
        with patch.object(win, "a") as api, patch.object(win, "k"), \
                patch.object(win, "token_info", return_value=win.c.create_string_buffer(16)):
            api.EqualSid.return_value = 0
            with self.assertRaisesRegex(PermissionError, "wrong container SID"):
                win.verify(None, None)
