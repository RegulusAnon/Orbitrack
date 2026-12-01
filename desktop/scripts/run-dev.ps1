$ErrorActionPreference='Stop'
Set-Location (Resolve-Path (Join-Path $PSScriptRoot '..'))
if (!(Test-Path 'ui-dist/index.html')) {
  Push-Location frontend
  npm install --no-audit --no-fund
  if ($LASTEXITCODE -ne 0) { throw 'npm install failed' }
  npm run build
  if ($LASTEXITCODE -ne 0) { throw 'npm build failed' }
  Pop-Location
}
if (!(Test-Path '.venv/Scripts/python.exe')) { py -3.12 -m venv .venv }
& .venv/Scripts/python.exe -m pip install -r requirements-build.txt
& .venv/Scripts/python.exe -m native.app
