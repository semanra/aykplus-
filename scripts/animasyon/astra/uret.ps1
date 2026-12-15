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
    OPENBLAS_NUM_THREADS='2'
    HAREKET='final'
    BOY='720'
    ORNEK='40'
    PYTHONWARNINGS='ignore::DeprecationWarning'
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
        & $python (Join-Path $PSScriptRoot 'anatomi.py') 3072
        if ($LASTEXITCODE -ne 0) {throw 'anatomi.py'}
    }
    Invoke-AykBlender 'sema_malzeme.py'
    & $Blender --background --factory-startup --python-exit-code 1 --python (Join-Path $PSScriptRoot 'video.py')
    if ($LASTEXITCODE -ne 0) {throw 'video.py'}
    & $Blender --background --factory-startup --python-exit-code 1 --python (Join-Path $PSScriptRoot 'dogrula.py')
    if ($LASTEXITCODE -ne 0) {throw 'dogrula.py'}
    & (Join-Path $PSScriptRoot 'kontak.ps1')
    & (Join-Path $PSScriptRoot 'hedef.ps1')
    & (Join-Path $PSScriptRoot 'karsilastir.ps1') -Blender $Blender
    & $Blender --background --factory-startup build/animasyon/final/squat.blend --python-exit-code 1 --python (Join-Path $PSScriptRoot 'kontrol.py')
    if ($LASTEXITCODE -ne 0) {throw 'kontrol.py'}
} finally {
    foreach ($key in $onceki.Keys) {
        [Environment]::SetEnvironmentVariable($key,$onceki[$key])
    }
    Pop-Location
}