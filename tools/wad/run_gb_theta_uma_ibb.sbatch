#!/bin/bash
#SBATCH -p rtx3090
#SBATCH --qos=rtx3090-5
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 4
#SBATCH --gres=gpu:rtx3090:1
#SBATCH -t 6-00:00:00
#SBATCH -o %x_%j.log
# run_gb_theta_uma_ibb.sbatch — θ UMA 카드 (DEM 요청 03 갈래 A) 잡 하나를 ibb RTX 3090 한 장에서: MODE=v1-run (V1 단일점) | sweep (§4 ⑥–⑫ · 면 하나).
#   카드 db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json · 드라이버 tools/wad/gb_theta_uma.py (uma-s-1p1 · omat · 보정 없음 · D3 사후).
#   θ 개정 2 (D-2026-12-09-dem-req03-gb-theta-uma-amend2): 후보 파일 = gb_csl_candidates/v2 (ref 꼴만 · ④ 기록만) — 개정 1 후보 파일 · rot 후보는
#     드라이버 preflight 가 거부 (RC 2) · 봉인 = gb_theta_uma_sweep/v2 (σ̄ '두 입계 다름 (평균)' · 입계마다 W① · W② · 입계마다 V3 입력).
#   V1  : sbatch -J gbthv1  --export=MODE=v1-run,SRC=<1 단계 입력 폴더>,REPO=<저장소 worktree>,PY=<uma python> tools/wad/run_gb_theta_uma_ibb.sbatch
#   훑기: sbatch -J gbth111 --export=MODE=sweep,PLANE=111,SRC=<후보 폴더>,REPO=<저장소 worktree>,PY=<uma python> tools/wad/run_gb_theta_uma_ibb.sbatch
#   이어 돌리기 (훑기만): --export=MODE=sweep,PLANE=…,SRC=…,REPO=…,PY=…,RUN_DIR=<옛 계산 폴더> — 같은 후보 sha256 일 때만 ·
#     끝난 단일점 · 같은 시작 구조의 이완은 드라이버가 건너뛴다 · 새 잡 이름 폴더는 옛 폴더를 가리킨다.
#   계산 폴더 = ~/work/ibb_jobs/<잡이름>_<JOBID> · in/ (입력 사본) · out/ (드라이버 출력 · progress.txt · 봉인 · states/<면>_W1_main_bound · _W2_main_bound
#     = 입계마다 V3 입력 (그 입계가 셀 경계)) · run.log · preflight.log ·
#     node.txt · gpumem.csv · chain.log · done.txt · STOPPED.txt (watch_gb_theta_uma_ibb.sh 가 이 이름으로 찾는다)
#   UMA python = PY (V1 은 명시 필수 · PLANE/RUN_DIR 비움 · 전용 새 폴더만 · 훑기는 기본 $HOME/apps/miniforge3/envs/uma/bin/python) · HF_HUB_OFFLINE=1 (체크포인트는 기계에 있어야 한다).
# 멈춤 (done.txt RC · STOPPED.txt): 2 = 거부 (MODE · PLANE · 입력 없음 · GPU 수 · uma env · 드라이버 preflight (개정 1 후보 파일 · rot 후보 포함) · UMA 결박) ·
#   3 = 입력 sha256 불일치 · 4 = 드라이버 멈춤 (유한하지 않은 에너지 · 구조 오류) · 5 = 같은 출력 폴더로 도는 드라이버 있음 (그 폴더는 안 건드린다) ·
#   7 = 수렴한 상태 없음 (봉인됨 · 고르지 못함) · 8 = 벌크 거부 (훑기 · 후보 파일 bulk.sha256 ≠ 카드 벌크 comp1 V0 · θ 개정 1 ① ·
#   preflight 에서 · 계산 0) · 그 밖 = 비정상 종료. 6 = 후보 0 (봉인됨 · 멈춤 아님 · 끝).
# 못 하는 것: 후보 파일을 만들지 않는다 (gb_csl_bicrystal.py build) · V1 을 판정하지 않는다 (v1-judge — 봉인 sha256 을 먼저 적은 뒤 손으로) ·
#   W 를 화면 · 로그 요약에 내지 않는다 (봉인 JSON 안에만) · 체크포인트를 받지 않는다 · 다른 노드에서 같은 폴더로 도는 잡은 못 본다 ·
#   개정 2 규칙 (④ 기록만 · σ̄ 표지 · 입계마다 열기 · V3b 셋) 을 스스로 보지 않는다 (드라이버 몫 · 이 실행기는 sha256 · 벌크 · preflight RC 만)
#   (pgrep 은 이 노드만) · 6 일을 넘기면 Slurm 이 끊는다 → 이어 돌리기 (훑기 · V1 은 새 잡으로 다시).
set -u
MODE=${MODE:-}; PLANE=${PLANE:-}
SRC=${SRC:-}; REPO=${REPO:-}
PY_EXPLICIT=${PY:-}
PY=${PY:-$HOME/apps/miniforge3/envs/uma/bin/python}
DRV=$REPO/tools/wad/gb_theta_uma.py
BULK_SHA256=9754324ccf5961d8cf71a4033dd141d74e3e28b9ab629ba785e094a210826332   # θ 개정 1 ① 카드 벌크 comp1 V0 (db/structures/comp1_V0_k444.xyz) — 드라이버가 후보 파일의 bulk.sha256 과 맞댄다
JOBDIR=$HOME/work/ibb_jobs/${SLURM_JOB_NAME:-gbtheta}_${SLURM_JOB_ID:-0}
T0=$(date +%s)
_refuse_early() {
  local msg=$1 logdir=${2:-} logname=${3:-refused_attempts.log}
  local _jd_real _ld_real
  printf '%s\n' "STOP: $msg" >&2
  _jd_real=$(readlink -m "$JOBDIR" 2>/dev/null || echo "$JOBDIR")
  _ld_real=""
  [ -n "$logdir" ] && _ld_real=$(readlink -m "$logdir" 2>/dev/null || echo "$logdir")
  if [ -n "$logdir" ] && [ -d "$logdir" ]; then
    printf '[%s] JOB=%s PID=%s MODE=%s PLANE=%s RC=2 STOP: %s (기존 done.txt · STOPPED.txt 보존)\n' \
      "$(date '+%F %T')" "${SLURM_JOB_ID:-0}" "$$" "$MODE" "$PLANE" "$msg" >> "$logdir/$logname" 2>/dev/null || true
  fi
  if [ "$_ld_real" != "$_jd_real" ] && [ ! -e "$JOBDIR/done.txt" ] && [ ! -e "$JOBDIR/STOPPED.txt" ] && [ ! -e "$JOBDIR/out/v1_uma_energies.json" ] && [ ! -e "$JOBDIR/in" ] && [ ! -e "$JOBDIR/out" ]; then
    mkdir -p "$JOBDIR"
    printf 'STOP: %s\n' "$msg" > "$JOBDIR/STOPPED.txt"
    printf 'RC=2 WALL_S=%s\n' "$(( $(date +%s) - T0 ))" > "$JOBDIR/done.txt"
  fi
  exit 2
}
# FP P2: MODE 유효성 검사는 RUN_DIR 표지 (done.txt · STOPPED.txt) 삭제 · 링크 생성보다 먼저 실행한다 (비파괴)
case "$MODE" in
  v1-run|sweep) ;;
  *) _refuse_early "MODE='$MODE' (v1-run | sweep 만)" "${RUN_DIR:-}" "refused_attempts.log" ;;
esac
[ -n "$SRC" ] || _refuse_early "SRC = 입력 폴더가 비어 있다" "${RUN_DIR:-}" "refused_attempts.log"
[ -n "$REPO" ] || _refuse_early "REPO = 저장소 worktree 가 비어 있다" "${RUN_DIR:-}" "refused_attempts.log"
# 금지된 V1 RUN_DIR 거부는 기존 완료 표지 (done.txt · STOPPED.txt) 삭제 및 폴더 진입보다 먼저 실행한다 (Q9 · RUN_DIR == JOBDIR 포함 비파괴)
if [ "$MODE" = v1-run ] && [ -n "${RUN_DIR:-}" ]; then
  _rd_real=$(readlink -m "$RUN_DIR" 2>/dev/null || echo "$RUN_DIR")
  _jd_real=$(readlink -m "$JOBDIR" 2>/dev/null || echo "$JOBDIR")
  if [ "$_rd_real" = "$_jd_real" ] || [ -e "$JOBDIR/done.txt" ] || [ -e "$JOBDIR/STOPPED.txt" ] || [ -e "$JOBDIR/out/v1_uma_energies.json" ] || [ -e "$JOBDIR/in" ] || [ -e "$JOBDIR/out" ]; then
    printf '%s\n' "STOP: V1 은 이어 돌리지 않는다 (봉인은 한 번 · 새 잡으로 — 기존 RUN_DIR 및 done.txt · STOPPED.txt 는 건드리지 않는다)" >&2
    if [ -d "$JOBDIR" ]; then
      printf '[%s] RC=2 STOP: V1 RUN_DIR 거부 (RUN_DIR=%s · 기존 done.txt · STOPPED.txt 보존)\n' "$(date '+%F %T')" "$RUN_DIR" >> "$JOBDIR/v1_refused_attempts.log" 2>/dev/null || true
    fi
  else
    mkdir -p "$JOBDIR"
    echo "STOP: V1 은 이어 돌리지 않는다 (봉인은 한 번 · 새 잡으로 — 기존 RUN_DIR 은 건드리지 않는다)" | tee "$JOBDIR/STOPPED.txt"
    echo "RC=2 WALL_S=$(( $(date +%s) - T0 ))" > "$JOBDIR/done.txt"
  fi
  exit 2
fi
# FP P1-1: V1 은 빈 PLANE · 명시 PY 만 허용 (환경변수 오염 차단 · 기존 폴더 비파괴)
if [ "$MODE" = v1-run ] && [ -n "$PLANE" ]; then
  if [ -e "$JOBDIR/done.txt" ] || [ -e "$JOBDIR/STOPPED.txt" ] || [ -e "$JOBDIR/out/v1_uma_energies.json" ] || [ -e "$JOBDIR/in" ] || [ -e "$JOBDIR/out" ]; then
    _refuse_early "V1 모드에서는 PLANE 을 지정할 수 없다 (PLANE='$PLANE')" "$JOBDIR" "v1_refused_attempts.log"
  else
    _refuse_early "V1 모드에서는 PLANE 을 지정할 수 없다 (PLANE='$PLANE')" "" "v1_refused_attempts.log"
  fi
fi
if [ "$MODE" = v1-run ] && [ -z "$PY_EXPLICIT" ]; then
  if [ -e "$JOBDIR/done.txt" ] || [ -e "$JOBDIR/STOPPED.txt" ] || [ -e "$JOBDIR/out/v1_uma_energies.json" ] || [ -e "$JOBDIR/in" ] || [ -e "$JOBDIR/out" ]; then
    _refuse_early "V1 모드는 PY 를 명시해야 한다 (--export=MODE=v1-run,SRC=...,REPO=...,PY=...)" "$JOBDIR" "v1_refused_attempts.log"
  else
    _refuse_early "V1 모드는 PY 를 명시해야 한다 (--export=MODE=v1-run,SRC=...,REPO=...,PY=...)" "" "v1_refused_attempts.log"
  fi
fi
if [ -n "${RUN_DIR:-}" ]; then
  [ -d "$RUN_DIR" ] || { echo "STOP: RUN_DIR 없음 $RUN_DIR"; exit 2; }
  R=$(cd "$RUN_DIR" && pwd -P)
else
  R=$JOBDIR; mkdir -p "$R"
  R=$(cd "$R" && pwd -P)
fi
# 중복 실행 가드 — 같은 출력 폴더 ($R/out) 를 '--out' 다음 토큰으로 가진 python 드라이버 (comm 으로 거른다 · pgrep 은 자기 셈을 센다)
for x in $(pgrep -f "gb_theta_uma.py"); do
  case "$(cat /proc/"$x"/comm 2>/dev/null)" in python*) ;; *) continue;; esac
  if tr '\0' '\n' < /proc/"$x"/cmdline 2>/dev/null | grep -qxF -- "$R/out"; then
    echo "STOP: 같은 출력 폴더로 도는 드라이버가 있다 (PID $x) — 그 폴더의 done.txt · STOPPED.txt 는 건드리지 않는다"; exit 5
  fi
done
# 원자적 mkdir 잠금 — 노드/프로세스 간 동시 같은 폴더 작성 차단 (잠금 충돌 시 기존 done.txt · STOPPED.txt 보존 · Q9)
LOCKDIR="$R/.run.lock"
if ! mkdir "$LOCKDIR" 2>/dev/null; then
  OWNER=$(cat "$LOCKDIR/owner.txt" 2>/dev/null || echo "알 수 없음")
  echo "STOP: 같은 출력 폴더 잠금 충돌 (.run.lock · 소유: $OWNER) — 그 폴더의 done.txt · STOPPED.txt 는 건드리지 않는다"; exit 5
fi
printf 'HOST=%s PID=%s JOB=%s AT=%s\n' "$(hostname)" "$$" "${SLURM_JOB_ID:-0}" "$(date '+%F %T')" > "$LOCKDIR/owner.txt"
SMI=""
cleanup() { [ -n "${SMI:-}" ] && kill "$SMI" 2>/dev/null || true; rm -rf "$LOCKDIR"; }
trap cleanup EXIT
trap 'exit 143' TERM INT
# FM P2-7 + FP P1-1: 표지 삭제 (rm -f done.txt STOPPED.txt) 및 심볼릭 링크 생성 전에 V1 전용 새 폴더 · 완료 · 봉인 여부 선검사 (기존 표지 · 부분 폴더 보존)
if [ "$MODE" = v1-run ] && { [ -e "$R/out/v1_uma_energies.json" ] || [ -e "$R/done.txt" ] || [ -e "$R/STOPPED.txt" ] || [ -e "$R/in" ] || [ -e "$R/out" ] || [ -e "$R/run.log" ] || [ -e "$R/preflight.log" ] || [ -e "$R/chain.log" ]; }; then
  printf '%s\n' "STOP: V1 은 전용 새 폴더에서만 실행한다 (기존 폴더 재시작 · 부분 재개 금지 · 기존 done.txt · STOPPED.txt · 봉인 보존)" >&2
  printf '[%s] JOB=%s PID=%s RC=2 STOP: V1 재시작 거부 (기존 done.txt · STOPPED.txt 보존)\n' "$(date '+%F %T')" "${SLURM_JOB_ID:-0}" "$$" >> "$R/v1_refused_attempts.log" 2>/dev/null || true
  exit 2
fi
_has_any_seal=0
if [ -e "$R/out/v1_uma_energies.json" ]; then
  _has_any_seal=1
else
  for _sf in "$R"/out/sweep_*.json; do
    [ -e "$_sf" ] && [ "$(basename "$_sf")" != sweep_meta.json ] && { _has_any_seal=1; break; }
  done
fi
if [ "$MODE" = sweep ] && { [ "$_has_any_seal" = 1 ] || grep -qE '^RC=(0|6|7)([[:space:]]|$)' "$R/done.txt" 2>/dev/null; }; then
  printf '%s\n' "STOP: 이미 완료 · 봉인된 훑기 폴더는 이어 돌리지 않는다 (기존 done.txt · STOPPED.txt · 봉인 보존)" >&2
  printf '[%s] JOB=%s PID=%s PLANE=%s RC=2 STOP: 완료된 훑기 재개 거부 (기존 done.txt · STOPPED.txt 보존)\n' "$(date '+%F %T')" "${SLURM_JOB_ID:-0}" "$$" "$PLANE" >> "$R/sweep_refused_attempts.log" 2>/dev/null || true
  _jd_real=$(readlink -m "$JOBDIR" 2>/dev/null || echo "$JOBDIR")
  if [ -n "${RUN_DIR:-}" ] && [ "$_jd_real" != "$R" ] && [ ! -e "$JOBDIR/done.txt" ] && [ ! -e "$JOBDIR/STOPPED.txt" ]; then
    mkdir -p "$JOBDIR"
    echo "STOP: 이미 완료 · 봉인된 훑기 폴더는 이어 돌리지 않는다 (기존 RUN_DIR 은 건드리지 않는다)" > "$JOBDIR/STOPPED.txt"
    echo "RC=2 WALL_S=$(( $(date +%s) - T0 ))" > "$JOBDIR/done.txt"
  fi
  exit 2
fi
if [ -n "${RUN_DIR:-}" ]; then
  mkdir -p "$HOME/work/ibb_jobs" && ln -sfn "$RUN_DIR" "$JOBDIR"
fi
cd "$R" || exit 2
rm -f done.txt STOPPED.txt
stop() { echo "STOP: $2" > STOPPED.txt; echo "RC=$1 WALL_S=$(( $(date +%s) - T0 ))" > done.txt; echo "[$(date '+%F %T')] 멈춤 rc=$1 · $2" >> chain.log; exit "$1"; }
[ -f "$DRV" ] || stop 2 "드라이버 없음 (REPO/tools/wad/gb_theta_uma.py)"
mkdir -p in out
if [ "$MODE" = v1-run ]; then
  [ -f "$SRC/manifest.json" ] && [ -f "$SRC/SHA256SUMS" ] || stop 2 "SRC 에 manifest.json · SHA256SUMS 가 없다"
  for f in "$SRC"/[0-9][0-9]_*.in "$SRC"/manifest.json "$SRC"/SHA256SUMS; do
    [ -e "in/$(basename "$f")" ] || cp "$f" in/ || stop 2 "복사 실패 $(basename "$f")"
  done
  (cd in && sha256sum -c --quiet SHA256SUMS) > /dev/null 2>&1 || stop 3 "입력 sha256 불일치 (SHA256SUMS 와 사본이 다르다)"
  ARGS=(v1-run --src "$R/in" --out "$R/out")
else
  case "$PLANE" in ''|*[!0-9a-z_]*) stop 2 "PLANE='$PLANE' (예 111 · 100 · 112 · 210)";; esac
  CF=candidates_$PLANE.json
  [ -f "$SRC/$CF" ] && [ -f "$SRC/SHA256SUMS" ] || stop 2 "SRC 에 $CF · SHA256SUMS 가 없다 (gb_csl_bicrystal.py build 가 만든다)"
  HS=$(awk -v n="$CF" '($2 == n || $2 == "*" n) {print $1}' "$SRC/SHA256SUMS")
  [ "$(printf '%s\n' "$HS" | grep -c .)" = 1 ] || stop 3 "SRC 의 SHA256SUMS 에 $CF 줄이 하나가 아니다"
  for f in "$SRC/$CF" "$SRC/SHA256SUMS"; do
    [ -e "in/$(basename "$f")" ] || cp "$f" in/ || stop 2 "복사 실패 $(basename "$f")"
  done
  H=$(awk -v n="$CF" '($2 == n || $2 == "*" n) {print $1}' in/SHA256SUMS)
  [ "$H" = "$HS" ] || stop 3 "계산 폴더 사본의 $CF sha256 이 SRC 와 다르다 (이어 돌리기는 같은 후보로만)"
  [ "$(sha256sum "in/$CF" | cut -d' ' -f1)" = "$H" ] || stop 3 "후보 파일 sha256 불일치 (SHA256SUMS 와 사본이 다르다)"
  ARGS=(sweep --candidates "$R/in/$CF" --candidates_sha256 "$H" --out "$R/out" --bulk_sha256 "$BULK_SHA256")
fi
[ -x "$PY" ] || stop 2 "uma python 없음 (PY)"
NV=$(nvidia-smi --query-gpu=index --format=csv,noheader 2>/dev/null | grep -c .)
[ "$NV" = 1 ] || stop 2 "보이는 GPU $NV 장 ≠ 1 (sbatch --gres=gpu:rtx3090:1)"
export HF_HUB_OFFLINE=1 OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-4}
"$PY" -c "import fairchem.core, torch, ase, numpy" > /dev/null 2>&1 || stop 2 "uma env 가져오기 실패 (fairchem · torch · ase · numpy)"
{ hostname; nvidia-smi --query-gpu=index,name,driver_version,memory.total --format=csv,noheader
  echo "MODE=$MODE PLANE=${PLANE:--} CPU=${SLURM_CPUS_PER_TASK:-?} HF_HUB_OFFLINE=$HF_HUB_OFFLINE"
  "$PY" -c "import sys,torch,ase,numpy,importlib.metadata as m; print('python', sys.version.split()[0], '· torch', torch.__version__, '· fairchem-core', m.version('fairchem-core'), '· ase', ase.__version__, '· numpy', numpy.__version__)"
  echo "commit $(git -C "$REPO" rev-parse HEAD 2>/dev/null || echo 없음) · 드라이버 sha256 $(sha256sum "$DRV" | cut -d' ' -f1)"; } > node.txt 2>&1
"$PY" -u "$DRV" "${ARGS[@]}" --preflight > preflight.log 2>&1; prc=$?
case $prc in
  0) ;;
  8) stop 8 "벌크 sha256 ≠ 카드 벌크 comp1 V0 (θ 개정 1 ①) — 후보 파일을 comp1 로 다시 만든다 (gb_csl_bicrystal.py build · preflight.log)";;
  *) stop 2 "드라이버 preflight 거부 (preflight.log)";;
esac
# GPU 메모리 표본 — 한 번씩 불러 바로 쓴다 ('-l' 은 버퍼에 남은 채 끊겨 0 바이트 · k1 12-07)
( while :; do nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits >> gpumem.csv 2>/dev/null; sleep 5; done ) & SMI=$!
echo "[$(date '+%F %T')] 시작 $MODE ${PLANE}" >> chain.log
"$PY" -u "$DRV" "${ARGS[@]}" --device cuda >> run.log 2>&1; rc=$?
kill $SMI 2>/dev/null
if [ "$MODE" = v1-run ]; then
  if [ "$rc" = 0 ]; then
    _v1_seal="out/v1_uma_energies.json"
    _v1_side="out/v1_uma_energies.json.sha256"
    _v1_ok=0
    if [ -f "$_v1_seal" ] && [ -s "$_v1_seal" ] && [ -f "$_v1_side" ] && [ -s "$_v1_side" ]; then
      _want_h=$(awk 'NF>0{c++; if(c==1) h=$1} END{if(c==1) print h}' "$_v1_side" 2>/dev/null)
      _got_h=$(sha256sum "$_v1_seal" 2>/dev/null | cut -d' ' -f1)
      case "$_want_h" in
        *[!0-9a-f]*|'') _want_h="" ;;
      esac
      if [ "${#_want_h}" = 64 ] && [ "$_want_h" = "$_got_h" ]; then
        _v1_ok=1
      fi
    fi
    if [ "$_v1_ok" != 1 ]; then
      rc=4
      echo "STOP rc=4 · V1 봉인 파일 (out/v1_uma_energies.json · .sha256) 누락 또는 sha256 불일치 (run.log)" > STOPPED.txt
      echo "[$(date '+%F %T')] 멈춤 rc=4 · V1 봉인 누락/sha256 불일치" >> chain.log
      echo "RC=$rc WALL_S=$(( $(date +%s) - T0 ))" > done.txt
      exit $rc
    fi
  elif [ "$rc" = 6 ]; then
    echo "STOP rc=6 · V1 모드에서 허용되지 않은 종료 코드 (후보 0 은 훑기 전용 · 봉인 없음 · run.log)" > STOPPED.txt
    echo "[$(date '+%F %T')] 멈춤 rc=6 · V1 비정상 종료 코드 (봉인 없음)" >> chain.log
    echo "RC=$rc WALL_S=$(( $(date +%s) - T0 ))" > done.txt
    exit $rc
  fi
fi
case $rc in
  0) echo "[$(date '+%F %T')] 끝 (봉인)" >> chain.log;;
  6) echo "[$(date '+%F %T')] 끝 (후보 0 · 봉인)" >> chain.log;;
  *) case $rc in 2) why="거부 (입력 · UMA 결박)";; 3) why="판정 못 함";; 4) why="드라이버 멈춤 (유한하지 않은 에너지 · 구조 오류)";;
       7) why="수렴한 상태 없음 (봉인됨 · 고르지 못함)";; 8) why="벌크 거부 (θ 개정 1 ①)";; *) why="비정상 종료";; esac
     echo "STOP rc=$rc · $why (run.log)" > STOPPED.txt; echo "[$(date '+%F %T')] 멈춤 rc=$rc · $why" >> chain.log;;
esac
echo "RC=$rc WALL_S=$(( $(date +%s) - T0 ))" > done.txt
exit $rc
