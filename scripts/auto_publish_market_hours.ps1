<#
.SYNOPSIS
  평일 장중(09:00~15:40 KST) 안전 간격(기본 30분)으로 전종목 분석 및 todaykospi.bmlwork.kr 자동 배포.

.DESCRIPTION
  Cloudflare Pages 무료 빌드 한도(월 500회)를 초과하지 않도록 평일 장중에만
  최소 25분 이상 간격으로 실행됩니다 (하루 최대 14회 × 22영업일 ≈ 월 308회).
#>
param(
  [int]$IntervalMinutes = 30,
  [switch]$Loop,
  [switch]$Force
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$StampFile = Join-Path $Root "data\last_auto_publish.txt"

function Invoke-OneSafePublish {
  $now = Get-Date
  $isWeekday = ($now.DayOfWeek -ge [DayOfWeek]::Monday -and $now.DayOfWeek -le [DayOfWeek]::Friday)
  $hhmm = $now.Hour * 100 + $now.Minute
  $inMarket = ($hhmm -ge 900 -and $hhmm -le 1545)

  if (-not $Force -and (-not $isWeekday -or -not $inMarket)) {
    Write-Host "$(Get-Date -Format 'HH:mm:ss') [스킵] 평일 장중(09:00~15:45) 외 시간입니다 (-Force로 강제 실행 가능)."
    return
  }

  if (-not $Force -and (Test-Path $StampFile)) {
    $lastEpoch = [int](Get-Content $StampFile -Raw)
    $nowEpoch = [int][double]::Parse((Get-Date -UFormat %s))
    $mins = [math]::Floor(($nowEpoch - $lastEpoch) / 60)
    if ($mins -lt 25) {
      Write-Host "$(Get-Date -Format 'HH:mm:ss') [보호] 최근 배포 후 ${mins}분 경과 (Cloudflare Pages 월 500빌드 한도 보호로 25분 미만 중복 배포 차단)."
      return
    }
  }

  & (Join-Path $PSScriptRoot "run_daily.ps1") -Fast
  if ($LASTEXITCODE -ne 0) { throw "run_daily.ps1 failed ($LASTEXITCODE)" }
  & (Join-Path $PSScriptRoot "publish_todaykospi.ps1")
  if ($LASTEXITCODE -ne 0) { throw "publish_todaykospi.ps1 failed ($LASTEXITCODE)" }

  [int][double]::Parse((Get-Date -UFormat %s)) | Set-Content -Path $StampFile -Encoding UTF8
  Write-Host "$(Get-Date -Format 'HH:mm:ss') [완료] todaykospi.bmlwork.kr 배포 완료"
}

if ($Loop) {
  if ($IntervalMinutes -lt 25 -and -not $Force) {
    Write-Warning "Cloudflare Pages 무료 한도(월 500빌드) 보호를 위해 IntervalMinutes를 25분 이상으로 권장합니다."
  }
  while ($true) {
    try { Invoke-OneSafePublish } catch { Write-Warning $_.Exception.Message }
    Start-Sleep -Seconds ($IntervalMinutes * 60)
  }
} else {
  Invoke-OneSafePublish
}
