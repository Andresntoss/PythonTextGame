param([string]$Destino = (Join-Path (Split-Path -Parent $PSScriptRoot) "Valdorna-V6-executavel"))

$ErrorActionPreference = "Stop"
$Saida = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Destino)
Push-Location $PSScriptRoot
try {
    $Argumentos = @(
        "--noconfirm", "--windowed", "--onedir", "--name", "Valdorna",
        "--workpath", (Join-Path $Saida "build"),
        "--distpath", (Join-Path $Saida "dist"),
        "--specpath", $Saida,
        "--add-data", ((Join-Path $PSScriptRoot "assets") + ":assets"),
        (Join-Path $PSScriptRoot "RPG.py")
    )
    python -m PyInstaller @Argumentos
    if ($LASTEXITCODE -ne 0) { throw "O PyInstaller não concluiu o empacotamento." }
} finally {
    Pop-Location
}
