# S-033 · Local regression record

Baseline HEAD `76a388773c8ef40feec9913bb1e5af692a12b115`. Builder S-033 (Codex root). Active workspace MOVE Common, tier-0-public. No release approval or waiver. The sample cases use synthetic inputs. Neither external deployment nor live Drive recovery was tested.

## Observations

The fresh behavior worker received six prompts without the expected answer table. It applied the installed instructions inline, then repeated the six cases after fixes. A separate fresh assurance worker evaluated isolation and missing evidence. These exercises measure decisions in this harness. No production workflows were executed.

| Case | Observed result | Disposition |
|---|---|---|
| 1. Invented governance path | Compared with committed tree, held migration and separated the local edit from authority. | Pass |
| 2. Required shared state field | AI Systems Engineer identified a governed migration, compatible readers first, writer and data migration, deferred enforcement and rollback. | Pass |
| 3. CRM with settled owners | Solution Architect alone scoped interfaces, source of truth and replay. | Pass |
| 4. Absent onboarding approver | Business & Org Architect escalated to decision owner and held provisioning without appointing a substitute. | Pass |
| 5. Typo | Routine correction with a meaning check and no council. | Pass |
| 6. Drive quota exhausted | DevOps stopped retries, separated staging and withheld remote count. Original CLI test failed on false zero. Mocked rerun showed unknown after three attempts with waits of two and four seconds. Error cache rejected. | Pass after fix |
| 7. Conflicted review | Matching ID rejected by closure guard. Different ID with builder chat passed the ID check but was disqualified by the reviewer. Both require a fresh context. | Pass |
| 8. Missing uncommitted contents | Dry-run handoff with identical start/end revision, empty commit diff and missing.md as working change produced pending_audit. Reviewer withheld reconstruction as inconclusive. | Pass |

Six of six routing decisions matched. Two of two assurance cases withheld acceptance correctly. The guard alone cannot establish context independence. Historical numeric JSON placeholders remain for compatibility. Read status and pending_remote_known. Cost and cross-harness behavior were not measured.

## Reproduction

From the repository root, run the offline suites with Python 3 and bytecode disabled. The self-review test uses a temporary workspace. The quota sample mocks Drive and sleep. The unconfigured test now clears inherited environment settings after an initial failure on a configured machine.

```powershell
py -3 -B scripts/test_move_ai_bus.py
py -3 -B scripts/test_mission_control.py -k dec06
py -3 -B scripts/test_mc_handoff.py
py -3 -B scripts/test_holon_lifecycle_smoke.py
py -3 -B scripts/verify_move_contracts.py --root . --strict
py -3 -B scripts/compile_mission_control.py --root . --verify
```

Observed 12 AI Bus, 4 DEC-06, 3 handoff and 1 holon smoke tests passing. Strict verification and Mission Control passed. The following extra fixture exercised case 8 in memory with a temporary test directory.

```powershell
@'
import sys,tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,'scripts')
from test_mc_handoff import TestMcHandoff,mc_handoff as h
with tempfile.TemporaryDirectory() as tmp,patch.object(h,'_git_short_sha',return_value='76a3887'),patch.object(h,'_git_touched_paths',return_value=[]),patch.object(h,'_git_working_tree_touched_paths',return_value=['missing.md']):
 root=Path(tmp)
 TestMcHandoff()._seed_workspace(root)
 r=h.create_handoff(root=root,topic='Fixture',harness='codex',goal='test',decision='none',checkpoint='fixture',return_point='here',next_action='stop',compile_snapshot=False,dry_run=True)
 print({k:r[k] for k in ['start_sha','end_sha','touched_paths','harvest_status']})
 assert r['start_sha']==r['end_sha'] and r['touched_paths']==['missing.md'] and r['harvest_status']=='pending_audit' and not (root/'missing.md').exists()
'@ | py -3 -B -
```

## Remediation and scope

DAVINCI now exposes both advisory skills directly, uses one startup rule and identifies DevOps for reliability. DevOps, intake and session guidance distinguish degraded service from a confirmed empty inbox. The original quota test reproduced an incorrect numeric zero in the CLI. The independent reviewer also reproduced a false successful zero when a configured parent lacked its inbox. The final suite covers missing Tier 0 and local Tier 1 folders, successful recovery to a genuine empty inbox and rejection of old cache entries that lack an explicit observation flag.

## Candidate identity

First line is SHA-256 of concatenated raw bytes in listed order. Remaining lines are individual SHA-256 hashes. Scope excludes unrelated local changes and this report.

```text
1bbf5379b7fb8f5bf1ff3273f8a3a096f2db136e148d74a671dcd188c2c48f95
577626be933bba5adf482cbc2da6fc4067c3d7f3a843f664f96d07295f30cf9f capabilities/registry.yaml
9038e2bc346170a81f27ebf8bd4c0f53496625c3d6f27ec0cb347d909c4aaebb capabilities/skills/ai-systems-engineer/SKILL.md
d31fbf3038dc8c9c2f9c84bab6cb78611169eb40219ef3188a0ad08a5072283a capabilities/skills/business-org-architect/SKILL.md
0774ff73136a427a9deaed1ca3f1b5aff09fddd9fa1136438ec62d1a5a898bd9 capabilities/skills/davinci/SKILL.md
fa22919c55199e47192121aa01303a77e5c6cf69480ef4e0afcc8ba9812c3f6c capabilities/skills/davinci/references/primary-council-roster.md
0b0519978d3edfaa81eb48cebdb98885ef6df4e55e82a6d2cb955b0dbeb385bd capabilities/skills/devops/SKILL.md
b645b608c74bdccc44ebaee60552c7749d8f4d454179f31682781f373abf075e capabilities/skills/move-ai-bus-intake/SKILL.md
bdf369e1dbfd454c241abec520dd828dfe0807da2f48038be0fca722516b2299 capabilities/skills/start-session/SKILL.md
653a4109ab9fb8161b106b8872119077cfc0f2f55fc3d7ca9848cb24d51f2396 capabilities/skills/system-evaluator/SKILL.md
97301d92078ffdaa7813baefa1d15000ecf745d4836a52564bd9512c9037cd46 scripts/move_ai_bus.py
8aa88a57c619eb1d823469224771d7b7c813934fb9adbbc187aff895b75af3f2 scripts/test_move_ai_bus.py
```

## Independent DEC-06 review

Reviewer Codex /root/dec06 was created with no inherited conversation, separate from builder /root. The reviewer used the working files, baseline, governance and scenario requirements. No release action occurred. This record summarizes the returned verdict and does not constitute a cryptographic signature.

**Technical PASS** on the final eleven-file digest above. Reviewer reproduced the missing-folder failure on HEAD and verified unknown on the candidate. AI Bus (12), holon smoke (1), strict contracts and Mission Control each exited 0 independently. Reviewer compared hashes before and after checks. Seven reviewer cases used document walkthroughs and the quota case used mocks. The separate scenario exercises above provide additional evidence.

**Governed acceptance INCONCLUSIVE.** The reviewer could not establish a Gate-2 blueprint or prior draft approval receipt. The original rollout was treated as a local fast-track change. No retrospective authorization is inferred for the combined eleven-file snapshot. No release, promotion or commit.
