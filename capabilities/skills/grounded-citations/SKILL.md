---
name: grounded-citations
capability_id: cap-grounded-citations
description: >-
  Ground answers, reports, and architecture reviews in verifiable numbered citations using a deterministic stdlib URL-to-[n] ledger and verbatim-quote verifier.
version: "1.3.0"
author: "Hermes Agent + Teknium (adapted by ivan-bezich)"
license: MIT
platforms: [windows, linux, macos]
domain: research-grounding
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-12-13"
  source_agent: antigravity
  source_tool: import-skill
  context: hermes-freeze-week-adopt-sprint
  imported_from: "hermes:skills/research/grounded-citations/SKILL.md (v1.2.0)"
compatible_participants:
  - antigravity
  - hermes
  - ivan-bezich
metadata:
  hermes:
    tags: ['grounded-citations', 'citations', 'research', 'grounding', 'verification']
    related_skills: ['galileo', 'technical-writer', 'folio', 'scriba', 'concept-vetting']
---

# Grounded Citations

Every claim taken from an outside source gets an inline numbered citation and a `Sources:` list. A deterministic ledger script (`scripts/sources.py`) owns the `url -> [n]` mapping so numbers and URLs come from retrieval, never from memory. For high-stakes work, verbatim quotes are attached to each source (rejected unless literally present in the fetched page text), model-knowledge claims are flagged `[unverified]`, and `verify --evidence` fails any draft whose cited sources lack evidence.

See [citation-formats.md](references/citation-formats.md) for target-specific formatting, [grounding-rationale.md](references/grounding-rationale.md) for design basis, and [workflows-and-fact-checking.md](references/workflows-and-fact-checking.md) for architecture proposal reconciliation, durable MOVE research retention, multi-platform sweeps, and Fact-Checking Mode.

## When to Use

- Research, comparisons, news summaries, or "what is the current state of X"
- Any deliverable written to disk quoting, paraphrasing, or reporting outside facts (reports, briefs, docs, decks, wiki pages)
- Reconciling internal architecture proposals against baseline MOVE contracts
- Fact-finding where the user will check your work, or multi-source synthesis with conflicting sources
- *Skip* when retrieval is incidental (quick syntax/version lookup mid-coding, casual chat, creative writing).
- **Boundary vs. `cap-galileo`:** `scripts/sources.py` is the **task-scoped** citation ledger for a single report/review. Durable cross-session external knowledge indexing and writer `citation-packet` handoffs live in `scripts/galileo_index.py` (`cap-galileo`).

## Prerequisites & How to Run

Python 3 stdlib only (`scripts/sources.py`). Ledger path resolution (first match wins): (1) `--ledger <path>`, (2) `$MOVE_CITATION_LEDGER`, (3) `$HERMES_CITATION_LEDGER`, (4) `~/.cache/move-citations/ledger.json`.

```bash
S=C:/src/move/capabilities/skills/grounded-citations/scripts/sources.py
python "$S" reset                                  # start a clean ledger (idempotent add, URL-normalized)
python "$S" add https://example.com/a --title "A"  # prints: [1]
python "$S" list                                   # ledger table (--json optional)
python "$S" render --cited-in draft.md             # render Sources: block (--replace-in draft.md rewrites in place)
python "$S" verify draft.md --strict --min-coverage 0.5
```

## Quick Reference

| Action | Command |
|---|---|
| Fresh ledger for a new task | `sources.py reset` |
| Register one or more URLs | `sources.py add <url1> [<url2> ...] [--title T]` |
| Register from JSON tool output | `sources.py ingest results.json` |
| Attach verbatim evidence quote | `sources.py quote <id> --text "exact wording" --from page.txt` |
| Render `Sources:` block | `sources.py render [--style markdown\|plain\|footnotes\|bibtex\|evidence] [--only 1,3] [--cited-in draft.md] [--replace-in draft.md]` |
| Check a draft's citations | `sources.py verify draft.md [--strict] [--min-coverage 0.6] [--evidence]` |

## Procedure

1. **Reset the ledger** at the start of a new grounded task (skip reset when continuing an existing draft so ids remain stable).
2. **Register every source at retrieval time** (`sources.py add` or `ingest`) *before* writing prose — never register later from memory.
3. **Write cite-while-drafting:** Place bracketed id(s) immediately after each supported sentence with no leading space and max 3 ids per sentence (`Ice floats because it is less dense than liquid water.[1][2]`). Use only ledger-returned ids; never invent ids or URLs. Model-knowledge claims get no citation (or `[unverified]` in Fact-Checking Mode). Present conflicting sources with their own ids; quote exact figures/dates/names and flag missing sources explicitly.
4. **Append the `Sources:` block** mechanically via `sources.py render --cited-in <draft>` (or `--only <ids>` for short chat replies).
5. **Verify before delivering:** Run `sources.py verify <draft>` (exits non-zero on unknown ids, ledger mismatch, or thin coverage); fix and re-run.

## Specialized Workflows (Load [workflows-and-fact-checking.md](references/workflows-and-fact-checking.md) When Applicable)

- **Reconcile internal architecture proposals:** Local anchor keying, loading live `capabilities/skills/*/SKILL.md` contracts directly on disk, comparing phase vs. posture, preserving approved rulings until Ivan explicitly revises them, and checking decision vs. source coverage separately.
- **Preserve reusable research in MOVE:** Registering durable `src:` / `entry_id` sources via `scripts/galileo_index.py` (`docs/knowledge/galileo-index.json` for `tier-0-public`; active workspace `workbench/active/galileo-index.json` for `tier-1-personal-private`) + `verify_move_contracts.py --strict`.
- **Multi-Platform Sweeps:** Fanning out across open web, community forums, changelogs, video transcripts, code/issues, and social channels while separating user sentiment from primary measurement.
- **Fact-Checking Mode:** Attaching verbatim quotes (`quote <id> --text ... --from page.txt`), flagging unsourced claims `[unverified]`, cross-checking disputed facts, and gating with `verify --evidence --min-coverage 0.5` + `render --style evidence --replace-in`.

## Pitfalls

- Never register after writing, renumber mid-task, retype URLs, hand-edit `## Sources`, paraphrase into `quote --text`, cite search snippets without fetching the page, exceed 3 ids/sentence, or put ledger citations inside code/config files.
- For parallel subagents whose outputs merge, point all workers at one shared ledger via `--ledger` or `$MOVE_CITATION_LEDGER`.
