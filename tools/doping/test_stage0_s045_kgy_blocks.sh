#!/usr/bin/env bash
# =============================================================================
# test_stage0_s045_kgy_blocks.sh — Li₂S 양극 도핑 0 단계 · kgy S0-4 (DFT E4 이온 이완 4) · S0-5 (DFT NEB 두 경로) 블록 가짜 HOME 시험
#
#   블록 = kb/projects/li2s_stage0_s045_kgy_blocks_2026_12_17.md 의 '## 블록 S0-4' · '## 블록 S0-5' · '## watch 한 줄' · '## 잠깐 멈춤' (둘) ·
#          '## 회수 블록 S0-4' · '## 회수 블록 S0-5' · '### 푸시만 다시 S0-4 · S0-5' 와 '## 다시 붙는 법' 의 두 줄 (fix-tail · 누출 정리) — 노트에서 그대로 꺼낸다
#   bash tools/doping/test_stage0_s045_kgy_blocks.sh       # 구조 + 양성 + 음성 (십여 분 — 가짜 QE · tmux · git)
#   ONLY="n1 gq" (일부만)  VERBOSE=1 (블록 출력)  KEEP=1 (임시 폴더 남김)  PY_TEST=<numpy·scipy·ase python>
#   RUNNER_MUTANTS=1 bash tools/doping/test_stage0_s045_kgy_blocks.sh   # 러너 J · CHECK 지킴 줄 깨기 — 줄 하나씩 깬 러너로 해당 시험을 돌려 빨강이어야 한다 (러너 --selftest 가 못 닿는 곳)
#   ONLY 이름: n1 n2 n3 nwe n5 · gq (g1–g11 · gm1–gm11 — 블록 ① GPU 문) · grun (러너 GPU 문 — 둘째 표본 메모리 넘음 · QE 안 띄움) ·
#     p (S0-4 끝까지 → watch → 회수 · 푸시 → 푸시만 다시 → S0-5 끝까지 → 회수 · 푸시) · f1 (failed 셋 → C 멈춤 → 다시 붙여도 C → 멈춘 런 회수) ·
#     f2 (QE 메모리 오류 → J 멈춤 → 다시 붙여도 멈춤) · r1 (이 잡 끝나고 멈춤) · r2 (지금 멈춤 · EXIT → restart) · r3 (tmux 닫음 · 신호 → EXIT → restart) ·
#     r4 (러너 · QE 가 표시 없이 죽음 → 처음부터) · c1 (비용 상한 — 잡 전 · 도는 중 EXIT → 상한 올려 이어 돎) · smp (도는 동안 표본 실패 기록)
#   (fix-tail · 누출 정리 줄은 p 안에서)
#
# 대역 (가짜): pw.x · neb.x (구동기 _fake_qe_main — QE 7.4.1 꼴 줄 · 걸음마다 EXIT 를 보면 깨끗이 멈춤 (255) · save · .path · 상 PW.out ·
#   FAKE_QE_MODE · FAKE_NEB_MODE · FAKE_QE_SP · FAKE_QE_DT · FAKE_QE_NSCF · FAKE_QE_LOG) · mpirun · ldd (libmpi · CUDA) · hostname ·
#   nvidia-smi (FAKE_GPU_USED · FAKE_GPU_APPS_MODE = ok | restricted | restricted_err | restricted_blank | restricted_rc2 | other | hang ·
#   FAKE_GPU_SAMPLES = 표본 차례 ('|' 로 나눔 · 끝나면 마지막 · RC<n> = 종료 n) · FAKE_GPU_CTR = 그 셈 파일 · FAKE_GPU_FAILFILE = 있으면 표본 조회 종료 124) ·
#   sleep (FAKE_SLEEP_FAIL=1 이면 'sleep 5' 만 실패) · fairchem-core 2.21.0 · ase 3.29.0 판 메타데이터 ·
#   S0 원자료 (_fake_s0_src + _fake_s0_se) · S0-3 원자료 (_fake_s03_raw — 장난감으로 S0-3 을 끝까지 돌린 묶음).
# 진짜: li2s_stage0_run.py · run_li2s_stage0_kgy.sh · watch_li2s_stage0.sh · li2s_screen.py · build_neb_inputs.py · tmux · flock · git (가짜 원격 · 실제 push).
# 바꾸는 것: 블록 · 줄의 봉인 해시 · 매니페스트 지문 · 원자료 지문 둘 · 계획 해시 둘 — 가짜 체크포인트로 다시 봉인한 매니페스트 · 장난감 원자료라서.
#   나머지 지문 열셋은 노트 그대로 작업 폴더 파일과 대조한다 (노트 지문이 낡으면 양성이 빨강).
#
# 핀 (12-23): 도구 · 매니페스트 · 카드 · 결정 원장 · MP 껍질은 작업 폴더가 아니라 S0-4 · S0-5 블록 지문이 박은 커밋 (S045_PIN · 기본 d5a95ab73) 에서 git archive 로 꺼낸다 —
#   S0-6 · S0-7 이 같은 러너 · 감시를 넓혀 지문이 바뀌었다 (S0-4 · S0-5 는 회수 끝 · 블록은 그 판에서만 돈다 · S0-1 · S0-3 시험과 같은 꼴).
#
# ⛔ 이 도구가 못 하는 것
#   · 진짜 QE (relax · neb.x 의 수렴 · 시간 · 메모리 · EXIT 처리 · 문구) · kgy 의 ldd 꼴 · 진짜 nvidia-smi 출력을 확인하지 못한다 (전부 대역).
#   · 블록의 배관 · 지킴 줄 · 멈춤 자리 · 이어 돌기 · 회수 묶음 · 누출 검사 · 푸시까지만 본다.
#   · 진짜 저장소 · 진짜 원격에는 쓰지 않는다 (작업 폴더 파일을 복사한 시험 원격 · 홈 · worktree 는 전부 임시 폴더 안).
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=$REPO/kb/projects/li2s_stage0_s045_kgy_blocks_2026_12_17.md
BR=claude/friendly-meitner-lldvar
M=db/inputs/li2s_cathode_doping_stage0_2026_12_08
CARD=db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json
SHELLM=db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json
KREL=db/raw/li2s_cathode_doping_stage0_2026_12_16/kgy_s0
K3REL=db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s03
O4=db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s04
O5=db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s05
FHOST=kgy-fake-host
PIN=${S045_PIN:-d5a95ab73}   # S0-4 · S0-5 블록 지문이 박은 도구 판
PIN_FULL=$(git -C "$REPO" rev-parse -q --verify "$PIN^{commit}" 2>/dev/null) || { echo "⛔ 핀 판 $PIN 이 저장소 히스토리에 없다 (얕은 복제?) — S045_PIN"; exit 2; }

if [ "${RUNNER_MUTANTS:-0}" = 1 ]; then
  RUNF=$(mktemp) && git -C "$REPO" show "$PIN_FULL:tools/doping/run_li2s_stage0_kgy.sh" > "$RUNF" || exit 2
  MN=(); MO=(); MW=(); MC=()
  mut() { MN+=("$1"); MO+=("$2"); MW+=("$3"); MC+=("$4"); }   # 이름 · 옛 글 (러너에 꼭 한 번) · 새 글 · 빨개져야 할 시험
  mut "CHECK GPU 문이 먼저 (빈 입력 머리 전)" '  gpu_wait   # GPU 문이 먼저' '  true   # GPU 문이 먼저' grun
  mut "GPU 줄 없으면 끊음" '      if _no_gpu_line "$DIR" "$OUT" "$BIN"; then' '      if false; then' f1
  mut "첫 SCF ≠ S0-2 면 끊음" '5) HOW="첫 SCF ≠ S0-2 단일점 — 끊음"; kill_qe; break;;' '5) ;;' f1
  mut "비용 상한 (잡 전)" '    [ "$USED" -lt "$CAP_S" ] || stop' '    true || stop' c1
  mut "비용 상한 (도는 중 EXIT)" '[ $(( USED + now - T0 )) -ge "$CAP_S" ]; }; then' 'false; }; then' c1
  mut "지금 멈춤 (PAUSE_NOW → EXIT)" '      if [ -z "$EXITED" ] && { [ -e "$R/PAUSE_NOW" ] ||' '      if [ -z "$EXITED" ] && { false ||' r2
  mut "신호 → EXIT (on_sig)" '    mkdir -p "$DIR/tmp" && touch "$DIR/$PREFIX.EXIT" "$DIR/tmp/$PREFIX.EXIT"' '    true' r3
  mut "QE 제 세션 (setsid · pw)" 'exec setsid "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$PWX"' 'exec "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$PWX"' r3
  red=0; green=()
  for x in "${!MN[@]}"; do
    name=${MN[$x]}; old=${MO[$x]}; new=${MW[$x]}; case=${MC[$x]}
    n=$(grep -cF -- "$old" "$RUNF")
    if [ "$n" != 1 ]; then echo "  ⛔ 깰 글이 러너에 꼭 한 번 있어야 한다 ($n): $name"; green+=("$name (대상 $n)"); continue; fi
    t0=$SECONDS
    MUT_RUNNER_OLD="$old" MUT_RUNNER_NEW="$new" ONLY="$case" RUNNER_MUTANTS=0 bash "$0" > "${TMPDIR:-/tmp}/s045mut.$$.log" 2>&1; rc=$?
    if [ "$rc" != 0 ] && grep -q '^합계: .* [1-9][0-9]* 실패' "${TMPDIR:-/tmp}/s045mut.$$.log"; then
      red=$((red + 1)); echo "  빨강 $name ($case · $((SECONDS - t0)) 초 · $(grep -m1 '  ✗ ' "${TMPDIR:-/tmp}/s045mut.$$.log" | cut -c1-90))"
    else green+=("$name"); echo "  ⛔초록 $name ($case · rc $rc)"; tail -n 3 "${TMPDIR:-/tmp}/s045mut.$$.log" | sed 's/^/      | /'; fi
  done
  rm -f "${TMPDIR:-/tmp}/s045mut.$$.log"
  echo "러너 깨기: ${red}/${#MN[@]} 빨강${green[*]:+ · 초록 ${green[*]}}"
  [ "${#green[@]}" = 0 ]; exit $?
fi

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
KS3_REAL=$(sha256sum < "$REPO/$K3REL/SHA256SUMS" | cut -c1-64)

blk() {  # blk '<제목 앞부분>' [n 번째 bash 묶음]
  awk -v h="$1" -v n="${2:-1}" 'index($0, h) == 1 {f=1; next} f && /^## / {exit}
       f && /^```bash$/ {k++; if (k == n) {b=1}; next} b && /^```$/ {exit} b {print}' "$DOC"
}
B4_0=$(blk '## 블록 S0-4'); B5_0=$(blk '## 블록 S0-5'); BW_0=$(blk '## watch 한 줄'); BPA_0=$(blk '## 잠깐 멈춤' 1); BPN_0=$(blk '## 잠깐 멈춤' 2)
BC4_0=$(blk '## 회수 블록 S0-4'); BC5_0=$(blk '## 회수 블록 S0-5'); BP4_0=$(blk '### 푸시만 다시 S0-4'); BP5_0=$(blk '### 푸시만 다시 S0-5')
FIXT_0=$(grep -a -A2 '잘린 마지막 줄' "$DOC" | grep -a 'fix-tail' | sed -n 's/^[^`]*`\([^`]*\)`.*/\1/p' | head -1)
CLEAN_0=$(grep -a '회수 블록이 ④ 누출에서 멈춤' "$DOC" | sed -n 's/.*다시 돌리기 전에 `\([^`]*\)`.*/\1/p' | head -1)
P4_REAL=$(printf '%s\n' "$B4_0" | sed -n 's/.*; P4=\([0-9a-f]\{64\}\)$/\1/p' | head -1)
P5_REAL=$(printf '%s\n' "$B5_0" | sed -n 's/.*; P5=\([0-9a-f]\{64\}\)$/\1/p' | head -1)
for v in B4_0 B5_0 BW_0 BPA_0 BPN_0 BC4_0 BC5_0 BP4_0 BP5_0 FIXT_0 CLEAN_0 P4_REAL P5_REAL; do
  [ -n "${!v}" ] || { echo "⛔ 노트에서 블록 · 줄을 못 꺼냈다: $v ($DOC)"; exit 2; }
done

T=$(mktemp -d "${TMPDIR:-/tmp}/s045kgy.XXXXXX")
CASES=()
cleanup() {
  local c rp f
  for c in "${CASES[@]}"; do
    TMUX_TMPDIR=$T/$c/tm tmux kill-server >/dev/null 2>&1
    for f in "$T/$c"/home/work/runs/*/runner.pid "$T/$c"/home/work/runs/*/qe.pid; do
      [ -e "$f" ] || continue
      rp=$(cat "$f" 2>/dev/null); [ -n "$rp" ] && kill "$rp" 2>/dev/null
    done
  done
  if [ "${KEEP:-0}" = 1 ]; then echo "  (임시 폴더 남김: $T)"; else rm -rf "$T"; fi
}
trap cleanup EXIT
mkdir -p "$T/bin" "$T/binsleep" "$T/tmp" "$T/fixture" "$T/stub/fc/fairchem_core-2.21.0.dist-info" "$T/stub/fc/ase-3.29.0.dist-info" \
         "$T/fakempi/lib" "$T/fakempi/bin" "$T/fakecuda/lib"

# ---------------------------------------------------------------- 대역 (판 메타데이터 · nvidia-smi · ldd · mpirun · sleep · hostname · QE)
printf 'Metadata-Version: 2.1\nName: fairchem-core\nVersion: 2.21.0\n' > "$T/stub/fc/fairchem_core-2.21.0.dist-info/METADATA"
printf 'Metadata-Version: 2.1\nName: ase\nVersion: 3.29.0\n' > "$T/stub/fc/ase-3.29.0.dist-info/METADATA"
: > "$T/fakempi/lib/libmpi.so.40"; : > "$T/fakecuda/lib/libcufft.so.11"
cat > "$T/bin/nvidia-smi" <<'EOF'
#!/usr/bin/env bash
u=${FAKE_GPU_USED:-500}
case "$*" in
  *query-gpu=memory.used,memory.total*) echo "$u, 24576" ;;
  *query-gpu=memory.used,utilization.gpu*)
    [ -n "${FAKE_GPU_FAILFILE:-}" ] && [ -e "$FAKE_GPU_FAILFILE" ] && exit 124
    f=${FAKE_GPU_CTR:-}; n=0; [ -n "$f" ] && n=$(cat "$f" 2>/dev/null); n=${n:-0}; [ -n "$f" ] && echo $((n + 1)) > "$f"
    IFS='|' read -r -a v <<< "${FAKE_GPU_SAMPLES:-$u, 5\n}"; i=$(( n < ${#v[@]} ? n : ${#v[@]} - 1 ))
    case "${v[$i]}" in RC*) exit "${v[$i]#RC}";; esac; printf '%b' "${v[$i]}" ;;
  *query-gpu=memory.used*) echo "$u" ;;
  *query-compute-apps*)
    case "${FAKE_GPU_APPS_MODE:-ok}" in
      restricted) echo "Process-level GPU information is restricted."; exit 1 ;;
      restricted_err) echo "Process-level GPU information is restricted." >&2; exit 1 ;;
      restricted_blank) printf 'Process-level GPU information is restricted.\n\n'; exit 1 ;;
      restricted_rc2) echo "Process-level GPU information is restricted."; exit 2 ;;
      other) echo "Failed to initialize NVML: Unknown Error"; exit 1 ;;
      hang) sleep 30 ;;
      *) true ;;
    esac ;;
  *) echo "fake nvidia-smi" ;;
esac
EOF
cat > "$T/bin/ldd" <<EOF
#!/usr/bin/env bash
f=\${@: -1}
[ -e "\$f" ] || { echo "ldd: \$f: No such file or directory" >&2; exit 1; }
printf '\tlibmpi.so.40 => $T/fakempi/lib/libmpi.so.40 (0x00007f0000000001)\n'
[ "\${FAKE_LDD_NOCUDA:-0}" = 1 ] || printf '\tlibcufft.so.11 => $T/fakecuda/lib/libcufft.so.11 (0x00007f0000000002)\n'
printf '\tlibc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x00007f0000000006)\n'
EOF
cat > "$T/fakempi/bin/mpirun" <<'EOF'
#!/usr/bin/env bash
[ -n "${OPAL_PREFIX:-}" ] || { echo "fake mpirun: OPAL_PREFIX 없음" >&2; exit 3; }
a=("$@"); i=0
while [ $i -lt ${#a[@]} ]; do case "${a[$i]}" in --oversubscribe) i=$((i + 1));; -np) i=$((i + 2));; *) break;; esac; done
exec "${a[@]:$i}"
EOF
cat > "$T/binsleep/sleep" <<'EOF'
#!/usr/bin/env bash
[ "${FAKE_SLEEP_FAIL:-0}" = 1 ] && [ "${1:-}" = 5 ] && { echo "sleep: 가짜 실패" >&2; exit 1; }
exec /bin/sleep "$@"
EOF
cat > "$T/bin/hostname" <<EOF
#!/usr/bin/env bash
case "\${1:-}" in -I) echo "10.20.30.40 ";; *) echo "$FHOST";; esac
EOF
chmod +x "$T/bin/nvidia-smi" "$T/bin/ldd" "$T/fakempi/bin/mpirun" "$T/binsleep/sleep" "$T/bin/hostname"

# ---------------------------------------------------------------- 시험 원격 (작업 폴더 파일 · 매니페스트 다시 봉인 · 장난감 원자료 둘)
printf 'fake uma-s-1p1 checkpoint bytes (stage0 kgy S0-4/S0-5 block test)\n' > "$T/fixture/uma.pt"
FAKE_CK=$(sha256sum < "$T/fixture/uma.pt" | cut -c1-64)
SEED=$T/seed_good
mkdir -p "$SEED"
mkdir -p "$T/pin"
git -C "$REPO" archive "$PIN_FULL" -- tools/doping tools/sei tools/cascade tools/lib "$M" "$CARD" db/governance/decisions.json "$SHELLM" .gitignore | tar -xf - -C "$T/pin" \
  && cp -a "$T/pin/." "$SEED/" || { echo "⛔ 시험 씨앗 만들기 실패"; exit 2; }
RUN_REAL=$(sha256sum < "$T/pin/tools/doping/run_li2s_stage0_kgy.sh" | cut -c1-64)
if [ -n "${MUT_RUNNER_OLD:-}" ]; then   # 러너 깨기 (RUNNER_MUTANTS 하위 실행) — 씨앗의 러너만 바꾼다 · 블록의 러너 지문은 sub() 가 바꾼 러너 것으로
  "$PY_BIN" -c 'import sys,os; p=sys.argv[1]; s=open(p,encoding="utf-8").read(); o=os.environ["MUT_RUNNER_OLD"]; n=os.environ["MUT_RUNNER_NEW"]
assert s.count(o) == 1, ("깰 글", s.count(o)); open(p,"w",encoding="utf-8").write(s.replace(o, n))' "$SEED/tools/doping/run_li2s_stage0_kgy.sh" \
    || { echo "⛔ 러너 깨기 적용 실패"; exit 2; }
  echo "  (러너 깨기: $(printf '%s' "$MUT_RUNNER_OLD" | head -1 | cut -c1-60) …)"
fi
RUN_SEED=$(sha256sum < "$SEED/tools/doping/run_li2s_stage0_kgy.sh" | cut -c1-64)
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
GEN=$("$PY_BIN" -B - "$SEED" "$M" "$KREL" "$K3REL" <<'PY'
import json, os, sys
seed, M, krel, k3rel = sys.argv[1:5]
sys.path.insert(0, seed + '/tools/doping')
import li2s_stage0_run as D, li2s_screen as S
seal = S._load(f'{seed}/{M}/manifest.json')['seal']['sha256']
ctx = D.load_context(seal)
toy = D._ToyHop()
D._fake_s0_src(ctx, f'{seed}/{krel}', toy, zr_lower='8c')
ks = D._fake_s0_se(ctx, f'{seed}/{krel}', toy)
ks3 = D._fake_s03_raw(ctx, f'{seed}/{krel}', ks, f'{seed}/{k3rel}', toy)
ds = D.dft_settings(ctx)
src = D.load_src_e4(ctx, f'{seed}/{krel}', ks)
p4 = D.dft_plan_s04(ctx, ds, src)
s3 = D.load_s03_raw(ctx, src, f'{seed}/{k3rel}', ks3)
p5 = D.dft_plan_s05(ctx, ds, src, s3, D._plan_sha(p4))
sp = {j['prefix']: j['sp_dft_eV'] for j in p4['jobs'] if j.get('sp_dft_eV') is not None}
json.dump(sp, open(os.path.join(os.path.dirname(seed), 'fixture', 'sp.json'), 'w'))
print(seal, ks, ks3, D._plan_sha(p4), D._plan_sha(p5), s3['pick']['hops']['Zr']['family'])
PY
) || { echo "⛔ 장난감 원자료 만들기 실패"; exit 2; }
read -r FAKE_SEAL FAKE_KS FAKE_KS3 FAKE_P4 FAKE_P5 ZFAM <<<"$GEN"
FAKE_MAN=$(sha256sum < "$SEED/$M/manifest.json" | cut -c1-64)
cat > "$T/fixture/fake_qe.py" <<EOF
import sys
sys.path.insert(0, '$SEED/tools/doping')
import li2s_stage0_run as D
sys.exit(D._fake_qe_main(sys.argv[1:]))
EOF
for b in pw neb; do
  printf '#!/usr/bin/env bash\n[ "${OMP_NUM_THREADS:-}" = 1 ] || { echo "libgomp: TODO"; exit 1; }\nexec %s -B %s %s "$@"\n' "$PY_BIN" "$T/fixture/fake_qe.py" "$b" > "$T/fixture/$b.x"
  chmod +x "$T/fixture/$b.x"
done

mk_base() {  # mk_base <bare 경로> <good|tamper|k3tamp> — 씨앗을 복사해 (변형 뒤) 커밋 · bare 로
  local S=$T/seed_$2
  if [ "$2" != good ]; then rm -rf "$S"; cp -a "$SEED" "$S"; fi
  case "$2" in
    tamper) "$PY_BIN" -c 'import json,sys; p=sys.argv[1]; m=json.load(open(p)); m["enumeration"]["tampered_after_seal"]=True; open(p,"w").write(json.dumps(m, ensure_ascii=False, indent=1)+"\n")' "$S/$M/manifest.json" ;;
    k3tamp) "$PY_BIN" -c 'import json,sys; p=sys.argv[1]; e=json.load(open(p)); e["g0_6_pick"]["hops"]["CuI"]["final_geometry_hash"]="0"*64; open(p,"w").write(json.dumps(e, ensure_ascii=False, indent=1)+"\n")' "$S/$K3REL/neb_collect/e3.json"
            ( cd "$S/$K3REL" && find . -type f ! -name SHA256SUMS | sed 's|^\./||' | LC_ALL=C sort | xargs sha256sum > SHA256SUMS ) ;;
  esac
  rm -rf "$S/.git"; find "$S" -name __pycache__ -type d -prune -exec rm -rf {} +
  git -C "$S" init -q -b "$BR" && git -C "$S" add -A \
    && git -C "$S" -c user.name=t -c user.email=t@t -c commit.gpgsign=false commit -q -m "stage0 kgy S0-4/S0-5 block test base ($2)" || return 1
  git clone -q --bare "$S" "$1"
}
mk_base "$T/base_good.git" good || { echo "⛔ 시험 원격 만들기 실패"; exit 2; }
for v in tamper k3tamp; do mk_base "$T/base_$v.git" $v || { echo "⛔ 시험 원격 ($v) 만들기 실패"; exit 2; }; done
TAMP_MAN=$(sha256sum < "$T/seed_tamper/$M/manifest.json" | cut -c1-64)
K3TAMP_KS3=$(sha256sum < "$T/seed_k3tamp/$K3REL/SHA256SUMS" | cut -c1-64)

sub() {  # sub <글> [매니페스트 지문] [S0-3 지문] — 진짜 봉인 · 지문 · 계획 해시를 시험 값으로 (다른 글자는 그대로)
  local b=$1 man=${2:-$FAKE_MAN} k3=${3:-$FAKE_KS3}
  b=${b//$SEAL_REAL/$FAKE_SEAL}; b=${b//$MAN_REAL/$man}; b=${b//$RUN_REAL/$RUN_SEED}; b=${b//$KS_REAL/$FAKE_KS}; b=${b//$KS3_REAL/$k3}; b=${b//$P4_REAL/$FAKE_P4}; b=${b//$P5_REAL/$FAKE_P5}
  printf '%s' "$b"
}
B4=$(sub "$B4_0"); B5=$(sub "$B5_0"); BC4=$(sub "$BC4_0"); BC5=$(sub "$BC5_0"); BP4=$(sub "$BP4_0"); BP5=$(sub "$BP5_0"); FIXT=$(sub "$FIXT_0"); CLEAN=$(sub "$CLEAN_0")
B4_TAMP=$(sub "$B4_0" "$TAMP_MAN")
B5_K3T=$(sub "$B5_0" "$FAKE_MAN" "$K3TAMP_KS3")
B4_P4X=$(printf '%s' "$B4" | sed "s/; P4=$FAKE_P4\$/; P4=$(printf '%064d' 0)/")   # ⑤ 에서 멈추게 (① 시험용 — 러너 안 띄움)
B4_CAP100=$(printf '%s' "$B4" | sed 's/^CAP_GPUH=40 /CAP_GPUH=100 /')
WATCH_CMD=$(printf '%s\n' "$BW_0" | sed -n "s/^watch -n 30 '\(.*\)'\$/\1/p")
WATCH5_CMD=${WATCH_CMD/li2s_s04_kgy_run1/li2s_s05_kgy_run1}
BPA5=${BPA_0/li2s_s04_kgy_run1/li2s_s05_kgy_run1}

# ---------------------------------------------------------------- 홈 · 블록 돌리기
mkpy() {  # mkpy <경로> — 판 메타데이터 대역을 앞에 둔 python
  mkdir -p "$(dirname "$1")"
  printf '#!/usr/bin/env bash\nexport PYTHONPATH=%s\nexec %s "$@"\n' "$T/stub/fc" "$PY_BIN" > "$1"
  chmod +x "$1"
}
mk_home() {  # mk_home <case> <원격 bare>
  local C=$T/$1; local H=$C/home
  CASES+=("$1")
  mkdir -p "$C/tm" "$H/work/runs" "$H/apps/qe-7.4.1-gpu/bin"
  chmod 700 "$C/tm"
  git clone -q --bare --shared "$2" "$C/origin.git" || return 9
  git clone -q --shared --no-checkout "$C/origin.git" "$H/Yonghoon-DEM-DFT" || return 9
  git -C "$H/Yonghoon-DEM-DFT" worktree add -q --detach --no-checkout "$H/lldvar" HEAD || return 9   # kgy 꼴 — ~/lldvar 는 linked worktree
  mkpy "$H/apps/miniforge3/envs/uma/bin/python"
  cp "$T/fixture/pw.x" "$T/fixture/neb.x" "$H/apps/qe-7.4.1-gpu/bin/"
  printf '[user]\n\tname = kgy test\n\temail = k@t\n[commit]\n\tgpgsign = false\n' > "$H/.gitconfig"
}
newout() { local n; n=$(find "$1" -maxdepth 1 -name 'out*.txt' 2>/dev/null | wc -l); echo "$1/out$((n + 1)).txt"; }
run() {  # run <case> <글> [ENV=값 ...] — 블록을 가짜 HOME 에서 (env -i · 노트 글자 그대로 · 러너 환경은 tmux 서버가 물려받는다)
  local cid=$1 b=$2; shift 2
  local C=$T/$cid
  LAST_OUT=$(newout "$C"); LAST_C=$C; LAST_H=$C/home
  ( cd "$C/home" && env -i HOME="$C/home" PATH="$T/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 LC_ALL=C.UTF-8 GIT_CONFIG_NOSYSTEM=1 \
      TMPDIR="$T/tmp" TMUX_TMPDIR="$C/tm" GPU_POLL=1 GPU_WAIT_MAX=5 QE_POLL=1 EXIT_WAIT=20 SIG_WAIT=15 GPU_UTIL_GAP=0 GPU_SAMPLE_EVERY=1 \
      FAKE_QE_DT=0.05 FAKE_QE_SP="$T/fixture/sp.json" FAKE_QE_LOG="$C/qe.log" FAKE_GPU_CTR="$C/gpu.ctr" "$@" bash -c "$b" ) > "$LAST_OUT" 2>&1
  LAST_RC=$?
  if [ "${VERBOSE:-0}" = 1 ]; then echo "--- $cid (rc=$LAST_RC) ---"; cat "$LAST_OUT"; fi
  return 0
}
tm() { local cid=$1; shift; TMUX_TMPDIR=$T/$cid/tm tmux "$@"; }
R4of() { echo "$T/$1/home/work/runs/li2s_s04_kgy_run1"; }
R5of() { echo "$T/$1/home/work/runs/li2s_s05_kgy_run1"; }
Wof() { echo "$T/$1/home/work/wt_li2s_s0"; }
wait_done() {  # wait_done <R> <초> — END · STOPPED · PAUSED 가 생기고 러너 PID 가 죽을 때까지
  local R=$1 lim=$2 i=0 rp
  while [ "$i" -lt "$lim" ]; do
    if [ -e "$R/END.txt" ] || [ -e "$R/STOPPED.txt" ] || [ -e "$R/PAUSED.txt" ]; then
      rp=$(cat "$R/runner.pid" 2>/dev/null)
      { [ -z "$rp" ] || ! kill -0 "$rp" 2>/dev/null; } && return 0
    fi
    sleep 1; i=$((i + 1))
  done
  return 1
}
wait_file() { local i; for i in $(seq "$2"); do [ -e "$1" ] && return 0; sleep 0.5; done; return 1; }
wait_grep() { local i; for i in $(seq "$3"); do grep -aq "$2" "$1" 2>/dev/null && return 0; sleep 0.5; done; return 1; }
nosession() { ! tm "$1" has-session -t "${2:-li2s_s04}" 2>/dev/null; }
all_dead() { local f p; for f in "$1/runner.pid" "$1/qe.pid"; do [ -e "$f" ] || continue; p=$(cat "$f"); kill -0 "$p" 2>/dev/null && return 1; done; return 0; }
last_mark() { grep -a '^== ' "$1" | tail -n 1; }
jstate() { grep -a "\"job\": \"$2\"" "$1/jobs.jsonl" 2>/dev/null | sed -n 's/.*"state": "\([a-z]*\)".*/\1/p' | tail -1; }

# ---------------------------------------------------------------- 판정
OK=0; FAIL=0
want() { [ -z "${ONLY:-}" ] && return 0; case " $ONLY " in *" $1 "*) return 0;; *) return 1;; esac; }
say() { if [ "$2" = 0 ]; then OK=$((OK + 1)); echo "  ✓ $1"; else FAIL=$((FAIL + 1)); echo "  ✗ $1"; [ "${VERBOSE:-0}" = 1 ] || { [ -n "${LAST_OUT:-}" ] && tail -n 6 "$LAST_OUT" | sed 's/^/      | /'; }; fi; }
tip() { git --git-dir="$1" rev-parse -q --verify "refs/heads/$BR" 2>/dev/null; }
neg() {  # neg <기대 마지막 '==' 줄 앞부분> <기대 무늬 (grep -E)>
  grep -aq '⛔' "$LAST_OUT" || return 1
  grep -aqE "$2" "$LAST_OUT" || return 1
  case "$(last_mark "$LAST_OUT")" in "$1"*) ;; *) return 1;; esac
  ! grep -aq '^== 끝' "$LAST_OUT"
}

echo "== 구조 — 노트에서 꺼낸 블록"
case "$(printf '%s\n' "$B4_0" | head -1)$(printf '%s\n' "$B5_0" | head -1)" in
  'set +H; echo "kgy — GPU run'*'CPU 는 검사만'*'run 아님'*'set +H; echo "kgy — GPU run'*'CPU 는 검사만'*'run 아님'*) say "s01 S0-4 · S0-5 첫 줄이 GPU run · CPU 검사 범위 (run 아님) 를 먼저 말한다" 0;;
  *) say "s01 첫 줄" 1;; esac
case "$(printf '%s\n' "$BC4_0" | head -1)$(printf '%s\n' "$BC5_0" | head -1)" in
  'set +H; echo "kgy — 회수: 검사용'*'run 아님'*'set +H; echo "kgy — 회수: 검사용'*'run 아님'*) say "s02 회수 둘 첫 줄이 '검사용 … run 아님' 을 먼저 말한다" 0;; *) say "s02 회수 첫 줄" 1;; esac
( cd "$T/pin" && printf '%s\n' "$B4_0" | grep -aoE '"[0-9a-f]{64}  [^"]+"' | tr -d '"' | sed 's|\$M/|'"$M"'/|' | sha256sum -c --quiet - ) >/dev/null 2>&1 \
  && ( cd "$T/pin" && printf '%s\n' "$B5_0" | grep -aoE '"[0-9a-f]{64}  [^"]+"' | tr -d '"' | sed 's|\$M/|'"$M"'/|' | sha256sum -c --quiet - ) >/dev/null 2>&1
say "s03 지문 열넷 (S0-4 · S0-5 같은 도구 열 + 카드 · 매니페스트 · PP · MP 껍질) = 핀 판 ($PIN) 파일" $?
{ [ "$(printf '%s\n' "$B4_0" | grep -acE '"[0-9a-f]{64}  [^"]+"')" = 14 ] && [ "$(printf '%s\n' "$B4_0" | grep -acF '"$KS  $K/SHA256SUMS"')" = 1 ] \
  && [ "$(printf '%s\n' "$B5_0" | grep -acE '"[0-9a-f]{64}  [^"]+"')" = 14 ] && [ "$(printf '%s\n' "$B5_0" | grep -acF '"$KS3  $K3/SHA256SUMS"')" = 1 ] \
  && ! grep -aq '@@' "$DOC"; }
say "s04 지문 줄 — S0-4 열다섯 (+ KS) · S0-5 열여섯 (+ KS · KS3) · 자리표시 없음" $?
{ [ "$(printf '%s\n' "$B4_0" | grep -c "SEAL=$SEAL_REAL;")" = 1 ] && [ "$(printf '%s\n' "$B4_0" | grep -c "KS=$KS_REAL;")" = 1 ] \
  && [ "$(printf '%s\n' "$B5_0" | grep -c "KS3=$KS3_REAL;")" = 1 ] && [ "$(printf '%s\n' "$B5_0" | grep -c "P4=$P4_REAL;")" = 1 ] \
  && printf '%s\n' "$B4_0" | grep -qF 'dft-plan --expect-seal $SEAL --stage S04 --src $W/$K --src-sums $KS --expect-plan $P4' \
  && printf '%s\n' "$B4_0" | grep -qF 'MODE=S04 PY=$PY PWX=$PWX SEAL=$SEAL SRC=$K SRC_SUMS=$KS EXPECT_PLAN=$P4 CAP_GPUH=$CAP_GPUH' \
  && printf '%s\n' "$B5_0" | grep -qF 'dft-plan --expect-seal $SEAL --stage S05 --src $W/$K --src-sums $KS --s03 $W/$K3 --s03-sums $KS3 --plan4 $P4 --s04-run $R4 --expect-plan $P5' \
  && printf '%s\n' "$B5_0" | grep -qF 'MODE=S05 PY=$PY PWX=$PWX NEBX=$NEBX SEAL=$SEAL SRC=$K SRC_SUMS=$KS SRC3=$K3 SRC3_SUMS=$KS3 PLAN4=$P4 S04_RUN=$R4 EXPECT_PLAN=$P5 CAP_GPUH=$CAP_GPUH' \
  && [ "$(printf '%s\n' "$B4_0" | grep -c '^CAP_GPUH=40   # 비용 상한 (GPU-h) — 사용자 12-17 결정 (D-2026-12-17-li2s-cathode-doping-amend2-stage0-gpuh)')" = 1 ] \
  && [ "$(printf '%s\n' "$B5_0" | grep -c '^CAP_GPUH=150   # 비용 상한 (GPU-h) — 사용자 12-17 결정 (D-2026-12-17-li2s-cathode-doping-amend2-stage0-gpuh)')" = 1 ]; }
say "s05 블록이 봉인 · 원자료 지문 둘 · 계획 해시 둘 · 비용 상한 (한 변수 · 사용자 12-17 결정 40 · 150) 을 검사와 러너에 같이 준다" $?
P4L=$(printf '%s\n' "$BC4_0" | tail -n 1); P5L=$(printf '%s\n' "$BC5_0" | tail -n 1)
[[ $P4L == *"git push origin HEAD:\$B || echo"* ]] && [[ $P5L == *"git push origin HEAD:\$B || echo"* ]] && [ "$(printf '%s\n' "$BC4_0" "$BC5_0" | grep -c 'git push')" = 2 ] \
  && [ "$(printf '%s\n' "$BP4_0" | wc -l)" = 1 ] && [ "$(printf '%s\n' "$BP5_0" | wc -l)" = 1 ] && [[ $BP4_0 == *"git push origin HEAD:$BR" ]] && [[ $BP5_0 == *"git push origin HEAD:$BR" ]] \
  && [[ $BC4_0 == *"O=$O4"* ]] && [[ $BC5_0 == *"O=$O5"* ]]
say "s06 푸시 (자격 증명) 는 마지막 줄 끝 — 뒤에 다른 줄이 없다 (회수 둘 · 푸시만 다시 둘) · 올릴 곳 kgy_s04 · kgy_s05" $?
! grep -aqE '(^|[^V0-9.])([0-9]{1,3}\.){3}[0-9]{1,3}([^0-9.]|$)|kgy@|root@|ssh [a-z]' "$DOC"; say "s07 노트에 주소 · 계정 · ssh 줄이 없다" $?
[ -n "$WATCH_CMD" ] && [ "$(printf '%s\n' "$BW_0" | wc -l)" = 1 ] && [[ $WATCH_CMD == *li2s_s04_kgy_run1 ]]; say "s08 'watch 한 줄' 이 한 줄 · watch -n 30 '…' 꼴 · S0-4 폴더" $?
{ ! printf '%s\n' "$B4_0" "$B5_0" "$BC4_0" "$BC5_0" | grep -aqE 'pgrep|pkill|while :|--loop'; }; say "s09 블록에 이름 검색 · 무한 루프 감시가 없다 (PID · watch)" $?
G4=$(printf '%s\n' "$B4_0" | sed -n '/^GPU_UTIL_MAX=30;/,/GN 조임)"; }$/p'); G5=$(printf '%s\n' "$B5_0" | sed -n '/^GPU_UTIL_MAX=30;/,/GN 조임)"; }$/p')
[ -n "$G4" ] && [ "$G4" = "$G5" ] && printf '%s\n' "$G4" | grep -qF 'for ((i = 1; i <= 3; i++)); do' && printf '%s\n' "$G4" | grep -qF -- '--query-gpu=memory.used,utilization.gpu' \
  && printf '%s\n' "$G4" | grep -qF "printf 'x%d' \$?" && printf '%s\n' "$G4" | grep -qF '[ "$rc" = 1 ] && { [ "$a" = "$MSG" ] || [ "$a" = "$MSG"$'"'"'\n'"'"' ]; }'
say "s10 GPU 문 (GN 조임) — 두 블록 같은 글 · 산술 고리 셋 · 한 조회에 메모리 · 사용률 · 종료 꼭 1 + 꼭 그 글" $?
[[ $BPA_0 == "touch \$HOME/work/runs/li2s_s04_kgy_run1/PAUSE_AFTER && echo "* ]] && [[ $BPN_0 == "touch \$HOME/work/runs/li2s_s04_kgy_run1/PAUSE_NOW && echo "* ]]
say "s11 잠깐 멈춤 두 줄 — S0-4 폴더의 PAUSE_AFTER · PAUSE_NOW 만 만든다" $?


# ---------------------------------------------------------------- 빠른 음성 (러너 전)
if want n1; then
  mk_home n1 "$T/base_good.git" && run n1 "$B4" FAKE_GPU_USED=12000
  neg "== ① GPU" "다른 잡이 이 GPU" && nosession n1; say "n1 GPU 합계 12000 MiB → ① 에서 멈춤 (tmux 없음)" $?
fi
if want n2; then
  mk_home n2 "$T/base_tamper.git" && run n2 "$B4"
  neg "== ④ 지문" "FAILED" && nosession n2; say "n2 매니페스트가 바뀐 판 → ④ 지문에서 멈춤" $?
  run n2 "$B4_TAMP"
  neg "== ⑤" "봉인 검증 실패" && nosession n2; say "n2b 지문을 맞춰도 봉인 뒤 고친 매니페스트 → ⑤ 봉인 검증에서 멈춤" $?
fi
if want n3; then
  mk_home n3 "$T/base_good.git" && run n3 "$B4_P4X"
  neg "== ⑤" "입력 계획 해시 .* ≠ 블록이 박은" && nosession n3 && [ ! -s "$T/n3/qe.log" ]; say "n3 블록 계획 해시 ≠ 입력 계획 → ⑤ dft-plan 에서 멈춤 (러너 · QE 안 띄움)" $?
fi
if want n5; then
  mk_home n5 "$T/base_good.git" && run n5 "$B5"
  neg "== ⑤" "S0-4 실행 폴더 .* dft_meta.json 이 없다" && nosession n5 li2s_s05; say "n5 S0-4 를 안 돌리고 S0-5 → ⑤ 에서 멈춤 (공유 끝점 없음)" $?
fi
if want nwe; then
  mk_home nwe "$T/base_k3tamp.git" && run nwe "$B5_K3T"
  neg "== ⑤" "G0 ⑥ 고르기를 다시 세니" && nosession nwe li2s_s05
  say "nwe S0-3 원자료의 끝 끝점 기하 해시 (g0_6_pick) 를 고치고 지문을 다시 맞춰도 → 다시 센 고르기와 달라 ⑤ 에서 바로 멈춤 (러너 안 띄움)" $?
fi

# ---------------------------------------------------------------- GPU 문 (GN 조임 · 블록 ①)
gq_case() {  # gq_case <case> <블록> [ENV...] — 새 홈 · 막힌 계정 꼴이 기본
  local cid=$1 b=$2; shift 2
  mk_home "$cid" "$T/base_good.git" || return 9
  run "$cid" "$b" FAKE_GPU_APPS_MODE=restricted "$@"
}
SLEEPFAIL=(PATH="$T/binsleep:$T/bin:/usr/local/bin:/usr/bin:/bin" FAKE_SLEEP_FAIL=1)
if want gq; then
  gq_case g1 "$B4_P4X" FAKE_GPU_USED=3803 FAKE_GPU_SAMPLES='3803, 18\n|3803, 20\n|3803, 13\n'
  grep -aqF "  GPU 프로세스별 조회 막힘 → 표본 3 개 (메모리 MiB/사용률 %) 3803/18 · 3803/20 · 3803/13 로 판단 (사용자 12-17 '합계와 사용률' · '30 % 로 올림' · GN 조임)" "$LAST_OUT" \
    && neg "== ⑤" "블록이 박은" && [ "$(cat "$T/g1/gpu.ctr")" = 3 ]
  say "g1 막힘 + 표본 셋 (kgy 바탕 꼴 18/20/13 % · 3803 MiB) → ① 지남 · 판단 한 줄에 표본 셋 · 표본 꼭 3 번 (이 블록은 ⑤ 에서 멈추게 바꾼 것)" $?
  gq_case g1b "$B4_P4X" FAKE_GPU_USED=8000 FAKE_GPU_SAMPLES='8000, 30\n'
  neg "== ⑤" "블록이 박은" && grep -aqF "8000/30 · 8000/30 · 8000/30 로 판단" "$LAST_OUT"; say "g1b 문턱 그대로 (8000 MiB · 30 %) 는 지난다 (≤)" $?
  gq_case g2 "$B4" FAKE_GPU_SAMPLES='500, 0\n|500, 0\n|500, 31\n'
  neg "== ① GPU" "표본 \(MiB/%\) 500/0 · 500/0 · 500/31 — 표본 3 이 문턱" && nosession g2; say "g2 막힘 + 셋째 표본 사용률 31 % → ① 에서 멈춤" $?
  gq_case g3 "$B4" FAKE_GPU_USED=3800 FAKE_GPU_SAMPLES='3800, 0\n|8001, 0\n|3800, 0\n'
  neg "== ① GPU" "3800/0 · 8001/0 — 표본 2 이 문턱" && nosession g3 && [ "$(cat "$T/g3/gpu.ctr")" = 2 ] && [ ! -s "$T/g3/qe.log" ]
  say "g3 막힘 + 둘째 표본 메모리 8001 MiB (첫 합계는 3800) → ① 에서 멈춤 · QE 안 띄움" $?
  gq_case g3b "$B4" FAKE_GPU_USED=3800 FAKE_GPU_SAMPLES='3800, 0\n|3800, 0\n|8001, 0\n'
  neg "== ① GPU" "8001/0 — 표본 3 이 문턱" && nosession g3b; say "g3b 막힘 + 셋째 표본 메모리 8001 MiB → ① 에서 멈춤" $?
  gq_case g4 "$B4" FAKE_GPU_SAMPLES='2 1, 5\n'; neg "== ① GPU" "표본 1 정수 아님" && nosession g4; say "g4 표본 '2 1' (안쪽 빈칸 — 21 로 읽지 않는다) → ① 에서 멈춤" $?
  gq_case g5 "$B4" FAKE_GPU_SAMPLES='1234567, 5\n'; neg "== ① GPU" "표본 1 정수 아님" && nosession g5; say "g5 표본 7 자리 → 정수 아님 → ① 에서 멈춤" $?
  gq_case g5b "$B4" FAKE_GPU_SAMPLES='500, 5\n|99999999999999999999, 5\n'; neg "== ① GPU" "표본 2 정수 아님" && nosession g5b; say "g5b 둘째 표본 20 자리 (넘침) → ① 에서 멈춤" $?
  gq_case g6 "$B4" FAKE_GPU_SAMPLES='3800, 5.5\n'; neg "== ① GPU" "표본 1 정수 아님" && nosession g6; say "g6 표본 소수 → 정수 아님 → ① 에서 멈춤" $?
  gq_case g6b "$B4" FAKE_GPU_SAMPLES='[N/A], [N/A]\n'; neg "== ① GPU" "표본 1 정수 아님" && nosession g6b; say "g6b 표본 [N/A] → ① 에서 멈춤" $?
  gq_case g7 "$B4" FAKE_GPU_APPS_MODE=restricted_blank; neg "== ① GPU" "프로세스별 조회 실패 \(종료 1" && nosession g7; say "g7 막힘 글 + 빈 줄 → 막힌 갈래 아님 → ① 에서 멈춤" $?
  gq_case g8 "$B4" FAKE_GPU_APPS_MODE=restricted_rc2; neg "== ① GPU" "프로세스별 조회 실패 \(종료 2" && nosession g8; say "g8 막힘 글이라도 종료 2 → ① 에서 멈춤 (종료 꼭 1)" $?
  gq_case g8b "$B4" FAKE_GPU_APPS_MODE=other; neg "== ① GPU" "프로세스별 조회 실패 \(종료 1 · Failed to initialize NVML" && nosession g8b; say "g8b 다른 오류 글 (종료 1) → ① 에서 멈춤" $?
  gq_case g9 "$B4" "${SLEEPFAIL[@]}"
  neg "== ① GPU" "표본 사이 sleep 실패" && nosession g9 && [ "$(cat "$T/g9/gpu.ctr")" = 1 ]; say "g9 표본 사이 sleep 이 실패하면 → ① 에서 멈춤 (표본 1 개로 통과하지 않는다)" $?
  gq_case g10 "$B4" FAKE_GPU_SAMPLES='3800, 5\n3800, 5\n'; neg "== ① GPU" "표본 1 한 줄이 아니다" && nosession g10; say "g10 표본 두 줄 → ① 에서 멈춤" $?
  gq_case g10b "$B4" FAKE_GPU_SAMPLES='500, 5\n|RC3'; neg "== ① GPU" "표본 2 조회 실패 \(종료 3\)" && nosession g10b; say "g10b 둘째 표본 조회 실패 (종료 3) → ① 에서 멈춤" $?
  t0=$SECONDS; gq_case g11 "$B4" FAKE_GPU_APPS_MODE=hang; dt=$((SECONDS - t0))
  neg "== ① GPU" "프로세스별 조회 실패 \(종료 124" && nosession g11 && [ "$dt" -lt 28 ]; say "g11 프로세스 조회가 안 끝나면 10 초에 끊고 ① 에서 멈춤 (${dt} 초)" $?
  # 블록 ① 지킴 줄을 하나씩 깬 블록 — 위 시험이 빨개져야 한다 (⑤ 계획 해시로 멈추게 바꾼 블록이라 ① 을 지나도 러너는 안 뜬다)
  gm() {  # gm <이름> <옛 글> <새 글> <원래 시험: ① 멈춤 무늬 | pass5> <case> [ENV...]
    local name=$1 old=$2 new=$3 wantp=$4 cid=$5; shift 5
    local rest=${B4_P4X/"$old"/}
    if [ "$rest" = "$B4_P4X" ] || [[ $rest == *"$old"* ]]; then say "$name — 깰 글이 블록에 꼭 한 번 있어야 한다" 1; return; fi
    gq_case "$cid" "${B4_P4X/"$old"/"$new"}" "$@"
    if [ "$wantp" = pass5 ]; then neg "== ⑤" "블록이 박은"; else neg "== ① GPU" "$wantp"; fi
    [ $? -ne 0 ]; say "$name" $?
  }
  gm "gm1 종료 꼭 1 — 빼면 종료 2 (g8) 가 ① 을 지난다" '[ "$rc" = 1 ] && {' 'true && {' "프로세스별 조회 실패 \(종료 2" gm1 FAKE_GPU_APPS_MODE=restricted_rc2
  gm "gm2 꼭 그 글 — '들어 있음' 으로 바꾸면 막힘 글 + 빈 줄 (g7) 이 ① 을 지난다" '{ [ "$a" = "$MSG" ] || [ "$a" = "$MSG"$'"'"'\n'"'"' ]; }' '[[ $a == *"$MSG"* ]]' "프로세스별 조회 실패 \(종료 1" gm2 FAKE_GPU_APPS_MODE=restricted_blank
  gm "gm3 표본 셋 → 하나 — 셋째 31 % (g2) 가 ① 을 지난다" 'for ((i = 1; i <= 3; i++)); do' 'for ((i = 1; i <= 1; i++)); do' "500/31 — 표본 3 이 문턱" gm3 FAKE_GPU_SAMPLES='500, 0\n|500, 0\n|500, 31\n'
  gm "gm3b 표본 셋 → 0 — 표본 없이 ① 을 지난다" 'for ((i = 1; i <= 3; i++)); do' 'for ((i = 1; i <= 0; i++)); do' "500/31 — 표본 3 이 문턱" gm3b FAKE_GPU_SAMPLES='500, 0\n|500, 0\n|500, 31\n'
  gm "gm3c 표본 셋 → 둘 — 셋째 8001 MiB (g3b) 가 ① 을 지난다" 'for ((i = 1; i <= 3; i++)); do' 'for ((i = 1; i <= 2; i++)); do' "8001/0 — 표본 3 이 문턱" gm3c FAKE_GPU_USED=3800 FAKE_GPU_SAMPLES='3800, 0\n|3800, 0\n|8001, 0\n'
  gm "gm4 표본 메모리 문턱 — 빼면 둘째 8001 MiB (g3) 가 ① 을 지난다" '{ [ "$GM" -le $GPU_MEM_MAX ] &&' '{ true &&' "8001/0 — 표본 2 이 문턱" gm4 FAKE_GPU_USED=3800 FAKE_GPU_SAMPLES='3800, 0\n|8001, 0\n|3800, 0\n'
  gm "gm4b 표본 메모리 문턱 8000 → 7999 — 문턱 그대로 (g1b) 가 ① 에서 멈춘다" 'GPU_MEM_MAX=8000;' 'GPU_MEM_MAX=7999;' pass5 gm4b FAKE_GPU_USED=8000 FAKE_GPU_SAMPLES='8000, 30\n'
  gm "gm5 사용률 문턱 30 → 31 — 셋째 31 % (g2) 가 ① 을 지난다" 'GPU_UTIL_MAX=30;' 'GPU_UTIL_MAX=31;' "500/31 — 표본 3 이 문턱" gm5 FAKE_GPU_SAMPLES='500, 0\n|500, 0\n|500, 31\n'
  gm "gm5b 사용률 문턱 30 → 29 — 문턱 그대로 (g1b) 가 ① 에서 멈춘다" 'GPU_UTIL_MAX=30;' 'GPU_UTIL_MAX=29;' pass5 gm5b FAKE_GPU_USED=8000 FAKE_GPU_SAMPLES='8000, 30\n'
  gm "gm6 정수 1–6 자리 — + 로 바꾸면 7 자리 (g5) 의 멈춤 이유가 바뀐다" '[[ $m =~ ^[0-9]{1,6}$ && $u =~ ^[0-9]{1,6}$ ]]' '[[ $m =~ ^[0-9]+$ && $u =~ ^[0-9]+$ ]]' "표본 1 정수 아님" gm6 FAKE_GPU_SAMPLES='1234567, 5\n'
  gm "gm7 앞뒤 빈칸만 — 빈칸을 다 지우면 '2 1' (g4) 이 21 로 ① 을 지난다" 'm=${m#"${m%%[! ]*}"}; m=${m%"${m##*[! ]}"};' 'm=${m// /};' "표본 1 정수 아님" gm7 FAKE_GPU_SAMPLES='2 1, 5\n'
  gm "gm8 sleep 실패 — 무시하면 (g9) ① 을 지난다" 'sleep 5 || { echo "⛔ 표본 사이 sleep 실패 — 모르면 안 쓴다"; return 1; };' 'sleep 5 || true;' "표본 사이 sleep 실패" gm8 "${SLEEPFAIL[@]}"
  gm "gm9 꼭 한 줄 — 빼면 두 줄 표본 (g10) 의 멈춤 이유가 바뀐다" 'case $o in *$'"'"'\n'"'"'*) GW="한 줄이 아니다"; return 1;; *,*,*' 'case $o in *,*,*' "표본 1 한 줄이 아니다" gm9 FAKE_GPU_SAMPLES='3800, 5\n3800, 5\n'
  gm "gm10 timeout — 빼면 안 끝나는 조회 (g11) 가 30 초 뒤 '프로세스 0 개' 로 ① 을 지난다" 'NV(){ timeout -k 2 10 nvidia-smi "$@"; }' 'NV(){ nvidia-smi "$@"; }' "프로세스별 조회 실패 \(종료 124" gm10 FAKE_GPU_APPS_MODE=hang
  gm "gm11 표본 조회 종료 0 — 빼면 조회 실패 (g10b) 의 멈춤 이유가 바뀐다" '[ "$rc" = 0 ] || { GW="조회 실패 (종료 $rc)"; return 1; };' 'true;' "표본 2 조회 실패 \(종료 3\)" gm11 FAKE_GPU_SAMPLES='500, 5\n|RC3'
fi

# ---------------------------------------------------------------- 러너 GPU 문 — 블록 ① 은 지났는데 러너 CHECK 의 둘째 표본 메모리가 넘음 → 멈춤 · QE 를 하나도 안 띄움
if want grun; then
  mk_home grun "$T/base_good.git" && run grun "$B4" FAKE_GPU_APPS_MODE=restricted GPU_WAIT_MAX=0 FAKE_GPU_SAMPLES='500, 5\n|500, 5\n|500, 5\n|500, 5\n|9000, 5\n'
  R=$(R4of grun); wait_done "$R" 60
  grep -aq '^PHASE=CHECK' "$R/STOPPED.txt" && grep -aqF 'GPU 가 0 초 동안 안 비었다 (다른 잡 또는 GPU 상태를 못 읽음 — 프로세스별 조회 막힘 · 표본 (MiB/%) 500/5 · 9000/5 — 표본 2 이 문턱' "$R/STOPPED.txt" \
    && [ ! -s "$T/grun/qe.log" ] && [ ! -e "$R/logs/qe_probe.out" ] && [ ! -e "$R/gpu_gate.txt" ] && all_dead "$R" && nosession grun
  say "grun 러너 CHECK — 둘째 표본 메모리 9000 MiB → 멈춤 (이유 = 표본 그대로) · QE (빈 입력 머리까지) 를 하나도 안 띄움 · 판단 줄 없음" $?
fi

# ---------------------------------------------------------------- 양성 — S0-4 끝까지 → watch → 다시 붙임 → 누출 → 푸시 실패 → 푸시만 다시 → S0-5 끝까지 → 회수 → fix-tail
bump() {  # bump <case> <이름> — 남이 같은 갈래에 푸시
  local d; d=$(mktemp -d "$T/bump.XXXXXX")
  git clone -q --shared "$T/$1/origin.git" "$d/w" && git -C "$d/w" checkout -q "$BR" && mkdir -p "$d/w/docs/bump" \
    && echo "$2" > "$d/w/docs/bump/$2.txt" && git -C "$d/w" add docs/bump \
    && git -C "$d/w" -c user.name=o -c user.email=o@o -c commit.gpgsign=false commit -q -m "other: $2" && git -C "$d/w" push -q origin "HEAD:$BR"
}
if want p; then
  mk_home p "$T/base_good.git" && run p "$B4" FAKE_GPU_APPS_MODE=restricted_err FAKE_GPU_USED=3803 FAKE_GPU_SAMPLES='3803, 18\n|3803, 20\n|3803, 13\n'
  R=$(R4of p); W=$(Wof p); H=$T/p/home
  grep -aq '^== 끝' "$LAST_OUT" && grep -aq "S0-4 입력 계획 — 이온 이완 4" "$LAST_OUT" && grep -aq '✓ 열다섯' "$LAST_OUT"; say "p1 S0-4 블록 — ① 막힌 갈래 (stderr) 지남 · ④ 열다섯 · ⑤ 계획 · ⑥ tmux · ⑦ CHECK 지나 J" $?
  wait_done "$R" 300
  [ -e "$R/END.txt" ] && [ "$(grep -c '"state": "ok"' "$R/jobs.jsonl")" = 4 ] && [ -e "$R/dft_collect/e4.json" ] && grep -q '^판정 S0-4 기준 채움 (이온 이완 4/4 ok' "$R/verdict.txt" \
    && [ "$(grep -c '^pw e4_' "$T/p/qe.log")" = 4 ] && all_dead "$R" && nosession p
  say "p2 러너 — CHECK → J (E4 넷 ok · 가짜 pw.x 넷) → C → END · 판정 S0-4 기준 채움 · 남는 프로세스 · tmux 없음" $?
  [ "$(grep -acE '^\[러너\] GPU 프로세스별 조회 막힘 → 표본 3 개 \(메모리 MiB/사용률 %\) 3803/[0-9]+ · 3803/[0-9]+ · 3803/[0-9]+ 로 판단' "$R/runner.log")" -ge 5 ] \
    && [ "$(grep -c 'GPU 프로세스별 조회 막힘 → 표본 3 개' "$R/gpu_gate.txt")" -ge 5 ] \
    && grep -qE '^[0-9]+, 3803, (18|20|13), ok$' "$R/gpumem.csv" && grep -q '"first_scf_eV"' "$R/jobs.jsonl" && grep -qx 'CAP_GPUH=40' "$R/cap.txt" \
    && [ "$(awk -F'\t' 'NF == 6 && $5 != ""' "$R/segments.tsv" | wc -l)" = 4 ]
  say "p3 막힌 갈래 판단 한 줄 (runner.log · gpu_gate.txt — CHECK + 잡 넷) · 표본 줄 (시각, 메모리, 사용률, ok) · 첫 SCF 대조 기록 · 비용 상한 · 조각 넷" $?
  OUTW=$( cd "$H" && env -i HOME="$H" PATH="$T/bin:/usr/bin:/bin" LANG=C.UTF-8 LC_ALL=C.UTF-8 TMUX_TMPDIR="$T/p/tm" FAKE_GPU_USED=3803 COLS=400 sh -c "$WATCH_CMD" 2>&1 )
  printf '%s\n' "$OUTW" | grep -qF '══ Li₂S 0 단계 S0-4 · DFT 이온 이완 (E4) · kgy ·' && printf '%s\n' "$OUTW" | grep -qF '단계표  CHECK [끝] · 잡 [끝] · 회수 [끝]' \
    && printf '%s\n' "$OUTW" | grep -qF '판정    S0-4 기준 채움 (이온 이완 4/4 ok' && printf '%s\n' "$OUTW" | grep -qF '        GPU 프로세스별 조회 막힘 → 표본 3 개' \
    && ! printf '%s\n' "$OUTW" | grep -qF "$H"
  say "p4 watch 한 줄 (노트 글자 그대로) — S0-4 머리 · 단계표 다 끝 · GPU 문 · 판정 · 홈 경로 안 찍음" $?
  run p "$B4" FAKE_GPU_APPS_MODE=restricted FAKE_GPU_SAMPLES='500, 5\n'
  wait_done "$R" 120
  [ -e "$R/END.txt" ] && [ "$(grep -c '"state": "ok"' "$R/jobs.jsonl")" = 4 ] && [ "$(grep -c '^pw e4_' "$T/p/qe.log")" = 4 ] && ls "$R"/logs/END_*.txt > /dev/null 2>&1
  say "p5 끝난 런에 같은 블록을 다시 → 기록된 잡은 건너뛴다 (QE 안 띄움) · 회수는 같아서 그대로 → END (앞 END 는 logs/ 로)" $?
  # 회수 — 누출 (홈 경로) → ④ 에서 멈춤 · 노트의 정리 줄로 원상
  cp "$R/software.json" "$T/p/sw.bak"
  "$PY_BIN" -c 'import json,sys; p=sys.argv[1]+"/software.json"; d=json.load(open(p)); d["note"]=sys.argv[2]+"/x"; json.dump(d,open(p,"w"))' "$R" "$H"
  b0=$(tip "$T/p/origin.git"); run p "$BC4"; r=1
  neg "== ④ 누출" "올릴 파일에 홈 경로" && [ "$(tip "$T/p/origin.git")" = "$b0" ] && [ -d "$W/$O4" ] && r=0
  run p "$CLEAN"; { [ ! -e "$W/$O4" ] && git -C "$W" diff --cached --quiet; } || r=1
  cp "$T/p/sw.bak" "$R/software.json"
  say "p6 회수: 올릴 파일에 홈 경로 → ④ 에서 멈춤 · 푸시 없음 · 노트의 정리 줄로 원상" $r
  # 회수 — 남의 푸시가 끼어든 뒤 (받기 → 얹기) · 푸시가 실패하면 '푸시만 다시'
  bump p other1; b1=$(tip "$T/p/origin.git")
  git -C "$H/Yonghoon-DEM-DFT" config remote.origin.pushurl "$T/p/nowhere.git"
  run p "$BC4"
  grep -aq '^== 끝' "$LAST_OUT" && grep -aq "푸시만 실패했으면 아래 '푸시만 다시'" "$LAST_OUT" && [ "$(tip "$T/p/origin.git")" = "$b1" ] \
    && git -C "$W" cat-file -e "HEAD:$O4/SHA256SUMS" && git -C "$W" merge-base --is-ancestor "$b1" HEAD
  say "p7 회수 — == 끝 · 커밋 · 남의 푸시 위로 얹음 · 푸시만 실패 (가짜) → 원격 그대로" $?
  git -C "$H/Yonghoon-DEM-DFT" config --unset remote.origin.pushurl
  bump p other2; run p "$BP4"; t=$(tip "$T/p/origin.git")
  [ "$t" = "$(git -C "$W" rev-parse HEAD)" ] && git --git-dir="$T/p/origin.git" cat-file -e "$t:$O4/SHA256SUMS" \
    && git --git-dir="$T/p/origin.git" cat-file -e "$t:docs/bump/other1.txt" && git --git-dir="$T/p/origin.git" cat-file -e "$t:docs/bump/other2.txt"
  say "p8 '푸시만 다시' — 남의 푸시 위로 다시 얹고 푸시 (원격 끝 = 회수 커밋)" $?
  X=$T/p/x4; mkdir -p "$X"; git --git-dir="$T/p/origin.git" archive "$t" "$O4" | tar -xf - -C "$X"
  ( cd "$X/$O4" && sha256sum -c --quiet SHA256SUMS ) && [ -s "$X/$O4/dft_collect/e4.json" ] && [ -s "$X/$O4/jobs/E4_CuI/relax.out.gz" ] && [ -s "$X/$O4/jobs/E4_CuI/relax.in" ] \
    && [ -s "$X/$O4/timings.json" ] && [ -s "$X/$O4/gpumem.csv" ] && [ -s "$X/$O4/gpu_gate.txt" ] && [ -n "$(ls "$X/$O4"/tool_snapshots/snap_*.sha256 2>/dev/null)" ] \
    && [ -z "$(find "$X/$O4" -name '*.err*')" ] && ! grep -rqaF "$H" "$X/$O4" && ! { find "$X/$O4" -name '*.gz' -exec gzip -dc {} + | grep -qaF "$H"; } \
    && git --git-dir="$T/p/origin.git" log -1 --format=%B "$t" | grep -q '^Co-Authored-By: ' && git --git-dir="$T/p/origin.git" log -1 --format=%B "$t" | grep -q '^Claude-Session: '
  say "p9 올라간 S0-4 원자료 — 지문 맞음 · e4.json · 입력 · 출력 gz · 벽시계 · GPU 표본 · GPU 문 줄 · 도구 사본 지문 · stderr 없음 · 홈 경로 없음 (압축 안까지) · 꼬리 줄" $?
  # S0-5
  R5=$(R5of p)
  run p "$B5" FAKE_GPU_APPS_MODE=restricted FAKE_GPU_SAMPLES='500, 5\n'
  grep -aq '^== 끝' "$LAST_OUT" && grep -aq 'S0-5 입력 계획 — NEB 두 경로' "$LAST_OUT" && grep -aq '공유 끝점 (S0-4 E4 이완' "$LAST_OUT" && grep -aq '✓ 열여섯' "$LAST_OUT"
  say "p10 S0-5 블록 — ④ 열여섯 (S0-3 원자료 포함) · ⑤ 계획 · 공유 끝점 (S0-4 E4 둘 ok) · ⑥ tmux li2s_s05" $?
  wait_done "$R5" 400
  [ -e "$R5/END.txt" ] && [ "$(grep -c '"state": "ok"' "$R5/jobs.jsonl")" = 6 ] && grep -q '^판정 S0-5 기준 채움 (잡 6/6 ok' "$R5/verdict.txt" \
    && [ -e "$R5/dft_collect/e3_dft.json" ] && [ "$(grep -c '^neb ' "$T/p/qe.log")" = 4 ] && grep -q '^neb neb_zr auto restart conv' "$T/p/qe.log" \
    && grep -q '^neb neb_cui no-CI from_scratch conv' "$T/p/qe.log" && [ "$(grep -c '^pw ep_' "$T/p/qe.log")" = 2 ] \
    && [ -e "$R5/shared/E4_${ZFAM}/relax.out" ] && [ -e "$R5/shared/E4_CuI/record.json" ] && all_dead "$R5" && nosession p li2s_s05
  say "p11 러너 S0-5 — 끝점 이완 둘 → NEB no-CI → CI (restart) 두 경로 → C → END · 판정 S0-5 기준 채움 · 공유 끝점 사본 (E4_${ZFAM} · E4_CuI)" $?
  OUT5=$( cd "$H" && env -i HOME="$H" PATH="$T/bin:/usr/bin:/bin" LANG=C.UTF-8 LC_ALL=C.UTF-8 TMUX_TMPDIR="$T/p/tm" COLS=400 sh -c "$WATCH5_CMD" 2>&1 )
  printf '%s\n' "$OUT5" | grep -qF '══ Li₂S 0 단계 S0-5 · DFT NEB 두 경로 · kgy ·' && printf '%s\n' "$OUT5" | grep -qF '판정    S0-5 기준 채움'
  say "p12 watch (S0-5 폴더) — S0-5 머리 · 판정" $?
  run p "$BC5"
  t3=$(tip "$T/p/origin.git")
  grep -aq '^== 끝' "$LAST_OUT" && [ "$t3" = "$(git -C "$W" rev-parse HEAD)" ] && git --git-dir="$T/p/origin.git" cat-file -e "$t3:$O5/dft_collect/e3_dft.json" \
    && git --git-dir="$T/p/origin.git" cat-file -e "$t3:$O5/shared/E4_CuI/relax.out.gz" && git --git-dir="$T/p/origin.git" cat-file -e "$t3:$O5/jobs/NEB_CuI/neb_cui.path" \
    && git --git-dir="$T/p/origin.git" ls-tree -r --name-only "$t3" -- "$O5/jobs/NEB_Zr/images" | grep -q 'PW.out.gz$' \
    && git --git-dir="$T/p/origin.git" cat-file -e "$t3:$O4/SHA256SUMS"
  say "p13 S0-5 회수 → 커밋 · 푸시 (e3_dft.json · 공유 끝점 사본 · .path · 상 PW.out · S0-4 원자료는 그대로)" $?
  X5=$T/p/x5; mkdir -p "$X5"; git --git-dir="$T/p/origin.git" archive "$t3" "$O5" | tar -xf - -C "$X5"
  ( cd "$X5/$O5" && sha256sum -c --quiet SHA256SUMS ) && ! grep -rqaF "$H" "$X5/$O5" && ! { find "$X5/$O5" -name '*.gz' -exec gzip -dc {} + | grep -qaF "$H"; }
  say "p14 올라간 S0-5 원자료 — 지문 맞음 · 홈 경로 없음 (압축 안까지)" $?
  # 노트 '다시 붙는 법' 의 fix-tail 줄 (러너가 죽은 뒤 · 잡 기록의 잘린 꼬리)
  printf '{"schema": "li2s_s045_job/v1", "job": "E4' >> "$R/jobs.jsonl"
  run p "$FIXT"
  [ -e "$R/jobs.jsonl.torn" ] && [ "$(tail -c 1 "$R/jobs.jsonl" | od -An -tx1 | tr -d ' ')" = 0a ] && [ "$(grep -c '"state": "ok"' "$R/jobs.jsonl")" = 4 ]
  say "p15 fix-tail 줄 (노트 글자 그대로) — 잡 기록의 잘린 꼬리를 .torn 으로 (기록 넷은 그대로)" $?
fi

# ---------------------------------------------------------------- failed 셋 (적고 넘어감) → C 멈춤 → 다시 붙여도 C → 멈춘 런 회수
if want f1; then
  mk_home f1 "$T/base_good.git" && run f1 "$B4" FAKE_QE_MODE='e4_se=nogpu_run,e4_cui=exhaust,e4_zr8c=sp_off' FAKE_QE_DT=0.3 FAKE_QE_NSCF=40   # 느리게 — 러너가 보고 끊는지
  R=$(R4of f1); wait_done "$R" 300
  grep -aq '^PHASE=C' "$R/STOPPED.txt" && [ "$(jstate "$R" E4_Se)" = failed ] && [ "$(jstate "$R" E4_CuI)" = failed ] && [ "$(jstate "$R" E4_Zr8c)" = failed ] \
    && [ "$(jstate "$R" E4_Zr4b)" = ok ] && grep -q 'GPU 줄 없음' "$R/jobs.jsonl" && grep -q 'BFGS 50 걸음 안에 미수렴' "$R/jobs.jsonl" && grep -q '첫 SCF ≠ S0-2 단일점' "$R/jobs.jsonl" \
    && [ -e "$R/dft_collect/e4.json" ] && grep -q '^판정 S0-4 멈춤 (사용자 결정) (이온 이완 4/4 기록 · ok 1 · 실패 3' "$R/verdict.txt" && all_dead "$R" && nosession f1
  say "f1 GPU 줄 없음 (끊음) · BFGS 미수렴 · 첫 SCF ≠ S0-2 (첫 ! 에서 끊음) → failed 셋 · 나머지 잡은 돌고 → C 가 회수 묶음을 쓰고 멈춤" $?
  grep -aq 'E4_Se 조각 1 — rc [0-9]* · GPU 줄 없음 (CPU 빌드) — 끊음' "$R/runner.log" && grep -aq 'E4_Zr8c 조각 1 — rc [0-9]* · 첫 SCF ≠ S0-2 단일점 — 끊음' "$R/runner.log" \
    && ! grep -aq 'JOB DONE' "$R/jobs/E4_Se/relax.out" && ! grep -aq 'JOB DONE' "$R/jobs/E4_Zr8c/relax.out"
  say "f1b 러너가 GPU 줄 없음 (계속 도는 CPU 빌드 꼴) · 첫 SCF 다름을 보자마자 끊었다 (runner.log · 출력이 끝까지 안 감)" $?
  run f1 "$B4"; wait_done "$R" 120
  grep -aq '^PHASE=C' "$R/STOPPED.txt" && [ "$(grep -c '^pw ' "$T/f1/qe.log")" = 4 ]; say "f1c 다시 붙여도 QE 를 다시 안 돌리고 같은 C 자리에서 멈춤" $?
  OUTF=$( cd "$T/f1/home" && env -i HOME="$T/f1/home" PATH="$T/bin:/usr/bin:/bin" LANG=C.UTF-8 LC_ALL=C.UTF-8 TMUX_TMPDIR="$T/f1/tm" COLS=400 sh -c "$WATCH_CMD" 2>&1 )
  printf '%s\n' "$OUTF" | grep -qF '⚠ 경고  ok 아닌 잡 3' && printf '%s\n' "$OUTF" | grep -qF '끝      멈춤 (C)'; say "f1d watch — ok 아닌 잡 경고 · 멈춤 (C)" $?
  run f1 "$BC4"; t=$(tip "$T/f1/origin.git")
  grep -aq '^== 끝' "$LAST_OUT" && git --git-dir="$T/f1/origin.git" cat-file -e "$t:$O4/STOPPED.txt" && git --git-dir="$T/f1/origin.git" cat-file -e "$t:$O4/dft_collect/e4.json"
  say "f1e 멈춘 런 회수 → STOPPED · 회수 묶음 · 푸시" $?
fi
if want f2; then
  mk_home f2 "$T/base_good.git" && run f2 "$B4" FAKE_QE_MODE='e4_se=oom'
  R=$(R4of f2); wait_done "$R" 120
  grep -aq '^PHASE=J' "$R/STOPPED.txt" && grep -aq 'GPU 메모리 오류' "$R/STOPPED.txt" && [ ! -s "$R/jobs.jsonl" ] && all_dead "$R"
  say "f2 QE 메모리 오류 → 기록 없이 J 에서 멈춤 (사용자 결정)" $?
  run f2 "$B4"; wait_done "$R" 120
  grep -aq '^PHASE=J' "$R/STOPPED.txt" && grep -aq '앞 조각이 GPU 메모리 오류 로 끝났다' "$R/STOPPED.txt" && [ "$(grep -c '^pw e4_se' "$T/f2/qe.log")" = 1 ]
  say "f2b 다시 붙여도 같은 오류를 되풀이하지 않는다 (QE 안 띄우고 멈춤)" $?
fi

# ---------------------------------------------------------------- 잠깐 멈춤 · 신호 · 이어 돌기
nseg() { "$PY_BIN" -c 'import json,sys; r=[json.loads(l) for l in open(sys.argv[1], encoding="utf-8") if l.strip()]; print(len([x for x in r if x["job"] == sys.argv[2]][-1]["segments"]))' "$1/jobs.jsonl" "$2" 2>/dev/null; }
if want r1; then
  mk_home r1 "$T/base_good.git" && run r1 "$B4" FAKE_QE_DT=0.4 FAKE_QE_NSCF=40
  R=$(R4of r1); wait_grep "$R/state.txt" 'E4_Se' 120 && run r1 "$BPA_0"
  wait_done "$R" 180
  grep -aq '^PHASE=J' "$R/PAUSED.txt" && [ ! -e "$R/STOPPED.txt" ] && [ "$(jstate "$R" E4_Se)" = ok ] && [ -z "$(jstate "$R" E4_CuI)" ] \
    && grep -q '^판정 S0-4 잠깐 멈춤 (사용자 요청' "$R/verdict.txt" && all_dead "$R" && nosession r1 && [ ! -e "$R/PAUSE_AFTER" ]
  say "r1 이 잡 끝나고 멈춤 — 지금 잡 (E4_Se) 은 끝까지 기록 · 다음 잡 안 띄움 · PAUSED (STOPPED 아님) · 판정 잠깐 멈춤 · 요청 파일 지움" $?
  run r1 "$BC4"; neg "== ① 러너가 끝났나" "아직 돌거나 잠깐 멈춤이다"; say "r1b 잠깐 멈춘 런은 회수 블록이 ① 에서 안 모은다" $?
  run r1 "$B4"; wait_done "$R" 300
  [ -e "$R/END.txt" ] && [ "$(grep -c '"state": "ok"' "$R/jobs.jsonl")" = 4 ] && [ ! -e "$R/PAUSED.txt" ] && ls "$R"/logs/PAUSED_*.txt > /dev/null 2>&1 \
    && [ "$(grep -c '^pw e4_se' "$T/r1/qe.log")" = 1 ]
  say "r1c 같은 시작 블록을 다시 → 나머지 셋 → END (E4_Se 는 다시 안 돌림 · 잠깐 멈춤 기록은 logs/ 로)" $?
fi
if want r2; then
  mk_home r2 "$T/base_good.git" && run r2 "$B4" FAKE_QE_DT=0.4 FAKE_QE_NSCF=40
  R=$(R4of r2); wait_grep "$R/jobs/E4_Se/relax.out" 'number of bfgs steps' 120 && run r2 "$BPN_0"
  wait_done "$R" 120
  grep -aq '^PHASE=J' "$R/PAUSED.txt" && grep -aq 'Program stopped by user request' "$R/jobs/E4_Se/relax.out" && [ -z "$(jstate "$R" E4_Se)" ] \
    && [ -e "$R/jobs/E4_Se/tmp/e4_se.save/data-file-schema.xml" ] && all_dead "$R"
  say "r2 지금 멈춤 — EXIT 로 깨끗이 멈춤 (save 있음 · 기록 없음) · PAUSED" $?
  run r2 "$B4" FAKE_QE_NSCF=40; wait_done "$R" 300
  [ -e "$R/END.txt" ] && [ "$(jstate "$R" E4_Se)" = ok ] && [ -e "$R/jobs/E4_Se/relax_restart.in" ] && [ -e "$R/jobs/E4_Se/relax.out.seg1" ] \
    && grep -q '^pw e4_se conv restart' "$T/r2/qe.log" && [ "$(nseg "$R" E4_Se)" = 2 ] && [ ! -e "$R/jobs/E4_Se/e4_se.EXIT" ] && [ ! -e "$R/jobs/E4_Se/tmp/e4_se.EXIT" ]
  say "r2b 다시 붙이면 E4_Se 를 restart (relax_restart.in · 조각 둘 · EXIT 파일 지움) → END" $?
fi
if want r3; then
  mk_home r3 "$T/base_good.git" && run r3 "$B4" FAKE_QE_DT=0.4 FAKE_QE_NSCF=40
  R=$(R4of r3); wait_grep "$R/jobs/E4_Se/relax.out" 'number of bfgs steps' 120 && tm r3 kill-session -t li2s_s04
  wait_done "$R" 120
  grep -aq '러너가 신호로 끝났다 (HUP)' "$R/STOPPED.txt" && grep -aq 'Program stopped by user request' "$R/jobs/E4_Se/relax.out" && [ -z "$(jstate "$R" E4_Se)" ] && all_dead "$R"
  say "r3 도는 중 tmux 를 닫음 (HUP) → QE 는 제 세션이라 바로 안 죽고 러너가 EXIT 로 깨끗이 세운 뒤 멈춤 기록 · 남는 프로세스 없음" $?
  run r3 "$B4" FAKE_QE_NSCF=40; wait_done "$R" 300
  [ -e "$R/END.txt" ] && grep -q '^pw e4_se conv restart' "$T/r3/qe.log" && [ "$(grep -c '"state": "ok"' "$R/jobs.jsonl")" = 4 ] && [ "$(nseg "$R" E4_Se)" = 2 ]
  say "r3b 다시 붙이면 restart 로 이어 돌아 END" $?
fi
if want r4; then
  mk_home r4 "$T/base_good.git" && run r4 "$B4" FAKE_QE_DT=0.4 FAKE_QE_NSCF=40
  R=$(R4of r4); wait_grep "$R/jobs/E4_Se/relax.out" 'number of bfgs steps' 120
  rp=$(cat "$R/runner.pid"); qp=$(cat "$R/qe.pid"); kill -9 "$rp"; kill -9 "$qp"; sleep 1; tm r4 kill-server 2>/dev/null
  run r4 "$B4" FAKE_QE_NSCF=40; wait_done "$R" 300
  [ -e "$R/END.txt" ] && [ -e "$R/jobs/E4_Se/relax.out.seg1" ] && grep -q '^pw e4_se conv fresh' "$T/r4/qe.log" && [ "$(grep -c '^pw e4_se conv fresh' "$T/r4/qe.log")" = 2 ] \
    && ! grep -q '^pw e4_se conv restart' "$T/r4/qe.log" && [ "$(nseg "$R" E4_Se)" = 2 ] && grep -aq '처음부터' "$R/logs/driver.log"
  say "r4 러너 · QE 가 표시 없이 죽음 (kill -9 · 재부팅 꼴) → 다시 붙이면 끊긴 이완은 출력을 seg1 로 옮기고 처음부터 (save 를 안 믿음 · driver.log 에 적음) → END" $?
fi

# ---------------------------------------------------------------- 비용 상한 (잡 전 · 도는 중 EXIT → 올려서 이어 돎)
if want c1; then
  mk_home c1 "$T/base_good.git"; R=$(R4of c1); mkdir -p "$R"
  printf 'X\tX\t1\t1000\t\tstart\nX\tX\t1\t1000\t147000\trc=0 끝\n' > "$R/segments.tsv"   # 앞서 쓴 146000 초 = 40.56 GPU-h (> 40)
  run c1 "$B4"; wait_done "$R" 120
  grep -aq '^PHASE=J' "$R/STOPPED.txt" && grep -aqF '비용 상한 — 쓴 GPU 40.56 h ≥ CAP_GPUH 40 h · 다음 잡 E4_Se 을 시작하지 않는다' "$R/STOPPED.txt" && [ ! -s "$T/c1/qe.log" ]
  say "c1 앞서 쓴 GPU-h ≥ CAP_GPUH → 다음 잡을 시작하지 않고 멈춤 (QE 안 띄움)" $?
  printf 'X\tX\t1\t1000\t\tstart\nX\tX\t1\t1000\t144990\trc=0 끝\n' > "$R/segments.tsv"   # 143990 초 — 잡 하나가 10 초 넘게 돌면 넘는다
  run c1 "$B4" FAKE_QE_DT=0.6 FAKE_QE_NSCF=40; wait_done "$R" 180
  grep -aq '비용 상한 — 쓴 GPU .* ≥ CAP_GPUH 40 h · E4_Se 을 EXIT 로 깨끗이 멈춤' "$R/STOPPED.txt" && grep -aq 'Program stopped by user request' "$R/jobs/E4_Se/relax.out" \
    && [ -z "$(jstate "$R" E4_Se)" ] && all_dead "$R"
  say "c1b 도는 중에 상한을 넘으면 EXIT 로 깨끗이 세우고 멈춤 (기록 없음 · 이어 돌 수 있음)" $?
  run c1 "$B4_CAP100" FAKE_QE_NSCF=40; wait_done "$R" 400
  [ -e "$R/END.txt" ] && grep -q '^pw e4_se conv restart' "$T/c1/qe.log" && grep -qx 'CAP_GPUH=100' "$R/cap.txt" && [ "$(grep -c '"state": "ok"' "$R/jobs.jsonl")" = 4 ]
  say "c1c 블록의 CAP_GPUH 한 줄만 올려 다시 → E4_Se restart → END" $?
fi

# ---------------------------------------------------------------- 도는 동안 표본 실패는 버리지 않는다
if want smp; then
  mk_home smp "$T/base_good.git" && run smp "$B4" FAKE_QE_DT=0.1 FAKE_QE_NSCF=40 FAKE_GPU_FAILFILE="$T/smp/fail.flag"
  R=$(R4of smp); wait_grep "$R/state.txt" '^PHASE=J' 120 && touch "$T/smp/fail.flag" && sleep 4 && rm -f "$T/smp/fail.flag"
  wait_done "$R" 300
  OUTS=$( cd "$T/smp/home" && env -i HOME="$T/smp/home" PATH="$T/bin:/usr/bin:/bin" LANG=C.UTF-8 LC_ALL=C.UTF-8 TMUX_TMPDIR="$T/smp/tm" COLS=400 sh -c "$WATCH_CMD" 2>&1 )
  [ -e "$R/END.txt" ] && grep -qE '^[0-9]+, -, -, 조회 실패 \(종료 124\)$' "$R/gpumem.csv" && grep -qE '^[0-9]+, 500, 5, ok$' "$R/gpumem.csv" \
    && printf '%s\n' "$OUTS" | grep -qE '표본 실패 [1-9]' && printf '%s\n' "$OUTS" | grep -qF '도는 동안 GPU 표본 실패'
  say "smp 도는 동안 표본 조회가 실패하면 '시각, -, -, 조회 실패 (종료 124)' 로 남긴다 (ok 표본과 같이) · watch 가 셈 · 경고 · 런은 END" $?
fi

echo "합계: ${OK} 통과 · ${FAIL} 실패"
[ "$(sha256sum < "$REPO/$M/manifest.json" | cut -c1-64)" = "$MAN_REAL" ] && [ "$(sha256sum < "$REPO/$CARD" | cut -c1-64)" = "$CARD_REAL" ] \
  && [ "$(sha256sum < "$REPO/$KREL/SHA256SUMS" | cut -c1-64)" = "$KS_REAL" ] && [ "$(sha256sum < "$REPO/$K3REL/SHA256SUMS" | cut -c1-64)" = "$KS3_REAL" ] \
  || { echo "⛔ 진짜 저장소의 매니페스트 · 카드 · 원자료가 바뀌었다"; exit 1; }
[ "$FAIL" = 0 ]
