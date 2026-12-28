$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$width = 1400
$height = 1000
$scales = @(1.27, 1.10, 0.91, 0.97, 1.05)
$bottoms = @(900, 855, 900, 955, 970)
$encoder = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg'
$parameters = New-Object System.Drawing.Imaging.EncoderParameters 1
$parameters.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality),([long]94)
for ($i = 0; $i -lt 5; $i++) {
  $source = [System.Drawing.Image]::FromFile((Join-Path $PSScriptRoot ('assets/food/dish-{0:D2}.jpg' -f ($i+1))))
  $canvas = New-Object System.Drawing.Bitmap $width,$height
  $graphics = [System.Drawing.Graphics]::FromImage($canvas)
  $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
  $w = [int][Math]::Round($source.Width * $scales[$i])
  $h = [int][Math]::Round($source.Height * $scales[$i])
  $x = [int](($width - $w) / 2)
  $y = [int](820 - $bottoms[$i] * $scales[$i])
  $vertical = New-Object System.Drawing.Bitmap $source
  $vertical.RotateFlip([System.Drawing.RotateFlipType]::RotateNoneFlipY)
  $graphics.DrawImage($vertical, (New-Object System.Drawing.Rectangle $x,($y-$h),$w,$h))
  $graphics.DrawImage($vertical, (New-Object System.Drawing.Rectangle $x,($y+$h),$w,$h))
  $vertical.Dispose()
  $stripWidth = 60
  foreach ($side in 'left','right') {
    $strip = New-Object System.Drawing.Bitmap $stripWidth,$source.Height
    $sg = [System.Drawing.Graphics]::FromImage($strip)
    $sx = if ($side -eq 'left') { 0 } else { $source.Width - $stripWidth }
    $sg.DrawImage($source,(New-Object System.Drawing.Rectangle 0,0,$stripWidth,$source.Height),$sx,0,$stripWidth,$source.Height,[System.Drawing.GraphicsUnit]::Pixel)
    $sg.Dispose()
    $flipped = New-Object System.Drawing.Bitmap $strip
    $flipped.RotateFlip([System.Drawing.RotateFlipType]::RotateNoneFlipX)
    $tileWidth = [int][Math]::Ceiling($stripWidth * $scales[$i])
    for ($tile = 0; $tile -lt 10; $tile++) {
      $tx = if ($side -eq 'left') { $x - ($tile+1)*$tileWidth } else { $x+$w+$tile*$tileWidth }
      if (($side -eq 'left' -and $tx -ge $width) -or ($side -eq 'right' -and $tx -ge $width) -or ($side -eq 'left' -and ($tx+$tileWidth) -le 0)) { break }
      $tileImage = if (($tile % 2) -eq 0) { $flipped } else { $strip }
      $graphics.DrawImage($tileImage,(New-Object System.Drawing.Rectangle $tx,$y,$tileWidth,$h))
    }
    $flipped.Dispose()
    $strip.Dispose()
  }
  $graphics.DrawImage($source,(New-Object System.Drawing.Rectangle $x,$y,$w,$h))
  $canvas.Save((Join-Path $PSScriptRoot ('assets/food/dish-{0:D2}-framed.jpg' -f ($i+1))),$encoder,$parameters)
  $graphics.Dispose()
  $canvas.Dispose()
  $source.Dispose()
}
$parameters.Dispose()
