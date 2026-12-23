# JOB-20261222-003: Universal Overnight Dispatch Protocol Convergence Review

- **Status:** done
- **Kind:** analyze_files | **Profile:** code | **Node:** local | **Model:** qwen3-hermes:8b
- **Elapsed:** 406.31s | **Gen tok/s:** 5.7
- **Files:** c:\src\move\continuity\items\OI-overnight-worker-protocol.yaml, c:\src\move\workbench\active\CONCEPT_OI-overnight-worker-protocol.md

## Output

### **1. Separating Isolated Report-Only Lane from Bounded Code-Edit Lane**  
**Solution:**  
- **Report-Only Lane (`.worktrees/overnight-worker`):**  
  - **Isolation:** Hermes operates exclusively in the `.worktrees/overnight-worker` worktree, never touching the main repo. This ensures no accidental mutations to the main codebase.  
  - **Output Bundles:** Report-only tasks (e.g., dead-code audits, log summaries) write findings to `workbench/outputs/overnight/<ID>.md` (gitignored) and never modify source files.  
  - **No Merge/Rebase:** Hermes never merges, rebases, or pushes to `master`. Commits are isolated in the worktree and only merged via `morning-sync` after Ivan’s approval.  

- **Bounded Code-Edit Lane (`.worktrees/overnight-worker`):**  
  - **Task Constraints:** Code-edit tasks (e.g., unit tests, formatting) are confined to the listed files in the queue. Hermes verifies edits are scoped to these files via `git diff --name-only`. Out-of-scope changes are reverted.  
  - **Size Budgets:** Tasks must adhere to strict size limits (≤3 files, ≤400 lines/file, ≤6k tokens total). Exceeding these triggers a `SKIPPED` status.  

**Key Separation:**  
- **Queue (master):** Only the daytime agent writes to `workbench/active/OVERNIGHT_TASKS.md`.  
- **Report (overnight-worker):** Only Hermes writes to `workbench/outputs/MORNING_REPORT.md`.  
- **No Cross-Branch Writes:** The `master..overnight-worker` diff is reviewed during `morning-sync`, ensuring no unreviewed changes propagate to the main repo.  

---

### **2. Minimum Queue/Report Contract for Universal Harness Compatibility**  
**Contract Requirements:**  
- **Queue (`.workbench/active/OVERNIGHT_TASKS.md`):**  
  - **Format:** Markdown blocks with exact file paths, size estimates, instructions (≤120 words), and acceptance criteria (R0 command or objective check).  
  - **Constraints:**  
    - ≤3 files per task.  
    - Each file ≤400 lines, total content ≤6k tokens.  
    - No globs, directories, or cross-file refactors.  
    - Tasks touching `AGENTS.md`, `config/`, or other repos are explicitly disallowed.  

- **Report (`.workbench/outputs/MORNING_REPORT.md`):**  
  - **Format:** Summary of results (DONE/FAILED/SKIPPED), commit hashes, and runtime metrics.  
  - **Constraints:**  
    - Overwritten nightly.  
    - No direct repo mutations; results are surfaced via diffs and markdown.  

**Harness Agnosticism:**  
- **No Model/Endpoint Specs:** The protocol defines only task-size budgets. Model selection (e.g., Ollama endpoints) remains harness-specific (Rule 5).  
- **No Repo Mutation:** All edits are confined to the worktree, ensuring compatibility with any harness (Antigravity, Hermes, CLI).  

---

### **3. Top 3 Risks/Conflicts with MOVE Rules**  
| **Risk** | **Conflict** | **Mitigation** |
|----------|--------------|----------------|
| **Rule 009 (No Model Routing in Repo):** | If the protocol explicitly names a model (e.g., "Ollama:11434"), it violates Rule 5. | The protocol **only defines task-size budgets**; model selection remains harness-owned. |
| **Rule 2 (Write Boundary Violation):** | Writing to root files (e.g., `OVERNIGHT_TASKS.md`) breaks the write boundary. | Queue/report files are confined to `workbench/active/` and `workbench/outputs/`, which are tracked and protected. |
| **DEC-06 (Fresh Reviewer):** | If Hermes auto-merges without review, it violates DEC-06. | **Ivan must approve all merges** via `morning-sync`, ensuring he acts as the fresh reviewer. |

---

### **4. Ranked Decisions Ivan Must Approve**  
**Rank 1: Approve Rule 9 in `AGENTS.md`**  
- **Why:** Rule 9 is the trigger for the overnight handoff. Without it, the morning-sync workflow becomes best-effort.  
- **Impact:** Without Rule 9, Hermes cannot reliably detect the queue, risking missed tasks.  

**Rank 2: File Locations in `workbench/active/`/`outputs/`**  
- **Why:** Writing to root files (e.g., `OVERNIGHT_TASKS.md`) violates Rule 2.  
- **Impact:** Violates the write boundary, risking accidental repo mutations.  

**Rank 3: Size Budget Defaults**  
- **Why:** Defaults (≤3 files, 400 lines, 6k tokens) must align with local Ollama performance.  
- **Impact:** Overly aggressive budgets risk task failures; too lenient budgets waste capacity.  

**Rank 4: Auto-Invoke `hermes-reconcile-sync`**  
- **Why:** Auto-invoking `overnight-run` could stack unreviewed commits.  
- **Impact:** Violates Rule 2 (write boundary) and DEC-06 (fresh reviewer).  

---

### **Final Notes**  
- **Validation:** Use `scripts/benchmark_ollama.ps1` to tune size budgets.  
- **Governance:** Ensure `morning-sync` is gated by Ivan to comply with DEC-06.  
- **Visualizer Integration:** Reuse the visualizer’s `Outbox` as the dispatch channel to avoid parallel task systems.  

**Next Steps:**  
1. Approve Rule 9 in `AGENTS.md`.  
2. Validate file locations in `workbench/` directories.  
3. Tune size budgets via benchmarking.  
4. Gate `morning-sync` merges with Ivan’s approval.
