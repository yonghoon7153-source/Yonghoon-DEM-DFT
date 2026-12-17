#!/usr/bin/env bash
# =============================================================================
# test_stage0_s03_kgy_blocks.sh — Li₂S 양극 도핑 0 단계 · kgy S0-3 (UMA NEB · 러너 MODE=S03) · 회수 블록 가짜 HOME 시험
#
#   블록 = kb/projects/li2s_stage0_s03_kgy_blocks_2026_12_17.md 의 '## 블록 S0-3' · '## watch 한 줄' · '## 회수 블록' · '### 푸시만 다시' 와
#          '## 다시 붙는 법' 의 두 줄 (fix-tail · 누출 정리) — 노트에서 그대로 꺼낸다 (고쳐 쓰지 않는다)
#   bash tools/doping/test_stage0_s03_kgy_blocks.sh       # 구조 + 양성 + 음성 (몇 분 — 장난감 NEB 15 경로 × 여러 번 · tmux)
#   ONLY="n1 np" (일부만)  VERBOSE=1 (블록 출력)  KEEP=1 (임시 폴더 남김)  PY_TEST=<numpy·scipy·ase python>
#   ONLY 이름 (화면 이름표와 다를 수 있다): n1 n2 n2b n3 nk1 nk2 np · gq (gr2–gr8 · gm1–gm9 — GPU 문 ① 만) · gr1 (막힌 계정 끝까지) ·
#     p1 (p1a–g · n7) · n10 (n8a · n8b · n10 · n9 · n9b · n10b) · nnoise (nn · nn2 · nn3) · npush (np2) · nmid (nm) · nbump (nb)
#
# 대역 (가짜): fairchem (구동기의 매끈한 장난감 _ToyHop · 진짜처럼 hf_hub_download 로 체크포인트를 연다 · 선택지는 환경변수
#   FAKE_UMA_MID · NOISE · BUMP · PUSH · SLOW · GATE) · huggingface_hub · torch · 판 메타데이터 (fairchem-core 2.21.0 · ase 3.29.0) · hostname ·
#   nvidia-smi (FAKE_GPU_USED · FAKE_GPU_APPS · FAKE_GPU_APPS_MODE = restricted | restricted_err | other | empty1 | badline | hang ·
#   FAKE_GPU_UTIL = 부를 때마다 다음 사용률 · FAKE_GPU_UTIL_CTR = 그 셈 파일) ·
#   S0 원자료 (구동기 _fake_s0_src — 커밋된 것과 같은 C* 이름 · 장난감 이완 · DFT 단일점 = 장난감 − 1000 eV · Zr 4b 가 낮게).
# 진짜: li2s_stage0_run.py · run_li2s_stage0_kgy.sh · watch_li2s_stage0.sh · li2s_screen.py · li2s_orbits.py · ASE (NEB · FIRE · IDPP) ·
#   numpy · tmux · flock · git (가짜 원격 · 실제 commit / push).
# 바꾸는 것: 블록 · 줄의 봉인 해시 · 매니페스트 지문 · 원자료 지문 (KS) — 가짜 체크포인트 해시로 다시 봉인한 매니페스트 · 장난감 원자료라서.
#   나머지 지문 열하나는 노트 그대로 핀 판 파일과 대조한다 (노트 지문이 낡으면 양성이 빨강).
# 핀 (12-17): 도구 · 매니페스트 · 카드 · 결정 원장 · MP 껍질 · S0 원자료는 작업 폴더가 아니라 S0-3 블록 지문이 박은 커밋 (S03_PIN · 기본 0db541dc2) 에서
#   git archive 로 꺼낸다 — S0-4 · S0-5 가 같은 구동기 · 러너 · 감시를 넓혀 지문이 바뀌었다 (S0-3 은 회수 끝 · 블록은 그 판에서만 돈다 · S0-1 시험과 같은 꼴).
#
# ⛔ 이 도구가 못 하는 것
#   · 진짜 UMA 의 NEB (수렴 걸음 · 곡선 · 시간 · GPU 메모리) · kgy 의 ASE 3.29.0 로그 꼴 · fairchem 의 실제 체크포인트 여는 길을 확인하지 못한다 (전부 대역).
#   · 블록의 배관 · 지킴 줄 · 멈춤 자리 · 이어 돌기 · 회수 묶음 · 누출 검사 · 푸시까지만 본다.
#   · 진짜 저장소 · 진짜 원격에는 쓰지 않는다 (작업 폴더 파일을 복사한 시험 원격 · 홈 · worktree 는 전부 임시 폴더 안).
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
PIN=${S03_PIN:-0db541dc2}   # S0-3 블록 지문이 박은 도구 판 (노트 ## 블록 S0-3 · 12-17)
PIN_FULL=$(git -C "$REPO" rev-parse -q --verify "$PIN^{commit}" 2>/dev/null) || { echo "⛔ 핀 판 $PIN 이 저장소 히스토리에 없다 (얕은 복제?) — S03_PIN"; exit 2; }
DOC=$REPO/kb/projects/li2s_stage0_s03_kgy_blocks_2026_12_17.md
BR=claude/evac-2026-12-16
M=db/inputs/li2s_cathode_doping_stage0_2026_12_08
CARD=db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json
SHELLM=db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json
KREL=db/raw/li2s_cathode_doping_stage0_2026_12_16/kgy_s0
O_REL=db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s03
SNAP=be2896459a03fcde05e20d2fcefd11f450601fce
FHOST=kgy-fake-host
TS=li2s_s03

PY_BIN=""
for cand in "${PY_TEST:-}" "$(command -v python3 2>/dev/null || true)"; do
  [ -n "$cand" ] && [ -x "$cand" ] && "$cand" -c "import numpy, scipy, ase" >/dev/null 2>&1 && { PY_BIN=$cand; break; }
done
[ -n "$PY_BIN" ] || { echo "⛔ numpy · scipy · ase 가 있는 python 을 못 찾았다 (PY_TEST=)"; exit 2; }
for c in tmux flock git timeout sha256sum gzip; do command -v $c >/dev/null 2>&1 || { echo "⛔ $c 가 없다"; exit 2; }; done

SEAL_REAL=$("$PY_BIN" -c 'import json,sys; print(json.load(open(sys.argv[1], encoding="utf-8"))["seal"]["sha256"])' "$REPO/$M/manifest.json")
MAN_REAL=$(sha256sum < "$REPO/$M/manifest.json" | cut -c1-64)
CARD_REAL=$(sha256sum < "$REPO/$CARD" | cut -c1-64)
KS_REAL=$(sha256sum < "$REPO/$KREL/SHA256SUMS" | cut -c1-64)

blk() {  # blk '<제목 앞부분>' [n 번째 bash 묶음]
  awk -v h="$1" -v n="${2:-1}" 'index($0, h) == 1 {f=1; next} f && /^## / {exit}
       f && /^```bash$/ {k++; if (k == n) {b=1}; next} b && /^```$/ {exit} b {print}' "$DOC"
}
B3_0=$(blk '## 블록 S0-3'); BW_0=$(blk '## watch 한 줄'); BC_0=$(blk '## 회수 블록'); BP_0=$(blk '### 푸시만 다시')
FIXT_0=$(grep -a -A2 '잘린 마지막 줄' "$DOC" | grep -a 'fix-tail' | sed -n 's/^[^`]*`\([^`]*\)`.*/\1/p' | head -1)
CLEAN_0=$(grep -a '회수 블록이 ④ 누출에서 멈춤' "$DOC" | sed -n 's/.*다시 돌리기 전에 `\([^`]*\)`.*/\1/p' | head -1)
EP_0=$(printf '%s\n' "$B3_0" | sed -n "s/.*; EP='\([^']*\)'\$/\1/p" | head -1)
for v in B3_0 BW_0 BC_0 BP_0 FIXT_0 CLEAN_0 EP_0; do
  [ -n "${!v}" ] || { echo "⛔ 노트에서 블록 · 줄을 못 꺼냈다: $v ($DOC)"; exit 2; }
done

T=$(mktemp -d "${TMPDIR:-/tmp}/s03kgy.XXXXXX")
CASES=()
cleanup() {
  local c rp f
  for c in "${CASES[@]}"; do
    TMUX_TMPDIR=$T/$c/tm tmux kill-server >/dev/null 2>&1
    for f in "$T/$c"/home/work/runs/*/runner.pid "$T/$c"/home/work/runs/*/neb_s*.pid; do
      [ -e "$f" ] || continue
      rp=$(cat "$f" 2>/dev/null); [ -n "$rp" ] && kill "$rp" 2>/dev/null
    done
  done
  if [ "${KEEP:-0}" = 1 ]; then echo "  (임시 폴더 남김: $T)"; else rm -rf "$T"; fi
}
trap cleanup EXIT
mkdir -p "$T/bin" "$T/tmp" "$T/fixture" "$T/stub/common" "$T/stub/fc" "$T/stub/fc219"

# ---------------------------------------------------------------- 가짜 체크포인트 · 파이썬 대역
printf 'fake uma-s-1p1 checkpoint bytes (stage0 kgy S0-3 block test)\n' > "$T/fixture/uma.pt"
FAKE_CK=$(sha256sum < "$T/fixture/uma.pt" | cut -c1-64)
cat > "$T/stub/common/torch.py" <<'EOF'
import os
__version__ = "2.8.0+cu128"
class _Cuda:
    @staticmethod
    def is_available():
        return os.environ.get("FAKE_NO_CUDA") != "1"
cuda = _Cuda()
EOF
mkdir -p "$T/stub/common/huggingface_hub" "$T/stub/common/ase-3.29.0.dist-info"
printf 'Metadata-Version: 2.1\nName: ase\nVersion: 3.29.0\n' > "$T/stub/common/ase-3.29.0.dist-info/METADATA"
echo 'from .file_download import hf_hub_download' > "$T/stub/common/huggingface_hub/__init__.py"
cat > "$T/stub/common/huggingface_hub/file_download.py" <<'EOF'
import glob, os
def hf_hub_download(repo_id, filename, subfolder=None, repo_type=None, revision=None, cache_dir=None, **kw):
    if os.environ.get("HF_HUB_OFFLINE") != "1":
        raise RuntimeError("fake hub: HF_HUB_OFFLINE=1 이 아니면 받으러 나간다 (시험에서는 막는다)")
    base = os.path.join(cache_dir, "models--" + repo_id.replace("/", "--"), "snapshots")
    snaps = sorted(glob.glob(os.path.join(base, "*")))
    if not snaps:
        raise FileNotFoundError(base)
    p = os.path.join(snaps[0], subfolder, filename) if subfolder else os.path.join(snaps[0], filename)
    if not os.path.exists(p):
        raise FileNotFoundError(p)
    return p
EOF
mkdir -p "$T/stub/fc/fairchem/core" "$T/stub/fc/fairchem_core-2.21.0.dist-info" "$T/stub/fc219/fairchem_core-2.19.0.dist-info"
: > "$T/stub/fc/fairchem/__init__.py"
printf 'Metadata-Version: 2.1\nName: fairchem-core\nVersion: 2.21.0\n' > "$T/stub/fc/fairchem_core-2.21.0.dist-info/METADATA"
printf 'Metadata-Version: 2.1\nName: fairchem-core\nVersion: 2.19.0\n' > "$T/stub/fc219/fairchem_core-2.19.0.dist-info/METADATA"
ln -s ../fc/fairchem "$T/stub/fc219/fairchem"
cat > "$T/stub/fc/fairchem/core/__init__.py" <<'EOF'
"""가짜 fairchem (S0-3) — 진짜처럼 hf_hub_download 로 체크포인트 · 기준 yaml 을 열고 · 구동기의 매끈한 장난감 (__main__._ToyHop) 을 준다.
FAKE_UMA_MID=깊이 · FAKE_UMA_NOISE=크기 · FAKE_UMA_BUMP=x,y,z · FAKE_UMA_PUSH=x,y,z · FAKE_UMA_SLOW=초 (구동기 _ToyHop 선택지) ·
FAKE_UMA_GATE=원소,x,y,z,r — bump · push · noise 를 그 원소가 그 점 r 안에 있는 구조에만 (한 묶음 · 한 홉만 건드린다 · 다른 묶음의 시작 끝점은 그대로)."""
import os, sys
import numpy as np
from ase.calculators.calculator import all_changes
from huggingface_hub import hf_hub_download


class _Pred:
    def __init__(self, path, device):
        self.path, self.device = path, device


class _Pretrained:
    @staticmethod
    def get_predict_unit(name, inference_settings="default", overrides=None, device=None,
                         cache_dir=os.path.join(os.path.expanduser("~"), ".cache", "fairchem")):
        assert name == "uma-s-1p1", name
        assert device == "cuda", device
        p = hf_hub_download(repo_id="facebook/UMA", filename="uma-s-1p1.pt", subfolder="checkpoints", cache_dir=cache_dir)
        hf_hub_download(repo_id="facebook/UMA", filename="iso_atom_elem_refs.yaml", subfolder="references", cache_dir=cache_dir)
        open(p, "rb").read(16)
        return _Pred(p, device)


pretrained_mlip = _Pretrained()


def FAIRChemCalculator(predictor, task_name=None, **kw):
    assert task_name == "omat", task_name
    assert isinstance(predictor, _Pred), predictor
    toy = getattr(sys.modules.get("__main__"), "_ToyHop", None)
    if toy is None:
        raise RuntimeError("가짜 fairchem: 구동기 (__main__._ToyHop) 밖에서는 못 쓴다")
    env = os.environ
    vec = lambda k: [float(x) for x in env[k].split(",")] if env.get(k) else None
    opt = {}
    if env.get("FAKE_UMA_MID"):
        opt["mid"] = float(env["FAKE_UMA_MID"])
    if env.get("FAKE_UMA_NOISE"):
        opt["noise"] = float(env["FAKE_UMA_NOISE"])
    if vec("FAKE_UMA_BUMP"):
        opt["bump"] = vec("FAKE_UMA_BUMP")
    if vec("FAKE_UMA_PUSH"):
        opt["push"] = (vec("FAKE_UMA_PUSH"), [2.0, 0.0, 0.0])
    if env.get("FAKE_UMA_SLOW"):
        opt["slow"] = float(env["FAKE_UMA_SLOW"])
    if not env.get("FAKE_UMA_GATE"):
        return toy(**opt)
    sym, gx, gy, gz, gr = env["FAKE_UMA_GATE"].split(",")
    gp, gr = np.array([float(gx), float(gy), float(gz)]), float(gr)

    class _Gated(toy):
        def calculate(self, atoms=None, properties=("energy",), system_changes=all_changes):
            at = atoms if atoms is not None else self.atoms
            on = False
            if at is not None:
                c = at.cell.array
                inv = np.linalg.inv(c)
                for s, q in zip(at.get_chemical_symbols(), at.get_positions()):
                    if s == sym:
                        f = (q - gp) @ inv
                        on = on or float(np.linalg.norm((f - np.round(f)) @ c)) < gr
            self.bump = opt.get("bump") if on else None
            self.push = opt.get("push") if on else None
            self.noise = opt.get("noise", 0.0) if on else 0.0
            super().calculate(atoms, properties, system_changes)

    return _Gated(**opt)
EOF
mkpy() {  # mkpy <경로> <대역 폴더...>
  local p=$1; shift
  local pp; pp=$(IFS=:; echo "$*")
  mkdir -p "$(dirname "$p")"
  printf '#!/usr/bin/env bash\nexport PYTHONPATH=%s\nexec %s "$@"\n' "$pp" "$PY_BIN" > "$p"
  chmod +x "$p"
}
cat > "$T/bin/nvidia-smi" <<'EOF'
#!/usr/bin/env bash
u=${FAKE_GPU_USED:-500}
case "$*" in
  *query-gpu=memory.used,memory.total*) echo "$u, 24576" ;;
  *query-gpu=memory.used*) echo "$u" ;;
  *query-gpu=utilization.gpu*)   # 부를 때마다 다음 값 (끝나면 마지막 값) — 셈은 FAKE_GPU_UTIL_CTR 파일
    f=${FAKE_GPU_UTIL_CTR:-}; n=0; [ -n "$f" ] && n=$(cat "$f" 2>/dev/null); n=${n:-0}; [ -n "$f" ] && echo $((n + 1)) > "$f"
    read -r -a v <<< "${FAKE_GPU_UTIL:-0}"; i=$(( n < ${#v[@]} ? n : ${#v[@]} - 1 )); echo "${v[$i]}" ;;
  *query-compute-apps*)
    case "${FAKE_GPU_APPS_MODE:-ok}" in
      restricted) echo "Process-level GPU information is restricted."; exit 1 ;;
      restricted_err) echo "Process-level GPU information is restricted." >&2; exit 1 ;;
      other) echo "Failed to initialize NVML: Unknown Error"; exit 1 ;;
      empty1) exit 1 ;;
      badline) echo "4242, [N/A]" ;;
      hang) sleep 30 ;;
      *) [ -n "${FAKE_GPU_APPS:-}" ] && printf '%s\n' "$FAKE_GPU_APPS" | tr ';' '\n'; true ;;
    esac ;;
  *) echo "fake nvidia-smi" ;;
esac
EOF
cat > "$T/bin/hostname" <<EOF
#!/usr/bin/env bash
case "\${1:-}" in -I) echo "10.20.30.40 ";; *) echo "$FHOST";; esac
EOF
chmod +x "$T/bin/nvidia-smi" "$T/bin/hostname"

# ---------------------------------------------------------------- 시험 원격 (작업 폴더 파일 · 매니페스트 다시 봉인 · 장난감 원자료)
SEED=$T/seed_good
mkdir -p "$SEED"
PINDIR=$T/pin   # 핀 판 (git archive — 작업 폴더의 S0-4 · S0-5 변경과 섞지 않는다) · 지문 대조 (s03) 는 여기서
mkdir -p "$PINDIR"
git -C "$REPO" archive "$PIN_FULL" -- tools/doping tools/sei tools/cascade tools/lib "$M" "$CARD" db/governance/decisions.json "$SHELLM" "$KREL/SHA256SUMS" \
  | tar -xf - -C "$PINDIR" || { echo "⛔ 핀 판 $PIN 꺼내기 실패"; exit 2; }
( cd "$PINDIR" && tar -cf - . ) | tar -xf - -C "$SEED" || { echo "⛔ 시험 씨앗 만들기 실패"; exit 2; }
rm -rf "${SEED:?}/$KREL"   # S0 원자료는 장난감으로 따로 만든다 (아래)
cp "$REPO/.gitignore" "$SEED/.gitignore"   # 진짜 저장소처럼 __pycache__ 를 안 올린다 (씨앗에서 파이썬을 돌린다)
"$PY_BIN" -B - "$SEED" "$M" "$FAKE_CK" <<'PY' || { echo "⛔ 시험 매니페스트 다시 봉인 실패"; exit 2; }
import json, sys
seed, M, ck = sys.argv[1:4]
sys.path.insert(0, seed + '/tools/doping')
import li2s_screen as S
p = f'{seed}/{M}/manifest.json'
m = json.load(open(p, encoding='utf-8'))
m['software']['uma_checkpoint']['sha256'] = ck
m['seal'] = {'sha256': S.manifest_hash(m), 'sealed_at': m['seal']['sealed_at']}
open(p, 'w', encoding='utf-8').write(json.dumps(m, ensure_ascii=False, indent=1) + '\n')
PY
GEN=$("$PY_BIN" -B - "$SEED" "$M" "$KREL" <<'PY'
import json, sys
seed, M, krel = sys.argv[1:4]
sys.path.insert(0, seed + '/tools/doping')
import numpy as np
import li2s_stage0_run as D, li2s_screen as S
seal = S._load(f'{seed}/{M}/manifest.json')['seal']['sha256']
ctx = D.load_context(seal)
ks = D._fake_s0_src(ctx, f'{seed}/{krel}', D._ToyHop(), zr_lower='4b')
st = D.neb_settings(ctx)
src = D.load_src(ctx, f'{seed}/{krel}', ks)
plan = D.neb_plan(ctx, st, src)
both = set(src['rows']['Zr8c_cstar']['V']) & set(src['rows']['Zr8c_released']['V'])
p = next(q for q in plan['paths'] if q['family'] == 'Zr8c' and q['kind'] == 'escape' and q['from'] in both)
cl = S._cell(3)
to_cart = np.linalg.inv(cl.L.astype(float)) @ ctx['cell_A']
a = cl.Li[p['from']].astype(float) @ to_cart
u = cl.mic_vec(cl.Li[p['from']] - cl.Li[p['to']])[0][0].astype(float) @ to_cart
bump = a + 0.3 * u / np.linalg.norm(u)
n_into = sum(q['from'] == p['from'] for q in plan['paths'] if q['family'] == 'Zr8c' and q['kind'] == 'escape')
r8 = src['rows']['Zr8c_cstar']
zr = np.asarray(r8['positions_A'], float)[r8['symbols'].index('Zr')]
gate = 'Zr,' + ','.join(f'{x:.6f}' for x in zr) + ',0.5'
pn = next(q for q in plan['paths'] if q['family'] == 'Zr8c' and q['kind'] == 'escape' and (q['from'], q['to']) == (30, 18))
mid = cl.Li[30].astype(float) @ to_cart + 0.5 * (cl.mic_vec(cl.Li[18] - cl.Li[30])[0][0].astype(float) @ to_cart)
ngate = 'Li,' + ','.join(f'{x:.6f}' for x in mid) + ',0.5'   # 그 홉 가운데를 Li 가 지날 때만 (다른 경로 · 끝점은 그대로)
print(seal, ks, plan['spec'], ','.join(f'{x:.6f}' for x in bump), ','.join(f'{x:.6f}' for x in a), n_into, gate, ngate, pn['idx'], pn['path_id'])
PY
) || { echo "⛔ 장난감 원자료 만들기 실패"; exit 2; }
read -r FAKE_SEAL FAKE_KS FAKE_SPEC BUMP_AT PUSH_AT N_INTO GATE NGATE NIDX NPID <<<"$GEN"
FAKE_MAN=$(sha256sum < "$SEED/$M/manifest.json" | cut -c1-64)
[ "$FAKE_SPEC" = "$EP_0" ] || { echo "⛔ 장난감 원자료의 경로 계획 ($FAKE_SPEC) ≠ 노트 EP ($EP_0)"; exit 2; }

mk_base() {  # mk_base <bare 경로> <good|tamper|ktamp|ksums> — 씨앗을 복사해 (변형 뒤) 커밋 · bare 로
  local S=$T/seed_$2
  if [ "$2" != good ]; then rm -rf "$S"; cp -a "$SEED" "$S"; fi
  case "$2" in
    tamper) "$PY_BIN" -c 'import json,sys; p=sys.argv[1]; m=json.load(open(p)); m["enumeration"]["tampered_after_seal"]=True; open(p,"w").write(json.dumps(m, ensure_ascii=False, indent=1)+"\n")' "$S/$M/manifest.json" ;;
    ktamp) printf ' ' >> "$S/$KREL/picks/forward/Zr8c_cstar.json" ;;
    ksums) printf ' ' >> "$S/$KREL/picks/forward/Zr8c_cstar.json"
           ( cd "$S/$KREL" && find . -type f ! -name SHA256SUMS | sed 's|^\./||' | LC_ALL=C sort | xargs sha256sum > SHA256SUMS ) ;;
  esac
  rm -rf "$S/.git"; find "$S" -name __pycache__ -type d -prune -exec rm -rf {} +
  git -C "$S" init -q -b "$BR" && git -C "$S" add -A \
    && git -C "$S" -c user.name=t -c user.email=t@t -c commit.gpgsign=false commit -q -m "stage0 kgy S0-3 block test base ($2)" || return 1
  git clone -q --bare "$S" "$1"
}
mk_base "$T/base_good.git" good || { echo "⛔ 시험 원격 만들기 실패"; exit 2; }
for v in tamper ktamp ksums; do mk_base "$T/base_$v.git" $v || { echo "⛔ 시험 원격 ($v) 만들기 실패"; exit 2; }; done
TAMP_MAN=$(sha256sum < "$T/seed_tamper/$M/manifest.json" | cut -c1-64)

sub() {  # sub <글> [매니페스트 지문] — 진짜 봉인 · 매니페스트 지문 · 원자료 지문을 시험 값으로 (다른 글자는 그대로)
  local b=$1 man=${2:-$FAKE_MAN}
  b=${b//$SEAL_REAL/$FAKE_SEAL}; b=${b//$MAN_REAL/$man}; b=${b//$KS_REAL/$FAKE_KS}
  printf '%s' "$b"
}
B3=$(sub "$B3_0"); BC=$(sub "$BC_0"); BP=$(sub "$BP_0"); FIXT=$(sub "$FIXT_0"); CLEAN=$(sub "$CLEAN_0")
B3_TAMP=$(sub "$B3_0" "$TAMP_MAN")
B3_EP=$(printf '%s' "$B3" | sed "s/; EP='$EP_0'\$/; EP='CuI=2,1,1;Zr8c=6,-,1;Zr4b=2,1,2'/")
WATCH_CMD=$(printf '%s\n' "$BW_0" | sed -n "s/^watch -n 30 '\(.*\)'\$/\1/p")

# ---------------------------------------------------------------- 홈 · 블록 돌리기
mk_home() {  # mk_home <case> <원격 bare> <python 대역 fc|fc219>
  local C=$T/$1; local H=$C/home
  CASES+=("$1")
  mkdir -p "$C/tm" "$H/work/runs" "$H/.cache/fairchem/models--facebook--UMA/snapshots/$SNAP/checkpoints" \
           "$H/.cache/fairchem/models--facebook--UMA/snapshots/$SNAP/references"
  chmod 700 "$C/tm"
  git clone -q --bare --shared "$2" "$C/origin.git" || return 9
  git clone -q --shared --no-checkout "$C/origin.git" "$H/Yonghoon-DEM-DFT" || return 9
  git -C "$H/Yonghoon-DEM-DFT" worktree add -q --detach --no-checkout "$H/lldvar" HEAD || return 9   # kgy 꼴 — ~/lldvar 는 linked worktree
  mkpy "$H/apps/miniforge3/envs/uma/bin/python" "$T/stub/common" "$T/stub/$3"
  cp "$T/fixture/uma.pt" "$H/.cache/fairchem/models--facebook--UMA/snapshots/$SNAP/checkpoints/uma-s-1p1.pt"
  echo "fake refs" > "$H/.cache/fairchem/models--facebook--UMA/snapshots/$SNAP/references/iso_atom_elem_refs.yaml"
  printf '[user]\n\tname = kgy test\n\temail = k@t\n[commit]\n\tgpgsign = false\n' > "$H/.gitconfig"
}
newout() { local n; n=$(find "$1" -maxdepth 1 -name 'out*.txt' 2>/dev/null | wc -l); echo "$1/out$((n + 1)).txt"; }
run() {  # run <case> <글> [ENV=값 ...] — 블록을 가짜 HOME 에서 (env -i · 노트 글자 그대로)
  local cid=$1 b=$2; shift 2
  local C=$T/$cid
  LAST_OUT=$(newout "$C"); LAST_C=$C; LAST_H=$C/home
  ( cd "$C/home" && env -i HOME="$C/home" PATH="$T/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 LC_ALL=C.UTF-8 GIT_CONFIG_NOSYSTEM=1 \
      TMPDIR="$T/tmp" TMUX_TMPDIR="$C/tm" GPU_POLL=1 GPU_WAIT_MAX=5 "$@" bash -c "$b" ) > "$LAST_OUT" 2>&1
  LAST_RC=$?
  if [ "${VERBOSE:-0}" = 1 ]; then echo "--- $cid (rc=$LAST_RC) ---"; cat "$LAST_OUT"; fi
  return 0
}
tm() { local cid=$1; shift; TMUX_TMPDIR=$T/$cid/tm tmux "$@"; }
Rof() { echo "$T/$1/home/work/runs/li2s_s03_kgy_run1"; }
Wof() { echo "$T/$1/home/work/wt_li2s_s0"; }
wait_done() {  # wait_done <R> <초> — END · STOPPED 가 생기고 러너 PID 가 죽을 때까지
  local R=$1 lim=$2 i=0 rp
  while [ "$i" -lt "$lim" ]; do
    if [ -e "$R/END.txt" ] || [ -e "$R/STOPPED.txt" ]; then
      rp=$(cat "$R/runner.pid" 2>/dev/null)
      { [ -z "$rp" ] || ! kill -0 "$rp" 2>/dev/null; } && return 0
    fi
    sleep 1; i=$((i + 1))
  done
  return 1
}
wait_nosession() { local i; for i in $(seq 60); do tm "$1" has-session -t $TS 2>/dev/null || return 0; sleep 1; done; return 1; }
all_dead() {  # all_dead <R> — 러너 · 조각 PID 가 다 죽었나
  local f p
  for f in "$1/runner.pid" "$1"/neb_s*.pid; do
    [ -e "$f" ] || continue; p=$(cat "$f"); kill -0 "$p" 2>/dev/null && return 1
  done
  return 0
}
nrec() { cat "$1"/neb/paths.s*of*.jsonl 2>/dev/null | grep -c '"schema": "li2s_s03_neb/v1"'; }
last_mark() { grep -a '^== ' "$1" | tail -n 1; }

# ---------------------------------------------------------------- 판정
OK=0; FAIL=0
want() { [ -z "${ONLY:-}" ] && return 0; case " $ONLY " in *" $1 "*) return 0;; *) return 1;; esac; }
say() { if [ "$2" = 0 ]; then OK=$((OK + 1)); echo "  ✓ $1"; else FAIL=$((FAIL + 1)); echo "  ✗ $1"; [ "${VERBOSE:-0}" = 1 ] || { [ -n "${LAST_OUT:-}" ] && tail -n 5 "$LAST_OUT" | sed 's/^/      | /'; }; fi; }
tip() { git --git-dir="$1" rev-parse -q --verify "refs/heads/$BR" 2>/dev/null; }
neg() {  # neg <기대 마지막 '==' 줄 앞부분> <기대 무늬 (grep -E)>
  grep -aq '⛔' "$LAST_OUT" || return 1
  grep -aqE "$2" "$LAST_OUT" || return 1
  case "$(last_mark "$LAST_OUT")" in "$1"*) ;; *) return 1;; esac
  ! grep -aq '^== 끝' "$LAST_OUT"
}
nosession() { ! tm "$1" has-session -t $TS 2>/dev/null; }

echo "== 구조 — 노트에서 꺼낸 블록"
B3_FIRST=$(printf '%s\n' "$B3_0" | head -1); BC_FIRST=$(printf '%s\n' "$BC_0" | head -1)
case "$B3_FIRST" in 'set +H; echo "kgy — GPU run'*'CPU 는 검사만'*'run 아님'*) say "s01 S0-3 첫 줄이 GPU run · CPU 검사 범위 (run 아님) 를 먼저 말한다" 0;; *) say "s01 S0-3 첫 줄" 1;; esac
case "$BC_FIRST" in 'set +H; echo "kgy — 회수: 검사용'*'run 아님'*) say "s02 회수 첫 줄이 '검사용 … run 아님' 을 먼저 말한다" 0;; *) say "s02 회수 첫 줄" 1;; esac
( cd "$PINDIR" && printf '%s\n' "$B3_0" | grep -aoE '"[0-9a-f]{64}  [^"]+"' | tr -d '"' | sed 's|\$M/|'"$M"'/|' | sha256sum -c --quiet - ) >/dev/null 2>&1
say "s03 S0-3 지문 열셋 = 핀 판 ${PIN:0:9} 의 파일 (노트 지문이 낡지 않았다)" $?
{ [ "$(printf '%s\n' "$B3_0" | grep -acE '"[0-9a-f]{64}  [^"]+"')" = 13 ] && [ "$(printf '%s\n' "$B3_0" | grep -acF '"$KS  $K/SHA256SUMS"')" = 1 ] \
  && ! printf '%s\n' "$B3_0" | grep -aq '@@SHA'; }
say "s04 지문 줄 열넷 (파일 열셋 + 원자료 SHA256SUMS 의 KS) · 자리표시 없음" $?
{ [ "$(printf '%s\n' "$B3_0" | grep -c "SEAL=$SEAL_REAL")" = 1 ] && [ "$(printf '%s\n' "$BC_0" | grep -c "SEAL=$SEAL_REAL")" = 1 ] \
  && [[ $FIXT_0 == *"--expect-seal $SEAL_REAL "* ]] && [ "$(printf '%s\n' "$B3_0" | grep -c "KS=$KS_REAL;")" = 1 ] \
  && printf '%s\n' "$B3_0" | grep -q 'neb-plan --expect-seal $SEAL --src $W/$K --src-sums $KS --expect-plan "$EP"' \
  && printf '%s\n' "$B3_0" | grep -q "MODE=S03 PY=\$PY SEAL=\$SEAL SRC=\$K SRC_SUMS=\$KS EXPECT_PLAN='\$EP'"; }
say "s05 블록이 봉인 매니페스트의 봉인 · 커밋된 S0 원자료 SHA256SUMS 의 sha256 · 경로 수 EP 를 검사와 러너에 같이 준다" $?
P_LAST=$(printf '%s\n' "$BC_0" | tail -n 1)
[[ $P_LAST == *"git push origin HEAD:\$B || echo"* ]] && [ "$(printf '%s\n' "$BC_0" | grep -c 'git push')" = 1 ] \
  && [ "$(printf '%s\n' "$BP_0" | wc -l)" = 1 ] && [[ $BP_0 == *"git push origin HEAD:$BR" ]] && [[ $BC_0 == *"O=$O_REL"* ]]
say "s06 푸시 (자격 증명) 는 마지막 줄 끝 — 뒤에 다른 줄이 없다 (회수 · 푸시만 다시) · 올릴 곳 = $O_REL" $?
! grep -aqE '(^|[^V0-9.])([0-9]{1,3}\.){3}[0-9]{1,3}([^0-9.]|$)|kgy@|root@|ssh [a-z]' "$DOC"; say "s07 노트에 주소 · 계정 · ssh 줄이 없다 (배치 이름 V00.01.31.37 꼴은 주소가 아니다)" $?
[ -n "$WATCH_CMD" ] && [ "$(printf '%s\n' "$BW_0" | wc -l)" = 1 ] && [[ $WATCH_CMD == *li2s_s03_kgy_run1 ]]; say "s08 'watch 한 줄' 이 한 줄 · watch -n 30 '…' 꼴 · S0-3 폴더" $?
{ ! printf '%s\n' "$B3_0" "$BC_0" | grep -aqE 'pgrep|pkill|while :|--loop'; }; say "s09 블록에 이름 검색 · 무한 루프 감시가 없다 (PID · watch)" $?

# ---------------------------------------------------------------- 빠른 음성 (러너 전)
if want n1; then
  mk_home n1 "$T/base_good.git" fc && run n1 "$B3" FAKE_GPU_USED=12000
  neg "== ① GPU" "다른 잡이 이 GPU" && nosession n1; say "n1 GPU 합계 12000 MiB → ① 에서 멈춤 (tmux 없음)" $?
fi
if want n2; then
  mk_home n2 "$T/base_tamper.git" fc && run n2 "$B3"
  neg "== ④ 지문" "FAILED" && nosession n2; say "n2 매니페스트가 바뀐 판 → ④ 지문에서 멈춤" $?
fi
if want n2b; then
  mk_home n2b "$T/base_tamper.git" fc && run n2b "$B3_TAMP"
  neg "== ⑤" "봉인 검증 실패" && nosession n2b; say "n2b 지문을 맞춰도 봉인 뒤 고친 매니페스트 → ⑤ 봉인 검증에서 멈춤" $?
fi
if want n3; then
  mk_home n3 "$T/base_good.git" fc219 && run n3 "$B3"
  neg "== ⑤" "fairchem-core 2\.19\.0 ≠ 봉인 2\.21\.0" && nosession n3; say "n3 fairchem 2.19.0 (봉인 2.21.0) → ⑤ 에서 멈춤" $?
fi
if want nk1; then
  mk_home nk1 "$T/base_ktamp.git" fc && run nk1 "$B3"
  neg "== ④ 지문" "FAILED" && ! grep -aq '✓ 열넷' "$LAST_OUT" && nosession nk1; say "nk1 S0 원자료 파일이 바뀜 (SHA256SUMS 그대로) → ④ 원자료 다시 셈에서 멈춤" $?
fi
if want nk2; then
  mk_home nk2 "$T/base_ksums.git" fc && run nk2 "$B3"
  neg "== ④ 지문" "SHA256SUMS: FAILED" && nosession nk2; say "nk2 S0 원자료를 바꾸고 SHA256SUMS 도 다시 씀 → ④ 블록 지문 KS 에서 멈춤" $?
fi
if want np; then
  mk_home np "$T/base_good.git" fc && run np "$B3_EP"
  neg "== ⑤" "경로 수가 달라 돌리지 않는다" && nosession np; say "np 블록 경로 수 (EP) ≠ 계획 → ⑤ neb-plan 에서 멈춤 (러너 안 띄움)" $?
fi

# ---------------------------------------------------------------- GPU 문 (kgy 프로세스별 조회 막힘 · 사용자 12-17 '합계와 사용률' · 문턱 30 %)
gq_case() {  # gq_case <case> <블록> [ENV...] — 새 홈에서 블록 (사용률 셈 파일은 그 case 안)
  local cid=$1 b=$2; shift 2
  mk_home "$cid" "$T/base_good.git" fc || return 9
  run "$cid" "$b" FAKE_GPU_UTIL_CTR="$T/$cid/util.ctr" "$@"
}
if want gq; then
  gq_case gr2 "$B3_EP" FAKE_GPU_APPS_MODE=restricted FAKE_GPU_UTIL='30 30 30'
  grep -aqF "  GPU 프로세스별 조회 막힘 → 합계 500 MiB · 사용률 30/30/30 % 로 판단 (사용자 12-17 '합계와 사용률')" "$LAST_OUT" && neg "== ⑤" "경로 수가 달라"
  say "gr2 막힘 + 사용률 30/30/30 (문턱 = 30) → ① 지남 · 판단 한 줄 (이 블록은 ⑤ 경로 수로 멈추게 바꾼 것 · 러너 안 띄움)" $?
  gq_case gr3 "$B3" FAKE_GPU_APPS_MODE=restricted FAKE_GPU_UTIL='0 0 31'
  neg "== ① GPU" "프로세스별 조회 막힘 · 사용률 0/0/31 % \(30 % 넘음" && nosession gr3
  say "gr3 막힘 + 셋째 사용률 31 % → ① 에서 멈춤 (세 번 다 본다 · 문턱 바로 위)" $?
  gq_case gr4 "$B3" FAKE_GPU_APPS_MODE=other
  neg "== ① GPU" "프로세스별 조회 실패 \(rc 1 · Failed to initialize NVML" && nosession gr4
  say "gr4 다른 오류 글 (rc 1) → ① 에서 멈춤 (모르면 안 쓴다)" $?
  gq_case gr5 "$B3" FAKE_GPU_APPS_MODE=empty1
  neg "== ① GPU" "프로세스별 조회 실패 \(rc 1 · 빈 출력\)" && nosession gr5
  say "gr5 rc 1 · 빈 출력 → ① 에서 멈춤" $?
  gq_case gr6 "$B3" FAKE_GPU_APPS_MODE=badline
  neg "== ① GPU" "프로세스 줄을 못 읽었다 \(4242, \[N/A\]\)" && nosession gr6
  say "gr6 rc 0 인데 정수 아닌 프로세스 줄 → ① 에서 멈춤" $?
  gq_case gr7 "$B3" FAKE_GPU_USED='[N/A]'
  neg "== ① GPU" "GPU 합계를 못 읽었다" && nosession gr7
  say "gr7 합계를 못 읽음 → ① 에서 멈춤" $?
  t0=$SECONDS; gq_case gr8 "$B3" FAKE_GPU_APPS_MODE=hang; dt=$((SECONDS - t0))
  neg "== ① GPU" "프로세스별 조회 실패 \(rc 124" && [ "$dt" -lt 25 ] && nosession gr8
  say "gr8 안 끝나는 프로세스 조회 → 10 초에 끊고 ① 에서 멈춤 (${dt} 초)" $?
  # 블록 ① 지킴 줄을 하나씩 깬 블록 — 위 시험이 빨개져야 한다 (⑤ 경로 수로 멈추게 바꾼 블록이라 ① 을 지나도 러너는 안 뜬다)
  gm() {  # gm <이름> <옛 글> <새 글> <원래 시험: ① 멈춤 무늬 | pass5> <case> [ENV...]
    local name=$1 old=$2 new=$3 want=$4 cid=$5; shift 5
    local rest=${B3_EP/"$old"/}
    if [ "$rest" = "$B3_EP" ] || [[ $rest == *"$old"* ]]; then say "$name — 깰 글이 블록에 꼭 한 번 있어야 한다" 1; return; fi
    gq_case "$cid" "${B3_EP/"$old"/"$new"}" "$@"
    if [ "$want" = pass5 ]; then neg "== ⑤" "경로 수가 달라"; else neg "== ① GPU" "$want"; fi
    [ $? -ne 0 ]; say "$name" $?
  }
  gm "gm1 막힘 글 정확히 — 지우면 다른 오류 글 (gr4) 이 ① 을 지난다" '[ "$t" = "Process-level GPU information is restricted." ] ||' 'true ||' "프로세스별 조회 실패" gm1 FAKE_GPU_APPS_MODE=other
  gm "gm2 같은 줄 — 지우면 rc 1 빈 출력 (gr5) 도 ① 을 지난다" '[ "$t" = "Process-level GPU information is restricted." ] ||' 'true ||' "프로세스별 조회 실패" gm2 FAKE_GPU_APPS_MODE=empty1
  gm "gm3 사용률 문턱 — 지우면 31 % (gr3) 가 ① 을 지난다" '[[ $v =~ ^[0-9]+$ ]] && [ "$v" -le $GPU_UTIL_MAX ] ||' 'true ||' "사용률 0/0/31" gm3 FAKE_GPU_APPS_MODE=restricted FAKE_GPU_UTIL='0 0 31'
  gm "gm4 사용률 세 번 — 한 번만 보면 셋째 31 % (gr3) 가 ① 을 지난다" 'for i in 1 2 3; do' 'for i in 1; do' "사용률 0/0/31" gm4 FAKE_GPU_APPS_MODE=restricted FAKE_GPU_UTIL='0 0 31'
  gm "gm5 문턱 30 → 31 이면 31 % (gr3) 가 ① 을 지난다" 'GPU_UTIL_MAX=30;' 'GPU_UTIL_MAX=31;' "사용률 0/0/31" gm5 FAKE_GPU_APPS_MODE=restricted FAKE_GPU_UTIL='0 0 31'
  gm "gm6 문턱 30 → 29 이면 30/30/30 (gr2) 이 ① 에서 멈춘다" 'GPU_UTIL_MAX=30;' 'GPU_UTIL_MAX=29;' pass5 gm6 FAKE_GPU_APPS_MODE=restricted FAKE_GPU_UTIL='30 30 30'
  gm "gm7 프로세스 줄 꼴 — 지우면 정수 아닌 줄 (gr6) 의 멈춤 이유가 바뀐다" '[[ $v =~ ^[[:space:]]*[0-9]+,[[:space:]]*([0-9]+)[[:space:]]*$ ]] ||' 'true ||' "프로세스 줄을 못 읽었다" gm7 FAKE_GPU_APPS_MODE=badline
  gm "gm8 합계 정수 — 지우면 합계 못 읽음 (gr7) 의 멈춤 이유가 바뀐다" '[[ $u =~ ^[0-9]+$ ]] ||' 'true ||' "GPU 합계를 못 읽었다" gm8 FAKE_GPU_USED='[N/A]'
  gm "gm9 timeout — 빼면 안 끝나는 조회 (gr8) 가 30 초 뒤 '프로세스 0 개' 로 ① 을 지난다" 'NV(){ timeout -k 2 10 nvidia-smi "$@"; }' 'NV(){ nvidia-smi "$@"; }' "프로세스별 조회 실패 \(rc 124" gm9 FAKE_GPU_APPS_MODE=hang
fi
if want gr1; then
  mk_home gr1 "$T/base_good.git" fc; R=$(Rof gr1); H=$T/gr1/home
  run gr1 "$B3" FAKE_GPU_APPS_MODE=restricted_err FAKE_GPU_USED=3803 FAKE_GPU_UTIL='18 20 13' FAKE_GPU_UTIL_CTR="$T/gr1/util.ctr"
  grep -aqF "  GPU 프로세스별 조회 막힘 → 합계 3803 MiB · 사용률 18/20/13 % 로 판단 (사용자 12-17 '합계와 사용률')" "$LAST_OUT" && grep -aq '^== 끝' "$LAST_OUT"
  say "gr1a 막힘 (stderr 로 온 그 한 줄) + kgy 바탕 18/20/13 % · 3803 MiB → ① 지남 · 판단 한 줄 (사용자 12-17 '30 % 로 올림')" $?
  wait_done "$R" 900; wait_nosession gr1
  gl="GPU 프로세스별 조회 막힘 → 합계 3803 MiB · 사용률 13/13/13 % 로 판단 (사용자 12-17 '합계와 사용률')"
  [ -e "$R/END.txt" ] && [ "$(grep -acxF "[러너] $gl" "$R/runner.log")" = 2 ] && [ "$(cut -f2 "$R/gpu_gate.txt" | tr '\n' ' ')" = "CHECK N " ] \
    && [ "$(cut -f3 "$R/gpu_gate.txt" | sort -u)" = "$gl" ] && grep -aq '판정 S0-3 기준 채움 (경로 15/15' "$R/verdict.txt" && all_dead "$R"
  say "gr1b 러너도 CHECK · N 에서 같은 갈래 — runner.log 에 판단 한 줄 둘 · gpu_gate.txt (CHECK · N) · END" $?
  ( cd "$H" && env -i HOME="$H" PATH="$T/bin:/usr/bin:/bin" LANG=C.UTF-8 LC_ALL=C.UTF-8 TMUX_TMPDIR="$T/gr1/tm" FAKE_GPU_USED=3803 sh -c "$WATCH_CMD" ) > "$T/gr1/watch.txt" 2>&1
  grep -aq '^        GPU 문   N 단계 ' "$T/gr1/watch.txt" && grep -aqxF "        $gl" "$T/gr1/watch.txt"
  say "gr1c watch — GPU 문 (마지막 판단의 단계 · 시각 · 판단 한 줄 그대로)" $?
fi

# ---------------------------------------------------------------- p1 양성 (S0-3 → END → watch → 다시 붙이기 → 누출 음성 → 회수 · 푸시)
P1_OK=1
p1() {
  [ "${P1_DONE:-0}" = 1 ] && return "$P1_OK"
  P1_DONE=1
  local R W H b0 b1 t2 t
  mk_home p1 "$T/base_good.git" fc || return 1
  R=$(Rof p1); W=$(Wof p1); H=$T/p1/home
  run p1 "$B3"
  grep -aq '^== 끝' "$LAST_OUT" && ! grep -aq '⛔' "$LAST_OUT" && grep -aq '✓ 열넷 · 원자료 ' "$LAST_OUT" \
    && grep -aq "봉인 ${FAKE_SEAL:0:12}… 통과 · fairchem-core 2.21.0 · ase 3.29.0" "$LAST_OUT" \
    && grep -aq "경로 계획 — CuI 탈출 2 · 첫 껍질 1 · 먼 1 | Zr8c 탈출 6 · 첫 껍질 — (정의 안 됨 · 8c 만) · 먼 1 | Zr4b 탈출 2 · 첫 껍질 1 · 먼 1 = 15 경로" "$LAST_OUT" \
    && grep -aq '^\[check\]' "$LAST_OUT" && grep -aq '^\[plan\]' "$LAST_OUT" && grep -aqE '^  PHASE=(N|C|END)' "$LAST_OUT" \
    && [ -f "$W/.git" ] && grep -aqxF "$BW_0" "$LAST_OUT"
  say "p1a S0-3 블록 — 열넷 · 봉인 · 판 · 경로 계획 15 · 러너가 CHECK 를 지나 N 으로 · 끝에 찍는 watch 줄 = 노트 'watch 한 줄'" $?
  wait_done "$R" 600; wait_nosession p1
  grep -aq '판정 S0-3 기준 채움 (경로 15/15 · 실패 0 · 표지 0' "$R/verdict.txt" && grep -aq 'G0 ⑥ 고르기 됨' "$R/verdict.txt" \
    && [ -e "$R/END.txt" ] && [ ! -e "$R/STOPPED.txt" ] && [ "$(nrec "$R")" = 15 ] && [ -s "$R/neb_collect/e3.json" ] \
    && "$PY_BIN" -c 'import json,sys; e=json.load(open(sys.argv[1])); p=e["g0_6_pick"]; sys.exit(0 if p["status"]=="ok" and p["zr_state"]=="4b" and set(p["hops"])=={"Zr","CuI"} else 1)' "$R/neb_collect/e3.json" \
    && [ "$(ls "$R"/neb/log/p*.log | wc -l)" = 15 ] && grep -aq '^S03$' "$R/run.mode" && all_dead "$R" && nosession p1 && grep -aq '\[러너\] 끝' "$R/runner.log"
  P1_OK=$?
  say "p1b 러너 CHECK → N (15 경로 · 조각 2) → C → END · 판정 '기준 채움' · G0 ⑥ 고르기 (장난감 원자료 = 4b 가 낮다) · FIRE 로그 15 · PID 다 죽음 · tmux 닫힘" $P1_OK
  [ "$P1_OK" = 0 ] || return 1
  ( cd "$H" && env -i HOME="$H" PATH="$T/bin:/usr/bin:/bin" LANG=C.UTF-8 LC_ALL=C.UTF-8 TMUX_TMPDIR="$T/p1/tm" sh -c "$WATCH_CMD" ) > "$T/p1/watch.txt" 2>&1
  grep -aq '══ Li₂S 0 단계 S0-3 · UMA NEB · kgy ·' "$T/p1/watch.txt" && grep -aq '^단계표  CHECK \[끝\] · NEB \[끝\] · 회수 \[끝\]' "$T/p1/watch.txt" \
    && grep -aq '경로 CuI 4/4 \[끝\] · Zr8c 7/7 \[끝\] · Zr4b 4/4 \[끝\]' "$T/p1/watch.txt" && grep -aq '^판정    S0-3 기준 채움' "$T/p1/watch.txt" \
    && grep -aq '^        G0 ⑥ 고르기 됨' "$T/p1/watch.txt" && grep -aq '^지금    조각 0/2 — — · 끝' "$T/p1/watch.txt" \
    && grep -aq '회수 블록을 붙인다' "$T/p1/watch.txt" && ! grep -aq '⚠ 경고' "$T/p1/watch.txt" && ! grep -aqF "$H" "$T/p1/watch.txt"
  say "p1c watch 한 줄 (노트 그대로) — S0-3 머리 · 단계표 [끝] · 묶음 경로 · 조각 끝 · 판정 · 경고 없음 · 홈 경로 없음" $?
  # 다시 붙이기 (끝난 뒤) — 전부 건너뛰고 같은 판정
  t2=$(cat "$R"/neb/paths.s*of2.jsonl "$R/neb_collect/e3.json" | sha256sum)
  run p1 "$B3"; wait_done "$R" 300; wait_nosession p1
  grep -aq '^== 끝' "$LAST_OUT" && [ -e "$R/END.txt" ] && [ "$(cat "$R"/neb/paths.s*of2.jsonl "$R/neb_collect/e3.json" | sha256sum)" = "$t2" ] \
    && grep -aqx '\[0/2\] 맡은 경로 8 · 이미 기록 8 · 남은 0' "$R/logs/neb_s0.log" && grep -aqx '\[1/2\] 맡은 경로 7 · 이미 기록 7 · 남은 0' "$R/logs/neb_s1.log" \
    && grep -aq '앞 회수' "$R/logs/neb_collect.log" && grep -aq '판정 S0-3 기준 채움' "$R/verdict.txt" && [ "$(ls "$R"/logs/END_*.txt 2>/dev/null | wc -l)" = 1 ]
  say "p1d 끝난 뒤 S0-3 을 다시 붙이면 — 경로 기록 다 건너뜀 · 회수 같음 · 다시 END" $?
  # 누출 — 푸시 안 함 · 노트의 정리 줄로 원상
  b0=$(tip "$T/p1/origin.git")
  cp "$R/software.json" "$T/p1/sw.bak"
  "$PY_BIN" -c 'import json,sys; p=sys.argv[1]+"/software.json"; d=json.load(open(p)); d["note"]=sys.argv[2]+"/x"; json.dump(d,open(p,"w"))' "$R" "$H"
  run p1 "$BC"
  local r=1
  neg "== ④ 누출" "올릴 파일에 홈 경로" && [ "$(tip "$T/p1/origin.git")" = "$b0" ] && [ -d "$W/$O_REL" ] && r=0
  ( cd "$H" && env -i HOME="$H" PATH="$T/bin:/usr/bin:/bin" bash -c "$CLEAN" ) || r=1
  [ ! -e "$W/$O_REL" ] && git -C "$W" diff --cached --quiet || r=1
  cp "$T/p1/sw.bak" "$R/software.json"
  say "n7 회수: 올릴 파일에 홈 경로 → ④ 에서 멈춤 · 푸시 없음 · 노트의 정리 줄로 원상" $r
  # 회수 — 남의 푸시가 끼어든 뒤 (받기 → 얹기) · 푸시가 실패하면 '푸시만 다시'
  bump() {
    local d; d=$(mktemp -d "$T/bump.XXXXXX")
    git clone -q --shared "$T/p1/origin.git" "$d/w" && git -C "$d/w" checkout -q "$BR" && mkdir -p "$d/w/docs/bump" \
      && echo "$1" > "$d/w/docs/bump/$1.txt" && git -C "$d/w" add docs/bump \
      && git -C "$d/w" -c user.name=o -c user.email=o@o -c commit.gpgsign=false commit -q -m "other: $1" && git -C "$d/w" push -q origin "HEAD:$BR"
  }
  bump other1 || return 1
  b1=$(tip "$T/p1/origin.git")
  git -C "$H/Yonghoon-DEM-DFT" config remote.origin.pushurl "$T/p1/nowhere.git"
  run p1 "$BC"
  grep -aq '^== 끝' "$LAST_OUT" && grep -aq "푸시만 실패했으면 아래 '푸시만 다시'" "$LAST_OUT" && [ "$(tip "$T/p1/origin.git")" = "$b1" ] \
    && git -C "$W" cat-file -e "HEAD:$O_REL/SHA256SUMS" && git -C "$W" merge-base --is-ancestor "$b1" HEAD
  say "p1e 회수 — == 끝 · 커밋 · 남의 푸시 위로 얹음 · 푸시만 실패 (가짜) → 원격 그대로" $?
  git -C "$H/Yonghoon-DEM-DFT" config --unset remote.origin.pushurl
  bump other2 || return 1
  run p1 "$BP"
  t=$(tip "$T/p1/origin.git")
  [ "$t" = "$(git -C "$W" rev-parse HEAD)" ] && git --git-dir="$T/p1/origin.git" cat-file -e "$t:$O_REL/SHA256SUMS" \
    && git --git-dir="$T/p1/origin.git" cat-file -e "$t:docs/bump/other1.txt" && git --git-dir="$T/p1/origin.git" cat-file -e "$t:docs/bump/other2.txt"
  say "p1f '푸시만 다시' — 남의 푸시 위로 다시 얹고 푸시 (원격 끝 = 회수 커밋)" $?
  local X=$T/p1/x; rm -rf "$X"; mkdir -p "$X"
  git --git-dir="$T/p1/origin.git" archive "$t" "$O_REL" | tar -xf - -C "$X" \
    && ( cd "$X/$O_REL" && sha256sum -c --quiet SHA256SUMS ) \
    && [ "$(gzip -dc "$X/$O_REL/neb/records.jsonl.gz" | wc -l)" = 15 ] && [ "$(ls "$X/$O_REL"/neb/logs/p*.log | wc -l)" = 15 ] \
    && for f in neb_meta.json neb_plan.json plan.txt neb/images.extxyz.gz neb_collect/e3.json neb_collect/summary.txt timings.json software.json export_state.json; do
         [ -s "$X/$O_REL/$f" ] || exit 1; done \
    && [ -n "$(ls "$X/$O_REL"/tool_snapshots/snap_*.sha256 2>/dev/null)" ] \
    && ! grep -raqF "$H" "$X/$O_REL" && ! { find "$X/$O_REL" -name '*.gz' -exec gzip -dc {} + | grep -aqF "$H"; } \
    && grep -aq '"g0_6_pick": "ok"' "$X/$O_REL/export_state.json" \
    && git --git-dir="$T/p1/origin.git" log -1 --format=%B "$t" | grep -q '^Co-Authored-By: ' \
    && git --git-dir="$T/p1/origin.git" log -1 --format=%B "$t" | grep -q '^Claude-Session: '
  say "p1g 올라간 원자료 — 지문 맞음 · 경로 기록 15 (gz) · FIRE 로그 15 · 계획 · 상 구조 · E3 줄 · G0 ⑥ ok · 도구 사본 지문 · 홈 경로 없음 · 꼬리 줄" $?
  return 0
}
for x in p1 n7; do want "$x" && { p1 || true; break; }; done

# ---------------------------------------------------------------- 러너 음성 · 이어 돌기
if want n10; then
  mk_home n10 "$T/base_good.git" fc; R=$(Rof n10); W=$(Wof n10); H=$T/n10/home
  run n10 "$B3" FAKE_UMA_SLOW=0.03
  for i in $(seq 240); do [ "$(nrec "$R")" -ge 3 ] && break; sleep 1; done
  run n10 "$B3"
  neg "== ②" "tmux li2s_s03 가 이미 있다"; say "n8a 도는 중에 S0-3 을 또 붙이면 ② 에서 멈춤" $?
  ( cd "$H" && env -i HOME="$H" PATH="$T/bin:/usr/bin:/bin" LANG=C.UTF-8 MODE=S03 PY="$H/apps/miniforge3/envs/uma/bin/python" SEAL="$FAKE_SEAL" \
      SRC="$KREL" SRC_SUMS="$FAKE_KS" EXPECT_PLAN="$EP_0" bash "$W/tools/doping/run_li2s_stage0_kgy.sh" "$W" "$R" ) > "$T/n10/n8b.txt" 2>&1
  [ $? = 3 ] && grep -aq '이미 돈다' "$T/n10/n8b.txt"; say "n8b 같은 실행 폴더에 러너를 또 띄우면 잠금에서 거부 (rc 3)" $?
  tm n10 kill-session -t $TS
  wait_done "$R" 120
  sleep 2
  grep -aq '^PHASE=N' "$R/STOPPED.txt" && grep -aq '러너가 신호로 끝났다 (HUP)' "$R/STOPPED.txt" && all_dead "$R" && [ "$(nrec "$R")" -lt 15 ] \
    && grep -aq 'S0-3 멈춤 (사용자 결정)' "$R/verdict.txt"
  say "n10 도는 중 tmux 를 닫으면 (HUP) — 멈춤 기록 · 조각 PID 다 죽음 · 판정 S0-3 멈춤" $?
  n_before=$(nrec "$R"); keep=$(cat "$R"/neb/paths.s0of2.jsonl 2>/dev/null | head -n 1 | sha256sum)
  p0=$R/neb/paths.s0of2.jsonl
  "$PY_BIN" -c 'import sys; p=sys.argv[1]; b=open(p,"rb").read(); open(p,"ab").write(b[:len(b)//3].split(b"\n")[0][:120])' "$p0"
  run n10 "$B3"; wait_done "$R" 300; wait_nosession n10
  grep -aq '^PHASE=N' "$R/STOPPED.txt" && grep -aq '조각 0 rc=.*마지막 줄이 잘렸다' "$R/STOPPED.txt" && [ "$(nrec "$R")" -lt 15 ] && all_dead "$R"
  say "n9 자기 조각 파일의 잘린 마지막 줄 → 그 조각이 N 에서 멈춤 (그 뒤에 덧붙이지 않는다)" $?
  ( cd "$H" && env -i HOME="$H" PATH="$T/bin:/usr/bin:/bin" LANG=C.UTF-8 bash -c "$FIXT" ) > "$T/n10/fixtail.txt" 2>&1
  [ -s "$p0.torn" ] && grep -aq 'paths.s0of2.jsonl: 잘린 꼬리' "$T/n10/fixtail.txt"; say "n9b 노트의 fix-tail 줄 — 꼬리를 .torn 으로" $?
  run n10 "$B3"; wait_done "$R" 600; wait_nosession n10
  [ -e "$R/END.txt" ] && grep -aq '판정 S0-3 기준 채움 (경로 15/15' "$R/verdict.txt" && [ "$(nrec "$R")" = 15 ] && all_dead "$R" \
    && [ "$(head -n 1 "$p0" | sha256sum)" = "$keep" ] && [ "$n_before" -ge 3 ] \
    && grep -aqE "이미 기록 [1-9]" "$R/logs/neb_s0.log"
  say "n10b 그 뒤 S0-3 을 다시 붙이면 남은 경로만 돌고 END (앞 기록 그대로)" $?
fi
if want nnoise; then
  mk_home nnoise "$T/base_good.git" fc; R=$(Rof nnoise); W=$(Wof nnoise); H=$T/nnoise/home
  run nnoise "$B3" FAKE_UMA_NOISE=0.3 FAKE_UMA_GATE="$NGATE"; wait_done "$R" 1200; wait_nosession nnoise
  grep -aq '^PHASE=C' "$R/STOPPED.txt" && grep -aqF "실패 경로 1 ($NIDX · $NPID · NEB 미수렴" "$R/STOPPED.txt" && grep -aq 'G0 ⑥ 고르기 됨' "$R/STOPPED.txt" \
    && [ "$(nrec "$R")" = 15 ] && [ "$(cat "$R"/neb/paths.s*of2.jsonl | grep -c '"state": "failed"')" = 1 ] \
    && "$PY_BIN" -c 'import json,sys; e=json.load(open(sys.argv[1])); f=e["failed_paths"]; sys.exit(0 if len(f)==1 and f[0]["path_id"]==sys.argv[2] and e["g0_6_pick"]["status"]=="ok" and e["families"]["Zr8c"]["E3_escape_min"]["status"]=="failed" else 1)' "$R/neb_collect/e3.json" "$NPID" \
    && grep -aq '^판정 S0-3 멈춤 (사용자 결정) (경로 15/15 · 실패 1 ' "$R/verdict.txt" && grep -aqF " · 실패 경로 1 ($NIDX · $NPID · NEB 미수렴" "$R/verdict.txt" \
    && grep -aq ' · G0 ⑥ 고르기 됨 — G0 숫자' "$R/verdict.txt" && all_dead "$R"
  say "nn NEB 미수렴 (장난감 noise · 한 경로) → failed 로 적고 나머지 14 경로도 다 돎 → C 가 E3 줄 · 고르기 · 실패 목록을 쓰고 멈춤 (판정 줄 = 멈춤 · 실패 경로 · 고르기 됨)" $?
  ( cd "$H" && env -i HOME="$H" PATH="$T/bin:/usr/bin:/bin" LANG=C.UTF-8 LC_ALL=C.UTF-8 TMUX_TMPDIR="$T/nnoise/tm" sh -c "$WATCH_CMD" ) > "$T/nnoise/watch.txt" 2>&1
  grep -aq '^단계표  CHECK \[끝\] · NEB \[끝\] · 회수 \[멈춤\]' "$T/nnoise/watch.txt" && grep -aq 'Zr8c 7/7 \[끝\] 실패 1' "$T/nnoise/watch.txt" \
    && grep -aq '실패 경로 1 (적고 넘어감 · 회수 C 에서 멈춘다' "$T/nnoise/watch.txt"
  say "nn1 watch — NEB [끝] (failed 도 기록) · 회수 [멈춤] · Zr8c 7/7 [끝] 실패 1 · 경고" $?
  sha_r=$(cat "$R"/neb/paths.s*of2.jsonl | sha256sum); sha_c=$(cat "$R/neb_collect/e3.json" | sha256sum); m1=$(tail -n 1 "$R/STOPPED.txt")
  run nnoise "$B3"; wait_done "$R" 300; wait_nosession nnoise
  grep -aq '^PHASE=C' "$R/STOPPED.txt" && [ "$(tail -n 1 "$R/STOPPED.txt")" = "$m1" ] && [ "$(cat "$R"/neb/paths.s*of2.jsonl | sha256sum)" = "$sha_r" ] \
    && [ "$(cat "$R/neb_collect/e3.json" | sha256sum)" = "$sha_c" ] && grep -aqx '\[0/2\] 맡은 경로 8 · 이미 기록 8 · 남은 0' "$R/logs/neb_s0.log"
  say "nn2 다시 붙이면 경로는 다 기록돼 바로 C → 같은 멈춤 (기록 · 회수 그대로)" $?
  run nnoise "$BC"
  grep -aq '^== 끝' "$LAST_OUT" && git -C "$W" cat-file -e "HEAD:$O_REL/STOPPED.txt" && git -C "$W" cat-file -e "HEAD:$O_REL/neb/records.jsonl.gz" \
    && git -C "$W" cat-file -e "HEAD:$O_REL/neb_collect/e3.json" && [ "$(tip "$T/nnoise/origin.git")" = "$(git -C "$W" rev-parse HEAD)" ]
  say "nn3 C 에서 멈춘 런도 회수 · 푸시 (STOPPED · 실패 경로 기록 · E3 줄이 같이 간다)" $?
fi
if want npush; then
  mk_home npush "$T/base_good.git" fc; R=$(Rof npush)
  run npush "$B3" FAKE_UMA_PUSH="$PUSH_AT" FAKE_UMA_GATE="$GATE"; wait_done "$R" 600; wait_nosession npush
  grep -aq '^PHASE=C' "$R/STOPPED.txt" && grep -aq "실패 경로 $N_INTO (" "$R/STOPPED.txt" && grep -aq 'Zr8c:escape:[^ ]* · 끝점 이완 미수렴 (끝' "$R/STOPPED.txt" \
    && [ "$(nrec "$R")" = 15 ] && [ "$(cat "$R"/neb/paths.s*of2.jsonl | grep -c '"state": "failed"')" = "$N_INTO" ] && [ -s "$R/neb_collect/e3.json" ] && all_dead "$R"
  say "np2 끝점 이완 미수렴 (장난감 push — Zr8c 의 뛰어든 자리 · 경로 $N_INTO 개) → failed 로 적고 다 돎 → C 에서 멈춤 (실패 목록)" $?
fi
if want nmid; then
  mk_home nmid "$T/base_good.git" fc; R=$(Rof nmid)
  run nmid "$B3" FAKE_UMA_MID=0.5; wait_done "$R" 600; wait_nosession nmid
  grep -aq '^PHASE=C' "$R/STOPPED.txt" && grep -aq 'G0 ⑥ 고르기 불가' "$R/STOPPED.txt" && [ "$(nrec "$R")" = 15 ] \
    && [ "$(cat "$R"/neb/paths.s*of2.jsonl | grep -c '"state": "flagged"')" -ge 4 ] \
    && [ "$(cat "$R"/neb/paths.s*of2.jsonl | grep -c '"state": "ok"')" = "$((15 - $(cat "$R"/neb/paths.s*of2.jsonl | grep -c '"state": "flagged"')))" ] \
    && "$PY_BIN" -c 'import json,sys; e=json.load(open(sys.argv[1])); sys.exit(0 if e["g0_6_pick"]["status"]=="impossible" and e["flags"]["안장점 하나 아님"]>=4 else 1)' "$R/neb_collect/e3.json" \
    && grep -aq 'S0-3 멈춤 (사용자 결정)' "$R/verdict.txt" && grep -aq 'G0 ⑥ 고르기 불가' "$R/verdict.txt" && all_dead "$R"
  say "nm 곡선 봉우리 둘 (장난감 mid) → '안장점 하나 아님' 기록 (ok 아님) · C 에서 G0 ⑥ 고르기 불가로 멈춤 (E3 줄은 남김)" $?
fi
if want nbump; then
  mk_home nbump "$T/base_good.git" fc; R=$(Rof nbump)
  run nbump "$B3" FAKE_UMA_BUMP="$BUMP_AT" FAKE_UMA_GATE="$GATE"; wait_done "$R" 600; wait_nosession nbump
  [ -e "$R/END.txt" ] && grep -aq "판정 S0-3 기준 채움 (경로 15/15 · 실패 0 · 표지 $N_INTO (안장점 하나 아님 0 · site_reconstructed $N_INTO)" "$R/verdict.txt" \
    && [ "$(cat "$R"/neb/paths.s*of2.jsonl | grep -c '"neb": null')" = "$N_INTO" ] \
    && "$PY_BIN" -c 'import json,sys; e=json.load(open(sys.argv[1])); sys.exit(0 if e["g0_6_pick"]["status"]=="ok" and e["families"]["Zr8c"]["E3_escape_min"]["status"]=="failed" else 1)' "$R/neb_collect/e3.json" \
    && all_dead "$R"
  say "nb 뛰어든 Li 되밀림 (장난감 bump · 고르지 않는 Zr8c 의 홉 $N_INTO 개) → site_reconstructed 기록 · NEB 안 돌림 · Zr8c 탈출 최소 failed (보류) · G0 ⑥ 은 Zr4b · END" $?
fi

echo "합계: ${OK} 통과 · ${FAIL} 실패"
[ "$(sha256sum < "$REPO/$M/manifest.json" | cut -c1-64)" = "$MAN_REAL" ] && [ "$(sha256sum < "$REPO/$CARD" | cut -c1-64)" = "$CARD_REAL" ] \
  && [ "$(sha256sum < "$REPO/$KREL/SHA256SUMS" | cut -c1-64)" = "$KS_REAL" ] \
  || { echo "⛔ 진짜 저장소의 매니페스트 · 카드 · S0 원자료가 바뀌었다"; exit 1; }
[ "$FAIL" = 0 ]
