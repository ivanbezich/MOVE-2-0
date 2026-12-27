<#
.SYNOPSIS
  1-command local launcher for Sync-Tower MVP (Alternative MOVE Visualizer on http://127.0.0.1:8788).
.EXAMPLE
  .\scripts\start_sync_tower_mvp.ps1
  .\scripts\start_sync_tower_mvp.ps1 -Build
  .\scripts\start_sync_tower_mvp.ps1 -Stop
#>
param(
  [switch]$Build,
  [switch]$Stop,
  [switch]$Status,
  [int]$Port = 8788,
  [string]$MoveRoot = ""
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot

if ($Build) {
  Write-Host "Building Sync-Tower MVP frontend..." -ForegroundColor Cyan
  npm --prefix (Join-Path $RepoRoot "apps\sync-tower-mvp\frontend") run build
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

$action = "ensure"
if ($Stop) { $action = "stop" }
elseif ($Status) { $action = "status" }

$pyArgs = @("-3", "-B", (Join-Path $RepoRoot "scripts\sync_tower_mvp.py"), $action, "--port", "$Port")
if ($MoveRoot -ne "") {
  $pyArgs += @("--move-root", $MoveRoot)
}

& py @pyArgs
exit $LASTEXITCODE
