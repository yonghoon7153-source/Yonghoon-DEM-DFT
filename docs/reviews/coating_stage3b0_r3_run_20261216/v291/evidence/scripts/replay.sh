#!/bin/bash
# The attack review of v2.9 (v29/attack_20261222) once more, on the tool of this tree.  Tests only: fake Slurm, the stand-in arm.
#   W=<empty working folder outside the repository> PY=<python 3.10 with NumPy> bash replay.sh <findings|held|extra> [jobs at a time]
# Outputs: $W/out_<part>/ (paths of W and of the tree are replaced).  The review's scripts are copied, never changed in place; four lines
# are adapted in the copies: two print the tool's path in a form that needs the review's own folder, two ask for launched.txt.
part="${1:?findings, held or extra}"; jobs="${2:-2}"
: "${W:?set W}" "${PY:?set PY}"
here="$(cd "$(dirname "$0")" && pwd)"
tree="$(cd "$here/../../../../../.." && pwd -P)"
mkdir -p "$W/s" "$W/out_$part"; W="$(cd "$W" && pwd -P)"
cp "$here/../../../v29/attack_20261222/s/"*.py "$here/"*.py "$W/s/"
sed -i 's|drv.__file__.split("attack29/")\[1\]|Path(drv.__file__).name|' "$W/s/b2_mkdir_odd.py" "$W/s/b7_error_after.py"
sed -i "s| and (kind != 0 or (run / \"launched.txt\").is_file())||; s| launched.txt {(run / 'launched.txt').exists()}||" "$W/s/a15_kill_every_step.py"
export A29="$W" A29_TREE="$tree" OUT="$W/out_$part" PY
export USER=tester OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 S3R3_SKIP_HEAVY=1 PYTHONDONTWRITEBYTECODE=1
unset SLURM_JOB_ID
cd "$W/s" || exit 1
one() {
    local f="$1" rc; shift
    timeout "${LIMIT:-1800}" "$@" > "$OUT/$f.raw" 2>&1; rc=$?
    sed -e "s|$A29_TREE|<tree>|g; s|$A29|<work>|g; s|/tmp/tmp[A-Za-z0-9_]*|<tmp>|g; s|<work>/tmp[A-Za-z0-9_]*|<work>/<run>|g" "$OUT/$f.raw" > "$OUT/$f.txt"
    rm -f "$OUT/$f.raw"; echo "$f rc $rc" >> "$OUT/_rc.txt"
}
export -f one
: > "$OUT/_rc.txt"
case "$part" in
findings) cat <<'J'
one 01_ctrl_c_twice $PY -B a1_lost_launch.py ctrl_c_twice
one 01_queue_silent $PY -B a1_lost_launch.py silent
one 01_node_failure $PY -B a1_lost_launch.py killed_nodefail
one 01_late_first_run $PY -B a5_first_run_lost.py
one 01_classes $PY -B a14_lost_rerun.py
one 01_job_own_path $PY -B x1_job_own_path.py
one 02_kill_launch $PY -B a9_kill_runner_only.py 0 SIGTERM
one 02_kill_rerun $PY -B a9_kill_runner_only.py 1 SIGTERM
one 02_release_early $PY -B a9_kill_runner_only.py 0 SIGKILL
one 02_late_launch $PY -B a2_late_job.py late 0
one 02_same_subtest $PY -B a11_other_kinds.py 0
one 02_waiting_launch $PY -B x2_waiting_launch.py
one 03_rerun unshare -m $PY -B a3_disk_full.py 1 cancelled
one 03_launch unshare -m $PY -B a3_disk_full.py 0 cancelled
one 03_launch_done unshare -m $PY -B a3_disk_full.py 0 over
one 03_launched_txt unshare -m $PY -B a10_full_sweep.py 0 names 9
one 04_window $PY -B b5_start_window.py
one 04_window_lands $PY -B x3_window.py 5
one 04_window_reruns $PY -B x8_window_reruns.py
one 04_rate_4 $PY -B b1_start_together.py 4 30 0.2
one 04_rate_4_10ms env A29_FSYNC_MS=10 $PY -B b1_start_together.py 4 20 0.2
one 05_mkdir $PY -B b2_mkdir_odd.py
one 05_sweep $PY -B b7_error_after.py
one 06_two_releases $PY -B a6_release_race.py
one 07_undo_order $PY -B b3_undo_order.py
one 08_messages unshare -m $PY -B a7_no_inode.py
one 08_reserve $PY -B b4_reserve.py
one 08_extra_folder $PY -B c2_extra_folder.py
one 10_by_hand $PY -B a17_by_hand.py
J
;;
held)
for k in 0 1 2; do for c in "1 24" "25 48" "49 72" "73 96"; do echo "one kill_every_step_${k}_${c% *} \$PY -B a15_kill_every_step.py $k KILL $c"; done; done
for c in "1 24" "25 48" "49 72" "73 96"; do echo "one term_every_step_1_${c% *} \$PY -B a15_kill_every_step.py 1 TERM $c"; done
cat <<'J'
one two_signals $PY -B a8_two_signals.py SIGINT SIGINT accepted
one two_signals_hup_term $PY -B a8_two_signals.py SIGHUP SIGTERM accepted
one pipe $PY -B a4_tee.py 1 SIGHUP
one odd_answers $PY -B a16_odd_answers.py
one mixed $PY -B a13_mixed.py
one status_stress $PY -B a12_status_stress.py
one whole_records $PY -B c4_whole_records.py
one reruns_start $PY -B b6_reruns_together.py
one states_kept $PY -B c5_states_kept.py
one restored_live $PY -B c3_restored_live.py
one numbers $PY -B e_numbers.py
one full_pages_launch unshare -m $PY -B a10_full_sweep.py 0 pages 8
one full_pages_one_arm unshare -m $PY -B a10_full_sweep.py 1 pages 8
one full_names_one_arm unshare -m $PY -B a10_full_sweep.py 1 names 9
J
for s in 1 2 3 4 5 6 7; do echo "one bundle_$s \$PY -B c1_bundle_fuzz.py $s 25"; done
for s in 2 3 4 5 6 7 8 9; do echo "one walk_prompt_$s env A29_BUDGET=600 \$PY -B w1_walk.py $s 4 14 1"; done
for s in 41 42 43 44 45 46; do echo "one walk_prompt_$s env A29_BUDGET=600 \$PY -B w1_walk.py $s 4 20 1"; done
;;
extra)
for k in 0 1 2; do for c in "1 24" "25 48" "49 72" "73 96"; do echo "one kill_then_over_${k}_${c% *} \$PY -B x5_kill_then_over.py $k $c"; done; done
for s in 31 32 33 34 35 36 37 38; do echo "one walk_whenever_$s env A29_BUDGET=600 \$PY -B w1_walk.py $s 4 14 0"; done
for s in 61 62 63; do echo "one walk_late_$s env A29_BUDGET=1500 \$PY -B x7_walk_late.py $s 6 14 0"; done
cat <<'J'
one claim_race $PY -B x4_claim_race.py 200
one claim_race_no_turn $PY -B x4_claim_race.py 100 no_turn
one claim_race_not_first $PY -B x4_claim_race.py 100 not_first
one marker_model $PY -B x6_marker_model.py -v
J
;;
esac > "$OUT/_jobs"
xargs -P "$jobs" -d '\n' -I{} bash -c '{}' < "$OUT/_jobs"
rm -f "$OUT/_jobs"; sort -o "$OUT/_rc.txt" "$OUT/_rc.txt"; grep -v " rc 0$" "$OUT/_rc.txt" || echo "every script ended with rc 0"
