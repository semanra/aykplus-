param(
    [ValidateSet('Hepsi','Taban','Prova','Video','Kontrol')][string]$Adim='Hepsi',
    [string]$Blender='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
)
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$py=Join-Path (Split-Path $Blender) '5.3\python\bin\python.exe'
$envs=@{
    TEMP="$root\build\tmp"
    TMP="$root\build\tmp"
    BLENDER_USER_CACHE="$root\build\tmp\cache"
    BLENDER_USER_CONFIG="$root\build\tmp\config"
    PYTHONUTF8='1'
    OPENBLAS_NUM_THREADS='2'
    PYTHONDONTWRITEBYTECODE='1'
    HAZIR='1'
    TUR='bes'
}
function Invoke-Figur([string]$Sahne,[string]$Betik) {
    $params=@('--background','--factory-startup','--gpu-backend','opengl')
    if ($Sahne) {$params+=$Sahne}
    & $Blender @params --python-exit-code 1 --python $Betik
    if ($LASTEXITCODE -ne 0) {throw $Betik}
}
$eski=@{}
Push-Location $root
try {
    foreach ($k in $envs.Keys) {
        $eski[$k]=[Environment]::GetEnvironmentVariable($k)
        [Environment]::SetEnvironmentVariable($k,$envs[$k])
    }
    foreach ($d in 'build/bes','build/tmp','sonuc') {New-Item -ItemType Directory -Force -Path $d | Out-Null}
    if ($Adim -in 'Hepsi','Taban') {
        Invoke-Figur 'build/animasyon/sema/ayk.blend' 'scripts/bes/kaynak.py'
        Invoke-Figur 'build/animasyon/sema/ayk.blend' 'scripts/bes/hacim.py'
        & $py scripts/bes/doku.py
        if ($LASTEXITCODE -ne 0) {throw 'doku.py'}
    }
    if ($Adim -in 'Hepsi','Prova') {
        Invoke-Figur 'build/bes/taban.blend' 'scripts/bes/prova.py'
        & "$PSScriptRoot\pano.ps1"
        & "$root\scripts\animasyon\kontak.ps1" -Tur deneme
    }
    if ($Adim -in 'Hepsi','Video') {
        Invoke-Figur 'build/bes/taban.blend' 'scripts/bes/teslim.py'
        & "$PSScriptRoot\pano.ps1"
        & "$root\scripts\animasyon\kontak.ps1" -Tur bes -Boy 480
        Invoke-Figur '' 'scripts/bes/filmler.py'
    }
    if ($Adim -in 'Hepsi','Kontrol') {
        Invoke-Figur 'build/animasyon/bes/squat.blend' 'scripts/bes/kontrol84.py'
    }
} finally {
    foreach ($k in $eski.Keys) {[Environment]::SetEnvironmentVariable($k,$eski[$k])}
    Pop-Location
}
