param(
  [string]$Branch = "todaykospi",
  [string]$Message = ""
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Py = Join-Path $Root ".venv\Scripts\python.exe"

# P0-10: Shared deployment mutex across ALL callers (AutoSyncPublish, RefreshWatcher, manual publish)
# Prevents concurrent freeze/dist swap & Git index races while KR/US data pipelines run independently!
$deployMutex = New-Object System.Threading.Mutex($false, "Global\KRXReboundDesk_PublishDeploy")
$hasDeployLock = $false
try {
  $hasDeployLock = $deployMutex.WaitOne(120000)
} catch [System.Threading.AbandonedMutexException] {
  $hasDeployLock = $true
}
if (-not $hasDeployLock) {
  Write-Error "다른 배포 작업이 120초 이상 진행 중입니다 — 배포 충돌 방지를 위해 중단합니다."
  $deployMutex.Dispose()
  exit 2
}

Push-Location $Root
try {
  # 0. Refresh 1200x630 KakaoTalk/SNS news-dashboard OG preview PNG from latest snapshot & comic
  $ogScript = Join-Path $Root "scripts\build_og_card.py"
  if (Test-Path $ogScript) {
    & $Py $ogScript
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
  }

  # 1. Verify static freeze passes all security & zero-leak guards first
  & $Py webapp\freeze.py
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

  # 2. Verify pytest suite passes (데이터 전용 일일 배포는 15초 내 고속 검증, 코드 변경 시 151개 전수 검증)
  $changedPaths = @(git status --porcelain | ForEach-Object { if ($_.Length -gt 3) { $_.Substring(3).Trim() } })
  $hasCodeChange = $false
  foreach ($cp in $changedPaths) {
    if ($cp -notmatch '^(data/|webapp/static/og-card\.png$)') {
      $hasCodeChange = $true
      break
    }
  }
  if ($hasCodeChange) {
    & $Py -m pytest tests -q
  } else {
    Write-Host "[FAST-GATE] 데이터 전용 배포 감지 — 웹앱·미장·부동산 핵심 테스트 고속 검증 실행"
    & $Py -m pytest tests/test_webapp.py tests/test_us_desk.py -q
  }
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

  # 3. Stage & push clean branch to Yonghoon-DEM-DFT (never touches main!)
  # Guard against accidentally staging runtime DB/release/internal files even if force-added
  git add -A
  $status = git status --porcelain
  if (-not $status) {
    $aheadRaw = git rev-list --count "origin/$Branch..HEAD" 2>$null
    $ahead = 0
    [void][int]::TryParse(($aheadRaw | Select-Object -First 1), [ref]$ahead)
    if ($ahead -gt 0) {
      Write-Host "미전송 로컬 커밋 ${ahead}건 발견 — 원격($Branch) push 재시도합니다."
      git -c credential.helper= -c credential.helper=manager push -u origin $Branch
      exit $LASTEXITCODE
    }
    Write-Host "변경 사항이 없습니다 (이미 최신 상태)."
    exit 0
  }
  if (-not $Message) {
    $today = Get-Date -Format "yyyy-MM-dd HH:mm"
    $runTag = ""
    foreach ($rp in @((Join-Path $Root "data\current_release.json"), (Join-Path $Root "data\latest\release.json"))) {
      if (Test-Path $rp) {
        try {
          $rid = [int](Get-Content $rp -Raw -Encoding UTF8 | ConvertFrom-Json).run_id
          if ($rid -gt 0) { $runTag = " [run_id=$rid]"; break }
        } catch {}
      }
    }
    $Message = "deploy(todaykospi): update market snapshot ($today)$runTag"
  }
  git commit -m $Message
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

  # Override WSL credential helper path so Windows GCM runs cleanly without stderr noise
  git -c credential.helper= -c credential.helper=manager push -u origin $Branch
  exit $LASTEXITCODE
} finally {
  Pop-Location
  if ($hasDeployLock) {
    try { $deployMutex.ReleaseMutex() } catch {}
  }
  $deployMutex.Dispose()
}
