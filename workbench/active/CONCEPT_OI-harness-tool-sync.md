---
corestream_state:
  item_id: OI-harness-tool-sync
  phase: CONCEIVE
  subsystem: COREspark
  gate_status: PENDING
  privacy_tier: tier-0-public
  active_agent: davinci
  artifact_pointer: workbench/active/CONCEPT_OI-harness-tool-sync.md
  revision: "0.1"
  created_at: "2026-12-22"
---

# Harness and Tool Sync via Declarative Manifest and Thin R0 Adapter

**[Item](../../continuity/items/OI-harness-tool-sync.yaml): `OI-harness-tool-sync` — backlog / CONCEIVE / PENDING.** Build a declarative cross-harness capability manifest plus a thin R0 adapter so Antigravity, Hermes, and future plugged systems can discover and invoke each other's tools without a custom runtime. Layer 4 under rule **009** (harness-owned model routing; no `config/routing.yaml` in MOVE Common).

## Dependency status

`OI-davinci-holon-and-soul` (the 4-Layer Operating Model: Common Engine / Principal Holon Soul / Org tier-1-org-private / Harness 009) is **CLOSED** at Gate 4, so this item's only dependency is satisfied. The adapter must fit the codified layering rather than re-derive it.

## Scope (CONCEIVE — design only, no runtime code)

**In scope:**
- Declarative manifest schema (`work-item.schema.json` extension or standalone `harness-manifest.schema.json`) declaring per-harness: name, harness id, exposed tool names, capability signatures, privacy tier, and registration endpoint.
- Thin `R0` adapter interface: discover, register-descriptor, list-tools, invoke-tool, health-check — one implementation per harness, deterministic, zero external routing logic.
- How rule **009** applies: each active harness decides its own model routing; the adapter carries no provider, selection order, or fallback chain.
- Relation to `OI-move-infra-layer0` (informal Layer 0 / shared private infra): naming fit, shared-substrate question remains open; this item does not provision infra.

**Out of scope (deferred, separate mandate):**
- Runtime code generation, code execution, or tool orchestration engines.
- `tier-1-org-private` descriptor registration or multi-org sprawl (blocked until `OI-backlog-intake-and-triage` recipient headers and this item land).
- `config/routing.yaml` anywhere in `C:/src/move/` (prohibited).
- Personal/intelligence dependency or path reference (prohibited by constitutional Rule 4).

## Manifest shape (draft)

```yaml
harness:
  id: "hermes"            # stable harness identifier
  name: "Hermes Agent"
  privacy_tier: "tier-0-public"
  routing_owner: "harness"  # rule 009: active harness decides routing
tools:
  - id: "read_file"
    signature: "(path: str) -> str"
    exposure: "public"
    requires_sandbox: true
  - id: "shell"
    signature: "(command: str, workdir: str) -> {stdout, exit_code}"
    exposure: "gated"
    requires_sandbox: true
registration:
  endpoint: null          # optional; null = static manifest only
  ttl_seconds: 3600
```

## Adapter contract (R0, thin)

| Operation | Input | Output | Notes |
|-----------|-------|--------|-------|
| discover | harness id | manifest | read-only, no side effects |
| register-descriptor | manifest + `--register-descriptor` flag | receipt | guarded; not auto-approved |
| list-tools | harness id | tool signatures | cached from manifest |
| invoke-tool | tool id + args | tool result | harness enforces its own policy |
| health-check | harness id | ok / degraded | local reachability only |

## Rules respected

- **009 / P-02:** Active harness decides model routing. No `config/routing.yaml`. MOVE prescribes no model, provider, selection order, or fallback chain.
- **Rule 4:** Zero `personal-intelligence` dependency, path reference, or runtime import in `C:/src/move/`.
- **Rule 6/7:** No tier-1 data to free/logging endpoints; secrets as `${VAR_NAME}` placeholders only.
- **DEC-06:** Builder != Fresh Reviewer for any transition out of CONCEIVE.
- **LAW-01:** Gate approvals require Ivan (`human-ivan`) or a valid receipt.

## Acceptance (CONCEIVE exit)

1. Manifest schema validated against an example Antigravity and Hermes manifest (static files, no runtime).
2. R0 adapter interface documented per harness with invoke-tool sandbox boundary.
3. Rule 009 neutrality confirmed: adapter contains no model/provider routing logic.
4. Item lease released; transition to ready/ORGANIZE requires Ivan authorization (gate still PENDING, `needs_ivan: true`).

## Next decision

Commission a Gate-1 Execution Blueprint for the R0 adapter only after Ivan clears `needs_ivan` and resumes runtime engineering. Until then this document is the complete deliverable.
