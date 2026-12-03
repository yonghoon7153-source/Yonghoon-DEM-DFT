#!/bin/bash
#SBATCH -J K_G4
#SBATCH -p rtx3090
#SBATCH --qos=rtx3090-5
#SBATCH -N 1
#SBATCH --gres=gpu:rtx3090:4
#SBATCH -n 4
#SBATCH --cpus-per-task=8
#SBATCH --time=02:00:00
#SBATCH -o %x_%j.log
# 한 노드 RTX 3090 4장 속도·메모리 시험 (QE 7.4.1 GPU, 원자 120개, k 2x2x2 단일점)
# 두 방식을 차례로 돌린다: K_G4p = 평면파 나눔(-nk 1), K_G4k = k 풀 4개(-nk 4)
# 기준 총에너지 -2428.95718263 Ry. 쓰는 곳은 $HOME/ahj/runs/K_G4_<JOBID>/ 와 로그 파일뿐이다.

REPO=$HOME/work/Yonghoon-DEM-DFT
SRC=$REPO/db/raw/lpscl_glass_model_check_2026_10_19/qe_sp/kpt/k222_A_s3/scf.in
PSEUDO=$HOME/work/pseudo
PW=$HOME/apps/qe-7.4.1-gpu/bin/pw.x
BASE=$HOME/ahj/runs/K_G4_${SLURM_JOB_ID:?sbatch 로 제출해야 합니다}

for f in "$SRC" "$PW" "$REPO/tools/lib/qe_gpu_runtime.sh" "$PSEUDO"; do
  [ -e "$f" ] || { echo "없는 파일: $f"; exit 2; }
done
mkdir -p "$HOME/ahj/runs" && mkdir "$BASE" || exit 2

type module >/dev/null 2>&1 || source /etc/profile.d/lmod.sh 2>/dev/null || source /opt/ohpc/admin/lmod/lmod/init/bash 2>/dev/null
module load gnu12/12.2.0 2>/dev/null
source "$REPO/tools/lib/qe_gpu_runtime.sh" && qe_gpu_require "$PW" || exit 2
export OMP_NUM_THREADS=1

FAIL=0
for CASE in K_G4p:1 K_G4k:4; do
  NAME=${CASE%:*}; NK=${CASE#*:}
  mkdir "$BASE/$NAME" && cd "$BASE/$NAME" || exit 2
  sed -E "s#^([[:space:]]*pseudo_dir[[:space:]]*=[[:space:]]*)'[^']*'#\1'$PSEUDO'#" "$SRC" > scf.in
  nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits -l 5 > gpumem.csv 2>/dev/null & SMI=$!
  T0=$(date +%s)
  "$QE_GPU_MPIRUN" --oversubscribe --bind-to none -np 4 "$PW" -nk "$NK" -in scf.in > scf.out 2> scf.err
  RC=$?
  echo "RC=$RC WALL_S=$(( $(date +%s) - T0 ))" > done.txt
  kill $SMI 2>/dev/null; wait $SMI 2>/dev/null; rm -rf tmp
  { echo "== $NAME (-nk $NK)"; cat done.txt
    grep -a -m1 "Program PWSCF" scf.out; grep -a -m1 "GPU acceleration" scf.out
    grep -a "^!" scf.out | tail -1
    sort -t, -k2 -n -r gpumem.csv | head -1 | awk -F, '{print "GPU 메모리 최대(MiB):" $2}'
  } | tee -a "$BASE/result.txt"
  [ $RC = 0 ] || FAIL=1
done
exit $FAIL
