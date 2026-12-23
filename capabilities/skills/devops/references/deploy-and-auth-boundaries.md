# Deploy, Launcher & Auth Boundary Checklist (`cap-devops`)

## 1. One-Command Local Launchers
- Bind local-first services strictly to `127.0.0.1` (loopback only) by default.
- Check port availability before starting backend/frontend processes; fail clearly with actionable remediation if ports are occupied.
- Provide `-NoBrowser` (or equivalent non-interactive flag) for headless or automated smoke tests.
- On Windows multi-Python environments, probe interpreter capability (e.g., testing `import uvicorn` / required packages) rather than hardcoding `py -3`, which may resolve to a newer Python without project dependencies.
- When constructing child PowerShell command strings inside double quotes, escape `$env:` variables (e.g., `` `$env:MOVE_ROOT ``) so the parent shell does not expand them to empty strings.

## 2. Tunnel & Remote Exposure Gate
- Loopback services (such as `apps/visualizer/` Sync-Tower) rely on local host trust (`--harness human-ivan`).
- Before exposing any service over a LAN interface, reverse proxy, or Cloudflare Tunnel:
  1. Require explicit Principal approval (Red Line #4).
  2. Replace loopback identity assumptions with real authentication/authorization (Zero Trust / OAuth / signed session tokens).
  3. Re-audit with `cap-security-audit`.

## 3. Shared-Substrate Per-Plane Isolation (`LAW-06` Amendment)
- `C:\src\organizations\move-infra\` (`tier-1-org-private`) hosts shared infra runbooks and control metadata for `ivan-bezich` and `opusmorph` only (external clients excluded).
- Keep per-plane env files, cloud accounts, and namespaces strictly separated via `${VAR_NAME}` placeholders (never share a single `.env` or personal `profile/` Soul across planes).
