# Native qualification · 2026-12-14

**Blocked before inference.** The [approved stop conditions](OI-participant-onboarding-native-preflight.md) were reached. DAVINCI remains coordinator. No library was loaded for inference, no prompt was sent, no service was started and no live session, grant or recognition was created.

## What ran

- [Offline checks](../../scripts/native_workshop.py) verified the SHA-256 of one local GGUF v3 layer against its installed manifest and the DLL against its previously observed digest. For this check the harness selected the smallest layer to limit disk reads. No routing preference was stored. Matching bytes establish consistency only. The matching header, reviewed dependency inventory and verified binary interface were unavailable. The adapter stops at preflight and has no inference entry point.
- The [Windows supervisor](../../scripts/native_workshop_windows.py) built a [fixed native canary](../../scripts/native_workshop_canary.c) with the installed MSVC 14.51 and Windows SDK 10.0.26100.0. It requested a fresh disposable AppContainer, zero capabilities, exclusion of broad application package access, child process restrictions and two pipe handles. Only the staged executable received a temporary read/execute grant for the container. The canary uses two synthetic temporary paths.
- One attempt reached suspended creation and failed on the less-privileged token query with Windows error 87. A subsequent attempt using a four-byte query buffer failed at process creation with Application Control error 4551. That buffer change remains untested on a running worker. No child was resumed. No matching temporary profile remained at follow-up. No machine policy changed.
- [Unit tests](../../scripts/test_native_workshop.py) cover wrong formats, drift, incomplete evidence, wrong SID and refusal to resume after a failed token query. Mocked denials do not demonstrate isolation. The native canary never returned a result. Network, loaded components, inherited handles, checkout and profile exclusion, timeout, revocation, response quality and reconnect remain unqualified for native inference.

## Recommended next step

Obtain an organization-approved signed worker and its matching interface and dependency manifest from the runtime owner. Verify the package offline, then repeat the suspended token and canary tests under unchanged Application Control. Require independent checks of actual access and loaded components before any synthetic prompt. Retain manual handling until those conditions hold. The prior WebAssembly result does not cover native code.
