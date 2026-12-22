#!/bin/sh
# every finding once, output in out/ (about one minute, one process)
cd "$(dirname "$0")"
for s in f1_excess_hidden f1b_before_S3 f2_nan_s3step f5_doubled_dump q5_text q2b_exact q3b_small f7_lost_event q1h_mix f9_doubled_bonds f6_no_face f8_numpy q2_leak; do echo "== $s"; python3.11 $s.py > out/$s.txt 2>&1; echo "rc $?"; done
echo "== q6 (runs outside the plan in three orders)"; for k in 1 2 3; do python3.11 q6_read.py tree/scripts extras $k; done > out/q6_extras.txt 2>&1; echo "rc $?"
