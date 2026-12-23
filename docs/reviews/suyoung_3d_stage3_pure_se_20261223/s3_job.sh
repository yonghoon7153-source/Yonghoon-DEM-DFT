#!/bin/bash
#SBATCH --job-name=@@JOBNAME@@
#SBATCH --partition=rtx3090
#SBATCH --qos=rtx3090-5
#SBATCH -N 1
#SBATCH --gres=gpu:rtx3090:1
#SBATCH --cpus-per-task=20
#SBATCH --mem=32G
#SBATCH --time=@@TIME@@
#SBATCH --signal=B:TERM@600
#SBATCH --deadline=2027-01-02T00:00:00
#SBATCH --no-requeue
#SBATCH --output=logs/%x_%j.out
# s3_job.sh — 수영 3D 단계 ③ 순수 SE 의 항복 · 잡 하나 (카드 한 장) · 개발 자료 · physics_result false
#   내는 법   s3_tool.sh start 만 (손으로 sbatch 하지 말 것)
#   하는 일   공유 폴더에서 '다음에 돌 수 있는 런' 을 하나 집어 돌리고, 끝나면 또 집는다.  집을 것이 없으면 끝난다
#   끊기면   시간이 다 되기 10 분 전에 SIGTERM 이 온다 → 돌던 침대가 상태를 저장하고 끝난다 → 뒤에 걸린 잡이 거기서 이어 간다
set -u
LANE=${1:-}
RUN=${SLURM_SUBMIT_DIR:-$PWD}
PY=$HOME/gpu-venv/bin/python
cd "$RUN" || { echo "실행 폴더로 못 감"; exit 3; }
export TI_SKIP_VERSION_CHECK=ON
export TI_OFFLINE_CACHE_FILE_PATH=$RUN/ticache/$LANE
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$TI_OFFLINE_CACHE_FILE_PATH"
echo "=== stage 3 lane $LANE job ${SLURM_JOB_ID:-nojob} $(date '+%F %T') ==="
# exec: 이 셸이 그대로 파이썬이 된다 → 줄 세우는 프로그램이 셸에 보내는 SIGTERM 을 계산이 바로 받는다 (bash 는 신호를 넘겨 주지 않는다)
exec "$PY" -B "$RUN/s3_run.py" lane "$LANE"
