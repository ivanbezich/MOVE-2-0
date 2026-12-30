---
name: masked-secret-handoff
capability_id: cap-masked-secret-handoff
description: >-
  Two-stage Windows PowerShell masked secret handoff so Tier-2 credentials are typed directly by the human and never enter agent context, tool calls, or logs.
version: "1.1.0"
author: "Hermes Agent + Ivan (adapted by ivan-bezich)"
license: MIT
platforms: [windows]
domain: security-hygiene
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-12-13"
  source_agent: antigravity
  source_tool: import-skill
  context: hermes-freeze-week-adopt-sprint
  imported_from: "hermes:skills/masked-secret-handoff/SKILL.md (v1.0.0)"
compatible_participants:
  - antigravity
  - hermes
  - ivan-bezich
metadata:
  hermes:
    tags: ['masked-secret-handoff', 'secrets', 'tier-2-secrets', 'powershell', 'security']
    related_skills: ['implementation-guard']
---

# GUI Secret Handoff — PowerShell

> **I/O Signature:**
> - **Input:** Target Tier-2 key name + outside-Git path (e.g., `${MOVE_PERSONAL_ENV_PATH}`); **never** the secret value.
> - **Output:** Masked PowerShell prompt paused for human input, then non-secret write after explicit chat confirmation.
> - **Hard Stop:** Stop if user has not confirmed Stage 1 entry, if window focus is unverified, or if any secret would enter tool calls/logs/Git.
> - **Verify:** Non-printing check only (`Test-Path`, byte length, key names); zero secret text in tool calls/transcript.

## When to use

Use this pattern whenever a password or Tier-2 secret must be entered into a PowerShell window on Windows and must never enter the active harness's context, tool calls, or logs — for example, setting an environment value in an outside-Git local `.env` file (`${MOVE_PERSONAL_ENV_PATH}`). The secret boundary is the PowerShell window itself: once text is on that screen, assume shoulder visibility, so always prefer masked input (`Read-Host -AsSecureString`).

## The two-stage handoff

### Stage 1 — Agent opens PowerShell and stages the command

1. Open PowerShell via desktop GUI automation (e.g., `cua-driver` or harness
   computer-use): send `Win+R`, type `powershell`, press `Enter`. Wait for the
   PowerShell window to appear; capture the screen and verify it is the active
   window before typing anything.
2. Type only the command prefix — everything up to where the secret
   belongs — and stop.
   - **Preferred:** type a complete `Read-Host -AsSecureString ...` line
     and press `Enter` so PowerShell itself shows a masked input prompt and
     waits for the user's keystrokes. The password is masked on screen and the
     agent never types or observes it.
   - **Alternative (only if masked prompt is not supported):** type an
     incomplete expression ending where the secret goes (for example `$pw = `),
     leave the cursor in place, no `Enter`. Note that typed characters echo on
     screen in this fallback.
3. Pause. Notify the user in chat that PowerShell is open and waiting.
   Tell them to type the secret directly into the focused PowerShell window
   now. State explicitly that the agent will not see, type, or log it. Wait
   for the user's explicit confirmation in chat before doing anything else.

### Handoff gate — You (the user)

- Type the secret directly into the focused PowerShell window. The agent
  does not observe it.
- When done, confirm in chat. Only your confirmation releases Stage 2.

### Stage 2 — Agent finishes and submits (after your confirmation only)

1. Re-capture the screen, then click back into the PowerShell window to
   re-establish focus. Never reuse coordinates from before the pause —
   the UI state may have changed.
2. Type the closing portion of the command (for example the conversion and
   `Out-File` / `Add-Content` pipeline that writes the secret to `${MOVE_PERSONAL_ENV_PATH}`).
   Do not re-type any part of the secret.
3. Press `Enter` to submit. `Enter` is a separate, user-confirmed step —
   never batch it with other actions.
4. Verify with a **non-printing** artifact check (file existence, size, or
   variable/key names only — **never** print the file contents or secret value).

## Terminal-Based Alternative (when GUI automation is unavailable)

When desktop GUI automation tools are not available, use an interactive
terminal with `Read-Host -AsSecureString` where the **human user** types
directly at the masked prompt:

1. Launch an interactive PowerShell session visible to the user running
   `$p = Read-Host -AsSecureString "Enter Tier-2 secret: "`.
2. Pause and tell the user to type the secret directly into the masked
   terminal prompt and press `Enter`, then confirm in chat.
3. Never pass or submit secret values through any agent tool call, argument,
   stdin payload, or log.
4. After user confirmation, run only the non-secret write command and a
   non-printing verification check.

---

## Safety invariants (hard rules)

- Never type, paste, submit, print, or log a secret in any agent tool call.
  Every `type`, `press`, `key`, or shell argument must exclude it entirely.
- Never verify a secret write by printing the file (`Get-Content` of raw
  values is forbidden). Verify existence, byte length, or key names only.
- Never batch the `Enter` submission or any credential-related action.
- Never store Tier-2 secrets inside Git or `workspace.yaml` (Constitutional
  Rule #7); write only to outside-Git local paths such as `${MOVE_PERSONAL_ENV_PATH}`.
- Never act on stale coordinates: always re-capture before Stage 2.
- If the user never confirms, stop. Do not guess the secret and do not
  proceed blindly.

## Example — appending a key to `${MOVE_PERSONAL_ENV_PATH}`

**Stage 1** (Agent types, then `Enter`):

```powershell
$p = Read-Host -AsSecureString "Enter secret value: "
```

PowerShell shows a masked prompt and waits. You type the secret (masked) and
press `Enter`. The agent observes none of it.

**Handoff gate:** you confirm in chat that the secret was entered.

**Stage 2** (Agent refocuses PowerShell, types non-secret write command, then `Enter`):

```powershell
$envPath = $env:MOVE_PERSONAL_ENV_PATH; "MY_SECRET_KEY=" + [System.Net.NetworkCredential]::new("", $p).Password | Add-Content -Path $envPath -Encoding UTF8; Remove-Variable p
```

Then verify **without printing secret values**:

```powershell
Test-Path $envPath; (Get-Item $envPath).Length; Get-Content $envPath | ForEach-Object { ($_ -split '=', 2)[0] }
```

## Verification checklist

- [ ] PowerShell window opened and verified as active before typing.
- [ ] Only non-secret command text was typed by the agent.
- [ ] User confirmed in chat before Stage 2 began.
- [ ] Screen was re-captured and focus re-established before Stage 2.
- [ ] `Enter` was pressed as a separate, unbatched step.
- [ ] Result verified via non-printing existence/size/key-name check only.
- [ ] No secret value appears in any tool call, log, or transcript.
