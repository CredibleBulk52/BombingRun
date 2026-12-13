param([string]$In, [string]$Out, [int]$W, [int]$H)
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$u = "file:///" + ($In -replace '\\','/')
$p = Start-Process -FilePath $edge -ArgumentList "--headless=new","--disable-gpu","--hide-scrollbars","--screenshot=$Out","--window-size=$W,$H",$u -Wait -PassThru
