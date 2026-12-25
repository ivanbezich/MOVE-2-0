"""Offline artifact checks only. Never load a DLL or start an inference service."""
from dataclasses import dataclass
import hashlib
from pathlib import Path
import re


@dataclass(frozen=True)
class Artifact:
    path: Path
    sha256: str

    def verify(self, prefix):
        if not re.fullmatch("[0-9a-f]{64}", self.sha256):
            raise ValueError("invalid digest")
        if not self.path.is_file() or self.path.is_symlink():
            raise ValueError("expected regular file")
        with self.path.open("rb") as source:
            if source.read(len(prefix)) != prefix:
                raise ValueError("unexpected format")
            source.seek(0)
            if hashlib.file_digest(source, "sha256").hexdigest() != self.sha256:
                raise ValueError("artifact drift")


def preflight(model, library, header=None, dependencies=()):
    """Pins come from the harness. Byte matches alone cannot qualify a native ABI."""
    model.verify(b"GGUF\x03\x00\x00\x00")
    library.verify(b"MZ")
    gaps = []
    if header is None:
        gaps.append("missing_interface")
    else:
        header.verify(b"")
    if not dependencies:
        gaps.append("missing_dependency_inventory")
    for dependency in dependencies:
        dependency.verify(b"MZ")
    # No approved ABI pairing or independent runtime evidence exists for this build.
    # These are deliberately not caller-supplied booleans.
    return tuple(gaps + ["unverified_abi", "unverified_worker_boundary"])
