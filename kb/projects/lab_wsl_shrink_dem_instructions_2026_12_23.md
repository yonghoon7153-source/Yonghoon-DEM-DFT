---
title: lab WSL 줄이기 — DEM 세션에 주는 지시서 (남길 것 · 확인 줄 · 차례 · 압축 · 되돌림 프롬프트)
date: 2026-12-23
updated: 2026-12-24
tags: [wsl, disk, handoff, dem, lab]
status: ✅ 끝남 (2026-12-24 · Windows 파일 524.5 → 293.0 GB · C 드라이브 남은 곳 146 → 393 GB) · ~/dd 도 12-24 오후에 지움 (§7) — 남은 것 없음
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: prescriptive
evidenceScope: single-source
---

# lab WSL 줄이기 — DEM 세션에 주는 지시서

사용자 12-23: *'wsl 줄이기는 내가 dem 세션에서 하고 있어서 끝나면 프롬프트 가져오게 지시서 관련해서'*.
DEM 세션이 이 글대로 하고, 다 끝나면 맨 아래 **되돌림 프롬프트**를 채워 사용자에게 준다. 사용자가 그것을 DFT 본 세션에 붙인다.

**지금 크기 (12-23 아침 · 사용자 화면):** WSL 안 388 GB · Windows 파일 524.5 GB · C: 남은 곳 167 GB · D: 남은 곳 1.3 TB. 아무것도 안 지우고 압축만 해도 많아야 130 GB 쯤 돌아온다.

## 1. 남길 것 (지우거나 옮기지 않는다)

| 폴더 | 까닭 |
|---|---|
| `~/Yonghoon-DEM-DFT` | 여러 작업 폴더 (`~/dem-web` · `~/litdb-api` · `~/bms` 등) 가 이 폴더의 `.git` 을 같이 쓴다. 안의 `webapp/results` 는 DEM 것이라 DEM 쪽이 정한다 |
| `~/litdb-api` | 논문 PDF 와 API 작업 — 저장소에 없는 것이 있다 |
| `~/work/runs` · `~/orca_poly` | DFT 계산 결과 — 다른 곳에 사본이 없다 (먼저 백업) |
| `~/.claude` · `~/.codex` | 세션 기록 |

DEM 폴더 (`lhs…` · `mixer…` · `net194…` 등) 는 DEM 쪽이 이미 정한 대로 한다. 이 지시서는 그쪽을 바꾸지 않는다.

## 2. 차례 (이 순서로 · 압축은 맨 끝에 한 번)

1. **DEM 백업 끝 확인** — `~/wsl_save.sh` 화면에 `== 끝` 이 나올 때까지 기다린다. 그 전에 WSL 을 끄면 묶던 것이 끊긴다.
2. **DFT 몫 백업** — WSL 창에 한 줄:

```bash
set +H; D=/mnt/d/wsl_backup_$(date +%Y%m%d); cd ~ && L=$(ls -d work/runs orca_poly 2>/dev/null); [ -n "$L" ] && mkdir -p $D && du -shc $L && tar -cf $D/wsl_only.tar $L && [ "$(tar -tf $D/wsl_only.tar | wc -l)" = "$(find $L | wc -l)" ] && echo "✅ 백업 끝 — $(du -h $D/wsl_only.tar | cut -f1)" || echo "⛔ 백업이 안 됐거나 폴더가 없다 — 이 화면을 보내 주세요"
```

3. **DFT 몫 폴더 넷 확인** — 읽기만 하는 줄 (홈을 한 번 훑느라 몇 분 걸릴 수 있다):

```bash
set +H; R=~/Yonghoon-DEM-DFT; F=$(mktemp); git -C $R fetch -q origin claude/friendly-meitner-lldvar && git -C $R show FETCH_HEAD:tools/check_clone_before_delete.sh > $F && echo "d1724eb0a247c4a3e474a66375a4c516dfd1a10eae30b117cf1a816f3a3dd085  $F" | sha256sum -c --quiet - && bash $F ~/wt_agy_1209 ~/wt_litdb_gaps ~/dd ~/work/Yonghoon-DEM-DFT || echo "⛔ 확인 도구를 못 받았다 — 아무것도 지우지 않는다"
```

   폴더마다 판정이 한 줄 나온다.
   - `✅ 지워도 된다` → 그 아래 '지우는 줄' 로 지운다 (곁가지 작업 폴더는 `git worktree remove` — `rm -rf` 로 지우면 원본 `.git` 에 찌꺼기가 남는다).
   - `⚠ 사람이 볼 것` → 나온 파일 목록을 사용자에게 보여 주고 정한다. 필요 없는 것뿐이면 지운다.
   - `⛔ 지우지 않는다` → 지우지 않고, 나온 줄을 되돌림 프롬프트에 그대로 옮긴다. `--force` 로 지우지 않는다.
4. **지우기** — 지울 폴더 이름과 크기를 사용자에게 한 번에 보여 주고 **사용자가 OK 한 것만** 지운다 (DEM 폴더도 같다 · DEM 백업의 `.ok` 와 `.free` 가 둘 다 있는 것만).
5. **캐시** (≈ 10 GB · 언제든 다시 받아지는 것) — `~/miniforge/bin/conda clean --packages --tarballs -y` · `npm cache clean --force` · `pip cache purge`. `~/.cache` 를 통째로 지우지 않는다 (모델 파일이 있을 수 있다).
6. **압축** — 아래 3 절. 지운 다음에 해야 그만큼 줄어든다.
7. **되돌림 프롬프트** — 아래 4 절을 채워 사용자에게 준다.

## 3. 압축 (관리자 PowerShell · 한 번)

하기 전에: VS Code 와 Docker 를 닫는다 · DFT 쪽 논문 정리 (litdb 듀엣) 가 lab 에서 돌고 있지 않은지 사용자에게 묻는다 · 도는 동안 컴퓨터를 끄지 않는다. WSL 창은 다 꺼지고 수십 분 걸릴 수 있다.
블록은 지금 도는 작업을 보여 주고 `yes` 를 쳐야 시작한다. `wsl --manage … --set-sparse` 는 쓰지 않는다 (그 꼴의 파일에는 이 방법을 못 쓴다).
⚠ 이 블록은 가짜 환경에서만 시험했다 — 진짜 Windows 에서는 처음이다. 빨간 글이나 `⛔` 가 나오면 다시 붙이지 말고 화면을 본다.

```powershell
& {
$ErrorActionPreference = 'Stop'
$adm = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $adm) { Write-Host '⛔ 관리자 PowerShell 이 아니에요. 아무것도 안 했어요.'; return }
$r = @(Get-ChildItem HKCU:\Software\Microsoft\Windows\CurrentVersion\Lxss | ForEach-Object { Get-ItemProperty -LiteralPath $_.PSPath } | Where-Object { $_.DistributionName -eq 'Ubuntu' })
if ($r.Count -ne 1) { Write-Host '⛔ Ubuntu 를 하나로 못 찾았어요. 아무것도 안 했어요.'; return }
$v = $r[0].BasePath.TrimStart('\?') + '\ext4.vhdx'
if (-not (Test-Path -LiteralPath $v)) { Write-Host '⛔ ext4.vhdx 가 없어요. 아무것도 안 했어요.'; return }
$f = Get-Item -LiteralPath $v
if ($f.Attributes -band [IO.FileAttributes]'SparseFile, Compressed') { Write-Host '⛔ 이 파일에는 이 방법을 못 써요 (sparse 또는 압축). 아무것도 안 했어요.'; return }
$a = $f.Length / 1GB
$c = (Get-PSDrive $v.Substring(0, 1)).Free / 1GB
Write-Host '== 지금 WSL 에서 도는 것 (CPU 를 많이 쓰는 차례)'
wsl.exe -d Ubuntu -e ps -eo 'pid,etime,pcpu,args' '--sort=-pcpu' | Select-Object -First 12 | ForEach-Object { if ($_.Length -gt 110) { $_.Substring(0, 110) } else { $_ } }
$q = Read-Host '꺼지면 안 되는 작업이 없으면 yes 를 치고 Enter (WSL 창이 다 꺼져요)'
if ($q -ne 'yes') { Write-Host '그만뒀어요. 아무것도 안 바꿨어요.'; return }
wsl.exe -d Ubuntu -u root -e /sbin/fstrim -v /
wsl.exe --shutdown
$ok = $false
for ($i = 0; $i -lt 30 -and -not $ok; $i++) { try { $s = [IO.File]::Open($v, 'Open', 'ReadWrite', 'None'); $s.Close(); $ok = $true } catch { Start-Sleep -Seconds 2 } }
if (-not $ok) { Write-Host '⛔ 다른 프로그램이 WSL 을 다시 켰어요. VS Code 와 Docker 를 닫고 처음부터 다시 해 주세요. 디스크는 안 건드렸어요.'; return }
$t = Join-Path $env:TEMP 'wsl_compact.txt'
$sel = 'select vdisk file="' + $v + '"'
Set-Content -LiteralPath $t -Encoding Default -Value $sel, 'attach vdisk readonly', 'compact vdisk', 'detach vdisk', 'exit'
diskpart.exe /s $t
$rc = $LASTEXITCODE
if ($rc -ne 0) { Set-Content -LiteralPath $t -Encoding Default -Value $sel, 'detach vdisk noerr', 'exit'; diskpart.exe /s $t }
Remove-Item -LiteralPath $t
$b = (Get-Item -LiteralPath $v).Length / 1GB
$d = (Get-PSDrive $v.Substring(0, 1)).Free / 1GB
if ($rc -eq 0) { Write-Host '✅ 끝났어요.' } else { Write-Host "⛔ diskpart 가 중간에 멈췄어요 (끝 코드 $rc). 이 화면을 보내 주세요." }
Write-Host ('WSL 파일 {0:N1} -> {1:N1} GB · 드라이브에 남은 곳 {2:N1} -> {3:N1} GB' -f $a, $b, $c, $d)
Write-Host '== WSL 이 다시 열리는지'
wsl.exe -d Ubuntu -e df -h /
}
```

## 4. 되돌림 프롬프트 (DEM 세션이 채워서 사용자에게 준다)

컴퓨터 이름 · 계정 · 주소 · 비밀번호는 쓰지 않는다. 모르는 칸은 비우지 말고 '모름' 이라고 쓴다.

```text
[DFT 본 세션에게 — lab WSL 줄이기 끝 (DEM 세션이 씀 · <날짜 · 시각>)]
지시서: kb/projects/lab_wsl_shrink_dem_instructions_2026_12_23.md

1. 크기 — WSL 안: 388 GB → <> · Windows 파일: 524.5 GB → <> · C: 남은 곳: 167 GB → <>
2. DFT 몫 백업 (work/runs · orca_poly) — <파일 이름> · <크기> · 파일 수 일치: <예/아니오>
3. DFT 폴더 넷의 확인 판정 (화면 줄 그대로)
   - wt_agy_1209: <>
   - wt_litdb_gaps: <>
   - dd: <>
   - work/Yonghoon-DEM-DFT: <>
4. 지운 것 — <폴더 · 크기 · 지운 줄> (사용자 OK: '<한 말>')
5. 안 지운 것과 까닭 — <>
6. 캐시 — <지운 것 · 크기>
7. 압축 — <블록이 찍은 마지막 줄들 그대로> · WSL 다시 열림: <예/아니오>
8. 끝난 뒤 확인 — `git -C ~/Yonghoon-DEM-DFT worktree list` 오류: <없음/그대로> · `git -C ~/Yonghoon-DEM-DFT status -sb | head -1`: <>
9. DFT 쪽이 할 일 · 물을 것 — <없으면 '없음'>
```

DFT 본 세션은 이것을 받아 `kb/open_items.md` 의 계산 자원 줄에 적고, ⛔ 가 난 폴더를 정리한다.

## 5. DEM 세션에 붙일 글 (사용자가 복사)

```text
lab WSL 줄이기에 DFT 쪽 지시서가 있어요. 같은 저장소의 claude/friendly-meitner-lldvar 가지에 있어요. 먼저 끝까지 읽어 주세요.
git fetch origin claude/friendly-meitner-lldvar && git show FETCH_HEAD:kb/projects/lab_wsl_shrink_dem_instructions_2026_12_23.md

- 차례: wsl_save.sh 의 '== 끝' → 지시서 2-2 DFT 몫 백업 → 2-3 폴더 넷 확인 → 내가 OK 한 것만 지우기 → 캐시 → 압축은 맨 끝에 한 번.
- 지우지 말 것: ~/Yonghoon-DEM-DFT · ~/litdb-api · ~/work/runs · ~/orca_poly · ~/.claude · ~/.codex
- wt_agy_1209 와 wt_litdb_gaps 는 rm -rf 로 지우지 않아요 (git worktree remove). 확인 도구가 ⛔ 라고 한 폴더는 그대로 둬요.
- 압축은 WSL 을 통째로 꺼요. 도는 작업이 없는지 나한테 먼저 물어 주세요.
- 다 끝나면 지시서 4 절의 '되돌림 프롬프트' 를 실제 값으로 채워서 코드 블록 하나로 주세요. DFT 본 세션에 붙일 거예요. 컴퓨터 이름 · 계정 · 주소는 빼 주세요.
```

## 6. 확인한 것과 못 한 것

- 확인 도구 `tools/check_clone_before_delete.sh --selftest` — 가짜 홈에서 25/25 (고친 파일 · 새 파일 · 다른 데 없는 커밋 · stash · 숨은 ref · 딸린 작업 폴더 · 빌려 쓰는 사본 · 도는 프로그램 · 링크 · 설정 파일을 잡는다). 검사를 하나씩 망가뜨린 판 19 개도 다 시험에 걸린다.
- 확인 도구는 GitHub 에 새로 묻지 않는다 — 마지막으로 받은 표시로 본다. reflog 에만 남은 커밋은 안 센다.
- 압축 블록은 진짜 Windows 에서 안 돌려 봤다. 크기 어림 (130 GB) 은 지금 두 크기의 차이일 뿐이다.

## 7. 끝난 기록 (2026-12-24 · DEM 세션의 되돌림 프롬프트를 받아 적음)

| | 전 | 뒤 |
|---|---|---|
| WSL 안 | 388 GB | 282 GB |
| Windows 파일 | 524.5 GB | 293.0 GB |
| C 드라이브 남은 곳 | 146.4 GB (압축 직전) | 393 GB |

- **지운 것** (사용자가 번호를 직접 쳐서 고름): `wt_agy_1209` 8.4 GB · `wt_litdb_gaps` 1.5 GB · `work/Yonghoon-DEM-DFT` 3.0 GB · DEM 폴더 여덟 ≈ 93 GB · 캐시 (conda · npm · pip ≈ 10.6 GB). 저장소에 없는 파일은 D 드라이브 `wsl_backup_20261224` 에 사본을 두고 대조했다 (`wt_litdb_gaps.tar` · `work_clone.tar` · `wsl_only.tar`).
- **안 지운 것**: `~/dd` 8.5 GB (원격에 없는 커밋 8 · 새 파일 16 — 아래) · DEM 의 `oat_sweep` 42 GB (사본 없음) · §1 의 지킬 것 전부.
- **`~/dd` 를 본 것 (12-24 · 사용자가 돌린 보기 줄)**: 원격에 없다고 나온 커밋 여덟은 모두 GitHub 의 다른 가지에 들어 있다. 새 파일 열여섯 가운데 열다섯은 잠금 파일이라 버려도 된다. **JSON 하나 (`degradation-degeneracy/docs/22p_gap/_exec_class/` 안 · f3f50901 로 시작) 는 GitHub 에 없다** → 따로 옮긴 뒤에 폴더를 지운다. 다른 로컬 가지와 넣어 둔 변경 (stash) 은 아직 안 봤다. → ✅ 12-24 오후에 봤다: 둘 다 없고, JSON 은 `~/work/dd_keep` 에 똑같이 옮겨졌다 (지문 `f7253699…` 두 개가 같다). <!-- lint-skip-path -->
- 압축 블록은 진짜 Windows 에서 그대로 돌았다. 처음은 Codex 의 시험이 같은 WSL 에서 돌고 있어 멈췄고, 닫은 뒤 두 번째에 끝났다. 끝난 뒤 작업 폴더 18 개가 모두 읽히고 상태도 깨끗하다.

**DEM 세션이 물은 것 셋의 답**

1. **`~/work/runs` 는 이 컴퓨터 것이 아니다 — kgy 의 폴더다.** 08-18 · 08-25 기록에 kgy 의 `~/work/runs/arrhenius_6pt` 로 적혀 있다 (`kb/results/md_beta_estimator_disagreement_2026_08_25.md`). 08-24 백업 문서 (`kb/methodology/windows_reinstall_backup_2026_08_24.md` §2-1) 가 WSL 에 있는 것으로 잘못 적었고, 이 지시서 §1 이 그것을 옮겼다. 이번에 없어진 것이 아니다.
2. **`~/dd` 는 아직 지우지 않는다.** 무엇인지 먼저 본다 (읽기만):

```bash
( cd ~; D=$(cd ~/dd && pwd -P) || exit; echo "== 가지"; git -C "$D" status -sb | head -1; echo "== 원격에 없는 커밋"; git -C "$D" log --format='%cs %h %an | %s' HEAD --not --remotes | cut -c1-110 | head -12; echo "== 새 파일"; git -C "$D" status --porcelain -uall | grep '^??' | cut -c4- | head -20; echo "== 고친 파일"; git -C "$D" status --porcelain | grep -v '^??' | head -10; echo "== 이 폴더에서 도는 것"; for p in /proc/[0-9]*; do case "$(readlink $p/cwd 2>/dev/null)/" in "$D"/*) echo "$(cat $p/comm) $(basename $p)";; esac; done | head -8 )
```

   ✅ 12-24 에 봤다 (위 '본 것'). **지우기 전 마지막 줄** — JSON 하나를 `~/work/dd_keep` 으로 옮겨 두고, 아직 안 본 로컬 가지와 stash 를 보여 준다 (지우는 것은 없다 · 가짜 홈에서 네 경우 시험):

```bash
( cd ~/dd || exit; echo "== 다른 로컬 가지에만 있는 커밋"; git log --format='%h %cs %D | %s' --branches --not --remotes HEAD | cut -c1-110 | head -20; echo "== 넣어 둔 변경 (stash)"; git stash list | cut -c1-110 | head; echo "== JSON 옮기기"; K=$HOME/work/dd_keep; mkdir -p $K && cp -pv degradation-degeneracy/docs/22p_gap/_exec_class/f3f50901*.json $K/ | sed "s|$HOME|~|g"; cd degradation-degeneracy/docs/22p_gap/_exec_class && sha256sum f3f50901*.json && cd $K && sha256sum f3f50901*.json )
```

   '다른 로컬 가지' 와 'stash' 밑이 비어 있고 맨 끝 두 줄의 지문이 같으면 폴더를 지워도 된다. → ✅ 12-24 오후 화면이 그랬다.

   **지우는 줄** — 12-24 15:21 첫 줄은 지우지 않고 멈췄다: 딸린 작업 폴더는 없었고, git 이 안 보는 실행 로그 (`bms-balancing/out/…/*.log`) 가 남아 있었다. 그래서 git 에 없는 파일을 전부 (잠금 파일 · JSON 까지) `~/work/dd_keep/dd_left.tar.gz` 로 묶고, 묶은 것을 원본과 대조한 뒤에만 지운다. 파이썬 가상환경 (`.venv`) 둘과 파이썬 캐시는 묶지 않고 같이 지운다. 남길 파일이 1,000 MB 를 넘거나 묶기가 안 되면 지우지 않는다 (가짜 홈에서 일곱 경우 시험). → ✅ **12-24 15:34 지움**: 남긴 파일 231 개 · 18 MB → `~/work/dd_keep/dd_left.tar.gz` 14 MB. <!-- lint-skip-path -->

```bash
( set -o pipefail; cd ~/dd || exit; K=~/work/dd_keep; L=$K/dd_left.list; Z=$K/dd_left.tar.gz; mkdir -p $K; git ls-files -z --others | grep -zvE '(^|/)(\.venv|__pycache__|\.pytest_cache|\.ruff_cache|\.mypy_cache)/' > $L; N=$(tr -cd '\0' < $L | wc -c); MB=$(du -cm --files0-from=$L | tail -n 1 | cut -f1); echo "git 에 없는 파일 $N 개 · $MB MB"; if [ "$MB" -gt 1000 ]; then du -am --files0-from=$L | sort -rn | head -15; echo "⛔ 안 지웠다 — 남길 파일이 크다 · 화면을 보내 주세요"; elif tar -czf $Z --null -T $L && tar -dzf $Z && [ "$(tar -tzf $Z | wc -l)" -ge "$N" ]; then cd ~ && rm -rf ~/dd && echo "✅ 지웠다 — 남긴 파일은 ~/work/dd_keep/dd_left.tar.gz ($(du -h $Z | cut -f1))"; else echo "⛔ 안 지웠다 — 묶기가 안 됐다 · 화면을 보내 주세요"; fi )
```

3. **WSL 이 꺼지면서 멈춘 프로그램.** 저장소에 켜는 줄이 있는 것은 둘이다: `dft` (DFT 웹앱 · 5001 번 — `.venv` 로 돌던 이름 모를 프로그램이 이것일 것이다) · `space` (우주 사이트 · 5300 번). bml 웹앱 · bms 서버 (5100) · `reader_site.py` · `follow.py watch` 는 이 저장소에 시작 줄이 없다 → 켰던 세션에서 다시 켠다.
