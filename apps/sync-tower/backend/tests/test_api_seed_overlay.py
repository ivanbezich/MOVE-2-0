"""Pytest suite for Sync-Tower read-only local S.E.E.D. overlay endpoint."""

from __future__ import annotations

import os
import time
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app


def _write_seed(path: Path, cid: str, title: str, stage: str = "ready", resolution: str = "", promoted_to: str = "", body_secret: str = "PRIVATE_BODY_NEVER_EXPOSE") -> None:
    path.write_text(
        f"---\n"
        f"id: {cid}\n"
        f'title: "{title}"\n'
        f"stage: {stage}\n"
        f"priority: high\n"
        f"spark: pain\n"
        f"kind: architecture\n"
        f"target_holon: move\n"
        f"work_mode: continuous\n"
        f"horizon: next\n"
        f"roadmap_ref: M16\n"
        f"appetite: s\n"
        f"privacy_tier: tier-1-personal-private\n"
        f'resolution: "{resolution}"\n'
        f'promoted_to: "{promoted_to}"\n'
        f"updated: 2026-12-27\n"
        f"---\n\n# {cid}\n\n{body_secret}\n",
        encoding="utf-8",
    )


def test_seed_overlay_unconfigured_returns_empty(monkeypatch) -> None:
    monkeypatch.delenv("SEED_VAULT", raising=False)
    client = TestClient(create_app())
    resp = client.get("/api/seed-overlay")
    assert resp.status_code == 200
    data = resp.json()
    assert data["configured"] is False
    assert data["items"] == []


def test_seed_overlay_frontmatter_only_and_mtime_invalidation(monkeypatch, tmp_path: Path) -> None:
    concepts = tmp_path / "concepts"
    concepts.mkdir(parents=True)
    (tmp_path / "manifest.yaml").write_text("mode: private-vault\n", encoding="utf-8")
    seed_file = concepts / "SEED-001-test.md"
    _write_seed(seed_file, "SEED-001", "Test Seed Concept", stage="ready")

    monkeypatch.setenv("SEED_VAULT", str(tmp_path))
    client = TestClient(create_app())

    r1 = client.get("/api/seed-overlay")
    assert r1.status_code == 200
    raw_text = r1.text
    assert "PRIVATE_BODY_NEVER_EXPOSE" not in raw_text
    d1 = r1.json()
    assert d1["configured"] is True
    assert d1["vault_mode"] == "private-vault"
    assert d1["counts"]["ready"] == 1
    assert d1["items"][0]["work_mode"] == "continuous"
    assert d1["items"][0]["roadmap_ref"] == "M16"

    # Mutate file to closed/promoted and bump mtime
    time.sleep(0.02)
    _write_seed(seed_file, "SEED-001", "Test Seed Concept", stage="closed", resolution="promoted", promoted_to="move:OI-test")
    st = seed_file.stat()
    os.utime(seed_file, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000))

    r2 = client.get("/api/seed-overlay")
    assert r2.status_code == 200
    d2 = r2.json()
    assert d2["counts"]["promoted"] == 1
    assert d2["items"][0]["stage"] == "closed"
    assert d2["items"][0]["promoted_to"] == "move:OI-test"
