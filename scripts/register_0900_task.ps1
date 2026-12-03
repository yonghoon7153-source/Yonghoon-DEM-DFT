<#
.SYNOPSIS
  Windows 작업 스케줄러에 매일 오전 09:00 국장 반등신호 분석 배치를 등록합니다.
#>
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$ScriptPath = Join-Path $Root "scripts\run_daily.ps1"
$Action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$ScriptPath`" -Freeze"
$Trigger = New-ScheduledTaskTrigger -Daily -At 9:00AM
$Settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "KRXReboundDesk_Daily0900" -Action $Action -Trigger $Trigger -Settings $Settings -Description "매일 오전 09:00 KRX 전종목(3,000+) 반등신호 분석 및 뉴스/유튜브 브리핑 갱신" -Force
Write-Host "등록 완료: Windows 작업 스케줄러 'KRXReboundDesk_Daily0900' (매일 오전 09:00)"
