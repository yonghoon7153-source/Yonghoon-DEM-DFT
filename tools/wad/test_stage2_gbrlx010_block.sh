#!/usr/bin/env bash
# =============================================================================
# test_stage2_gbrlx010_block.sh — DEM 03 2단계 첫 잡 (gbrlx010 · 010_0.25 · 3장) 제출 블록 (§19) 가짜 HOME 시험
#
#   bash tools/wad/test_stage2_gbrlx010_block.sh           # 구조 + 양성 2 + 음성 12 + 대기 중 변조 종단 시험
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

T=$(mktemp -d "${TMPDIR:-/tmp}/s2sub.XXXXXX")
trap '[ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || { chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"; }' EXIT

printf 'fake P UPF s2\n' > "$T/fakeP"; printf 'fake Cl UPF s2\n' > "$T/fakeCl"
FP=$(sha256sum < "$T/fakeP" | cut -c1-64); FC=$(sha256sum < "$T/fakeCl" | cut -c1-64)
REAL_PP_SHA=$(sha256sum < "$REPO/$INP/010_0.25/PSEUDO_SHA256" | cut -c1-64)
REAL_RUNNER_SHA=$(sha256sum < "$REPO/tools/wad/run_gb_relax_ibb.sbatch" | cut -c1-64)
EXP_010=$(sha256sum < "$REPO/$INP/010_0.25/SHA256SUMS" | cut -c1-64)

mkorigin() {
  local S=$T/src; rm -rf "$S"; mkdir -p "$S/tools/wad" "$S/tools/electronic" "$S/tools/lib" "$S/$(dirname $INP)"
  cp -r "$REPO/$INP" "$S/$INP"
  cp "$REPO/tools/wad/run_gb_relax_ibb.sbatch" "$S/tools/wad/"
  cp "$REPO/tools/electronic/watch_qe_chain_ibb.sh" "$S/tools/electronic/"
  cp "$REPO/tools/lib/qe_gpu_runtime.sh" "$S/tools/lib/"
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
MOCK_PP_SHA=$(sha256sum < "$T/src/$INP/010_0.25/PSEUDO_SHA256" | cut -c1-64)
BLOCK=${BLOCK0//"$REAL_PP_SHA"/"$MOCK_PP_SHA"}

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
echo "\${MOCK_SB_OUT:-510001}"
EOF
  chmod +x "$CUR/bin/"*
}

LAST_RC=0
run_block() {
  local b=${1:-$BLOCK}
  ( cd "$CUR/home" && env -i HOME="$CUR/home" USER=tester PATH="$CUR/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 \
      GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 \
      MOCK_SB_FAIL="${MOCK_SB_FAIL:-0}" MOCK_SB_EMPTY="${MOCK_SB_EMPTY:-0}" MOCK_SB_OUT="${MOCK_SB_OUT:-}" MOCK_SQ_RC="${MOCK_SQ_RC:-}" \
      bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
  LAST_RC=$?
  return $LAST_RC
}
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
nsb() { wc -l < "$CUR/mock/sbatch_calls" | tr -d ' '; }
last_stage() { [ "$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c1-6)" = "== $1" ]; }
stopped_at() { [ "$LAST_RC" -ne 0 ] && has "⛔ 멈췄다" && ! has "✅ 냈다" && last_stage "$1"; }
W_of() { echo "$CUR/home/work/wt_gbsep"; }

expect_one() {
  local c=$CUR/mock/sbatch_calls
  [ "$(nsb)" = 1 ] || return 1
  ! grep -qF -- "--export=ALL" "$c" &&
  ! grep -qF -- "--export=NONE" "$c" &&
  grep -qF -- "-J gbrlx010 --gres=gpu:rtx3090:3 -c 12 --export=NGPU=3,SRC=$(W_of)/$INP/010_0.25,REPO=$(W_of),EXPECTED_SUMS_SHA256=$EXP_010,EXPECTED_PP_SUMS_SHA256=$MOCK_PP_SHA $(W_of)/tools/wad/run_gb_relax_ibb.sbatch" "$c" &&
  ! grep -qF "PROBE=" "$c"
}

run_queued_runner() {
  # 제출된 sbatch 인자에서 --export=... 를 그대로 추출해 가짜 GPU/MPI 환경에서 실제 run_gb_relax_ibb.sbatch 를 실행
  local id=$1 drop_key=${2:-} exp_csv kv
  mkdir -p "$CUR/qbin" "$CUR/qmpi/lib" "$CUR/qmpi/bin"
  : > "$CUR/qran.txt"; rm -f "$CUR/changed_was_read"
  cat > "$CUR/qbin/pw.x" <<EOF
#!/bin/bash
echo "ran" >> "$CUR/qran.txt"
if [ "\$4" = 01_gb_relax.in ] && [ -e "$CUR/change_input" ]; then echo '! midrun changed' >> 02_open_relax.in; fi
if grep -q 'midrun changed' "\$4" 2>/dev/null; then touch "$CUR/changed_was_read"; fi
_nat=\$(awk '/^[ \t]*nat[ \t]*=/ { gsub(/[^0-9]/, "", \$0); print \$0; exit }' "\$4")
[ -n "\$_nat" ] || _nat=1
printf '     number of atoms/cell      = %12d\n' "\$_nat"
echo '!    total energy              =      -1.000 Ry'
echo '     convergence has been achieved in  10 iterations'
echo '     Forces acting on atoms (cartesian axes, Ry/au):'
awk -v n="\$_nat" 'BEGIN { for (i=1; i<=n; i++) printf "     atom %4d type  1   force =     0.00000000    0.00000000    0.00000000\n", i }'
echo '     Total force =     0.000000     Total SCF correction =     0.000000'
if grep -q "calculation *= *'relax'" "\$4" 2>/dev/null; then echo '     bfgs converged in   1 scf cycles and   0 bfgs steps'; fi
echo '     JOB DONE.'
exit 0
EOF
  printf '#!/bin/bash\nshift 3\nexec "$@"\n' > "$CUR/qmpi/bin/mpirun"
  : > "$CUR/qmpi/lib/libmpi.so.40"
  printf '#!/bin/bash\necho "\tlibmpi.so.40 => %s/qmpi/lib/libmpi.so.40 (0x1)"\n' "$CUR" > "$CUR/qbin/ldd"
  cat > "$CUR/qbin/nvidia-smi" <<'EOF'
#!/bin/bash
case "$*" in *memory.used*) exit 0;; *index,name*) echo "0, FAKE, 0, 24576 MiB";; *) printf '0\n1\n2\n';; esac
EOF
  printf '#!/bin/bash\nexit 0\n' > "$CUR/qbin/squeue"
  printf '#!/bin/bash\necho fakenode\n' > "$CUR/qbin/hostname"
  chmod +x "$CUR/qbin/"* "$CUR/qmpi/bin/mpirun"
  exp_csv=$(sed -nE 's/.*--export=([^ ]+).*/\1/p' "$CUR/mock/sbatch_calls" | head -1)
  local env_args=(PATH="$CUR/qbin:/usr/bin:/bin" HOME="$CUR/home" SLURM_JOB_NAME=gbrlx010 SLURM_JOB_ID="$id" SLURM_CPUS_PER_TASK=12 PW="$CUR/qbin/pw.x")
  local IFS=,
  for kv in $exp_csv; do [ "$drop_key" != "${kv%%=*}" ] && env_args+=("$kv"); done
  env -i "${env_args[@]}" bash "$(W_of)/tools/wad/run_gb_relax_ibb.sbatch" > "$CUR/qrun_$id.log" 2>&1
  return $?
}

c01() { mk_case c01; run_block "${1:-}"
  chk "c01 양성 (worktree 새로) — 냈다 · rc=0" eval '[ "$LAST_RC" = 0 ] && has "✅ 냈다 (gbrlx010 510001)" && ! has "⛔"'
  chk "c01 sbatch 1건 정확한 인자 (3장 · CPU 12 · EXPECTED_SUMS/PP · PROBE 없음)" expect_one
  chk "c01 감시 줄에 VERDICT=gates 및 JOBID 510001" eval 'has "VERDICT=gates" && has "watch_qe_chain_ibb.sh 510001"'; }
c02() { mk_case c02 wt; run_block "${1:-}"
  chk "c02 양성 (기존 깨끗한 worktree) — 냈다 · rc=0" eval '[ "$LAST_RC" = 0 ] && has "✅ 냈다 (gbrlx010 510001)" && expect_one'; }
c03() { mk_case c03 wt; echo "# dirty" >> "$(W_of)/$INP/010_0.25/R0.txt"; run_block "${1:-}"
  chk "c03 음성 (worktree 더러움) — ① 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c04() { mk_case c04; git -C "$CUR/origin.git" branch -q -m "$BR" other-br; run_block "${1:-}"
  chk "c04 음성 (브랜치 없음) — ① 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]'; }
c05() { mk_case c05
  local S=$T/c05s; rm -rf "$S"; git clone -q "$CUR/origin.git" "$S"
  echo "# changed" >> "$S/$INP/010_0.25/01_gb_relax.in"
  ( cd "$S/$INP/010_0.25" && L=$(awk '{print $2}' SHA256SUMS) && sha256sum $L > SHA256SUMS.n && mv SHA256SUMS.n SHA256SUMS )
  git -C "$S" -c user.name=t -c user.email=t@t commit -qam "changed" && git -C "$S" push -q origin "$BR"
  run_block "${1:-}"
  chk "c05 음성 (origin 입력+SHA256SUMS 변경) — ② 검수본 해시 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "②" && [ "$(nsb)" = 0 ]'; }
c06() { mk_case c06; echo "bad" >> "$CUR/home/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"; run_block "${1:-}"
  chk "c06 음성 (pseudo 해시 불일치) — ② 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "②" && [ "$(nsb)" = 0 ]'; }
c07() { mk_case c07
  local S=$T/c07s; rm -rf "$S"; git clone -q "$CUR/origin.git" "$S"
  echo "# tampered" >> "$S/tools/wad/run_gb_relax_ibb.sbatch"
  git -C "$S" -c user.name=t -c user.email=t@t commit -qam "tamper sbatch" && git -C "$S" push -q origin "$BR"
  run_block "${1:-}"
  chk "c07 음성 (실행기 sbatch 해시 불일치) — ② 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "②" && [ "$(nsb)" = 0 ]'; }
c08() { mk_case c08; echo "gbrlx111" > "$CUR/mock/queue"; run_block "${1:-}"
  chk "c08 음성 (2단계 본 잡 gbrlx111 큐에 있음) — ③ 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "③" && [ "$(nsb)" = 0 ]'; }
c09() { mk_case c09; MOCK_SB_FAIL=1 run_block "${1:-}"
  chk "c09 음성 (sbatch 실패) — ④ 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "④" && [ "$(nsb)" = 0 ]'; }
c10() { mk_case c10; MOCK_SB_EMPTY=1 run_block "${1:-}"
  chk "c10 음성 (sbatch 빈 JOBID) — ④ 멈춤 · 비-0 종료" stopped_at "④"; }
c11() { mk_case c11
  local S=$T/c11s; rm -rf "$S"; git clone -q "$CUR/origin.git" "$S"
  sed -i 's/PER_CARD_GB=16\.94/PER_CARD_GB=none/' "$S/$INP/010_0.25/R0.txt"
  ( cd "$S/$INP/010_0.25" && L=$(awk '{print $2}' SHA256SUMS) && sha256sum $L > SHA256SUMS.n && mv SHA256SUMS.n SHA256SUMS )
  local nh; nh=$(sha256sum < "$S/$INP/010_0.25/SHA256SUMS" | cut -c1-64)
  git -C "$S" -c user.name=t -c user.email=t@t commit -qam "r0 none" && git -C "$S" push -q origin "$BR"
  local b=${1:-$BLOCK}
  b=${b//"$EXP_010"/"$nh"}
  run_block "$b"
  chk "c11 음성 (R0.txt NGPU=3 16.94 아님) — ② R0 grep 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "②" && has "16.94 줄이 없다" && [ "$(nsb)" = 0 ]'; }
c12() { mk_case c12; MOCK_SQ_RC=2 run_block "${1:-}"
  chk "c12 음성 (P0-5/P2-8 squeue 실패 rc=2) — ③ 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "③" && [ "$LAST_RC" -ne 0 ] && [ "$(nsb)" = 0 ] && has "squeue 조회 실패"'; }
c13() { mk_case c13
  local S=$T/c13s; rm -rf "$S"; git clone -q "$CUR/origin.git" "$S"
  echo "replaced P" > "$CUR/home/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"
  local np; np=$(sha256sum < "$CUR/home/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF" | cut -c1-64)
  sed -i "s/^[0-9a-f]\{64\}  P\.pbe-n-rrkjus_psl\.1\.0\.0\.UPF$/$np  P.pbe-n-rrkjus_psl.1.0.0.UPF/" "$S/$INP/010_0.25/PSEUDO_SHA256"
  git -C "$S" -c user.name=t -c user.email=t@t commit -qam "pp swap" && git -C "$S" push -q origin "$BR"
  run_block "${1:-}"
  chk "c13 음성 (FI P1-4 origin PSEUDO_SHA256 + 공용 PP 동시 교체) — ② 정본 PP 목록 핀 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "②" && [ "$(nsb)" = 0 ]'; }
c14() { mk_case c14; run_block "${1:-}"
  local qrc0 qrc1 qrc2 qrc3 qrc4 qrc5
  # 양성: 제출 블록이 넘긴 두 핀으로 실제 러너 2단계 완주 (rc=0 · 영수증 2개)
  run_queued_runner 61000; qrc0=$?
  chk "c14_pos 양성 (제출 핀 전달 + 러너 2단계 완주 + pseudo_local 0500/0444) — 러너 rc=0 · pw.x 2회" eval '[ "$qrc0" = 0 ] && [ "$(wc -l < "$CUR/qran.txt")" = 2 ] && [ "$(stat -c "%a" "$CUR/home/work/ibb_jobs/gbrlx010_61000/pseudo_local")" = 500 ] && [ "$(stat -c "%a" "$CUR/home/work/ibb_jobs/gbrlx010_61000/pseudo_local/P.pbe-n-rrkjus_psl.1.0.0.UPF")" = 444 ]'
  # FL P1-4: 핀 1개 미전달 → 러너 rc=3 · pw.x 0회
  run_queued_runner 61003 EXPECTED_SUMS_SHA256; qrc3=$?
  chk "c14c 음성 (FL P1-4 EXPECTED_SUMS_SHA256 누락) — 러너 rc=3 · pw.x 0회" eval '[ "$qrc3" = 3 ] && [ ! -s "$CUR/qran.txt" ]'
  run_queued_runner 61004 EXPECTED_PP_SUMS_SHA256; qrc4=$?
  chk "c14d 음성 (FL P1-4 EXPECTED_PP_SUMS_SHA256 누락) — 러너 rc=3 · pw.x 0회" eval '[ "$qrc4" = 3 ] && [ ! -s "$CUR/qran.txt" ]'
  # FL P1-4: 실행 중 2단계 입력 변경 → rc=3 · 변경 입력 미열람
  touch "$CUR/change_input"; run_queued_runner 61005; qrc5=$?; rm -f "$CUR/change_input"
  chk "c14e 음성 (FL P1-4 실행 중 입력 변경) — 러너 rc=3 · 변경 입력 미실행" eval '[ "$qrc5" = 3 ] && [ "$(wc -l < "$CUR/qran.txt")" = 1 ] && [ ! -e "$CUR/changed_was_read" ]'
  # Slurm 대기 중 입력 + SHA256SUMS 동시 재봉인 → 실제 러너 실행 시 rc=3 · pw.x 0회
  printf '! queue wait tamper\n' >> "$(W_of)/$INP/010_0.25/01_gb_relax.in"
  ( cd "$(W_of)/$INP/010_0.25" && L=$(awk '{print $2}' SHA256SUMS) && sha256sum $L > SHA256SUMS.n && mv SHA256SUMS.n SHA256SUMS )
  run_queued_runner 61001; qrc1=$?
  chk "c14a 음성 (FI P1-4 대기 중 입력+SHA256SUMS 동시 교체) — 러너 rc=3 · pw.x 0회" eval '[ "$qrc1" = 3 ] && [ ! -s "$CUR/qran.txt" ] && grep -q "EXPECTED_SUMS_SHA256" "$CUR/home/work/ibb_jobs/gbrlx010_61001/STOPPED.txt"'
  # 복원 뒤 대기 중 공용 PP + PSEUDO_SHA256 동시 교체 (SHA256SUMS 불변) → 실제 러너 rc=3 · pw.x 0회
  git -C "$(W_of)" checkout -q -- .
  printf 'queue wait pp\n' > "$CUR/home/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"
  local np; np=$(sha256sum < "$CUR/home/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF" | cut -c1-64)
  sed -i "s/^[0-9a-f]\{64\}  P\.pbe-n-rrkjus_psl\.1\.0\.0\.UPF$/$np  P.pbe-n-rrkjus_psl.1.0.0.UPF/" "$(W_of)/$INP/010_0.25/PSEUDO_SHA256"
  run_queued_runner 61002; qrc2=$?
  chk "c14b 음성 (FI P1-4 대기 중 PP+PSEUDO_SHA256 동시 교체) — 러너 rc=3 · pw.x 0회" eval '[ "$qrc2" = 3 ] && [ ! -s "$CUR/qran.txt" ] && grep -q "EXPECTED_PP_SUMS_SHA256" "$CUR/home/work/ibb_jobs/gbrlx010_61002/STOPPED.txt"'; }
c15() { mk_case c15; MOCK_SB_OUT=malformed run_block "${1:-}"
  chk "c15 음성 (FL P2-8/FO P3 비숫자 sbatch 응답 malformed) — ④ 멈춤 · 비-0 · 접수 여부 미확인 (제출 안 함 단정 금지)" eval 'stopped_at "④" && has "sbatch 응답 비정상" && has "접수 여부 미확인" && ! has "제출 안 함"'; }
c16() { mk_case c16; MOCK_SB_OUT="510001;cluster" run_block "${1:-}"
  chk "c16 양성 (FL P2-8 --parsable 클러스터명 분리 510001;cluster → 510001) — 냈다 · VERDICT=gates · 클러스터명 제거" eval '[ "$LAST_RC" = 0 ] && has "✅ 냈다 (gbrlx010 510001)" && has "VERDICT=gates" && has "watch_qe_chain_ibb.sh 510001" && ! has "510001;cluster"'; }

CASES="c01 c02 c03 c04 c05 c06 c07 c08 c09 c10 c11 c12 c13 c14 c15 c16"

if [ "$MODE" = --mutate ]; then
  MT=(); MO=(); MN=()
  mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); }
  mut c03 '[ -z "$(git -C "$W" status --porcelain)" ] ||' 'true ||'
  mut c05 '| sha256sum -c --quiet - )' '| true )'
  mut c11 "grep -qE '^NGPU=3 PER_CARD_GB=16\.94 ' \"\$I/010_0.25/R0.txt\" ||" 'true ||'
  mut c13 '&& ( cd "$I/010_0.25" && printf '\''%s\n'\'' "$EXP_PP  PSEUDO_SHA256" | sha256sum -c --quiet - )' ''
  mut c06 '&& ( cd "$P" && sha256sum -c --quiet "$I/010_0.25/PSEUDO_SHA256" )' ''
  mut c07 '&& ( cd "$W" && printf '\''%s\n'\'' "'"$REAL_RUNNER_SHA"'  tools/wad/run_gb_relax_ibb.sbatch" | sha256sum -c --quiet - )' ''
  mut c08 '! printf '\''%s\n'\'' "$SQ" | grep -qxE '\''gbrlx(010|111|110)'\'' ||' 'true ||'
  mut c12 'SQ=$(squeue -u "$USER" -h -o "%j") || { echo "⛔ squeue 조회 실패 — 큐 확인 불가"; false; }; } &&' 'SQ=$(squeue -u "$USER" -h -o "%j") || true; } &&'
  mut c12 '(제출 안 함)"; fi; false; }' '(제출 안 함)"; fi; true; }'
  mut c15 'exit 11; }; }' 'false; }; }'
  mut c10 '[[ "$J_RAW" =~ $JRE ]]' 'true'
  mut c15 '[[ "$J_RAW" =~ $JRE ]]' 'true'
  mut c16 'J=${J_RAW%%;*}' 'J=$J_RAW'
  mut c14 ',EXPECTED_SUMS_SHA256="$EXP_SUMS"' ''
  mut c14 ',EXPECTED_PP_SUMS_SHA256="$EXP_PP"' ''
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
chk "구조: 정본 PSEUDO_SHA256 해시 = 현재 저장소" bash -c '
  h=$(sha256sum < "$1/010_0.25/PSEUDO_SHA256" | cut -c1-64); grep -qF "EXP_PP=$h" <<< "$2"' _ "$REPO/$INP" "$BLOCK0"
chk "구조: 실행기 run_gb_relax_ibb.sbatch 해시 = 현재 저장소" bash -c '
  h=$(sha256sum < "$1/tools/wad/run_gb_relax_ibb.sbatch" | cut -c1-64); grep -qF "$h  tools/wad/run_gb_relax_ibb.sbatch" <<< "$2"' _ "$REPO" "$BLOCK0"
chk "구조: git --no-pager 사용 (페이저 멈춤 방지)" grep -qF "git --no-pager" <<< "$BLOCK0"
chk "구조: Slurm 공식 --export=NGPU=... + EXPECTED_SUMS/PP_SHA256 + VERDICT=gates 사용" bash -c '
  grep -qF -- "--export=NGPU=" <<< "$1" && ! grep -qF -- "--export=NONE" <<< "$1" && ! grep -qF -- "--export=ALL" <<< "$1" &&
  grep -qF -- "EXPECTED_SUMS_SHA256=\"\$EXP_SUMS\"" <<< "$1" && grep -qF -- "EXPECTED_PP_SUMS_SHA256=\"\$EXP_PP\"" <<< "$1" &&
  grep -qF -- "VERDICT=gates" <<< "$1"' _ "$BLOCK0"
chk "구조: 실패 시 비-0 종료 (false 반환)" grep -qF '; false; }' <<< "$BLOCK0"

for c in $CASES; do want "$c" && "$c"; done
echo "s2-gbrlx010 블록 시험 $ok/$((ok+bad))"
[ "$bad" = 0 ]
