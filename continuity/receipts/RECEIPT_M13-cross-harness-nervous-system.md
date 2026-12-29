---
receipt_id: "RECEIPT_M13-cross-harness-nervous-system"
task_id: "SPRINT-M13-cross-harness-nervous-system"
item_id: "OI-multiharness-protocol"
closed_items:
  - "OI-multiharness-protocol"
  - "SPRINT-M13-cross-harness-nervous-system"
phase: "EVOLVE"
subsystem: "COREpurify"
gate_status: "CLOSED"
status: "CLOSED"
privacy_tier: "tier-0-public"
builder_session_id: "S-026..S-030, S-131"
reviewer_session_id: "human-ivan"
anchored_sha: "ed02f56"
harvest_status: "complete"
harvest_audit:
  skill_workflow: "Wired move-comms-hub -> hermes-gateway loopback webhook on oracle-ollama-arm-01 and shipped single-family HMAC signing in tools/whatsapp-bridge."
  prompt_pattern: "Enforced Hermes native V2 HMAC-SHA256 signing (X-Webhook-Timestamp + X-Webhook-Signature-V2) over exact serialized rawBody."
  template_boilerplate: "Added buildHermesAuthHeaders() in tools/whatsapp-bridge/src/router.mjs and non-secret status fields in GET /api/routing."
  decision_lesson: "Hermes native webhook routes reject Authorization: Bearer and require single-family HMAC signing; never emit multiple signature header families on one request."
  identity_context: "None in MOVE Common (tier-0-public hygiene preserved; shared webhook secret generated and stored exclusively on oracle-ollama-arm-01)."
findings_vs_decisions:
  findings:
    - "5 Red Lines: PASS (zero Tier-2 secrets, private IPs, or personal profile/ data in MOVE Common; Oracle webhook secret generated and stored exclusively on oracle-ollama-arm-01)."
    - "M13.1 — Cross-Harness CLI Parity & Hygiene (e6dc20d): PASS — added MOVE_GDRIVE_BIN override in scripts/ai_bus.py so all harnesses resolve the same verified gdrive CLI regardless of PATH order."
    - "M13.1b — DAVINCI Bugfix & Context Hygiene (032a19c / 98c3a1d): PASS — honored dec06_waiver on fast-track closes in scripts/mission_control_transition.py, deduplicated wake-up reads, and added reference-selector + S1_FACTS_LOCKED handoff capsule in capabilities/skills/davinci/SKILL.md."
    - "M13.2 — Live Cross-Harness Dispatch Bridge (0752628, OI-multiharness-protocol closed in S-030): PASS — shipped scripts/mission_control_dispatch.py (local-first dispatch bridge, isolated worktrees, Rule 009 compliant receipt collection; 17/17 tests passing)."
    - "M13.3 & M13.3b — Demand-vs-Supply Resource Register & Deterministic Claim Router (810a550 / 69baf60 / 9dfbe50): PASS — upgraded config/schema/resource-register.schema.json + scripts/resource_register.py and shipped scripts/mission_control_router.py + mission_control_transition.py route/claim --strict-route (5/5 router tests + 24/24 mission_control tests)."
    - "M13.4 — Cloud Oracle Target & Loopback Hermes Webhook (S-131): PASS — added single-family HMAC signing (generic V2 X-Webhook-Timestamp + X-Webhook-Signature-V2, github X-Hub-Signature-256, bearer fallback) to tools/whatsapp-bridge/src/{router,bridge}.mjs (14/14 npm test pass); enabled hermes-gateway webhook on 127.0.0.1:8644 on oracle-ollama-arm-01, subscribed move-comms-hub (--events authorized_dispatch --signature generic), surgically patched /opt/move-comms-hub/src/{router,bridge}.mjs, and verified live loopback dispatch ({forwarded: true, status: 200}) with WhatsApp state=connected."
  approved_decisions:
    - "Ivan approved Gate-4 closure of OI-multiharness-protocol in S-030 (ed02f56)."
    - "Ivan authorized M13.4 Oracle webhook wiring, live smoke test, and SPRINT-M13 closure on 2026-12-28 (S-131)."
  open_items:
    - "Remote git push remains held pending explicit Principal push authorization."
  permitted_next:
    - "Commit SPRINT-M13 closure and tools/whatsapp-bridge HMAC patch via cap-scriba."
    - "Proceed to M14 (Living Sensory & Memory Layer) or current Sync-Tower / inbox priorities."
lessons_learned: "Hermes native webhook routes reject Authorization: Bearer and require single-family HMAC signing (X-Webhook-Timestamp + X-Webhook-Signature-V2 for generic, X-Hub-Signature-256 for github) over the exact serialized rawBody."
reviewed_at: "2026-12-28T23:12:00-06:00"
closed_at: "2026-12-28T23:12:00-06:00"
---

# Gate-4 Receipt — `SPRINT-M13-cross-harness-nervous-system`

## Verdict: `CLOSED` (Approved by Ivan)

- **Sprint:** [SPRINT-M13-cross-harness-nervous-system.yaml](../sprints/SPRINT-M13-cross-harness-nervous-system.yaml)
- **Roadmap:** [ROADMAP.md](../../docs/ROADMAP.md)
- **Work Item:** [OI-multiharness-protocol.yaml](../items/OI-multiharness-protocol.yaml) (closed in `S-030`)

### Verified Deliverables (`M13.1`–`M13.4`)
1. **`M13.1` (`e6dc20d`):** `MOVE_GDRIVE_BIN` override in `scripts/ai_bus.py` for cross-harness `gdrive` CLI parity.
2. **`M13.1b` (`032a19c` / `98c3a1d`):** `dec06_waiver` fast-track fix in `scripts/mission_control_transition.py` and `capabilities/skills/davinci/SKILL.md` hygiene.
3. **`M13.2` (`0752628`):** `scripts/mission_control_dispatch.py` cross-harness dispatch bridge (`OI-multiharness-protocol` closed in `S-030`).
4. **`M13.3` & `M13.3b` (`810a550` / `69baf60` / `9dfbe50`):** Resource register schema/CLI upgrades + deterministic claim-time router (`scripts/mission_control_router.py`).
5. **`M13.4` (`S-131`):**
   - Local `tools/whatsapp-bridge`: added `buildHermesAuthHeaders` (`generic` V2, `github`, `bearer`) and `GET /api/routing` non-secret flags (`14/14` `npm test` pass, `0` privacy scan hits).
   - Oracle (`oracle-ollama-arm-01`): `hermes-gateway.service` webhook enabled on `127.0.0.1:8644`, `move-comms-hub` route subscribed (`--events authorized_dispatch --signature generic`), `/opt/move-comms-hub/src/{router,bridge}.mjs` patched, `move-comms-hub.service` active (`state=connected`), and live loopback `forwardDispatchToHermes` smoke test returned `{"forwarded":true,"status":200}`.
