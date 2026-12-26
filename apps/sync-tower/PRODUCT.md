# Product

- **Surface Mode:** Operate
- **Platform:** Local-first FastAPI BFF (`http://127.0.0.1:8787`) + React / Vite / TypeScript / Tailwind SPA
- **Users:** Ivan (Principal) and MOVE operators across harnesses (`antigravity`, `hermes`, `codex`)
- **Primary Job-to-be-Done:** Inspect live Mission Control state, compare Operations (Command Center, pure Kanban) and Mission Control (Scrumban) decks, review Gate-2/Gate-4 readiness (including Independent Implementation Review status), and dispatch or transition work items without bypassing Git Source-of-Truth contracts.
- **Constraints & Non-Goals:**
  - Offline- and loopback-first (`127.0.0.1:8787`): zero external font CDN or third-party runtime dependencies.
  - Read-only projection over compiled Git-backed YAML/JSON (`continuity/`): all state mutations route strictly through `scripts/mission_control_transition.py`.
  - Zero Tier-2 secrets in UI state or configuration.
  - Backend API (`apps/sync-tower/backend/app/main.py`) is frozen for this slice.
