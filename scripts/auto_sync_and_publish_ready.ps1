<#
.SYNOPSIS
  국장 반등 데스크 무인 자동 동기화·재수집·배포 워커 (Windows 작업 스케줄러 5분 주기 실행).

.DESCRIPTION
  1) 단일 인스턴스 Mutex(Global\KRXReboundDesk_AutoSyncPublish)로 중복 실행을 원천 차단합니다.
  2) data\comics\YYYY-MM-DD\ready_for_codex.json 중 최신 날짜를 읽어 comic_sha256·briefing_sha256을
     실제 디스크 파일 해시와 교차 검증합니다(반쯤 쓰인 파일 배포 원천 차단).
  3) 개장 직후(09:00:01) 미집계 스냅샷 방어: 평일 09:02 이후 snapshot.json의 거래일이 오늘이 아니거나
     KOSPI 등락 종목 수 합계가 0이면 자동으로 run_daily.ps1(검수 완료 AI 카드·만화 보존)을 실행합니다
     (하루 최대 2회 · 15분 쿨다운 · 락 점유 exit 2 시 시도 횟수 미차감).
  4) 검수 완료 AI 카드 자동 승격: data\comics\YYYY-MM-DD\briefing_YYYY-MM-DD.json은 검수 완료인데
     활성 릴리스 briefing.json이 미검수 상태면 run_daily.ps1 -Fast로 새 불변 릴리스를 원자 승격합니다.
  5) 평일 장 마감 확정 자동 배포: 평일 15:45 이후 하루 1회 run_daily.ps1 + publish_todaykospi.ps1을 자동 실행해
     공식 종가·확정 수급·4,396종목 최종 일봉을 반영합니다(오늘 AI 카드·6컷 만화 유지).
  6) 미전송 로컬 커밋(origin/todaykospi..HEAD > 0) 또는 일시 오류 시 다음 5분 주기에 실패한 단계만 자동 재시도합니다.
#>
param(
  [string]$Date = "",
  [switch]$Force,
  [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Py = Join-Path $Root ".venv\Scripts\python.exe"
$ComicsDir = Join-Path $Root "data\comics"
$UsComicsDir = Join-Path $Root "data\us\comics"
$StatePath = Join-Path $Root "data\auto_sync_publish_state.json"
$LogDir = Join-Path $Root "data\logs"
$LogPath = Join-Path $LogDir "auto_sync_publish.log"
$MutexName = "Global\KRXReboundDesk_AutoSyncPublish"

function Write-AutoLog([string]$Level, [string]$Msg) {
  $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
  $line = "[$ts] [$Level] $Msg"
  Write-Host $line
  try {
    if (-not (Test-Path $LogDir)) {
      New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
    }
    if ((Test-Path $LogPath) -and ((Get-Item $LogPath).Length -gt 524288)) {
      $tail = Get-Content -Path $LogPath -Tail 400 -Encoding UTF8
      Set-Content -Path $LogPath -Value $tail -Encoding UTF8
    }
    Add-Content -Path $LogPath -Value $line -Encoding UTF8
  } catch {}
}

function Get-FileSha256Lower([string]$FilePath) {
  return (Get-FileHash -Path $FilePath -Algorithm SHA256).Hash.ToLower()
}

function Get-ActiveReleaseDir {
  $ptrPath = Join-Path $Root "data\current_release.json"
  if (Test-Path $ptrPath -PathType Leaf) {
    try {
      $ptr = Get-Content -Path $ptrPath -Raw -Encoding UTF8 | ConvertFrom-Json
      if (-not [string]::IsNullOrWhiteSpace([string]$ptr.release_dir)) {
        $cand = Join-Path (Join-Path $Root "data\releases") ([string]$ptr.release_dir)
        if (Test-Path $cand -PathType Container) {
          return $cand
        }
      }
    } catch {}
  }
  return (Join-Path $Root "data\latest")
}

function Get-UsActiveReleaseDir {
  $ptrPath = Join-Path $Root "data\us\current_release.json"
  if (Test-Path $ptrPath -PathType Leaf) {
    try {
      $ptr = Get-Content -Path $ptrPath -Raw -Encoding UTF8 | ConvertFrom-Json
      if (-not [string]::IsNullOrWhiteSpace([string]$ptr.release_dir)) {
        $cand = Join-Path (Join-Path $Root "data\us\releases") ([string]$ptr.release_dir)
        if (Test-Path $cand -PathType Container) {
          return $cand
        }
      }
    } catch {}
  }
  return (Join-Path $Root "data\us\latest")
}

function Get-UsActiveRunId {
  $ptrPath = Join-Path $Root "data\us\current_release.json"
  if (Test-Path $ptrPath -PathType Leaf) {
    try {
      $ptr = Get-Content -Path $ptrPath -Raw -Encoding UTF8 | ConvertFrom-Json
      if ($null -ne $ptr.run_id) { return [int]$ptr.run_id }
    } catch {}
  }
  return 0
}

function Load-State {
  $def = [pscustomobject]@{
    synced_fingerprint = ""
    synced_date = ""
    synced_at = ""
    published_fingerprint = ""
    published_date = ""
    published_at = ""
    us_synced_fingerprint = ""
    us_synced_date = ""
    us_published_fingerprint = ""
    us_published_date = ""
    us_published_run_id = 0
    us_refresh_date = ""
    us_daily_published_date = ""
    us_promoted_briefing_sha = ""
    re_inbox_sha = ""
    re_refresh_date = ""
    re_published_run_id = 0
    re_synced_fingerprint = ""
    publish_pending = $false
    stale_macro_date = ""
    stale_macro_attempts = 0
    stale_macro_successes = 0
    stale_macro_last_epoch = 0
    stale_macro_last_failed = $false
    close_refresh_date = ""
    close_refresh_at = ""
    close_published_date = ""
    last_error = ""
  }
  if (Test-Path $StatePath -PathType Leaf) {
    try {
      $raw = Get-Content -Path $StatePath -Raw -Encoding UTF8
      if (-not [string]::IsNullOrWhiteSpace($raw)) {
        $obj = $raw | ConvertFrom-Json
        foreach ($p in $def.PSObject.Properties) {
          if ($null -eq $obj.PSObject.Properties[$p.Name]) {
            $obj | Add-Member -NotePropertyName $p.Name -NotePropertyValue $p.Value -Force
          }
        }
        return $obj
      }
    } catch {}
  }
  return $def
}

function Save-State($obj) {
  $tmp = "$StatePath.$PID.tmp"
  $json = $obj | ConvertTo-Json -Depth 4
  Set-Content -Path $tmp -Value $json -Encoding UTF8
  Move-Item -Path $tmp -Destination $StatePath -Force
}

function Test-BriefingAudited([string]$Path, [string]$ExpectedDate) {
  if (-not (Test-Path $Path -PathType Leaf)) { return $false }
  try {
    $b = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
    if ([string]$b.date -ne $ExpectedDate) { return $false }
    $topics = @($b.hot_topics)
    if ($topics.Count -le 0) { return $false }
    foreach ($t in $topics) {
      if ([string]::IsNullOrWhiteSpace([string]$t.credibility)) { return $false }
    }
    return $true
  } catch {
    return $false
  }
}

function Test-StaleOpeningSnapshot {
  $now = Get-Date
  $isWeekday = ($now.DayOfWeek -ge [DayOfWeek]::Monday -and $now.DayOfWeek -le [DayOfWeek]::Friday)
  $hhmm = $now.Hour * 100 + $now.Minute
  if (-not $isWeekday -or $hhmm -lt 902) {
    return $false
  }

  $snapPath = Join-Path (Get-ActiveReleaseDir) "snapshot.json"
  if (-not (Test-Path $snapPath -PathType Leaf)) {
    return $true
  }

  try {
    $snap = Get-Content -Path $snapPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $todayStr = $now.ToString("yyyy-MM-dd")
    $asOf = [string]$snap.meta.as_of_date
    # 평일 09:05 이후인데 아직 전일 기준 스냅샷이면 1회 재수집 시도(공휴일이면 최대 2회 후 자동 중단)
    if ($asOf -ne $todayStr) {
      return ($hhmm -ge 905)
    }
    $kp = $snap.macro.breadth.KOSPI
    if ($null -eq $kp) {
      return $true
    }
    $tot = ([int]$kp.upper) + ([int]$kp.rise) + ([int]$kp.steady) + ([int]$kp.fall) + ([int]$kp.lower)
    if ($tot -le 0) {
      return $true
    }
    # 09:03 이후에도 KOSPI 개인·외국인·기관 수급이 전부 0억이면 개장 직후 미집계 스냅샷으로 간주
    if ($hhmm -ge 903 -and [int]$kp.personal_eok -eq 0 -and [int]$kp.foreign_eok -eq 0 -and [int]$kp.institution_eok -eq 0) {
      return $true
    }
    # KOSPI 지수가 전일 종가와 같고 당일 일봉 고저 범위를 벗어난 스테일 보합 감지
    $kpIdx = @($snap.macro.indices | Where-Object { $_.id -eq "KOSPI" }) | Select-Object -First 1
    if ($null -ne $kpIdx -and $null -ne $kpIdx.chart -and $kpIdx.chart.Count -ge 2) {
      $tBar = $kpIdx.chart[$kpIdx.chart.Count - 1]
      $pBar = $kpIdx.chart[$kpIdx.chart.Count - 2]
      if ([string]$tBar.d -eq $todayStr -and [math]::Abs([double]$kpIdx.close - [double]$pBar.c) -lt 0.01) {
        if ([double]$kpIdx.close -lt ([double]$tBar.l - 0.01) -or [double]$kpIdx.close -gt ([double]$tBar.h + 0.01)) {
          return $true
        }
      }
    }
    return $false
  } catch {
    return $false
  }
}

function Get-GitUnpushedCount([string]$Branch = "todaykospi") {
  try {
    $raw = (& git -C $Root rev-list --count "origin/$Branch..HEAD" 2>$null | Select-Object -First 1)
    $cnt = 0
    if ([int]::TryParse($raw, [ref]$cnt)) { return $cnt }
  } catch {}
  return 0
}

$createdNew = $false
$mutex = New-Object System.Threading.Mutex($true, $MutexName, [ref]$createdNew)
if (-not $createdNew) {
  Write-AutoLog "SKIP" "이미 다른 auto_sync_and_publish_ready 프로세스가 실행 중입니다."
  exit 0
}

Push-Location $Root
try {
  $now = Get-Date
  $todayStr = $now.ToString("yyyy-MM-dd")
  $isWeekday = ($now.DayOfWeek -ge [DayOfWeek]::Monday -and $now.DayOfWeek -le [DayOfWeek]::Friday)
  $hhmm = $now.Hour * 100 + $now.Minute
  $nowEpoch = [int][DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
  $st = Load-State

  $targetReady = $null
  if (Test-Path $ComicsDir) {
    if (-not [string]::IsNullOrWhiteSpace($Date)) {
      $cand = Join-Path (Join-Path $ComicsDir $Date) "ready_for_codex.json"
      if (-not (Test-Path $cand -PathType Leaf)) {
        Write-AutoLog "ERROR" "지정한 날짜의 ready_for_codex.json이 없습니다: $cand"
        exit 1
      }
      $targetReady = Get-Item $cand
    } else {
      $dayDirs = Get-ChildItem -Path $ComicsDir -Directory |
        Where-Object { $_.Name -match '^\d{4}-\d{2}-\d{2}$' } |
        Sort-Object Name -Descending
      foreach ($d in $dayDirs) {
        $cand = Join-Path $d.FullName "ready_for_codex.json"
        if (Test-Path $cand -PathType Leaf) {
          $targetReady = Get-Item $cand
          break
        }
      }
    }
  }

  $dateStr = $todayStr
  $rev = 0
  $fp = ""
  $readyValid = $false
  $needPromoteBriefing = $false

  if ($null -ne $targetReady) {
    $dayDir = $targetReady.DirectoryName
    $ready = Get-Content -Path $targetReady.FullName -Raw -Encoding UTF8 | ConvertFrom-Json
    $dateStr = [string]$ready.date
    $rev = [int]$ready.revision
    $comicName = [string]$ready.comic_file
    $briefName = [string]$ready.briefing_file
    $expComicSha = ([string]$ready.comic_sha256).Trim().ToLower()
    $expBriefSha = ([string]$ready.briefing_sha256).Trim().ToLower()

    if ($dateStr -match '^\d{4}-\d{2}-\d{2}$' -and $expComicSha -and $expBriefSha) {
      $comicPath = Join-Path $dayDir $comicName
      $briefPath = Join-Path $dayDir $briefName
      if ((Test-Path $comicPath -PathType Leaf) -and (Test-Path $briefPath -PathType Leaf)) {
        $actComicSha = Get-FileSha256Lower $comicPath
        $actBriefSha = Get-FileSha256Lower $briefPath
        if ($actComicSha -eq $expComicSha -and $actBriefSha -eq $expBriefSha) {
          $fp = "$dateStr|rev$rev|$actComicSha|$actBriefSha"
          $readyValid = $true
          if ($dateStr -eq $todayStr) {
            $activeBriefPath = Join-Path (Get-ActiveReleaseDir) "briefing.json"
            if ((Test-BriefingAudited $briefPath $todayStr) -and -not (Test-BriefingAudited $activeBriefPath $todayStr)) {
              $needPromoteBriefing = $true
            }
          }
        } else {
          Write-AutoLog "WAIT" "SHA-256 불일치(파일 갱신 중 가능성, $dateStr rev=$rev) — 다음 주기에 재확인"
        }
      } else {
        Write-AutoLog "WAIT" "대상 파일 준비 중($dateStr) — 다음 주기에 재확인"
      }
    }
  }

  # ── 미장(US) ready_for_codex.json & 07:30+ 일일 미장 갱신 감지 (국장과 병렬) ──
  $usDateStr = $todayStr
  $usRev = 0
  $usFp = ""
  $usReadyValid = $false
  $needUsPromoteBriefing = $false
  if (Test-Path $UsComicsDir) {
    $usTargetReady = $null
    $usDayDirs = Get-ChildItem -Path $UsComicsDir -Directory |
      Where-Object { $_.Name -match '^\d{4}-\d{2}-\d{2}$' } |
      Sort-Object Name -Descending
    foreach ($ud in $usDayDirs) {
      $ucand = Join-Path $ud.FullName "ready_for_codex.json"
      if (Test-Path $ucand -PathType Leaf) {
        $usTargetReady = Get-Item $ucand
        break
      }
    }
    if ($null -ne $usTargetReady) {
      $uDayDir = $usTargetReady.DirectoryName
      $uReady = Get-Content -Path $usTargetReady.FullName -Raw -Encoding UTF8 | ConvertFrom-Json
      $usDateStr = [string]$uReady.date
      $usRev = [int]$uReady.revision
      $uComicP = Join-Path $uDayDir ([string]$uReady.comic_file)
      $uBriefP = Join-Path $uDayDir ([string]$uReady.briefing_file)
      $uExpC = ([string]$uReady.comic_sha256).Trim().ToLower()
      $uExpB = ([string]$uReady.briefing_sha256).Trim().ToLower()
      if ($usDateStr -match '^\d{4}-\d{2}-\d{2}$' -and $uExpC -and $uExpB -and (Test-Path $uComicP -PathType Leaf) -and (Test-Path $uBriefP -PathType Leaf)) {
        $uActC = Get-FileSha256Lower $uComicP
        $uActB = Get-FileSha256Lower $uBriefP
        if ($uActC -eq $uExpC -and $uActB -eq $uExpB) {
          $usFp = "US|$usDateStr|rev$usRev|$uActC|$uActB"
          $usReadyValid = $true
          if ($usDateStr -eq $todayStr) {
            $uActiveBrief = Join-Path (Get-UsActiveReleaseDir) "briefing.json"
            if ((Test-BriefingAudited $uBriefP $todayStr) -and ((-not (Test-BriefingAudited $uActiveBrief $todayStr)) -or ($st.us_promoted_briefing_sha -ne $uActB))) {
              $needUsPromoteBriefing = $true
            }
          }
        }
      }
    }
  }

  $isUsCloseDay = ($now.DayOfWeek -ge [DayOfWeek]::Tuesday -and $now.DayOfWeek -le [DayOfWeek]::Saturday)
  $needUsDailyRefresh = $isUsCloseDay -and ($hhmm -ge 730) -and ($st.us_refresh_date -ne $todayStr)
  $needUsDailyPublishPending = $isUsCloseDay -and ($hhmm -ge 730) -and ($st.us_refresh_date -eq $todayStr) -and ($st.us_daily_published_date -ne $todayStr)
  $usActiveRunId = Get-UsActiveRunId
  $needUsRunPublish = ($usActiveRunId -gt 0) -and ($usActiveRunId -ne [int]$st.us_published_run_id)
  $needRetryPublish = [bool]$st.publish_pending
  $needUsSync = $usReadyValid -and ($Force -or ($st.us_synced_fingerprint -ne $usFp))
  # P0-09 & P0-F: Never include $needUsDailyRefresh in $needUsContentPublish; ALWAYS retry unpublished US run_id or prior failed publish!
  $needUsContentPublish = ($usReadyValid -and ($Force -or ($st.us_published_fingerprint -ne $usFp))) -or $needUsPromoteBriefing -or $needUsDailyPublishPending -or $needUsRunPublish

  $attemptsToday = if ($st.stale_macro_date -eq $todayStr) { [int]$st.stale_macro_attempts } else { 0 }
  $successesToday = if ($st.stale_macro_date -eq $todayStr) { [int]$st.stale_macro_successes } else { 0 }
  $minsSinceStale = if ($st.stale_macro_last_epoch -gt 0) { [math]::Floor(($nowEpoch - [int]$st.stale_macro_last_epoch) / 60) } else { 999 }
  $isStaleOpening = Test-StaleOpeningSnapshot
  $staleLastFailedToday = ($st.stale_macro_date -eq $todayStr) -and [bool]$st.stale_macro_last_failed
  $needStaleMacroRefresh = $isStaleOpening -and ($Force -or ($successesToday -lt 2 -and $minsSinceStale -ge 15))

  $needCloseRefresh = $isWeekday -and ($hhmm -ge 1545) -and ($st.close_refresh_date -ne $todayStr)
  $needClosePublish = $isWeekday -and ($hhmm -ge 1545) -and ($st.close_refresh_date -eq $todayStr) -and ($st.close_published_date -ne $todayStr)
  $unpushedCount = Get-GitUnpushedCount "todaykospi"
  $needUnpushedPush = ($unpushedCount -gt 0)

  # P0-08: RE 상태(인박스·일일 10:10·미배포 run_id·Drive 동기화)를 공통 조기 종료(exit 0) 이전에 평가!
  $reInboxCand = @(
    ("G:\내 드라이브\국장-반등데스크\RE\inbox\" + $todayStr + "\kei_realestate_" + $todayStr + ".json"),
    ("G:\My Drive\국장-반등데스크\RE\inbox\" + $todayStr + "\kei_realestate_" + $todayStr + ".json")
  )
  $reInboxFile = $null
  foreach ($cand in $reInboxCand) {
    if (Test-Path $cand -PathType Leaf) { $reInboxFile = $cand; break }
  }
  $reInboxShaNow = if ($reInboxFile) { Get-FileSha256Lower $reInboxFile } else { "" }
  $needReInbox = (-not [string]::IsNullOrWhiteSpace($reInboxShaNow)) -and ($st.re_inbox_sha -ne $reInboxShaNow)
  $needReDaily = ($hhmm -ge 1010) -and ($st.re_refresh_date -ne $todayStr)
  $reActiveRunId = 0
  $rePtrPath = Join-Path $Root "data\re\current_release.json"
  if (Test-Path $rePtrPath -PathType Leaf) {
    try { $reActiveRunId = [int](Get-Content $rePtrPath -Raw -Encoding UTF8 | ConvertFrom-Json).run_id } catch {}
  }
  $needReRunPublish = ($reActiveRunId -gt 0) -and ($reActiveRunId -ne [int]$st.re_published_run_id)
  $reReadyFile = Join-Path $Root ("data\re\comics\" + $todayStr + "\ready_for_codex.json")
  $reReadyFp = if (Test-Path $reReadyFile -PathType Leaf) { Get-FileSha256Lower $reReadyFile } else { "" }
  $needReSync = (-not [string]::IsNullOrWhiteSpace($reReadyFp)) -and ($Force -or ($st.re_synced_fingerprint -ne $reReadyFp))

  $needSync = $readyValid -and ($Force -or ($st.synced_fingerprint -ne $fp))
  $needContentPublish = ($readyValid -and ($Force -or ($st.published_fingerprint -ne $fp))) -or $needClosePublish -or $needPromoteBriefing -or $needUnpushedPush -or $needUsContentPublish -or $needRetryPublish -or $needReRunPublish
  $needPublish = $needContentPublish -or $needStaleMacroRefresh -or $needCloseRefresh -or $needUsDailyRefresh -or $needReInbox -or $needReDaily

  if (-not $needSync -and -not $needUsSync -and -not $needReSync -and -not $needPublish) {
    exit 0
  }

  Write-AutoLog "INFO" "실행 조건 감지: KR(date=$dateStr rev=$rev sync=$needSync stale=$needStaleMacroRefresh close=$needCloseRefresh) US(date=$usDateStr rev=$usRev sync=$needUsSync daily=$needUsDailyRefresh promote=$needUsPromoteBriefing) RE(inbox=$needReInbox daily=$needReDaily sync=$needReSync runPub=$needReRunPublish) unpushed=$unpushedCount"

  if ($DryRun) {
    Write-AutoLog "DRYRUN" "검증 통과. 실행 예정: KR_sync=$needSync, US_sync=$needUsSync, RE_sync=$needReSync, RE_inbox=$needReInbox, RE_daily=$needReDaily, US_daily=$needUsDailyRefresh, publish=$needPublish"
    exit 0
  }

  $hadError = $false
  $usRefreshSucceeded = $false
  $usLockedWait = $false

  # ── 미장(US) 독립 데이터 갱신·검수 브리핑 승격 (국장과 독립 락으로 병렬 안전 실행) ──
  if ($needUsDailyRefresh -or $needUsPromoteBriefing) {
    $usModeLabel = if ($needUsDailyRefresh) { "" } else { " -Fast" }
    Write-AutoLog "INFO" "미장 배치 실행: scripts\run_us_daily.ps1$usModeLabel"
    $usExit = 1
    try {
      # P0-F: PowerShell 5.1 단일 원소 배열 문자열 풀림(@usFastArg -> '-' 'F' 'a' 's' 't') 방지를 위해 분기 직접 호출
      if ($needUsDailyRefresh) {
        & powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot "run_us_daily.ps1")
      } else {
        & powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot "run_us_daily.ps1") -Fast
      }
      $usExit = $LASTEXITCODE
    } catch {
      Write-AutoLog "ERROR" "run_us_daily.ps1 예외: $($_.Exception.Message)"
      $usExit = 1
    }
    if ($usExit -eq 0) {
      $usRefreshSucceeded = $true
      if ($needUsDailyRefresh) { $st.us_refresh_date = $todayStr }
      if ($needUsPromoteBriefing -and $uActB) { $st.us_promoted_briefing_sha = $uActB }
      Save-State $st
      Write-AutoLog "OK" "미장 배치 완료"
    } elseif ($usExit -eq 2) {
      $usLockedWait = $true
      Write-AutoLog "WAIT" "다른 미장 배치 실행 중(exit 2) — 구버전 오배포 없이 다음 주기에 재시도"
    } else {
      $hadError = $true
      Write-AutoLog "ERROR" "run_us_daily.ps1 실패 (exit $usExit) — 다음 주기에 자동 재시도"
    }
  }

  if ($needUsSync) {
    Write-AutoLog "INFO" "미장 Google Drive 동기화 시작: scripts\sync_drive.py --market us --date $usDateStr"
    try {
      & $Py (Join-Path $PSScriptRoot "sync_drive.py") --market us --date $usDateStr
      if ($LASTEXITCODE -eq 0) {
        $st.us_synced_fingerprint = $usFp
        $st.us_synced_date = $usDateStr
        Save-State $st
        Write-AutoLog "OK" "미장 Google Drive 동기화 완료 ($usDateStr rev=$usRev)"
      } else {
        $hadError = $true
        Write-AutoLog "ERROR" "미장 Google Drive 동기화 실패 (exit $LASTEXITCODE)"
      }
    } catch {
      $hadError = $true
      Write-AutoLog "ERROR" "미장 sync_drive.py 예외: $($_.Exception.Message)"
    }
  }

  $refreshSucceeded = $false
  $krMacroRefreshed = $false
  # Full incremental run_daily for opening-second zero snapshot OR after-close official closing snapshot
  if ($needStaleMacroRefresh -or $needCloseRefresh) {
    $reason = if ($needCloseRefresh) { "평일 장 마감(15:45+) 공식 종가·수급 확정 재수집" } else { "09:00 개장 직후 미집계(0억/등락 0) 스냅샷 자동 재수집" }
    Write-AutoLog "INFO" "$reason — scripts\run_daily.ps1 시작 (검수 완료 AI 카드·만화 보존)"
    $runExit = 1
    try {
      & powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot "run_daily.ps1")
      $runExit = $LASTEXITCODE
    } catch {
      Write-AutoLog "ERROR" "run_daily.ps1 예외: $($_.Exception.Message)"
      $runExit = 1
    }
    if ($runExit -eq 2) {
      Write-AutoLog "WAIT" "다른 run_daily 배치 실행 중(exit 2) — 시도 횟수 차감 없이 다음 5분 주기에 재시도"
      exit 0
    } elseif ($runExit -eq 0) {
      $refreshSucceeded = $true
      $krMacroRefreshed = $true
      if ($needStaleMacroRefresh) {
        $st.stale_macro_date = $todayStr
        $st.stale_macro_attempts = $attemptsToday + 1
        $st.stale_macro_successes = $successesToday + 1
        $st.stale_macro_last_epoch = $nowEpoch
        $st.stale_macro_last_failed = $false
        $staleLastFailedToday = $false
      }
      if ($needCloseRefresh) {
        $st.close_refresh_date = $todayStr
        $st.close_refresh_at = Get-Date -Format "yyyy-MM-dd HH:mm:ss 'KST'"
      }
      Save-State $st
      Write-AutoLog "OK" "$reason 완료"
    } else {
      $hadError = $true
      if ($needStaleMacroRefresh) {
        $st.stale_macro_date = $todayStr
        $st.stale_macro_attempts = $attemptsToday + 1
        # P0-F: 날짜 변경 후 최초 실패 시 이전 날짜의 stale_macro_successes가 오늘로 이월되지 않도록 반드시 당일 값($successesToday=0)으로 기록!
        $st.stale_macro_successes = $successesToday
        $st.stale_macro_last_epoch = $nowEpoch
        $st.stale_macro_last_failed = $true
        $staleLastFailedToday = $true
      }
      $st.last_error = "run_daily failed (exit $runExit) at $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
      Save-State $st
      Write-AutoLog "ERROR" "run_daily.ps1 실패 (exit $runExit) — 다음 주기에 자동 재시도"
    }
  } elseif ($needPromoteBriefing) {
    Write-AutoLog "INFO" "검수 완료 AI 브리핑을 활성 불변 릴리스로 원자 승격 — scripts\run_daily.ps1 -Fast"
    $runExit = 1
    try {
      & powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot "run_daily.ps1") -Fast
      $runExit = $LASTEXITCODE
    } catch {
      Write-AutoLog "ERROR" "run_daily.ps1 -Fast 예외: $($_.Exception.Message)"
      $runExit = 1
    }
    if ($runExit -eq 2) {
      Write-AutoLog "WAIT" "다른 run_daily 배치 실행 중(exit 2) — 다음 5분 주기에 재시도"
      exit 0
    } elseif ($runExit -ne 0) {
      $hadError = $true
      $st.last_error = "run_daily -Fast failed (exit $runExit) at $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
      Save-State $st
      Write-AutoLog "ERROR" "run_daily.ps1 -Fast 실패 (exit $runExit)"
    } else {
      $refreshSucceeded = $true
      Write-AutoLog "OK" "검수 완료 AI 브리핑 활성 릴리스 승격 완료"
    }
  }

  if ($needSync) {
    Write-AutoLog "INFO" "Google Drive 동기화 시작: scripts\sync_drive.py --date $dateStr"
    $syncExit = 1
    try {
      & $Py (Join-Path $PSScriptRoot "sync_drive.py") --date $dateStr
      $syncExit = $LASTEXITCODE
    } catch {
      Write-AutoLog "ERROR" "sync_drive.py 예외: $($_.Exception.Message)"
      $syncExit = 1
    }
    if ($syncExit -eq 0) {
      $st.synced_fingerprint = $fp
      $st.synced_date = $dateStr
      $st.synced_at = Get-Date -Format "yyyy-MM-dd HH:mm:ss 'KST'"
      $st.last_error = ""
      Save-State $st
      Write-AutoLog "OK" "Google Drive 동기화 완료 ($dateStr rev=$rev)"
    } else {
      $hadError = $true
      $st.last_error = "sync_drive failed (exit $syncExit) at $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
      Save-State $st
      Write-AutoLog "ERROR" "Google Drive 동기화 실패 (exit $syncExit) — 다음 주기에 자동 재시도"
    }
  }

  # P0-F: run_daily / run_us_daily 실패·락 대기·스테일 재시도 쿨다운·전체 재수집 후에도 스테일이 해소되지 않은 경우 통합 배포 보류!
  # 공휴일 예외는 실패 1회+성공 1회가 아니라 실제 성공 2회($effStaleSuccesses >= 2) 충족 시에만 허용!
  $usBlocked = ($needUsDailyRefresh -or $needUsPromoteBriefing) -and (-not $usRefreshSucceeded)
  $effStaleSuccesses = if ($needStaleMacroRefresh -and $krMacroRefreshed) { $successesToday + 1 } else { $successesToday }
  $stillStaleOpening = if ($krMacroRefreshed) { Test-StaleOpeningSnapshot } else { $isStaleOpening }
  $krStalePending = $stillStaleOpening -and (($effStaleSuccesses -lt 2) -or $staleLastFailedToday)
  $krBlocked = (($needPromoteBriefing -or $needCloseRefresh -or $needStaleMacroRefresh) -and (-not $refreshSucceeded)) -or $krStalePending
  # ── 수도권 부동산(RE) 데스크: Codex Dots Drive 인박스 감지 + 매일 10:10 이후 독립 갱신 (P1-14) ──
  $reRefreshed = $false
  $reLockedWait = $false
  $reBlocked = $false
  if ($needReInbox -or $needReDaily) {
    Write-AutoLog "INFO" "수도권 부동산 데스크 갱신 시작 (inbox=$needReInbox daily=$needReDaily)"
    $reExit = 1
    try {
      & $Py -m re_desk.run_daily
      $reExit = $LASTEXITCODE
    } catch {
      Write-AutoLog "ERROR" "re_desk.run_daily 예외: $($_.Exception.Message)"
      $reExit = 1
    }
    if ($reExit -eq 0) {
      $reRefreshed = $true
      # R2-P1-03: run_daily 성공 후 갱신된 ready_for_codex.json 지문을 재계산해 최신 해시로 Drive 동기화!
      if (Test-Path $reReadyFile -PathType Leaf) {
        $reReadyFp = Get-FileSha256Lower $reReadyFile
        $needReSync = (-not [string]::IsNullOrWhiteSpace($reReadyFp)) -and ($Force -or ($st.re_synced_fingerprint -ne $reReadyFp))
      }
      Write-AutoLog "OK" "수도권 부동산 데스크 데이터 갱신 완료 ($todayStr)"
    } elseif ($reExit -eq 2) {
      $reLockedWait = $true
      Write-AutoLog "WAIT" "다른 RE 배치 실행 중(exit 2) — 다음 5분 주기에 재시도"
    } else {
      $hadError = $true
      $reBlocked = $true
      $st.last_error = "re_desk.run_daily failed (exit $reExit) at $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
      Save-State $st
      Write-AutoLog "ERROR" "re_desk.run_daily 실패 (exit $reExit) — 직전 정상 릴리스 보존 · 다음 주기 재시도"
    }
  }
  $reSyncedNow = $false
  if ($needReSync -and (-not $reBlocked)) {
    & $Py (Join-Path $PSScriptRoot "sync_drive.py") --market re --date $todayStr
    if ($LASTEXITCODE -eq 0) {
      $reSyncedNow = $true
      $st.re_synced_fingerprint = $reReadyFp
      Save-State $st
      Write-AutoLog "OK" "Google Drive RE 동기화 완료 ($todayStr)"
    } else {
      $hadError = $true
      $reBlocked = $true
      $st.last_error = "sync_drive --market re failed (exit $LASTEXITCODE) at $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
      Save-State $st
      Write-AutoLog "ERROR" "Google Drive RE 동기화 실패 (exit $LASTEXITCODE) — 통합 배포 보류"
    }
  }

  $nonUsContentPublish = ($readyValid -and ($Force -or ($st.published_fingerprint -ne $fp))) -or $needClosePublish -or $needUnpushedPush -or $needRetryPublish -or $needReRunPublish -or $reSyncedNow
  $shouldPublishNow = $refreshSucceeded -or $usRefreshSucceeded -or $reRefreshed -or $nonUsContentPublish -or $needUsContentPublish
  if ($usBlocked -or $usLockedWait -or $krBlocked -or $reBlocked -or $reLockedWait) {
    if ($shouldPublishNow) {
      Write-AutoLog "WAIT" "갱신 미완료/락 대기 상태(usBlocked=$usBlocked usLocked=$usLockedWait krBlocked=$krBlocked reBlocked=$reBlocked reLocked=$reLockedWait) — 구버전 오배포 차단을 위해 통합 배포 보류"
    }
    $shouldPublishNow = $false
  }
  if ($shouldPublishNow) {
    $msg = if ($needCloseRefresh -and $refreshSucceeded) {
      "deploy(todaykospi): market close snapshot ($todayStr)"
    } elseif ($needStaleMacroRefresh -and $refreshSucceeded) {
      "deploy(todaykospi): intraday market refresh & daily comic ($dateStr rev $rev)"
    } elseif ($usRefreshSucceeded -and (-not $refreshSucceeded)) {
      "deploy(todaykospi): US market briefing & comic ($todayStr)"
    } else {
      "deploy(todaykospi): daily comic & briefing ($dateStr rev $rev)"
    }
    Write-AutoLog "INFO" "정적 빌드·테스트·Git 배포 시작: scripts\publish_todaykospi.ps1"
    $pubExit = 1
    try {
      & powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot "publish_todaykospi.ps1") -Message $msg
      $pubExit = $LASTEXITCODE
    } catch {
      Write-AutoLog "ERROR" "publish_todaykospi.ps1 예외: $($_.Exception.Message)"
      $pubExit = 1
    }
    if ($pubExit -eq 0) {
      if ($readyValid -and (-not $krBlocked)) {
        $st.published_fingerprint = $fp
        $st.published_date = $dateStr
      }
      if ($usReadyValid -and (-not $usBlocked)) {
        $st.us_published_fingerprint = $usFp
        $st.us_published_date = $usDateStr
      }
      if (($st.us_refresh_date -eq $todayStr) -and (-not $usBlocked)) {
        $st.us_daily_published_date = $todayStr
      }
      # P0-F: Read actually published US run_id from the frozen dist/ artifact (not mutable current_release.json)
      if (-not $usBlocked) {
        try {
          $uDistRel = Join-Path $Root "webapp\dist\api\us\release.json"
          if (Test-Path $uDistRel -PathType Leaf) {
            $st.us_published_run_id = [int](Get-Content $uDistRel -Raw -Encoding UTF8 | ConvertFrom-Json).run_id
          }
        } catch {}
      }
      # P1-14: 배포 성공 후에만 실제 배포된 dist/api/re/release.json 기준으로 RE 상태 커밋!
      if (-not $reBlocked) {
        if ($reRefreshed) {
          $st.re_refresh_date = $todayStr
          if ($reInboxShaNow) { $st.re_inbox_sha = $reInboxShaNow }
        }
        try {
          $rDistRel = Join-Path $Root "webapp\dist\api\re\release.json"
          if (Test-Path $rDistRel -PathType Leaf) {
            $st.re_published_run_id = [int](Get-Content $rDistRel -Raw -Encoding UTF8 | ConvertFrom-Json).run_id
          }
        } catch {}
      }
      if (($st.close_refresh_date -eq $todayStr) -and ($needCloseRefresh -or $needClosePublish)) {
        $st.close_published_date = $todayStr
      }
      $st.publish_pending = $false
      $st.published_at = Get-Date -Format "yyyy-MM-dd HH:mm:ss 'KST'"
      if (-not $hadError) { $st.last_error = "" }
      Save-State $st
      Write-AutoLog "OK" "todaykospi 배포 완료 ($dateStr rev=$rev)"
    } else {
      $hadError = $true
      $st.publish_pending = $true
      $st.last_error = "publish_todaykospi failed (exit $pubExit) at $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
      Save-State $st
      Write-AutoLog "ERROR" "todaykospi 배포 실패 (exit $pubExit) — 다음 주기에 자동 재시도"
    }
  }

  if ($hadError) { exit 1 }
  exit 0
} finally {
  Pop-Location
  try { $mutex.ReleaseMutex() } catch {}
  $mutex.Dispose()
}
