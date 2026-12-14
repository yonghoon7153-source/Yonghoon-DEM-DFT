#!/usr/bin/env bash
# =============================================================================
# test_stage2_gbrlx111_110_block.sh — DEM 03 2단계 후속 잡 (gbrlx111 3장 · gbrlx110 4장) 제출 블록 (§19-2 · §19-3) 가짜 HOME 시험
#
#   bash tools/wad/test_stage2_gbrlx111_110_block.sh           # 구조 + 양성 + 음성 + 대기 중 변조 종단 시험 (111 + 110)
#   bash tools/wad/test_stage2_gbrlx111_110_block.sh --mutate  # 검사 한 줄씩 끄고 빨개지는지 → '변이 k/K 빨강'
#   KEEP=1 · ONLY="t111_c01 t110_c14" · VERBOSE=1
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=$REPO/kb/projects/dem_request03_lpscl_gb_2026_12_07.md
INP=db/inputs/dem_req03_gb_relax_2026_12_08
PPSRC=$REPO/db/inputs/li2s_neb_cellconv_2026_10_09/pseudo
BR=agy/evac-2026-12-09
MODE=${1:-test}

grab_block() {
  awk -v h="$1" 'index($0, h) == 1 {f=1; next} f && /^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC"
}

B111_0=$(grab_block '### 19-2. 2단계 둘째 잡 제출 블록')
B110_0=$(grab_block '### 19-3. 2단계 셋째 잡 제출 블록')
[ -n "$B111_0" ] || { echo "⛔ gbrlx111 블록을 못 찾았다: $DOC"; exit 2; }
[ -n "$B110_0" ] || { echo "⛔ gbrlx110 블록을 못 찾았다: $DOC"; exit 2; }

T=$(mktemp -d "${TMPDIR:-/tmp}/s2sub111.XXXXXX")
trap '[ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || { chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"; }' EXIT

printf 'fake P UPF s2b\n' > "$T/fakeP"; printf 'fake Cl UPF s2b\n' > "$T/fakeCl"
FP=$(sha256sum < "$T/fakeP" | cut -c1-64); FC=$(sha256sum < "$T/fakeCl" | cut -c1-64)
REAL_PP_SHA=$(sha256sum < "$REPO/$INP/111_0.45/PSEUDO_SHA256" | cut -c1-64)
REAL_RUNNER_SHA=$(sha256sum < "$REPO/tools/wad/run_gb_relax_ibb.sbatch" | cut -c1-64)
EXP_111=$(sha256sum < "$REPO/$INP/111_0.45/SHA256SUMS" | cut -c1-64)
EXP_110=$(sha256sum < "$REPO/$INP/110_0.47/SHA256SUMS" | cut -c1-64)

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
MOCK_PP_SHA=$(sha256sum < "$T/src/$INP/111_0.45/PSEUDO_SHA256" | cut -c1-64)
B111=${B111_0//"$REAL_PP_SHA"/"$MOCK_PP_SHA"}
B110=${B110_0//"$REAL_PP_SHA"/"$MOCK_PP_SHA"}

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
[ -n "\${MOCK_SB_OUT:-}" ] && { echo "\$MOCK_SB_OUT"; exit 0; }
echo 520001
EOF
  chmod +x "$CUR/bin/"*
}

LAST_RC=0
run_block() {
  local b=$1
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

run_queued_runner() {
  local id=$1 job=$2 ngpu=$3 cpus=$4 exp_csv kv
  mkdir -p "$CUR/qbin" "$CUR/qmpi/lib" "$CUR/qmpi/bin"
  : > "$CUR/qran.txt"
  cat > "$CUR/qbin/pw.x" <<EOF
#!/bin/bash
echo "ran" >> "$CUR/qran.txt"
exit 0
EOF
  printf '#!/bin/bash\nshift 3\nexec "$@"\n' > "$CUR/qmpi/bin/mpirun"
  : > "$CUR/qmpi/lib/libmpi.so.40"
  printf '#!/bin/bash\necho "\tlibmpi.so.40 => %s/qmpi/lib/libmpi.so.40 (0x1)"\n' "$CUR" > "$CUR/qbin/ldd"
  cat > "$CUR/qbin/nvidia-smi" <<EOF
#!/bin/bash
case "\$*" in *memory.used*) exit 0;; *index,name*) echo "0, FAKE, 0, 24576 MiB";; *) seq 0 $((ngpu - 1));; esac
EOF
  printf '#!/bin/bash\nexit 0\n' > "$CUR/qbin/squeue"
  printf '#!/bin/bash\necho fakenode\n' > "$CUR/qbin/hostname"
  chmod +x "$CUR/qbin/"* "$CUR/qmpi/bin/mpirun"
  exp_csv=$(sed -nE 's/.*--export=([^ ]+).*/\1/p' "$CUR/mock/sbatch_calls" | head -1)
  local env_args=(PATH="$CUR/qbin:/usr/bin:/bin" HOME="$CUR/home" SLURM_JOB_NAME="$job" SLURM_JOB_ID="$id" SLURM_CPUS_PER_TASK="$cpus" PW="$CUR/qbin/pw.x")
  local IFS=,
  for kv in $exp_csv; do env_args+=("$kv"); done
  env -i "${env_args[@]}" bash "$(W_of)/tools/wad/run_gb_relax_ibb.sbatch" > "$CUR/qrun_$id.log" 2>&1
  return $?
}

run_target_case() {
  local tid=$1 job=$2 face=$3 ngpu=$4 cpus=$5 r0v=$6 exp_s=$7 b=$8 cid=$9
  case "$cid" in
    c01) mk_case "${tid}_c01"; local c=$CUR/mock/sbatch_calls; run_block "$b"
      chk "$tid c01 양성 (새 worktree) — 냈다 · 정확한 sbatch 인자 ($ngpu장 · CPU $cpus · EXPECTED_SUMS/PP · VERDICT=gates)" eval '
        [ "$LAST_RC" = 0 ] && has "✅ 냈다 ('"$job"' 520001)" && has "VERDICT=gates" && ! has "⛔" && [ "$(nsb)" = 1 ] &&
        ! grep -qF -- "--export=NONE" "$c" && ! grep -qF -- "--export=ALL" "$c" &&
        grep -qF -- "-J '"$job"' --gres=gpu:rtx3090:'"$ngpu"' -c '"$cpus"' --export=NGPU='"$ngpu"',SRC=$(W_of)/$INP/'"$face"',REPO=$(W_of),EXPECTED_SUMS_SHA256='"$exp_s"',EXPECTED_PP_SUMS_SHA256=$MOCK_PP_SHA $(W_of)/tools/wad/run_gb_relax_ibb.sbatch" "$c" &&
        ! grep -qF "PROBE=" "$c"' ;;
    c03) mk_case "${tid}_c03" wt; echo "# dirty" >> "$(W_of)/$INP/$face/R0.txt"; run_block "$b"
      chk "$tid c03 음성 (worktree 더러움) — ① 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "①" && [ "$(nsb)" = 0 ]' ;;
    c05) mk_case "${tid}_c05"
      local S=$T/${tid}_c05s; rm -rf "$S"; git clone -q "$CUR/origin.git" "$S"
      echo "# changed" >> "$S/$INP/$face/03_gb_relax.in"
      ( cd "$S/$INP/$face" && L=$(awk '{print $2}' SHA256SUMS) && sha256sum $L > SHA256SUMS.n && mv SHA256SUMS.n SHA256SUMS )
      git -C "$S" -c user.name=t -c user.email=t@t commit -qam "changed" && git -C "$S" push -q origin "$BR"
      run_block "$b"
      chk "$tid c05 음성 (origin 입력+SHA256SUMS 변경) — ② 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "②" && [ "$(nsb)" = 0 ]' ;;
    c06) mk_case "${tid}_c06"; echo "bad" >> "$CUR/home/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"; run_block "$b"
      chk "$tid c06 음성 (pseudo 해시 불일치) — ② 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "②" && [ "$(nsb)" = 0 ]' ;;
    c07) mk_case "${tid}_c07"
      local S=$T/${tid}_c07s; rm -rf "$S"; git clone -q "$CUR/origin.git" "$S"
      echo "# tampered" >> "$S/tools/wad/run_gb_relax_ibb.sbatch"
      git -C "$S" -c user.name=t -c user.email=t@t commit -qam "tamper" && git -C "$S" push -q origin "$BR"
      run_block "$b"
      chk "$tid c07 음성 (실행기 sbatch 변경) — ② 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "②" && [ "$(nsb)" = 0 ]' ;;
    c08) mk_case "${tid}_c08"; echo "gbrlx010" > "$CUR/mock/queue"; run_block "$b"
      chk "$tid c08 음성 (다른 2단계 잡 큐 잔존) — ③ 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "③" && [ "$(nsb)" = 0 ]' ;;
    c11) mk_case "${tid}_c11"
      local S=$T/${tid}_c11s; rm -rf "$S"; git clone -q "$CUR/origin.git" "$S"
      sed -i "s/PER_CARD_GB=${r0v/./\\.}/PER_CARD_GB=none/" "$S/$INP/$face/R0.txt"
      ( cd "$S/$INP/$face" && L=$(awk '{print $2}' SHA256SUMS) && sha256sum $L > SHA256SUMS.n && mv SHA256SUMS.n SHA256SUMS )
      local nh; nh=$(sha256sum < "$S/$INP/$face/SHA256SUMS" | cut -c1-64)
      git -C "$S" -c user.name=t -c user.email=t@t commit -qam "r0 none" && git -C "$S" push -q origin "$BR"
      run_block "${b//"$exp_s"/"$nh"}"
      chk "$tid c11 음성 (R0.txt NGPU=$ngpu $r0v 아님) — ② R0 grep 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "②" && has "'"$r0v"' 줄이 없다" && [ "$(nsb)" = 0 ]' ;;
    c12) mk_case "${tid}_c12"; MOCK_SQ_RC=2 run_block "$b"
      chk "$tid c12 음성 (squeue 실패 rc=2) — ③ 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "③" && [ "$LAST_RC" -ne 0 ] && [ "$(nsb)" = 0 ] && has "squeue 조회 실패"' ;;
    c13) mk_case "${tid}_c13"
      local S=$T/${tid}_c13s; rm -rf "$S"; git clone -q "$CUR/origin.git" "$S"
      echo "replaced P" > "$CUR/home/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"
      local np; np=$(sha256sum < "$CUR/home/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF" | cut -c1-64)
      sed -i "s/^[0-9a-f]\{64\}  P\.pbe-n-rrkjus_psl\.1\.0\.0\.UPF$/$np  P.pbe-n-rrkjus_psl.1.0.0.UPF/" "$S/$INP/$face/PSEUDO_SHA256"
      git -C "$S" -c user.name=t -c user.email=t@t commit -qam "pp swap" && git -C "$S" push -q origin "$BR"
      run_block "$b"
      chk "$tid c13 음성 (origin PSEUDO_SHA256 + PP 동시 교체) — ② 정본 PP 핀 멈춤 · 비-0 종료 · sbatch 0" eval 'stopped_at "②" && [ "$(nsb)" = 0 ]' ;;
    c10) mk_case "${tid}_c10"; MOCK_SB_EMPTY=1 run_block "$b"
      chk "$tid c10 음성 (빈 sbatch JOBID) — ④ 멈춤 · 비-0 종료" eval 'stopped_at "④"' ;;
    c14) mk_case "${tid}_c14"; run_block "$b"
      local qrc0 qrc1 qrc2 qrc3 qrc4 qrc5 qrc6 qrc7 exp_all
      exp_all=$(sed -nE 's/.*--export=([^ ]+).*/\1/p' "$CUR/mock/sbatch_calls" | head -1)
      # c14_pos 양성: 제출 핀 전달 + 실제 러너 4단계 완주 (pw.x 모의 수렴)
      run_queued_runner 62000 "$job" "$ngpu" "$cpus" >/dev/null 2>&1 || true
      cat > "$CUR/qbin/pw.x" <<EOF
#!/bin/bash
echo "ran" >> "$CUR/qran.txt"
if [ "\$4" = 01_rigid_d08p00.in ] && [ -e "$CUR/change_input" ]; then echo '! midrun changed' >> 03_gb_relax.in; fi
if [ "\$4" = 04_open_relax.in ] && [ -e "$CUR/swap_shared_pp" ]; then printf 'drifted shared P\n' > "$CUR/home/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"; fi
if [ "\$4" = 01_rigid_d08p00.in ] && [ -e "$CUR/tamper_local_pp" ]; then chmod u+w "\$ESPRESSO_PSEUDO/P.pbe-n-rrkjus_psl.1.0.0.UPF"; printf 'drifted local P\n' > "\$ESPRESSO_PSEUDO/P.pbe-n-rrkjus_psl.1.0.0.UPF"; fi
if ! cmp -s "\$ESPRESSO_PSEUDO/P.pbe-n-rrkjus_psl.1.0.0.UPF" "$T/fakeP"; then echo "\$4" >> "$CUR/pp_drift.txt"; fi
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
      chmod +x "$CUR/qbin/pw.x"
      _run_env_drop() {
        local jid=$1 drop=$2 kv
        local ea=(PATH="$CUR/qbin:/usr/bin:/bin" HOME="$CUR/home" SLURM_JOB_NAME="$job" SLURM_JOB_ID="$jid" SLURM_CPUS_PER_TASK="$cpus" PW="$CUR/qbin/pw.x")
        : > "$CUR/qran.txt"; rm -f "$CUR/changed_was_read"
        local IFS=,
        for kv in $exp_all; do [ "$drop" != "${kv%%=*}" ] && ea+=("$kv"); done
        env -i "${ea[@]}" bash "$(W_of)/tools/wad/run_gb_relax_ibb.sbatch" > "$CUR/qrun_$jid.log" 2>&1
      }
      _run_env_drop 62009 ""; qrc0=$?
      chk "$tid c14_pos 양성 (제출 핀 전달 + 러너 4단계 완주 + pseudo_local 0500/0444) — 러너 rc=0 · pw.x 4회" eval '[ "$qrc0" = 0 ] && [ "$(wc -l < "$CUR/qran.txt")" = 4 ] && [ "$(stat -c "%a" "$CUR/home/work/ibb_jobs/'"$job"'_62009/pseudo_local")" = 500 ] && [ "$(stat -c "%a" "$CUR/home/work/ibb_jobs/'"$job"'_62009/pseudo_local/P.pbe-n-rrkjus_psl.1.0.0.UPF")" = 444 ]'
      _run_env_drop 62003 EXPECTED_SUMS_SHA256; qrc3=$?
      chk "$tid c14c 음성 (FL P1-4 EXPECTED_SUMS_SHA256 누락) — 러너 rc=3 · pw.x 0회" eval '[ "$qrc3" = 3 ] && [ ! -s "$CUR/qran.txt" ]'
      _run_env_drop 62004 EXPECTED_PP_SUMS_SHA256; qrc4=$?
      chk "$tid c14d 음성 (FL P1-4 EXPECTED_PP_SUMS_SHA256 누락) — 러너 rc=3 · pw.x 0회" eval '[ "$qrc4" = 3 ] && [ ! -s "$CUR/qran.txt" ]'
      touch "$CUR/change_input"; _run_env_drop 62005 ""; qrc5=$?; rm -f "$CUR/change_input"
      chk "$tid c14e 음성 (FL P1-4 실행 중 3단계 입력 변경) — 러너 rc=3 · 변경 입력 미실행" eval '[ "$qrc5" = 3 ] && [ "$(wc -l < "$CUR/qran.txt")" = 1 ] && [ ! -e "$CUR/changed_was_read" ]'
      rm -f "$CUR/pp_drift.txt"; touch "$CUR/swap_shared_pp"; _run_env_drop 62006 ""; qrc6=$?; rm -f "$CUR/swap_shared_pp"
      cp "$T/fakeP" "$CUR/home/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"
      chk "$tid c14f 양성 (FO P1-3 4단계 실행 중 공용 UPF 교체해도 pseudo_local 격리) — 러너 rc=0 · 드리프트 0" eval '[ "$qrc6" = 0 ] && [ ! -s "$CUR/pp_drift.txt" ]'
      rm -f "$CUR/pp_drift.txt"; touch "$CUR/tamper_local_pp"; _run_env_drop 62007 ""; qrc7=$?; rm -f "$CUR/tamper_local_pp"
      chk "$tid c14g 음성 (FO P1-3 1단계 실행 중 pseudo_local 변조) — 러너 rc=3 · 영수증 미발급 · .tainted 생성" eval '[ "$qrc7" = 3 ] && [ ! -e "$CUR/home/work/ibb_jobs/'"$job"'_62007/01_rigid_d08p00.receipt" ] && [ -s "$CUR/home/work/ibb_jobs/'"$job"'_62007/01_rigid_d08p00.tainted" ]'
      printf '! queue wait tamper\n' >> "$(W_of)/$INP/$face/03_gb_relax.in"
      ( cd "$(W_of)/$INP/$face" && L=$(awk '{print $2}' SHA256SUMS) && sha256sum $L > SHA256SUMS.n && mv SHA256SUMS.n SHA256SUMS )
      run_queued_runner 62001 "$job" "$ngpu" "$cpus"; qrc1=$?
      chk "$tid c14a 음성 (대기 중 입력+SHA256SUMS 동시 교체) — 러너 rc=3 · pw.x 0회" eval '[ "$qrc1" = 3 ] && [ ! -s "$CUR/qran.txt" ] && grep -q "EXPECTED_SUMS_SHA256" "$CUR/home/work/ibb_jobs/'"$job"'_62001/STOPPED.txt"'
      git -C "$(W_of)" checkout -q -- .
      printf 'queue wait pp\n' > "$CUR/home/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF"
      local np; np=$(sha256sum < "$CUR/home/work/pseudo/P.pbe-n-rrkjus_psl.1.0.0.UPF" | cut -c1-64)
      sed -i "s/^[0-9a-f]\{64\}  P\.pbe-n-rrkjus_psl\.1\.0\.0\.UPF$/$np  P.pbe-n-rrkjus_psl.1.0.0.UPF/" "$(W_of)/$INP/$face/PSEUDO_SHA256"
      run_queued_runner 62002 "$job" "$ngpu" "$cpus"; qrc2=$?
      chk "$tid c14b 음성 (대기 중 PP+PSEUDO_SHA256 동시 교체) — 러너 rc=3 · pw.x 0회" eval '[ "$qrc2" = 3 ] && [ ! -s "$CUR/qran.txt" ] && grep -q "EXPECTED_PP_SUMS_SHA256" "$CUR/home/work/ibb_jobs/'"$job"'_62002/STOPPED.txt"' ;;
    c15) mk_case "${tid}_c15"; MOCK_SB_OUT=malformed run_block "$b"
      chk "$tid c15 음성 (FL P2-8/FO P3 비숫자 sbatch 응답 malformed) — ④ 멈춤 · 비-0 · 접수 여부 미확인 (제출 안 함 단정 금지)" eval 'stopped_at "④" && has "sbatch 응답 비정상" && has "접수 여부 미확인" && ! has "제출 안 함"' ;;
    c16) mk_case "${tid}_c16"; MOCK_SB_OUT="520001;cluster" run_block "$b"
      chk "$tid c16 양성 (FL P2-8 --parsable 클러스터명 분리 520001;cluster → 520001) — 냈다 · VERDICT=gates · 클러스터명 제거" eval '[ "$LAST_RC" = 0 ] && has "✅ 냈다 ('"$job"' 520001)" && has "VERDICT=gates" && has "watch_qe_chain_ibb.sh 520001" && ! has "520001;cluster"' ;;
  esac
}

if [ "$MODE" = --mutate ]; then
  red=0; tot=0
  run_mut_suite() {
    local tid=$1 job=$2 face=$3 ngpu=$4 cpus=$5 r0v=$6 r0re=$7 exp_s=$8 blk=$9
    local MT=() MO=() MN=()
    mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); }
    mut c03 '[ -z "$(git -C "$W" status --porcelain)" ] ||' 'true ||'
    mut c05 '| sha256sum -c --quiet - )' '| true )'
    mut c11 "grep -qE '^NGPU=$ngpu PER_CARD_GB=$r0re ' \"\$I/$face/R0.txt\" ||" 'true ||'
    mut c13 '&& ( cd "$I/'"$face"'" && printf '\''%s\n'\'' "$EXP_PP  PSEUDO_SHA256" | sha256sum -c --quiet - )' ''
    mut c06 '&& ( cd "$P" && sha256sum -c --quiet "$I/'"$face"'/PSEUDO_SHA256" )' ''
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
    local i tgt old new MB b0 ok0 F0
    for i in "${!MT[@]}"; do
      tgt=${MT[$i]}; old=${MO[$i]}; new=${MN[$i]}
      want "${tid}_${tgt}" || continue
      tot=$((tot+1))
      MB=${blk/"$old"/"$new"}
      if [ "$MB" = "$blk" ]; then echo "  ⚠ 변이 $tot ($tid $tgt) — 찾을 글이 없다: $old"; continue; fi
      b0=$bad; ok0=$ok; F0=$FAILED
      run_target_case "$tid" "$job" "$face" "$ngpu" "$cpus" "$r0v" "$exp_s" "$MB" "$tgt" > "$T/mut_${tid}_$tot.log" 2>&1
      if [ "$bad" -gt "$b0" ]; then red=$((red+1)); echo "  ✓ 변이 $tot ($tid $tgt) 빨강 — $(printf '%s' "$old" | cut -c1-56)"
      else echo "  ✗ 변이 $tot ($tid $tgt) 초록으로 남음 — $(printf '%s' "$old" | cut -c1-56)"; fi
      bad=$b0; ok=$ok0; FAILED=$F0
    done
  }
  run_mut_suite t111 gbrlx111 111_0.45 3 12 16.62 '16\.62' "$EXP_111" "$B111"
  run_mut_suite t110 gbrlx110 110_0.47 4 16 19.76 '19\.76' "$EXP_110" "$B110"
  echo "s2-gbrlx111/110 블록 변이 $red/$tot 빨강"; [ "$red" = "$tot" ]; exit $?
fi

CUR=""
for pair in "111:$B111_0" "110:$B110_0"; do
  lbl=${pair%%:*}; B0=${pair#*:}
  chk "구조($lbl): 첫 줄 set +H" test "$(head -1 <<< "$B0")" = "set +H"
  chk "구조($lbl): bash -n 통과" bash -n <(printf '%s\n' "$B0")
  chk "구조($lbl): 세 폴더 SHA256SUMS + 정본 PP + 실행기 해시 = 현재 저장소" bash -c '
    for t in 010_0.25 111_0.45 110_0.47; do
      h=$(sha256sum < "$1/$t/SHA256SUMS" | cut -c1-64); grep -qF "$h  $t/SHA256SUMS" <<< "$3" || exit 1
    done
    pp=$(sha256sum < "$1/111_0.45/PSEUDO_SHA256" | cut -c1-64); grep -qF "EXP_PP=$pp" <<< "$3" || exit 1
    rs=$(sha256sum < "$2/tools/wad/run_gb_relax_ibb.sbatch" | cut -c1-64); grep -qF "$rs  tools/wad/run_gb_relax_ibb.sbatch" <<< "$3"' _ "$REPO/$INP" "$REPO" "$B0"
  chk "구조($lbl): Slurm 공식 --export=NGPU=... + EXPECTED_SUMS/PP + VERDICT=gates + 비-0 종료" bash -c '
    grep -qF -- "--export=NGPU=" <<< "$1" && ! grep -qF -- "--export=NONE" <<< "$1" && ! grep -qF -- "--export=ALL" <<< "$1" &&
    grep -qF -- "EXPECTED_SUMS_SHA256=\"\$EXP_SUMS\"" <<< "$1" && grep -qF -- "EXPECTED_PP_SUMS_SHA256=\"\$EXP_PP\"" <<< "$1" &&
    grep -qF -- "VERDICT=gates" <<< "$1" &&
    grep -qF "; false; }" <<< "$1"' _ "$B0"
done
chk "구조(111): 3장 · CPU 12 · 111_0.45 · EXP_SUMS=42f4aa1e..." bash -c '
  grep -qF "EXP_SUMS=$1;" <<< "$2" && grep -qF -- "-J gbrlx111 --gres=gpu:rtx3090:3 -c 12 --export=NGPU=3,SRC=\"\$I/111_0.45\"" <<< "$2"' _ "$EXP_111" "$B111_0"
chk "구조(110): 4장 · CPU 16 · 110_0.47 · EXP_SUMS=8a90c717..." bash -c '
  grep -qF "EXP_SUMS=$1;" <<< "$2" && grep -qF -- "-J gbrlx110 --gres=gpu:rtx3090:4 -c 16 --export=NGPU=4,SRC=\"\$I/110_0.47\"" <<< "$2"' _ "$EXP_110" "$B110_0"

for cid in c01 c03 c05 c06 c07 c08 c10 c11 c12 c13 c14 c15 c16; do
  want "t111_$cid" && run_target_case t111 gbrlx111 111_0.45 3 12 16.62 "$EXP_111" "$B111" "$cid"
  want "t110_$cid" && run_target_case t110 gbrlx110 110_0.47 4 16 19.76 "$EXP_110" "$B110" "$cid"
done
echo "s2-gbrlx111/110 블록 시험 $ok/$((ok+bad))"
[ "$bad" = 0 ]
