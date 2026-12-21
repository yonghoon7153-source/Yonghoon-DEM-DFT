# run_re_daily.ps1 — 수도권 부동산 데스크 매일 10:10 KST 자동 수집·인박스 연동·빌드·배포
# (Codex Dots가 10:00 KST경 Google Drive RE\inbox\YYYY-MM-DD\kei_realestate_YYYY-MM-DD.json 저장 후 자동 반영)
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$Py = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path $Py)) {
    $Py = "python"
}

$LogDir = Join-Path $Root "data\re\logs"
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
$Today = (Get-Date).ToString("yyyy-MM-dd")
$LogFile = Join-Path $LogDir ("re_daily_" + $Today + ".log")

function Write-Log([string]$Msg) {
    $line = "[{0}] {1}" -f (Get-Date).ToString("yyyy-MM-dd HH:mm:ss"), $Msg
    Add-Content -Path $LogFile -Value $line -Encoding UTF8
    Write-Output $line
}

Write-Log "=== 수도권 부동산 데스크 일일 파이프라인 시작 ($Today) ==="
& $Py -m re_desk.run_daily 2>&1 | ForEach-Object { Write-Log $_ }
$reExit = $LASTEXITCODE
if ($reExit -eq 2) {
    Write-Log "[WAIT] 다른 re_desk 배치가 실행 중(exit 2) — 정상 대기 종료"
    exit 2
}
if ($reExit -ne 0) {
    Write-Log "[ERROR] re_desk.run_daily 실패 (exit $reExit)"
    exit $reExit
}

# 오늘자 RE 6컷 만화/브리핑이 준비되어 있으면 Google Drive RE/<date> 동기화
$ReReady = Join-Path $Root ("data\re\comics\" + $Today + "\ready_for_codex.json")
if (Test-Path $ReReady) {
    Write-Log "Google Drive RE 동기화 실행..."
    & $Py scripts\sync_drive.py --market re --date $Today 2>&1 | ForEach-Object { Write-Log $_ }
    if ($LASTEXITCODE -ne 0) {
        Write-Log "[ERROR] sync_drive.py --market re 실패 (exit $LASTEXITCODE)"
        exit $LASTEXITCODE
    }
}

# 정적 빌드·테스트·Git 배포 (todaykospi)
$PublishScript = Join-Path $Root "scripts\publish_todaykospi.ps1"
if (Test-Path $PublishScript) {
    Write-Log "정적 빌드·배포 시작: scripts\publish_todaykospi.ps1"
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $PublishScript 2>&1 | ForEach-Object { Write-Log $_ }
    if ($LASTEXITCODE -ne 0) {
        Write-Log "[ERROR] publish_todaykospi.ps1 실패 (exit $LASTEXITCODE)"
        exit $LASTEXITCODE
    }
}
Write-Log "=== 수도권 부동산 데스크 완료 ==="
exit 0
