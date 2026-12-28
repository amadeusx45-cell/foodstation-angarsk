$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$desktop = [Environment]::GetFolderPath('Desktop')
$out = Join-Path $PSScriptRoot 'assets\food'
$photos = @{
  1=@(5083,439,104,77,76); 2=@(5083,441,218,76,77)
  3=@(5083,438,326,77,75); 4=@(5083,435,440,79,79)
  5=@(5083,430,583,79,78)
  6=@(5083,1063,116,76,76); 8=@(5083,1066,209,75,78)
  12=@(5083,1071,423,75,76); 14=@(5083,1072,543,75,75)
  16=@(5083,1074,673,74,73); 17=@(5083,1076,803,73,71)
  18=@(5084,271,81,81,81); 19=@(5084,543,88,82,82)
  20=@(5084,272,224,80,81); 21=@(5084,544,227,81,77)
  24=@(5084,435,581,85,87); 25=@(5084,435,688,84,86); 26=@(5084,437,795,82,79)
  27=@(5083,244,784,83,74); 28=@(5083,510,783,69,75)
  29=@(5084,936,124,94,95); 30=@(5084,939,264,94,94)
  31=@(5084,957,431,97,96); 32=@(5084,975,576,91,110)
  42=@(5082,774,377,86,85); 43=@(5082,778,477,85,90)
  44=@(5082,778,584,87,89); 45=@(5082,781,695,87,94); 46=@(5082,784,808,89,87)
}
foreach ($key in $photos.Keys) {
  $v=$photos[$key]
  $source=Join-Path $desktop ("photo_529191145448532" + $v[0] + "_y.jpg")
  $im=[System.Drawing.Image]::FromFile($source)
  $bmp=New-Object System.Drawing.Bitmap 480,480
  $g=[System.Drawing.Graphics]::FromImage($bmp)
  $g.InterpolationMode=[System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
  $rect=New-Object System.Drawing.Rectangle $v[1],$v[2],$v[3],$v[4]
  $dest=New-Object System.Drawing.Rectangle 0,0,480,480
  $g.DrawImage($im,$dest,$rect,[System.Drawing.GraphicsUnit]::Pixel)
  $g.Dispose(); $im.Dispose()
  $bmp.Save((Join-Path $out ('menu-{0:D2}.jpg' -f [int]$key)),[System.Drawing.Imaging.ImageFormat]::Jpeg)
  $bmp.Dispose()
}
foreach ($n in @(5082,5083,5084)) {
  Copy-Item -LiteralPath (Join-Path $desktop ("photo_529191145448532" + $n + "_y.jpg")) -Destination (Join-Path $out ("gallery-" + $n + ".jpg"))
}
# Cut out the existing burger photograph for the rotating hero.
$im=[System.Drawing.Image]::FromFile((Join-Path $out 'burger.jpg'))
$bmp=New-Object System.Drawing.Bitmap $im.Width,$im.Height,([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
$g=[System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode=[System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$p=New-Object System.Drawing.Drawing2D.GraphicsPath
$p.StartFigure()
$p.AddBezier(216,353, 223,188, 380,100, 608,101)
$p.AddBezier(608,101, 849,99, 1008,177, 1040,329)
$p.AddLine(1040,329, 1085,370)
$p.AddLine(1085,370, 1135,396)
$p.AddLine(1135,396, 1143,435)
$p.AddLine(1143,435, 1112,474)
$p.AddLine(1112,474, 1060,492)
$p.AddBezier(1060,492, 1070,525, 1045,574, 1031,589)
$p.AddBezier(1031,589, 1050,642, 1035,683, 1018,700)
$p.AddBezier(1018,700, 815,716, 407,715, 263,698)
$p.AddBezier(263,698, 244,665, 236,629, 245,588)
$p.AddBezier(245,588, 239,546, 244,510, 252,494)
$p.AddLine(252,494, 202,489)
$p.AddLine(202,489, 171,468)
$p.AddLine(171,468, 135,438)
$p.AddLine(135,438, 160,403)
$p.AddLine(160,403, 190,385)
$p.AddLine(190,385, 216,353)
$p.CloseFigure()
$g.SetClip($p)
$g.DrawImage($im,0,0,$im.Width,$im.Height)
$g.Dispose(); $p.Dispose(); $im.Dispose()
$bmp.Save((Join-Path $out 'burger-cutout.png'),[System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
