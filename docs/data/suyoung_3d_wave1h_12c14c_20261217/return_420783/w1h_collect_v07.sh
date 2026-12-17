#!/bin/bash
# w1h_collect_v07.sh - after the v0.7 evaluation and every v0.7 job has left the queue: sacct record, hygiene, bundle.
# Bundled: 14c receipts, done / failed markers, the GPU-job records in post/ (env, vram, u10, check), post_v07/ (without
# stdout / stderr captures), GPU and w1h7 job .out files, sealed 12c t16 inputs, the v0.7 scripts, job lists.
# Not bundled: earlier CPU outputs (post/ t16 / eval files, post_v02 ... post_v06), state .npz, producer logs, 12c raw receipts.
set -u
cd "$(dirname "$0")" || exit 2
. ./w1h_env_v07.sh
shopt -s nullglob
GATE=$(w1h_env_gate 2>&1) || { echo "STOP: $GATE"; exit 2; }
[ -f "$JOBS" ] || { echo "STOP: no $JOBS"; exit 2; }
grep -q " $EVAL_NAME " "$JOBS" || { echo "STOP: $EVAL_NAME not submitted yet (collect after the evaluation)"; exit 2; }
ACTIVE=$(squeue -h -u "$ME" -n "$V07_NAMES,$V01_NAMES,$V02_NAMES" -o '%i' 2>&1) || { echo "STOP: squeue failed"; exit 2; }
[ -z "$ACTIVE" ] || { echo "STOP: Wave 1H job(s) still in the queue"; exit 2; }
IDS=$(awk '{print $1}' "$JOBS" | paste -sd, -)
sacct -j "$IDS" -P --format=JobID,JobName%28,Partition,State,ExitCode,Submit,Start,End,Elapsed,MaxRSS,ReqMem,AllocTRES%60 > "$POST/sacct_w1h_v07.txt" || { echo "STOP: sacct failed"; exit 2; }
R=return_w1h_v07
rm -rf "$R"
mkdir -p "$R/out_w1h" "$R/done" "$R/failed" "$R/post" "$R/$POST/logs" "$R/logs" "$R/inputs"
for f in out_w1h/*.json; do cp -p "$f" "$R/out_w1h/"; done
for f in done/*.done; do cp -p "$f" "$R/done/"; done
cp -pr failed/. "$R/failed/" 2> /dev/null
for f in post/env_*.json post/vram_*.json post/u10_*.json post/check_*.json; do cp -p "$f" "$R/post/"; done
for f in "$POST"/*; do [ -f "$f" ] && cp -p "$f" "$R/$POST/"; done
for f in "$POST"/logs/env_gate_*.txt "$POST"/logs/manifest_*.txt; do cp -p "$f" "$R/$POST/logs/"; done
for f in logs/w1h_h1_*.out logs/w1h_h2_*.out logs/w1h2_h1_*.out logs/w1h2_h2_*.out logs/w1h7_*.out; do cp -p "$f" "$R/logs/"; done
for f in inputs/t16_*.json; do cp -p "$f" "$R/inputs/"; done
for f in w1h_env_v07.sh w1h_check_v07.sh w1h_cpu_v07.sbatch w1h_cpu_submit_v07.sh w1h_eval_v07.sh w1h_watch_v07.sh \
         w1h_collect_v07.sh "$MANIFEST" "$JOBS" jobs_w1h.txt; do
  [ -f "$f" ] && cp -p "$f" "$R/"
done
"$PY" "$TOOL" HYGIENE_CHECK --root "$R" > hygiene_w1h_v07.json 2> logs/hygiene_w1h_v07.err
HRC=$?
PATW=()
U=$(id -un 2> /dev/null); [ -n "$U" ] && PATW+=(-e "$U")
H=$(hostname -s 2> /dev/null); [ -n "$H" ] && PATW+=(-e "$H")
DATA=("$R/out_w1h" "$R/done" "$R/failed" "$R/post" "$R/$POST" "$R/logs" "$R/inputs" "$R/$JOBS")
HITS=$( { grep -rlF -e "$HOME" "$R"; [ "${#PATW[@]}" -gt 0 ] && grep -rlwF "${PATW[@]}" "${DATA[@]}"; grep -rlE '(GPU|MIG)-[0-9A-Fa-f]{8}' "${DATA[@]}"; } 2> /dev/null | sort -u)
if [ "$HRC" != 0 ] || [ -n "$HITS" ]; then
  echo "STOP: hygiene (tool scan rc=$HRC incl. .out bodies and raw GPU UUIDs; literal home / account / host hits below) - not bundled"
  [ -n "$HITS" ] && echo "$HITS"
  exit 2
fi
cp -p hygiene_w1h_v07.json "$R/$POST/"
( cd "$R" && find . -type f ! -name SHA256SUMS.txt | LC_ALL=C sort | xargs sha256sum > SHA256SUMS.txt )
tar czf w1h_return_v07.tgz "$R"
echo "W1H_V07_COLLECT_OK $(stat -c '%s' w1h_return_v07.tgz) bytes sha256 $(sha256sum w1h_return_v07.tgz | cut -d' ' -f1)"
