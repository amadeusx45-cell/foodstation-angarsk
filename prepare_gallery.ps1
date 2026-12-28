$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$downloads = Join-Path $env:USERPROFILE 'Downloads'
$output = Join-Path $PSScriptRoot 'assets/food'
$photos = @(
  @('14-55-44',388,139,262,329), @('14-55-44',662,139,262,329),
  @('14-55-44',936,139,262,329), @('14-55-44',388,479,262,327),
  @('14-55-44',662,479,262,327), @('14-55-44',936,479,262,327),
  @('14-56-06',388,145,262,328), @('14-56-06',662,145,262,262),
  @('14-56-06',936,145,262,328), @('14-56-06',388,485,262,328),
  @('14-56-06',662,419,262,298), @('14-56-06',936,485,262,328),
  @('14-56-22',388,183,262,262), @('14-56-22',936,183,262,327),
  @('14-56-22',388,457,262,328), @('14-56-22',662,457,262,328),
  @('14-56-22',936,523,262,327), @('14-56-44',388,240,262,329),
  @('14-56-44',662,240,262,197), @('14-56-44',936,306,262,197),
  @('14-56-44',388,580,262,153)
)
$index = 0
foreach ($photo in $photos) {
  $index++
  $source = Join-Path $downloads ("2026-12-25_" + $photo[0] + ".png")
  $original = [System.Drawing.Image]::FromFile($source)
  $width = [int]$photo[3] - 12
  $height = [int]$photo[4] - 12
  $bitmap = New-Object System.Drawing.Bitmap $width,$height
  $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
  $attributes = New-Object System.Drawing.Imaging.ImageAttributes
  $matrix = New-Object System.Drawing.Imaging.ColorMatrix
  $matrix.Matrix00 = 1.035
  $matrix.Matrix11 = 1.035
  $matrix.Matrix22 = 1.035
  $matrix.Matrix40 = -0.0175
  $matrix.Matrix41 = -0.0175
  $matrix.Matrix42 = -0.0175
  $attributes.SetColorMatrix($matrix)
  $destination = New-Object System.Drawing.Rectangle 0,0,$width,$height
  $graphics.DrawImage($original,$destination,([int]$photo[1]+6),([int]$photo[2]+6),$width,$height,[System.Drawing.GraphicsUnit]::Pixel,$attributes)
  $bitmap.Save((Join-Path $output ('gallery-photo-{0:D2}.png' -f $index)),[System.Drawing.Imaging.ImageFormat]::Png)
  $attributes.Dispose()
  $graphics.Dispose()
  $bitmap.Dispose()
  $original.Dispose()
}
