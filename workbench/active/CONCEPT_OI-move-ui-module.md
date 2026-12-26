---
work_item: "OI-move-ui-module"
phase: "CONCEIVE"
gate: "Gate-1 (PENDING Ivan sign-off)"
execution_mode: "governed"
privacy_tier: "tier-0-public"
date: "2026-12-26"
spike_ref: "workbench/active/SPIKE_OI-move-ui-module_impeccable-vs-ui-ux-pro-max.md"
---

# Gate-1 Concept Brief: MOVE General-Purpose UX/UI Capability Module

## 1. Purpose & Position in the Builder Phase

Create a **general-purpose UX/UI role capability** in MOVE Common capable of conceiving, designing, building, and verifying **any** user interface (web apps, sidecars, dashboards, internal tools), using **Sync-Tower** (`apps/sync-tower/`, via `OI-sync-tower-dual-deck-alignment`) as its immediate Proving Ground #1.

Within MOVE's **Builder Phase (C.O.R.E. Phase 3 / RENDER)**, this module sits inside the **Software Delivery / DevOps team** (the cross-functional team for building apps, sidecars, and software):

```text
Builder Phase (C.O.R.E. Phase 3 / RENDER)
└── Software Delivery / DevOps Team (apps, sidecars & software)
    ├── UX/UI Capability Module  ← [THIS MODULE]
    │   └── UX flows, design system/tokens, frontend code, visual/a11y QA, UI memory
    ├── Application Engineering / Build
    │   └── solution-architect, implementation-guard, test-driven-development, systematic-debugging
    ├── Deployment Operations (cap-deployment-operations)  ← [POST-BUILD]
    │   └── Packaging, 1-command launchers, production rollout, tunnels/auth boundaries, reliability
    └── Verification & Release
        └── completion-verifier, security-audit, scriba, fresh DEC-06 reviewer
```

---

## 2. Hybrid Toolbelt (Zero Telemetry, Offline-Safe, `009`-Compliant)

Grounded in our Rule 12 Spike (`workbench/active/SPIKE_OI-move-ui-module_impeccable-vs-ui-ux-pro-max.md`), we use a **hybrid adaptation** with zero blind full-package installs:

1. **Pre-Code Design Lookup & W3C DTCG Token Generator (`R0`):**
   - Adapted from `nextlevelbuilder/ui-ux-pro-max-skill` (`05005b89`, MIT): Python 3 stdlib `search.py` + local CSV datasets (~469 ms execution, zero `pip` dependencies, zero runtime network calls, native W3C DTCG `--tokens dtcg` output).
   - **Local-First Guardrail:** Strip or ignore external Google Fonts CDN `@import` suggestions for offline/local-first apps (such as Sync-Tower).
2. **Design Modes, Craft Floor & Critique Playbooks:**
   - Adapted from `pbakaus/impeccable` (`db524262`, Apache-2.0) markdown playbooks (`Operate`, `Read`, `Persuade`, `Experience` modes; `craft-floor`, `critique-rubric`, `audit`, `polish`) — keeping `SKILL.md` `<150` lines via modular `references/`.
   - **Explicitly Excluded:** `impeccable`'s prebuilt Rust binary shim and `api.impeccable.style` account/telemetry surface.
3. **Closed-Loop Visual, CSS Token & A11y QA:**
   - Wired directly into MOVE's existing `chrome-devtools` MCP (accessibility snapshots, computed CSS/token resolution, console/network errors, responsive emulation), `a11y-debugging`, `inspect-in-devtools`, `browser` subagent, and `tsc` / `vite build`.

---

## 3. 2-Layer Learning & Memory Model (MOVE-Compliant)

Enforces `profile_write: approval_required`, `LAW-01`, `LAW-06`, and GALILEO `006` (no silent self-mutation, no cross-workspace bleed):

- **Layer A — Per-App / Per-Workspace UI Memory (Isolated per Holon):**
  - `PRODUCT.md`: product truth, target users, platform, constraints, and non-goals.
  - `DESIGN.md`: visual system, design intent, surface mode, layout rules, and golden component patterns.
  - Optional `tokens.json` (W3C DTCG 2025.10 format) for deterministic token compilation.
  - Read deterministically at turn start to prevent token drift and session amnesia.
- **Layer B — Shared Cross-Project Craft Memory (`tier-0-public`, MOVE Common):**
  - Reusable UX heuristics, anti-slop rules, and accessibility checklists live in the skill's `references/`.
  - New lessons learned during builds are staged autonomously in `workbench/inbox/` and promoted into durable `references/` **only** via `harvest` with Principal approval.

---

## 4. Post-Build Handoff Contract to `cap-deployment-operations`

- **UX/UI Module Owns:** UX discovery & user flows, `PRODUCT.md` / `DESIGN.md` / DTCG tokens, frontend implementation, local visual & WCAG/a11y QA, `application-naming.yaml` component parity, passing static build (`tsc` + `vite build`), and emitting a clean runtime contract (`port`, `health` endpoint, `${VAR_NAME}` env placeholders).
- **`cap-deployment-operations` Owns (Post-Build):** App packaging, 1-command local launchers (including fixing `scripts/start_sync_tower.ps1`), port/health probes, deploy/tunnel/auth boundaries (`127.0.0.1` vs. Cloudflare Tunnel + auth), and live production reliability.

---

## 5. Multi-Agent Failure Mode Guardrails

1. **Skill-Mount-First (90% Single-Stream):** Avoid chaining separate UX, CSS, Component, and QA subagents per screen (prevents combinatorial reliability drop).
2. **`LAW-04` 2-Strike Retry Cap:** No nested autonomous lint/build retry loops ("loop-of-loops").
3. **Deterministic `R0` Handoff Gate:** Static build + token/a11y check + runtime contract must pass before handing off to `deployment-operations`.
4. **Progressive Disclosure:** Entry `SKILL.md` strictly `<150` lines; playbooks and datasets under `references/` / `scripts/`.

---

## 6. Immediate Proving Ground #1: Sync-Tower (`apps/sync-tower/`)

Once this module is built and registered (Gate-2 → Gate-3 → Gate-4), its first live job is executing `OI-sync-tower-dual-deck-alignment`:
- Capture Sync-Tower's `PRODUCT.md` + `DESIGN.md` baseline.
- Align Operations (`ops` Kanban) and Mission Control (`command` Scrumban) decks.
- Add `dec06_ready` card badge parity to `ScrumbanBoard.tsx`.
- Declare all missing frontend panels in `apps/sync-tower/application-naming.yaml`.
- Verify live in browser via `chrome-devtools` MCP + `a11y-debugging` + `tsc`/`vite build`, then hand off runtime launcher work to `deployment-operations`.

---

## 7. Operationalization Gate (Rule 12 — No Shelfware) & Naming

- **Who/What/When Invokes It:**
  - `davinci` / Builder pod whenever a task creates, redesigns, or audits a UI across `move-common` or any provisioned sibling holon (`opusmorph`, `move-infra`, future apps).
  - `subsystem-manager` when routing a UI upgrade request.
- **Wiring Targets (Phase 3):**
  - `capabilities/skills/<chosen-name>/SKILL.md` + `references/` + `scripts/`
  - `capabilities/registry.yaml` (active capability entry)
  - `.agents/skills/<chosen-name>/` (or workspace skill link parity per `verify_move_contracts.py`)
  - `capabilities/skills/davinci/references/primary-council-roster.md` (Digital/Software pod UX/UI binding)
- **Functional Naming Candidates (`internal-naming` 1.0.0):**
  1. **`ux-ui-engineer` (`cap-ux-ui-engineer`)** *(Recommended)* — clearly signals both UX design and frontend UI engineering inside the Builder Software Delivery team, paralleling `ai-systems-engineer`.
  2. **`ui-craft` (`cap-ui-craft`)** — concise, craft-focused, though slightly less explicit about UX discovery and engineering.
  3. **`frontend-ux` (`cap-frontend-ux`)** — clear engineering + UX pairing, though leans slightly web-specific.

---

## 8. Non-Goals & Gate-1 Sign-Off Criteria

- **Non-Goals:** Replacing backend engineering (`solution-architect` / `implementation-guard`), replacing post-build `cap-deployment-operations`, building the parent Builder Software Delivery / DevOps pod itself (tracked separately in `continuity/items/OI-builder-devops-pod.yaml`), or bundling `impeccable`'s Rust binary / cloud telemetry layer.
- **Gate-1 Sign-Off Needed from Ivan:**
  1. Approve this Gate-1 Concept Brief to advance `OI-move-ui-module` from `CONCEIVE` to `ORGANIZE` (Gate-2 Execution Blueprint).
  2. Pick the functional capability name (`ux-ui-engineer`, `ui-craft`, or `frontend-ux`).
