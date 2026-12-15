# Karsilastirma panosu. Her siluet kendi tepe ve taban sinirina gore olceklenir.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$kok = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$pano = [System.Drawing.Bitmap]::new(1920,900)
$g = [System.Drawing.Graphics]::FromImage($pano)
$g.Clear([System.Drawing.Color]::Black)
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
function Add-AykGorunum([string]$dosya,[int]$merkez,[int]$yari,[int]$sira) {
    $b=[System.Drawing.Bitmap]::new((Join-Path $kok $dosya))
    try {
        $ust=$b.Height
        $alt=-1
        # Orta bolumdeki bas ve ayaklar, turkuaz halenin disinda kalir.
        for ($x=$merkez-$yari; $x -lt $merkez+$yari; $x+=3) {
            for ($y=0; $y -lt $ust; $y++) {
                if ($b.GetPixel($x,$y).R -gt 38) { $ust=$y; break }
            }
            for ($y=$b.Height-1; $y -gt $alt; $y--) {
                if ($b.GetPixel($x,$y).R -gt 38) { $alt=$y; break }
            }
        }
        if ($alt -le $ust) {throw $dosya}
        $k=860.0/($alt-$ust+1)
        $hedef=[System.Drawing.RectangleF]::new(384*$sira+192-$yari*$k,20-2*$k,2*$yari*$k,860+4*$k)
        $kaynak=[System.Drawing.RectangleF]::new($merkez-$yari,$ust-2,2*$yari,$alt-$ust+5)
        $g.DrawImage($b,$hedef,$kaynak,[System.Drawing.GraphicsUnit]::Pixel)
        Write-Output "$dosya $merkez ($ust - $alt)"
    } finally {$b.Dispose()}
}
try {
    Add-AykGorunum 'referans/sema_renkli_tam.png' 480 435 0
    Add-AykGorunum 'sonuc/on.png' 360 128 1
    Add-AykGorunum 'referans/sema_renkli_tam.png' 1354 435 2
    Add-AykGorunum 'sonuc/arka.png' 360 128 3
    Add-AykGorunum 'sonuc/yan.png' 345 120 4
    $pano.Save((Join-Path $kok 'sonuc/karsilastirma.png'),[System.Drawing.Imaging.ImageFormat]::Png)
} finally {
    $g.Dispose()
    $pano.Dispose()
}
