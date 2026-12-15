param([string]$Tur='final')
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$kok=(Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$D=Join-Path $kok "build/animasyon/$Tur"
$pano=[Drawing.Bitmap]::new(1980,840)
$g=[Drawing.Graphics]::FromImage($pano)
$g.Clear([Drawing.Color]::Black)
$g.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$g.PixelOffsetMode=[Drawing.Drawing2D.PixelOffsetMode]::HighQuality
$font=[Drawing.Font]::new('Segoe UI',[single]14,[Drawing.FontStyle]::Regular)
$brush=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(201,213,220))
$hedef=[Drawing.Bitmap]::new((Join-Path $kok 'referans/HEDEF_gemini_anatomy_kareler.png'))
foreach($j in 0,1){
    $f=if($j){'0046'}else{'0000'}
    $x=$j*910
    $w=if($j){535}else{455}
    $img=[Drawing.Bitmap]::new((Join-Path $D "capraz_$f.png"))
    $q=[single]($img.Width/814.0)
    $g.DrawImage($hedef,[Drawing.Rectangle]::new($x,45,$w,720),[Drawing.Rectangle]::new((280+$j*560-$w/2),0,$w,720),[Drawing.GraphicsUnit]::Pixel)
    $g.DrawImage($img,[Drawing.RectangleF]::new(($x+$w),0,$w,814),[Drawing.RectangleF]::new(((407-$w/2)*$q),0,($w*$q),$img.Width),[Drawing.GraphicsUnit]::Pixel)
    $g.DrawString('Gemini Veo',$font,$brush,($x+26),786)
    $g.DrawString("AYK+   /   $f",$font,$brush,($x+$w+26),786)
    $img.Dispose()
}
$pano.Save((Join-Path $D 'hedef.png'),[Drawing.Imaging.ImageFormat]::Png)
if($Tur -eq 'final'){ Copy-Item -LiteralPath (Join-Path $D 'hedef.png') -Destination (Join-Path $kok 'sonuc/hedef_karsilastirma.png') -Force }
$hedef.Dispose();$brush.Dispose();$font.Dispose();$g.Dispose();$pano.Dispose()