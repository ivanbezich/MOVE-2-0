# Cross-Harness Clickable Artifact Links (`scripts/artifact_links.py`)

**Canonical Convention (`OI-artifact-inspection-links`, Q1–Q4):**
- Always anchor every artifact reference on its **plain repo-relative path** (universal across desktop IDEs, CLIs, and remote sessions).
- Pair with a local `file:///` Markdown link for desktop IDE chat surfaces (Antigravity IDE).
- Include a rendered Sync-Tower preview link (`http://127.0.0.1:8787/?tab=drafts&draft=<url-encoded-rel-path>`) **only** when Sync-Tower `/api/health` is verified reachable **and** the path sits inside an allowed read-only root (`workbench`, `docs/blueprints`, `docs/architecture`, `docs/reference`, `docs/knowledge`, `continuity/receipts`) with an allowed suffix (`.md`, `.yaml`, `.yml`, `.json`).
- **Usage:**
  - Live probe (omits Sync-Tower link automatically if offline or ineligible): `py -3 -B scripts/artifact_links.py <rel-path>`
  - Offline / no-probe mode: `py -3 -B scripts/artifact_links.py <rel-path> --offline`
  - Machine-readable payload: `py -3 -B scripts/artifact_links.py <rel-path> --json`
- **Desktop Harness Rendering Notes (Slice 4):**
  - **Antigravity IDE:** Renders `[label](file:///...)`, inline repo-relative path, and `[Preview in Sync-Tower](http://127.0.0.1:8787/?tab=drafts&draft=...)` as clickable links.
  - **Hermes CLI (`rich.markdown.Markdown`):** Renders the `http://127.0.0.1:8787/?tab=drafts&draft=...` link as an OSC 8 clickable hyperlink and displays the inline repo-relative path cleanly; `file:///` Markdown links degrade to literal text (non-clickable in `markdown-it-py`).
  - **Codex CLI:** Preserves plain repo-relative path and verified Sync-Tower `http://` URLs; interactive terminal click-through depends on host terminal hyperlink support (e.g., Windows Terminal Ctrl+Click).
