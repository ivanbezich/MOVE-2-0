---
task_id: w1_ops_cost
status: completed
resource_id: groq-free
assigned_provider: groq
model: openai/gpt-oss-120b
latency_ms: 895
---

## Ops / FinOps & Rate‑Limit Resilience Review  

### Top 2 Strengths  
1. **Dynamic Provider‑Count Capping** – Limiting parallel Depth‑2 Workers to `min(3, distinct_eligible_providers)` automatically throttles spend and avoids over‑provisioning when provider diversity is low.  
2. **Quota‑Ledger Guardrails** – The 85 % daily quota and 75 % TPM thresholds, persisted in `quota_ledger.json`, give deterministic spend caps and prevent runaway consumption on “always‑free” resources.

### Top 2 Risks / Edge Cases  
1. **UTC‑Day Exhaustion on Single 429** – A transient 429 marks the whole resource as exhausted for the remainder of the UTC day, potentially starving the workflow even though the provider’s rate‑limit may have reset minutes later.  
2. **Provider Alias Collisions** – `exclude_resource_ids` relies on raw IDs; if multiple accounts share the same underlying provider alias (e.g., “aws‑us‑east‑1‑shared”), workers may still be co‑located, defeating spread and concentrating throttling risk.

### Highest‑Leverage Hardening Action  
Introduce **cool‑down‑aware exhaustion**: on a 429, record the exact retry‑after interval (or a configurable back‑off) instead of a blunt UTC‑day flag, and only re‑enable the candidate after the back‑off expires or the quota ledger resets. This preserves rate‑limit resilience while eliminating unnecessary full‑day outages.
