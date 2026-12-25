# GALILEO Verification Output Schema (Worked Example)

Topical depth for `concept-vetting` Mode A Step 3 (Verify). Pass this `output_schema` when delegating claim verification to an air-gapped GALILEO worker (or apply the identical JSON structure when running GALILEO inline, clearly labeled inline).

## Output Schema

```json
{
  "type": "object",
  "properties": {
    "claims": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "id": {"type": "string"},
          "claim": {"type": "string"},
          "tag": {"type": "string", "enum": ["VERIFIED", "CONTESTED", "UNVERIFIED"]},
          "proof": {"type": "string"},
          "source_url": {"type": "string"}
        },
        "required": ["id", "claim", "tag", "proof", "source_url"]
      }
    }
  },
  "required": ["claims"]
}
```

## Validation Rule

Validate the returned JSON against this schema before using it in Step 4 (Dual-Lens Audit). Reject any claim missing a required field or using a tag outside `VERIFIED | CONTESTED | UNVERIFIED`.

## Worked Example (MOVE 2.0 `tier-0-public` Source Vetting)

Source: `C:/src/move/docs/architecture/MOVE_2_0_SYSTEM_MANUAL.md` (`tier-0-public`; local repo verification + permitted external `web_reference` check)

Returned claims JSON:

```json
{
  "claims": [
    {
      "id": "C1",
      "claim": "MOVE 2.0 contract verification enforces registry parity and zero personal-intelligence references via verify_move_contracts.py --strict.",
      "tag": "VERIFIED",
      "proof": "Verified in C:/src/move/scripts/verify_move_contracts.py Check 4 and Check 8.",
      "source_url": "C:/src/move/scripts/verify_move_contracts.py"
    },
    {
      "id": "C2",
      "claim": "External proposal claims zero-token R0 gating eliminates all human macro-gate approvals.",
      "tag": "CONTESTED",
      "proof": "Contradicted by C:/src/move/governance/core-lifecycle.md and Human Gate Approval Authority (LAW-01): Macro-Gates 1-4 require explicit Commander approval.",
      "source_url": "C:/src/move/governance/core-lifecycle.md"
    },
    {
      "id": "C3",
      "claim": "Proposed external adapter claims compatibility with upcoming v3 runtime API.",
      "tag": "UNVERIFIED",
      "proof": "No primary specification or release artifact found in repo or upstream docs.",
      "source_url": "none"
    }
  ]
}
```
