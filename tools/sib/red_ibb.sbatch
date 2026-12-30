#!/bin/bash
#SBATCH -p cpu
#SBATCH --qos=cpu-60
#SBATCH -N 1
#SBATCH --ntasks=5
#SBATCH --cpus-per-task=2
#SBATCH --mem=40G
#SBATCH -t 7-00:00:00
#SBATCH -o %x_%j.log
# red_ibb.sbatch — 학교 클러스터 (ibb) 의 CPU 노드에서 SIB 환원 차례의 종 몇 개를 차례로 돌린다 (분자 계산 ORCA). red_ibb.sh 가 낸다 (손으로 부르지 않는다).
#   작업 다섯 = ORCA 랭크 다섯 · 작업마다 칸 둘 (칸은 스레드라 코어 하나에 둘이다) · 메모리 40 GB · GPU 를 안 쓴다. 러너가 찍는 것은 작업 폴더의 runner.log 에 이어 쓴다.
#   시간 한도에 걸리거나 scancel 되면 러너가 돌던 계산 하나만 버리고 멈춘 표시를 남긴다 — 제출한 줄을 다시 붙이면 끝난 것 다음부터 돈다.
# ⛔ 못 하는 것: 결과를 저장소로 보내지 않는다 · 스스로 다시 내지 않는다.
set -u
: "${REPO:?}" "${PYX:?}" "${MPI:?}" "${ORCA:?}" "${SET:?}" "${WORK:?}" "${SPECIES:?}" "${CAP:?}"
export PATH=/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin LANG=C.UTF-8 PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1; unset LD_LIBRARY_PATH
for v in $(compgen -e | grep -E '^(OMPI|PMIX|PRTE|OPAL)_'); do unset "$v"; done
echo "CPU ORCA (분자 계산 · GPU 를 안 쓴다) — 잡 ${SLURM_JOB_ID:-?} · 작업 ${SLURM_NTASKS:-?} · 시작 $(date '+%m-%d %H:%M:%S') · 폴더 ~${WORK#"$HOME"} · 종 ${SPECIES//:/ }"
cd "$REPO" && sha256sum -c --quiet SIB_PINS || { echo "⛔ 받아 둔 파일이 바뀌었다 — 돌리지 않았다"; exit 2; }
mkdir -p "$WORK" || { echo "⛔ 작업 폴더를 못 만들었다"; exit 2; }
"$PYX" -B tools/sib/red_orca.py check "$SET" --approved >> "$WORK/runner.log" 2>&1 || { echo "⛔ 봉인이나 승인이 안 맞는다 — 돌리지 않았다"; exit 2; }
exec "$PYX" -B tools/sib/red_ibb.py run --mpi "$MPI" -- red_orca.py run "$SET" --work "$WORK" --orca "$ORCA" --species ${SPECIES//:/ } --cap_h "$CAP" $([ "${RETRY:-0}" = 1 ] && echo --retry) >> "$WORK/runner.log" 2>&1
