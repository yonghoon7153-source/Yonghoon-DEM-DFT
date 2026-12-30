#!/usr/bin/env bash
# li2s_stage2b_gabia.sh [start|watch|stop|upload] — Li₂S 양극 도핑 2 단계의 DFT 묶음 B (큰 셀) 를 gabia 의 GPU 한 장에서 돈다.
#   start (안 적으면 이것)  이미 도나 → 필요한 파일만 풀기 · 지문 · 비준 → 디스크 · 새 원소의 PP 묶음 (GBRV v1.5 · 지문) → 입력 계획 (검사용 CPU 몇 초) → tmux li2s_s2b 에 러너.
#                           세웠거나 꺼진 뒤 이어 돌릴 때도 같은 줄이다 (끝난 잡은 다시 안 돌고, 끊긴 이완은 이어서 돈다)
#   watch                   화면 (watch -n 30 으로 부른다) — 에너지는 안 찍는다
#   stop                    지금 잡을 걸음 끝에서 깨끗이 멈춘다 (이어 돌 수 있다)        upload  결과를 저장소의 새 폴더 하나로 올린다 (GitHub 아이디 · 토큰을 묻는다)
#   run                     tmux 안에서만 (start 가 부른다)
#   붙이는 줄 = kb/projects/li2s_stage2b_gabia_line_2026_12_30.md (그 줄이 이 파일의 지문을 확인하고 부른다) · 잡 차례 · 출력 확인 = tools/doping/li2s_stage2.py · 띄우고 지키는 것 = run_li2s_stage0_kgy.sh MODE=S2
# ⛔ 못 하는 것: 판정하지 않는다 (저장소에서 li2s_stage2_read.py) · 다른 프로그램을 끄지 않는다 · 계산 폴더를 지우지 않는다 · 에너지를 화면에 안 찍는다 · 도는 중에 다른 잡이 GPU 에 붙는 것은 못 막는다.
set +H; set -o pipefail; export GIT_TERMINAL_PROMPT=0 PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
M=/data/work/repo; K=/data/work; A=/data/apps        # gabia 의 저장소 · 작업 자리 · 프로그램 자리
PY=$A/miniforge3/envs/uma/bin/python; PWX=$A/qe-7.4.1-gpu/bin/pw.x; TAR=$K/pseudo_gbrv/all_pbe_UPF_v1.5.tar.gz
OTHERS=metal; WAIT_FOR=ocheck      # 살아 있으면 시작하지 않는 것 · 끝나기를 기다릴 것 (B2O3 산소 자리의 확인 — GPU 를 비웠다 채웠다 해서 틈에 끼어들면 안 된다)
T=li2s_s2b; BUNDLE=B; CAP_GPUH=12      # 이 묶음의 상한 (GPU-h) — 2 단계 전체는 60 (결정 D-2026-12-28-li2s-stage2-dft-check · UMA 4 + A 30 + B 12 + 장벽 14)
R=$K/runs/li2s_s2b_gabia; ME=$K/li2s_stage2b_gabia.sh; G=$R.log; FREE_GB=60
SEAL=0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe; PLAN=dd2a76fde89333700c74354fb70ce95e7c4f6699bb123d807014d50eb3158b4c
TARGETS=db/properties/li2s_cathode_doping_stage2_targets_2026_12_30.json       # 1 단계와 큰 셀 다시 찾기에서 만든 대상 파일 (지문은 아래 PINS)
RULES="D-2026-12-08-li2s-cathode-doping-screen D-2026-12-28-li2s-stage2-dft-check"      # 원장에서 지금도 비준돼 있어야 시작한다
TAR_URL=https://www.physics.rutgers.edu/gbrv/all_pbe_UPF_v1.5.tar.gz; TAR_SHA=4ebfeaa4c9d916c1ac2da6e89ec888fdffce096714f1956db01fea5ec9c9e4f0
PINS="c5cdb3e969b53a9f0c5e85a3b5c33563895fcda6a5e61c2adacbfce496dd99ce  tools/doping/li2s_stage2.py
3a75299e103eeaf4761f3b9ce70046103cc462ed1c4c8781506aa39645f4b478  tools/doping/li2s_stage1.py
ba898d41d72815f828ac68c866204a6fdca7fa824b6a2f2d2fa1cbf00700b853  tools/doping/li2s_stage0_gap.py
ffa4357d6e719d72d8863cadded7dbc81e9367b6740937dab6692a0988322613  tools/doping/li2s_stage0_refs.py
ba7c2888509ba01f537c8162156395e44dc41433e87492d0f50170983e2e98bb  tools/doping/li2s_stage0_run.py
6de23ea9042d903ffe61a84c0f2ef6212b25e7e792ba9de36f88f0237e6bc7d1  tools/doping/run_li2s_stage0_kgy.sh
519248b103646d9e8728f49736daf0d05d6a6d892258445fe71220d2c3458e4b  tools/doping/watch_li2s_stage0.sh
5b5ee674f88871329af1ccb72301a32ec18d4419255e2927db2f854e3618fa7b  tools/doping/li2s_screen.py
9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095  tools/doping/li2s_orbits.py
59d0cad60e9631230d028297e053dbb3f43f704decbe13e83fe3c8511d6006fa  tools/cascade/dissolution_energy.py
0369973016775f06511149da2778d2c6ffb85878a0ff239799dc60f540af6580  tools/cascade/element_effects.py
40306eaea0ed76d733d9fd46c8c9cff920bdc71f79de9d1107385433e1200163  tools/sei/build_neb_inputs.py
fbf62b7ec9744fed9309d9684901e1ee2e4bb40904cb91c3ec4994fc3cf7a464  tools/sei/electronic_class.py
30d0933be7b29c51cbf29d7baa9d2c61efd233466c6df23e0a72f48d2ef30431  tools/sei/extract_gap.py
de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53  tools/lib/qe_gpu_runtime.sh
ea8b39c66e3f0baffaa49e6d59d79fdad92f4d4daab5cd2c832854896e6a17df  tools/zn/zn_collect.py
5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777  db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json
82b54c66a9c9e5dffcf42855cfcff0a4ec37c96741729dbdad2188d277378629  db/properties/li2s_cathode_doping_stage2_targets_2026_12_30.json
6c2a0c33c45cb462fc92676470228fee35d84985397768d1765e4c2ece77ed24  db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json
5eda0478b1eee6d941ddd54f720e29128f3c86ee8ee14bc34728b96a6c3e16da  db/inputs/li2s_cathode_doping_stage0_2026_12_08/pseudo/SHA256SUMS"
MORE="db/governance/decisions.json db/inputs/li2s_cathode_doping_stage0_2026_12_08 db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json"      # 지문을 봉인이나 비준 검사가 보는 것

stop() { echo "⛔ $1"; exit 1; }          # 붙이는 줄이 이어서 '화면을 그대로 보내 주세요' 를 찍는다
short() { echo "${1/#$HOME/\~}"; }
has() { tmux has-session -t "=$1" 2> /dev/null; }
alive() { local p; p=$(cat "$R/runner.pid" 2> /dev/null); [ -n "$p" ] && tr '\0' ' ' 2> /dev/null < "/proc/$p/cmdline" | grep -q run_li2s_stage0_kgy; }     # 그 PID 가 정말 우리 러너인가
pinned() { ( cd "$1" && printf '%s\n' "$PINS" | sha256sum -c --quiet - ) > /dev/null 2>&1; }
tools() { D=$(cat "$G/TOOLS" 2> /dev/null); [ -n "$D" ] && pinned "$D" || stop "풀어 둔 도구가 없거나 지문이 다르다 ($(short "$G"))"; }
drv() { local c=$1; shift; OPENBLAS_NUM_THREADS=1 "$PY" "$D/tools/doping/li2s_stage2.py" "$c" --expect-seal "$SEAL" "$@"; }

start() {
  local s i REV
  echo "gabia — GPU run (QE · 잡을 하나씩 · 이 묶음 $CAP_GPUH GPU 시간 안) · CPU 는 검사만 (지문 · 입력 계획 · run 아님) · 다른 프로그램은 건드리지 않는다"
  for s in $T $OTHERS; do has $s && stop "tmux $s 가 이미 있다 — 새로 시작하지 않는다 (watch 줄로 본다)"; done
  alive && stop "러너가 아직 돈다 — watch 줄로 본다"
  [ -x "$PY" ] && [ -x "$PWX" ] || stop "uma python 이나 GPU pw.x 가 없다 — 이 줄이 맞는 기계인가"
  echo "== ① 파일 풀기 · 지문 · 비준"
  REV=$(git -C "$M" rev-parse --verify -q 'FETCH_HEAD^{commit}') || stop "저장소 사본에 받은 판이 없다 ($(short "$M"))"
  D=$K/li2s_s2_tools/${REV:0:12}; mkdir -p "$D" "$G" "$R" && git -C "$M" archive "$REV" $MORE | tar -x -C "$D" || stop "필요한 파일을 못 풀었다"
  pinned "$D" || git -C "$M" archive "$REV" $(printf '%s\n' "$PINS" | awk '{ print $2 }') | tar -x -C "$D" || stop "필요한 파일을 못 풀었다"          # 이미 맞게 풀어 둔 폴더에 덮어쓰지 않는다
  if ! pinned "$D"; then          # 이어 돌리는데 다른 일 때문에 공용 도구가 바뀌었다 → 처음에 푼 것을 그대로 쓴다 (원장만 새것)
    s=$(cat "$G/TOOLS" 2> /dev/null)
    [ -n "$s" ] && [ "$s" != "$D" ] && pinned "$s" && tar -c -C "$s" $(printf '%s\n' "$PINS" | awk '{ print $2 }') | tar -x -C "$D" && echo "   공용 도구가 그 사이에 바뀌었다 — 처음 시작할 때 푼 것으로 이어 돈다"
    pinned "$D" || stop "도구나 카드가 이 스크립트가 아는 것과 다르다 — 시작하지 않았다"
  fi
  "$PY" - "$D/db/governance/decisions.json" $RULES <<'EOF' || stop "카드나 2 단계 결정이 원장에 비준된 것으로 없다 — 시작하지 않았다"
import json, sys
by = {}
for x in json.load(open(sys.argv[1], encoding='utf-8'))['decisions']:
    by.setdefault(x.get('id'), []).append(x)
for i in sys.argv[2:]:
    d = by.get(i, [])
    if not (len(d) == 1 and d[0].get('decision_state') == 'active' and d[0].get('status') in (None, 'active') and (d[0].get('ratification') or {}).get('state') == 'ratified'):
        sys.exit(f'   {i}: 비준된 항목이 아니다')
EOF
  echo "   판: $(git -C "$M" --no-pager log -1 --format='%h %s' "$REV" | cut -c1-90) · 지문 $(printf '%s\n' "$PINS" | wc -l) 개 맞음 · 비준돼 있다"
  i=$(df -Pk "$R" | awk 'NR == 2 { print int($4 / 1048576) }')
  [[ $i =~ ^[0-9]+$ ]] && [ "$i" -ge "${MIN_FREE_GB:-$FREE_GB}" ] || stop "디스크가 모자란다 — 빈 곳 ${i:-?} GB (${MIN_FREE_GB:-$FREE_GB} GB 넘게 필요하다) · 시작하지 않았다"
  echo "== ② 새 원소의 PP 묶음 (GBRV v1.5) 과 입력 계획 — 검사용 (CPU 몇 초 · run 아님) · 빈 디스크 $i GB"
  if ! echo "$TAR_SHA  $TAR" | sha256sum -c --quiet - > /dev/null 2>&1; then
    mkdir -p "${TAR%/*}"; rm -f "$TAR.part"; curl -fsSL --retry 3 --max-time 600 -o "$TAR.part" "$TAR_URL" || { rm -f "$TAR.part"; stop "GBRV 묶음을 못 받았다 ($TAR_URL) — 시작하지 않았다"; }
    echo "$TAR_SHA  $TAR.part" | sha256sum -c --quiet - > /dev/null 2>&1 || { rm -f "$TAR.part"; stop "받은 GBRV 묶음의 지문이 다르다 — 시작하지 않았다"; }
    mv -f "$TAR.part" "$TAR" || stop "GBRV 묶음을 못 옮겼다"; echo "   받았다 — $(short "$TAR")"
  fi
  echo "   GBRV 묶음 지문 맞음"
  drv dft-plan --targets "$D/$TARGETS" --bundle $BUNDLE --expect-plan "$PLAN" || stop "입력 계획이 이 기계에서 다르게 나온다 — 시작하지 않았다"
  echo "$D" > "$G/TOOLS" || stop "기록 폴더에 못 쓴다"
  echo "== ③ 러너 — tmux $T · $(short "$R")$([ -e "$R/s2_meta.json" ] && echo ' · 앞서 돌던 폴더라 이어 돈다')"
  rm -f "$R/state.txt" "$R/cur.txt" "$G/WAIT" || stop "앞 런의 상태 글을 못 지웠다"          # 앞 런의 상태 · 지금 잡을 이번 것으로 읽지 않게
  tmux new-session -d -s $T "PATH=$(printf %q "$PATH") exec bash '$ME' run >> '$G/runner.log' 2>&1" || stop "tmux 를 못 띄웠다"
  echo "== ④ 첫 잡이 뜨기를 기다린다 (GPU · pw.x · 봉인 · 계획을 한 번씩 본다) — 보통 1–2 분"
  for i in $(seq "${START_WAIT:-60}"); do
    sleep 5
    [ -e "$G/WAIT" ] && break
    if [ ! -e "$R/state.txt" ]; then     # 새 러너가 상태를 쓰기 전 — 앞 런의 멈춤 표시를 보지 않는다
      has $T && continue
      sleep 1; [ -e "$R/state.txt" ] || stop "러너가 시작하지 못했다 — $(tail -n 1 "$G/runner.log" 2> /dev/null | cut -c1-200)"
    fi
    [ -e "$R/STOPPED.txt" ] && { echo "   $(tail -n +2 "$R/STOPPED.txt" | cut -c1-300)"; stop "러너가 멈췄다"; }
    s=$(sed -n 's/^PHASE=//p' "$R/state.txt" 2> /dev/null)
    case "$s" in J) [ -e "$R/cur.txt" ] && break;; C|END) break;; esac          # 잡 단계에 들어선 것만으로는 시작이 아니다 — 첫 잡이 떠야 시작이다
  done
  if [ -e "$G/WAIT" ]; then echo "✅ 걸어 뒀다 — $(cat "$G/WAIT")"
  else
    sed -n 's/^MSG=/   지금: /p' "$R/state.txt" 2> /dev/null
    case "$s" in
      END) echo "✅ 이미 다 끝난 런이다 — 올리기 줄을 붙인다";;
      J|C) echo "✅ 시작했다 — 저절로 이어지고 저절로 끝난다 (어림 3 – 9 시간)";;
      *) echo "✅ 러너는 떠 있고 처음 점검 중이다 (GPU 를 다른 잡이 쓰면 6 시간까지 기다렸다가 저절로 시작한다)";;
    esac
  fi
  echo "화면은 이 한 줄:"; echo "watch -n 30 'bash $(short "$ME" | sed 's/^~/$HOME/') watch'"
}

run() {          # tmux 안 — 앞 계산이 끝나기를 기다렸다가 (있으면) 러너로 넘어간다
  local w t=
  tools; echo "[$(date '+%F %T')] 시작"
  for w in $WAIT_FOR; do while has "$w"; do
    [ -n "$t" ] || { t=1; echo "[$(date '+%F %T')] $w 가 끝나기를 기다린다"; }
    echo "먼저 도는 계산 (tmux $w) 이 끝나면 저절로 시작한다" > "$G/WAIT"; sleep "${WAIT_POLL:-60}"
  done; done
  rm -f "$G/WAIT"
  export MODE=S2 BUNDLE PY PWX SEAL TARGETS PP_TAR="$TAR" EXPECT_PLAN="$PLAN" CAP_GPUH OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1
  exec bash "$D/tools/doping/run_li2s_stage0_kgy.sh" "$D" "$R"
}

case "${1:-start}" in
  start) start;;
  run) run;;
  watch)
    D=$(cat "$G/TOOLS" 2> /dev/null); [ -n "$D" ] || { echo "══ Li₂S 2 단계 · DFT · 큰 셀 · gabia · $(date '+%m-%d %H:%M:%S') ══"; echo "아직 시작하지 않았다"; exit 0; }
    if [ -e "$G/WAIT" ] && has $T; then echo "══ Li₂S 2 단계 · DFT · 큰 셀 · gabia · $(date '+%m-%d %H:%M:%S') ══"; echo "기다림  $(cat "$G/WAIT")"
    else TMUX_SESSION=$T bash "$D/tools/doping/watch_li2s_stage0.sh" "$R"; fi;;
  stop)
    has $T || { echo "✅ 도는 러너가 없다"; exit 0; }
    if [ -e "$G/WAIT" ]; then tmux kill-session -t "=$T"; rm -f "$G/WAIT"; echo "✅ 기다리던 것을 거뒀다 — 다시 걸 때는 시작한 줄을 붙인다"; exit 0; fi
    : > "$R/PAUSE_NOW"; echo "   멈추라고 적었다 — 지금 잡을 걸음 끝에서 멈춘다 (길어야 15 분)"
    for i in $(seq "${STOP_WAIT:-200}"); do has $T || { echo "✅ 멈췄다 — 이어 돌릴 때는 시작한 줄을 다시 붙인다"; exit 0; }; sleep 5; done
    stop "아직 안 멈췄다 — watch 줄로 본다";;
  upload)
    { has $T || alive; } && stop "아직 돈다 — 끝난 뒤에 (먼저 올리고 싶으면 멈추는 줄을 붙인다)"
    tools; echo "gabia — 결과 묶기 · 누출 검사 (검사용 CPU 1 분 안팎 · run 아님) → 커밋 → push · 계산 폴더는 그대로 둔다"; drv upload --run "$R" --repo "$M" --label gabia;;
  *) echo "쓰는 법: bash li2s_stage2b_gabia.sh [start | watch | stop | upload]"; exit 2;;
esac
