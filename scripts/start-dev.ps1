$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$backendDir = Join-Path $root "backend"
$frontendDir = Join-Path $root "frontend"
$python = "C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"

function Test-HttpOk {
  param([string] $Url)

  try {
    $response = Invoke-WebRequest -UseBasicParsing -Uri $Url -TimeoutSec 2
    return $response.StatusCode -ge 200 -and $response.StatusCode -lt 500
  } catch {
    return $false
  }
}

function Wait-ForHttp {
  param(
    [string] $Url,
    [int] $Attempts = 40
  )

  for ($i = 0; $i -lt $Attempts; $i++) {
    if (Test-HttpOk -Url $Url) {
      return
    }
    Start-Sleep -Milliseconds 500
  }

  throw "Service did not become ready: $Url"
}

$backendJob = $null
$startedBackend = $false

try {
  if (Test-HttpOk -Url "http://127.0.0.1:8000/health") {
    Write-Host "Backend already running: http://127.0.0.1:8000"
  } else {
    Write-Host "Starting backend: http://127.0.0.1:8000"
    $backendJob = Start-Job -Name "ai-mainline-backend" -ScriptBlock {
      param($BackendDir, $Python)
      Set-Location $BackendDir
      & $Python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
    } -ArgumentList $backendDir, $python
    $startedBackend = $true
    Wait-ForHttp -Url "http://127.0.0.1:8000/health"
  }

  Write-Host "Frontend starting: http://127.0.0.1:3000"
  Write-Host "Keep this window open. Press Ctrl+C to stop."
  Set-Location $frontendDir
  & npm.cmd run dev
} finally {
  if ($startedBackend -and $backendJob -ne $null) {
    Write-Host "Stopping backend..."
    Stop-Job -Job $backendJob -ErrorAction SilentlyContinue
    Remove-Job -Job $backendJob -Force -ErrorAction SilentlyContinue
  }
}
