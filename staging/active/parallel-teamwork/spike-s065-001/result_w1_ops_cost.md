---
task_id: w1_ops_cost
status: completed
resource_id: groq-free
assigned_provider: groq
model: openai/gpt-oss-120b
latency_ms: 877
---

## Ops, FinOps & Rate‑Limit Resilience Review  

### Top 2 Strengths  
1. **Dynamic Provider Spreading** – `exclude_resource_ids` lets parallel Workers and the Critic be dispatched to distinct providers, reducing simultaneous quota exhaustion and smoothing daily spend across free‑tier buckets.  
2. **Layered Guardrails** – The 85 % daily‑quota and 75 % TPM throttles are applied before routing, guaranteeing that no single provider exceeds its contractual limits, which curtails unexpected over‑billing and protects downstream services from 429 cascades.  

### Top 2 Risks / Edge Cases  
1. **Race‑condition on quota_ledger.json** – Concurrent Workers may read the same “available” entry, both issue calls, then both record exhaustion, effectively double‑booking a provider and triggering premature daily lock‑out.  
2. **False‑exhaustion on 429** – A single HTTP 429 marks the resource exhausted for the entire UTC day, even if the limit was a short‑lived RPM spike; this can needlessly shift load to higher‑cost providers, inflating spend.  

### Highest‑Leverage Hardening Action  
Implement an atomic, in‑memory lock (or distributed lease) around quota ledger updates combined with a **cool‑down window** (e.g., 30 s) before marking a provider “exhausted.” This prevents race‑based over‑booking and distinguishes transient 429 bursts from true daily quota depletion, preserving cost efficiency while maintaining rate‑limit resilience.
