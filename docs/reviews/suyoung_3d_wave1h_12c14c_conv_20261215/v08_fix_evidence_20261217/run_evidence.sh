#!/usr/bin/env bash
# usage: run_evidence.sh <tree> <outdir> <version text, e.g. v0.7>
set -u
set +H
TREE=$1; OUT=$2; VER=$3
B="$OUT/_b"
mkdir -p "$OUT" "$B"
E=docs/reviews/codex_w1h_v07_recheck_evidence_20261216
P=docs/reviews/codex_w1h_v06_recheck_evidence_20261216
V=docs/reviews/codex_w1h_v05_recheck_evidence_20261216
R=docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
unset W1H_HEAVY PYTHONUNBUFFERED
p=(python3 -B -W default)
cd "$TREE" || exit 9
: > "$OUT/rc.txt"
run() {  # name, command...
  local name=$1; shift
  "$@" > "$OUT/$name.stdout" 2> "$OUT/$name.stderr"
  echo "$name rc=$?" >> "$OUT/rc.txt"
}
run check "${p[@]}" scripts/suyoung_3d_wave1h.py --check-w1h
for f in api cli; do run "$f" "${p[@]}" "$P/$f.py"; done
run count "${p[@]}" "$R/v05_fix_evidence_20261216/count_boundaries.py"
run trace "${p[@]}" "$R/v05_fix_evidence_20261216/trace_gate_reads.py"
run numbers "${p[@]}" "$V/numeric_cases.py"
for f in streams binding compare; do run "$f" "${p[@]}" "$V/$f.py"; done
run verify "${p[@]}" docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py
run probe "${p[@]}" "$V/prior.py" probe
sed "s/v0\.5/$VER/g" "$V/prior.py" > "$B/current.py"
run boundary "${p[@]}" "$B/current.py" boundary
for f in fields nested pipes; do run "$f" "${p[@]}" "$E/$f.py"; done
# the walk part of nested.py runs only when the tool version is v0.7: a copy with the gate set to this version
cp "$E/fields.py" "$B/fields.py"
sed "s/WAVE1H_TOOL_VERSION==\"v0\.7\"/WAVE1H_TOOL_VERSION==\"$VER\"/" "$E/nested.py" > "$B/nested_walk.py"
run nested_walk "${p[@]}" "$B/nested_walk.py"
echo "done" >> "$OUT/rc.txt"
