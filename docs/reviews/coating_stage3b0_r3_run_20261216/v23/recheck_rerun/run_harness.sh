#!/bin/bash
# v2.3 rerun of the v2.2 re-checker's harness (scratch copies only; one process at a time)
set -u
O=<scratch>/coat_v23_out
E="PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1"
cd $O/harness
for v in v22 v23; do
  for s in cx_records cx_suite cx_env cx_misc cx_extra cx_observer cx_observer_loops cx_v22_chain cx_v22_smoke \
           cx_v22_rc01_suite cx_v22_env2 cx_v22_comv cx_v22_m20probe; do
    t0=$(date +%s.%N)
    env RC_VER=$v $E python3 -B $s.py > $O/out_$v/${s}_$v.txt 2> $O/out_$v/${s}_$v.err
    rc=$?
    t1=$(date +%s.%N)
    echo "$v $s rc=$rc err_bytes=$(wc -c < $O/out_$v/${s}_$v.err) sec=$(python3 -c "print(round($t1-$t0,1))")"
  done
done
