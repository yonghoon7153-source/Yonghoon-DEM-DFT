#!/bin/bash
# w1g_run.sh — Suyoung 3D Wave 1G host-agnostic de-identified runner (v2.2, zero aliases/paths/accounts)
#   Usage:
#     bash w1g_run.sh check
#     bash w1g_run.sh start-stage1 --confirm-first-author-go
#     bash w1g_run.sh start-stage2 --confirm-stage1-go --confirm-first-author-go --stage1-verdict <json>
#     bash w1g_run.sh status
#     bash w1g_run.sh bundle
#     bash w1g_run.sh bundle-partial
#     bash w1g_run.sh post-cpu-check <10c_compacted|10c_layer2|12c_compacted|12c_layer2>
#
#   Environment variables (all host-agnostic):
#     RUN_DIR, CODE_ROOT, OUT_DIR, PY_VENV (required), SLURM_PARTITION (default rtx3090),
#     SLURM_QOS (default rtx3090-5), GPU_GRES_NAME (default rtx3090), GPU_LANES (2 or 3, default 2),
#     QOS_GPU_MAX (default 5), QOS_CPU_MAX (default 100), TIME_LIMIT (default 36:00:00),
#     ASSIGNED_GPU_IDS (optional comma-separated device IDs/UUIDs for W1G-06 VRAM check).
set -u

RUN_DIR="${RUN_DIR:-$(cd "$(dirname "$0")" && pwd)}"
CODE_ROOT="${CODE_ROOT:-$RUN_DIR/code}"
OUT_DIR="${OUT_DIR:-$RUN_DIR/out_wave1g}"
PY_VENV="${PY_VENV:-}"
SLURM_PARTITION="${SLURM_PARTITION:-rtx3090}"
SLURM_QOS="${SLURM_QOS:-rtx3090-5}"
GPU_GRES_NAME="${GPU_GRES_NAME:-rtx3090}"
GPU_LANES="${GPU_LANES:-2}"
QOS_GPU_MAX="${QOS_GPU_MAX:-5}"
QOS_CPU_MAX="${QOS_CPU_MAX:-100}"
TIME_LIMIT="${TIME_LIMIT:-36:00:00}"
ASSIGNED_GPU_IDS="${ASSIGNED_GPU_IDS:-${CUDA_VISIBLE_DEVICES:-}}"
JOBNAME="${JOBNAME:-w1g_s1}"
LABEL="DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014"
BAD=0

ok(){ echo "  OK $*"; }
bad(){ echo "  FAIL $*"; BAD=$((BAD + 1)); }

resolve_lane_resources(){
  case "$GPU_LANES" in
    2)
      CPUS_PER_TASK="${SLURM_CPUS:-40}"
      MEM_LIMIT="${SLURM_MEM:-96G}"
      ;;
    3)
      CPUS_PER_TASK="${SLURM_CPUS:-60}"
      MEM_LIMIT="${SLURM_MEM:-128G}"
      ;;
    *)
      CPUS_PER_TASK=0
      MEM_LIMIT=0G
      bad "GPU_LANES must be 2 or 3 (got '$GPU_LANES')"
      ;;
  esac
}

chk_python_and_code(){
  if [ -n "$PY_VENV" ] && [ -x "$PY_VENV" ]; then
    ok "PY_VENV executable"
  else
    bad "PY_VENV unset or not executable"
    return
  fi
  if [ -f "$CODE_ROOT/scripts/suyoung_3d_wave1g.py" ] && [ -f "$CODE_ROOT/scripts/suyoung_3d_am_benchmark.py" ]; then
    ok "Wave 1G and locked producer scripts present"
  else
    bad "Missing scripts under CODE_ROOT/scripts"
    return
  fi
  if "$PY_VENV" -c 'import os, sys; cr = os.path.realpath(sys.argv[1]); od = os.path.realpath(sys.argv[2]); sys.exit(1 if (od == cr or od.startswith(cr + os.sep)) else 0)' "$CODE_ROOT" "$OUT_DIR"; then
    ok "OUT_DIR is outside CODE_ROOT"
  else
    bad "OUT_DIR must be outside CODE_ROOT"
  fi
  local CHK_OUT CHK_RC
  CHK_OUT=$("$PY_VENV" "$CODE_ROOT/scripts/suyoung_3d_wave1g.py" --check-w1g 2>&1)
  CHK_RC=$?
  if [ "$CHK_RC" = 0 ] && printf '%s\n' "$CHK_OUT" | grep -q '"CHECK_W1G_OK"'; then
    ok "suyoung_3d_wave1g.py --check-w1g passed (producer pins 3/3 locked)"
  else
    bad "suyoung_3d_wave1g.py --check-w1g failed (rc=$CHK_RC)"
  fi
}

chk_slurm_queue_and_nodes(){
  local SINFO_OUT SINFO_RC SQUEUE_DUP DUP_RC SQUEUE_Q Q_RC PARSE_OUT PARSE_RC
  SINFO_OUT=$(sinfo -h -p "$SLURM_PARTITION" -o '%P|%a|%l|%D|%t|%C' 2>&1)
  SINFO_RC=$?
  if [ "$SINFO_RC" = 0 ] && [ -n "$SINFO_OUT" ]; then
    PARSE_OUT=$("$PY_VENV" - "$SINFO_OUT" <<'W1G_SINFO_PY'
import sys
lines = [ln.strip() for ln in sys.argv[1].splitlines() if ln.strip()]
if not lines:
    print("EMPTY"); sys.exit(1)
ok_any = False
for ln in lines:
    parts = ln.split("|")
    if len(parts) < 6:
        print("MALFORMED_SINFO"); sys.exit(1)
    avail = parts[1].strip().lower()
    cpus = parts[5].strip().split("/")
    if (not (len(cpus) == 4)) or not all(c.isdigit() for c in cpus):
        print("MALFORMED_CPUS"); sys.exit(1)
    if avail == "up":
        ok_any = True
if not ok_any:
    print("PARTITION_DOWN"); sys.exit(1)
print("SINFO_OK")
W1G_SINFO_PY
)
    PARSE_RC=$?
    if [ "$PARSE_RC" = 0 ]; then
      ok "sinfo ($SLURM_PARTITION) active and valid"
    else
      bad "sinfo ($SLURM_PARTITION) invalid: $PARSE_OUT"
    fi
  else
    bad "sinfo failed (rc=$SINFO_RC)"
  fi

  SQUEUE_DUP=$(squeue -h -u "${USER:-user}" -n "$JOBNAME" -o '%i' 2>&1)
  DUP_RC=$?
  if [ "$DUP_RC" = 0 ]; then
    if [ -z "$SQUEUE_DUP" ]; then
      ok "no duplicate job named $JOBNAME"
    else
      bad "duplicate job named $JOBNAME already in queue"
    fi
  else
    bad "squeue duplicate check failed (rc=$DUP_RC)"
  fi

  SQUEUE_Q=$(squeue -h -u "${USER:-user}" -o '%q %C %b' 2>&1)
  Q_RC=$?
  if [ "$Q_RC" = 0 ]; then
    PARSE_OUT=$("$PY_VENV" - "$SQUEUE_Q" "$SLURM_QOS" "$GPU_LANES" "$CPUS_PER_TASK" "$QOS_GPU_MAX" "$QOS_CPU_MAX" <<'W1G_SQUEUE_PY'
import re, sys
raw, qos, req_g, req_c, max_g, max_c = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
used_g = 0
used_c = 0
for ln in raw.splitlines():
    s = ln.strip()
    if not s:
        continue
    parts = s.split()
    if len(parts) < 3 or not parts[1].isdigit():
        print("MALFORMED_SQUEUE_LINE")
        sys.exit(1)
    q_i = parts[0]
    c_i = int(parts[1])
    tres = " ".join(parts[2:])
    if tres.lower() in ("(null)", "n/a", "none"):
        g_i = 0
    else:
        m = re.search(r"gpu(?::[A-Za-z0-9_.-]+)?[:=]([0-9]+)", tres, re.I)
        if not m:
            print("MALFORMED_SQUEUE_TRES")
            sys.exit(1)
        g_i = int(m.group(1))
    used_g += g_i
    if q_i == qos:
        used_c += c_i
if used_g + req_g > max_g:
    print(f"GPU_QUOTA_EXCEEDED used={used_g} req={req_g} max={max_g}")
    sys.exit(1)
if used_c + req_c > max_c:
    print(f"CPU_QUOTA_EXCEEDED used={used_c} req={req_c} max={max_c}")
    sys.exit(1)
print(f"QUOTA_OK gpu={used_g}+{req_g}/{max_g} cpu={used_c}+{req_c}/{max_c}")
W1G_SQUEUE_PY
)
    PARSE_RC=$?
    if [ "$PARSE_RC" = 0 ]; then
      ok "Slurm quota valid ($PARSE_OUT)"
    else
      bad "Slurm quota/parse failure: $PARSE_OUT"
    fi
  else
    bad "squeue quota check failed (rc=$Q_RC)"
  fi
}

chk_assigned_vram(){
  local STAGE_MAX_CELLS="${1:-12}"
  if [ -z "$ASSIGNED_GPU_IDS" ]; then
    ok "ASSIGNED_GPU_IDS unset on submit host (W1G-06 VRAM check enforced on compute node per CUDA_VISIBLE_DEVICES)"
    return
  fi
  local NVSMI_OUT NVSMI_RC dev VOUT VRC
  NVSMI_OUT=$(nvidia-smi --query-gpu=index,uuid,memory.total,memory.free --format=csv,noheader,nounits 2>&1)
  NVSMI_RC=$?
  if [ "$NVSMI_RC" = 0 ] && [ -n "$NVSMI_OUT" ]; then
    :
  else
    bad "nvidia-smi query failed (rc=$NVSMI_RC)"
    return
  fi
  local IFS_OLD="$IFS"
  IFS=,
  local -a DEVS
  read -r -a DEVS <<< "$ASSIGNED_GPU_IDS"
  IFS="$IFS_OLD"
  if [ "${#DEVS[@]}" -lt "$GPU_LANES" ]; then
    bad "ASSIGNED_GPU_IDS count (${#DEVS[@]}) < GPU_LANES ($GPU_LANES)"
    return
  fi
  for dev in "${DEVS[@]}"; do
    VOUT=$("$PY_VENV" "$CODE_ROOT/scripts/suyoung_3d_wave1g.py" PREFLIGHT_VRAM --cells "$STAGE_MAX_CELLS" --device-id "$dev" --nvidia-smi-csv "$NVSMI_OUT" 2>&1)
    VRC=$?
    if [ "$VRC" = 0 ]; then
      ok "W1G-06 VRAM preflight passed for assigned device $dev (${STAGE_MAX_CELLS}c)"
    else
      echo "$VOUT"
      bad "W1G-06 REFUSED_INSUFFICIENT_VRAM for assigned device $dev (${STAGE_MAX_CELLS}c)"
    fi
  done
}

do_check(){
  local STAGE_MAX_CELLS="${1:-12}"
  BAD=0
  echo "=== Wave 1G Host-Agnostic Preflight Check (lanes=$GPU_LANES, max_cells=${STAGE_MAX_CELLS}c) ==="
  resolve_lane_resources
  chk_python_and_code
  if [ "$BAD" = 0 ]; then
    chk_slurm_queue_and_nodes
    chk_assigned_vram "$STAGE_MAX_CELLS"
  fi
  if [ "$BAD" = 0 ]; then
    echo "CHECK_OK lanes=$GPU_LANES cpus=$CPUS_PER_TASK mem=$MEM_LIMIT time=$TIME_LIMIT"
    return 0
  fi
  echo "CHECK_STOP failures=$BAD"
  return 1
}

write_sbatch_script(){
  local STAGE_TAG="$1"
  local SB_PATH="$2"
  local MAX_CELLS="$3"
  local LANE0_ARMS LANE1_ARMS LANE2_ARMS
  if [ "$STAGE_TAG" = "stage1" ]; then
    if [ "$GPU_LANES" = "2" ]; then
      LANE0_ARMS="w1g_m3_mu25_v0025_12c_s202"
      LANE1_ARMS="w1g_m3_mu25_v0025_12c_s101 w1g_m3_mu25_v0025_10c_s202"
      LANE2_ARMS=""
    else
      LANE0_ARMS="w1g_m3_mu25_v0025_12c_s202"
      LANE1_ARMS="w1g_m3_mu25_v0025_12c_s101"
      LANE2_ARMS="w1g_m3_mu25_v0025_10c_s202"
    fi
  else
    if [ "$GPU_LANES" = "2" ]; then
      LANE0_ARMS="w1g_m3_mu25_v00125_10c_s101"
      LANE1_ARMS="w1g_m3_mu25_v0025_10c_s303 w1g_m3_mu25_v0025_10c_shxy"
      LANE2_ARMS=""
    else
      LANE0_ARMS="w1g_m3_mu25_v00125_10c_s101"
      LANE1_ARMS="w1g_m3_mu25_v0025_10c_s303"
      LANE2_ARMS="w1g_m3_mu25_v0025_10c_shxy"
    fi
  fi

  mkdir -p "$RUN_DIR/logs"
  cat > "$SB_PATH" <<W1G_SB_EOF
$(printf '#\041/bin/bash')
#SBATCH --job-name=$JOBNAME
#SBATCH --partition=$SLURM_PARTITION
#SBATCH --qos=$SLURM_QOS
#SBATCH -N 1
#SBATCH --gres=gpu:$GPU_GRES_NAME:$GPU_LANES
#SBATCH --cpus-per-task=$CPUS_PER_TASK
#SBATCH --mem=$MEM_LIMIT
#SBATCH --time=$TIME_LIMIT
#SBATCH --output=logs/%x_%j.out
set -u
RUN_DIR="\${RUN_DIR:-\${SLURM_SUBMIT_DIR:-\$PWD}}"
CODE_ROOT="\${CODE_ROOT:-\$RUN_DIR/code}"
OUT_DIR="\${OUT_DIR:-\$RUN_DIR/out_wave1g}"
PY_VENV="\${PY_VENV:?PY_VENV must be set in environment}"
GPU_LANES="$GPU_LANES"
STAGE_TAG="$STAGE_TAG"
MAX_CELLS="$MAX_CELLS"
LABEL="$LABEL"
LANE0_ARMS="$LANE0_ARMS"
LANE1_ARMS="$LANE1_ARMS"
LANE2_ARMS="$LANE2_ARMS"
BENCH="\$CODE_ROOT/scripts/suyoung_3d_am_benchmark.py"
TOOL="\$CODE_ROOT/scripts/suyoung_3d_wave1g.py"
mkdir -p "\$OUT_DIR/arm_logs" "\$OUT_DIR/done" "\$OUT_DIR/failed" "\$OUT_DIR/lanes" "\$OUT_DIR/partial" "\$OUT_DIR/notrun"
IFS=, read -r -a GPUS <<< "\${CUDA_VISIBLE_DEVICES:-}"
if [ "\${#GPUS[@]}" -lt "\$GPU_LANES" ]; then
  echo "GATE_FAIL assigned CUDA_VISIBLE_DEVICES count < \$GPU_LANES"
  exit 3
fi
"\$PY_VENV" "\$TOOL" --check-w1g > "\$OUT_DIR/check_w1g.json" || exit 3
NVSMI_CSV=\$(nvidia-smi --query-gpu=index,uuid,memory.total,memory.free --format=csv,noheader,nounits 2>&1) || exit 3
"\$PY_VENV" - "\$OUT_DIR/env_wave1g.json" "\$STAGE_TAG" "\$GPU_LANES" "\${SLURM_JOB_ID:-nojob}" "\$LABEL" <<'W1G_ENV_PY'
import json, sys, time
out_p, stage, lanes, jid, lbl = sys.argv[1:6]
def _ver(m):
    try:
        v = getattr(__import__(m), "__version__", "unknown")
        return ".".join(str(x) for x in v) if isinstance(v, (tuple, list)) else str(v)
    except Exception:
        return "missing"
rec = {
    "label": lbl,
    "physics_result": False,
    "stage3_go": False,
    "three_dimensional_go": False,
    "stage": stage,
    "gpu_lanes": int(lanes),
    "slurm_job_id": jid,
    "utc_time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "python_version": sys.version.split()[0],
    "numpy_version": _ver("numpy"),
    "taichi_version": _ver("taichi"),
}
with open(out_p, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(json.dumps(rec, indent=2, ensure_ascii=False) + "\n")
W1G_ENV_PY

arm_meta(){
  case "\$1" in
    w1g_m3_mu25_v0025_12c_s101)  CELLS=12; MACH=0.0025;  SX=0.0;   SY=0.0;   SZ=0.0; SEED=101;;
    w1g_m3_mu25_v0025_10c_s202)  CELLS=10; MACH=0.0025;  SX=0.0;   SY=0.0;   SZ=0.0; SEED=202;;
    w1g_m3_mu25_v0025_12c_s202)  CELLS=12; MACH=0.0025;  SX=0.0;   SY=0.0;   SZ=0.0; SEED=202;;
    w1g_m3_mu25_v00125_10c_s101) CELLS=10; MACH=0.00125; SX=0.0;   SY=0.0;   SZ=0.0; SEED=101;;
    w1g_m3_mu25_v0025_10c_shxy)  CELLS=10; MACH=0.0025;  SX=0.125; SY=0.125; SZ=0.0; SEED=101;;
    w1g_m3_mu25_v0025_10c_s303)  CELLS=10; MACH=0.0025;  SX=0.0;   SY=0.0;   SZ=0.0; SEED=303;;
    *) return 1;;
  esac
}

verify_done_arm(){
  local a="\$1"
  "\$PY_VENV" - "\$OUT_DIR" "\$a" <<'W1G_VER_DONE_PY'
import hashlib, json, math, sys
from pathlib import Path
def _reject_dup_keys(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError("dup_key")
        obj[k] = v
    return obj
def _reject_nf_const(_s):
    raise ValueError("nonfinite_const")
def _parse_finite_float(s):
    v = float(s)
    if not math.isfinite(v):
        raise ValueError("nonfinite_float")
    return v
out_d, arm = Path(sys.argv[1]), sys.argv[2]
dp = out_d / "done" / (arm + ".done")
jp = out_d / (arm + ".json")
np_p = out_d / (arm + ".npz")
if not (dp.is_file() and jp.is_file() and np_p.is_file()):
    sys.exit(1)
npz_sz = np_p.stat().st_size
if npz_sz <= 0:
    sys.exit(1)
meta = {}
try:
    for ln in dp.read_text(encoding="utf-8").splitlines():
        if "=" in ln:
            k, v = ln.split("=", 1)
            meta[k.strip()] = v.strip()
except Exception:
    sys.exit(1)
if not (meta.get("arm") == arm):
    sys.exit(1)
if meta.get("rc") not in ("0", "1"):
    sys.exit(1)
rss_s = meta.get("ru_maxrss_kb", "")
if (not rss_s.isdigit()) or int(rss_s) <= 0:
    sys.exit(1)
want_jsha = meta.get("json_sha256", "")
want_nsz = meta.get("npz_bytes", "")
want_nsha = meta.get("npz_sha256", "")
if (not (len(want_jsha) == 64)) or (not want_nsz.isdigit()) or (not (int(want_nsz) == npz_sz)) or (not (len(want_nsha) == 64)):
    sys.exit(1)
try:
    raw_j = jp.read_bytes()
    rec = json.loads(
        raw_j.decode("utf-8"),
        object_pairs_hook=_reject_dup_keys,
        parse_constant=_reject_nf_const,
        parse_float=_parse_finite_float,
    )
except Exception:
    sys.exit(1)
if not (hashlib.sha256(raw_j).hexdigest() == want_jsha):
    sys.exit(1)
if (not isinstance(rec, dict)) or (not (rec.get("name") == arm)):
    sys.exit(1)
if ("physics_result" not in rec) or (rec["physics_result"] is not False):
    sys.exit(1)
h_n = hashlib.sha256()
try:
    with np_p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1048576), b""):
            h_n.update(chunk)
except Exception:
    sys.exit(1)
got_nsha = h_n.hexdigest()
if not (got_nsha == want_nsha):
    sys.exit(1)
decl_nsha = rec.get("state_npz_sha256")
if (not isinstance(decl_nsha, str)) or (not (len(decl_nsha) == 64)) or (not all(ch in "0123456789abcdef" for ch in decl_nsha)) or (not (decl_nsha == got_nsha)):
    sys.exit(1)
sys.exit(0)
W1G_VER_DONE_PY
}

verify_arm_outputs(){
  local a="\$1" rc_val="\$2"
  "\$PY_VENV" - "\$OUT_DIR" "\$a" "\$rc_val" <<'W1G_VER_OUT_PY'
import hashlib, json, math, sys
from pathlib import Path
def _reject_dup_keys(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError("dup_key")
        obj[k] = v
    return obj
def _reject_nf_const(_s):
    raise ValueError("nonfinite_const")
def _parse_finite_float(s):
    v = float(s)
    if not math.isfinite(v):
        raise ValueError("nonfinite_float")
    return v
out_d, arm, rc_s = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
if rc_s not in ("0", "1"):
    print("bad_rc_" + rc_s)
    sys.exit(1)
jp = out_d / (arm + ".json")
np_p = out_d / (arm + ".npz")
if not jp.is_file() or jp.stat().st_size <= 0:
    print("missing_json")
    sys.exit(1)
if not np_p.is_file() or np_p.stat().st_size <= 0:
    print("missing_npz")
    sys.exit(1)
try:
    raw = jp.read_bytes()
    rec = json.loads(
        raw.decode("utf-8"),
        object_pairs_hook=_reject_dup_keys,
        parse_constant=_reject_nf_const,
        parse_float=_parse_finite_float,
    )
except Exception:
    print("corrupt_json")
    sys.exit(1)
if (not isinstance(rec, dict)) or (not (rec.get("name") == arm)):
    print("json_arm_mismatch")
    sys.exit(1)
if ("physics_result" not in rec) or (rec["physics_result"] is not False):
    print("physics_result_not_false")
    sys.exit(1)
h_n = hashlib.sha256()
try:
    with np_p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1048576), b""):
            h_n.update(chunk)
except Exception:
    print("unreadable_npz")
    sys.exit(1)
nsha = h_n.hexdigest()
decl_nsha = rec.get("state_npz_sha256")
if (not isinstance(decl_nsha, str)) or (not (len(decl_nsha) == 64)) or (not all(ch in "0123456789abcdef" for ch in decl_nsha)) or (not (decl_nsha == nsha)):
    print("missing_or_invalid_state_npz_sha256")
    sys.exit(1)
print(hashlib.sha256(raw).hexdigest() + " " + str(np_p.stat().st_size) + " " + nsha)
sys.exit(0)
W1G_VER_OUT_PY
}

run_lane(){
  local k="\$1" dev="\$2" a rc t0 t1
  local LANE_FAIL=0
  shift 2
  local LLOG="\$OUT_DIR/lanes/lane\$k.log"
  local LRC="\$OUT_DIR/lanes/lane\$k.rc"
  rm -f "\$LRC"
  if [ "\$#" = 0 ]; then
    echo "0" > "\$LRC"
    return 0
  fi
  # W1G-06 + W1GT-05: verify assigned GPU device AND locked-producer row-0 cap BEFORE allocation
  "\$PY_VENV" "\$TOOL" PREFLIGHT_VRAM --cells "\$MAX_CELLS" --device-id "\$dev" --nvidia-smi-csv "\$NVSMI_CSV" > "\$OUT_DIR/vram_lane\$k.json"
  rc=\$?
  if [ "\$rc" = 0 ]; then :; else
    echo "[lane\$k] REFUSED_INSUFFICIENT_VRAM dev=\$dev" >> "\$LLOG"
    for a in "\$@"; do printf 'arm=%s\nreason=REFUSED_INSUFFICIENT_VRAM\n' "\$a" > "\$OUT_DIR/notrun/\$a.notrun"; done
    echo "2" > "\$LRC"
    return 2
  fi
  CUDA_VISIBLE_DEVICES="\$dev" "\$PY_VENV" "\$BENCH" U10_UNIT --arch cuda --out "\$OUT_DIR/u10_cuda_lane\$k.json" > "\$OUT_DIR/arm_logs/u10_lane\$k.log" 2>&1
  rc=\$?
  if [ "\$rc" = 0 ]; then :; else
    echo "[lane\$k] U10_FAIL rc=\$rc" >> "\$LLOG"
    for a in "\$@"; do printf 'arm=%s\nreason=U10_FAIL\n' "\$a" > "\$OUT_DIR/notrun/\$a.notrun"; done
    echo "1" > "\$LRC"
    return 1
  fi
  for a in "\$@"; do
    local D="\$OUT_DIR/done/\$a.done" F="\$OUT_DIR/failed/\$a.failed" NR="\$OUT_DIR/notrun/\$a.notrun"
    local J="\$OUT_DIR/\$a.json" N="\$OUT_DIR/\$a.npz" L="\$OUT_DIR/arm_logs/\$a.log"
    if verify_done_arm "\$a"; then
      rm -f "\$F" "\$NR"
      echo "[lane\$k][SKIP-VERIFIED] \$a" >> "\$LLOG"
      continue
    fi
    rm -f "\$D" "\$F" "\$NR"
    if [ -e "\$J" ] || [ -e "\$N" ] || [ -e "\$L" ]; then
      local P="\$OUT_DIR/partial/\$a.\$(date +%s)"
      mkdir -p "\$P"
      for f in "\$J" "\$N" "\$L"; do [ -e "\$f" ] && mv -f "\$f" "\$P"/; done
    fi
    if arm_meta "\$a"; then :; else
      printf 'arm=%s\nreason=UNKNOWN_ARM_META\n' "\$a" > "\$F"
      LANE_FAIL=1
      continue
    fi
    # W1GT-05: fresh per-arm VRAM check (assigned device + locked producer row-0 cap) right before producer init
    local ARM_NVSMI
    ARM_NVSMI=\$(nvidia-smi --query-gpu=index,uuid,memory.total,memory.free --format=csv,noheader,nounits 2>&1)
    if [ "\$?" = 0 ] && [ -n "\$ARM_NVSMI" ]; then
      "\$PY_VENV" "\$TOOL" PREFLIGHT_VRAM --cells "\$CELLS" --device-id "\$dev" --nvidia-smi-csv "\$ARM_NVSMI" > "\$OUT_DIR/vram_\$a.json"
      rc=\$?
    else
      rc=2
    fi
    if [ "\$rc" = 0 ]; then :; else
      printf 'arm=%s\nlane=%s\nrc=%s\nreason=REFUSED_INSUFFICIENT_VRAM\n' "\$a" "\$k" "\$rc" > "\$F"
      echo "[lane\$k][FAIL-VRAM] \$a rc=\$rc dev=\$dev" >> "\$LLOG"
      LANE_FAIL=1
      continue
    fi
    t0=\$(date +%s)
    echo "[lane\$k][START] \$a cells=\$CELLS mach=\$MACH seed=\$SEED" >> "\$LLOG"
    local RSS_OUT
    RSS_OUT=\$(CUDA_VISIBLE_DEVICES="\$dev" "\$PY_VENV" - "\$BENCH" "\$L" \
      RUN_3WAY \
      --name "\$a" --out "\$J" --save-state "\$N" \
      --am-model full_mpm --dens-gen lab20261014 \
      --lx 20.0 --ly 20.0 --lz 18.0 --d-am 6.0 --d-se 1.0 --am-wt 0.80 --n-am 16 \
      --mu-se-se 0.0 --mu-am-se 0.25 --mu-am-am 0.25 \
      --platen-mach "\$MACH" --cells "\$CELLS" \
      --grid-origin-shift "\$SX" "\$SY" "\$SZ" --seed "\$SEED" \
      --target-gpa 0.30 --damp-load-dev 0.0 --damp-unload 0.05 \
      --voxel-downsample 1 --max-load-steps 600000 --gpu-mem 18.0 \
      --floor-bc k_floor --lid-bc linear --lid-control two_stage_servo \
      --lid-slow-trigger-frac 0.75 --lid-slow-factor 0.25 --lid-servo-kp 0.5 \
      --label "\$LABEL" --arch cuda <<'W1G_EXEC_PY'
import resource, subprocess, sys
bench, log_p = sys.argv[1], sys.argv[2]
cmd = [sys.executable, bench] + sys.argv[3:]
with open(log_p, "wb") as lf:
    p = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT)
rss_kb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
print(f"{p.returncode} {rss_kb}")
W1G_EXEC_PY
)
    read -r rc ru_kb <<< "\$RSS_OUT"
    rc="\${rc:-99}"
    ru_kb="\${ru_kb:-0}"
    t1=\$(date +%s)
    local VER_OUT VER_RC JSHA NPZ_SZ NPZ_SHA
    VER_OUT=\$(verify_arm_outputs "\$a" "\$rc")
    VER_RC=\$?
    if [ "\$VER_RC" = 0 ]; then
      read -r JSHA NPZ_SZ NPZ_SHA <<< "\$VER_OUT"
      printf 'arm=%s\nlane=%s\nrc=%s\nwall_s=%s\nru_maxrss_kb=%s\njson_sha256=%s\nnpz_bytes=%s\nnpz_sha256=%s\n' "\$a" "\$k" "\$rc" "\$((t1 - t0))" "\$ru_kb" "\$JSHA" "\$NPZ_SZ" "\$NPZ_SHA" > "\$D.tmp" && mv -f "\$D.tmp" "\$D"
      echo "[lane\$k][DONE] \$a rc=\$rc wall_s=\$((t1 - t0)) ru_maxrss_kb=\$ru_kb" >> "\$LLOG"
    else
      printf 'arm=%s\nlane=%s\nrc=%s\nwall_s=%s\nru_maxrss_kb=%s\nreason=%s\n' "\$a" "\$k" "\$rc" "\$((t1 - t0))" "\$ru_kb" "\$VER_OUT" > "\$F.tmp" && mv -f "\$F.tmp" "\$F"
      echo "[lane\$k][FAIL] \$a rc=\$rc reason=\$VER_OUT wall_s=\$((t1 - t0)) ru_maxrss_kb=\$ru_kb" >> "\$LLOG"
      LANE_FAIL=1
    fi
  done
  echo "\$LANE_FAIL" > "\$LRC"
  return "\$LANE_FAIL"
}

run_lane 0 "\${GPUS[0]}" \$LANE0_ARMS &
run_lane 1 "\${GPUS[1]}" \$LANE1_ARMS &
if [ "\$GPU_LANES" = "3" ] && [ -n "\$LANE2_ARMS" ]; then
  run_lane 2 "\${GPUS[2]}" \$LANE2_ARMS &
fi
wait

# W1GT-07: Fail-closed stage completion verification across ALL lanes and ALL stage arms
STAGE_BAD=0
for k in 0 1 2; do
  if [ "\$k" = "2" ] && [ "\$GPU_LANES" = "2" ]; then continue; fi
  LRC_VAL=\$(cat "\$OUT_DIR/lanes/lane\$k.rc" 2> /dev/null || echo "missing")
  if [ "\$LRC_VAL" = "0" ]; then :; else
    echo "LANE_FAILED lane=\$k rc=\$LRC_VAL"
    STAGE_BAD=\$((STAGE_BAD + 1))
  fi
done
for a in \$LANE0_ARMS \$LANE1_ARMS \$LANE2_ARMS; do
  if verify_done_arm "\$a"; then :; else
    echo "ARM_NOT_VERIFIED arm=\$a"
    STAGE_BAD=\$((STAGE_BAD + 1))
  fi
done
if [ "\$STAGE_BAD" = 0 ]; then
  echo "=== WAVE1G_STAGE_DONE stage=\$STAGE_TAG ==="
  exit 0
fi
echo "=== WAVE1G_STAGE_FAILED stage=\$STAGE_TAG failures=\$STAGE_BAD ==="
exit 1
W1G_SB_EOF
}

do_start_stage1(){
  local CONF_GO=0 arg
  for arg in "$@"; do
    case "$arg" in
      --confirm-first-author-go) CONF_GO=1 ;;
      *) echo "STOP unknown option: $arg"; return 2 ;;
    esac
  done
  if [ "$CONF_GO" = 1 ]; then :; else
    echo "STOP start-stage1 requires --confirm-first-author-go"
    return 2
  fi
  JOBNAME="${JOBNAME:-w1g_s1}"
  do_check 12 || return 1
  local SB_PATH="$RUN_DIR/w1g_stage1.sbatch"
  write_sbatch_script stage1 "$SB_PATH" 12
  local JID
  JID=$(cd "$RUN_DIR" && RUN_DIR="$RUN_DIR" CODE_ROOT="$CODE_ROOT" OUT_DIR="$OUT_DIR" PY_VENV="$PY_VENV" sbatch --parsable --export=ALL "$SB_PATH" 2> "$RUN_DIR/.sbatch_err")
  JID="${JID%%;*}"
  case "$JID" in
    ''|*[^0-9]*) echo "STOP sbatch failed: $(tail -1 "$RUN_DIR/.sbatch_err" 2> /dev/null)"; return 1 ;;
  esac
  printf '%s %s stage1\n' "$JID" "$(date -u '+%FT%TZ')" >> "$RUN_DIR/w1g_jobid.txt"
  echo "SUBMITTED_STAGE1 job=$JID lanes=$GPU_LANES time=$TIME_LIMIT mem=$MEM_LIMIT"
}

do_start_stage2(){
  local CONF_GO=0 CONF_S1=0 S1_VERDICT=""
  while [ "$#" -gt 0 ]; do
    case "$1" in
      --confirm-first-author-go) CONF_GO=1; shift ;;
      --confirm-stage1-go) CONF_S1=1; shift ;;
      --stage1-verdict)
        if [ "$#" -lt 2 ]; then echo "STOP missing --stage1-verdict path"; return 2; fi
        S1_VERDICT="$2"; shift 2 ;;
      *) echo "STOP unknown option: $1"; return 2 ;;
    esac
  done
  if [ "$CONF_GO" = 1 ] && [ "$CONF_S1" = 1 ]; then :; else
    echo "STOP start-stage2 requires BOTH --confirm-stage1-go AND --confirm-first-author-go"
    return 2
  fi
  if [ -n "$S1_VERDICT" ]; then :; else
    echo "STOP start-stage2 requires mandatory --stage1-verdict <path> (W1GT-08)"
    return 2
  fi
  if [ -f "$S1_VERDICT" ]; then :; else
    echo "STOP stage1 verdict file missing: $S1_VERDICT"
    return 2
  fi
  "$PY_VENV" - "$S1_VERDICT" "$LABEL" <<'W1G_S1V_PY' || { echo "STOP stage1 verdict is not verified GO/GO stage2_eligible"; return 2; }
import json, math, sys
def _reject_dup_keys(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError("dup_key")
        obj[k] = v
    return obj
def _reject_nf_const(_s):
    raise ValueError("nonfinite_const")
def _parse_finite_float(s):
    v = float(s)
    if not math.isfinite(v):
        raise ValueError("nonfinite_float")
    return v
try:
    d = json.loads(
        open(sys.argv[1], encoding="utf-8").read(),
        object_pairs_hook=_reject_dup_keys,
        parse_constant=_reject_nf_const,
        parse_float=_parse_finite_float,
    )
except Exception:
    sys.exit(2)
want_label = sys.argv[2]
if not isinstance(d, dict):
    sys.exit(2)
seeds = d.get("seeds")
if (not isinstance(seeds, dict)) or (not (set(seeds.keys()) == {"s101", "s202"})):
    sys.exit(2)
seeds_ok = True
for sk in ("s101", "s202"):
    sd = seeds.get(sk)
    if not isinstance(sd, dict):
        seeds_ok = False
        break
    if not (
        isinstance(sd.get("seed_tag"), str)
        and sd.get("seed_tag") == sk
        and sd.get("mechanical_verdict") == "GO"
        and sd.get("transport_verdict") == "GO"
        and sd.get("tech_reasons") == []
        and sd.get("mech_reasons") == []
        and sd.get("transport_reasons") == []
    ):
        seeds_ok = False
        break
ok = (
    d.get("gate") == "EVAL_W1G_REFINE_10C_12C"
    and (type(d.get("stage")) is int)
    and d.get("stage") == 1
    and d.get("label") == want_label
    and d.get("mechanical_verdict") == "GO"
    and d.get("transport_verdict") == "GO"
    and d.get("stage2_eligible") is True
    and d.get("physics_result") is False
    and d.get("stage3_go") is False
    and d.get("three_dimensional_go") is False
    and ("z_alignment_tested" in d)
    and (d["z_alignment_tested"] is False)
    and ("contact_area_gated" in d)
    and (d["contact_area_gated"] is False)
    and ("auto_rerun_on_recontact" in d)
    and (d["auto_rerun_on_recontact"] is False)
    and ("contact_area_role" in d)
    and (d["contact_area_role"] == "diagnostic_only")
    and d.get("g0_evidence_errors") == []
    and d.get("tech_reasons") == []
    and d.get("mech_reasons") == []
    and d.get("transport_reasons") == []
    and seeds_ok
)
sys.exit(0 if ok else 2)
W1G_S1V_PY
  JOBNAME="w1g_s2"
  do_check 10 || return 1
  local SB_PATH="$RUN_DIR/w1g_stage2.sbatch"
  write_sbatch_script stage2 "$SB_PATH" 10
  local JID
  JID=$(cd "$RUN_DIR" && RUN_DIR="$RUN_DIR" CODE_ROOT="$CODE_ROOT" OUT_DIR="$OUT_DIR" PY_VENV="$PY_VENV" sbatch --parsable --export=ALL "$SB_PATH" 2> "$RUN_DIR/.sbatch_err")
  JID="${JID%%;*}"
  case "$JID" in
    ''|*[^0-9]*) echo "STOP sbatch failed: $(tail -1 "$RUN_DIR/.sbatch_err" 2> /dev/null)"; return 1 ;;
  esac
  printf '%s %s stage2\n' "$JID" "$(date -u '+%FT%TZ')" >> "$RUN_DIR/w1g_jobid.txt"
  echo "SUBMITTED_STAGE2 job=$JID lanes=$GPU_LANES time=$TIME_LIMIT mem=$MEM_LIMIT"
}

do_bundle_impl(){
  local MODE="${1:-complete}"
  if [ -n "$PY_VENV" ] && [ -x "$PY_VENV" ]; then :; else echo "STOP PY_VENV unset"; return 2; fi
  if [ -d "$OUT_DIR" ]; then :; else echo "STOP OUT_DIR missing"; return 2; fi
  local BUNDLE_TGZ="$RUN_DIR/w1g_return_bundle.tgz"
  if [ "$MODE" = "partial" ]; then
    BUNDLE_TGZ="$RUN_DIR/w1g_partial_bundle.tgz"
  fi
  # W1GT-07: Verify complete arm set on strict bundle; tag partial_incomplete on bundle-partial; neutral owner 0:0
  "$PY_VENV" - "$OUT_DIR" "$BUNDLE_TGZ" "$MODE" "$LABEL" <<'W1G_BND_PY'
import hashlib, json, math, sys, tarfile
from pathlib import Path
def _reject_dup_keys(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError("dup_key")
        obj[k] = v
    return obj
def _reject_nf_const(_s):
    raise ValueError("nonfinite_const")
def _parse_finite_float(s):
    v = float(s)
    if not math.isfinite(v):
        raise ValueError("nonfinite_float")
    return v
out_dir = Path(sys.argv[1])
tgz_path = Path(sys.argv[2])
mode = sys.argv[3]
label = sys.argv[4]

stage1_arms = [
    "w1g_m3_mu25_v0025_12c_s101",
    "w1g_m3_mu25_v0025_10c_s202",
    "w1g_m3_mu25_v0025_12c_s202",
]
stage2_arms = [
    "w1g_m3_mu25_v00125_10c_s101",
    "w1g_m3_mu25_v0025_10c_shxy",
    "w1g_m3_mu25_v0025_10c_s303",
]
all_arms = stage1_arms + stage2_arms

def _is_verified_arm(arm):
    dp = out_dir / "done" / (arm + ".done")
    jp = out_dir / (arm + ".json")
    np_p = out_dir / (arm + ".npz")
    if not (dp.is_file() and jp.is_file() and np_p.is_file()):
        return False
    npz_sz = np_p.stat().st_size
    if npz_sz <= 0:
        return False
    meta = {}
    try:
        for ln in dp.read_text(encoding="utf-8").splitlines():
            if "=" in ln:
                k, v = ln.split("=", 1)
                meta[k.strip()] = v.strip()
    except Exception:
        return False
    if not (meta.get("arm") == arm):
        return False
    if meta.get("rc") not in ("0", "1"):
        return False
    rss_s = meta.get("ru_maxrss_kb", "")
    if (not rss_s.isdigit()) or int(rss_s) <= 0:
        return False
    want_jsha = meta.get("json_sha256", "")
    want_nsz = meta.get("npz_bytes", "")
    want_nsha = meta.get("npz_sha256", "")
    if (not (len(want_jsha) == 64)) or (not want_nsz.isdigit()) or (not (int(want_nsz) == npz_sz)) or (not (len(want_nsha) == 64)):
        return False
    try:
        raw_j = jp.read_bytes()
        rec = json.loads(
            raw_j.decode("utf-8"),
            object_pairs_hook=_reject_dup_keys,
            parse_constant=_reject_nf_const,
            parse_float=_parse_finite_float,
        )
    except Exception:
        return False
    if not (hashlib.sha256(raw_j).hexdigest() == want_jsha):
        return False
    if (not isinstance(rec, dict)) or (not (rec.get("name") == arm)):
        return False
    if ("physics_result" not in rec) or (rec["physics_result"] is not False):
        return False
    h_n = hashlib.sha256()
    try:
        with np_p.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1048576), b""):
                h_n.update(chunk)
    except Exception:
        return False
    got_nsha = h_n.hexdigest()
    if not (got_nsha == want_nsha):
        return False
    decl_nsha = rec.get("state_npz_sha256")
    if (not isinstance(decl_nsha, str)) or (not (len(decl_nsha) == 64)) or (not all(ch in "0123456789abcdef" for ch in decl_nsha)) or (not (decl_nsha == got_nsha)):
        return False
    return True

def _arm_has_any_artifact(arm):
    cands = (
        out_dir / (arm + ".json"),
        out_dir / (arm + ".npz"),
        out_dir / "done" / (arm + ".done"),
        out_dir / "failed" / (arm + ".failed"),
        out_dir / "notrun" / (arm + ".notrun"),
        out_dir / "arm_logs" / (arm + ".log"),
    )
    return any(p.exists() for p in cands)

verified_arms = [a for a in all_arms if _is_verified_arm(a)]
present_arms = [a for a in all_arms if _arm_has_any_artifact(a)]
unverified_present_arms = [a for a in present_arms if a not in verified_arms]
failed_dir = out_dir / "failed"
notrun_dir = out_dir / "notrun"
done_dir = out_dir / "done"
failed_files = sorted(p.name for p in failed_dir.glob("*.failed")) if failed_dir.is_dir() else []
notrun_files = sorted(p.name for p in notrun_dir.glob("*.notrun")) if notrun_dir.is_dir() else []
s1_ok = all(a in verified_arms for a in stage1_arms)
s2_ok = all(a in verified_arms for a in stage2_arms)
complete_stages = []
if s1_ok:
    complete_stages.append("stage1")
if s2_ok:
    complete_stages.append("stage2")
expected_complete_arms = (stage1_arms if s1_ok else []) + (stage2_arms if s2_ok else [])
incomplete_stage_verified_arms = [a for a in verified_arms if a not in expected_complete_arms]
known_arm_jsons = set(a + ".json" for a in expected_complete_arms)
known_arm_dones = set(a + ".done" for a in expected_complete_arms)
stray_arm_jsons = sorted(p.name for p in out_dir.glob("w1g_*.json") if p.name not in known_arm_jsons)
stray_dones = sorted(p.name for p in done_dir.glob("*.done") if p.name not in known_arm_dones) if done_dir.is_dir() else []

is_complete = (
    bool(complete_stages)
    and (len(failed_files) == 0)
    and (len(notrun_files) == 0)
    and (len(unverified_present_arms) == 0)
    and (len(incomplete_stage_verified_arms) == 0)
    and (len(stray_arm_jsons) == 0)
    and (len(stray_dones) == 0)
)
if mode == "complete" and (not is_complete):
    for stale_p in (tgz_path, out_dir / "bundle_manifest.json", out_dir / "SHA256SUMS.txt"):
        if stale_p.exists():
            stale_p.unlink()
    print(
        f"BUNDLE_REFUSED_INCOMPLETE verified={len(verified_arms)} unverified_present={unverified_present_arms} "
        f"incomplete_stage_verified={incomplete_stage_verified_arms} stray_json={stray_arm_jsons} "
        f"stray_done={stray_dones} failed={len(failed_files)} notrun={len(notrun_files)} complete_stages={complete_stages}"
    )
    sys.exit(2)

manifest = {
    "bundle_class": "verified_complete" if (mode == "complete" and is_complete) else "partial_incomplete",
    "label": label,
    "physics_result": False,
    "stage3_go": False,
    "three_dimensional_go": False,
    "complete_stages": complete_stages,
    "verified_arms": verified_arms,
    "unverified_present_arms": unverified_present_arms,
    "incomplete_stage_verified_arms": incomplete_stage_verified_arms,
    "failed_files": failed_files,
    "notrun_files": notrun_files,
}
man_p = out_dir / "bundle_manifest.json"
man_p.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

def _allowed_complete_file(p):
    rel = p.relative_to(out_dir)
    parts = rel.parts
    if not parts:
        return False
    if parts[0] in ("partial", "failed", "notrun"):
        return False
    nm = p.name
    if nm == "SHA256SUMS.txt" or p.suffix.lower() in (".npz", ".tgz"):
        return False
    if len(parts) == 1:
        if p.suffix.lower() == ".json":
            return (
                (nm in known_arm_jsons)
                or (nm in ("bundle_manifest.json", "env_wave1g.json", "check_w1g.json"))
                or nm.startswith("vram_")
                or nm.startswith("u10_cuda_")
            )
        return p.suffix.lower() == ".log"
    if len(parts) == 2 and parts[0] == "done":
        return nm in known_arm_dones
    if len(parts) == 2 and parts[0] == "arm_logs":
        return (nm in set(a + ".log" for a in expected_complete_arms)) or (nm.startswith("u10_lane") and nm.endswith(".log"))
    if len(parts) == 2 and parts[0] == "lanes":
        return nm.startswith("lane") and p.suffix.lower() in (".log", ".rc")
    return False

if mode == "complete":
    files = sorted(
        [p for p in out_dir.rglob("*") if p.is_file() and _allowed_complete_file(p)],
        key=lambda p: p.relative_to(out_dir).as_posix(),
    )
else:
    files = sorted(
        [p for p in out_dir.rglob("*") if p.is_file() and p.name not in ("SHA256SUMS.txt",) and p.suffix.lower() not in (".npz", ".tgz")],
        key=lambda p: p.relative_to(out_dir).as_posix(),
    )
if not files:
    print("STOP no output files to bundle"); sys.exit(2)
lines = []
for p in files:
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    lines.append(f"{h}  {p.relative_to(out_dir).as_posix()}")
sums_p = out_dir / "SHA256SUMS.txt"
sums_p.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
def _neutral(ti):
    ti.uid = 0; ti.gid = 0; ti.uname = ""; ti.gname = ""
    return ti
with tarfile.open(tgz_path, "w:gz") as tf:
    for p in files + [sums_p]:
        tf.add(p, arcname=p.relative_to(out_dir).as_posix(), filter=_neutral)
W1G_BND_PY
  local BRC=$?
  if [ "$BRC" = 0 ]; then :; else return "$BRC"; fi

  # W1F-06 / Codex P5 fail-closed hygiene scan on tree + tarball member names/contents/headers
  local HOUT HRC
  HOUT=$("$PY_VENV" "$CODE_ROOT/scripts/suyoung_3d_wave1g.py" HYGIENE_CHECK --root "$OUT_DIR" --tgz "$BUNDLE_TGZ" 2>&1)
  HRC=$?
  if [ "$HRC" = 0 ]; then
    local BSHA
    BSHA=$("$PY_VENV" -c 'import hashlib, sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$BUNDLE_TGZ")
    if [ "$MODE" = "partial" ]; then
      echo "BUNDLED_PARTIAL tgz=$BUNDLE_TGZ sha256=$BSHA"
    else
      echo "BUNDLED_OK tgz=$BUNDLE_TGZ sha256=$BSHA"
    fi
    return 0
  fi
  rm -f "$BUNDLE_TGZ"
  echo "$HOUT"
  echo "BUNDLE_REFUSED_HYGIENE"
  return 2
}

do_bundle(){
  do_bundle_impl complete
}

do_bundle_partial(){
  do_bundle_impl partial
}

do_post_cpu_check(){
  local WORKLOAD="${1:-}"
  if [ -z "$WORKLOAD" ]; then
    echo "STOP usage: w1g_run.sh post-cpu-check <10c_compacted|10c_layer2|12c_compacted|12c_layer2>"
    return 2
  fi
  if [ -n "$PY_VENV" ] && [ -x "$PY_VENV" ]; then :; else echo "STOP PY_VENV unset"; return 2; fi
  local -a ARGS
  ARGS=(PREFLIGHT_RAM --workload "$WORKLOAD")
  [ -n "${W1G_OVERRIDE_HOST_AVAIL_BYTES:-}" ] && ARGS+=(--override-host-avail-bytes "$W1G_OVERRIDE_HOST_AVAIL_BYTES")
  [ -n "${W1G_OVERRIDE_CGROUP_AVAIL_BYTES:-}" ] && ARGS+=(--override-cgroup-avail-bytes "$W1G_OVERRIDE_CGROUP_AVAIL_BYTES")
  [ -n "${W1G_OVERRIDE_SLURM_LIMIT_BYTES:-}" ] && ARGS+=(--override-slurm-limit-bytes "$W1G_OVERRIDE_SLURM_LIMIT_BYTES")
  [ -n "${W1G_OVERRIDE_RSS_BYTES:-}" ] && ARGS+=(--override-rss-bytes "$W1G_OVERRIDE_RSS_BYTES")
  [ -n "${W1G_OVERRIDE_RLIMIT_AS_BYTES:-}" ] && ARGS+=(--override-rlimit-as-bytes "$W1G_OVERRIDE_RLIMIT_AS_BYTES")
  [ -n "${W1G_OVERRIDE_VMSIZE_BYTES:-}" ] && ARGS+=(--override-vmsize-bytes "$W1G_OVERRIDE_VMSIZE_BYTES")
  "$PY_VENV" "$CODE_ROOT/scripts/suyoung_3d_wave1g.py" "${ARGS[@]}"
  return $?
}

do_status(){
  local DONE_CNT=0 JSON_CNT=0
  if [ -d "$OUT_DIR/done" ]; then
    DONE_CNT=$(find "$OUT_DIR/done" -maxdepth 1 -name '*.done' 2> /dev/null | wc -l)
  fi
  if [ -d "$OUT_DIR" ]; then
    JSON_CNT=$(find "$OUT_DIR" -maxdepth 1 -name 'w1g_*.json' 2> /dev/null | wc -l)
  fi
  echo "STATUS done=$DONE_CNT receipts=$JSON_CNT"
}

CMD="${1:-help}"
shift 2> /dev/null || true
case "$CMD" in
  check) do_check 12 ;;
  start-stage1) do_start_stage1 "$@" ;;
  start-stage2) do_start_stage2 "$@" ;;
  bundle) do_bundle ;;
  bundle-partial) do_bundle_partial ;;
  post-cpu-check) do_post_cpu_check "$@" ;;
  status) do_status ;;
  *)
    echo "Usage: bash w1g_run.sh {check|start-stage1|start-stage2|bundle|bundle-partial|post-cpu-check|status}"
    exit 1
    ;;
esac
