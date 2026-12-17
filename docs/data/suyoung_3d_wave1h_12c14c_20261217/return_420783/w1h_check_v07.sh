#!/bin/bash
# w1h_check_v07.sh - checks before the v0.7 CPU re-run (submits nothing, cancels nothing, opens no result file).
# Writes only under post_v07/ (its own check records) and copies a missing 12c raw receipt into inputs/.
set -u
cd "$(dirname "$0")" || exit 2
. ./w1h_env_v07.sh
mkdir -p "$POST/logs"
BAD=0
ok(){ echo "  OK   $*"; }
bad(){ echo "  FAIL $*"; BAD=$((BAD + 1)); }
warn(){ echo "  WARN $*"; }
echo "== 1. Python / NumPy / Taichi = registered versions (PY set in w1h_env_v07.sh)"
if GATE=$(w1h_env_gate 2>&1); then ok "$GATE"; else bad "${GATE:-PY not executable}"; fi
echo "== 2. adopted manifest ($MANIFEST: 5 code files + 2 sealed 12c t16)"
if [ "$(grep -c . "$MANIFEST" 2> /dev/null)" = 7 ] && sha256sum -c "$MANIFEST" > "$POST/logs/manifest_check.txt" 2>&1; then
  ok "7 files match"
else
  bad "manifest (see $POST/logs/manifest_check.txt)"
fi
echo "== 3. tool self-check ($TOOL_VERSION)"
if "$PY" "$TOOL" --check-w1h > "$POST/check_w1h_login.json" 2> "$POST/logs/check_w1h_login.err" \
   && grep -q '"CHECK_W1H_OK"' "$POST/check_w1h_login.json" && grep -q "\"tool_version\": \"$TOOL_VERSION\"" "$POST/check_w1h_login.json"; then
  ok "--check-w1h ($TOOL_VERSION)"
else
  bad "--check-w1h ($POST/check_w1h_login.json)"
fi
echo "== 4. 12c reuse pins with the state files (hashes about 1.8 GB)"
for a in "$G1" "$G3"; do
  [ -f "inputs/$a.json" ] || cp -p "$W1G_OUT/$a.json" "inputs/$a.json" 2> /dev/null
  if "$PY" "$TOOL" VERIFY_REUSE --arm "$a" --receipt "inputs/$a.json" --t16 "inputs/t16_$a.json" --npz "$W1G_OUT/$a.npz" \
       --out "$POST/verify_reuse_$a.json" > /dev/null 2> "$POST/logs/verify_reuse_$a.err" \
     && grep -q '"npz_checked": true' "$POST/verify_reuse_$a.json" && grep -q '"status": "OK"' "$POST/verify_reuse_$a.json"; then
    ok "reuse $a (full check incl. .npz)"
  else
    bad "reuse $a ($POST/verify_reuse_$a.json)"
  fi
done
echo "== 5. Wave 1H jobs = the 1st author's 12-16 sacct (v0.1 launch block; states only, no result file opened)"
if EXP=$(w1h_expect_check); then echo "$EXP"; ok "the seven v0.1 jobs as expected"; else echo "$EXP"; bad "Wave 1H jobs differ from the 12-16 state (STOP lines above)"; fi
echo "== 6. the 14c arms' t16 dependencies, the held v0.1 jobs, v0.7 names"
for tag in h1 h2; do
  [ "$tag" = h1 ] && a="$H1" || a="$H2"
  d=$(w1h_arm_dep "$tag")
  case "$d" in
    afterok:*) ok "$a GPU job still in the queue - t16 $tag will wait on it ($d); this block never touches it" ;;
    none) ok "$a ended COMPLETED 0:0 with its done marker + state file - t16 $tag without dependency" ;;
    *) bad "$a ${d#STOP:} - registration 2-4 (1st author) first" ;;
  esac
done
Q=$(squeue -h -u "$ME" -o '%i|%j|%T|%r|%P' 2>&1) || { bad "squeue failed"; Q=""; }
for ent in $V01_HELD; do
  id="${ent%%|*}"; name="${ent#*|}"
  line=$(printf '%s\n' "$Q" | awk -F'|' -v i="$id" '$1 == i')
  if [ -z "$line" ]; then ok "held v0.1 job $id $name not in the queue (nothing to cancel)"; continue; fi
  IFS='|' read -r _ jn js jr jp <<< "$line"
  if [ "$jn" = "$name" ] && [ "$js" = PENDING ] && [ "$jr" = JobHeldUser ] && [ "$jp" = "$CPU_PART" ]; then
    ok "held v0.1 job $id $name PENDING JobHeldUser $jp - block 3 cancels it (after checking id, name and state again)"
  else
    bad "job $id is '$jn' $js $jr $jp (expected $name PENDING JobHeldUser $CPU_PART) - not cancelled; 1st author"
  fi
done
Q_NEW=$(squeue -h -u "$ME" -n "$V07_NAMES" -o '%i %j %T' 2>&1) || { bad "squeue failed"; Q_NEW=""; }
if [ -z "$Q_NEW" ]; then ok "no w1h7_* job in the queue"; else bad "w1h7_* job(s) already in the queue: $(echo "$Q_NEW" | tr '\n' ';')"; fi
[ -e "$JOBS" ] && bad "$JOBS exists (v0.7 steps already submitted?)"
[ -e "$RUN_ID_FILE" ] && bad "$RUN_ID_FILE exists (v0.7 steps already submitted?)"
[ -f jobs_w1h.txt ] && for ent in $EXPECT_W1H; do
  IFS='|' read -r id name _ <<< "$ent"
  awk -v i="$id" -v n="$name" '$1 == i && $2 == n {f = 1} END {exit !f}' jobs_w1h.txt || bad "jobs_w1h.txt does not list $id $name (the v0.1 launch record)"
done
[ -f jobs_w1h.txt ] || bad "no jobs_w1h.txt (the v0.1 launch record)"
echo "== 7. disk, CPU partition and quota (free places before submitting)"
FREE_KB=$(df -Pk . | awk 'NR == 2 {print $4}')
if [ "${FREE_KB:-0}" -ge 5242880 ]; then ok "free $((FREE_KB / 1048576)) GiB"; else bad "free disk < 5 GiB"; fi
if sinfo -h -p "$CPU_PART" -o '%a' 2> /dev/null | grep -qx up; then ok "partition $CPU_PART up"; else bad "partition $CPU_PART not up (or sinfo failed)"; fi
CPUS=$(sinfo -h -p "$CPU_PART" -o '%C' 2> /dev/null | head -1)
echo "  INFO $CPU_PART CPUs allocated/idle/other/total = ${CPUS:-unknown}"
C_CPU=$(squeue -h -u "$ME" -o '%q %C' 2> /dev/null | awk -v q="$CPU_QOS" '$1 == q {s += $2} END {print s + 0}')
NEED=$((4 * CPU_PER_STEP))
if [ $((C_CPU + NEED)) -le "$QOS_CPU_MAX" ]; then ok "CPU on $CPU_QOS: $C_CPU + $NEED <= $QOS_CPU_MAX"; else bad "CPU on $CPU_QOS: $C_CPU + $NEED > $QOS_CPU_MAX"; fi
echo "== summary"
if [ "$BAD" = 0 ]; then echo "W1H_V07_CHECK_OK"; else echo "W1H_V07_CHECK_FAIL $BAD"; fi
[ "$BAD" = 0 ]
