param(
  [string]$BindHost = "127.0.0.1",
  [int]$Port = 5380
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Py = Join-Path $Root ".venv\Scripts\python.exe"
$env:HOST = $BindHost
$env:PORT = "$Port"
Write-Host "국장 반등 데스크 호스트 서버 시작 → http://${BindHost}:${Port} (LAN 테스트 필요 시 -BindHost 0.0.0.0 지정)"
& $Py (Join-Path $Root "webapp\app.py")
exit $LASTEXITCODE
