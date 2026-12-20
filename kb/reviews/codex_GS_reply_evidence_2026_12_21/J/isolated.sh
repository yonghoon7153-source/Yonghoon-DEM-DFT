#!/usr/bin/env bash
# Run on Linux with unprivileged user & PID namespaces and a disposable local LF source copy.
set -eu
base=$PWD
repo=$(realpath "${1:?supply scratch source}")
export GIT_ALLOW_PROTOCOL=file GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_TERMINAL_PROMPT=0 HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export HOME=$(mktemp -d)
mkdir -p logs
run(){
  local name=$1 rc=0
  shift
  ( cd "$repo"; unshare -Urpf --mount-proc setpriv --bounding-set=-dac_override,-dac_read_search,-fowner -- "$@" ) > "$base/logs/isolated_$name.log" 2>&1 || rc=$?
  echo "$name $rc" | tee -a logs/isolated_status
}
w=tools/wad
run k49 env ONLY='k49 k50 f84f' VERBOSE=1 bash "$w/test_theta_v1_kgy_block.sh"
run pre env PRECHECK_NS=1 bash "$w/test_theta_v1_kgy_precheck.sh"
run demo python3 -IB "$base/J/gpu_run.py" .
run run bash "$w/run_gb_theta_uma_kgy.sh" --selftest
run tk bash "$w/test_theta_v1_kgy_block.sh"
run premut env PRECHECK_NS=1 bash "$w/test_theta_v1_kgy_precheck.sh" --mutate
