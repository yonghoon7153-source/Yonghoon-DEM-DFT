<#
.SYNOPSIS
  Antigravity가 생성한 최신 ready_for_codex.json을 감지해 Google Drive 동기화 및 todaykospi 자동 배포를 수행합니다.

.DESCRIPTION
  1) 단일 인스턴스 Mutex(Global\KRXReboundDesk_AutoSyncPublish)로 중복 실행을 방지합니다.
  2) data\comics\YYYY-MM-DD\ready_for_codex.json 중 최신 날짜를 읽어 comic_sha256·briefing_sha256을
     실제 디스크 파일 해시와 교차 검증합니다(반쯤 쓰인 파일 배포 원천 차단).
  3) 개장 직후(09:00:01) 수집으로 인해 평일 09:02 이후에도 snapshot.json의 KOSPI 등락 종목 수가 0(미집계)인
     경우 자동으로 scripts\run_daily.ps1(증분 수집·검수 완료 AI 카드/만화 보존)을 실행해 실제 장중 지수·수급·거래량으로
     갱신한 뒤 배포합니다(하루 최대 2회·15분 쿨다운으로 무한 재시도 차단).
  4) Google Drive 동기화(scripts\sync_drive.py)와 Git/Cloudflare 배포(scripts\publish_todaykospi.ps1)를
     각각 독립 추적하므로, 한쪽만 일시 실패해도 다음 주기(5분)에 실패한 단계만 자동 재시도합니다.
  5) 어떤 작업 디렉터리에서 실행해도 프로젝트 루트로 자동 이동합니다.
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

function Load-State {
  $def = [pscustomobject]@{
    synced_fingerprint = ""
    synced_date = ""
    synced_at = ""
    published_fingerprint = ""
    published_date = ""
    published_at = ""
    stale_macro_date = ""
    stale_macro_attempts = 0
    stale_macro_last_epoch = 0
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

function Test-StaleOpeningSnapshot {
  $now = Get-Date
  $isWeekday = ($now.DayOfWeek -ge [DayOfWeek]::Monday -and $now.DayOfWeek -le [DayOfWeek]::Friday)
  $hhmm = $now.Hour * 100 + $now.Minute
  if (-not $isWeekday -or $hhmm -lt 902) {
    return $false
  }

  $snapPath = Join-Path $Root "data\latest\snapshot.json"
  $ptrPath = Join-Path $Root "data\current_release.json"
  if (Test-Path $ptrPath -PathType Leaf) {
    try {
      $ptr = Get-Content -Path $ptrPath -Raw -Encoding UTF8 | ConvertFrom-Json
      if (-not [string]::IsNullOrWhiteSpace([string]$ptr.release_dir)) {
        $candSnap = Join-Path (Join-Path (Join-Path $Root "data\releases") ([string]$ptr.release_dir)) "snapshot.json"
        if (Test-Path $candSnap -PathType Leaf) {
          $snapPath = $candSnap
        }
      }
    } catch {}
  }

  if (-not (Test-Path $snapPath -PathType Leaf)) {
    return $false
  }

  try {
    $snap = Get-Content -Path $snapPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $todayStr = $now.ToString("yyyy-MM-dd")
    $asOf = [string]$snap.meta.as_of_date
    if ($asOf -ne $todayStr) {
      return $false
    }
    $kp = $snap.macro.breadth.KOSPI
    if ($null -eq $kp) {
      return $true
    }
    $tot = ([int]$kp.upper) + ([int]$kp.rise) + ([int]$kp.steady) + ([int]$kp.fall) + ([int]$kp.lower)
    return ($tot -le 0)
  } catch {
    return $false
  }
}

$createdNew = $false
$mutex = New-Object System.Threading.Mutex($true, $MutexName, [ref]$createdNew)
if (-not $createdNew) {
  Write-AutoLog "SKIP" "이미 다른 auto_sync_and_publish_ready 프로세스가 실행 중입니다."
  exit 0
}

Push-Location $Root
try {
  if (-not (Test-Path $ComicsDir)) {
    Write-AutoLog "SKIP" "만화 폴더가 없습니다: $ComicsDir"
    exit 0
  }

  $targetReady = $null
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

  if ($null -eq $targetReady) {
    Write-AutoLog "SKIP" "처리할 ready_for_codex.json이 없습니다."
    exit 0
  }

  $dayDir = $targetReady.DirectoryName
  $ready = Get-Content -Path $targetReady.FullName -Raw -Encoding UTF8 | ConvertFrom-Json
  $dateStr = [string]$ready.date
  $rev = [int]$ready.revision
  $comicName = [string]$ready.comic_file
  $briefName = [string]$ready.briefing_file
  $expComicSha = ([string]$ready.comic_sha256).Trim().ToLower()
  $expBriefSha = ([string]$ready.briefing_sha256).Trim().ToLower()

  if ($dateStr -notmatch '^\d{4}-\d{2}-\d{2}$' -or -not $expComicSha -or -not $expBriefSha) {
    Write-AutoLog "ERROR" "ready_for_codex.json 필수 필드 누락 ($($targetReady.FullName))"
    exit 1
  }

  $comicPath = Join-Path $dayDir $comicName
  $briefPath = Join-Path $dayDir $briefName
  if (-not (Test-Path $comicPath -PathType Leaf) -or -not (Test-Path $briefPath -PathType Leaf)) {
    Write-AutoLog "WAIT" "대상 파일 준비 중($dateStr) — 다음 주기에 재확인"
    exit 0
  }

  $actComicSha = Get-FileSha256Lower $comicPath
  $actBriefSha = Get-FileSha256Lower $briefPath
  if ($actComicSha -ne $expComicSha -or $actBriefSha -ne $expBriefSha) {
    Write-AutoLog "WAIT" "SHA-256 불일치(파일 갱신 중 가능성, $dateStr rev=$rev) — 다음 주기에 재확인"
    exit 0
  }

  $fp = "$dateStr|rev$rev|$actComicSha|$actBriefSha"
  $st = Load-State

  $todayStr = Get-Date -Format "yyyy-MM-dd"
  $nowEpoch = [int][DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
  $attemptsToday = if ($st.stale_macro_date -eq $todayStr) { [int]$st.stale_macro_attempts } else { 0 }
  $minsSinceStale = if ($st.stale_macro_last_epoch -gt 0) { [math]::Floor(($nowEpoch - [int]$st.stale_macro_last_epoch) / 60) } else { 999 }
  $isStaleOpening = Test-StaleOpeningSnapshot
  $needStaleMacroRefresh = $isStaleOpening -and ($Force -or ($attemptsToday -lt 2 -and $minsSinceStale -ge 15))

  $needSync = $Force -or ($st.synced_fingerprint -ne $fp)
  $needPublish = $Force -or ($st.published_fingerprint -ne $fp) -or $needStaleMacroRefresh

  if (-not $needSync -and -not $needPublish) {
    exit 0
  }

  Write-AutoLog "INFO" "실행 조건 감지: date=$dateStr rev=$rev needSync=$needSync needPublish=$needPublish needStaleMacroRefresh=$needStaleMacroRefresh"

  if ($DryRun) {
    Write-AutoLog "DRYRUN" "검증 통과(SHA-256 일치). 실행 예정: staleMacroRefresh=$needStaleMacroRefresh, sync_drive=$needSync, publish_todaykospi=$needPublish"
    exit 0
  }

  $hadError = $false

  if ($needStaleMacroRefresh) {
    Write-AutoLog "INFO" "09:00 개장 직후 미집계(0억/등락 0) 스냅샷 감지 — run_daily.ps1 증분 재수집 시작 (검수 완료 AI 카드·만화 보존)"
    $st.stale_macro_date = $todayStr
    $st.stale_macro_attempts = $attemptsToday + 1
    $st.stale_macro_last_epoch = $nowEpoch
    Save-State $st

    $runExit = 1
    try {
      & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot "run_daily.ps1")
      $runExit = $LASTEXITCODE
    } catch {
      Write-AutoLog "ERROR" "run_daily.ps1 예외: $($_.Exception.Message)"
      $runExit = 1
    }
    if ($runExit -eq 0) {
      Write-AutoLog "OK" "실제 장중 지수·수급·거래량 재수집 완료"
    } else {
      $hadError = $true
      $st.last_error = "run_daily refresh failed (exit $runExit) at $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
      Save-State $st
      Write-AutoLog "ERROR" "run_daily.ps1 재수집 실패 (exit $runExit) — 다음 주기에 자동 재시도"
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

  if ($needPublish) {
    $msg = if ($needStaleMacroRefresh) {
      "deploy(todaykospi): intraday market refresh & daily comic ($dateStr rev $rev)"
    } else {
      "deploy(todaykospi): daily comic & briefing ($dateStr rev $rev)"
    }
    Write-AutoLog "INFO" "정적 빌드·테스트·Git 배포 시작: scripts\publish_todaykospi.ps1"
    $pubExit = 1
    try {
      & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot "publish_todaykospi.ps1") -Message $msg
      $pubExit = $LASTEXITCODE
    } catch {
      Write-AutoLog "ERROR" "publish_todaykospi.ps1 예외: $($_.Exception.Message)"
      $pubExit = 1
    }
    if ($pubExit -eq 0) {
      $st.published_fingerprint = $fp
      $st.published_date = $dateStr
      $st.published_at = Get-Date -Format "yyyy-MM-dd HH:mm:ss 'KST'"
      if (-not $hadError) { $st.last_error = "" }
      Save-State $st
      Write-AutoLog "OK" "todaykospi 배포 완료 ($dateStr rev=$rev)"
    } else {
      $hadError = $true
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
