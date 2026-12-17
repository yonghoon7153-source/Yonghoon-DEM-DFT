#!/usr/bin/env bash
# Li₂S 양극 도핑 0 단계 — kgy 러너: S0-1 (UMA 이완 → 고르기 · 풀어낸 상태 · 앞방향 11 · QE 입력) → S0-2 (QE scf 11 · GPU) → 회수 ·
#   MODE=S03 이면 S0-3 (UMA NEB — 회수된 S0 원자료의 C* · 풀어낸 상태에서 탈출 · 첫 껍질 · 먼 경로 → E3 줄 · G0 ⑥ 고르기).
# (트랙 Li₂S 양극 도핑 · 1저자 = 재민 · 계산 쪽 결정 = 사용자 · 블록 노트 kb/projects/li2s_stage0_kgy_blocks_2026_12_16.md ·
#  S0-3 블록 노트 kb/projects/li2s_stage0_s03_kgy_blocks_2026_12_17.md)
#
#   PY=<uma python> PWX=<GPU pw.x> SEAL=<봉인 sha256> [NSHARD=2] [GPU_WAIT_MAX=21600] \
#     bash tools/doping/run_li2s_stage0_kgy.sh <W 저장소 worktree> <R 실행 폴더>        (tmux 안에서)
#   MODE=S03 PY=<uma python> SEAL=<봉인> SRC=<S0 원자료 · 저장소 상대> SRC_SUMS=<그 SHA256SUMS 의 sha256> EXPECT_PLAN=<경로 수> \
#     [NSHARD=2] bash tools/doping/run_li2s_stage0_kgy.sh <W> <R>                       (tmux 안에서 · pw.x 안 씀)
#   bash tools/doping/run_li2s_stage0_kgy.sh --selftest
#
# S0-3 단계: CHECK (봉인 · fairchem/ase 판 · UMA 체크포인트 해시 · 단일점 1 · 원자료 지문 · 경로 계획 = EXPECT_PLAN) →
#   N (NEB 조각 NSHARD 개 · 배경 · 조각마다 로그 · rc — 처음 멈춤 조건 (끝점 이완 미수렴 · NEB 미수렴 · 판독 실패) 에서 그 조각이 멈추고
#   다른 조각은 다음 경로 전에 멈춘다) → C (neb-collect — E3 줄 · G0 ⑥ 고르기 · 고르기 불가면 멈춤) → END / STOP.
#
# 단계 (state.txt 의 PHASE — watch 가 읽는다):
#   CHECK  pw.x 링크 (MPI · CUDA) · 빈 입력 머리 (판) · 구동기 check (봉인 · fairchem/ase 판 · UMA 체크포인트 해시 · 단일점 1)
#   U      UMA 이완 조각 NSHARD 개 (배경 · 조각마다 로그 · rc) — 하나라도 rc≠0 이면 멈춤 (다시 돌리면 기록된 배치는 건너뛴다)
#   P      고르기 → 풀어낸 상태 → E2 → 앞방향 11 → QE scf 입력 11 (빠짐 · 실패가 있으면 구동기가 멈춘다 — QE 입력 없음)
#   D      pw.x scf 11 을 차례로 (GPU · -np 1 -nk 1 · OMP 1) — 이미 끝난 역할은 건너뛰고 · 처음 나쁜 역할에서 멈춘다
#   C      qe-collect (G0 앞방향 행 · 벽시계)
#   END / STOP
#
# 지키는 것: 실행 폴더마다 러너 하나 (flock) · 시작할 때 도구를 실행 폴더 snap/ 으로 떠서 거기서 돈다 (worktree 가 바뀌어도 도는 런은 안 바뀐다) ·
#   단계마다 GPU 가 비었는지 본다 (합계 ≤ 8000 MiB · 1024 MiB 넘는 계산 프로세스 없음 — 다른 잡이면 GPU_WAIT_MAX 초까지 기다린 뒤 멈춤) ·
#   pw.x 가 GPU 줄 없이 k 점 줄을 찍으면 (CPU 빌드) 바로 끊고 멈춘다 · 끝난 scf 의 파동함수 파일은 지운다 (전하밀도 · xml 은 둔다).
#
# ⛔ 이 도구가 못 하는 것
#   · 결과를 판정하지 않는다 — 판정은 구동기 (li2s_stage0_run.py qe-check · status) 가 미리 정한 기준으로 한다.
#   · 멈춘 자리를 고치지 않는다 (미수렴 scf 를 다시 돌리거나 설정을 바꾸지 않는다) — 사용자 결정.
#   · 남의 잡을 죽이지 않는다 — 끊는 것은 이 러너가 띄운 PID 뿐이다.
#   · GPU 가 비었는지는 시작 순간만 본다 — 도는 동안 다른 잡이 붙으면 막지 못한다 (gpumem.csv 에 남는다).
set -u

_gpu_free_q() {   # 0 = 비었다 · 1 = 다른 잡 (블록 B 와 같은 문턱)
  local q used apps
  q=$(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits 2>/dev/null | head -1)
  used=${q%%,*}; used=${used// /}
  [ -n "$used" ] && [ "$used" -eq "$used" ] 2>/dev/null || return 1
  apps=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits 2>/dev/null | grep '[0-9]')
  [ "$used" -le 8000 ] || return 1
  printf '%s\n' "$apps" | awk -F', *' '$2+0 >= 1024 {f=1} END {exit f}'
}

_ldd_has_cuda() {   # $1 = pw.x · 0 = CUDA 라이브러리가 링크돼 있다
  ldd "$1" 2>/dev/null | grep -aqE '(^|[[:space:]/])libcu(da|dart|dafor|blas|blasLt|fft|solver|rand|sparse)\.so'
}

_s03_env_ok() {   # MODE=S03 환경 — SRC 는 저장소 안 상대 경로 (절대 · .. 금지) · SRC_SUMS 는 64 자리 16진 · EXPECT_PLAN 은 비지 않음 (0 = 맞음)
  case "${SRC:-}" in ''|/*|*..*) echo "⛔ SRC 는 저장소 안 상대 경로 (${SRC:-없음})"; return 1;; esac
  printf '%s' "${SRC_SUMS:-}" | grep -qxE '[0-9a-f]{64}' || { echo "⛔ SRC_SUMS 는 64 자리 16진 (원자료 SHA256SUMS 의 sha256)"; return 1; }
  [ -n "${EXPECT_PLAN:-}" ] || { echo "⛔ EXPECT_PLAN (블록이 박은 경로 수) 이 없다"; return 1; }
}

if [ "${1:-}" = "--selftest" ]; then
  T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; ok=0; n=0
  _t() { n=$((n+1)); if [ "$1" = 0 ]; then ok=$((ok+1)); echo "  ✓ $2"; else echo "  ✗ $2"; fi; }
  mkdir -p "$T/bin"
  cat > "$T/bin/nvidia-smi" <<'EOF'
#!/bin/sh
case "$*" in
  *query-gpu*) echo "${FU-500}, 24576";;
  *query-compute-apps*) printf '%b' "${FA:-}";;
esac
EOF
  cat > "$T/bin/ldd" <<'EOF'
#!/bin/sh
printf '%b' "$FL"
EOF
  chmod +x "$T/bin/nvidia-smi" "$T/bin/ldd"
  P0=$PATH; PATH="$T/bin:$PATH"
  FU=500 FA='' _gpu_free_q; _t $? "GPU 빈 것 (500 MiB · 프로세스 없음) → 비었다"
  FU=3800 FA='1234, 600\n' _gpu_free_q; _t $? "작은 프로세스 600 MiB 하나 → 비었다"
  FU=9000 FA='' _gpu_free_q; [ $? -ne 0 ]; _t $? "음성: 합계 9000 MiB → 바쁨"
  FU=3000 FA='1234, 2048\n' _gpu_free_q; [ $? -ne 0 ]; _t $? "음성: 2048 MiB 계산 프로세스 → 바쁨"
  FU='' FA='' _gpu_free_q; [ $? -ne 0 ]; _t $? "음성: nvidia-smi 값을 못 읽으면 → 바쁨 (모르면 안 쓴다)"
  FL='\tlibmpi.so.40 => /x/lib/libmpi.so.40 (0x1)\n\tlibcufft.so.11 => /c/lib/libcufft.so.11 (0x2)\n' _ldd_has_cuda "$T/bin/ldd"; _t $? "ldd 에 libcufft → GPU 빌드"
  FL='\tlibmpi.so.40 => /x/lib/libmpi.so.40 (0x1)\n\tlibgomp.so.1 => /g/libgomp.so.1 (0x2)\n' _ldd_has_cuda "$T/bin/ldd"; [ $? -ne 0 ]; _t $? "음성: CUDA 라이브러리 없음 → CPU 빌드"
  FL='\tlibcurl.so.4 => /u/libcurl.so.4 (0x1)\n' _ldd_has_cuda "$T/bin/ldd"; [ $? -ne 0 ]; _t $? "음성: libcurl 은 CUDA 가 아니다"
  K=db/raw/x/kgy_s0; H=$(printf '%064d' 7 | tr 0 a)
  SRC=$K SRC_SUMS=$H EXPECT_PLAN='CuI=2,1,1' _s03_env_ok >/dev/null; _t $? "S0-3 환경: 상대 SRC · 64 자리 지문 · 경로 수 → 맞음"
  SRC=/abs/$K SRC_SUMS=$H EXPECT_PLAN=x _s03_env_ok >/dev/null; [ $? -ne 0 ]; _t $? "음성: SRC 절대 경로 → 거부"
  SRC=db/../$K SRC_SUMS=$H EXPECT_PLAN=x _s03_env_ok >/dev/null; [ $? -ne 0 ]; _t $? "음성: SRC 에 .. → 거부"
  SRC=$K SRC_SUMS=abc EXPECT_PLAN=x _s03_env_ok >/dev/null; [ $? -ne 0 ]; _t $? "음성: SRC_SUMS 가 64 자리 16진이 아니면 거부"
  SRC=$K SRC_SUMS=$H EXPECT_PLAN= _s03_env_ok >/dev/null; [ $? -ne 0 ]; _t $? "음성: EXPECT_PLAN 이 없으면 거부"
  PATH=$P0
  echo "selftest: $ok/$n"; [ "$ok" = "$n" ]; exit $?
fi

W=${1:?worktree}; R=${2:?실행 폴더}
trap '' PIPE   # tmux 창이 닫혀 tee 가 먼저 죽어도 멈춤 기록 · 정리가 끝까지 가게 (echo 가 SIGPIPE 로 러너를 죽이지 않게)
MODE=${MODE:-S01}
case "$MODE" in S01|S03) ;; *) echo "⛔ MODE 는 S01 · S03 ($MODE)"; exit 2;; esac
: "${PY:?PY (uma python 절대경로)}" "${SEAL:?SEAL (봉인 sha256)}"
if [ "$MODE" = S03 ]; then _s03_env_ok || exit 2; else : "${PWX:?PWX (GPU pw.x)}"; fi
NSHARD=${NSHARD:-2}; GPU_WAIT_MAX=${GPU_WAIT_MAX:-21600}; GPU_POLL=${GPU_POLL:-60}; QE_POLL=${QE_POLL:-20}
mkdir -p "$R/logs" || exit 2
R=$(cd "$R" && pwd)

# ── 실행 폴더마다 러너 하나 (잠금은 exec 뒤에도 fd 9 로 이어진다)
if [ "${LI2S_S0_SNAPPED:-0}" != 1 ]; then
  exec 9>>"$R/.runner.lock"
  flock -n 9 || { echo "⛔ 이 실행 폴더에 러너가 이미 돈다 ($R) — 두 번 띄우지 않는다"; exit 3; }
  for f in "$R"/uma_s*.pid "$R/qe.pid" "$R"/neb_s*.pid; do
    [ -e "$f" ] || continue
    p=$(cat "$f" 2>/dev/null)
    if [ -n "$p" ] && kill -0 "$p" 2>/dev/null; then
      echo "⛔ 앞 런의 프로세스가 아직 산다 ($(basename "$f") = $p) — 끝나거나 사용자가 정리한 뒤에"; exit 3
    fi
  done
  TS=$(date +%Y%m%d_%H%M%S)
  EXTRA=(); [ "$MODE" = S03 ] && EXTRA=("$SRC")   # S0-3 은 S0 원자료 폴더도 떠 간다 (worktree 를 바꿔도 도는 런은 안 바뀐다)
  rm -rf "$R/snap.new" && mkdir -p "$R/snap.new" || exit 2
  ( cd "$W" && tar --exclude='__pycache__' -cf - tools/doping tools/sei tools/cascade tools/lib \
      db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json db/governance/decisions.json \
      db/inputs/li2s_cathode_doping_stage0_2026_12_08 \
      db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json ${EXTRA[@]+"${EXTRA[@]}"} ) | tar -xf - -C "$R/snap.new" \
    || { echo "⛔ 도구 스냅숏 실패 ($W)"; exit 2; }
  ( cd "$R/snap.new" && find . -type f ! -name '*.pyc' | LC_ALL=C sort | xargs -d '\n' sha256sum ) > "$R/logs/snap_$TS.sha256"
  rm -rf "$R/snap" && mv "$R/snap.new" "$R/snap" || exit 2
  echo "[러너] 도구 스냅숏 $(wc -l < "$R/logs/snap_$TS.sha256") 파일 → snap/ (지문 logs/snap_$TS.sha256)"
  exec env LI2S_S0_SNAPPED=1 bash "$R/snap/tools/doping/run_li2s_stage0_kgy.sh" "$W" "$R"
fi

SNAP="$R/snap"; DRV="$SNAP/tools/doping/li2s_stage0_run.py"
echo $$ > "$R/runner.pid"
for f in END.txt STOPPED.txt verdict.txt; do [ -e "$R/$f" ] && mv -f "$R/$f" "$R/logs/${f%.txt}_$(date +%Y%m%d_%H%M%S).txt"; done
PHASE=CHECK; SAMPLER=; QPID=; SPIDS=()

st() { printf 'PHASE=%s\nSINCE=%s\nMSG=%s\n' "$1" "$(date '+%F %T')" "${2:-}" > "$R/state.tmp" && mv -f "$R/state.tmp" "$R/state.txt"
       printf '%s\t%s\t%s\n' "$(date '+%F %T')" "$1" "${2:-}" >> "$R/logs/phases.log"; }
drv() { "$PY" "$DRV" "$@" --expect-seal "$SEAL"; }
okmark() { grep -qx "$1" "$R/qe_ok.txt" 2>/dev/null || echo "$1" >> "$R/qe_ok.txt"; }
lastbad() { local l; l=$(grep -a '⛔' "$1" 2>/dev/null | tail -1); [ -n "$l" ] || l=$(tail -n 1 "$1" 2>/dev/null); printf '%s' "$l" | cut -c1-400; }   # ⛔ 줄 · 없으면 (예외 꼬리) 마지막 줄
stop() {   # 기록 → 정리 (이 러너가 띄운 PID 만) → 판정 줄 → 화면 (화면이 닫혀 있어도 앞의 셋은 남는다)
  local why="$1"
  printf 'PHASE=%s\n%s\n' "$PHASE" "$why" > "$R/STOPPED.txt"
  st STOP "$why"
  cleanup
  drv status --run "$R" --write-verdict > /dev/null 2>&1
  echo "⛔ 멈춤 ($PHASE): $why"
  exit 4
}
cleanup() {
  [ -n "$SAMPLER" ] && kill "$SAMPLER" 2>/dev/null
  local p; for p in "${SPIDS[@]}" $QPID; do kill -0 "$p" 2>/dev/null && kill "$p" 2>/dev/null; done
  SAMPLER=
}
on_sig() { trap - INT TERM HUP; stop "러너가 신호로 끝났다 ($1) — 다시 붙이면 이어 돈다"; }
trap 'on_sig INT' INT; trap 'on_sig TERM' TERM; trap 'on_sig HUP' HUP
gpu_wait() {
  local t0; t0=$(date +%s)
  while ! _gpu_free_q; do
    [ $(( $(date +%s) - t0 )) -ge "$GPU_WAIT_MAX" ] && stop "GPU 가 ${GPU_WAIT_MAX} 초 동안 안 비었다 (다른 잡)"
    st "$PHASE" "GPU 대기 — 다른 잡이 쓰는 중 ($(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | head -1) MiB)"
    sleep "$GPU_POLL"
  done
}
sampler() {   # GPU 표본 (30 초) — 러너가 죽으면 같이 끝난다 · 잠금 fd 9 와 화면 (tee) 을 쥐지 않는다
  ( while kill -0 $$ 2>/dev/null; do printf '%s, %s\n' "$(date +%s)" "$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | head -1)" >> "$R/gpumem.csv"; sleep 30; done ) > /dev/null 2>&1 9>&- &
  SAMPLER=$!
}

# ══ S0-3 (MODE=S03) — CHECK → N (NEB 조각) → C (E3 줄 · G0 ⑥) → END
if [ "$MODE" = S03 ]; then
  echo S03 > "$R/run.mode"
  SA=(--src "$SNAP/$SRC" --src-sums "$SRC_SUMS")
  st CHECK "봉인 · 판 · 체크포인트 · S0 원자료 지문 · 경로 계획"
  [ -x "$PY" ] || stop "uma python 이 없다 ($PY)"
  nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits > /dev/null 2>&1 || stop "nvidia-smi 가 안 된다"
  gpu_wait
  sampler
  HF_HUB_OFFLINE=1 drv check --uma-load --write-sw "$R/software.json" > "$R/logs/check.log" 2>&1 \
    || stop "구동기 check — $(lastbad "$R/logs/check.log")"
  sed 's/^/[check] /' "$R/logs/check.log"
  drv neb-plan "${SA[@]}" --expect-plan "$EXPECT_PLAN" > "$R/logs/neb_plan.log" 2>&1 || stop "경로 계획 — $(lastbad "$R/logs/neb_plan.log")"
  sed 's/^/[plan] /' "$R/logs/neb_plan.log"

  PHASE=N; st N "UMA NEB — 조각 $NSHARD"
  gpu_wait
  drv neb-init --run "$R" "${SA[@]}" --expect-plan "$EXPECT_PLAN" >> "$R/logs/driver.log" 2>&1 || stop "neb-init — $(lastbad "$R/logs/driver.log")"
  SPIDS=()
  for i in $(seq 0 $((NSHARD - 1))); do
    rm -f "$R/neb_s$i.rc"
    ( cd "$R" && HF_HUB_OFFLINE=1 exec "$PY" "$DRV" neb --expect-seal "$SEAL" --run "$R" "${SA[@]}" --shard "$i/$NSHARD" ) >> "$R/logs/neb_s$i.log" 2>&1 &
    SPIDS[$i]=$!; echo "${SPIDS[$i]}" > "$R/neb_s$i.pid"
  done
  st N "UMA NEB — 조각 $NSHARD 도는 중"
  BAD=
  for i in $(seq 0 $((NSHARD - 1))); do
    wait "${SPIDS[$i]}"; rc=$?; echo "$rc" > "$R/neb_s$i.rc"
    [ "$rc" -eq 0 ] || BAD="$BAD 조각 $i rc=$rc ($(lastbad "$R/logs/neb_s$i.log"))"
  done
  SPIDS=()
  [ -z "$BAD" ] || stop "UMA NEB:$BAD"

  PHASE=C; st C "회수 — E3 줄 · G0 ⑥ 고르기"
  drv neb-collect --run "$R" "${SA[@]}" > "$R/logs/neb_collect.log" 2>&1 || stop "회수 — $(lastbad "$R/logs/neb_collect.log")"
  drv status --run "$R" --write-verdict > /dev/null 2>&1
  date '+%F %T' > "$R/END.txt"
  PHASE=END; st END "끝 — 회수 블록을 붙인다"
  echo "[러너] 끝 — $(cat "$R/verdict.txt" 2>/dev/null)"
  trap - INT TERM HUP
  cleanup
  exit 0
fi

# ── CHECK
st CHECK "pw.x 링크 · 머리 · 봉인 · 판 · 체크포인트"
[ -x "$PY" ] || stop "uma python 이 없다 ($PY)"
[ -x "$PWX" ] || stop "pw.x 가 없다 ($PWX)"
. "$SNAP/tools/lib/qe_gpu_runtime.sh" ''
qe_gpu_setup "$PWX" > "$R/logs/qe_runtime.log" 2>&1 || stop "QE-GPU 런타임을 링크에서 못 읽었다 — $(lastbad "$R/logs/qe_runtime.log")"
_ldd_has_cuda "$PWX" || stop "pw.x 에 CUDA 라이브러리가 링크돼 있지 않다 (CPU 빌드) — QE run 은 GPU 로만"
( cd "$R/logs" && : > empty.in && export OMP_NUM_THREADS=1 && timeout 60 "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$PWX" -nk 1 -in empty.in > qe_probe.out 2>&1 )
grep -aq "Program PWSCF v" "$R/logs/qe_probe.out" || stop "pw.x 머리가 안 나왔다 — $(head -c 300 "$R/logs/qe_probe.out" | tr '\n' ' ')"
nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits > /dev/null 2>&1 || stop "nvidia-smi 가 안 된다"
gpu_wait
# GPU 표본 (30 초) — 러너가 죽으면 같이 끝난다 · 잠금 fd 9 와 화면 (tee) 을 쥐지 않는다 (남은 sleep 이 다음 시작 · tmux 창 닫힘을 막지 않게)
( while kill -0 $$ 2>/dev/null; do printf '%s, %s\n' "$(date +%s)" "$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | head -1)" >> "$R/gpumem.csv"; sleep 30; done ) > /dev/null 2>&1 9>&- &
SAMPLER=$!
HF_HUB_OFFLINE=1 drv check --qe-out "$R/logs/qe_probe.out" --uma-load --write-sw "$R/software.json" > "$R/logs/check.log" 2>&1 \
  || stop "구동기 check — $(lastbad "$R/logs/check.log")"
sed 's/^/[check] /' "$R/logs/check.log"

# ── U
PHASE=U; st U "UMA 이완 — 조각 $NSHARD"
gpu_wait
drv init --run "$R" >> "$R/logs/driver.log" 2>&1 || stop "init — $(lastbad "$R/logs/driver.log")"
SPIDS=()
for i in $(seq 0 $((NSHARD - 1))); do
  rm -f "$R/uma_s$i.rc"
  ( cd "$R" && HF_HUB_OFFLINE=1 exec "$PY" "$DRV" uma --expect-seal "$SEAL" --run "$R" --shard "$i/$NSHARD" ) >> "$R/logs/uma_s$i.log" 2>&1 &
  SPIDS[$i]=$!; echo "${SPIDS[$i]}" > "$R/uma_s$i.pid"
done
st U "UMA 이완 — 조각 $NSHARD 도는 중"
BAD=
for i in $(seq 0 $((NSHARD - 1))); do
  wait "${SPIDS[$i]}"; rc=$?; echo "$rc" > "$R/uma_s$i.rc"
  [ "$rc" -eq 0 ] || BAD="$BAD 조각 $i rc=$rc ($(lastbad "$R/logs/uma_s$i.log"))"
done
SPIDS=()
[ -z "$BAD" ] || stop "UMA 이완:$BAD"

# ── P
PHASE=P; st P "고르기 · 풀어낸 상태 · E2 · 앞방향 11 · QE 입력"
gpu_wait
( cd "$R" && HF_HUB_OFFLINE=1 exec "$PY" "$DRV" picks --expect-seal "$SEAL" --run "$R" ) >> "$R/logs/picks.log" 2>&1 \
  || stop "$(lastbad "$R/logs/picks.log")"

# ── D
PHASE=D
mapfile -t ROLES < "$R/picks/qe/roles.txt"
[ "${#ROLES[@]}" -eq 11 ] || stop "roles.txt 역할 ${#ROLES[@]} 개 (11 이어야)"
k=0
for role in "${ROLES[@]}"; do
  k=$((k + 1)); D="$R/picks/qe/$role"
  drv qe-check --run "$R" --role "$role" > "$R/logs/qe_check_$role.log" 2>&1; c=$?
  case $c in
    0) okmark "$role"; st D "QE $k/11 $role — 이미 끝 (건너뜀)"; continue;;
    3) ;;
    *) stop "QE $k/11 $role — $(tail -1 "$R/logs/qe_check_$role.log" | cut -c1-300)";;
  esac
  ( cd "$R/picks/qe" && sha256sum -c --quiet SHA256SUMS ) > "$R/logs/qe_sums.log" 2>&1 || stop "QE 입력 · PP 지문이 고르기 때와 다르다 ($(head -2 "$R/logs/qe_sums.log" | tr '\n' ' '))"
  gpu_wait
  [ -e "$D/scf.out" ] && mv -f "$D/scf.out" "$R/logs/scf_${role}_$(date +%Y%m%d_%H%M%S).out.prev"
  st D "QE $k/11 $role — 도는 중"
  echo "$role" > "$R/qe_role.txt"
  T0=$(date +%s)
  ( cd "$D" && export OMP_NUM_THREADS=1 && exec "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$PWX" -nk 1 -in scf.in > scf.out 2> scf.err ) &
  QPID=$!; echo "$QPID" > "$R/qe.pid"
  while kill -0 "$QPID" 2>/dev/null; do
    if grep -aq 'number of k points=' "$D/scf.out" 2>/dev/null && ! grep -aq 'GPU acceleration is ACTIVE' "$D/scf.out" 2>/dev/null; then
      kill "$QPID" 2>/dev/null; wait "$QPID" 2>/dev/null; QPID=
      stop "QE $k/11 $role — GPU 줄 없이 돈다 (CPU 빌드) · 끊었다"
    fi
    sleep "$QE_POLL"
  done
  wait "$QPID"; rc=$?; QPID=
  printf '%s\t%s\t%s\n' "$role" "$(( $(date +%s) - T0 ))" "$rc" >> "$R/qe_wall.tsv"
  [ "$rc" -eq 0 ] || stop "QE $k/11 $role — pw.x rc=$rc ($(grep -a -m1 -A1 'Error in routine' "$D/scf.out" 2>/dev/null | tr -s ' \n' ' ' | cut -c1-200))"
  drv qe-check --run "$R" --role "$role" > "$R/logs/qe_check_$role.log" 2>&1; c=$?
  [ "$c" -eq 0 ] || stop "QE $k/11 $role — $(tail -1 "$R/logs/qe_check_$role.log" | cut -c1-300)"
  okmark "$role"
  rm -f "$D"/tmp/*.wfc* "$D"/tmp/*.mix* "$D"/tmp/"$role".save/wfc*.dat 2>/dev/null
done

# ── C
PHASE=C; st C "회수 — G0 앞방향 행 · 벽시계"
drv qe-collect --run "$R" > "$R/logs/collect.log" 2>&1 || stop "회수 — $(lastbad "$R/logs/collect.log")"
drv status --run "$R" --write-verdict > /dev/null 2>&1
date '+%F %T' > "$R/END.txt"
PHASE=END; st END "끝 — 회수 블록을 붙인다"
echo "[러너] 끝 — $(cat "$R/verdict.txt" 2>/dev/null)"
trap - INT TERM HUP
cleanup
exit 0
