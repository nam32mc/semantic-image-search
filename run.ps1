param(
    [string]$PythonExe = (Join-Path $PSScriptRoot '.venv/Scripts/python.exe'),
    [int]$Port = 8108
)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (-not $PSBoundParameters.ContainsKey('PythonExe') -and !(Test-Path -LiteralPath $PythonExe)) {
    $PythonExe = Join-Path $env:LOCALAPPDATA 'CV_AI_E/venv/Scripts/python.exe'
}
if (-not (Test-Path -LiteralPath $PythonExe)) { throw 'Run setup.ps1 first or pass -PythonExe with an existing interpreter path.' }
& $PythonExe -m uvicorn app.main:app --host 127.0.0.1 --port $Port
if ($LASTEXITCODE -ne 0) { throw 'Server exited with an error; inspect the message above.' }
