#!/bin/bash
# usage: RC_COPIES=<scratch>/coat_v25_rc_copies RC_TMP=<scratch>/coat_v25_rc_tmp bash run_in.sh v24|v25 <script.py> [args...]
# Runs a python file at the root of one extracted copy (git archive 048b80800 = v24 · HEAD d25228086 = v25).
set -u
V="$1"; shift
S="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; shift
cd "${RC_COPIES:?}/$V" || exit 9
exec env PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    TMPDIR="${RC_TMP:?}" RC_VER="$V" PYTHONPATH=. python3 -B -W default "$S" "$@"
