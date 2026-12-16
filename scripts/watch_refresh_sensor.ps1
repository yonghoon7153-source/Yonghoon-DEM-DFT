<#
.SYNOPSIS
  방문자 트래픽 기반 온디맨드 자동 갱신 센서 (단일 뮤텍스 + 원자적 선예약 검증 + 커밋 출처/조상 검증 + 동일 요청 중복 발행 차단).

.DESCRIPTION
  1) 단일 인스턴스 Mutex(Global\KRXReboundDesk_RefreshWatcher)로 중복 워처 실행을 원천 차단합니다.
  2) 60초마다 https://todaykospi.bmlwork.kr/api/refresh-signal 에 아웃바운드 GET만 보냅니다
     (인바운드 포트 개방 0개 · PC IP 노출 없음).
  3) push 전에 기대 run_id(> 0) 검증 및 pending/예산 예약 상태 파일의 원자 저장·재읽기 검증을 수행합니다.
     상태 파일 저장·교체에 실패하면 publisher를 호출하지 않고 즉시 중단합니다.
  4) 프로세스 재시작 시 무관한 HEAD 이동을 해당 요청의 배포로 오인하지 않고,
     커밋 트리(release.json의 run_id) 또는 커밋 메시지([run_id=... req=...])로 원래 배포 커밋을 식별합니다.
  5) 공개 반영이 31분 이상 지연돼도 동일 요청(requested_at <= last_pushed_req)은 재발행하지 않고
     원격 /api/release.json 확인만 유지합니다.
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
  [switch]$Once,
  [switch]$DryRun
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

$exitCode = 0
$fatalStop = $false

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
    last_pushed_req = 0
    last_pushed_run_id = 0
    last_pushed_commit = ""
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
  if (Test-Path $StatePath -PathType Leaf) {
    try {
      $raw = Get-Content $StatePath -Raw -Encoding UTF8 -ErrorAction Stop
      if (-not [string]::IsNullOrWhiteSpace($raw)) {
        $s = $raw | ConvertFrom-Json -ErrorAction Stop
        if ($null -ne $s) {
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
        }
      }
    } catch {}
  }
  return $def
}

function Save-SensorState($obj) {
  if ($DryRun) {
    Write-Host "$(Get-Date -Format 'HH:mm:ss') [DryRun] 상태 파일 저장 생략 ($StatePath)"
    return
  }
  $dir = Split-Path -Parent $StatePath
  if (!(Test-Path $dir)) {
    New-Item -ItemType Directory -Force -Path $dir -ErrorAction Stop | Out-Null
  }
  if (Test-Path $StatePath -PathType Container) {
    throw "Sensor state path is a directory, cannot replace: $StatePath"
  }
  $tmp = "$StatePath.$PID.tmp"
  try {
    $json = $obj | ConvertTo-Json -Depth 4
    Set-Content -Path $tmp -Value $json -Encoding UTF8 -ErrorAction Stop
    Move-Item -Path $tmp -Destination $StatePath -Force -ErrorAction Stop
    # Read-back verification to prove reservation actually landed on disk
    $check = Get-Content -Path $StatePath -Raw -Encoding UTF8 -ErrorAction Stop | ConvertFrom-Json -ErrorAction Stop
    if ($null -eq $check -or [int]$check.pending_req -ne [int]$obj.pending_req -or [int]$check.day_publishes -ne [int]$obj.day_publishes) {
      throw "Sensor state read-back mismatch after atomic replace"
    }
  } catch {
    if (Test-Path $tmp) {
      Remove-Item -Path $tmp -Force -ErrorAction SilentlyContinue
    }
    throw
  }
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

function Find-ProvenDeployCommit([string]$BaseSha, [int]$ExpectedRunId, [int]$PendingReq) {
  if ($ExpectedRunId -le 0) { return "" }
  try {
    $commits = @()
    if (-not [string]::IsNullOrWhiteSpace($BaseSha) -and ($BaseSha -match '^[0-9a-fA-F]{7,40}$')) {
      $commits = @(& git -C $Root log --format=%H "${BaseSha}..HEAD" 2>$null)
    } else {
      $commits = @(& git -C $Root log -n 10 --format=%H HEAD 2>$null)
    }
    foreach ($rawC in $commits) {
      if ($null -eq $rawC) { continue }
      $c = ([string]$rawC).Trim().ToLower()
      if (-not ($c -match '^[0-9a-f]{7,40}$')) { continue }

      # 1) When PendingReq > 0, STRICTLY require BOTH run_id AND req provenance match!
      #    Never accept a commit from another request (e.g. req=777) or a maintenance-only commit inheriting release.json.
      $msg = (@(& git -C $Root log -1 --format=%B $c 2>$null) -join "`n")
      if ($PendingReq -gt 0) {
        if (($msg -match "run_id=${ExpectedRunId}\b") -and ($msg -match "req=${PendingReq}\b")) {
          return $c
        }
        continue
      }

      # 2) Only when PendingReq == 0: require the commit itself to have MODIFIED a release manifest matching run_id!
      $changedFiles = @(& git -C $Root diff-tree --no-commit-id --name-only -r $c 2>$null | ForEach-Object { ([string]$_).Trim() })
      foreach ($treePath in @("data/latest/release.json", "webapp/dist/api/release.json")) {
        if ($changedFiles -contains $treePath) {
          $rawRel = (@(& git -C $Root show "${c}:${treePath}" 2>$null) -join "`n")
          if (-not [string]::IsNullOrWhiteSpace($rawRel)) {
            try {
              $relObj = $rawRel | ConvertFrom-Json
              if ([int]$relObj.run_id -eq $ExpectedRunId) {
                return $c
              }
            } catch {}
          }
        }
      }
    }
  } catch {}
  return ""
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
    if ($DryRun) { return $false }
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
    if ($lastRes.state -eq "confirmed" -or $lastRes.state -eq "superseded" -or $lastRes.state -eq "advanced_unverified") {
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
        # Crash recovery during 'pushing': ONLY bind a commit proven by BOTH run_id AND req provenance!
        if ($st.pending_status -eq "pushing" -and [string]::IsNullOrWhiteSpace([string]$st.pending_commit)) {
          $provenSha = Find-ProvenDeployCommit -BaseSha ([string]$st.pending_base_commit) -ExpectedRunId ([int]$st.pending_run_id) -PendingReq ([int]$st.pending_req)
          if (-not [string]::IsNullOrWhiteSpace($provenSha)) {
            $st.pending_commit = $provenSha
            $st.last_pushed_commit = $provenSha
            $st.pending_status = "verifying"
            Save-SensorState $st
          }
        }

        # If STILL 'pushing' with NO proven commit (crash before commit creation), NEVER falsely confirm/supersede!
        if ($st.pending_status -eq "pushing" -and [string]::IsNullOrWhiteSpace([string]$st.pending_commit)) {
          $probe = Resolve-PublicReleaseStatus -ExpectedRunId ([int]$st.pending_run_id) -PendingCommit ""
          if ($probe.pub_run_id -ge [int]$st.pending_run_id) {
            $st.last_resolution = "external_run_observed"
            $st.superseded_by_run_id = [int]$probe.pub_run_id
          } else {
            $st.last_resolution = "uncommitted_push_interrupted"
          }
          $st.pending_mismatch_checks = [int]$st.pending_mismatch_checks + 1
          $elapsedPendingMin = if ([int]$st.pending_started_epoch -gt 0) { [math]::Floor(($nowEpoch - [int]$st.pending_started_epoch) / 60) } else { 0 }
          if ([int]$st.pending_mismatch_checks -ge $MaxMismatchChecks -or $elapsedPendingMin -ge $PendingTimeoutMinutes) {
            Clear-PendingState $st
            Save-SensorState $st
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [경고/미증명 중단] 요청=$($st.last_pushed_req) 커밋 증거 없음(외부 run=$($probe.pub_run_id)) — 거짓 완료 없이 대기 해제"
          } else {
            Save-SensorState $st
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [경고/커밋 미증명] 요청=$($st.pending_req) run=$($st.pending_run_id) 배포 커밋 미확인 — 거짓 완료 보류 ($($st.pending_mismatch_checks)/$MaxMismatchChecks)"
            if ($Once) { break }
            Start-Sleep -Seconds $sleepSec
            continue
          }
        } else {
        $res = Resolve-PublicReleaseStatus -ExpectedRunId ([int]$st.pending_run_id) -PendingCommit ([string]$st.pending_commit)
        if ($res.state -eq "confirmed") {
          $st.last_handled_req = [math]::Max([int]$st.last_handled_req, [int]$st.pending_req)
          $st.last_resolution = "confirmed"
          $st.superseded_by_run_id = 0
          $st.consecutive_failures = 0
          Clear-PendingState $st
          Save-SensorState $st
          Write-Host "$(Get-Date -Format 'HH:mm:ss') [완료] 대기 중이던 배포 공개 반영 확인됨 (run_id=$($res.pub_run_id) · last_handled_req=$($st.last_handled_req))"
          # Fall through immediately to check for any newer signal in this same poll cycle!
        } elseif ($res.state -eq "superseded") {
          $st.last_handled_req = [math]::Max([int]$st.last_handled_req, [int]$st.pending_req)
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
            # Release pending loop guard WITHOUT clearing last_pushed_req so the SAME signal is NEVER double-pushed!
            $st.last_resolution = "verify_timeout"
            Clear-PendingState $st
            Save-SensorState $st
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [경고/지연 확인] 공개 run_id 반영 대기 ${PendingTimeoutMinutes}분 경과 — 동일 요청 재발행 차단 유지, 원격 확인 계속"
          } else {
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [대기/pending] 공개 run_id=$($st.pending_run_id) 반영 재확인 중 (이중 빌드 없음)"
            if ($Once) { break }
            Start-Sleep -Seconds $sleepSec
            continue
          }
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
        $reqTs = [int]$resp.requested_at
        $nowEpoch = [int][DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
        $elapsedMin = [math]::Floor(($nowEpoch - [int]$st.last_publish_epoch) / 60)

        if ($reqTs -gt [int]$st.last_handled_req) {
          # Guard against 31+ minute delayed rollout: NEVER re-push a request that was ALREADY pushed!
          if ($reqTs -le [int]$st.last_pushed_req -and [int]$st.last_pushed_run_id -gt 0) {
            if ([string]::IsNullOrWhiteSpace([string]$st.last_pushed_commit) -and ($st.last_resolution -eq "external_run_observed" -or $st.last_resolution -eq "uncommitted_push_interrupted")) {
              Write-Host "$(Get-Date -Format 'HH:mm:ss') [보류/커밋 미증명] 요청($reqTs) 배포 커밋 증거 없음 — 거짓 완료 및 중복 push 차단"
            } else {
              $delayedRes = Resolve-PublicReleaseStatus -ExpectedRunId ([int]$st.last_pushed_run_id) -PendingCommit ([string]$st.last_pushed_commit)
              if (($delayedRes.state -eq "confirmed" -or $delayedRes.state -eq "superseded") -and -not [string]::IsNullOrWhiteSpace([string]$st.last_pushed_commit)) {
                $st.last_handled_req = [math]::Max([int]$st.last_handled_req, [int]$st.last_pushed_req)
                $st.last_resolution = $delayedRes.state
                $st.superseded_by_run_id = if ($delayedRes.state -eq "superseded") { [int]$delayedRes.pub_run_id } else { 0 }
                $st.consecutive_failures = 0
                Save-SensorState $st
                Write-Host "$(Get-Date -Format 'HH:mm:ss') [지연 반영 확인] 기발행 요청($reqTs · run_id=$($st.last_pushed_run_id)) 공개 반영 완료($($delayedRes.state))"
              } else {
                Write-Host "$(Get-Date -Format 'HH:mm:ss') [지연 대기] 요청($reqTs)은 이미 run_id=$($st.last_pushed_run_id)로 발행됨 — 중복 push 없이 공개 반영만 재확인"
              }
            }
          } elseif ([int]$st.month_publishes -ge $MaxMonthlyPublishes) {
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [예산 초과] 월간 자동 배포 상한($MaxMonthlyPublishes회) 도달 — 09:00 정기 발행 예산 보존"
          } elseif ([int]$st.day_publishes -ge $MaxDailyPublishes) {
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [예산 초과] 일일 자동 배포 상한($MaxDailyPublishes회) 도달"
          } elseif ($elapsedMin -lt $MinCooldownMinutes -and [int]$st.last_publish_epoch -gt 0) {
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [대기] 새 방문자 신호 감지되었으나 쿨다운 중 (${elapsedMin}/${MinCooldownMinutes}분)"
          } elseif ($DryRun) {
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [DryRun] 방문자 갱신 신호 감지(req=$reqTs · 예산 일 $($st.day_publishes)/$MaxDailyPublishes · 월 $($st.month_publishes)/$MaxMonthlyPublishes) — run_daily/publish/상태저장 모두 생략"
          } else {
            Write-Host "$(Get-Date -Format 'HH:mm:ss') [트리거] 장중 방문자 갱신 신호 감지 (예산 일 $($st.day_publishes)/$MaxDailyPublishes · 월 $($st.month_publishes)/$MaxMonthlyPublishes)"
            & (Join-Path $PSScriptRoot "run_daily.ps1") -Fast
            $rcRun = $LASTEXITCODE
            if ($rcRun -eq 2) {
              Write-Host "$(Get-Date -Format 'HH:mm:ss') [대기] 다른 배치가 실행 중(exit 2) — 다음 주기에 재확인"
            } elseif ($rcRun -ne 0) {
              $st.consecutive_failures = [int]$st.consecutive_failures + 1
              try { Save-SensorState $st } catch {}
              $sleepSec = [math]::Min(600, $PollSeconds * [math]::Pow(2, [math]::Min(4, $st.consecutive_failures)))
              Write-Host "$(Get-Date -Format 'HH:mm:ss') [오류] run_daily 실패(exit $rcRun) — ${sleepSec}초 백오프"
            } else {
              $expectedRunId = Get-LocalExpectedRunId
              if ($expectedRunId -le 0) {
                $st.consecutive_failures = [int]$st.consecutive_failures + 1
                $st.last_resolution = "missing_expected_run_id"
                try { Save-SensorState $st } catch {}
                $sleepSec = [math]::Min(600, $PollSeconds * [math]::Pow(2, [math]::Min(4, $st.consecutive_failures)))
                Write-Host "$(Get-Date -Format 'HH:mm:ss') [오류] 유효한 로컬 run_id를 찾지 못해 push 중단 — ${sleepSec}초 백오프"
              } else {
                # ATOMIC PRE-PUSH RESERVATION: MUST succeed and verify on disk BEFORE calling publisher!
                $baseCommit = Get-GitHeadSha
                $prevLastPublish = [int]$st.last_publish_epoch
                $prevLastPushedReq = [int]$st.last_pushed_req
                $prevLastPushedRun = [int]$st.last_pushed_run_id
                $prevLastPushedCommit = [string]$st.last_pushed_commit

                $st.last_publish_epoch = [int][DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
                $st.day_publishes = [int]$st.day_publishes + 1
                $st.month_publishes = [int]$st.month_publishes + 1
                $st.last_pushed_req = $reqTs
                $st.last_pushed_run_id = $expectedRunId
                $st.last_pushed_commit = ""
                $st.pending_req = $reqTs
                $st.pending_run_id = $expectedRunId
                $st.pending_base_commit = $baseCommit
                $st.pending_commit = ""
                $st.pending_status = "pushing"
                $st.pending_started_epoch = $st.last_publish_epoch
                $st.pending_mismatch_checks = 0

                $reservedOk = $false
                try {
                  Save-SensorState $st
                  $reservedOk = $true
                } catch {
                  Write-Host "$(Get-Date -Format 'HH:mm:ss') [치명/중단] 예약 상태 파일 원자 저장 실패 — push 호출 및 상시 루프 전면 중단: $($_.Exception.Message)"
                  $exitCode = 1
                  $fatalStop = $true
                }

                if ($reservedOk) {
                  $pubMsg = "deploy(todaykospi): visitor refresh [run_id=$expectedRunId req=$reqTs]"
                  & (Join-Path $PSScriptRoot "publish_todaykospi.ps1") -Message $pubMsg
                  $rcPub = $LASTEXITCODE
                  # Strictly require BOTH (run_id, req) commit provenance — NEVER adopt an unrelated HEAD commit!
                  $provenCommit = Find-ProvenDeployCommit -BaseSha $baseCommit -ExpectedRunId $expectedRunId -PendingReq $reqTs
                  $headAfter = Get-GitHeadSha

                  if ($rcPub -eq 0) {
                    if ([string]::IsNullOrWhiteSpace($provenCommit)) {
                      # Publisher exited 0 without producing a commit for (run_id, req) (e.g. no-op after another request published)
                      $probe = Resolve-PublicReleaseStatus -ExpectedRunId $expectedRunId -PendingCommit ""
                      $st.pending_commit = ""
                      $st.last_pushed_commit = ""
                      if ($probe.pub_run_id -ge $expectedRunId) {
                        $st.last_resolution = "external_run_observed"
                        $st.superseded_by_run_id = [int]$probe.pub_run_id
                      } else {
                        $st.last_resolution = "uncommitted_push_interrupted"
                        $st.superseded_by_run_id = 0
                      }
                      Clear-PendingState $st
                      Save-SensorState $st
                      Write-Host "$(Get-Date -Format 'HH:mm:ss') [외부 판본/무커밋] publisher 종료(0)지만 (run_id=$expectedRunId, req=$reqTs) 커밋 없음 — last_resolution=$($st.last_resolution), last_handled_req 유지($($st.last_handled_req))"
                    } else {
                      $st.pending_commit = $provenCommit
                      $st.last_pushed_commit = $provenCommit
                      $st.pending_status = "verifying"
                      Save-SensorState $st

                      $confirmRes = Wait-PublicReleaseConfirm -ExpectedRunId $expectedRunId -PendingCommit $provenCommit
                      if ($confirmRes.state -eq "confirmed") {
                        $st.last_handled_req = [math]::Max([int]$st.last_handled_req, $reqTs)
                        $st.last_resolution = "confirmed"
                        $st.superseded_by_run_id = 0
                        $st.consecutive_failures = 0
                        Clear-PendingState $st
                        Save-SensorState $st
                        Write-Host "$(Get-Date -Format 'HH:mm:ss') [완료] 공개 반영 확인 완료 (run_id=$expectedRunId · 월 누적 $($st.month_publishes)/$MaxMonthlyPublishes)"
                      } elseif ($confirmRes.state -eq "superseded") {
                        $st.last_handled_req = [math]::Max([int]$st.last_handled_req, $reqTs)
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
                    }
                  } else {
                    # Publish failed: if NO proven commit was created (HEAD unchanged or non-git mock), refund reservation cleanly
                    if ([string]::IsNullOrWhiteSpace($provenCommit) -and ([string]::IsNullOrWhiteSpace($baseCommit) -or $headAfter -eq $baseCommit)) {
                      $st.day_publishes = [math]::Max(0, [int]$st.day_publishes - 1)
                      $st.month_publishes = [math]::Max(0, [int]$st.month_publishes - 1)
                      $st.last_publish_epoch = $prevLastPublish
                      $st.last_pushed_req = $prevLastPushedReq
                      $st.last_pushed_run_id = $prevLastPushedRun
                      $st.last_pushed_commit = $prevLastPushedCommit
                      Clear-PendingState $st
                    } else {
                      $st.pending_commit = $provenCommit
                      $st.last_pushed_commit = $provenCommit
                      $st.pending_status = "verifying"
                    }
                    $st.consecutive_failures = [int]$st.consecutive_failures + 1
                    try { Save-SensorState $st } catch {}
                    $sleepSec = [math]::Min(600, $PollSeconds * [math]::Pow(2, [math]::Min(4, $st.consecutive_failures)))
                    Write-Host "$(Get-Date -Format 'HH:mm:ss') [오류] publish 실패(exit $rcPub) — ${sleepSec}초 백오프"
                  }
                }
              }
            }
          }
        }
      }
    } catch {
      Write-Host "$(Get-Date -Format 'HH:mm:ss') [경고] 센서 처리 오류: $($_.Exception.Message)"
      if ($Once) { $exitCode = 1 }
    }

    if ($fatalStop -or $Once) { break }
    Start-Sleep -Seconds $sleepSec
  }
} finally {
  try { $mutex.ReleaseMutex() } catch {}
  $mutex.Dispose()
}
exit $exitCode
