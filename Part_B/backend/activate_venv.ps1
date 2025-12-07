# PowerShell script to activate virtual environment
# This bypasses execution policy issues

$venvPath = Join-Path $PSScriptRoot "venv"
$activateScript = Join-Path $venvPath "Scripts\Activate.ps1"

if (Test-Path $activateScript) {
    & $activateScript
    Write-Host "Virtual environment activated!" -ForegroundColor Green
    Write-Host "Python location: $(Get-Command python).Source" -ForegroundColor Cyan
} else {
    Write-Host "Virtual environment not found. Run: python -m venv venv" -ForegroundColor Red
}






















