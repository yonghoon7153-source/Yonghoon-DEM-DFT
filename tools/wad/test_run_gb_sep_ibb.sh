#!/bin/bash
# test_run_gb_sep_ibb.sh — run_gb_sep_ibb.sbatch 를 가짜 홈 (가짜 pw.x · mpirun · nvidia-smi · 런타임) 에서 돌려 본다. 돈 · GPU · 네트워크 없음.
#   bash tools/wad/test_run_gb_sep_ibb.sh   → '시험 N/N'
# 보는 것: ① 다 끝남 → RC=0 · 출력 · tmp 지움 ② 한 점 미수렴 → STOPPED · RC=4 · 뒤 점 안 돌림 (음성) ③ 이어 돌리기 → 끝난 점 건너뜀 ·
#   새 잡 폴더 = 옛 폴더 링크 ④ 입력 sha256 불일치 → RC=3 · 안 돌림 (음성) ⑤ 런타임 거부 → RC=2 (음성) ⑥ JOB DONE 없는 끝 → 멈춤 (음성)
# 못 하는 것: 진짜 QE · Slurm · GPU 를 시험하지 않는다 (흐름 · 멈춤 규칙만).
set -u
HERE=$(cd "$(dirname "$0")" && pwd); RUNNER=$HERE/run_gb_sep_ibb.sbatch
T=$(mktemp -d); ok=0; bad=0
chk() { if eval "$2"; then ok=$((ok+1)); else bad=$((bad+1)); echo "FAIL [$1] $2"; fi; }
mkfake() {  # $1 = 미수렴으로 만들 입력 이름 (없으면 다 수렴) · $2 = JOB DONE 을 빼고 끝낼 입력 이름 · KEEP_HOME=1 이면 옛 계산 폴더를 남긴다
  [ "${KEEP_HOME:-0}" = 1 ] || rm -rf "$T/home"; rm -rf "$T/src" "$T/repo" "$T/bin"; mkdir -p "$T/home/work/pseudo" "$T/src" "$T/repo/tools/lib" "$T/bin"
  for i in 01_d00p00 02_d00p25 03_d00p50; do printf "&CONTROL\n prefix='%s'\n outdir='./tmp_%s'\n/\n" "$i" "$i" > "$T/src/$i.in"; done
  echo '{"name":"t"}' > "$T/src/manifest.json"
  (cd "$T/src" && sha256sum 0*.in > SHA256SUMS)
  cat > "$T/bin/pw.x" <<EOF
#!/bin/bash
f=\$4; n=\$(basename "\$f" .in); mkdir -p "tmp_\$n"; echo "\$n" >> "$T/ran.txt"
if [ "\$n" = "${1:-none}" ]; then echo "convergence NOT achieved after 300 iterations"; echo "JOB DONE."; exit 0; fi
echo "convergence has been achieved in 12 iterations"; echo "!    total energy = -1.0 Ry"
[ "\$n" = "${2:-none}" ] || echo "JOB DONE."
EOF
  printf '#!/bin/bash\necho "$2 $3" >> "%s/mpi.txt"\nshift 3; exec "$@"\n' "$T" > "$T/bin/mpirun"   # --oversubscribe -np N 를 적고 버린 뒤 pw.x 실행
  printf '#!/bin/bash\nfor i in $(seq 0 $(( ${FAKE_NGPU:-1} - 1 ))); do echo "$i, 1234"; done\n' > "$T/bin/nvidia-smi"   # 보이는 GPU = FAKE_NGPU 장
  chmod +x "$T/bin/"*
  cat > "$T/repo/tools/lib/qe_gpu_runtime.sh" <<EOF
qe_gpu_require() { [ "\${FAKE_RT_FAIL:-0}" = 1 ] && return 2; QE_GPU_MPIRUN=$T/bin/mpirun; }
EOF
  : > "$T/ran.txt"; : > "$T/mpi.txt"
}
run() {  # $1 잡 id · 나머지 = 추가 export
  local id=$1; shift
  (cd "$T" && env -i PATH="$T/bin:/usr/bin:/bin" HOME="$T/home" SLURM_JOB_NAME=gbsep SLURM_JOB_ID="$id" \
     SRC="$T/src" REPO="$T/repo" PW="$T/bin/pw.x" "$@" bash "$RUNNER" > "$T/log_$id.txt" 2>&1); echo $?
}
# ① 다 끝남
mkfake; rc=$(run 101); R=$T/home/work/ibb_jobs/gbsep_101
chk 1 '[ "$rc" = 0 ]'; chk 1 'grep -q "^RC=0" "$R/done.txt"'; chk 1 '[ $(wc -l < "$T/ran.txt") = 3 ]'
chk 1 '[ ! -d "$R/tmp_01_d00p00" ]'; chk 1 '[ ! -e "$R/STOPPED.txt" ]'; chk 1 'grep -q "끝 03_d00p50" "$R/chain.log"'
# ② 둘째 점 미수렴 → 멈춤 · 셋째 안 돌림
mkfake 02_d00p25; rc=$(run 102); R=$T/home/work/ibb_jobs/gbsep_102
chk 2 '[ "$rc" = 4 ]'; chk 2 'grep -q "STOP 02_d00p25 rc=4" "$R/STOPPED.txt"'; chk 2 '! grep -q 03_d00p50 "$T/ran.txt"'; chk 2 'grep -q "^RC=4" "$R/done.txt"'
# ③ 이어 돌리기 — ② 의 폴더를 이어서 (이번엔 다 수렴) → 01 은 건너뛰고 02 · 03 만
OLD=$R; KEEP_HOME=1 mkfake; rc=$(run 103 RUN_DIR="$OLD")
chk 3 '[ "$rc" = 0 ]'; chk 3 '! grep -q 01_d00p00 "$T/ran.txt"'; chk 3 'grep -q 02_d00p25 "$T/ran.txt" && grep -q 03_d00p50 "$T/ran.txt"'
chk 3 '[ -L "$T/home/work/ibb_jobs/gbsep_103" ]'; chk 3 '[ ! -e "$OLD/STOPPED.txt" ]'; chk 3 'grep -q "^RC=0" "$OLD/done.txt"'
# ④ 입력 sha256 불일치 → RC=3 · 안 돌림
mkfake; echo "# 바뀜" >> "$T/src/02_d00p25.in"; rc=$(run 104)
chk 4 '[ "$rc" = 3 ]'; chk 4 '[ ! -s "$T/ran.txt" ]'; chk 4 'grep -q sha256 "$T/home/work/ibb_jobs/gbsep_104/STOPPED.txt"'
# ⑤ 런타임 거부 → RC=2
mkfake; rc=$(run 105 FAKE_RT_FAIL=1); chk 5 '[ "$rc" = 2 ]'; chk 5 '[ ! -s "$T/ran.txt" ]'
# ⑥ 수렴했지만 JOB DONE 없이 끝 → 멈춤
mkfake none 01_d00p00; rc=$(run 106); chk 6 '[ "$rc" = 4 ]'; chk 6 '! grep -q 02_d00p25 "$T/ran.txt"'
rm -rf "$T"; # ⑦ NGPU=2 · 보이는 GPU 2 장 → 점마다 mpirun -np 2 · node.txt 에 기록 (카드 덧붙임 1)
mkfake; rc=$(run 701 NGPU=2 FAKE_NGPU=2); R=$T/home/work/ibb_jobs/gbsep_701
chk 7 '[ "$rc" = 0 ]'; chk 7 '[ $(grep -c "^-np 2$" "$T/mpi.txt") = 3 ]'; chk 7 '! grep -q "^-np 1$" "$T/mpi.txt"'; chk 7 'grep -q "^NGPU=2 " "$R/node.txt"'
# ⑧ NGPU=2 인데 보이는 GPU 1 장 → 시작 안 함 · RC=2 · 아무것도 안 돌림 (음성 · --gres 를 빠뜨린 경우)
mkfake; rc=$(run 702 NGPU=2 FAKE_NGPU=1); R=$T/home/work/ibb_jobs/gbsep_702
chk 8 '[ "$rc" = 2 ]'; chk 8 '[ ! -s "$T/ran.txt" ]'; chk 8 'grep -q "보이는 GPU 1 장 ≠ NGPU=2" "$R/STOPPED.txt"'; chk 8 'grep -q "^RC=2" "$R/done.txt"'
# ⑨ NGPU 가 1–4 밖 (abc · 0 · 5) → 시작 안 함 (음성)
for v in abc 0 5; do mkfake; rc=$(run 703 NGPU=$v FAKE_NGPU=$v); chk 9 "[ \"$rc\" = 2 ] && [ ! -s \"$T/ran.txt\" ]"; done
# ⑩ NGPU 를 안 주면 종전 그대로 -np 1 (한 장)
mkfake; rc=$(run 704); chk 10 '[ "$rc" = 0 ]'; chk 10 '[ $(grep -c "^-np 1$" "$T/mpi.txt") = 3 ]'
echo "시험 $ok/$((ok+bad))"; [ $bad = 0 ]
