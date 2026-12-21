# Local isolation qualification · 2026-12-14

**Partial result.** Real isolated processes completed a synthetic exchange. No live identity was enrolled, no advisory question was sent and no participant output was retained. The original [preflight](OI-participant-onboarding.md) predates [issuance](../../continuity/receipts/RECEIPT_OI-participant-onboarding-issuance-001.md). That decision does not bind the issued participant to these processes.

## Reproduce

From the checkout root with Python 3.14.6 and Node 24.16.0 on PATH, run

```powershell
python -B -m unittest scripts.test_isolated_workshop -v
```

No model, account, network service or new package is needed for the probe. Windows Application Control blocked a temporary Wasmtime dependency during evaluation. The implementation uses Node's built-in WebAssembly engine. The host policy was unchanged.

## Boundary and observations

The trusted [Python coordinator](../../scripts/isolated_workshop.py) starts a fresh [Node host](../../scripts/isolated_workshop.cjs) per connection with private pipes and a minimal environment. Host code, interpreter installation, OS and engine are trusted. Only the compiled WebAssembly guest is isolated. The host checks Node permissions for file reads and writes, child processes, workers, native addons and WASI. Host networking is not independently disabled. Guest code has no imports, including network, filesystem, credentials, clock or tool interfaces. It receives only a fixed public marker in one 64 KiB memory page. No arbitrary reader code or prompt is accepted by the coordinator.

Before delivery the host generates a session UUID. The coordinator checks the reported PID against its child, guest digest against local bytes, import list, memory size and permissions. It hashes the inventory and compares session and snapshot with the simulated scope. The same pipe and inventory must return the expected bytes. A local event list records transitions without payloads. This evidence depends on the trusted host and is neither remote attestation nor an independently authenticated origin association.

The [eight tests](../../scripts/test_isolated_workshop.py) passed. They covered two fresh processes with distinct snapshots, synthetic identity continuity, first grant replay denial and unused second grant closure. They also exercised refused host imports, excess memory, a nonreturning guest terminated after a three-second exchange budget, wrong output, revocation before delivery and at return, grant expiry, substituted bindings, changed snapshots and rejection of live inputs. The onboarding helper used injected times and fictional decisions. A local revoke kills the process. There is no external revocation feed. The exercise coordinator closes idle sessions explicitly.

## Remaining decision

The fixed echo guest cannot perform an advisory task. Do not attach a CLI, model service or tool bridge to this probe and inherit its result. A candidate capable of drafting a response needs its own measured boundary and independent origin association to the actual session and reviewed artifact. Recheck issuance, destination policy, grant, revocation and summary use separately before delivery and reliance. If current evidence is unavailable or the identity has expired, withhold the packet. DAVINCI retains manual handling. No pilot or gate transition follows.
