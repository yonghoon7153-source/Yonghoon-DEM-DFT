param(
  [switch]$Fast,
  [switch]$Freeze
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Py = Join-Path $Root ".venv\Scripts\python.exe"
$ArgsList = @("-m", "krx_desk.run_daily")
if ($Fast) { $ArgsList += "--fast" }
if ($Freeze) { $ArgsList += "--freeze" }
Push-Location $Root
try {
  & $Py @ArgsList
  $code = $LASTEXITCODE
} finally {
  Pop-Location
}
exit $code
