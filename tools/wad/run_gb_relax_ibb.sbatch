#!/bin/bash
#SBATCH -p rtx3090
#SBATCH --qos=rtx3090-5
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 8
#SBATCH --gres=gpu:rtx3090:1
#SBATCH -t 6-00:00:00
#SBATCH -o %x_%j.log
# run_gb_relax_ibb.sbatch — 입계 2 단계 이완 사슬 (gb_rigid_separation.py prepare --relax 가 만든 NN_<tag>.in : 01 입계 → 02 열림 · 덧붙인 강체 scf 점) · ibb RTX 3090.
#   1 단계 실행기 run_gb_sep_ibb.sbatch 의 형제 (그 파일은 봉인 · 고치지 않는다). 카드 db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json
#   '⏩_개정_3' (R0–R5 = θ 카드 §5 'DFT_쪽_게이트') · 결정 D-2026-12-08-dem-req03-gb-sep-amend3-stage2.
#   sbatch -J gbrlx010 --gres=gpu:rtx3090:<N> -c <장마다 4–8 × N> --export=ALL,NGPU=<N>,SRC=<입력 폴더>,REPO=<저장소 worktree> tools/wad/run_gb_relax_ibb.sbatch
#   이어 돌리기: --export=ALL,…,RUN_DIR=<옛 계산 폴더> (새 잡 이름 폴더는 옛 폴더를 가리킨다)
#   계산 폴더 = ~/work/ibb_jobs/<잡이름>_<JOBID> (watch_qe_chain_ibb.sh 가 이 이름으로 찾는다) ·
#     done.txt · STOPPED.txt · chain.log ('시작 <tag> (gpumem 줄 N)' = read 가 상태마다 GPU 메모리를 가르는 표) · gpumem.csv · node.txt · r0_gate.txt · running.txt
# 시작 전 문턱 — 하나라도 걸리면 pw.x 를 띄우지 않는다:
#   ⑥ 중복 실행 가드 (맨 먼저 · 폴더에 아무것도 안 쓴다): 이 노드에서 이 폴더를 cwd 로 쓰는 pw.x (pgrep -x · /proc/<pid>/cwd) ·
#      running.txt 의 잡이 squeue 에서 아직 RUNNING (다른 노드) → RC 6
#   ③ 입력 봉인: SRC 와 폴더의 SHA256SUMS 가 같고 (cmp) 거기 적힌 파일 (입력 · manifest · R0.txt) 이 맞다 (sha256sum -c) · 봉인 밖 NN_*.in 없음 → RC 3
#   ② NGPU 1–4 · 보이는 GPU 수 = NGPU · Slurm CPU (SLURM_CPUS_PER_TASK) 가 장마다 4–8 → RC 2
#   ⑤ R0 (카드: 힘 할당까지 센 장마다 메모리 ≤ 23 GB · 넘으면 멈추고 장 수를 묻는다): R0.txt 의 'NGPU=<N> PER_CARD_GB=' 줄 —
#      없거나 none (식 없음) 이거나 LIMIT_GB 를 넘으면 RC 5 · 본 것은 r0_gate.txt (통과 · 걸림 둘 다 · read 의 R0 가 이 줄을 읽는다)
#   ② QE GPU 런타임 = 바이너리 링크 (tools/lib/qe_gpu_runtime.sh 의 qe_gpu_setup · ldd) → RC 2
# 단계 성공 (ok_out) = 카드 R1 — relax: 'bfgs converged' · 최대 스텝 아님 · 'convergence NOT achieved' 없음 · 'convergence has been achieved' · JOB DONE
#   · scf: 미수렴 없음 · 수렴 · JOB DONE. 같은 규칙의 파이썬 판 = gb_rigid_separation.py r1_check (test_run_gb_relax_ibb.sh 가 같은 가짜 출력으로 맞대 본다).
#   pw.x 가 0 아닌 값으로 끝나거나 ok_out 이 아니면 STOPPED.txt · 뒤 단계는 안 돌린다 (RC = pw.x 값 · 0 이었으면 4).
# 이어 돌리기 규칙: 성공한 단계는 건너뛴다 · 끝까지 돌고 실패한 단계 (JOB DONE · 미수렴 · 최대 스텝 중 하나가 있다) 는 다시 돌리지 않고 멈춘다 (RC 4) ·
#   덜 끝난 단계 (그 셋이 다 없다 — 시간 한도 · 노드 고장) 는 .out · .err · tmp_<tag> 를 *.incomplete_<시각> 으로 옮기고 처음부터 (BFGS 이력을 잇지 않는다).
# 못 하는 것: 입력을 만들지 않는다 · 판독하지 않는다 (R2–R5 · W 는 gb_rigid_separation.py read --relax) ·
#   카드 R1 의 다시 돌리기 ('그 스텝부터 β 0.1 로 한 번') 를 하지 않는다 (입력이 봉인이라 — 1저자가 정하면 새 입력 · 새 폴더) ·
#   R2 (힘 크기 대 성분 · 정의 갈림) 로 멈추지 않는다 (BFGS 수렴이 성분 ≤ forc_conv_thr 을 이미 건다 · 크기는 read 가 본다) ·
#   실행 중 메모리로 멈추지 않는다 (R0 는 시작 전 어림 · 실측 장마다 최대는 read 가 gpumem.csv 로 본다) ·
#   PENDING 인 옛 잡 · 다른 노드의 squeue 없는 실행은 못 막는다 (이어 돌리기 전 옛 잡을 큐에서 뺀다) ·
#   pseudo 지문은 제출 블록이 본다 (여기서는 ESPRESSO_PSEUDO 를 걸기만) · 6 일을 넘기면 Slurm 이 끊는다 → 이어 돌리기 (그 단계는 처음부터).
set -u
SRC=${SRC:?SRC = 입력 폴더}; REPO=${REPO:?REPO = 저장소 worktree}
PW=${PW:-$HOME/apps/qe-7.4.1-gpu/bin/pw.x}
NGPU=${NGPU:-1}
JOBDIR=$HOME/work/ibb_jobs/${SLURM_JOB_NAME:-gbrlx}_${SLURM_JOB_ID:-0}
if [ -n "${RUN_DIR:-}" ]; then
  [ -d "$RUN_DIR" ] || { echo "STOP: RUN_DIR 없음 $RUN_DIR"; exit 2; }
  mkdir -p "$HOME/work/ibb_jobs" && ln -sfn "$RUN_DIR" "$JOBDIR"; R=$RUN_DIR
else
  R=$JOBDIR; mkdir -p "$R"
fi
cd "$R" || exit 2
# ⑥ 중복 실행 가드 — 남의 잡 폴더일 수 있으니 여기까지는 아무것도 쓰지 않는다
RR=$(readlink -f .)
for p in $(pgrep -x pw.x 2>/dev/null); do
  if [ "$(readlink -f "/proc/$p/cwd" 2>/dev/null)" = "$RR" ]; then echo "STOP: 이 폴더에서 pw.x 가 이미 돈다 (PID $p · 중복 실행 가드 · 폴더는 안 건드림)"; exit 6; fi
done
if [ -s running.txt ]; then
  read -r OJ _ < running.txt
  if [ "$OJ" != "${SLURM_JOB_ID:-0}" ] && squeue -h -j "$OJ" -o %T 2>/dev/null | grep -q RUNNING; then
    echo "STOP: 잡 $OJ 가 이 폴더로 아직 돈다 (running.txt · squeue RUNNING · 폴더는 안 건드림)"; exit 6
  fi
fi
stop() { echo "$2" > STOPPED.txt; echo "RC=$1 WALL_S=0" > done.txt; echo "$2"; exit "$1"; }
rm -f done.txt STOPPED.txt
echo "${SLURM_JOB_ID:-0} $(hostname) $$" > running.txt
trap 'rm -f running.txt; [ -n "${SMI:-}" ] && kill "$SMI" 2>/dev/null' EXIT
# ③ 입력 봉인 — SHA256SUMS 에 적힌 파일만 옮기고 (있으면 그대로) 그것만 돌린다
[ -s "$SRC/SHA256SUMS" ] || stop 3 "STOP: SRC 에 SHA256SUMS 없음"
for f in $(awk '{print $2}' "$SRC/SHA256SUMS") SHA256SUMS; do
  [ -e "$f" ] || cp "$SRC/$f" . || stop 2 "STOP: 복사 실패 $f"
done
[ -e PSEUDO_SHA256 ] || [ ! -e "$SRC/PSEUDO_SHA256" ] || cp "$SRC/PSEUDO_SHA256" .
cmp -s "$SRC/SHA256SUMS" SHA256SUMS || stop 3 "STOP: 입력 sha256 불일치 — SRC 와 폴더의 SHA256SUMS 가 다르다 (새 입력은 새 폴더로)"
sha256sum -c --quiet SHA256SUMS >/dev/null 2>&1 || stop 3 "STOP: 입력 sha256 불일치 (폴더의 입력 · manifest · R0.txt 가 봉인과 다르다)"
STEPS=$(awk '{print $2}' SHA256SUMS | grep -E '^[0-9][0-9]_.+\.in$' | sort)
[ -n "$STEPS" ] || stop 3 "STOP: 봉인에 NN_*.in 이 없다"
for f in [0-9][0-9]_*.in; do
  [ -e "$f" ] || continue
  echo "$STEPS" | grep -qxF "$f" || stop 3 "STOP: 봉인 밖 입력 $f (SHA256SUMS 에 없다)"
done
# ② 장 수 · GPU · CPU
case "$NGPU" in 1|2|3|4) ;; *) stop 2 "STOP: NGPU=$NGPU (1–4 만 · 한 노드 안)";; esac
NV=$(nvidia-smi --query-gpu=index --format=csv,noheader 2>/dev/null | grep -c .)
[ "$NV" = "$NGPU" ] || stop 2 "STOP: 보이는 GPU $NV 장 ≠ NGPU=$NGPU (sbatch --gres=gpu:rtx3090:$NGPU 와 맞춘다)"
if [ -n "${SLURM_CPUS_PER_TASK:-}" ]; then
  [ "$SLURM_CPUS_PER_TASK" -ge $((4 * NGPU)) ] && [ "$SLURM_CPUS_PER_TASK" -le $((8 * NGPU)) ] ||
    stop 2 "STOP: CPU $SLURM_CPUS_PER_TASK 개 — 장마다 4–8 ($((4 * NGPU))–$((8 * NGPU)) · sbatch -c 로 맞춘다)"
fi
# ⑤ R0 — 힘 할당까지 센 장마다 메모리 어림 (R0.txt 는 봉인 안에 있다)
LIM=$(sed -nE 's/^LIMIT_GB=([0-9]+(\.[0-9]+)?)$/\1/p' R0.txt | head -1)
LINE=$(grep -E "^NGPU=$NGPU PER_CARD_GB=" R0.txt | head -1)
EST=$(echo "$LINE" | sed -nE 's/^NGPU=[0-9]+ PER_CARD_GB=([0-9]+(\.[0-9]+)?|none)( .*)?$/\1/p')
if [ -z "$LIM" ] || [ -z "$EST" ]; then RES=못읽음; WHY="R0.txt 에 'NGPU=$NGPU PER_CARD_GB=' 줄 또는 LIMIT_GB 가 없다"
elif [ "$EST" = none ]; then RES=식없음; WHY="NGPU=$NGPU 장마다 어림이 없다 (R0.txt — 이 장 수의 식을 1저자가 정한다)"
elif awk -v e="$EST" -v l="$LIM" 'BEGIN{exit !(e <= l)}'; then RES=통과; WHY=""
else RES=넘음; WHY="NGPU=$NGPU 장마다 $EST GB > 문턱 $LIM GB"; fi
B=""; case $LINE in *BASIS=*) B=${LINE#*BASIS=};; esac
echo "NGPU=$NGPU PER_CARD_GB=${EST:-none} LIMIT_GB=${LIM:-?} RESULT=$RES BASIS=$B" > r0_gate.txt   # RESULT 는 빈칸 없는 낱말 (감시 화면이 칸으로 자른다)
[ "$RES" = 통과 ] || stop 5 "STOP: R0 $RES — $WHY · 카드: 넘으면 멈추고 장 수를 묻는다 (r0_gate.txt)"
# ② 런타임 — qe_gpu_require 는 exit 2 로 끝나 STOPPED.txt 를 못 남긴다 → setup 을 부르고 여기서 멈춘다
type module >/dev/null 2>&1 && module load gnu12/12.2.0 2>/dev/null
# shellcheck disable=SC1091
. "$REPO/tools/lib/qe_gpu_runtime.sh" || stop 2 "STOP: 런타임 파일을 못 읽는다 ($REPO/tools/lib/qe_gpu_runtime.sh)"
qe_gpu_setup "$PW" || stop 2 "STOP: QE GPU 런타임 (ldd) — 바이너리 링크에서 유도 못 함 · 시작하지 않는다"
export OMP_NUM_THREADS=1 ESPRESSO_PSEUDO=$HOME/work/pseudo
{ hostname; nvidia-smi --query-gpu=index,name,driver_version,memory.total --format=csv,noheader
  echo "NGPU=$NGPU (mpirun -np $NGPU · pw.x -nk 1 · 평면파 나눔) · CPU ${SLURM_CPUS_PER_TASK:-?} · R0 $(cut -d' ' -f1-5 r0_gate.txt)"; } > node.txt 2>&1
touch gpumem.csv
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits -l 5 >> gpumem.csv 2>/dev/null & SMI=$!

calc_of() { local c; c=$(grep -aoE "calculation *= *'[a-z-]+'" "$1" | head -1 | grep -oE "'[a-z-]+'" | tr -d "'"); echo "${c:-scf}"; }
ok_out() {  # $1 = 출력 · $2 = calculation — 카드 R1 (r1_check 와 같은 규칙)
  [ -s "$1" ] && grep -aq "JOB DONE" "$1" && ! grep -aq "convergence NOT achieved" "$1" && grep -aq "convergence has been achieved" "$1" || return 1
  case $2 in relax|vc-relax) grep -aq "bfgs converged" "$1" && ! grep -aq "maximum number of steps has been reached" "$1" || return 1;; esac
  return 0
}
why_bad() {  # $1 = 출력 · $2 = calculation → 못 넘은 까닭 (한 줄)
  local w=""
  [ -s "$1" ] || { echo "출력 없음"; return; }
  case $2 in relax|vc-relax)
    grep -aq "bfgs converged" "$1" || w="$w · bfgs converged 없음"
    grep -aq "maximum number of steps has been reached" "$1" && w="$w · 최대 스텝";; esac
  grep -aq "convergence NOT achieved" "$1" && w="$w · SCF 미수렴"
  grep -aq "convergence has been achieved" "$1" || w="$w · 수렴 줄 없음"
  grep -aq "JOB DONE" "$1" || w="$w · JOB DONE 없음"
  echo "${w# · }"
}
finished() { grep -aqE "JOB DONE|convergence NOT achieved|maximum number of steps has been reached" "$1"; }   # 끝까지 돈 출력 (성공이든 실패든)

T0=$(date +%s); rc=0
for f in $STEPS; do
  n=${f%.in}; c=$(calc_of "$f")
  if [ -s "$n.out" ]; then
    if ok_out "$n.out" "$c"; then echo "[$(date '+%F %T')] 건너뜀 $n (이미 성공)" >> chain.log; continue; fi
    if finished "$n.out"; then
      rc=4; echo "STOP $n — 이미 끝까지 돌고 실패한 단계 ($(why_bad "$n.out" "$c")) · 다시 돌리지 않는다 (카드 R1 다시 돌리기는 1저자 결정 · 새 입력 · 새 폴더)" > STOPPED.txt
      echo "[$(date '+%F %T')] 멈춤 $n (옛 실패 · 다시 안 돎)" >> chain.log; break
    fi
  fi
  ts=$(date +%Y%m%d_%H%M%S)
  for x in "$n.out" "$n.err" "tmp_$n"; do
    if [ -e "$x" ]; then mv "$x" "$x.incomplete_$ts" && echo "[$(date '+%F %T')] 덜 끝난 $x → $x.incomplete_$ts (처음부터)" >> chain.log; fi
  done
  echo "[$(date '+%F %T')] 시작 $n (gpumem 줄 $(( $(wc -l < gpumem.csv) )))" >> chain.log
  "$QE_GPU_MPIRUN" --oversubscribe -np "$NGPU" "$PW" -nk 1 -in "$f" > "$n.out" 2> "$n.err"; prc=$?
  if [ $prc -ne 0 ] || ! ok_out "$n.out" "$c"; then
    rc=$prc; [ $rc -eq 0 ] && rc=4
    echo "STOP $n rc=$rc ($(why_bad "$n.out" "$c") — 카드 R1 · 뒤 단계는 안 돌린다)" > STOPPED.txt
    echo "[$(date '+%F %T')] 멈춤 $n rc=$rc" >> chain.log; break
  fi
  rm -rf "./tmp_$n"
  echo "[$(date '+%F %T')] 끝 $n ($c · gpumem 줄 $(( $(wc -l < gpumem.csv) )))" >> chain.log
done
echo "RC=$rc WALL_S=$(( $(date +%s) - T0 ))" > done.txt
exit $rc
