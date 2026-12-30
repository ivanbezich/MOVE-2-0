# Research Track 2 — Internal Developer Platforms, Golden Paths, Day-2 Lifecycle & Supply Chain Security

> **Run:** Clean-slate spike (`spike-onboarding-enterprise`) · **Date:** 2026-12-30 · **Privacy Tier:** `tier-0-public`

---

## 1. Day-0 Scaffolding vs. Day-2 Drift (The #1 Platform Failure Mode)
- **Backstage Software Templates / Golden Paths:** Excellent for **Day-0 bootstrapping** (standard repo, CI/CD, catalog registration via `catalog-info.yaml`). Weak alone on **Day-2 drift** — over months teams disable checks, diverge CI workflows, and drop annotations.
- **Closed-Loop Remediation Pattern:**
  1. Day-0 Golden Path renders standardized metadata + baseline files.
  2. **Policy-as-Code (OPA / Rego / Conftest)** runs continuously (nightly + PR gates) against catalog metadata, IaC, and repo structure.
  3. Drift triggers **automated, non-blocking Pull Requests** (never silent overwrites) for the owning team to review and merge.

## 2. Empirical Template-Update Hazard: Silent `git apply` Failure
- **Copier + Renovate Failure Mode (known enterprise trap):** Copier computes a diff between old and new template versions and runs `git apply`. If a target repo contains large non-template files or datasets, or hits patch edge cases, **`git apply` can exit `0` while silently dropping local customizations** with zero conflict markers and zero `.rej` files.
- **Conflict Modes (`inline` vs. `rej`):**
  - `--conflict inline` inserts `<<<<<<<` markers that break builds or sneak in without `check-merge-conflict`.
  - `--conflict rej` writes `*.rej` files that Renovate can commit silently unless CI explicitly forbids `\\.rej$`.
- **Mandatory Enterprise Mitigations:**
  1. **3-Zone Ownership Partitioning:** `managed_core` (upgradeable by PR), `scaffold_once` (created on Day 0, owned forever by project via `_skip_if_exists` semantics), and `excluded_native_tools` (never template-patch `pyproject.toml`, `uv.lock`, `poetry.lock`, `package.json`, `Cargo.*`).
  2. **Fail-Closed Upgrade Contract:** Pre-flight patch-size ceiling (e.g., `10 MiB`), explicit exit-code check, mandatory `.rej`/`.orig`/conflict-marker scan in both upgrade *and* CI, atomic temp-worktree staging + rollback.
  3. **Never Auto-Merge Golden-Path Template Upgrades:** Unlike patch dependency bumps, architectural template PRs require owner review.
  4. **Explicit `eject <path>` Escape Hatch:** Lets mature teams opt a specific file out of `managed_core` cleanly rather than fighting the platform.

## 3. Supply Chain Integrity Baseline for Software Onboarding
- **OpenSSF Scorecard:** Automated repository hygiene check on onboarding (branch protection, pinned dependencies, signed commits, vulnerability reporting, SAST) with a configurable minimum score gate (e.g., `>= 7.0` for production-tier repos).
- **SLSA (Supply-chain Levels for Software Artifacts, target Build Level 3+):** Ephemeral hosted CI runners (no local prod builds) + cryptographically verifiable provenance attestations linking source commit, builder, and artifact.
- **SBOM Standards:** **CycloneDX** (OWASP — optimized for AppSec, vulnerability matching, VEX) and **SPDX** (Linux Foundation — license/IP compliance). Generated dynamically *at build time* from final artifacts, signed via Sigstore/Cosign, enforced at deployment admission control.

## 4. Brownfield & M&A Legacy Onboarding Pattern
- **Big-bang rewrites fail.** Enterprise brownfield / M&A integration uses:
  1. **Read-Only Discovery & Due Diligence** (codebases, data stores/PII, cloud/IAM, hardcoded secrets, open-source license risk, bus-factor dependencies).
  2. **Ownership & Access Transfer** (root repos, CI/CD, DNS, monitoring, runbooks/SLAs, tribal knowledge extraction).
  3. **Strangler Fig Modernization** (facade/gateway gradually routes traffic from legacy monolith to modernized services domain-by-domain with zero downtime).

## 5. Sources Consulted
- Backstage Software Templates & OPA plugins — `backstage.io`, `github.com`, `roadie.io`, `safeguard.sh`
- Copier silent `git apply` failure & Renovate conflict handling — `github.com/copier-org/copier`, `readthedocs.io`, `browniantech.com`
- SLSA, OpenSSF Scorecard, CycloneDX, SPDX — `slsa.dev`, `openssf.org`, `naveedkumbhar.com`, `anchore.com`
- M&A brownfield due diligence & Strangler Fig — `madewithlove.com`, `sync-sys.com`
