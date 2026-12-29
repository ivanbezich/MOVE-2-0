---
id: FOLLOWUP_galileo_facts_not_priors
created_at: "2026-12-27"
source_session: "S-104 (provisional)"
privacy_tier: tier-0-public
status: promoted
promoted_to: OI-galileo-facts-not-priors (done, S-128)
origin: "/aside"
---

# Follow-Up: Enforce "GALILEO First — Facts, Not Priors"

- **Trigger:** During `/critique` on concurrent session coordination (S-104 provisional), the agent stated as fact that *"most of what people call 'live multi-agent coordination' ... is expensive, fragile, and solves the wrong problem"* without running GALILEO (`cap-galileo`) or stamping `UNVERIFIED — EXTERNAL RESEARCH SKIPPED`.
- **Principal Correction:** *"always run galileo, we dont just think, we know facts. /aside, we need to fix this bad behaivour."*
- **Existing Rule Already Present:** `AGENTS.md` Rule 8 (GALILEO Research Routing) & Rule 12 (Due Diligence / `UNVERIFIED` stamp).
- **Proposed Fix (for HARVEST / Rule Audit, NOT yet applied):**
  1. Tighten `AGENTS.md` / `davinci/SKILL.md` critique & recommendation guardrails: before making *any* comparative claim about external industry practice ("most teams…", "X is fragile/overkill…"), either cite a verified `GALILEO` source **in the same turn** or explicitly mark the line `UNVERIFIED — EXTERNAL RESEARCH SKIPPED`.
  2. Add a quick self-check line in `/critique` mode separating **Verified SoT (repo/transcript/GALILEO)** from **Hypotheses/Priors**.
  3. Audit why Rule 12 was skipped in practice (ritual fatigue vs. missing pre-response trigger during `/critique`).
