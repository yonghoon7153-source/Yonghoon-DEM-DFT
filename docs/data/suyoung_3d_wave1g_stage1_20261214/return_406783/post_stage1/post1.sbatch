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
t16(){ "$PY" "$T" RUN_TAU2_16 --npz "$O/$1.npz" --arm "$1" --state load --run-c1r --out "$P/t16_$1.json" > "$P/logs/stdout_$TASK.json"; }
case "$TASK" in
  g0ev) "$PY" "$T" BUILD_G0_EVIDENCE --npz "$G0N" --receipt "$G0R" --out "$P/g0_c1r_and_floor_evidence.json" > "$P/logs/stdout_g0ev.json" ;;
  g1) t16 w1g_m3_mu25_v0025_12c_s101 ;;
  g2) t16 w1g_m3_mu25_v0025_10c_s202 ;;
  g3) t16 w1g_m3_mu25_v0025_12c_s202 ;;
  eval)
    "$PY" "$P/assemble_w1g_stage1.py" "$C/scripts" "$O" "$P" > "$P/logs/stdout_assemble.txt" &&
    "$PY" "$T" EVAL_STAGE1 --g0 "$G0R" --g0-agg "$AGG" \
      --g1 "$P/eval_in_w1g_m3_mu25_v0025_12c_s101.json" --g2 "$P/eval_in_w1g_m3_mu25_v0025_10c_s202.json" --g3 "$P/eval_in_w1g_m3_mu25_v0025_12c_s202.json" \
      --g0-evidence "$P/g0_c1r_and_floor_evidence.json" --g0-npz "$G0N" \
      --g1-npz "$O/w1g_m3_mu25_v0025_12c_s101.npz" --g2-npz "$O/w1g_m3_mu25_v0025_10c_s202.npz" --g3-npz "$O/w1g_m3_mu25_v0025_12c_s202.npz" \
      --out "$P/eval_stage1.json" > "$P/logs/stdout_eval.json" ;;
  *) echo "unknown TASK"; false ;;
esac
rc=$?
echo "TASK=$TASK RC=$rc END=$(date '+%F %T')"
exit $rc
