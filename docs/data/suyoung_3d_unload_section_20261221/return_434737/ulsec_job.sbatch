#!/bin/bash
#SBATCH --job-name=ulsec_8c
#SBATCH --partition=rtx3090
#SBATCH --qos=rtx3090-5
#SBATCH -N 1
#SBATCH --gres=gpu:rtx3090:1
#SBATCH --cpus-per-task=20
#SBATCH --mem=16G
#SBATCH --time=12:00:00
#SBATCH --output=logs/%x_%j.out
#SBATCH --no-requeue
# ulsec_job.sbatch — written by ulsec_run.sh start: one arm, one GPU, never reruns or resubmits
ARM="ulsec_m3_mu25_v0025_8c_s101"
LABEL="DEVELOPMENT_DATA_ONLY / ULSEC_M3_8C_UNLOAD_SECTION_GRID_UNCONVERGED_LAB20261014"
OUT_REL="out_ulsec"
EXP_NUMPY="1.26.4"
EXP_TAICHI="1.7.3"
PROBE='import sys, numpy, taichi; v = taichi.__version__; tv = ".".join(str(x) for x in v) if isinstance(v, (tuple, list)) else str(v); print("ULSEC_VERSION_PROBE %d.%d.%d %s %s" % (sys.version_info[0], sys.version_info[1], sys.version_info[2], numpy.__version__, tv))'
job_manifest(){
cat <<'ULSEC_JOB_PINS_EOF'
76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de  code/scripts/suyoung_3d_am_benchmark.py
3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22  code/scripts/suyoung_3d_stage4_dev.py
e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a  code/scripts/additives.py
2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a  code/scripts/suyoung_3d_wave1g.py
ULSEC_JOB_PINS_EOF
}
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
