# Track A — Template & Lifecycle Engines (GALILEO Research Brief)

**Classification:** `tier-0-public` | **Permission:** `return_report` | **Scope:** Depth-2 Atomic Leaf  
**Subject:** `copier-org/copier`, `cookiecutter/cookiecutter` + `cruft/cruft`, and `backstage/backstage`

---

## Executive Summary

- **Day-1 scaffolding is solved; Day-2 lifecycle sync is where template engines break.** `cookiecutter` cleanly scaffolds new directories once, but severs all lineage immediately. `cruft` retrofits commit-hash tracking onto Cookiecutter, while `copier` designs 3-way merge updates and version-gated migrations into its core.
- **Answers-file lineage + Git 3-way merge (`copier`) is the strongest portable pattern** for a lightweight, repo-local Onboarding Holon, *provided* answer files are treated as machine-owned state and repositories stay well below Git's large-patch ceiling.
- **Backstage's Software Templates & Golden Paths excel at intake UX and fleet discovery** (`template.yaml` + RJSF forms + `catalog-info.yaml` + TechDocs), yet offer **no native upstream template inheritance or automated Day-2 drift reconciliation**.
- **Self-hosted portal frameworks fail the small-team maintenance test.** Backstage imposes a continuous Node.js/TypeScript/React upgrade tax (frequently cited as consuming 20–30% of small platform team capacity), making it inappropriate as a runtime dependency for a lean solo/small-team holon.
- **Text-diff patching degrades into "integration hell" on freely diverging codebases.** Across both `copier` and `cruft`, adjacent-line micro-conflicts, `.rej` file neglect, and native package-manager mutations (`uv add`, `poetry add`) frequently push teams to abandon automated updates altogether.

---

## Per-Repo Verified Matrix

| Dimension | `copier-org/copier` | `cookiecutter/cookiecutter` + `cruft/cruft` | `backstage/backstage` |
| :--- | :--- | :--- | :--- |
| **Repo URL** | https://github.com/copier-org/copier | https://github.com/cookiecutter/cookiecutter<br>https://github.com/cruft/cruft | https://github.com/backstage/backstage |
| **License & Maturity** | MIT License. ~3.8k GitHub stars. Active, modern Python-ecosystem favorite for lifecycle templating. | Cookiecutter: ~25.2k GitHub stars (active, industry standard for a decade, Python 3.10–3.14).<br>Cruft: ~1.6k GitHub stars (active, low-to-moderate velocity wrapper). | Open-source framework created by Spotify; CNCF-hosted project. Tens of thousands of GitHub stars (exact current integer unverified — see `gaps[]`). |
| **Onboarding / Intake Mechanism** | `copier.yml` / `copier.yaml` with typed prompts, conditional logic, and Jinja-based `validator` expressions (non-empty string = error message; also supports per-choice validators). Writes `.copier-answers.yml` (or `.json`) with `_src_path`, `_commit`, and answers. | `cookiecutter.json` flat prompt schema rendered once into a directory tree. Cruft wraps `cookiecutter` via `cruft create`, writing `.cruft.json` (template URL, commit hash, input variables). | Software Templates (`template.yaml`) rendered in `/create` UI using `react-json-schema-form` (RJSF) JSON Schema forms, executing sequential Scaffolder steps (`fetch:template` with Nunjucks, `publish:github`, `catalog:register`) to emit a `skeleton` containing `catalog-info.yaml` and optional TechDocs (`backstage.io/techdocs-ref: dir:.`). |
| **Day-2 Update Model** | **Native Git 3-way merge (`copier update`):** re-renders old template commit from `.copier-answers.yml` as control project, renders target version, computes diff, applies via Git 3-way merge. Supports `--conflict inline` (markers) or `--conflict rej` (patch files). Supports version-gated `_migrations` (`before`/`after` stages when `new >= declared > old`) with `$VERSION_FROM`, `$VERSION_TO`, `$VERSION_CURRENT`, `$STAGE`, and PEP 440 env vars. | **Cookiecutter alone:** None (generate-once-and-forget; manual copy-paste).<br>**Cruft:** `cruft update` computes a diff between recorded commit in `.cruft.json` and newer template commit and attempts to apply it to the repo. | **No native Day-2 template inheritance or push-update engine.** Templates bootstrap Day-1 repos; ongoing changes to standards, CI, or security scanners require manually updating every template *and* separately PR-ing existing repos (plus manually updating `catalog-info.yaml`). TechDocs Day-2 scales via CI-generated docs pushed to cloud object storage (S3/GCS). |
| **Key Strengths** | Built from day one for full lifecycle management; clean typed YAML schema; deterministic Jinja input validators; version-gated pre/post `_migrations`; avoids external wrapper split. | Cookiecutter has massive public template ecosystem and minimal mental model for one-shot generation. Cruft enables incremental updates without rewriting legacy Cookiecutter templates. | Standardized Golden Paths; strong RJSF schema-driven intake UX; automated repo creation + registration; unified Software Catalog + docs-like-code (TechDocs) discovery across large orgs. |
| **Real-World Failure Modes & Critiques** | 1. **Silent large-patch failure:** When unrendered text files make a repo very large (>1 GB / `git apply` >= 1 GiB limit), patch application can fail without halting, exiting `0` and silently overwriting custom edits without conflict markers or `.rej` files.<br>2. **Adjacent-line micro-conflicts:** Changing line 15 upstream conflicts with custom edits on line 16 (e.g., `pyproject.toml`).<br>3. **`.rej` trap:** Ignored/gitignored `.rej` files hide missed security patches; strict pre-commit blocks slow velocity.<br>4. **Native tool friction:** `uv add` / `poetry add` mutate tracked files outside Copier's state, causing update conflicts.<br>5. **GUI merge tool bugs:** Inline conflict markers can interact poorly with Git index state in VS Code/PyCharm.<br>6. **Manual answers drift:** Hand-editing `.copier-answers.yml` breaks smart-diff calculations. | 1. **Cookiecutter project drift:** Total severance between generated repo and template after Day 1.<br>2. **Cruft conflict pain ("no common ancestor"):** Diff-application breaks down when downstream teams modify CI, Dockerfiles, or config files; teams abandon updates and fall behind on security/compliance.<br>3. **Ambiguous ownership:** Unclear whether central platform team or feature team owns generated boilerplate.<br>4. **Fragile `.cruft.json` state:** Manual edits, deletion, or upstream URL/branch changes break update tracking.<br>5. **Two-tool friction & smaller maintainer base:** Debugging Cookiecutter + Cruft + Jinja interactions often drives platform teams to build custom CLI wrappers. | 1. **Framework, not a product:** Heavy self-hosted Node.js/TypeScript/React maintenance burden ("TypeScript/React tax") for backend/DevOps-oriented teams.<br>2. **Upgrade churn:** Frequent core releases causing dependency/plugin/React conflicts; cited as consuming 20–30% of small platform team sprint capacity.<br>3. **Template bitrot & silent breakages:** Broken actions/dependencies discovered only when developers fail to scaffold.<br>4. **Template bloat / shadow standards:** Lack of template inheritance leads to 15+ duplicated, diverging templates.<br>5. **Metadata janitor burden:** Keeping `catalog-info.yaml` current across repos falls back on platform teams opening manual PRs.<br>6. **Poor small-team ROI:** Fails the compounding-vs-depreciating infrastructure test below enterprise scale. |

---

## Transferable Architectural Patterns for a Modular MOVE Onboarding Holon

1. **Adopt a Machine-Owned Answers Manifest (from `copier`'s `.copier-answers.yml`)**
   - Record template source ID, exact Git tag/commit, schema version, and validated onboarding answers in a single immutable-to-humans manifest inside every onboarded workspace/repo.
   - Enforce read-only / drift checks (contract verifier rejects manual tampering without going through the onboarding CLI) so future upgrade diffs stay deterministic.

2. **Separate Intake Validation from Execution (from `copier` validators + Backstage RJSF JSON Schema)**
   - Express intake contracts as declarative JSON Schema / YAML with typed fields, conditionals, and pure validation rules that fail fast with exact human-readable error strings *before* touching any directory.
   - Keep the UI thin and optional (CLI-first JSON Schema intake; web/form rendering only as a replaceable adapter), avoiding Backstage's mandatory React/Node.js runtime stack.

3. **Keep Day-1 Scaffolding and Day-2 Upgrades Explicitly Split — with Version-Gated Migrations (from `copier`'s `_migrations`)**
   - Support `before` (transform answers/manifest) and `after` (transform files/post-checks) hooks gated strictly by semver range (`new >= declared > old`), receiving explicit `VERSION_FROM`, `VERSION_TO`, and `STAGE` env vars.
   - Never rely on blind diff-patching alone for structural refactors or large repos.

4. **Design for Explicit Ownership Zones & Non-Overlapping Boilerplate (mitigating `copier`/`cruft` micro-conflicts & Backstage ownership blur)**
   - Partition generated files into **Managed Core** (owned by the Onboarding Holon; safe to update via 3-way merge or atomic replace) vs. **User-Owned Extension Points** (scaffolded once, never overwritten on Day-2 update).
   - Never run template patching over files routinely mutated by native ecosystem tools (lockfiles, dependency lists modified by `uv`/`poetry`/`npm`), or large unrendered data directories.

5. **Treat Patch Rejections & Large-Diff Failures as Hard Blockers (mitigating `copier` silent-overwrite & `.rej` trap)**
   - Pre-flight check patch size and excluded paths before running any merge engine.
   - Never exit `0` if conflict resolution fails or `.rej` files exist; fail closed with an explicit status receipt, and integrate `.rej` detection directly into the workspace's contract verification gate.

6. **Emit a Lightweight Catalog Descriptor + Docs-Like-Code Hook (from Backstage's `catalog-info.yaml` & TechDocs — without Backstage)**
   - Emit a single tiny YAML descriptor per onboarded workspace (matching MOVE's existing `workspaces/descriptors/*.yaml` pattern) plus a docs reference pointer (`dir:.`), enabling automated discovery and staleness checks without running a portal server.

---

## Contradictions / Unverified Claims / `gaps[]`

- **Contradiction — `cruft` merge mechanics:** Some community comparisons loosely describe `cruft` as doing a clean Git diff update, while operator critiques emphasize painful conflicts from lacking a full common-ancestor 3-way merge workflow comparable to `git merge` / `copier`. Both agree `cruft` is more fragile than `copier` once downstream files diverge.
- **Contradiction — `copier` safety on updates:** Copier documentation presents `copier update` as a reliable 3-way merge engine, whereas issue reports document a silent data-loss/overwrite failure mode on large repositories hitting Git's >= 1 GiB patch limit and GUI merge-tool index bugs with `--conflict inline`.
- **`gaps[]` (Unverified / Needs Direct Inspection if Needed Later):**
  1. Exact current GitHub star count and latest release tag/date for `backstage/backstage` (search confirmed "tens of thousands" and CNCF-hosted status, but did not return an exact integer star count or the exact CNCF graduation announcement date).
  2. Exact GitHub issue number and fix status (whether fixed in latest `copier` release) for the >1 GiB `git apply` silent overwrite bug in `copier-org/copier`.
  3. Exact commit recency / last release date of `cruft/cruft` (search confirmed "active / low-to-moderate velocity" without exact last-release timestamp).
  4. Whether `copier-org/copier` supports non-Git or partial-subtree updates cleanly without cloning full large repos in recent releases.

---

## Full Source URLs List

Note: Search results provided Google Vertex grounding redirect URLs for the retrieved pages. Canonical repository and documentation targets referenced:
- `https://github.com/copier-org/copier` (redirect: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGYVjorKFgwbDkbPVpkStrRamC5zRxIQu9U5e0mIDQ3_-8eO_fjac4D8xV0yZ_EMHt7nizE6WAPMrdq7Zlarca8zU_DX-rEzC4pP_scBpQNw30_FqF3F5ei4XY=)
- Copier Updating / 3-way merge docs (readthedocs): https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGGDNuxXfEHu85tQPPyNxeQ4gEcJamaYF8S9S9D5Zqrpvqlxa5MOgIjxT1BRO4jCC1PBY8XignMgJ5PAM1I4GwJU7UwFlJUpk8vl-CCPTg-vxmpcySrVWIH0Tog6HWWTLjiyjehw9rF
- Copier `_migrations` docs (readthedocs): https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEAvB0R60i3Vvk5HEQwoFonTga7Ou0HLSX2HyWwCG5d8S00mVna3y_k4qVkHo_xf-ND7nkDECaanQEljcUXzn-NxFrxPme2RlP0pdGuepBkmCgP0M_TdEt0Eo3-Ea-PHTldUKOZzWJZXBVF
- Copier `_migrations` env vars docs (readthedocs): https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQH1rY-MmDyi-mIQv96wNGoZoPNKKV7PUg8P-liSII6ue9Zx7M0wZggqRevOKn21RLu3cT_FNDORlN1i-FUsA_rDzcsdabFS5P6ebh6sFV4tPFdXJsNc-YZ5VqUe0hN2xD2PP71tCw3Sg==
- Copier validators docs: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFR0MkgDxdaf-_NkP0XctIeq9jYTkdUtW_SS8I7V5t2GYLC1ZCZQlhKQru9bDZfpcieQmuZT4miPnMRYLro_l7YuBBLbBUSd5oJ9aQo3-NA5hVgqlxu22U7OMLDnBnxAjVUvA==
- Copier large-patch / silent overwrite GitHub issue: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFj5fW8dZWyiCEAcMgPer12mq4BIWMkUTne4gcUpYaAbID8VTrwkd88qZhFrXR70_WNLRQ757tpIoNlnufdRJ5sLkDmAQx0pG0R3HGnfSkWHYX_CWnnuV8GnOXUPua6HebHXdFHDYkgkVtNfa5r5kXp-7NMSN9QtJce0TYZaNphN1e4KfQ2NuqiXUAPcrD7GS8U6RycLQsmf05sG2rFRN4Kd6i
- Copier inline conflict merge-tool GitHub issue: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG8ogsKfqRcMZ1-9gtlfPtCBjYzVFfQQ5EpyMnnuKYJwRK1eZE9Fv2YWiIewPRrvTsiUOlaNscjmuW2iq-G9AqH5ym82X0beDuoIh-m_Y7pY7gWTtK-z_wc9t4dUCbzpXhL218UttM=
- Copier micro-conflicts critique (browniantech): https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHjgD3hPmakiWtcckByaiVuY3lA4QG04WlTwwI2VysEK47oMWgQCaIrlx2wh3hla07jHMjzhFWkGeGS7dzXreZXL_rZV4h2h3ywl5wruWFMiHvdY0_1-oUsqx_yQvbbm3lxhNC3NBHscwiG8pyKEQ9xt8ILEUIwqXlfthOJCi-i7yhLA==
- Copier vs `uv`/`poetry` friction critique (medium): https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHtfJowvq_CdKMkJWC2L8SBom4yWMA5o9UeTP2OArb1C6WC4De7w0D9lSD02qx3BRc4J4UhiOB7Ki6k19_wgUQ9wNfMBDR_30Eeywo_eD9egmOO7Q1kBHE39HkZVy5HpuIoGZFjt9ummZB5TIkxMynjveV5kA3mQ57HG86fN7n2m5MS0ZPbl7C9tr9-34bAJ4zYcucZqDkURMtFZPo=
- Copier `.rej` pre-commit docs: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEWAruKmmSu28jQNjul0EQQzppBn_gVOcr6Ny9Tt1YI7d4IT6J8qaWZTboresvS93AJ3itRZe_uR4qPan00qJsSFv6c3F_sjd5VG3LDbEMGPAWQ_RmIZGWlehWBJW8beBgSJB0dqq0S
- `https://github.com/cookiecutter/cookiecutter` (redirect: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQF8qQl0-q-mrecWCbPnKElZa_duSDz0MaSnMXF-xQgDWjqHh9yYhvKy31n_PZxB8DEu0Xu7n-ickNf5gphToRQn1hVhB9DqZy7tNh2YxFh3cDHRBDjzLqVi18VqevkffSAX6w==)
- Cookiecutter star history: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEaLbFD4LCRNvKOXqE5YYltlw72AWyTGzNKtvYa4AQ0nFrhalmNKfHprF4_zggXKLhMET1eSIuxkfn6RL445id1vot4RMiLXirbgoUtKkDIasDxX0hBz0E2r5MpsIxQAGZrg_SXjExae6tT4QLw
- `https://github.com/cruft/cruft` (redirect: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEvCVh3TfHxe6SJMJ9OTpdFobN80tv3b8_m3IdkS7vi9p5X5JQ_A1W7BpeOcAOnyakHwoRspACIM_s4uOn64IdxVq4hfs90kSaWWcOE7Gs=)
- Cruft docs: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHM5iuiaALo8ZVtf1dkqvoQlY5fuhLlZcPAwDaFS6TlNZMCp3sYy2Cf6n5KH-lVsoZdAiGkZgkdp0IsCWqfCWtZw39pzDMl8I1utu57_Rx84TfqDTVOAeZ53Qh70oRuJTpNn2Mtjrs_FQjfR4ceghKk65ef-JQ5-V1-4QAx9JVVx3FRrh594JkhHA==
- Cruft drawbacks / conflict & ownership critique (wordpress): https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFylxt_BeOE6lbV4pQDeXiD55mhDanFaglq9T2LxaoDSGYwJESsb4Cvqzyg5bW8TXXe89qRzZX1LqNRGPKDUCmrv_BKInMc-sG2uoyFq6DVUutNOHuUDGQS1yQYwDmUvOHG0YYsTlxSCB4DPwxtwM0lDLvYKGdRmST7icn6Xc8aefa8IhUJrJ18Rzo=
- Copier vs Cookiecutter vs Cruft comparison (reqhiem.dev): https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHFGm_UuwvWZZxAe_a6nFGGAKayBdfPp4-tTzKtaUIMBwgEAhlVS8UM3tDGr0kE76F4fSGkpNsEPrDRMsPhL8kPgxS3YGYji1XuzIOUmjvrsRd9k05CeLkREdyBIzWgW5jJUFCUkZDh57jaTespU5MEM9HWbKixOiB8e3337A==
- `https://github.com/backstage/backstage` (redirect: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEqiA71jLI3-lk-iNWeiokPOQLcW7PseN-7qvYe7qD3fJ6Uprv9nzqhpcQ-pRfC9q26VOPP8rk8EVp22T5eVMuXYPZrx6dtakC1XolY4F-Cm1LW1fMgjIb_xpZmsQ==)
- Backstage CNCF project page: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHykbGIxbnZzY0RgLxvvExgWC1sR1UaHnWXqEmmjvkeV6_Q_Oc4eYUL1udanEzQ6_KQr_a72eCRpjibxwi4qhD_HwIfgzf8OwFO8033M5J-Yd41JWhXrHR801_yyI8=
- Backstage Software Templates docs: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQF68TzWZ6GoHhYVttgFI0Y5mu-tZanf2zw_QscYQzlGJtZAYJMn3CgGn0x4YTx_13UBvGC3NskNdpaoRHO_lXWytVO4RISQuApyJRJVLKmrVpmbfIvzplDqYMPUCdr2xXIv31M9wFh3PhZvaA==
- Backstage TechDocs docs: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEse2kC8Hv4g0MkT2SxcBfHLRWoXswTsd6xqWpsyfUw1IgCxyjxzKCxZwgwuA2Q9IDCuX0qlhYyYMB9pEiYUzChdyKDAXYbKgx3jCPY7sqO_VDpsy0nbYc3_3mQpshZnOuvLpdwqlangt1HXo2NS-4b
- Backstage Day-2 & maintenance critique (roadie.io): https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFPeuZmt4u9tMFc6Z8-5CrtbhHw223spglx8TOGxGmJy4St0P-OdvQzDVQgF69p7j8Kw4eNh7p4BSqTDDFp2sHL4vz9p8BcLLzVawbIlHO8JD1gmsJa8kYbrUteUqzkdFEhvhnyeRzZcgSQ1OaX478927XUbZ9q-V8Q775Rs0nFsakb5t53f1AllXAfXBLClFQ=
- Backstage template drift / silent breakages critique (port.io): https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGKnEzMlOng3FZiQ_mIyW9cdhgGxDJwwyxfr2MvykEHnIAsy7PXUVrLYDrkm1s34qrKjmRF0G0BxNFbphchKTJMOYY-MeC-EkRAsWCZ58nMdJ9OTY5bcoQRb1hmghvQ5jz1ESXkkIoNy5vVMtUpN6XVm6Xp1iBNqY4IKVE2CnBieQ==
- Backstage small-team maintenance & deprecating infrastructure critique (tianpan.co): https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHTCYtgKzQpDMLMt1DCK8c9UkPgaCB6py9v3Kfee89FDE5IXiU1WRA5rYkPHOX658Z8JR9Yd0T7X5L6ufuAAruGCmH5lcTbwZ71Dkicwf3ajvioat0h2oqbpE10pJhEp8sozK9V94gMF6_SmYCR0zH8OBMzYlk39wnLtn4Vr_IreRYYUbpRyb8BTQ4i42-xYCoVVF81seojN8Kuw==
