#!/bin/bash
#SBATCH -p rtx3090
#SBATCH --qos=rtx3090-5
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 8
#SBATCH --gres=gpu:rtx3090:1
#SBATCH -t 6-00:00:00
#SBATCH -o %x_%j.log
# run_gb_sep_ibb.sbatch — 입계 강체 분리 사슬 (tools/wad/gb_rigid_separation.py 가 만든 NN_<tag>.in 을 차례로) · ibb RTX 3090 한 장 (기본).
#   NGPU=2 (카드 덧붙임 1 · 2026-12-08 · G0 갈래) = 같은 입력을 두 장에 평면파 나눔 (mpirun -np 2 · pw.x -nk 1) — sbatch 에 --gres=gpu:rtx3090:2 를 같이 준다.
#   보이는 GPU 수 (nvidia-smi) 가 NGPU 와 다르면 시작하지 않는다 (두 프로세스가 한 장에 올라가면 다시 메모리가 모자란다).
#   카드 db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json (G3: 한 점이라도 수렴 실패면 사슬을 멈춘다).
#   sbatch -J gbsep010 --export=ALL,SRC=<입력 폴더>,REPO=<저장소 worktree> tools/wad/run_gb_sep_ibb.sbatch
#   두 장: sbatch -J gbsep010 --gres=gpu:rtx3090:2 --export=ALL,NGPU=2,SRC=<입력 폴더>,REPO=<저장소 worktree> tools/wad/run_gb_sep_ibb.sbatch
#   이어 돌리기: --export=ALL,SRC=…,REPO=…,RUN_DIR=<옛 계산 폴더> — 끝난 점 (JOB DONE + 수렴) 은 건너뛴다 · 새 잡 이름 폴더는 옛 폴더를 가리킨다.
#   계산 폴더 = ~/work/ibb_jobs/<잡이름>_<JOBID> (watch_qe_chain_ibb.sh 가 이 이름으로 찾는다) · done.txt · gpumem.csv · chain.log · STOPPED.txt
# 못 하는 것: 입력을 만들지 않는다 (SRC 의 SHA256SUMS 가 맞아야 시작) · 결과를 판독하지 않는다 (gb_rigid_separation.py read) ·
#   pseudo 지문은 제출 블록이 본다 (여기서는 ESPRESSO_PSEUDO 를 걸기만) · 시간 한도 (6 일) 를 넘기면 Slurm 이 끊는다 → 이어 돌리기.
set -u
SRC=${SRC:?SRC = 입력 폴더}; REPO=${REPO:?REPO = 저장소 worktree}
PW=${PW:-$HOME/apps/qe-7.4.1-gpu/bin/pw.x}
NGPU=${NGPU:-1}
JOBDIR=$HOME/work/ibb_jobs/${SLURM_JOB_NAME:-gbsep}_${SLURM_JOB_ID:-0}
if [ -n "${RUN_DIR:-}" ]; then
  [ -d "$RUN_DIR" ] || { echo "STOP: RUN_DIR 없음 $RUN_DIR"; exit 2; }
  mkdir -p "$HOME/work/ibb_jobs" && ln -sfn "$RUN_DIR" "$JOBDIR"; R=$RUN_DIR
else
  R=$JOBDIR; mkdir -p "$R"
fi
cd "$R" || exit 2
rm -f done.txt STOPPED.txt
for f in "$SRC"/[0-9][0-9]_*.in "$SRC"/manifest.json "$SRC"/SHA256SUMS; do
  [ -e "$(basename "$f")" ] || cp "$f" . || { echo "RC=2 복사 실패" > done.txt; exit 2; }
done
if ! sha256sum -c --quiet SHA256SUMS; then
  echo "STOP: 입력 sha256 불일치 (SRC 와 폴더의 입력이 다르다)" > STOPPED.txt; echo "RC=3 WALL_S=0" > done.txt; exit 3
fi
case "$NGPU" in 1|2|3|4) ;; *) echo "STOP: NGPU=$NGPU (1–4 만 · 한 노드 안)" > STOPPED.txt; echo "RC=2 WALL_S=0" > done.txt; exit 2;; esac
NV=$(nvidia-smi --query-gpu=index --format=csv,noheader 2>/dev/null | grep -c .)
if [ "$NV" != "$NGPU" ]; then
  echo "STOP: 보이는 GPU $NV 장 ≠ NGPU=$NGPU (sbatch --gres=gpu:rtx3090:$NGPU 와 맞춘다)" > STOPPED.txt; echo "RC=2 WALL_S=0" > done.txt; exit 2
fi
type module >/dev/null 2>&1 && module load gnu12/12.2.0 2>/dev/null
# shellcheck disable=SC1091
. "$REPO/tools/lib/qe_gpu_runtime.sh" && qe_gpu_require "$PW" || { echo "STOP: QE GPU 런타임 (ldd)" > STOPPED.txt; echo "RC=2 WALL_S=0" > done.txt; exit 2; }
export OMP_NUM_THREADS=1 ESPRESSO_PSEUDO=$HOME/work/pseudo
{ hostname; nvidia-smi --query-gpu=index,name,driver_version,memory.total --format=csv,noheader; echo "NGPU=$NGPU (mpirun -np $NGPU · pw.x -nk 1 · 평면파 나눔)"; } > node.txt 2>&1
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits -l 5 >> gpumem.csv 2>/dev/null & SMI=$!
T0=$(date +%s); rc=0
for f in [0-9][0-9]_*.in; do
  n=${f%.in}
  if [ -s "$n.out" ] && grep -aq "JOB DONE" "$n.out" && grep -aq "convergence has been achieved" "$n.out"; then continue; fi
  echo "[$(date '+%F %T')] 시작 $n" >> chain.log
  "$QE_GPU_MPIRUN" --oversubscribe -np "$NGPU" "$PW" -nk 1 -in "$f" > "$n.out" 2> "$n.err"; rc=$?
  if [ $rc -ne 0 ] || ! grep -aq "convergence has been achieved" "$n.out" || ! grep -aq "JOB DONE" "$n.out"; then
    [ $rc -eq 0 ] && rc=4
    echo "STOP $n rc=$rc (수렴 실패 또는 비정상 종료 — 카드 G3 · 뒤 점은 안 돌린다)" > STOPPED.txt
    echo "[$(date '+%F %T')] 멈춤 $n rc=$rc" >> chain.log; break
  fi
  rm -rf "./tmp_$n"
  echo "[$(date '+%F %T')] 끝 $n" >> chain.log
done
kill $SMI 2>/dev/null
echo "RC=$rc WALL_S=$(( $(date +%s) - T0 ))" > done.txt
exit $rc
