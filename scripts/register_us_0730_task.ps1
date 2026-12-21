<#
.SYNOPSIS
  Windows 작업 스케줄러에 매일 오전 07:30 KST 미장 반등신호 분석 배치를 무창 백그라운드로 등록합니다.
  (미국 정규장 16:00 ET 마감 후 정산이 완료된 시각에 국장 09:03 배치와 완전 독립 실행)
#>
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$HiddenLauncher = Join-Path $Root "scripts\run_hidden.vbs"
$ScriptPath = Join-Path $Root "scripts\run_us_daily.ps1"
if (-not (Test-Path $HiddenLauncher -PathType Leaf)) {
  throw "숨김 실행 런처를 찾을 수 없습니다: $HiddenLauncher"
}
$Action = New-ScheduledTaskAction `
  -Execute "wscript.exe" `
  -Argument "//B //NoLogo `"$HiddenLauncher`" `"$ScriptPath`"" `
  -WorkingDirectory $Root
$Trigger = New-ScheduledTaskTrigger -Daily -At 7:30AM
$Settings = New-ScheduledTaskSettingsSet `
  -StartWhenAvailable `
  -AllowStartIfOnBatteries `
  -DontStopIfGoingOnBatteries `
  -MultipleInstances IgnoreNew `
  -ExecutionTimeLimit (New-TimeSpan -Minutes 20)
Register-ScheduledTask -TaskName "KRXReboundDesk_US_Daily0730" -Action $Action -Trigger $Trigger -Settings $Settings -Description "매일 오전 07:30 미장 전종목(~2,000+) 반등신호 분석 및 미장 뉴스/유튜브 브리핑 갱신 (무창 백그라운드)" -Force | Out-Null
Write-Host "등록 완료: Windows 작업 스케줄러 'KRXReboundDesk_US_Daily0730' (매일 오전 07:30 · 무창 백그라운드)"
