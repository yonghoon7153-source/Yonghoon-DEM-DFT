#!/usr/bin/env bash
set -u
export PATH="/tmp/venv_agy_theta/bin:$PATH"

echo "=== 1. RUNNER SELFTEST (in unshare -Urfp --mount-proc) ==="
unshare -Urfp --mount-proc bash /tmp/gs_review_4a09b2d70/tools/wad/run_gb_theta_uma_kgy.sh --selftest \
  > /tmp/gs_probe_0/baseline_runner_selftest.log 2>&1
rc1=$?
echo "RUNNER_SELFTEST_RC=$rc1"
tail -n 10 /tmp/gs_probe_0/baseline_runner_selftest.log

echo "=== 2. PRECHECK TEST (in unshare -Urfp --mount-proc) ==="
unshare -Urfp --mount-proc env PRECHECK_NS=1 bash /tmp/gs_review_4a09b2d70/tools/wad/test_theta_v1_kgy_precheck.sh \
  > /tmp/gs_probe_0/baseline_precheck_test.log 2>&1
rc2=$?
echo "PRECHECK_TEST_RC=$rc2"
tail -n 10 /tmp/gs_probe_0/baseline_precheck_test.log

echo "=== 3. PRECHECK MUTATE (in unshare -Urfp --mount-proc) ==="
unshare -Urfp --mount-proc env PRECHECK_NS=1 bash /tmp/gs_review_4a09b2d70/tools/wad/test_theta_v1_kgy_precheck.sh --mutate \
  > /tmp/gs_probe_0/baseline_precheck_mutate.log 2>&1
rc3=$?
echo "PRECHECK_MUTATE_RC=$rc3"
cat /tmp/gs_probe_0/baseline_precheck_mutate.log

echo "=== 4. PINS CHECK & SELFTEST ==="
/tmp/venv_agy_theta/bin/python /tmp/gs_review_4a09b2d70/tools/wad/theta_v1_kgy_pins.py --check
echo "PINS_CHECK_RC=$?"
/tmp/venv_agy_theta/bin/python /tmp/gs_review_4a09b2d70/tools/wad/theta_v1_kgy_pins.py --selftest
echo "PINS_SELFTEST_RC=$?"
