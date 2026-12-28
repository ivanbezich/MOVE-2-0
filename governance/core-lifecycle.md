# C.O.R.E. Lifecycle Governance

## 4-Phase Lifecycle

1. **CONCEIVE — Ideation (Ideation)** — Concept framing, problem definition, and Gate 1 approval (Concept Brief, `C05`).
2. **ORGANIZE — Blueprint Planning (Blueprint Planning)** — Systems analysis, structure, Gate-2 Execution Blueprint (`BLUEPRINT_<ID>-<slug>.md`), and QA validation.
3. **RENDER — Implementation (Implementation)** — `STAGE -> SCAFFOLD -> FABRICATE -> SMOKE-TEST` with blind adherence to the Gate-2 blueprint and deterministic script-tier (deterministic script) verification.
4. **EVOLVE — Independent Verification (Independent Verification)** — Independent Phase-4 verification, fresh-session continuation check (`M2-4a`), and Gate-3/4 closeout.

## Human Gate Approval Authority & Proportionality (MOVE 2.1)

MOVE uses **3 Fast-Track Modes + 1 Governed Lane** (Operations Takeover is explicitly **deferred** until the first real Operations project runs as a `SPIKE` under Rule of Three):

| Lane | Schema Value | When It Applies | Contract & Required Artifacts |
| :--- | :--- | :--- | :--- |
| **1. Express** *(fast-track)* | `fast-track` | Tiny reversible tweak (`<= 2` non-contract files, `<= 3` turns, zero Red Lines) | Run relevant quick check / `SCRIBA L1` if applicable. No work item, no Blueprint. |
| **2. Hotfix** *(fast-track)* | `hotfix` | Live broken flow with known root cause, zero scope creep | Rollback-first + targeted test + `SCRIBA L1`. Post-hoc review if touching shared code. |
| **3. DAVINCI Takeover (Spec-to-Ship)** *(fast-track, Mission Control only)* | `fast-track` | Spec/EPIC already brainstormed & locked with Principal — ready to execute autonomously in an isolated sandbox/branch/staging target | **Mandatory Pre-Flight Check-In** (role-agnostic, before edits/worktree): (1) **Spec check** — no spec/draft only → stop & route to `collaboration` (`CONCEIVE`), never ask to skip; (2) **End-to-end dry-run** — trace *this specific assignment* and list only the missing facts, unstated preferences, assumptions, or choices needed to finish without interrupting (open-ended, not app-only); (3) **Quick rundown** — brief posture + planned actions; (4) **One gate** — `Go` / `Adjust` / `Discuss First` (skip pause only when nothing is missing and already approved in the *same* session). After "Go", autonomous end-to-end coordination inside **5 Red Lines** (must dispatch real team roles per sprint plan). **Still produces:** Spec/Blueprint doc, updated docs, short Session Report (+ 3-line Method Trace), live sandbox QA, and **`SCRIBA L2`** truth-check. **Stops at Sign-Off Gate** so Principal reviews, tests live, signs off → promote out of sandbox to official versioned artifact/beta (`SCRIBA L3`), close, & harvest. |
| **4. Governed** | `governed` | Unsettled high-blast-radius work: core schemas, MOVE governance, privacy/security boundaries, breaking migrations | Full C.O.R.E. macro-gates (`Gate 1`–`Gate 4`) + fresh Independent Implementation Review (`builder_session_id != reviewer_session_id`). |

- **`collaboration` (Entry Phase):** Brainstorming + Socratic critique with Principal to lock the Spec/EPIC before handing off into **Mode 3 (DAVINCI Takeover)** or **Mode 4 (Governed)**.
- **Macro-Gates (Governed):**
  - **Gate 1:** Approves concept only (`CONCEIVE -> ORGANIZE`). Does not authorize blueprint build or repo creation.
  - **Gate 2:** Approves Execution Blueprint (`ORGANIZE -> RENDER`). Required before creating `C:\src\move\` or sibling workspace repos.
  - **Gate 3:** Approves Phase-3 build output (`RENDER -> EVOLVE`).
  - **Gate 4:** Approves release / promotion to authoritative status.

## Independent Implementation Review

- `builder_session_id != reviewer_session_id` is mandatory.
- Phase-4 verification and `M2-4a` fresh-session continuation must run in a fresh reviewer context separate from the Phase-3 Implementation builder, receiving only the authoritative continuity/blueprint/receipt artifacts (never raw builder chat history).
