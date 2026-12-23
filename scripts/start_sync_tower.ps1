param(
    [int]$BackendPort = 8787,
    [int]$FrontendPort = 5173,
    [switch]$NoBrowser,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$BackendDir = Join-Path $RepoRoot "apps\visualizer\backend"
$FrontendDir = Join-Path $RepoRoot "apps\visualizer\frontend"
$Url = "http://127.0.0.1:$FrontendPort"

function Test-PortListening {
    param([int]$Port)
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $iar = $client.BeginConnect("127.0.0.1", $Port, $null, $null)
        $ok = $iar.AsyncWaitHandle.WaitOne(200, $false)
        if ($ok -and $client.Connected) {
            $client.EndConnect($iar)
            return $true
        }
        return $false
    } catch {
        return $false
    } finally {
        $client.Close()
    }
}

function Resolve-UvicornPython {
    foreach ($candidate in @(
        @{ Exe = "python"; Args = @("-B") },
        @{ Exe = "py"; Args = @("-3", "-B") }
    )) {
        if (Get-Command $candidate.Exe -ErrorAction SilentlyContinue) {
            & $candidate.Exe @($candidate.Args + @("-c", "import uvicorn, fastapi")) 2>$null
            if ($LASTEXITCODE -eq 0) {
                return ($candidate.Exe + " " + ($candidate.Args -join " "))
            }
        }
    }
    throw "No Python interpreter with 'uvicorn' and 'fastapi' found on PATH (checked 'python' and 'py -3')."
}

$PythonCmd = Resolve-UvicornPython
$BackendCmd = "$PythonCmd -m uvicorn app.main:app --host 127.0.0.1 --port $BackendPort"
$FrontendCmd = "npm --prefix `"$FrontendDir`" run dev -- --host 127.0.0.1 --port $FrontendPort"

if ($DryRun) {
    Write-Host "[DRY-RUN] MOVE 2.1 Sync-Tower Launcher"
    Write-Host "  RepoRoot : $RepoRoot"
    Write-Host "  Backend  : $BackendCmd (cwd: $BackendDir)"
    Write-Host "  Frontend : $FrontendCmd"
    Write-Host "  URL      : $Url"
    exit 0
}

if (-not (Test-PortListening -Port $BackendPort)) {
    Write-Host "Starting MOVE 2.1 Sync-Tower backend on 127.0.0.1:$BackendPort..."
    Start-Process -FilePath "powershell.exe" `
        -ArgumentList "-NoExit", "-Command", "Set-Location '$BackendDir'; `$env:MOVE_ROOT='$RepoRoot'; $BackendCmd" | Out-Null
} else {
    Write-Host "Backend already listening on 127.0.0.1:$BackendPort."
}

if (-not (Test-PortListening -Port $FrontendPort)) {
    Write-Host "Starting MOVE 2.1 Sync-Tower frontend on 127.0.0.1:$FrontendPort..."
    Start-Process -FilePath "powershell.exe" `
        -ArgumentList "-NoExit", "-Command", "Set-Location '$RepoRoot'; $FrontendCmd" | Out-Null
} else {
    Write-Host "Frontend already listening on 127.0.0.1:$FrontendPort."
}

Write-Host "MOVE 2.1 Sync-Tower ready at $Url"
if (-not $NoBrowser) {
    Start-Process $Url | Out-Null
}
