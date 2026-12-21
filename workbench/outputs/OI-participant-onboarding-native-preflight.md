# AI reader preflight and ORGANIZE amendment

2026-12-14 · OI-participant-onboarding · MOVE Common · DAVINCI accountable · proposal only

**Withhold the assignment.** A native offline worker is a plausible candidate. No current route establishes both execution isolation and independent identity binding. The [isolation amendment](../../continuity/receipts/RECEIPT_OI-participant-onboarding-isolation.md) covers the minimal sandbox. The [blueprint](../../docs/blueprints/BLUEPRINT_OI-participant-onboarding.md) excludes vendor integration. This proposal leaves RENDER halted and the pilot untouched.

## Local observations at 1528408

| Route | Observed evidence | Decision |
|---|---|---|
| [WebAssembly guest](OI-participant-onboarding-isolation.md) | Reviewed fixed echo module accepts only a synthetic marker. | Cannot draft a reply. Do not bridge it to a service. |
| [Existing benchmark](../../scripts/benchmark_ollama.ps1) | Calls an HTTP generation service. No running Ollama process was observed during inventory. | No per-session isolation or independently verified association. No service started or queried. |
| Local native library | Static PE export inspection found model loading, context creation, tokenization, decoding, sampling, token conversion and cleanup functions. No matching llama.h was found in the installation. | Candidate for an offline worker only. Exports do not establish ABI compatibility, effective permissions or a working inference run. |

Five local model layers were present at their declared byte lengths. Neither the model hashes nor their suitability were verified. No model was selected or loaded. No model names, user paths, prompts or credentials are recorded. WindowsSandbox.exe was absent from System32. The existing Node guest restrictions do not cover native code.

Observed libllama.dll SHA-256 was `4e3334dc74a5c48115e4eb5e0de2007b79f426c5eba2e2c2df4243d94f4d3bbe`. This identifies the inspected bytes only. It is not a trust decision.

## Decision requested

Authorize one local native adapter and a disposable restricted worker for synthetic qualification only. Permit compatible interface definitions and tests under scripts, evidence under workbench/outputs and temporary runtime staging. No persistent service, external inference, model downloads, machine-wide policy changes, expanded workspace permissions, production enrollment or live assignment. The active harness selects any local model. Stop if an approved compatible interface or enforceable boundary cannot be established.

1. Verify the exact runtime interface and dependencies before loading native code. Use a fresh process with no shared inference state. Restrict reads to reviewed runtime assets and a read-only model. No checkout, profile, private data, credentials, connectors, network, subprocesses or persistent writes. Use private pipes only. Fail closed on any unmeasured access.
2. Before any prompt, have the supervisor inspect the actual process identity, effective restrictions, inherited handles and loaded components. Bind a fresh challenge, session ID, run, artifact hashes and access snapshot to that process. Check harmless synthetic canaries for denied access. Terminate on timeout, revocation, drift or missing evidence. Destroy temporary state on close.
3. Run an unrelated public synthetic drafting task only after technical preflight. Check the generated response against a held-out fact, reject wrong or duplicate returns, and repeat in a fresh process with no prior context. Require denial of the old grant and close the second unused. Keep fictional identity and grant evidence separate from observed runtime facts.
4. A later live attempt requires current origin status and an independently authenticated association of the issued key with the exact session. Require destination recognition, authorized delegation, evidence-use permission and fresh access checks before delivery and reliance. The supervisor cannot issue these decisions. The [original expiry](../../continuity/receipts/RECEIPT_OI-participant-onboarding-issuance-001.md) stands. Return to manual handling on any gap.

Run the existing seven suites plus the adapter tests, Mission Control verification and strict contracts. Record actual outcomes and independent review status. No automatic gate transition.
