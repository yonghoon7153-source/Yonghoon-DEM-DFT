#!/usr/bin/env bash
# Run in the isolated verification copy, from its root. Use only the regression inputs.
set -euo pipefail
: "${W:?empty workspace}"
test -d "$W" && test -z "$(ls -A "$W")" || exit 2
K=docs/reviews/coating_stage3b0_r3_run_20261216
V=$K/v28/evidence
export W PYB=$(command -v python3)
python3 -B "$K/v27/evidence/scripts/nine_edits.py" > "$W/nine.txt"
tail -1 "$W/nine.txt"
mkdir -p "$W/tree"
# Replace the general git archive step with a copy of the test inputs only.
tar -cf - scripts docs/data/coating_stage3b0_20261213 docs/data/coating_stage3b0_c0_diag_20261215/return_412184 docs/data/coating_stage3b0_r2_20261214/return_406840 \
 docs/reviews/coating_stage3b0_c0_diag_20261215 docs/reviews/coating_stage3b0_r2_run_20261213 \
 "$K/r3_run.sh" "$K/r3_block.txt" "$K/README.md" docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md \
 docs/reviews/suyoung_next_registrations_20261125/driver docs/reviews/suyoung_floor_contact_20261123 \
 docs/reviews/suyoung_u6a_gates_20261123 docs/reviews/suyoung_u6b_setting2_20261123 | tar -xf - -C "$W/tree"
sed '/^git archive HEAD /,/^rm -rf /d' "$V/scripts/attack_replay.sh" > "$W/replay.sh"
bash "$W/replay.sh" > "$W/names"
for x in "$W"/out_v28/*.txt; do
    n=$(basename "$x")
    if cmp -s "$x" "$V/attack/$n"; then echo "$n SAME"; else echo "$n DIFFER"; fi
done
