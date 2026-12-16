$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$kok=(Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$gecici=Join-Path $kok 'build\tmp'
$panel=[Drawing.Bitmap]::new(1836,3120)
$g=[Drawing.Graphics]::FromImage($panel)
$g.Clear([Drawing.Color]::FromArgb(15,19,24))
$g.InterpolationMode='HighQualityBicubic'
$g.PixelOffsetMode='HighQuality'
$g.TextRenderingHint='AntiAliasGridFit'
$baslik=[Drawing.Font]::new('Segoe UI',23,[Drawing.FontStyle]::Bold)
$alt=[Drawing.Font]::new('Segoe UI',18,[Drawing.FontStyle]::Regular)
$beyaz=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(232,237,240))
$renk=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(61,218,202))
function Add-PanelView([string]$name,[int]$col,[int]$row,[double]$cx,[double]$top,[double]$height) {
    $a=[Drawing.Bitmap]::new((Join-Path $kok $name))
    $x=12+$col*608
    $y=96+$row*1010
    $k=$height/926
    $g.FillRectangle([Drawing.Brushes]::Black,$x,$y,596,982)
    $src=[Drawing.RectangleF]::new(($cx-298*$k),($top-28*$k),(596*$k),(982*$k))
    $dst=[Drawing.RectangleF]::new($x,$y,596,982)
    $g.DrawImage($a,$dst,$src,[Drawing.GraphicsUnit]::Pixel)
    $a.Dispose()
}
try {
    $i=0
    foreach ($ad in 'on','yan','arka') {
        $side=($ad -eq 'yan')
        $c=400
        $h=600
        if ($side) {$c=352; $h=552}
        Add-PanelView "build/tmp/orto_$ad.png" 0 $i $c 71 1858
        Add-PanelView "build/bes/glb_$ad.png" 1 $i $h 71 1858
        Add-PanelView "referans/heykel/apose_$ad.jpg" 2 $i 880 95 2176
        $g.DrawString(@('ÖN','YAN','ARKA')[$i],$alt,$renk,30,(112+1010*$i))
        $i++
    }
    foreach ($i in 0,1,2) {
        $title=@('AYK+   /   05','TRELLIS   /   heykel_v2','Gemini   /   A duruşu')[$i]
        $g.DrawString($title,$baslik,$beyaz,(30+608*$i),29)
    }
    $panel.Save((Join-Path $kok 'sonuc/heykel_karsilastirma.png'),[Drawing.Imaging.ImageFormat]::Png)
} finally {
    $g.Dispose();$panel.Dispose();$baslik.Dispose();$alt.Dispose();$beyaz.Dispose();$renk.Dispose()
}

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

