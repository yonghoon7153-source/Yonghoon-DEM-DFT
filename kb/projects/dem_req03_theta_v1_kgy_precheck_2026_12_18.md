---
title: "DEM 요청문 03 θ V1 (kgy) — 다시 돌리기 전 확인 블록 (리뷰 GR 실행 조건 · 읽기만)"
date: 2026-12-18
updated: 2026-12-21
tags: [wad, dem, grain-boundary, lpscl, uma, theta, kgy, block, precheck]
status: 블록 · 가짜 HOME 시험 끝 (GT-B 판 12-21 · 지문 899dd027ce9b9245 · GS 처분표 S10–S13 — 못 읽음 ≠ 없음 · pgrep · tmux 조회 실패는 걸림 · GPU 표본 꼴 · 변이 기준선) — 앞 판 e9afa7f01c6d5a07 을 12-21 06 시에 한 번 붙였고 (✅ · GPU 사용률 ⚠ 3) V1 이 끝나 다시 붙일 필요는 없음 (새 §2 ① 이 같은 것을 봄)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: empirical
evidenceScope: single-source
---

# θ V1 (kgy) — 다시 돌리기 전 확인 블록

허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §28-5 · 블록 문서 `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md` (§2 제출 — 12-21 V1 은 그 판 `c382d2de11c1db4e` 로 냈어요 · 지금 §2 는 GU-B 판 `801c2c20fc9261da` · 이 확인 블록을 쓴 18 일의 §2 는 GS-0 판 `64cada50fa499a28`) ·
리뷰 GR 회신 `kb/reviews/codex_GR_reply_dem03_gq_fix_bundle_2026_12_18.md` ('§2 실행 조건') · 처분표 `kb/reviews/claude_GR_reconcile_dem03_gq_fix_bundle_2026_12_18.md` (P2-2 · §4 ①).
무효 런 결정 `D-2026-12-18-dem-req03-gb-theta-uma-amend5-v1-void-run` (active) · 카드 `⏩_개정_5_2026_12_18_결과_전 (kgy V1 런 하나 무효 · 사용자)`.

## 왜 있나

Codex GR 은 V1 을 한 번 다시 돌리는 조건으로 판독기 고침 · 재핀 (GS-0 에서 끝) 말고 현장 확인 셋을 걸었어요:

1. 다른 과제 (Li₂S S0-5) 의 QE 가 걸음 끝에서 멈추고 GPU 를 돌려줬는지.
2. 무효 런 `gbthv1_20261218_091154` 의 봉인이 일반 파일 그대로이고 전체 sha256 이 원장 값과 같은지 (봉인 값은 안 봐요 — 지문만).
3. 다른 θ 폴더에 성공 기록 (done `RC=0` · 옆 `.sha256` · `verdict=봉인 끝`) 만 남고 봉인이 없는 것이 없는지 (P2-2 — 18 일의 §2 · 실행기는 이걸 못 봤어요 · §2 ① 은 GS-B 부터 봐요 · 실행기는 V1 회수까지 얼려 둬서 아직 못 봐요).

이 블록은 셋을 **읽기만** 해서 보여 줘요. 아무것도 바꾸지 않고, 걸리면 '§2 를 붙이지 마세요' 로 끝나요.
GPU 는 표본 셋을 보여 주기만 해요 (실행기 문 = 메모리 합계 ≤ 8,000 MiB · 표본 셋 다 — 사용률 조건은 12-21 V1 한 번에 한해 뺐어요 · 결정 `D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off`) — 메모리가 넘거나 못 읽으면 ⚠ 로 알리고 (걸림으로 세지 않음) 몇 분 뒤 다시 보면 돼요. 판정은 §2 의 실행기 문이 해요.
(12-18 첫 판들은 사용률 30 % 도 ⚠ 로 셌어요 — 12-21 06 시 확인에서 남의 잡 62–65 % 로 ⚠ 3 이 나온 뒤 사용자가 V1 한 번 사용률 조건을 뺐어요.)

## 차례 (사용자 · kgy)

1. S0-5 가 아직 돌면 '지금 멈춤': `touch $HOME/work/runs/li2s_s05_kgy_run1/PAUSE_NOW` → S0-5 감시 화면에 `잠깐 멈춤` (PHASE=PAUSED) 이 뜰 때까지 (길어야 EXIT_WAIT 900 초) ·
   이미 끝났거나 (PHASE=END) 멈춰 있으면 (PHASE=STOP) 이 단계는 건너뛰어요 — 확인 블록이 그 상태도 받고, 마지막 줄에 V1 뒤 할 일 (시작 블록 다시 · 회수 블록 · 화면 보내기) 을 붙여요.
2. 아래 확인 블록 → 마지막 줄이 `✅ 확인 끝` 일 때만 다음.
3. §2 제출 블록 (12-21 V1 은 θ 문서 §2 의 그 판 `c382d2de11c1db4e` · 실행기 `e26c1da775374e9c` · 사용률 조건 뺀 판으로 냈어요 — 지금 §2 는 GU-B 판 `801c2c20fc9261da` · 그 전 GS-0 판 `64cada50fa499a28` 은 옛 실행기 핀이라 ③ 에서 멈춰요) → θ 감시 화면에서 끝 (`RC 0` · 봉인) 까지.
4. S0-5 시작 블록을 그대로 다시 (지문 `f70078e5d6c0692f` · `kb/projects/li2s_stage0_s045_kgy_blocks_2026_12_17.md`) — 기록된 잡은 건너뛰고 멈춘 잡은 이어 돌아요.

## 블록 (kgy · 검사용 · 읽기만)

```bash
set +H; echo "kgy — θ V1 앞 확인: 검사용 (읽기만 · run 아님 · 15 초쯤 · 자동 종료) — 바꾸는 것 없음"
( IFS=$' \t\n'; set +euf +o pipefail; shopt -u nullglob failglob nocaseglob; unset GLOBIGNORE; RUNS=$HOME/work/runs; L5=$RUNS/li2s_s05_kgy_run1; VID=gbthv1_20261218_091154; VS=a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e; bad=0; warn=0; U=""
  no() { echo "  ⛔ $*"; bad=$((bad+1)); }
  tq() { local o rc; o=$(tmux has-session -t "=$1" 2>&1); rc=$?; if [ "$rc" = 0 ]; then no "tmux $1 가 아직 있다"; elif [ "$rc" = 1 ] && grep -qE "can't find session|no server running|error connecting to .*\((No such file or directory|Connection refused)\)" <<< "$o"; then echo "  ✓ tmux $1 없음"; else no "tmux $1 조회 실패 (종료 $rc — tmux 가 없거나 오류) — 있는지 모른다"; fi; }
  qp() { local o rc; [ -n "$U" ] || { no "QE · MPI 프로세스를 못 셌다 (계정 번호 id -u 조회 실패 · $1)"; return; }; o=$(pgrep -u "$U" -x 'pw\.x|neb\.x|mpirun|mpiexec|orterun|prterun|mpirun\..+|mpiexec\..+' 2>/dev/null); rc=$?
    case $rc in 0) no "우리 QE · MPI 프로세스 $(grep -c . <<< "$o") 개가 아직 돈다 ($1)";; 1) echo "  ✓ 우리 QE · MPI 프로세스 0 ($1)";; *) no "QE · MPI 프로세스 조회 실패 (pgrep 종료 $rc — 없거나 오류 · $1) — 도는지 모른다";; esac; }
  seen() { [ -d "$1" ] && [ -r "$1" ] && [ -x "$1" ] && { { [ ! -e "$1/out" ] && [ ! -L "$1/out" ]; } || { [ -d "$1/out" ] && [ -r "$1/out" ] && [ -x "$1/out" ]; }; } && { [ ! -e "$1/done.txt" ] || [ -r "$1/done.txt" ]; } && { [ ! -e "$1/out/progress.txt" ] || [ -r "$1/out/progress.txt" ]; }; }
  okrec() { grep -aqE '^RC=0([^0-9]|$)' "$1/done.txt" 2>/dev/null || [ -e "$1/out/v1_uma_energies.json.sha256" ] || [ -L "$1/out/v1_uma_energies.json.sha256" ] || grep -aq '^verdict=봉인 끝' "$1/out/progress.txt" 2>/dev/null; }
  echo "== ① Li2S S0-5 — 잠깐 멈춤 (또는 이미 끝 · 멈춤)"
  P=$(sed -n 's/^PHASE=//p' "$L5/state.txt" 2>/dev/null); nx=""
  reg() { [ -s "$L5/$1" ] && [ ! -L "$L5/$1" ]; }
  if [ "$P" = PAUSED ] && reg PAUSED.txt; then echo "  ✓ 잠깐 멈춤 (PHASE=PAUSED · $(sed -n 2p "$L5/PAUSED.txt" | cut -c1-70))"; nx="V1 끝난 뒤 S0-5 시작 블록을 다시"
  elif [ "$P" = END ] && reg END.txt; then echo "  ✓ S0-5 는 이미 끝 (PHASE=END · 멈춤 요청은 쓰이지 않음)"; nx="V1 끝난 뒤 S0-5 는 다시 시작하지 말고 회수 블록"
  elif [ "$P" = STOP ] && reg STOPPED.txt; then echo "  ✓ S0-5 는 멈춰 있음 (PHASE=STOP · $(sed -n 1p "$L5/STOPPED.txt" | cut -c1-70))"; nx="V1 끝난 뒤 S0-5 는 그 감시 화면을 먼저 보내 주세요"
  else no "S0-5 가 아직 돈다 (PHASE=${P:-없음}) — PAUSE_NOW 뒤 S0-5 감시에 '잠깐 멈춤' 이 뜰 때까지 기다려요"; fi
  tq li2s_s05
  x=$(id -u 2>/dev/null) && [[ $x =~ ^[0-9]+$ ]] && U=$x; qp "첫 조회"
  echo "== ② GPU (5 초 간격 셋 · 표본마다 nvidia-smi 종료 0 · 한 줄 '정수, 정수' · ✓ = 메모리 ≤ 8000 MiB 이고 사용률 ≤ 100 % — 실행기 문 꼴 · 사용률 30 % 문은 12-21 V1 한 번 뺌) · 표본 뒤 QE 다시"
  for i in 1 2 3; do r=$( { nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader,nounits 2>/dev/null; echo "#$?"; } | tr '\0' '\001'); grc=${r##*#}; g=${r%#*}; g=${g%$'\n'}
    if [ "$grc" = 0 ] && [[ $g =~ ^[0-9]{1,6},\ [0-9]{1,6}$ ]] && [ "${g%%,*}" -le 8000 ] && [ "${g##*, }" -le 100 ]; then echo "  표본 $i: ${g%%,*} MiB · ${g##*, } % ✓"
    else echo "  표본 $i: $( [ -n "$g" ] && printf '%s' "$g" | tr -c '0-9A-Za-z ,.%/_-' '?' | cut -c1-40 || echo 읽기 실패) (종료 ${grc:-?}) ⚠ 메모리 문턱 위 · 사용률 0–100 밖 · 못 읽음 · 한 줄 '정수, 정수' 아님 (여러 GPU · NUL)"; warn=$((warn+1)); fi
    [ "$i" = 3 ] || sleep 5; done
  qp "GPU 표본 뒤 다시"
  echo "== ③ 무효 런 봉인 (값은 안 봐요 · 지문만) · 폴더 · out · 봉인 다 링크 아님 · done.txt 있음 (§2 와 같은 잣대)"
  F=$RUNS/$VID/out/v1_uma_energies.json
  if [ ! -L "$RUNS/$VID" ] && [ ! -L "$RUNS/$VID/out" ] && [ -f "$F" ] && [ ! -L "$F" ] && [ "$(sha256sum < "$F" | cut -c1-64)" = "$VS" ]; then echo "  ✓ $VID 봉인 = 일반 파일 · sha256 전체 일치"; else no "$VID 봉인이 없거나 · 폴더 · out · 봉인이 링크이거나 · sha256 이 다르다"; fi
  [ -s "$RUNS/$VID/done.txt" ] || no "$VID — done.txt 가 없거나 비었다 (§2 · 실행기가 '끝나지 않은 폴더' 로 멈춘다)"
  echo "== ④ 다른 θ 폴더 (~/work/runs · 폴더 · out 을 다 읽을 수 있어야 — 못 읽으면 걸림 · 성공 기록은 §2 와 같은 잣대)"
  if [ -e "$RUNS" ] || [ -L "$RUNS" ]; then { [ -d "$RUNS" ] && [ -r "$RUNS" ] && [ -x "$RUNS" ]; } || no "~/work/runs 를 못 읽는다 (폴더 아님 · 읽기 · 찾기 권한 — 폴더 목록을 못 본다)"; fi
  n=0; for d in "$RUNS"/gbthv1_*; do { [ -d "$d" ] || [ -L "$d" ]; } || continue; b=${d##*/}
    seen "$d" || { no "$b — 못 읽는다 (깨진 링크 · 폴더 · out · done.txt · progress.txt 의 읽기 · 찾기 권한 — 봉인이 있는지 모른다)"; continue; }
    [ "$b" = "$VID" ] && continue; n=$((n+1)); s=$d/out/v1_uma_energies.json
    rc=$(sed -n '1s/^RC=\([0-9][0-9]*\) .*/\1/p' "$d/done.txt" 2>/dev/null)
    if [ -e "$s" ] || [ -L "$s" ]; then no "$b — 봉인이 있다 (무효 목록 밖의 봉인된 θ 폴더)"
    elif okrec "$d"; then no "$b — 성공 기록 (done RC=0 줄 · 옆 sha (깨진 링크도) · 봉인 끝) 만 있고 봉인이 없다"
    elif [ ! -s "$d/done.txt" ] || [ -z "$rc" ]; then no "$b — done.txt 가 없거나 꼴이 다르다 (도는 중 · 끊김)"
    else echo "  ✓ $b — 실패 기록 (RC=$rc · 봉인 없음 · 허용)"; fi; done
  [ "$n" -gt 0 ] || echo "  ✓ 무효 런 말고는 없음"
  tq gbthv1
  echo "== ⑤ 판정"
  if [ "$bad" != 0 ]; then echo "⛔ 걸림 $bad 건 — §2 를 붙이지 마세요 (이 출력을 보내 주세요)"
  elif [ "$warn" != 0 ]; then echo "✅ 확인 끝 (GPU ⚠ $warn — 몇 분 뒤 이 블록을 다시 보거나, §2 를 붙이면 실행기 문이 다시 재요) — 다음 = θ 문서 §2 제출 블록 · $nx"
  else echo "✅ 확인 끝 — 다음 = θ 문서 §2 제출 블록 · $nx"; fi )
```

## 성공하면 화면

`== ①` … `== ⑤` 다섯 줄 머리 · ① 셋 다 ✓ (S0-5 · tmux li2s_s05 없음 · 우리 QE · MPI 프로세스 0 (첫 조회)) · ② 표본 셋 · 표본 뒤 QE · MPI 다시 조회 ✓ · ③ ✓ · ④ 09:07 런 (`gbthv1_20261218_090711` · GPU 문 멈춤) 은 '실패 기록 (RC=2 · 봉인 없음 · 허용)' 으로 나와요 ·
(V1 런 `gbthv1_20261221_063048` 이 생긴 뒤에는 그 봉인 때문에 ④ 에서 '봉인이 있다' 로 걸려요 — 이 블록은 V1 앞 확인이라 V1 뒤에는 다시 붙이지 않아요) ·
마지막 줄 `✅ 확인 끝 — 다음 = θ 문서 §2 제출 블록 · V1 끝난 뒤 S0-5 시작 블록을 다시` (12-21 Codex GS P3-2 정정 — 이 자리에 적혀 있던 '(지문 64cada50fa499a28)' 은 GS-0 판 화면이다 · 지금 블록은 지문을 안 찍는다) (S0-5 가 이미 끝이면 '… 회수 블록').

## 못 하는 것

- 봉인 **값**은 안 열어요 (지문만 · 값 규율) · 무효 폴더 안의 다른 기록 (로그 · done) 은 안 봐요 (실행기 규칙과 같음).
- GPU 사용자가 누구인지는 몰라요 (제한 갈래 · 합계와 사용률만) — 판정은 §2 실행기 문 (표본 셋) 이 해요.
- 우리 계정의 다른 QE 가 S0-5 것이 아니어도 '아직 돈다' 로 걸어요 (보수적 · 그때는 출력을 보내 주세요).
- 이 블록은 시각 경계를 안 봐요 — 확인과 §2 사이에 다른 잡이 뜨면 §2 의 실행기 문 · 중복 검사가 다시 막아요.
- GT-B (GS S11 · S12 · S10) 부터 '모름' 은 걸림이에요 — `pgrep` 이 종료 2 이상 · 없음 · `id -u` 실패면 'QE · MPI 프로세스 조회 실패' · `tmux` 가 없거나 'no server' · 'can't find session' 밖의 오류면 'tmux 조회 실패' · 못 읽는 `gbthv1_*` 폴더 (깨진 링크 · 폴더 · out · done.txt · progress.txt 권한) · 못 읽는 `~/work/runs` 는 걸림 ·
  GPU 표본은 nvidia-smi 종료 0 · 꼭 한 줄 `정수, 정수` 일 때만 ✓ (여러 장 · NUL · 꼴 다름은 ⚠ — 판정은 §2 실행기 문) · 프로세스 이름은 `pw.x` · `neb.x` · `mpirun` · `mpiexec` · `orterun` · `prterun` (+ `mpirun.*` · `mpiexec.*`) 만 봐요 — 다른 이름의 MPI 런처는 못 봐요.

## 시험

`tools/wad/test_theta_v1_kgy_precheck.sh` — 블록을 이 문서의 첫 `bash` 울타리에서 그대로 읽어 가짜 HOME (가짜 `nvidia-smi` · `tmux` · 이름이 `pw.x` 인 프로세스) 에서 돌려요 · 시험 상수 `VS` 만 가짜 봉인 지문으로 바꿔요.
양성 (통과 · GPU ⚠) 과 음성 (멈춤 아님 · 멈춤 표지 링크 · tmux 남음 · QE 남음 · 봉인 없음 · 링크 봉인 · 다른 지문 · 다른 봉인 폴더 · 성공 기록만 (RC=0 · 옆 sha · 봉인 끝) · done 없음 · 꼴 다른 done · tmux gbthv1) 을 다 봐요.
GT-B (GS S10–S13) 에서 더한 사례 — 프로세스 (pgrep 없음 · 오류 · id -u 실패 · mpiexec · orterun · prterun · mpiexec.openmpi · GPU 표본 도중 시작 → 표본 뒤 다시 조회) · tmux (없음 127 · 다른 오류 · 서버 없음 새 · 옛 문구 · 앞자리 이름 · 'can't find session' + 종료 2) · GPU (종료 1 + 정상 꼴 · 둘째 장 · NUL · 101 % · 7 자리 둘 · 경계 8000 · 100) · 성공 기록 잣대 = §2 okrec 글 그대로 (RC=00 · 둘째 줄 RC=0 · DRIVER_RC=0) · 무효 런 폴더 · out 링크 · done.txt 없음 · 못 읽음 (out · 폴더 · runs 0311 · done.txt · progress.txt 000 · 깨진 링크 폴더) · 끊긴 옆 sha · 붙이는 셸 (set -f · failglob 둘 · set -eo pipefail · GLOBIGNORE · nullglob dotglob nocaseglob).

- 결과 (GT-B · 12-21 · PID 이름공간 · `setpriv --bounding-set -dac_override,-dac_read_search,-fowner` — 권한 000 사례는 그 권한이 진짜로 막히는지 먼저 봐요): **통과 74/74** · **변이 55/55 빨강** (`--mutate` 는 변이 없는 블록이 다 통과 (기준선 74/74) 해야 세요 · 아니면 '변이 k/K 빨강' 을 안 찍고 종료 2 · 시험은 `unshare -Urfp --mount-proc` 먼저 · 안 되면 `unshare -pf`) · 고치기 전 블록에 새 시험 39/74 (35 빨강) · 블록 지문 `e9afa7f01c6d5a07` → `899dd027ce9b9245` — 처음 돌린 변이에서 초록 다섯 (tmux 종료 1 아닌 'can't find session' · 셸 failglob · GLOBIGNORE · GPU 7 자리 · NUL) 이 나와 사례를 강하게 했어요 (n25d 를 정확한 경로 GLOBIGNORE 로 · n26c 를 진짜 NUL 로 · 새 n26f · n27 · n28) · progress.txt 권한 사례 n23f · 변이 하나 더.
- 결과 (12-18 · PID 이름공간): **통과 34/34** · **변이 25/25 빨강** (`--mutate` · 검사 자리마다 하나) · HOME 이 바뀌면 빨강 (읽기만 검사 · 사례마다 앞뒤 파일 목록 대조) · 블록 지문 `9d8313824698848b` → 12-21 판 `e9afa7f01c6d5a07` (사용률 ⚠ 를 뺌 · 메모리 · 못 읽음만 ⚠ · 마지막 줄은 'θ 문서 §2 제출 블록' · 시험 34/34 · 변이 25/25 — p02b 를 62 % 통과로 · 사용률 변이는 '사용률을 다시 문턱으로 셈' 으로 바꿈)
  (첫 판 `0b2f73e282c04702` 은 28/28 · 21/21 — 그 판은 S0-5 가 이미 끝 (END) · 멈춤 (STOP) 이어도 '아직 돈다' 로 걸어서, 그 두 상태를 받게 고침 · p05 · p06 · n01e–h 더함).
- 같은 뜻 변이 하나는 뺐어요 — 블록 첫머리 `IFS=$' \t\n'` 를 지워도 결과가 같아요 (블록에 IFS 를 타는 풀이가 없음 · n15 가 붙이는 셸의 `IFS=$'\n\t'` 에서도 같은 결과를 봐요 · 방어로 둔 줄).
- 화면 (가짜 HOME 한 번 · 위 '성공하면 화면' 과 같음): ① ✓ 셋 · ② 표본 셋 ✓ · ③ ✓ · ④ 09:07 런 '실패 기록 (RC=2 · 봉인 없음 · 허용)' · `✅ 확인 끝 — 다음 = §2 블록 (지문 64cada50fa499a28)` (12-18 판 화면 · 12-21 판은 '… θ 문서 §2 제출 블록 · …').
