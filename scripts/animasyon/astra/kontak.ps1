param([string]$Tur='final',[int]$Boy=400,[string]$Aci='')
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$kok=(Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$D=Join-Path $kok "build/animasyon/$Tur"
foreach($ad in 'capraz','yan'){
    if ($Aci -and $ad -ne $Aci){continue}
    $pano=[Drawing.Bitmap]::new(($Boy*4),($Boy*3))
    $g=[Drawing.Graphics]::FromImage($pano)
    $g.Clear([Drawing.Color]::Black)
    $g.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.PixelOffsetMode=[Drawing.Drawing2D.PixelOffsetMode]::HighQuality
    $font=[Drawing.Font]::new('Consolas',[single]($Boy*.034),[Drawing.FontStyle]::Regular)
    $brush=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(147,167,174))
    $j=0
    foreach($f in 0,11,18,25,32,39,46,54,60,66,72,83){
        $img=[Drawing.Bitmap]::new((Join-Path $D ('{0}_{1:D4}.png' -f $ad,$f)))
        $x=($j%4)*$Boy
        $y=[int][math]::Floor($j/4)*$Boy
        $g.DrawImage($img,$x,$y,$Boy,$Boy)
        $g.DrawString(('{0:D2}' -f $f),$font,$brush,($x+9),($y+8))
        $img.Dispose()
        $j++
    }
    $pano.Save((Join-Path $D "kontak_$ad.png"),[Drawing.Imaging.ImageFormat]::Png)
    Copy-Item -LiteralPath (Join-Path $D "kontak_$ad.png") -Destination (Join-Path $kok 'sonuc') -Force
    $brush.Dispose();$font.Dispose();$g.Dispose();$pano.Dispose()
}