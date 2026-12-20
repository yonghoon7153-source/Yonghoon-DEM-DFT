<#
.SYNOPSIS
  Windows 작업 스케줄러에 'KRXReboundDesk_AutoSyncPublish' (5분 주기 자동 Drive 동기화·todaykospi 배포) 작업을 등록합니다.

.DESCRIPTION
  Antigravity 정기 자동화가 data\comics\YYYY-MM-DD\ready_for_codex.json을 저장하면,
  최대 5분 이내에 Windows 호스트 권한으로 Google Drive 동기화(sync_drive.py)와
  정적 빌드·pytest·todaykospi git push(publish_todaykospi.ps1)를 무인 자동 실행합니다.
  등록 직후 -NoRunNow가 없으면 오늘 대기 중인 산출물도 즉시 1회 처리합니다.
#>
param(
  [int]$IntervalMinutes = 5,
  [switch]$NoRunNow
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$HiddenLauncher = Join-Path $Root "scripts\run_hidden.vbs"
$WorkerScript = Join-Path $Root "scripts\auto_sync_and_publish_ready.ps1"
$TaskName = "KRXReboundDesk_AutoSyncPublish"

if (-not (Test-Path $HiddenLauncher -PathType Leaf)) {
  throw "숨김 실행 런처를 찾을 수 없습니다: $HiddenLauncher"
}
if (-not (Test-Path $WorkerScript -PathType Leaf)) {
  throw "워커 스크립트를 찾을 수 없습니다: $WorkerScript"
}

$Action = New-ScheduledTaskAction `
  -Execute "wscript.exe" `
  -Argument "//B //NoLogo `"$HiddenLauncher`" `"$WorkerScript`"" `
  -WorkingDirectory $Root

$TriggerAtStart = New-ScheduledTaskTrigger `
  -Once `
  -At (Get-Date).AddMinutes(1) `
  -RepetitionInterval (New-TimeSpan -Minutes $IntervalMinutes) `
  -RepetitionDuration (New-TimeSpan -Days 3650)

$TriggerLogon = New-ScheduledTaskTrigger -AtLogOn

$Settings = New-ScheduledTaskSettingsSet `
  -StartWhenAvailable `
  -AllowStartIfOnBatteries `
  -DontStopIfGoingOnBatteries `
  -MultipleInstances IgnoreNew `
  -ExecutionTimeLimit (New-TimeSpan -Minutes 15)

Register-ScheduledTask `
  -TaskName $TaskName `
  -Action $Action `
  -Trigger @($TriggerAtStart, $TriggerLogon) `
  -Settings $Settings `
  -Description "Antigravity ready_for_codex.json 감지 시 Google Drive 동기화 및 todaykospi 자동 배포 (매 ${IntervalMinutes}분)" `
  -Force | Out-Null

Write-Host "[등록 완료] Windows 작업 스케줄러 '$TaskName' (매 ${IntervalMinutes}분 자동 감시 + 로그온 시 실행)"

if (-not $NoRunNow) {
  Write-Host "[즉시 실행] 오늘 대기 중인 산출물 동기화·배포를 바로 1회 실행합니다..."
  & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $WorkerScript
  exit $LASTEXITCODE
}
exit 0
