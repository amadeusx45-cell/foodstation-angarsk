$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$sourceFolder = Join-Path $PSScriptRoot 'блюда фудстанция'
$destination = Join-Path $PSScriptRoot 'assets/food'
$photos = @{
  1='гамбургер.png'
  2='чизбургер.png'
  3='бургер мексика.png'
  4='Техасский бургер с беконом и сыром.png'
  5='бургер_ с_курицей.png'
  6='шаурма_классическая.png'
  8='шаурма_сырная.png'
  12='шаурма_пряная_классическая.png'
  14='шаурма_сырная_пряная.png'
  16='биф-ролл.png'
  17='шаурма_с_картофелем_фри.png'
  27='сэндвич_с_курой.png'
  28='сэндвич_с_курой_и_сыром.png'
  42='набор_всего_понемногу.png'
  43='кура_бокс.png'
  44='крылья_бокс.png'
  45='сырный_бокс.png'
  46='стрипсы_бокс.png'
}
$encoder = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg'
$parameters = New-Object System.Drawing.Imaging.EncoderParameters 1
$parameters.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality),([long]90)
foreach ($id in $photos.Keys) {
  $source = [System.Drawing.Image]::FromFile((Join-Path $sourceFolder $photos[$id]))
  $scale = [Math]::Min(1.0, 1100.0 / [Math]::Max($source.Width,$source.Height))
  $width = [int]($source.Width * $scale)
  $height = [int]($source.Height * $scale)
  $bitmap = New-Object System.Drawing.Bitmap $width,$height
  $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
  $graphics.Clear([System.Drawing.Color]::FromArgb(20,20,18))
  $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
  $graphics.DrawImage($source,0,0,$width,$height)
  $bitmap.Save((Join-Path $destination ('dish-{0:D2}.jpg' -f [int]$id)),$encoder,$parameters)
  $graphics.Dispose()
  $bitmap.Dispose()
  $source.Dispose()
}
$parameters.Dispose()
