# Specialized Grounded-Citation Workflows & Fact-Checking (`cap-grounded-citations`)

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

Use whichever connectors or skills are enabled in the active harness;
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
