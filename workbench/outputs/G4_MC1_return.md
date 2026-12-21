# MC1 · Codex Return Handoff — Cross-Harness Sync Analysis

**Date:** 2026-12-14  
**Workspace:** MOVE Common (C:\src\move) · tier-0-public  
**Session:** DAVINCI analysis (no transitions executed, no items changed)  
**Checkout:** master @ 1528408 with local edits

---

## Goal
Analyze whether separate work-item leases protect shared files, the event ledger, and simultaneous lease acquisition before running Codex+Hermes cross-harness test. Distinguish topic coordination from execution coordination.

---

## Decision
**No test execution authorized.** Analysis reveals protection gaps that must be understood before safe concurrent operation.

---

## Superseded Instruction
Previous message assumed "different items = zero conflict" and recommended immediate test. This analysis supersedes that: **different items still share the event ledger and have a lease-creation race window.**

---

## Checkpoint

### What Mission Control Actually Protects (Verified)

| Asset | Protection | Mechanism | Test Coverage |
|-------|------------|-----------|---------------|
| **Per-item YAML** (`continuity/items/OI-*.yaml`) | ✅ Full isolation | Different file per item_id | Implicit |
| **Per-item lease** (`continuity/leases/<item_id>.lease.json`) | ✅ Conflict detection | `claim` checks active lease before write | `test_lease_conflict_blocks_other_session` |
| **CAS version check** | ✅ Stale-transition rejection | `--expected-version` mismatch → `CAS_MISMATCH` | `test_cas_mismatch_rejected` |
| **Idempotency replay** | ✅ Safe no-op | `events.jsonl` idempotency_key lookup | `test_idempotency_key_replay_noop` |
| **LAW-01 gate authority** | ✅ Human/receipt required | `harness=human-ivan` or valid `--receipt` | `test_law01_unauthorized_gate_approval_rejected` |
| **DEC-06 self-review** | ✅ Builder ≠ Reviewer | `builder_session_id != reviewer_session_id` | `test_dec06_self_review_rejected` |

### What Is NOT Protected (Gaps Found)

| Asset | Gap | Risk |
|-------|-----|------|
| **Event ledger** (`continuity/events.jsonl`) | Single append-only file, no locking, no atomic write | Concurrent transitions on **different items** can interleave JSONL lines → corrupt ledger, break `compile_mission_control.py` parsing |
| **Lease creation** (`claim` subcommand) | TOCTOU race: `read_lease()` check → `write_text()` gap | Two simultaneous `claim` for same item can both see no active lease → both write → last write wins, first session loses lease silently |
| **Snapshot compilation** (`compile_mission_control.py`) | Reads items + events + leases concurrently with transitions | Compile during active transitions → inconsistent snapshot (partial event, stale item version) |
| **Cross-item dependencies** | `depends_on` tracked but not enforced at transition time | Item A transitions to `done` while Item B (depends_on A) is `in-progress` — no block |

---

## Topic Coordination vs Execution Coordination

| Dimension | Topic Coordination (Mission Control Items) | Execution Coordination (Leases/CAS) |
|-----------|--------------------------------------------|--------------------------------------|
| **Question** | What work exists? Priority? Accountable role? Lane/phase? | Who is working *right now*? Prevent conflicts? |
| **Authority** | Ivan (gate approvals), DAVINCI (framing) | Automated R0 CLI (`mc_transition.py`) |
| **Timescale** | Session-to-session, persistent | Minutes (lease TTL), per-transition |
| **Scope** | Whole workspace (all items) | Per-item |
| **Conflict model** | Priority, dependency, WIP limits | Lease conflict, CAS mismatch, idempotency |
| **Storage** | `continuity/items/*.yaml` (committed) | `continuity/leases/*.lease.json` (gitignored, local) |
| **Recovery** | Git history, events.jsonl replay | Lease expiry (TTL), manual release |

**Key insight:** Topic coordination decides *what* and *who accountable*. Execution coordination decides *who active now*. They operate at different layers — but the event ledger bridges both, and it's unprotected.

---

## Remaining Uncertainties

1. **Event ledger corruption window**: How likely is JSONL interleave in practice? (Two `transition` calls appending simultaneously — each writes one JSON line + newline. On POSIX, single `write()` ≤ PIPE_BUF is atomic; on Windows, not guaranteed.)

2. **Lease TOCTOU exploitability**: Requires two `claim` calls within ~microseconds. Realistic under load? Unclear.

3. **Compile-during-transition safety**: `compile_mission_control.py` reads all items + events + leases. If a transition commits between item-read and event-read, snapshot is inconsistent. No read-lock or versioned snapshot.

4. **Cross-harness lease visibility**: Leases are local files. Codex (cli) and Hermes (separate process) see same filesystem — OK. But if Hermes runs in a worktree or container with different `continuity/leases/` mount — lease isolation breaks.

5. **Visualizer Outbox concurrency**: `apps/visualizer/backend/app/services/transition_service.py` shells out to `mc_transition.py`. Multiple API requests → multiple subprocesses → same races as CLI.

---

## Recommended Next Steps (Proposals — Not Decisions)

| Step | Description | Owner | Decision Needed |
|------|-------------|-------|-----------------|
| **1. Event ledger atomic append** | Use `os.open(O_APPEND|O_CREAT)` + single `write()` per event, or file lock (`fcntl`/`msvcrt`), or write to temp + atomic rename | Solution Architect | Ivan: authorize R0 fix? |
| **2. Lease creation CAS** | Write lease to temp file, atomic rename, verify ownership on read — or use `os.open(O_EXCL)` for create-only | Solution Architect | Ivan: authorize R0 fix? |
| **3. Compile snapshot isolation** | Read all sources into memory first, validate consistency, then emit — or add a "compilation lock" lease | Solution Architect | Ivan: authorize? |
| **4. Cross-item dependency enforcement** | Optional `--enforce-depends-on` flag on transition: block if dependency not in `done`/`CLOSED` | Solution Architect | Ivan: authorize? |
| **5. Stress test before live use** | Run concurrent `claim`/`transition` from 2+ processes against temp repo, verify no ledger corruption, no lost leases | Codex + Hermes | Ivan: approve test plan? |

---

## Return Point
**Exact question for Codex:**  
Given the gaps above, should the cross-harness test proceed with:
- **Option A**: Run anyway (accept risk, observe behavior, fix after)?
- **Option B**: Pause until event-ledger atomicity and lease-CAS fixes are implemented and verified?
- **Option C**: Run but only with `claim` (no `transition`), verifying lease isolation only?

**No transitions executed. No items changed. No writes to profile/, continuity/, or governance/.**  
This handoff follows `governance/everyday-continuity.md` format. Next action requires Ivan's decision on Options A/B/C.