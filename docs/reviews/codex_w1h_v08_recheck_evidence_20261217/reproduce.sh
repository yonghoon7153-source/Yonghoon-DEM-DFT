#!/usr/bin/env bash
# From the review checkout. Give a new scratch directory outside the checkout.
set -eu
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
unset W1H_HEAVY PYTHONUNBUFFERED
E="$PWD/docs/reviews/codex_w1h_v08_recheck_evidence_20261217"
F="$PWD/docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v08_fix_evidence_20261217"
B=$(realpath -m "${1:?new scratch directory required}")
[ ! -e "$B" ]
case "$B/" in "$PWD/"*) exit 2;; esac
mkdir "$B"; O="$B/posix"; mkdir "$O"
p=(python3 -B -W default)
runcheck() { key="$1"; shift; "$@" > "$O/$key.stdout" 2>"$O/$key.stderr"; }
python3 "$E/stage.py" "$B" > "$O/stage.stdout"
python3 -c 'import sys,numpy;print(sys.version,numpy.__version__)' > "$O/versions.stdout"
sha256sum scripts/suyoung_3d_wave1h.py scripts/test_suyoung_3d_wave1h.py scripts/suyoung_3d_wave1g.py scripts/suyoung_3d_am_benchmark.py scripts/suyoung_3d_stage4_dev.py scripts/additives.py > "$O/pins.sha256"
for t in red hybrid reverse; do
 (cd "$B/$t"; rc=0; "${p[@]}" "$E/relative.py" > "$O/$t.stdout" 2>"$O/$t.stderr" || rc=$?
 echo "$rc" > "$O/$t.rc"; test "$rc" = 1)
done
runcheck check "${p[@]}" scripts/suyoung_3d_wave1h.py --check-w1h
runcheck heavy env W1H_HEAVY=1 "${p[@]}" scripts/test_suyoung_3d_wave1h.py
runcheck quick "${p[@]}" scripts/test_suyoung_3d_wave1h.py
runcheck frozen "${p[@]}" scripts/test_suyoung_3d_wave1g.py
for v in v07 v08; do
 bash "$F/run_evidence.sh" "$B/$v" "$O/$v" "v0.${v:2}"
 t="$v"; if [ "$v" = v07 ]; then t=hybrid; fi
 (cd "$B/$t/scripts"; runcheck "cases_$v" "${p[@]}" "$F/cases/probe_cases.py" "$B/$t")
 for s in extra budget paired; do
  (cd "$B/$t"; runcheck "${s}_$t" "${p[@]}" "$E/$s.py")
 done
done
runcheck block "${p[@]}" "$E/block.py"
python3 "$E/audit.py" "$O" > "$O/audit.stdout"
tail -1 "$O/audit.stdout"
