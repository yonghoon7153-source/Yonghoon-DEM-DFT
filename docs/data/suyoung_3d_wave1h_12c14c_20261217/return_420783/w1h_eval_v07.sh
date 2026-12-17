#!/bin/bash
# w1h_eval_v07.sh --codex-go --first-author-go - registration 8-A A-10: the evaluation (EVAL_W1H) with tool v0.7,
# only after the Codex narrow recheck GO and the 1st author's GO.  It waits (afterok) on the CPU steps still in the
# queue; a step that has left the queue must have ended with 'TASK=<task> RC=0' in its .out (marker only).  Same run id
# as the four CPU steps.  The evaluation record goes to post_v07/eval_w1h.json; this script prints the job number only.
set -u
cd "$(dirname "$0")" || exit 2
. ./w1h_env_v07.sh
[ "${1:-}" = "--codex-go" ] && [ "${2:-}" = "--first-author-go" ] || { echo "STOP: needs --codex-go --first-author-go"; exit 2; }
[ -f "$JOBS" ] || { echo "STOP: no $JOBS (the four CPU steps were not submitted)"; exit 2; }
w1h_run_id > /dev/null || { echo "STOP: no valid $RUN_ID_FILE"; exit 2; }
grep -q " $EVAL_NAME " "$JOBS" && { echo "STOP: $EVAL_NAME already submitted ($JOBS)"; exit 2; }
[ -e "$POST/eval_w1h.json" ] || [ -e "$POST/eval.utc_start" ] && { echo "STOP: an evaluation output already exists in $POST"; exit 2; }
GATE=$(w1h_env_gate 2>&1) || { echo "STOP: $GATE"; exit 2; }
sha256sum -c --quiet "$MANIFEST" > "$POST/logs/manifest_eval_submit.txt" 2>&1 || { echo "STOP: manifest (see $POST/logs/manifest_eval_submit.txt)"; exit 2; }
SAME=$(squeue -h -u "$ME" -n "$EVAL_NAME" -o '%i' 2>&1) || { echo "STOP: squeue failed"; exit 2; }
[ -z "$SAME" ] || { echo "STOP: $EVAL_NAME already in the queue"; exit 2; }
ACTIVE=$(squeue -h -u "$ME" -o '%i' 2>&1) || { echo "STOP: squeue failed"; exit 2; }
DEPS=""
for pair in r101:w1h7_r101 r202:w1h7_r202 h1:w1h7_t16_h1 h2:w1h7_t16_h2; do
  task="${pair%%:*}"; name="${pair#*:}"
  jid=$(awk -v n="$name" '$2 == n {id = $1} END {print id}' "$JOBS")
  case "$jid" in ''|*[!0-9]*) echo "STOP: no job number for $name in $JOBS"; exit 2 ;; esac
  if printf '%s\n' "$ACTIVE" | grep -qx "$jid"; then DEPS="$DEPS:$jid"; continue; fi
  grep -qx "TASK=$task RC=0 END_UTC=.*" "logs/${name}_${jid}.out" 2> /dev/null \
    || { echo "STOP: $name ($jid) left the queue without 'TASK=$task RC=0' - 1st author (registration 2-4); nothing submitted"; exit 2; }
done
DEP_ARG=""
[ -n "$DEPS" ] && DEP_ARG="--dependency=afterok$DEPS"
J_EV=$(sbatch --parsable --job-name="$EVAL_NAME" --kill-on-invalid-dep=yes --mem=64G $DEP_ARG --export=ALL,TASK=eval w1h_cpu_v07.sbatch 2> .sbatch_err) \
  || { echo "STOP: sbatch $EVAL_NAME failed: $(tail -1 .sbatch_err)"; exit 1; }
J_EV="${J_EV%%;*}"
case "$J_EV" in ''|*[!0-9]*) echo "STOP: sbatch $EVAL_NAME returned '$J_EV'"; exit 1 ;; esac
printf '%s %s %s\n' "$J_EV" "$EVAL_NAME" "$(date -u +%FT%TZ)" >> "$JOBS"
AFTER="${DEPS#:}"
[ -n "$AFTER" ] || AFTER=none
echo "W1H_V07_EVAL_SUBMITTED eval=$J_EV after=$AFTER"
echo "watch: watch -n 30 bash w1h_watch_v07.sh   (end: 'eval ended: TASK=eval RC=0' (GO or HOLD) or RC=2 (TECH))"
