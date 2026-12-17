# w1h_env_v07.sh - Wave 1H settings for tool v0.7 (sourced).  No server address, port, account or node name here.
# PY and the paths are set here, never taken from the calling shell (SELF-237: an inherited PY ran the v0.1 check).
RUN_DIR="$HOME/wave1h_run_20261215"
PY="$HOME/gpu-venv/bin/python"
W1G_OUT="$HOME/wave1g_run_20261213/out_wave1g"
CODE=code_v07/scripts
TOOL="$CODE/suyoung_3d_wave1h.py"
MANIFEST=w1h_manifest_v07.sha256
POST=post_v07
JOBS=jobs_w1h_v07.txt
RUN_ID_FILE="$POST/run_id.txt"
TOOL_VERSION=v0.7
H1=w1h_m3_mu25_v0025_14c_s101
H2=w1h_m3_mu25_v0025_14c_s202
G1=w1g_m3_mu25_v0025_12c_s101
G3=w1g_m3_mu25_v0025_12c_s202
EXPECT_PY=3.10.20
EXPECT_NUMPY=1.26.4
EXPECT_TAICHI=1.7.3
CPU_PART=cpu
CPU_QOS=cpu-60
QOS_CPU_MAX=60
CPU_PER_STEP=4
ME="$(id -un)"
# job names: this block's own (v0.7), the v0.1 launch block's (w1h_*) and the unused v0.2 block's (w1h2_*)
CPU4_NAMES="w1h7_r101,w1h7_r202,w1h7_t16_h1,w1h7_t16_h2"
EVAL_NAME="w1h7_eval"
V07_NAMES="$CPU4_NAMES,$EVAL_NAME"
V01_NAMES="w1h_h1,w1h_h2,w1h_r101,w1h_r202,w1h_t16_h1,w1h_t16_h2,w1h_eval"
V02_NAMES="w1h2_h1,w1h2_h2,w1h2_r101,w1h2_r202,w1h2_t16_h1,w1h2_t16_h2,w1h2_eval"
ALL_W1H_NAMES="$V01_NAMES,$V02_NAMES,$V07_NAMES"
SACCT_SINCE=2026-12-15T00:00:00
# The Wave 1H jobs as the 1st author's sacct showed them on 12-16 (states only, no result opened) = the seven jobs of the
# v0.1 launch block (w1h_submit.sh, 12-15 20:11 KST, jobs_w1h.txt).  Read again at the block's start (sacct by name
# since 12-15, squeue for the hold reason); any difference stops the block, except the two it expects: the running GPU
# arm ending COMPLETED 0:0, and a held job already cancelled.  HELD = PENDING with reason JobHeldUser.
EXPECT_W1H="412123|w1h_h1|COMPLETED 412124|w1h_h2|RUNNING 412125|w1h_r101|COMPLETED 412126|w1h_r202|COMPLETED 412127|w1h_t16_h1|HELD 412128|w1h_t16_h2|HELD 412129|w1h_eval|HELD"
EXPECT_IDS=" 412123 412124 412125 412126 412127 412128 412129 "
EXPECT_IDS_CSV=412123,412124,412125,412126,412127,412128,412129
V01_HELD="412127|w1h_t16_h1 412128|w1h_t16_h2 412129|w1h_eval"   # cancelled by block 3 after id / name / state checks
H1_JOB=412123      # w1h_h1 (GPU arm s101) - ended; t16 h1 waits on nothing
H2_JOB=412124      # w1h_h2 (GPU arm s202) - never cancelled or changed by this block; t16 h2 = afterok on it while queued

# Version gate (Wave 1G Stage 1 / Wave 1H launch environment).  Prints one line; rc 0 only on an exact match.
w1h_env_gate() {
  "$PY" - "$EXPECT_PY" "$EXPECT_NUMPY" "$EXPECT_TAICHI" <<'W1H_GATE_PY'
import platform
import sys
want = tuple(sys.argv[1:4])
got = [platform.python_version(), "missing", "missing"]
try:
    import numpy
    got[1] = str(numpy.__version__)
except Exception:
    pass
try:
    from importlib import metadata
    got[2] = str(metadata.version("taichi"))
except Exception:
    pass
ok = tuple(got) == want
print(("W1H_ENV_OK" if ok else "W1H_ENV_BAD") + " python=%s numpy=%s taichi=%s (want %s %s %s)" % (tuple(got) + want))
sys.exit(0 if ok else 3)
W1H_GATE_PY
}

# The 1st author's 12-16 state of the seven v0.1 jobs, read again (accounting and queue only; no result file is opened).
# One line per job (OK / STOP) and a STOP line for any other Wave 1H job since 12-15; rc 0 only when every line is OK.
w1h_expect_check() {
  local acct acct_ids q bad=0 ent id name want line got st ex reason ok extra
  acct=$(sacct -n -X -P -u "$ME" -S "$SACCT_SINCE" --name="$ALL_W1H_NAMES" -o JobID,JobName,State,ExitCode 2>&1) \
    || { echo "  STOP sacct failed"; return 1; }
  # fix1 (12-17): a held job that never became eligible is left out of a time-window sacct (-S) on the server - the
  # three held v0.1 jobs were missing although squeue listed them.  Read the seven by id as well; for HELD, take the
  # queue row when accounting still has none (the hold reason was always read from the queue).
  acct_ids=$(sacct -n -X -P -j "$EXPECT_IDS_CSV" -o JobID,JobName,State,ExitCode 2>&1) \
    || { echo "  STOP sacct -j failed"; return 1; }
  q=$(squeue -h -u "$ME" -o '%i|%j|%T|%r|%P' 2>&1) || { echo "  STOP squeue failed"; return 1; }
  for ent in $EXPECT_W1H; do
    IFS='|' read -r id name want <<< "$ent"
    line=$(printf '%s\n%s\n' "$acct" "$acct_ids" | awk -F'|' -v i="$id" '$1 == i' | tail -1)
    if [ -z "$line" ] && [ "$want" = HELD ]; then
      line=$(printf '%s\n' "$q" | awk -F'|' -v i="$id" '$1 == i {print $1 "|" $2 "|" $3 "|-"}' | tail -1)
    fi
    if [ -z "$line" ]; then echo "  STOP $id $name not found in sacct or the queue (expected $want)"; bad=1; continue; fi
    IFS='|' read -r _ got st ex <<< "$line"
    st="${st%% *}"
    reason=$(printf '%s\n' "$q" | awk -F'|' -v i="$id" '$1 == i {print $4}')
    ok=0
    if [ "$got" = "$name" ]; then
      case "$want" in
        COMPLETED) [ "$st" = COMPLETED ] && [ "$ex" = 0:0 ] && ok=1 ;;
        RUNNING) { [ "$st" = RUNNING ] || { [ "$st" = COMPLETED ] && [ "$ex" = 0:0 ]; }; } && ok=1 ;;
        HELD) { { [ "$st" = PENDING ] && [ "$reason" = JobHeldUser ]; } || [ "$st" = CANCELLED ]; } && ok=1 ;;
      esac
    fi
    if [ "$ok" = 1 ]; then echo "  OK   $id $got $st $ex${reason:+ $reason}"
    else echo "  STOP $id found '$got' $st $ex${reason:+ $reason} (expected $name $want)"; bad=1; fi
  done
  # fix1: a held or dependency-pending Wave 1H job is missing from the time-window sacct too - add the queue's rows by name.
  extra=$( { printf '%s\n' "$acct"
             printf '%s\n' "$q" | awk -F'|' -v n=",$ALL_W1H_NAMES," 'index(n, "," $2 ",") > 0 {print $1 "|" $2 "|" $3 "|-"}'; } \
    | awk -F'|' -v e="$EXPECT_IDS" 'NF >= 4 && $1 ~ /^[0-9]+$/ && index(e, " " $1 " ") == 0 {print $1 " " $2 " " $3}' | sort -u)
  if [ -n "$extra" ]; then echo "  STOP other Wave 1H job(s) since 12-15: $(printf '%s' "$extra" | tr '\n' ';')"; bad=1; fi
  return $bad
}

# The dependency of a 14c arm's t16 step, read now: "afterok:<job>" while the arm's GPU job is in the queue, "none" once
# it ended COMPLETED 0:0 with its done marker and state file, "STOP:<why>" otherwise (never afterok on an ended job).
w1h_arm_dep() {  # $1 = h1 | h2
  local tag="$1" arm jid st line
  if [ "$tag" = h1 ]; then arm="$H1"; jid="$H1_JOB"; else arm="$H2"; jid="$H2_JOB"; fi
  st=$(squeue -h -u "$ME" -o '%i|%j|%T' 2>/dev/null | awk -F'|' -v i="$jid" -v n="w1h_$tag" '$1 == i && $2 == n {print $3}')
  case "$st" in
    RUNNING|PENDING|CONFIGURING|COMPLETING) echo "afterok:$jid"; return ;;
    '') ;;
    *) echo "STOP:${arm}_gpu_job_${jid}_${st}"; return ;;
  esac
  line=$(sacct -n -X -P -j "$jid" -o JobID,JobName,State,ExitCode 2>/dev/null | awk -F'|' -v i="$jid" '$1 == i' | tail -1)
  IFS='|' read -r _ _ st ex <<< "$line"
  st="${st%% *}"
  [ "$st" = COMPLETED ] && [ "$ex" = 0:0 ] || { echo "STOP:${arm}_gpu_job_${jid}_${st:-not_in_sacct}_${ex:-}"; return; }
  [ -f "done/$arm.done" ] && [ -f "out_w1h/$arm.npz" ] || { echo "STOP:${arm}_completed_without_done_marker_or_state_file"; return; }
  echo "none"
}

# This run's id (one for the four CPU steps and the evaluation; written once by w1h_cpu_submit_v07.sh).
# Prints the id; rc 0 only when the file holds one line of the tool's run-id form.
w1h_run_id() {
  local id
  [ -f "$RUN_ID_FILE" ] || return 3
  id=$(head -n 1 "$RUN_ID_FILE")
  [ "$(wc -l < "$RUN_ID_FILE")" = 1 ] || return 3
  printf '%s\n' "$id" | grep -Eqx '[A-Za-z0-9][A-Za-z0-9._-]{2,63}' || return 3
  printf '%s\n' "$id"
}
