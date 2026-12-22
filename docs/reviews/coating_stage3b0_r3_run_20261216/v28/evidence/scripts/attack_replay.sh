#!/bin/bash
# The counterexamples of the attack review of v2.7 (v27/preattack_20261222/cx) on the tool of HEAD.  The scripts are the
# review's own; only the version label they print is changed, and a16 runs once more with the launch's job number in its
# stand-in records (a real record always has one: Slurm sets it; the review's helper leaves it out).
# Nothing here integrates an MPM step: the arm function is a stand-in, c2's classes are canned.
#   W=<empty folder outside the repository> PYB=<python> bash docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/scripts/attack_replay.sh
# From the root of the work tree.  Output: $W/out_v28/<name>.txt
set -eu
: "${W:?an empty folder outside the repository}"
export W PYB="${PYB:-python3}" PYTHONDONTWRITEBYTECODE=1
K=docs/reviews/coating_stage3b0_r3_run_20261216
P=$K/v27/preattack_20261222
mkdir -p "$W/tree" "$W/out" "$W/mnt" "$W/cx" "$W/out_v28"
git archive HEAD -- scripts docs/data/coating_stage3b0_20261213 docs/data/coating_stage3b0_c0_diag_20261215 \
  docs/data/coating_stage3b0_r2_20261214 docs/reviews/coating_stage3b0_c0_diag_20261215 docs/reviews/coating_stage3b0_r2_run_20261213 \
  $K docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md docs/reviews/suyoung_next_registrations_20261125/driver \
  docs/reviews/suyoung_floor_contact_20261123 docs/reviews/suyoung_u6a_gates_20261123 docs/reviews/suyoung_u6b_setting2_20261123 \
  | tar -x -C "$W/tree"
rm -rf "$W/tree/$P"
cp $P/cx/*.py "$W/cx/"; cp $P/run_env.sh "$W/"
sed -i 's/"tree": "v2.7"/"tree": "v2.8"/' "$W/cx/common.py"
sed 's/T\._v2_att(drv, t, 1, vals=VALS, env=drv\.env_record())/(lambda a: (a["run_record"].update(job_id="999123"), a)[1])(T._v2_att(drv, t, 1, vals=VALS, env=drv.env_record()))/' \
  "$W/cx/a16_absent_arm_runner.py" > "$W/cx/a16j_absent_arm_runner.py"
cp -al "$W/tree" "$W/tree_swap"
cp --remove-destination scripts/coating_mpm_stage3b0_r3.py "$W/tree_swap/scripts/"
run() {
  local v="$1" n="$2"; shift 2
  TREE="$v" bash "$W/run_env.sh" "$W/$v" "$W/cx/$n.py" "$@" 2>&1 | sed "s#$W#<work>#g; s#/tmp/tmp[A-Za-z0-9_]*#<tmp>#g"
}
for n in a3_rerun_guard_accounting a4_rerunenv_guard_accounting a6_requeue a8_fault_pairs a9_status_leftover a11_notstarted \
         a11b_notstarted_bundle a13_summary_lost a16_absent_arm_runner a16j_absent_arm_runner c1_pin_holes c2_prefix_holes; do
  run tree "$n" > "$W/out_v28/${n%%_*}.txt"
done
{ run tree_swap a14_newtool_bundle make
  echo "# one more comment line" >> "$W/tree_swap/scripts/coating_mpm_stage3b0_r3.py"
  run tree_swap a14_newtool_bundle check; } > "$W/out_v28/a14.txt"
ls "$W/out_v28"
