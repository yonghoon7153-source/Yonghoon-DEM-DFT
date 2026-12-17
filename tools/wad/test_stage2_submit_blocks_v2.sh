#!/usr/bin/env bash
# =============================================================================
# test_stage2_submit_blocks_v2.sh — DEM 03 2단계 gbrlx111 · gbrlx110 제출 블록 v2 가짜 HOME 시험
#
#   bash tools/wad/test_stage2_submit_blocks_v2.sh           # 구조 + 두 블록 양성 · 음성 + 실제 실행기 종단 (잡 환경 = --export 목록 + SLURM_* 만) · 감시 화면
#   bash tools/wad/test_stage2_submit_blocks_v2.sh --mutate  # 블록 검사를 하나씩 끄고 그 검사를 겨눈 경우가 빨개지는지 → '변이 k/K 빨강'
#   KEEP=1 · ONLY="t111_c01 t110_c27" · VERBOSE=1 · SHOW=1 (t111 c14 감시 화면 두 장을 찍는다)
#   S2V2_DOC=<블록 문서> 면 그 문서의 블록을 돈다 (고치기 전 판으로 빨강 전 확인 · 구조 · 경우 · 변이 다)
#
# 블록 원문 = kb/projects/dem_req03_stage2_submit_blocks_v2_2026_12_15.md 의 '## gbrlx111 블록' · '## gbrlx110 블록' 아래 첫 ```bash 울타리.
# 공용 부품 = tools/wad/stage2_submit_testkit.sh (진짜 ELF 가짜 pw.x · Slurm --export 흉내 · root 면 setpriv 로 DAC 우회 권한 뺌).
#
# 가짜: HOME · bare origin (claude/evac-2026-12-16 · 옛 판 (2단계 입력 없음) → 입력 판) · squeue · sinfo · sbatch · sacct ·
#       git (c01f · c02f — 진짜 git 을 감싸 fetch 뒤 그 저장소 FETCH_HEAD 를 옛 판으로 덮는다 · 12-17 리뷰 GM P2-b) · grep (c08h — 큐 이름 grep 만 끝 코드 2 · GM P2-f) ·
#       pw.x (진짜 ELF · 짧은 QE 출력 · c26g–i 는 드라이버 libcuda.so.1 에도 링크된 ELF) ·
#       링크 HOME (c28 · c28b · c28c — HOME 은 실제 폴더 (data/zz_acct_…) 를 가리키는 링크 · ibb 12-15 꼴 · c28 의 ldd = 시험 ldd 출력의 논리 HOME 을 실제 경로로 바꾸는 가짜 ·
#       c28d = 그 링크 HOME 끝에 / · c28e = HOME 은 보통 폴더이고 ~/apps 가 다른 곳 (data/zz_acct_…) 을 가리키는 중간 링크 — 리뷰 GL R15) ·
#       \$TK_MPI_SO · \$TK_CUDART_SO (호스트에 없을 soname — 리뷰 GL R20) · libcuda.so.1 (TK_LD 밖 nodedrv — 로그인 노드엔 없음 흉내) · mpirun · nvidia-smi (--gres 장 수) · hostname · P/Cl UPF (li/s 는 진짜 UPF)
# 진짜: bash · coreutils · git · ldd · 동적 링커 · sha256sum · awk · 실행기 run_gb_relax_ibb.sbatch · 런타임 lib · 감시 도구 ·
#       입력 세 폴더 (저장소 그대로 · PSEUDO_SHA256 의 P/Cl 두 줄만 가짜 지문 → 블록의 정본 PP 목록 sha256 도 시험 안에서만 바꿔 끼운다)
#
# 못 하는 것: ibb 의 진짜 Slurm (목록 꼴 --export 가 실제로 넘기는 것 · slurmstepd 가 HOME 을 채우는지 · 파티션 한도 출력 꼴 · 대기) ·
#   로그인 노드 · GPU 노드의 진짜 라이브러리 구성 (ibb pw.x 가 libcuda.so.1 에 직접 링크하는지 · gnu12 libstdc++ · RPATH) · 진짜 pw.x · GPU 메모리 (110 의 24 GB 위험은 못 잰다) ·
#   가짜 QE 출력은 짧은 꼴이라 실행기 게이트 · 감시 판정의 세부 (BFGS · 힘 · 쌍극자) 는 실행기 · 감시 도구 자체 시험 몫이다 ·
#   PATH 를 뺀 꼴의 음성은 이 하네스에서 '가짜 nvidia-smi 를 못 찾아 GPU 0 장' 으로 멈춘다 (ibb 에서는 다른 곳에서 멈추거나 돌 수도 있다 — 하네스가 PATH 를 새지 않는다는 증거).
# =============================================================================
set -u
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=${S2V2_DOC:-$REPO/kb/projects/dem_req03_stage2_submit_blocks_v2_2026_12_15.md}
HUB=$REPO/kb/projects/dem_request03_lpscl_gb_2026_12_07.md
INP=db/inputs/dem_req03_gb_relax_2026_12_08
PPSRC=$REPO/db/inputs/li2s_neb_cellconv_2026_10_09/pseudo
BR=claude/evac-2026-12-16
RUNNER_PIN=a2c302fdae8c3c436003d6e0a587763b05f3c9c079e309bc1f8814563b9fd0f3
S010=efee2118a967ad469458b16ddb2471f75319c78e24861f177ad49c0f100afe8a
S111=42f4aa1e56ef222b345bfd722c134055554ad23b773718bbd98621d7d7f1f4c2
S110=8a90c7170420e9c811849c350144acf2e34e7b9fbc27b61069a05cb27f867ac5
MODE=${1:-test}
REAL_GIT=$(command -v git); REAL_GREP=$(command -v grep)
# shellcheck source=tools/wad/stage2_submit_testkit.sh
. "$REPO/tools/wad/stage2_submit_testkit.sh"

grab() { awk -v h="$1" 'index($0, h) == 1 {f=1; next} f && /^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$2"; }
B111_0=$(grab "## gbrlx111 블록" "$DOC"); B110_0=$(grab "## gbrlx110 블록" "$DOC")
[ -n "$B111_0" ] && [ -n "$B110_0" ] || { echo "⛔ 블록을 못 찾았다: $DOC ('## gbrlx111 블록' · '## gbrlx110 블록' 아래 bash 울타리)"; exit 2; }

T=$(mktemp -d "${TMPDIR:-/tmp}/s2v2.XXXXXX") && [ -d "$T" ] || { echo "⛔ 임시 폴더를 못 만든다 (TMPDIR=${TMPDIR:-/tmp})"; exit 2; }
trap '[ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || { chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"; }' EXIT
tk_init "$T" || exit 2
[ ${#TK_PRIV[@]} -gt 0 ] && echo "  (root — 실행기는 setpriv 로 DAC 우회 권한을 빼고 돈다)"

printf 'fake P UPF v2\n' > "$T/fakeP"; printf 'fake Cl UPF v2\n' > "$T/fakeCl"
FP=$(sha256sum < "$T/fakeP" | cut -c1-64); FC=$(sha256sum < "$T/fakeCl" | cut -c1-64)
REAL_PP_SHA=$(sha256sum < "$REPO/$INP/111_0.45/PSEUDO_SHA256" | cut -c1-64)
REAL_RUNNER_SHA=$(sha256sum < "$REPO/tools/wad/run_gb_relax_ibb.sbatch" | cut -c1-64)

mock_pp_list() {  # $1 = PSEUDO_SHA256 — P/Cl 두 줄만 가짜 UPF 지문으로
  sed -i -e "s/^[0-9a-f]\{64\}  P\.pbe-n-rrkjus_psl\.1\.0\.0\.UPF$/$FP  P.pbe-n-rrkjus_psl.1.0.0.UPF/" \
         -e "s/^[0-9a-f]\{64\}  cl_pbe_v1\.4\.uspp\.F\.UPF$/$FC  cl_pbe_v1.4.uspp.F.UPF/" "$1"
}
fill_pseudo() {  # $1 = 폴더 — li/s 진짜 UPF · P/Cl 가짜
  mkdir -p "$1" && cp "$PPSRC/li_pbe_v1.4.uspp.F.UPF" "$PPSRC/s_pbe_v1.4.uspp.F.UPF" "$1/" \
    && cp "$T/fakeP" "$1/P.pbe-n-rrkjus_psl.1.0.0.UPF" && cp "$T/fakeCl" "$1/cl_pbe_v1.4.uspp.F.UPF"
}
gcommit() { git -C "$1" -c user.name=t -c user.email=t@t add -A && git -C "$1" -c user.name=t -c user.email=t@t commit -q -m "$2"; }
reseal() { ( cd "$1" && L=$(awk '{print $2}' SHA256SUMS) && sha256sum $L > SHA256SUMS.n && mv SHA256SUMS.n SHA256SUMS ); }

# ── 가짜 origin: 옛 판 (도구만) → 입력 판 (세 폴더 · PP 목록 가짜 지문) ─────────────────────────────────────────
mkorigin() {
  local S=$T/src f; rm -rf "$S"; mkdir -p "$S/tools/wad" "$S/tools/electronic" "$S/tools/lib"
  cp "$REPO/tools/wad/run_gb_relax_ibb.sbatch" "$S/tools/wad/" && cp "$REPO/tools/electronic/watch_qe_chain_ibb.sh" "$S/tools/electronic/" \
    && cp "$REPO/tools/lib/qe_gpu_runtime.sh" "$S/tools/lib/" || return 1
  git -C "$S" init -q -b "$BR" && gcommit "$S" "old (no stage-2 inputs)" || return 1
  mkdir -p "$S/$(dirname "$INP")" && cp -r "$REPO/$INP" "$S/$INP" || return 1
  for f in 010_0.25 111_0.45 110_0.47; do mock_pp_list "$S/$INP/$f/PSEUDO_SHA256"; done
  ( cd "$T" && mkdir -p chk && fill_pseudo "$T/chk/pp" && cd "$T/chk/pp" && sha256sum -c --quiet "$S/$INP/111_0.45/PSEUDO_SHA256" ) || { echo "fixture: 가짜 PP 목록 불일치"; return 1; }
  gcommit "$S" "stage-2 inputs" && git clone -q --bare "$S" "$T/origin.git"
}
mkorigin || { echo "⛔ 가짜 origin 생성 실패"; exit 2; }
OLD=$(git -C "$T/origin.git" rev-parse "$BR~1"); TIP=$(git -C "$T/origin.git" rev-parse "$BR")
MOCK_PP_SHA=$(sha256sum < "$T/src/$INP/111_0.45/PSEUDO_SHA256" | cut -c1-64)
BLOCK111=${B111_0//"$REAL_PP_SHA"/"$MOCK_PP_SHA"}; BLOCK110=${B110_0//"$REAL_PP_SHA"/"$MOCK_PP_SHA"}

set_target() {
  case $1 in
    111) TID=t111; JOB=gbrlx111; FACE=111_0.45; NG=3; CPUS=12; R0V=16.62; EXP_S=$S111; BLOCK=$BLOCK111; OKDEF=unset;;
    110) TID=t110; JOB=gbrlx110; FACE=110_0.47; NG=4; CPUS=16; R0V=19.76; EXP_S=$S110; BLOCK=$BLOCK110; OKDEF=1;;
  esac
}

ok=0; bad=0; FAILED=""
want() { [ -z "${ONLY:-}" ] || grep -qw -- "$1" <<< "$ONLY"; }
chk() {
  local n=$1; shift
  if "$@"; then ok=$((ok+1)); else
    bad=$((bad+1)); FAILED="$FAILED $n"; echo "  ✗ $n"
    [ -n "${VERBOSE:-}" ] && [ -f "${CUR:-/x}/out.txt" ] && tail -12 "$CUR/out.txt" | sed 's/^/      │ /'
  fi
}

mk_case() {  # $1 = 이름 · $2 = wt (옛 판 worktree 를 미리) · $3 = HOME 폴더 이름 (쉼표 시험)
  CUR=$T/$1; CH=$CUR/${3:-home}
  chmod -R u+w "$CUR" 2>/dev/null; rm -rf "$CUR"; mkdir -p "$CH/work"
  cp -r "$T/origin.git" "$CUR/origin.git"
  git clone -q "$CUR/origin.git" "$CH/work/Yonghoon-DEM-DFT" 2>/dev/null
  [ "${2:-}" = wt ] && git -C "$CH/work/Yonghoon-DEM-DFT" worktree add -q --detach "$CH/work/wt_gbsep" "$OLD"
  fill_pseudo "$CH/work/pseudo"
  tk_install_qe "$CH" "$CUR/bin" && tk_mock_slurm "$CUR/bin" "$CUR/mock"
  CPATH="$CUR/bin:/usr/local/bin:/usr/bin:/bin"; CLD=$TK_LD; OKX=$OKDEF
  : > "$CUR/qran.txt"
  # pw.x 가 할 일 — 돈 단계를 qran.txt 에 · 장마다 GPU 메모리 줄 · 짧은 QE 출력 (실행기 게이트가 받는 꼴)
  cat > "$CH/apps/qe-7.4.1-gpu/bin/pw.x.sh" <<EOF
echo "\$4" >> "$CUR/qran.txt"
for ((g = 0; g < $NG; g++)); do echo "\$g, 2010\$g"; done >> gpumem.csv
_nat=\$(awk '/^[ \t]*nat[ \t]*=/ { gsub(/[^0-9]/, "", \$0); print \$0; exit }' "\$4"); [ -n "\$_nat" ] || _nat=1
printf '     number of atoms/cell      = %12d\n' "\$_nat"
echo '!    total energy              =      -1.000 Ry'
echo '     convergence has been achieved in  10 iterations'
echo '     Forces acting on atoms (cartesian axes, Ry/au):'
awk -v n="\$_nat" 'BEGIN { for (i=1; i<=n; i++) printf "     atom %4d type  1   force =     0.00000000    0.00000000    0.00000000\n", i }'
echo '     Total force =     0.000000     Total SCF correction =     0.000000'
if grep -q "calculation *= *'relax'" "\$4" 2>/dev/null; then echo '     bfgs converged in   1 scf cycles and   0 bfgs steps'; fi
echo '     JOB DONE.'
EOF
}

LAST_RC=0
run_block() {  # $1 = 블록 · CPATH (블록 셸 PATH) · CLD (LD_LIBRARY_PATH · 'unset' = 안 줌) · OKX (OK110 · 'unset' = 안 줌) · XENV (더 줄 변수 하나)
  local b=$1; local -a xe=()
  [ "$CLD" = unset ] || xe+=(LD_LIBRARY_PATH="$CLD")
  [ "$OKX" = unset ] || xe+=(OK110="$OKX")
  [ -n "${XENV:-}" ] && xe+=("$XENV")
  ( cd "$CH" && env -i HOME="$CH" USER=tester PATH="$CPATH" LANG=C.UTF-8 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 \
      MOCK_SB_FAIL="${MOCK_SB_FAIL:-0}" MOCK_SB_EMPTY="${MOCK_SB_EMPTY:-0}" MOCK_SB_OUT="${MOCK_SB_OUT:-}" MOCK_SQ_RC="${MOCK_SQ_RC:-}" \
      MOCK_SI_RC="${MOCK_SI_RC:-}" MOCK_SI_EMPTY="${MOCK_SI_EMPTY:-0}" MOCK_SI_OUT="${MOCK_SI_OUT:-}" \
      ${xe[@]+"${xe[@]}"} bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
  LAST_RC=$?
  return $LAST_RC
}
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
nsb() { wc -l < "$CUR/mock/sbatch_calls" | tr -d ' '; }
last_stage() { [ "$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c1-6)" = "== $1" ]; }
stopped_at() { [ "$LAST_RC" -ne 0 ] && has "⛔ 멈췄다" && ! has "✅ 냈다" && last_stage "$1"; }
W_of() { echo "$CH/work/wt_gbsep"; }
head_is() { [ "$(git -C "$(W_of)" rev-parse HEAD 2>/dev/null)" = "$1" ]; }
no_wt() { [ ! -e "$(W_of)" ]; }
expect_one() {
  local c=$CUR/mock/sbatch_calls
  [ "$(nsb)" = 1 ] || return 1
  ! grep -qE -- '--export=(ALL|NONE)|PROBE=|RUN_DIR=' "$c" &&
  [ "$(cat "$c")" = "--parsable -J $JOB --gres=gpu:rtx3090:$NG -c $CPUS -t 7-00:00:00 --export=NGPU=$NG,SRC=$(W_of)/$INP/$FACE,REPO=$(W_of),EXPECTED_SUMS_SHA256=$EXP_S,EXPECTED_PP_SUMS_SHA256=$MOCK_PP_SHA,HOME=$CH,PATH=$CPATH,LD_LIBRARY_PATH=$CLD $(W_of)/tools/wad/run_gb_relax_ibb.sbatch" ]
}
submitted() { [ "$LAST_RC" = 0 ] && has "✅ 냈다 ($JOB 510001)" && ! has "⛔" && expect_one && head_is "$TIP"; }
origin_edit() {  # $1 = 이름 · $2 = 사본 (cwd) 에서 돌릴 명령 — origin 끝 판을 고쳐 push · NH = 고친 그 면 SHA256SUMS sha256
  local S=$T/${TID}_$1s; rm -rf "$S"; git clone -q "$CUR/origin.git" "$S" || return 1
  ( cd "$S" && eval "$2" ) || return 1
  NH=$(sha256sum < "$S/$INP/$FACE/SHA256SUMS" | cut -c1-64)
  gcommit "$S" "edit $1" && git -C "$S" push -q origin "$BR"
}
run_job() {  # $1 = JOBID · 나머지 = --export 에서 뺄 키 — 블록이 낸 sbatch 인자 그대로 Slurm 흉내 (목록 + SLURM_* 만)
  local id=$1; shift
  : > "$CUR/qran.txt"
  ( cd "$CH" && tk_run_job "$CUR/mock/sbatch_argv.1" "$id" "$CUR/qrun_$id.log" "$@" )
}
run_watch() {  # $1 = JOBID · $2 = 출력 파일 · MOCK_WQ = squeue -j 줄 (없으면 큐에 없음)
  mkdir -p "$CUR/wbin"
  printf '#!/bin/bash\n[ -n "${MOCK_WQ:-}" ] && printf "%%s\\n" "$MOCK_WQ"\nexit 0\n' > "$CUR/wbin/squeue"
  printf '#!/bin/bash\necho "COMPLETED 2-01:02:03 0:0"\n' > "$CUR/wbin/sacct"
  chmod +x "$CUR/wbin/"*
  env -i PATH="$CUR/wbin:/usr/bin:/bin" HOME="$CH" LANG=C.UTF-8 MOCK_WQ="${MOCK_WQ:-}" KIND="입계 이완" VERDICT=gates \
    bash "$(W_of)/tools/electronic/watch_qe_chain_ibb.sh" "$1" > "$2" 2>&1
}
wh() { grep -aqF -- "$2" "$1"; }
ranv() { tr '\n' ' ' < "$CUR/qran.txt"; }
one_ok() { printf '  ✓ %s큐에 2단계 잡 없음 · 파티션 한도 14-00:00:00 · 잡 환경 쉼표 없음 · ldd not found 0 · libmpi %s' "$([ "$TID" = t110 ] && echo 'OK110=1 · ')" "$TK_MPI_SO"; }   # ① ✓ 줄 — libmpi 는 파일 이름만 (리뷰 GL R15)

# ── 경우 (지금 대상 = set_target) ─────────────────────────────────────────────────────────────────────────
c01() { mk_case "${TID}_c01"; run_block "${1:-$BLOCK}"
  chk "$TID c01 양성 (worktree 새로) — 냈다 · rc=0 · ⛔ 없음 · sbatch 인자 그대로 (-t 7 일 · HOME · PATH · LD_LIBRARY_PATH) · worktree = 끝 판" submitted
  chk "$TID c01 감시 줄 = watch -n 30 '…' · KIND=입계 이완 · VERDICT=gates · \$HOME · JOBID" has "— 감시: watch -n 30 'KIND=\"입계 이완\" VERDICT=gates bash \$HOME/work/wt_gbsep/tools/electronic/watch_qe_chain_ibb.sh 510001'"
  chk "$TID c01 squeue · sinfo 인자 · ✓ 줄 그대로 (ldd not found 0 · libmpi 는 파일 이름만 $TK_MPI_SO — 리뷰 GL R15)" eval '[ "$(cat "$CUR/mock/squeue_calls")" = "-u tester -h -o %j" ] && [ "$(cat "$CUR/mock/sinfo_calls")" = "-h -p rtx3090 -o %l" ] && grep -aqxF -- "$(one_ok)" "$CUR/out.txt" && ! has "$CH/apps"'
  [ "$TID" = t110 ] && chk "$TID c01 메모리 위험 줄을 찍는다 (19.76 · 21.5 · 16.94 · +4.6 · ≈ 24.3)" has "  ⚠ 메모리 위험 — 110 R0 어림 19.76 GB/장 (4 장) · 010 (402147) 은 실측 21.5 GB/장으로 R0 어림 16.94 보다 +4.6 GB 컸다 · 같은 차이면 110 은 ≈ 24.3 GB/장"; }
c02() { mk_case "${TID}_c02" wt; run_block "${1:-$BLOCK}"
  chk "$TID c02 양성 (옛 판의 깨끗한 worktree) — 끝 판으로 옮기고 냈다" submitted; }
c03() { mk_case "${TID}_c03" wt; echo "# dirty" >> "$(W_of)/tools/wad/run_gb_relax_ibb.sbatch"; run_block "${1:-$BLOCK}"
  chk "$TID c03 음성 (worktree 더러움) — ② 멈춤 · sbatch 0 · worktree 옛 판 그대로" eval 'stopped_at "②" && has "커밋 안 된 변경" && [ "$(nsb)" = 0 ] && head_is "$OLD"'; }
c04() { mk_case "${TID}_c04"; git -C "$CUR/origin.git" branch -q -m "$BR" other-br; run_block "${1:-$BLOCK}"
  chk "$TID c04 음성 (브랜치 없음) — ② 멈춤 · sbatch 0" eval 'stopped_at "②" && [ "$(nsb)" = 0 ]'; }
c05() { mk_case "${TID}_c05"; origin_edit c05 'echo "! changed" >> "$INP/$FACE/03_gb_relax.in" && reseal "$INP/$FACE"'; run_block "${1:-$BLOCK}"
  chk "$TID c05 음성 (origin 입력 + 그 SHA256SUMS 다시 봉인) — ③ 세 폴더 봉인 멈춤 · sbatch 0" eval 'stopped_at "③" && [ "$(nsb)" = 0 ]'; }
c05b() { mk_case "${TID}_c05b"; origin_edit c05b 'echo "! changed" >> "$INP/$FACE/03_gb_relax.in"'; run_block "${1:-$BLOCK}"
  chk "$TID c05b 음성 (origin 입력만 바뀜 · 봉인 그대로) — ③ 입력 대조 멈춤 · sbatch 0" eval 'stopped_at "③" && [ "$(nsb)" = 0 ]'; }
c06() { mk_case "${TID}_c06"; echo "bad" >> "$CH/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"; run_block "${1:-$BLOCK}"
  chk "$TID c06 음성 (~/work/pseudo 의 P 바뀜) — ③ 멈춤 · sbatch 0" eval 'stopped_at "③" && [ "$(nsb)" = 0 ]'; }
c07() { mk_case "${TID}_c07"; origin_edit c07 'echo "# tampered" >> tools/wad/run_gb_relax_ibb.sbatch'; run_block "${1:-$BLOCK}"
  chk "$TID c07 음성 (origin 실행기 바뀜) — ③ 실행기 핀 멈춤 · sbatch 0" eval 'stopped_at "③" && [ "$(nsb)" = 0 ]'; }
c08() { mk_case "${TID}_c08" wt; printf 'gbthv1\ngbrlx010r1\n' > "$CUR/mock/queue"; run_block "${1:-$BLOCK}"
  chk "$TID c08 음성 (gbrlx010r1 이 큐에) — ① 멈춤 · 이름을 찍음 · sbatch 0 · worktree 안 건드림 (옛 판)" eval 'stopped_at "①" && has "2단계 잡이 큐에 있다 (gbrlx010r1 )" && [ "$(nsb)" = 0 ] && head_is "$OLD"'; }
c08b() { mk_case "${TID}_c08b"; echo gbrlx010 > "$CUR/mock/queue"; run_block "${1:-$BLOCK}"
  chk "$TID c08b 음성 (gbrlx010 큐에) — ① 멈춤 · sbatch 0 · worktree 안 만듦" eval 'stopped_at "①" && [ "$(nsb)" = 0 ] && no_wt'; }
c08c() { mk_case "${TID}_c08c"; echo gbrlx111 > "$CUR/mock/queue"; run_block "${1:-$BLOCK}"
  chk "$TID c08c 음성 (gbrlx111 큐에) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c08d() { mk_case "${TID}_c08d"; echo gbrlx110 > "$CUR/mock/queue"; run_block "${1:-$BLOCK}"
  chk "$TID c08d 음성 (gbrlx110 큐에) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c08e() { mk_case "${TID}_c08e"; printf 'gbthv1\ndem1_case03\nxgbrlx9\n' > "$CUR/mock/queue"; run_block "${1:-$BLOCK}"
  chk "$TID c08e 양성 (θ V1 gbthv1 · DEM 잡 · 앞머리가 아닌 xgbrlx9 만 큐에) — 냈다" submitted; }
c08f() { mk_case "${TID}_c08f"; echo gbrlx111r1 > "$CUR/mock/queue"; run_block "${1:-$BLOCK}"
  chk "$TID c08f 음성 (앞으로의 다시 돌리기 이름 gbrlx111r1 큐에) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c08g() { mk_case "${TID}_c08g"; echo r0p110b > "$CUR/mock/queue"; run_block "${1:-$BLOCK}"
  chk "$TID c08g 음성 (R0 탐침 r0p110b 큐에 — 같은 worktree 를 핀 없이 읽는다) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ] && no_wt'; }
c09() { mk_case "${TID}_c09"; MOCK_SB_FAIL=1 run_block "${1:-$BLOCK}"
  chk "$TID c09 음성 (sbatch 실패) — ④ 멈춤 · 제출 안 함 · sbatch 0" eval 'stopped_at "④" && has "(제출 안 함)" && [ "$(nsb)" = 0 ]'; }
c10() { mk_case "${TID}_c10"; MOCK_SB_EMPTY=1 run_block "${1:-$BLOCK}"
  chk "$TID c10 음성 (sbatch 빈 JOBID) — ④ 멈춤 · 접수 여부 미확인" eval 'stopped_at "④" && has "접수 여부 미확인"'; }
c11() { mk_case "${TID}_c11"; origin_edit c11 'sed -i "s/^NGPU=$NG PER_CARD_GB=${R0V/./\\.} /NGPU=$NG PER_CARD_GB=none /" "$INP/$FACE/R0.txt" && reseal "$INP/$FACE"'
  local b=${1:-$BLOCK}; run_block "${b//"$EXP_S"/"$NH"}"
  chk "$TID c11 음성 (R0.txt NGPU=$NG 줄이 $R0V 아님 · 봉인 · 핀 맞춤) — ③ R0 멈춤 · sbatch 0" eval 'stopped_at "③" && has "$R0V 줄이 없다" && [ "$(nsb)" = 0 ]'; }
c12() { mk_case "${TID}_c12"; MOCK_SQ_RC=2 run_block "${1:-$BLOCK}"
  chk "$TID c12 음성 (squeue 실패 rc=2) — ① 멈춤 · sbatch 0 · worktree 안 만듦" eval 'stopped_at "①" && has "squeue 조회 실패" && [ "$(nsb)" = 0 ] && no_wt'; }
c13() { mk_case "${TID}_c13"
  echo "replaced P" > "$CH/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"
  NP=$(sha256sum < "$CH/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF" | cut -c1-64)
  origin_edit c13 'sed -i "s/^[0-9a-f]\{64\}  P\.pbe-n-rrkjus_psl\.1\.0\.0\.UPF$/$NP  P.pbe-n-rrkjus_psl.1.0.0.UPF/" "$INP/$FACE/PSEUDO_SHA256"'; run_block "${1:-$BLOCK}"
  chk "$TID c13 음성 (공용 PP + origin PSEUDO_SHA256 같이 바뀜) — ③ 정본 PP 목록 핀 멈춤 · sbatch 0" eval 'stopped_at "③" && [ "$(nsb)" = 0 ]'; }
c14() { mk_case "${TID}_c14"; run_block "${1:-$BLOCK}"
  local JD=$CH/work/ibb_jobs/${JOB}_62000 JR=$CH/work/ibb_jobs/${JOB}_62010 q0 qh qp ql q3 q4 q1 q2
  run_job 62000; q0=$?
  chk "$TID c14 종단 양성 (블록이 낸 sbatch 인자 그대로 · 잡 환경 = --export 목록 + SLURM_* 만) — 실행기 rc=0 · pw.x 4 회 01 → 04 · 영수증 넷 · done RC=0" \
    eval '[ "$q0" = 0 ] && [ "$(ranv)" = "01_rigid_d08p00.in 02_rigid_d10p00.in 03_gb_relax.in 04_open_relax.in " ] && [ "$(ls "$JD"/*.receipt 2>/dev/null | wc -l)" = 4 ] && grep -q "^RC=0 " "$JD/done.txt"'
  chk "$TID c14 R0 통과 (NGPU=$NG PER_CARD_GB=$R0V LIMIT_GB=23) · node.txt GPU $NG 장 · CPU $CPUS · 잡 폴더 = ${JOB}_<JOBID> 하나" \
    eval 'grep -q "^NGPU=$NG PER_CARD_GB=$R0V LIMIT_GB=23 RESULT=통과 " "$JD/r0_gate.txt" && [ "$(grep -c "FAKE RTX 3090" "$JD/node.txt")" = "$NG" ] && grep -q "CPU $CPUS " "$JD/node.txt" && [ "$(ls "$CH/work/ibb_jobs")" = "${JOB}_62000" ]'
  chk "$TID c14 읽기 전용 pseudo_local (폴더 0500 · 파일 0444)" \
    eval '[ "$(stat -c %a "$JD/pseudo_local")" = 500 ] && [ "$(stat -c %a "$JD/pseudo_local/P.pbe-n-rrkjus_psl.1.0.0.UPF")" = 444 ]'
  chk "$TID c14 실행기 런타임 = 잡이 받은 LD_LIBRARY_PATH 로 ldd → libmpi (fakempi) · mpirun 그 옆" \
    eval 'grep -qF "[qe_gpu] MPI 를 바이너리에서 읽었다: $CH/apps/fakempi/lib/$TK_MPI_SO" "$CUR/qrun_62000.log" && grep -qF "mpirun=$CH/apps/fakempi/bin/mpirun" "$CUR/qrun_62000.log"'
  run_watch 62000 "$CUR/watch_end.txt"
  chk "$TID c14 감시 (끝) — 머리 KIND · 단계 넷 [끝] · R0 통과 · 판정 4/4 ✅" \
    eval 'wh "$CUR/watch_end.txt" "══ 입계 이완 · 잡 62000 · " && wh "$CUR/watch_end.txt" "01_rigid_d08p00[끝]  02_rigid_d10p00[끝]  03_gb_relax[끝]  04_open_relax[끝]" && wh "$CUR/watch_end.txt" "R0     NGPU=$NG PER_CARD_GB=$R0V LIMIT_GB=23 RESULT=통과" && wh "$CUR/watch_end.txt" "판정   단계 수렴 (카드 R1 꼴) 4/4 ✅ · R0 통과"'
  # 도는 중 화면 — 같은 폴더를 62010 으로 베껴 04 를 반쯤 · 끝 표지를 뺀다
  cp -r "$JD" "$JR"; chmod -R u+w "$JR"
  rm -f "$JR/done.txt" "$JR/04_open_relax.receipt"; head -3 "$JD/04_open_relax.out" > "$JR/04_open_relax.out"
  MOCK_WQ="$JOB RUNNING · 경과 2-03:04:05 / 한도 7-00:00:00 · gpu02" run_watch 62010 "$CUR/watch_run.txt"
  chk "$TID c14 감시 (도는 중) — 04_open_relax[진행] · Slurm 줄 (한도 7-00:00:00) · 판정 없음" \
    eval 'wh "$CUR/watch_run.txt" "03_gb_relax[끝]  04_open_relax[진행]" && wh "$CUR/watch_run.txt" "Slurm  $JOB RUNNING · 경과 2-03:04:05 / 한도 7-00:00:00" && ! wh "$CUR/watch_run.txt" "✅"'
  if [ -n "${SHOW:-}" ] && [ "$TID" = t111 ]; then echo "  ── 감시 (도는 중)"; sed 's/^/  │ /' "$CUR/watch_run.txt"; echo "  ── 감시 (끝)"; sed 's/^/  │ /' "$CUR/watch_end.txt"; fi
  # 잡 환경 셋 중 하나가 빠진 꼴 — 실행기가 멈추고 pw.x 0 회 (하네스가 이 셋을 잡에 새지 않는다는 증거이기도 하다)
  run_job 62011 HOME; qh=$?
  chk "$TID c14 음성 (--export 에 HOME 없는 꼴) — 실행기가 HOME unbound 로 바로 멈춤 · 잡 폴더 없음 · pw.x 0 회" \
    eval '[ "$qh" != 0 ] && grep -q "HOME: unbound variable" "$CUR/qrun_62011.log" && [ ! -s "$CUR/qran.txt" ] && [ ! -e "$CH/work/ibb_jobs/${JOB}_62011" ]'
  run_job 62012 PATH; qp=$?
  chk "$TID c14 음성 (PATH 없는 꼴) — 실행기 rc=2 (이 하네스: 가짜 nvidia-smi 를 못 찾아 GPU 0 장) · pw.x 0 회" \
    eval '[ "$qp" = 2 ] && grep -q "보이는 GPU 0 장" "$CH/work/ibb_jobs/${JOB}_62012/STOPPED.txt" && [ ! -s "$CUR/qran.txt" ]'
  run_job 62013 LD_LIBRARY_PATH; ql=$?
  chk "$TID c14 음성 (LD_LIBRARY_PATH 없는 꼴) — 실행기 런타임 (ldd) 이 libmpi 를 못 풀어 rc=2 · pw.x 0 회" \
    eval '[ "$ql" = 2 ] && grep -q "QE GPU 런타임 (ldd)" "$CH/work/ibb_jobs/${JOB}_62013/STOPPED.txt" && [ ! -s "$CUR/qran.txt" ]'
  run_job 62003 EXPECTED_SUMS_SHA256; q3=$?
  chk "$TID c14 음성 (EXPECTED_SUMS_SHA256 빠짐) — 실행기 rc=3 · pw.x 0 회" eval '[ "$q3" = 3 ] && [ ! -s "$CUR/qran.txt" ]'
  run_job 62004 EXPECTED_PP_SUMS_SHA256; q4=$?
  chk "$TID c14 음성 (EXPECTED_PP_SUMS_SHA256 빠짐) — 실행기 rc=3 · pw.x 0 회" eval '[ "$q4" = 3 ] && [ ! -s "$CUR/qran.txt" ]'
  printf '! queue wait tamper\n' >> "$(W_of)/$INP/$FACE/03_gb_relax.in"; reseal "$(W_of)/$INP/$FACE"
  run_job 62001; q1=$?
  chk "$TID c14 음성 (대기 중 입력 + SHA256SUMS 같이 바뀜) — 실행기 rc=3 · pw.x 0 회" \
    eval '[ "$q1" = 3 ] && [ ! -s "$CUR/qran.txt" ] && grep -q "EXPECTED_SUMS_SHA256" "$CH/work/ibb_jobs/${JOB}_62001/STOPPED.txt"'
  git -C "$(W_of)" checkout -q -- .
  printf 'queue wait pp\n' > "$CH/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"
  NP=$(sha256sum < "$CH/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF" | cut -c1-64)
  sed -i "s/^[0-9a-f]\{64\}  P\.pbe-n-rrkjus_psl\.1\.0\.0\.UPF$/$NP  P.pbe-n-rrkjus_psl.1.0.0.UPF/" "$(W_of)/$INP/$FACE/PSEUDO_SHA256"
  run_job 62002; q2=$?
  chk "$TID c14 음성 (대기 중 PP + PSEUDO_SHA256 같이 바뀜) — 실행기 rc=3 · pw.x 0 회" \
    eval '[ "$q2" = 3 ] && [ ! -s "$CUR/qran.txt" ] && grep -q "EXPECTED_PP_SUMS_SHA256" "$CH/work/ibb_jobs/${JOB}_62002/STOPPED.txt"'; }
c15() { mk_case "${TID}_c15"; MOCK_SB_OUT=malformed run_block "${1:-$BLOCK}"
  chk "$TID c15 음성 (sbatch 응답 malformed) — ④ 멈춤 · 접수 여부 미확인 ('제출 안 함' 단정 안 함)" eval 'stopped_at "④" && has "sbatch 응답 비정상" && has "접수 여부 미확인" && ! has "제출 안 함"'; }
c16() { mk_case "${TID}_c16"; MOCK_SB_OUT="510001;cluster" run_block "${1:-$BLOCK}"
  chk "$TID c16 양성 (--parsable 510001;cluster → 510001) — 냈다 · 클러스터 이름 뺌" eval 'submitted && has "watch_qe_chain_ibb.sh 510001'\''" && ! has "510001;cluster"'; }
c18() { mk_case "${TID}_c18"; MOCK_SI_OUT=6-00:00:00 run_block "${1:-$BLOCK}"
  chk "$TID c18 음성 (파티션 한도 6-00:00:00) — ① 멈춤 · worktree 안 만듦 · sbatch 0" eval 'stopped_at "①" && has "한도 '\''6-00:00:00'\'' 가 7-00:00:00 보다 짧거나" && no_wt && [ "$(nsb)" = 0 ]'; }
c19() { mk_case "${TID}_c19"; MOCK_SI_RC=1 run_block "${1:-$BLOCK}"
  chk "$TID c19 음성 (sinfo 실패 rc=1) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && has "sinfo 조회 실패" && [ "$(nsb)" = 0 ]'; }
c20() { mk_case "${TID}_c20"; MOCK_SI_EMPTY=1 run_block "${1:-$BLOCK}"
  chk "$TID c20 음성 (sinfo 빈 출력 · 파티션 없음) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && has "짧거나 못 읽는다" && [ "$(nsb)" = 0 ]'; }
c21() { mk_case "${TID}_c21"; MOCK_SI_OUT=n/a run_block "${1:-$BLOCK}"
  chk "$TID c21 음성 (sinfo n/a) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c21b() { mk_case "${TID}_c21b"; MOCK_SI_OUT=10080 run_block "${1:-$BLOCK}"
  chk "$TID c21b 음성 (모르는 꼴 10080 — 분일 수도 · 해석 안 함) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c22() { mk_case "${TID}_c22"; MOCK_SI_OUT=infinite run_block "${1:-$BLOCK}"
  chk "$TID c22 양성 (파티션 한도 infinite) — 냈다" submitted; }
c22b() { mk_case "${TID}_c22b"; MOCK_SI_OUT=$'14-00:00:00\n6-00:00:00' run_block "${1:-$BLOCK}"
  chk "$TID c22b 음성 (두 줄 중 하나 6 일) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c23() { mk_case "${TID}_c23"; MOCK_SI_OUT=7-00:00:00 run_block "${1:-$BLOCK}"
  chk "$TID c23 양성 (경계 7-00:00:00) — 냈다" submitted; }
c23b() { mk_case "${TID}_c23b"; MOCK_SI_OUT=6-23:59:59 run_block "${1:-$BLOCK}"
  chk "$TID c23b 음성 (경계 아래 6-23:59:59) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c25() { mk_case "${TID}_c25" wt; CPATH="$CPATH:/opt/a,b"; run_block "${1:-$BLOCK}"
  chk "$TID c25 음성 (PATH 에 쉼표) — ① 멈춤 · 변수 이름 PATH 만 찍음 · sbatch 0 · worktree 안 건드림" eval 'stopped_at "①" && has "잡에 넘길 변수에 쉼표가 있다 ( PATH )" && ! has "/opt/a" && [ "$(nsb)" = 0 ] && head_is "$OLD"'; }
c25b() { mk_case "${TID}_c25b"; CLD="$CLD:/opt/x,y"; run_block "${1:-$BLOCK}"
  chk "$TID c25b 음성 (LD_LIBRARY_PATH 에 쉼표) — ① 멈춤 · LD_LIBRARY_PATH · sbatch 0" eval 'stopped_at "①" && has "쉼표가 있다 ( LD_LIBRARY_PATH )" && [ "$(nsb)" = 0 ] && no_wt'; }
c25c() { mk_case "${TID}_c25c" "" "ho,me"; CLD=$TK_DIR/lib; run_block "${1:-$BLOCK}"   # LD 는 쉼표 없는 곳 (빌드 폴더) — HOME 하나만 쉼표
  chk "$TID c25c 음성 (HOME 에만 쉼표) — ① 멈춤 · HOME 만 찍음 · sbatch 0 · worktree 안 만듦" eval 'stopped_at "①" && has "쉼표가 있다 ( HOME )" && [ "$(nsb)" = 0 ] && no_wt'; }
c26() { mk_case "${TID}_c26" wt; CLD=$CH/apps/fakempi/lib; run_block "${1:-$BLOCK}"
  chk "$TID c26 음성 (LD 에 cudart 폴더 없음 · 진짜 ldd 'not found') — ① 멈춤 · 라이브러리 이름 $TK_CUDART_SO · sbatch 0 · worktree 안 건드림" \
    eval 'stopped_at "①" && has "pw.x 라이브러리를 못 찾는다: $TK_CUDART_SO —" && [ "$(nsb)" = 0 ] && head_is "$OLD"'; }
c26b() { mk_case "${TID}_c26b"; CLD=unset; run_block "${1:-$BLOCK}"
  chk "$TID c26b 음성 (LD_LIBRARY_PATH 없음) — ① 멈춤 · $TK_MPI_SO $TK_CUDART_SO 둘 다 · sbatch 0" \
    eval 'stopped_at "①" && has "pw.x 라이브러리를 못 찾는다: $TK_MPI_SO $TK_CUDART_SO —" && [ "$(nsb)" = 0 ]'; }
c26c() { mk_case "${TID}_c26c"; rm -f "$CH/apps/qe-7.4.1-gpu/bin/pw.x"; run_block "${1:-$BLOCK}"
  chk "$TID c26c 음성 (pw.x 없음) — ① 멈춤 · ldd 가 못 읽는다 · sbatch 0" eval 'stopped_at "①" && has "ldd 가 pw.x 를 못 읽는다" && [ "$(nsb)" = 0 ]'; }
c26d() { mk_case "${TID}_c26d"; cp "$TK_DIR/pw_nompi.x" "$CH/apps/qe-7.4.1-gpu/bin/pw.x"; run_block "${1:-$BLOCK}"
  chk "$TID c26d 음성 (libmpi 에 링크 안 된 pw.x) — ① 멈춤 · libmpi 가 안 풀린다 · sbatch 0" eval 'stopped_at "①" && has "ldd 에 libmpi 가 안 풀린다" && [ "$(nsb)" = 0 ]'; }
c26f() { mk_case "${TID}_c26f"; CLD=$CH/apps/fakempi/lib; XENV="LD_PRELOAD=$CH/apps/fakecuda/lib/$TK_CUDART_SO" run_block "${1:-$BLOCK}"
  chk "$TID c26f 음성 (블록 셸에만 있는 LD_PRELOAD 가 cudart 를 채워 줌 — 잡에는 안 넘어감) — env -i 라서 ① 멈춤 · sbatch 0" \
    eval 'stopped_at "①" && has "pw.x 라이브러리를 못 찾는다: $TK_CUDART_SO —" && [ "$(nsb)" = 0 ]'; }
c26g() { mk_case "${TID}_c26g"; cp "$TK_DIR/pw_drv.x" "$CH/apps/qe-7.4.1-gpu/bin/pw.x"; run_block "${1:-$BLOCK}"
  chk "$TID c26g 양성 (드라이버에도 링크된 pw.x · 로그인 노드에 libcuda.so.1 없음 — 진짜 ldd 의 not found 는 그것 하나) — 냈다 · ✓ 줄에 'libcuda.so.1 빼고'" \
    eval 'submitted && has "ldd not found 0 (libcuda.so.1 빼고 — 로그인 노드에 GPU 드라이버가 없다"'; }
c26h() { mk_case "${TID}_c26h" wt; cp "$TK_DIR/pw_drv.x" "$CH/apps/qe-7.4.1-gpu/bin/pw.x"; CLD=$CH/apps/fakempi/lib; run_block "${1:-$BLOCK}"
  chk "$TID c26h 음성 (드라이버 pw.x · LD 에 cudart 폴더도 없음) — ① 멈춤 · 멈춤 줄엔 $TK_CUDART_SO 만 (libcuda.so.1 안 찍음) · sbatch 0 · worktree 안 건드림" \
    eval 'stopped_at "①" && has "pw.x 라이브러리를 못 찾는다: $TK_CUDART_SO —" && ! has "libcuda.so.1" && [ "$(nsb)" = 0 ] && head_is "$OLD"'; }
c26i() { mk_case "${TID}_c26i"; cp "$TK_DIR/pw_drv.x" "$CH/apps/qe-7.4.1-gpu/bin/pw.x"; CLD="$TK_LD:$TK_DRV_LD"; run_block "${1:-$BLOCK}"
  chk "$TID c26i 양성 (드라이버 pw.x · 드라이버가 풀리는 셸) — 냈다 · ✓ 줄에 '빼고' 없음 (not found 0 그대로)" \
    eval 'submitted && has "ldd not found 0 · libmpi" && ! has "빼고"'; }
c27() { mk_case "${TID}_c27"; OKX=unset; run_block "${1:-$BLOCK}"
  chk "$TID c27 음성 (OK110 없음) — ① 멈춤 · 위험 줄 찍음 · 큐도 안 봄 · sbatch 0 · worktree 안 만듦" \
    eval 'stopped_at "①" && has "⚠ 메모리 위험" && has "OK110=1 이 없다" && [ ! -s "$CUR/mock/squeue_calls" ] && [ "$(nsb)" = 0 ] && no_wt'; }
c27b() { mk_case "${TID}_c27b"; OKX=yes; run_block "${1:-$BLOCK}"
  chk "$TID c27b 음성 (OK110=yes — 1 만 받음) — ① 멈춤 · sbatch 0" eval 'stopped_at "①" && has "OK110=1 이 없다" && [ "$(nsb)" = 0 ]'; }
c27c() { mk_case "${TID}_c27c"; run_block "${1:-$BLOCK}"$'\n''echo "OK110_AFTER=[${OK110-unset}]"'
  chk "$TID c27c 양성 (OK110=1) — 냈다 · 붙인 뒤 OK110 이 지워져 있다 (다음 붙이기는 새로 쳐야 함)" eval 'submitted && has "OK110_AFTER=[unset]"'; }

# 링크 HOME (ibb 12-15: HOME 이 링크라 111 블록 ① 이 libmpi 를 계정 이름이 든 실제 경로로 찍었다) — ① ✓ 줄은 libmpi 를 파일 이름만 찍는다 (리뷰 GL R15 · A-P3-2:
#   12-15 밤 판은 $HOME 과 실제 경로 (cd ~ && pwd -P) 를 ~ 로 줄였는데, HOME 끝 / (c28d) · 중간 폴더 링크 (c28e) 에서 그대로 찍었다)
#   r1 블록 시험 (test_stage2_gbrlx010r1_block.sh c27 – c27e) 과 같은 경우 — 이 시험의 c27* 는 110 OK110 경우라 이름을 c28* 로 둔다
#   mk_case 는 실제 폴더 (data/zz_acct_…) 에 HOME 을 차리고, 여기서 그 폴더를 가리키는 링크 $CUR/home 을 HOME 으로 쓴다 (블록 · sbatch 인자 · worktree 는 다 논리 경로)
link_home() { PHY=$(cd "$CH" && pwd -P) && ln -s "$PHY" "$CUR/home" && CH=$CUR/home && [ -L "$CH" ] && [ "$(cd "$CH" && pwd -P)" = "$PHY" ] && [ "$CH" != "$PHY" ]; }
no_leak() {  # ① ✓ 줄 전체가 그대로 (libmpi 파일 이름으로 끝남) · 실제 경로 · 그 폴더 이름 · 논리 HOME (끝 / 빼고) · 시험 임시 폴더 경로가 출력 어디에도 없다
  grep -aqxF -- "$(one_ok)" "$CUR/out.txt" && ! grep -aqF -- "$PHY" "$CUR/out.txt" && ! grep -aqF -- zz_acct "$CUR/out.txt" && ! grep -aqF -- "${CH%/}/" "$CUR/out.txt" && ! grep -aqF -- "$T/" "$CUR/out.txt"; }
c28() { mk_case "${TID}_c28" "" data/zz_acct_c28; link_home || { chk "$TID c28 링크 HOME 차림" false; return; }
  CLD="$CH/apps/fakempi/lib:$CH/apps/fakecuda/lib"   # 셸의 LD 는 논리 경로 — 가짜 ldd 가 (시험 ldd 출력의) 논리 HOME 을 실제 경로로 바꾼다
  printf '#!/bin/bash\no=$(%q "$@" 2>&1); r=$?\nprintf "%%s\\n" "$o" | sed "s#%s/#%s/#g"\nexit $r\n' "$TK_LDD" "$CH" "$PHY" > "$CUR/bin/ldd" && chmod +x "$CUR/bin/ldd"
  chk "$TID c28 시험 자체 — 블록 셸 (env -i 셋) 의 ldd 가 libmpi 를 실제 경로로 준다 (가림 전 값 · 논리 경로 없음)" eval '
    o=$(env -i HOME="$CH" PATH="$CPATH" LD_LIBRARY_PATH="$CLD" ldd "$CH/apps/qe-7.4.1-gpu/bin/pw.x" 2>&1) && grep -qF "$TK_MPI_SO => $PHY/apps/fakempi/lib/$TK_MPI_SO" <<< "$o" && ! grep -qF "$CH/" <<< "$o"'
  run_block "${1:-$BLOCK}"
  chk "$TID c28 양성 (링크 HOME · 가짜 ldd 가 libmpi 를 실제 경로로 · ibb 12-15 꼴) — 냈다 · ① ✓ 줄 libmpi $TK_MPI_SO · 출력 어디에도 실제 경로 · 그 폴더 이름 · 논리 HOME 없음" \
    eval 'submitted && no_leak'; }
c28b() { mk_case "${TID}_c28b" "" data/zz_acct_c28b; link_home || { chk "$TID c28b 링크 HOME 차림" false; return; }
  CLD="$PHY/apps/fakempi/lib:$PHY/apps/fakecuda/lib"   # 셸의 LD 가 실제 경로 (모듈 · 빌드 폴더에서 적은 꼴) — 시험 ldd 가 그 경로를 그대로 찍는다
  run_block "${1:-$BLOCK}"
  chk "$TID c28b 양성 (링크 HOME · LD 가 실제 경로 · 시험 ldd) — 냈다 · ① ✓ 줄 libmpi $TK_MPI_SO · 출력 어디에도 실제 경로 · 그 폴더 이름 · 논리 HOME 없음" \
    eval 'submitted && no_leak'; }
c28c() { mk_case "${TID}_c28c" "" data/zz_acct_c28c; link_home || { chk "$TID c28c 링크 HOME 차림" false; return; }
  CLD="$CH/apps/fakempi/lib:$CH/apps/fakecuda/lib"   # 셸의 LD 가 논리 경로 — 시험 ldd 가 논리 경로를 찍는다
  run_block "${1:-$BLOCK}"
  chk "$TID c28c 양성 (링크 HOME · LD 가 논리 경로 · 시험 ldd) — 냈다 · ① ✓ 줄 libmpi $TK_MPI_SO · 출력 어디에도 논리 HOME · 실제 경로 없음" \
    eval 'submitted && no_leak'; }
c28d() { mk_case "${TID}_c28d" "" data/zz_acct_c28d; link_home || { chk "$TID c28d 링크 HOME 차림" false; return; }
  CH=$CH/   # HOME 끝에 / (리뷰 GL R15 · A-P3-2) — 셸의 LD 는 / 없는 논리 경로 (모듈 · 프로필이 적은 꼴) · 12-15 밤 판은 "$HOME"/* 가 안 맞아 논리 경로를 그대로 찍었다
  CLD="${CH%/}/apps/fakempi/lib:${CH%/}/apps/fakecuda/lib"
  run_block "${1:-$BLOCK}"
  chk "$TID c28d 양성 (링크 HOME 끝에 / · LD 는 / 없는 논리 경로 · 시험 ldd) — 냈다 · ① ✓ 줄 libmpi $TK_MPI_SO · 출력 어디에도 논리 HOME · 실제 경로 없음" \
    eval 'submitted && no_leak'; }
c28e() { mk_case "${TID}_c28e"; mkdir -p "$CUR/data/zz_acct_c28e" && PHY=$(cd "$CUR/data/zz_acct_c28e" && pwd -P) && mv "$CH/apps" "$PHY/apps" && ln -s "$PHY/apps" "$CH/apps" \
    && [ -L "$CH/apps" ] && [ "$(cd "$CH/apps" && pwd -P)" = "$PHY/apps" ] || { chk "$TID c28e 중간 링크 차림" false; return; }
  CLD="$PHY/apps/fakempi/lib:$PHY/apps/fakecuda/lib"   # HOME 은 보통 폴더 · ~/apps 가 다른 곳 (data/zz_acct_…) 을 가리키는 링크 · 셸의 LD 는 실제 경로 — 12-15 밤 판의 가림 ($HOME · pwd -P) 둘 다 안 맞던 꼴 (리뷰 GL R15)
  run_block "${1:-$BLOCK}"
  chk "$TID c28e 양성 (중간 폴더 링크 · LD 가 실제 경로 · 시험 ldd) — 냈다 · ① ✓ 줄 libmpi $TK_MPI_SO · 출력 어디에도 실제 경로 · 그 폴더 이름 · HOME 없음" \
    eval 'submitted && no_leak'; }

fake_fetch_head() {  # $1 = 남의 커밋 — 진짜 fetch 뒤 그 저장소 (worktree) 의 FETCH_HEAD 를 덮는다 (다른 세션이 같은 저장소에서 fetch 한 꼴 · 리뷰 GM P2-b)
  cat > "$CUR/bin/git" <<EOF
#!/bin/bash
case " \$* " in *" fetch "*) "$REAL_GIT" "\$@" || exit \$?; printf '%s\t\tbranch foreign\n' "$1" > "\$("$REAL_GIT" -C "\$2" rev-parse --absolute-git-dir)/FETCH_HEAD"; exit 0;; esac
exec "$REAL_GIT" "\$@"
EOF
  chmod +x "$CUR/bin/git"; }
c01f() { mk_case "${TID}_c01f"; fake_fetch_head "$OLD"; run_block "${1:-$BLOCK}"
  chk "$TID c01f 양성 (GM P2-b · worktree 새로 · fetch 직후 다른 세션이 FETCH_HEAD 를 옛 판으로 덮음) — 이 세션 전용 ref 의 끝 판으로 냈다" submitted; }
c02f() { mk_case "${TID}_c02f" wt; fake_fetch_head "$OLD"; run_block "${1:-$BLOCK}"
  chk "$TID c02f 양성 (GM P2-b · 옛 판 worktree · FETCH_HEAD 를 옛 판으로 덮음) — 끝 판으로 옮기고 냈다" submitted; }
c08h() { mk_case "${TID}_c08h"; echo gbrlx111 > "$CUR/mock/queue"
  printf '#!/bin/bash\ncase "$*" in *"(gbrlx|r0p)"*) exit 2;; esac\nexec %q "$@"\n' "$REAL_GREP" > "$CUR/bin/grep" && chmod +x "$CUR/bin/grep"; run_block "${1:-$BLOCK}"
  chk "$TID c08h 음성 (GM P2-f — 큐에 gbrlx111 · 큐 이름 grep 이 깨짐 rc 2 · 전 판은 '없음' 으로 읽고 냈다) — ① 멈춤 · sbatch 0 · worktree 안 만듦" eval 'stopped_at "①" && has "2단계 잡이 큐에 있다" && [ "$(nsb)" = 0 ] && no_wt'; }

CASES_COMMON="c01 c02 c03 c04 c05 c05b c06 c07 c08 c08b c08c c08d c08e c08f c08g c08h c01f c02f c09 c10 c11 c12 c13 c14 c15 c16 c18 c19 c20 c21 c21b c22 c22b c23 c23b c25 c25b c25c c26 c26b c26c c26d c26f c26g c26h c26i c28 c28b c28c c28d c28e"
cases_of() { if [ "$1" = 110 ]; then echo "$CASES_COMMON c27 c27b c27c"; else echo "$CASES_COMMON"; fi; }

# 12-17 리뷰 GM 변이 · 구조 원문 — P2-f 큐 (bash 무늬 · 조회에 성공한 목록만 · grep 은 이름 찍기에만) · P2-b 판 받기 (이 세션 전용 ref → SHA 고정 · 공용 FETCH_HEAD 안 씀)
IFS= read -r QUEUE_OLD <<'EOF'
 && { ! printf '%s\n' "$SQ" | grep -qE '^(gbrlx|r0p)' || { echo "⛔ 2단계 잡이 큐에 있다 ($(printf '%s\n' "$SQ" | grep -E '^(gbrlx|r0p)' | tr '\n' ' ')) — 한 번에 하나 · 그 잡이 빠진 뒤 다시 붙인다"; false; }; } \
EOF
IFS= read -r FETCH_NOW1 <<'EOF'
 && FR=refs/gbfetch/s$$-$RANDOM && { if git -C "$W" rev-parse --git-dir >/dev/null 2>&1; then GR=$W; else GR=$MAIN; fi; } && git -C "$GR" fetch -q origin "+refs/heads/$B:$FR" && REV=$(git -C "$GR" rev-parse --verify -q "$FR^{commit}") && git -C "$GR" update-ref -d "$FR" \
EOF
IFS= read -r FETCH_NOW2 <<'EOF'
 && { if [ "$GR" = "$W" ]; then git -C "$W" checkout -q --detach "$REV"; else git -C "$MAIN" worktree add -q --detach "$W" "$REV"; fi; } \
EOF
IFS= read -r FETCH_OLD <<'EOF'
 && { if git -C "$W" rev-parse --git-dir >/dev/null 2>&1; then git -C "$W" fetch -q origin "$B" && git -C "$W" checkout -q --detach FETCH_HEAD; else git -C "$MAIN" fetch -q origin "$B" && git -C "$MAIN" worktree add -q --detach "$W" FETCH_HEAD; fi; } \
EOF
IFS= read -r QUEUE_NOW <<'EOF'
 && { case $'\n'"$SQ" in *$'\n'gbrlx*|*$'\n'r0p*) echo "⛔ 2단계 잡이 큐에 있다 ($(printf '%s\n' "$SQ" | grep -E '^(gbrlx|r0p)' | tr '\n' ' ')) — 한 번에 하나 · 그 잡이 빠진 뒤 다시 붙인다"; false;; esac; } \
EOF
NL="\$'\\n'"   # 글자 그대로 $'\n' (큐 줄의 case 무늬)

if [ "$MODE" = --mutate ]; then
  red=0; tot=0
  for tg in 111 110; do
    set_target "$tg"
    MT=(); MO=(); MN=()
    mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); }
    rv=${R0V/./\\.}
    mut c12 'SQ=$(squeue -u "$USER" -h -o "%j") || { echo "⛔ squeue 조회 실패 — 큐 확인 불가"; false; }; }' 'SQ=$(squeue -u "$USER" -h -o "%j") || true; }'
    # ── 12-17 리뷰 GM P2-f (큐 = bash 무늬) · P2-b (이 세션 전용 ref · SHA 고정) ──
    mut c08 '다시 붙인다"; false;; esac; }' '다시 붙인다"; true;; esac; }'
    mut c08 "*${NL}gbrlx*|*${NL}r0p*)" "*${NL}gbrlx010|*${NL}gbrlx111|*${NL}gbrlx110)"
    mut c08g "|*${NL}r0p*)" ")"
    mut c08c "*${NL}gbrlx*|" "*${NL}gbrlx0*|"
    mut c08c "case ${NL}\"\$SQ\" in" 'case "$SQ" in'                                        # 첫 줄 (잡 하나) 을 못 봄
    mut c08h "$QUEUE_NOW" "$QUEUE_OLD"                                                    # 전 판 (! printf | grep -qE — grep 오류 = '없음')
    mut c02 'then git -C "$W" checkout -q --detach "$REV";' 'then true;'
    mut c02f "$FETCH_NOW1"$'\n'"$FETCH_NOW2" "$FETCH_OLD"                                      # 전 판 (공용 FETCH_HEAD)
    mut c01f "$FETCH_NOW1"$'\n'"$FETCH_NOW2" "$FETCH_OLD"
    mut c19 'TL=$(sinfo -h -p rtx3090 -o %l) || { echo "⛔ sinfo 조회 실패 — 파티션 시간 한도 확인 불가"; false; }; }' 'TL=$(sinfo -h -p rtx3090 -o %l) || true; }'
    mut c18 'END { exit !(n > 0 && !bad) }' 'END { exit 0 }'
    mut c23b '< 604800)' '< 518400)'
    mut c20 'exit !(n > 0 && !bad)' 'exit !(!bad)'
    mut c21b 'else if (s !~ /^[0-9]+:[0-9]+:[0-9]+$/) { bad = 1; next }' 'else if (0) { bad = 1; next }'
    mut c22 'if (s == "infinite" || s == "UNLIMITED") next;' ''
    mut c25 '[ -z "$C" ] || { echo "⛔ 잡에 넘길 변수에 쉼표가' 'true || { echo "⛔ 잡에 넘길 변수에 쉼표가'
    mut c25 'case "$PATH" in *,*) C="$C PATH";; esac; ' ''
    mut c25b 'case "${LD_LIBRARY_PATH:-}" in *,*) C="$C LD_LIBRARY_PATH";; esac; ' ''
    mut c25c 'case "$HOME" in *,*) C="$C HOME";; esac; ' ''
    mut c26c '2>&1) || { echo "⛔ ldd 가 pw.x 를 못 읽는다 (없거나 동적 링크 실행 파일이 아니다 · 실행기 기본 PW = ~/apps/qe-7.4.1-gpu/bin/pw.x)"; false; }; }' '2>&1) || true; }'
    mut c26 '[ -z "$NF" ] || { echo "⛔ 잡에 넘길 환경' 'true || { echo "⛔ 잡에 넘길 환경'
    mut c26d '[ -n "$LM" ] || { echo "⛔ 잡에 넘길 환경으로는 ldd 에 libmpi' 'true || { echo "⛔ 잡에 넘길 환경으로는 ldd 에 libmpi'
    mut c26f 'LDO=$(env -i HOME="$HOME"' 'LDO=$(env HOME="$HOME"'
    mut c26 'LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" ldd "$PWX"' 'LD_LIBRARY_PATH="$HOME/apps/fakecuda/lib:${LD_LIBRARY_PATH:-}" ldd "$PWX"'
    mut c26g 'n = ($2 == "=>" ? $1 : $0); if (n != "libcuda.so.1") print n }' 'n = ($2 == "=>" ? $1 : $0); print n }'
    mut c26h 'if (n != "libcuda.so.1") print n' 'if (n !~ /^libcuda/) print n'
    mut c26g "! printf '%s\\n' \"\$LDO\" | grep -qE '^[[:space:]]*libcuda\\.so\\.1 => not found' ||" 'true ||'
    mut c26i "libcuda\\.so\\.1 => not found' ||" "libcuda\\.so\\.1 =>' ||"
    for c in c28 c28b c28c c28d c28e; do mut "$c" ' LM=${LM##*/};' ''; done   # 파일 이름만 찍기를 빼면 (리뷰 GL R15) 링크 홈 경우가 다 빨개진다
    mut c01 'LM=${LM##*/}' 'LM=${LM#*/}'
    OLD_HP=' HP=$(cd "$HOME" 2>/dev/null && pwd -P) || HP=$HOME; case "$LM" in "$HOME"/*) LM="~/${LM#"$HOME"/}";; "$HP"/*) LM="~/${LM#"$HP"/}";; esac;'
    mut c28d ' LM=${LM##*/};' "$OLD_HP"   # 12-15 밤 판 그대로 되돌림 — 끝 / 에서 논리 경로를 찍는다
    mut c28e ' LM=${LM##*/};' "$OLD_HP"   # 12-15 밤 판 그대로 되돌림 — 중간 링크에서 실제 경로를 찍는다
    mut c03 '[ -z "$(git -C "$W" status --porcelain)" ] ||' 'true ||'
    mut c05 '| sha256sum -c --quiet - )' '| true )'
    mut c05b "&& ( cd \"\$I/$FACE\" && sha256sum -c --quiet SHA256SUMS )" ''
    mut c11 "PER_CARD_GB=$rv " 'PER_CARD_GB=[0-9a-z.]+ '
    mut c13 "&& ( cd \"\$I/$FACE\" && printf '%s\\n' \"\$EXP_PP  PSEUDO_SHA256\" | sha256sum -c --quiet - )" ''
    mut c06 "&& ( cd \"\$P\" && sha256sum -c --quiet \"\$I/$FACE/PSEUDO_SHA256\" )" ''
    mut c07 "&& ( cd \"\$W\" && printf '%s\\n' \"$REAL_RUNNER_SHA  tools/wad/run_gb_relax_ibb.sbatch\" | sha256sum -c --quiet - )" ''
    mut c12 '(제출 안 함)"; fi; false; }' '(제출 안 함)"; fi; true; }'
    mut c15 'exit 11; }; }' 'false; }; }'
    mut c10 '[[ "$J_RAW" =~ $JRE ]]' 'true'
    mut c15 '[[ "$J_RAW" =~ $JRE ]]' 'true'
    mut c16 'J=${J_RAW%%;*}' 'J=$J_RAW'
    mut c14 ',HOME="$HOME"' ''
    mut c14 ',PATH="$PATH"' ''
    mut c14 ',LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}"' ''
    mut c14 ',EXPECTED_SUMS_SHA256="$EXP_SUMS"' ''
    mut c14 ',EXPECTED_PP_SUMS_SHA256="$EXP_PP"' ''
    mut c14 "--gres=gpu:rtx3090:$NG -c $CPUS" "--gres=gpu:rtx3090:1 -c $CPUS"
    mut c14 "-c $CPUS -t 7-00:00:00" "-c 4 -t 7-00:00:00"
    mut c01 ' -t 7-00:00:00 --export' ' --export'
    mut c01 "-J $JOB --gres" '-J gbrlx --gres'
    if [ "$tg" = 110 ]; then
      mut c27 '{ [ "$OKV" = 1 ] ||' '{ true ||'
      mut c27b '[ "$OKV" = 1 ]' '[ -n "$OKV" ]'
      mut c27c '; unset OK110' ''
    fi
    for i in "${!MT[@]}"; do
      tgt=${MT[$i]}; old=${MO[$i]}; new=${MN[$i]}
      want "${TID}_$tgt" || continue
      tot=$((tot+1))
      MB=${BLOCK/"$old"/"$new"}
      if [ "$MB" = "$BLOCK" ]; then echo "  ⚠ 변이 $tot ($TID $tgt) — 찾을 글이 없다: $old"; continue; fi
      b0=$bad; ok0=$ok; F0=$FAILED
      $tgt "$MB" > "$T/mut_$tot.log" 2>&1
      if [ "$bad" -gt "$b0" ]; then red=$((red+1)); echo "  ✓ 변이 $tot ($TID $tgt) 빨강 — $(printf '%s' "$old" | cut -c1-60)"
      else echo "  ✗ 변이 $tot ($TID $tgt) 초록으로 남음 — $(printf '%s' "$old" | cut -c1-60)"; fi
      bad=$b0; ok=$ok0; FAILED=$F0
    done
  done
  echo "s2-v2 블록 변이 $red/$tot 빨강"; [ "$red" = "$tot" ]; exit $?
fi

# ── 구조 ─────────────────────────────────────────────────────────────────────────────────────────────────
CUR=""
first_line() { grep -nF -- "$2" <<< "$1" | head -1 | cut -d: -f1; }
IFS= read -r QUEUE_LINE <<'EOF'
 && { case $'\n'"$SQ" in *$'\n'gbrlx*|*$'\n'r0p*) echo "⛔ 2단계 잡이 큐에 있다 ($(printf '%s\n' "$SQ" | grep -E '^(gbrlx|r0p)' | tr '\n' ' ')) — 한 번에 하나 · 그 잡이 빠진 뒤 다시 붙인다"; false;; esac; } \
EOF
IFS= read -r COMMA_LINE <<'EOF'
 && { C=""; case "$HOME" in *,*) C="$C HOME";; esac; case "$PATH" in *,*) C="$C PATH";; esac; case "${LD_LIBRARY_PATH:-}" in *,*) C="$C LD_LIBRARY_PATH";; esac; [ -z "$C" ] || { echo "⛔ 잡에 넘길 변수에 쉼표가 있다 ($C ) — Slurm 은 --export 를 쉼표로 자른다 · 그 경로를 빼거나 쉼표 없는 경로로 옮긴 셸에서 다시 붙인다"; false; }; } \
EOF
IFS= read -r LDD_HEAD <<'EOF'
 && { LDO=$(env -i HOME="$HOME" PATH="$PATH" LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" ldd "$PWX" 2>&1) ||
EOF
IFS= read -r LINE3 <<'EOF'
B=claude/evac-2026-12-16; MAIN=$HOME/work/Yonghoon-DEM-DFT; W=$HOME/work/wt_gbsep; I=$W/db/inputs/dem_req03_gb_relax_2026_12_08; P=$HOME/work/pseudo; PWX=$HOME/apps/qe-7.4.1-gpu/bin/pw.x
EOF
DISP_HEAD=' && { LM=${LM##*/}; echo "  ✓ '
DISP_TAIL='· libmpi $LM"; } \'
disp_ok() {  # $1 = 블록 — ① ✓ 줄 하나 (머리 LM=${LM##*/} · 끝 libmpi $LM) · libmpi 를 찍는 곳은 거기 하나 · HOME · pwd -P 가림 없음 (리뷰 GL R15)
  local n=0 l
  while IFS= read -r l; do [[ "$l" == "$DISP_HEAD"* && "$l" == *"$DISP_TAIL" ]] && n=$((n+1)); done <<< "$1"
  [ "$n" = 1 ] && [ "$(grep -c 'libmpi \$LM' <<< "$1")" = 1 ] && ! grep -qE 'HP=|pwd -P' <<< "$1"
}
seal_lines() {  # $1 = 면 · $2 = NGPU · $3 = R0 (점 그대로) — 허브 §19-2 · §19-3 의 봉인 줄 (12-15 판 · 바꾸지 않는다)
  local f=$1 n=$2 r=$3 re=${3/./\\.}
  printf '%s\n' \
    " && ( cd \"\$I\" && printf '%s\\n' \"$S010  010_0.25/SHA256SUMS\" \"$S111  111_0.45/SHA256SUMS\" \"$S110  110_0.47/SHA256SUMS\" | sha256sum -c --quiet - ) \\" \
    " && ( cd \"\$I/$f\" && sha256sum -c --quiet SHA256SUMS ) \\" \
    " && { grep -qE '^NGPU=$n PER_CARD_GB=$re ' \"\$I/$f/R0.txt\" || { echo \"⛔ $f R0.txt 에 NGPU=$n $r 줄이 없다\"; false; }; } \\" \
    " && ( cd \"\$I/$f\" && printf '%s\\n' \"\$EXP_PP  PSEUDO_SHA256\" | sha256sum -c --quiet - ) \\" \
    " && ( cd \"\$P\" && sha256sum -c --quiet \"\$I/$f/PSEUDO_SHA256\" ) \\" \
    " && ( cd \"\$W\" && printf '%s\\n' \"$RUNNER_PIN  tools/wad/run_gb_relax_ibb.sbatch\" | sha256sum -c --quiet - ) && echo \"  ✓ 봉인 · 입력 · R0 ($r GB ≤ 23) · 정본 PP 목록 · pseudo · 실행기\" \\"
}
chk "구조: 문서에 bash 울타리는 둘 (111 · 110)" test "$(grep -c '^```bash$' "$DOC")" = 2
chk "구조: 실행기 sha256 = 검수된 판 a2c302fd… · 기본 PW = \$HOME/apps/qe-7.4.1-gpu/bin/pw.x (블록 PWX 와 같은 길)" \
  eval '[ "$REAL_RUNNER_SHA" = "$RUNNER_PIN" ] && grep -qxF "PW=\${PW:-\$HOME/apps/qe-7.4.1-gpu/bin/pw.x}" "$REPO/tools/wad/run_gb_relax_ibb.sbatch"'
chk "구조: 세 폴더 SHA256SUMS sha256 · 정본 PP 목록 = 저장소 그대로 (efee2118 · 42f4aa1e · 8a90c717 · c307ced3)" eval '
  [ "$(sha256sum < "$REPO/$INP/010_0.25/SHA256SUMS" | cut -c1-64)" = "$S010" ] && [ "$(sha256sum < "$REPO/$INP/111_0.45/SHA256SUMS" | cut -c1-64)" = "$S111" ] &&
  [ "$(sha256sum < "$REPO/$INP/110_0.47/SHA256SUMS" | cut -c1-64)" = "$S110" ] && [ "$REAL_PP_SHA" = c307ced30291011baded7efc01075c71e22826de53a006162d604a8d31812f5d ] &&
  [ "$(sha256sum < "$REPO/$INP/110_0.47/PSEUDO_SHA256" | cut -c1-64)" = "$REAL_PP_SHA" ]'
chk "구조: 문서에 홈 경로 · IP 주소 · 계정 꼴 없음" bash -c '! grep -nE "/home/|/root/|/Users/|[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}|[A-Za-z0-9._-]+@[A-Za-z0-9.-]+" "$1"' _ "$DOC"
for tg in 111 110; do
  set_target "$tg"; B0=$([ "$tg" = 111 ] && printf '%s' "$B111_0" || printf '%s' "$B110_0")
  SL=$(seal_lines "$FACE" "$NG" "$R0V")
  SB_LINE=" && J_RAW=\$(sbatch --parsable \${ACCT:+-A \$ACCT} -J $JOB --gres=gpu:rtx3090:$NG -c $CPUS -t 7-00:00:00 --export=NGPU=$NG,SRC=\"\$I/$FACE\",REPO=\"\$W\",EXPECTED_SUMS_SHA256=\"\$EXP_SUMS\",EXPECTED_PP_SUMS_SHA256=\"\$EXP_PP\",HOME=\"\$HOME\",PATH=\"\$PATH\",LD_LIBRARY_PATH=\"\${LD_LIBRARY_PATH:-}\" \"\$W/tools/wad/run_gb_relax_ibb.sbatch\") \\"
  WATCH_LINE=" && echo \"✅ 냈다 ($JOB \$J) — 감시: watch -n 30 'KIND=\\\"입계 이완\\\" VERDICT=gates bash \\\$HOME/work/wt_gbsep/tools/electronic/watch_qe_chain_ibb.sh \$J'\" \\"
  chk "구조 $TID: 첫 줄 set +H · 둘째 줄 결정 둘 (DEM 12-08 조건 amend6-b · 7 일 줄 gbrlx010-rerun-r1) · bash -n" eval '
    [ "$(head -1 <<< "$B0")" = "set +H" ] && sed -n 2p <<< "$B0" | grep -qF "D-2026-12-09-dem-req03-gb-sep-amend6-b-decisions" &&
    sed -n 2p <<< "$B0" | grep -qF "D-2026-12-15-dem-req03-gbrlx010-rerun-r1" && bash -n <(printf "%s\n" "$B0")'
  chk "구조 $TID: 셋째 줄 (friendly 브랜치 · worktree · 입력 · pseudo · PWX) 그대로" eval '[ "$(sed -n 3p <<< "$B0")" = "$LINE3" ]'
  chk "구조 $TID: EXP_SUMS = $FACE 봉인 sha256 · EXP_PP = 정본 PP 목록" eval 'sed -n 4p <<< "$B0" | grep -qE "^EXP_SUMS=$EXP_S; EXP_PP=$REAL_PP_SHA(;|$)"'
  chk "구조 $TID: 봉인 줄 여섯 = 허브 §19 그대로 (붙어서 · 순서대로)" eval '[[ "$B0" == *"$SL"* ]]'
  HS=$([ "$tg" = 111 ] && echo "### 19-2." || echo "### 19-3.")
  if grep -qF "$HS" "$HUB" 2>/dev/null; then
    chk "구조 $TID: 그 여섯 줄이 허브 §19 블록에도 그대로 있다 (대조)" eval '[[ "$(cat "$HUB")" == *"$SL"* ]]'
  else echo "  (허브 §19 절이 바뀌어 허브 대조는 건너뜀)"; fi
  chk "구조 $TID: sbatch 줄 그대로 (-J $JOB · $NG 장 · CPU $CPUS · -t 7-00:00:00 · 핀 둘 + HOME · PATH · LD_LIBRARY_PATH · ALL 없음)" eval 'grep -qxF -- "$SB_LINE" <<< "$B0"'
  chk "구조 $TID: ALL · NONE · RUN_DIR · PROBE · agy/evac · wt_gbth 없음" bash -c '! grep -qE -- "--export=(ALL|NONE)|RUN_DIR|PROBE|agy/evac|wt_gbth" <<< "$1"' _ "$B0"
  chk "구조 $TID: 큐 검사 (앞머리 gbrlx · r0p) · 쉼표 검사 · ldd (env -i 셋) 줄 그대로 · sinfo 한도" eval '
    grep -qxF -- "$QUEUE_LINE" <<< "$B0" && grep -qxF -- "$COMMA_LINE" <<< "$B0" && grep -qF -- "$LDD_HEAD" <<< "$B0" && grep -qF "TL=\$(sinfo -h -p rtx3090 -o %l)" <<< "$B0"'
  chk "구조 $TID (GM P2-b): 공용 FETCH_HEAD 안 씀 · 이 세션 전용 ref 로 받아 SHA (REV) 고정 · worktree = REV (두 줄 그대로)" eval '
    ! grep -q FETCH_HEAD <<< "$B0" && grep -qxF -- "$FETCH_NOW1" <<< "$B0" && grep -qxF -- "$FETCH_NOW2" <<< "$B0"'
  chk "구조 $TID: ① 검사 전부 (큐 · 한도 · 쉼표 · ldd · libmpi) 가 worktree 손대기 (git -C \"\$W\") 보다 먼저" eval '
    g=$(first_line "$B0" "git -C \"\$W\""); [ -n "$g" ] && for p in "squeue -u" "sinfo -h" "case \"\$PATH\" in" "ldd \"\$PWX\"" "[ -n \"\$LM\" ]"; do
      l=$(first_line "$B0" "$p"); [ -n "$l" ] && [ "$l" -lt "$g" ] || exit 1; done'
  chk "구조 $TID: 끝 줄 = 감시 명령 (watch -n 30 · KIND · VERDICT=gates · \$HOME · watch_qe_chain_ibb.sh)" eval 'grep -qxF -- "$WATCH_LINE" <<< "$B0"'
  chk "구조 $TID: ① ✓ 줄은 하나 · libmpi 는 파일 이름만 (LM=\${LM##*/} · HOME · pwd -P 가림 없음 — 리뷰 GL R15)" disp_ok "$B0"
  chk "구조 $TID: git --no-pager · 실패하면 비-0 (false) · 접수 미확인 따로 (exit 11)" eval 'grep -qF "git --no-pager" <<< "$B0" && grep -qF "; false; }" <<< "$B0" && grep -qF "exit 11" <<< "$B0"'
  if [ "$tg" = 110 ]; then
    chk "구조 t110: OK110 은 넷째 줄에서 읽고 바로 지움 · 검사는 squeue 보다 먼저 · 위험 줄 (19.76 · 21.5 · 16.94 · +4.6 · 24.3 · 24 GB)" eval '
      sed -n 4p <<< "$B0" | grep -qF "; OKV=\${OK110:-}; unset OK110" && [ "$(first_line "$B0" "[ \"\$OKV\" = 1 ]")" -lt "$(first_line "$B0" "squeue -u")" ] &&
      grep -qF "110 R0 어림 19.76 GB/장 (4 장) · 010 (402147) 은 실측 21.5 GB/장으로 R0 어림 16.94 보다 +4.6 GB 컸다 · 같은 차이면 110 은 ≈ 24.3 GB/장 = RTX 3090 24 GB 를 넘을 수 있다" <<< "$B0"'
  else
    chk "구조 t111: OK110 을 안 쓴다" bash -c '! grep -q OK110 <<< "$1"' _ "$B0"
  fi
done

for tg in 111 110; do
  set_target "$tg"
  for c in $(cases_of "$tg"); do want "${TID}_$c" && "$c"; done
done
echo "s2-v2 블록 시험 $ok/$((ok+bad))"
[ "$bad" = 0 ]
