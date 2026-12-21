#!/bin/bash
#SBATCH --job-name=ulsec_sec
#SBATCH --partition=cpu
#SBATCH --qos=cpu-60
#SBATCH -N 1
#SBATCH -n 1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=01:00:00
#SBATCH --output=logs/%x_%j.out
#SBATCH --no-requeue
# section_job.sbatch — written by section_run.sh start: one CPU job, the section tool once, never reruns or resubmits
ARM="ulsec_m3_mu25_v0025_8c_s101"
LABEL="DEVELOPMENT_DATA_ONLY / ULSEC_M3_8C_UNLOAD_SECTION_CPU_NO_RENDER_GRID_UNCONVERGED"
SRC_REL="out_ulsec"
OUT_REL="ulsec_section"
JOB_REL="section_job"
EXP_NUMPY="1.26.4"
RECEIPT_SHA256="cc95c9ea2161635197a40138e5ff63f7a1b7f033d2e31aeaf5db69732ade60df"
STATE_BYTES="267066228"
STATE_SHA256="546de3e90c48b55d14f7f7aff3b34e921b7e4e5a974be9c747e6e2bb67005b57"
EXPECT_CELLS="8"
PROBE='import sys, numpy; print("ULSEC_SECTION_VERSION_PROBE %d.%d.%d %s" % (sys.version_info[0], sys.version_info[1], sys.version_info[2], numpy.__version__))'
job_manifest(){
cat <<'SECTION_JOB_PINS_EOF'
76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de  code/scripts/suyoung_3d_am_benchmark.py
3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22  code/scripts/suyoung_3d_stage4_dev.py
e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a  code/scripts/additives.py
2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a  code/scripts/suyoung_3d_wave1g.py
f6aee854af120f2682b078864d513067d867d6b121984c2186d53d21408bd348  code/scripts/suyoung_3d_unload_section.py
SECTION_JOB_PINS_EOF
}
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
