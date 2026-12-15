param(
    [string]$Target = (Get-Location).Path,
    [switch]$Global
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

if ($Global) {
    $OpenCodeRoot = Join-Path $HOME ".config\opencode"
} else {
    $OpenCodeRoot = Join-Path $Target ".opencode"
}

$Mappings = @(
    @{ Src = "skills"; Dst = "skills" },
    @{ Src = "commands"; Dst = "commands" },
    @{ Src = "tools"; Dst = "tools" },
    @{ Src = "plugins"; Dst = "plugins" }
)

foreach ($map in $Mappings) {
    $srcPath = Join-Path $RepoRoot $map.Src
    $dstPath = Join-Path $OpenCodeRoot $map.Dst
    if (Test-Path $srcPath) {
        New-Item -ItemType Directory -Force -Path $dstPath | Out-Null
        Copy-Item -Path (Join-Path $srcPath "*") -Destination $dstPath -Recurse -Force
    }
}

Write-Host "SpecCheck installato in $OpenCodeRoot"
Write-Host "Imposta SPECCHECK_ROOT=$RepoRoot se il progetto di destinazione e' esterno a questo repository."
