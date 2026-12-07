param([int]$Port = 8765)
$labRoot = $PSScriptRoot
Write-Host "Sprite Layer Lab: http://127.0.0.1:$Port/viewer/"
python "$labRoot/../tools/lab_http_server.py" --lab layer --port $Port
