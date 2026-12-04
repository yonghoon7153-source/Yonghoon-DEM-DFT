param(
  [string]$Branch = "todaykospi",
  [string]$Message = ""
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Py = Join-Path $Root ".venv\Scripts\python.exe"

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

  # 2. Verify pytest suite passes
  & $Py -m pytest tests -q
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

  # 3. Stage & push clean branch to Yonghoon-DEM-DFT (never touches main!)
  git add -A
  $status = git status --porcelain
  if (-not $status) {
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
}
