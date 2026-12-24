#!/usr/bin/env bash
# =============================================================================
# test_stage0_s067_kgy_blocks.sh — Li₂S 양극 도핑 0 단계 · kgy S0-6 · S0-7 의 붙이는 줄 가짜 HOME 시험
#   줄 = kb/projects/li2s_stage0_s067_kgy_blocks_2026_12_23.md 의 시작 · watch · 올리기 · 잠깐 멈춤 (노트에서 그대로 꺼낸다) → 그 줄이 부르는 tools/doping/li2s_refs_kgy.sh
#   bash tools/doping/test_stage0_s067_kgy_blocks.sh            # 다 (묶음을 넷까지 같이 돌린다 · 몇 분)
#   ONLY="p n" (일부만) · KEEP=1 (임시 폴더 남김) · PY_TEST=<numpy·scipy·ase python> · GITBIN=<옛 git 의 bin 폴더> · PAR=<같이 돌릴 수>
#   MUT_FILE=<저장소 경로> MUT_OLD=<글> MUT_NEW=<글>            # 그 파일의 글 하나를 바꾼 판으로 (지킴 줄 깨기 — 해당 묶음이 빨강이어야 한다)
#   묶음: s (노트 · 지문) · p (시작 → 끝 → watch → 다시 시작 → 누출 → 푸시 실패 → 다시 → 이미 있음) · n (시작 거부) · l (부피 규칙 결정이 원장에 비준돼 있지 않음) ·
#         c (고르기에서 멈춘 폴더를 부피 규칙이 든 도구로 잇기 → 올리기) · g (GPU 바쁨 · 살아 있는 러너) · u (UMA 메모리) · v (UMA 조각 오류 · 고르기 멈춤) ·
#         r1 (UMA 도중 잠깐 멈춤) · r2 (vc-relax 도중 잠깐 멈춤) · r3 (러너가 죽음) · f (vc-relax 실패 → 누출 문 넷 → 멈춘 런 올리기) · t (UMA 시간 상한 → 다시 시작)
# 가짜: UMA (구동기의 _ToyRefs) · pw.x (구동기의 _fake_pw_main) · mpirun · ldd · nvidia-smi · hostname · fairchem · torch · huggingface_hub · 원격 저장소.
# 진짜: 구동기 둘 · 러너 · 감시 · li2s_refs_kgy.sh · tmux · flock · git (실제 커밋 · 푸시 — 가짜 원격으로).
# 바꾸는 것: 매니페스트 (가짜 체크포인트로 다시 봉인) · 원자료의 봉인 글 · 무도핑 UMA 값 (장난감에 맞춤) → 지문 · 계획 해시 · 스크립트 지문 ·
#            결정 원장의 부피 규칙 항목 (비준된 꼴로 — 진짜 원장에서 그 항목이 지금 어떤 상태인지에 기대지 않는다).
# ⛔ 못 하는 것: 진짜 UMA · QE 의 시간 · 메모리 · 수렴 · kgy 의 GPU 조회 글 · 자격 증명을 묻는 화면은 못 본다. 진짜 저장소 · 원격에는 안 쓴다.
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=kb/projects/li2s_stage0_s067_kgy_blocks_2026_12_23.md; BR=claude/friendly-meitner-lldvar; SCR=tools/doping/li2s_refs_kgy.sh; DRV=tools/doping/li2s_stage0_refs.py
IN=db/inputs/li2s_cathode_doping_stage0_2026_12_08; CARD=db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json
OUT=db/raw/li2s_cathode_doping_stage0_2026_12_24/kgy_s07; FHOST=kgy-fake-host
OLD=db/raw/li2s_cathode_doping_stage0_2026_12_23/kgy_s067; RULE=D-2026-12-24-li2s-stage0-volume-guard; LEDGER=db/governance/decisions.json
K=db/raw/li2s_cathode_doping_stage0_2026_12; RAWS="${K}_15/gabia ${K}_16/kgy_s0 ${K}_17/kgy_s04 ${K}_17/kgy_s05"; LI2S=db/inputs/li2s_neb_cellconv_2026_10_09/relaxed/li2s_mp-1153
export OPENBLAS_NUM_THREADS=1 PYTHONUTF8=1 LC_ALL=C.UTF-8
# S0-6 · S0-7 은 2026-12-24 에 끝났다. 그 뒤에 바뀐 도구로 스크립트의 지문을 다시 내지 않으므로, 지금 도구가 지문과 다르면 그 블록의 판을 풀어 거기서 돌린다.
PIN=${S067_PIN:-ad4bf4feba28605a83bbee57d3a9f7ee891c0676}
if ! ( cd "$REPO" && sed -n 's/^  "\([0-9a-f]\{64\}  [^"]*\)"$/\1/p' "$SCR" | sed "s|\$IN|$IN|" | sha256sum -c --quiet - ) > /dev/null 2>&1; then
  X=$(mktemp -d "${TMPDIR:-/tmp}/s067pin.XXXXXX"); trap 'rm -rf "${X:?}"' EXIT
  git -C "$REPO" archive "$PIN" -- tools/doping tools/sei tools/cascade tools/lib "$IN" $RAWS "$LI2S" "$CARD" "$LEDGER" "$OLD" "$DOC" .gitignore | tar -xf - -C "$X" \
    && git -C "$X" init -q || { echo "⛔ 그 블록의 판 ${PIN:0:9} 을 못 풀었다 (얕은 복제?) — S067_PIN"; exit 2; }
  echo "  (도구가 S0-6 · S0-7 뒤에 바뀌었다 — 그 블록의 판 ${PIN:0:9} 에서 돌린다)"
  bash "$X/tools/doping/test_stage0_s067_kgy_blocks.sh"; exit $?
fi
PY_BIN=${PY_TEST:-$(command -v python3)}
"$PY_BIN" -c "import numpy, scipy, ase" 2>/dev/null || { echo "⛔ numpy · scipy · ase 가 있는 python 을 못 찾았다 (PY_TEST=)"; exit 2; }
for c in tmux flock git timeout sha256sum gzip setsid; do command -v $c >/dev/null 2>&1 || { echo "⛔ $c 가 없다"; exit 2; }; done
fence() { awk -v h="$1" 'index($0, h) == 1 {f = 1; next} f && /^## / {exit} f && /^```bash$/ {b = 1; next} b && /^```$/ {exit} b' "$REPO/$DOC"; }
START0=$(fence '## 시작'); WATCH0=$(fence '## watch 한 줄'); UP0=$(fence '## 올리기'); PAUSE0=$(fence '## 잠깐 멈춤')
SCR_REAL=$(sha256sum < "$REPO/$SCR" | cut -c1-64)
T=$(mktemp -d "${TMPDIR:-/tmp}/s067.XXXXXX")
endhome() {  # endhome <홈 폴더> — 그 홈의 tmux 서버와 러너만 끝낸다
  local f p; TMUX_TMPDIR=$1/tm tmux kill-server >/dev/null 2>&1
  for f in "$1"/home/work/runs/*/*.pid; do [ -e "$f" ] && p=$(cat "$f" 2>/dev/null) && [ -n "$p" ] && grep -qaF "$T" "/proc/$p/cmdline" 2>/dev/null && kill "$p" 2>/dev/null; done
}
gone() {  # gone <case …> — 다 본 홈은 바로 지운다 (다 남겨 두면 1 GB 가 넘는다 · KEEP=1 이면 남긴다)
  [ "${KEEP:-0}" = 1 ] && return 0; local c; for c in "$@"; do [ -d "$T/$c/tm" ] && { endhome "$T/$c"; rm -rf "${T:?}/$c"; }; done; return 0
}
cleanup() {
  local d; for d in "$T"/*/tm; do [ -d "$d" ] && endhome "${d%/tm}"; done
  if [ "${KEEP:-0}" = 1 ]; then echo "  (임시 폴더 남김: $T)"; else rm -rf "${T:?}"; fi
}
trap cleanup EXIT

# ---------------------------------------------------------------- 대역
mkdir -p "$T/bin" "$T/tmp" "$T/fix" "$T/res" "$T/stub/fairchem/core" "$T/stub/fairchem_core-2.21.0.dist-info" "$T/stub/ase-3.29.0.dist-info" "$T/stub/huggingface_hub" "$T/stub/torch" "$T/mpi/lib" "$T/mpi/bin" "$T/cuda/lib"
printf 'Metadata-Version: 2.1\nName: fairchem-core\nVersion: 2.21.0\n' > "$T/stub/fairchem_core-2.21.0.dist-info/METADATA"
printf 'Metadata-Version: 2.1\nName: ase\nVersion: 3.29.0\n' > "$T/stub/ase-3.29.0.dist-info/METADATA"
: > "$T/stub/fairchem/__init__.py"; : > "$T/mpi/lib/libmpi.so.40"; : > "$T/cuda/lib/libcufft.so.11"
cat > "$T/stub/torch/__init__.py" <<'EOF'
class cuda:
    is_available = staticmethod(lambda: True)
    empty_cache = staticmethod(lambda: None)
    OutOfMemoryError = type('OutOfMemoryError', (RuntimeError,), {})
EOF
cat > "$T/stub/huggingface_hub/__init__.py" <<'EOF'
import glob, os
def hf_hub_download(repo_id, filename, subfolder=None, repo_type=None, revision=None, cache_dir=None, **kw):
    if os.environ.get("HF_HUB_OFFLINE") != "1":
        raise RuntimeError("fake hub: HF_HUB_OFFLINE=1 이 아니다")
    p = os.path.join(sorted(glob.glob(os.path.join(cache_dir, "models--" + repo_id.replace("/", "--"), "snapshots", "*")))[0], subfolder or "", filename)
    open(p, "rb").close()
    return p
EOF
cat > "$T/stub/fairchem/core/__init__.py" <<'EOF'
"""가짜 fairchem — 진짜처럼 hf_hub_download 로 체크포인트를 열고 구동기의 장난감 (__main__._ToyRefs) 을 준다.
FAKE_UMA_BAD · FAKE_UMA_OOM (늘 메모리 부족) · FAKE_UMA_OOM2 (조각 둘일 때만) · FAKE_UMA_ERR (메모리가 아닌 오류) = 상 이름 쉼표 · FAKE_UMA_SLOW = 부를 때마다 쉬는 초."""
import os, sys
from huggingface_hub import hf_hub_download
class pretrained_mlip:
    @staticmethod
    def get_predict_unit(name, inference_settings="default", overrides=None, device=None, cache_dir=os.path.join(os.path.expanduser("~"), ".cache", "fairchem")):
        assert name == "uma-s-1p1" and device == "cuda", (name, device)
        open(hf_hub_download(repo_id="facebook/UMA", filename="uma-s-1p1.pt", subfolder="checkpoints", cache_dir=cache_dir), "rb").read(16)
        return "unit"
def FAIRChemCalculator(predictor, task_name=None, **kw):
    assert task_name == "omat" and predictor == "unit"
    e = lambda k: [x for x in os.environ.get(k, "").split(",") if x]
    two = any(a.endswith("/2") for a in sys.argv)
    m = sys.modules["__main__"]
    toy = getattr(m, "_ToyRefs", None)
    if toy is None:
        raise RuntimeError("가짜 fairchem: 구동기 밖에서는 못 쓴다")
    class Toy(toy):
        def calculate(self, atoms=None, *a, **k):
            if atoms is not None and atoms.info.get("material_id") in e("FAKE_UMA_ERR"):
                raise RuntimeError("가짜 UMA 오류 (메모리 아님)")
            super().calculate(atoms, *a, **k)
    return Toy(bad=e("FAKE_UMA_BAD"), oom=e("FAKE_UMA_OOM") + (e("FAKE_UMA_OOM2") if two else []), slow=float(os.environ.get("FAKE_UMA_SLOW", "0")))
EOF
cat > "$T/bin/nvidia-smi" <<'EOF'
#!/usr/bin/env bash
u=${FAKE_GPU_USED:-3803}; [ -n "${FAKE_GPU_FILE:-}" ] && [ -e "$FAKE_GPU_FILE" ] && u=$(cat "$FAKE_GPU_FILE")
case "$*" in *memory.used,memory.total*) echo "$u, 24576";; *memory.used,utilization.gpu*) echo "$u, 12";; *query-gpu=memory.used*) echo "$u";;
  *query-compute-apps*) echo "Process-level GPU information is restricted."; exit 1;; *) echo fake;; esac
EOF
cat > "$T/bin/ldd" <<EOF
#!/usr/bin/env bash
printf '\tlibmpi.so.40 => $T/mpi/lib/libmpi.so.40 (0x1)\n\tlibcufft.so.11 => $T/cuda/lib/libcufft.so.11 (0x2)\n'
EOF
cat > "$T/mpi/bin/mpirun" <<'EOF'
#!/usr/bin/env bash
a=("$@"); i=0; while [ $i -lt ${#a[@]} ]; do case "${a[$i]}" in --oversubscribe) i=$((i + 1));; -np) i=$((i + 2));; *) break;; esac; done; exec "${a[@]:$i}"
EOF
printf '#!/usr/bin/env bash\ncase "${1:-}" in -I) echo "192.0.2.40 ";; *) echo %s;; esac\n' "$FHOST" > "$T/bin/hostname"
printf '#!/usr/bin/env bash\n[ -n "${FAKE_TAR_SLEEP:-}" ] && sleep "$FAKE_TAR_SLEEP"\nexec %s "$@"\n' "$(command -v tar)" > "$T/bin/tar"      # 떠 가기가 느린 기계 (앞 런의 표시가 그동안 남아 있다)
chmod +x "$T/bin/"* "$T/mpi/bin/mpirun"
[ -n "${GITBIN:-}" ] && ln -s "$GITBIN/git" "$T/bin/git"

# ---------------------------------------------------------------- 씨앗 (작업 폴더 파일 → 가짜 체크포인트로 다시 봉인 → 원자료 · 지문 · 계획 · 스크립트 지문)
SEED=$T/seed; mkdir -p "$SEED"
( cd "$REPO" && { git ls-files -co --exclude-standard -- tools/doping tools/sei tools/cascade tools/lib "$IN" $RAWS "$LI2S"; printf '%s\n' "$CARD" .gitignore; } \
  | grep -v '/_mut[0-9]*_' | sort -u | tar -cf - -T - ) | tar -xf - -C "$SEED" || { echo "⛔ 씨앗 만들기 실패"; exit 2; }
led() {  # led <나갈 파일> [부피 규칙 항목 글] — 진짜 원장에서 그 항목만 이 글로 바꾼 (글이 없으면 뺀) 원장
  "$PY_BIN" -c 'import json, sys; d = json.load(open(sys.argv[1], encoding="utf-8")); d["decisions"] = [x for x in d["decisions"] if x.get("id") != sys.argv[3]] + [dict(json.loads(t), id=sys.argv[3]) for t in sys.argv[4:]]; json.dump(d, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)' "$REPO/$LEDGER" "$1" "$RULE" "${@:2}"
}
mkdir -p "$SEED/db/governance" && led "$SEED/$LEDGER" '{"decision_state": "active", "status": "active", "ratification": {"state": "ratified"}}' || { echo "⛔ 시험 원장 실패"; exit 2; }
printf 'fake uma-s-1p1 checkpoint (S0-6/S0-7 block test)\n' > "$T/fix/uma.pt"
if [ -n "${MUT_FILE:-}" ]; then
  MUT_OLD=$MUT_OLD MUT_NEW=$MUT_NEW "$PY_BIN" -c 'import os, sys; p = sys.argv[1]; s = open(p, encoding="utf-8").read(); o = os.environ["MUT_OLD"]
assert s.count(o) == 1, ("깰 글 수", s.count(o)); open(p, "w", encoding="utf-8").write(s.replace(o, os.environ["MUT_NEW"]))' "$SEED/$MUT_FILE" || { echo "⛔ 깨기 적용 실패"; exit 2; }
fi
GEN=$("$PY_BIN" -B - "$SEED" "$IN" "$T/fix/uma.pt" "$SCR" "$RAWS" <<'PY'
import hashlib, json, os, re, subprocess, sys
seed, IN, ck, scr, raws = sys.argv[1:6]
sys.path.insert(0, seed + '/tools/doping')
import li2s_screen as S
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
p = f'{seed}/{IN}/manifest.json'
m = json.load(open(p, encoding='utf-8'))
old = m['seal']['sha256']
m['software']['uma_checkpoint']['sha256'] = sha(ck)
new = S.manifest_hash(m)
m['seal'] = {'sha256': new, 'sealed_at': m['seal']['sealed_at']}
open(p, 'w', encoding='utf-8').write(json.dumps(m, ensure_ascii=False, indent=1) + '\n')
drv = f'{seed}/tools/doping/li2s_stage0_refs.py'
code = open(drv, encoding='utf-8').read()
for r in raws.split():
    root = f'{seed}/{r}'
    sums = f'{root}/SHA256SUMS'
    was, lines = sha(sums), []
    for ln in open(sums, encoding='utf-8').read().splitlines():
        h, rel = ln.split('  ', 1)
        q = os.path.join(root, rel)
        b = open(q, 'rb').read()
        c = b.replace(old.encode(), new.encode())
        if rel.lstrip('./') == 'picks/forward/undoped.json':
            d = json.loads(c)
            d['uma']['energy']['value'] = 27 * -12.0        # 장난감 Li2S 의 화학식당 값
            c = json.dumps(d, ensure_ascii=False).encode()
        if c != b:
            open(q, 'wb').write(c)
            h = hashlib.sha256(c).hexdigest()
        lines.append(f'{h}  {rel}')
    open(sums, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    assert code.count(was) == 1, (r, code.count(was))
    code = code.replace(was, sha(sums))
open(drv, 'w', encoding='utf-8').write(code)
q = subprocess.run([sys.executable, '-B', drv, 'dft-plan', '--expect-seal', new], capture_output=True, text=True)
plan = re.search(r'PLAN_SHA=([0-9a-f]{64})', q.stdout)
if not plan:
    sys.exit('계획을 못 냈다: ' + (q.stdout + q.stderr)[-600:])
s = open(f'{seed}/{scr}', encoding='utf-8').read()
s = re.sub(r'SEAL=[0-9a-f]{64}; PLAN=[0-9a-f]{64}', f'SEAL={new}; PLAN={plan.group(1)}', s)
s = re.sub(r'^  "[0-9a-f]{64}  ([^"]+)"$', lambda x: f'  "{sha(seed + "/" + x.group(1).replace("$IN", IN))}  {x.group(1)}"', s, flags=re.M)
open(f'{seed}/{scr}', 'w', encoding='utf-8').write(s)
print(sha(f'{seed}/{scr}'), new, plan.group(1))
PY
) || { echo "⛔ 시험 씨앗 다시 봉인 실패"; exit 2; }
read -r SCR_FAKE FSEAL FPLAN <<<"$GEN"
printf 'import sys\nsys.path.insert(0, %s)\nimport li2s_stage0_refs as R\nsys.exit(R._fake_pw_main(sys.argv[1:]))\n' "'$SEED/tools/doping'" > "$T/fix/pw.py"
printf '#!/usr/bin/env bash\n[ "${OMP_NUM_THREADS:-}" = 1 ] || { echo "libgomp: TODO"; exit 1; }\nexec %s -B %s "$@"\n' "$PY_BIN" "$T/fix/pw.py" > "$T/fix/pw.x"; chmod +x "$T/fix/pw.x"
gitq() { git -c user.name=t -c user.email=t@t -c commit.gpgsign=false -c init.defaultBranch=x "$@"; }
base() {  # base <이름> [씨앗에서 돌릴 글] — 바꾼 씨앗을 커밋해 bare 로
  local S=$SEED; if [ -n "${2:-}" ]; then S=$T/seed_$1; cp -a "$SEED" "$S"; ( cd "$S" && eval "$2" ); fi
  find "$S" -name __pycache__ -type d -prune -exec rm -rf {} +
  gitq -C "$S" init -q . && gitq -C "$S" checkout -q -b "$BR" && gitq -C "$S" add -A && gitq -C "$S" commit -q -m "base $1" && gitq clone -q --bare "$S" "$T/base_$1.git"; local rc=$?
  if [ "$S" = "$SEED" ]; then rm -rf "${S:?}/.git"; else rm -rf "${S:?}"; fi; return $rc      # 바꾼 씨앗은 bare 로 만든 뒤 지운다 (디스크)
}
putf() {  # putf <case> <저장소 경로> < 글 — 그 홈의 원격에 파일 하나만 바꾼 커밋을 얹는다 (작업 폴더 없이)
  local g=(env GIT_INDEX_FILE="$T/$1/put.idx" git -c user.name=t -c user.email=t@t -c commit.gpgsign=false --git-dir="$T/$1/origin.git") b t c
  b=$("${g[@]}" hash-object -w --stdin) && "${g[@]}" read-tree "$BR" && "${g[@]}" update-index --add --cacheinfo "100644,$b,$2" && t=$("${g[@]}" write-tree) \
    && c=$(echo put | "${g[@]}" commit-tree "$t" -p "$BR") && "${g[@]}" update-ref "refs/heads/$BR" "$c"
}
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null; unset GIT_CONFIG_COUNT
base good || { echo "⛔ 시험 원격 만들기 실패"; exit 2; }
START=${START0//$SCR_REAL/$SCR_FAKE}; UP=${UP0//$SCR_REAL/$SCR_FAKE}; WATCH=$(printf '%s\n' "$WATCH0" | sed -n "s/^watch -n 30 '\(.*\)'\$/\1/p")

# ---------------------------------------------------------------- 홈 · 줄 돌리기
home() {  # home <case> <원격 bare>
  local C=$T/$1 H=$T/$1/home; mkdir -p "$C/tm" "$H/work/runs" "$H/apps/qe-7.4.1-gpu/bin" "$H/apps/miniforge3/envs/uma/bin" "$H/.cache/fairchem/models--facebook--UMA/snapshots/be28/checkpoints"; chmod 700 "$C/tm"
  gitq clone -q --bare --shared "$2" "$C/origin.git" && gitq clone -q --shared --no-checkout "$C/origin.git" "$H/Yonghoon-DEM-DFT" \
    && gitq -C "$H/Yonghoon-DEM-DFT" worktree add -q --detach "$H/lldvar" HEAD > /dev/null 2>&1 || return 9      # kgy 꼴 — ~/lldvar 는 딸린 worktree
  printf '#!/usr/bin/env bash\nexport PYTHONPATH=%s PYTHONDONTWRITEBYTECODE=1\nexec %s "$@"\n' "$T/stub" "$PY_BIN" > "$H/apps/miniforge3/envs/uma/bin/python"; chmod +x "$H/apps/miniforge3/envs/uma/bin/python"
  cp "$T/fix/pw.x" "$H/apps/qe-7.4.1-gpu/bin/"; cp "$T/fix/uma.pt" "$H/.cache/fairchem/models--facebook--UMA/snapshots/be28/checkpoints/uma-s-1p1.pt"
  printf '[user]\n\tname = kgy test\n\temail = k@t\n[commit]\n\tgpgsign = false\n' > "$H/.gitconfig"
}
run() {  # run <case> <줄> [ENV=값 …] — 노트 글자 그대로 · 가짜 홈에서 (env -i) · 러너 환경은 tmux 가 물려받는다
  local C=$T/$1 b=$2 n; shift 2; n=$(find "$C" -maxdepth 1 -name 'out*.txt' | wc -l); LAST=$C/out$((n + 1)).txt
  ( cd "$C/home" && env -i HOME="$C/home" PATH="$T/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 LC_ALL=C.UTF-8 GIT_CONFIG_NOSYSTEM=1 TMPDIR="$T/tmp" TMUX_TMPDIR="$C/tm" OPENBLAS_NUM_THREADS=1 \
      GPU_POLL=1 GPU_WAIT_MAX="${GPUW:-5}" QE_POLL=1 EXIT_WAIT=20 SIG_WAIT=15 GPU_UTIL_GAP=0 GPU_SAMPLE_EVERY=1 FAKE_QE_DT=0.05 FAKE_QE_LOG="$C/qe.log" "$@" bash -c "$b" ) > "$LAST" 2>&1
}
Rof() { echo "$T/$1/home/work/runs/li2s_s06_kgy_run1"; }
Wof() { echo "$T/$1/home/work/wt_li2s_s0"; }
tip() { git --git-dir="$T/$1/origin.git" rev-parse "refs/heads/$BR"; }
done_() {  # done_ <case> <초> — END · STOPPED · PAUSED 가 생기고 러너가 끝날 때까지
  local R i p; R=$(Rof "$1"); for i in $(seq "$2"); do
    if [ -e "$R/END.txt" ] || [ -e "$R/STOPPED.txt" ] || [ -e "$R/PAUSED.txt" ]; then p=$(cat "$R/runner.pid" 2>/dev/null); kill -0 "$p" 2>/dev/null || return 0; fi; sleep 1; done; return 1; }
nots() { ! TMUX_TMPDIR=$T/$1/tm tmux has-session -t "=${2:-li2s_s06}" 2>/dev/null; }
say() { if [ "$2" = 0 ]; then echo "  ✓ $1"; else echo "  ✗ $1"; [ -n "${LAST:-}" ] && tail -n 7 "$LAST" | sed 's/^/      | /'; fi; }
recs() { cat "$(Rof "$1")"/uma/*.jsonl 2>/dev/null | grep -c '"task": "'; }
watch_() { ( cd "$T/$1/home" && env -i HOME="$T/$1/home" PATH="$T/bin:/usr/bin:/bin" LC_ALL=C.UTF-8 TMUX_TMPDIR="$T/$1/tm" COLS=400 sh -c "$WATCH" 2>&1 ); }

g_s() {
  [ "$(printf '%s\n' "$START0" | wc -l)" = 1 ] && [ "$(printf '%s\n' "$UP0" | wc -l)" = 1 ] && [[ $START0 == 'set +H; '*"$SCR_REAL"*' start || echo '* ]] && [[ $UP0 == 'set +H; '*"$SCR_REAL"*' upload || echo '* ]]
  say "s1 시작 · 올리기가 한 줄씩이고 지금 스크립트의 지문을 확인한다" $?
  ( cd "$REPO" && sed -n 's/^  "\([0-9a-f]\{64\}  [^"]*\)"$/\1/p' "$SCR" | sed "s|\$IN|$IN|" > "$T/tmp/pins" && [ "$(wc -l < "$T/tmp/pins")" = 15 ] && sha256sum -c --quiet "$T/tmp/pins" ) > /dev/null 2>&1; say "s2 스크립트의 지문 열다섯 = 지금 파일" $?
  local d; d=$(cat "$REPO/$DOC" "$REPO/$SCR"); ! grep -qE '(^|[^V0-9.])([0-9]{1,3}\.){3}[0-9]{1,3}([^0-9.]|$)|kgy@|root@|ssh [a-z]|@(START|UPLOAD|DRV|RUN|WATCH|DE)@' <<<"$d"; say "s3 노트 · 스크립트에 주소 · 계정 · 자리표시가 없다" $?
  [[ $WATCH == *'/wt_li2s_s0/tools/doping/watch_li2s_stage0.sh $HOME/work/runs/li2s_s06_kgy_run1' ]] && [[ $PAUSE0 == 'touch $HOME/work/runs/li2s_s06_kgy_run1/PAUSE_NOW && echo '* ]]; say "s4 watch 는 watch -n 30 꼴 · 잠깐 멈춤은 그 실행 폴더에만" $?
  OPENBLAS_NUM_THREADS=1 "$PY_BIN" -B "$REPO/$DRV" dft-plan --expect-seal "$(sed -n 's/^SEAL=\([0-9a-f]*\);.*/\1/p' "$REPO/$SCR")" --expect-plan "$(sed -n 's/^SEAL=.*PLAN=\([0-9a-f]*\)$/\1/p' "$REPO/$SCR")" > "$T/tmp/realplan" 2>&1; say "s5 진짜 원자료로 낸 계획 해시 = 스크립트가 박은 해시" $?
  [ "$(sed -n 's/^\(OUT\|OLD\|RULE\)=\([^ ]*\).*/\2/p' "$REPO/$SCR" | tr '\n' ' ')" = "$OLD $OUT $RULE " ] && grep -qF "VOL_GUARD = {'decision': '$RULE', 'limits': (1 / 1.5, 1.5)}" "$REPO/$DRV" && grep -qF "$OUT" "$REPO/$DOC" && grep -qF "$RULE" "$REPO/$DOC"; say "s6 스크립트 · 구동기 · 노트가 같은 결정 id 와 새 올릴 자리를 말한다" $?
}
g_p() {
  home p "$T/base_good.git" || { say "p0 홈" 1; return; }; local R W H t b X; R=$(Rof p); W=$(Wof p); H=$T/p/home
  run p "$START"; grep -q '^✅ 시작했다' "$LAST" && grep -q '지문 15 개 맞음' "$LAST" && grep -q 'S0-6 UMA 155 과제' "$LAST" && [[ "$(head -1 "$LAST")" == "kgy — GPU run"* ]]; say "p1 시작 줄 — 첫 줄이 GPU run · 지문 · 계획 → 러너 시작" $?
  done_ p 400; [ -e "$R/END.txt" ] && [ "$(recs p)" = 155 ] && grep -q '^판정 S0-6 · S0-7 기준 채움 (UMA 155/155 · 미수렴 상 0 · vc-relax ok 4/4)' "$R/verdict.txt" && [ "$(sort -u "$T/p/qe.log" | wc -l)" = 4 ] && nots p; say "p2 UMA 155 → 이긴 상 넷 → vc-relax 넷 ok → 끝 · 판정 줄" $?
  grep -q '"checkpoint_matches_sealed_path"' "$R/software.json" && grep -q 'UMA 올림' "$R/logs/check.log" && [ "$(cat "$R/cap.txt")" = CAP_GPUH=10 ] && [ "$(grep -c '표본 3 개' "$R/gpu_gate.txt")" -ge 6 ]; say "p3 UMA 가중치 해시 확인 · 상한 10 GPU-h · GPU 문은 단계 · 잡마다" $?
  X=$(watch_ p); grep -qF '단계표  CHECK [끝] · UMA [끝] · 고르기 [끝] · 잡 [끝] · 회수 [끝]' <<<"$X" && grep -qF '이긴 분해 Se — ' <<<"$X" && grep -qF '판정    S0-6 · S0-7 기준 채움' <<<"$X" && ! grep -qF "$H" <<<"$X"; say "p4 watch 줄 — 단계표 · 이긴 분해 · 판정 · 홈 경로 없음" $?
  run p "$START"; done_ p 200; [ -e "$R/END.txt" ] && ls "$R"/logs/END_*.txt > /dev/null 2>&1 && [ "$(recs p)" = 155 ] && [ "$(wc -l < "$T/p/qe.log")" = 4 ]; say "p5 끝난 런에 시작 줄을 다시 → 아무것도 다시 안 돌고 끝" $?
  b=$(tip p); X=$(cat "$R/runner.pid"); bash -c 'exec -a run_li2s_stage0_kgy sleep 60' & local fp=$!; sleep 0.3; echo "$fp" > "$R/runner.pid"; run p "$UP"; kill "$fp" 2>/dev/null; echo "$X" > "$R/runner.pid"; grep -q '⛔ 러너가 아직 산다' "$LAST" && [ "$(tip p)" = "$b" ]; say "p5b 올리기 — 러너가 아직 살아 있으면 멈춘다" $?
  cp "$R/software.json" "$T/p/sw"; sed -i "s|{|{\"note\": \"$H/x\", |;:a;n;ba" "$R/software.json"; b=$(tip p); run p "$UP"; grep -q '⛔ 올릴 파일에 홈 경로' "$LAST" && [ "$(tip p)" = "$b" ]; say "p6 올리기 — 홈 경로가 섞이면 멈춘다 · 푸시 없음" $?
  cp "$T/p/sw" "$R/software.json"; git -C "$H/Yonghoon-DEM-DFT" config remote.origin.pushurl "$T/p/nowhere.git"
  run p "$UP"; grep -q '⛔ 푸시가 안 됐다' "$LAST" && grep -q '만들다 만 묶음을 옆으로' "$LAST" && [ "$(tip p)" = "$b" ] && git -C "$W" cat-file -e "HEAD:$OUT/SHA256SUMS"; say "p7 다시 → 만들다 만 묶음은 옆으로 · 커밋까지 되고 푸시만 실패 (가짜) " $?
  git -C "$H/Yonghoon-DEM-DFT" config --unset remote.origin.pushurl
  X=$T/p/other; gitq clone -q --shared "$T/p/origin.git" "$X" && gitq -C "$X" checkout -q "$BR" && echo x > "$X/other.txt" && gitq -C "$X" add other.txt && gitq -C "$X" commit -q -m other && gitq -C "$X" push -q origin "HEAD:$BR"; b=$(tip p)
  run p "$UP"; t=$(tip p); grep -q '푸시만 다시 한다' "$LAST" && grep -q '^✅ 올렸다 — ' "$LAST" && git --git-dir="$T/p/origin.git" merge-base --is-ancestor "$b" "$t" && [ "$(git --git-dir="$T/p/origin.git" rev-list --count "$b..$t")" = 1 ]; say "p8 같은 줄을 다시 → 그 사이 남의 커밋 위로 얹어 푸시만" $?
  mkdir -p "$T/p/x"; git --git-dir="$T/p/origin.git" archive "$t" "$OUT" | tar -xf - -C "$T/p/x"; X=$T/p/x/$OUT
  ( cd "$X" && sha256sum -c --quiet SHA256SUMS ) && [ -s "$X/pick.json" ] && [ -s "$X/refs_collect/refs_dft.json" ] && [ "$(ls "$X"/jobs/*/vcrelax.out.gz | wc -l)" = 4 ] && [ "$(cat "$X"/uma/*.jsonl | wc -l)" = 155 ] && ! grep -rqaF -e "$H" -e "$FHOST" "$X" \
    && ! { find "$X" -name '*.gz' -exec gzip -dc {} + | grep -qaF -e "$H" -e "$FHOST"; } && git --git-dir="$T/p/origin.git" log -1 --format=%B "$t" | grep -q '^Claude-Session: '; say "p9 올라간 묶음 — 지문 · UMA 155 줄 · 고르기 · 출력 넷 · 홈 경로와 기계 이름 없음 · 꼬리 줄" $?
  run p "$UP"; grep -q '^✅ 이미 올라가 있다' "$LAST" && [ "$(tip p)" = "$t" ]; say "p10 올린 뒤 다시 → 이미 올라가 있다" $?
  # 회수 묶음으로 저장소에서 G0 를 낼 수 있나 (장난감 값 — 숫자는 뜻 없음 · 여섯 항목이 다 계산되는지만)
  "$PY_BIN" -B "$SEED/$DRV" g0 --expect-seal "$FSEAL" --raw "$X" > "$T/p/g0.txt" 2>&1; [ "$(grep -cE '^  G0 .*: (통과|불통과)$' "$T/p/g0.txt")" = 6 ]; say "p11 올린 묶음으로 g0 — 여섯 항목이 다 계산된다" $?
}
g_n() {
  base scr "echo '# x' >> $SCR" && home n1 "$T/base_scr.git" && run n1 "$START"; grep -q 'did NOT match' "$LAST" && grep -q '⛔ 여기까지 화면을' "$LAST" && ! grep -q '^kgy — ' "$LAST" && nots n1; say "n1 스크립트 지문이 다르면 부르지 않는다" $?
  gone n1; rm -rf "$T/base_scr.git"
  base tool "echo '# x' >> tools/doping/run_li2s_stage0_kgy.sh" && home n2 "$T/base_tool.git" && run n2 "$START"; grep -q '⛔ 도구나 카드가 이 스크립트가 아는 것과 다르다' "$LAST" && nots n2; say "n2 러너가 바뀌었으면 시작하지 않는다" $?
  gone n2; rm -rf "$T/base_tool.git"
  base raw "f=\$(find ${K}_15/gabia -name 'ZrS2__mp-1186.extxyz' | head -1); echo '# x' >> \"\$f\"" && home n3 "$T/base_raw.git" && run n3 "$START"; grep -q '⛔ 입력 계획이 이 기계에서 다르게 나온다' "$LAST" && grep -q 'SHA256SUMS 와 다르다' "$LAST" && nots n3; say "n3 원자료 파일 하나가 바뀌었으면 계획에서 멈춘다" $?
  gone n3; rm -rf "$T/base_raw.git"
  home n4 "$T/base_good.git" && TMUX_TMPDIR=$T/n4/tm tmux new-session -d -s li2s_s05 'sleep 60' && run n4 "$START"; grep -q '⛔ tmux li2s_s05 가 이미 있다' "$LAST" && nots n4; say "n4 앞 단계의 tmux 가 살아 있으면 시작하지 않는다" $?
  home n5 "$T/base_good.git" && printf 'other weights\n' > "$T/n5/home/.cache/fairchem/models--facebook--UMA/snapshots/be28/checkpoints/uma-s-1p1.pt" && run n5 "$START"; done_ n5 60; grep -q '⛔ 러너가 멈췄다' "$LAST" && grep -q '체크포인트 해시가 봉인과 다르다' "$LAST" && [ ! -e "$T/n5/qe.log" ]; say "n5 UMA 가중치가 봉인과 다르면 CHECK 에서 멈춘다" $?
  run n4 "$UP"; grep -q '⛔ 아직 돌거나 잠깐 멈춤이다' "$LAST"; say "n6 끝나지 않은 런은 올리지 않는다" $?
}
g_l() {
  home l "$T/base_good.git"; local k=0 what js
  while IFS='|' read -r what js; do
    k=$((k + 1)); if [ "$js" = 깨짐 ]; then echo '{"decisions": [' > "$T/l/led"; else led "$T/l/led" ${js:+"$js"}; fi; putf l "$LEDGER" < "$T/l/led" || { say "l$k 원장 바꾸기" 1; continue; }
    run l "$START"; grep -q "⛔ 부피 규칙 결정 $RULE 이 원장에 비준된 것으로 없다" "$LAST" && grep -q '지문 15 개 맞음' "$LAST" && ! grep -q '^== ②' "$LAST" && [ ! -e "$(Rof l)" ] && nots l; say "l$k 원장에 부피 규칙 결정이 $what → 시작하지 않는다" $?
  done <<'EOF'
아직 proposed 다|{"decision_state": "proposed", "status": "proposed"}
없다|
active 인데 비준 기록이 없다|{"decision_state": "active", "status": "active"}
비준됐지만 superseded 다|{"decision_state": "superseded", "status": "superseded", "ratification": {"state": "ratified"}}
읽을 수 없는 글이다|깨짐
EOF
}
g_c() {   # 12-24 kgy 꼴 — 규칙이 없던 도구가 UMA 155 를 다 적고 고르기에서 멈춘 폴더 (요오드 상 하나가 2.4 배로 벌어져 가장 낮다) 를 새 도구로 잇는다
  home c "$T/base_good.git"; run c "$START"; done_ c 400; local R b h t X; R=$(Rof c); [ -e "$R/END.txt" ] || { say "c0 앞 런" 1; return; }
  "$PY_BIN" - "$R" <<'PY' || { say "c0 멈춘 폴더 꾸미기" 1; return; }
import glob, json, sys
n = 0
for p in sorted(glob.glob(sys.argv[1] + '/uma/*.jsonl')):
    L = [json.loads(x) for x in open(p, encoding='utf-8')]
    for r in L:
        r['tool'] = 'dc3ed9d274beb5e7'                      # 규칙이 없던 도구가 적은 기록
        if r['task'] == 'phase:mp-639751':
            r['energy']['value'], r['volume_ratio'], n = -9.0 * r['nat'], 2.377, n + 1
    open(p, 'w', encoding='utf-8').write(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in L))
sys.exit(n != 1)
PY
  rm -rf "${R:?}"/jobs/mp_* "${R:?}/refs_collect"; rm -f "${R:?}/jobs.jsonl" "$R/segments.tsv" "$R/pick.json" "$R/pick.txt" "$R/END.txt" "$R/verdict.txt" "${T:?}/c/qe.log"; cp "$REPO/$OLD/STOPPED.txt" "$R/STOPPED.txt"
  led "$T/c/led" '{"decision_state": "active", "ratification": {"state": "ratified"}}' && putf c "$LEDGER" < "$T/c/led"      # status 칸이 없는 옛 꼴 (비준된 옛 항목들이 이렇다) 도 받는다
  putf c "$OLD/STOPPED.txt" < "$REPO/$OLD/STOPPED.txt"; h=$(cat "$R"/uma/*.jsonl | sha256sum); b=$(tip c)
  run c "$UP"; grep -q '⛔ 12-24 에 멈춘 그대로다' "$LAST" && [ "$(tip c)" = "$b" ]; say "c1 이어 돌리기 전에 올리기 줄 → 이미 올라가 있다고 말하고 새 자리를 안 쓴다" $?
  run c "$START"; grep -q '^✅ 시작했다' "$LAST" && grep -q '앞서 돌던 폴더라 이어 돈다' "$LAST" && grep -qF "부피 규칙 결정이 비준돼 있다 ($RULE)" "$LAST"; say "c2 멈춘 폴더에 시작 줄 — 결정을 확인하고 이어 돈다" $?
  done_ c 400; [ -e "$R/END.txt" ] && [ "$(recs c)" = 155 ] && [ "$(cat "$R"/uma/*.jsonl | sha256sum)" = "$h" ] && [ "$(for X in "$R"/logs/uma_s?.log; do tail -n 1 "$X"; done | grep -c '끝 — 이번에 0 · 메모리 부족 0')" = 2 ] && ls "$R"/logs/STOPPED_*.txt > /dev/null 2>&1; say "c3 UMA 는 하나도 다시 안 돌고 (기록 155 그대로) 고르기로 간다" $?
  [ "$(sort -u "$T/c/qe.log" | wc -l)" = 4 ] && grep -qx 'DROPPED=I__mp-639751 (2.38)' "$R/pick.txt" && grep -q '뺀 상 I__mp-639751 (2.38)' "$R/logs/pick.log" \
    && grep -q '^판정 S0-6 · S0-7 기준 채움 (UMA 155/155 · 미수렴 상 0 · vc-relax ok 4/4 · 부피 규칙으로 뺀 상 I__mp-639751 (2.38))' "$R/verdict.txt"; say "c4 벌어진 상을 빼고 vc-relax 넷 → 끝 · 고르기 화면 · pick.txt · 판정 줄에 뺀 상" $?
  watch_ c | grep -qF '부피 규칙으로 뺀 상 I__mp-639751 (2.38)'; say "c5 watch 에도 보인다" $?
  run c "$UP"; t=$(tip c); grep -q '^✅ 올렸다 — ' "$LAST" && grep -qF " · $OUT" "$LAST" && [ "$t" != "$b" ] && [ "$(git --git-dir="$T/c/origin.git" diff --name-only "$b" "$t" | grep -vc "^$OUT/")" = 0 ]; say "c6 새 자리에만 올라간다 — 앞서 멈춘 기록은 그대로다" $?
  mkdir -p "$T/c/x"; git --git-dir="$T/c/origin.git" archive "$t" "$OUT" | tar -xf - -C "$T/c/x"; X=$T/c/x/$OUT
  "$PY_BIN" -c 'import json, sys; g = json.load(open(sys.argv[1] + "/pick.json", encoding="utf-8"))["volume_guard"]; sys.exit(g["decision"] != sys.argv[2] or g["limits"] != [1 / 1.5, 1.5] or [(d["name"], d["volume_ratio"]) for d in g["dropped"]] != [("I__mp-639751", 2.377)])' "$X" "$RULE" \
    && "$PY_BIN" -B "$SEED/$DRV" g0 --expect-seal "$FSEAL" --raw "$X" > "$T/c/g0.txt" 2>&1; [ "$(grep -cE '^  G0 .*: (통과|불통과)$' "$T/c/g0.txt" 2>/dev/null)" = 6 ]; say "c7 올린 묶음 — pick.json 에 결정 id · 한계 · 뺀 상 · g0 이 같은 규칙으로 다시 골라 여섯 항목을 다 계산한다" $?
}
g_g() {
  home g "$T/base_good.git"; echo 12000 > "$T/g/used"; GPUW=60 run g "$START" FAKE_GPU_FILE="$T/g/used" START_WAIT=3; grep -q '^✅ 러너는 떠 있고 처음 점검 중이다' "$LAST" && grep -q 'GPU 대기' "$LAST" && [ ! -e "$(Rof g)/refs_meta.json" ]; say "g1 GPU 가 바쁘면 기다린다고 말하고 (12,000 MiB) 아무것도 안 띄운다" $?
  run g "$START" FAKE_GPU_FILE="$T/g/used"; grep -q '⛔ tmux li2s_s06 가 이미 있다' "$LAST"; say "g2 도는 중에 시작 줄을 또 붙이면 거부" $?
  TMUX_TMPDIR=$T/g/tm tmux rename-session -t =li2s_s06 other; run g "$START" FAKE_GPU_FILE="$T/g/used"; grep -q '⛔ 러너가 아직 돈다 — ~/work/runs/li2s_s06_kgy_run1' "$LAST"; say "g2b tmux 이름이 바뀌었어도 러너가 살아 있으면 거부" $?
  echo 3800 > "$T/g/used"; done_ g 400; [ -e "$(Rof g)/END.txt" ]; say "g3 비면 저절로 시작해 끝까지" $?
}
g_u() {
  home u1 "$T/base_good.git"; run u1 "$START" FAKE_UMA_OOM2=mp-1186,mp-2286; done_ u1 400; [ -e "$(Rof u1)/END.txt" ] && [ "$(recs u1)" = 155 ] && grep -q '메모리 부족' "$(Rof u1)/logs/uma_s0.log" "$(Rof u1)/logs/uma_s1.log"; say "u1 조각 둘에서 메모리가 모자란 과제 → 한 조각으로 다시 해서 끝까지" $?
  gone u1
  home u2 "$T/base_good.git"; run u2 "$START" FAKE_UMA_OOM=mp-1186; done_ u2 400; grep -q '^PHASE=V' "$(Rof u2)/STOPPED.txt" && grep -q '한 조각으로도 GPU 메모리가 모자란' "$(Rof u2)/STOPPED.txt" && [ "$(recs u2)" = 154 ] && [ ! -e "$T/u2/qe.log" ]; say "u2 한 조각으로도 모자라면 V 에서 멈춤 (나머지 154 기록은 남는다)" $?
}
g_v() {
  home v1 "$T/base_good.git"; run v1 "$START" FAKE_UMA_ERR=mp-1186; done_ v1 400; grep -q '^PHASE=V' "$(Rof v1)/STOPPED.txt" && grep -q 'UMA: 조각 [01] rc=[1-9]' "$(Rof v1)/STOPPED.txt" && grep -q '가짜 UMA 오류' "$(Rof v1)/STOPPED.txt" && [ ! -e "$T/v1/qe.log" ]; say "v1 조각이 메모리 아닌 오류로 죽으면 까닭과 함께 V 에서 멈춤" $?
  gone v1
  home v2 "$T/base_good.git"; run v2 "$START" FAKE_UMA_BAD=mp-1186; done_ v2 400; grep -q '^PHASE=P' "$(Rof v2)/STOPPED.txt" && grep -q '아래 한계로 넣으면 이긴 상이 바뀐다' "$(Rof v2)/STOPPED.txt" && [ "$(recs v2)" = 155 ] && [ ! -e "$T/v2/qe.log" ]; say "v2 이길 수 있는 상이 미수렴이면 고르기 (P) 에서 멈춤 — DFT 는 안 돈다" $?
}
g_r1() {
  home r1 "$T/base_good.git"; run r1 "$START" FAKE_UMA_SLOW=0.02; local R i a; R=$(Rof r1); for i in $(seq 60); do [ "$(recs r1)" -ge 5 ] && break; sleep 1; done
  run r1 "$PAUSE0"; done_ r1 60; a=$(recs r1); grep -q '^PHASE=V' "$R/PAUSED.txt" && [ "$a" -ge 5 ] && [ "$a" -lt 155 ] && grep -q '잠깐 멈춤' "$R/verdict.txt" && nots r1; say "r1 UMA 도중 잠깐 멈춤 (노트의 줄) — 기록 $a 개를 남기고 섬" $?
  run r1 "$START"; grep -q '^✅ 시작했다' "$LAST"; say "r1a 멈춘 런에 시작 줄 — 앞 런의 상태 글이 아니라 새 러너를 보고 말한다" $?; done_ r1 400; [ -e "$R/END.txt" ] && [ "$(recs r1)" = 155 ] && [ "$(cat "$R"/uma/*.jsonl | grep -o '"task": "[^"]*"' | sort | uniq -d | wc -l)" = 0 ] && grep -q '앞서 돌던 폴더라 이어 돈다' "$LAST"; say "r1b 시작 줄을 다시 → 남은 과제만 돌고 끝 (같은 과제 두 번 없음)" $?
}
g_r2() {
  home r2 "$T/base_good.git"; run r2 "$START" FAKE_QE_MODE=vc_mp_1186=hang; local R i; R=$(Rof r2); for i in $(seq 300); do grep -q 'vc_mp_1186 hang' "$T/r2/qe.log" 2>/dev/null && break; sleep 1; done; sleep 2
  run r2 "$PAUSE0"; done_ r2 60; grep -q '^PHASE=J' "$R/PAUSED.txt" && grep -q 'EXIT 로 깨끗이' "$R/PAUSED.txt" && nots r2; say "r2 vc-relax 도중 잠깐 멈춤 — EXIT 로 깨끗이 섬" $?
  TMUX_TMPDIR=$T/r2/tm tmux kill-server 2>/dev/null; run r2 "$START"; done_ r2 400; [ -e "$R/END.txt" ] && grep -q 'vc-relax ok 4/4' "$R/verdict.txt" && [ -e "$R/jobs/mp_1186/vcrelax.out.seg1" ] && [ "$(grep -c vc_mp_1186 "$T/r2/qe.log")" = 2 ]; say "r2b 다시 → 그 잡만 처음부터 다시 돌고 끝" $?
}
g_r3() {
  home r3 "$T/base_good.git"; run r3 "$START" FAKE_UMA_SLOW=0.02; local R i p; R=$(Rof r3); for i in $(seq 60); do [ "$(recs r3)" -ge 5 ] && break; sleep 1; done
  p="$(cat "$R/runner.pid" "$R"/uma_s*.pid | tr '\n' ' ')"; kill -9 $p 2>/dev/null; sleep 1; TMUX_TMPDIR=$T/r3/tm tmux kill-server 2>/dev/null; printf '{"schema": "li2s_s06_uma/v1", "task": "잘린' >> "$(ls "$R"/uma/tasks.s0of2.jsonl)"
  watch_ r3 | grep -q '표시 없이 사라졌다 (S0-6 노트'; say "r3 러너가 죽으면 watch 가 경고한다" $?
  touch "$R/PAUSE_NOW"      # 러너가 죽은 뒤에 남은 멈춤 요청 — 다시 붙이면 지우고 이어 돌아야 한다
  run r3 "$START"; done_ r3 400; [ -e "$R/END.txt" ] && [ "$(cat "$R"/uma/*.jsonl | grep -c '"state": "ok"')" = 155 ]; say "r3b 시작 줄을 다시 → 잘린 꼬리 · 남은 멈춤 요청을 치우고 나머지만 돌아 끝" $?
}
g_f() {
  home f "$T/base_good.git"; run f "$START" FAKE_QE_MODE=vc_mp_2286=bfgs_failed FAKE_UMA_BAD=mp-13; local R; R=$(Rof f); done_ f 400
  grep -q '^PHASE=C' "$R/STOPPED.txt" && grep -q 'vc-relax ok 3/4 · 실패 1' "$R/verdict.txt" && [ -e "$R/refs_collect/refs_dft.json" ]; say "f1 vc-relax 하나가 실패 → 나머지는 돌고 회수 묶음을 쓴 뒤 멈춤" $?
  local b q k H=$T/f/home; b=$(tip f); q=$(ls -d "$R"/jobs/mp_*/ | head -1)vcrelax.out; cp "$R/software.json" "$T/f/sw"; cp "$q" "$T/f/out"
  sed -i "s|{|{\"note\": \"$FHOST\", |;:a;n;ba" "$R/software.json"; run f "$UP"; grep -q '⛔ 올릴 파일에 기계 이름이' "$LAST" && [ "$(tip f)" = "$b" ]; say "f1b 올리기 — 기계 이름이 섞이면 멈춘다" $?
  k=ghp_$(printf 'a%.0s' $(seq 36)); cp "$T/f/sw" "$R/software.json"; sed -i "s|{|{\"note\": \"$k\", |;:a;n;ba" "$R/software.json"; run f "$UP"; grep -q '⛔ 키 꼴 문자열이' "$LAST" && [ "$(tip f)" = "$b" ]; say "f1c 올리기 — 토큰 꼴이 섞이면 멈춘다" $?
  cp "$T/f/sw" "$R/software.json"; echo "     read from $H/x" >> "$q"; run f "$UP"; grep -q '⛔ 압축 파일 안에 홈 경로' "$LAST" && [ "$(tip f)" = "$b" ]; say "f1d 올리기 — 압축한 출력 안의 홈 경로도 잡는다" $?
  cp "$T/f/out" "$q"; echo "     node $FHOST" >> "$q"; run f "$UP"; grep -q '⛔ 압축 파일 안에 기계 이름이' "$LAST" && [ "$(tip f)" = "$b" ]; say "f1e 올리기 — 압축한 출력 안의 기계 이름도 잡는다" $?
  cp "$T/f/out" "$q"
  run f "$UP"; grep -q '^✅ 올렸다 — ' "$LAST" && git --git-dir="$T/f/origin.git" cat-file -e "$(tip f):$OUT/STOPPED.txt"; say "f2 멈춘 런도 올라간다 (멈춘 자리와 같이)" $?
}
g_t() {
  home t "$T/base_good.git"; run t "$START" FAKE_UMA_SLOW=0.2 UMA_CAP_S=8; done_ t 60; grep -q '^PHASE=V' "$(Rof t)/STOPPED.txt" && grep -q 'UMA 시간 상한' "$(Rof t)/STOPPED.txt" && [ "$(recs t)" -lt 155 ] && ! kill -0 "$(cat "$(Rof t)/uma_s0.pid")" 2>/dev/null; say "t1 UMA 가 시간 상한을 넘으면 조각을 끄고 멈춤" $?
  run t "$START" FAKE_TAR_SLEEP=8; grep -q '^✅ 시작했다' "$LAST" && ! grep -q '⛔' "$LAST"; say "t2 멈춘 런에 시작 줄 (떠 가기가 느린 기계) — 앞 런의 멈춤을 이번 것으로 읽지 않는다" $?; done_ t 400; [ -e "$(Rof t)/END.txt" ] && [ "$(recs t)" = 155 ]; say "t3 남은 과제만 돌고 끝" $?
}

echo "== 가짜 kgy 시험 — git $(PATH="$T/bin:$PATH" git --version | cut -d' ' -f3) · 스크립트 ${SCR_REAL:0:12}…"
GROUPS_=${ONLY:-s p n l c g u v r1 r2 r3 f t}; n=0
for g in $GROUPS_; do ( "g_$g" > "$T/res/$g" 2>&1; gone "$g" "$g"{1..5} ) & n=$((n + 1)); while [ "$(jobs -rp | wc -l)" -ge "${PAR:-4}" ]; do sleep 1; done; done; wait
for g in $GROUPS_; do cat "$T/res/$g"; done
OK=$(cat "$T"/res/* | grep -c '^  ✓ '); FAIL=$(cat "$T"/res/* | grep -c '^  ✗ ')
echo "합계: $OK 통과 · $FAIL 실패"; [ "$FAIL" = 0 ] && [ "$OK" -gt 0 ]
