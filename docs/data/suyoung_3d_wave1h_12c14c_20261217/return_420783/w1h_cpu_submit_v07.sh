#!/bin/bash
# w1h_cpu_submit_v07.sh --first-author-go - registration 8-A A-10 (A-7: the CPU steps run again with the new tool):
# the four CPU steps with tool v0.7 alone (no evaluation) into post_v07/: r101, r202, t16 h1, t16 h2.
#  1. the Wave 1H jobs are read again (sacct by name since 12-15, the queue's hold reason) and must be the 1st author's
#     12-16 state (the seven v0.1 launch-block jobs) - else stop: nothing cancelled, nothing submitted
#  2. the read-only check (w1h_check_v07.sh)
#  3. the three held v0.1 jobs (412127 w1h_t16_h1, 412128 w1h_t16_h2, 412129 w1h_eval) are cancelled - each one only
#     after its id, name, state (PENDING), hold reason (JobHeldUser) and partition are read again; the GPU arm 412124 and
#     every other job are never touched
#  4. r101 / r202 without dependency; t16 h1 / h2 = afterok on the arm's GPU job while it is in the queue, no dependency
#     once it ended COMPLETED 0:0 with its done marker (never afterok on an ended job); one run id for the four steps and
#     the later evaluation.  Earlier outputs (post/ r101 / r202 of v0.1) are neither read, moved nor deleted.
set -u
cd "$(dirname "$0")" || exit 2
. ./w1h_env_v07.sh
[ "${1:-}" = "--first-author-go" ] || { echo "STOP: needs --first-author-go"; exit 2; }
[ -e "$JOBS" ] && { echo "STOP: $JOBS exists (v0.7 steps already submitted?)"; exit 2; }
[ -e "$RUN_ID_FILE" ] && { echo "STOP: $RUN_ID_FILE exists (v0.7 steps already submitted?)"; exit 2; }
echo "== Wave 1H jobs now (sacct by name since 12-15 + the queue's hold reason; states only, no result file opened)"
EXP=$(w1h_expect_check); RCX=$?
echo "$EXP"
[ "$RCX" = 0 ] || { echo "STOP: the Wave 1H jobs differ from the 1st author's 12-16 state - nothing cancelled, nothing submitted"; exit 2; }
SAME=$(squeue -h -u "$ME" -n "$V07_NAMES" -o '%i %j' 2>&1) || { echo "STOP: squeue failed"; exit 2; }
[ -z "$SAME" ] || { echo "STOP: w1h7_* job(s) already in the queue:"; echo "$SAME"; exit 2; }
bash ./w1h_check_v07.sh || { echo "STOP: check failed - nothing cancelled, nothing submitted"; exit 2; }
for tag in h1 h2; do
  d=$(w1h_arm_dep "$tag")
  case "$d" in STOP:*) echo "STOP: ${d#STOP:} - registration 2-4 (1st author); nothing cancelled, nothing submitted"; exit 2 ;; esac
done
Q=$(squeue -h -u "$ME" -o '%i|%j|%T|%r|%P' 2>&1) || { echo "STOP: squeue failed - nothing cancelled, nothing submitted"; exit 2; }
CANCEL=""
for ent in $V01_HELD; do
  id="${ent%%|*}"; name="${ent#*|}"
  line=$(printf '%s\n' "$Q" | awk -F'|' -v i="$id" '$1 == i')
  if [ -z "$line" ]; then echo "  held v0.1 job $id $name: not in the queue (nothing to cancel)"; continue; fi
  IFS='|' read -r _ jn js jr jp <<< "$line"
  if [ "$jn" = "$name" ] && [ "$js" = PENDING ] && [ "$jr" = JobHeldUser ] && [ "$jp" = "$CPU_PART" ]; then
    CANCEL="$CANCEL $id"
  else
    echo "STOP: job $id is '$jn' $js $jr $jp (expected $name PENDING JobHeldUser $CPU_PART) - nothing cancelled, nothing submitted"; exit 2
  fi
done
if [ -n "$CANCEL" ]; then
  case " $CANCEL " in *" $H1_JOB "*|*" $H2_JOB "*) echo "STOP: a GPU arm in the cancel list - nothing cancelled"; exit 2 ;; esac
  scancel $CANCEL || { echo "STOP: scancel failed (nothing submitted)"; exit 2; }
  sleep 3
  LEFT=$(squeue -h -u "$ME" -o '%i|%T' 2>/dev/null | awk -F'|' -v c=" $CANCEL " 'index(c, " " $1 " ") > 0 && $2 != "CANCELLED" {print $1}')
  [ -z "$LEFT" ] || { echo "STOP: still in the queue after scancel: $LEFT (nothing submitted)"; exit 2; }
  mkdir -p "$POST"
  printf '%s cancelled held v0.1 jobs:%s\n' "$(date -u +%FT%TZ)" "$CANCEL" >> "$POST/cancelled_v01_held.txt"
  echo "  cancelled the held v0.1 jobs:$CANCEL"
fi
D1=$(w1h_arm_dep h1)          # read again just before the submission: never afterok on a job that has ended
D2=$(w1h_arm_dep h2)
for d in "$D1" "$D2"; do case "$d" in STOP:*) echo "STOP: ${d#STOP:} - registration 2-4 (1st author); no CPU step submitted"; exit 2 ;; esac; done
RUN_ID="w1h7_$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$POST/logs"
printf '%s\n' "$RUN_ID" > "$RUN_ID_FILE"
w1h_run_id > /dev/null || { echo "STOP: run id file not readable back"; exit 2; }
sub(){
  local name="$1"; shift
  local jid
  jid=$(sbatch --parsable --job-name="$name" --kill-on-invalid-dep=yes "$@" 2> .sbatch_err) || { echo "STOP: sbatch $name failed: $(tail -1 .sbatch_err)" >&2; return 1; }
  jid="${jid%%;*}"
  case "$jid" in ''|*[!0-9]*) echo "STOP: sbatch $name returned '$jid'" >&2; return 1 ;; esac
  printf '%s %s %s\n' "$jid" "$name" "$(date -u +%FT%TZ)" >> "$JOBS"
  echo "$jid"
}
partial(){ echo "STOP: partial submission - submitted so far ($JOBS):"; cat "$JOBS" 2> /dev/null; echo "cancel them with: scancel \$(awk '{print \$1}' $JOBS)"; exit 1; }
dep_args(){ case "$1" in afterok:*) echo "--dependency=$1" ;; *) echo "" ;; esac; }
J_R1=$(sub w1h7_r101 --mem=64G --export=ALL,TASK=r101 w1h_cpu_v07.sbatch) || partial
J_R2=$(sub w1h7_r202 --mem=64G --export=ALL,TASK=r202 w1h_cpu_v07.sbatch) || partial
J_T1=$(sub w1h7_t16_h1 --mem=96G $(dep_args "$D1") --export=ALL,TASK=h1 w1h_cpu_v07.sbatch) || partial
J_T2=$(sub w1h7_t16_h2 --mem=96G $(dep_args "$D2") --export=ALL,TASK=h2 w1h_cpu_v07.sbatch) || partial
echo "W1H_V07_CPU_SUBMITTED r101=$J_R1 r202=$J_R2 t16_h1=$J_T1(${D1}) t16_h2=$J_T2(${D2}) run_id=$RUN_ID"
echo "watch: watch -n 30 bash w1h_watch_v07.sh"
echo "evaluation: not submitted (after Codex GO and 1st-author GO: w1h_v07_block_4_eval_after_go.txt)"
