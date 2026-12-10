#!/usr/bin/env bash
# =============================================================================
# test_k1_block2_block.sh — K1 블록 ② (14런) 실행 블록 가짜 HOME 시험
#
#   bash tools/space/test_k1_block2_block.sh           # 구조 1 + 양성 1 + 음성 14
#   bash tools/space/test_k1_block2_block.sh --mutate  # 변이 14/14 빨강
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=$REPO/kb/projects/space_k1_alpha_T_tools_2026_12_01.md
HEADING='## kgy K1 블록 ② 실행 블록 (바깥 6 · C3 · C4 · C5 · C6 · 14런 · 12-11)'
SEALED=2b87799e05f312e31b0a8b150bf2de1057e4a8a5
KGY_PY='PY=/home/kgy/apps/miniforge3/envs/uma/bin/python'
MODE=${1:-test}

PY_BIN=""
for cand in "${PY_TEST:-}" /tmp/venv_agy_theta/bin/python "$(command -v python3 2>/dev/null || true)"; do
  [ -n "$cand" ] && [ -x "$cand" ] && "$cand" -c "import numpy, ase" >/dev/null 2>&1 && { PY_BIN=$cand; break; }
done
[ -n "$PY_BIN" ] || { echo "⛔ numpy+ase 있는 python 을 못 찾았다"; exit 2; }

BLOCK0=$(awk -v h="$HEADING" 'index($0, h) == 1 {f=1; next} f && /^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC")
[ -n "$BLOCK0" ] || { echo "⛔ 블록을 못 찾았다: $DOC '$HEADING'"; exit 2; }

T=$(mktemp -d "${TMPDIR:-/tmp}/k1b2.XXXXXX")
cleanup() {
  local s
  for s in "$T"/c*/tmux; do [ -d "$s" ] && TMUX_TMPDIR=$s tmux kill-server >/dev/null 2>&1; done
  if [ "${KEEP:-0}" = 1 ]; then echo "  (임시 폴더 남김: $T)"; else rm -rf "$T"; fi
}
trap cleanup EXIT

mkdir -p "$T/stub/fairchem/core/calculate" "$T/stub/fairchem_core-2.19.0.dist-info"
printf 'fake uma checkpoint bytes b2\n' > "$T/fake_uma.pt"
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
: > "$T/stub/fairchem/__init__.py"
: > "$T/stub/fairchem/core/calculate/__init__.py"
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
            sys.stderr.write("Traceback (most recent call last):\nRuntimeError: fake b2 err\n")
            sys.stderr.flush()
            time.sleep(20)
            return _Pred()
        time.sleep(20)
        return _Pred()
pretrained_mlip = _Pretrained()
EOF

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
git -C "$T/wt_test" -c user.name=t -c user.email=t@t commit -q -am "test fake uma ckpt sha b2"
TEST_SHA=$(git -C "$T/wt_test" rev-parse HEAD)

cp -r "$T/wt_test" "$T/wt_other"
echo "# other" >> "$T/wt_other/tools/convention_check.py" && git -C "$T/wt_other" -c user.name=t -c user.email=t@t commit -q -am "other"
cp -r "$T/wt_test" "$T/wt_dirty"
echo "# dirty" >> "$T/wt_dirty/tools/convention_check.py"

mkdir -p "$T/fixture"
PYTHONPATH="$T/stub" K1_UMA_CHECKPOINT="$T/fake_uma.pt" "$PY_BIN" - "$T/wt_test" "$T/fixture" <<'PY'
import json, pathlib, sys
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
k.add_decision(plan, "c2_volume_A3", 8165.4321, "test c2 vol", by="test")
(R / "k1_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2))

fp = k.collect_fingerprint("uma", driver_path=str(W / "tools/modelc_v3/disorder_ensemble_diffusion.py"))
fp["nvidia_driver"] = "560.35.03"
ref = {"fingerprint": fp, "fingerprint_sha256": k._sha256_json({x: fp.get(x) for x in k.FP_KEYS}), "utc": "2026-12-07T00:00:00Z"}
(R / "k1_env_reference.json").write_text(json.dumps(ref, ensure_ascii=False, indent=2))

# 블록 ① 34/34 전부 완료 + MD 런 run.json 작성
for rid in plan["sealed"]["stop_order"]["1"]:
    k.append_ledger(R, {"run_id": rid, "attempt": 1, "status": "done", "gpu_h": 2.5})
    sp = k.resolve_run(plan, rid)
    if sp["kind"] == "md":
        rd = R / "runs" / rid
        rd.mkdir(parents=True, exist_ok=True)
        (rd / "run.json").write_text(json.dumps({"run_id": rid, "attempt": 1, "spec": sp}))

# c1, c2, c3 구조 (블록 ② 바깥 6런 시작용)
a52 = read(str(W / "db/structures/comp1_V0_k444.xyz"))
(R / "configs").mkdir(parents=True)
for c in ("c1", "c2", "c3"):
    write(str(R / f"configs/{c}.xyz"), a52.repeat((2, 2, 2)))
PY
[ $? = 0 ] || { echo "⛔ fixture 생성 실패"; exit 2; }

BLOCK=$BLOCK0
BLOCK=${BLOCK/"$KGY_PY"/"PY=$PY_BIN"}
BLOCK=${BLOCK/"$SEALED"/"$TEST_SHA"}

OK=0; FAIL=0; MUT_RED=0; MUT_SURV=()
want() { [ -z "${ONLY:-}" ] && return 0; case " $ONLY " in *" $1 "*) return 0;; *) return 1;; esac; }
say()  { if [ "$2" = 0 ]; then OK=$((OK+1)); [ "$MODE" = test ] && echo "  ✓ $1"; else FAIL=$((FAIL+1)); [ "$MODE" = test ] && echo "  ✗ $1"; fi; }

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

pre_k1q_up()     { TMUX_TMPDIR="$1/tmux" tmux new -d -s k1_q "sleep 30"; }
pre_k1g8_up()    { TMUX_TMPDIR="$1/tmux" tmux new -d -s k1g8 "sleep 30"; }
pre_stop_file()  { echo '{"why":"test"}' > "$2/work/runs/k1_alpha_kgy_2026_12_07/k1_stop.json"; }
pre_bad_ws()     { echo "# tamper" >> "$2/work/runs/watch_k1_queue.sh"; }
pre_bad_fp()     { sed -i 's/560.35.03/550.00.00/' "$2/work/runs/k1_alpha_kgy_2026_12_07/k1_env_reference.json"; }
pre_b1_inc()     { sed -i '/"c2_c1_T293.15_Vm1"/d' "$2/work/runs/k1_alpha_kgy_2026_12_07/k1_ledger.jsonl"; }
pre_b2_done() {
  "$PY_BIN" - "$2/work/runs/k1_alpha_kgy_2026_12_07" <<'PY'
import json, pathlib, sys
R = pathlib.Path(sys.argv[1]); plan = json.loads((R / "k1_plan.json").read_text())
with (R / "k1_ledger.jsonl").open("a") as fh:
    for rid in plan["sealed"]["stop_order"]["2"]:
        fh.write(json.dumps({"run_id": rid, "attempt": 1, "status": "done", "gpu_h": 1.0, "utc": "2026-12-11T00:00:00Z"}) + "\n")
PY
}
pre_over_cap()   { echo '{"run_id":"extra","status":"done","gpu_h":400.0,"utc":"2026-12-11T00:00:00Z"}' >> "$2/work/runs/k1_alpha_kgy_2026_12_07/k1_ledger.jsonl"; }
pre_log_exists() { mkdir -p "$2/work/runs/k1_alpha_kgy_2026_12_07/logs"; echo "old" > "$2/work/runs/k1_alpha_kgy_2026_12_07/logs/queue_5_b2.log"; }
pre_q_exit()     { :; }
pre_q_err()      { :; }

run_suite() {
  local blk=$1
  OK=0; FAIL=0

  if want s01; then
    grep -q '^set +H$' <<< "$BLOCK0" \
      && grep -q "2b87799e05f312e31b0a8b150bf2de1057e4a8a5" <<< "$BLOCK0" \
      && grep -q "699ae43fb96bf47ccb871dda616632841ad627fcc8b811fadd9b0691c0a46ca9  tools/space/k1_alpha.py" <<< "$BLOCK0" \
      && grep -q "88d31fe22e78af544d3c41a5bf584fc38975e0e313a1e47e772d2350eb9fdcb7  tools/modelc_v3/disorder_ensemble_diffusion.py" <<< "$BLOCK0" \
      && grep -q "9754324ccf5961d8cf71a4033dd141d74e3e28b9ab629ba785e094a210826332  db/structures/comp1_V0_k444.xyz" <<< "$BLOCK0" \
      && grep -q "44f53041d270df85ae8723f95c705ef27b9306659c7bba9912be7d2d5dc811cd" <<< "$BLOCK0" \
      && grep -q -- "--k1_block 2" <<< "$BLOCK0" \
      && ! grep -q "git push" <<< "$BLOCK0"
    say "[구조] 원문 블록: set +H · 봉인 2b87799e · 지문 셋 · watch 해시 · --k1_block 2" $?
  fi

  if want p01; then
    FAKE_QUEUE_FAIL=0 run_case c_p01 "$blk" "$T/wt_test" 3845 :
    grep -q "✅ 띄움" "$LAST_OUT" \
      && grep -q "블록 ① 완료=True · 블록 ② 대기=14/14" "$LAST_OUT" \
      && grep -q "바깥 0/6 \[진행\]" "$LAST_OUT" \
      && ! grep -q "8165\.43" "$LAST_OUT" \
      && TMUX_TMPDIR="$LAST_C/tmux" tmux has-session -t k1_q 2>/dev/null
    say "[양성 1] 블록 ① 34/34 확인 · UMA 지문 · tmux k1_q (--k1_block 2) 바깥 0/6 [진행] · 원시 값 미출력" $?
  fi

  check_neg() {
    local id=$1 label=$2 wt=$3 gpu=$4 hook=$5 expect_pat=$6 no_launch=${7:-1}
    want "$id" || return 0
    local fq=0
    [ "$hook" = pre_q_exit ] && fq=exit
    [ "$hook" = pre_q_err ] && fq=err
    FAKE_QUEUE_FAIL=$fq run_case "c_$id" "$blk" "$wt" "$gpu" "$hook"
    local ok=0
    grep -q "⛔ 멈췄다" "$LAST_OUT" && ! grep -q "✅ 띄움" "$LAST_OUT" && grep -qE "$expect_pat" "$LAST_OUT" && ok=1
    if [ "$no_launch" = 1 ]; then
      grep -q "== ④" "$LAST_OUT" && ok=0
      [ -e "$LAST_H/work/runs/k1_alpha_kgy_2026_12_07/logs/queue_5_b2.log" ] && ok=0
    fi
    if [ "$hook" != pre_k1q_up ] && [ "$hook" != pre_q_err ]; then
      TMUX_TMPDIR="$LAST_C/tmux" tmux has-session -t k1_q 2>/dev/null && ok=0
    fi
    say "[음성 $id] $label" $((1 - ok))
  }

  check_neg n01 "tmux k1_q 살아 있음 → ① 멈춤" "$T/wt_test" 3845 pre_k1q_up "tmux k1_q 가 살아" 1
  check_neg n02 "tmux k1g8 살아 있음 → ① 멈춤" "$T/wt_test" 3845 pre_k1g8_up "tmux k1g8 가 살아" 1
  check_neg n03 "GPU 9,000 MiB (>8,000) → ① 멈춤" "$T/wt_test" 9000 : "GPU 메모리가 이미 9000" 1
  check_neg n04 "k1_stop.json 존재 → ① 멈춤" "$T/wt_test" 3845 pre_stop_file "k1_stop.json 이 있다" 1
  check_neg n05 "worktree 다른 커밋 → ② 멈춤" "$T/wt_other" 3845 : "== ②" 1
  check_neg n06 "worktree 더러움 → ② 멈춤" "$T/wt_dirty" 3845 : "== ②" 1
  check_neg n07 "watch_k1_queue.sh 해시 변조 → ② 멈춤" "$T/wt_test" 3845 pre_bad_ws "watch_k1_queue.sh 없거나" 1
  check_neg n08 "UMA 환경 지문 불일치 → ② 멈춤 (큐 미기동)" "$T/wt_test" 3845 pre_bad_fp "환경 지문이 첫 잡과 다르다" 1
  check_neg n09 "블록 ① 미완 (C2 1개 누락) → ③ 멈춤" "$T/wt_test" 3845 pre_b1_inc "블록 ② 시작 전제 미충족" 1
  check_neg n10 "블록 ② 이미 전부 done (대기 0/14) → ③ 멈춤" "$T/wt_test" 3845 pre_b2_done "블록 ② 시작 전제 미충족" 1
  check_neg n11 "누적 비용 상한 초과 → ③ 멈춤" "$T/wt_test" 3845 pre_over_cap "블록 ② 시작 전제 미충족" 1
  check_neg n12 "queue_5_b2.log 이미 존재 → ④ 멈춤" "$T/wt_test" 3845 pre_log_exists "queue_5_b2.log 가 이미 있다" 0
  check_neg n13 "큐 기동 직후 조기 종료 → ④ 멈춤" "$T/wt_test" 3845 pre_q_exit "tmux k1_q 가 30 초 안에" 0
  check_neg n14 "큐 로그에 Traceback 기록 → ④ 멈춤" "$T/wt_test" 3845 pre_q_err "queue_5_b2.log 에 오류가 있다" 0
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
  mut "m01_k1q_guard"   '! tmux has-session -t k1_q 2>/dev/null'  'true' n01
  mut "m02_k1g8_guard"  '! tmux has-session -t k1g8 2>/dev/null'  'true' n02
  mut "m03_gpu_guard"   '[ "$GU" -le 8000 ]'                      'true' n03
  mut "m04_stop_guard"  '[ ! -e $R/k1_stop.json ]'                'true' n04
  mut "m05_head_check"  "[ \"\$(git -C \$W rev-parse HEAD)\" = $TEST_SHA ]" 'true' n05
  mut "m06_dirty_check" '[ -z "$(git -C $W status --porcelain --untracked-files=no -- tools db)" ]' 'true' n06
  mut "m07_ws_hash"     '[ "$(sha256sum $WS | cut -c1-64)" = 44f53041d270df85ae8723f95c705ef27b9306659c7bba9912be7d2d5dc811cd ]' 'true' n07
  mut "m08_uma_fp"      'ref=k.check_or_init_reference(R,fp,first_job=False)' 'ref={"fingerprint_sha256":"0"*64}' n08
  mut "m09_b1_done"     'b1=k.block1_complete(plan,rows)'         'b1=True' n09
  mut "m10_pend2"       'len(pend2)>0'                            'True' n10
  mut "m11_cap"         'cum<cap'                                 'True' n11
  mut "m12_log_exists"  '[ ! -e $R/logs/queue_5_b2.log ]'         'true' n12
  mut "m13_q_alive"     'tmux has-session -t k1_q 2>/dev/null'    'true' n13
  mut "m14_q_log_err"   '! grep -aqE "⛔|Traceback|RefuseStart" $R/logs/queue_5_b2.log' 'true' n14
  TOTAL=$((MUT_RED + ${#MUT_SURV[@]}))
  echo "변이 ${MUT_RED}/${TOTAL} 빨강"
  [ "${#MUT_SURV[@]}" = 0 ] || { echo "살아남음: ${MUT_SURV[*]}"; exit 1; }
  exit 0
fi

run_suite "$BLOCK"
echo "합계: ${OK} 통과 · ${FAIL} 실패"
[ "$FAIL" = 0 ]
