param([string]$PythonExe = "python")
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
& $PythonExe -c "import sys; assert (3,11) <= sys.version_info[:2] <= (3,13), 'Use Python 3.11, 3.12 or 3.13'"
if ($LASTEXITCODE -ne 0) { throw 'Unsupported Python interpreter' }
if (-not (Test-Path -LiteralPath '.venv/Scripts/python.exe')) {
    & $PythonExe -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Could not create virtual environment' }
}
& '.venv/Scripts/python.exe' -m pip install -c constraints-tested.txt -r requirements.txt -r requirements-dev.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed' }
& '.venv/Scripts/python.exe' -m pytest -q
if ($LASTEXITCODE -ne 0) { throw 'Verification failed' }
Write-Output 'Dependencies and tests are ready. Follow README for dataset/model setup, then run ./run.ps1.'
