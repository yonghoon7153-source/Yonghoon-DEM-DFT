#!/usr/bin/env bash
# usage: run_cli_cases.sh <tree name> <case...>
set -u
set +H
TR=$1; shift
BASE=/tmp/claude-0/s/185331330936/scratchpad/w1h_v08_preattack_out
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
unset W1H_HEAVY PYTHONUNBUFFERED
cd "$BASE/trees/$TR" || exit 9
for c in "$@"; do
  timeout 600 python3 -B -W default "$BASE/scripts/attack_cli.py" "$c" "$BASE/out/cli_cases/$TR/$c" > "$BASE/out/cli_cases/_log_${TR}_$c.txt" 2>&1
  echo "$TR $c exit=$?"
done
