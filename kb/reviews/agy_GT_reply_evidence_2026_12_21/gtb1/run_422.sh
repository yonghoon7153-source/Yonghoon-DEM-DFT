#!/usr/bin/env bash
set -u
export PATH="/tmp/venv_agy_theta/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"

probe_dac() {
  local d; d=$(mktemp -d); chmod 000 "$d"
  local r=0; [ -r "$d" ] && r=1
  chmod 700 "$d"; rmdir "$d"
  return $r
}

if unshare -Upf --map-current-user --mount-proc bash -c 'd=$(mktemp -d); chmod 000 "$d"; [ -r "$d" ] && r=1 || r=0; chmod 700 "$d"; rmdir "$d"; exit $r' 2>/dev/null; then
  echo "MODE=unshare_map_current_user"
  unshare -Upf --map-current-user --mount-proc env PATH="$PATH" bash /tmp/gt_review_bd8e7d0cf/tools/wad/test_theta_v1_kgy_block.sh > /tmp/gt_probe_B1/test_suite_422.txt 2>&1
  rc=$?
elif unshare -Urpf --mount-proc setpriv --bounding-set -dac_override,-dac_read_search,-fowner bash -c 'd=$(mktemp -d); chmod 000 "$d"; [ -r "$d" ] && r=1 || r=0; chmod 700 "$d"; rmdir "$d"; exit $r' 2>/dev/null; then
  echo "MODE=unshare_setpriv"
  unshare -Urpf --mount-proc setpriv --bounding-set -dac_override,-dac_read_search,-fowner env PATH="$PATH" bash /tmp/gt_review_bd8e7d0cf/tools/wad/test_theta_v1_kgy_block.sh > /tmp/gt_probe_B1/test_suite_422.txt 2>&1
  rc=$?
else
  echo "MODE=direct_nonroot"
  env PATH="$PATH" bash /tmp/gt_review_bd8e7d0cf/tools/wad/test_theta_v1_kgy_block.sh > /tmp/gt_probe_B1/test_suite_422.txt 2>&1
  rc=$?
fi
echo "RC=$rc"
tail -n 30 /tmp/gt_probe_B1/test_suite_422.txt
