---
name: "Sync-Tower MVP v0.2"
mode: "Operate"
description: "MOVE v2.1 branded (Warm Charcoal, Stone, Copper, Cyan; Cormorant Garamond + Inter + JetBrains Mono) local-first Mission Control & Operations console with dedicated deck boards, Roadmap & Sprints, and Session History."
---

# Design System & Brand Rules (v0.2)

- **Brand Identity Source:** Aligned to MOVE v2.1 visual language (`apps/sync-tower/frontend/src/index.css` & `tailwind.config.js`, `S-033` branding baseline) via W3C DTCG [`tokens.json`](./tokens.json):
  - **Warm Charcoal & Stone Surfaces:** Canvas `#16181A`, Surface `#1E2022`, Card `#252525`, Muted `#2F2D2A`, Borders `#3B3834` / `#57524B`, Primary Text `#F4F1EA` (`stone-100`), Secondary `#BEB9B0`.
  - **Copper (`#A85D28` / `#C4753E`):** Brand signature (3px top copper bar, circular Cormorant Garamond monogram, Operations deck & Principal human-approval accents).
  - **Cyan (`#22D3EE` / `#0E7490`):** System, Mission Control (Scrumban), and verified Independent Review accents.
- **Offline-Bundled Typography:**
  - Display / Brand / Section Headings: **`Cormorant Garamond Variable`** (600 weight, `-0.025em` tracking).
  - UI Body: **`Inter Variable`** (`0.01em` tracking).
  - IDs, SHAs, Paths, Ranks: **`JetBrains Mono Variable`**.
- **Plain-Language UI Standard:** Zero internal governance codes (`DEC-06`, `LAW-01`, `Stage 3.5`, `R0`) in primary UI text. Use human-readable labels: **Independent Review**, **Reviewed**, **Principal Approval**, **Session Seals**.
- **7 Dedicated Left-Rail Views (`1`–`7`):** Mission Brief, Mission Control (Scrumban), Operations (Kanban), Roadmap & Sprints, Approvals & Reviews, Session History, Artifact Inspector.
