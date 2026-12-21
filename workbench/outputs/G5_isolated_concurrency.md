# G5 · MOVE Common · 2026-12-14 · Windows · master 1528408

Ivan authorized synthetic testing after [G4](G4_MC1_milestone.md). Shared live execution remains on hold. This evidence supersedes the suggestion that different item IDs guarantee isolation.

## Live exchange

Hermes used file tools on a synthetic brief in Windows Temp while Codex wrote a separate file. Both files were created at 03:31:56 UTC on December 15. Hermes returned both codes and proposals. Codex checked both files. This demonstrates overlapping work with separate destinations and explicit reads. No automatic sync, shared-file edit, or runtime security boundary was tested.

- Codex A-819 proposed showing changed decisions with links to prior decisions.
- Hermes B-472 proposed deriving identity from a hash of name, description and schema. Changing these inputs changes the hash. Treat this as an unapproved proposal, potentially useful for revision detection.

## Mission Control stress test

Two Python processes ran the CLI command handlers from a temporary copy of scripts/mc_transition.py with copied schemas and synthetic records. These were test sessions, not agents executing live transitions. Each process advanced its own item 20 times, with a barrier before each pair. Both YAML versions reached 21 in every measured run. Each worker then contested an established lease and ran 30 paired claims for fresh items. A separate controlled trial paused both workers immediately after reading the same free lease.

| Run | Unique events of 40 | Both won | One won, other rejected | One won, other JSON decode error |
|---|---:|---:|---:|---:|
| 1 | 29 | 16 | 11 | 3 |
| 2 | 34 | 19 | 9 | 2 |
| 3 | 29 | 30 | 0 | 0 |
| Serialized control | 40 | 0 | 30 | 0 |

All retained event lines parsed. Missing keys totaled 28 across 120 successful transitions. Established leases rejected both challengers in each run. In all four deliberately synchronized, unlocked trials both claims returned success with one final owner. Two earlier diagnostic runs stopped on a worker exception and a failed event-count assertion respectively and are excluded. Stress frequencies are not production probabilities.

The control serialized whole command handlers with a shared test lock. This did not modify production code or establish crash recovery. Live continuity, governance, scripts and config file hashes and lease inventory matched before and after.

## Reproduction and return point

From MOVE Common with PyYAML and jsonschema installed, create a fresh temporary directory named move-g5- plus a unique suffix directly under the system temp directory. Run python -B workbench/active/g5_probe.py with its absolute path, then repeat with --serialized. Each run removes its synthetic records. Inspect printed results even on exit zero. The controlled case always bypasses the test lock.

DAVINCI recommends separate drafts and one designated writer for shared state. Ivan's next decision is whether to authorize a repair and repeat the test. Keep runtime engineering paused, onboarding halted and pilot dispatch off. No assignments or approvals transfer.
