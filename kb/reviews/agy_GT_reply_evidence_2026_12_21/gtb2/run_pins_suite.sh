#!/usr/bin/env bash
set -u
export PATH="/tmp/venv_agy_theta/bin:$PATH"
echo "=== PINS SELFTEST ==="
/tmp/venv_agy_theta/bin/python /tmp/gt_review_bd8e7d0cf/tools/wad/theta_v1_kgy_pins.py --selftest
echo "RC_SELFTEST=$?"
echo "=== PINS CHECK ==="
/tmp/venv_agy_theta/bin/python /tmp/gt_review_bd8e7d0cf/tools/wad/theta_v1_kgy_pins.py --check
echo "RC_CHECK=$?"
echo "=== PINS WRITE IDEMPOTENCY ==="
rm -rf /tmp/gt_probe_B2/repo_copy
cp -a /tmp/gt_review_bd8e7d0cf /tmp/gt_probe_B2/repo_copy
/tmp/venv_agy_theta/bin/python /tmp/gt_probe_B2/repo_copy/tools/wad/theta_v1_kgy_pins.py --write
echo "RC_WRITE=$?"
diff -u /tmp/gt_review_bd8e7d0cf/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md /tmp/gt_probe_B2/repo_copy/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md
echo "RC_DIFF=$?"
rm -rf /tmp/gt_probe_B2/repo_copy
