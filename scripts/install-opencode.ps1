# Installa SpecCheck (skill, comandi, tool e plugin) in un progetto OpenCode
# oppure nella configurazione globale. Uso:
#   .\scripts\install-opencode.ps1 [-Target <cartella>] [-Global] [-Venv] [-Init] [-Uninstall]
param(
    [string]$Target = (Get-Location).Path,
    [switch]$Global,
    [switch]$Venv,
    [switch]$Init,
    [switch]$Uninstall
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Components = @("skills", "commands", "tools", "plugins")

if ($Global) {
    $OpenCodeRoot = Join-Path $HOME ".config\opencode"
} else {
    if (-not (Test-Path $Target -PathType Container)) { throw "Cartella di progetto inesistente: $Target" }
    $Target = (Resolve-Path $Target).Path
    $OpenCodeRoot = Join-Path $Target ".opencode"
}

if ($Uninstall) {
    foreach ($dir in $Components) {
        $src = Join-Path $RepoRoot $dir
        if (-not (Test-Path $src)) { continue }
        Get-ChildItem $src | ForEach-Object {
            $installed = Join-Path (Join-Path $OpenCodeRoot $dir) $_.Name
            if (Test-Path $installed) { Remove-Item $installed -Recurse -Force }
        }
    }
    $pointer = Join-Path $OpenCodeRoot "speccheck.json"
    if (Test-Path $pointer) { Remove-Item $pointer -Force }
    Write-Host "SpecCheck rimosso da $OpenCodeRoot"
    exit 0
}

# 1. Interprete Python (>= 3.10)
$VenvPython = Join-Path $RepoRoot ".venv\Scripts\python.exe"
if (Test-Path $VenvPython) { $Python = $VenvPython }
elseif (Get-Command python -ErrorAction SilentlyContinue) { $Python = "python" }
elseif (Get-Command py -ErrorAction SilentlyContinue) { $Python = "py" }
else { throw "Python 3.10+ non trovato: installarlo prima di SpecCheck." }
& $Python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"
if ($LASTEXITCODE -ne 0) { throw "Serve Python 3.10 o superiore." }

# 2. Dipendenze Python
if ($Venv) {
    if (-not (Test-Path $VenvPython)) { & $Python -m venv (Join-Path $RepoRoot ".venv") }
    $Python = $VenvPython
    & $Python -m pip install --quiet --upgrade pip
    & $Python -m pip install --quiet -r (Join-Path $RepoRoot "prototype\requirements.txt")
} else {
    & $Python -c "import jsonschema" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "Il pacchetto 'jsonschema' non è installato: rieseguire con -Venv oppure installare prototype\requirements.txt"
    }
}

# 3. Copia dei componenti OpenCode
foreach ($dir in $Components) {
    $srcPath = Join-Path $RepoRoot $dir
    $dstPath = Join-Path $OpenCodeRoot $dir
    if (Test-Path $srcPath) {
        New-Item -ItemType Directory -Force -Path $dstPath | Out-Null
        Copy-Item -Path (Join-Path $srcPath "*") -Destination $dstPath -Recurse -Force
    }
}

# 4. Puntatore al sidecar (evita di dover impostare SPECCHECK_ROOT)
$env:PYTHONPATH = Join-Path $RepoRoot "prototype"
$Version = & $Python -m speccheck.cli version 2>$null
if (-not $Version) { $Version = "{}" }
$Pointer = [ordered]@{ root = $RepoRoot; python = $Python; sidecar = ($Version | ConvertFrom-Json) }
$Pointer | ConvertTo-Json -Depth 5 | Set-Content (Join-Path $OpenCodeRoot "speccheck.json") -Encoding utf8

Write-Host "SpecCheck installato in $OpenCodeRoot"
Write-Host "Sidecar: $Version"

# 5. Inizializzazione opzionale del progetto
if ($Init -and -not $Global) {
    Push-Location $Target
    try { & $Python -m speccheck.cli init } finally { Pop-Location }
}
Write-Host "Avviare OpenCode nel progetto ed eseguire /speccheck-init oppure /speccheck-uc-req."
