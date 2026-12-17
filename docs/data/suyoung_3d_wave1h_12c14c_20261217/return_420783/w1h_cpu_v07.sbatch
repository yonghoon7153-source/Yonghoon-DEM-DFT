#!/bin/bash
#SBATCH --partition=cpu
#SBATCH --qos=cpu-60
#SBATCH -N 1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=1-12:00:00
#SBATCH --output=logs/%x_%j.out
# Wave 1H CPU step, tool v0.7.  Needs exported TASK (r101 | r202 | h1 | h2 | eval); --mem is given at sbatch time.
# PY, paths and the run id come from w1h_env_v07.sh and post_v07/run_id.txt (a PY exported by the shell is overridden).
# Every output goes to post_v07/ (earlier folders are never read).  The .out carries markers only: no verdict, no number.
set -u
cd "${SLURM_SUBMIT_DIR:?}" || exit 3
: "${TASK:?TASK must be exported}"
. ./w1h_env_v07.sh || exit 3
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$POST/logs"
echo "W1H_V07_TASK_START task=$TASK utc=$(date -u +%FT%TZ) job=${SLURM_JOB_ID:-none}"
if ! w1h_env_gate > "$POST/logs/env_gate_$TASK.txt" 2>&1; then
  echo "TASK=$TASK RC=3 reason=env_gate END_UTC=$(date -u +%FT%TZ)"; exit 3
fi
if ! sha256sum -c --quiet "$MANIFEST" > "$POST/logs/manifest_$TASK.txt" 2>&1; then
  echo "TASK=$TASK RC=3 reason=manifest END_UTC=$(date -u +%FT%TZ)"; exit 3
fi
if ! RUN_ID=$(w1h_run_id); then
  echo "TASK=$TASK RC=3 reason=run_id END_UTC=$(date -u +%FT%TZ)"; exit 3
fi
date -u +%FT%TZ > "$POST/$TASK.utc_start"
case "$TASK" in
  r101) "$PY" "$TOOL" RUN_TAU2_16 --npz "$W1G_OUT/$G1.npz" --arm "$G1" --manifest "$MANIFEST" --run-id "$RUN_ID" \
          --out "$POST/t16_recompute_$G1.json" > "$POST/logs/stdout_r101.json" 2> "$POST/logs/stderr_r101.txt" ;;
  r202) "$PY" "$TOOL" RUN_TAU2_16 --npz "$W1G_OUT/$G3.npz" --arm "$G3" --manifest "$MANIFEST" --run-id "$RUN_ID" \
          --out "$POST/t16_recompute_$G3.json" > "$POST/logs/stdout_r202.json" 2> "$POST/logs/stderr_r202.txt" ;;
  h1) EXP=$(sed -n 's/^npz_sha256=//p' "done/$H1.done" 2> /dev/null)
      "$PY" "$TOOL" RUN_TAU2_16 --npz "out_w1h/$H1.npz" --arm "$H1" --expect-npz-sha256 "${EXP:-missing}" --manifest "$MANIFEST" \
          --run-id "$RUN_ID" --out "$POST/t16_$H1.json" > "$POST/logs/stdout_h1.json" 2> "$POST/logs/stderr_h1.txt" ;;
  h2) EXP=$(sed -n 's/^npz_sha256=//p' "done/$H2.done" 2> /dev/null)
      "$PY" "$TOOL" RUN_TAU2_16 --npz "out_w1h/$H2.npz" --arm "$H2" --expect-npz-sha256 "${EXP:-missing}" --manifest "$MANIFEST" \
          --run-id "$RUN_ID" --out "$POST/t16_$H2.json" > "$POST/logs/stdout_h2.json" 2> "$POST/logs/stderr_h2.txt" ;;
  eval) "$PY" "$TOOL" EVAL_W1H --manifest "$MANIFEST" --run-id "$RUN_ID" \
          --r101-receipt "inputs/$G1.json" --r101-t16 "inputs/t16_$G1.json" --r101-npz "$W1G_OUT/$G1.npz" --r101-recomputed-t16 "$POST/t16_recompute_$G1.json" \
          --r202-receipt "inputs/$G3.json" --r202-t16 "inputs/t16_$G3.json" --r202-npz "$W1G_OUT/$G3.npz" --r202-recomputed-t16 "$POST/t16_recompute_$G3.json" \
          --h1-receipt "out_w1h/$H1.json" --h1-t16 "$POST/t16_$H1.json" --h1-npz "out_w1h/$H1.npz" \
          --h2-receipt "out_w1h/$H2.json" --h2-t16 "$POST/t16_$H2.json" --h2-npz "out_w1h/$H2.npz" \
          --out "$POST/eval_w1h.json" > "$POST/logs/stdout_eval.json" 2> "$POST/logs/stderr_eval.txt" ;;
  *) echo "unknown TASK"; false ;;
esac
rc=$?
date -u +%FT%TZ > "$POST/$TASK.utc_end"
echo "TASK=$TASK RC=$rc END_UTC=$(date -u +%FT%TZ)"
exit $rc
