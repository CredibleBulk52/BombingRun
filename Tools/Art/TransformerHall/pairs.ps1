param([string]$Before, [string]$After, [string]$Out, [string]$Stems, [int]$TW = 900)
Add-Type -AssemblyName System.Drawing
$names = $Stems.Split(',')
$TH = [int]($TW * 1407 / 2776); $lab = 34
$bmp = New-Object System.Drawing.Bitmap (2 * $TW), ($names.Count * ($TH + $lab))
$g = [System.Drawing.Graphics]::FromImage($bmp); $g.Clear([System.Drawing.Color]::FromArgb(24,26,30))
$g.InterpolationMode = 'HighQualityBicubic'
$font = New-Object System.Drawing.Font('Segoe UI', 14, [System.Drawing.FontStyle]::Bold)
$r = 0
foreach ($n in $names) {
  $c = 0
  foreach ($pair in @(@($Before, 'before'), @($After, 'after'))) {
    $f = Get-ChildItem $pair[0] -Filter ($n + '_*.png') | Select-Object -First 1
    if ($f) {
      $img = [System.Drawing.Image]::FromFile($f.FullName)
      $g.DrawImage($img, $c * $TW + 2, $r * ($TH + $lab) + $lab, $TW - 4, $TH - 2); $img.Dispose()
      $g.DrawString(($pair[1] + '  ' + $f.BaseName), $font, [System.Drawing.Brushes]::White, $c * $TW + 6, $r * ($TH + $lab) + 5)
    }
    $c++
  }
  $r++
}
$enc = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
$p = New-Object System.Drawing.Imaging.EncoderParameters 1
$p.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), 85L
$bmp.Save($Out, $enc, $p)
