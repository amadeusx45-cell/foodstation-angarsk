$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$sheets = @(
  @(10,11,18,19), @(22,23,24,25), @(26,29,30,31),
  @(32,33,35,36), @(37,38,39,47)
)
$encoder = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg'
$parameters = New-Object System.Drawing.Imaging.EncoderParameters 1
$parameters.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality),([long]92)
for ($s=0; $s -lt $sheets.Count; $s++) {
  $source = [System.Drawing.Image]::FromFile((Join-Path $PSScriptRoot ('output/imagegen/sheet-{0:D2}.png' -f ($s+1))))
  $half = [int]($source.Width / 2)
  for ($q=0; $q -lt 4; $q++) {
    $x = ($q % 2) * $half + 2
    $y = [int][Math]::Floor($q / 2) * $half + 2
    $size = $half - 4
    $bitmap = New-Object System.Drawing.Bitmap $size,$size
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $dest = New-Object System.Drawing.Rectangle 0,0,$size,$size
    $graphics.DrawImage($source,$dest,$x,$y,$size,$size,[System.Drawing.GraphicsUnit]::Pixel)
    $bitmap.Save((Join-Path $PSScriptRoot ('assets/food/generated-{0:D2}.jpg' -f [int]$sheets[$s][$q])),$encoder,$parameters)
    $graphics.Dispose()
    $bitmap.Dispose()
  }
  $source.Dispose()
}
$parameters.Dispose()
