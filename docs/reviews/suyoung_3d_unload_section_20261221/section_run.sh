#!/bin/bash
# section_run.sh — Suyoung 3D unload-section CPU section runner (development data only, grid not converged)
#   One CPU job, run once: the section tool scripts/suyoung_3d_unload_section.py with --no-render on the state file
#   of the finished GPU job (receipt + state already in out_ulsec/).  It writes 4 small results in ulsec_section/:
#   summary.json, section_data.npz, void_fraction_z.csv, caption.txt (figures are drawn later on a PC with
#   --render-from).  Not a physics verdict.  The state npz stays on the server.
#   Usage (the run folder RUN_DIR is always the folder of this script):
#     bash section_run.sh unpack                              # section_code.tgz -> RUN_DIR/code/scripts (tool only)
#     bash section_run.sh check                               # preflight only, never submits
#     bash section_run.sh start --confirm-first-author-go     # one sbatch, never resubmits
#     bash section_run.sh status                              # queue + accounting + end-criteria snapshot
#     bash section_run.sh watch                               # watch -n 30 bash section_run.sh status
#     bash section_run.sh endcheck [--files-only]             # end criteria (written before launch)
#     bash section_run.sh collect                             # return tarball (neutral owner, SHA256SUMS)
#     bash section_run.sh stop --confirm-first-author-stop    # cancels our own recorded job id only
#   Fixed job shape: partition cpu, QoS cpu-60, 1 node, 1 task, 2 CPUs, 8G, 1 h, no GPU, no dependency.
#   SELF-237: the interpreter path is fixed below; a shell-exported interpreter variable is never read, and its
#     versions (python 3.10.x, numpy 1.26.4) are gated in check, in the CPU job, in endcheck and in collect.
#   SELF-247: time checks only with sacct -j <our job id> (never a time-window query).
#   No automatic resubmission on any outcome (sbatch --no-requeue, start refuses after a submission).
set -u

# The run folder is this script's own folder.  A RUN_DIR variable left by another paste block is never read.
RUN_DIR="$(cd "$(dirname "$0")" && pwd)"
CODE_ROOT="$RUN_DIR/code"
SRC_REL="out_ulsec"
OUT_REL="ulsec_section"
JOB_REL="section_job"
GPU_PY="$HOME/gpu-venv/bin/python"
EXP_NUMPY="1.26.4"
SLURM_PARTITION="cpu"
SLURM_QOS="cpu-60"
QOS_CPU_MAX=60
CPUS_PER_TASK=2
MEM_LIMIT="8G"
TIME_LIMIT="01:00:00"
ARM="ulsec_m3_mu25_v0025_8c_s101"
LABEL="DEVELOPMENT_DATA_ONLY / ULSEC_M3_8C_UNLOAD_SECTION_CPU_NO_RENDER_GRID_UNCONVERGED"
JOBNAME="ulsec_sec"
JOBID_FILE="$RUN_DIR/section_jobid.txt"
SB_NAME="section_job.sbatch"
STAMP="$RUN_DIR/.section_run.md5"
TGZ_NAME="section_code.tgz"
TOOL_REL="code/scripts/suyoung_3d_unload_section.py"
# Input pins = the finished GPU job (receipt + state in out_ulsec/; the state npz stays on the server).
RECEIPT_SHA256="cc95c9ea2161635197a40138e5ff63f7a1b7f033d2e31aeaf5db69732ade60df"
STATE_BYTES="267066228"
STATE_SHA256="546de3e90c48b55d14f7f7aff3b34e921b7e4e5a974be9c747e6e2bb67005b57"
EXPECT_CELLS="8"
# Code bundle pin: section_code.tgz holds the section tool only (built byte-reproducibly by the maker).
SECTION_TGZ_SHA256="6ee39696b08c0eef32e50b934ee8aad85248cd4f2041b6e6983040a7aa9a34ee"
PROBE='import sys, numpy; print("ULSEC_SECTION_VERSION_PROBE %d.%d.%d %s" % (sys.version_info[0], sys.version_info[1], sys.version_info[2], numpy.__version__))'
BAD=0

ok(){ echo "  OK $*"; }
bad(){ echo "  FAIL $*"; BAD=$((BAD + 1)); }

# Code pins: the section tool + the 4 files already in the run folder (3 locked producer files = Wave 1G pin
# table, + the collect hygiene tool; the same pins as ulsec_run.sh).
code_manifest(){
  cat <<'SECTION_PINS_EOF'
76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de  code/scripts/suyoung_3d_am_benchmark.py
3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22  code/scripts/suyoung_3d_stage4_dev.py
e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a  code/scripts/additives.py
2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a  code/scripts/suyoung_3d_wave1g.py
f6aee854af120f2682b078864d513067d867d6b121984c2186d53d21408bd348  code/scripts/suyoung_3d_unload_section.py
SECTION_PINS_EOF
}

producer_manifest(){
  code_manifest | grep -v ' code/scripts/suyoung_3d_unload_section\.py$'
}

tool_pin(){
  code_manifest | grep ' code/scripts/suyoung_3d_unload_section\.py$' | cut -c1-64
}

code_names(){
  code_manifest | while read -r _sha p; do printf '%s\n' "${p#code/}"; done
}

file_sha(){
  sha256sum "$1" 2> /dev/null | cut -c1-64
}

file_bytes(){
  wc -c 2> /dev/null < "$1" | tr -d ' '
}

probe_versions(){
  PV=""; NV=""
  if [ -x "$GPU_PY" ]; then :; else return 2; fi
  local TAG
  read -r TAG PV NV <<< "$("$GPU_PY" -B -c "$PROBE" 2> /dev/null | grep '^ULSEC_SECTION_VERSION_PROBE ' | tail -1)"
  case "${PV:-}" in 3.10.*) ;; *) return 1 ;; esac
  if [ "${NV:-}" = "$EXP_NUMPY" ]; then return 0; fi
  return 1
}

chk_interpreter(){
  probe_versions
  case "$?" in
    0) ok "fixed interpreter \$HOME/gpu-venv/bin/python: python $PV numpy $NV (SELF-237)" ;;
    2) bad "fixed interpreter \$HOME/gpu-venv/bin/python missing or not executable (SELF-237)" ;;
    *) bad "interpreter versions differ: python ${PV:-none} (want 3.10.x) numpy ${NV:-none} (want $EXP_NUMPY)" ;;
  esac
}

gate_interpreter(){
  probe_versions
  case "$?" in
    0) return 0 ;;
    2) echo "STOP fixed interpreter \$HOME/gpu-venv/bin/python missing or not executable (SELF-237)" ;;
    *) echo "STOP interpreter versions differ: python ${PV:-none} numpy ${NV:-none} (want 3.10.x $EXP_NUMPY)" ;;
  esac
  return 1
}

runner_md5(){
  "$GPU_PY" -B -c 'import hashlib, sys
print(hashlib.md5(open(sys.argv[1], "rb").read(), usedforsecurity=False).hexdigest())' "$RUN_DIR/section_run.sh" 2> /dev/null
}

chk_stamp(){
  local WANT GOT
  if [ -f "$STAMP" ]; then :; else
    bad "pasted block md5 stamp (.section_run.md5) missing — paste section_block.txt (its md5 gate writes the stamp)"
    return
  fi
  WANT=$(head -n 1 "$STAMP" | tr -d ' ')
  case "$WANT" in
    ''|*[^0-9a-f]*) bad "pasted block md5 stamp unreadable — paste section_block.txt again"; return ;;
  esac
  GOT=$(runner_md5)
  if [ "${#WANT}" = 32 ] && [ "$GOT" = "$WANT" ]; then
    ok "runner md5 $GOT = md5 checked by the pasted block"
  else
    bad "runner md5 differs from the pasted block md5 (edited after pasting?) — paste section_block.txt again"
  fi
}

chk_code(){
  local f missing=0 CHK CRC
  for f in $(code_names); do
    if [ -f "$CODE_ROOT/$f" ]; then
      if [ -L "$CODE_ROOT/$f" ]; then missing=$((missing + 1)); fi
    else
      missing=$((missing + 1))
    fi
  done
  if [ "$missing" = 0 ]; then
    ok "code files present (5, regular files)"
  else
    bad "code files missing or not regular ($missing of 5) — run: bash section_run.sh unpack"
    return
  fi
  CHK=$(cd "$RUN_DIR" && code_manifest | sha256sum -c - 2>&1)
  CRC=$?
  if [ "$CRC" = 0 ]; then
    ok "code pins 5/5 (section tool + 3 locked producer files = Wave 1G pin table + hygiene tool)"
  else
    printf '%s\n' "$CHK" | grep 'FAILED' | sed 's/^/    /'
    bad "code pins differ"
  fi
}

chk_inputs(){
  local RP="$RUN_DIR/$SRC_REL/$ARM.json" SP="$RUN_DIR/$SRC_REL/${ARM}_state.npz" GOT N
  if [ -f "$RP" ]; then
    GOT=$(file_sha "$RP")
    if [ "$GOT" = "$RECEIPT_SHA256" ]; then
      ok "receipt sha256 = pin ($SRC_REL/$ARM.json)"
    else
      bad "receipt sha256 differs from the pin ($SRC_REL/$ARM.json)"
    fi
  else
    bad "receipt missing ($SRC_REL/$ARM.json)"
  fi
  if [ -f "$SP" ]; then
    N=$(file_bytes "$SP")
    if [ "$N" = "$STATE_BYTES" ]; then
      ok "state bytes = pin ($STATE_BYTES)"
    else
      bad "state bytes ${N:-unknown} differ from the pin $STATE_BYTES"
    fi
    GOT=$(file_sha "$SP")
    if [ "$GOT" = "$STATE_SHA256" ]; then
      ok "state sha256 = pin ($SRC_REL/${ARM}_state.npz)"
    else
      bad "state sha256 differs from the pin ($SRC_REL/${ARM}_state.npz)"
    fi
  else
    bad "state npz missing ($SRC_REL/${ARM}_state.npz)"
  fi
}

chk_fresh(){
  local p n=0
  for p in "$OUT_REL" "$JOB_REL" "section_jobid.txt"; do
    if [ -e "$RUN_DIR/$p" ] || [ -L "$RUN_DIR/$p" ]; then
      bad "$p already exists — this job runs once (no resubmission; a new run needs a first-author decision)"
      n=$((n + 1))
    fi
  done
  if [ "$n" = 0 ]; then ok "output folder $OUT_REL, records $JOB_REL and job id file absent"; fi
}

chk_partition(){
  local SOUT SRC POUT PRC
  SOUT=$(sinfo -h -p "$SLURM_PARTITION" -o '%P|%a|%l|%D|%t|%C' 2> /dev/null)
  SRC=$?
  if [ "$SRC" = 0 ] && [ -n "$SOUT" ]; then :; else
    bad "partition query failed (rc=$SRC) — not reading it as free"
    return
  fi
  POUT=$("$GPU_PY" -B - "$SOUT" "$CPUS_PER_TASK" <<'SECTION_SINFO_PY'
import sys
lines = [ln.strip() for ln in sys.argv[1].splitlines() if ln.strip()]
need = int(sys.argv[2])
if not lines:
    print("EMPTY")
    sys.exit(1)
up = False
idle = 0
total = 0
for ln in lines:
    parts = ln.split("|")
    if len(parts) < 6:
        print("MALFORMED_SINFO")
        sys.exit(1)
    cpus = parts[5].strip().split("/")
    if (not (len(cpus) == 4)) or not all(c.isascii() and c.isdigit() for c in cpus):
        print("MALFORMED_CPUS")
        sys.exit(1)
    total += int(cpus[3])
    if parts[1].strip().lower() == "up":
        up = True
        idle += int(cpus[1])
if not up:
    print("PARTITION_DOWN")
    sys.exit(1)
if idle < need:
    print("IDLE_CPUS %d < %d" % (idle, need))
    sys.exit(1)
print("idle CPUs %d of %d" % (idle, total))
SECTION_SINFO_PY
)
  PRC=$?
  if [ "$PRC" = 0 ]; then
    ok "partition $SLURM_PARTITION up, $POUT (this job needs $CPUS_PER_TASK)"
  else
    bad "partition $SLURM_PARTITION not usable: $POUT"
  fi
}

chk_same_name(){
  local DUP DRC
  DUP=$(squeue -h -u "${USER:-user}" -n "$JOBNAME" -o '%i' 2> /dev/null)
  DRC=$?
  if [ "$DRC" = 0 ]; then
    if [ -z "$DUP" ]; then
      ok "no job named $JOBNAME in the queue"
    else
      bad "a job named $JOBNAME is already in the queue"
    fi
  else
    bad "queue query failed (rc=$DRC) — not reading it as empty"
  fi
}

chk_quota(){
  local Q QRC POUT PRC
  Q=$(squeue -h -u "${USER:-user}" -o '%q %C' 2> /dev/null)
  QRC=$?
  if [ "$QRC" = 0 ]; then :; else
    bad "account queue query failed (rc=$QRC)"
    return
  fi
  POUT=$("$GPU_PY" -B - "$Q" "$SLURM_QOS" "$CPUS_PER_TASK" "$QOS_CPU_MAX" <<'SECTION_QUOTA_PY'
import sys
raw, qos = sys.argv[1], sys.argv[2]
req_c, max_c = int(sys.argv[3]), int(sys.argv[4])
used_c = 0
all_c = 0
for ln in raw.splitlines():
    s = ln.strip()
    if not s:
        continue
    parts = s.split()
    if (not (len(parts) == 2)) or not (parts[1].isascii() and parts[1].isdigit()):
        print("MALFORMED_SQUEUE_LINE")
        sys.exit(1)
    all_c += int(parts[1])
    if parts[0] == qos:
        used_c += int(parts[1])
if used_c + req_c > max_c:
    print("CPU_QUOTA_EXCEEDED qos %s used=%d req=%d max=%d" % (qos, used_c, req_c, max_c))
    sys.exit(1)
print("qos %s cpu=%d+%d/%d; all queued jobs of this account %d CPUs" % (qos, used_c, req_c, max_c, all_c))
SECTION_QUOTA_PY
)
  PRC=$?
  if [ "$PRC" = 0 ]; then
    ok "account CPU in QoS $SLURM_QOS + this job <= $QOS_CPU_MAX ($POUT)"
  else
    bad "account quota: $POUT"
  fi
}

do_check(){
  BAD=0
  echo "=== section preflight (job $JOBNAME: partition $SLURM_PARTITION, qos $SLURM_QOS, 1 node, 1 task, cpus $CPUS_PER_TASK, mem $MEM_LIMIT, time $TIME_LIMIT, no GPU) ==="
  chk_interpreter
  chk_stamp
  chk_code
  chk_inputs
  chk_fresh
  if [ "$BAD" = 0 ]; then
    chk_partition
    chk_same_name
    chk_quota
  fi
  if [ "$BAD" = 0 ]; then
    echo "CHECK_OK cpus=$CPUS_PER_TASK mem=$MEM_LIMIT time=$TIME_LIMIT job=$JOBNAME (not submitted; start needs --confirm-first-author-go)"
    return 0
  fi
  echo "CHECK_STOP failures=$BAD"
  return 1
}

do_unpack(){
  local T="" SRC="" PCHK PRC TMPD
  PCHK=$(cd "$RUN_DIR" && producer_manifest | sha256sum -c - 2>&1)
  PRC=$?
  if [ "$PRC" = 0 ]; then :; else
    printf '%s\n' "$PCHK" | grep 'FAILED' | sed 's/^/    /'
    echo "UNPACK_STOP the 4 files in code/scripts differ from the pins or are missing — nothing extracted"
    return 2
  fi
  if [ -f "$RUN_DIR/$TGZ_NAME" ]; then
    T="$RUN_DIR/$TGZ_NAME"; SRC="run folder"
  elif [ -f "$PWD/$TGZ_NAME" ]; then
    T="$PWD/$TGZ_NAME"; SRC="current folder"
  fi
  if [ -z "$T" ]; then
    if [ -f "$RUN_DIR/$TOOL_REL" ] && [ "$(file_sha "$RUN_DIR/$TOOL_REL")" = "$(tool_pin)" ]; then
      echo "UNPACK_OK files=1 source=already present (tool sha256 = pin; producers 4/4)"
      return 0
    fi
    echo "UNPACK_STOP $TGZ_NAME not found in the run folder or the current folder — upload it first"
    return 2
  fi
  if [ "$(file_sha "$T")" = "$SECTION_TGZ_SHA256" ]; then :; else
    echo "UNPACK_STOP $TGZ_NAME sha256 differs from the pin ($SRC) — nothing extracted"
    return 2
  fi
  if [ -e "$RUN_DIR/$TOOL_REL" ] || [ -L "$RUN_DIR/$TOOL_REL" ]; then
    if [ -f "$RUN_DIR/$TOOL_REL" ] && [ "$(file_sha "$RUN_DIR/$TOOL_REL")" = "$(tool_pin)" ]; then
      echo "UNPACK_OK files=1 source=already present (tool sha256 = pin; bundle sha256 = pin; producers 4/4)"
      return 0
    fi
    echo "UNPACK_STOP $TOOL_REL already exists with another sha256 — not overwritten"
    return 2
  fi
  TMPD="$CODE_ROOT/.unpack_section_$$"
  rm -rf "$TMPD"
  if mkdir -p "$TMPD"; then :; else
    echo "UNPACK_STOP cannot create a temp folder under code/"
    return 2
  fi
  if tar -xzf "$T" -C "$TMPD" --no-same-owner --no-same-permissions scripts/suyoung_3d_unload_section.py 2> /dev/null \
     && [ -f "$TMPD/scripts/suyoung_3d_unload_section.py" ] \
     && [ "$(file_sha "$TMPD/scripts/suyoung_3d_unload_section.py")" = "$(tool_pin)" ]; then
    mv -f "$TMPD/scripts/suyoung_3d_unload_section.py" "$RUN_DIR/$TOOL_REL"
    rm -rf "$TMPD"
    echo "UNPACK_OK files=1 source=$SRC (bundle sha256 = pin, tool sha256 = pin, producers 4/4; check verifies again)"
    return 0
  fi
  rm -rf "$TMPD"
  echo "UNPACK_STOP could not extract the section tool with the pinned sha256 from $TGZ_NAME ($SRC)"
  return 2
}

job_body(){
  cat <<'SECTION_JOB_BODY_EOF'
set -u
RUN_DIR="${SLURM_SUBMIT_DIR:-$PWD}"
cd "$RUN_DIR" || { echo "GATE_FAIL cannot enter the submit folder"; exit 3; }
GPU_PY="$HOME/gpu-venv/bin/python"
TOOL="code/scripts/suyoung_3d_unload_section.py"
RECEIPT_REL="$SRC_REL/$ARM.json"
STATE_REL="$SRC_REL/${ARM}_state.npz"
JLOG="$JOB_REL/section_job.log"
TLOG="$JOB_REL/tool.log"
DONE_P="$JOB_REL/done.txt"
FAIL_P="$JOB_REL/failed.txt"
JID="${SLURM_JOB_ID:-nojob}"

# never rerun over existing outputs (no automatic resubmission or rerun on any outcome)
for p in "$OUT_REL" "$DONE_P" "$FAIL_P" "$TLOG" "$JLOG"; do
  if [ -e "$p" ]; then
    echo "STOP_NO_RERUN outputs already exist ($p) — this job never reruns or resubmits"
    exit 4
  fi
done
mkdir -p "$JOB_REL" logs
say(){ printf '[%s] %s\n' "$(date -u '+%FT%TZ')" "$*" | tee -a "$JLOG"; }
gate_fail(){
  say "GATE_FAIL $*"
  printf 'reason=GATE_FAIL %s\nslurm_job_id=%s\n' "$*" "$JID" > "$FAIL_P.tmp" && mv -f "$FAIL_P.tmp" "$FAIL_P"
  say "end check (files only; written before launch)"
  bash "$RUN_DIR/section_run.sh" endcheck --files-only 2>&1 | tee -a "$JLOG"
  say "=== SECTION END job=$JID END_CLASS=TECH_ERROR (in-job gate; the tool did not run) — no automatic resubmission ==="
  exit 3
}
say "=== SECTION START job=$JID arm=$ARM tool --no-render expect-cells $EXPECT_CELLS (development data, grid not converged) ==="

# G1 code pins 5/5 (section tool + 3 locked producer files + hygiene tool)
job_manifest > "$JOB_REL/code_manifest.sha256"
if sha256sum -c "$JOB_REL/code_manifest.sha256" > "$JOB_REL/code_check.txt" 2>&1; then
  say "G1 code pins 5/5 OK"
else
  gate_fail "code pins differ (see $JOB_REL/code_check.txt)"
fi

# G2 fixed interpreter + versions on this node (SELF-237: shell interpreter variables are never read)
set +u
if [ -f "$HOME/gpu-venv/bin/activate" ]; then . "$HOME/gpu-venv/bin/activate"; VENV_ACT=1; else VENV_ACT=0; fi
set -u
if [ -x "$GPU_PY" ]; then :; else gate_fail "fixed interpreter \$HOME/gpu-venv/bin/python missing on this node (SELF-237)"; fi
read -r _TAG PYV NPV <<< "$("$GPU_PY" -B -c "$PROBE" 2> /dev/null | grep '^ULSEC_SECTION_VERSION_PROBE ' | tail -1)"
case "${PYV:-}" in 3.10.*) ;; *) gate_fail "python version differs (${PYV:-none}, want 3.10.x)" ;; esac
[ "${NPV:-}" = "$EXP_NUMPY" ] || gate_fail "numpy version differs (${NPV:-none}, want $EXP_NUMPY)"
say "G2 interpreter fixed: python $PYV numpy $NPV (venv activate $VENV_ACT)"

# G3 inputs = pins (receipt sha256, state bytes + sha256)
RSHA=$(sha256sum "$RECEIPT_REL" 2> /dev/null | cut -c1-64)
SBYTES=$(wc -c 2> /dev/null < "$STATE_REL" | tr -d ' ')
SSHA=$(sha256sum "$STATE_REL" 2> /dev/null | cut -c1-64)
printf 'receipt=%s\nreceipt_sha256=%s\nreceipt_pin=%s\nstate=%s\nstate_bytes=%s\nstate_bytes_pin=%s\nstate_sha256=%s\nstate_pin=%s\n' \
  "$RECEIPT_REL" "${RSHA:-missing}" "$RECEIPT_SHA256" "$STATE_REL" "${SBYTES:-missing}" "$STATE_BYTES" \
  "${SSHA:-missing}" "$STATE_SHA256" > "$JOB_REL/input_check.txt"
[ "${RSHA:-}" = "$RECEIPT_SHA256" ] || gate_fail "receipt sha256 differs from the pin (see $JOB_REL/input_check.txt)"
[ "${SBYTES:-}" = "$STATE_BYTES" ] || gate_fail "state bytes differ from the pin (see $JOB_REL/input_check.txt)"
[ "${SSHA:-}" = "$STATE_SHA256" ] || gate_fail "state sha256 differs from the pin (see $JOB_REL/input_check.txt)"
say "G3 inputs = pins (receipt sha256, state $STATE_BYTES bytes + sha256)"

# one compute thread (the tool timing in TOOL.md was measured with one thread)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1

"$GPU_PY" -B - "$JOB_REL/env_section.json" "$JID" "$ARM" "$LABEL" "$VENV_ACT" "${SLURM_CPUS_PER_TASK:-}" > /dev/null 2>&1 <<'SECTION_ENV_PY'
import importlib.util, json, os, sys, time
out_p, jid, arm, lbl, vact, cpus = sys.argv[1:7]
import numpy

rec = {
    "label": lbl,
    "development_data_only": True,
    "grid_converged": False,
    "physics_result": False,
    "stage3_go": False,
    "three_dimensional_go": False,
    "arm": arm,
    "slurm_job_id": jid,
    "slurm_cpus_per_task": cpus,
    "utc_time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "interpreter": "$HOME/gpu-venv/bin/python (fixed; shell interpreter variables ignored, SELF-237)",
    "python_version": sys.version.split()[0],
    "numpy_version": numpy.__version__,
    "matplotlib_present": importlib.util.find_spec("matplotlib") is not None,
    "venv_activated": vact == "1",
    "omp_num_threads": os.environ.get("OMP_NUM_THREADS", ""),
    "openblas_num_threads": os.environ.get("OPENBLAS_NUM_THREADS", ""),
    "mkl_num_threads": os.environ.get("MKL_NUM_THREADS", ""),
    "numexpr_num_threads": os.environ.get("NUMEXPR_NUM_THREADS", ""),
    "tool_mode": "--no-render (figures are drawn later on a PC with --render-from)",
}
with open(out_p, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(json.dumps(rec, indent=2, ensure_ascii=False) + "\n")
SECTION_ENV_PY
[ -f "$JOB_REL/env_section.json" ] || say "WARN environment record not written"

# the section tool, once: --no-render, output folder ulsec_section (must not exist), state sha256 pinned
say "TOOL start (--no-render, expect-cells $EXPECT_CELLS)"
T0=$(date +%s)
RSS_OUT=$("$GPU_PY" -B - "$TOOL" "$TLOG" \
  --receipt "$RECEIPT_REL" --state "$STATE_REL" --expect-sha256 "$STATE_SHA256" \
  --out-dir "$OUT_REL" --expect-cells "$EXPECT_CELLS" --no-render <<'SECTION_EXEC_PY'
import resource, subprocess, sys
tool, log_p = sys.argv[1], sys.argv[2]
cmd = [sys.executable, "-B", tool] + sys.argv[3:]
with open(log_p, "wb") as lf:
    p = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT)
rss_kb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
print("%d %d" % (p.returncode, rss_kb))
SECTION_EXEC_PY
)
T1=$(date +%s)
read -r TRC RSS_KB <<< "$RSS_OUT"
TRC="${TRC:-99}"
RSS_KB="${RSS_KB:-0}"
WALL=$((T1 - T0))
printf 'arm=%s\nrc=%s\nwall_s=%s\nru_maxrss_kb=%s\nslurm_job_id=%s\n' "$ARM" "$TRC" "$WALL" "$RSS_KB" "$JID" \
  > "$DONE_P.tmp" && mv -f "$DONE_P.tmp" "$DONE_P"
say "TOOL done rc=$TRC wall_s=$WALL ru_maxrss_kb=$RSS_KB"

say "end check (files only; written before launch)"
bash "$RUN_DIR/section_run.sh" endcheck --files-only 2>&1 | tee -a "$JLOG"
ERC=${PIPESTATUS[0]}
say "=== SECTION END job=$JID end_rc=$ERC — no automatic resubmission ==="
exit "$ERC"
SECTION_JOB_BODY_EOF
}

write_sbatch(){
  local SB="$1"
  {
    printf '#\041/bin/bash\n'
    printf '%s\n' \
      "#SBATCH --job-name=$JOBNAME" \
      "#SBATCH --partition=$SLURM_PARTITION" \
      "#SBATCH --qos=$SLURM_QOS" \
      "#SBATCH -N 1" \
      "#SBATCH -n 1" \
      "#SBATCH --cpus-per-task=$CPUS_PER_TASK" \
      "#SBATCH --mem=$MEM_LIMIT" \
      "#SBATCH --time=$TIME_LIMIT" \
      "#SBATCH --output=logs/%x_%j.out" \
      "#SBATCH --no-requeue" \
      "# section_job.sbatch — written by section_run.sh start: one CPU job, the section tool once, never reruns or resubmits" \
      "ARM=\"$ARM\"" \
      "LABEL=\"$LABEL\"" \
      "SRC_REL=\"$SRC_REL\"" \
      "OUT_REL=\"$OUT_REL\"" \
      "JOB_REL=\"$JOB_REL\"" \
      "EXP_NUMPY=\"$EXP_NUMPY\"" \
      "RECEIPT_SHA256=\"$RECEIPT_SHA256\"" \
      "STATE_BYTES=\"$STATE_BYTES\"" \
      "STATE_SHA256=\"$STATE_SHA256\"" \
      "EXPECT_CELLS=\"$EXPECT_CELLS\""
    printf "PROBE='%s'\n" "$PROBE"
    printf '%s\n' "job_manifest(){" "cat <<'SECTION_JOB_PINS_EOF'"
    code_manifest
    printf '%s\n' "SECTION_JOB_PINS_EOF" "}"
    job_body
  } > "$SB.tmp" && mv -f "$SB.tmp" "$SB"
}

do_start(){
  local CONF_GO=0 arg
  for arg in "$@"; do
    case "$arg" in
      --confirm-first-author-go) CONF_GO=1 ;;
      *) echo "STOP unknown option: $arg"; return 2 ;;
    esac
  done
  if [ "$CONF_GO" = 1 ]; then :; else
    echo "STOP start requires --confirm-first-author-go"
    return 2
  fi
  if [ -e "$JOBID_FILE" ]; then
    echo "STOP a job was already submitted from this folder (section_jobid.txt) — no resubmission; a new run needs a first-author decision"
    return 1
  fi
  do_check || return 1
  mkdir -p "$RUN_DIR/logs"
  if write_sbatch "$RUN_DIR/$SB_NAME"; then :; else
    echo "STOP could not write $SB_NAME"
    return 1
  fi
  local JID
  JID=$(cd "$RUN_DIR" && sbatch --parsable --export=ALL "$SB_NAME" 2> "$RUN_DIR/.sbatch_err")
  JID="${JID%%;*}"
  case "$JID" in
    ''|*[^0-9]*) echo "STOP sbatch failed: $(tail -1 "$RUN_DIR/.sbatch_err" 2> /dev/null)"; return 1 ;;
  esac
  printf '%s %s\n' "$JID" "$(date -u '+%FT%TZ')" >> "$JOBID_FILE"
  echo "SUBMITTED job=$JID name=$JOBNAME partition=$SLURM_PARTITION qos=$SLURM_QOS cpus=$CPUS_PER_TASK mem=$MEM_LIMIT time=$TIME_LIMIT (no automatic resubmission)"
  echo "  next: bash section_run.sh watch   (= watch -n 30 bash section_run.sh status)"
}

read_job_state(){
  JID=""; QSTATE="none"; QLINE=""; ASTATE=""; AEL=""; ALIM=""; AEXIT=""
  if [ -f "$JOBID_FILE" ]; then
    JID=$(tail -n 1 "$JOBID_FILE" | cut -d' ' -f1)
  fi
  case "$JID" in ''|*[^0-9]*) JID=""; return 0 ;; esac
  local Q QRC A ARC ALINE
  Q=$(squeue -h -u "${USER:-user}" -n "$JOBNAME" -o '%i %T %M %l %r' 2> /dev/null)
  QRC=$?
  if [ "$QRC" = 0 ]; then
    QLINE=$(printf '%s\n' "$Q" | awk -v j="$JID" '$1 == j {print; exit}')
    if [ -n "$QLINE" ]; then QSTATE="listed"; else QSTATE="absent"; fi
  else
    QSTATE="unknown"
  fi
  A=$(sacct -j "$JID" -X -n -P -o JobID,State,Elapsed,Timelimit,ExitCode 2> /dev/null)
  ARC=$?
  if [ "$ARC" = 0 ]; then
    ALINE=$(printf '%s\n' "$A" | awk -F'|' -v j="$JID" '$1 == j {print; exit}')
    if [ -n "$ALINE" ]; then
      ASTATE=$(printf '%s\n' "$ALINE" | cut -d'|' -f2 | cut -d' ' -f1)
      AEL=$(printf '%s\n' "$ALINE" | cut -d'|' -f3)
      ALIM=$(printf '%s\n' "$ALINE" | cut -d'|' -f4)
      AEXIT=$(printf '%s\n' "$ALINE" | cut -d'|' -f5)
    fi
  fi
}

run_endcheck(){
  "$GPU_PY" -B - "$RUN_DIR" "$1" "$2" "$3" "$4" "$5" "$ARM" "$LABEL" "$RECEIPT_SHA256" "$STATE_BYTES" \
    "$STATE_SHA256" "$EXPECT_CELLS" "$(code_manifest)" <<'SECTION_END_PY'
import hashlib, json, math, sys, time
from pathlib import Path

run_dir = Path(sys.argv[1])
mode, qstate, astate, aexit, jid, arm, label, receipt_pin, state_bytes_pin, state_pin, cells_s, manifest = sys.argv[2:14]
SRC = "out_ulsec"
OUT = "ulsec_section"
JOB = "section_job"
TIME_LIMIT_S = 3600
TOOL = "suyoung_3d_unload_section.py"
FIG_LABEL = "개발 자료 · 격자 미수렴"
RUN_LABEL = "DEVELOPMENT_DATA_ONLY / ULSEC_M3_8C_UNLOAD_SECTION_GRID_UNCONVERGED_LAB20261014"
RESULTS = ("summary.json", "section_data.npz", "void_fraction_z.csv", "caption.txt")
CSV_HEADER = "state,z_index,z_center_um,void_fraction"
GATES = ("PRODUCER", "T7", "T8", "STRUCT", "T1", "T2")
RUNNING = ("PENDING", "RUNNING", "REQUEUED", "RESIZING", "SUSPENDED", "COMPLETING", "CONFIGURING",
           "STAGE_OUT", "SIGNALING", "REQUEUE_HOLD", "REQUEUE_FED")
RCS = {"PASS": 0, "TECH_ERROR": 1, "TIME_LIMIT_CUT": 11, "NOT_FINISHED": 12}
MARKS = {
    "PASS": "통과 — 개발 자료 · 격자 미수렴 · 물리 판정 아님",
    "TIME_LIMIT_CUT": "시간 제한 끊김 (1 h) — 다시 내지 않음 · 남은 출력은 보존",
    "TECH_ERROR": "기술 오류 — 다시 내지 않음 · 1저자 판단",
    "NOT_FINISHED": "아직 끝나지 않음 (큐에 있음 또는 확인 못 함)",
}
pins = {}
for ln in manifest.splitlines():
    parts = ln.split()
    if len(parts) == 2:
        pins[parts[1].split("/")[-1]] = parts[0]
CRITERIA = [
    "job COMPLETED with exit code 0:0 (sacct -j <job id>)",
    "tool rc 0 (done marker rc=0 and summary.json rc=0)",
    "exactly the 4 results in ulsec_section: summary.json, section_data.npz, void_fraction_z.csv, caption.txt",
    "summary.json input state sha256 == %s, receipt sha256 == %s, state bytes == %s" % (state_pin, receipt_pin,
                                                                                       state_bytes_pin),
    "summary.json section_data_sha256 == sha256 of section_data.npz",
    "marks intact: receipt DEVELOPMENT_DATA_ONLY label and physics_result false; 개발 자료 · 격자 미수렴 label, "
    "chip and caption line",
    "finished within 1 h (otherwise 시간 제한 끊김 = TIME_LIMIT_CUT, no resubmission)",
    "no automatic resubmission on any outcome",
]


def strict_json(raw):
    def pairs(ps):
        d = {}
        for k, v in ps:
            if k in d:
                raise ValueError("dup_key")
            d[k] = v
        return d

    def bad_const(_s):
        raise ValueError("nonfinite_const")

    def fin(s):
        v = float(s)
        if not math.isfinite(v):
            raise ValueError("nonfinite_float")
        return v

    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=bad_const, parse_float=fin)


def read_marker(p):
    meta = {}
    for ln in p.read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        if "=" not in ln:
            raise ValueError("bad_line")
        k, v = ln.split("=", 1)
        k = k.strip()
        if k in meta:
            raise ValueError("dup_key")
        meta[k] = v.strip()
    return meta


def sha_file(p):
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def is_digits(s):
    return isinstance(s, str) and s.isascii() and s.isdigit()


def first_line(p):
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    return lines[0] if lines else ""


def check_summary(s, rc, rs, info):
    inp = s.get("inputs") if isinstance(s.get("inputs"), dict) else {}
    if not (inp.get("state_npz_sha256") == state_pin):
        rs.append("summary_state_sha256_not_pin")
    if not (inp.get("receipt_sha256") == receipt_pin):
        rs.append("summary_receipt_sha256_not_pin")
    sb = inp.get("state_npz_bytes")
    if not ((type(sb) is int) and str(sb) == state_bytes_pin):
        rs.append("summary_state_bytes_not_pin")
    npz = run_dir / OUT / "section_data.npz"
    if npz.is_file() and not (s.get("section_data_sha256") == sha_file(npz)):
        rs.append("summary_section_data_sha256_not_file")
    if not (s.get("label") == FIG_LABEL):
        rs.append("mark_label")
    rl = s.get("run_label")
    if not (rl == RUN_LABEL and "DEVELOPMENT_DATA_ONLY" in rl):
        rs.append("mark_run_label")
    chips = s.get("chips")
    if not (isinstance(chips, list) and FIG_LABEL in chips):
        rs.append("mark_chip")
    if not (s.get("arm") == arm):
        rs.append("summary_arm_mismatch")
    if not (s.get("endcheck") == "PASS"):
        rs.append("summary_endcheck_not_PASS")
    if s.get("a_drawn") is not True:
        rs.append("summary_a_not_drawn")
    opts = s.get("options") if isinstance(s.get("options"), dict) else {}
    if opts.get("no_render") is not True:
        rs.append("summary_not_no_render")
    ec = opts.get("expect_cells")
    if not ((type(ec) is int) and str(ec) == cells_s):
        rs.append("summary_expect_cells_not_pin")
    if not (s.get("tool_sha256") == pins.get(TOOL)):
        rs.append("summary_tool_sha256_not_pin")
    want_prod = {k: v for k, v in pins.items() if not (k == TOOL)}
    if not (s.get("producer_sha256") == want_prod):
        rs.append("summary_producer_sha256_not_pins")
    src = s.get("rc")
    if not ((type(src) is int) and str(src) == rc):
        rs.append("summary_rc_not_done_rc")
    gates = s.get("gates") if isinstance(s.get("gates"), dict) else {}
    for g in GATES:
        gv = gates.get(g)
        if not (isinstance(gv, dict) and gv.get("passed") is True):
            rs.append("summary_gate_not_passed:" + g)
    for k in ("peak_rss_mb", "timing_s"):
        if k in s:
            info[k] = s[k]


def evaluate_files():
    rs = []
    info = {}
    jobd = run_dir / JOB
    outd = run_dir / OUT
    done_p = jobd / "done.txt"
    fail_p = jobd / "failed.txt"
    has_done = done_p.is_file()
    has_fail = fail_p.is_file()
    if has_fail:
        try:
            fm = read_marker(fail_p)
            rs.append("failed_marker:" + str(fm.get("reason", "unknown"))[:300])
        except Exception:
            rs.append("failed_marker_unreadable")
    if has_done and has_fail:
        rs.append("done_and_failed_markers_both_present")
        return "TECH_ERROR", rs, info
    if not has_done:
        if not has_fail:
            rs.append("no_done_marker")
        return "TECH_ERROR", rs, info
    try:
        m = read_marker(done_p)
    except Exception:
        rs.append("done_marker_unreadable")
        return "TECH_ERROR", rs, info
    for k in ("arm", "rc", "wall_s", "ru_maxrss_kb", "slurm_job_id"):
        if k not in m:
            rs.append("done_marker_missing:" + k)
    if rs:
        return "TECH_ERROR", rs, info
    if not (m["arm"] == arm):
        rs.append("done_marker_arm_mismatch")
    rc = m["rc"]
    if rc.startswith("-") and is_digits(rc[1:]):
        rs.append("tool_killed_by_signal_" + rc[1:])
    elif not is_digits(rc):
        rs.append("done_marker_rc_invalid")
    if not is_digits(m["wall_s"]):
        rs.append("done_marker_wall_s_not_digits")
    if not (is_digits(m["ru_maxrss_kb"]) and int(m["ru_maxrss_kb"]) > 0):
        rs.append("done_marker_ru_maxrss_invalid")
    if rs:
        return "TECH_ERROR", rs, info
    wall = int(m["wall_s"])
    info["tool_rc"] = int(rc)
    info["wall_s"] = wall
    info["ru_maxrss_kb"] = int(m["ru_maxrss_kb"])
    if not (rc == "0"):
        rs.append("tool_rc_" + rc)
    rp = run_dir / SRC / (arm + ".json")
    if rp.is_file():
        raw = rp.read_bytes()
        if not (hashlib.sha256(raw).hexdigest() == receipt_pin):
            rs.append("receipt_sha256_not_pin")
        try:
            rec = strict_json(raw)
        except Exception:
            rec = None
            rs.append("receipt_not_strict_json")
        if rec is not None:
            for k in ("physics_result", "stage3_go", "three_dimensional_go"):
                if not (isinstance(rec, dict) and (k in rec) and rec[k] is False):
                    rs.append("receipt_" + k + "_not_false")
            lb = rec.get("label") if isinstance(rec, dict) else None
            if not (isinstance(lb, str) and "DEVELOPMENT_DATA_ONLY" in lb):
                rs.append("mark_receipt_label")
    else:
        rs.append("receipt_missing")
    if not outd.is_dir():
        rs.append("out_dir_missing")
    else:
        names = sorted(p.name for p in outd.iterdir())
        for f in RESULTS:
            p = outd / f
            if not (p.is_file() and (not p.is_symlink()) and p.stat().st_size > 0):
                rs.append("result_missing:" + f)
        extra = [n for n in names if n not in RESULTS]
        if extra:
            rs.append("extra_files_in_out_dir:" + ",".join(extra[:5]))
        sp = outd / "summary.json"
        if sp.is_file():
            try:
                s = strict_json(sp.read_bytes())
            except Exception:
                s = None
                rs.append("summary_not_strict_json")
            if s is not None and not isinstance(s, dict):
                s = None
                rs.append("summary_not_object")
            if s is not None:
                check_summary(s, rc, rs, info)
        cp = outd / "caption.txt"
        if cp.is_file() and not (FIG_LABEL in first_line(cp)):
            rs.append("mark_caption")
        vp = outd / "void_fraction_z.csv"
        if vp.is_file() and not (first_line(vp).strip() == CSV_HEADER):
            rs.append("csv_header")
    if wall > TIME_LIMIT_S:
        rs.insert(0, "wall_s_over_1h")
        return "TIME_LIMIT_CUT", rs, info
    if rs:
        return "TECH_ERROR", rs, info
    return "PASS", rs, info


files_cls, files_rs, info = evaluate_files()
reasons = list(files_rs)
a = astate.strip().upper()
ex = aexit.strip()
if mode == "files":
    cls = files_cls
elif qstate == "listed" or a in RUNNING:
    cls = "NOT_FINISHED"
    reasons = ["job_still_in_queue_or_running"]
elif a.startswith("TIMEOUT"):
    cls = "TIME_LIMIT_CUT"
    reasons = ["accounting_state_TIMEOUT"] + files_rs
elif a == "":
    cls = "NOT_FINISHED"
    reasons = ["no_accounting_record_yet_or_sacct_failed"] + files_rs
else:
    cls = files_cls
    if not (a == "COMPLETED" and ex == "0:0"):
        reasons.append("accounting_state_%s_exit_%s" % (a, ex))
        if cls == "PASS":
            cls = "TECH_ERROR"
end_rc = RCS[cls]
out_rec = {
    "gate": "ULSEC_SECTION_END_CHECK",
    "label": label,
    "arm": arm,
    "class": cls,
    "mark": MARKS[cls],
    "end_rc": end_rc,
    "mode": mode,
    "queue_state": qstate,
    "accounting_state": a,
    "accounting_exit_code": ex,
    "slurm_job_id": jid,
    "files_class": files_cls,
    "reasons": reasons,
    "info": info,
    "criteria": CRITERIA,
    "pins": {"receipt_sha256": receipt_pin, "state_bytes": state_bytes_pin, "state_sha256": state_pin,
             "expect_cells": cells_s, "code": pins},
    "auto_resubmit": False,
    "development_data_only": True,
    "grid_converged": False,
    "physics_result": False,
    "stage3_go": False,
    "three_dimensional_go": False,
    "utc_time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
}
try:
    sys.stdout.reconfigure(errors="backslashreplace")
except Exception:
    pass
if mode in ("files", "full", "collect"):
    p = run_dir / JOB / "end_check.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(out_rec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    tmp.replace(p)
print("END_CLASS=%s end_rc=%d reasons=%d mode=%s" % (cls, end_rc, len(reasons), mode))
print("  mark: " + MARKS[cls])
for r in reasons[:20]:
    print("  reason: " + r)
sys.exit(end_rc)
SECTION_END_PY
}

do_endcheck(){
  local MODE="full" arg
  for arg in "$@"; do
    case "$arg" in
      --files-only) MODE="files" ;;
      *) echo "STOP unknown option: $arg"; return 2 ;;
    esac
  done
  gate_interpreter || return 2
  if [ "$MODE" = "files" ]; then
    run_endcheck files none "" "" ""
    return $?
  fi
  read_job_state
  if [ -z "$JID" ]; then
    echo "END_CLASS=NOT_FINISHED end_rc=12 reasons=1 mode=full"
    echo "  reason: no job submitted from this folder yet (nothing written)"
    return 12
  fi
  run_endcheck full "$QSTATE" "$ASTATE" "$AEXIT" "$JID"
}

do_status(){
  echo "=== section status $(date -u '+%FT%TZ') (job name $JOBNAME, arm $ARM) ==="
  read_job_state
  if [ -z "$JID" ]; then
    echo "STATUS no job submitted from this folder yet"
    return 0
  fi
  case "$QSTATE" in
    listed) echo "QUEUE job=$JID $(printf '%s\n' "$QLINE" | cut -d' ' -f2-)" ;;
    absent) echo "QUEUE job=$JID not in the queue" ;;
    *) echo "QUEUE job=$JID queue query failed" ;;
  esac
  if [ -n "$ASTATE" ]; then
    echo "ACCOUNTING job=$JID state=$ASTATE elapsed=$AEL limit=$ALIM exit=$AEXIT"
  else
    echo "ACCOUNTING job=$JID no record yet"
  fi
  if [ -f "$RUN_DIR/$JOB_REL/section_job.log" ]; then
    echo "STAGE $(tail -n 1 "$RUN_DIR/$JOB_REL/section_job.log")"
  fi
  if [ -f "$RUN_DIR/$JOB_REL/tool.log" ]; then
    local SZ MT NOW
    SZ=$(file_bytes "$RUN_DIR/$JOB_REL/tool.log")
    MT=$(stat -c '%Y' "$RUN_DIR/$JOB_REL/tool.log" 2> /dev/null)
    NOW=$(date +%s)
    echo "TOOL_LOG bytes=${SZ:-unknown} age_s=$(( ${NOW:-0} - ${MT:-0} ))"
  fi
  if [ -x "$GPU_PY" ]; then
    run_endcheck status "$QSTATE" "$ASTATE" "$AEXIT" "$JID"
  else
    echo "END_CLASS unknown (fixed interpreter missing)"
  fi
  return 0
}

do_watch(){
  cd "$RUN_DIR" || return 2
  exec watch -n 30 bash section_run.sh status
}

do_stop(){
  local CONF=0 arg
  for arg in "$@"; do
    case "$arg" in
      --confirm-first-author-stop) CONF=1 ;;
      *) echo "STOP unknown option: $arg"; return 2 ;;
    esac
  done
  if [ "$CONF" = 1 ]; then :; else
    echo "STOP stop requires --confirm-first-author-stop (it cancels our own recorded job id only)"
    return 2
  fi
  read_job_state
  if [ -z "$JID" ]; then
    echo "STOP_NOTHING no recorded job id in this folder"
    return 0
  fi
  case "$QSTATE" in
    listed)
      if scancel "$JID"; then
        echo "STOPPED job=$JID (cancelled our own recorded job id only; no resubmission)"
        return 0
      fi
      echo "STOP cancel request failed for job=$JID"
      return 1
      ;;
    absent)
      echo "STOP_NOTHING job=$JID is not in the queue"
      return 0
      ;;
  esac
  echo "STOP queue query failed — nothing cancelled"
  return 1
}

collect_refuse(){
  rm -rf "$STAGE"
  rm -f "$TGZ_TMP" "$TGZ" "$LIST" "$HYG_OUT"
  echo "COLLECT_REFUSED_HYGIENE ($1) — nothing packed; matched text is not shown"
  if [ -n "${2:-}" ]; then printf '%s\n' "$2" | sed 's/^/  /'; fi
  echo "  the files stay on the server; first author decides, then: bash section_run.sh collect"
}

hyg_kinds(){
  "$GPU_PY" -B -c 'import json, sys
try:
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    vs = d.get("violations", [])
except Exception:
    vs = ["unparsed:hygiene_output"]
for v in vs[:40]:
    print(":".join(str(v).split(":")[:2]))' "$1"
}

do_collect(){
  local f
  gate_interpreter || { echo "COLLECT_STOP interpreter gate failed (SELF-237)"; return 2; }
  if (cd "$RUN_DIR" && code_manifest | sha256sum -c --quiet - > /dev/null 2>&1); then :; else
    echo "COLLECT_STOP code pins differ (the hygiene tool in code/scripts is not the pinned one) — nothing packed"
    return 2
  fi
  read_job_state
  if [ -z "$JID" ]; then
    echo "COLLECT_STOP no submitted job id in this folder (section_jobid.txt)"
    return 2
  fi
  if [ "$QSTATE" = "absent" ]; then :; else
    echo "COLLECT_STOP job=$JID is still in the queue or the queue query failed ($QSTATE) — collect after it ends"
    return 2
  fi
  case "$ASTATE" in
    PENDING|RUNNING|REQUEUED|RESIZING|SUSPENDED|COMPLETING|CONFIGURING)
      echo "COLLECT_STOP job=$JID accounting state $ASTATE — collect after it ends"
      return 2
      ;;
  esac
  STAGE="$RUN_DIR/section_collect_$JID"
  TGZ="$RUN_DIR/section_return_$JID.tgz"
  TGZ_TMP="$RUN_DIR/.section_return_$JID.tgz.part"
  LIST="$RUN_DIR/.section_collect_list_$JID"
  HYG_OUT="$RUN_DIR/.section_collect_hygiene_$JID.json"
  local END_OUT ERC
  END_OUT=$(run_endcheck collect "$QSTATE" "$ASTATE" "$AEXIT" "$JID")
  ERC=$?
  printf '%s\n' "$END_OUT" | head -1
  case "$ERC" in 0|1|11) ;; *) echo "COLLECT_STOP end check returned $ERC"; return 2 ;; esac

  rm -rf "$STAGE"
  rm -f "$TGZ_TMP" "$LIST" "$HYG_OUT"
  mkdir -p "$STAGE/$OUT_REL" "$STAGE/$JOB_REL"
  for f in "$OUT_REL/summary.json" "$OUT_REL/section_data.npz" "$OUT_REL/void_fraction_z.csv" "$OUT_REL/caption.txt" \
           "$JOB_REL/section_job.log" "$JOB_REL/tool.log" "$JOB_REL/env_section.json" "$JOB_REL/code_manifest.sha256" \
           "$JOB_REL/code_check.txt" "$JOB_REL/input_check.txt" "$JOB_REL/done.txt" "$JOB_REL/failed.txt" \
           "$JOB_REL/end_check.json" "$SB_NAME" "section_jobid.txt"; do
    if [ -f "$RUN_DIR/$f" ]; then cp "$RUN_DIR/$f" "$STAGE/$f"; fi
  done
  rmdir "$STAGE/$OUT_REL" "$STAGE/$JOB_REL" 2> /dev/null
  sacct -j "$JID" -n -P -o JobID,JobName,State,Elapsed,Timelimit,ExitCode,MaxRSS,AllocTRES 2> /dev/null | sed 's/ by [0-9][0-9]*//' > "$STAGE/sacct_$JID.txt"

  # layer 1: the pinned hygiene tool on the staged tree (forbidden aliases / paths, CR, BOM)
  "$GPU_PY" -B "$CODE_ROOT/scripts/suyoung_3d_wave1g.py" HYGIENE_CHECK --root "$STAGE" > "$HYG_OUT" 2>&1
  if [ "$?" = 0 ]; then :; else
    collect_refuse "tree hygiene check" "$(hyg_kinds "$HYG_OUT")"
    return 2
  fi
  # layer 2: records + runtime identity (account, host, home, run folder) over every staged file; the only
  # binary allowed back is ulsec_section/section_data.npz and it must hold plain numeric arrays only
  local PREP PRC CLS
  PREP=$("$GPU_PY" -B - "$STAGE" "$RUN_DIR" "$CODE_ROOT/scripts" "$JID" "$ARM" "$LABEL" "$JOBNAME" "$LIST" <<'SECTION_PREP_PY'
import hashlib, json, os, re, socket, sys, time, zipfile
from pathlib import Path

stage, run_dir, code_scripts, jid, arm, label, jobname, list_path = sys.argv[1:9]
stage = Path(stage)
run_dir = Path(run_dir)
sys.path.insert(0, code_scripts)
import numpy as np  # noqa: E402
import suyoung_3d_wave1g as w1g  # noqa: E402

rx = w1g._FORBIDDEN_HYGIENE_RE
NPZ_OK = "ulsec_section/section_data.npz"
MEMBER_OK = re.compile(r"^[A-Za-z0-9_]{1,64}\.npy$")
NPZ_MAX_BYTES = 512 * 1024 * 1024


def sha_file(p):
    h = hashlib.sha256()
    n = 0
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1048576), b""):
            h.update(chunk)
            n += len(chunk)
    return h.hexdigest(), n


def npz_problems(p):
    probs = []
    names = []
    try:
        with zipfile.ZipFile(p) as zf:
            infos = zf.infolist()
            if not infos:
                probs.append("empty")
            total = 0
            for zi in infos:
                names.append(zi.filename)
                if not MEMBER_OK.match(zi.filename):
                    probs.append("member_name")
                    continue
                total += zi.file_size
                if total > NPZ_MAX_BYTES:
                    probs.append("too_large")
                    break
                with zf.open(zi) as fh:
                    ver = np.lib.format.read_magic(fh)
                    if ver == (1, 0):
                        _shape, _fo, dt = np.lib.format.read_array_header_1_0(fh)
                    elif ver == (2, 0):
                        _shape, _fo, dt = np.lib.format.read_array_header_2_0(fh)
                    else:
                        probs.append("npy_version")
                        continue
                if dt.hasobject or (dt.fields is not None) or (dt.kind not in "biuf"):
                    probs.append("dtype")
    except Exception:
        probs.append("unreadable")
    return probs, " ".join(names)


ec = json.loads((run_dir / "section_job" / "end_check.json").read_text(encoding="utf-8"))
cls = str(ec.get("class"))
so_rel = "logs/%s_%s.out" % (jobname, jid)
so_p = run_dir / so_rel
sl = ["slurm_stdout=" + so_rel]
if so_p.is_file():
    h, n = sha_file(so_p)
    sl += ["present=yes", "bytes=%d" % n, "sha256=" + h]
else:
    sl += ["present=no"]
sl.append("note=the Slurm stdout stays on the server; our stage lines are in section_job/section_job.log")
(stage / "slurm_stdout_record.txt").write_text("\n".join(sl) + "\n", encoding="utf-8", newline="\n")


def staged():
    return sorted((p for p in stage.rglob("*") if p.is_file()), key=lambda q: q.relative_to(stage).as_posix())


man = {
    "gate": "ULSEC_SECTION_COLLECT",
    "label": label,
    "arm": arm,
    "slurm_job_id": jid,
    "class": cls,
    "end_rc": ec.get("end_rc"),
    "development_data_only": True,
    "grid_converged": False,
    "physics_result": False,
    "stage3_go": False,
    "three_dimensional_go": False,
    "state_npz_in_tarball": False,
    "section_data_npz_in_tarball": (stage / NPZ_OK).is_file(),
    "auto_resubmit": False,
    "files": [],
    "utc_time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
}
for p in staged():
    h, n = sha_file(p)
    man["files"].append({"path": p.relative_to(stage).as_posix(), "bytes": n, "sha256": h})
(stage / "collect_manifest.json").write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
                                             newline="\n")
sums = []
for p in staged():
    rel = p.relative_to(stage).as_posix()
    if rel == "SHA256SUMS":
        continue
    sums.append(sha_file(p)[0] + "  " + rel)
(stage / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8", newline="\n")

names = set([os.environ.get("USER", ""), os.environ.get("LOGNAME", "")])
paths = set([os.environ.get("HOME", ""), str(run_dir)])
try:
    import pwd
    pw = pwd.getpwuid(os.getuid())
    names.add(pw.pw_name)
    paths.add(pw.pw_dir)
except Exception:
    pass
for getter in (socket.gethostname, lambda: os.uname().nodename):
    try:
        hn = getter()
        names.add(hn)
        names.add(hn.split(".")[0])
    except Exception:
        pass
skip = ("root", "user", "nobody", "localhost", "localhost.localdomain")
name_rx = [re.compile(r"(?:^|[^A-Za-z0-9_])" + re.escape(t) + r"(?:[^A-Za-z0-9_]|$)", re.I | re.M)
           for t in sorted(names) if t and len(t) >= 3 and t.lower() not in skip]
path_toks = [t for t in sorted(paths) if t and len(t) >= 4 and not (t == "/")]


def leaks(txt):
    return any(r.search(txt) for r in name_rx) or any(t in txt for t in path_toks)


viol = []
files = staged()
for p in files:
    rel = p.relative_to(stage).as_posix()
    if rx.search(rel) or leaks(rel):
        viol.append("identity_or_forbidden_name:" + rel)
    if rel.endswith(".npz"):
        if not (rel == NPZ_OK):
            viol.append("npz_in_stage:" + rel)
            continue
        probs, member_names = npz_problems(p)
        if probs:
            viol.append("npz_content:" + rel)
        if rx.search(member_names) or leaks(member_names):
            viol.append("identity:" + rel)
        continue
    raw = p.read_bytes()
    txt = raw.decode("utf-8", errors="ignore")
    if b"\r" in raw:
        viol.append("cr:" + rel)
    if raw.startswith(b"\xef\xbb\xbf"):
        viol.append("bom:" + rel)
    if rx.search(txt):
        viol.append("forbidden:" + rel)
    if leaks(txt):
        viol.append("identity:" + rel)
if viol:
    for v in viol[:40]:
        print(v)
    sys.exit(2)
with open(list_path, "w", encoding="utf-8", newline="\n") as fh:
    for p in files:
        fh.write(p.relative_to(stage).as_posix() + "\n")
print("PREP_OK files=%d class=%s" % (len(files), cls))
SECTION_PREP_PY
)
  PRC=$?
  if [ "$PRC" = 0 ]; then :; else
    collect_refuse "staged files" "$PREP"
    return 2
  fi
  CLS=$(printf '%s\n' "$PREP" | sed -n 's/^PREP_OK files=[0-9]* class=\([A-Z_]*\)$/\1/p' | tail -1)
  if (cd "$STAGE" && tar --owner=0 --group=0 --numeric-owner -czf "$TGZ_TMP" -T "$LIST"); then :; else
    collect_refuse "tar failed" ""
    return 2
  fi
  "$GPU_PY" -B "$CODE_ROOT/scripts/suyoung_3d_wave1g.py" HYGIENE_CHECK --tgz "$TGZ_TMP" > "$HYG_OUT" 2>&1
  if [ "$?" = 0 ]; then :; else
    collect_refuse "tarball hygiene check" "$(hyg_kinds "$HYG_OUT")"
    return 2
  fi
  local HOUT
  HOUT=$("$GPU_PY" -B - "$TGZ_TMP" "$LIST" <<'SECTION_TARHDR_PY'
import sys, tarfile
tgz, list_path = sys.argv[1], sys.argv[2]
want = sorted(ln for ln in open(list_path, encoding="utf-8").read().splitlines() if ln)
bad = []
with tarfile.open(tgz, "r:gz") as tf:
    mems = tf.getmembers()
if not (sorted(m.name for m in mems) == want):
    bad.append("header:member_set")
for m in mems:
    if not m.isreg():
        bad.append("header:not_regular")
    if not (m.uid == 0 and m.gid == 0 and m.uname == "" and m.gname == ""):
        bad.append("header:owner_not_neutral")
    if m.name.startswith("/") or m.name.startswith("./") or (".." in m.name.split("/")):
        bad.append("header:path")
    if m.name.endswith(".npz") and not (m.name == "ulsec_section/section_data.npz"):
        bad.append("header:npz_member")
if bad:
    for b in sorted(set(bad)):
        print(b)
    sys.exit(2)
print("TAR_HEADERS_OK members=%d" % len(mems))
SECTION_TARHDR_PY
)
  if [ "$?" = 0 ]; then :; else
    collect_refuse "tar headers" "$HOUT"
    return 2
  fi
  mv -f "$TGZ_TMP" "$TGZ"
  local N TSHA
  N=$(wc -l < "$LIST" | tr -d ' ')
  TSHA=$(sha256sum "$TGZ" | cut -c1-64)
  rm -rf "$STAGE"
  rm -f "$LIST" "$HYG_OUT"
  echo "COLLECTED_OK tgz=section_return_$JID.tgz sha256=$TSHA class=${CLS:-unknown} files=$N (state npz stays on the server; its sha256 is in section_job/input_check.txt)"
  return 0
}

CMD="${1:-help}"
shift 2> /dev/null || true
case "$CMD" in
  unpack) do_unpack ;;
  check) do_check ;;
  start) do_start "$@" ;;
  status) do_status ;;
  watch) do_watch ;;
  endcheck) do_endcheck "$@" ;;
  collect) do_collect ;;
  stop) do_stop "$@" ;;
  *)
    echo "Usage: bash section_run.sh {unpack|check|start --confirm-first-author-go|status|watch|endcheck [--files-only]|collect|stop --confirm-first-author-stop}"
    exit 1
    ;;
esac
