#!/bin/bash
# usage: run_env.sh <tree> <args...>   (server-like python, light mode)
PYB="${PYB:-python3}"   # a server-like interpreter (Python 3.10, NumPy 1.26.4)
T="$1"; shift
cd "$T" || exit 9
exec env -u SLURM_JOB_ID OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 USER=tester S3R3_SKIP_HEAVY=1 "$PYB" -B "$@"
