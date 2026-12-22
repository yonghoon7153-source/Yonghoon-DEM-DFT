#!/bin/bash
# every reproduction of REPORT.md once, one after the other (each under 90 s); outputs in out/
cd "$(dirname "$0")/s" || exit 1
. ../env.sh
r() { local f="$1"; shift; timeout 89 "$@" > "../out/$f.txt" 2>&1; echo "$f rc $?"; }
unset A29_TREE
r 01_ctrl_c_twice   $PY -B a1_lost_launch.py ctrl_c_twice
r 01_queue_silent   $PY -B a1_lost_launch.py silent
r 01_node_failure   $PY -B a1_lost_launch.py killed_nodefail
r 01_late_first_run $PY -B a5_first_run_lost.py
r 01_classes        $PY -B a14_lost_rerun.py
r 02_kill_launch    $PY -B a9_kill_runner_only.py 0 SIGTERM
r 02_kill_rerun     $PY -B a9_kill_runner_only.py 1 SIGTERM
r 02_release_early  $PY -B a9_kill_runner_only.py 0 SIGKILL
r 02_late_launch    $PY -B a2_late_job.py late 0
r 02_same_subtest   $PY -B a11_other_kinds.py 0
r 03_rerun          unshare -m $PY -B a3_disk_full.py 1 cancelled
r 03_launch         unshare -m $PY -B a3_disk_full.py 0 cancelled
r 03_launch_done    unshare -m $PY -B a3_disk_full.py 0 over
r 03_launched_txt   unshare -m $PY -B a10_full_sweep.py 0 names 8
r 04_window         $PY -B b5_start_window.py
A29_TREE=$A29/tree28 r 04_window_v28 $PY -B b5_start_window.py
r 04_rate_4         $PY -B b1_start_together.py 4 30 0.2
A29_FSYNC_MS=10 r 04_rate_4_10ms $PY -B b1_start_together.py 4 20 0.2
A29_FSYNC_MS=10 A29_TREE=$A29/tree28 r 04_rate_4_10ms_v28 $PY -B b1_start_together.py 4 20 0.2
r 05_mkdir          $PY -B b2_mkdir_odd.py
A29_TREE=$A29/tree28 r 05_mkdir_v28 $PY -B b2_mkdir_odd.py
r 05_sweep          $PY -B b7_error_after.py
A29_TREE=$A29/tree28 r 05_sweep_v28 $PY -B b7_error_after.py
r 06_two_releases   $PY -B a6_release_race.py
r 07_undo_order     $PY -B b3_undo_order.py
r 08_messages       unshare -m $PY -B a7_no_inode.py
r 08_reserve        $PY -B b4_reserve.py
r 08_extra_folder   $PY -B c2_extra_folder.py
r 10_by_hand        $PY -B a17_by_hand.py
