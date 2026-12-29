---
blueprint_id: "BP-sync-tower-resources-and-bridges-hub"
commission_id: "SA-COMM-sync-tower-resources-hub-001"
status: "draft_pending_principal_decisions"
version: "0.1.0"
author_role: "cap-solution-architect"
accountable_approver: "Principal (Ivan) via DAVINCI"
active_workspace: "move"
privacy_tier: "tier-0-public"
execution_mode: "governed"
approval_state: "pending_principal_decisions"
created_at: "2026-12-29"
---

# Blueprint — Sync-Tower Resources, Registries & Bridges Hub (`OI-sync-tower-resources-and-bridges-hub`)

> **Design-Only Artifact:** Contracts, schemas, and endpoint specifications below are **proposed designs** for DAVINCI / Principal review—not deployed runtime evidence. Planned acceptance checks are **not yet executed**.

---

## 1. Decision Record & Commission Scope

### 1.1 Outcome & Open Decision
Determine whether and how **Sync-Tower** (`apps/sync-tower-mvp/`, `http://127.0.0.1:8787`) should add a unified **Resources & Bridges** hub view exposing structured, read-only visibility into MOVE's registries/catalogs and live bridge/channel health without leaking `tier-1-personal-private` data or Tier-2 secret values into `C:\src\move` (`tier-0-public`).

### 1.2 Scope & Non-Goals
- **In Scope:**
  - Read-only visibility into:
    - **Active-workspace Resource Catalog** (`<active_move_root>/resources.json`, strictly scoped to the active workspace—never cross-reading personal `resources.json` when `move-common` is active)
    - **Capabilities Registry** (`capabilities/registry.yaml`)
    - **Workspace / Holon Descriptors** (`workspaces/descriptors/*.yaml`)
    - **Harness Manifests** (`config/manifests/*.yaml`)
    - **Docs Staleness Catalog** (`docs/catalog.yaml`)
    - **GALILEO Knowledge Index** (`docs/knowledge/galileo-index.json`)
  - **Bridges & Channels** panel showing live status, safe deep-links, non-secret environment variable presence checks (`env_present: true | false`, never values), and copy-to-clipboard CLI command chips for:
    - **WhatsApp Baileys Bridge** (`move-comms-hub.service`)
    - **Email Bridge** (`move-email-bridge.service`)
    - **MOVE Async AI Bus** (`continuity/views/ai-bus-intake-status.json`)
    - **Ollama Q1 Nodes** (`local-ollama`, `oracle-ollama-arm-01`, `kaggle` via existing `COMMS_HUB_*` / `OLLAMA_*` env presence + loopback/health probes)
- **Explicit Non-Goals:**
  - **Zero Secret Values:** Never read, return, log, or display secret values (only boolean `env_present` for named `${VAR_NAME}` keys).
  - **Zero Tier-1 Cross-Plane Leakage (`LAW-06`):** Never auto-read `C:\src\users\ivan-bezich\resources.json` when active workspace is `move-common` (`tier-0-public`).
  - **Zero Autonomous Mutations / Sends:** Strictly read-only; no editing `resources.json`, no starting/stopping services, no sending messages, and no new public ports.
  - **No `<iframe>` Embeds by Default:** Use safe external deep-links (`target="_blank" rel="noopener noreferrer"`), Artifact Inspector deep-links, and CLI copy chips.

### 1.3 Evidence Ledger (Facts vs. Hypotheses vs. Unknowns)

| Category | Verified / Stated Item |
| :--- | :--- |
| **Fact** | `capabilities/registry.yaml` (`registry_version: "2.1.0"`) lists active capabilities under `capabilities[]` with `id`, `name`, `status`, `path`, `privacy_tier`, and optional `permissions`. |
| **Fact** | `workspaces/descriptors/` contains `ivan-bezich.yaml`, `move-infra.yaml`, and `opusmorph.yaml`; `WorkspaceService.discover_workspaces()` already parses these descriptors. |
| **Fact** | `config/manifests/` contains `antigravity.yaml`, `codex.yaml`, and `hermes.yaml` (`schema_version: "1.0.0"`, `harness.id`, `harness.name`, `harness.routing_owner`, `tools[]`, `privacy_tier`). |
| **Fact** | `docs/catalog.yaml` (`catalog_version: "1.0"`) lists `living_system_docs[]` with `id`, `name`, `owner`, `privacy_tier`, `watched_paths`, `last_verified_sha`, and `status`. |
| **Fact** | `docs/knowledge/galileo-index.json` (`schema_version: "1.0.0"`, `workspace_id: "move-common"`, `index_privacy_tier: "tier-0-public"`) lists `entries[]` with `entry_id`, `source_type`, `privacy_tier`, `status`, `title`, `accessed_date`, `tags`. |
| **Fact** | `C:\src\move\resources.json` does **not** exist (`Test-Path resources.json` = `False`). `C:\src\users\ivan-bezich\resources.json` exists (`tier-1-personal-private`), and `C:\src\move-infra\resources.json` does **not** exist. |
| **Fact** | `apps/sync-tower-mvp/frontend/src/App.tsx` currently defines 10 `NAV_ITEMS` (`brief`, `operations`, `inbox`, `mission`, `roadmap`, `approvals`, `sessions`, `artifacts`, `seed`, `night-crew`), and `apps/sync-tower-mvp/application-naming.yaml` declares all `service` and `panel` files. |
| **Hypothesis** | Consolidating all 6 local registries/catalogs + 4 bridge/channel status cards into one dedicated `Resources & Bridges` view gives operators single-glance operational awareness without crowding `MissionBriefPanel` or `InboxPanel`. |
| **Unknown** | Whether `move-email-bridge.service` health will be surfaced exclusively via `move-comms-hub` (`/api/intake/summary`) or if a separate local status file is desired later. |

---

## 2. Measurable Drivers & Quality Targets

| Driver | Target | Basis |
| :--- | :--- | :--- |
| **Local Registry Latency** | `<= 200 ms` to parse and return local YAML/JSON registries & catalogs | *UX target* |
| **Remote Probe Isolation** | Hard `3000 ms` timeout on any remote bridge/Ollama probe; `/api/overview` and `/api/stream` never block on remote probes | *Requirement* (offline resilience) |
| **Secret Hygiene** | `0` secret values exposed in API responses, logs, or UI; boolean `env_present` checks only | *Requirement* (Tier-2 Secret Hygiene) |
| **Privacy Isolation (`LAW-06`)** | `0` bytes of `tier-1-personal-private` `resources.json` read or cached while active workspace is `move-common` | *Requirement* (Red Line 3 / `LAW-06`) |
| **Cache Safety** | `Cache-Control: no-store` on `/api/resources-hub` and zero `localStorage` persistence of remote/workspace resource payloads | *Requirement* |

---

## 3. Alternatives Comparison (Options A, B, C)

| Dimension | Option A: Dedicated `Resources & Bridges` Hub View (**Recommended — Phased**) | Option B: Two Separate Sidebar Views (`Registries` + `Bridges`) | Option C: Artifact Inspector Only (`ArtifactInspectorPanel`) |
| :--- | :--- | :--- | :--- |
| **Fit** | High. Combines static/semi-static registries with live bridge health in one cohesive operations-ready hub. | Medium-Low. `NAV_ITEMS` already has 10 entries; adding 2 more increases sidebar crowding. | Low. Raw YAML/JSON file viewing lacks search/filter parity, staleness badges, and live bridge probes. |
| **Complexity / Cost** | Medium. One new backend service (`resources_hub_service.py`) + one new panel (`ResourcesHubPanel.tsx`), phased cleanly into Slice 1 (local registries) and Slice 2 (live bridges). | Higher. Duplicates navigation wiring, loading states, and tests across two panels. | Lowest, but fails the live Bridges & Channels requirement. |
| **Privacy Blast Radius** | Contained when `resources.json` is strictly scoped to `<active_move_root>` and env checks return booleans only. | Same backend surface as Option A. | Lowest, no live bridge probes. |
| **Reversibility** | High. Self-contained service + panel; removing the route and nav item reverts cleanly. | High. | Trivial. |

### Strongest Objection & Concrete Failure Modes
- **Strongest Objection:** Adding another Sync-Tower view expands UI surface and maintenance when `ArtifactInspectorPanel` (raw files) and `InboxPanel` (AI Bus / Email / WhatsApp intake) already exist, and surfacing `resources.json` risks leaking `tier-1-personal-private` endpoints or secret tokens.
- **Concrete Failure Modes & Mitigations:**
  1. **Tier-1 `resources.json` Leakage into `move-common`:** Reading `C:\src\users\ivan-bezich\resources.json` while `move-common` is active would expose Tier-1 resource metadata in a `tier-0-public` context.
     - *Mitigation:* `resources_hub_service.py` reads **only** `<active_move_root>/resources.json` and returns `{ present: false, entries: [] }` when absent (as on `move-common`).
  2. **Secret Value Leakage via Config Checks:** Returning `os.environ.get(...)` values or unredacted URLs with credentials would violate Tier-2 Secret Hygiene.
     - *Mitigation:* Env-var checks return **only** `{ name, env_present: bool }`—never values.
  3. **Slow/Offline Bridge Probes Stalling UI:** Synchronous network calls blocking `/api/resources-hub` or `/api/overview`.
     - *Mitigation:* Keep probes isolated to `/api/resources-hub` (decoupled from `/api/overview`), with a `3000 ms` timeout and independent per-bridge status pills.
  4. **Sidebar Shortcut Drift (`App.tsx`):** `NAV_ITEMS` grows to 11 items.
     - *Mitigation:* Ensure keyboard shortcuts and `ViewId` union in `types/mvp.ts` handle the new view cleanly.

---

## 4. System Architecture & Data Flow

```mermaid
flowchart LR
  subgraph Local["Local Active Workspace (<active_move_root>)"]
    REG["capabilities/registry.yaml\nworkspaces/descriptors/*.yaml\nconfig/manifests/*.yaml"] --> SVC["resources_hub_service.py\n(Read-Only + Env Presence Only)"]
    CAT["docs/catalog.yaml\ndocs/knowledge/galileo-index.json\n<active_move_root>/resources.json"] --> SVC
    AIBUS["continuity/views/ai-bus-intake-status.json"] --> SVC
  end

  subgraph Probes["Optional Live Probes (Slice 2, 3s timeout)"]
    HUB["move-comms-hub (/api/intake/summary)"] -. "CF Access / Loopback" .-> SVC
    OLL["local-ollama / oracle-ollama-arm-01"] -. "Health Probe" .-> SVC
  end

  SVC -- "GET /api/resources-hub\n(Cache-Control: no-store)" --> UI["ResourcesHubPanel.tsx\n(Filters, Deep-Links, CLI Copy Chips)"]
```

### Source of Truth Matrix

| Asset / Signal | Canonical Source | Privacy Scope | Sync-Tower Behavior |
| :--- | :--- | :--- | :--- |
| Capabilities | `capabilities/registry.yaml` | `tier-0-public` | Read-only table + filter |
| Workspace Descriptors | `workspaces/descriptors/*.yaml` | `tier-0-public` | Read-only cards |
| Harness Manifests | `config/manifests/*.yaml` | `tier-0-public` | Read-only cards |
| Docs Staleness Catalog | `docs/catalog.yaml` | `tier-0-public` | Read-only table + SHA/status |
| GALILEO Knowledge Index | `docs/knowledge/galileo-index.json` | `tier-0-public` | Read-only searchable list |
| Resource Catalog | `<active_move_root>/resources.json` | Active workspace tier | Read-only (absent = empty state) |
| Bridges & Channels | `ai-bus-intake-status.json`, `COMMS_HUB_*`, `OLLAMA_*` | Non-secret status + `env_present` | Read-only status + deep-links + CLI copy |

---

## 5. Interface Contracts (Proposed Design — Not Runtime Evidence)

- **Endpoint:** `GET /api/resources-hub` (always sets `Cache-Control: no-store`)
  - Query params (optional): `include_probes=1` (or separate `/api/resources-hub/probes` so local registries paint in `<= 200 ms` even if remote probes take up to `3000 ms`).
  - Response shape:
    - `workspace_id`, `privacy_tier`, `checked_at`
    - `registries`:
      - `resource_catalog`: `{ present: bool, path_label: string, count: int, entries: [...] }` (strictly `<active_move_root>/resources.json`)
      - `capabilities`: `{ version, count, entries: [{ id, name, status, path, privacy_tier }] }`
      - `descriptors`: `{ count, entries: [{ workspace_id, display_name, workspace_type, privacy_tier, status }] }`
      - `manifests`: `{ count, entries: [{ id, name, routing_owner, privacy_tier, tool_count }] }`
      - `docs_catalog`: `{ version, count, entries: [{ id, name, owner, status, watched_paths }] }`
      - `galileo_index`: `{ schema_version, count, entries: [{ entry_id, title, source_type, status, tags }] }`
    - `bridges`:
      - `whatsapp_bridge`: `{ status: "ok" | "offline" | "unconfigured" | "auth_error", env_checks: [{ name, env_present }], deep_link_url, cli_hint }`
      - `email_bridge`: `{ status, last_poll_at, env_checks: [{ name, env_present }], cli_hint }`
      - `ai_bus`: `{ status, pending_remote, staged_count, artifact_path }`
      - `ollama_nodes`: `[{ node_id, status, env_checks: [{ name, env_present }] }]`

---

## 6. UX & Internal Naming Handoff (`governance/internal-naming.md`)

- **Logical Identities (register in `apps/sync-tower-mvp/application-naming.yaml`):**
  - Backend service: `apps/sync-tower-mvp/backend/app/resources_hub_service.py` (`service`)
  - Frontend panel: `apps/sync-tower-mvp/frontend/src/components/ResourcesHubPanel.tsx` (`panel`)
- **User-Facing Labels (`ViewId`: `"resources"`):**
  - Sidebar label: **`Resources & Bridges`**
  - Plain-language copy only (zero bare governance codes like `LAW-06` or `DEC-06` in UI strings).
  - Each registry section links to **Artifact Inspector** (`/?view=artifacts&path=...`) for full raw inspection, and each Bridge card provides **Copy CLI Command** chips and safe `target="_blank" rel="noopener noreferrer"` deep-links where applicable.

---

## 7. Builder Handoff, Migration & Verification Plan (Pending Gate-2 Approval)

- **Execution Mode:** `governed` (cross-plane privacy boundary + new Sync-Tower view).
- **Execution Hints (Harness-Owned Model Routing-compliant):** Delegate bounded unit-test drafting or component scaffolding via `mcp-delegation-router` (`coding` scope) where cost-effective; builder handles integration and verification.
- **Phased Touchlist (Do Not Execute Until Approved):**
  - **Slice 1 (Local Registries & Catalogs):**
    - `apps/sync-tower-mvp/backend/app/resources_hub_service.py` (new)
    - `apps/sync-tower-mvp/backend/app/server.py` (`GET /api/resources-hub`)
    - `apps/sync-tower-mvp/frontend/src/components/ResourcesHubPanel.tsx` (new)
    - `apps/sync-tower-mvp/frontend/src/App.tsx`, `api/client.ts`, `types/mvp.ts`
    - `apps/sync-tower-mvp/application-naming.yaml`
    - `apps/sync-tower-mvp/backend/tests/test_resources_hub_service.py` (new)
  - **Slice 2 (Bridges & Channels Live Status + Env Presence + Deep-Links):**
    - Extend `resources_hub_service.py` + `ResourcesHubPanel.tsx` with decoupled bridge/Ollama probes (`3000 ms` timeout), `env_present` boolean checks, safe deep-links, and CLI copy chips.
- **Rollback Plan:** Self-contained panel + service; reverting the route and `NAV_ITEMS` entry leaves all existing views untouched.

### Planned Deterministic Acceptance Checks (*Planned — Not Executed*)
1. `py -3 -B -m unittest discover -s apps/sync-tower-mvp/backend/tests -p "test_*.py" -v`
2. `npm --prefix apps/sync-tower-mvp/frontend run build`
3. `py -3 -B scripts/check_application_naming.py --root . --app apps/sync-tower-mvp`
4. `py -3 -B scripts/verify_move_contracts.py --root . --strict`
5. **Planned Negative Privacy & Resilience Tests:**
   - Verify `GET /api/resources-hub` sets `Cache-Control: no-store`, never returns secret env-var values (only `env_present` booleans), and never reads `C:\src\users\ivan-bezich\resources.json` when active workspace is `move-common`.
   - Verify remote bridge probe timeouts (`> 3000 ms`) degrade cleanly to `status: "offline"` without blocking local registries or `/api/overview`.

---

## 8. Open Principal Decisions (D1–D4) Required for Gate-2 Approval

1. **D1 — Layout & Phasing:**
   - **Option A (Recommended):** Single dedicated **`Resources & Bridges`** view, phased into Slice 1 (Local Registries & Catalogs) and Slice 2 (Live Bridges & Channels).
   - **Option B:** Two separate sidebar views (`Registries` and `Bridges`).
   - **Option C:** Artifact Inspector only (no structured hub).
2. **D2 — `resources.json` Cross-Workspace Scope:**
   - **Strict Active-Workspace Only (Recommended):** Read `<active_move_root>/resources.json` only (shows empty state on `move-common` until/unless a workspace has `resources.json`; zero Tier-1 cross-plane risk).
   - **Opt-In Redacted Overlay:** Allow a toggle to show a redacted summary of personal `resources.json` (higher privacy surface).
3. **D3 — Bridge UI Integration:**
   - **Safe Deep-Links + CLI Copy Chips Only (Recommended):** External `target="_blank"` links + Artifact Inspector links + Copy CLI commands (zero `<iframe>` embeds).
   - **Local Loopback `<iframe>` Embeds:** Embed local bridge UIs directly inside Sync-Tower (subject to CSP/X-Frame-Options issues).
4. **D4 — Mutation Posture:**
   - **Strictly Read-Only + Copy CLI Chips (Recommended):** Zero service start/stop or config writes from the browser.
   - **Interactive Actions:** Allow starting/restarting local bridges from Sync-Tower.
