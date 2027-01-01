# Start EnergiSense API + static dashboard (Windows PowerShell).
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
$VenvPy = Join-Path $Root '.venv\Scripts\python.exe'

if (-not (Test-Path $VenvPy)) {
  Write-Host "Virtualenv missing. Create it first:"
  Write-Host "  python -m venv .venv"
  Write-Host "  .\.venv\Scripts\python.exe -m pip install -r requirements.txt"
  exit 1
}

Write-Host "Starting EnergiSense (single-service) on http://127.0.0.1:8000 ..."
& $VenvPy -m uvicorn app.backend.main:app --app-dir $Root --host 127.0.0.1 --port 8000
