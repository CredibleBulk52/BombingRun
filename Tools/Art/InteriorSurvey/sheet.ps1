param([string]$Dir, [string]$Pattern, [string]$Out, [int]$Cols = 3, [int]$TW = 760)
Add-Type -AssemblyName System.Drawing
$files = Get-ChildItem $Dir -Filter $Pattern | Sort-Object Name
$TH = [int]($TW * 1592 / 2265); $lab = 34
$rows = [math]::Ceiling($files.Count / $Cols)
$bmp = New-Object System.Drawing.Bitmap ($Cols * $TW), ($rows * ($TH + $lab))
$g = [System.Drawing.Graphics]::FromImage($bmp); $g.Clear([System.Drawing.Color]::FromArgb(24,26,30))
$g.InterpolationMode = 'HighQualityBicubic'
$font = New-Object System.Drawing.Font('Segoe UI', 14, [System.Drawing.FontStyle]::Bold)
$i = 0
foreach ($f in $files) {
  $c = $i % $Cols; $r = [math]::Floor($i / $Cols)
  $img = [System.Drawing.Image]::FromFile($f.FullName)
  $g.DrawImage($img, $c * $TW + 2, $r * ($TH + $lab) + $lab, $TW - 4, $TH - 2); $img.Dispose()
  $g.DrawString($f.BaseName, $font, [System.Drawing.Brushes]::White, $c * $TW + 6, $r * ($TH + $lab) + 5)
  $i++
}
$enc = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
$p = New-Object System.Drawing.Imaging.EncoderParameters 1
$p.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), 85L
$bmp.Save($Out, $enc, $p)
