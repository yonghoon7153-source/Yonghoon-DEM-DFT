#!/bin/bash
# The scripts of the attack on v7.1, unchanged, on the module as it stands now — and the wider checks of this folder, which use them.
#
#     rerun_attack.sh WORKDIR        # WORKDIR = an empty folder outside the repository; everything is written to WORKDIR/out
#
# "Before" = the recorded outputs in ../w_ad_req04_pellet_v71_attack_20261222/out.  Three scripts (f5, f9, q1h) end with a KeyError after their verdict lines:
# they go on to read a face copy that no longer leaves.  After this, in WORKDIR:
#     python3 make_oracle71b.py                          # the attacker's reader of section 7-4 (oracle.py), brought to the text as it stands → oracle71b.py
#     python3 pairs71.py PART 60 80                      # every pair of defects, 60 parts → out/pairs_PART.json
#     python3 judge71.py single 0 1                      # module against that reader: every single defect · random SEED SECONDS · released SECONDS PART PARTS
#     python3 q3_numbers.py SEED SECONDS                 # every column recalculated in exact fractions (recalc.py needs the twelfth label: see recalc_label.patch)
set -u
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../.." && pwd); py=${PYTHON:-python3}
mkdir -p "$1/out" "$1/tree/scripts"
cp "$here"/../w_ad_req04_pellet_v71_attack_20261222/scripts/*.py "$1"/
cp "$here"/make_oracle71b.py "$here"/pairs71.py "$here"/judge71.py "$here"/leak_enum.py "$1"/
cp "$root"/scripts/req04_weak_boundary.py "$root"/scripts/test_req04_weak_boundary.py "$root"/scripts/req03_trackb_*.py "$1"/tree/scripts/
cd "$1" || exit 1
for s in f1_excess_hidden f1b_before_S3 f2_nan_s3step f5_doubled_dump f7_lost_event f9_doubled_bonds f8_numpy f6_no_face q1h_mix q2b_exact q2_leak q3b_small; do
  timeout 100 "$py" -B $s.py > out/$s.txt 2>&1; echo "== $s (exit $?)"
done
"$py" -B q6_write.py > /dev/null 2>&1; for k in 1 2 3; do timeout 60 "$py" -B q6_read.py tree/scripts extras $k; done > out/q6_extras.txt 2>&1; echo "== q6_extras"
