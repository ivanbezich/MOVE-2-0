<#
.SYNOPSIS
    Runs tonight's isolated local-Ollama overnight test bundle (zero paid credits, zero repo mutations).
#>
$ErrorActionPreference = "Stop"

$base = $PSScriptRoot
$queueDir = Join-Path $base "queue"
$runner = "C:\Users\Ivan\.gemini\config\plugins\ollama-local\scripts\run-cooldown-jobs.ps1"

if (-not (Test-Path $runner)) {
    Write-Error "Missing runner: $runner"
    exit 2
}

Write-Host "Starting isolated overnight test run..." -ForegroundColor Cyan
Write-Host "  Bundle dir: $base"
Write-Host "  Queue dir:  $queueDir"
Write-Host "  Endpoint:   http://127.0.0.1:11434 (local only)"
Write-Host ""

& $runner -QueueDir $queueDir -OllamaHost "http://127.0.0.1:11434"
exit $LASTEXITCODE
