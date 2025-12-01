# Start backend and frontend together with logs
# Usage: Run this script from PowerShell

$root = Split-Path -Parent $MyInvocation.MyCommand.Definition

# Backend
$backendDir = Join-Path $root 'backend'
$backendPython = Join-Path $backendDir 'venv\Scripts\python.exe'
$backendLog = Join-Path $backendDir 'backend.log'
if (Test-Path $backendPython) {
  Write-Host "Starting backend with virtualenv python: $backendPython"
  Start-Process -FilePath $backendPython -ArgumentList 'run_app.py' -WorkingDirectory $backendDir -WindowStyle Hidden
  Write-Host "Backend launched (logs --> $backendLog)"
} else {
  Write-Host "No venv python found at $backendPython. You may need to create a venv first." -ForegroundColor Yellow
}

# Frontend
$frontendDir = Join-Path $root 'frontend'
$frontendLog = Join-Path $frontendDir 'frontend.log'
Write-Host "Starting frontend (npm start) in: $frontendDir"
Start-Process -FilePath 'npm' -ArgumentList 'start' -WorkingDirectory $frontendDir -WindowStyle Hidden
Write-Host "Frontend launched (logs --> $frontendLog)"
