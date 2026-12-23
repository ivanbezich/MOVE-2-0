# JOB-20261222-001: Closure-Evidence Caveat Audit (OI-harness-tool-sync & OI-harvest-s-007)

- **Status:** done
- **Kind:** analyze_files | **Profile:** code | **Node:** local | **Model:** qwen3-hermes:8b
- **Elapsed:** 380.17s | **Gen tok/s:** 5.9
- **Files:** c:\src\move\continuity\items\OI-harness-tool-sync.yaml, c:\src\move\continuity\items\OI-harvest-s-007-closeout-gap.yaml, c:\src\move\continuity\receipts\RECEIPT_OI-harness-tool-sync.md, c:\src\move\continuity\receipts\RECEIPT_CLOSEOUT_S-007_IMPORT_SECURITY_AUDIT.md

## Output

### Dashboard Checker Caveat Explanation  
The **closure-evidence caveat** ('Missing or outside the allowed local receipt locations') arises because:  
1. **`receipt_ref` fields** in both items point to **filenames only**, not full paths.  
2. The **allowed local receipt locations** likely require **absolute paths** (e.g., `receipts/RECEIPT_*`) or **relative paths** within a specific directory (e.g., `receipts/`).  
3. The **filenames** (`RECEIPT_OI-harness-tool-sync.md`, `RECEIPT_CLOSEOUT_S-007_IMPORT_SECURITY_AUDIT.md`) are valid, but the **missing directory context** (`receipts/`) triggers the checker to flag them as "outside allowed locations."  

---

### Key Comparisons  
| Field                | Item 1 (`OI-harness-tool-sync`) | Item 2 (`OI-harvest-s-007-closeout-gap`) |  
|----------------------|----------------------------------|-------------------------------------------|  
| **`receipt_ref`**    | `RECEIPT_OI-harness-tool-sync.md` | `RECEIPT_CLOSEOUT_S-007_IMPORT_SECURITY_AUDIT.md` |  
| **Filename**         | `RECEIPT_OI-harness-tool-sync.md` | `RECEIPT_CLOSEOUT_S-007_IMPORT_SECURITY_AUDIT.md` |  
| **Frontmatter**      | Valid (receipt_id, task_id, etc.) | Valid (receipt_id, task_id, etc.) |  
| **`harvest_status`** | `complete`                       | `complete`                                |  

---

### Morning Evaluation Checklist  
**Report-Only Fixes** (do not modify profile/secrets):  
1. **Update `receipt_ref` in `OI-harness-tool-sync.yaml`** to include the full path:  
   - **From**: `RECEIPT_OI-harness-tool-sync.md`  
   - **To**: `receipts/RECEIPT_OI-harness-tool-sync.md`  

2. **Update `receipt_ref` in `OI-harvest-s-007-closeout-gap.yaml`** to include the full path:  
   - **From**: `RECEIPT_CLOSEOUT_S-007_IMPORT_SECURITY_AUDIT.md`  
   - **To**: `receipts/RECEIPT_CLOSEOUT_S-007_IMPORT_SECURITY_AUDIT.md`  

3. **Verify `harvest_status`** in both receipts is `complete` (already satisfied).  
4. **Confirm filenames** match `receipt_ref` values (already satisfied).  
5. **Check frontmatter** for consistency (already valid).  

---  
**Next Steps**: Commit fixes to `receipt_ref` fields to align with allowed local receipt locations.
