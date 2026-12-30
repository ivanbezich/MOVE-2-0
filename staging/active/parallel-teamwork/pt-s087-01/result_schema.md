# Result: `schema_dates_provenance`

- **Task ID:** `schema_dates_provenance`
- **Status:** `completed`
- **Baseline:** `main @ 9d9c9bc`
- **Changed files:**
  - `config/schema/work-item.schema.json` (+27 / -0 lines)

## Exact JSON Diff Summary

Added two **optional** properties (not added to `required`) immediately before `updated_at` in `config/schema/work-item.schema.json`:

1. `created_at`: `{"type": ["string", "null"], "description": "Optional ISO-8601 UTC timestamp when this work item first entered the backlog/tracker."}`
2. `provenance`: `{"type": ["object", "null"], "additionalProperties": true, "description": "Optional origin metadata recording where and how this work item was created.", "properties": {...}}` with nullable string sub-properties `source`, `created_by`, `session_id`, and `source_ref`.

```diff
diff --git a/config/schema/work-item.schema.json b/config/schema/work-item.schema.json
index 241a13d..76990a1 100644
--- a/config/schema/work-item.schema.json
+++ b/config/schema/work-item.schema.json
@@ -213,6 +213,33 @@
         }
       }
     },
+    "created_at": {
+      "type": ["string", "null"],
+      "description": "Optional ISO-8601 UTC timestamp when this work item first entered the backlog/tracker."
+    },
+    "provenance": {
+      "type": ["object", "null"],
+      "additionalProperties": true,
+      "description": "Optional origin metadata recording where and how this work item was created.",
+      "properties": {
+        "source": {
+          "type": ["string", "null"],
+          "description": "Origin surface or document (e.g. session-handoff, harvest, ai-bus, user-request, receipt)."
+        },
+        "created_by": {
+          "type": ["string", "null"],
+          "description": "Participant or human ID that authored the item."
+        },
+        "session_id": {
+          "type": ["string", "null"],
+          "description": "Session ID where the item was captured (e.g. S-087)."
+        },
+        "source_ref": {
+          "type": ["string", "null"],
+          "description": "Optional path/URL/receipt/commit pointer to the originating record."
+        }
+      }
+    },
     "updated_at": {
       "type": "string",
       "minLength": 1
```

## R0 Verification Output

- `py -3 -B scripts/compile_mission_control.py --root . --verify`
  - Output: `MISSION CONTROL VERIFY PASSED`
  - Exit code: `0`
- `py -3 -B scripts/verify_move_contracts.py --root . --strict`
  - Output: `MOVE CONTRACT VERIFICATION PASSED (strict=True)`
  - Exit code: `0`
- Synthetic `jsonschema.Draft202012Validator` check:
  - `SYNTHETIC_POPULATED=PASS` (`created_at` + full `provenance` including an extra property)
  - `SYNTHETIC_NULLS=PASS` (`created_at: null`, `provenance: null`)
  - `SYNTHETIC_OMITTED=PASS` (neither property present)
  - `REQUIRED_CHECK=PASS` (neither property in `required`)
  - Exit code: `0`
