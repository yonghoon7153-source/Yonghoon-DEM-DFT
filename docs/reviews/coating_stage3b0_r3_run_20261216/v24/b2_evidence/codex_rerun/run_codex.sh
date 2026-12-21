#!/bin/bash
# usage: run_codex.sh <copy_root> <out_dir>
set -u
ROOT="$1"; OUT="$2"; mkdir -p "$OUT"
WT=<scratch>/wt_coat_v24
EV=$WT/docs/reviews/codex_coat3b0r3_tool_v23_evidence_20261217
AD=$WT/docs/reviews/coating_stage3b0_r3_run_20261216/v24/b1_evidence/codex_rerun/adapted
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export S3R3_OLD_TOOL=<scratch>/coat_v24_out/b2/copies/v23/scripts/coating_mpm_stage3b0_r3.py
cd "$ROOT"
for s in records sums signals cuts edges environment surface reeval; do
  start=$(date +%s.%N)
  PYTHONPATH=. timeout 3000 python3 -B -W default "$EV/$s.py" > "$OUT/$s.out" 2> "$OUT/$s.err"; rc=$?
  echo "$s rc=$rc t=$(echo "$(date +%s.%N) - $start" | bc)" >> "$OUT/_runs.txt"
done
for s in cuts_adapted edges_adapted; do
  start=$(date +%s.%N)
  PYTHONPATH=. timeout 3000 python3 -B -W default "$AD/$s.py" > "$OUT/$s.out" 2> "$OUT/$s.err"; rc=$?
  echo "$s rc=$rc t=$(echo "$(date +%s.%N) - $start" | bc)" >> "$OUT/_runs.txt"
done
find "$ROOT" -name __pycache__ -type d -prune -exec rm -rf {} + 2>/dev/null
echo DONE >> "$OUT/_runs.txt"
