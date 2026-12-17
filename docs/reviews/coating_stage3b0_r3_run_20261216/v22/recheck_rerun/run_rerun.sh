#!/usr/bin/env bash
# v2.2 rerun of the 12-17 recheck's scripts (copies, only _common.py's checkout root changed) + the v2.2 additions.
# Outputs: out/<name>_v22.txt (+ .err) · out/diff_v21_v22.txt = the recheck's v2.1 outputs (out_v21/) vs these.
set -u
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for s in cx_records cx_suite cx_observer cx_observer_loops cx_env cx_misc cx_extra; do
  python3 -B "${s}_v21.py" > "out/${s}_v22.txt" 2> "out/${s}_v22.err"
  echo "${s}_v21.py rc=$?"
done
python3 -B cx_v22_added.py > out/cx_v22_added.txt 2> out/cx_v22_added.err
echo "cx_v22_added.py rc=$?"
: > out/diff_v21_v22.txt
for s in cx_records cx_suite cx_observer cx_observer_loops cx_env cx_misc cx_extra; do
  echo "=== ${s}: out_v21/${s}_v21.txt -> out/${s}_v22.txt" >> out/diff_v21_v22.txt
  diff "out_v21/${s}_v21.txt" "out/${s}_v22.txt" >> out/diff_v21_v22.txt
  echo "(diff rc=$?)" >> out/diff_v21_v22.txt
done
