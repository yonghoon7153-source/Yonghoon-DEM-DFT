#!/usr/bin/env bash
set -u
export PATH="/tmp/venv_agy_theta/bin:$PATH"
echo "=== PRECHECK DIRECT ==="
bash /tmp/gt_review_bd8e7d0cf/tools/wad/test_theta_v1_kgy_precheck.sh
echo "RC_PRECHECK_DIRECT=$?"
echo "=== PRECHECK OUTER UNSHARE ==="
unshare -Urfp --mount-proc env PATH="/tmp/venv_agy_theta/bin:$PATH" bash /tmp/gt_review_bd8e7d0cf/tools/wad/test_theta_v1_kgy_precheck.sh
echo "RC_PRECHECK_UNSHARE=$?"
echo "=== PRECHECK BASELINE FAIL MUTATE ==="
cp /tmp/gt_review_bd8e7d0cf/kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md /tmp/gt_probe_B2/bad_precheck.md
sed -i 's/tq gbthv1/:/' /tmp/gt_probe_B2/bad_precheck.md
DOC=/tmp/gt_probe_B2/bad_precheck.md bash /tmp/gt_review_bd8e7d0cf/tools/wad/test_theta_v1_kgy_precheck.sh --mutate
echo "RC_BAD_MUTATE=$?"
rm -f /tmp/gt_probe_B2/bad_precheck.md
