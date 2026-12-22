#!/usr/bin/env bash
# =============================================================================
# run_b2o3_site_kprobe.sh — B 자리 단계 2 의 k [4,4,1] 탐침 SCF 를 gabia GPU 혼자 돌린다 (tmux bsite_s2) + 감시 화면
#   카드 db/properties/b2o3_site_dft_estimand_2026_11_23.json 4 절 k_탐침 · 기계 = 개정 4 (gabia · GPU 독점) · 상한 = 개정 6 (650 GPU-h)
#   입력 = b2o3_site_stage2.py kprobe_inputs 가 쓴 폴더 (k1_… k2_… · kprobe_plan.json)
#
#   bash run_b2o3_site_kprobe.sh check <K>    # 입력 = 계획의 sha256 · 잡 수 (아무것도 안 돌린다)
#   bash run_b2o3_site_kprobe.sh run   <K>    # tmux bsite_s2 안에서 — GPU 가 빌 때까지 기다렸다가 run_force_check_scf.sh
#   watch -n 30 'bash run_b2o3_site_kprobe.sh watch <K>'
#   bash run_b2o3_site_kprobe.sh --selftest
#
# 왜 tmux 이름이 bsite_s2 인가: 도는 사슬 b2o3_chain 이 잡마다 'tmux bsite_s2 가 없고 GPU 프로세스 0' 을 보고 기다린다 (WAIT_TMUX) ⇒
#   이 이름으로 걸어 두면 사슬의 지금 잡이 끝난 뒤 이 탐침이 먼저 돌고, 끝나면 (세션이 닫히면) 사슬이 이어진다. 사슬은 안 건드린다.
# 시작 조건: GPU compute 프로세스 0 을 POLL_S 간격으로 두 번 잇달아 본다 (조회 실패 = 바쁨) · 실행기 잠금이 풀릴 때까지 기다린다.
#   실행기가 물러나면 (GPU 확인 · 잠금) 다시 기다린다 · 잡이 실패하면 재시도 없이 멈춘다 (출력은 그대로 둔다).
#
# ⛔ 못 하는 것
#   · 판정 · 에너지 표시를 하지 않는다 (감시는 반복 수 · 남은 오차 · 시각 · GPU 만) — 판정은 b2o3_site_stage2.py verdict.
#   · 도는 중에 다른 GPU 프로세스가 올라오는 것은 못 막는다 (시작 때만 본다 · 실행기와 같다).
#   · GPU-h 상한을 스스로 멈추지 않는다 — 어림 (탐침당 ≈ 10 h) 과 실제 시간을 화면에 보일 뿐이다.
# =============================================================================
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
NVSMI=${NVSMI:-nvidia-smi}; TMUXB=${TMUXB:-tmux}
RUNNER=${RUNNER:-$HERE/run_force_check_scf.sh}
LOCK=${LOCK:-/tmp/force_check_scf.lock}
POLL_S=${POLL_S:-60}; BACKOFF_S=${BACKOFF_S:-300}; MAX_BACKOFF=${MAX_BACKOFF:-50}
CHAIN_STATE=${CHAIN_STATE:-/data/work/runs/b2o3_bo_2026_11_09/chain_b2o3/state.txt}

jobs_() { ls -d "$1"/k[0-9]_*/ 2>/dev/null; }

check() {   # 계획의 scf_in_sha256 ↔ 폴더의 scf.in (수 · 값)
  local K=$1 n=0 p d h
  [ -f "$K/kprobe_plan.json" ] || { echo "⛔ $K/kprobe_plan.json 이 없다"; return 1; }
  p=$(grep -c '"scf_in_sha256"' "$K/kprobe_plan.json")
  for d in $(jobs_ "$K"); do
    h=$(sha256sum "$d/scf.in" 2>/dev/null | cut -c1-64)
    { [ -n "$h" ] && grep -q "\"scf_in_sha256\": \"$h\"" "$K/kprobe_plan.json"; } || { echo "⛔ $(basename "$d")/scf.in 이 계획의 sha256 과 다르다"; return 1; }
    n=$((n + 1))
  done
  { [ "$n" -gt 0 ] && [ "$n" = "$p" ]; } || { echo "⛔ 잡 폴더 $n 개 ≠ 계획 $p 개"; return 1; }
  echo "입력 $n 개 = 계획 (sha256)"
}

gpu_empty() {   # compute 프로세스 0 이면 참 — 조회 실패는 '바쁨'
  local raw rc
  raw=$($NVSMI --query-compute-apps=pid --format=csv,noheader 2>/dev/null); rc=$?
  [ "$rc" = 0 ] || return 1
  [ "$(printf '%s\n' "$raw" | grep -cvE '^[[:space:]]*$|[Nn]o running')" = 0 ]
}

run() {
  local K=$1 n e out last a b c t=0
  check "$K" || return 2
  n=$(jobs_ "$K" | wc -l)
  log() { echo "[$(date '+%m-%d %H:%M:%S')] $*" | tee -a "$K/launch.log"; }
  log "기다림 — GPU 가 빌 때까지 (두 번 잇달아 · $POLL_S 초 간격) · 탐침 $n"
  while :; do
    e=0
    while [ "$e" -lt 2 ]; do
      if gpu_empty; then e=$((e + 1)); else e=0; fi
      [ "$e" -ge 2 ] || sleep "$POLL_S"
    done
    flock "$LOCK" true                                  # 앞 잡의 실행기가 잠금을 놓을 때까지
    log "GPU 빔 → 실행기 시작"
    out=$(mktemp)
    GPU_EXCLUSIVE=1 MIN_FREE_MIB=40000 bash "$RUNNER" "$K" 2>&1 | tee -a "$K/run.log" > "$out"
    last=$(grep -a '끝 — 완료' "$out" | tail -1); rm -f "$out"
    read -r a b c < <(printf '%s\n' "$last" | sed -nE 's/.*완료 ([0-9]+) · 건너뜀 ([0-9]+) · 실패 ([0-9]+).*/\1 \2 \3/p')
    [ -n "${c:-}" ] && [ $((a + b)) = "$n" ] && { log "k 탐침 끝 — $n/$n"; return 0; }
    [ "${c:-0}" -gt 0 ] && { log "⛔ 실패 $c — 멈춘다 (재시도 없음 · 출력은 그대로 · $K/run.log)"; return 1; }
    t=$((t + 1)); [ "$t" -lt "$MAX_BACKOFF" ] || { log "⛔ 실행기가 $t 번 물러났다 — 멈춘다"; return 1; }
    log "실행기가 물러났다 (GPU 확인 · 잠금 · $t 번째) — $BACKOFF_S 초 뒤 다시 기다린다"; sleep "$BACKOFF_S"
  done
}

alive_in() {   # $1 = 잡 폴더 — 거기서 도는 pw.x (이름이 아니라 작업 폴더로)
  local x
  for x in $(pgrep -x pw.x); do [ "$(readlink "/proc/$x/cwd" 2>/dev/null)" = "$(cd "$1" && pwd -P)" ] && return 0; done
  return 1
}

watch_() {
  local K=$1 d f st note it acc sec age now n=0 ok=0 g m mx bad=""
  now=$(date +%s)
  echo "══ B 자리 k 탐침 [4,4,1] · $(date '+%m-%d %H:%M:%S') ══"
  if $TMUXB has-session -t bsite_s2 2>/dev/null; then echo "세션   tmux bsite_s2 있음"; else echo "세션   tmux bsite_s2 없음 = 끝났거나 멈췄거나 아직 안 걸었다"; fi
  echo "실행   $(tail -n1 "$K/launch.log" 2>/dev/null || echo '기록 없음')"
  for d in $(jobs_ "$K"); do
    n=$((n + 1)); f=$d/scf.out; note=""
    if [ ! -f "$f" ]; then st="대기"
    else
      it=$(grep -ac '^     iteration #' "$f")
      acc=$(grep -a 'estimated scf accuracy' "$f" | tail -1 | awk '{print $5}')
      sec=$(grep -a 'total cpu time spent up to now is' "$f" | tail -1 | awk '{print $9}')
      age=$(( (now - $(stat -c %Y "$f")) / 60 ))
      note="SCF 반복 $it · 남은 오차 ${acc:-—} Ry · 계산 $(awk -v s="${sec:-}" 'BEGIN {if (s == "") print "—"; else printf "%.1f h", s / 3600}') (어림 ≈ 10 h) · 마지막 쓰기 ${age}분 전"
      if grep -aq 'JOB DONE' "$f" && grep -aq 'convergence has been achieved' "$f" && grep -aqE 'total +stress' "$f"; then st="끝"; ok=$((ok + 1))
      elif alive_in "$d"; then st="진행"
      else st="멈춤"; bad="$bad $(basename "$d")"; fi
    fi
    printf '단계   %-16s [%s] %s\n' "$(basename "$d")" "$st" "$note"
  done
  if g=$($NVSMI --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader,nounits 2>/dev/null | head -1) && [ -n "$g" ]; then
    m=${g%%,*}; mx=$(cat "$K/.gpu_max_mib" 2>/dev/null || echo 0)
    [ "$m" -gt "$mx" ] 2>/dev/null && { mx=$m; echo "$m" > "$K/.gpu_max_mib"; }
    echo "GPU    지금 $m MiB · 최대 $mx (본 것 중) · 전체 $(echo "$g" | cut -d, -f2 | tr -d ' ') · 사용률 $(echo "$g" | cut -d, -f3 | tr -d ' ') %"
  else echo "GPU    ⚠ 조회 실패"; fi
  [ -f "$CHAIN_STATE" ] && echo "사슬   $(tail -n1 "$CHAIN_STATE" | cut -c1-110)"
  if [ -n "$bad" ]; then echo "⚠      멈춘 잡$bad — run.log 끝을 보여 주세요 (다시 돌리지 않는다)"
  elif [ "$n" -gt 0 ] && [ "$ok" = "$n" ]; then echo "끝     $ok/$n — 탐침 회수 블록으로 (판정은 회수 뒤 verdict 에서 · 이 화면에는 에너지가 없다)"
  else echo "끝     $ok/$n"; fi
}

selftest() {
  local T ok=0 bad=0 o rc
  T=$(mktemp -d); trap "rm -rf '$T'" EXIT
  chk() { if eval "$2"; then ok=$((ok + 1)); echo "  ✓ $1"; else bad=$((bad + 1)); echo "  ✗ $1"; fi; }
  mk() {   # 가짜 탐침 폴더 $1
    mkdir -p "$1/k1_A" "$1/k2_B"; echo "in A" > "$1/k1_A/scf.in"; echo "in B" > "$1/k2_B/scf.in"
    { echo '{"jobs": {'; for d in k1_A k2_B; do echo "  \"scf_in_sha256\": \"$(sha256sum "$1/$d/scf.in" | cut -c1-64)\","; done; echo '}}'; } > "$1/kprobe_plan.json"; }
  # 가짜 nvidia-smi — 부를 때마다 $T/seq 의 다음 줄 (busy · fail · empty) · 다 쓰면 empty
  cat > "$T/nv" <<'EOF'
#!/bin/bash
case "$*" in *query-gpu*) echo "35172, 49140, 100"; exit 0;; esac
s=$(head -1 "$SEQ"); sed -i 1d "$SEQ"; echo x >> "$SEQ.n"
case "$s" in busy) echo 4242;; fail) echo ""; exit 9;; esac
exit 0
EOF
  # 가짜 실행기 — $T/ans 의 다음 줄을 찍는다 · 환경을 남긴다
  cat > "$T/rn" <<'EOF'
#!/bin/bash
echo "$GPU_EXCLUSIVE $MIN_FREE_MIB $1" >> "$ANS.env"; head -1 "$ANS"; sed -i 1d "$ANS"; exit 0
EOF
  chmod +x "$T/nv" "$T/rn"
  go() {   # $1 = 폴더 · $2 = GPU 순서 · $3… = 실행기 답
    local K=$1; printf '%s\n' $2 > "$T/seq"; rm -f "$T/seq.n" "$T/ans.env"; shift 2; printf '%s\n' "$@" > "$T/ans"
    SEQ=$T/seq ANS=$T/ans NVSMI=$T/nv RUNNER=$T/rn LOCK=$T/lock POLL_S=0 BACKOFF_S=0 MAX_BACKOFF=${MB:-5} timeout 20 bash "${BASH_SOURCE[0]}" run "$K" > "$T/o" 2>&1; }
  mk "$T/a"; go "$T/a" "busy fail empty busy empty empty" "[x] 끝 — 완료 2 · 건너뜀 0 · 실패 0 · 총 1200분"; rc=$?
  chk "[양성] GPU 가 두 번 잇달아 빈 뒤에만 시작 (바쁨 · 조회 실패 · 한 번 빔은 기다림) · 끝 2/2" '[ $rc = 0 ] && [ "$(wc -l < "$T/seq.n")" = 6 ] && grep -q "k 탐침 끝 — 2/2" "$T/a/launch.log"'
  chk "[양성] 실행기에 GPU_EXCLUSIVE=1 MIN_FREE_MIB=40000 · 폴더를 준다 · run.log 에 남는다" '[ "$(cat "$T/ans.env")" = "1 40000 $T/a" ] && grep -q "완료 2" "$T/a/run.log"'
  go "$T/a" "empty empty empty empty empty empty" "[x] 이미 도는 인스턴스가 있다 (flock) — 중단" "[x] 끝 — 완료 0 · 건너뜀 0 · 실패 0 · 총 0분" "[x] 끝 — 완료 1 · 건너뜀 1 · 실패 0 · 총 9분"; rc=$?
  chk "[음성] 실행기가 물러나면 (잠금 · GPU 확인) 끝으로 읽지 않고 다시 기다린다 → 셋째에 끝 (건너뜀도 센다)" '[ $rc = 0 ] && [ "$(wc -l < "$T/ans.env")" = 3 ]'
  go "$T/a" "" "[x] 끝 — 완료 1 · 건너뜀 0 · 실패 1 · 총 9분" "[x] 끝 — 완료 2 · 건너뜀 0 · 실패 0 · 총 9분"; rc=$?
  chk "[음성] 잡이 실패하면 재시도 없이 멈춘다" '[ $rc = 1 ] && [ "$(wc -l < "$T/ans.env")" = 1 ] && grep -q "실패 1 — 멈춘다" "$T/a/launch.log"'
  MB=2 go "$T/a" "" "물러남" "물러남" "물러남"; rc=$?
  chk "[음성] 계속 물러나면 정한 수에서 멈춘다" '[ $rc = 1 ] && [ "$(wc -l < "$T/ans.env")" = 2 ]'
  mk "$T/b"; echo "바꿈" >> "$T/b/k2_B/scf.in"; go "$T/b" "" "[x] 끝 — 완료 2 · 건너뜀 0 · 실패 0 · 총 9분"; rc=$?
  chk "[음성] 입력이 계획과 다르면 GPU 를 보기 전에 멈춘다" '[ $rc = 2 ] && [ ! -e "$T/ans.env" ] && [ ! -e "$T/seq.n" ]'
  mk "$T/c"; rm -r "$T/c/k2_B"
  chk "[음성] 잡 폴더가 계획보다 적으면 check 가 실패 · [양성] 온전하면 통과" '! check "$T/c" >/dev/null && check "$T/a" >/dev/null && check "$T/none" | grep -q "kprobe_plan.json 이 없다"'
  ( flock 9; sleep 2 ) 9> "$T/lock" & sleep 0.3; local t0; t0=$(date +%s%N)
  go "$T/a" "" "[x] 끝 — 완료 2 · 건너뜀 0 · 실패 0 · 총 9분"; rc=$?
  chk "[양성] 앞 잡의 실행기가 잠금을 쥐고 있으면 놓을 때까지 기다린다" '[ $rc = 0 ] && [ $(( ($(date +%s%N) - t0) / 1000000 )) -ge 1200 ]'
  # 감시 화면
  mk "$T/w"; mkdir -p "$T/w/k3_C" "$T/w/k4_D" "$T/w/k5_E"; echo "chain 도는 중 — x" > "$T/st"
  printf '     iteration #  1     ecut\n     total cpu time spent up to now is     3600.0 secs\n     estimated scf accuracy    <       0.00120000 Ry\n!    total energy              =  -2631.12345678 Ry\n' | tee "$T/w/k1_A/scf.out" "$T/w/k4_D/scf.out" >/dev/null
  printf '     iteration #  1\n     convergence has been achieved in 9 iterations\n!    total energy              =  -2631.12345678 Ry\n     Forces acting on atoms\n          total   stress  (Ry/bohr**3)\n   JOB DONE.\n' > "$T/w/k2_B/scf.out"
  printf '     iteration #200\n     convergence NOT achieved after 200 iterations: stopping\n          total   stress  (Ry/bohr**3)\n   JOB DONE.\n' > "$T/w/k3_C/scf.out"
  cp "$(command -v sleep)" "$T/pw.x"; ( cd "$T/w/k1_A" && exec "$T/pw.x" 30 ) & SLP=$!; sleep 0.3
  printf '#!/bin/bash\nexit 1\n' > "$T/tm"; chmod +x "$T/tm"
  o=$(NVSMI=$T/nv TMUXB=$T/tm CHAIN_STATE=$T/st bash "${BASH_SOURCE[0]}" watch "$T/w" 2>&1)
  chk "[양성] 진행 (그 폴더에서 pw.x 가 돈다) · 끝 · 대기" 'grep -q "k1_A  *\[진행\] SCF 반복 1 · 남은 오차 0.00120000 Ry · 계산 1.0 h" <<< "$o" && grep -q "k2_B  *\[끝\]" <<< "$o" && grep -q "k5_E  *\[대기\]" <<< "$o"'
  chk "[음성] 미수렴 · 프로세스 없이 끊긴 출력 → 멈춤 (JOB DONE 이 있어도)" 'grep -q "k3_C  *\[멈춤\]" <<< "$o" && grep -q "k4_D  *\[멈춤\]" <<< "$o" && grep -q "멈춘 잡 k3_C k4_D" <<< "$o"'
  chk "[음성] 화면에 에너지가 없다 · GPU 지금/최대 · 사슬 줄 · 세션 없음" '! grep -qE "2631|total energy" <<< "$o" && grep -q "지금 35172 MiB · 최대 35172" <<< "$o" && grep -q "사슬   chain 도는 중" <<< "$o" && grep -q "bsite_s2 없음" <<< "$o"'
  kill "$SLP" 2>/dev/null; rm -r "$T/w/k1_A" "$T/w/k3_C" "$T/w/k4_D" "$T/w/k5_E"; o=$(NVSMI=/nonexistent TMUXB=$T/tm CHAIN_STATE=$T/none bash "${BASH_SOURCE[0]}" watch "$T/w" 2>&1)
  chk "[양성] 다 끝나면 회수 안내 · [음성] GPU 조회 실패를 0 으로 그리지 않는다" 'grep -q "끝     1/1 — 탐침 회수 블록으로" <<< "$o" && grep -q "GPU    ⚠ 조회 실패" <<< "$o"'
  echo "selftest $([ $bad = 0 ] && echo PASS || echo FAIL) ($ok/$((ok + bad)))"
  [ "$bad" = 0 ]
}

case "${1:-}" in
  check) check "${2:?폴더}" ;;
  run)   run "${2:?폴더}" ;;
  watch) watch_ "${2:?폴더}" ;;
  --selftest) selftest ;;
  *) echo "usage: $0 check|run|watch <탐침 폴더> · --selftest"; exit 2 ;;
esac
