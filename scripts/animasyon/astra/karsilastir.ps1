param([string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
$ErrorActionPreference='Stop'
$kok=(Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$gecici=Join-Path $kok 'build\tmp'
$env:TEMP=$gecici
$env:TMP=$gecici
$env:PYTHONDONTWRITEBYTECODE='1'
$env:BLENDER_USER_CONFIG=Join-Path $gecici 'config'
$env:BLENDER_USER_CACHE=Join-Path $gecici 'cache'
& $Blender --background --factory-startup --python-exit-code 1 --python (Join-Path $PSScriptRoot 'olcum.py')
if ($LASTEXITCODE -ne 0) {throw 'olcum.py'}
Add-Type -AssemblyName System.Drawing
$pano=[System.Drawing.Bitmap]::new(3160,1540)
$g=[System.Drawing.Graphics]::FromImage($pano)
$g.Clear([System.Drawing.Color]::Black)
$g.InterpolationMode=[System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$g.PixelOffsetMode=[System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
function Add-AykGorunum([string]$ad,[double]$merkez,[double]$ust,[double]$boy,[int]$x,[int]$en) {
    $im=[System.Drawing.Bitmap]::new((Join-Path $kok $ad))
    try {
        $w=$en*$boy/1480
        $hedef=[System.Drawing.RectangleF]::new($x,26,$en,1488)
        $kaynak=[System.Drawing.RectangleF]::new(($merkez-$w/2),($ust-$boy*4/1480),$w,($boy*1488/1480))
        $g.DrawImage($im,$hedef,$kaynak,[System.Drawing.GraphicsUnit]::Pixel)
    } finally {$im.Dispose()}
}
try {
    Add-AykGorunum 'referans/anatomy.jpg' 196.67 18 983 0 580
    Add-AykGorunum 'build/tmp/orto_on.png' 400 71 1858 580 580
    Add-AykGorunum 'referans/anatomy.jpg' 573 18 983 1160 580
    Add-AykGorunum 'build/tmp/orto_arka.png' 400 71 1858 1740 580
    Add-AykGorunum 'referans/anatomy_yan.png' 881.6 49 2260 2320 420
    Add-AykGorunum 'build/tmp/orto_yan.png' 352 71 1858 2740 420
    $pano.Save((Join-Path $kok 'sonuc/karsilastirma.png'),[System.Drawing.Imaging.ImageFormat]::Png)
} finally {$g.Dispose();$pano.Dispose()}
# Fark haritasinin aciklamasi
$im=[System.Drawing.Bitmap]::new((Join-Path $gecici 'fark.png'))
$g=[System.Drawing.Graphics]::FromImage($im)
$font=[System.Drawing.Font]::new('Segoe UI',24,[System.Drawing.FontStyle]::Bold)
$g.TextRenderingHint='AntiAliasGridFit'
function Add-AykMetin([string]$metin,[int]$x,[int]$y,[string]$renk) {
    $firca=[System.Drawing.SolidBrush]::new([System.Drawing.ColorTranslator]::FromHtml($renk))
    $g.DrawString($metin,$font,$firca,($x-$g.MeasureString($metin,$font).Width/2),$y)
    $firca.Dispose()
}
try {
    $baslik=Get-Content (Join-Path $gecici 'iou.txt') -Encoding UTF8
    Add-AykMetin $baslik[0] 380 15 '#E2E8EF'
    Add-AykMetin $baslik[1] 1140 15 '#E2E8EF'
    Add-AykMetin $baslik[2] 1790 15 '#E2E8EF'
    Add-AykMetin 'Ortak alan' 415 1952 '#ABB7CA'
    Add-AykMetin ('Yaln'+[char]305+'z '+[char]231+'izim') 1030 1952 '#FF8056'
    Add-AykMetin ('Yaln'+[char]305+'z model') 1645 1952 '#23EBDA'
    $im.Save((Join-Path $kok 'sonuc/silu_karsilastirma.png'),[System.Drawing.Imaging.ImageFormat]::Png)
} finally {$g.Dispose();$font.Dispose();$im.Dispose()}
