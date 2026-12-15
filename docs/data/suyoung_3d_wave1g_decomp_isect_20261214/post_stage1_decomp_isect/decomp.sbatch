#!/bin/bash
#SBATCH --partition=cpu
#SBATCH --qos=cpu-60
#SBATCH -N 1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=64G
#SBATCH --time=1-12:00:00
#SBATCH --output=logs/%x_%j.out
set -u
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1
case "$TASK" in
  s101) "$PY" "$T" RUN_CPU_DECOMP --npz-10c "$G0N" --npz-12c "$O/w1g_m3_mu25_v0025_12c_s101.npz" --seed-label s101 --common-window-mode intersect --out "$D/decomp_s101.json" > "$D/logs/stdout_s101.json" ;;
  s202) "$PY" "$T" RUN_CPU_DECOMP --npz-10c "$O/w1g_m3_mu25_v0025_10c_s202.npz" --npz-12c "$O/w1g_m3_mu25_v0025_12c_s202.npz" --seed-label s202 --common-window-mode intersect --out "$D/decomp_s202.json" > "$D/logs/stdout_s202.json" ;;
  *) echo "unknown TASK"; false ;;
esac
rc=$?
echo "TASK=$TASK RC=$rc END=$(date '+%F %T')"
exit $rc
