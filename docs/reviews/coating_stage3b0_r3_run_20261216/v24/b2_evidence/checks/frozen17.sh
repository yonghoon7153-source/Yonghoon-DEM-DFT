#!/bin/bash
# frozen / dependency files + registration draft (17): git blob at 7aa3fb519 (v2.4 base) vs HEAD vs the working file
# usage (repository root): bash frozen17.sh
set -u
FILES="scripts/coating_mpm_cluster_stage2c.py docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py scripts/coating_mpm_cluster_stage2b.py
scripts/coating_mpm_impact_pilot.py scripts/coating_mpm_stage3b.py scripts/coating_mpm_stage3b_r2.py scripts/dem_suyoung_sf2d_dev.py
scripts/suyoung_u6_first_dev.py scripts/suyoung_u6b_dev.py scripts/coating_mpm_cluster_pilot.py scripts/suyoung_multicontact_dev.py
docs/reviews/suyoung_floor_contact_20261123/material_floor.py docs/reviews/suyoung_u6b_setting2_20261123/setting2_u6b.py
docs/reviews/suyoung_next_registrations_20261125/driver/driver.py scripts/coating_mpm_stage3a.py scripts/coating_mpm_stage3b0_c0_diag.py
docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md"
echo "# v2.4 bundle 2: frozen / dependency files + registration draft (17) - git blob at 7aa3fb519 (v2.4 base) vs HEAD vs the working file; sha256 of the working file"
echo "# HEAD = $(git rev-parse --short=9 HEAD)"
n=0; same=0
for f in $FILES; do
  n=$((n+1))
  a=$(git rev-parse "7aa3fb519:$f"); b=$(git rev-parse "HEAD:$f"); w=$(git hash-object "$f")
  s=$(sha256sum "$f" | cut -c1-16)
  if [ "$a" = "$b" ] && [ "$b" = "$w" ]; then st=SAME; same=$((same+1)); else st=DIFF; fi
  echo "$st $a sha256:$s $f"
done
echo "# result: $same / $n SAME"
