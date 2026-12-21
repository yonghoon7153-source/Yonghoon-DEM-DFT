#!/usr/bin/env bash
set -u
export PATH="/tmp/venv_agy_theta/bin:$PATH"
echo "=== PRECHECK MUTATE (OUTER UNSHARE) ==="
unshare -Urfp --mount-proc env PATH="/tmp/venv_agy_theta/bin:$PATH" bash /tmp/gt_review_bd8e7d0cf/tools/wad/test_theta_v1_kgy_precheck.sh --mutate
echo "RC_MUTATE=$?"
