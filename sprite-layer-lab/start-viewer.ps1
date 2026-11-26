param([int]$Port = 8765)
$labRoot = $PSScriptRoot
Write-Host "Sprite Layer Lab: http://127.0.0.1:$Port/viewer/"
python -m http.server $Port --bind 127.0.0.1 --directory $labRoot
