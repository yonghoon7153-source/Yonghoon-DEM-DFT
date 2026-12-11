#!/usr/bin/env bash
# =============================================================================
# test_stage2_gbrlx010_block.sh — DEM 03 2단계 첫 잡 (gbrlx010 · 010_0.25 · 3장) 제출 블록 (§19) 가짜 HOME 시험
#
#   bash tools/wad/test_stage2_gbrlx010_block.sh           # 구조 + 양성 2 + 음성 8
#   bash tools/wad/test_stage2_gbrlx010_block.sh --mutate  # 검사 한 줄씩 끄고 빨개지는지 → '변이 k/K 빨강'
#   KEEP=1 · ONLY="c01 c07" · VERBOSE=1
#
# 블록 원문은 kb/projects/dem_request03_lpscl_gb_2026_12_07.md 의
# '## 19. ibb R0 채움 완료' 절 첫 ```bash 울타리에서 그대로 읽는다.
#
# 가짜: HOME · bare origin (agy/evac-2026-12-09) · squeue · sbatch · 가짜 P/Cl UPF (li/s 는 진짜 UPF)
# 진짜: bash · coreutils · git · sha256sum · r0-fill 뒤 실제 입력 세 폴더 및 실행기 파일
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=$REPO/kb/projects/dem_request03_lpscl_gb_2026_12_07.md
HEADING='## 19. ibb R0 채움 완료'
INP=db/inputs/dem_req03_gb_relax_2026_12_08
PPSRC=$REPO/db/inputs/li2s_neb_cellconv_2026_10_09/pseudo
BR=agy/evac-2026-12-09
MODE=${1:-test}

BLOCK0=$(awk -v h="$HEADING" 'index($0, h) == 1 {f=1; next} f && /^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC")
[ -n "$BLOCK0" ] || { echo "⛔ 블록을 못 찾았다: $DOC '$HEADING'"; exit 2; }
BLOCK=$BLOCK0

T=$(mktemp -d "${TMPDIR:-/tmp}/s2sub.XXXXXX")
trap '[ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || rm -rf "$T"' EXIT

printf 'fake P UPF s2\n' > "$T/fakeP"; printf 'fake Cl UPF s2\n' > "$T/fakeCl"
FP=$(sha256sum < "$T/fakeP" | cut -c1-64); FC=$(sha256sum < "$T/fakeCl" | cut -c1-64)

mkorigin() {
  local S=$T/src; rm -rf "$S"; mkdir -p "$S/tools/wad" "$S/tools/electronic" "$S/$(dirname $INP)"
  cp -r "$REPO/$INP" "$S/$INP"
  cp "$REPO/tools/wad/run_gb_relax_ibb.sbatch" "$S/tools/wad/"
  cp "$REPO/tools/electronic/watch_qe_chain_ibb.sh" "$S/tools/electronic/"
  local f
  for f in "$S/$INP"/*/PSEUDO_SHA256; do
    sed -i -e "s/^[0-9a-f]\{64\}  P\.pbe-n-rrkjus_psl\.1\.0\.0\.UPF$/$FP  P.pbe-n-rrkjus_psl.1.0.0.UPF/" \
           -e "s/^[0-9a-f]\{64\}  cl_pbe_v1\.4\.uspp\.F\.UPF$/$FC  cl_pbe_v1.4.uspp.F.UPF/" "$f"
  done
  git -C "$S" init -q -b "$BR" && git -C "$S" -c user.name=t -c user.email=t@t add -A \
    && git -C "$S" -c user.name=t -c user.email=t@t commit -q -m "r0-filled base"
  git clone -q --bare "$S" "$T/origin.git"
}
mkorigin || { echo "⛔ 가짜 origin 생성 실패"; exit 2; }

ok=0; bad=0; FAILED=""
want() { [ -z "${ONLY:-}" ] || grep -qw -- "$1" <<< "$ONLY"; }
chk() {
  local n=$1; shift
  if "$@"; then ok=$((ok+1)); else
    bad=$((bad+1)); FAILED="$FAILED $n"; echo "  ✗ $n"
    [ -n "${VERBOSE:-}" ] && [ -f "${CUR:-/x}/out.txt" ] && tail -12 "$CUR/out.txt" | sed 's/^/      │ /'
  fi
}

mk_case() {
  CUR=$T/$1; local H=$CUR/home
  mkdir -p "$CUR/bin" "$CUR/mock" "$H/work/pseudo"
  cp -r "$T/origin.git" "$CUR/origin.git"
  git clone -q "$CUR/origin.git" "$H/work/Yonghoon-DEM-DFT" 2>/dev/null
  [ "${2:-}" = wt ] && git -C "$H/work/Yonghoon-DEM-DFT" worktree add -q --detach "$H/work/wt_gbsep" HEAD
  cp "$PPSRC/li_pbe_v1.4.uspp.F.UPF" "$PPSRC/s_pbe_v1.4.uspp.F.UPF" "$H/work/pseudo/"
  cp "$T/fakeP" "$H/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"
  cp "$T/fakeCl" "$H/work/pseudo/cl_pbe_v1.4.uspp.F.UPF"
  : > "$CUR/mock/queue"; : > "$CUR/mock/sbatch_calls"
  cat > "$CUR/bin/squeue" <<EOF
#!/bin/bash
[ -n "\${MOCK_SQ_RC:-}" ] && { echo "squeue: error: fake rc \$MOCK_SQ_RC" >&2; exit "\$MOCK_SQ_RC"; }
cat "$CUR/mock/queue"
EOF
  cat > "$CUR/bin/sbatch" <<EOF
#!/bin/bash
[ "\${MOCK_SB_FAIL:-0}" = 1 ] && { echo "sbatch: error: fake failure" >&2; exit 1; }
printf '%s\n' "\$*" >> "$CUR/mock/sbatch_calls"
[ "\${MOCK_SB_EMPTY:-0}" = 1 ] && exit 0
echo 510001
EOF
  chmod +x "$CUR/bin/"*
}

run_block() {
  local b=${1:-$BLOCK}
  ( cd "$CUR/home" && env -i HOME="$CUR/home" USER=tester PATH="$CUR/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 \
      GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 \
      MOCK_SB_FAIL="${MOCK_SB_FAIL:-0}" MOCK_SB_EMPTY="${MOCK_SB_EMPTY:-0}" MOCK_SQ_RC="${MOCK_SQ_RC:-}" \
      bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
}
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
nsb() { wc -l < "$CUR/mock/sbatch_calls" | tr -d ' '; }
last_stage() { [ "$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c1-6)" = "== $1" ]; }
stopped_at() { has "⛔ 멈췄다" && ! has "✅ 냈다" && last_stage "$1"; }
W_of() { echo "$CUR/home/work/wt_gbsep"; }

expect_one() {
  local c=$CUR/mock/sbatch_calls
  [ "$(nsb)" = 1 ] || return 1
  ! grep -qF -- "--export=ALL" "$c" &&
  grep -qF -- "-J gbrlx010 --gres=gpu:rtx3090:3 -c 12 --export=NONE,NGPU=3,SRC=$(W_of)/$INP/010_0.25,REPO=$(W_of) $(W_of)/tools/wad/run_gb_relax_ibb.sbatch" "$c" &&
  ! grep -qF "PROBE=" "$c"
}

c01() { mk_case c01; run_block "${1:-}"
  chk "c01 양성 (worktree 새로) — 냈다" eval 'has "✅ 냈다 (gbrlx010 510001)" && ! has "⛔"'
  chk "c01 sbatch 1건 정확한 인자 (3장 · CPU 12 · PROBE 없음)" expect_one
  chk "c01 감시 줄에 JOBID 510001" has "watch_qe_chain_ibb.sh 510001"; }
c02() { mk_case c02 wt; run_block "${1:-}"
  chk "c02 양성 (기존 깨끗한 worktree) — 냈다" eval 'has "✅ 냈다 (gbrlx010 510001)" && expect_one'; }
c03() { mk_case c03 wt; echo "# dirty" >> "$(W_of)/$INP/010_0.25/R0.txt"; run_block "${1:-}"
  chk "c03 음성 (worktree 더러움) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c04() { mk_case c04; git -C "$CUR/origin.git" branch -q -m "$BR" other-br; run_block "${1:-}"
  chk "c04 음성 (브랜치 없음) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c05() { mk_case c05
  local S=$T/c05s; rm -rf "$S"; git clone -q "$CUR/origin.git" "$S"
  echo "# changed" >> "$S/$INP/010_0.25/01_gb_relax.in"
  ( cd "$S/$INP/010_0.25" && L=$(awk '{print $2}' SHA256SUMS) && sha256sum $L > SHA256SUMS.n && mv SHA256SUMS.n SHA256SUMS )
  git -C "$S" -c user.name=t -c user.email=t@t commit -qam "changed" && git -C "$S" push -q origin "$BR"
  run_block "${1:-}"
  chk "c05 음성 (origin 입력+SHA256SUMS 변경) — ② 검수본 해시 멈춤 · sbatch 0" eval 'stopped_at "②" && [ "$(nsb)" = 0 ]'; }
c06() { mk_case c06; echo "bad" >> "$CUR/home/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"; run_block "${1:-}"
  chk "c06 음성 (pseudo 해시 불일치) — ② 멈춤 · sbatch 0" eval 'stopped_at "②" && [ "$(nsb)" = 0 ]'; }
c07() { mk_case c07
  local S=$T/c07s; rm -rf "$S"; git clone -q "$CUR/origin.git" "$S"
  echo "# tampered" >> "$S/tools/wad/run_gb_relax_ibb.sbatch"
  git -C "$S" -c user.name=t -c user.email=t@t commit -qam "tamper sbatch" && git -C "$S" push -q origin "$BR"
  run_block "${1:-}"
  chk "c07 음성 (실행기 sbatch 해시 불일치) — ② 멈춤 · sbatch 0" eval 'stopped_at "②" && [ "$(nsb)" = 0 ]'; }
c08() { mk_case c08; echo "gbrlx111" > "$CUR/mock/queue"; run_block "${1:-}"
  chk "c08 음성 (2단계 본 잡 gbrlx111 큐에 있음) — ③ 멈춤 · sbatch 0" eval 'stopped_at "③" && [ "$(nsb)" = 0 ]'; }
c09() { mk_case c09; MOCK_SB_FAIL=1 run_block "${1:-}"
  chk "c09 음성 (sbatch 실패) — ④ 멈춤 · sbatch 0" eval 'stopped_at "④" && [ "$(nsb)" = 0 ]'; }
c10() { mk_case c10; MOCK_SB_EMPTY=1 run_block "${1:-}"
  chk "c10 음성 (sbatch 빈 JOBID) — ④ 멈춤" stopped_at "④"; }
# c11: R0.txt 의 NGPU=3 줄이 다른 값으로 바뀐 경우 (검수본 해시만 일치시키면 grep 가드가 독립 차단)
c11() { mk_case c11
  local S=$T/c11s; rm -rf "$S"; git clone -q "$CUR/origin.git" "$S"
  sed -i 's/PER_CARD_GB=16\.94/PER_CARD_GB=none/' "$S/$INP/010_0.25/R0.txt"
  ( cd "$S/$INP/010_0.25" && L=$(awk '{print $2}' SHA256SUMS) && sha256sum $L > SHA256SUMS.n && mv SHA256SUMS.n SHA256SUMS )
  local nh; nh=$(sha256sum < "$S/$INP/010_0.25/SHA256SUMS" | cut -c1-64)
  git -C "$S" -c user.name=t -c user.email=t@t commit -qam "r0 none" && git -C "$S" push -q origin "$BR"
  local b=${1:-$BLOCK}
  b=${b/"efee2118a967ad469458b16ddb2471f75319c78e24861f177ad49c0f100afe8a"/"$nh"}
  run_block "$b"
  chk "c11 음성 (R0.txt NGPU=3 16.94 아님) — ② R0 grep 멈춤 · sbatch 0" eval 'stopped_at "②" && has "16.94 줄이 없다" && [ "$(nsb)" = 0 ]'; }

c12() { mk_case c12; MOCK_SQ_RC=2 run_block "${1:-}"
  chk "c12 음성 (P0-5 squeue 실패 rc=2) — ③ 멈춤 · sbatch 0 · 빈 큐로 통과 금지" eval 'stopped_at "③" && [ "$(nsb)" = 0 ] && has "squeue 조회 실패"'; }
CASES="c01 c02 c03 c04 c05 c06 c07 c08 c09 c10 c11 c12"

if [ "$MODE" = --mutate ]; then
  MT=(); MO=(); MN=()
  mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); }
  mut c03 '[ -z "$(git -C "$W" status --porcelain)" ] ||' 'true ||'
  mut c05 '| sha256sum -c --quiet - )' '| true )'
  mut c11 "grep -qE '^NGPU=3 PER_CARD_GB=16\.94 ' \"\$I/010_0.25/R0.txt\" ||" 'true ||'
  mut c06 '&& ( cd "$P" && sha256sum -c --quiet "$I/010_0.25/PSEUDO_SHA256" )' ''
  mut c07 '&& ( cd "$W" && printf '\''%s\n'\'' "a90899a8362025e0d0e9430a6b4db445909a91e908fedd2f9501472101e415f1  tools/wad/run_gb_relax_ibb.sbatch" | sha256sum -c --quiet - )' ''
  mut c08 '! printf '\''%s\n'\'' "$SQ" | grep -qxE '\''gbrlx(010|111|110)'\'' ||' 'true ||'
  mut c12 'SQ=$(squeue -u "$USER" -h -o "%j") || { echo "⛔ squeue 조회 실패 — 큐 확인 불가"; false; }; } &&' 'SQ=$(squeue -u "$USER" -h -o "%j") || true; } &&'
  mut c10 '&& [ -n "$J" ]' ''
  red=0; tot=0
  for i in "${!MT[@]}"; do
    tgt=${MT[$i]}; old=${MO[$i]}; new=${MN[$i]}
    want "$tgt" || continue
    tot=$((tot+1))
    MB=${BLOCK/"$old"/"$new"}
    if [ "$MB" = "$BLOCK" ]; then echo "  ⚠ 변이 $tot ($tgt) — 찾을 글이 없다: $old"; continue; fi
    b0=$bad; ok0=$ok; F0=$FAILED
    $tgt "$MB" > "$T/mut_$tot.log" 2>&1
    if [ "$bad" -gt "$b0" ]; then red=$((red+1)); echo "  ✓ 변이 $tot ($tgt) 빨강 — $(printf '%s' "$old" | cut -c1-60)"
    else echo "  ✗ 변이 $tot ($tgt) 초록으로 남음 — $(printf '%s' "$old" | cut -c1-60)"; fi
    bad=$b0; ok=$ok0; FAILED=$F0
  done
  echo "s2-gbrlx010 블록 변이 $red/$tot 빨강"; [ "$red" = "$tot" ]; exit $?
fi

CUR=""
chk "구조: 첫 줄 set +H" test "$(head -1 <<< "$BLOCK0")" = "set +H"
chk "구조: 둘째 줄 DEM 12-08 1저자 통지 조건 명시" bash -c 'sed -n 2p <<< "$1" | grep -q "DEM 12-08 조건"' _ "$BLOCK0"
chk "구조: bash -n 통과" bash -n <(printf '%s\n' "$BLOCK0")
chk "구조: 대상 브랜치 = agy/evac-2026-12-09" grep -q '^B=agy/evac-2026-12-09;' <<< "$BLOCK0"
chk "구조: r0-fill 뒤 세 폴더 SHA256SUMS 해시 = 현재 저장소" bash -c '
  for t in 010_0.25 111_0.45 110_0.47; do
    h=$(sha256sum < "$1/$t/SHA256SUMS" | cut -c1-64); grep -qF "$h  $t/SHA256SUMS" <<< "$2" || exit 1
  done' _ "$REPO/$INP" "$BLOCK0"
chk "구조: 실행기 run_gb_relax_ibb.sbatch 해시 = 현재 저장소" bash -c '
  h=$(sha256sum < "$1/tools/wad/run_gb_relax_ibb.sbatch" | cut -c1-64); grep -qF "$h  tools/wad/run_gb_relax_ibb.sbatch" <<< "$2"' _ "$REPO" "$BLOCK0"
chk "구조: git --no-pager 사용 (페이저 멈춤 방지)" grep -qF "git --no-pager" <<< "$BLOCK0"
chk "구조: 명시적 --export=NONE 사용 (--export=ALL 금지)" bash -c 'grep -qF -- "--export=NONE," <<< "$1" && ! grep -qF -- "--export=ALL" <<< "$1"' _ "$BLOCK0"

for c in $CASES; do want "$c" && "$c"; done
echo "s2-gbrlx010 블록 시험 $ok/$((ok+bad))"
[ "$bad" = 0 ]
