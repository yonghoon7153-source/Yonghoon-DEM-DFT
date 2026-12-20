<#
.SYNOPSIS
  Windows 작업 스케줄러에 매일 오전 09:03 국장 반등신호 분석 배치를 등록합니다.
  (09:00~09:01 개장 직후 전일종가 보합·0억 수급 미집계 구간을 피하고, Flask 서버 중단·재부팅 시에도 호스트에서 독립 수집 보장)
#>
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$HiddenLauncher = Join-Path $Root "scripts\run_hidden.vbs"
$ScriptPath = Join-Path $Root "scripts\run_daily.ps1"
if (-not (Test-Path $HiddenLauncher -PathType Leaf)) {
  throw "숨김 실행 런처를 찾을 수 없습니다: $HiddenLauncher"
}
$Action = New-ScheduledTaskAction `
  -Execute "wscript.exe" `
  -Argument "//B //NoLogo `"$HiddenLauncher`" `"$ScriptPath`" -Freeze" `
  -WorkingDirectory $Root
$Trigger = New-ScheduledTaskTrigger -Daily -At 9:03AM
$Settings = New-ScheduledTaskSettingsSet `
  -StartWhenAvailable `
  -AllowStartIfOnBatteries `
  -DontStopIfGoingOnBatteries `
  -MultipleInstances IgnoreNew `
  -ExecutionTimeLimit (New-TimeSpan -Minutes 20)
Register-ScheduledTask -TaskName "KRXReboundDesk_Daily0900" -Action $Action -Trigger $Trigger -Settings $Settings -Description "매일 오전 09:03 KRX 전종목(4,400+) 반등신호 분석 및 뉴스/유튜브 브리핑 갱신 (무창 백그라운드)" -Force | Out-Null
Write-Host "등록 완료: Windows 작업 스케줄러 'KRXReboundDesk_Daily0900' (매일 오전 09:03 · 무창 백그라운드)"
