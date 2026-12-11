param([string]$Destino = (Join-Path (Split-Path -Parent $PSScriptRoot) "RPG-v4-executavel"))

$ErrorActionPreference = "Stop"
$Saida = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Destino)
Push-Location $PSScriptRoot
try {
    $Argumentos = @(
        "--noconfirm", "--windowed", "--onedir", "--name", "RPGDeTexto",
        "--workpath", (Join-Path $Saida "build"),
        "--distpath", (Join-Path $Saida "dist"),
        "--specpath", $Saida,
        "--add-data", "sons:sons", "--add-data", "arte_dado:arte_dado",
        "--add-data", "retratos:retratos", "RPG.py"
    )
    python -m PyInstaller @Argumentos
    if ($LASTEXITCODE -ne 0) { throw "O PyInstaller não concluiu o empacotamento." }
} finally {
    Pop-Location
}
