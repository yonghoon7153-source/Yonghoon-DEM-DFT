#!/bin/bash
#SBATCH -p cpu
#SBATCH --qos=cpu-60
#SBATCH -N 1
#SBATCH --ntasks=10
#SBATCH --cpus-per-task=2
#SBATCH --mem=40G
#SBATCH -t 02:00:00
#SBATCH -o %x_%j.log
# zn_ibb_check.sbatch — 학교 클러스터 (ibb) 의 CPU 노드에서 Zn 배터리 ORCA 를 점검한다. zn_ibb_check.sh 가 낸다 (손으로 부르지 않는다).
#   하는 일: 받은 파일의 지문 → tools/zn/zn_slurm.py check (물 넷 · I2 · Zn(H2O)6 을 돌려 hit2 의 에너지 · 시간과 맞댄다). 본 계산이 아니다 · GPU 를 안 쓴다.
#   작업 열 = ORCA 랭크 열 · 작업마다 칸 둘 (칸은 스레드라 코어 하나에 둘이다) · 메모리 40 GB.
# ⛔ 못 하는 것: 큰 분자의 속도 · 메모리는 모른다 · 결과를 저장소로 보내지 않는다.
set -u
: "${REPO:?}" "${PYX:?}" "${MPI:?}" "${ORCA:?}" "${SRC:?}" "${WANT:?}" "${WORK:?}"
export PATH=/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin LANG=C.UTF-8 PYTHONUTF8=1; unset LD_LIBRARY_PATH
for v in $(compgen -e | grep -E '^(OMPI|PMIX|PRTE|OPAL)_'); do unset "$v"; done
echo "CPU ORCA 점검 (분자 계산 · GPU 를 안 쓴다) — 잡 ${SLURM_JOB_ID:-?} · 작업 ${SLURM_NTASKS:-?} · 시작 $(date '+%m-%d %H:%M:%S')"
echo "   CPU:$(lscpu 2>/dev/null | sed -n 's/^Model name: */ /p' | head -1) · 이 잡이 쓸 수 있는 칸 $(nproc)"
echo "   폴더: ~${WORK#"$HOME"}"
cd "$REPO" && sha256sum -c --quiet ZN_PINS || { echo "⛔ 받아 둔 파일이 바뀌었다 — 돌리지 않았다"; exit 2; }
"$PYX" -B tools/zn/zn_slurm.py check --mpi "$MPI" --orca "$ORCA" --src "$SRC" --want "$WANT" --work "$WORK"; rc=$?
echo "== 끝 (종료 코드 $rc · $(date '+%m-%d %H:%M:%S')) — 이 화면을 그대로 보내 주세요"
exit $rc
