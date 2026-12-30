#!/usr/bin/env bash
# li2s_bigcell_kgy.sh — Li₂S 양극 도핑 2 단계의 첫 일 (큰 셀 4×4×4 에서 가장 낮은 배치를 UMA 로 다시 찾기 · 도펀트 여섯 · 배치 1,034) 을 kgy 의 GPU 한 장에서 돈다.
#   붙이는 줄 = kb/projects/li2s_bigcell_kgy_line_2026_12_30.md (그 줄이 이 파일의 지문을 확인하고 부른다) · 1 단계의 스크립트를 그대로 물려받았다
#   start  = 이미 도나 → 저장소 새 판 · 지문 → 카드 · 2 단계 결정이 원장에 비준돼 있나 → 디스크 → 계획 (검사용 CPU ≈ 10 초) → tmux li2s_big 에서 시작.
#            멈췄거나 꺼진 뒤에도 같은 줄이다 (끝난 과제는 다시 안 돈다).
#   watch  = 화면 (watch -n 30 으로 부른다)        stop = 돌던 과제만 마치고 잠깐 멈춘다 (과제 하나는 몇 초 – 몇 분)
#   upload = 지금까지의 기록을 묶음 → 누출 검사 → 커밋 → 푸시 (GitHub 아이디 · 토큰을 묻는다). 다 안 끝났어도 올릴 수 있다 (새 폴더로 간다).
#   run    = tmux 안에서만 (start 가 부른다): 남은 과제 세기 → GPU 가 비면 조각 둘 → 끝나면 다시 세기 … 다 끝날 때까지.
# ⛔ 못 하는 것: 판정 · 순위를 내지 않는다 (저장소에서 읽는다) · 다른 프로그램을 끄지 않는다 · 계산 폴더를 지우지 않는다 · 에너지 값을 화면에 안 찍는다 ·
#   GPU 가 비었는지는 조각을 띄우기 전에만 본다 (도는 중에 다른 잡이 붙는 것은 못 막는다) · 시간 상한 4 시간은 구동기가 센다 (이 폴더에서 쓴 시간만).
set +H; set -o pipefail; export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
B=claude/friendly-meitner-lldvar; M=$HOME/lldvar; W=$HOME/work/wt_li2s_s0; R=$HOME/work/runs/li2s_big_kgy; T=li2s_big; ME=$HOME/work/li2s_bigcell_kgy.sh
PY=$HOME/apps/miniforge3/envs/uma/bin/python; DRV=tools/doping/li2s_bigcell.py
SEAL=0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe; PLAN=59abd5be57894e2828818c77124e3e19fc48582b1c32f211e05dc6a16e413a54
RULES="D-2026-12-08-li2s-cathode-doping-screen D-2026-12-28-li2s-stage2-dft-check"      # 원장에서 지금도 비준돼 있어야 시작한다
OUTS=db/raw/li2s_cathode_doping_bigcell_2026_12_30      # 결과가 올라갈 자리 (안에 kgy_<단계>_<남은 과제>)
FREE_GB=5; CAP_H=4; ALL_H=60      # 이 줄의 상한 · 2 단계 전체의 상한 (UMA 와 DFT 를 합쳐서)
IN=db/inputs/li2s_cathode_doping_stage0_2026_12_08
PINS=(
  "92cdac2b68c2e2e2b0cddfab762c4d4df78963c98055a5a9ee13ee65893f02df  tools/doping/li2s_bigcell.py"
  "3a75299e103eeaf4761f3b9ce70046103cc462ed1c4c8781506aa39645f4b478  tools/doping/li2s_stage1.py"
  "ffa4357d6e719d72d8863cadded7dbc81e9367b6740937dab6692a0988322613  tools/doping/li2s_stage0_refs.py"
  "ba7c2888509ba01f537c8162156395e44dc41433e87492d0f50170983e2e98bb  tools/doping/li2s_stage0_run.py"
  "5e9b4b1fc922c80c19dc489a370ce086dca186e3417073d04eb5494a5546c2a0  tools/doping/run_li2s_stage0_kgy.sh"
  "5b5ee674f88871329af1ccb72301a32ec18d4419255e2927db2f854e3618fa7b  tools/doping/li2s_screen.py"
  "9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095  tools/doping/li2s_orbits.py"
  "59d0cad60e9631230d028297e053dbb3f43f704decbe13e83fe3c8511d6006fa  tools/cascade/dissolution_energy.py"
  "0369973016775f06511149da2778d2c6ffb85878a0ff239799dc60f540af6580  tools/cascade/element_effects.py"
  "40306eaea0ed76d733d9fd46c8c9cff920bdc71f79de9d1107385433e1200163  tools/sei/build_neb_inputs.py"
  "fbf62b7ec9744fed9309d9684901e1ee2e4bb40904cb91c3ec4994fc3cf7a464  tools/sei/electronic_class.py"
  "30d0933be7b29c51cbf29d7baa9d2c61efd233466c6df23e0a72f48d2ef30431  tools/sei/extract_gap.py"
  "5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777  db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json"
  "3251cf00a4e98822150464acd725aee1de150b08afd281d306139c1531e33d42  db/raw/li2s_cathode_doping_stage1_2026_12_28/kgy_END_0/SHA256SUMS"
  "6c2a0c33c45cb462fc92676470228fee35d84985397768d1765e4c2ece77ed24  $IN/manifest.json"
)

stop() { echo "⛔ $1"; exit 1; }          # 붙이는 줄이 이어서 '화면을 그대로 보내 주세요' 를 찍는다
tilde() { local h="${HOME%/}"; printf '~%s' "${1#"$h"}"; }
alive() { local p; p=$(cat "$R/runner.pid" 2>/dev/null); [ -n "$p" ] && tr '\0' ' ' 2>/dev/null < "/proc/$p/cmdline" | grep -q li2s_bigcell_kgy; }      # 그 PID 가 정말 우리 러너인가
drv() { local c=$1; shift; HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=1 "$PY" "$W/$DRV" "$c" --expect-seal "$SEAL" "$@"; }

start() {
  export GIT_TERMINAL_PROMPT=0
  echo "kgy — GPU run (UMA 이완 · 조각 둘 · tmux 러너 · 1 – 2 시간쯤) · CPU 는 검사만 (지문 · 계획 · run 아님) · 다른 프로그램은 건드리지 않는다"
  local s i
  for s in "$T" li2s_s1 li2s_s2; do tmux has-session -t "=$s" 2>/dev/null && stop "tmux $s 가 이미 있다 — 새로 시작하지 않는다 (watch 줄로 본다)"; done
  alive && stop "러너가 아직 돈다 — watch 줄로 본다"
  [ -x "$PY" ] || stop "uma python 이 없다"
  echo "== ① 저장소 새 판 — $(tilde "$W")"
  if [ -e "$W" ]; then git -C "$W" fetch -q origin "$B" && git -C "$W" checkout -q --detach FETCH_HEAD || stop "저장소의 새 판을 못 받았다"
  else git -C "$M" fetch -q origin "$B" && git -C "$M" worktree add -q --detach "$W" FETCH_HEAD || stop "저장소 사본을 못 만들었다"; fi
  echo "   판: $(git -C "$W" --no-pager log --oneline -1 | cut -c1-90)"
  ( cd "$W" && printf '%s\n' "${PINS[@]}" | sha256sum -c --quiet - ) || stop "도구나 카드가 이 스크립트가 아는 것과 다르다 — 시작하지 않았다"
  echo "   지문 ${#PINS[@]} 개 맞음"
  "$PY" - "$W/db/governance/decisions.json" "$ALL_H" $RULES <<'EOF' || stop "카드나 2 단계 결정이 원장에 비준된 것으로 없다 — 시작하지 않았다"
import json, sys
by = {}
for x in json.load(open(sys.argv[1], encoding='utf-8'))['decisions']:
    by.setdefault(x.get('id'), []).append(x)
for i in sys.argv[3:]:
    d = by.get(i, [])
    if not (len(d) == 1 and d[0].get('decision_state') == 'active' and d[0].get('status') in (None, 'active') and (d[0].get('ratification') or {}).get('state') == 'ratified'):
        sys.exit(f'   {i}: 비준된 항목이 아니다')
if by[sys.argv[4]][0]['machine']['cap_gpu_h'] != int(sys.argv[2]):
    sys.exit('   상한이 이 스크립트가 아는 수와 다르다')
EOF
  echo "   카드 · 2 단계 결정 (전체 상한 $ALL_H 시간) 이 비준돼 있다 · 이 줄은 $CAP_H 시간까지만"
  mkdir -p "$R/log" || stop "실행 폴더를 못 만들었다"
  i=$(df -Pk "$R" | awk 'NR == 2 {print int($4 / 1048576)}')
  [[ $i =~ ^[0-9]+$ ]] && [ "$i" -ge "${MIN_FREE_GB:-$FREE_GB}" ] || stop "디스크가 모자란다 — 빈 곳 ${i:-?} GB (${MIN_FREE_GB:-$FREE_GB} GB 넘게 필요하다) · 시작하지 않았다"
  echo "== ② 계획 — 검사용 (CPU ≈ 10 초 · 원자료 · 명단을 다시 본다 · run 아님) · 빈 디스크 $i GB"
  timeout 300 "$PY" "$W/$DRV" init --expect-seal "$SEAL" --expect-plan "$PLAN" --run "$R" || stop "계획이 이 기계에서 다르게 나온다 — 시작하지 않았다"
  rm -f "$R/STOP" "$R/END.txt" "$R/STOPPED.txt" "$R/PAUSED.txt" "$R/state.txt" || stop "앞 런의 상태 글을 못 지웠다"
  echo "== ③ 러너 — tmux $T · $(tilde "$R")"
  tmux new-session -d -s "$T" "exec bash '$ME' run >> '$R/log/runner.log' 2>&1" || stop "tmux 를 못 띄웠다"
  echo "== ④ 첫 확인을 기다린다 (UMA 판 · 1 단계와 같은 에너지가 나오나) — 보통 2–3 분"
  for i in $(seq "${START_WAIT:-60}"); do
    sleep 5
    [ -e "$R/STOPPED.txt" ] && { sed 's/^/   /' "$R/STOPPED.txt" | cut -c1-300; stop "러너가 멈췄다"; }
    { [ -e "$R/END.txt" ] || grep -qs '^TASK=' "$R"/cur.s*.txt && [ "$(cat "$R"/rec/*.jsonl 2>/dev/null | head -6 | wc -l)" = 6 ]; } && break
    alive || { sleep 2; [ -e "$R/END.txt" ] && break; alive || [ -e "$R/STOPPED.txt" ] || stop "러너가 시작하지 못했다 — $(tail -n 1 "$R/log/runner.log" 2>/dev/null | cut -c1-200)"; }
  done
  echo "   지금: $(cat "$R/state.txt" 2>/dev/null)"
  echo "✅ 걸어 뒀다 — 저절로 이어지고 저절로 끝난다. 화면은 아래 한 줄:"
  echo "watch -n 30 'bash \$HOME/work/li2s_bigcell_kgy.sh watch'"
}

# ---------------------------------------------------------------- 러너 (tmux 안)
st() { printf '%s\n' "$1" > "$R/state.tmp" && mv "$R/state.tmp" "$R/state.txt"; echo "[$(date '+%F %T')] $1"; }
fin() { st "$2"; printf '%s\n%s\n' "$(date '+%F %T')" "$2" > "$R/$1.txt"; exit 0; }
why() { local x; x=$(grep -ahE '^(⛔|⏸)' "$R"/log/work.s*.log 2>/dev/null | tail -n 1); [ -n "$x" ] || x=$(tail -qn 1 "$R"/log/work.s*.log 2>/dev/null | tail -n 1); echo "${x:0:240}"; }
shard() {      # 조각 하나 — 까닭 있는 끝 (0 · 3 – 6) 은 그대로, 갑자기 죽은 것 (다른 코드) 은 30 초 뒤 다시 (세 번까지)
  local rc k; for k in 1 2 3; do
    drv work --run "$R" --shard "$1/$2" >> "$R/log/work.s$1.log" 2>&1; rc=$?
    case $rc in 0|3|4|5|6) break;; esac
    echo "[$(date '+%F %T')] 조각 $1 이 코드 $rc 로 죽었다 ($k 번째)"; sleep "${RETRY_WAIT:-30}"
  done
  [ "$rc" = 3 ] && : > "$R/STOP"; return "$rc"      # 멈춤이면 다른 조각도 지금 과제까지만
}
run() {
  local n=2 ran=0 last=-1 c s stage left i p rcs t0      # n = 이번에 띄울 조각 · ran = 앞 판에 띄운 조각 · last = 앞 판이 시작할 때의 기록 수
  echo $$ > "$R/runner.pid"; cd "$R" || exit 1
  eval "$(sed -n '/^GPU_RESTRICTED_MSG=/,/^_gpu_gate_note()/p' "$W/tools/doping/run_li2s_stage0_kgy.sh" | sed '$d')"      # GPU 가 비었나 — 0 단계 러너의 것 그대로 (지문으로 묶인 파일)
  declare -F _gpu_free_q _gpu_sample > /dev/null || fin STOPPED "GPU 확인 함수를 못 읽었다"
  ( while kill -0 $$ 2>/dev/null; do echo "$(date +%s) $(_nvq --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | head -1)" >> "$R/gpumem.csv"; sleep 60; done ) > /dev/null 2>&1 &
  while :; do
    s=$(drv left --run "$R") || fin STOPPED "남은 과제를 못 셌다 — $(printf '%s' "$s" | tail -n 1 | cut -c1-200)"
    read -r stage left <<< "$s"; [[ $stage =~ ^(C|S|R|N|END)$ && $left =~ ^[0-9]+$ ]] || fin STOPPED "남은 과제를 못 셌다 ($s)"
    [ "$stage" = END ] && fin END "다 끝났다 — 올리기 줄을 붙인다"
    c=$(cat "$R"/rec/*.jsonl 2>/dev/null | wc -l)
    if [ "$c" = "$last" ]; then [ $ran = 1 ] && fin STOPPED "한 조각으로도 나아가지 않는다 (남은 과제 $left) — $(why)"; n=1; fi      # 앞 판에서 기록이 하나도 안 늘었다 → 한 조각으로 한 번 더
    last=$c; ran=$n; t0=$(date +%s)
    until _gpu_free_q; do
      [ $(( $(date +%s) - t0 )) -ge "${GPU_WAIT_MAX:-21600}" ] && fin STOPPED "GPU 가 6 시간 동안 안 비었다 — $GPU_WHY"
      [ -e "$R/STOP" ] && fin PAUSED "잠깐 멈춤 — 시작 줄로 이어 돈다"
      st "GPU 가 비기를 기다린다 — $GPU_WHY"; sleep "${GPU_POLL:-60}"
    done
    echo "$stage $left $(date +%s) $n" > "$R/round.txt"; rm -f "$R"/cur.s*.txt; st "$stage 단계 — 남은 과제 $left · 조각 $n"
    p=(); rcs=; for ((i = 0; i < n; i++)); do shard "$i" "$n" & p+=($!); done
    for i in "${p[@]}"; do wait "$i"; rcs+=" $?"; done
    case "$rcs " in
      *' 3 '*) fin STOPPED "멈췄다 — $(why)";;
      *' 5 '*) fin STOPPED "GPU 를 쓴 시간이 이 줄의 상한 $CAP_H 시간에 닿았다 — 화면을 보내 주세요";;
      *' 6 '*) fin PAUSED "잠깐 멈춤 — 시작 줄로 이어 돈다";;
      *' 4 '*) n=1;;          # 메모리가 모자라 미룬 것만 남았다 — 한 조각으로
      *) n=2;;
    esac
  done
}

# ---------------------------------------------------------------- 화면
watch_() {
  local stage= left= t0= n= now f i mark a TASK K N START STEP FMAX eta=0 e
  now=$(date +%s); echo "══ Li₂S 2 단계 · 큰 셀의 배치 다시 찾기 · UMA (GPU) · $(date '+%m-%d %H:%M:%S') ══"
  [ -e "$R/bigcell_meta.json" ] || { echo "아직 시작하지 않았다"; return 0; }
  echo "러너   | $(alive && echo '도는 중' || echo '꺼져 있음') · $(cat "$R/state.txt" 2>/dev/null)"
  read -r stage left t0 n < "$R/round.txt" 2>/dev/null; [ -e "$R/END.txt" ] && stage=END
  a=대기; [ -z "$stage" ] || a=끝
  for i in "C 큰 셀의 배치 1,034" "S 바뀐 배치의 작은 셀 짝" "R 빈자리를 멀리 옮긴 상태" "N 이동 경로 (NEB)"; do
    mark=$a; [ "${i%% *}" = "$stage" ] && { mark=진행; a=대기; }
    echo "단계   | [$mark] ${i#* }"
  done
  for f in "$R"/cur.s*.txt; do
    [ -e "$f" ] && [ ! -e "$R/END.txt" ] || continue
    TASK= K= N= START= STEP= FMAX=; while IFS='=' read -r i e; do case $i in TASK|K|N|START|STEP|FMAX) printf -v "$i" '%s' "$e";; esac; done < "$f"
    e=; [[ $K =~ ^[0-9]+$ && $N =~ ^[0-9]+$ && $t0 =~ ^[0-9]+$ ]] && [ "$K" -gt 1 ] && { e=$(( (N - K + 1) * (now - t0) / (K - 1) )); [ "$e" -gt "$eta" ] && eta=$e; }
    f=${f##*cur.s}; echo "조각 ${f%.txt} | $K / $N · $(printf '%s' "$TASK" | cut -c1-60) · 이 과제 $(( now - ${START:-$now} )) 초째${STEP:+ · 경로 걸음 $STEP${FMAX:+ · 힘 $FMAX}}"
  done
  [ "$eta" -gt 0 ] && alive && echo "남음   | 이 단계는 이 빠르기로 ≈ $(( (eta + 59) / 60 )) 분 더 (배치가 바뀐 도펀트가 있으면 뒤 단계가 붙는다)"
  echo "기록   | $(cat "$R"/rec/*.jsonl 2>/dev/null | wc -l) 줄 · 수렴 못 함 $(grep -ahoE '\] [CSRN] [0-9]+/[0-9]+ [^ ]+ failed' "$R"/log/work.s*.log 2>/dev/null | wc -l) · 자리 바뀜 등 표지 $(grep -ahoE '\] [CSRN] [0-9]+/[0-9]+ [^ ]+ flagged' "$R"/log/work.s*.log 2>/dev/null | wc -l)"
  echo "시간   | GPU 를 쓴 시간 $(cat "$R"/clock/*.txt 2>/dev/null | sort -n | awk '{a = ($1 > e) ? $1 : e; if ($2 > a) t += $2 - a; if ($2 > e) e = $2} END {printf "%.1f", t / 3600}') / 상한 $CAP_H 시간"
  echo "GPU    | $(tail -n 1 "$R/gpumem.csv" 2>/dev/null | cut -d' ' -f2) MiB 지금 · $(cut -d' ' -f2 "$R/gpumem.csv" 2>/dev/null | sort -n | tail -n 1) MiB 최대"
  for f in STOPPED PAUSED END; do [ -e "$R/$f.txt" ] && echo "$([ $f = END ] && echo '끝  ' || echo '⚠   ')   | $(tr '\n' ' ' < "$R/$f.txt" | cut -c1-300)"; done
  echo "판정   | 여기서는 안 한다 (올린 뒤 저장소에서 읽는다)"
  tail -qn 1 "$R"/log/work.s*.log 2>/dev/null | cut -c1-160
}

# ---------------------------------------------------------------- 올리기
leaks() {   # 커밋에 넣을 파일에 홈 경로 · 계정 · 주소 · 기계 이름 · 키 꼴이 있나 (압축 파일은 풀어서) — 있거나 검사가 실패하면 멈춘다
  local u h z=$W/.li2s_gz_check; u=$(id -un); h=$(hostname)
  { find "$W/$OUT" -type f ! -name '*.gz' -exec cat {} + && find "$W/$OUT" -name '*.gz' -exec gzip -dc {} +; } > "$z" || stop "묶은 파일을 못 읽었다 — 올리지 않았다"
  grep -qaF -f <(printf '%s\n' "$HOME" "/$u/" "$u@" $(hostname -I 2>/dev/null)) "$z"; [ $? -eq 1 ] || { rm -f "$z"; stop "올릴 파일에 홈 경로 · 계정 · 주소가 있다 (또는 검사 실패) — 올리지 않았다"; }
  grep -qawF -e "$h" "$z"; [ $? -eq 1 ] || { rm -f "$z"; stop "올릴 파일에 기계 이름이 있다 — 올리지 않았다"; }
  grep -qaE -e '-----BEGIN [A-Z ]*PRIVATE KEY' -e 'gh[pousr]_[A-Za-z0-9]{30,}' -e 'hf_[A-Za-z0-9]{30,}' -e 'AKIA[0-9A-Z]{16}' "$z"; [ $? -eq 1 ] || { rm -f "$z"; stop "키 꼴 문자열이 있다 — 올리지 않았다"; }
  rm -f "$z"
}
upload() {
  echo "kgy — 기록 묶기 (검사용 CPU 1 분 안팎 · run 아님) → 커밋 → 푸시 (GitHub 아이디 · 토큰을 묻는다) · 계산 폴더는 그대로 둔다"
  local s; alive && stop "러너가 아직 돈다 — 끝난 뒤에 (먼저 올리고 싶으면 멈추는 줄을 붙인다)"
  [ -e "$R/bigcell_meta.json" ] || stop "실행 폴더가 없다"
  s=$(drv left --run "$R") || stop "남은 과제를 못 셌다 — $s"
  OUT=$OUTS/kgy_${s/ /_}; echo "   지금 상태: ${s/ / · 남은 과제 }"
  git -C "$W" fetch -q origin "$B" || stop "저장소의 새 판을 못 받았다"
  if git -C "$W" cat-file -e "FETCH_HEAD:$OUT/SHA256SUMS" 2>/dev/null; then echo "✅ 이미 올라가 있다 — $OUT"; return 0; fi
  if git -C "$W" cat-file -e "HEAD:$OUT/SHA256SUMS" 2>/dev/null; then echo "== 앞서 만든 커밋이 있다 — 푸시만 다시 한다"
  else
    [ -e "$W/$OUT" ] && { git -C "$W" reset -q -- "$OUT"; mv "$W/$OUT" "$W.li2s_half_$(date +%m%d_%H%M%S)" || stop "앞서 만들다 만 묶음을 못 옮겼다"; }
    git -C "$W" checkout -q --detach FETCH_HEAD || stop "저장소의 새 판으로 못 바꿨다"
    ( cd "$W" && printf '%s\n' "${PINS[@]}" | sha256sum -c --quiet - ) || stop "저장소의 도구가 이 계산을 시작한 것과 다르다 — 올리지 않았다"
    echo "== ① 묶기"
    mkdir -p "$W/$OUTS" && drv export --run "$R" --out "$W/$OUT" && ( cd "$W/$OUT" && sha256sum -c --quiet SHA256SUMS ) || stop "묶기가 멈췄다"
    echo "   $(wc -l < "$W/$OUT/SHA256SUMS") 파일 · $(du -sh "$W/$OUT" | cut -f1)"
    echo "== ② 누출 검사"; leaks; echo "   누출 0"
    git -C "$W" add "$OUT" && git -C "$W" commit -q -m "li2s cathode doping stage 2: kgy raw (UMA search in the larger cell, stage ${s% *}, ${s#* } tasks left)" \
      -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QtbBQvJTvwH5CtkzA6CTzs" || stop "커밋이 멈췄다"
  fi
  git -C "$W" rebase -q FETCH_HEAD || { git -C "$W" rebase --abort 2>/dev/null; stop "저장소의 새 판 위로 못 얹었다"; }
  echo "== ③ 푸시 — GitHub 아이디와 토큰을 묻는다"
  git -C "$W" push -q origin "HEAD:$B" || stop "푸시가 안 됐다 — 같은 줄을 다시 붙이면 푸시만 다시 한다"
  echo "✅ 올렸다 — $(git -C "$W" rev-parse HEAD | cut -c1-12) · $OUT"
}

case "${1:-}" in
  start) start;; run) run;; watch) watch_;; upload) upload;;
  stop) alive || stop "도는 러너가 없다"; : > "$R/STOP"; echo "✅ 멈추라고 적어 뒀다 — 돌던 과제만 마치고 멈춘다 (몇 초 – 몇 분). 이어 돌릴 때는 시작 줄을 다시 붙인다";;
  *) echo "쓰는 법: bash li2s_bigcell_kgy.sh start | watch | stop | upload"; exit 2;;
esac
