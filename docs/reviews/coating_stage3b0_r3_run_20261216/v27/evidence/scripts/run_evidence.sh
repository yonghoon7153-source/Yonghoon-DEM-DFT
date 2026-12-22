#!/bin/bash
# coating r3 v2.7 evidence - re-create the files of v27/evidence/ (DEVELOPMENT_DATA_ONLY; synthetic receipts, fake Slurm).
# Run from the work-tree root.  <scratch> = an empty folder OUTSIDE the repository; PY = the interpreter (default python3).
# The numeric threads are 1.  full_disk mounts a 512 KB tmpfs in a private mount name space (needs root); all else is plain.
#
# usage: [PY=<python>] bash docs/reviews/coating_stage3b0_r3_run_20261216/v27/evidence/scripts/run_evidence.sh <scratch> [steps]
#        steps = any of: red nine kill bad_write disk honest probes light r2 heavy frozen check observer mutation
#                (default: all but observer and mutation - about half an hour each)
set -u
S="${1:?scratch folder (empty, outside the repository)}"; shift
STEPS="${*:-red nine kill bad_write disk honest probes light r2 heavy frozen check}"
PY="${PY:-python3}"
W="$(pwd)"
D=docs/reviews/coating_stage3b0_r3_run_20261216
E=$W/$D/v27/evidence/scripts
CX=docs/reviews/codex_coat3b0r3_tool_v26_evidence_20261221
AG=docs/reviews/agy_coat3b0r3_tool_v26_evidence_20261221
TESTS_FIRST=84bb88fde   # v2.6 tool, tests-first test file
case "$(cd "$(dirname "$S")" 2>/dev/null && pwd)/$(basename "$S")/" in "$W/"*) echo "STOP scratch inside the repository"; exit 2;; esac
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 USER=tester S3R3_SKIP_HEAVY=1
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
mkdir -p "$S/out"
PATHS="scripts docs/data/coating_stage3b0_20261213 docs/data/coating_stage3b0_c0_diag_20261215 docs/data/coating_stage3b0_r2_20261214 \
docs/reviews/coating_stage3b0_c0_diag_20261215 docs/reviews/coating_stage3b0_r2_run_20261213 $D \
docs/reviews/coating_stage3b0_r3_registration_addendum_v25_20261221.md docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md \
$CX $AG docs/reviews/suyoung_floor_contact_20261123 docs/reviews/suyoung_next_registrations_20261125 \
docs/reviews/suyoung_u6a_gates_20261123 docs/reviews/suyoung_u6b_setting2_20261123"
# v26 = the tests-first commit (its tool is v2.6) · v27 = HEAD
for pair in v26:$TESTS_FIRST v27:HEAD; do
  V=${pair%%:*}; REV=${pair#*:}
  # shellcheck disable=SC2086
  [ -e "$S/$V/scripts" ] || { mkdir -p "$S/$V"; git archive "$REV" -- $PATHS | tar -x -C "$S/$V"; }
done
M=scripts.test_coating_mpm_stage3b0_r3
for step in $STEPS; do
  case "$step" in
  red)      (cd "$S/v26" && "$PY" -B -m unittest $M) > "$S/out/red_v26.txt" 2>&1; "$PY" -B "$E/failure_lines.py" "$S/out/red_v26.txt" | tail -1 ;;
  nine)     for V in v26 v27; do (cd "$S/$V" && "$PY" -B "$E/nine_edits.py") > "$S/out/nine_edits_$V.txt"; tail -1 "$S/out/nine_edits_$V.txt"; done ;;
  kill)     for V in v26 v27; do (cd "$S/$V" && "$PY" -B "$E/kill_windows.py") > "$S/out/kill_windows_$V.txt"; done; echo "kill windows done" ;;
  bad_write) for V in v26 v27; do (cd "$S/$V" && "$PY" -B "$E/one_bad_write.py") > "$S/out/one_bad_write_$V.txt" 2>/dev/null; done; echo "one bad write done" ;;
  disk)     mkdir -p "$S/tmpfs"; for V in v26 v27; do (cd "$S/$V" && unshare -m "$PY" -B "$E/full_disk.py" "$S/tmpfs") > "$S/out/full_disk_$V.txt"; done; echo "full disk done" ;;
  honest)   for V in v26 v27; do (cd "$S/$V" && "$PY" -B "$E/honest_sets.py") > "$S/out/honest_sets_$V.txt"; done
            if cmp -s "$S/out/honest_sets_v26.txt" "$S/out/honest_sets_v27.txt"; then echo "honest sets SAME v2.6 = v2.7"; else echo "honest sets DIFFER"; fi ;;
  observer) (cd "$S/v27" && "$PY" -B "$E/observer_memory.py") > "$S/out/observer_memory_v27.txt"; tail -1 "$S/out/observer_memory_v27.txt" ;;
  probes)   for F in history records keys edges summary dwell; do
              for V in v26 v27; do (cd "$S/$V" && PYTHONPATH=. "$PY" -B $CX/$F.py) > "$S/out/cx_${F}_$V.txt" 2>&1; done
              echo "codex $F: $(diff "$S/out/cx_${F}_v26.txt" "$S/out/cx_${F}_v27.txt" | grep -c '^>') line(s) differ v2.6 -> v2.7"
            done
            (cd "$S/v27" && PYTHONPATH=. "$PY" -B "$E/probe_shim.py" $CX/edges.py) > "$S/out/cx_edges_v27_writer.txt" 2>&1
            for V in v26 v27; do (cd "$S/$V" && "$PY" -B $AG/verify_coat3b0r3_v26.py) > "$S/out/agy_$V.txt" 2>&1; done
            (cd "$S/v27" && PYTHONPATH=. "$PY" -B "$E/probe_shim.py" $AG/verify_coat3b0r3_v26.py) > "$S/out/agy_v27_writer.txt" 2>&1
            echo "agy: $(diff "$S/out/agy_v26.txt" "$S/out/agy_v27.txt" | grep -c '^>') line(s) differ v2.6 -> v2.7" ;;
  light)    (cd "$S/v27" && "$PY" -B -m unittest $M) > "$S/out/light_v27.txt" 2>&1; tail -3 "$S/out/light_v27.txt" ;;
  r2)       "$PY" -B -m unittest scripts.test_coating_mpm_stage3b_r2 > "$S/out/r2_v27.txt" 2>&1; tail -3 "$S/out/r2_v27.txt" ;;   # work tree (its pins need more files)
  heavy)    (cd "$S/v27" && S3R3_SKIP_HEAVY=0 "$PY" -B -m unittest $M.TestR3WrapperBitEqual.test_39_wrapper_bit_equal_18_24_36_48c) > "$S/out/heavy_v27.txt" 2>&1; tail -3 "$S/out/heavy_v27.txt" ;;
  frozen)   bash $D/v26/evidence/scripts/frozen17_v26.sh | tee "$S/out/frozen17_v27.txt" | grep -E "^# result|addendum|registration file" ;;
  check)    "$PY" -B scripts/make_coating_stage3b0_r3_block.py --check | tee "$S/out/maker_check_v27.txt" ;;
  mutation) "$PY" -B $D/v27/mutants_v27.py --dest "$S/mut" > "$S/out/mutants_v27.jsonl" 2> "$S/out/mutants_v27.err"; tail -1 "$S/out/mutants_v27.jsonl" ;;
  *)        echo "unknown step $step"; exit 2 ;;
  esac
done
