# Windows PowerShell. Son dokuyu tekrar kullanmak icin -DokuHazir.
param(
    [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe',
    [switch]$DokuHazir
)
$ErrorActionPreference = 'Stop'
$kok = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$python = Join-Path (Split-Path $Blender) '5.3\python\bin\python.exe'
$gecici = Join-Path $kok 'build\tmp'
New-Item -ItemType Directory -Path $gecici -Force | Out-Null
$onceki = @{}
$yerel = @{
    TEMP=$gecici
    TMP=$gecici
    BLENDER_USER_CONFIG=(Join-Path $gecici 'config')
    BLENDER_USER_CACHE=(Join-Path $gecici 'cache')
    PYTHONDONTWRITEBYTECODE='1'
    PYTHONUTF8='1'
}
function Invoke-AykBlender([string]$Betik) {
    & $Blender --background --factory-startup --gpu-backend opengl build/animasyon/karakter.blend --python-exit-code 1 --python (Join-Path $PSScriptRoot $Betik)
    if ($LASTEXITCODE -ne 0) {throw $Betik}
}
Push-Location -LiteralPath $kok
try {
    foreach ($key in $yerel.Keys) {
        $onceki[$key] = [Environment]::GetEnvironmentVariable($key)
        [Environment]::SetEnvironmentVariable($key,$yerel[$key])
    }
    if (-not $DokuHazir) {
        Invoke-AykBlender 'yuzey_disa.py'
        & $python (Join-Path $PSScriptRoot 'anatomi.py') 4096
        if ($LASTEXITCODE -ne 0) {throw 'anatomi.py'}
    }
    Invoke-AykBlender 'sema_malzeme.py'
    if (-not $env:ACILAR) {
        & (Join-Path $PSScriptRoot 'karsilastir.ps1') -Blender $Blender
        if ($env:KAYDET -ne '0') {
            & $Blender --background --factory-startup --gpu-backend opengl build/animasyon/sema/ayk.blend --python-exit-code 1 --python (Join-Path $PSScriptRoot 'omuz_test.py')
            if ($LASTEXITCODE -ne 0) {throw 'omuz_test.py'}
        }
    }
} finally {
    foreach ($key in $onceki.Keys) {
        [Environment]::SetEnvironmentVariable($key,$onceki[$key])
    }
    Pop-Location
}
