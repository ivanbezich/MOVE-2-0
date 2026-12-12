<#
.SYNOPSIS
    Zero-token-cost local Ollama speed, VRAM offload, and context-window benchmark for MOVE 2.0.

.DESCRIPTION
    Measures real local Ollama performance (prompt eval tok/s, generation tok/s, load time,
    and GPU VRAM offload %) across configurable models and context sizes.

    For each model and context size:
      1. Calls POST /api/generate with deterministic options (temperature=0, fixed num_predict)
      2. Calculates prompt eval tok/s, generation tok/s, and load time
      3. Queries GET /api/ps immediately to measure exact GPU VRAM offload % (size_vram / size)
      4. Unloads the model (keep_alive=0) before testing the next entry to avoid VRAM contention

    Strictly local and read-only on your files (writes only to -OutputDir).

.PARAMETER Models
    Optional list of Ollama model names to benchmark. If omitted, auto-discovers from /api/tags.

.PARAMETER ContextSizes
    Array of num_ctx values to test. Default: @(16384) for a fast baseline pass.
    Example deep test: -ContextSizes 16384,32768

.PARAMETER NumPredict
    Max tokens to generate per run. Default: 128 (fast and accurate for tok/s).

.PARAMETER OllamaHost
    Base URL for local Ollama API. Defaults to $env:OLLAMA_HOST or http://127.0.0.1:11434.

.PARAMETER OutputDir
    Output directory for ollama-benchmark.md and ollama-benchmark.json. Defaults to <repo-root>\out.
#>
[CmdletBinding()]
param(
    [string[]]$Models = @(),
    [string[]]$ContextSizes = @("16384"),
    [int]$NumPredict = 128,
    [int]$TimeoutSec = 180,
    [string]$OllamaHost = "",
    [string]$OutputDir = ""
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# Normalize comma-separated args passed via powershell -File (where "a,b" arrives as one string)
$Models = @($Models | ForEach-Object { $_ -split "," } | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne "" })
[int[]]$ParsedContextSizes = @($ContextSizes | ForEach-Object { $_ -split "," } | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne "" } | ForEach-Object { [int]$_ })
if ($ParsedContextSizes.Count -eq 0) { $ParsedContextSizes = @(16384) }

if (-not $OutputDir) {
    $scriptDir = if ($PSScriptRoot) { $PSScriptRoot } else { Split-Path -Parent $MyInvocation.MyCommand.Path }
    $OutputDir = Join-Path (Split-Path -Parent $scriptDir) "out"
}

if (-not $OllamaHost) {
    $OllamaHost = if ($env:OLLAMA_HOST) { $env:OLLAMA_HOST } else { "http://127.0.0.1:11434" }
}
if ($OllamaHost -notmatch "^https?://") {
    $OllamaHost = "http://$OllamaHost"
}
$OllamaHost = $OllamaHost.TrimEnd("/")

function Get-EffectiveEnvVar {
    param([string]$Name)
    foreach ($scope in @("Process", "User", "Machine")) {
        try {
            $val = [System.Environment]::GetEnvironmentVariable($Name, $scope)
            if (-not [string]::IsNullOrWhiteSpace($val)) {
                return [ordered]@{ value = $val; scope = $scope }
            }
        } catch {
            # Ignore scope access issues in restricted environments
        }
    }
    return [ordered]@{ value = $null; scope = $null }
}

$timestampUtc = (Get-Date).ToUniversalTime().ToString("yyyy-MM-dd HH:mm:ss UTC")
$envVars = [ordered]@{
    OLLAMA_HOST               = Get-EffectiveEnvVar "OLLAMA_HOST"
    OLLAMA_FLASH_ATTENTION    = Get-EffectiveEnvVar "OLLAMA_FLASH_ATTENTION"
    OLLAMA_KV_CACHE_TYPE      = Get-EffectiveEnvVar "OLLAMA_KV_CACHE_TYPE"
    OLLAMA_NUM_PARALLEL       = Get-EffectiveEnvVar "OLLAMA_NUM_PARALLEL"
    OLLAMA_MAX_LOADED_MODELS  = Get-EffectiveEnvVar "OLLAMA_MAX_LOADED_MODELS"
    OLLAMA_VULKAN             = Get-EffectiveEnvVar "OLLAMA_VULKAN"
}

# 1. Verify Ollama API reachability & discover installed models
try {
    $tagsResp = Invoke-RestMethod -Uri "$OllamaHost/api/tags" -Method Get -TimeoutSec 10
} catch {
    Write-Warning "Cannot reach Ollama API at $OllamaHost ($($_.Exception.Message))."
    Write-Warning "Ensure Ollama is running (e.g., 'ollama serve' or Ollama tray app) and run this script in regular local PowerShell (outside restricted network sandboxes)."
    exit 2
}

$installedModels = @()
if ($tagsResp -and $tagsResp.models) {
    $installedModels = @($tagsResp.models | ForEach-Object { $_.name })
}

if ($Models.Count -eq 0) {
    if ($installedModels.Count -eq 0) {
        Write-Warning "Ollama is reachable at $OllamaHost, but no models are installed."
        exit 1
    }
    $Models = $installedModels
}

# Short deterministic prompt (~150 tokens) to measure both prompt eval and generation cleanly
$benchPrompt = @"
Summarize the architectural difference between a read-only personal context repository and an execution engine repository in 4 concise bullet points. Focus on privacy boundaries, token efficiency, and vendor independence.
"@

$results = @()

foreach ($model in $Models) {
    foreach ($ctx in $ParsedContextSizes) {
        Write-Host "Benchmarking $model (num_ctx=$ctx, num_predict=$NumPredict)..." -ForegroundColor Cyan

        $payload = @{
            model      = $model
            prompt     = $benchPrompt
            stream     = $false
            keep_alive = "2m"
            options    = @{
                num_ctx     = $ctx
                num_predict = $NumPredict
                temperature = 0
            }
        } | ConvertTo-Json -Depth 5

        $row = [ordered]@{
            model              = $model
            num_ctx            = $ctx
            status             = "ok"
            load_sec           = $null
            prompt_tokens      = $null
            prompt_tok_s       = $null
            gen_tokens         = $null
            gen_tok_s          = $null
            total_size_gb      = $null
            vram_size_gb       = $null
            gpu_offload_pct    = $null
            assessment         = $null
            error              = $null
        }

        try {
            $resp = Invoke-RestMethod -Uri "$OllamaHost/api/generate" -Method Post -ContentType "application/json" -Body $payload -TimeoutSec $TimeoutSec

            if ($resp.PSObject.Properties["load_duration"] -and $resp.load_duration -gt 0) {
                $row.load_sec = [math]::Round(($resp.load_duration / 1e9), 2)
            }
            if ($resp.PSObject.Properties["prompt_eval_count"] -and $resp.PSObject.Properties["prompt_eval_duration"] -and $resp.prompt_eval_duration -gt 0) {
                $row.prompt_tokens = [int]$resp.prompt_eval_count
                $row.prompt_tok_s  = [math]::Round(($resp.prompt_eval_count / ($resp.prompt_eval_duration / 1e9)), 1)
            }
            if ($resp.PSObject.Properties["eval_count"] -and $resp.PSObject.Properties["eval_duration"] -and $resp.eval_duration -gt 0) {
                $row.gen_tokens = [int]$resp.eval_count
                $row.gen_tok_s  = [math]::Round(($resp.eval_count / ($resp.eval_duration / 1e9)), 1)
            }

            # Inspect /api/ps immediately while model is loaded to measure exact VRAM offload %
            try {
                $psResp = Invoke-RestMethod -Uri "$OllamaHost/api/ps" -Method Get -TimeoutSec 10
                if ($psResp -and $psResp.models) {
                    $loaded = $psResp.models | Where-Object { $_.name -eq $model -or $_.model -eq $model } | Select-Object -First 1
                    if ($loaded -and $loaded.size -gt 0) {
                        $row.total_size_gb   = [math]::Round(($loaded.size / 1GB), 2)
                        $row.vram_size_gb    = [math]::Round(($loaded.size_vram / 1GB), 2)
                        $row.gpu_offload_pct = [math]::Round((($loaded.size_vram / $loaded.size) * 100), 1)
                    }
                }
            } catch {
                # Non-fatal if /api/ps probe fails
            }

            # Classify local GPU/CPU throughput
            if ($null -ne $row.gen_tok_s) {
                if ($row.gen_tok_s -ge 25 -and ($null -eq $row.gpu_offload_pct -or $row.gpu_offload_pct -ge 95)) {
                    $row.assessment = "Fast GPU offload"
                } elseif ($row.gen_tok_s -ge 10) {
                    $row.assessment = "Usable (Watch ctx/VRAM spill)"
                } else {
                    $row.assessment = "Slow / CPU-bound (Lower num_ctx or smaller model)"
                }
            }
        } catch {
            $row.status = "error"
            $row.error  = $_.Exception.Message
        } finally {
            # Unload model so VRAM is clean before the next benchmark entry
            try {
                $unloadPayload = @{ model = $model; prompt = ""; keep_alive = 0 } | ConvertTo-Json
                Invoke-RestMethod -Uri "$OllamaHost/api/generate" -Method Post -ContentType "application/json" -Body $unloadPayload -TimeoutSec 15 | Out-Null
            } catch {
                # Ignore unload errors
            }
        }

        $results += $row
    }
}

$report = [ordered]@{
    schema_version   = "0.1.0"
    generated_at_utc = $timestampUtc
    ollama_host      = $OllamaHost
    num_predict      = $NumPredict
    context_sizes    = $ParsedContextSizes
    ollama_env       = $envVars
    results          = $results
}

New-Item -ItemType Directory -Path $OutputDir -Force | Out-Null
$jsonPath = Join-Path $OutputDir "ollama-benchmark.json"
$mdPath   = Join-Path $OutputDir "ollama-benchmark.md"

$report | ConvertTo-Json -Depth 6 | Set-Content -Path $jsonPath -Encoding UTF8

# Render clean Markdown report
$md = [System.Collections.Generic.List[string]]::new()
$md.Add("# Local Ollama Compute Benchmark (MOVE 2.0)")
$md.Add("")
$md.Add("> **Generated:** $timestampUtc  ")
$md.Add("> **Endpoint:** ``$OllamaHost`` | **Max Gen Tokens:** $NumPredict | **Cost:** `$0 (Local)")
$md.Add("")
$md.Add("## 1. Ollama Tuning Environment Variables")
$md.Add("")
$md.Add("| Variable | Value | Scope | Recommended |")
$md.Add("| :--- | :--- | :--- | :--- |")
$recommendedEnv = [ordered]@{
    OLLAMA_HOST              = "http://127.0.0.1:11434 (local-only; never expose raw)"
    OLLAMA_FLASH_ATTENTION   = "1 (reduces KV cache VRAM)"
    OLLAMA_KV_CACHE_TYPE     = "q8_0 (halves KV cache VRAM at ~0 quality loss)"
    OLLAMA_NUM_PARALLEL      = "1 or 2 (avoid VRAM multiplication)"
    OLLAMA_MAX_LOADED_MODELS = "1 (prevent multi-model VRAM spill)"
    OLLAMA_VULKAN            = "1 (tests Intel Arc / integrated GPU offload on Ollama 0.40+)"
}
foreach ($k in $envVars.Keys) {
    $val   = if ($envVars[$k].value) { "``$($envVars[$k].value)``" } else { "NOT SET" }
    $scope = if ($envVars[$k].scope) { $envVars[$k].scope } else { "-" }
    $md.Add("| ``$k`` | $val | $scope | $($recommendedEnv[$k]) |")
}
$md.Add("")
$md.Add("## 2. Model Speed & GPU VRAM Offload Results")
$md.Add("")
$md.Add("| Model | ``num_ctx`` | Prompt tok/s | Gen tok/s | Load (s) | VRAM / Total (GB) | GPU % | Assessment |")
$md.Add("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |")
foreach ($r in $results) {
    if ($r.status -ne "ok") {
        $md.Add("| ``$($r.model)`` | $($r.num_ctx) | - | - | - | - | - | ERROR: $($r.error) |")
    } else {
        $pTok = if ($null -ne $r.prompt_tok_s) { $r.prompt_tok_s } else { "-" }
        $gTok = if ($null -ne $r.gen_tok_s) { $r.gen_tok_s } else { "-" }
        $ld   = if ($null -ne $r.load_sec) { $r.load_sec } else { "-" }
        $mem  = if ($null -ne $r.vram_size_gb -and $null -ne $r.total_size_gb) { "$($r.vram_size_gb) / $($r.total_size_gb)" } else { "-" }
        $gpu  = if ($null -ne $r.gpu_offload_pct) { "$($r.gpu_offload_pct)%" } else { "-" }
        $role = if ($r.assessment) { $r.assessment } else { "-" }
        $md.Add("| ``$($r.model)`` | $($r.num_ctx) | $pTok | **$gTok** | $ld | $mem | $gpu | $role |")
    }
}
$md.Add("")
$md.Add("## 3. Notes")
$md.Add("")
$md.Add("- Active harness decides model routing per MOVE 2.0 governance (`009` & `P-02`).")
$md.Add("- Save benchmark outputs to your personal workbench outputs directory (`C:\src\users\<user>\workbench\outputs\`) when recording machine baselines.")

$md -join "`r`n" | Set-Content -Path $mdPath -Encoding UTF8

Write-Output ""
Write-Output "Ollama benchmark complete:"
Write-Output "  Markdown: $mdPath"
Write-Output "  JSON:     $jsonPath"
