# Windows 10/11 x64, PowerShell 5.1+; run at repository root.
$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path (Join-Path $PSScriptRoot '..'))
if (-not [Environment]::Is64BitOperatingSystem) { throw 'OrbitWatch requires Windows x64.' }
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) { throw 'Install Node.js 20+ (npm) before building.' }
if (-not (Test-Path '.venv/Scripts/python.exe')) {
  if (Get-Command py -ErrorAction SilentlyContinue) {
    py -3.12 -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Install Python 3.12 x64.' }
  } else {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Python x64 venv creation failed.' }
  }
}
$python = (Resolve-Path '.venv/Scripts/python.exe').Path
& $python -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw 'pip update failed' }
& $python -m pip install -r requirements-build.txt
if ($LASTEXITCODE -ne 0) { throw 'pip dependencies failed' }
Push-Location frontend
try {
  npm install --no-audit --no-fund
  if ($LASTEXITCODE -ne 0) { throw 'npm install failed' }
  npm run check
  if ($LASTEXITCODE -ne 0) { throw 'JavaScript syntax check failed' }
  npm run build
  if ($LASTEXITCODE -ne 0) { throw 'Vite build failed' }
} finally { Pop-Location }
& $python -m pytest -q
if ($LASTEXITCODE -ne 0) { throw 'Tests failed' }
& $python -m PyInstaller --noconfirm --clean --windowed --onefile `
  --name OrbitWatchDesktop --icon assets/orbitwatch.ico --paths . `
  --add-data 'ui-dist;ui-dist' --add-data 'assets;assets' native/app.py
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller failed' }
Write-Host 'Executable created: dist/OrbitWatchDesktop.exe' -ForegroundColor Green
