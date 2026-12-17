# Esegue il sidecar SpecCheck mantenendo la cartella corrente (il progetto analizzato).
param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$CliArgs
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$PrototypeDir = Join-Path $RepoRoot "prototype"

$VenvPython = Join-Path $RepoRoot ".venv\Scripts\python.exe"
if (Test-Path $VenvPython) {
    $Python = $VenvPython
} else {
    $Python = "python"
}

$env:PYTHONPATH = $PrototypeDir
$env:PYTHONIOENCODING = "utf-8"
& $Python -m speccheck.cli @CliArgs
exit $LASTEXITCODE
