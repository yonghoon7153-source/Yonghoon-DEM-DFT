#!/bin/bash
# coating r3 v2.6 evidence - re-create every file of v26/evidence/ and compare it byte for byte with the committed one.
# Run from the work-tree root.  <scratch> = an empty folder OUTSIDE the repository (copies, outputs, the mutation copy).
# Heavy steps run one at a time (numeric threads 1).  Times on the build machine: probes ~1 min per copy · mutation
# ~15 min · labels ~1 min · light tests ~2 min · r2 regression ~2 min · heavy test_39 ~4 min.
#
# usage: bash docs/reviews/coating_stage3b0_r3_run_20261216/v26/evidence/scripts/run_evidence.sh <scratch> [steps]
#        steps = any of: probes probes_final mutation labels light r2 heavy frozen check   (default: all, in that order)
set -u
S="${1:?scratch folder (empty, outside the repository)}"; shift
STEPS="${*:-probes probes_final mutation labels light r2 heavy frozen check}"
D=docs/reviews/coating_stage3b0_r3_run_20261216
E=$D/v26/evidence
R=$D/v25/recheck_20261221
case "$(cd "$(dirname "$S")" 2>/dev/null && pwd)/$(basename "$S")/" in "$(pwd)/"*) echo "STOP scratch inside the repository"; exit 2;; esac
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
mkdir -p "$S/out" "$S/ev/probes"
# the copy paths of the v2.5 recheck (v25/recheck_20261221/scripts/copies_check.sh checks a copy against its commit)
PATHS="scripts docs/reviews/coating_stage3b0_c0_diag_20261215 docs/reviews/coating_stage3b0_r2_run_20261213 \
docs/reviews/coating_stage3b0_r3_run_20261216 docs/reviews/suyoung_next_registrations_20261125/driver \
docs/reviews/suyoung_floor_contact_20261123 docs/reviews/suyoung_u6a_gates_20261123 docs/reviews/suyoung_u6b_setting2_20261123 \
docs/data/coating_stage3b0_20261213 docs/data/coating_stage3b0_c0_diag_20261215 docs/data/coating_stage3b0_r2_20261214 \
docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md"
PROBES="v24rc_exc_place_probe v24rc_exc_place_probe2 v24rc_exc_place_probe3 v24rc_exc_place_probe4 v24rc_env_key_probe \
v24rc_honest_runs v24rc_honest_inf2 v24rc_cuts_any v24rc_cuts_pos v24rc_probes_items place_attacks_v25 key_attacks_v25 \
counter_attacks_v25 mem_honest_v25"
same() { if cmp -s "$1" "$2"; then echo "SAME  $2"; else echo "DIFF  $2"; fi; }

for step in $STEPS; do
  case "$step" in
  probes)
    # v2.5 = git archive 44bd559f3 (tool 4002af75c3b0c448) · v2.6 = git archive ee12d6b08 (tool cd40cfbb2a60b910)
    for pair in v25:44bd559f3 v26:ee12d6b08; do
      V=${pair%%:*}; REV=${pair#*:}
      mkdir -p "$S/rc_copies/$V" "$S/rc_tmp"
      # shellcheck disable=SC2086
      [ -e "$S/rc_copies/$V/scripts" ] || git archive "$REV" $PATHS | tar -x -C "$S/rc_copies/$V"
      for s in $PROBES; do
        RC_COPIES="$S/rc_copies" RC_TMP="$S/rc_tmp" bash $R/scripts/run_in.sh "$V" "$R/scripts/$s.py" \
          > "$S/out/${s}_$V.txt" 2> "$S/out/${s}_$V.err"
        echo "probe $s on $V rc=$?"
        short=${s#v24rc_}; short=${short%_v25}
        cp "$S/out/${s}_$V.txt" "$S/ev/probes/${short}_$V.txt"
        same "$S/ev/probes/${short}_$V.txt" "$E/probes/${short}_$V.txt"
      done
    done
    # stderr: RuntimeWarnings only; equal once the copy root is replaced
    for s in $PROBES; do
      a=$(sed "s#$S/rc_copies/v25/#<copy>/#g" "$S/out/${s}_v25.err"); b=$(sed "s#$S/rc_copies/v26/#<copy>/#g" "$S/out/${s}_v26.err")
      [ "$a" = "$b" ] && echo "stderr SAME (copy root replaced) $s" || echo "stderr DIFF $s"
    done
    python3 -B $E/scripts/cmp_probes_v25_v26.py "$S/ev" > "$S/out/probe_verdicts_v25_v26.txt"
    same "$S/out/probe_verdicts_v25_v26.txt" "$E/probe_verdicts_v25_v26.txt"
    ;;
  probes_final)
    # the same 14 probes on a copy of the final code commit b7f7b40c2: tool, runner and block = ee12d6b08; the test file,
    # whose helpers the probes import, adds 17 lines inside test_123 / test_126 there.  Each output must be byte-identical
    # to the committed probes/<probe>_v26.txt (the ee12d6b08 copy's output).
    V=v26f; mkdir -p "$S/rc_copies/$V" "$S/rc_tmp"
    # shellcheck disable=SC2086
    [ -e "$S/rc_copies/$V/scripts" ] || git archive b7f7b40c2 $PATHS | tar -x -C "$S/rc_copies/$V"
    {
      echo "# coating r3 v2.6 evidence - the 14 probes on git archive b7f7b40c2 (final code commit: tool cd40cfbb2a60b910,"
      echo "# test e69fb6dab460acca) compared byte for byte with probes/<probe>_v26.txt (git archive ee12d6b08, test 26ce0704d2cb09cc)"
      for s in $PROBES; do
        RC_COPIES="$S/rc_copies" RC_TMP="$S/rc_tmp" bash $R/scripts/run_in.sh "$V" "$R/scripts/$s.py" \
          > "$S/out/${s}_$V.txt" 2> "$S/out/${s}_$V.err"
        rc=$?
        short=${s#v24rc_}; short=${short%_v25}
        if cmp -s "$S/out/${s}_$V.txt" "$E/probes/${short}_v26.txt"; then r=SAME; else r=DIFF; fi
        echo "$r  rc=$rc  probes/${short}_v26.txt  ($(wc -l < "$S/out/${s}_$V.txt") lines)"
      done
    } > "$S/out/probes_final_copy_v26.txt"
    cat "$S/out/probes_final_copy_v26.txt"
    same "$S/out/probes_final_copy_v26.txt" "$E/probes_final_copy_v26.txt"
    ;;
  mutation)
    python3 -B $D/v26/mutants_v26.py --dest "$S/mut_dest" > "$S/out/mutants_v26.jsonl" 2> "$S/out/mutants_v26.err"
    echo "mutation rc=$? (results per mutation: $S/out/mutants_v26.jsonl; seconds differ from run to run, compare id / result / tests_failed)"
    python3 -B - "$S/out/mutants_v26.jsonl" "$E/mutants_v26.jsonl" <<'EOF'
import json, sys
def load(p):
    out = {}
    for ln in open(p, encoding="utf-8"):
        o = json.loads(ln)
        if "id" in o:
            out[o["id"]] = (o["result"], tuple(o.get("tests_failed", ())), o.get("n_fail"))
    return out
a, b = load(sys.argv[1]), load(sys.argv[2])
print("mutation results (id · result · failing tests · failing sub-tests) equal to the committed file:", a == b,
      "" if a == b else sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)))
EOF
    ;;
  labels)
    # why some v2.5-list mutant counts differ between the v25 and v26 records: label differences read from the two committed
    # jsonl files, and V08 · V16 (labels cut in a record) re-run on copies of 44bd559f3 and b7f7b40c2 with every label kept
    # (~1 min; the script stops if "$S/labels_copies" already holds files)
    python3 -B $E/scripts/mutant_labels_v25_v26.py "$(pwd)" "$S/labels_copies" > "$S/out/mutant_labels_v25_v26.body" \
      2> "$S/out/mutant_labels_v25_v26.err"
    echo "labels rc=$?"
    diff <(sed -E 's/in [0-9.]+s/in Xs/' "$S/out/mutant_labels_v25_v26.body") \
         <(grep -v '^## ' "$E/mutant_labels_v25_v26.txt" | sed -E 's/in [0-9.]+s/in Xs/') \
      && echo "SAME  $E/mutant_labels_v25_v26.txt (test times aside)" || echo "DIFF  $E/mutant_labels_v25_v26.txt"
    ;;
  light)
    ( time env S3R3_SKIP_HEAVY=1 USER=tester python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3 ) \
      > "$S/out/light_tests_v26.txt" 2>&1
    tail -6 "$S/out/light_tests_v26.txt"
    ;;
  r2)
    ( time env USER=tester python3 -B -m unittest scripts.test_coating_mpm_stage3b_r2 ) > "$S/out/r2_regression_v26.txt" 2>&1
    tail -6 "$S/out/r2_regression_v26.txt"
    ;;
  heavy)
    ( time env USER=tester python3 -B -m unittest \
        scripts.test_coating_mpm_stage3b0_r3.TestR3WrapperBitEqual.test_39_wrapper_bit_equal_18_24_36_48c ) \
      > "$S/out/heavy_test39_v26.txt" 2>&1
    tail -6 "$S/out/heavy_test39_v26.txt"
    ;;
  frozen)
    bash $E/scripts/frozen17_v26.sh > "$S/out/frozen_blob_compare_v26.txt"
    diff <(grep -v '^# HEAD' "$S/out/frozen_blob_compare_v26.txt") <(grep -v '^# HEAD' "$E/frozen_blob_compare_v26.txt") \
      && echo "SAME  frozen compare (HEAD line aside)" || echo "DIFF  frozen compare"
    ;;
  check)
    python3 -B scripts/make_coating_stage3b0_r3_block.py --check
    ;;
  *) echo "unknown step $step"; exit 2;;
  esac
done
# the runner tests start `python3 -I` children (PYTHONDONTWRITEBYTECODE is ignored there): remove their two caches
rm -rf scripts/__pycache__ docs/reviews/suyoung_next_registrations_20261125/driver/__pycache__
