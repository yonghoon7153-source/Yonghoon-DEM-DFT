<#
.SYNOPSIS
  방문자 트래픽 기반 온디맨드 자동 갱신 센서 (단일 뮤텍스 + push 전 원자적 예산/pending 예약 + 커밋 조상 검증 기반 대체 완료).

.DESCRIPTION
  1) 단일 인스턴스 Mutex(Global\KRXReboundDesk_RefreshWatcher)로 중복 워처 실행을 원천 차단합니다.
  2) 60초마다 https://todaykospi.bmlwork.kr/api/refresh-signal 에 아웃바운드 GET만 보냅니다
     (인바운드 포트 개방 0개 · PC IP 노출 없음).
  3) 평일 장중(09:05~16:15 KST)에만 동작하며, 최소 30분 쿨다운 + 일일 최대 8회 + 월간 최대 300회
     예산 상한을 push 전에 로컬 상태 파일(원자 교체)로 선예약해 재시작·중단 시에도 예산·pending이 유실되지 않습니다.
  4) 유효한 기대 run_id(> 0)가 확인되지 않으면 push 자체를 중단합니다.
  5) 공개 /api/release.json이 더 큰 run_id로 넘어간 경우, 단순 숫자 비교로 완료 처리하지 않고
     후속 배포의 commit/base_commit이 pending_commit을 포함하는지 Git 조상 관계로 증명될 때만
     대체 완료(superseded)로 종결하고 즉시 신규 신호 폴링을 재개합니다.
#>
param(
  [string]$SignalUrl = "https://todaykospi.bmlwork.kr/api/refresh-signal",
  [string]$ReleaseUrl = "https://todaykospi.bmlwork.kr/api/release.json",
  [int]$PollSeconds = 60,
  [int]$MinCooldownMinutes = 30,
  [int]$MaxDailyPublishes = 8,
  [int]$MaxMonthlyPublishes = 300,
  [int]$ConfirmAttempts = 12,
  [int]$ConfirmIntervalSeconds = 10,
  [int]$MaxMismatchChecks = 3,
  [int]$PendingTimeoutMinutes = 30,
  [string]$Branch = "todaykospi",
  [string]$MutexName = "Global\KRXReboundDesk_RefreshWatcher",
  [switch]$AllowOffHours,
  [switch]$Once
)

$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent $PSScriptRoot
$StatePath = Join-Path $Root "data\sensor_state.json"
$ExternalPointerPath = Join-Path $Root "data\current_release.json"
$LocalReleasePath = Join-Path $Root "data\latest\release.json"

# Single-instance named Mutex: prevent two watchers from polling/pushing simultaneously
$createdNew = $false
$mutex = New-Object System.Threading.Mutex($true, $MutexName, [ref]$createdNew)
if (-not $createdNew) {
  Write-Host "[센서 중단] 이미 다른 watch_refresh_sensor 프로세스가 실행 중입니다."
  exit 2
}

function Get-GitHeadSha {
  try {
    $sha = (& git -C $Root rev-parse HEAD 2>$null | Select-Object -First 1)
    if ($null -ne $sha) {
      $sha = $sha.Trim()
      if ($sha -match '^[0-9a-fA-F]{7,40}$') { return $sha.ToLower() }
    }
  } catch {}
  return ""
}

function Get-LocalExpectedRunId {
  foreach ($p in @($ExternalPointerPath, $LocalReleasePath)) {
    if (Test-Path $p) {
      try {
        $obj = Get-Content $p -Raw -Encoding UTF8 | ConvertFrom-Json
        $rid = [int]$obj.run_id
        if ($rid -gt 0) { return $rid }
      } catch {}
    }
  }
  return 0
}

function Get-SensorState {
  $curMonth = (Get-Date).ToString("yyyy-MM")
  $curDay = (Get-Date).ToString("yyyy-MM-dd")
  $def = [pscustomobject]@{
    last_handled_req = 0
    last_publish_epoch = 0
    pending_req = 0
    pending_run_id = 0
    pending_commit = ""
    pending_base_commit = ""
    pending_status = ""
    pending_started_epoch = 0
    pending_mismatch_checks = 0
    last_resolution = ""
    superseded_by_run_id = 0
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
      foreach ($prop in $def.PSObject.Properties) {
        if ($null -eq $s.PSObject.Properties[$prop.Name]) {
          $s | Add-Member -NotePropertyName $prop.Name -NotePropertyValue $prop.Value -Force
        }
      }
      return $s
    } catch {}
  }
  return $def
}

function Save-SensorState($obj) {
  $dir = Split-Path -Parent $StatePath
  if (!(Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
  $tmp = "$StatePath.$PID.tmp"
  $obj | ConvertTo-Json -Depth 4 | Set-Content -Path $tmp -Encoding UTF8
  Move-Item -Path $tmp -Destination $StatePath -Force
}

function Clear-PendingState($st) {
  $st.pending_req = 0
  $st.pending_run_id = 0
  $st.pending_commit = ""
  $st.pending_base_commit = ""
  $st.pending_status = ""
  $st.pending_started_epoch = 0
  $st.pending_mismatch_checks = 0
}

function Test-KrxMarketWindow {
  if ($AllowOffHours) { return $true }
  $now = Get-Date
  if ($now.DayOfWeek -eq 'Saturday' -or $now.DayOfWeek -eq 'Sunday') { return $false }
  $hhmm = $now.Hour * 100 + $now.Minute
  return ($hhmm -ge 905 -and $hhmm -le 1615)
}

function Test-CommitIncluded([string]$PendingCommit, [string]$CandidateSha) {
  if ([string]::IsNullOrWhiteSpace($PendingCommit) -or [string]::IsNullOrWhiteSpace($CandidateSha)) {
    return $false
  }
  $anc = $PendingCommit.Trim().ToLower()
  $desc = $CandidateSha.Trim().ToLower()
  if (-not ($anc -match '^[0-9a-f]{7,40}$') -or -not ($desc -match '^[0-9a-f]{7,40}$')) {
    return $false
  }
  if ($anc -eq $desc) { return $true }
  try {
    & git -C $Root merge-base --is-ancestor $anc $desc 2>$null
    if ($LASTEXITCODE -eq 0) { return $true }
    # Remote may have received a newer commit since last local check; fetch once best-effort
    & git -C $Root fetch origin $Branch --quiet 2>$null
    & git -C $Root merge-base --is-ancestor $anc $desc 2>$null
    return ($LASTEXITCODE -eq 0)
  } catch {
    return $false
  }
}

function Resolve-PublicReleaseStatus([int]$ExpectedRunId, [string]$PendingCommit) {
  if ($ExpectedRunId -le 0) {
    return @{ state = "invalid"; pub_run_id = 0; matched_sha = "" }
  }
  try {
    $sep = if ($ReleaseUrl.Contains("?")) { "&" } else { "?" }
    $pub = Invoke-RestMethod -Uri ($ReleaseUrl + $sep + "t=" + [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()) -Method Get -TimeoutSec 8
    $pubRunId = [int]$pub.run_id
    $candShas = @()
    foreach ($field in @("commit", "git_commit", "base_commit")) {
      $val = $pub.$field
      if ($null -ne $val -and -not [string]::IsNullOrWhiteSpace([string]$val)) {
        $candShas += ([string]$val).Trim()
      }
    }

    if ($pubRunId -eq $ExpectedRunId) {
      # If remote explicitly publishes a commit SHA that contradicts pending_commit, do not treat as confirmed
      if (-not [string]::IsNullOrWhiteSpace($PendingCommit) -and -not [string]::IsNullOrWhiteSpace([string]$pub.commit)) {
        if (-not (Test-CommitIncluded -PendingCommit $PendingCommit -CandidateSha ([string]$pub.commit))) {
          return @{ state = "advanced_unverified"; pub_run_id = $pubRunId; matched_sha = "" }
        }
      }
      return @{ state = "confirmed"; pub_run_id = $pubRunId; matched_sha = $PendingCommit }
    }

    if ($pubRunId -gt $ExpectedRunId) {
      # NEVER mark completed solely because pub_run_id > ExpectedRunId!
      # Require explicit commit ancestry proof that the newer public release includes pending_commit.
      foreach ($sha in $candShas) {
        if (Test-CommitIncluded -PendingCommit $PendingCommit -CandidateSha $sha) {
          return @{ state = "superseded"; pub_run_id = $pubRunId; matched_sha = $sha }
        }
      }
      return @{ state = "advanced_unverified"; pub_run_id = $pubRunId; matched_sha = "" }
    }

    return @{ state = "waiting"; pub_run_id = $pubRunId; matched_sha = "" }
  } catch {
    return @{ state = "waiting"; pub_run_id = 0; matched_sha = "" }
  }
}

function Wait-PublicReleaseConfirm([int]$ExpectedRunId, [string]$PendingCommit) {
  if ($ExpectedRunId -le 0) {
    return @{ state = "invalid"; pub_run_id = 0; matched_sha = "" }
  }
  $lastRes = @{ state = "waiting"; pub_run_id = 0; matched_sha = "" }
  for ($i = 0; $i -lt $ConfirmAttempts; $i++) {
    if ($ConfirmIntervalSeconds -gt 0) {
      Start-Sleep -Seconds $ConfirmIntervalSeconds
    }
    $lastRes = Resolve-PublicReleaseStatus -ExpectedRunId $ExpectedRunId -PendingCommit $PendingCommit
    if ($lastRes.state -eq "confirmed" -or $lastRes.state -eq "superseded") {
      return $lastRes
    }
    if ($lastRes.state -eq "advanced_unverified") {
      return $lastRes
    }
  }
  return $lastRes
}

Write-Host "[센서 시작] $SignalUrl 감시 중 (주기 ${PollSeconds}초 · 쿨다운 ${MinCooldownMinutes}분 · 일 ${MaxDailyPublishes}회 · 월 ${MaxMonthlyPublishes}회 예산)"

try {
  while ($true) {
    $sleepSec = $PollSeconds
    try {
      $st = Get-SensorState
      $nowEpoch = [int][DateTimeOffset]::UtcNow.ToUnixTimeSeconds()

      # 1) Pending deploy recovery / verification: re-check public release.json WITHOUT triggering a duplicate build!
      $hasPending = ([int]$st.pending_run_id -gt 0 -and [int]$st.pending_req -gt 0 -and -not [string]::IsNullOrWhiteSpace([string]$st.pending_status))
      if ($hasPending) {
        # Crash recovery: if process stopped during 'pushing', capture new HEAD if commit already happened
        if ($st.pending_status -eq "pushing" -and [string]::IsNullOrWhiteSpace([string]$st.pending_commit)) {
          $curHead = Get-GitHeadSha
          if (-not [string]::IsNullOrWhiteSpace($curHead) -and $curHead -ne [string]$st.pending_base_commit) {
            $st.pending_commit = $curHead
            $st.pending_status = "verifying"
            Save-SensorState $st
          }
        }

        $res = Resolve-PublicReleaseStatus -ExpectedRunId ([int]$st.pending_run_id) -PendingCommit ([string]$st.pending_commit)
        if ($res.state -eq "confirmed") {
          $st.last_handled_req = [int]$st.pending_req
          $st.last_resolution = "confirmed"
          $st.superseded_by_run_id = 0
          $st.consecutive_failures = 0
          Clear-PendingState $st
          Save-SensorState $st
          Write-Host "$(Get-Date -Format 'HH:mm:ss') [완료] 대기 중이던 배포 공개 반영 확인됨 (run_id=$($res.pub_run_id) · last_handled_req=$($st.last_handled_req))"
          # Fall through immediately to check for any newer signal in this same poll cycle!
        } elseif ($res.state -eq "superseded") {
          $st.last_handled_req = [int]$st.pending_req
          $st.last_resolution = "superseded"
          $st.superseded_by_run_id = [int]$res.pub_run_id
          $st.consecutive_failures = 0
          Clear-PendingState $st
          Save-SensorState $st
          Write-Host "$(Get-Date -Format 'HH:mm:ss') [대체 완료/superseded] 공개 run_id=$($res.pub_run_id)가 커밋 $($res.matched_sha) 포함 확인 — 신규 신호 감시 즉시 재개"
          # Fall through immediately to check for any newer signal in this same poll cycle!
        } elseif ($res.state -eq "advanced_unverified") {
          $st.pending_mismatch_checks = [int]$st.pending_mismatch_checks + 1
          $elapsedPendingMin = if ([int]$st.pending_started_epoch -gt 0) { [math]::Floor(($nowEpoch - [int]$st.pending_started_epoch) / 60) } else { 0 }
          if ([int]$st.pending_mismatch_checks -ge $MaxMismatchChecks -or $elapsedPendingMin -ge $PendingTimeoutMinutes) {
            $st.last_resolution = "superseded_unverified"
            $st.superseded_by_run_id = [int]$res.pub_run_id
            Clear-PendingState $st
            Save-SensorState $st
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [경고/미증명 종결] 공개 run_id=$($res.pub_run_id) 커밋 포함 미증명($($MaxMismatchChecks)회) — 거짓 완료 없이 대기 해제"
          } else {
            Save-SensorState $st
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [경고/검증보류] 공개 run_id=$($res.pub_run_id) > 기대 $($st.pending_run_id) 이지만 커밋 포함 미증명 ($($st.pending_mismatch_checks)/$MaxMismatchChecks)"
            if ($Once) { break }
            Start-Sleep -Seconds $sleepSec
            continue
          }
        } else {
          $elapsedPendingMin = if ([int]$st.pending_started_epoch -gt 0) { [math]::Floor(($nowEpoch - [int]$st.pending_started_epoch) / 60) } else { 0 }
          if ($elapsedPendingMin -ge $PendingTimeoutMinutes) {
            $st.last_resolution = "verify_timeout"
            Clear-PendingState $st
            Save-SensorState $st
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [경고/시간초과] 공개 run_id 반영 대기 ${PendingTimeoutMinutes}분 초과 — 거짓 완료 없이 대기 해제"
          } else {
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [대기/pending] 공개 run_id=$($st.pending_run_id) 반영 재확인 중 (이중 빌드 없음)"
            if ($Once) { break }
            Start-Sleep -Seconds $sleepSec
            continue
          }
        }
      }

      if (-not (Test-KrxMarketWindow)) {
        if ($Once) { break }
        Start-Sleep -Seconds $PollSeconds
        continue
      }

      $resp = Invoke-RestMethod -Uri $SignalUrl -Method Get -TimeoutSec 10
      if ($resp.enabled -eq $true -and [int]$resp.requested_at -gt 0) {
        $nowEpoch = [int][DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
        $elapsedMin = [math]::Floor(($nowEpoch - [int]$st.last_publish_epoch) / 60)

        if ([int]$resp.requested_at -gt [int]$st.last_handled_req) {
          if ([int]$st.month_publishes -ge $MaxMonthlyPublishes) {
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [예산 초과] 월간 자동 배포 상한($MaxMonthlyPublishes회) 도달 — 09:00 정기 발행 예산 보존"
          } elseif ([int]$st.day_publishes -ge $MaxDailyPublishes) {
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [예산 초과] 일일 자동 배포 상한($MaxDailyPublishes회) 도달"
          } elseif ($elapsedMin -lt $MinCooldownMinutes -and [int]$st.last_publish_epoch -gt 0) {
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
              $expectedRunId = Get-LocalExpectedRunId
              if ($expectedRunId -le 0) {
                # Refuse to push when expected run_id is missing/invalid — prevents blind duplicate pushes!
                $st.consecutive_failures = [int]$st.consecutive_failures + 1
                $st.last_resolution = "missing_expected_run_id"
                Save-SensorState $st
                $sleepSec = [math]::Min(600, $PollSeconds * [math]::Pow(2, [math]::Min(4, $st.consecutive_failures)))
                Write-Host "$(Get-Date -Format 'HH:mm:ss') [오류] 유효한 로컬 run_id를 찾지 못해 push 중단 — ${sleepSec}초 백오프"
              } else {
                # ATOMIC PRE-PUSH RESERVATION: persist pending_req, pending_run_id, base_commit, and budget BEFORE pushing!
                $baseCommit = Get-GitHeadSha
                $prevLastPublish = [int]$st.last_publish_epoch
                $st.last_publish_epoch = [int][DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
                $st.day_publishes = [int]$st.day_publishes + 1
                $st.month_publishes = [int]$st.month_publishes + 1
                $st.pending_req = [int]$resp.requested_at
                $st.pending_run_id = $expectedRunId
                $st.pending_base_commit = $baseCommit
                $st.pending_commit = ""
                $st.pending_status = "pushing"
                $st.pending_started_epoch = $st.last_publish_epoch
                $st.pending_mismatch_checks = 0
                Save-SensorState $st

                & (Join-Path $PSScriptRoot "publish_todaykospi.ps1")
                $rcPub = $LASTEXITCODE
                $headAfter = Get-GitHeadSha

                if ($rcPub -eq 0) {
                  # Immediately persist exact pushed commit & 'verifying' status BEFORE waiting on Cloudflare!
                  $st.pending_commit = $headAfter
                  $st.pending_status = "verifying"
                  Save-SensorState $st

                  $confirmRes = Wait-PublicReleaseConfirm -ExpectedRunId $expectedRunId -PendingCommit $headAfter
                  if ($confirmRes.state -eq "confirmed") {
                    $st.last_handled_req = [int]$resp.requested_at
                    $st.last_resolution = "confirmed"
                    $st.superseded_by_run_id = 0
                    $st.consecutive_failures = 0
                    Clear-PendingState $st
                    Save-SensorState $st
                    Write-Host "$(Get-Date -Format 'HH:mm:ss') [완료] 공개 반영 확인 완료 (run_id=$expectedRunId · 월 누적 $($st.month_publishes)/$MaxMonthlyPublishes)"
                  } elseif ($confirmRes.state -eq "superseded") {
                    $st.last_handled_req = [int]$resp.requested_at
                    $st.last_resolution = "superseded"
                    $st.superseded_by_run_id = [int]$confirmRes.pub_run_id
                    $st.consecutive_failures = 0
                    Clear-PendingState $st
                    Save-SensorState $st
                    Write-Host "$(Get-Date -Format 'HH:mm:ss') [대체 완료/superseded] 공개 run_id=$($confirmRes.pub_run_id)가 커밋 포함 확인"
                  } else {
                    if ($confirmRes.state -eq "advanced_unverified") {
                      $st.pending_mismatch_checks = [int]$st.pending_mismatch_checks + 1
                    }
                    Save-SensorState $st
                    Write-Host "$(Get-Date -Format 'HH:mm:ss') [pending] push 완료(예산 차감 $($st.month_publishes)/$MaxMonthlyPublishes) — 공개 run_id=$expectedRunId 미확인, 다음 주기에 재확인(이중 빌드 없음)"
                  }
                } else {
                  # If publish failed cleanly before any commit/push (HEAD unchanged or non-git mock), refund reserved budget
                  if ([string]::IsNullOrWhiteSpace($baseCommit) -or $headAfter -eq $baseCommit) {
                    $st.day_publishes = [math]::Max(0, [int]$st.day_publishes - 1)
                    $st.month_publishes = [math]::Max(0, [int]$st.month_publishes - 1)
                    $st.last_publish_epoch = $prevLastPublish
                    Clear-PendingState $st
                  } else {
                    # Commit moved -> keep budget charged and verify on next cycle instead of blind re-push
                    $st.pending_commit = $headAfter
                    $st.pending_status = "verifying"
                  }
                  $st.consecutive_failures = [int]$st.consecutive_failures + 1
                  Save-SensorState $st
                  $sleepSec = [math]::Min(600, $PollSeconds * [math]::Pow(2, [math]::Min(4, $st.consecutive_failures)))
                  Write-Host "$(Get-Date -Format 'HH:mm:ss') [오류] publish 실패(exit $rcPub) — ${sleepSec}초 백오프"
                }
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
