# PowerShell script to install requirements
# This uses the venv Python directly without needing to activate

$venvPython = Join-Path $PSScriptRoot "venv\Scripts\python.exe"
$requirements = Join-Path $PSScriptRoot "requirements.txt"

if (Test-Path $venvPython) {
    Write-Host "Installing requirements..." -ForegroundColor Yellow
    & $venvPython -m pip install --upgrade pip
    & $venvPython -m pip install -r $requirements
    Write-Host "Requirements installed!" -ForegroundColor Green
} else {
    Write-Host "Virtual environment not found. Creating..." -ForegroundColor Yellow
    python -m venv venv
    $venvPython = Join-Path $PSScriptRoot "venv\Scripts\python.exe"
    & $venvPython -m pip install --upgrade pip
    & $venvPython -m pip install -r $requirements
    Write-Host "Virtual environment created and requirements installed!" -ForegroundColor Green
}






















