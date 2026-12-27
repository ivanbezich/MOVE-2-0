# 2-Layer UI Memory, Learning Loop & DevOps Handoff (`cap-ux-ui-engineer`)

---

## 1. Layer A — Per-Workspace UI Memory (Human Gate Approval Authority / Data Classification & Per-Plane Isolation Isolated)

Keep these files inside the **owning app or workspace** (never mix private project designs across holons or into `tier-0-public` MOVE Common):

### `PRODUCT.md` (Minimal Template)
```markdown
# Product
- **Surface Mode:** Operate | Read | Persuade | Experience
- **Platform:** Web SPA / Desktop Sidecar / Mobile
- **Users:** <who uses it and their primary job-to-be-done>
- **Constraints & Non-Goals:** <offline-first, loopback-only, what this UI never does>
```

### `DESIGN.md` (Minimal Template)
```markdown
---
name: "<App Name>"
mode: "Operate"
description: "<1-line visual thesis>"
---
# Design System & Rules
- **Tokens Source:** `tokens.json` (W3C DTCG 2025.10) / Tailwind CSS variables
- **Typography:** <font stack — use local/system fonts for offline-first apps>
- **Layout & Density:** <grid/lane rules, spacing scale, breakpoint behavior>
- **Golden Components:** <links or notes on canonical reference components>
- **Avoid:** <project-specific anti-patterns>
```

### `tokens.json` (W3C DTCG 2025.10)
Generated locally via:
```powershell
py -3 -B capabilities/skills/ux-ui-engineer/scripts/search.py "<query>" --design-system --tokens dtcg -p "<AppName>"
```
Uses `$schema`, `$value`, and `$type` so both human/agent readers and CSS/Tailwind build pipelines share one deterministic source of truth.

---

## 2. Layer B — Shared Cross-Project Learning (`harvest` Gate)

1. **During a Build (`workbench_write: autonomous`):** Whenever a reusable UX pattern, accessibility gotcha, or stack pitfall surfaces, stage a short note in `<active_workspace>/workbench/inbox/UX_LESSON_<slug>.md` with source evidence.
2. **At Closeout / Harvest (`profile_write: approval_required`):** Run `cap-harvest` to review staged lessons. Only after explicit Principal approval may a generalizable `tier-0-public` lesson be promoted into `capabilities/skills/ux-ui-engineer/references/`.

---

## 3. Post-Build Handoff Contract (`ux-ui-engineer` → `cap-deployment-operations`)

Before handing a built UI to `cap-deployment-operations` for packaging, 1-command launcher creation, or tunnel/auth exposure, verify and emit this deterministic script handoff block:

| Gate | Requirement |
| :--- | :--- |
| **Static Build** | Typecheck + production bundle pass (`tsc -b && vite build` or equivalent) with exit code `0`. |
| **Visual & A11y QA** | Closed-loop `chrome-devtools` + `a11y-debugging` pass recorded (zero console errors, contrast/focus/responsive verified). |
| **Naming Parity** | All panels/views declared in `application-naming.yaml` (when present in workspace). |
| **Runtime Contract** | Explicit `bind_host` (`127.0.0.1` default), `port`, `health_endpoint` (e.g., `/api/health`), build output path (`dist/`), and `${VAR_NAME}` env placeholders (zero literal secrets). |
