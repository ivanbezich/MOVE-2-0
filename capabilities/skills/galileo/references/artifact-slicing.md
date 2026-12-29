# Artifact Slicing (`scripts/artifact_slicer.py` — On-Demand Reference)

Use the zero-LLM stdlib CLI `scripts/artifact_slicer.py` whenever GALILEO needs to inspect a **large (`>16 KB`)** index, extracted web page, JSON packet, or log **without loading the whole file into context**.

> **Enforcement level:** Discretionary-guided (not code-forced). Read verbatim passages directly via `peek --lines` or `--grep` when verifying exact quotes for `grounded-citations`.

## Common GALILEO Payloads
- `docs/knowledge/galileo-index.json` (`>16 KB` — inspect schema/entries via `--json-path`).
- `<active_workspace>/workbench/active/web-extract-*.md` (`>16 KB` — inspect heading tree, then `peek` target sections).
- Large JSON evidence dumps, evaluation outputs (`EVAL_*.json`), or build/runtime logs.

## Commands

```powershell
# 1. Skeletonize (>16 KB -> ~500-1500 est. tokens + claim-ticket hash)
py -3 -B scripts/artifact_slicer.py skeletonize --input <path> --workspace <active_workspace>

# 2. Retrieve only what you need (by hash from the skeleton header)
py -3 -B scripts/artifact_slicer.py peek --hash <hash16> --workspace <active_workspace> --lines 120:180
py -3 -B scripts/artifact_slicer.py peek --hash <hash16> --workspace <active_workspace> --grep "keyword" -C 2
py -3 -B scripts/artifact_slicer.py peek --hash <hash16> --workspace <active_workspace> --json-path "$[0:5].source_url"

# 3. Lease- and active-session-aware TTL cleanup (default 24h)
py -3 -B scripts/artifact_slicer.py gc --workspace <active_workspace> --ttl-hours 24
```

## Guardrails
- **Workspace isolation:** Always pass `--workspace <active_workspace>` so Tier-1 private blobs stay in that workspace's `workbench/.cache/raw/` (never spilled into `C:\src\move\`).
- **Ephemeral hashes only:** Never cite a `.cache/raw/<hash>.dat` hash as a permanent source in `galileo-index.json`, `continuity/receipts/`, or `workbench/outputs/`. Cite the underlying file/URL instead.
- **No blind slicing for quote verification:** Skeletons summarize structure; always verify exact quotes against the full source or a `peek --lines` verbatim slice before tagging a claim `VERIFIED`.
