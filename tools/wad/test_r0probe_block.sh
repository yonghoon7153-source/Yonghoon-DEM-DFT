#!/usr/bin/env bash
# =============================================================================
# test_r0probe_block.sh — DEM 03 2 단계 ibb R0 탐침 블록 (허브 §16) 의 가짜 HOME 시험
#
#   bash tools/wad/test_r0probe_block.sh            # 구조 + 양성 + 음성 → 'r0p 블록 시험 N/N'
#   bash tools/wad/test_r0probe_block.sh --mutate   # 블록의 검사 한 줄씩 끄고 그 경우가 빨개지는지 → '변이 k/K 빨강'
#   KEEP=1 · ONLY="c03 c05" · VERBOSE=1
#
# 블록 원문은 kb/projects/dem_request03_lpscl_gb_2026_12_07.md '## 16. ibb R0 탐침 블록' 절의 첫 ```bash 울타리에서 그대로 읽는다.
# 가짜: HOME · origin (작은 bare 저장소 = 이 저장소의 입력 세 폴더 · 실행기 · 감시를 그대로 복사한 한 커밋) · squeue · sbatch ·
#       pseudo (li · s 는 저장소의 진짜 UPF · P · Cl 은 가짜 파일 — 가짜 origin 의 PSEUDO_SHA256 두 줄만 그 해시로 바꾼다 · SHA256SUMS 는 안 덮는다)
# 진짜: bash · git · sha256sum · 블록 그대로.
# ⛔ 못 하는 것: 진짜 Slurm (qos · gres 를 Slurm 이 받는지) · ibb 파일 시스템 · 실행기 자체 (그건 tools/wad/test_run_gb_relax_ibb.sh) ·
#    터미널 붙여넣기 줄 나눔 — 블록의 갈림길 · 멈춤 위치 · sbatch 인자만 본다.
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=$REPO/kb/projects/dem_request03_lpscl_gb_2026_12_07.md
HEADING='## 16. ibb R0 탐침 블록'
INP=db/inputs/dem_req03_gb_relax_2026_12_08
PPSRC=$REPO/db/inputs/li2s_neb_cellconv_2026_10_09/pseudo
BR=claude/evac-2026-12-09
MODE=${1:-test}
BLOCK0=$(awk -v h="$HEADING" 'index($0, h) == 1 {f=1; next} f && /^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC")
[ -n "$BLOCK0" ] || { echo "⛔ 블록을 못 찾았다: $DOC '$HEADING'"; exit 2; }
BLOCK=$BLOCK0
T=$(mktemp -d "${TMPDIR:-/tmp}/r0p.XXXXXX")
trap '[ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || rm -rf "$T"' EXIT
ok=0; bad=0
chk() { local n=$1; shift; if "$@"; then ok=$((ok+1)); else bad=$((bad+1)); echo "  ✗ $n"; [ -n "${VERBOSE:-}" ] && [ -f "${CUR:-/x}/out.txt" ] && tail -8 "$CUR/out.txt" | sed 's/^/      │ /'; fi; }

# ── 가짜 origin (한 번 만들고 경우마다 bare 를 복사) ─────────────────────────────
printf 'fake P UPF r0p test\n' > "$T/fakeP"; printf 'fake Cl UPF r0p test\n' > "$T/fakeCl"
FP=$(sha256sum < "$T/fakeP" | cut -c1-64); FC=$(sha256sum < "$T/fakeCl" | cut -c1-64)
mkorigin() {
  local S=$T/src; rm -rf "$S"; mkdir -p "$S/tools/wad" "$S/tools/electronic" "$S/$(dirname $INP)" "$T/prefill"
  cp -r "$REPO/$INP" "$S/$INP"; cp "$REPO/tools/wad/run_gb_relax_ibb.sbatch" "$S/tools/wad/"; cp "$REPO/tools/electronic/watch_qe_chain_ibb.sh" "$S/tools/electronic/"
  # 자급 사전-채움 픽스처 복원: r0-fill 이전 R0.txt (r0_lines) + 원래 파일 순서 SHA256SUMS
  python3 - "$REPO/tools/wad" "$S/$INP" "$T/prefill" <<'PY'
import os, re, shutil, sys
sys.path.insert(0, sys.argv[1])
import gb_rigid_separation as g
inp, pf = sys.argv[2], sys.argv[3]
for t in ("010_0.25", "111_0.45", "110_0.47"):
    d = os.path.join(inp, t)
    r0_cur = open(os.path.join(d, "R0.txt"), encoding="utf-8").read()
    nat = int(re.search(r"^N=(\d+)$", r0_cur, re.M).group(1))
    r0_pre = g.r0_lines(nat)
    open(os.path.join(d, "R0.txt"), "w", encoding="utf-8").write(r0_pre)
    sl = open(os.path.join(d, "SHA256SUMS"), encoding="utf-8").read().splitlines()
    sl2 = [f"{g.sha256_text(r0_pre)}  R0.txt" if ln.split(None, 1)[1:] == ["R0.txt"] else ln for ln in sl]
    open(os.path.join(d, "SHA256SUMS"), "w", encoding="utf-8").write("\n".join(sl2) + "\n")
    os.makedirs(os.path.join(pf, t), exist_ok=True)
    shutil.copyfile(os.path.join(d, "SHA256SUMS"), os.path.join(pf, t, "SHA256SUMS"))
PY
  local f; for f in "$S/$INP"/*/PSEUDO_SHA256; do
    sed -i -e "s/^[0-9a-f]\{64\}  P\.pbe-n-rrkjus_psl\.1\.0\.0\.UPF$/$FP  P.pbe-n-rrkjus_psl.1.0.0.UPF/" -e "s/^[0-9a-f]\{64\}  cl_pbe_v1\.4\.uspp\.F\.UPF$/$FC  cl_pbe_v1.4.uspp.F.UPF/" "$f"; done
  git -C "$S" init -q -b "$BR" && git -C "$S" -c user.name=t -c user.email=t@t add -A && git -C "$S" -c user.name=t -c user.email=t@t commit -q -m fake
  git clone -q --bare "$S" "$T/origin.git"
}
mkorigin || { echo "⛔ 가짜 origin 실패"; exit 2; }

mk_case() {  # mk_case <번호> [wt]  — wt 를 주면 worktree 를 미리 만든다
  CUR=$T/$1; local H=$CUR/home; mkdir -p "$CUR/bin" "$CUR/mock" "$H/work/pseudo"
  cp -r "$T/origin.git" "$CUR/origin.git"
  git clone -q "$CUR/origin.git" "$H/work/Yonghoon-DEM-DFT" 2>/dev/null
  [ "${2:-}" = wt ] && git -C "$H/work/Yonghoon-DEM-DFT" worktree add -q --detach "$H/work/wt_gbsep" HEAD
  cp "$PPSRC/li_pbe_v1.4.uspp.F.UPF" "$PPSRC/s_pbe_v1.4.uspp.F.UPF" "$H/work/pseudo/"
  cp "$T/fakeP" "$H/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"; cp "$T/fakeCl" "$H/work/pseudo/cl_pbe_v1.4.uspp.F.UPF"
  : > "$CUR/mock/queue"; : > "$CUR/mock/sbatch_calls"; echo 0 > "$CUR/mock/n"
  cat > "$CUR/bin/squeue" <<EOF
#!/bin/bash
[ -n "\${MOCK_SQ_RC:-}" ] && { echo "squeue: error: fake rc \$MOCK_SQ_RC" >&2; exit "\$MOCK_SQ_RC"; }
cat "$CUR/mock/queue"
EOF
  cat > "$CUR/bin/sbatch" <<EOF
#!/bin/bash
n=\$((\$(cat "$CUR/mock/n")+1)); echo \$n > "$CUR/mock/n"
[ -n "\${MOCK_SB_FAIL:-}" ] && [ "\$n" = "\$MOCK_SB_FAIL" ] && { echo "sbatch: error: fake failure" >&2; exit 1; }
printf '%s\n' "\$*" >> "$CUR/mock/sbatch_calls"; echo \$((500000+n))
EOF
  chmod +x "$CUR/bin/"*
}
run_block() {
  local b=${1:-$BLOCK}
  ( cd "$CUR/home" && env -i HOME="$CUR/home" USER=tester PATH="$CUR/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 \
      GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 MOCK_SB_FAIL="${MOCK_SB_FAIL:-}" MOCK_SQ_RC="${MOCK_SQ_RC:-}" \
      bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
}
# 메인 저장소 클론의 'origin' = 그 경우의 bare 사본 (git clone 기본) — 블록의 fetch origin 이 그리로 간다
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
nsb() { wc -l < "$CUR/mock/sbatch_calls" | tr -d ' '; }
last_stage() { [ "$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c1-6)" = "== $1" ]; }
stopped_at() { has "⛔ 멈췄다" && ! has "✅ 냈다" && last_stage "$1"; }
want() { [ -z "${ONLY:-}" ] || [[ " $ONLY " == *" $1 "* ]]; }
W_of() { echo "$CUR/home/work/wt_gbsep"; }
expect_four() {  # 네 줄 · 이름 · 장 수 · CPU · PROBE · SRC 폴더
  local c=$CUR/mock/sbatch_calls
  [ "$(nsb)" = 4 ] || return 1
  ! grep -qF -- "--export=ALL" "$c" &&
  sed -n 1p "$c" | grep -q -- "-J r0p010 -t 02:00:00 --gres=gpu:rtx3090:3 -c 12 --export=NONE,NGPU=3,SRC=$(W_of)/$INP/010_0.25,REPO=$(W_of),PROBE=1 $(W_of)/tools/wad/run_gb_relax_ibb.sbatch" &&
  sed -n 2p "$c" | grep -q -- "-J r0p111 -t 02:00:00 --gres=gpu:rtx3090:3 -c 12 --export=NONE,NGPU=3,SRC=$(W_of)/$INP/111_0.45," &&
  sed -n 3p "$c" | grep -q -- "-J r0p110a -t 02:00:00 --gres=gpu:rtx3090:3 -c 12 --export=NONE,NGPU=3,SRC=$(W_of)/$INP/110_0.47," &&
  sed -n 4p "$c" | grep -q -- "-J r0p110b -t 02:00:00 --gres=gpu:rtx3090:4 -c 16 --export=NONE,NGPU=4,SRC=$(W_of)/$INP/110_0.47,"
}
c01() { mk_case c01; run_block "${1:-}"
  chk "c01 양성 (worktree 새로) — 냈다" eval 'has "✅ 냈다" && ! has "⛔"'
  chk "c01 sbatch 넷 · 인자 (이름 · 장 · CPU · PROBE · SRC)" expect_four
  chk "c01 감시 줄에 JOBID 넷" has "for j in 500001 500002 500003 500004;"; }
c02() { mk_case c02 wt; run_block "${1:-}"
  chk "c02 양성 (worktree 있음) — 냈다" eval 'has "✅ 냈다" && expect_four'; }
c03() { mk_case c03; echo "r0p111" > "$CUR/mock/queue"; run_block "${1:-}"
  chk "c03 음성 (같은 이름 잡) — ③ 에서 멈춤 · sbatch 0" eval 'stopped_at "③" && [ "$(nsb)" = 0 ] && has "같은 이름 잡이 큐에 있다"'; }
c04() { mk_case c04; echo "tampered" >> "$CUR/home/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"; run_block "${1:-}"
  chk "c04 음성 (pseudo 다름) — ② 에서 멈춤 · sbatch 0" eval 'stopped_at "②" && [ "$(nsb)" = 0 ] && has "입력 또는 pseudo 해시가 다르다"'; }
c05() { mk_case c05
  local S=$T/c05src F; git clone -q "$CUR/origin.git" "$S" && F=$(ls "$S/$INP/111_0.45/" | grep -E '^[0-9][0-9]_.*\.in$' | head -1) && [ -n "$F" ] \
    && echo "# changed" >> "$S/$INP/111_0.45/$F" \
    && ( cd "$S/$INP/111_0.45" && L=$(awk '{print $2}' SHA256SUMS) && sha256sum $L > SHA256SUMS.new && mv SHA256SUMS.new SHA256SUMS && sha256sum -c --quiet SHA256SUMS ) \
    && git -C "$S" -c user.name=t -c user.email=t@t commit -qam "inputs changed" && git -C "$S" push -q origin "$BR"
  run_block "${1:-}"
  chk "c05 음성 (origin 입력이 바뀜 · SHA256SUMS 도 같이 다시 씀) — ② 검수본 해시에서 멈춤 · sbatch 0" eval '[ "$(git -C "$CUR/origin.git" log --oneline | wc -l)" = 2 ] && stopped_at "②" && [ "$(nsb)" = 0 ]'; }
c06() { mk_case c06 wt; echo "# local edit" >> "$(W_of)/$INP/010_0.25/R0.txt"; run_block "${1:-}"
  chk "c06 음성 (worktree 의 R0.txt 를 손으로 고침) — 멈춤 · sbatch 0" eval 'has "⛔ 멈췄다" && [ "$(nsb)" = 0 ]'; }
c07() { mk_case c07; git -C "$CUR/origin.git" branch -q -m "$BR" other-branch; run_block "${1:-}"
  chk "c07 음성 (브랜치 없음) — ① 에서 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c08() { mk_case c08; MOCK_SB_FAIL=2 run_block "${1:-}"
  chk "c08 음성 (둘째 sbatch 실패) — 그 뒤 안 냄 · 앞서 낸 잡 이름" eval 'stopped_at "④" && [ "$(nsb)" = 1 ] && has "앞서 낸 잡: 500001"'; }
c09() { mk_case c09; MOCK_SQ_RC=2 run_block "${1:-}"
  chk "c09 음성 (P0-5 squeue 실패 rc=2) — ③ 에서 멈춤 · sbatch 0 · 빈 큐로 통과 금지" eval 'stopped_at "③" && [ "$(nsb)" = 0 ] && has "squeue 조회 실패"'; }
CASES="c01 c02 c03 c04 c05 c06 c07 c08 c09"

if [ "$MODE" = --mutate ]; then
  MT=(); MO=(); MN=(); mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); }
  mut c05 '| sha256sum -c --quiet - )' '| true )'
  mut c04 '&& ( cd "$P" && sha256sum -c --quiet "$I/$t/PSEUDO_SHA256" )' ''
  mut c06 '( cd "$I/$t" && sha256sum -c --quiet SHA256SUMS ) && ' ''
  mut c03 '! printf '"'"'%s\n'"'"' "$SQ" | grep -qxE '"'"'r0p(010|111|110a|110b)'"'"' ||' 'true ||'
  mut c09 'SQ=$(squeue -u "$USER" -h -o "%j") || { echo "⛔ squeue 조회 실패 — 큐 확인 불가"; false; }; } &&' 'SQ=$(squeue -u "$USER" -h -o "%j") || true; } &&'
  mut c08 '|| { echo "⛔ sbatch 실패 ($1) — 앞서 낸 잡: ${JS:-없음}"; exit 1; }' ''
  red=0; tot=0
  for i in "${!MT[@]}"; do want "${MT[$i]}" || continue; tot=$((tot+1)); MB=${BLOCK/"${MO[$i]}"/"${MN[$i]}"}
    [ "$MB" = "$BLOCK" ] && { echo "  ⚠ 변이 $tot (${MT[$i]}) — 찾을 글이 없다: ${MO[$i]}"; continue; }
    b0=$bad; ok0=$ok; "${MT[$i]}" "$MB" >/dev/null 2>&1
    if [ "$bad" -gt "$b0" ]; then red=$((red+1)); echo "  ✓ 변이 $tot (${MT[$i]}) 빨강"; else echo "  ✗ 변이 $tot (${MT[$i]}) 초록으로 남음 — ${MO[$i]:0:60}"; fi
    bad=$b0; ok=$ok0; done
  echo "r0p 블록 변이 $red/$tot 빨강"; [ "$red" = "$tot" ]; exit $?
fi

CUR=""
chk "구조: 첫 줄 set +H" test "$(head -1 <<< "$BLOCK0")" = "set +H"
chk "구조: bash -n" bash -n <(printf '%s\n' "$BLOCK0")
chk "구조: 검수본 해시 셋 = 사전-채움 봉인 픽스처 (.in·manifest 는 HEAD 와 동일)" bash -c 'for t in 010_0.25 111_0.45 110_0.47; do h=$(sha256sum < "$4/$t/SHA256SUMS" | cut -c1-64); grep -qF "$h  $t/SHA256SUMS" <<< "$3" || exit 1; diff -q <(grep -v "  R0.txt$" "$1/$2/$t/SHA256SUMS") <(grep -v "  R0.txt$" "$4/$t/SHA256SUMS") >/dev/null || exit 1; done' _ "$REPO" "$INP" "$BLOCK0" "$T/prefill"
chk "구조: 명시적 --export=NONE 사용 (--export=ALL 금지)" bash -c 'grep -qF -- "--export=NONE," <<< "$1" && ! grep -qF -- "--export=ALL" <<< "$1"' _ "$BLOCK0"
chk "구조: 장 수 = 카드 (010 · 111 = 3 · 110 = 3 과 4)" grep -qF '"r0p010 010_0.25 3" "r0p111 111_0.45 3" "r0p110a 110_0.47 3" "r0p110b 110_0.47 4"' <<< "$BLOCK0"
chk "구조: PROBE=1 · 2 시간 한도 · GPU 마다 CPU 4" bash -c 'grep -qF "PROBE=1" <<< "$1" && grep -qF -- "-t 02:00:00" <<< "$1" && grep -qF -- "-c \$((4*\$3))" <<< "$1"' _ "$BLOCK0"
for c in $CASES; do want "$c" && "$c"; done
echo "r0p 블록 시험 $ok/$((ok+bad))"
[ "$bad" = 0 ]
