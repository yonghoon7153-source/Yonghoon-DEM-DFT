#!/usr/bin/env bash
# =============================================================================
# test_stage0_s08_kgy_blocks.sh — Li₂S 양극 도핑 0 단계 · kgy S0-8 (띠틈) 의 붙이는 줄 가짜 HOME 시험
#   줄 = kb/projects/li2s_stage0_s08_kgy_blocks_2026_12_24.md 의 시작 · watch · 올리기 · 잠깐 멈춤 (노트에서 그대로 꺼낸다) → 그 줄이 부르는 tools/doping/li2s_gap_kgy.sh
#   bash tools/doping/test_stage0_s08_kgy_blocks.sh             # 다 (묶음을 넷까지 같이 돌린다 · 몇 분)
#   ONLY="p n" (일부만) · KEEP=1 (임시 폴더 남김) · PY_TEST=<numpy·scipy·ase python> · GITBIN=<옛 git 의 bin 폴더> · PAR=<같이 돌릴 수>
#   MUT_FILE=<저장소 경로> MUT_OLD=<글> MUT_NEW=<글>            # 그 파일의 글 하나를 바꾼 판으로 (지킴 줄 깨기 — 해당 묶음이 빨강이어야 한다)
#   묶음: s (노트 · 지문 · 기준 수) · p (시작 → 끝 → watch → 다시 시작 → 누출 → 푸시 실패 → 다시 → 이미 있음 → g1) · n (시작 거부) · l (카드 결정이 원장에 비준돼 있지 않음) ·
#         g (GPU 바쁨 · 살아 있는 러너) · r1 (nscf 도중 잠깐 멈춤) · r2 (러너가 죽음) · f (한 셀의 SCF 실패 → 누출 문 넷 → 멈춘 런 올리기 · g1 거부) ·
#         e (QE 오류 — 되풀이하지 않는다) · m (띠가 겹친 셀 — 결과로 받고 화면에는 안 낸다)
# 가짜: pw.x (구동기의 _fake_pw_main) · mpirun · ldd · nvidia-smi · hostname · fairchem 의 판 글 · 원격 저장소.
# 진짜: 구동기 · 러너 · 감시 · li2s_gap_kgy.sh · 매니페스트 · 원자료 · 계획 해시 · G0 판정 · tmux · flock · git (실제 커밋 · 푸시 — 가짜 원격으로).
# ⛔ 못 하는 것: 진짜 QE 의 시간 · 메모리 · 수렴 · kgy 의 GPU 조회 글 · 자격 증명을 묻는 화면은 못 본다. 진짜 저장소 · 원격에는 안 쓴다.
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=kb/projects/li2s_stage0_s08_kgy_blocks_2026_12_24.md; BR=claude/friendly-meitner-lldvar; SCR=tools/doping/li2s_gap_kgy.sh; DRV=tools/doping/li2s_stage0_gap.py
IN=db/inputs/li2s_cathode_doping_stage0_2026_12_08; CARD=db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json
OUT=db/raw/li2s_cathode_doping_stage0_2026_12_24/kgy_s08; FHOST=kgy-fake-host; RULE=D-2026-12-08-li2s-cathode-doping-screen; LEDGER=db/governance/decisions.json
K=db/raw/li2s_cathode_doping_stage0_2026_12; RAWS="${K}_15/gabia ${K}_16/kgy_s0 ${K}_17/kgy_s04 ${K}_17/kgy_s05 ${K}_24/g0"; LI2S=db/inputs/li2s_neb_cellconv_2026_10_09/relaxed/li2s_mp-1153
NPIN=16
export OPENBLAS_NUM_THREADS=1 PYTHONUTF8=1 LC_ALL=C.UTF-8
# S0-8 이 끝난 뒤에는 바뀐 도구로 스크립트의 지문을 다시 내지 않는다 — 지금 도구가 지문과 다르면 그 블록의 판 (S08_PIN) 을 풀어 거기서 돌린다.
if ! ( cd "$REPO" && sed -n 's/^  "\([0-9a-f]\{64\}  [^"]*\)"$/\1/p' "$SCR" | sed "s|\$IN|$IN|" | sha256sum -c --quiet - ) > /dev/null 2>&1; then
  PIN=${S08_PIN:-}; [ -n "$PIN" ] || { echo "⛔ 지금 도구가 스크립트의 지문과 다르다 — 끝난 블록이면 그 판을 S08_PIN 으로 준다 (아직 안 끝났으면 지문을 다시 낸다)"; exit 2; }
  X=$(mktemp -d "${TMPDIR:-/tmp}/s08pin.XXXXXX"); trap 'rm -rf "${X:?}"' EXIT
  git -C "$REPO" archive "$PIN" -- tools/doping tools/sei tools/cascade tools/lib "$IN" $RAWS "$LI2S" "$CARD" "$LEDGER" "$DOC" .gitignore | tar -xf - -C "$X" \
    && git -C "$X" init -q || { echo "⛔ 그 블록의 판 ${PIN:0:9} 을 못 풀었다 (얕은 복제?) — S08_PIN"; exit 2; }
  echo "  (도구가 S0-8 뒤에 바뀌었다 — 그 블록의 판 ${PIN:0:9} 에서 돌린다)"
  bash "$X/tools/doping/test_stage0_s08_kgy_blocks.sh"; exit $?
fi
PY_BIN=${PY_TEST:-$(command -v python3)}
"$PY_BIN" -c "import numpy, scipy, ase" 2>/dev/null || { echo "⛔ numpy · scipy · ase 가 있는 python 을 못 찾았다 (PY_TEST=)"; exit 2; }
for c in tmux flock git timeout sha256sum gzip setsid; do command -v $c >/dev/null 2>&1 || { echo "⛔ $c 가 없다"; exit 2; }; done
fence() { awk -v h="$1" 'index($0, h) == 1 {f = 1; next} f && /^## / {exit} f && /^```bash$/ {b = 1; next} b && /^```$/ {exit} b' "$REPO/$DOC"; }
START0=$(fence '## 시작'); WATCH0=$(fence '## watch 한 줄'); UP0=$(fence '## 올리기'); PAUSE0=$(fence '## 잠깐 멈춤')
SCR_REAL=$(sha256sum < "$REPO/$SCR" | cut -c1-64)
T=$(mktemp -d "${TMPDIR:-/tmp}/s08.XXXXXX")
endhome() {  # endhome <홈 폴더> — 그 홈의 tmux 서버와 러너만 끝낸다
  local f p; TMUX_TMPDIR=$1/tm tmux kill-server >/dev/null 2>&1
  for f in "$1"/home/work/runs/*/*.pid; do [ -e "$f" ] && p=$(cat "$f" 2>/dev/null) && [ -n "$p" ] && grep -qaF "$T" "/proc/$p/cmdline" 2>/dev/null && kill "$p" 2>/dev/null; done
}
gone() {  # gone <case …> — 다 본 홈은 바로 지운다 (KEEP=1 이면 남긴다)
  [ "${KEEP:-0}" = 1 ] && return 0; local c; for c in "$@"; do [ -d "$T/$c/tm" ] && { endhome "$T/$c"; rm -rf "${T:?}/$c"; }; done; return 0
}
cleanup() {
  local d; for d in "$T"/*/tm; do [ -d "$d" ] && endhome "${d%/tm}"; done
  if [ "${KEEP:-0}" = 1 ]; then echo "  (임시 폴더 남김: $T)"; else rm -rf "${T:?}"; fi
}
trap cleanup EXIT

# ---------------------------------------------------------------- 대역
mkdir -p "$T/bin" "$T/tmp" "$T/fix" "$T/res" "$T/stub/fairchem_core-2.21.0.dist-info" "$T/stub/ase-3.29.0.dist-info" "$T/mpi/lib" "$T/mpi/bin" "$T/cuda/lib"
printf 'Metadata-Version: 2.1\nName: fairchem-core\nVersion: 2.21.0\n' > "$T/stub/fairchem_core-2.21.0.dist-info/METADATA"
printf 'Metadata-Version: 2.1\nName: ase\nVersion: 3.29.0\n' > "$T/stub/ase-3.29.0.dist-info/METADATA"
: > "$T/mpi/lib/libmpi.so.40"; : > "$T/cuda/lib/libcufft.so.11"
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

# ---------------------------------------------------------------- 씨앗 (작업 폴더 파일 그대로 · 깨기 시험이면 그 글만 바꾸고 지문을 다시 낸다)
SEED=$T/seed; mkdir -p "$SEED"
( cd "$REPO" && { git ls-files -co --exclude-standard -- tools/doping tools/sei tools/cascade tools/lib "$IN" $RAWS "$LI2S"; printf '%s\n' "$CARD" "$LEDGER" .gitignore; } \
  | grep -v '/_mut[0-9]*_' | sort -u | tar -cf - -T - ) | tar -xf - -C "$SEED" || { echo "⛔ 씨앗 만들기 실패"; exit 2; }
if [ -n "${MUT_FILE:-}" ]; then
  MUT_OLD=$MUT_OLD MUT_NEW=$MUT_NEW "$PY_BIN" -c 'import os, sys; p = sys.argv[1]; s = open(p, encoding="utf-8").read(); o = os.environ["MUT_OLD"]
assert s.count(o) == 1, ("깰 글 수", s.count(o)); open(p, "w", encoding="utf-8").write(s.replace(o, os.environ["MUT_NEW"]))' "$SEED/$MUT_FILE" || { echo "⛔ 깨기 적용 실패"; exit 2; }
fi
SCR_FAKE=$("$PY_BIN" -B - "$SEED" "$IN" "$SCR" "$T/fix/sp.json" <<'PY'
import hashlib, json, re, sys
seed, IN, scr, sp = sys.argv[1:5]
sys.path.insert(0, seed + '/tools/doping')
import li2s_stage0_gap as G
import li2s_stage0_run as D
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
s = open(f'{seed}/{scr}', encoding='utf-8').read()
json.dump(G._fake_refs(D.load_context(re.search(r'^SEAL=([0-9a-f]{64});', s, re.M).group(1))), open(sp, 'w'))
s = re.sub(r'^  "[0-9a-f]{64}  ([^"]+)"$', lambda x: f'  "{sha(seed + "/" + x.group(1).replace("$IN", IN))}  {x.group(1)}"', s, flags=re.M)
open(f'{seed}/{scr}', 'w', encoding='utf-8').write(s)
print(sha(f'{seed}/{scr}'))
PY
) || { echo "⛔ 시험 씨앗의 지문을 못 냈다"; exit 2; }
[ -n "${MUT_FILE:-}" ] || [ "$SCR_FAKE" = "$SCR_REAL" ] || { echo "⛔ 씨앗의 스크립트가 저장소 것과 다르다"; exit 2; }
printf 'import sys\nsys.path.insert(0, %s)\nimport li2s_stage0_gap as G\nsys.exit(G._fake_pw_main(sys.argv[1:]))\n' "'$SEED/tools/doping'" > "$T/fix/pw.py"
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
led() {  # led <나갈 파일> [카드 결정 항목 글] — 진짜 원장에서 그 항목만 이 글로 바꾼 (글이 없으면 뺀) 원장
  "$PY_BIN" -c 'import json, sys; d = json.load(open(sys.argv[1], encoding="utf-8")); d["decisions"] = [x for x in d["decisions"] if x.get("id") != sys.argv[3]] + [dict(json.loads(t), id=sys.argv[3]) for t in sys.argv[4:]]; json.dump(d, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)' "$REPO/$LEDGER" "$1" "$RULE" "${@:2}"
}
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null; unset GIT_CONFIG_COUNT
base good || { echo "⛔ 시험 원격 만들기 실패"; exit 2; }
START=${START0//$SCR_REAL/$SCR_FAKE}; UP=${UP0//$SCR_REAL/$SCR_FAKE}; WATCH=$(printf '%s\n' "$WATCH0" | sed -n "s/^watch -n 30 '\(.*\)'\$/\1/p")

# ---------------------------------------------------------------- 홈 · 줄 돌리기
home() {  # home <case> <원격 bare>
  local C=$T/$1 H=$T/$1/home; mkdir -p "$C/tm" "$H/work/runs" "$H/apps/qe-7.4.1-gpu/bin" "$H/apps/miniforge3/envs/uma/bin"; chmod 700 "$C/tm"
  gitq clone -q --bare --shared "$2" "$C/origin.git" && gitq clone -q --shared --no-checkout "$C/origin.git" "$H/Yonghoon-DEM-DFT" \
    && gitq -C "$H/Yonghoon-DEM-DFT" worktree add -q --detach "$H/lldvar" HEAD > /dev/null 2>&1 || return 9      # kgy 꼴 — ~/lldvar 는 딸린 worktree
  printf '#!/usr/bin/env bash\nexport PYTHONPATH=%s PYTHONDONTWRITEBYTECODE=1\nexec %s "$@"\n' "$T/stub" "$PY_BIN" > "$H/apps/miniforge3/envs/uma/bin/python"; chmod +x "$H/apps/miniforge3/envs/uma/bin/python"
  cp "$T/fix/pw.x" "$H/apps/qe-7.4.1-gpu/bin/"
  printf '[user]\n\tname = kgy test\n\temail = k@t\n[commit]\n\tgpgsign = false\n' > "$H/.gitconfig"
}
run() {  # run <case> <줄> [ENV=값 …] — 노트 글자 그대로 · 가짜 홈에서 (env -i) · 러너 환경은 tmux 가 물려받는다
  local C=$T/$1 b=$2 n; shift 2; n=$(find "$C" -maxdepth 1 -name 'out*.txt' | wc -l); LAST=$C/out$((n + 1)).txt
  ( cd "$C/home" && env -i HOME="$C/home" PATH="$T/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 LC_ALL=C.UTF-8 GIT_CONFIG_NOSYSTEM=1 TMPDIR="$T/tmp" TMUX_TMPDIR="$C/tm" OPENBLAS_NUM_THREADS=1 MIN_FREE_GB=0 \
      GPU_POLL=1 GPU_WAIT_MAX="${GPUW:-5}" QE_POLL=1 EXIT_WAIT=20 SIG_WAIT=15 GPU_UTIL_GAP=0 GPU_SAMPLE_EVERY=1 FAKE_QE_DT=0.05 FAKE_QE_LOG="$C/qe.log" FAKE_QE_SP="$T/fix/sp.json" "$@" bash -c "$b" ) > "$LAST" 2>&1
}
Rof() { echo "$T/$1/home/work/runs/li2s_s08_kgy_run1"; }
Wof() { echo "$T/$1/home/work/wt_li2s_s0"; }
tip() { git --git-dir="$T/$1/origin.git" rev-parse "refs/heads/$BR"; }
done_() {  # done_ <case> <초> — END · STOPPED · PAUSED 가 생기고 러너가 끝날 때까지
  local R i p; R=$(Rof "$1"); for i in $(seq "$2"); do
    if [ -e "$R/END.txt" ] || [ -e "$R/STOPPED.txt" ] || [ -e "$R/PAUSED.txt" ]; then p=$(cat "$R/runner.pid" 2>/dev/null); kill -0 "$p" 2>/dev/null || return 0; fi; sleep 1; done; return 1; }
nots() { ! TMUX_TMPDIR=$T/$1/tm tmux has-session -t "=${2:-li2s_s08}" 2>/dev/null; }
say() { if [ "$2" = 0 ]; then echo "  ✓ $1"; else echo "  ✗ $1"; [ -n "${LAST:-}" ] && tail -n 7 "$LAST" | sed 's/^/      | /'; fi; }
watch_() { ( cd "$T/$1/home" && env -i HOME="$T/$1/home" PATH="$T/bin:/usr/bin:/bin" LC_ALL=C.UTF-8 TMUX_TMPDIR="$T/$1/tm" COLS=400 sh -c "$WATCH" 2>&1 ); }
njob() { grep -c "^pw $2 " "$T/$1/qe.log" 2>/dev/null; }      # njob <case> '<prefix> <scf|nscf>' — 그 잡을 pw.x 로 부른 횟수
ORDER='e4g_undoped scf e4g_undoped nscf e4g_zr8c scf e4g_zr8c nscf e4g_zr4b scf e4g_zr4b nscf e4g_cui scf e4g_cui nscf e4g_se scf e4g_se nscf'
unpack() { mkdir -p "$T/$1/x"; git --git-dir="$T/$1/origin.git" archive "$(tip "$1")" "$OUT" | tar -xf - -C "$T/$1/x"; X=$T/$1/x/$OUT; }
g1_() { "$PY_BIN" -B "$SEED/$DRV" g1 --expect-seal "$(sed -n 's/^SEAL=\([0-9a-f]*\);.*/\1/p' "$REPO/$SCR")" --raw "$X" --out "$T/$1/g1.json" > "$T/$1/g1.txt" 2>&1; }

g_s() {
  [ "$(printf '%s\n' "$START0" | wc -l)" = 1 ] && [ "$(printf '%s\n' "$UP0" | wc -l)" = 1 ] && [[ $START0 == 'set +H; '*"$SCR_REAL"*' start || echo '* ]] && [[ $UP0 == 'set +H; '*"$SCR_REAL"*' upload || echo '* ]]
  say "s1 시작 · 올리기가 한 줄씩이고 지금 스크립트의 지문을 확인한다" $?
  ( cd "$REPO" && sed -n 's/^  "\([0-9a-f]\{64\}  [^"]*\)"$/\1/p' "$SCR" | sed "s|\$IN|$IN|" > "$T/tmp/pins" && [ "$(wc -l < "$T/tmp/pins")" = $NPIN ] && sha256sum -c --quiet "$T/tmp/pins" ) > /dev/null 2>&1; say "s2 스크립트의 지문 $NPIN 개 = 지금 파일" $?
  local d; d=$(cat "$REPO/$DOC" "$REPO/$SCR"); ! grep -qE '(^|[^V0-9.])([0-9]{1,3}\.){3}[0-9]{1,3}([^0-9.]|$)|kgy@|root@|ssh [a-z]|@(START|UPLOAD|DRV|RUN|WATCH|DE|SHA|TESTS)@' <<<"$d"; say "s3 노트 · 스크립트에 주소 · 계정 · 자리표시가 없다" $?
  [[ $WATCH == *'/wt_li2s_s0/tools/doping/watch_li2s_stage0.sh $HOME/work/runs/li2s_s08_kgy_run1' ]] && [[ $PAUSE0 == 'touch $HOME/work/runs/li2s_s08_kgy_run1/PAUSE_NOW && echo '* ]]; say "s4 watch 는 watch -n 30 꼴 · 잠깐 멈춤은 그 실행 폴더에만" $?
  "$PY_BIN" -B "$REPO/$DRV" dft-plan --expect-seal "$(sed -n 's/^SEAL=\([0-9a-f]*\);.*/\1/p' "$REPO/$SCR")" --expect-plan "$(sed -n 's/^SEAL=.*PLAN=\([0-9a-f]*\)$/\1/p' "$REPO/$SCR")" > "$T/tmp/realplan" 2>&1; say "s5 진짜 원자료로 낸 계획 해시 = 스크립트가 박은 해시" $?
  [ "$(sed -n 's/^\(OUT\|RULE\)=\([^ ]*\).*/\2/p' "$REPO/$SCR" | tr '\n' ' ')" = "$OUT $RULE " ] && grep -qF "$OUT" "$REPO/$DOC" && grep -qF "계획 $(sed -n 's/^SEAL=.*PLAN=\([0-9a-f]\{8\}\).*/\1/p' "$REPO/$SCR")…" "$REPO/$DOC" && grep -qF "상한은 **$(sed -n 's/^CAP_GPUH=\([0-9]*\) .*/\1/p' "$REPO/$SCR") GPU-h**" "$REPO/$DOC" \
    && grep -qF "빈 곳이 $(sed -n 's/^FREE_GB=\([0-9]*\) .*/\1/p' "$REPO/$SCR") GB 넘어야" "$REPO/$DOC"; say "s6 스크립트와 노트가 같은 자리 · 계획 · 비용 상한 · 디스크 문턱을 말한다" $?
  local a b; a=$(sed -n '/^leaks() {/,/^}/p' "$REPO/$SCR"); b=$(sed -n '/^leaks() {/,/^}/p' "$REPO/tools/doping/li2s_refs_kgy.sh"); [ -n "$a" ] && [ "$a" = "$b" ]; say "s7 누출 검사가 앞 블록 (S0-6 · S0-7) 과 글자 그대로 같다" $?
  "$PY_BIN" -B - "$REPO" "$DOC" <<'PY'; say "s8 노트의 기준 수 (0.01 · 0.01 · +0.10 eV · 4×4×4 · 셀 차례) = 도구의 수" $?
import re, sys
sys.path.insert(0, sys.argv[1] + '/tools/doping')
import li2s_stage0_gap as G
t = open(f'{sys.argv[1]}/{sys.argv[2]}', encoding='utf-8').read()
import json
m = json.load(open(f'{sys.argv[1]}/db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json', encoding='utf-8'))
ok = [f'앞 계산과 에너지가 {G.E_TOL_EV:g} eV/셀 안에서' in t, f'SCF 와 {G.GAMMA_TOL_EV:g} eV 안에서' in t, f'둘 다 +{float(G.S.THRESH["G1_dgap"][0]):.2f} eV 이상' in t,
      m['qe']['e4_nscf_k'] == [4, 4, 4] and '4×4×4 Γ 중심' in t, G.CELLS == ('undoped', 'Zr8c', 'Zr4b', 'CuI', 'Se'),
      [x[0] for x in re.findall(r'^\| (\d) \| (.*?) \|', t, re.M)] == list('12345'), t.index('| 2 | Zr 가 Li 자리 (8c)') < t.index('| 3 | Zr 가 틈새 자리 (4b)') < t.index('| 4 | Cu + I') < t.index('| 5 | Se')]
sys.exit(not all(ok))
PY
}
g_p() {
  home p "$T/base_good.git" || { say "p0 홈" 1; return; }; local R W H t b X; R=$(Rof p); W=$(Wof p); H=$T/p/home
  run p "$START"; grep -q '^✅ 시작했다' "$LAST" && grep -q "지문 $NPIN 개 맞음" "$LAST" && grep -qF "카드가 비준돼 있다 ($RULE)" "$LAST" && grep -q 'S0-8 띠틈 5 셀' "$LAST" && grep -q '지금: SCF_undoped (scf' "$LAST" && [[ "$(head -1 "$LAST")" == "kgy — GPU run"* ]]; say "p1 시작 줄 — 첫 줄이 GPU run · 지문 · 카드 · 계획 → 첫 잡이 뜬 뒤에 '시작했다'" $?
  done_ p 400; [ -e "$R/END.txt" ] && grep -q '^판정 S0-8 기준 채움 (SCF 5/5 · nscf 5/5)' "$R/verdict.txt" && [ "$(sed 's/^pw \(.*\) conv$/\1/' "$T/p/qe.log" | tr '\n' ' ')" = "$ORDER " ] && nots p; say "p2 셀마다 SCF → nscf · 정한 차례 · 다 읽음 → 끝 · 판정 줄" $?
  [ "$(cat "$R/cap.txt")" = CAP_GPUH=10 ] && [ "$(grep -c '표본 3 개' "$R/gpu_gate.txt")" -ge 11 ] && ! ls "$R"/jobs/*/tmp/*.save/wfc*.dat > /dev/null 2>&1; say "p3 상한 10 GPU-h · GPU 문은 처음과 잡마다 · 끝난 잡의 파동함수는 지웠다" $?
  X=$(watch_ p); grep -qF '단계표  CHECK [끝] · 잡 [끝] · 회수 [끝]' <<<"$X" && grep -qF 'NSCF_Se [끝]' <<<"$X" && grep -qF '판정    S0-8 기준 채움' <<<"$X" && ! grep -qF "$H" <<<"$X" && ! grep -qE '띠틈 *[0-9]|[0-9] *eV' <<<"$X"; say "p4 watch 줄 — 단계표 · 잡 열 · 판정 · 홈 경로와 띠틈 값은 없음" $?
  run p "$START"; done_ p 200; [ -e "$R/END.txt" ] && ls "$R"/logs/END_*.txt > /dev/null 2>&1 && [ "$(wc -l < "$T/p/qe.log")" = 10 ]; say "p5 끝난 런에 시작 줄을 다시 → 아무것도 다시 안 돌고 끝" $?
  b=$(tip p); X=$(cat "$R/runner.pid"); bash -c 'exec -a run_li2s_stage0_kgy sleep 60' & local fp=$!; sleep 0.3; echo "$fp" > "$R/runner.pid"; run p "$UP"; kill "$fp" 2>/dev/null; echo "$X" > "$R/runner.pid"; grep -q '⛔ 러너가 아직 산다' "$LAST" && [ "$(tip p)" = "$b" ]; say "p5b 올리기 — 러너가 아직 살아 있으면 멈춘다" $?
  cp "$R/software.json" "$T/p/sw"; sed -i "s|{|{\"note\": \"$H/x\", |;:a;n;ba" "$R/software.json"; b=$(tip p); run p "$UP"; grep -q '⛔ 올릴 파일에 홈 경로' "$LAST" && [ "$(tip p)" = "$b" ]; say "p6 올리기 — 홈 경로가 섞이면 멈춘다 · 푸시 없음" $?
  cp "$T/p/sw" "$R/software.json"; git -C "$H/Yonghoon-DEM-DFT" config remote.origin.pushurl "$T/p/nowhere.git"
  run p "$UP"; grep -q '⛔ 푸시가 안 됐다' "$LAST" && grep -q '만들다 만 묶음을 옆으로' "$LAST" && [ "$(tip p)" = "$b" ] && git -C "$W" cat-file -e "HEAD:$OUT/SHA256SUMS"; say "p7 다시 → 만들다 만 묶음은 옆으로 · 커밋까지 되고 푸시만 실패 (가짜) " $?
  git -C "$H/Yonghoon-DEM-DFT" config --unset remote.origin.pushurl
  X=$T/p/other; gitq clone -q --shared "$T/p/origin.git" "$X" && gitq -C "$X" checkout -q "$BR" && echo x > "$X/other.txt" && gitq -C "$X" add other.txt && gitq -C "$X" commit -q -m other && gitq -C "$X" push -q origin "HEAD:$BR"; b=$(tip p)
  run p "$UP"; t=$(tip p); grep -q '푸시만 다시 한다' "$LAST" && grep -q '^✅ 올렸다 — ' "$LAST" && git --git-dir="$T/p/origin.git" merge-base --is-ancestor "$b" "$t" && [ "$(git --git-dir="$T/p/origin.git" rev-list --count "$b..$t")" = 1 ] && [ "$(git --git-dir="$T/p/origin.git" diff --name-only "$b" "$t" | grep -vc "^$OUT/")" = 0 ]; say "p8 같은 줄을 다시 → 그 사이 남의 커밋 위로 얹어 푸시만 · 그 자리에만 올라간다" $?
  unpack p; ( cd "$X" && sha256sum -c --quiet SHA256SUMS ) && [ -s "$X/gap_collect/e4_gap.json" ] && [ "$(ls "$X"/jobs/*/scf.out.gz "$X"/jobs/*/nscf.out.gz | wc -l)" = 10 ] && [ "$(wc -l < "$X/jobs.jsonl")" = 10 ] && ! grep -rqaF -e "$H" -e "$FHOST" "$X" \
    && ! { find "$X" -name '*.gz' -exec gzip -dc {} + | grep -qaF -e "$H" -e "$FHOST"; } && git --git-dir="$T/p/origin.git" log -1 --format=%B "$t" | grep -q '^Claude-Session: '; say "p9 올라간 묶음 — 지문 · 띠틈 기록 · 출력 열 · 홈 경로와 기계 이름 없음 · 꼬리 줄" $?
  run p "$UP"; grep -q '^✅ 이미 올라가 있다' "$LAST" && [ "$(tip p)" = "$t" ]; say "p10 올린 뒤 다시 → 이미 올라가 있다" $?
  g1_ p && grep -q '^  G1: pass' "$T/p/g1.txt" && [ -s "$T/p/g1.json" ]; say "p11 올린 묶음으로 저장소에서 g1 — 판정까지 간다 (꾸민 값이라 숫자는 뜻 없음)" $?
}
g_n() {
  base scr "echo '# x' >> $SCR" && home n1 "$T/base_scr.git" && run n1 "$START"; grep -q 'did NOT match' "$LAST" && grep -q '⛔ 여기까지 화면을' "$LAST" && ! grep -q '^kgy — ' "$LAST" && nots n1; say "n1 스크립트 지문이 다르면 부르지 않는다" $?
  gone n1; rm -rf "${T:?}/base_scr.git"
  base tool "echo '# x' >> tools/sei/extract_gap.py" && home n2 "$T/base_tool.git" && run n2 "$START"; grep -q '⛔ 도구나 카드가 이 스크립트가 아는 것과 다르다' "$LAST" && nots n2; say "n2 띠틈 판독기가 바뀌었으면 시작하지 않는다" $?
  gone n2; rm -rf "${T:?}/base_tool.git"
  base raw "sed -i 's/\"pass\": true/\"pass\": true /' ${K}_24/g0/g0_verdict.json" && home n3 "$T/base_raw.git" && run n3 "$START"; grep -q '⛔ 입력 계획이 이 기계에서 다르게 나온다' "$LAST" && grep -q 'G0 판정 없이 띠틈을 돌리지 않는다' "$LAST" && nots n3; say "n3 G0 판정 파일이 한 글자라도 바뀌었으면 계획에서 멈춘다" $?
  gone n3; rm -rf "${T:?}/base_raw.git"
  base in "echo '# x' >> ${K}_16/kgy_s0/qe/undoped/scf.in" && home n4 "$T/base_in.git" && run n4 "$START"; grep -q '⛔ 입력 계획이 이 기계에서 다르게 나온다' "$LAST" && nots n4; say "n4 원자료 파일 하나가 바뀌었으면 계획에서 멈춘다" $?
  gone n4; rm -rf "${T:?}/base_in.git"
  home n5 "$T/base_good.git" && TMUX_TMPDIR=$T/n5/tm tmux new-session -d -s li2s_s06 'sleep 120' && run n5 "$START"; grep -q '⛔ tmux li2s_s06 가 이미 있다' "$LAST" && nots n5; say "n5 앞 단계의 tmux 가 살아 있으면 시작하지 않는다" $?
  TMUX_TMPDIR=$T/n5/tm tmux kill-server 2>/dev/null; run n5 "$START" MIN_FREE_GB=9999999; grep -q '⛔ 디스크가 모자란다' "$LAST" && ! grep -q '^== ②' "$LAST" && nots n5; say "n6 디스크가 모자라면 시작하지 않는다" $?
  run n5 "$UP"; grep -q '⛔ 아직 돌거나 잠깐 멈춤이다' "$LAST"; say "n7 끝나지 않은 런은 올리지 않는다" $?
  mv "$T/n5/home/apps/qe-7.4.1-gpu/bin/pw.x" "$T/n5/pw.away"; run n5 "$START"; grep -q '⛔ uma python 이나 GPU pw.x 가 없다' "$LAST" && nots n5; say "n8 pw.x 가 없으면 시작하지 않는다" $?
}
g_l() {
  home l "$T/base_good.git"; local k=0 what js
  while IFS='|' read -r what js; do
    k=$((k + 1)); if [ "$js" = 깨짐 ]; then echo '{"decisions": [' > "$T/l/led"; else led "$T/l/led" ${js:+"$js"}; fi; putf l "$LEDGER" < "$T/l/led" || { say "l$k 원장 바꾸기" 1; continue; }
    run l "$START"; grep -q "⛔ 카드 결정 $RULE 이 원장에 비준된 것으로 없다" "$LAST" && grep -q "지문 $NPIN 개 맞음" "$LAST" && ! grep -q '^== ②' "$LAST" && [ ! -e "$(Rof l)" ] && nots l; say "l$k 원장에 카드 결정이 $what → 시작하지 않는다" $?
  done <<'EOF'
아직 proposed 다|{"decision_state": "proposed", "status": "proposed"}
없다|
active 인데 비준 기록이 없다|{"decision_state": "active", "status": "active"}
비준됐지만 superseded 다|{"decision_state": "superseded", "status": "superseded", "ratification": {"state": "ratified"}}
읽을 수 없는 글이다|깨짐
EOF
}
g_g() {
  home g "$T/base_good.git"; echo 12000 > "$T/g/used"; GPUW=60 run g "$START" FAKE_GPU_FILE="$T/g/used" START_WAIT=3; grep -q '^✅ 러너는 떠 있고 처음 점검 중이다' "$LAST" && grep -q 'GPU 대기' "$LAST" && [ ! -e "$(Rof g)/gap_meta.json" ]; say "g1 GPU 가 바쁘면 기다린다고 말하고 (12,000 MiB) 아무것도 안 띄운다" $?
  run g "$START" FAKE_GPU_FILE="$T/g/used"; grep -q '⛔ tmux li2s_s08 가 이미 있다' "$LAST"; say "g2 도는 중에 시작 줄을 또 붙이면 거부" $?
  TMUX_TMPDIR=$T/g/tm tmux rename-session -t =li2s_s08 other; run g "$START" FAKE_GPU_FILE="$T/g/used"; grep -q '⛔ 러너가 아직 돈다 — ~/work/runs/li2s_s08_kgy_run1' "$LAST"; say "g2b tmux 이름이 바뀌었어도 러너가 살아 있으면 거부" $?
  echo 3800 > "$T/g/used"; done_ g 400; [ -e "$(Rof g)/END.txt" ]; say "g3 비면 저절로 시작해 끝까지" $?
}
g_r1() {
  home r1 "$T/base_good.git"; run r1 "$START" FAKE_QE_MODE=e4g_zr8c.nscf=hang; local R i; R=$(Rof r1); for i in $(seq 200); do grep -q 'e4g_zr8c nscf hang' "$T/r1/qe.log" 2>/dev/null && break; sleep 1; done; sleep 2
  run r1 "$PAUSE0"; done_ r1 60; grep -q '^PHASE=J' "$R/PAUSED.txt" && grep -q 'EXIT 로 깨끗이' "$R/PAUSED.txt" && grep -q '^판정 S0-8 잠깐 멈춤' "$R/verdict.txt" && nots r1; say "r1 nscf 도중 잠깐 멈춤 (노트의 줄) — EXIT 로 깨끗이 섬" $?
  run r1 "$UP"; grep -q '⛔ 아직 돌거나 잠깐 멈춤이다' "$LAST"; say "r1a 잠깐 멈춘 런은 올리지 않는다" $?
  TMUX_TMPDIR=$T/r1/tm tmux kill-server 2>/dev/null; run r1 "$START"; grep -q '앞서 돌던 폴더라 이어 돈다' "$LAST"; say "r1b 시작 줄을 다시 → 이어 돈다고 말한다" $?
  done_ r1 400; [ -e "$R/END.txt" ] && grep -q '(SCF 5/5 · nscf 5/5)' "$R/verdict.txt" && [ -e "$R/jobs/zr8c/nscf.out.seg1" ] && [ "$(njob r1 'e4g_zr8c scf')" = 1 ] && [ "$(njob r1 'e4g_zr8c nscf')" = 2 ] && [ "$(njob r1 'e4g_undoped scf')" = 1 ]; say "r1c 그 nscf 만 처음부터 다시 돌고 끝 (SCF 는 다시 안 돈다)" $?
}
g_r2() {
  home r2 "$T/base_good.git"; run r2 "$START" FAKE_QE_MODE=e4g_zr4b.scf=hang; local R i p; R=$(Rof r2); for i in $(seq 200); do grep -q 'e4g_zr4b scf hang' "$T/r2/qe.log" 2>/dev/null && break; sleep 1; done; sleep 2
  p="$(cat "$R/runner.pid" "$R/qe.pid" | tr '\n' ' ')"; kill -9 $p 2>/dev/null; pkill -9 -f "$T/fix/pw.py.*zr4b" 2>/dev/null; for i in $(pgrep -f "$T/fix/pw.py" ); do [ "$(readlink "/proc/$i/cwd")" = "$R/jobs/zr4b" ] && kill -9 "$i"; done; sleep 1; TMUX_TMPDIR=$T/r2/tm tmux kill-server 2>/dev/null
  watch_ r2 | grep -q '표시 없이 사라졌다 (S0-8 노트'; say "r2 러너가 죽으면 watch 가 경고한다" $?
  touch "$R/PAUSE_NOW"      # 러너가 죽은 뒤에 남은 멈춤 요청 — 다시 붙이면 지우고 이어 돌아야 한다
  run r2 "$START"; done_ r2 400; [ -e "$R/END.txt" ] && [ "$(njob r2 'e4g_zr4b scf')" = 2 ] && [ "$(njob r2 'e4g_zr8c nscf')" = 1 ] && [ "$(wc -l < "$T/r2/qe.log")" = 11 ]; say "r2b 시작 줄을 다시 → 남은 멈춤 요청을 치우고 끊긴 SCF 만 다시 돌아 끝" $?
}
g_f() {
  home f "$T/base_good.git"; run f "$START" FAKE_QE_MODE=e4g_zr4b.scf=noconv; local R; R=$(Rof f); done_ f 400
  grep -q '^PHASE=C' "$R/STOPPED.txt" && grep -q '띠틈을 못 읽은 셀 Zr4b' "$R/STOPPED.txt" && grep -q '^판정 S0-8 멈춤 (사용자 결정) (SCF 4/5 · nscf 4/5 · 실패 1)' "$R/verdict.txt" && [ "$(njob f 'e4g_zr4b nscf')" = 0 ] && [ -e "$R/gap_collect/e4_gap.json" ]; say "f1 한 셀의 SCF 가 안 풀리면 그 셀의 nscf 는 건너뛰고 나머지를 돈 뒤 멈춤" $?
  local b q k X H=$T/f/home; b=$(tip f); q=$R/jobs/undoped/scf.out; cp "$R/software.json" "$T/f/sw"; cp "$q" "$T/f/out"
  sed -i "s|{|{\"note\": \"$FHOST\", |;:a;n;ba" "$R/software.json"; run f "$UP"; grep -q '⛔ 올릴 파일에 기계 이름이' "$LAST" && [ "$(tip f)" = "$b" ]; say "f1b 올리기 — 기계 이름이 섞이면 멈춘다" $?
  k=ghp_$(printf 'a%.0s' $(seq 36)); cp "$T/f/sw" "$R/software.json"; sed -i "s|{|{\"note\": \"$k\", |;:a;n;ba" "$R/software.json"; run f "$UP"; grep -q '⛔ 키 꼴 문자열이' "$LAST" && [ "$(tip f)" = "$b" ]; say "f1c 올리기 — 토큰 꼴이 섞이면 멈춘다" $?
  cp "$T/f/sw" "$R/software.json"; echo "     read from $H/x" >> "$q"; run f "$UP"; grep -q '⛔ 압축 파일 안에 홈 경로' "$LAST" && [ "$(tip f)" = "$b" ]; say "f1d 올리기 — 압축한 출력 안의 홈 경로도 잡는다" $?
  cp "$T/f/out" "$q"; echo "     node $FHOST" >> "$q"; run f "$UP"; grep -q '⛔ 압축 파일 안에 기계 이름이' "$LAST" && [ "$(tip f)" = "$b" ]; say "f1e 올리기 — 압축한 출력 안의 기계 이름도 잡는다" $?
  cp "$T/f/out" "$q"
  run f "$UP"; grep -q '^✅ 올렸다 — ' "$LAST" && git --git-dir="$T/f/origin.git" cat-file -e "$(tip f):$OUT/STOPPED.txt"; say "f2 멈춘 런도 올라간다 (멈춘 자리와 같이)" $?
  unpack f; ! g1_ f && grep -q '⛔ .*판정하지 않는다' "$T/f/g1.txt" && [ ! -e "$T/f/g1.json" ]; say "f3 못 읽은 셀이 있는 묶음으로는 g1 을 내지 않는다" $?
}
g_e() {
  home e "$T/base_good.git"; run e "$START" FAKE_QE_MODE=e4g_cui.nscf=error; local R n; R=$(Rof e); done_ e 400; n=$(wc -l < "$T/e/qe.log")
  grep -q '^PHASE=J' "$R/STOPPED.txt" && grep -q 'NSCF_CuI' "$R/STOPPED.txt" && [ "$(njob e 'e4g_se scf')" = 0 ]; say "e1 QE 오류 → 그 자리에서 멈춤 (다음 셀을 시작하지 않는다)" $?
  run e "$START" FAKE_TAR_SLEEP=8; grep -q '⛔ 러너가 멈췄다' "$LAST" && grep -q '같은 오류를 되풀이하지 않는다' "$LAST"; say "e2 시작 줄을 다시 (떠 가기가 느린 기계) → 앞 런의 멈춤이 아니라 새 러너의 까닭을 보여 준다" $?
  done_ e 200; grep -q '같은 오류를 되풀이하지 않는다' "$R/STOPPED.txt" && [ "$(wc -l < "$T/e/qe.log")" = "$n" ]; say "e3 같은 오류를 되풀이하지 않는다 (pw.x 를 다시 안 부른다)" $?
}
g_m() {
  home m "$T/base_good.git"; echo '{"e4g_zr8c": -1.0, "e4g_zr4b": -1.0}' > "$T/m/gap.json"; run m "$START" FAKE_QE_GAP="$T/m/gap.json"; local R X; R=$(Rof m); done_ m 400      # 띠가 겹친 셀 — SCF 와 nscf 둘 다
  [ -e "$R/END.txt" ] && grep -q '^판정 S0-8 기준 채움 (SCF 5/5 · nscf 5/5)' "$R/verdict.txt" && grep -q 'metallic' "$R/gap_collect/e4_gap.json"; say "m1 띠가 겹친 셀 — 실패가 아니라 결과로 받는다" $?
  ! { watch_ m; cat "$LAST" "$R/runner.log" "$R/verdict.txt"; } | grep -qiE 'metal|금속|띠틈[^셀]*[0-9]\.[0-9]'; say "m2 그 사실과 띠틈 값이 watch · 시작 화면 · 러너 화면에 안 나온다" $?
  run m "$UP"; unpack m; grep -q '^✅ 올렸다 — ' "$LAST" && g1_ m && grep -q '^  G1: pass' "$T/m/g1.txt"; say "m3 올린 묶음으로 g1 까지 간다" $?
  home m4 "$T/base_good.git"; run m4 "$START" FAKE_QE_MODE=e4g_zr8c.nscf=metal; R=$(Rof m4); done_ m4 400; grep -q '^판정 S0-8 멈춤 (사용자 결정) (SCF 5/5 · nscf 4/5 · 실패 1)' "$R/verdict.txt" && grep -q '다른 밀도를 읽었거나' "$R/gap_collect/e4_gap.json"; say "m4 nscf 만 겹치면 (제 SCF 와 Γ 점이 다르면) 결과로 받지 않는다" $?
}

echo "== 가짜 kgy 시험 — git $(PATH="$T/bin:$PATH" git --version | cut -d' ' -f3) · 스크립트 ${SCR_REAL:0:12}…"
GROUPS_=${ONLY:-s p n l g r1 r2 f e m}; n=0
for g in $GROUPS_; do ( "g_$g" > "$T/res/$g" 2>&1; gone "$g" "$g"{1..5} ) & n=$((n + 1)); while [ "$(jobs -rp | wc -l)" -ge "${PAR:-4}" ]; do sleep 1; done; done; wait
for g in $GROUPS_; do cat "$T/res/$g"; done
OK=$(cat "$T"/res/* | grep -c '^  ✓ '); FAIL=$(cat "$T"/res/* | grep -c '^  ✗ ')
echo "합계: $OK 통과 · $FAIL 실패"; [ "$FAIL" = 0 ] && [ "$OK" -gt 0 ]
