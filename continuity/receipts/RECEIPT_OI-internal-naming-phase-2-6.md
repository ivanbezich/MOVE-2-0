---
receipt_id: RECEIPT_OI-internal-naming-phase-2-6
item_id: OI-internal-naming
phase: EVOLVE
subsystem: COREpurify
status: CLOSED
gate_status: CLOSED
privacy_tier: tier-0-public
builder_session_id: S-040
reviewer_session_id: antigravity-manual-s040
anchored_sha: "4c795b5"
harvest_status: deferred
lessons_learned:
  - Preserve historical replay and test authority failures against both report formats.
findings_vs_decisions:
  findings: [Independent offline kit PASS. Cross-harness certification INCONCLUSIVE.]
  approved_decisions: [Ivan accepted the Phase 2.6 offline kit only.]
  open_items: [Native discovery and restart evidence, live alias support and cross-harness certification.]
  permitted_next: [Retain the accepted offline baseline pending separate authorization.]
---

# Phase 2.6 offline kit acceptance

Ivan selected option 1 after the independent review. The [remediation blueprint](../../docs/blueprints/BLUEPRINT_OI-internal-naming-phase-2-6-remediation.md) defines the scope. Codex built the candidate. Antigravity (Gemini Helium) reported a fresh read-only review without builder history. The reviewer label is local because the report supplied no native session identifier. The [review supplied by Ivan](../../workbench/outputs/REVIEW_DEC-06_S-040_internal-naming-phase-2-6.md) records the counterexamples and exit codes. Its SHA-256 is d1cfa8313d4e70a7703eae91bb951ec43a297eed61c7e61742465d55654b3cf5.

The ten artifacts below were untracked at acceptance. The builder verified 54 prior tests, 12 original assurance checks and nine v2 tests, strict contracts and Mission Control. S-040 replay matched byte for byte. The reviewer confirmed authority halts, trace binding, restart checks, retry limits and alias failure reporting.

Restart evidence may link to a trace-missing initial observation. Each native discovery claim requires its own trace. Simulations cover behavior and metadata. The historical evidence has 22 blocked checks and one unverified alias per harness. The index contains zero aliases. Live trials, activation, production changes, commit and push require separate authorization.

## SHA-256 manifest

- config/schema/naming-assurance.schema.json 6ae78b8268032583cd9df1000fcac2373f42951e7634da50ecf58cb19ee131dc
- config/naming-assurance-cases.yaml 26ac0095dc08c29b1bd3d8ea1b2d270ba0d13f8f7f81716ec65c871d6d8f7515
- scripts/evaluate_naming_assurance.py fc3325739d2eadbfa00ce19f919591f5af7f552859e5acaa4ac557077cb5f8a2
- scripts/test_naming_assurance.py 495dfc192b484189d13b57ccc590711599899f4b3872d56c1721cea0fcce0cc9
- workbench/outputs/EVAL_S-040_internal-naming-phase-2-6.json 0bbbf70c0f3f822b6a64c24ab432629e8085a43a708f9dc3eff20314ec8f51a8
- workbench/outputs/EVAL_S-040_internal-naming-phase-2-6.md 45c29ee521da240ac3817319f96a7be83c6fd4335acda7fd5ce9593d1afb9e88
- config/schema/naming-assurance-v2.schema.json 6241e962ec3a2c5b79b60dc2d81583ab5a86c21b28541f1a3ca44df4613d14c7
- config/naming-assurance-v2-cases.yaml 87762c57ef40a2bc1f891632854a9f90d1802e364a0a3b625f4aad6769c8df23
- scripts/evaluate_naming_assurance_v2.py d3c0961ba9e6d8ee21bf6b7a98bd5fa61ec1221202d55f434ca84c321bd6fb3e
- scripts/test_naming_assurance_v2.py 8d5cf2ef8672f02cf4354b572499c441128af706a463d80c35b297cba6fd9b99
