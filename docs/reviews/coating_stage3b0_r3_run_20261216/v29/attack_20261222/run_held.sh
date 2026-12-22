#!/bin/bash
# what was tried and held (long ones in parts under 90 s); outputs in out/held_*
cd "$(dirname "$0")/s" || exit 1
. ../env.sh; unset A29_TREE
r() { local f="$1"; shift; timeout 89 "$@" > "../out/held_$f.txt" 2>&1; echo "$f rc $?"; }
for k in 0 1 2; do for c in "1 32" "33 64" "65 96"; do r "kill_every_step_${k}_${c% *}" $PY -B a15_kill_every_step.py $k KILL $c; done; done
for c in "1 32" "33 64" "65 96"; do r "term_every_step_1_${c% *}" $PY -B a15_kill_every_step.py 1 TERM $c; done
r two_signals    $PY -B a8_two_signals.py SIGINT SIGINT accepted
r pipe           $PY -B a4_tee.py 1 SIGHUP
r odd_answers    $PY -B a16_odd_answers.py
r mixed          $PY -B a13_mixed.py
r status_stress  $PY -B a12_status_stress.py
r whole_records  $PY -B c4_whole_records.py
r reruns_start   $PY -B b6_reruns_together.py
r states_kept    $PY -B c5_states_kept.py
r restored_live  $PY -B c3_restored_live.py
r numbers        $PY -B e_numbers.py
for s in 1 2 3 4 5 6 7; do r "bundle_$s" $PY -B c1_bundle_fuzz.py $s 25; done
for s in 2 3 4 5 42 43 46; do A29_BUDGET=62 r "walk_$s" $PY -B w1_walk.py $s 4 14 1; done
