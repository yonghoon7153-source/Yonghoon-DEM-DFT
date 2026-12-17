#!/usr/bin/env bash
# =============================================================================
# test_stage0_kgy_run_blocks.sh — Li₂S 양극 도핑 0 단계 · kgy S0-1 (러너: UMA → QE scf 11) · 회수 블록 가짜 HOME 시험
#
#   블록 = kb/projects/li2s_stage0_kgy_blocks_2026_12_16.md 의 '## 블록 S0-1' · '## watch 한 줄' · '## 회수 블록' · '### 푸시만 다시' 와
#          '## 다시 붙는 법' 의 두 줄 (fix-tail · 누출 정리) — 노트에서 그대로 꺼낸다 (고쳐 쓰지 않는다)
#   bash tools/doping/test_stage0_kgy_run_blocks.sh       # 구조 + 양성 + 음성 (몇 분 — 장난감 이완 2,201 번 · 조각 2 · tmux)
#   ONLY="n1a n3" (일부만 — p1 이 필요한 시험은 p1 을 먼저 돈다)  VERBOSE=1 (블록 출력)  KEEP=1 (임시 폴더 남김)
#
# 대역 (가짜): fairchem (구동기의 장난감 계산기 _ToyLattice · 진짜처럼 hf_hub_download 로 체크포인트를 연다) · huggingface_hub · torch ·
#   판 메타데이터 (fairchem-core 2.21.0 · ase 3.29.0 — 설치된 ASE 는 다른 판이라 메타데이터만 가린다) · nvidia-smi · ldd · mpirun ·
#   pw.x (QE 7.4.1 scf 출력 꼴 — 구동기 _fake_qe_out · 입력 좌표 그대로) · hostname.
# 진짜: li2s_stage0_run.py · run_li2s_stage0_kgy.sh · watch_li2s_stage0.sh · li2s_screen.py · li2s_orbits.py · build_neb_inputs.py ·
#   qe_gpu_runtime.sh · ASE · numpy · tmux · flock · git (가짜 원격 · 실제 commit / push).
# 바꾸는 것: 블록 · 줄의 봉인 해시와 매니페스트 지문 — 가짜 체크포인트 해시로 다시 봉인한 매니페스트를 쓴다 (봉인 해시가 체크포인트 해시를 품는다).
#   나머지 지문 열둘은 노트 그대로 대조한다 (노트 지문이 핀 판 파일과 다르면 양성이 빨강).
# 핀 판 (12-17): S0-1 블록이 박은 도구 지문은 커밋 fdabc0e8d 의 파일이다 (그 뒤 S0-3 이 구동기 · 러너 · 감시를 넓혔다 · S0-1 은 회수 끝) —
#   시험 원격 · 지문 대조 · 가짜 pw.x 가 부르는 구동기는 작업 폴더가 아니라 그 커밋에서 꺼낸다 (S01_PIN=<커밋> 으로 바꿀 수 있다 · 히스토리에 없으면 멈춤).
#
# ⛔ 이 도구가 못 하는 것
#   · 진짜 UMA · 진짜 QE 의 수치 · 시간 · GPU 메모리 · kgy 의 ldd 꼴 · fairchem 2.21.0 이 체크포인트를 여는 실제 길을 확인하지 못한다 (전부 대역).
#   · 블록의 배관 · 지킴 줄 · 멈춤 자리 · 이어 돌기 · 회수 묶음 · 누출 검사 · 푸시까지만 본다.
#   · 진짜 저장소 · 진짜 원격에는 쓰지 않는다 (작업 폴더 파일을 복사한 시험 원격 · 홈 · worktree 는 전부 임시 폴더 안).
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=$REPO/kb/projects/li2s_stage0_kgy_blocks_2026_12_16.md
BR=claude/evac-2026-12-16   # 대피 12-16 · 블록이 받고 올리는 가지 (복귀 뒤에는 friendly)
M=db/inputs/li2s_cathode_doping_stage0_2026_12_08
CARD=db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json
SHELLM=db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json
O_REL=db/raw/li2s_cathode_doping_stage0_2026_12_16/kgy_s0
SNAP=be2896459a03fcde05e20d2fcefd11f450601fce
FHOST=kgy-fake-host
PIN=${S01_PIN:-fdabc0e8d}   # S0-1 블록 지문이 박은 도구 판 (노트 ## 블록 S0-1 · 12-16)

PY_BIN=""
for cand in "${PY_TEST:-}" "$(command -v python3 2>/dev/null || true)"; do
  [ -n "$cand" ] && [ -x "$cand" ] && "$cand" -c "import numpy, scipy, ase" >/dev/null 2>&1 && { PY_BIN=$cand; break; }
done
[ -n "$PY_BIN" ] || { echo "⛔ numpy · scipy · ase 가 있는 python 을 못 찾았다"; exit 2; }
for c in tmux flock git timeout sha256sum gzip; do command -v $c >/dev/null 2>&1 || { echo "⛔ $c 가 없다"; exit 2; }; done

PIN_FULL=$(git -C "$REPO" rev-parse -q --verify "$PIN^{commit}" 2>/dev/null) || { echo "⛔ 핀 판 $PIN 이 저장소 히스토리에 없다 (얕은 복제?) — S01_PIN"; exit 2; }
SEAL_REAL=$("$PY_BIN" -c 'import json,sys; print(json.load(open(sys.argv[1], encoding="utf-8"))["seal"]["sha256"])' "$REPO/$M/manifest.json")
MAN_REAL=$(sha256sum < "$REPO/$M/manifest.json" | cut -c1-64)
CARD_REAL=$(sha256sum < "$REPO/$CARD" | cut -c1-64)

blk() {  # blk '<제목 앞부분>' [n 번째 bash 묶음]
  awk -v h="$1" -v n="${2:-1}" 'index($0, h) == 1 {f=1; next} f && /^## / {exit}
       f && /^```bash$/ {k++; if (k == n) {b=1}; next} b && /^```$/ {exit} b {print}' "$DOC"
}
B1_0=$(blk '## 블록 S0-1'); BW_0=$(blk '## watch 한 줄'); BC_0=$(blk '## 회수 블록'); BP_0=$(blk '### 푸시만 다시')
FIXT_0=$(grep -a -A2 '잘린 마지막 줄' "$DOC" | grep -a 'fix-tail' | sed -n 's/^[^`]*`\([^`]*\)`.*/\1/p' | head -1)
CLEAN_0=$(grep -a '회수 블록이 ④ 누출에서 멈춤' "$DOC" | sed -n 's/.*다시 돌리기 전에 `\([^`]*\)`.*/\1/p' | head -1)
for v in B1_0 BW_0 BC_0 BP_0 FIXT_0 CLEAN_0; do
  [ -n "${!v}" ] || { echo "⛔ 노트에서 블록 · 줄을 못 꺼냈다: $v ($DOC)"; exit 2; }
done

T=$(mktemp -d "${TMPDIR:-/tmp}/s0kgy.XXXXXX")
CASES=()
cleanup() {
  local c rp f
  for c in "${CASES[@]}"; do
    TMUX_TMPDIR=$T/$c/tm tmux kill-server >/dev/null 2>&1
    for f in "$T/$c"/home/work/runs/*/runner.pid "$T/$c"/home/work/runs/*/uma_s*.pid "$T/$c"/home/work/runs/*/qe.pid; do
      [ -e "$f" ] || continue
      rp=$(cat "$f" 2>/dev/null); [ -n "$rp" ] && kill "$rp" 2>/dev/null
    done
  done
  if [ "${KEEP:-0}" = 1 ]; then echo "  (임시 폴더 남김: $T)"; else rm -rf "$T"; fi
}
trap cleanup EXIT
mkdir -p "$T/bin" "$T/tmp" "$T/fixture" "$T/stub/common" "$T/stub/fc" "$T/stub/fc219" "$T/fakempi/bin" "$T/fakempi/lib" \
         "$T/fakecuda/lib" "$T/fakenv/lib" "$T/pin"
PINDIR=$T/pin   # 핀 판의 도구 · 매니페스트 · 카드 · 결정 원장 · MP 껍질 (git archive — 작업 폴더의 S0-3 변경과 섞지 않는다)
git -C "$REPO" archive "$PIN_FULL" -- tools/doping tools/sei tools/cascade tools/lib "$M" "$CARD" db/governance/decisions.json "$SHELLM" \
  | tar -xf - -C "$PINDIR" || { echo "⛔ 핀 판 $PIN 꺼내기 실패"; exit 2; }
[ "$(sha256sum < "$PINDIR/$M/manifest.json" | cut -c1-64)" = "$MAN_REAL" ] && [ "$(sha256sum < "$PINDIR/$CARD" | cut -c1-64)" = "$CARD_REAL" ] \
  || { echo "⛔ 핀 판의 매니페스트 · 카드가 작업 폴더와 다르다 — S0-1 블록 지문을 새로 봐야 한다"; exit 2; }

# ---------------------------------------------------------------- 가짜 체크포인트
printf 'fake uma-s-1p1 checkpoint bytes (stage0 kgy run-block test)\n' > "$T/fixture/uma.pt"
FAKE_CK=$(sha256sum < "$T/fixture/uma.pt" | cut -c1-64)

# ---------------------------------------------------------------- 파이썬 대역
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
"""가짜 fairchem — 진짜처럼 hf_hub_download 로 체크포인트 · 기준 yaml 을 열고 · 구동기의 장난감 계산기 (__main__._ToyLattice) 를 준다.
FAKE_UMA_DIVERGE=1 → 끝까지 미수렴 · FAKE_UMA_SLOW=<초> → 계산마다 그만큼 쉰다 (도는 중에 끊는 시험)."""
import os, sys, time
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
    toy = getattr(sys.modules.get("__main__"), "_ToyLattice", None)
    if toy is None:
        raise RuntimeError("가짜 fairchem: 구동기 (__main__._ToyLattice) 밖에서는 못 쓴다")
    calc = toy(diverge=os.environ.get("FAKE_UMA_DIVERGE") == "1")
    slow = float(os.environ.get("FAKE_UMA_SLOW") or 0)
    if slow > 0:
        orig = calc.calculate
        def calculate(*a, **k):
            time.sleep(slow)
            return orig(*a, **k)
        calc.calculate = calculate
    return calc
EOF
mkpy() {  # mkpy <경로> <대역 폴더...>
  local p=$1; shift
  local pp; pp=$(IFS=:; echo "$*")
  mkdir -p "$(dirname "$p")"
  printf '#!/usr/bin/env bash\nexport PYTHONPATH=%s\nexec %s "$@"\n' "$pp" "$PY_BIN" > "$p"
  chmod +x "$p"
}

# ---------------------------------------------------------------- 가짜 명령 (nvidia-smi · ldd · mpirun · pw.x · hostname)
: > "$T/fakempi/lib/libmpi.so.40"; : > "$T/fakecuda/lib/libcufft.so.11"; : > "$T/fakecuda/lib/libcudart.so.12"; : > "$T/fakenv/lib/libnvomp.so"
cat > "$T/bin/nvidia-smi" <<'EOF'
#!/usr/bin/env bash
u=${FAKE_GPU_USED:-500}
case "$*" in
  *query-gpu=memory.used,memory.total*) echo "$u, 24576" ;;
  *query-gpu=memory.used*) echo "$u" ;;
  *query-compute-apps*) [ -n "${FAKE_GPU_APPS:-}" ] && printf '%s\n' "$FAKE_GPU_APPS" | tr ';' '\n'; true ;;
  *) echo "fake nvidia-smi" ;;
esac
EOF
cat > "$T/bin/ldd" <<EOF
#!/usr/bin/env bash
f=\${@: -1}
[ -e "\$f" ] || { echo "ldd: \$f: No such file or directory" >&2; exit 1; }
printf '\tlinux-vdso.so.1 (0x00007ffc00000000)\n'
printf '\tlibmpi.so.40 => $T/fakempi/lib/libmpi.so.40 (0x00007f0000000001)\n'
if [ "\${FAKE_LDD_NOCUDA:-0}" != 1 ]; then
  printf '\tlibcufft.so.11 => $T/fakecuda/lib/libcufft.so.11 (0x00007f0000000002)\n'
  printf '\tlibcudart.so.12 => $T/fakecuda/lib/libcudart.so.12 (0x00007f0000000003)\n'
fi
printf '\tlibnvomp.so => $T/fakenv/lib/libnvomp.so (0x00007f0000000004)\n'
printf '\tlibgomp.so.1 => /lib/x86_64-linux-gnu/libgomp.so.1 (0x00007f0000000005)\n'
printf '\tlibc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x00007f0000000006)\n'
EOF
cat > "$T/fakempi/bin/mpirun" <<'EOF'
#!/usr/bin/env bash
[ -n "${OPAL_PREFIX:-}" ] || { echo "fake mpirun: OPAL_PREFIX 없음" >&2; exit 3; }
a=("$@"); i=0
while [ $i -lt ${#a[@]} ]; do case "${a[$i]}" in --oversubscribe) i=$((i + 1));; -np) i=$((i + 2));; *) break;; esac; done
exec "${a[@]:$i}"
EOF
cat > "$T/bin/hostname" <<EOF
#!/usr/bin/env bash
case "\${1:-}" in -I) echo "10.20.30.40 ";; *) echo "$FHOST";; esac
EOF
cat > "$T/fixture/fake_pw.py" <<EOF
"""가짜 pw.x — 빈 입력이면 머리 + namelist 오류 (rc 1) · scf.in 이면 QE 7.4.1 scf 출력 꼴 (구동기 _fake_qe_out · 입력 좌표 그대로).
FAKE_PW_NOCONV=<역할> → 그 역할만 미수렴 (rc 0) · FAKE_PW_CPU=1 → GPU 줄 없이 머리와 k 점 줄까지 쓰고 기다린다 (CPU 빌드 흉내)."""
import os, sys, time
a = sys.argv[1:]
inp = a[a.index('-in') + 1]
txt = open(inp, encoding='utf-8').read()
if not txt.strip():
    sys.stdout.write('\n     Program PWSCF v.7.4.1 starts on 16Dec2026 at 10: 0: 0 \n\n'
                     '     This program is part of the open-source Quantum ESPRESSO suite\n'
                     '     GPU acceleration is ACTIVE.  1 visible GPUs per MPI rank\n\n'
                     ' %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%\n'
                     '     Error in routine read_namelists (1):\n'
                     '     bad line in namelist &control: "" (error could be in the previous line)\n'
                     ' %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%\n')
    sys.exit(1)
sys.path.insert(0, '$PINDIR/tools/doping')
import li2s_stage0_run as D
role = os.path.basename(os.getcwd())
if os.environ.get('FAKE_PW_CPU') == '1':
    out = D._fake_qe_out(txt, gpu=False)
    sys.stdout.write(out[:out.index('     Estimated max dynamical RAM')])
    sys.stdout.flush()
    time.sleep(120)
    sys.exit(0)
e = -2500.0 - (sum(map(ord, role)) % 97) * 0.01
sys.stdout.write(D._fake_qe_out(txt, energy_Ry=e, converged=(role != os.environ.get('FAKE_PW_NOCONV'))))
EOF
printf '#!/usr/bin/env bash\n[ "${OMP_NUM_THREADS:-}" = 1 ] || { echo "libgomp: TODO"; exit 1; }\nexec %s %s "$@"\n' "$PY_BIN" "$T/fixture/fake_pw.py" > "$T/fixture/pwx"
chmod +x "$T/bin/nvidia-smi" "$T/bin/ldd" "$T/bin/hostname" "$T/fakempi/bin/mpirun" "$T/fixture/pwx"

# ---------------------------------------------------------------- 시험 원격 (작업 폴더 파일 복사 · 매니페스트는 가짜 체크포인트 해시로 다시 봉인)
mk_base() {  # mk_base <bare 경로> <good|tamper> — 봉인 해시를 찍는다
  local S=$T/seed_$2 out
  rm -rf "$S"; mkdir -p "$S"
  cp -a "$PINDIR/." "$S/" || return 1
  out=$("$PY_BIN" - "$S/$M/manifest.json" "$FAKE_CK" "$2" "$PINDIR/tools/doping" <<'PY'
import json, sys
p, ck, var, tools = sys.argv[1:5]
sys.path.insert(0, tools)
import li2s_screen as S
m = json.load(open(p, encoding='utf-8'))
m['software']['uma_checkpoint']['sha256'] = ck
m['seal'] = {'sha256': S.manifest_hash(m), 'sealed_at': m['seal']['sealed_at']}
if var == 'tamper':
    m['enumeration']['tampered_after_seal'] = True
open(p, 'w', encoding='utf-8').write(json.dumps(m, ensure_ascii=False, indent=1) + '\n')
print(m['seal']['sha256'])
PY
) || return 1
  git -C "$S" init -q -b "$BR" && git -C "$S" add -A \
    && git -C "$S" -c user.name=t -c user.email=t@t -c commit.gpgsign=false commit -q -m "stage0 kgy block test base ($2)" || return 1
  git clone -q --bare "$S" "$1" || return 1
  echo "$out"
}
FAKE_SEAL=$(mk_base "$T/base_good.git" good) || { echo "⛔ 시험 원격 만들기 실패"; exit 2; }
TAMP_SEAL=$(mk_base "$T/base_tamper.git" tamper) || { echo "⛔ 시험 원격 (매니페스트 바뀜) 만들기 실패"; exit 2; }
FAKE_MAN=$(sha256sum < "$T/seed_good/$M/manifest.json" | cut -c1-64)
TAMP_MAN=$(sha256sum < "$T/seed_tamper/$M/manifest.json" | cut -c1-64)
[ "$FAKE_SEAL" = "$TAMP_SEAL" ] && [ "$FAKE_MAN" != "$TAMP_MAN" ] || { echo "⛔ 시험 매니페스트 준비가 이상하다"; exit 2; }

sub() {  # sub <글> [매니페스트 지문] — 진짜 봉인 · 매니페스트 지문을 시험 값으로 (다른 글자는 그대로)
  local b=$1 man=${2:-$FAKE_MAN}
  b=${b//$SEAL_REAL/$FAKE_SEAL}; b=${b//$MAN_REAL/$man}
  printf '%s' "$b"
}
B1=$(sub "$B1_0"); BC=$(sub "$BC_0"); BP=$(sub "$BP_0"); FIXT=$(sub "$FIXT_0"); CLEAN=$(sub "$CLEAN_0")
B1_TAMP=$(sub "$B1_0" "$TAMP_MAN")
WATCH_CMD=$(printf '%s\n' "$BW_0" | sed -n "s/^watch -n 30 '\(.*\)'\$/\1/p")

# ---------------------------------------------------------------- 홈 · 블록 돌리기
mk_home() {  # mk_home <case> <원격 bare> <python 대역 fc|fc219>
  local C=$T/$1; local H=$C/home
  CASES+=("$1")
  mkdir -p "$C/tm" "$H/apps/qe-7.4.1-gpu/bin" "$H/work/runs" \
           "$H/.cache/fairchem/models--facebook--UMA/snapshots/$SNAP/checkpoints" "$H/.cache/fairchem/models--facebook--UMA/snapshots/$SNAP/references"
  chmod 700 "$C/tm"
  git clone -q --bare --shared "$2" "$C/origin.git" || return 9
  git clone -q --shared --no-checkout "$C/origin.git" "$H/Yonghoon-DEM-DFT" || return 9
  git -C "$H/Yonghoon-DEM-DFT" worktree add -q --detach --no-checkout "$H/lldvar" HEAD || return 9   # kgy 꼴 — ~/lldvar 는 linked worktree
  [ -f "$H/lldvar/.git" ] || return 9
  mkpy "$H/apps/miniforge3/envs/uma/bin/python" "$T/stub/common" "$T/stub/$3"
  cp "$T/fixture/pwx" "$H/apps/qe-7.4.1-gpu/bin/pw.x"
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
      TMPDIR="$T/tmp" TMUX_TMPDIR="$C/tm" QE_POLL=1 GPU_POLL=1 GPU_WAIT_MAX=5 "$@" bash -c "$b" ) > "$LAST_OUT" 2>&1
  LAST_RC=$?
  if [ "${VERBOSE:-0}" = 1 ]; then echo "--- $cid (rc=$LAST_RC) ---"; cat "$LAST_OUT"; fi
  return 0
}
tm() { local cid=$1; shift; TMUX_TMPDIR=$T/$cid/tm tmux "$@"; }
Rof() { echo "$T/$1/home/work/runs/li2s_s0_kgy_run1"; }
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
wait_nosession() { local i; for i in $(seq 60); do tm "$1" has-session -t li2s_s0 2>/dev/null || return 0; sleep 1; done; return 1; }
all_dead() {  # all_dead <R> — 러너 · 조각 · pw.x PID 가 다 죽었나
  local f p
  for f in "$1/runner.pid" "$1"/uma_s*.pid "$1/qe.pid"; do
    [ -e "$f" ] || continue; p=$(cat "$f"); kill -0 "$p" 2>/dev/null && return 1
  done
  return 0
}
copy_run() {  # copy_run <from R> <to R> — 기록 · 고르기 · QE 출력만 (돌던 흔적 · 스냅숏 · 로그 · 끝 표시는 빼고)
  mkdir -p "$(dirname "$2")"
  cp -a "$1" "$2" || return 1
  rm -rf "$2/snap" "$2/snap.new" "$2/logs" "$2/.runner.lock" "$2/state.txt" "$2/END.txt" "$2/STOPPED.txt" "$2/verdict.txt" "$2/runner.log" \
         "$2/gpumem.csv" "$2/qe_role.txt" "$2/qe_ok.txt" "$2/software.json"
  rm -f "$2"/*.pid "$2"/*.rc
}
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
nosession() { ! tm "$1" has-session -t li2s_s0 2>/dev/null; }

echo "== 구조 — 노트에서 꺼낸 블록"
B1_FIRST=$(printf '%s\n' "$B1_0" | head -1); BC_FIRST=$(printf '%s\n' "$BC_0" | head -1)
case "$B1_FIRST" in 'set +H; echo "kgy — GPU run'*'CPU 는 검사만'*) say "s01 S0-1 첫 줄이 GPU run · CPU 검사 범위를 먼저 말한다" 0;; *) say "s01 S0-1 첫 줄" 1;; esac
case "$BC_FIRST" in *'검사용'*'run 아님'*) say "s02 회수 첫 줄이 '검사용 … run 아님' 을 먼저 말한다" 0;; *) say "s02 회수 첫 줄" 1;; esac
( cd "$PINDIR" && printf '%s\n' "$B1_0" | grep -aoE '"[0-9a-f]{64}  [^"]+"' | tr -d '"' | sed 's|\$M/|'"$M"'/|' | sha256sum -c --quiet - ) >/dev/null 2>&1
say "s03 S0-1 지문 열셋 = 핀 판 ${PIN:0:9} 의 파일 (노트 지문이 낡지 않았다)" $?
[ "$(printf '%s\n' "$B1_0" | grep -acE '"[0-9a-f]{64}  [^"]+"')" = 13 ]; say "s04 지문 줄이 열셋" $?
{ [ "$(printf '%s\n' "$B1_0" | grep -c "SEAL=$SEAL_REAL")" = 1 ] && [ "$(printf '%s\n' "$BC_0" | grep -c "SEAL=$SEAL_REAL")" = 1 ] \
  && [[ $FIXT_0 == *"--expect-seal $SEAL_REAL "* ]]; }; say "s05 S0-1 · 회수 · fix-tail 이 봉인 매니페스트의 봉인 해시를 쓴다" $?
P_LAST=$(printf '%s\n' "$BC_0" | tail -n 1)
[[ $P_LAST == *"git push origin HEAD:\$B || echo"* ]] && [ "$(printf '%s\n' "$BC_0" | grep -c 'git push')" = 1 ] \
  && [ "$(printf '%s\n' "$BP_0" | wc -l)" = 1 ] && [[ $BP_0 == *"git push origin HEAD:$BR" ]]
say "s06 푸시 (자격 증명) 는 마지막 줄 끝 — 뒤에 다른 줄이 없다 (회수 · 푸시만 다시)" $?
! grep -aqE '([0-9]{1,3}\.){3}[0-9]{1,3}|kgy@|root@|ssh [a-z]' "$DOC"; say "s07 노트에 주소 · 계정 · ssh 줄이 없다" $?
[ -n "$WATCH_CMD" ] && [ "$(printf '%s\n' "$BW_0" | wc -l)" = 1 ]; say "s08 'watch 한 줄' 이 한 줄 · watch -n 30 '…' 꼴" $?
{ ! printf '%s\n' "$B1_0" "$BC_0" | grep -aqE 'pgrep|pkill|while :|--loop'; }; say "s09 블록에 이름 검색 · 무한 루프 감시가 없다 (PID · watch)" $?

# ---------------------------------------------------------------- 빠른 음성 (러너 전)
if want n1a; then
  mk_home n1a "$T/base_good.git" fc && run n1a "$B1" FAKE_GPU_USED=12000
  neg "== ① GPU" "다른 잡이 이 GPU" && nosession n1a; say "n1a GPU 합계 12000 MiB → ① 에서 멈춤 (tmux 없음)" $?
fi
if want n1b; then
  mk_home n1b "$T/base_good.git" fc && run n1b "$B1" FAKE_GPU_USED=3000 FAKE_GPU_APPS="4242, 2048"
  neg "== ① GPU" "다른 잡이 이 GPU" && nosession n1b; say "n1b 2048 MiB 계산 프로세스 → ① 에서 멈춤" $?
fi
if want n2; then
  mk_home n2 "$T/base_tamper.git" fc && run n2 "$B1"
  neg "== ④ 지문" "FAILED" && nosession n2; say "n2 매니페스트가 바뀐 판 → ④ 지문에서 멈춤" $?
fi
if want n2b; then
  mk_home n2b "$T/base_tamper.git" fc && run n2b "$B1_TAMP"
  neg "== ⑤" "봉인 검증 실패" && nosession n2b; say "n2b 지문을 맞춰도 봉인 뒤 고친 매니페스트 → ⑤ 봉인 검증에서 멈춤" $?
fi
if want n3; then
  mk_home n3 "$T/base_good.git" fc219 && run n3 "$B1"
  neg "== ⑤" "fairchem-core 2\.19\.0 ≠ 봉인 2\.21\.0" && nosession n3; say "n3 fairchem 2.19.0 (봉인 2.21.0) → ⑤ 에서 멈춤" $?
fi
if want n6a; then
  mk_home n6a "$T/base_good.git" fc && run n6a "$B1" FAKE_LDD_NOCUDA=1
  R=$(Rof n6a); wait_done "$R" 60
  neg "== ⑦" "러너가 멈췄다" && grep -aq '^PHASE=CHECK' "$R/STOPPED.txt" && grep -aq 'CUDA 라이브러리가 링크돼 있지 않다' "$R/STOPPED.txt" \
    && [ ! -e "$R/run_meta.json" ] && all_dead "$R"
  say "n6a pw.x 에 CUDA 가 안 링크 (CPU 빌드) → 러너 CHECK 에서 멈춤 · UMA 안 돎" $?
fi

# ---------------------------------------------------------------- p1 양성 (S0-1 → END → 다시 붙이기 → 누출 음성 → 회수 · 푸시)
P1_OK=1
p1() {
  [ "${P1_DONE:-0}" = 1 ] && return "$P1_OK"
  P1_DONE=1
  local R W H b0 b1 t2
  mk_home p1 "$T/base_good.git" fc || return 1
  R=$(Rof p1); W=$(Wof p1); H=$T/p1/home
  run p1 "$B1"
  grep -aq '^== 끝' "$LAST_OUT" && ! grep -aq '⛔' "$LAST_OUT" && grep -aq '✓ 열셋' "$LAST_OUT" \
    && grep -aq "봉인 ${FAKE_SEAL:0:12}… 통과 · fairchem-core 2.21.0 · ase 3.29.0" "$LAST_OUT" \
    && grep -aq '묶음 다섯 — 이완 2201 배치' "$LAST_OUT" && grep -aq '^\[check\]' "$LAST_OUT" && grep -aqE '^  PHASE=(U|P|D|C|END)' "$LAST_OUT" \
    && [ -f "$W/.git" ] && grep -aqxF "$BW_0" "$LAST_OUT"
  say "p1a S0-1 블록 — 열셋 · 봉인 · 판 · 계획 2201 · 러너가 CHECK 를 지나 U 로 · 끝에 찍는 watch 줄 = 노트 'watch 한 줄'" $?
  # 도는 중 — 두 번 띄우기
  run p1 "$B1"
  neg "== ②" "tmux li2s_s0 가 이미 있다"; say "n8a 도는 중에 S0-1 을 또 붙이면 ② 에서 멈춤" $?
  ( cd "$H" && env -i HOME="$H" PATH="$T/bin:/usr/bin:/bin" LANG=C.UTF-8 PY="$H/apps/miniforge3/envs/uma/bin/python" \
      PWX="$H/apps/qe-7.4.1-gpu/bin/pw.x" SEAL="$FAKE_SEAL" bash "$W/tools/doping/run_li2s_stage0_kgy.sh" "$W" "$R" ) > "$T/p1/n8b.txt" 2>&1
  [ $? = 3 ] && grep -aq '이미 돈다' "$T/p1/n8b.txt"; say "n8b 같은 실행 폴더에 러너를 또 띄우면 잠금에서 거부 (rc 3)" $?
  wait_done "$R" 900; wait_nosession p1
  grep -aq '판정 S0-1 기준 채움' "$R/verdict.txt" && grep -aq 'S0-2 기준 채움 (scf 11/11' "$R/verdict.txt" && grep -aq 'G0 숫자 판정은 아직' "$R/verdict.txt" \
    && [ -e "$R/END.txt" ] && [ ! -e "$R/STOPPED.txt" ] && [ "$(find "$R/picks/qe" -name scf.out | wc -l)" = 11 ] \
    && [ "$(sort -u "$R/qe_ok.txt" | wc -l)" = 11 ] && [ -s "$R/collect/g0_forward_rows.json" ] && all_dead "$R" && nosession p1 \
    && [ -z "$(find "$R/picks/qe" -name '*.wfc*' -o -name 'wfc*.dat' | head -1)" ] && grep -aq '\[러너\] 끝' "$R/runner.log"
  P1_OK=$?
  say "p1b 러너 CHECK → U (2201 · 조각 2) → P → D (scf 11) → C → END · 판정 '기준 채움' 둘 · 파동함수 지움 · PID 다 죽음 · tmux 닫힘" $P1_OK
  [ "$P1_OK" = 0 ] || return 1
  ( cd "$H" && env -i HOME="$H" PATH="$T/bin:/usr/bin:/bin" LANG=C.UTF-8 LC_ALL=C.UTF-8 TMUX_TMPDIR="$T/p1/tm" sh -c "$WATCH_CMD" ) > "$T/p1/watch.txt" 2>&1
  grep -aq '══ Li₂S 0 단계 · kgy ·' "$T/p1/watch.txt" && grep -aq '^판정    S0-1 기준 채움' "$T/p1/watch.txt" && grep -aq '^        S0-2 기준 채움 (scf 11/11' "$T/p1/watch.txt" \
    && grep -aq '회수 블록을 붙인다' "$T/p1/watch.txt" && grep -aq '^QE      마지막 ' "$T/p1/watch.txt" && grep -aq '끝난 scf 실행 11 · 첫 ' "$T/p1/watch.txt" \
    && ! grep -aq '⚠ 경고' "$T/p1/watch.txt" && ! grep -aqF "$H" "$T/p1/watch.txt" && grep -aq '\[끝\]' "$T/p1/watch.txt"
  say "p1c watch 한 줄 (노트 그대로) — 머리 · 단계표 [끝] · 판정 · 경고 없음 · 홈 경로 없음" $?
  # 다시 붙이기 (끝난 뒤) — 전부 건너뛰고 같은 판정
  t2=$(sha256sum "$R/picks/qe/undoped/scf.out" "$R/collect/qe_collect.json" | sha256sum)
  run p1 "$B1"; wait_done "$R" 600; wait_nosession p1
  grep -aq '^== 끝' "$LAST_OUT" && [ -e "$R/END.txt" ] && [ -z "$(ls "$R"/logs/*.prev 2>/dev/null)" ] \
    && [ "$(sha256sum "$R/picks/qe/undoped/scf.out" "$R/collect/qe_collect.json" | sha256sum)" = "$t2" ] \
    && grep -aq '이미 끝 (건너뜀)' "$R/logs/phases.log" && grep -aq '앞 회수' "$R/logs/collect.log" && grep -aq '판정 S0-1 기준 채움' "$R/verdict.txt" \
    && [ "$(ls "$R"/logs/END_*.txt 2>/dev/null | wc -l)" = 1 ] && grep -aqx '\[0/2\] 맡은 배치 1101 · 이미 기록 1101 · 남은 0' "$R/logs/uma_s0.log"
  say "p1d 끝난 뒤 S0-1 을 다시 붙이면 — 기록 · 고르기 · scf 건너뜀 · 회수 같음 · 다시 END" $?
  # 누출 — 푸시 안 함 · 노트의 정리 줄 · 되돌림
  b0=$(tip "$T/p1/origin.git")
  leak() {  # leak <이름> <심기 python> <기대 무늬>
    local tag=$1 code=$2 pat=$3
    cp "$R/software.json" "$T/p1/sw.bak"; cp "$R/uma/enum.s0of2.jsonl" "$T/p1/e0.bak"
    "$PY_BIN" -c "$code" "$R" "$H" "$FHOST" || return 1
    run p1 "$BC"
    local r=1
    neg "== ④ 누출" "$pat" && [ "$(tip "$T/p1/origin.git")" = "$b0" ] && [ -d "$W/$O_REL" ] && r=0
    ( cd "$H" && env -i HOME="$H" PATH="$T/bin:/usr/bin:/bin" bash -c "$CLEAN" ) || r=1
    [ ! -e "$W/$O_REL" ] && git -C "$W" diff --cached --quiet || r=1
    cp "$T/p1/sw.bak" "$R/software.json"; cp "$T/p1/e0.bak" "$R/uma/enum.s0of2.jsonl"
    return $r
  }
  leak n7a 'import json,sys; p=sys.argv[1]+"/software.json"; d=json.load(open(p)); d["note"]=sys.argv[2]+"/x"; json.dump(d,open(p,"w"))' '올릴 파일에 홈 경로'
  say "n7a 회수: 올릴 파일에 홈 경로 → ④ 에서 멈춤 · 푸시 없음 · 노트의 정리 줄로 원상" $?
  leak n7b 'import json,sys; p=sys.argv[1]+"/uma/enum.s0of2.jsonl"; L=open(p).read().splitlines(); r=json.loads(L[0]); r["finished"]=sys.argv[2]+"/t"; L[0]=json.dumps(r); open(p,"w").write("\n".join(L)+"\n")' '압축 파일 안에 홈 경로'
  say "n7b 회수: 압축 파일 (enum_records.jsonl.gz) 안의 홈 경로 → ④ 에서 멈춤" $?
  leak n7c 'import json,sys; p=sys.argv[1]+"/software.json"; d=json.load(open(p)); d["host"]=sys.argv[3]; json.dump(d,open(p,"w"))' '기계 이름'
  say "n7c 회수: 올릴 파일에 기계 이름 → ④ 에서 멈춤" $?
  # 회수 — 남의 푸시가 끼어든 뒤 (받기 → 얹기) · 푸시가 실패하면 '푸시만 다시'
  bump() {  # 다른 세션이 같은 가지에 푸시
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
  local t; t=$(tip "$T/p1/origin.git")
  [ "$t" = "$(git -C "$W" rev-parse HEAD)" ] && git --git-dir="$T/p1/origin.git" cat-file -e "$t:$O_REL/SHA256SUMS" \
    && git --git-dir="$T/p1/origin.git" cat-file -e "$t:docs/bump/other1.txt" && git --git-dir="$T/p1/origin.git" cat-file -e "$t:docs/bump/other2.txt"
  say "p1f '푸시만 다시' — 남의 푸시 위로 다시 얹고 푸시 (원격 끝 = 회수 커밋)" $?
  local X=$T/p1/x; rm -rf "$X"; mkdir -p "$X"
  have_all() { local f; for f in "$@"; do [ -s "$X/$O_REL/$f" ] || return 1; done; }
  git --git-dir="$T/p1/origin.git" archive "$t" "$O_REL" | tar -xf - -C "$X" \
    && ( cd "$X/$O_REL" && sha256sum -c --quiet SHA256SUMS ) \
    && [ "$(find "$X/$O_REL/qe" -name scf.out | wc -l)" = 11 ] && [ "$(find "$X/$O_REL/qe" -name scf.in | wc -l)" = 11 ] \
    && [ "$(find "$X/$O_REL/picks/forward" -name '*.json' | wc -l)" = 11 ] \
    && have_all run_meta.json uma/enum_records.jsonl.gz uma/released_records.jsonl structures_all.extxyz.gz picks/picks.json picks/e2.json \
                collect/g0_forward_rows.json collect/qe_collect.json timings.json software.json export_state.json \
    && [ -n "$(ls "$X/$O_REL"/tool_snapshots/snap_*.sha256 2>/dev/null)" ] \
    && [ -z "$(find "$X/$O_REL" -iname '*.upf' -o -name 'tmp' -o -name '*.save' -o -name '*.wfc*' | head -1)" ] \
    && ! grep -raqF "$H" "$X/$O_REL" && ! { find "$X/$O_REL" -name '*.gz' -exec gzip -dc {} + | grep -aqF "$H"; } \
    && [ "$(gzip -dc "$X/$O_REL/uma/enum_records.jsonl.gz" | wc -l)" = 2201 ] \
    && git --git-dir="$T/p1/origin.git" log -1 --format=%B "$t" | grep -q '^Co-Authored-By: ' \
    && git --git-dir="$T/p1/origin.git" log -1 --format=%B "$t" | grep -q '^Claude-Session: '
  say "p1g 올라간 원자료 — 지문 맞음 · scf 11 · forward 11 · 기록 2201 · 판 · 도구 사본 지문 · PP · tmp · 파동함수 · 홈 경로 없음 · 꼬리 줄" $?
  return 0
}
NEED_P1="p1 n4 n5 n6b n9 n10"
for x in $NEED_P1; do want "$x" && { p1 || true; break; }; done

# ---------------------------------------------------------------- p1 실행 폴더를 복사한 음성 · 이어 돌기
from_p1() {  # from_p1 <case> — p1 의 실행 폴더를 이 홈으로 (돌던 흔적 빼고)
  mk_home "$1" "$T/base_good.git" fc || return 1
  copy_run "$(Rof p1)" "$(Rof "$1")"
}
if want n4 && [ "$P1_OK" = 0 ]; then
  from_p1 n4; R=$(Rof n4)
  rm -rf "$R/picks" "$R/collect" "$R/uma/released.jsonl" "$R/qe_wall.tsv"
  "$PY_BIN" - "$R/uma" <<'PY'
import glob, json, sys
for p in sorted(glob.glob(sys.argv[1] + '/enum.s*of2.jsonl')):
    L = open(p).read().splitlines()
    k = next((i for i, l in enumerate(L) if json.loads(l)['family'] == 'CuI'), None)
    if k is not None:
        del L[k]; open(p, 'w').write('\n'.join(L) + '\n'); break
PY
  run n4 "$B1" FAKE_UMA_DIVERGE=1; wait_done "$R" 600
  grep -aq '^PHASE=P' "$R/STOPPED.txt" && grep -aq '고르기 멈춤' "$R/STOPPED.txt" && [ ! -e "$R/picks" ] && [ ! -e "$R/picks.tmp" ] \
    && grep -aq 'S0-1 멈춤 (사용자 결정)' "$R/verdict.txt" && [ "$(cat "$R"/uma/enum.s*of2.jsonl | grep -c '"state": "failed"')" = 1 ] \
    && [ "$(cat "$R"/uma/enum.s*of2.jsonl | wc -l)" = 2201 ] && all_dead "$R"
  say "n4 이완 하나가 미수렴 (failed) → 고르기에서 멈춤 · picks · QE 입력 · scf 없음 · 판정 S0-1 멈춤" $?
fi
if want n5 && [ "$P1_OK" = 0 ]; then
  from_p1 n5; R=$(Rof n5)
  mapfile -t ROLES < "$R/picks/qe/roles.txt"
  rm -rf "$R/collect"
  for r in "${ROLES[@]:4}"; do rm -f "$R/picks/qe/$r/scf.out" "$R/picks/qe/$r/scf.err"; done
  run n5 "$B1" FAKE_PW_NOCONV="${ROLES[4]}"; wait_done "$R" 600
  r=0
  grep -aq '^PHASE=D' "$R/STOPPED.txt" && grep -aq "QE 5/11 ${ROLES[4]}" "$R/STOPPED.txt" && grep -aq 'S0-2 멈춤 (사용자 결정)' "$R/verdict.txt" \
    && grep -aq 'convergence NOT achieved' "$R/picks/qe/${ROLES[4]}/scf.out" && [ ! -e "$R/collect" ] && all_dead "$R" || r=1
  for x in "${ROLES[@]:5}"; do [ ! -e "$R/picks/qe/$x/scf.out" ] || r=1; done
  for x in "${ROLES[@]:0:4}"; do grep -aqx "$x" "$R/qe_ok.txt" || r=1; done
  say "n5 scf 미수렴 (5 번째 역할) → 그 역할에서 멈춤 · 뒤 여섯 안 돎 · 앞 넷은 건너뜀 (끝) · 판정 S0-2 멈춤" $r
fi
if want n6b && [ "$P1_OK" = 0 ]; then
  from_p1 n6b; R=$(Rof n6b)
  rm -rf "$R/collect"; find "$R/picks/qe" \( -name scf.out -o -name scf.err \) -delete
  run n6b "$B1" FAKE_PW_CPU=1; wait_done "$R" 300
  grep -aq '^PHASE=D' "$R/STOPPED.txt" && grep -aq 'GPU 줄 없이 돈다 (CPU 빌드) · 끊었다' "$R/STOPPED.txt" && all_dead "$R" \
    && [ "$(find "$R/picks/qe" -name scf.out | wc -l)" = 1 ]
  say "n6b pw.x 가 GPU 줄 없이 k 점 줄을 찍으면 → 끊고 멈춤 (도는 pw.x 도 죽음 · 다음 역할 안 돎)" $?
fi
if want n9 && [ "$P1_OK" = 0 ]; then
  from_p1 n9; R=$(Rof n9)
  "$PY_BIN" -c 'import sys; p=sys.argv[1]; b=open(p,"rb").read().rstrip(b"\n"); open(p,"wb").write(b[:len(b)-len(b.split(b"\n")[-1])//2])' "$R/uma/enum.s1of2.jsonl"
  run n9 "$B1"; wait_done "$R" 300
  r=0
  grep -aq '^PHASE=U' "$R/STOPPED.txt" && grep -aq '잘렸다' "$R/STOPPED.txt" && neg "== ⑦" "러너가 멈췄다" || r=1
  ( cd "$T/n9/home" && env -i HOME="$T/n9/home" PATH="$T/bin:/usr/bin:/bin" LANG=C.UTF-8 bash -c "$FIXT" ) > "$T/n9/fixtail.txt" 2>&1 || r=1
  [ -s "$R/uma/enum.s1of2.jsonl.torn" ] || r=1
  say "n9 잘린 마지막 줄 → U 에서 멈춤 · 노트의 fix-tail 줄이 꼬리를 .torn 으로" $r
  run n9 "$B1"; wait_done "$R" 600; wait_nosession n9
  [ -e "$R/END.txt" ] && grep -aq '판정 S0-1 기준 채움' "$R/verdict.txt" && grep -aq 'S0-2 기준 채움' "$R/verdict.txt" \
    && [ "$(cat "$R"/uma/enum.s*of2.jsonl | wc -l)" = 2201 ] && grep -aq '앞 회수' "$R/logs/collect.log"
  say "n9b 그 뒤 S0-1 을 다시 붙이면 — 빠진 배치 하나만 다시 이완 · 고르기 지문 확인 · scf 건너뜀 · END" $?
fi
if want n10 && [ "$P1_OK" = 0 ]; then
  from_p1 n10; R=$(Rof n10)
  rm -f "$R"/uma/enum.s*of2.jsonl
  run n10 "$B1" FAKE_UMA_SLOW=0.02
  for i in $(seq 120); do [ "$(cat "$R"/uma/enum.s*of2.jsonl 2>/dev/null | wc -l)" -ge 20 ] && break; sleep 1; done
  tm n10 kill-session -t li2s_s0
  wait_done "$R" 60
  grep -aq '^PHASE=U' "$R/STOPPED.txt" && grep -aq '러너가 신호로 끝났다 (HUP)' "$R/STOPPED.txt" && sleep 2 && all_dead "$R" \
    && [ "$(cat "$R"/uma/enum.s*of2.jsonl | wc -l)" -lt 2201 ]
  say "n10 도는 중 tmux 를 닫으면 (HUP) — 멈춤 기록 · 조각 PID 다 죽음 (남는 프로세스 없음)" $?
  run n10 "$B1"; wait_done "$R" 900; wait_nosession n10
  [ -e "$R/END.txt" ] && grep -aq '판정 S0-1 기준 채움' "$R/verdict.txt" && [ "$(cat "$R"/uma/enum.s*of2.jsonl | wc -l)" = 2201 ] && all_dead "$R"
  say "n10b 그 뒤 S0-1 을 다시 붙이면 남은 배치만 돌고 END" $?
fi

echo "합계: ${OK} 통과 · ${FAIL} 실패"
[ "$(sha256sum < "$REPO/$M/manifest.json" | cut -c1-64)" = "$MAN_REAL" ] && [ "$(sha256sum < "$REPO/$CARD" | cut -c1-64)" = "$CARD_REAL" ] \
  || { echo "⛔ 진짜 저장소의 매니페스트 · 카드가 바뀌었다"; exit 1; }
[ "$FAIL" = 0 ]
