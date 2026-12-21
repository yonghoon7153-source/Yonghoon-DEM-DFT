#!/bin/bash
# ulsec_run.sh — Suyoung 3D unload-section one-GPU runner (development data only, grid not converged)
#   One arm on one RTX 3090 for at most 12 h: locked producer RUN_3WAY, 8 cells, seed 101, the same common
#   arguments as Wave 1F arm (1) w1f_m3_mu25_v0025_8c_s101; only the arm name, label, --out and
#   --save-state differ.  The state npz stays on the server (only its sha256 comes back).
#   Usage (the run folder RUN_DIR is always the folder of this script):
#     bash ulsec_run.sh unpack                              # ulsec_code.tgz -> RUN_DIR/code/scripts (4 files)
#     bash ulsec_run.sh check                               # preflight only, never submits
#     bash ulsec_run.sh start --confirm-first-author-go     # one sbatch, never resubmits
#     bash ulsec_run.sh status                              # queue + accounting + end-criteria snapshot
#     bash ulsec_run.sh watch                               # watch -n 30 bash ulsec_run.sh status
#     bash ulsec_run.sh endcheck [--files-only]             # end criteria (written before launch)
#     bash ulsec_run.sh collect                             # return tarball (neutral owner, SHA256SUMS)
#     bash ulsec_run.sh stop --confirm-first-author-stop    # cancels our own recorded job id only
#   Environment (host-agnostic): SLURM_PARTITION (rtx3090), SLURM_QOS (rtx3090-5),
#     GPU_GRES_NAME (rtx3090), QOS_GPU_MAX (5), QOS_CPU_MAX (100), SLURM_CPUS (20).
#   SELF-237: the interpreter path is fixed below; a shell-exported interpreter variable is never read,
#     and its versions are gated in check, in the GPU job, in endcheck and in collect.
#   SELF-247: time checks only with sacct -j <our job id> (never a time-window query).
#   No automatic resubmission on any outcome (sbatch --no-requeue, start refuses after a submission).
set -u

# The run folder is this script's own folder.  A RUN_DIR variable left by another paste block (Wave 1G / 1H)
# is never read, so nothing from this run lands in another run's folder.
RUN_DIR="$(cd "$(dirname "$0")" && pwd)"
CODE_ROOT="$RUN_DIR/code"
OUT_REL="out_ulsec"
OUT_DIR="$RUN_DIR/$OUT_REL"
GPU_PY="$HOME/gpu-venv/bin/python"
EXP_NUMPY="1.26.4"
EXP_TAICHI="1.7.3"
SLURM_PARTITION="${SLURM_PARTITION:-rtx3090}"
SLURM_QOS="${SLURM_QOS:-rtx3090-5}"
GPU_GRES_NAME="${GPU_GRES_NAME:-rtx3090}"
QOS_GPU_MAX="${QOS_GPU_MAX:-5}"
QOS_CPU_MAX="${QOS_CPU_MAX:-100}"
CPUS_PER_TASK="${SLURM_CPUS:-20}"
ARM="ulsec_m3_mu25_v0025_8c_s101"
LABEL="DEVELOPMENT_DATA_ONLY / ULSEC_M3_8C_UNLOAD_SECTION_GRID_UNCONVERGED_LAB20261014"
JOBNAME="ulsec_8c"
TIME_LIMIT="12:00:00"
TIME_LIMIT_S=43200
MEM_LIMIT="16G"
ALLOC_END_EPOCH=1798815600
ALLOC_END_TEXT="2027-01-02 00:00 KST"
JOBID_FILE="$RUN_DIR/ulsec_jobid.txt"
SB_NAME="ulsec_job.sbatch"
PROBE='import sys, numpy, taichi; v = taichi.__version__; tv = ".".join(str(x) for x in v) if isinstance(v, (tuple, list)) else str(v); print("ULSEC_VERSION_PROBE %d.%d.%d %s %s" % (sys.version_info[0], sys.version_info[1], sys.version_info[2], numpy.__version__, tv))'
BAD=0

ok(){ echo "  OK $*"; }
bad(){ echo "  FAIL $*"; BAD=$((BAD + 1)); }

# Code pins: 3 locked producer files (= Wave 1G pin table) + the collect hygiene tool.
code_manifest(){
  cat <<'ULSEC_PINS_EOF'
76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de  code/scripts/suyoung_3d_am_benchmark.py
3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22  code/scripts/suyoung_3d_stage4_dev.py
e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a  code/scripts/additives.py
2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a  code/scripts/suyoung_3d_wave1g.py
ULSEC_PINS_EOF
}

code_names(){
  code_manifest | while read -r _sha p; do printf '%s\n' "${p#code/}"; done
}

probe_versions(){
  PV=""; NV=""; TV=""
  if [ -x "$GPU_PY" ]; then :; else return 2; fi
  local TAG
  read -r TAG PV NV TV <<< "$("$GPU_PY" -B -c "$PROBE" 2> /dev/null | grep '^ULSEC_VERSION_PROBE ' | tail -1)"
  case "${PV:-}" in 3.10.*) ;; *) return 1 ;; esac
  if [ "${NV:-}" = "$EXP_NUMPY" ] && [ "${TV:-}" = "$EXP_TAICHI" ]; then return 0; fi
  return 1
}

chk_interpreter(){
  probe_versions
  case "$?" in
    0) ok "fixed interpreter \$HOME/gpu-venv/bin/python: python $PV numpy $NV taichi $TV (SELF-237)" ;;
    2) bad "fixed interpreter \$HOME/gpu-venv/bin/python missing or not executable (SELF-237)" ;;
    *) bad "interpreter versions differ: python ${PV:-none} (want 3.10.x) numpy ${NV:-none} (want $EXP_NUMPY) taichi ${TV:-none} (want $EXP_TAICHI)" ;;
  esac
}

gate_interpreter(){
  probe_versions
  case "$?" in
    0) return 0 ;;
    2) echo "STOP fixed interpreter \$HOME/gpu-venv/bin/python missing or not executable (SELF-237)" ;;
    *) echo "STOP interpreter versions differ: python ${PV:-none} numpy ${NV:-none} taichi ${TV:-none} (want 3.10.x $EXP_NUMPY $EXP_TAICHI)" ;;
  esac
  return 1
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
    ok "code files present (4, regular files)"
  else
    bad "code files missing or not regular ($missing of 4) — run: bash ulsec_run.sh unpack"
    return
  fi
  CHK=$(cd "$RUN_DIR" && code_manifest | sha256sum -c - 2>&1)
  CRC=$?
  if [ "$CRC" = 0 ]; then
    ok "code pins 4/4 (3 locked producer files = Wave 1G pin table + collect tool)"
  else
    printf '%s\n' "$CHK" | grep 'FAILED' | sed 's/^/    /'
    bad "code pins differ"
  fi
}

chk_deadline(){
  local NOW
  NOW=$(date +%s)
  case "$NOW" in ''|*[^0-9]*) bad "cannot read the clock"; return ;; esac
  if [ $((NOW + TIME_LIMIT_S)) -le "$ALLOC_END_EPOCH" ]; then
    ok "now + 12 h ends before the GPU allocation end ($ALLOC_END_TEXT)"
  else
    bad "now + 12 h passes the GPU allocation end ($ALLOC_END_TEXT) — not submitting"
  fi
}

chk_partition(){
  local SOUT SRC POUT PRC
  SOUT=$(sinfo -h -p "$SLURM_PARTITION" -o '%P|%a|%l|%D|%t|%C' 2> /dev/null)
  SRC=$?
  if [ "$SRC" = 0 ] && [ -n "$SOUT" ]; then :; else
    bad "partition query failed (rc=$SRC) — not reading it as free"
    return
  fi
  POUT=$("$GPU_PY" -B - "$SOUT" <<'ULSEC_SINFO_PY'
import sys
lines = [ln.strip() for ln in sys.argv[1].splitlines() if ln.strip()]
if not lines:
    print("EMPTY")
    sys.exit(1)
ok_any = False
for ln in lines:
    parts = ln.split("|")
    if len(parts) < 6:
        print("MALFORMED_SINFO")
        sys.exit(1)
    cpus = parts[5].strip().split("/")
    if (not (len(cpus) == 4)) or not all(c.isdigit() for c in cpus):
        print("MALFORMED_CPUS")
        sys.exit(1)
    if parts[1].strip().lower() == "up":
        ok_any = True
if not ok_any:
    print("PARTITION_DOWN")
    sys.exit(1)
print("SINFO_OK")
ULSEC_SINFO_PY
)
  PRC=$?
  if [ "$PRC" = 0 ]; then
    ok "partition $SLURM_PARTITION up"
  else
    bad "partition $SLURM_PARTITION not usable: $POUT"
  fi
}

chk_free_card(){
  local NOUT NRC POUT PRC
  NOUT=$(sinfo -h -N -p "$SLURM_PARTITION" -O 'StateCompact:16,CPUsState:24,Gres:48,GresUsed:64' 2> /dev/null)
  NRC=$?
  if [ "$NRC" = 0 ]; then :; else
    bad "node query failed (rc=$NRC) — free cards not confirmed"
    return
  fi
  POUT=$("$GPU_PY" -B - "$NOUT" "$CPUS_PER_TASK" <<'ULSEC_NODES_PY'
import re, sys
raw, need_c = sys.argv[1], int(sys.argv[2])
lines = [ln for ln in raw.splitlines() if ln.strip()]
if not lines:
    print("EMPTY_NODE_LIST")
    sys.exit(1)
rx = re.compile(r"gpu(?::[A-Za-z0-9_.-]+)?:([0-9]+)")
good = 0
rows = []
for i, ln in enumerate(lines, 1):
    parts = ln.split()
    if len(parts) < 4:
        print("MALFORMED_NODE_LINE")
        sys.exit(1)
    st = parts[0].strip().lower()
    c = parts[1].split("/")
    if (not (len(c) == 4)) or not all(x.isdigit() for x in c):
        print("MALFORMED_NODE_CPUS")
        sys.exit(1)
    idle_c = int(c[1])
    tot = sum(int(m.group(1)) for m in rx.finditer(parts[2]))
    used = sum(int(m.group(1)) for m in rx.finditer(" ".join(parts[3:])))
    free = tot - used
    usable = (st in ("idle", "mix", "mixed")) and free >= 1 and idle_c >= need_c
    if usable:
        good += 1
    rows.append("node%d %s free_gpu %d/%d idle_cpu %d%s" % (i, st, free, tot, idle_c, " <- usable" if usable else ""))
for r in rows:
    print("    " + r)
print("GOOD %d %d" % (good, len(rows)))
sys.exit(0 if good >= 1 else 1)
ULSEC_NODES_PY
)
  PRC=$?
  printf '%s\n' "$POUT" | grep -v '^GOOD '
  if [ "$PRC" = 0 ]; then
    ok "a usable node has a free $GPU_GRES_NAME card and $CPUS_PER_TASK idle CPUs ($(printf '%s\n' "$POUT" | grep '^GOOD ' | tail -1))"
  else
    bad "no usable node with a free $GPU_GRES_NAME card and $CPUS_PER_TASK idle CPUs — wait and check again"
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
  Q=$(squeue -h -u "${USER:-user}" -o '%q %C %D %b' 2> /dev/null)
  QRC=$?
  if [ "$QRC" = 0 ]; then :; else
    bad "account queue query failed (rc=$QRC)"
    return
  fi
  POUT=$("$GPU_PY" -B - "$Q" "$SLURM_QOS" 1 "$CPUS_PER_TASK" "$QOS_GPU_MAX" "$QOS_CPU_MAX" <<'ULSEC_QUOTA_PY'
import re, sys
raw, qos = sys.argv[1], sys.argv[2]
req_g, req_c, max_g, max_c = (int(x) for x in sys.argv[3:7])
used_g = 0
used_c = 0
for ln in raw.splitlines():
    s = ln.strip()
    if not s:
        continue
    parts = s.split()
    if len(parts) < 4 or not parts[1].isdigit() or not parts[2].isdigit():
        print("MALFORMED_SQUEUE_LINE")
        sys.exit(1)
    n_nodes = max(1, int(parts[2]))
    tres = " ".join(parts[3:])
    if tres.lower() in ("(null)", "n/a", "none"):
        g_i = 0
    else:
        m = re.search(r"gpu(?::[A-Za-z0-9_.-]+)?[:=]([0-9]+)", tres, re.I)
        if not m:
            print("MALFORMED_SQUEUE_TRES")
            sys.exit(1)
        g_i = int(m.group(1))
    used_g += g_i * n_nodes
    if parts[0] == qos:
        used_c += int(parts[1])
if used_g + req_g > max_g:
    print("GPU_QUOTA_EXCEEDED used=%d req=%d max=%d" % (used_g, req_g, max_g))
    sys.exit(1)
if used_c + req_c > max_c:
    print("CPU_QUOTA_EXCEEDED used=%d req=%d max=%d" % (used_c, req_c, max_c))
    sys.exit(1)
print("QUOTA_OK gpu=%d+%d/%d cpu=%d+%d/%d" % (used_g, req_g, max_g, used_c, req_c, max_c))
ULSEC_QUOTA_PY
)
  PRC=$?
  if [ "$PRC" = 0 ]; then
    ok "account GPU + this job <= $QOS_GPU_MAX and CPU quota ($POUT)"
  else
    bad "account quota: $POUT"
  fi
}

do_check(){
  BAD=0
  echo "=== ulsec preflight (job $JOBNAME: 1 x $GPU_GRES_NAME, cpus $CPUS_PER_TASK, mem $MEM_LIMIT, time $TIME_LIMIT, arm $ARM) ==="
  case "$CPUS_PER_TASK" in ''|*[^0-9]*) bad "SLURM_CPUS must be digits" ;; esac
  chk_interpreter
  chk_code
  if [ "$BAD" = 0 ]; then
    chk_deadline
    chk_partition
    chk_free_card
    chk_same_name
    chk_quota
  fi
  if [ "$BAD" = 0 ]; then
    echo "CHECK_OK gpu=1 cpus=$CPUS_PER_TASK mem=$MEM_LIMIT time=$TIME_LIMIT job=$JOBNAME (not submitted; start needs --confirm-first-author-go)"
    return 0
  fi
  echo "CHECK_STOP failures=$BAD"
  return 1
}

do_unpack(){
  local T="" SRC="" f n=0
  if [ -f "$RUN_DIR/ulsec_code.tgz" ]; then
    T="$RUN_DIR/ulsec_code.tgz"; SRC="run folder"
  elif [ -f "$PWD/ulsec_code.tgz" ]; then
    T="$PWD/ulsec_code.tgz"; SRC="current folder"
  fi
  if [ -n "$T" ]; then
    mkdir -p "$CODE_ROOT"
    if tar -xzf "$T" -C "$CODE_ROOT" --no-same-owner --no-same-permissions $(code_names) 2> "$RUN_DIR/.unpack_err"; then
      echo "UNPACK_OK files=4 source=$SRC (pins are verified by check)"
      return 0
    fi
    echo "UNPACK_STOP could not extract the 4 code files from ulsec_code.tgz ($SRC)"
    return 2
  fi
  for f in $(code_names); do
    if [ -f "$CODE_ROOT/$f" ]; then n=$((n + 1)); fi
  done
  if [ "$n" = 4 ]; then
    echo "UNPACK_OK files=4 source=already present (pins are verified by check)"
    return 0
  fi
  echo "UNPACK_STOP ulsec_code.tgz not found in the run folder or the current folder — upload it first"
  return 2
}

job_body(){
  cat <<'ULSEC_JOB_BODY_EOF'
set -u
RUN_DIR="${SLURM_SUBMIT_DIR:-$PWD}"
cd "$RUN_DIR" || { echo "GATE_FAIL cannot enter the submit folder"; exit 3; }
GPU_PY="$HOME/gpu-venv/bin/python"
BENCH="code/scripts/suyoung_3d_am_benchmark.py"
JSON_REL="$OUT_REL/$ARM.json"
NPZ_REL="$OUT_REL/${ARM}_state.npz"
DONE_P="$OUT_REL/done/$ARM.done"
FAIL_P="$OUT_REL/failed/$ARM.failed"
ALOG="$OUT_REL/arm_logs/$ARM.log"
JLOG="$OUT_REL/ulsec_job.log"
JID="${SLURM_JOB_ID:-nojob}"

# never rerun over existing outputs (no automatic resubmission or rerun on any outcome)
for p in "$JSON_REL" "$NPZ_REL" "$DONE_P" "$FAIL_P" "$ALOG"; do
  if [ -e "$p" ]; then
    echo "STOP_NO_RERUN outputs already exist ($p) — this job never reruns or resubmits"
    exit 4
  fi
done
mkdir -p "$OUT_REL/done" "$OUT_REL/failed" "$OUT_REL/arm_logs" logs
say(){ printf '[%s] %s\n' "$(date -u '+%FT%TZ')" "$*" | tee -a "$JLOG"; }
gate_fail(){
  say "GATE_FAIL $*"
  printf 'arm=%s\nreason=GATE_FAIL %s\nslurm_job_id=%s\n' "$ARM" "$*" "$JID" > "$FAIL_P.tmp" && mv -f "$FAIL_P.tmp" "$FAIL_P"
  say "=== ULSEC END job=$JID class=TECH_ERROR (gate) — no automatic resubmission ==="
  exit 3
}
say "=== ULSEC START job=$JID arm=$ARM cells=8 seed=101 (development data, grid not converged) ==="

# G1 exactly one assigned GPU
IFS=, read -r -a GPUS <<< "${CUDA_VISIBLE_DEVICES:-}"
if [ "${#GPUS[@]}" = 1 ] && [ -n "${GPUS[0]:-}" ]; then
  say "G1 one assigned GPU (CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-})"
else
  gate_fail "need exactly one assigned GPU (CUDA_VISIBLE_DEVICES='${CUDA_VISIBLE_DEVICES:-}')"
fi

# G2 code pins 4/4
job_manifest > "$OUT_REL/code_manifest.sha256"
if sha256sum -c "$OUT_REL/code_manifest.sha256" > "$OUT_REL/code_check.txt" 2>&1; then
  say "G2 code pins 4/4 OK"
else
  gate_fail "code pins differ (see $OUT_REL/code_check.txt)"
fi

# G3 fixed interpreter + versions (SELF-237: shell interpreter variables are never read)
set +u
if command -v module > /dev/null 2>&1; then module load cuda/12.1 > /dev/null 2>&1; MODRC=$?; else MODRC=127; fi
if [ -f "$HOME/gpu-venv/bin/activate" ]; then . "$HOME/gpu-venv/bin/activate"; VENV_ACT=1; else VENV_ACT=0; fi
set -u
if [ -x "$GPU_PY" ]; then :; else gate_fail "fixed interpreter \$HOME/gpu-venv/bin/python missing (SELF-237)"; fi
read -r _TAG PYV NPV TIV <<< "$("$GPU_PY" -B -c "$PROBE" 2> /dev/null | grep '^ULSEC_VERSION_PROBE ' | tail -1)"
case "${PYV:-}" in 3.10.*) ;; *) gate_fail "python version differs (${PYV:-none}, want 3.10.x)" ;; esac
[ "${NPV:-}" = "$EXP_NUMPY" ] || gate_fail "numpy version differs (${NPV:-none}, want $EXP_NUMPY)"
[ "${TIV:-}" = "$EXP_TAICHI" ] || gate_fail "taichi version differs (${TIV:-none}, want $EXP_TAICHI)"
say "G3 interpreter fixed: python $PYV numpy $NPV taichi $TIV (module cuda rc $MODRC, venv activate $VENV_ACT)"

NVSMI_ROWS=$(nvidia-smi --query-gpu=name,memory.total,memory.free,driver_version --format=csv,noheader,nounits 2> /dev/null)
NVSMI_RC=$?
"$GPU_PY" -B - "$OUT_REL/env_ulsec.json" "$JID" "$ARM" "$LABEL" "${CUDA_VISIBLE_DEVICES:-}" "$MODRC" "$VENV_ACT" "$NVSMI_RC" "$NVSMI_ROWS" "${SLURM_CPUS_PER_TASK:-}" > /dev/null 2>&1 <<'ULSEC_ENV_PY'
import json, sys, time
out_p, jid, arm, lbl, cvd, modrc, vact, nvrc, nvrows, cpus = sys.argv[1:11]


def ver(m):
    try:
        mod = __import__(m)
    except Exception as e:
        return "missing:" + type(e).__name__
    v = getattr(mod, "__version__", None)
    return ".".join(str(x) for x in v) if isinstance(v, (tuple, list)) else str(v)


rows = [r.strip() for r in nvrows.splitlines() if r.strip()]
rec = {
    "label": lbl,
    "development_data_only": True,
    "grid_converged": False,
    "physics_result": False,
    "stage3_go": False,
    "three_dimensional_go": False,
    "arm": arm,
    "slurm_job_id": jid,
    "cuda_visible_devices": cvd,
    "slurm_cpus_per_task": cpus,
    "utc_time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "interpreter": "$HOME/gpu-venv/bin/python (fixed; shell interpreter variables ignored, SELF-237)",
    "python_version": sys.version.split()[0],
    "numpy_version": ver("numpy"),
    "taichi_version": ver("taichi"),
    "module_cuda_rc": int(modrc) if modrc.isdigit() else modrc,
    "venv_activated": vact == "1",
    "nvidia_smi_rc": int(nvrc) if nvrc.isdigit() else nvrc,
    "nvidia_smi_rows": len(rows),
    "nvidia_smi_row0_name_total_free_driver": [f.strip() for f in rows[0].split(",")] if rows else [],
    "note": "producer GPU cap reads nvidia-smi row 0 (W1GT-05 class); row count recorded, no VRAM gate",
}
with open(out_p, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(json.dumps(rec, indent=2, ensure_ascii=False) + "\n")
ULSEC_ENV_PY
[ -f "$OUT_REL/env_ulsec.json" ] || say "WARN environment record not written"

# U10 cuda unit
"$GPU_PY" -B "$BENCH" U10_UNIT --arch cuda --out "$OUT_REL/u10_cuda.json" > "$OUT_REL/u10_cuda.log" 2>&1
U10RC=$?
if [ "$U10RC" = 0 ] && grep -q '"U10_AM_3WAY_PASS"' "$OUT_REL/u10_cuda.json" 2> /dev/null; then
  say "U10 cuda unit OK"
else
  gate_fail "U10 cuda unit failed (rc $U10RC, see $OUT_REL/u10_cuda.log)"
fi

# producer: Wave 1F 8c s101 common arguments; only --name / --out / --save-state / --label differ
say "RUN_3WAY start arm=$ARM"
T0=$(date +%s)
RSS_OUT=$("$GPU_PY" -B - "$BENCH" "$ALOG" RUN_3WAY \
  --name "$ARM" --out "$JSON_REL" --save-state "$NPZ_REL" \
  --am-model full_mpm --dens-gen lab20261014 \
  --lx 20.0 --ly 20.0 --lz 18.0 --d-am 6.0 --d-se 1.0 --am-wt 0.8 --n-am 16 \
  --mu-se-se 0.0 --mu-am-se 0.25 --mu-am-am 0.25 \
  --platen-mach 0.0025 --cells 8 --grid-origin-shift 0.0 0.0 0.0 --seed 101 \
  --target-gpa 0.3 --damp-load-dev 0.0 --damp-unload 0.05 \
  --voxel-downsample 1 --max-load-steps 480000 \
  --label "$LABEL" --arch cuda \
  --floor-bc k_floor --lid-bc linear --lid-control two_stage_servo \
  --lid-slow-trigger-frac 0.75 --lid-slow-factor 0.25 --lid-servo-kp 0.5 <<'ULSEC_EXEC_PY'
import resource, subprocess, sys
bench, log_p = sys.argv[1], sys.argv[2]
cmd = [sys.executable, "-B", bench] + sys.argv[3:]
with open(log_p, "wb") as lf:
    p = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT)
rss_kb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
print("%d %d" % (p.returncode, rss_kb))
ULSEC_EXEC_PY
)
T1=$(date +%s)
read -r PRC RSS_KB <<< "$RSS_OUT"
PRC="${PRC:-99}"
RSS_KB="${RSS_KB:-0}"
WALL=$((T1 - T0))

VER_OUT=$("$GPU_PY" -B - "$JSON_REL" "$NPZ_REL" "$ARM" "$PRC" <<'ULSEC_VER_PY'
import hashlib, json, math, sys


def _pairs(ps):
    d = {}
    for k, v in ps:
        if k in d:
            raise ValueError("dup_key")
        d[k] = v
    return d


def _bad_const(_s):
    raise ValueError("nonfinite_const")


def _fin(s):
    v = float(s)
    if not math.isfinite(v):
        raise ValueError("nonfinite_float")
    return v


jp, np_p, arm, rc_s = sys.argv[1:5]
if rc_s not in ("0", "1"):
    print("producer_rc_" + rc_s)
    sys.exit(1)
try:
    raw = open(jp, "rb").read()
except OSError:
    print("missing_receipt")
    sys.exit(1)
try:
    rec = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs, parse_constant=_bad_const, parse_float=_fin)
except Exception:
    print("receipt_not_strict_json")
    sys.exit(1)
if (not isinstance(rec, dict)) or (not (rec.get("name") == arm)) or (rec.get("physics_result") is not False):
    print("receipt_identity_mismatch")
    sys.exit(1)
h = hashlib.sha256()
n = 0
try:
    with open(np_p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1048576), b""):
            h.update(chunk)
            n += len(chunk)
except OSError:
    print("missing_state_npz")
    sys.exit(1)
if n <= 0:
    print("empty_state_npz")
    sys.exit(1)
if not (rec.get("state_npz_sha256") == h.hexdigest()):
    print("state_npz_sha256_not_receipt")
    sys.exit(1)
print("%s %d %s" % (hashlib.sha256(raw).hexdigest(), n, h.hexdigest()))
ULSEC_VER_PY
)
VER_RC=$?
if [ "$VER_RC" = 0 ]; then
  read -r JSHA NSZ NSHA <<< "$VER_OUT"
  printf 'arm=%s\nrc=%s\nwall_s=%s\nru_maxrss_kb=%s\njson_sha256=%s\nnpz_bytes=%s\nnpz_sha256=%s\nslurm_job_id=%s\n' \
    "$ARM" "$PRC" "$WALL" "$RSS_KB" "$JSHA" "$NSZ" "$NSHA" "$JID" > "$DONE_P.tmp" && mv -f "$DONE_P.tmp" "$DONE_P"
  say "DONE arm=$ARM rc=$PRC wall_s=$WALL ru_maxrss_kb=$RSS_KB npz_bytes=$NSZ"
else
  printf 'arm=%s\nrc=%s\nwall_s=%s\nru_maxrss_kb=%s\nreason=%s\nslurm_job_id=%s\n' \
    "$ARM" "$PRC" "$WALL" "$RSS_KB" "$VER_OUT" "$JID" > "$FAIL_P.tmp" && mv -f "$FAIL_P.tmp" "$FAIL_P"
  say "FAILED arm=$ARM rc=$PRC reason=$VER_OUT wall_s=$WALL"
fi

say "end check (files only; written before launch)"
bash "$RUN_DIR/ulsec_run.sh" endcheck --files-only 2>&1 | tee -a "$JLOG"
ERC=${PIPESTATUS[0]}
say "=== ULSEC END job=$JID end_rc=$ERC — no automatic resubmission ==="
exit "$ERC"
ULSEC_JOB_BODY_EOF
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
      "#SBATCH --gres=gpu:$GPU_GRES_NAME:1" \
      "#SBATCH --cpus-per-task=$CPUS_PER_TASK" \
      "#SBATCH --mem=$MEM_LIMIT" \
      "#SBATCH --time=$TIME_LIMIT" \
      "#SBATCH --output=logs/%x_%j.out" \
      "#SBATCH --no-requeue" \
      "# ulsec_job.sbatch — written by ulsec_run.sh start: one arm, one GPU, never reruns or resubmits" \
      "ARM=\"$ARM\"" \
      "LABEL=\"$LABEL\"" \
      "OUT_REL=\"$OUT_REL\"" \
      "EXP_NUMPY=\"$EXP_NUMPY\"" \
      "EXP_TAICHI=\"$EXP_TAICHI\""
    printf "PROBE='%s'\n" "$PROBE"
    printf '%s\n' "job_manifest(){" "cat <<'ULSEC_JOB_PINS_EOF'"
    code_manifest
    printf '%s\n' "ULSEC_JOB_PINS_EOF" "}"
    job_body
  } > "$SB.tmp" && mv -f "$SB.tmp" "$SB"
}

do_start(){
  local CONF_GO=0 arg p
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
    echo "STOP a job was already submitted from this folder (ulsec_jobid.txt) — no resubmission; a new run needs a new RUN_DIR and a first-author decision"
    return 1
  fi
  for p in "$OUT_DIR/$ARM.json" "$OUT_DIR/${ARM}_state.npz" "$OUT_DIR/done/$ARM.done" "$OUT_DIR/failed/$ARM.failed" "$OUT_DIR/arm_logs/$ARM.log"; do
    if [ -e "$p" ]; then
      echo "STOP outputs already exist in $OUT_REL — no resubmission; a new run needs a new RUN_DIR and a first-author decision"
      return 1
    fi
  done
  do_check || return 1
  mkdir -p "$RUN_DIR/logs" "$OUT_DIR"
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
  echo "SUBMITTED job=$JID name=$JOBNAME gpu=1 time=$TIME_LIMIT mem=$MEM_LIMIT (no automatic resubmission)"
  echo "  next: bash ulsec_run.sh watch   (= watch -n 30 bash ulsec_run.sh status)"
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
  "$GPU_PY" -B - "$RUN_DIR" "$1" "$2" "$3" "$4" "$ARM" "$LABEL" <<'ULSEC_END_PY'
import hashlib, json, math, sys, time
from pathlib import Path

run_dir = Path(sys.argv[1])
mode, qstate, astate, jid, arm, label = sys.argv[2:8]
OUT = "out_ulsec"
TIME_LIMIT_S = 43200
VERDICT_KEYS = ("real_load_reached", "u4_unload_clean", "finite_ok", "detach_ok",
                "stabilization_complete", "recontact_free", "u4_real_load_verified")
RECONTACT_ONLY = {"real_load_reached": True, "u4_unload_clean": True, "finite_ok": True,
                  "stabilization_complete": True, "recontact_free": False, "detach_ok": False,
                  "u4_real_load_verified": False}
EXPECT_INT = {"cells_per_d_se": 8, "seed": 101}
EXPECT_STR = {
    "pack_sha256": "60db4631a7c5ad7dd25ceee275b4b3ae7f901d59349014d1583edbccf68bb23c",
    "bc_fix_generation": "w1f_route_ii_bc_v2",
    "am_model": "full_mpm",
    "dens_gen": "lab20261014",
    "arch": "cuda",
    "lid_control": "two_stage_servo",
    "floor_bc": "k_floor",
    "lid_bc": "linear",
}
EXPECT_NUM = {"platen_mach": 0.0025, "mu_am_se": 0.25, "mu_am_am": 0.25, "mu_se_se": 0.0, "target_gpa": 0.3}
RUNNING = ("PENDING", "RUNNING", "REQUEUED", "RESIZING", "SUSPENDED", "COMPLETING", "CONFIGURING",
           "STAGE_OUT", "SIGNALING", "REQUEUE_HOLD", "REQUEUE_FED")
RCS = {"PASS": 0, "TECH_ERROR": 1, "UNLOAD_RECONTACT_HOLD": 10, "TIME_LIMIT_CUT": 11, "NOT_FINISHED": 12}
MARKS = {
    "PASS": "통과 — 개발 자료 · 격자 미수렴 · 물리 판정 아님",
    "UNLOAD_RECONTACT_HOLD": "탈압 재접촉 — 결과 보존 · 다시 내지 않음 · 탈압 쪽 관측값 = UNLOAD_RECONTACT_HOLD",
    "TIME_LIMIT_CUT": "시간 제한 끊김 (12 h) — 다시 내지 않음 · 남은 출력은 보존",
    "TECH_ERROR": "기술 오류 — 다시 내지 않음 · 1저자 판단",
    "NOT_FINISHED": "아직 끝나지 않음 (큐에 있음 또는 확인 못 함)",
}
CRITERIA = [
    "producer rc 0 (done marker rc=0)",
    "status == AM_3WAY_PASS",
    "reached_target is true",
    "detached is true",
    "detach_stabilization_complete is true",
    "recontact_after_detach is false (true: keep the result, mark 탈압 재접촉 = UNLOAD_RECONTACT_HOLD)",
    "state npz sha256 == receipt state_npz_sha256 (npz stays on the server)",
    "finished within 12 h (otherwise 시간 제한 끊김 = TIME_LIMIT_CUT, no resubmission)",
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


def is_hex64(s):
    return isinstance(s, str) and len(s) == 64 and all(c in "0123456789abcdef" for c in s)


def is_digits(s):
    return isinstance(s, str) and s.isascii() and s.isdigit()


def evaluate_files():
    rs = []
    info = {}
    out = run_dir / OUT
    done_p = out / "done" / (arm + ".done")
    fail_p = out / "failed" / (arm + ".failed")
    json_p = out / (arm + ".json")
    npz_rel = OUT + "/" + arm + "_state.npz"
    npz_p = run_dir / npz_rel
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
    for k in ("arm", "rc", "wall_s", "ru_maxrss_kb", "json_sha256", "npz_bytes", "npz_sha256"):
        if k not in m:
            rs.append("done_marker_missing:" + k)
    if rs:
        return "TECH_ERROR", rs, info
    if not (m["arm"] == arm):
        rs.append("done_marker_arm_mismatch")
    rc = m["rc"]
    if rc not in ("0", "1"):
        rs.append("done_marker_rc_not_0_or_1")
    if not is_digits(m["wall_s"]):
        rs.append("done_marker_wall_s_not_digits")
    elif int(m["wall_s"]) > TIME_LIMIT_S:
        rs.append("wall_s_over_12h")
    if not (is_digits(m["ru_maxrss_kb"]) and int(m["ru_maxrss_kb"]) > 0):
        rs.append("done_marker_ru_maxrss_invalid")
    if not is_hex64(m["json_sha256"]):
        rs.append("done_marker_json_sha256_invalid")
    if not is_hex64(m["npz_sha256"]):
        rs.append("done_marker_npz_sha256_invalid")
    if not (is_digits(m["npz_bytes"]) and int(m["npz_bytes"]) > 0):
        rs.append("done_marker_npz_bytes_invalid")
    if rs:
        return "TECH_ERROR", rs, info
    info["wall_s"] = int(m["wall_s"])
    info["ru_maxrss_kb"] = int(m["ru_maxrss_kb"])
    if not json_p.is_file():
        rs.append("receipt_missing")
        return "TECH_ERROR", rs, info
    raw = json_p.read_bytes()
    jsha = hashlib.sha256(raw).hexdigest()
    info["receipt_sha256"] = jsha
    if not (jsha == m["json_sha256"]):
        rs.append("receipt_sha256_not_marker")
    try:
        rec = strict_json(raw)
    except Exception:
        rs.append("receipt_not_strict_json")
        return "TECH_ERROR", rs, info
    if not isinstance(rec, dict):
        rs.append("receipt_not_object")
        return "TECH_ERROR", rs, info
    if not npz_p.is_file():
        rs.append("state_npz_missing")
    else:
        sz = npz_p.stat().st_size
        nsha = sha_file(npz_p)
        info["state_npz_bytes"] = sz
        info["state_npz_sha256"] = nsha
        if not (sz == int(m["npz_bytes"])):
            rs.append("state_npz_bytes_not_marker")
        if not (nsha == m["npz_sha256"]):
            rs.append("state_npz_sha256_not_marker")
        if not (rec.get("state_npz_sha256") == nsha):
            rs.append("state_npz_sha256_not_receipt")
    if not (rec.get("name") == arm):
        rs.append("receipt_name_mismatch")
    if not (rec.get("label") == label):
        rs.append("receipt_label_mismatch")
    if not (rec.get("save_state_path") == npz_rel):
        rs.append("receipt_save_state_path_mismatch")
    for k in ("physics_result", "stage3_go", "three_dimensional_go"):
        if (k not in rec) or (rec[k] is not False):
            rs.append("receipt_" + k + "_not_false")
    for k, want in EXPECT_INT.items():
        v = rec.get(k)
        if not ((type(v) is int) and v == want):
            rs.append("receipt_binding:" + k)
    for k, want in EXPECT_STR.items():
        v = rec.get(k)
        if not (isinstance(v, str) and v == want):
            rs.append("receipt_binding:" + k)
    for k, want in EXPECT_NUM.items():
        v = rec.get(k)
        if not (isinstance(v, (int, float)) and (not isinstance(v, bool)) and float(v) == want):
            rs.append("receipt_binding:" + k)
    nf = rec.get("nonfinite_count")
    if not ((type(nf) is int) and nf == 0):
        rs.append("nonfinite_count_not_0")
    for k in ("reached_target", "detached", "detach_stabilization_complete"):
        if rec.get(k) is not True:
            rs.append(k + "_not_true")
    rcd = rec.get("recontact_after_detach")
    if not isinstance(rcd, bool):
        rs.append("recontact_after_detach_not_bool")
    cnt = rec.get("recontact_event_count")
    if not ((type(cnt) is int) and cnt >= 0):
        rs.append("recontact_event_count_invalid")
    status = rec.get("status")
    if status not in ("AM_3WAY_PASS", "AM_3WAY_INCOMPLETE"):
        rs.append("status_unknown")
    verdict = rec.get("verdict")
    vals = {}
    if not isinstance(verdict, dict):
        rs.append("verdict_missing")
    else:
        for k in VERDICT_KEYS:
            if not isinstance(verdict.get(k), bool):
                rs.append("verdict_key_invalid:" + k)
            else:
                vals[k] = verdict[k]
    if rs:
        return "TECH_ERROR", rs, info
    det = rec["detached"]
    stab = rec["detach_stabilization_complete"]
    inc = []
    if not (vals["u4_real_load_verified"] == (vals["real_load_reached"] and vals["u4_unload_clean"] and vals["finite_ok"] and vals["detach_ok"])):
        inc.append("u4_real_load_verified")
    if not (vals["detach_ok"] == (det and stab and (not rcd))):
        inc.append("detach_ok")
    if not (vals["stabilization_complete"] == stab):
        inc.append("stabilization_complete")
    if not (vals["recontact_free"] == (not rcd)):
        inc.append("recontact_free")
    if not (vals["finite_ok"] == (nf == 0)):
        inc.append("finite_ok")
    if not (rcd == (cnt >= 1)):
        inc.append("recontact_event_count")
    if not ((status == "AM_3WAY_PASS") == vals["u4_real_load_verified"]):
        inc.append("status_vs_u4_real_load_verified")
    if inc:
        rs.append("receipt_inconsistent:" + "|".join(inc))
        return "TECH_ERROR", rs, info
    for k in ("run_s", "steps_load", "springback_pct"):
        v = rec.get(k)
        if isinstance(v, (int, float)) and (not isinstance(v, bool)):
            info[k] = v
    if rc == "0":
        if status == "AM_3WAY_PASS" and rcd is False and cnt == 0 and all(vals[k] for k in VERDICT_KEYS):
            return "PASS", rs, info
        rs.append("rc_0_but_not_a_clean_pass")
        return "TECH_ERROR", rs, info
    mism = [k for k, want in RECONTACT_ONLY.items() if vals[k] is not want]
    if status == "AM_3WAY_INCOMPLETE" and rcd is True and cnt >= 1 and not mism:
        return "UNLOAD_RECONTACT_HOLD", rs, info
    rs.append("rc_1_but_not_recontact_only" + ((":" + "|".join(mism)) if mism else ""))
    return "TECH_ERROR", rs, info


files_cls, files_rs, info = evaluate_files()
reasons = list(files_rs)
a = astate.strip().upper()
if mode == "files":
    cls = files_cls
elif qstate == "listed" or a in RUNNING:
    cls = "NOT_FINISHED"
    reasons = ["job_still_in_queue_or_running"]
elif a.startswith("TIMEOUT"):
    cls = "TIME_LIMIT_CUT"
    reasons = ["accounting_state_TIMEOUT"] + files_rs
elif qstate == "unknown" and a == "" and ("no_done_marker" in files_rs):
    cls = "NOT_FINISHED"
    reasons = ["queue_and_accounting_unknown"]
else:
    cls = files_cls
    if a and a not in ("COMPLETED", "FAILED"):
        reasons.append("accounting_state_" + a)
end_rc = RCS[cls]
out_rec = {
    "gate": "ULSEC_END_CHECK",
    "label": label,
    "arm": arm,
    "class": cls,
    "mark": MARKS[cls],
    "end_rc": end_rc,
    "mode": mode,
    "queue_state": qstate,
    "accounting_state": a,
    "slurm_job_id": jid,
    "files_class": files_cls,
    "reasons": reasons,
    "info": info,
    "criteria": CRITERIA,
    "auto_resubmit": False,
    "auto_rerun_on_recontact": False,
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
    p = run_dir / OUT / "end_check.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(out_rec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    tmp.replace(p)
print("END_CLASS=%s end_rc=%d reasons=%d mode=%s" % (cls, end_rc, len(reasons), mode))
print("  mark: " + MARKS[cls])
for r in reasons[:20]:
    print("  reason: " + r)
sys.exit(end_rc)
ULSEC_END_PY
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
    run_endcheck files none "" ""
    return $?
  fi
  read_job_state
  if [ -z "$JID" ]; then
    echo "END_CLASS=NOT_FINISHED end_rc=12 reasons=1 mode=full"
    echo "  reason: no job submitted from this folder yet (nothing written)"
    return 12
  fi
  run_endcheck full "$QSTATE" "$ASTATE" "$JID"
}

do_status(){
  echo "=== ulsec status $(date -u '+%FT%TZ') (job name $JOBNAME, arm $ARM) ==="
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
  if [ -f "$OUT_DIR/ulsec_job.log" ]; then
    echo "STAGE $(tail -n 1 "$OUT_DIR/ulsec_job.log")"
  fi
  if [ -f "$OUT_DIR/arm_logs/$ARM.log" ]; then
    local SZ MT NOW
    SZ=$(stat -c '%s' "$OUT_DIR/arm_logs/$ARM.log" 2> /dev/null)
    MT=$(stat -c '%Y' "$OUT_DIR/arm_logs/$ARM.log" 2> /dev/null)
    NOW=$(date +%s)
    echo "ARM_LOG bytes=${SZ:-?} age_s=$(( ${NOW:-0} - ${MT:-0} ))"
  fi
  if [ -x "$GPU_PY" ]; then
    run_endcheck status "$QSTATE" "$ASTATE" "$JID"
  else
    echo "END_CLASS unknown (fixed interpreter missing)"
  fi
  return 0
}

do_watch(){
  cd "$RUN_DIR" || return 2
  exec watch -n 30 bash ulsec_run.sh status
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
  echo "  the files stay on the server; first author decides, then: bash ulsec_run.sh collect"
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
    echo "COLLECT_STOP no submitted job id in this folder (ulsec_jobid.txt)"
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
  STAGE="$RUN_DIR/collect_$JID"
  TGZ="$RUN_DIR/ulsec_return_$JID.tgz"
  TGZ_TMP="$RUN_DIR/.ulsec_return_$JID.tgz.part"
  LIST="$RUN_DIR/.collect_list_$JID"
  HYG_OUT="$RUN_DIR/.collect_hygiene_$JID.json"
  local END_OUT ERC
  END_OUT=$(run_endcheck collect "$QSTATE" "$ASTATE" "$JID")
  ERC=$?
  printf '%s\n' "$END_OUT" | head -1
  case "$ERC" in 0|1|10|11) ;; *) echo "COLLECT_STOP end check returned $ERC"; return 2 ;; esac

  rm -rf "$STAGE"
  rm -f "$TGZ_TMP" "$LIST" "$HYG_OUT"
  mkdir -p "$STAGE/$OUT_REL/done" "$STAGE/$OUT_REL/failed" "$STAGE/$OUT_REL/arm_logs"
  for f in "$OUT_REL/$ARM.json" "$OUT_REL/done/$ARM.done" "$OUT_REL/failed/$ARM.failed" "$OUT_REL/end_check.json" \
           "$OUT_REL/env_ulsec.json" "$OUT_REL/ulsec_job.log" "$OUT_REL/arm_logs/$ARM.log" "$OUT_REL/u10_cuda.json" \
           "$OUT_REL/u10_cuda.log" "$OUT_REL/code_manifest.sha256" "$OUT_REL/code_check.txt" "$SB_NAME" "ulsec_jobid.txt"; do
    if [ -f "$RUN_DIR/$f" ]; then cp "$RUN_DIR/$f" "$STAGE/$f"; fi
  done
  rmdir "$STAGE/$OUT_REL/failed" "$STAGE/$OUT_REL/done" "$STAGE/$OUT_REL/arm_logs" 2> /dev/null
  sacct -j "$JID" -n -P -o JobID,JobName,State,Elapsed,Timelimit,ExitCode,AllocTRES 2> /dev/null | sed 's/ by [0-9][0-9]*//' > "$STAGE/sacct_$JID.txt"

  # layer 1: the pinned hygiene tool on the staged tree (forbidden aliases / paths, CR, BOM)
  "$GPU_PY" -B "$CODE_ROOT/scripts/suyoung_3d_wave1g.py" HYGIENE_CHECK --root "$STAGE" > "$HYG_OUT" 2>&1
  if [ "$?" = 0 ]; then :; else
    collect_refuse "tree hygiene check" "$(hyg_kinds "$HYG_OUT")"
    return 2
  fi
  # layer 2: records + runtime identity (account, host, home, run folder) over every staged file
  local PREP PRC CLS
  PREP=$("$GPU_PY" -B - "$STAGE" "$RUN_DIR" "$CODE_ROOT/scripts" "$JID" "$ARM" "$LABEL" "$JOBNAME" "$LIST" <<'ULSEC_PREP_PY'
import hashlib, json, os, re, socket, sys, time
from pathlib import Path

stage, run_dir, code_scripts, jid, arm, label, jobname, list_path = sys.argv[1:9]
stage = Path(stage)
run_dir = Path(run_dir)
sys.path.insert(0, code_scripts)
import suyoung_3d_wave1g as w1g  # noqa: E402

rx = w1g._FORBIDDEN_HYGIENE_RE


def sha_file(p):
    h = hashlib.sha256()
    n = 0
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1048576), b""):
            h.update(chunk)
            n += len(chunk)
    return h.hexdigest(), n


ec = json.loads((run_dir / "out_ulsec" / "end_check.json").read_text(encoding="utf-8"))
cls = str(ec.get("class"))
npz_rel = "out_ulsec/" + arm + "_state.npz"
npz_p = run_dir / npz_rel
rec_sha = ""
jp = run_dir / "out_ulsec" / (arm + ".json")
if jp.is_file():
    try:
        r = json.loads(jp.read_text(encoding="utf-8"))
        v = r.get("state_npz_sha256") if isinstance(r, dict) else None
        rec_sha = v if isinstance(v, str) else ""
    except Exception:
        rec_sha = "unreadable"
lines = ["arm=" + arm, "npz_rel=" + npz_rel]
if npz_p.is_file():
    h, n = sha_file(npz_p)
    lines += ["present=yes", "npz_bytes=%d" % n, "npz_sha256=" + h,
              "receipt_state_npz_sha256=" + rec_sha, "match=" + ("yes" if h == rec_sha else "no")]
else:
    lines += ["present=no", "receipt_state_npz_sha256=" + rec_sha, "match=no"]
lines.append("note=the state npz stays on the server; only its sha256 is recorded here")
(stage / "state_npz_record.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
so_rel = "logs/%s_%s.out" % (jobname, jid)
so_p = run_dir / so_rel
sl = ["slurm_stdout=" + so_rel]
if so_p.is_file():
    h, n = sha_file(so_p)
    sl += ["present=yes", "bytes=%d" % n, "sha256=" + h]
else:
    sl += ["present=no"]
sl.append("note=the Slurm stdout stays on the server; our stage lines are in out_ulsec/ulsec_job.log")
(stage / "slurm_stdout_record.txt").write_text("\n".join(sl) + "\n", encoding="utf-8", newline="\n")


def staged():
    return sorted((p for p in stage.rglob("*") if p.is_file()), key=lambda q: q.relative_to(stage).as_posix())


man = {
    "gate": "ULSEC_COLLECT",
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
    "auto_resubmit": False,
    "files": [],
    "utc_time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
}
for p in staged():
    h, n = sha_file(p)
    man["files"].append({"path": p.relative_to(stage).as_posix(), "bytes": n, "sha256": h})
(stage / "collect_manifest.json").write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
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
viol = []
files = staged()
for p in files:
    rel = p.relative_to(stage).as_posix()
    raw = p.read_bytes()
    txt = raw.decode("utf-8", errors="ignore")
    if b"\r" in raw:
        viol.append("cr:" + rel)
    if raw.startswith(b"\xef\xbb\xbf"):
        viol.append("bom:" + rel)
    if rx.search(rel) or rx.search(txt):
        viol.append("forbidden:" + rel)
    if any(r.search(txt) or r.search(rel) for r in name_rx) or any((t in txt) or (t in rel) for t in path_toks):
        viol.append("identity:" + rel)
    if rel.endswith(".npz"):
        viol.append("npz_in_stage:" + rel)
if viol:
    for v in viol[:40]:
        print(v)
    sys.exit(2)
with open(list_path, "w", encoding="utf-8", newline="\n") as fh:
    for p in files:
        fh.write(p.relative_to(stage).as_posix() + "\n")
print("PREP_OK files=%d class=%s" % (len(files), cls))
ULSEC_PREP_PY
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
  HOUT=$("$GPU_PY" -B - "$TGZ_TMP" "$LIST" <<'ULSEC_TARHDR_PY'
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
    if m.name.endswith(".npz"):
        bad.append("header:npz_member")
if bad:
    for b in sorted(set(bad)):
        print(b)
    sys.exit(2)
print("TAR_HEADERS_OK members=%d" % len(mems))
ULSEC_TARHDR_PY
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
  echo "COLLECTED_OK tgz=ulsec_return_$JID.tgz sha256=$TSHA class=${CLS:-unknown} files=$N (state npz stays on the server; sha256 in state_npz_record.txt)"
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
    echo "Usage: bash ulsec_run.sh {unpack|check|start --confirm-first-author-go|status|watch|endcheck [--files-only]|collect|stop --confirm-first-author-stop}"
    exit 1
    ;;
esac
