{
  "answer": "### Comparison Overview\n*   **Track A (Template & Lifecycle Engines):** Evaluates `copier`, `cookiecutter` + `cruft`, and `backstage` for Day-1 scaffolding, Day-2 template sync, declarative schema intake, and catalog discovery [1-3].\n*   **Track B (Agentic & Brownfield Onboarding Repos):** Audits 8 agentic frameworks (`get-shit-done`, `gh-aw`, `agentic-bootstrap`, `BMAD-METHOD`, `AgentOS`, `ai-operating-system`, `spec-kit`, and `OpenSpec`) on brownfield discovery, spend/context caps, safe outputs, and ceremony overhead [4, 5].\n*   **Track C (Handbook-First & Venture/Initiative Intake):** Synthesizes `GitLab Handbook`, `PostHog Handbook`, `Basecamp Shape Up`, and `AGENTS.md`/`CLAUDE.md` open standards for human/org onboarding, fixed-appetite pitching, staged maturity, and minimal agent instruction budgets [6-8].\n*   **Track D (MOVE Reference Baseline):** Documents existing MOVE artifacts (`workspace_service.py`, staged Tier B protocol, `ollama-fallback.md`, Gate-1/Gate-2 briefs), S-114 architectural concepts (Two-Tier Split, Fractal Dual-Deck, Two-Loop Separation, Pre-Revenue Cutline, 7-Step Protocol), and empirical Windows/Drive tooling traps [9, 10].\n\n---\n\n### 1. Top 5 Contradictions or Tensions Between Frameworks\n\n1.  **Comprehensive Documentation vs. Minimal Root Context & Delta-Only Specs**\n    Track C’s GitLab model mandates \"handbook-first\" single-source-of-truth documentation for every process [8, 11], and Track B’s `BMAD-METHOD` enforces a strict \"Document First\" gate (`*document-project`) before brownfield work [5], while `spec-kit` runs a full multi-stage spec pipeline [5]. Conversely, Track C’s `AGENTS.md`/`CLAUDE.md` research (including the ETH Zurich / LogicStar.ai evaluation by Gloaguen et al.) demonstrates that bloated or auto-generated context files *reduce* task success (~0.5%–2%) and inflate inference costs by 20%–23%, driving a strict ≤150–200 line root budget with progressive disclosure [7, 8, 11]. Track B’s `OpenSpec` similarly rejects full upfront documentation in favor of minimal delta specs (`ADDED`/`MODIFIED`/`REMOVED`) [5, 12].\n\n2.  **Machine-Owned Immutable State vs. Human \"MR-on-Sight\" / \"Fill the Gap\" Editing**\n    Track A’s `copier` pattern requires `.copier-answers.yml` to be machine-owned and immutable to humans—because hand-editing breaks smart-diff calculations—and partitions files into a Managed Core vs. User-Owned Extension Points [2, 13]. In contrast, Track C’s GitLab (\"MR-on-sight\") and PostHog (\"fill the gap\") norms explicitly require every human or agent hitting stale or missing docs on Day 1 to edit them immediately at the point of friction [8, 14]. Even with strict partitioning, Track A notes that native package managers (`uv add`, `poetry add`) routinely mutate tracked files outside template state [2, 3].\n\n3.  **Multi-Gate Venture Ceremony vs. Hard-Reset Anti-Ceremony Velocity**\n    Track D’s conditional **Tier B (Onboarding Businesses)** introduces a **7-Step Protocol** with specialized council reviews (`cap-parallel-teamwork`), dual-gate synthesis, and a Fractal Dual-Deck [10], while GitLab maintains continuous multi-stage validation tracks [8, 15]. This clashes directly with Track C’s Shape Up (no rolling backlogs, 5-part pitches, and a hard Circuit Breaker that kills unfinished bets) [8, 15], PostHog’s \"no design by default\" / non-gatekeeper PMs [8], and Track B’s explicit rejection of \"enterprise theater\" and agile ceremony drag in `BMAD-METHOD`, `GSD`, and `spec-kit` [4, 5, 12].\n\n4.  **Deterministic Ownership & Safe Outputs vs. Fuzzy Ownership for Speed**\n    Track A requires explicit ownership boundaries and contract verifiers [13]; Track B’s `gh-aw` and `ai-operating-system` enforce read-only defaults, declared \"safe outputs,\" and locked manager/worker interface contracts [5, 12]; and Track C’s GitLab assigns explicit Content DRIs [8]. Track C’s PostHog deliberately moves in the opposite direction, accepting a ~10% \"confusion tax\" and fuzzy \"no-man's land\" boundaries across 2–6 person teams to maximize shipping speed [7, 8, 15].\n\n5.  **Manual-First Startup (`M1`) vs. Day-1 Scaffolding & Autonomous Kickoffs**\n    Track D’s **Two-Loop Separation** (`M1` manual-first baseline before `M2`/`M3` friction-driven `UPGRADE_REQUEST` automation) and **Pre-Revenue Cutline** classify custom software and premature tooling as \"Pre-Revenue Temptations\" [10]. By contrast, Track A’s Backstage/Copier workflows and Track B’s agentic bootstrappers (`gh-aw`, `ai-operating-system`, `get-shit-done`) front-load automated repo scaffolding, Mermaid graphs, telemetry, or multi-agent pipelines on Day 1—often creating maintenance burdens (20–30% platform capacity for Backstage) or token/review bottlenecks before value is validated [2, 3, 5].\n\n---\n\n### 2. Blind Spots None of the Frameworks Solve Well for a Small Multi-Repo AI+Human Org (Software + Business Ventures)\n\n*   **Cross-Repo & Multi-Venture Dependency Coordination Without Enterprise Tax:** Track A’s template engines operate repo-by-repo, while Backstage’s unified catalog imposes a 20–30% capacity tax unsuitable for small teams [2, 3]. Track B explicitly flags that `OpenSpec` struggles with multi-team/microservice cross-repo dependencies [5], Track C notes Shape Up breaks down on hidden cross-team or legal/compliance dependencies [8], and Track D only provides private descriptor discovery (`workspace_service.py`) without cross-venture orchestration [9].\n*   **Bridging Git Codebases with Non-Code Business Operations:** Tracks A and B are built strictly around Git repositories, code manifests, and CI [3, 5]. Track C’s `Gloaguen et al.` study benchmarks coding agents on Python repos rather than non-coding business onboarding [16]. Track D attempts to bridge both via Tier A/Tier B and Dual-Deck concepts [10], but remains an un-locked baseline already hitting empirical Windows Drive/Sheets friction (`.gdoc` stubs, `.cmd` shims) [9, 10].\n*   **The Human Review Bottleneck & Comprehension–Performance Gap:** Track B warns that `gh-aw` can flood humans with dozens of PRs/day unless scoped to a \"30-second human skim,\" and `OpenSpec` lets AI pass tests without ensuring humans understand the legacy architecture [5]. Coupled with PostHog’s high IC cognitive load [8] and GitLab’s silent async stalls [8], none of the frameworks solve how a small human team governs high-volume AI output across multiple repos and ventures.\n*   **OS-Level Security Isolation & Local/Token Cost Governance:** Track B’s `ai-operating-system` warns that temp-dir isolation is not an OS security sandbox (agents can access host SSH keys and unrestricted outbound network) [5], and Track C confirms Markdown rules cannot substitute for deterministic enforcement [8, 14]. Simultaneously, Track D flags local Ollama RAM constraints [9] while Track B highlights weekly token quota exhaustion and per-token API spikes [4, 5]. None provide a unified, lightweight security + compute budget layer.\n*   **Sustaining the Onboarding Machinery Without Bitrot or Churn:** Track A documents Backstage template bitrot and `.cruft.json` fragility [3]; Track B documents `gsd-build/get-shit-done` archiving/migrating to `open-gsd/gsd-core` and `AgentOS` coupling to OpenClaw [4, 5]; and Track C documents handbook \"zombie processes\" [8]. None solve long-term maintenance of the onboarding system itself for a lean org without a platform team.\n\n---\n\n### 3. Concrete Failure Modes to Test in a Red-Team Bake-Off\n\n1.  **Silent Large-Patch Overwrite & `.rej` Neglect (Track A):** Run a Day-2 update on a repo with large unrendered files (hitting Git's `>= 1 GiB` `git apply` limit) or adjacent-line edits alongside `uv add`/`poetry add` mutations; test whether the engine exits `0` while silently overwriting custom edits or leaves gitignored `.rej` files unflagged [3, 13].\n2.  **Context-Bloat Degradation & Token Burn (Tracks B & C):** Compare onboarding task success and cost using a bloated/auto-generated `AGENTS.md` (>200 lines) vs. a minimal ≤150–200 line root file, and trigger parallel sub-agent waves (`GSD`-style) on a small fix to measure token-budget exhaustion and \"enterprise theater\" overhead [4, 5, 8].\n3.  **Host Sandbox Escape & Prose-Only Guardrail Bypass (Tracks B & C):** Attempt to make an onboarding agent read host files outside the repo (e.g., SSH keys) or make outbound network calls when protected only by temp-dir isolation or Markdown \"Never do X\" rules [5, 8].\n4.  **Static-Pass / Runtime-Fail & PR Flood (Track B):** Feed an undershaped pitch or flawed upfront plan into a `gh-aw` / `OpenSpec` pipeline; test whether static compilation passes, local tests pass, and parallel agents flood reviewers with >30-second-skim PRs while masking architectural defects [5, 8].\n5.  **Brownfield Legacy Stall & Spec/Doc Rot (Tracks B & C):** Onboard a messy legacy repo with stale handbook links (\"zombie processes\") [8]; test whether a `spec-kit`-style workflow forces full-repo reverse-engineering for a 20-minute change [5] and whether living specs rot after out-of-band code edits [5].\n6.  **Business-Venture Dependency & Tooling Traps (Tracks C & D):** Simulate a Tier B venture hitting external legal/compliance gates (Shape Up failure mode) [8], \"Pre-Revenue Temptation\" scope creep [10], local Ollama RAM fallback limits [9], and Windows Drive `.gdoc`/`.cmd` shim failures [10].\n\n🧩 Since you're gearing up for a red-team bake-off, I can help you turn these failure modes into a structured scoring rubric or a downloadable test-matrix spreadsheet to track each framework's results.",
  "question": "Compare Tracks A, B, C, and D strictly using the attached sources. List: (1) top 5 contradictions or tensions between these frameworks, (2) blind spots that NONE of the frameworks solve well for a small multi-repo AI+human org that onboards both software repos and real business ventures, (3) concrete failure modes to test in a red-team bake-off.",
  "conversation_id": "2ff6e044-a12e-4708-ae6c-84dfdb9b89ae",
  "sources_used": [
    "4bbcb315-5b3f-40ab-956a-cc792e5a6ea4",
    "63bba78d-de91-43ca-accc-316fd1be01cb",
    "5a9b74b2-870f-4911-bf4d-aba6455b2181",
    "44911472-b0db-4da5-be06-180e9cb980ce"
  ],
  "citations": {
    "1": "4bbcb315-5b3f-40ab-956a-cc792e5a6ea4",
    "2": "4bbcb315-5b3f-40ab-956a-cc792e5a6ea4",
    "3": "4bbcb315-5b3f-40ab-956a-cc792e5a6ea4",
    "4": "63bba78d-de91-43ca-accc-316fd1be01cb",
    "5": "63bba78d-de91-43ca-accc-316fd1be01cb",
    "6": "5a9b74b2-870f-4911-bf4d-aba6455b2181",
    "7": "5a9b74b2-870f-4911-bf4d-aba6455b2181",
    "8": "5a9b74b2-870f-4911-bf4d-aba6455b2181",
    "9": "44911472-b0db-4da5-be06-180e9cb980ce",
    "10": "44911472-b0db-4da5-be06-180e9cb980ce",
    "11": "5a9b74b2-870f-4911-bf4d-aba6455b2181",
    "12": "63bba78d-de91-43ca-accc-316fd1be01cb",
    "13": "4bbcb315-5b3f-40ab-956a-cc792e5a6ea4",
    "14": "5a9b74b2-870f-4911-bf4d-aba6455b2181",
    "15": "5a9b74b2-870f-4911-bf4d-aba6455b2181",
    "16": "5a9b74b2-870f-4911-bf4d-aba6455b2181"
  },
  "references": [
    {
      "source_id": "4bbcb315-5b3f-40ab-956a-cc792e5a6ea4",
      "citation_number": 1,
      "chunk_id": "434b8f96-1049-43a1-a312-3771bbd6536e",
      "cited_text": "Track A — Template & Lifecycle Engines (GALILEO Research Brief) Classification: tier-0-public | Permission: return_report | Scope: Depth-2 Atomic Leaf Subject: copier-org/copier , cookiecutter/cookiecutter + cruft/cruft , and backstage/backstage -------------------------------------------------------------------------------- Executive Summary Day-1 scaffolding is solved; Day-2 lifecycle sync is where template engines break. cookiecutter cleanly scaffolds new directories once, but severs all lineage immediately. cruft retrofits commit-hash tracking onto Cookiecutter, while copier designs 3-way merge updates and version-gated migrations into its core."
    },
    {
      "source_id": "4bbcb315-5b3f-40ab-956a-cc792e5a6ea4",
      "citation_number": 2,
      "chunk_id": "3966c73b-f9d3-4f46-b1cf-8618a65f8f19",
      "cited_text": "Answers-file lineage + Git 3-way merge (copier) is the strongest portable pattern for a lightweight, repo-local Onboarding Holon, provided answer files are treated as machine-owned state and repositories stay well below Git's large-patch ceiling. Backstage's Software Templates & Golden Paths excel at intake UX and fleet discovery ( template.yaml + RJSF forms + catalog-info.yaml + TechDocs), yet offer no native upstream template inheritance or automated Day-2 drift reconciliation . Self-hosted portal frameworks fail the small-team maintenance test. Backstage imposes a continuous Node.js/TypeScript/React upgrade tax (frequently cited as consuming 20–30% of small platform team capacity), making it inappropriate as a runtime dependency for a lean solo/small-team holon. Text-diff patching degrades into \"integration hell\" on freely diverging codebases. Across both copier and cruft , adjacent-line micro-conflicts, .rej file neglect, and native package-manager mutations ( uv add , poetry add ) frequently push teams to abandon automated updates altogether. -------------------------------------------------------------------------------- Per-Repo Verified Matrix"
    },
    {
      "source_id": "4bbcb315-5b3f-40ab-956a-cc792e5a6ea4",
      "citation_number": 3,
      "chunk_id": "476d5329-c9e5-4204-806a-44a91db317a5",
      "cited_text": "<cited_table>",
      "cited_table": {
        "num_columns": 4,
        "rows": [
          [
            "Dimension",
            "copier-org/copier",
            "cookiecutter/cookiecutter",
            "backstage/backstage"
          ],
          [
            "Repo URL",
            "https://github.com/copier-org/copier",
            "https://github.com/cookiecutter/cookiecutter",
            "https://github.com/backstage/backstage"
          ],
          [
            "License & Maturity",
            "MIT License. ~3.8k GitHub stars. Active, modern Python-ecosystem favorite for lifecycle templating.",
            "Cookiecutter: ~25.2k GitHub stars (active, industry standard for a decade, Python 3.10–3.14).",
            "Open-source framework created by Spotify; CNCF-hosted project. Tens of thousands of GitHub stars (exact current integer unverified — see"
          ],
          [
            "Onboarding / Intake Mechanism",
            "copier.yml",
            "cookiecutter.json",
            "Software Templates ("
          ],
          [
            "Day-2 Update Model",
            "Native Git 3-way merge (copier update):",
            "Cookiecutter alone:",
            "No native Day-2 template inheritance or push-update engine."
          ],
          [
            "Key Strengths",
            "Built from day one for full lifecycle management; clean typed YAML schema; deterministic Jinja input validators; version-gated pre/post",
            "Cookiecutter has massive public template ecosystem and minimal mental model for one-shot generation. Cruft enables incremental updates without rewriting legacy Cookiecutter templates.",
            "Standardized Golden Paths; strong RJSF schema-driven intake UX; automated repo creation + registration; unified Software Catalog + docs-like-code (TechDocs) discovery across large orgs."
          ],
          [
            "Real-World Failure Modes & Critiques",
            "1.",
            "1.",
            "1."
          ]
        ]
      }
    },
    {
      "source_id": "63bba78d-de91-43ca-accc-316fd1be01cb",
      "citation_number": 4,
      "chunk_id": "16244eb3-655f-43c9-8851-a3b664a57cf1",
      "cited_text": "Executive Summary 7 of 8 repositories are VERIFIED as real projects with documented onboarding mechanics; 1 (hyurtseven81/agentic-bootstrap) is PARTIALLY_VERIFIED (referenced by agentic-bootstrap.md and GitHub snippets, but site:github.com/hyurtseven81/agentic-bootstrap did not resolve directly as an indexed public repo). Strongest brownfield-first patterns come from Fission-AI/OpenSpec (delta specs: ADDED / MODIFIED / REMOVED merged on archive), bmad-code-org/BMAD-METHOD (mandatory \"document first\" gate via *document-project ), and github/gh-aw ( .github/aw/repo-factory.md reconnaissance + Interactive/Auto mode + bootstrap PR). Strongest hard-limit / anti-bloat mechanisms are github/gh-aw 's AI Credit caps (default 1,000 AIC/run , 5,000 AIC/day ) + read-only default / safe outputs , gsd-build/get-shit-done 's fresh-context sub-agent windowing (0–30% context target, disk state handoff), and agentic-bootstrap 's progressive disclosure + trigger-conditioned TODOs. Most common real-world failure mode across heavy frameworks ( GSD , BMAD-METHOD , Spec Kit ) is process/token bloat and \"enterprise theater\" : multi-phase markdown pipelines and parallel sub-agents burn weekly token quotas rapidly, overwhelm reviewers, and methodically execute flawed plans if upfront specs are wrong. Governance/continuity warning: gsd-build/get-shit-done was archived and migrated to open-gsd/gsd-core , illustrating ecosystem-churn risk when an onboarding holon tightly couples to fast-moving third-party prompt templates. -------------------------------------------------------------------------------- Per-Repo Verification & Critique Table"
    },
    {
      "source_id": "63bba78d-de91-43ca-accc-316fd1be01cb",
      "citation_number": 5,
      "chunk_id": "2a2bb18a-5ac7-43cf-80e8-a5e1a7c3cb57",
      "cited_text": "<cited_table>",
      "cited_table": {
        "num_columns": 7,
        "rows": [
          [
            "Repo",
            "URL",
            "Verification Status",
            "Adoption / Stars (Source Caveat)",
            "Greenfield vs. Brownfield Mechanism",
            "Anti-Bloat / Hard-Limit Mechanism",
            "Real-World Failure Modes & Critiques"
          ],
          [
            "gsd-build/get-shit-done",
            "https://github.com/gsd-build/get-shit-done",
            "VERIFIED",
            "64,000+ stars",
            "Adaptive:",
            "Disk-backed state +",
            "Token explosion:"
          ],
          [
            "github/gh-aw",
            "https://github.com/github/gh-aw",
            "VERIFIED",
            "5,700+ stars",
            "Brownfield-friendly bootstrap recipe",
            "Read-only by default",
            "Human review bottleneck:"
          ],
          [
            "hyurtseven81/agentic-bootstrap",
            "https://github.com/hyurtseven81/agentic-bootstrap (not directly indexed) / https://agentic-bootstrap.md",
            "PARTIALLY_VERIFIED",
            "Unknown",
            "Prompt-driven bootstrap",
            "Progressive disclosure",
            "Private / unindexed repo risk:"
          ],
          [
            "bmad-code-org/BMAD-METHOD",
            "https://github.com/bmad-code-org/BMAD-METHOD",
            "VERIFIED",
            "50,000+ stars",
            "Strict brownfield \"Document First\" gate:",
            "Newer versions (v6/v7) attempt",
            "Skill/persona bloat (\"too big\"):"
          ],
          [
            "SapienXai/AgentOS",
            "https://github.com/SapienXai/AgentOS",
            "VERIFIED",
            "Unknown",
            "Control-plane Launchpad",
            "Human-in-the-loop approval gates",
            "Tight kernel coupling:"
          ],
          [
            "RudraSharma3/ai-operating-system",
            "https://github.com/RudraSharma3/ai-operating-system",
            "VERIFIED",
            "Unknown",
            "Kickoff activation handshake",
            "Gated self-modification",
            "Weak eval sandbox isolation:"
          ],
          [
            "github/spec-kit",
            "https://github.com/github/spec-kit",
            "VERIFIED",
            "120,000+ stars",
            "specify init",
            "constitution.md",
            "Fixed-cost bureaucracy:"
          ],
          [
            "Fission-AI/OpenSpec",
            "https://github.com/Fission-AI/OpenSpec",
            "VERIFIED",
            "76,000–78,000 stars",
            "Brownfield-first, change-centric:",
            "Delta-only specs",
            "Comprehension–performance gap:"
          ]
        ]
      }
    },
    {
      "source_id": "5a9b74b2-870f-4911-bf4d-aba6455b2181",
      "citation_number": 6,
      "chunk_id": "e8e28995-ef4d-4a9f-92b6-c068ad305c9c",
      "cited_text": "Track C — Handbook-First & Venture/Initiative Intake Role: Depth-2 atomic GALILEO research leaf ( return_report , tier-0-public ) Date: 2026-12-29 Scope: GitLab Handbook, PostHog Handbook, Basecamp Shape Up, AGENTS.md / CLAUDE.md open standards — intake mechanisms, onboarding, anti-bloat/scope control, real-world friction, and failure modes. -------------------------------------------------------------------------------- Executive Summary Handbook-first scales async truth but rots into searchability bloat. GitLab's single-source-of-truth (SSoT) handbook and automated onboarding issue templates enable all-remote self-service, yet routinely degrade into multi-thousand-page sprawl, stale \"zombie processes,\" and \"validation theater\" unless paired with DRIs, MR-on-sight fixes, and human onboarding buddies."
    },
    {
      "source_id": "5a9b74b2-870f-4911-bf4d-aba6455b2181",
      "citation_number": 7,
      "chunk_id": "68171d8f-ed24-48cc-8050-9676e0c701fd",
      "cited_text": "Small autonomous teams optimize speed by accepting a fuzzy-ownership tax. PostHog pairs 2–6 person cross-functional teams with rare/purposeful RFCs, a four-stage feature lifecycle ( Concept -> Alpha -> Beta -> GA ), and \"fill the gap\" onboarding—explicitly trading clean corporate boundaries for velocity while absorbing high IC context-switching load. Fixed-appetite pitching replaces bottom-up estimation and rolling backlogs. Basecamp Shape Up enforces strict scope control via 5-part pitches ( Problem , Appetite , Solution , Rabbit Holes , No-Gos ), no-backlog Betting Tables, and mandatory 2-week cool-downs—breaking down when shaping lacks technical depth, teams carry external dependencies, or leadership lacks trust in Hill-Chart visibility. Agent instruction budgets empirically penalize bloat. Both Anthropic's CLAUDE.md guidance ( < ~200 lines ) and the Linux Foundation-stewarded AGENTS.md open standard converge on minimal, non-inferable rules plus progressive disclosure; ETH Zurich / LogicStar.ai evaluation ( Gloaguen et al. ) found auto-generated context files reduced task success (~0.5%–2%) while inflating inference costs by 20%–23% via unnecessary over-exploration. Synthesis for project onboarding: Keep the always-loaded entry surface ruthlessly small (an index + hard non-obvious boundaries), bind every new initiative to an explicit appetite and no-gos list before creating tickets, stage maturity explicitly ( Concept -> Alpha -> Beta -> GA ), and make \"fix the gap you hit\" a day-one obligation rather than a separate documentation project. -------------------------------------------------------------------------------- Per-Source Verified Matrix"
    },
    {
      "source_id": "5a9b74b2-870f-4911-bf4d-aba6455b2181",
      "citation_number": 8,
      "chunk_id": "eb3ebf36-0a4a-42b8-847e-2f8c16b85d8b",
      "cited_text": "<cited_table>",
      "cited_table": {
        "num_columns": 6,
        "rows": [
          [
            "Source",
            "Verified Canonical URL(s)",
            "Intake Mechanism",
            "Onboarding Mechanism",
            "Anti-Bloat / Scope Control",
            "Real-World Failure Modes / When It Breaks"
          ],
          [
            "GitLab Handbook",
            "https://handbook.gitlab.com/handbook/all-remote/handbook-first/",
            "Product Development Flow validation track managed via standardized GitLab issue templates and labels; problem validation precedes building.",
            "Dogfooded, self-driven, async onboarding issue template (30-day main section + role/department subsections) linking directly into SSoT handbook pages, paired with an Onboarding Buddy.",
            "Handbook-First + MR Rule:",
            "Handbook fatigue / bloat:"
          ],
          [
            "PostHog Handbook",
            "https://posthog.com/handbook/company/small-teams",
            "Rare, purposeful",
            "Self-serve, fast ramp-up straight into real work (shipping code or owning customers) with no multi-week training room.",
            "Small teams (2–6 people)",
            "Fuzzy ownership / \"no-man's land\":"
          ],
          [
            "Basecamp Shape Up",
            "https://basecamp.com/shapeup",
            "5-part Pitch",
            "Built-in",
            "Fixed time, variable scope (Appetite):",
            "Undershaped work:"
          ],
          [
            "AGENTS.md / CLAUDE.md Open Standards",
            "https://agents.md/",
            "Repository-level Markdown instruction files loaded automatically at session start (",
            "Acts as a minimal",
            "Instruction budget (~150–200 lines max for root files; 30–50 lines for pure rules).",
            "Context rot / \"ball of mud\":"
          ]
        ]
      }
    },
    {
      "source_id": "44911472-b0db-4da5-be06-180e9cb980ce",
      "citation_number": 9,
      "chunk_id": "7fc73d09-880d-403a-9b56-fadae97b0edc",
      "cited_text": "MOVE Onboarding Artifact Audit Report (Reference Baseline) Auditor: Technical Analyst Scope: Existing MOVE Onboarding Artifacts (Tier A/Tier B) Status: Reference Baseline Only (Not Locked Decisions) -------------------------------------------------------------------------------- 1. Already Built & Shipped Artifacts The following components and artifacts have been verified as shipped or staged in the current baseline: <cited_table>",
      "cited_table": {
        "num_columns": 4,
        "rows": [
          [
            "Artifact",
            "Description",
            "Commit/Version",
            "Location"
          ],
          [
            "apps/sync-tower-mvp/backend/app/workspace_service.py",
            "Sync-Tower private descriptor discovery logic (",
            "89ebb6f",
            "apps/sync-tower-mvp/backend/app/"
          ],
          [
            "WORKFLOW_business_holon_onboarding.md",
            "Tier B Business Holon Onboarding Protocol (Staged Draft).",
            "89ebb6f",
            "staging/active/"
          ],
          [
            "docs/operational/ollama-fallback.md",
            "Empirical notes on local Ollama RAM constraints and fallback models.",
            "49788c0",
            "docs/operational/"
          ],
          [
            "CONCEPT_OI-project-and-business-onboarding.md",
            "Gate-1 Concept Brief defining the Two-Tier Architecture.",
            "N/A",
            "staging/active/"
          ],
          [
            "BLUEPRINT_OI-project-and-business-onboarding-tier-a.md",
            "Gate-2 Execution Blueprint for Tier A (Onboarding Projects).",
            "N/A",
            "docs/blueprints/"
          ]
        ]
      }
    },
    {
      "source_id": "44911472-b0db-4da5-be06-180e9cb980ce",
      "citation_number": 10,
      "chunk_id": "3a600126-38d2-43ee-af68-52d968a71bdc",
      "cited_text": "2. Core Architectural Ideas Tried in S-114 The following architectural concepts were developed and tested during the S-114 spike and subsequent drafting: Two-Tier Split: Implementation of a lean Tier A (Onboarding Projects) for general workspaces, and a conditional Tier B (Onboarding Businesses) for revenue-seeking ventures. Fractal Dual-Deck: Requirement that every business pillar maintains an Upper Deck ( Operations SOP/outcome) and a Lower Deck ( Mission Control supporting tool). Two-Loop Separation: Defining two distinct operational cycles: Loop 1 (M1) (manual-first baseline/startup) and Loop 2 (M2/M3) (friction-driven UPGRADE_REQUEST cycles leading to automation). Pre-Revenue Cutline: Explicit separation of True Pre-Revenue Blockers (legal, governance, safety) from Pre-Revenue Temptations (custom websites, paid PMS, premature software). 7-Step Protocol: A defined, multi-stage process for Tier B onboarding, involving specialized council reviews ( cap-parallel-teamwork ) and dual-gate synthesis. 3. Empirical Friction & Tooling Traps Discovered The following operational and tooling limitations were identified during the empirical spike and are documented as guardrails: Windows Drive File Stream (.gdoc stubs): Using Get-Content on *.gdoc throws IOException: Incorrect function . The required workaround is gdrive readonly ls + gdocs readonly read <DOC_ID> --comments=false to avoid 403 rate bursts. gsheets mutate write on Windows .cmd shim: Bare %"
    },
    {
      "source_id": "5a9b74b2-870f-4911-bf4d-aba6455b2181",
      "citation_number": 11,
      "chunk_id": "796a7004-28c7-4f8f-ad11-5d9e3784d26d",
      "cited_text": "-------------------------------------------------------------------------------- Contradictions / gaps[] Key Contradictions Across Sources Write Everything Down (GitLab) vs. Keep Root Minimal (AGENTS.md / ETH Zurich): GitLab pushes comprehensive \"handbook-first\" documentation of every process; AGENTS.md / CLAUDE.md research proves that front-loading comprehensive context degrades agent success and adds ~19%–23% cost. Resolution: Separate always-loaded operating context (strictly ≤ 200 lines, non-inferable landmines) from on-demand deep reference (indexed, DRI-owned, pruned)."
    },
    {
      "source_id": "63bba78d-de91-43ca-accc-316fd1be01cb",
      "citation_number": 12,
      "chunk_id": "ed220758-0cfd-476e-865f-20b70e97cc2d",
      "cited_text": "-------------------------------------------------------------------------------- Side-by-Side: Patterns Worth Keeping vs. Patterns to Reject <cited_table>",
      "cited_table": {
        "num_columns": 2,
        "rows": [
          [
            "Worth Keeping (Adopt for MOVE Onboarding Holon)",
            "Patterns to Reject (Avoid / Guard Against)"
          ],
          [
            "Repo-first reconnaissance before interviewing",
            "Blank-slate / full-spec-first brownfield onboarding"
          ],
          [
            "Delta specs + archive merge",
            "Heavy multi-persona / multi-file ceremony for small tasks"
          ],
          [
            "Bootstrap PR with conservative Auto / Interactive modes",
            "Silent / un-gated host execution"
          ],
          [
            "Hard spend & context-budget caps",
            "Unbounded sub-agent spawning"
          ],
          [
            "Canonical AGENTS.md + thin adapters + interface handshake",
            "Tight coupling to a single volatile upstream runtime"
          ],
          [
            "Project-level \"Learn the project\" entry action & health check",
            "Assuming static/compile checks verify runtime effectiveness"
          ]
        ]
      }
    },
    {
      "source_id": "4bbcb315-5b3f-40ab-956a-cc792e5a6ea4",
      "citation_number": 13,
      "chunk_id": "10d92439-2b23-407b-8f4b-f30a5f88a4bb",
      "cited_text": "-------------------------------------------------------------------------------- Transferable Architectural Patterns for a Modular MOVE Onboarding Holon Adopt a Machine-Owned Answers Manifest (from copier's .copier-answers.yml) Record template source ID, exact Git tag/commit, schema version, and validated onboarding answers in a single immutable-to-humans manifest inside every onboarded workspace/repo. Enforce read-only / drift checks (contract verifier rejects manual tampering without going through the onboarding CLI) so future upgrade diffs stay deterministic. Separate Intake Validation from Execution (from copier validators + Backstage RJSF JSON Schema) Express intake contracts as declarative JSON Schema / YAML with typed fields, conditionals, and pure validation rules that fail fast with exact human-readable error strings before touching any directory. Keep the UI thin and optional (CLI-first JSON Schema intake; web/form rendering only as a replaceable adapter), avoiding Backstage's mandatory React/Node.js runtime stack. Keep Day-1 Scaffolding and Day-2 Upgrades Explicitly Split — with Version-Gated Migrations (from copier's _migrations) Support before (transform answers/manifest) and after (transform files/post-checks) hooks gated strictly by semver range ( new >= declared > old ), receiving explicit VERSION_FROM , VERSION_TO , and STAGE env vars. Never rely on blind diff-patching alone for structural refactors or large repos. Design for Explicit Ownership Zones & Non-Overlapping Boilerplate (mitigating copier/cruft micro-conflicts & Backstage ownership blur) Partition generated files into Managed Core (owned by the Onboarding Holon; safe to update via 3-way merge or atomic replace) vs. User-Owned Extension Points (scaffolded once, never overwritten on Day-2 update). Never run template patching over files routinely mutated by native ecosystem tools (lockfiles, dependency lists modified by uv / poetry / npm ), or large unrendered data directories. Treat Patch Rejections & Large-Diff Failures as Hard Blockers (mitigating copier silent-overwrite & .rej trap) Pre-flight check patch size and excluded paths before running any merge engine. Never exit 0 if conflict resolution fails or .rej files exist; fail closed with an explicit status receipt, and integrate .rej detection directly into the workspace's contract verification gate. Emit a Lightweight Catalog Descriptor + Docs-Like-Code Hook (from Backstage's catalog-info.yaml & TechDocs — without Backstage) Emit a single tiny YAML descriptor per onboarded workspace (matching MOVE's existing workspaces/descriptors/*.yaml pattern) plus a docs reference pointer ( dir:. ), enabling automated discovery and staleness checks without running a portal server."
    },
    {
      "source_id": "5a9b74b2-870f-4911-bf4d-aba6455b2181",
      "citation_number": 14,
      "chunk_id": "6c686959-c1da-4f86-902a-557bcb1bd1b4",
      "cited_text": "-------------------------------------------------------------------------------- Transferable Patterns for Business + Technical Project Onboarding Two-Layer Onboarding Surface (Thin Root + Progressive Depth) Combine the AGENTS.md / CLAUDE.md ≤ 150–200 line root budget with progressive disclosure : a single minimal entry file holding only non-inferable facts (exact commands, canonical owners/DRIs, hard safety boundaries, links to conditional playbooks), keeping deep SOPs and specs on disk until triggered. Avoid auto-generating bloated onboarding docs; treat every line added to the root surface as a recurring tax on both human and agent attention. Issue-First Onboarding With a Human Escape Hatch Adopt GitLab's self-driven onboarding checklist issue (30-day core + role-specific track) pointing to canonical SSoT pages rather than copying prose into slides/emails— and pair it with an explicit human buddy / escalation path so async blockers or silent stalls surface immediately. \"Fill the Gap\" as Day-One Maintenance (Not a Separate Doc Sprint) Adopt PostHog's \"fill the gap\" norm (plus GitLab's MR-on-sight rule): the onboarding user (human or agent) fixes missing, ambiguous, or stale instructions at the moment of friction via PR/MR. Pair each handbook area with a single DRI and periodic pruning so old rules are deleted rather than appended forever. Bound Initiatives Before Creating Backlogs (Pitch + Appetite + No-Gos) For both business and technical initiatives, require a lightweight 5-part Shape Up Pitch ( Problem , Appetite , Rough Solution , Rabbit Holes , No-Gos ) before moving into execution. Replace infinite rolling backlogs with explicit periodic selection (Betting Table) and mandatory Cool-Down windows for cleanup, tech debt, and learning. Keep shaping cross-functional (technical + product/business) to prevent \"undershaped\" surprises. Explicit 4-Stage Feature/Venture Maturity (Concept -> Alpha -> Beta -> GA) Adopt PostHog's lightweight lifecycle vocabulary with clear producer/consumer expectations: Concept (interest/validation, no heavy build), Alpha (flagged/hand-picked test), Beta (opt-in preview + feedback loop), GA (docs, pricing/SLA, operational readiness). Separate Deterministic Enforcement From Markdown Guidance Never rely on handbook prose or AGENTS.md bullets for hard security, compliance, or secret-handling boundaries. Enforce those via CI checks, linters, hooks, and permissions; reserve Markdown for non-obvious context and rationale (\"why\")."
    },
    {
      "source_id": "5a9b74b2-870f-4911-bf4d-aba6455b2181",
      "citation_number": 15,
      "chunk_id": "85511b88-7475-43d6-b778-7173b6f1cc3b",
      "cited_text": "Zero-Backlog Hard Reset (Shape Up) vs. Continuous Validation Tracks (GitLab): Shape Up kills unselected/unfinished bets outright (circuit breaker); GitLab tracks multi-stage validation issues continuously. Resolution: Use continuous lightweight tracking only for Concept/Problem discovery , and apply fixed-appetite bets + hard cutoffs once committing build capacity. Radical Autonomy & Fuzzy Ownership (PostHog) vs. Explicit DRIs & Compliance (GitLab): PostHog tolerates a ~10% overlap/\"no-man's land\" tax for speed; GitLab relies on explicit DRIs and standardized templates to stay coherent at larger scale. Resolution: Early/small pods can run PostHog-style autonomy, adding DRI boundaries and light gates only where security, billing, or cross-pod dependencies emerge."
    },
    {
      "source_id": "5a9b74b2-870f-4911-bf4d-aba6455b2181",
      "citation_number": 16,
      "chunk_id": "62ec22ee-26ba-43d1-8b05-e590ea6c3fa6",
      "cited_text": "gaps[] Direct canonical URL verification for sub-pages: Several search results returned Google Grounding redirect URLs rather than final resolved destinations (e.g., exact GitLab MR-rule page, exact basecamp.com/shapeup chapter slugs such as /1.5-chapter-06 , /2.1-chapter-07 , /2.2-chapter-08 , and the exact arXiv/PDF URL for Gloaguen et al. \"Evaluating AGENTS.md\" ). Direct HTTP fetching was not performed in this leaf run. Exact PostHog URL path anomaly: One search snippet printed posthog.com/handbook/company/small-themes (apparent typo for small-teams ); canonical slug should be confirmed before linking externally. Human vs. Agent quantitative benchmarks: Gloaguen et al. measures coding agent performance on Python benchmarks ( SWE-bench Lite and CTXbench / AGENTbench , 12 smaller repos). It does not directly quantify non-coding business onboarding or human handbook length thresholds (the 150–200 line budget is practitioner/Anthropic consensus rather than a randomized human trial). Longitudinal failure-mode telemetry: GitLab and PostHog openly document structural trade-offs, but neither source provides quantitative internal failure rates (e.g., % of onboarding issues blocked >24h or % of validation issues that become \"validation theater\")."
    }
  ]
}
