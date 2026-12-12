<#
.SYNOPSIS
    Read-only local hardware, AI runtime, CLI, and Git readiness audit for MOVE 2.0.

.DESCRIPTION
    Captures non-secret environment facts on Windows to unblock:
      1. Personal workspace tech stack inventory (C:\src\users\<user>\profile\memory\facts.md)
      2. Local runtime & CLI tool readiness verification
      3. Windows Git hygiene and sibling workspace repository checks

    Strictly read-only: never reads .env files, credentials, API keys, or private documents.

.PARAMETER OutputDir
    Directory where local-stack-audit.md and local-stack-audit.json are written.
    Defaults to <repo-root>\out (gitignored) or caller-supplied workbench outputs path.

.PARAMETER WorkspaceRoot
    Parent folder containing MOVE 2.0 repositories. Defaults to C:\src.
#>
[CmdletBinding()]
param(
    [string]$OutputDir = "",
    [string]$WorkspaceRoot = "C:\src"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Continue"

if (-not $OutputDir) {
    $scriptDir = if ($PSScriptRoot) { $PSScriptRoot } else { Split-Path -Parent $MyInvocation.MyCommand.Path }
    $OutputDir = Join-Path (Split-Path -Parent $scriptDir) "out"
}

function Get-SafeVersion {
    param(
        [string]$Command,
        [string[]]$VersionArgs = @("--version")
    )
    $cmd = Get-Command $Command -ErrorAction SilentlyContinue
    if (-not $cmd) {
        return [ordered]@{
            installed = $false
            version   = $null
            source    = $null
        }
    }

    $verText = $null
    try {
        $raw = & $Command @VersionArgs 2>&1
        $exit = $LASTEXITCODE
        if ($exit -eq 0 -and $raw) {
            $firstLine = ($raw | ForEach-Object { $_.ToString().Trim() } | Where-Object { $_ -ne "" } | Select-Object -First 1)
            $verText = $firstLine
        } else {
            $verText = "installed (non-zero exit on $($VersionArgs -join ' '))"
        }
    } catch {
        $verText = "installed (probe blocked/failed)"
    }

    return [ordered]@{
        installed = $true
        version   = $verText
        source    = $cmd.Source
    }
}

$timestampUtc = (Get-Date).ToUniversalTime().ToString("yyyy-MM-dd HH:mm:ss UTC")
$timestampDate = (Get-Date).ToString("yyyy-MM-dd")

# 1. Hardware Inventory (CIM/WMI with graceful fallback when sandboxed)
$hardware = [ordered]@{
    os           = [System.Environment]::OSVersion.VersionString
    ps_version   = $PSVersionTable.PSVersion.ToString()
    cpu_name     = $null
    cpu_cores    = $null
    cpu_logical  = [System.Environment]::ProcessorCount
    ram_gb       = $null
    gpus         = @()
    cim_access   = $true
    notes        = @()
}

try {
    $cpu = Get-CimInstance Win32_Processor -ErrorAction Stop | Select-Object -First 1
    $cs  = Get-CimInstance Win32_ComputerSystem -ErrorAction Stop
    $os  = Get-CimInstance Win32_OperatingSystem -ErrorAction Stop
    $hardware.os        = "$($os.Caption) ($($os.Version))"
    $hardware.cpu_name  = $cpu.Name.Trim()
    $hardware.cpu_cores = $cpu.NumberOfCores
    $hardware.ram_gb    = [math]::Round(($cs.TotalPhysicalMemory / 1GB), 1)

    $videoControllers = Get-CimInstance Win32_VideoController -ErrorAction Stop
    foreach ($vc in $videoControllers) {
        $vramGb = if ($vc.AdapterRAM -and $vc.AdapterRAM -gt 0) { [math]::Round(($vc.AdapterRAM / 1GB), 2) } else { $null }
        $hardware.gpus += [ordered]@{
            name         = $vc.Name
            vram_gb_wmi  = $vramGb
            driver       = $vc.DriverVersion
            source       = "WMI (32-bit AdapterRAM may cap at 4 GB)"
        }
    }
} catch {
    $hardware.cim_access = $false
    $hardware.notes += "WMI/CIM blocked in current execution context (run directly in local PowerShell to capture CPU/RAM/GPU)."
}

# Prefer nvidia-smi for accurate NVIDIA VRAM (>4GB safe)
$nvidiaSmi = Get-Command "nvidia-smi" -ErrorAction SilentlyContinue
if ($nvidiaSmi) {
    try {
        $nvLines = & nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader 2>$null
        if ($nvLines) {
            $nvGpus = @()
            foreach ($line in $nvLines) {
                $parts = $line.Split(",") | ForEach-Object { $_.Trim() }
                if ($parts.Count -ge 2) {
                    $nvGpus += [ordered]@{
                        name         = $parts[0]
                        vram_total   = $parts[1]
                        driver       = if ($parts.Count -ge 3) { $parts[2] } else { $null }
                        source       = "nvidia-smi"
                    }
                }
            }
            if ($nvGpus.Count -gt 0) {
                $hardware.gpus = $nvGpus
            }
        }
    } catch {
        $hardware.notes += "nvidia-smi present but query failed."
    }
}

# 2. Local AI Runtime (Ollama)
$ollamaInfo = Get-SafeVersion -Command "ollama" -VersionArgs @("--version")
$ollamaModels = @()
if ($ollamaInfo.installed) {
    try {
        $listRaw = & ollama list 2>&1
        $lines = $listRaw | ForEach-Object { $_.ToString() } | Where-Object { $_ -and ($_ -notmatch "^NAME\s+") -and ($_ -notmatch "^Error:") }
        foreach ($line in $lines) {
            $cols = ($line.Trim() -split "\s{2,}")
            if ($cols.Count -ge 3) {
                $ollamaModels += [ordered]@{
                    name     = $cols[0]
                    id       = $cols[1]
                    size     = $cols[2]
                    modified = if ($cols.Count -ge 4) { $cols[3] } else { $null }
                }
            }
        }
    } catch {
        $hardware.notes += "ollama list failed (daemon may be stopped or blocked)."
    }
}

# 3. Core CLI & Runtime Inventory
$toolSpecs = @(
    @{ name = "git";         args = @("--version") }
    @{ name = "gh";          args = @("--version") }
    @{ name = "python";      args = @("--version") }
    @{ name = "uv";          args = @("--version") }
    @{ name = "node";        args = @("--version") }
    @{ name = "npm";         args = @("--version") }
    @{ name = "dotnet";      args = @("--version") }
    @{ name = "docker";      args = @("--version") }
    @{ name = "hermes";      args = @("--version") }
    @{ name = "agy";         args = @("--version") }
    @{ name = "agent";       args = @("--version") }
    @{ name = "cloudflared"; args = @("--version") }
    @{ name = "wrangler";    args = @("--version") }
    @{ name = "firebase";    args = @("--version") }
    @{ name = "gcloud";      args = @("--version") }
)

$tools = [ordered]@{}
foreach ($spec in $toolSpecs) {
    $tools[$spec.name] = Get-SafeVersion -Command $spec.name -VersionArgs $spec.args
}

# 4. Windows Git Hygiene Check
$gitChecks = [ordered]@{
    core_longpaths       = $null
    credential_helper    = $null
    default_branch       = $null
    user_name_configured = $false
    user_email_configured = $false
}
if ($tools["git"].installed) {
    $gitChecks.core_longpaths        = (& git config --get core.longpaths 2>$null)
    $gitChecks.credential_helper     = (& git config --get credential.helper 2>$null)
    $gitChecks.default_branch        = (& git config --get init.defaultbranch 2>$null)
    $gitChecks.user_name_configured  = [bool](& git config --get user.name 2>$null)
    $gitChecks.user_email_configured = [bool](& git config --get user.email 2>$null)
}

# 5. Sibling Workspace Repository Scan (No Nested Repos Check)
$workspaceRepos = @()
if (Test-Path $WorkspaceRoot) {
    $rootHasGit = Test-Path (Join-Path $WorkspaceRoot ".git")
    $children = Get-ChildItem -Path $WorkspaceRoot -Directory -ErrorAction SilentlyContinue
    foreach ($dir in $children) {
        $isGit = Test-Path (Join-Path $dir.FullName ".git")
        $branch = $null
        $commitCount = $null
        $hasOrigin = $false
        if ($isGit -and $tools["git"].installed) {
            $branch = (& git -C $dir.FullName symbolic-ref --short HEAD 2>$null)
            $countRaw = (& git -C $dir.FullName rev-list --count HEAD 2>$null)
            if ($LASTEXITCODE -eq 0 -and $countRaw) {
                $commitCount = [int]$countRaw
            } else {
                $commitCount = 0
            }
            $originUrl = (& git -C $dir.FullName remote get-url origin 2>$null)
            $hasOrigin = [bool]$originUrl
        }
        $workspaceRepos += [ordered]@{
            name         = $dir.Name
            is_git_repo  = $isGit
            branch       = $branch
            commits      = $commitCount
            has_origin   = $hasOrigin
        }
    }
} else {
    $rootHasGit = $false
}

$audit = [ordered]@{
    schema_version    = "0.1.0"
    generated_at_utc  = $timestampUtc
    workspace_root    = $WorkspaceRoot
    root_has_git      = $rootHasGit
    hardware          = $hardware
    ollama            = [ordered]@{
        installed = $ollamaInfo.installed
        version   = $ollamaInfo.version
        models    = $ollamaModels
    }
    tools             = $tools
    git_hygiene       = $gitChecks
    workspace_repos   = $workspaceRepos
}

# Write outputs
New-Item -ItemType Directory -Path $OutputDir -Force | Out-Null
$jsonPath = Join-Path $OutputDir "local-stack-audit.json"
$mdPath   = Join-Path $OutputDir "local-stack-audit.md"

$audit | ConvertTo-Json -Depth 6 | Set-Content -Path $jsonPath -Encoding UTF8

# Render clean Markdown report
$md = [System.Collections.Generic.List[string]]::new()
$md.Add("# Local Stack & Compute Readiness Audit")
$md.Add("")
$md.Add("> **Generated:** $timestampUtc  ")
$md.Add("> **Privacy Tier:** Tier 1 (Local machine facts only; zero secrets/tokens/account IDs)")
$md.Add("")
$md.Add("## 1. Hardware")
$md.Add("")
$md.Add("- **OS:** $($hardware.os)")
$md.Add("- **PowerShell:** $($hardware.ps_version)")
$md.Add("- **CPU:** $(if ($hardware.cpu_name) { "$($hardware.cpu_name) ($($hardware.cpu_cores) cores / $($hardware.cpu_logical) logical)" } else { "<unavailable in sandbox — $($hardware.cpu_logical) logical processors>" })")
$md.Add("- **RAM:** $(if ($hardware.ram_gb) { "$($hardware.ram_gb) GB" } else { "<unavailable in sandbox>" })")
if ($hardware.gpus.Count -gt 0) {
    foreach ($g in $hardware.gpus) {
        $vramLabel = if ($g.Contains("vram_total")) { $g.vram_total } elseif ($g.vram_gb_wmi) { "$($g.vram_gb_wmi) GB (WMI)" } else { "unknown" }
        $md.Add("- **GPU:** $($g.name) — VRAM: $vramLabel ($($g.source))")
    }
} else {
    $md.Add("- **GPU:** <unavailable in sandbox or no GPU detected>")
}
foreach ($n in $hardware.notes) {
    $md.Add("- **Note:** $n")
}
$md.Add("")
$md.Add("## 2. Local Ollama Runtime")
$md.Add("")
$md.Add("- **Installed:** $($ollamaInfo.installed) $(if ($ollamaInfo.version) { "(``$($ollamaInfo.version)``)" })")
if ($ollamaModels.Count -gt 0) {
    $md.Add("")
    $md.Add("| Model | Size | Modified |")
    $md.Add("| :--- | :--- | :--- |")
    foreach ($m in $ollamaModels) {
        $md.Add("| ``$($m.name)`` | $($m.size) | $($m.modified) |")
    }
} else {
    $md.Add("- **Models:** None returned (or Ollama daemon unreachable in current context).")
}
$md.Add("")
$md.Add("## 3. CLI & Dev Tool Readiness")
$md.Add("")
$md.Add("| Tool | Status | Version |")
$md.Add("| :--- | :--- | :--- |")
foreach ($k in $tools.Keys) {
    $t = $tools[$k]
    $status = if ($t.installed) { "Installed" } else { "Missing" }
    $ver = if ($t.version) { $t.version } else { "-" }
    $md.Add("| ``$k`` | $status | $ver |")
}
$md.Add("")
$md.Add("## 4. Windows Git Hygiene")
$md.Add("")
$md.Add("- **Parent workspace ``$WorkspaceRoot`` has ``.git`` (should be False):** $rootHasGit")
$md.Add("- **``core.longpaths`` (should be ``true``):** $(if ($gitChecks.core_longpaths) { $gitChecks.core_longpaths } else { "NOT SET" })")
$md.Add("- **``credential.helper``:** $(if ($gitChecks.credential_helper) { $gitChecks.credential_helper } else { "NOT SET" })")
$md.Add("- **``user.name`` / ``user.email`` configured:** $($gitChecks.user_name_configured) / $($gitChecks.user_email_configured)")
$md.Add("")
$md.Add("## 5. Sibling Repositories in ``$WorkspaceRoot``")
$md.Add("")
$md.Add("| Folder | Git Repo | Branch | Commits | Origin Configured |")
$md.Add("| :--- | :--- | :--- | :--- | :--- |")
foreach ($r in $workspaceRepos) {
    $br = if ($r.branch) { "``$($r.branch)``" } else { "-" }
    $cc = if ($null -ne $r.commits) { $r.commits } else { "-" }
    $md.Add("| ``$($r.name)`` | $($r.is_git_repo) | $br | $cc | $($r.has_origin) |")
}

$md -join "`r`n" | Set-Content -Path $mdPath -Encoding UTF8

Write-Output "Audit complete ($timestampDate):"
Write-Output "  Markdown: $mdPath"
Write-Output "  JSON:     $jsonPath"
