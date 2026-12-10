#!/usr/bin/env bash
# =============================================================================
# test_k1g8_finish_block.sh — K1 G8 40점 완료 · 표 · 장부 · C2 부피 · 큐 블록 ① 재개 블록 가짜 HOME 시험
#
#   bash tools/space/test_k1g8_finish_block.sh           # 구조 1 + 양성 2 + 음성 19
#   bash tools/space/test_k1g8_finish_block.sh --mutate  # 검사 한 줄씩 끄고 빨개지는지 → '변이 k/K 빨강'
#   KEEP=1 · ONLY="c01 c10" · VERBOSE=1 · PY_TEST=/path/to/python
#
# 블록 원문은 kb/projects/space_k1_alpha_T_tools_2026_12_01.md 의
# '## kgy G8 DFT 40점 완료 · 표 · 장부 기록 · C2 부피 · 큐 블록 ① 재개 블록 (12-10)' 절 첫 ```bash 울타리에서 그대로 읽는다.
# 시험에서 바꾸는 것:
#   · kgy 전용 PY → 로컬 numpy+ase 있는 python
#   · 가짜 체크포인트 해시를 쓰는 테스트 clone 커밋 (6 개 봉인 파일 해시와 watch_k1_queue.sh 해시는 원본 100% 그대로 검증)
#
# 가짜: HOME · nvidia-smi · sleep (0.2 초 상한) · 가짜 torch/fairchem(PYTHONPATH · 계산기는 대기만) · 40 점 scf.out
# 진짜: bash · coreutils · git · tmux (전용 서버) · 봉인 판 k1_alpha.py · disorder_ensemble_diffusion.py · watch_force_check.sh · watch_k1_queue.sh
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=$REPO/kb/projects/space_k1_alpha_T_tools_2026_12_01.md
HEADING='## kgy G8 DFT 40점 완료 · 표 · 장부 기록 · C2 부피 · 큐 블록 ① 재개 블록 (12-10)'
SEALED=2b87799e05f312e31b0a8b150bf2de1057e4a8a5
KGY_PY='PY=/home/kgy/apps/miniforge3/envs/uma/bin/python'
MODE=${1:-test}

PY_BIN=""
for cand in "${PY_TEST:-}" /tmp/venv_agy_theta/bin/python "$(command -v python3 2>/dev/null || true)"; do
  [ -n "$cand" ] && [ -x "$cand" ] && "$cand" -c "import numpy, ase" >/dev/null 2>&1 && { PY_BIN=$cand; break; }
done
[ -n "$PY_BIN" ] || { echo "⛔ numpy+ase 있는 python 을 못 찾았다 (PY_TEST=... 지정)"; exit 2; }

BLOCK0=$(awk -v h="$HEADING" 'index($0, h) == 1 {f=1; next} f && /^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC")
[ -n "$BLOCK0" ] || { echo "⛔ 블록을 못 찾았다: $DOC '$HEADING'"; exit 2; }

T=$(mktemp -d "${TMPDIR:-/tmp}/k1g8fin.XXXXXX")
cleanup() {
  local s
  for s in "$T"/c*/tmux; do [ -d "$s" ] && TMUX_TMPDIR=$s tmux kill-server >/dev/null 2>&1; done
  if [ "${KEEP:-0}" = 1 ]; then echo "  (임시 폴더 남김: $T)"; else rm -rf "$T"; fi
}
trap cleanup EXIT

# 가짜 UMA 체크포인트 파일 + 테스트 전용 PYTHONPATH (torch + fairchem.core 스텁)
mkdir -p "$T/stub/fairchem/core/calculate" "$T/stub/fairchem_core-2.19.0.dist-info"
printf 'fake uma checkpoint bytes\n' > "$T/fake_uma.pt"
FAKE_CKPT_SHA=$(sha256sum < "$T/fake_uma.pt" | cut -c1-64)
cat > "$T/stub/fairchem_core-2.19.0.dist-info/METADATA" <<'EOF'
Metadata-Version: 2.1
Name: fairchem-core
Version: 2.19.0
EOF
cat > "$T/stub/torch.py" <<'EOF'
__version__ = "2.8.0+cu128"
class _Ver:
    cuda = "12.8"
version = _Ver()
class _Cuda:
    @staticmethod
    def is_available():
        return True
    @staticmethod
    def get_device_name(idx=0):
        return "NVIDIA GeForce RTX 3090"
cuda = _Cuda()
EOF
cat > "$T/stub/fairchem/__init__.py" <<'EOF'
EOF
cat > "$T/stub/fairchem/core/calculate/__init__.py" <<'EOF'
EOF
cat > "$T/stub/fairchem/core/calculate/ase_calculator.py" <<'EOF'
import time
class FAIRChemCalculator:
    def __init__(self, *a, **kw):
        time.sleep(20)
EOF
cat > "$T/stub/fairchem/core/__init__.py" <<'EOF'
import os, sys, time
class _Pred:
    pass
class _Pretrained:
    @staticmethod
    def get_predict_unit(*a, **kw):
        mode = os.environ.get("FAKE_QUEUE_FAIL", "0")
        if mode == "exit":
            os._exit(1)
        if mode == "err":
            sys.stderr.write("Traceback (most recent call last):\nRuntimeError: fake err\n")
            sys.stderr.flush()
            time.sleep(20)
            return _Pred()
        time.sleep(20)
        return _Pred()
pretrained_mlip = _Pretrained()
EOF

# 봉인 clone (원본 2b87799e + 체크포인트 원장만 바꾼 테스트 clone — 6 개 코드/scf.in 해시는 원본 100% 유지)
mkclone() {
  git clone -q --shared --no-checkout "$REPO" "$1" \
    && git -C "$1" sparse-checkout set --cone tools runs/static_ab db/properties db/governance db/structures \
    && git -C "$1" -c advice.detachedHead=false checkout -q --detach "$2"
}
mkclone "$T/wt_test" "$SEALED" || { echo "⛔ 테스트 clone 실패"; exit 2; }
"$PY_BIN" - "$T/wt_test/db/properties/uma_checkpoint_provenance_2026_09_13.json" "$FAKE_CKPT_SHA" <<'PY'
import json, pathlib, sys
p = pathlib.Path(sys.argv[1])
d = json.loads(p.read_text(encoding="utf-8"))
d["기준_체크포인트"]["sha256"] = sys.argv[2]
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
PY
git -C "$T/wt_test" -c user.name=t -c user.email=t@t commit -q -am "test fake uma ckpt sha"
TEST_SHA=$(git -C "$T/wt_test" rev-parse HEAD)

cp -r "$T/wt_test" "$T/wt_other"
echo "# other" >> "$T/wt_other/tools/convention_check.py" && git -C "$T/wt_other" -c user.name=t -c user.email=t@t commit -q -am "other"
cp -r "$T/wt_test" "$T/wt_dirty"
echo "# dirty" >> "$T/wt_dirty/tools/convention_check.py"

# 1 회 생성 fixture (봉인 계획 + G8 40점 scf.in/frame.json/scf.out + main_c1_T293.15 run_summary + k1_env_reference.json + ledger)
mkdir -p "$T/fixture"
PYTHONPATH="$T/stub" K1_UMA_CHECKPOINT="$T/fake_uma.pt" "$PY_BIN" - "$T/wt_test" "$T/fixture" <<'PY'
import json, pathlib, sys
import numpy as np
from ase.io import read, write

W = pathlib.Path(sys.argv[1])
F = pathlib.Path(sys.argv[2])
sys.path.insert(0, str(W / "tools/space"))
import k1_alpha as k

R = F / "root"
R.mkdir(parents=True)
plan = k.seal_plan(card_path=W / k.CARD_REL, ledger=json.loads((W / "db/governance/decisions.json").read_text()))
k.add_decision(plan, "g1", True, "test g1", by="test")
k.add_decision(plan, "discard_ps", 20.0, "test discard", by="test")
k.add_decision(plan, "t_prod_ps", 200.0, "test t_prod", by="test")
k.add_decision(plan, "throughput_ps_per_h_416", 35.0, "test thr", by="test")
k.add_decision(plan, "inference_mode", "turbo", "test mode", by="test")
(R / "k1_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2))

# 환경 지문 기준 저장 (nvidia-smi 는 아래 테스트에서 가짜 드라이버 버전 "560.35.03" 을 반환하게 맞춤)
fp = k.collect_fingerprint("uma", driver_path=str(W / "tools/modelc_v3/disorder_ensemble_diffusion.py"))
fp["nvidia_driver"] = "560.35.03"
ref = {"fingerprint": fp, "fingerprint_sha256": k._sha256_json({x: fp.get(x) for x in k.FP_KEYS}), "utc": "2026-12-07T00:00:00Z"}
(R / "k1_env_reference.json").write_text(json.dumps(ref, ensure_ascii=False, indent=2))

# 장부: 블록 ① 에서 g8_dft 앞까지 모두 done + 완료 MD 런의 run.json 작성 (큐 연장 검사 통과용)
ids1 = plan["sealed"]["stop_order"]["1"]
idx_g8 = ids1.index("g8_dft")
for rid in ids1[:idx_g8]:
    k.append_ledger(R, {"run_id": rid, "attempt": 1, "status": "done", "gpu_h": 1.5})
    sp = k.resolve_run(plan, rid)
    if sp["kind"] == "md":
        rd = R / "runs" / rid
        rd.mkdir(parents=True, exist_ok=True)
        (rd / "run.json").write_text(json.dumps({"run_id": rid, "attempt": 1, "spec": sp}))

# c1 구조 (C1 런 시작용)
a52 = read(str(W / "db/structures/comp1_V0_k444.xyz"))
(R / "configs").mkdir(parents=True)
write(str(R / "configs/c1.xyz"), a52.repeat((2, 2, 2)))

# main_c1_T293.15 run_summary.json (c2-volume 용)
d_c1 = R / "runs/main_c1_T293.15"
d_c1.mkdir(parents=True, exist_ok=True)
(d_c1 / "run_summary.json").write_text(json.dumps({
    "run_id": "main_c1_T293.15", "attempt": 1, "usable": True, "excluded": [],
    "V_mean_A3": 8165.4321, "G2": {"pass": True}
}))

# G8 UMA 2 런 (253.15 · 333.15 K · 40 프레임 extxyz + step info)
import re
from ase import Atoms
tmpl = (W / "runs/static_ab/a/scf.in").read_text()
cell_lines = tmpl.split("CELL_PARAMETERS angstrom")[1].strip().splitlines()[:3]
cell = np.array([[float(x) for x in ln.split()] for ln in cell_lines])
pos_lines = re.findall(r"^\s*([A-Z][a-z]?)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s*$",
                       tmpl.split("ATOMIC_POSITIONS crystal")[1], re.M)
syms = [s for s, _, _, _ in pos_lines]
base_pos = np.array([[float(a), float(b), float(c)] for _, a, b, c in pos_lines]) @ cell
steps = [12500 + 2500 * idx for idx in range(40)]
for T in (253.15, 333.15):
    d = R / f"runs/g8_uma_T{T:.2f}"
    d.mkdir(parents=True, exist_ok=True)
    frames = []
    rows_csv = ["step,t_ps,phase,T_K,V_A3,P_pot_GPa,P_total_GPa,E_pot_eV,E_kin_eV"]
    for idx, st in enumerate(steps):
        disp = np.zeros_like(base_pos)
        disp[0, 0] = 0.0005 * idx
        at = Atoms(symbols=syms, positions=base_pos + disp, cell=cell, pbc=True)
        at.info["step"] = st
        frames.append(at)
        rows_csv.append(f"{st},{st*0.002:.3f},prod,{T:.2f},1016.6,0.05,0.10,-215.7,1.2")
    write(str(d / "traj.xyz"), frames, format="extxyz")
    (d / "thermo.csv").write_text("\n".join(rows_csv) + "\n")
    (d / "run.json").write_text(json.dumps({"run_id": f"g8_uma_T{T:.2f}", "attempt": 1, "spec": {"dt_fs": 2.0, "eq_ps": 20.0, "prod_ps": 200.0}}))
    (d / "run_summary.json").write_text(json.dumps({"run_id": f"g8_uma_T{T:.2f}", "attempt": 1, "usable": True, "tau_V_ps": 0.055}))

# g8-inputs --M 20 으로 진짜 40 점 입력 생성 + 가짜 수렴 scf.out 40 개 작성
D = R / "g8_dft"
class A:
    dft_root = str(D)
    probe = False
    M = 20
k._cli_g8_inputs(A, plan, R)

fblock = "\n".join(f"     atom {i:4d} type  1   force =    0.00010000   0.00020000  -0.00010000" for i in range(1, 53))
SCF_OUT = (
    "     Program PWSCF v.7.4.1 starts on 10Dec2026 at  0:00:01\n"
    "     iteration # 16     ecut=    60.00 Ry     beta= 0.30\n"
    "!    total energy              =  -13918.12345678 Ry\n"
    "     convergence has been achieved in  16 iterations\n"
    "     Forces acting on atoms (cartesian axes, Ry/au):\n\n"
    f"{fblock}\n\n"
    "          total   stress  (Ry/bohr**3)                   (kbar)     P=       1.23\n"
    "   0.00000836   0.00000000   0.00000000          1.23        0.00        0.00\n"
    "   0.00000000   0.00000836   0.00000000          0.00        1.23        0.00\n"
    "   0.00000000   0.00000000   0.00000836          0.00        0.00        1.23\n"
    "     PWSCF        :     26m00.00s CPU       27m00.00s WALL\n"
    "   JOB DONE.\n"
)
for p in sorted(D.glob("k1g8_*")):
    (p / "scf.out").write_text(SCF_OUT)
PY
[ $? = 0 ] || { echo "⛔ fixture 생성 실패"; exit 2; }

BLOCK=$BLOCK0
BLOCK=${BLOCK/"$KGY_PY"/"PY=$PY_BIN"}
BLOCK=${BLOCK/"$SEALED"/"$TEST_SHA"}

OK=0; FAIL=0; MUT_RED=0; MUT_SURV=()
want() { [ -z "${ONLY:-}" ] && return 0; case " $ONLY " in *" $1 "*) return 0;; *) return 1;; esac; }
say()  { if [ "$2" = 0 ]; then OK=$((OK+1)); [ "$MODE" = test ] && echo "  ✓ $1"; else FAIL=$((FAIL+1)); [ "$MODE" = test ] && echo "  ✗ $1"; fi; }

# 가짜 HOME 케이스 셋업 + 실행
run_case() {
  local cid=$1 blk=$2 wt_src=$3 gpu_mib=$4 pre_fn=${5:-:}
  local C=$T/$cid H=$T/$cid/home B=$T/$cid/bin
  rm -rf "$C"
  mkdir -p "$H/work/runs" "$H/.cache/fairchem/models--facebook--UMA" "$B" "$C/tmux"
  cp -a "$T/fixture/root" "$H/work/runs/k1_alpha_kgy_2026_12_07"
  cp "$T/fake_uma.pt" "$H/.cache/fairchem/models--facebook--UMA/uma-s-1p1.pt"
  cp "$REPO/tools/space/watch_k1_queue.sh" "$H/work/runs/watch_k1_queue.sh"
  ln -s "$wt_src" "$H/work/k1_wt"

  cat > "$B/nvidia-smi" <<EOF
#!/usr/bin/env bash
case "\$*" in
  *driver_version*) echo "560.35.03" ;;
  *memory.used,memory.total*) echo "${gpu_mib}, 24576" ;;
  *) echo "Processes: fake" ;;
esac
EOF
  cat > "$B/sleep" <<'EOF'
#!/usr/bin/env bash
/bin/sleep 1.5
EOF
  chmod +x "$B/nvidia-smi" "$B/sleep"

  $pre_fn "$C" "$H" "$B"

  env -i HOME="$H" PATH="$B:/usr/local/bin:/usr/bin:/bin" TMUX_TMPDIR="$C/tmux" \
    PYTHONPATH="$T/stub" FAKE_QUEUE_FAIL="${FAKE_QUEUE_FAIL:-0}" \
    bash -c "$blk" > "$C/out.txt" 2>&1
  LAST_RC=$?
  LAST_OUT="$C/out.txt"
  LAST_H="$H"
  LAST_C="$C"
  if [ "${VERBOSE:-0}" = 1 ]; then echo "--- $cid (rc=$LAST_RC) ---"; cat "$LAST_OUT"; fi
}

# 프리-훅들
pre_c2_already() {
  "$PY_BIN" - "$2/work/runs/k1_alpha_kgy_2026_12_07/k1_plan.json" <<'PY'
import json, pathlib, sys
p = pathlib.Path(sys.argv[1]); d = json.loads(p.read_text())
d["decisions"].append({"key": "c2_volume_A3", "value": 8165.4321, "why": "already", "by": "test", "utc": "2026-12-09T00:00:00Z"})
p.write_text(json.dumps(d, ensure_ascii=False, indent=2))
PY
}
pre_k1q_up()     { TMUX_TMPDIR="$1/tmux" tmux new -d -s k1_q "sleep 30"; }
pre_k1g8_up()    { TMUX_TMPDIR="$1/tmux" tmux new -d -s k1g8 "sleep 30"; }
pre_no_d()       { rm -rf "$2/work/runs/k1_alpha_kgy_2026_12_07/g8_dft"; }
pre_39_pts()     { rm -f "$(ls "$2/work/runs/k1_alpha_kgy_2026_12_07/g8_dft"/k1g8_*/scf.out | tail -1)"; }
pre_extra_dir()  { mkdir -p "$2/work/runs/k1_alpha_kgy_2026_12_07/g8_dft/stray_dir"; }
pre_unconv()     { sed -i 's/convergence has been achieved/convergence NOT achieved/' "$(ls "$2/work/runs/k1_alpha_kgy_2026_12_07/g8_dft"/k1g8_*/scf.out | head -1)"; }
pre_bad_ws()     { echo "# tamper" >> "$2/work/runs/watch_k1_queue.sh"; }
pre_bad_fp()     { sed -i 's/560.35.03/550.00.00/' "$2/work/runs/k1_alpha_kgy_2026_12_07/k1_env_reference.json"; }
pre_bad_tmpl()   { sed -i 's/ecutwfc *= *60/ecutwfc = 70/' "$(ls "$2/work/runs/k1_alpha_kgy_2026_12_07/g8_dft"/k1g8_*/scf.in | head -1)"; }
pre_no_wall()    { sed -i '/PWSCF/d' "$(ls "$2/work/runs/k1_alpha_kgy_2026_12_07/g8_dft"/k1g8_*/scf.out | head -1)"; }
pre_g8_done()    { echo '{"run_id":"g8_dft","status":"done","gpu_h":17.5,"utc":"2026-12-10T00:00:00Z"}' >> "$2/work/runs/k1_alpha_kgy_2026_12_07/k1_ledger.jsonl"; }
pre_bad_c1()     { sed -i 's/"usable": true/"usable": false/' "$2/work/runs/k1_alpha_kgy_2026_12_07/runs/main_c1_T293.15/run_summary.json"; }
pre_stop_file()  { echo '{"why":"test"}' > "$2/work/runs/k1_alpha_kgy_2026_12_07/k1_stop.json"; }
pre_log_exists() { mkdir -p "$2/work/runs/k1_alpha_kgy_2026_12_07/logs"; echo "old" > "$2/work/runs/k1_alpha_kgy_2026_12_07/logs/queue_4_b1.log"; }
pre_q_exit()     { :; }
pre_q_err()      { :; }

run_suite() {
  local blk=$1
  OK=0; FAIL=0

  # 0. 구조 검사 (원본 BLOCK0)
  if want s01; then
    grep -q '^set +H$' <<< "$BLOCK0" \
      && grep -q "2b87799e05f312e31b0a8b150bf2de1057e4a8a5" <<< "$BLOCK0" \
      && grep -q "699ae43fb96bf47ccb871dda616632841ad627fcc8b811fadd9b0691c0a46ca9  tools/space/k1_alpha.py" <<< "$BLOCK0" \
      && grep -q "88d31fe22e78af544d3c41a5bf584fc38975e0e313a1e47e772d2350eb9fdcb7  tools/modelc_v3/disorder_ensemble_diffusion.py" <<< "$BLOCK0" \
      && grep -q "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" <<< "$BLOCK0" \
      && grep -q "ccd77252444a910c2b2c48ab6b1953ef93d6c928a01205ed4418fcf336371d68  tools/doping/watch_force_check.sh" <<< "$BLOCK0" \
      && grep -q "758e05ca4191448c99626e6f1356f1a987ce76b4b3a80a7e8c0d7b53a770ce83  tools/doping/generate_dft_inputs.py" <<< "$BLOCK0" \
      && grep -q "bfcc640cbe4de4b46c10223025ff02522f7e56e532118bbb8757aa5ed7fcc141  runs/static_ab/a/scf.in" <<< "$BLOCK0" \
      && grep -q "44f53041d270df85ae8723f95c705ef27b9306659c7bba9912be7d2d5dc811cd" <<< "$BLOCK0" \
      && grep -q -- "--k1_block 1" <<< "$BLOCK0" \
      && ! grep -q "git push" <<< "$BLOCK0"
    say "[구조] 원문 블록: set +H · 봉인 2b87799e · 지문 여섯 · watch 해시 · --k1_block 1" $?
  fi

  # 양성 1: 정상 완료 (c2_volume_A3 미결정 → 자동 적용 + ledger g8_dft 18.000 GPU-h + tmux k1_q --k1_block 1 기동 + 원시 값 미출력)
  if want p01; then
    FAKE_QUEUE_FAIL=0 run_case c_p01 "$blk" "$T/wt_test" 3853 :
    local R=$LAST_H/work/runs/k1_alpha_kgy_2026_12_07
    grep -q "✅ 띄움" "$LAST_OUT" \
      && grep -q "PWSCF WALL 합 = 18.000 GPU-h (40/40 점 · 점당 평균 27.0 분)" "$LAST_OUT" \
      && grep -q "✓ 장부 g8_dft=done" "$LAST_OUT" \
      && grep -q "결정 6 건" "$LAST_OUT" \
      && grep -q "G8 DFT \[끝\]" "$LAST_OUT" \
      && ! grep -qE "8165\.43|-13918\.12|P_dft_GPa" "$LAST_OUT" \
      && TMUX_TMPDIR="$LAST_C/tmux" tmux has-session -t k1_q 2>/dev/null \
      && "$PY_BIN" - "$R" <<'PY'
import json, pathlib, sys
R = pathlib.Path(sys.argv[1])
tb = json.loads((R / "g8_table.json").read_text())
assert tb["n"] == 40 and len(tb["rows"]) == 40
led = [json.loads(x) for x in (R / "k1_ledger.jsonl").read_text().splitlines() if x.strip()]
g8 = [r for r in led if r["run_id"] == "g8_dft"]
assert len(g8) == 1 and g8[0]["status"] == "done" and abs(g8[0]["gpu_h"] - 18.0) < 1e-6
pl = json.loads((R / "k1_plan.json").read_text())
c2 = [d for d in pl["decisions"] if d["key"] == "c2_volume_A3"]
assert len(c2) == 1 and abs(c2[0]["value"] - 8165.4321) < 1e-6
PY
    say "[양성 1] 40점 표 · WALL 18.000 GPU-h · 장부 g8_dft · c2-volume 결정 · tmux k1_q (--k1_block 1) · 원시 값 미출력" $?
  fi

  # 양성 2: c2_volume_A3 이미 결정된 경우 중복 덧붙임 없이 통과
  if want p02; then
    FAKE_QUEUE_FAIL=0 run_case c_p02 "$blk" "$T/wt_test" 3853 pre_c2_already
    local R=$LAST_H/work/runs/k1_alpha_kgy_2026_12_07
    grep -q "✅ 띄움" "$LAST_OUT" \
      && grep -q "c2_volume_A3 이미 결정됨" "$LAST_OUT" \
      && "$PY_BIN" - "$R/k1_plan.json" <<'PY'
import json, pathlib, sys
pl = json.loads(pathlib.Path(sys.argv[1]).read_text())
assert sum(1 for d in pl["decisions"] if d["key"] == "c2_volume_A3") == 1
PY
    say "[양성 2] c2_volume_A3 기결정 시 중복 없이 통과" $?
  fi

  # 음성 1–19
  check_neg() {
    local id=$1 label=$2 wt=$3 gpu=$4 hook=$5 expect_pat=$6 no_led=${7:-1}
    want "$id" || return 0
    local fq=0
    [ "$hook" = pre_q_exit ] && fq=exit
    [ "$hook" = pre_q_err ] && fq=err
    FAKE_QUEUE_FAIL=$fq run_case "c_$id" "$blk" "$wt" "$gpu" "$hook"
    local R=$LAST_H/work/runs/k1_alpha_kgy_2026_12_07
    local ok=0
    grep -q "⛔ 멈췄다" "$LAST_OUT" && ! grep -q "✅ 띄움" "$LAST_OUT" && grep -qE "$expect_pat" "$LAST_OUT" && ok=1
    if [ "$no_led" = 1 ] && [ -f "$R/k1_ledger.jsonl" ] && [ "$hook" != pre_g8_done ]; then
      grep -q '"g8_dft"' "$R/k1_ledger.jsonl" && ok=0
    fi
    if [ "$hook" != pre_k1q_up ] && [ "$hook" != pre_q_err ]; then
      TMUX_TMPDIR="$LAST_C/tmux" tmux has-session -t k1_q 2>/dev/null && ok=0
    fi
    say "[음성 $id] $label" $((1 - ok))
  }

  check_neg n01 "tmux k1_q 살아 있음 → ① 멈춤" "$T/wt_test" 3853 pre_k1q_up "tmux k1_q 가 살아" 1
  check_neg n02 "tmux k1g8 살아 있음 → ① 멈춤" "$T/wt_test" 3853 pre_k1g8_up "tmux k1g8 가 아직" 1
  check_neg n03 "GPU 9,000 MiB (>8,000) → ① 멈춤" "$T/wt_test" 9000 : "GPU 메모리가 이미 9000" 1
  check_neg n04 "g8_dft 폴더 없음 → ① 멈춤" "$T/wt_test" 3853 pre_no_d "폴더가 없다" 1
  check_neg n05 "39점 (scf.out 1개 빠짐) → ① 멈춤" "$T/wt_test" 3853 pre_39_pts "40점 파일 수가" 1
  check_neg n06 "여분 폴더 있음 → ① 멈춤" "$T/wt_test" 3853 pre_extra_dir "40점 파일 수가" 1
  check_neg n07 "1점 미수렴/문제 → ① 멈춤 (watch_force_check)" "$T/wt_test" 3853 pre_unconv "미완 또는 문제 점이 있다" 1
  check_neg n08 "worktree 다른 커밋 → ② 멈춤" "$T/wt_other" 3853 : "== ②" 1
  check_neg n09 "worktree 더러움 → ② 멈춤" "$T/wt_dirty" 3853 : "== ②" 1
  check_neg n10 "watch_k1_queue.sh 해시 변조 → ② 멈춤" "$T/wt_test" 3853 pre_bad_ws "watch_k1_queue.sh 없거나" 1
  check_neg n11 "UMA 환경 지문 불일치 → ② 멈춤 (장부 무변경)" "$T/wt_test" 3853 pre_bad_fp "환경 지문이 첫 잡과 다르다" 1
  check_neg n12 "scf.in 템플릿 불일치 → ③ 멈춤 (g8-table)" "$T/wt_test" 3853 pre_bad_tmpl "설정이 승계 템플릿과 다르다" 1
  check_neg n13 "scf.out PWSCF WALL 줄 누락 → ③ 멈춤" "$T/wt_test" 3853 pre_no_wall "PWSCF WALL 파싱 실패" 1
  check_neg n14 "g8_dft 이미 장부 done → ③ 멈춤 (중복 기록 방지)" "$T/wt_test" 3853 pre_g8_done "g8_dft 현재 장부 상태: done" 1
  check_neg n15 "main_c1_T293.15 미가용 → ③ 멈춤 (장부 무변경)" "$T/wt_test" 3853 pre_bad_c1 "쓸 수 있는 시도가 없다" 1
  check_neg n16 "k1_stop.json 존재 → ③ 멈춤 (장부 무변경)" "$T/wt_test" 3853 pre_stop_file "k1_stop.json 이 있다" 1
  check_neg n17 "queue_4_b1.log 이미 존재 → ⑤ 멈춤 (덮기 방지)" "$T/wt_test" 3853 pre_log_exists "queue_4_b1.log 가 이미 있다" 0
  check_neg n18 "큐 기동 직후 조기 종료 → ⑤ 멈춤" "$T/wt_test" 3853 pre_q_exit "tmux k1_q 가 30 초 안에" 0
  check_neg n19 "큐 로그에 Traceback 기록 → ⑤ 멈춤" "$T/wt_test" 3853 pre_q_err "queue_4_b1.log 에 오류가 있다" 0
}

if [ "$MODE" = "--mutate" ]; then
  mut() {
    local name=$1 from=$2 to=$3 only_case=$4
    local mb=${BLOCK/"$from"/"$to"}
    [ "$mb" != "$BLOCK" ] || { echo "  ⛔ 변이 치환 안 됨: $name"; MUT_SURV+=("$name(unchanged)"); return; }
    ONLY="$only_case" run_suite "$mb"
    if [ "$FAIL" -gt 0 ]; then
      MUT_RED=$((MUT_RED+1)); echo "  ✓ 변이 빨강: $name"
    else
      MUT_SURV+=("$name"); echo "  ✗ 변이 살아남음: $name"
    fi
  }
  mut "m01_k1q_guard"    '! tmux has-session -t k1_q 2>/dev/null' 'true' n01
  mut "m02_k1g8_guard"   '! tmux has-session -t k1g8 2>/dev/null' 'true' n02
  mut "m03_gpu_guard"    '[ "$GU" -le 8000 ]'                     'true' n03
  mut "m04_d_exists"     '[ -d $D ]'                              'true' n04
  mut "m05_count_40"     '[ "$NO" = 40 ]'                         'true' n05
  mut "m06_extra_dir"    '[ "$NA" = 40 ]'                         'true' n06
  mut "m07_wf_check"     'grep -aq "완료 40 / 40 · 진행 0 · 문제 0" <<< "$WO"' 'true' n07
  mut "m08_head_check"   "[ \"\$(git -C \$W rev-parse HEAD)\" = $TEST_SHA ]" 'true' n08
  mut "m09_dirty_check"  '[ -z "$(git -C $W status --porcelain --untracked-files=no -- tools db runs/static_ab)" ]' 'true' n09
  mut "m10_ws_hash"      '[ "$(sha256sum $WS | cut -c1-64)" = 44f53041d270df85ae8723f95c705ef27b9306659c7bba9912be7d2d5dc811cd ]' 'true' n10
  mut "m11_uma_fp"       'ref=k.check_or_init_reference(R,fp,first_job=False)' 'ref={"fingerprint_sha256":"0"*64}' n11
  mut "m12_wall_check"   'if len(outs)!=40 or n_ok!=40:'          'if False:' n13
  mut "m13_dup_g8"       'sys.exit(0 if st!="done" else 1)'       'sys.exit(0)' n14
  mut "m14_c2_dry"       '$PY tools/space/k1_alpha.py c2-volume --root $R' 'true' n15
  mut "m15_stop_guard"   '[ ! -e $R/k1_stop.json ]'               'true' n16
  mut "m16_log_exists"   '[ ! -e $R/logs/queue_4_b1.log ]'        'true' n17
  mut "m17_q_alive"      'tmux has-session -t k1_q 2>/dev/null'   'true' n18
  mut "m18_q_log_err"    '! grep -aqE "⛔|Traceback|RefuseStart" $R/logs/queue_4_b1.log' 'true' n19
  TOTAL=$((MUT_RED + ${#MUT_SURV[@]}))
  echo "변이 ${MUT_RED}/${TOTAL} 빨강"
  [ "${#MUT_SURV[@]}" = 0 ] || { echo "살아남음: ${MUT_SURV[*]}"; exit 1; }
  exit 0
fi

run_suite "$BLOCK"
echo "합계: ${OK} 통과 · ${FAIL} 실패"
[ "$FAIL" = 0 ]
