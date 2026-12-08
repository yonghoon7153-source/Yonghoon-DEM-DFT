#!/bin/bash
#SBATCH --job-name=w1e_full
#SBATCH --qos=rtx3090-5
#SBATCH --partition=rtx3090
#SBATCH -N 1
#SBATCH --gres=gpu:rtx3090:3
#SBATCH --cpus-per-task=60
#SBATCH --time=19:00:00
#SBATCH --deadline=2027-01-02T00:00:00
#SBATCH --output=logs/%x_%j.out
# run_wave1e_ibb.sh — 수영 3D Wave 1E (Model 3 full_mpm · lab20261014 · 8c 기준) ibb 잡 하나 · RTX 3090 × 3 · 한 노드
#   지위   DEVELOPMENT_DATA_ONLY / WAVE1E_M3_8C_LAB20261014 · 개발 자료 · GPU 첫 실행 · physics_result false
#   등록   docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/preregistration.md (§2 · §3 · §4 · §7 + 1저자 12-08 결정)
#   계획   docs/data/suyoung_3d_wave1e_ibb_20261208/plan.json (팔 · 장 배치 · 시간 · 회수 목록 — 시험이 이 파일과 대조)
#   제출   bash w1e_ibb.sh start — 사전 점검이 다 통과할 때만 이 파일을 sbatch 한다 (손으로 sbatch 하지 말 것)
#   장     GPU0 = ② → ⑥ · GPU1 = ③ → ① · GPU2 = ⑧ → ⑤ → ④ → ⑦ (장마다 차례로 · 세 장은 동시에)
#   실패   팔 하나가 실패해도 그 장의 다음 팔은 돈다 · 실패는 done 표지 (rc) 와 상태 JSON 에 남는다 · 자동 재실행 없음
#   다시   같은 폴더에서 다시 제출하면 done 표지가 있는 팔은 건너뛰고, 표지 없이 남은 반쪽 출력은 partial/ 로 옮긴 뒤 다시 돈다
#   생산자 code/scripts/suyoung_3d_am_benchmark.py RUN_3WAY = Wave 1D 생산자 (d84db0237) 와 같은 내용 · sha256 3/3 · 바꾸지 않음
#   판정   이 잡은 판정하지 않는다 — 판정 = Wave 1E 평가기 (따로 · 결과 전 구현) · 여기는 기록만
set -u
case "${1:-}" in
  --confirm-first-author-go) ;;
  *) echo "⛔ --confirm-first-author-go 없음 — 아무것도 안 함 (제출 = bash w1e_ibb.sh start)"; exit 2;;
esac
RUN=${SLURM_SUBMIT_DIR:-$PWD}
cd "$RUN" || { echo "⛔ 실행 폴더로 못 감"; echo "=== WAVE1E_RUNNER_RC=3 ==="; exit 3; }
OUT=out_wave1e_d84db0237_ibb
BENCH=code/scripts/suyoung_3d_am_benchmark.py
PY=$HOME/gpu-venv/bin/python
JOBID=${SLURM_JOB_ID:-nojob}
LABEL="DEVELOPMENT_DATA_ONLY / WAVE1E_M3_8C_LAB20261014"
LANE0="w1e_m3_mu25_v00125_8c_s101 w1e_m3_mu25_v0025_8c_s303"
LANE1="w1e_m3_mu25_v0025_10c_s101 w1e_m3_mu25_v0025_8c_s101"
LANE2="w1e_m3_mu00_v0025_8c_s101 w1e_m3_mu25_v0025_8c_s202 w1e_m3_mu25_v0025_8c_sh05 w1e_m3_mu25_v0025_6c_s101"
EXP_NUMPY=1.26.4
EXP_TAICHI=1.7.3

mkdir -p "$OUT/arm_logs" "$OUT/done" "$OUT/notrun" "$OUT/lanes" "$OUT/partial"
say(){ echo "[$(date '+%F %T')] $*"; }
lsay(){ say "$2" | tee -a "$OUT/lanes/lane$1.log"; }
gate_fail(){
  say "⛔ $1 — 팔을 하나도 돌리지 않음"
  printf '%s\n' "job=$JOBID" "reason=$1" > "$OUT/GATE_FAIL"
  echo "=== WAVE1E_RUNNER_RC=3 ==="
  exit 3
}

say "=== WAVE 1E START | SLURM_JOB_ID=$JOBID | GPUS=${CUDA_VISIBLE_DEVICES:-} | CPUS=${SLURM_CPUS_PER_TASK:-?} ==="
rm -f "$OUT/GATE_FAIL" "$OUT/JOB_FINISHED" "$OUT"/notrun/*.notrun
echo "$JOBID $(date -u '+%FT%TZ')" > "$OUT/JOB_STARTED"

# G1 · 배정 = 한 노드 · RTX 3090 세 장 (장 번호는 잡이 받은 순서대로 GPU0 · GPU1 · GPU2)
IFS=, read -r -a GPUS <<< "${CUDA_VISIBLE_DEVICES:-}"
[ "${#GPUS[@]}" = 3 ] || gate_fail "GPU 가 3 장이 아님 (CUDA_VISIBLE_DEVICES='${CUDA_VISIBLE_DEVICES:-}')"
for g in "${GPUS[@]}"; do [ -n "$g" ] || gate_fail "빈 GPU 번호 (CUDA_VISIBLE_DEVICES='${CUDA_VISIBLE_DEVICES:-}')"; done
if [ "${GPUS[0]}" = "${GPUS[1]}" ] || [ "${GPUS[0]}" = "${GPUS[2]}" ] || [ "${GPUS[1]}" = "${GPUS[2]}" ]; then
  gate_fail "GPU 번호가 겹침 (CUDA_VISIBLE_DEVICES='${CUDA_VISIBLE_DEVICES:-}')"
fi
[ "${SLURM_JOB_NUM_NODES:-1}" = 1 ] || gate_fail "노드가 1 개가 아님 (SLURM_JOB_NUM_NODES=${SLURM_JOB_NUM_NODES:-})"

# G2 · 생산자 코드 = Wave 1D 생산자 (d84db0237) 와 같은 바이트
cat > "$OUT/code_manifest.sha256" <<'W1E_SHA_EOF'
3b0b47e4f43c6e4ee92d045eb506896c163aba6cd3edd92d7d1e07526c726107  code/scripts/suyoung_3d_am_benchmark.py
3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22  code/scripts/suyoung_3d_stage4_dev.py
e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a  code/scripts/additives.py
W1E_SHA_EOF
sha256sum -c "$OUT/code_manifest.sha256" || gate_fail "생산자 코드 sha256 다름 (Wave 1D 생산자 d84db0237 와 같아야 함)"
say "SHA 3/3 OK"

# G3 · 환경 = Wave 1D 와 같은 판 (python 3.10 · numpy 1.26.4 · taichi 1.7.3 · ~/gpu-venv)
[ -f "$HOME/gpu-venv/bin/activate" ] || gate_fail "gpu-venv 없음 (activate)"
set +u   # module (셸 함수) · activate 는 set -u 를 모른다 — 안 묶인 변수 하나로 잡 전체가 끝나지 않게
if command -v module > /dev/null 2>&1; then module load cuda/12.1; MODRC=$?; else MODRC=127; fi
. "$HOME/gpu-venv/bin/activate"
set -u
[ "$MODRC" = 0 ] || say "⚠ module load cuda/12.1 rc=$MODRC — 이어감 (Taichi CUDA 는 드라이버로 돈다 · 장마다 U10 이 GPU 를 확인)"
[ -x "$PY" ] || gate_fail "gpu-venv python 없음"
PROBE='import sys, numpy, taichi; print("W1E_VERSION_PROBE %d.%d.%d %s %s" % (sys.version_info[0], sys.version_info[1], sys.version_info[2], numpy.__version__, ".".join(str(v) for v in taichi.__version__)))'
read -r _TAG PYV NPV TIV <<< "$("$PY" -c "$PROBE" 2>/dev/null | grep '^W1E_VERSION_PROBE ' | tail -1)"
case "${PYV:-}" in 3.10.*) ;; *) gate_fail "python 판 다름 (${PYV:-없음} · 기대 3.10.x)";; esac
[ "${NPV:-}" = "$EXP_NUMPY" ] || gate_fail "numpy 판 다름 (${NPV:-없음} · 기대 $EXP_NUMPY)"
[ "${TIV:-}" = "$EXP_TAICHI" ] || gate_fail "taichi 판 다름 (${TIV:-없음} · 기대 $EXP_TAICHI)"
say "ENV OK python $PYV · numpy $NPV · taichi $TIV"
"$PY" - "$OUT/env_ibb_wave1e.json" "$JOBID" "$MODRC" "${CUDA_VISIBLE_DEVICES:-}" "${SLURM_CPUS_PER_TASK:-}" <<'W1E_ENV_PY'
import json, subprocess, sys, time
out, job, modrc, cvd, cpus = sys.argv[1:6]


def ver(m):
    try:
        mod = __import__(m)
    except Exception as e:
        return "missing:" + type(e).__name__
    v = getattr(mod, "__version__", None)
    return ".".join(str(x) for x in v) if isinstance(v, (tuple, list)) else str(v)


try:
    r = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
                       capture_output=True, text=True, timeout=30)
    gpu = [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]
except Exception as e:
    gpu = ["unavailable:" + type(e).__name__]
rec = dict(
    label="DEVELOPMENT_DATA_ONLY / WAVE1E_M3_8C_LAB20261014",
    number_tag="개발 자료 · GPU 첫 실행",
    machine_alias="ibb",
    utc_time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    slurm_job_id=job,
    cuda_visible_devices=cvd,
    n_gpus_allocated=len([g for g in cvd.split(",") if g]),
    slurm_cpus_per_task=cpus,
    module_load_cuda_rc=int(modrc),
    python_version=sys.version.split()[0],
    numpy=ver("numpy"),
    scipy=ver("scipy"),
    taichi=ver("taichi"),
    cupy=ver("cupy"),
    gpu_summary=gpu,
    producer_same_content_as_commit="d84db02379e57733463318faac46684460e83693",
)
with open(out, "w", encoding="utf-8") as f:
    f.write(json.dumps(rec, indent=2, ensure_ascii=False) + "\n")
W1E_ENV_PY

arm_params(){
  case "$1" in
    w1e_m3_mu25_v0025_8c_s101)  NO=1; MU=0.25; MACH=0.0025; CELLS=8; SHIFT=0.0; SEED=101;;
    w1e_m3_mu25_v00125_8c_s101) NO=2; MU=0.25; MACH=0.00125; CELLS=8; SHIFT=0.0; SEED=101;;
    w1e_m3_mu25_v0025_10c_s101) NO=3; MU=0.25; MACH=0.0025; CELLS=10; SHIFT=0.0; SEED=101;;
    w1e_m3_mu25_v0025_8c_sh05)  NO=4; MU=0.25; MACH=0.0025; CELLS=8; SHIFT=0.5; SEED=101;;
    w1e_m3_mu25_v0025_8c_s202)  NO=5; MU=0.25; MACH=0.0025; CELLS=8; SHIFT=0.0; SEED=202;;
    w1e_m3_mu25_v0025_8c_s303)  NO=6; MU=0.25; MACH=0.0025; CELLS=8; SHIFT=0.0; SEED=303;;
    w1e_m3_mu25_v0025_6c_s101)  NO=7; MU=0.25; MACH=0.0025; CELLS=6; SHIFT=0.0; SEED=101;;
    w1e_m3_mu00_v0025_8c_s101)  NO=8; MU=0.0; MACH=0.0025; CELLS=8; SHIFT=0.0; SEED=101;;
    *) return 1;;
  esac
}

run_arm(){  # $1 장 번호 · $2 장치 번호 · $3 팔 이름
  local k=$1 dev=$2 a=$3 rc t0 t1 j=0 n=0 hj=- hn=- tag P f
  local J=$OUT/$a.json N=$OUT/$a.npz L=$OUT/arm_logs/$a.log D=$OUT/done/$a.done
  local -a ARGV
  if [ -e "$D" ]; then
    lsay "$k" "[GPU$k dev=$dev][SKIP-DONE] $a (done 표지가 이미 있음 · 자동으로 다시 돌리지 않음)"
    return 0
  fi
  if [ -e "$J" ] || [ -e "$N" ] || [ -e "$L" ]; then
    P=$OUT/partial/$a.$(date +%s)
    mkdir -p "$P"
    for f in "$J" "$N" "$L"; do [ -e "$f" ] && mv -f "$f" "$P"/; done
    lsay "$k" "[GPU$k dev=$dev][PARTIAL-MOVED] $a → $P (done 표지 없이 남은 반쪽 출력)"
  fi
  if arm_params "$a"; then :; else lsay "$k" "[GPU$k dev=$dev][FAIL] $a 모르는 팔 이름"; return 0; fi
  ARGV=(--name "$a" --am-model full_mpm --mu-am-se "$MU" --platen-mach "$MACH" --cells "$CELLS"
        --grid-origin-shift "$SHIFT" --seed "$SEED" --dens-gen lab20261014
        --damp-load-dev 0.0 --damp-unload 0.05 --voxel-downsample 1 --max-load-steps 480000
        --save-state "$N" --label "$LABEL" --arch cuda --out "$J")
  t0=$(date +%s)
  lsay "$k" "[GPU$k dev=$dev][START] $a (no=$NO model=full_mpm mu=$MU mach=$MACH cells=$CELLS shift=$SHIFT seed=$SEED)"
  CUDA_VISIBLE_DEVICES=$dev "$PY" "$BENCH" RUN_3WAY "${ARGV[@]}" > "$L" 2>&1
  rc=$?
  t1=$(date +%s)
  if [ -s "$J" ]; then j=1; hj=$(sha256sum < "$J" | cut -c1-64); fi
  if [ -s "$N" ]; then n=1; hn=$(sha256sum < "$N" | cut -c1-64); fi
  printf '%s\n' "arm=$a" "no=$NO" "lane=$k" "gpu_dev=$dev" "rc=$rc" "receipt=$j" "npz=$n" \
    "json_sha256=$hj" "npz_sha256=$hn" "start_epoch=$t0" "end_epoch=$t1" "wall_s=$((t1 - t0))" \
    "slurm_job_id=$JOBID" > "$D.tmp" && mv -f "$D.tmp" "$D"
  if [ "$j" = 1 ]; then tag=DONE; else tag=FAIL; fi
  lsay "$k" "[GPU$k dev=$dev][$tag] $a rc=$rc receipt=$j npz=$n wall_s=$((t1 - t0))"
  return 0
}

lane(){  # $1 장 번호 · $2 장치 번호 · 나머지 = 그 장의 팔 (차례대로)
  local k=$1 dev=$2 a rc
  shift 2
  lsay "$k" "[GPU$k dev=$dev][U10] U10_UNIT --arch cuda"
  CUDA_VISIBLE_DEVICES=$dev "$PY" "$BENCH" U10_UNIT --arch cuda --out "$OUT/u10_unit_cuda_lane$k.json" \
    > "$OUT/arm_logs/u10_lane$k.log" 2>&1
  rc=$?
  if [ "$rc" = 0 ]; then
    lsay "$k" "[GPU$k dev=$dev][U10-PASS]"
  else
    lsay "$k" "[GPU$k dev=$dev][U10-FAIL rc=$rc] 이 장의 팔을 돌리지 않음: $*"
    for a in "$@"; do
      [ -e "$OUT/done/$a.done" ] || printf '%s\n' "arm=$a" "lane=$k" "gpu_dev=$dev" "reason=U10_FAIL" \
        "u10_rc=$rc" "slurm_job_id=$JOBID" > "$OUT/notrun/$a.notrun"
    done
    return 0
  fi
  for a in "$@"; do run_arm "$k" "$dev" "$a"; done
  lsay "$k" "[GPU$k dev=$dev][LANE-END]"
}

lane 0 "${GPUS[0]}" $LANE0 &
lane 1 "${GPUS[1]}" $LANE1 &
lane 2 "${GPUS[2]}" $LANE2 &
wait
say "--- 세 장 끝 ---"

"$PY" - "$OUT" "$JOBID" "0:${LANE0// /,};1:${LANE1// /,};2:${LANE2// /,}" <<'W1E_SUM_PY'
import hashlib, json, os, sys, time
out, job, spec = sys.argv[1:4]
lanes = {}
for part in spec.split(";"):
    k, names = part.split(":")
    lanes[k] = [a for a in names.split(",") if a]


def kv(path):
    d = {}
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            for ln in f:
                if "=" in ln:
                    key, val = ln.rstrip("\n").split("=", 1)
                    d[key] = val
    return d


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


arms = {}
for k, names in lanes.items():
    for i, a in enumerate(names):
        done = kv(os.path.join(out, "done", a + ".done"))
        notrun = kv(os.path.join(out, "notrun", a + ".notrun"))
        jp = os.path.join(out, a + ".json")
        npth = os.path.join(out, a + ".npz")
        rec, err = None, None
        if os.path.isfile(jp) and os.path.getsize(jp) > 0:
            try:
                with open(jp, encoding="utf-8") as f:
                    rec = json.load(f)
            except Exception as e:
                err = "corrupt_json:" + type(e).__name__
        row = dict(lane=int(k), lane_order=i + 1, gpu_dev=done.get("gpu_dev"),
                   rc=int(done["rc"]) if "rc" in done else None, done_marker=bool(done),
                   notrun=notrun.get("reason"), receipt=isinstance(rec, dict), receipt_error=err,
                   npz=os.path.isfile(npth) and os.path.getsize(npth) > 0,
                   wall_s=int(done["wall_s"]) if "wall_s" in done else None)
        if isinstance(rec, dict):
            v = rec.get("verdict") if isinstance(rec.get("verdict"), dict) else {}
            row.update(status=rec.get("status"), u4_real_load_verified=v.get("u4_real_load_verified"),
                       recontact_after_detach=rec.get("recontact_after_detach"),
                       recontact_event_count=rec.get("recontact_event_count"),
                       nonfinite_count=rec.get("nonfinite_count"), name_in_receipt=rec.get("name"),
                       label_in_receipt=rec.get("label"), state_npz_sha256=rec.get("state_npz_sha256"))
            row["npz_sha256_matches_receipt"] = bool(row["npz"]) and sha(npth) == rec.get("state_npz_sha256")
        arms[a] = row
n = len(arms)
with_rec = [a for a, r in arms.items() if r["receipt"]]
missing = sorted(a for a, r in arms.items() if not r["receipt"])
npz_bad = sorted(a for a in with_rec if arms[a].get("npz_sha256_matches_receipt") is not True)
name_bad = sorted(a for a in with_rec if not (arms[a].get("name_in_receipt") == a))
ok = not missing and not npz_bad and not name_bad
res = dict(
    label="DEVELOPMENT_DATA_ONLY / WAVE1E_M3_8C_LAB20261014",
    number_tag="개발 자료 · GPU 첫 실행",
    slurm_job_id=job,
    utc_time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    runner_status="ALL_RECEIPTS" if ok else "MISSING_OR_BAD_RECEIPTS",
    verdict_note="러너 기록일 뿐 — 판정 = Wave 1E 평가기 (따로) · rc 1 + 영수증 = 기록된 결과 (예: 재접촉 INCOMPLETE)",
    n_arms_planned=n,
    n_receipts=len(with_rec),
    n_rc0=sum(1 for a in with_rec if arms[a]["rc"] == 0),
    n_rc_nonzero_with_receipt=sum(1 for a in with_rec if not (arms[a]["rc"] == 0)),
    arms_missing_receipt=missing,
    arms_npz_sha_mismatch=npz_bad,
    arms_name_mismatch=name_bad,
    arms_notrun=sorted(a for a, r in arms.items() if r["notrun"]),
    lanes=lanes,
    arms=arms,
)
with open(os.path.join(out, "wave1e_run_status.json"), "w", encoding="utf-8") as f:
    f.write(json.dumps(res, indent=2, ensure_ascii=False) + "\n")
print("runner_status=%s receipts=%d/%d rc0=%d missing=%s npz_bad=%s notrun=%s" % (
    res["runner_status"], res["n_receipts"], n, res["n_rc0"], ",".join(missing) or "-",
    ",".join(npz_bad) or "-", ",".join(res["arms_notrun"]) or "-"))
sys.exit(0 if ok else 1)
W1E_SUM_PY
RC=$?
date -u '+%FT%TZ' > "$OUT/JOB_FINISHED"
echo "$JOBID" >> "$OUT/JOB_FINISHED"
(cd "$OUT" && find . -type f -not -name SHA256SUMS | LC_ALL=C sort | while read -r f; do sha256sum "$f"; done > SHA256SUMS)
say "다음: bash w1e_ibb.sh collect (가져올 묶음 + npz ①②③④ 목록)"
echo "=== WAVE1E_RUNNER_RC=$RC ==="
exit "$RC"
