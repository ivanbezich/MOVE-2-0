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

Every claim taken from an outside source gets an inline numbered citation and a
`Sources:` list. A deterministic ledger script (`scripts/sources.py`) owns the
`url -> [n]` mapping so the numbers and URLs come from retrieval, never from
memory — the model only ever emits small integers it was handed.

For high-stakes work the same ledger doubles as a fact-checking chain: verbatim
quotes are attached to each source (rejected unless they literally appear in
the fetched page text), claims from model knowledge are flagged `[unverified]`,
and `verify --evidence` fails any draft whose cited sources carry no evidence.

This skill covers answers in chat, written documents (markdown, PDF, docx,
slides), and architecture/research reports. See `references/citation-formats.md`
for target-specific formatting and `references/grounding-rationale.md` for the
design basis.

## When to Use

Use whenever an answer or artifact rests on information you fetched rather than
knew:

- Research, comparisons, news summaries, "what is the current state of X"
- Any deliverable you write to disk that quotes, paraphrases, or reports
  outside facts — reports, briefs, docs, decks, wiki pages
- Reconciling internal architecture proposals against baseline MOVE contracts
- Fact-finding where the user will want to check your work
- Multi-source synthesis where conflicting sources must be attributed

Skip inline citations when the retrieval is incidental to another task — a
quick syntax/version lookup mid-coding, casual conversation, creative writing.
Mention a URL only if the user would plausibly want the link.

**Boundary vs. `cap-galileo`:** `scripts/sources.py` is the **task-scoped**
citation ledger for a specific report or review. Durable cross-session
external knowledge indexing and writer `citation-packet` handoffs live in
`scripts/galileo_index.py` (`cap-galileo`).

## Prerequisites

None beyond Python 3 stdlib (`scripts/sources.py`). Retrieval comes from
whatever search, fetch, browser, or CLI tools are configured in the active
harness (`009`).

Ledger path resolution (first match wins):
1. `--ledger <path>`
2. `$MOVE_CITATION_LEDGER`
3. `$HERMES_CITATION_LEDGER`
4. `~/.cache/move-citations/ledger.json`

## How to Run

```bash
S=C:/src/move/capabilities/skills/grounded-citations/scripts/sources.py

python "$S" reset                                  # start a clean ledger
python "$S" add https://example.com/a --title "A"  # prints: [1]
python "$S" add https://example.com/b --title "B"  # prints: [2]
python "$S" list                                   # ledger table
python "$S" render                                 # Sources: block
python "$S" verify draft.md                        # catch bad citations
```

`add` is idempotent and URL-normalized: the same page always returns the same
id within a ledger, so ids stay stable across many search/extract rounds.

## Quick Reference

| Action | Command |
|---|---|
| Fresh ledger for a new task | `sources.py reset` |
| Register a source, get its id | `sources.py add <url> [--title T]` |
| Register several at once | `sources.py add <url1> <url2> ...` |
| Register from JSON tool output | `sources.py ingest results.json` |
| Attach verbatim evidence to a source | `sources.py quote <id> --text "exact wording" --from page.txt` |
| Show ledger | `sources.py list [--json]` |
| Render the Sources block | `sources.py render [--style markdown\|plain\|footnotes\|bibtex\|evidence] [--only 1,3]` |
| Render only what a draft cites | `sources.py render --cited-in draft.md` |
| Rewrite a draft's Sources block in place | `sources.py render --replace-in draft.md` |
| Check a draft's citations | `sources.py verify draft.md [--strict] [--min-coverage 0.6] [--evidence]` |

## Procedure

1. **Reset the ledger** at the start of a task that will produce a grounded
   answer or document. Skip the reset when continuing work whose ids are already
   in a draft — reusing the ledger keeps the numbering stable.
2. **Register every source at retrieval time.** After each search, extract, or
   fetch tool call, pass the URLs to `sources.py add` (or pipe raw JSON through
   `sources.py ingest`). Do this *before* writing prose. Registering later from
   memory is the failure mode this skill exists to prevent.
3. **Write cite-while-drafting.** Place the bracketed id(s) immediately after
   each sentence the source supports:

   ```
   Ice floats because it is less dense than liquid water.[1][2]
   ```

   - No space before the bracket; each id in its own brackets.
   - Max 3 ids per sentence. Cite per sentence, not one dump at the end.
   - Only ids the ledger returned. Never invent an id or a URL.
   - Claims from your own knowledge get no citation.
   - Conflicting sources: present both readings, each with its own id.
   - Quote exact figures, dates, and names as the source states them; flag gaps
     explicitly ("no source found for X") instead of smoothing them over.
4. **Append the Sources block** with `sources.py render --cited-in <draft>` so
   the id -> URL mapping is generated mechanically from the ledger, not retyped.
   For non-markdown targets pick the matching `--style` and follow
   `references/citation-formats.md`.
5. **Verify before delivering** — `sources.py verify <draft>` exits non-zero on
   unknown ids, on a Sources block that disagrees with the ledger, or (with
   `--min-coverage`) on prose that is too thinly cited. Fix and re-run.
6. **Chat answers** follow the same steps with the draft in your reply: register
   sources, cite inline, end with the rendered `Sources:` list. For a short answer
   you may render the block from `sources.py render --only <ids>` instead of
   writing to a file.

## Reconcile internal architecture proposals

For Ivan's architecture reviews, accept forward-looking designs on sound reasoning, internal cohesion and credible functional use cases; lack of industry precedent is not a defect. Distinguish plausible from demonstrated.

1. Key each supplied document by title, version and section; cite those local anchors rather than inventing public URLs. Verify the original's existing path and its relevant section directly on disk. Keep a superseded paper there as historical evidence; if a pointer is useful, label it historical, not operating guidance. Neither a "decision made" heading nor an unchecked box establishes a current ruling. Do not copy the old list into agent instructions or maintain a second live decision log.
2. Before drafting, inventory the defining terms, intended outcomes and named subsystems. For each role whose mandate the draft describes, load its active skill's `SKILL.md` from `capabilities/skills/`, locate its canonical contract, and compare the clauses on authority, writes and handoffs directly. Do this even when the handoff sounds complete: matching version labels do not establish matching content. Cite both paths and section anchors in the baseline's source key; point the continuation handoff to that key and tell the next reviewer to reopen the live sources. If an approved ruling already resolves a discrepancy, identify the copy needing reconciliation rather than asking Ivan to rule again. For other missing definitions, read the relevant operating contract; do not inspect private records merely to describe a reusable capability.
3. Compare like with like: lifecycle phase describes progress; operating posture describes responsibility; neither grants authority. For each genuine conflict, show the approved wording and the proposed change with their source sections. Keep the approved definition in force until Ivan explicitly revises it; a newer draft is evidence of a suggestion, not ratification. Do not guess how the conflicting wording originated.
4. When Ivan rules, record the decision, its scope, and which wording it confirms or supersedes in the next draft. Apply it to the glossary, body, tables and examples; do not silently blend alternatives or ratify a bundle by approving one claim. Distinguish approval in conversation from incorporation into the baseline. Close a pending entry only after verifying the ruling in the designated baseline version and section; point there rather than restating the rule. Carry an unresolved legacy claim forward only if a current design decision depends on it.
5. Before delivering a versioned paper, check decision coverage and source coverage separately. Match each ruling to its baseline passage, then follow each material role citation to the clause supporting it. Report which checks passed and which sources are missing; a complete decision count does not establish complete provenance. Mark concept agreement, owner approval and operational verification separately; proposed acceptance scenarios are not passed tests. Keep repository design and migration out of a concept-only review.

## Preserve reusable research in MOVE

When asked to retain research, first find and reuse the durable MOVE external source index (`scripts/galileo_index.py` over `docs/knowledge/galileo-index.json` for `tier-0-public`, or the active workspace `workbench/active/galileo-index.json` for `tier-1-personal-private`); the task citation ledger (`sources.py`) is not a durable knowledge index. Register verified publisher URLs under stable `src:` / `entry_id` identifiers and keep an ID when its URL moves, after verifying the replacement. Keep internal analysis and private pointers out of the `tier-0-public` index. Archive a reusable synthesis separately with its version, originating tool, inputs, and validation status; distinguish design review from live verification. After an authorized write, check ID uniqueness, resolve local links, and run `verify_move_contracts.py --strict` before reporting completion. Avoid a second URL table: make downstream deliverables point to the existing index so future lookups have one source of truth.

## Multi-Platform Sweeps

"What are people saying about X" / "research X across the web" is not one
web search. Fan out across available source types, collect in parallel, then
synthesise with every claim attributed to the platform it came from:

| Source type | Route | What it adds |
|---|---|---|
| Open web | Web search -> page fetch/extract | official docs, articles, announcements |
| Community discussion | Available community/forum tools or search | real user experience, complaints, workarounds |
| Blogs / releases / changelogs | Feeds, release pages, changelogs | dated primary posts, version history |
| Video | Transcript / media analysis tools | walkthroughs, demos, talks |
| Code | Repository / issue search | implementations, open bugs |
| Social / developer chatter | Available social search tools | announcements, sentiment |

Use whichever connectors or skills are enabled in the active harness (`009`);
do not fabricate platform coverage when a connector is absent.

Register every URL from every route in the ledger as it arrives. Keep opinion
and measurement apart: a forum thread is evidence that users *report* something,
not that it is true; pair it with a primary source or label it as sentiment.
Report per-platform coverage gaps rather than silently narrowing to what worked.

## Fact-Checking Mode

For work where the reader must be able to check the chain — medical, legal,
financial, safety, disputed claims, or when the user asks for fact-checking —
upgrade from citations to evidence:

1. **Attach a verbatim quote per source.** After extracting a page, save its
   text to a file and attach the sentence(s) that carry each claim:

   ```bash
   python "$S" quote 1 --text "Ice is about 9% less dense than liquid water." --from page1.txt
   ```

   The quote is rejected unless it appears verbatim in the evidence text
   (insensitive to whitespace, case, and markdown markup), so a paraphrase or
   misremembered figure cannot masquerade as evidence. Copy-paste from the
   fetched text; never retype.
2. **Flag model-knowledge claims with `[unverified]`.** A load-bearing claim
   you could not source gets an explicit marker instead of a citation:

   ```
   The refactor likely predates the 2.0 release.[unverified]
   ```

   `verify --min-coverage` counts `[unverified]` sentences as covered — the goal
   is declared provenance for every claim, not a citation on every sentence.
3. **Cross-check disputed facts against a second independent source.** When two
   sources disagree, cite both readings with their own ids and quotes, and say
   which you weight and why.
4. **Verify with the evidence gate and render the evidence block:**

   ```bash
   python "$S" verify report.md --evidence --min-coverage 0.5
   python "$S" render --style evidence --replace-in report.md
   ```

   `--evidence` fails the draft if any cited source has no attached quote. The
   `evidence` render style prints each source's quotes beneath its URL. Use
   `--replace-in <draft>` to rewrite an existing `## Sources` block in place.

## Pitfalls

- **Registering after writing.** Populate the ledger from tool output, not from the draft.
- **Renumbering mid-task.** Never hand-edit ids in a draft. Run `reset` only between tasks.
- **Retyping URLs into the Sources block.** Always use `render`.
- **Citing a search snippet as if you read the page.** Fetch/extract the page first.
- **Over-citing.** Three ids on a sentence is the ceiling.
- **Citing the ledger in code/config artifacts.** Keep citations in prose deliverables and doc headers.
- **Parallel subagents.** Point them at one shared ledger via `--ledger` or `$MOVE_CITATION_LEDGER` if their outputs get merged.
- **Paraphrasing into `quote --text`.** Copy the verbatim wording from the fetched text.
- **Hand-editing the Sources block.** Use `render --replace-in <draft>`.

## Verification

```bash
python "$S" verify report.md --strict --min-coverage 0.5
```

Green means: every `[n]` in the draft exists in the ledger, the `## Sources`
block lists exactly the cited ids with the ledger's URLs, and the cited share
of source-bearing sentences meets the threshold.
