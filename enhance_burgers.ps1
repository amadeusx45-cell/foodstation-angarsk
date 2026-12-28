$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$folder = Join-Path $PSScriptRoot 'assets/food'
$files = @('burger-cutout','gallery-photo-01','gallery-photo-06','gallery-photo-07','gallery-photo-08')
foreach ($name in $files) {
  $source = [System.Drawing.Image]::FromFile((Join-Path $folder ($name + '.png')))
  $bitmap = New-Object System.Drawing.Bitmap $source.Width,$source.Height,([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
  $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
  $attributes = New-Object System.Drawing.Imaging.ImageAttributes
  $matrix = New-Object System.Drawing.Imaging.ColorMatrix
  $saturation = 1.14
  $contrast = 1.035
  $weights = @(0.2126,0.7152,0.0722)
  $warmth = @(1.035,1.015,0.985)
  for ($input = 0; $input -lt 3; $input++) {
    for ($output = 0; $output -lt 3; $output++) {
      $value = $weights[$input] * (1 - $saturation)
      if ($input -eq $output) { $value += $saturation }
      $property = 'Matrix' + $input + $output
      $matrix.$property = $value * $contrast * $warmth[$output]
    }
  }
  $matrix.Matrix40 = 0.025
  $matrix.Matrix41 = 0.022
  $matrix.Matrix42 = 0.018
  $attributes.SetColorMatrix($matrix)
  $rect = New-Object System.Drawing.Rectangle 0,0,$source.Width,$source.Height
  $graphics.DrawImage($source,$rect,0,0,$source.Width,$source.Height,[System.Drawing.GraphicsUnit]::Pixel,$attributes)
  $bitmap.Save((Join-Path $folder ($name + '-bright.png')),[System.Drawing.Imaging.ImageFormat]::Png)
  $attributes.Dispose()
  $graphics.Dispose()
  $bitmap.Dispose()
  $source.Dispose()
}
