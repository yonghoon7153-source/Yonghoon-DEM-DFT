<#
.SYNOPSIS
  방문자 트래픽 기반 온디맨드 자동 갱신 센서 (PC 단일 실행 뮤텍스 + 월/일 빌드 예산 가드 + 배포 확인 pending 상태 분리).

.DESCRIPTION
  1) 단일 인스턴스 Mutex(Global\KRXReboundDesk_RefreshWatcher)로 중복 워처 실행을 원천 차단합니다.
  2) 60초마다 https://todaykospi.bmlwork.kr/api/refresh-signal 에 아웃바운드 GET만 보냅니다
     (인바운드 포트 개방 0개 · PC IP 노출 없음).
  3) 평일 장중(09:05~16:15 KST)에만 동작하며, 최소 30분 쿨다운 + 일일 최대 8회 + 월간 최대 300회
     예산 상한을 로컬 상태 파일(원자 교체)로 강제해 Cloudflare Pages 월 500회 무료 한도를 구조적으로 보호합니다.
  4) push(시도 예산 차감)와 공개 배포 확인(/api/release.json run_id 일치)을 명확히 분리합니다.
     기대 run_id 미상 또는 원격 불일치 시 완료로 기록하지 않고 pending으로 보존해,
     다음 주기에 이중 빌드 없이 같은 run_id의 공개 반영만 재확인합니다.
#>
param(
  [string]$SignalUrl = "https://todaykospi.bmlwork.kr/api/refresh-signal",
  [string]$ReleaseUrl = "https://todaykospi.bmlwork.kr/api/release.json",
  [int]$PollSeconds = 60,
  [int]$MinCooldownMinutes = 30,
  [int]$MaxDailyPublishes = 8,
  [int]$MaxMonthlyPublishes = 300,
  [switch]$AllowOffHours,
  [switch]$Once
)

$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent $PSScriptRoot
$StatePath = Join-Path $Root "data\sensor_state.json"
$LocalReleasePath = Join-Path $Root "data\latest\release.json"

# Single-instance named Mutex: prevent two watchers from polling/pushing simultaneously
$createdNew = $false
$mutex = New-Object System.Threading.Mutex($true, "Global\KRXReboundDesk_RefreshWatcher", [ref]$createdNew)
if (-not $createdNew) {
  Write-Host "[센서 중단] 이미 다른 watch_refresh_sensor 프로세스가 실행 중입니다."
  exit 2
}

function Get-SensorState {
  $curMonth = (Get-Date).ToString("yyyy-MM")
  $curDay = (Get-Date).ToString("yyyy-MM-dd")
  $def = [pscustomobject]@{
    last_handled_req = 0
    last_publish_epoch = 0
    pending_req = 0
    pending_run_id = 0
    budget_month = $curMonth
    month_publishes = 0
    budget_day = $curDay
    day_publishes = 0
    consecutive_failures = 0
  }
  if (Test-Path $StatePath) {
    try {
      $s = Get-Content $StatePath -Raw -Encoding UTF8 | ConvertFrom-Json
      if ($null -eq $s.budget_month -or $s.budget_month -ne $curMonth) {
        $s | Add-Member -NotePropertyName budget_month -NotePropertyValue $curMonth -Force
        $s | Add-Member -NotePropertyName month_publishes -NotePropertyValue 0 -Force
      }
      if ($null -eq $s.budget_day -or $s.budget_day -ne $curDay) {
        $s | Add-Member -NotePropertyName budget_day -NotePropertyValue $curDay -Force
        $s | Add-Member -NotePropertyName day_publishes -NotePropertyValue 0 -Force
      }
      if ($null -eq $s.consecutive_failures) {
        $s | Add-Member -NotePropertyName consecutive_failures -NotePropertyValue 0 -Force
      }
      if ($null -eq $s.pending_req) {
        $s | Add-Member -NotePropertyName pending_req -NotePropertyValue 0 -Force
      }
      if ($null -eq $s.pending_run_id) {
        $s | Add-Member -NotePropertyName pending_run_id -NotePropertyValue 0 -Force
      }
      return $s
    } catch {}
  }
  return $def
}

function Save-SensorState($obj) {
  $dir = Split-Path -Parent $StatePath
  if (!(Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
  $tmp = "$StatePath.tmp"
  $obj | ConvertTo-Json | Set-Content -Path $tmp -Encoding UTF8
  Move-Item -Path $tmp -Destination $StatePath -Force
}

function Test-KrxMarketWindow {
  if ($AllowOffHours) { return $true }
  $now = Get-Date
  if ($now.DayOfWeek -eq 'Saturday' -or $now.DayOfWeek -eq 'Sunday') { return $false }
  $hhmm = $now.Hour * 100 + $now.Minute
  return ($hhmm -ge 905 -and $hhmm -le 1615)
}

function Test-PublicReleaseMatch([int]$ExpectedRunId) {
  if ($ExpectedRunId -le 0) { return $false }
  try {
    $pub = Invoke-RestMethod -Uri ($ReleaseUrl + "?t=" + [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()) -Method Get -TimeoutSec 8
    return ([int]$pub.run_id -eq $ExpectedRunId)
  } catch {
    return $false
  }
}

function Wait-PublicReleaseConfirm([int]$ExpectedRunId) {
  if ($ExpectedRunId -le 0) { return $false }
  for ($i = 0; $i -lt 12; $i++) {
    Start-Sleep -Seconds 10
    if (Test-PublicReleaseMatch -ExpectedRunId $ExpectedRunId) { return $true }
  }
  return $false
}

Write-Host "[센서 시작] $SignalUrl 감시 중 (주기 ${PollSeconds}초 · 쿨다운 ${MinCooldownMinutes}분 · 일 ${MaxDailyPublishes}회 · 월 ${MaxMonthlyPublishes}회 예산)"

try {
  while ($true) {
    $sleepSec = $PollSeconds
    try {
      $st = Get-SensorState

      # 1) Pending deploy verification: re-check public release.json WITHOUT triggering a duplicate build!
      if ([int]$st.pending_run_id -gt 0 -and [int]$st.pending_req -gt 0) {
        if (Test-PublicReleaseMatch -ExpectedRunId ([int]$st.pending_run_id)) {
          $st.last_handled_req = [int]$st.pending_req
          $st.pending_req = 0
          $st.pending_run_id = 0
          $st.consecutive_failures = 0
          Save-SensorState $st
          Write-Host "$(Get-Date -Format 'HH:mm:ss') [완료] 대기 중이던 배포 공개 반영 확인됨 (last_handled_req=$($st.last_handled_req))"
        } else {
          Write-Host "$(Get-Date -Format 'HH:mm:ss') [대기/pending] 공개 run_id=$($st.pending_run_id) 반영 재확인 중 (이중 빌드 없음)"
        }
        if ($Once) { break }
        Start-Sleep -Seconds $sleepSec
        continue
      }

      if (-not (Test-KrxMarketWindow)) {
        if ($Once) { break }
        Start-Sleep -Seconds $PollSeconds
        continue
      }

      $resp = Invoke-RestMethod -Uri $SignalUrl -Method Get -TimeoutSec 10
      if ($resp.enabled -eq $true -and $resp.requested_at -gt 0) {
        $nowEpoch = [int][DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
        $elapsedMin = [math]::Floor(($nowEpoch - [int]$st.last_publish_epoch) / 60)

        if ([int]$resp.requested_at -gt [int]$st.last_handled_req) {
          if ([int]$st.month_publishes -ge $MaxMonthlyPublishes) {
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [예산 초과] 월간 자동 배포 상한($MaxMonthlyPublishes회) 도달 — 09:00 정기 발행 예산 보존"
          } elseif ([int]$st.day_publishes -ge $MaxDailyPublishes) {
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [예산 초과] 일일 자동 배포 상한($MaxDailyPublishes회) 도달"
          } elseif ($elapsedMin -lt $MinCooldownMinutes -and $st.last_publish_epoch -gt 0) {
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [대기] 새 방문자 신호 감지되었으나 쿨다운 중 (${elapsedMin}/${MinCooldownMinutes}분)"
          } else {
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [트리거] 장중 방문자 갱신 신호 감지 (예산 일 $($st.day_publishes)/$MaxDailyPublishes · 월 $($st.month_publishes)/$MaxMonthlyPublishes)"
            & (Join-Path $PSScriptRoot "run_daily.ps1") -Fast
            $rcRun = $LASTEXITCODE
            if ($rcRun -eq 2) {
              Write-Host "$(Get-Date -Format 'HH:mm:ss') [대기] 다른 배치가 실행 중(exit 2) — 다음 주기에 재확인"
            } elseif ($rcRun -ne 0) {
              $st.consecutive_failures = [int]$st.consecutive_failures + 1
              Save-SensorState $st
              $sleepSec = [math]::Min(600, $PollSeconds * [math]::Pow(2, [math]::Min(4, $st.consecutive_failures)))
              Write-Host "$(Get-Date -Format 'HH:mm:ss') [오류] run_daily 실패(exit $rcRun) — ${sleepSec}초 백오프"
            } else {
              $expectedRunId = 0
              if (Test-Path $LocalReleasePath) {
                try { $expectedRunId = [int](Get-Content $LocalReleasePath -Raw -Encoding UTF8 | ConvertFrom-Json).run_id } catch {}
              }
              & (Join-Path $PSScriptRoot "publish_todaykospi.ps1")
              $rcPub = $LASTEXITCODE
              if ($rcPub -eq 0) {
                # Build push succeeded -> ALWAYS count attempt against daily/monthly Pages build budget
                $st.last_publish_epoch = [int][DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
                $st.day_publishes = [int]$st.day_publishes + 1
                $st.month_publishes = [int]$st.month_publishes + 1
                $confirmed = ($expectedRunId -gt 0) -and (Wait-PublicReleaseConfirm -ExpectedRunId $expectedRunId)
                if ($confirmed) {
                  $st.last_handled_req = [int]$resp.requested_at
                  $st.pending_req = 0
                  $st.pending_run_id = 0
                  $st.consecutive_failures = 0
                  Save-SensorState $st
                  Write-Host "$(Get-Date -Format 'HH:mm:ss') [완료] 공개 반영 확인 완료 (run_id=$expectedRunId · 월 누적 $($st.month_publishes)/$MaxMonthlyPublishes)"
                } else {
                  # Do NOT mark last_handled_req done! Keep pending so next cycle only re-checks release.json
                  $st.pending_req = [int]$resp.requested_at
                  $st.pending_run_id = $expectedRunId
                  Save-SensorState $st
                  Write-Host "$(Get-Date -Format 'HH:mm:ss') [pending] push 완료(예산 차감 $($st.month_publishes)/$MaxMonthlyPublishes) — 공개 run_id=$expectedRunId 미확인, 다음 주기에 재확인(이중 빌드 없음)"
                }
              } else {
                $st.consecutive_failures = [int]$st.consecutive_failures + 1
                Save-SensorState $st
                $sleepSec = [math]::Min(600, $PollSeconds * [math]::Pow(2, [math]::Min(4, $st.consecutive_failures)))
                Write-Host "$(Get-Date -Format 'HH:mm:ss') [오류] publish 실패(exit $rcPub) — ${sleepSec}초 백오프"
              }
            }
          }
        }
      }
    } catch {
      Write-Host "$(Get-Date -Format 'HH:mm:ss') [경고] 센서 조회 실패: $($_.Exception.Message)"
    }

    if ($Once) { break }
    Start-Sleep -Seconds $sleepSec
  }
} finally {
  try { $mutex.ReleaseMutex() } catch {}
  $mutex.Dispose()
}
