<#
.SYNOPSIS
  방문자 트래픽 기반 온디맨드 자동 갱신 센서 (PC 상주 워처).

.DESCRIPTION
  1) 60초마다 https://todaykospi.bmlwork.kr/api/refresh-signal 에 아웃바운드 GET만 보냅니다
     (포트포워딩·PC IP 노출·비밀번호 불필요).
  2) 방문자가 페이지에 처음 들어오거나 '시세 갱신' 버튼을 눌러 새 requested_at 신호가 기록됐을 때만
     run_daily.ps1 -Fast + publish_todaykospi.ps1 을 자동 실행합니다.
  3) 방문자가 없으면 빌드 0회, 방문자가 몰려도 최소 30분 쿨다운(-MinCooldownMinutes)으로
     Cloudflare Pages 무료 한도(월 500빌드)를 안전하게 지킵니다.

.EXAMPLE
  .\scripts\watch_refresh_sensor.ps1
  .\scripts\watch_refresh_sensor.ps1 -PollSeconds 60 -MinCooldownMinutes 30
#>
param(
  [string]$SignalUrl = "https://todaykospi.bmlwork.kr/api/refresh-signal",
  [int]$PollSeconds = 60,
  [int]$MinCooldownMinutes = 30,
  [switch]$Once
)

$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent $PSScriptRoot
$StatePath = Join-Path $Root "data\sensor_state.json"

function Get-SensorState {
  if (Test-Path $StatePath) {
    try { return Get-Content $StatePath -Raw -Encoding UTF8 | ConvertFrom-Json } catch {}
  }
  return [pscustomobject]@{ last_handled_req = 0; last_publish_epoch = 0 }
}

function Save-SensorState($obj) {
  $obj | ConvertTo-Json | Set-Content -Path $StatePath -Encoding UTF8
}

Write-Host "[센서 시작] $SignalUrl 감시 중 (주기 ${PollSeconds}초 · 최소 배포 간격 ${MinCooldownMinutes}분)"

while ($true) {
  try {
    $resp = Invoke-RestMethod -Uri $SignalUrl -Method Get -TimeoutSec 10
    if ($resp.enabled -eq $true -and $resp.requested_at -gt 0) {
      $st = Get-SensorState
      $nowEpoch = [int][double]::Parse((Get-Date -UFormat %s))
      $elapsedMin = [math]::Floor(($nowEpoch - [int]$st.last_publish_epoch) / 60)

      if ([int]$resp.requested_at -gt [int]$st.last_handled_req) {
        if ($elapsedMin -lt $MinCooldownMinutes -and $st.last_publish_epoch -gt 0) {
          Write-Host "$(Get-Date -Format 'HH:mm:ss') [대기] 새 방문자 신호 감지되었으나 쿨다운 중 (${elapsedMin}/${MinCooldownMinutes}분)"
        } else {
          Write-Host "$(Get-Date -Format 'HH:mm:ss') [트리거] 방문자 갱신 신호 감지! run_daily -Fast + publish_todaykospi 실행..."
          & (Join-Path $PSScriptRoot "run_daily.ps1") -Fast
          if ($LASTEXITCODE -eq 0) {
            & (Join-Path $PSScriptRoot "publish_todaykospi.ps1")
            if ($LASTEXITCODE -eq 0) {
              $st.last_handled_req = [int]$resp.requested_at
              $st.last_publish_epoch = [int][double]::Parse((Get-Date -UFormat %s))
              Save-SensorState $st
              Write-Host "$(Get-Date -Format 'HH:mm:ss') [완료] todaykospi.bmlwork.kr 최신화 배포 완료!"
            }
          }
        }
      }
    }
  } catch {
    Write-Host "$(Get-Date -Format 'HH:mm:ss') [경고] 센서 조회 실패: $($_.Exception.Message)"
  }

  if ($Once) { break }
  Start-Sleep -Seconds $PollSeconds
}
