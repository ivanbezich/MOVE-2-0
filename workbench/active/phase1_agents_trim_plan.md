<!-- generated_via: groq-free (tier-0-public, 0 paid tokens) -->

**Trim Plan for `MOVE Common AGENTS.md`**

| Section | Current Approx Tokens | Action | Target Tokens | Rationale |
|---|---|---|---|---|
| File header & version line | 20 | **Keep** | 20 | Needed for identification & version tracking. |
| **Constitutional Rules** (Rules 1‑13 & sub‑points) | 2,300 | **Trim** (concise language, collapse bullet nesting, remove illustrative examples that do not affect rule enforcement) | **1,800** | Core governance must stay always‑on; a 500‑token trim removes redundancy while preserving all 13 constraints. |
| Operational Convention – Oracle Cloud Ollama fallback | 260 | **Move to `docs/operational/ollama-fallback.md`** | 0 | Detailed endpoint URLs & client‑secret notes are reference‑only; can be fetched on‑demand. |
| Operational Convention – Delegation Scope Policy | 340 | **Move to `docs/operational/delegation-scope.md`** | 0 | Policy description, scripts, and bi‑weekly maintenance schedule are static reference material. |
| Operational Convention – Internal Naming Standard | 210 | **Move to `docs/operational/internal-naming.md`** | 0 | Naming vocabularies and install scripts are not required for runtime rule enforcement. |
| Operational Convention – Lightweight Side‑Delegation (`cap‑aside`) | 150 | **Move to `docs/operational/aside.md`** | 0 | Side‑worker description is auxiliary; can be loaded when `/aside` is invoked. |
| Operational Convention – Resuming Mission Control in MOVE Common | 340 | **Move to `docs/operational/mission-control.md`** | 0 | Session‑start workflow, harness‑binding guidance, and command snippets are reference‑only. |
| **Total** | **3,633** |  | **1,800** | **Projected Savings:** 1,833 tokens (≈ 50 % reduction). |

### Projected Token Budget After Trimming
- **Always‑on tokens:** ~1,800  
- **Tokens saved:** 1,833 (≈ 50 % of the original 3,633)

This plan preserves all 13 constitutional rule constraints in an always‑on form, while relocating the extensive operational/reference material to on‑demand documentation, achieving a > 40 % token reduction.