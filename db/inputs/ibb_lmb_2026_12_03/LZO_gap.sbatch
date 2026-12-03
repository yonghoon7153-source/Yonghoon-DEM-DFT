#!/bin/bash
#SBATCH -J LZO_gap
#SBATCH -p rtx3090
#SBATCH --qos=rtx3090-5
#SBATCH -N 1
#SBATCH --gres=gpu:rtx3090:1
#SBATCH -n 1
#SBATCH --cpus-per-task=8
#SBATCH --time=04:00:00
#SBATCH -o %x_%j.log
# Li2ZrO3 구조 이완(vc-relax) -> scf -> nscf(fixed) -> 띠틈 (QE 7.4.1 GPU, 원자 12개)
# 원 계산(hyeokju_lzo_s2a_2026_11_16 main) 입력을 읽어 pseudo_dir 한 줄만 바꿔 재현한다. 원 띠틈 3.9345 eV.
# 이 파일 하나로 돈다. 쓰는 곳은 $HOME/ahj/runs/LZO_gap_<JOBID>/ 와 로그 파일뿐이고, ~/work 와 ~/apps 는 읽기만 한다.

REPO=$HOME/work/Yonghoon-DEM-DFT
SRC=$REPO/db/raw/hyeokju_lzo_s2a_2026_11_16/kgy_results_1117/main/Li2ZrO3_mp-aaaaagdw
PSEUDO=$HOME/work/pseudo
PW=$HOME/apps/qe-7.4.1-gpu/bin/pw.x
RUN=$HOME/ahj/runs/LZO_gap_${SLURM_JOB_ID:?sbatch 로 제출해야 합니다}

# 0) 필요한 파일 확인
for f in "$SRC/01_vcrelax.in" "$SRC/02_scf.in" "$SRC/03_nscf_gap.in" "$PW" "$REPO/tools/lib/qe_gpu_runtime.sh" \
         "$PSEUDO/Li.pbe-sl-kjpaw_psl.1.0.0.UPF" "$PSEUDO/O.pbe-n-kjpaw_psl.0.1.UPF" "$PSEUDO/Zr_pbe_v1.uspp.F.UPF"; do
  [ -e "$f" ] || { echo "없는 파일: $f"; exit 2; }
done

# 1) 계산 폴더와 입력
mkdir -p "$HOME/ahj/runs" && mkdir "$RUN" && cd "$RUN" || exit 2
for f in 01_vcrelax 02_scf 03_nscf_gap; do
  sed -E "s#^([[:space:]]*pseudo_dir[[:space:]]*=[[:space:]]*)'[^']*'#\1'$PSEUDO'#" "$SRC/$f.in" > "$f.in"
done
cp 02_scf.in 02_scf.in.ref
md5sum "$PSEUDO/Li.pbe-sl-kjpaw_psl.1.0.0.UPF" "$PSEUDO/O.pbe-n-kjpaw_psl.0.1.UPF" "$PSEUDO/Zr_pbe_v1.uspp.F.UPF" > pseudo_md5.txt

cat > carry.py <<'PY'
# 01_vcrelax.out 의 이완 구조를 02/03 입력에 옮기고, 원 계산 구조와 부피를 비교한다
out = open('01_vcrelax.out', errors='replace').read()
lines = out.split('Begin final coordinates')[1].split('End final coordinates')[0].splitlines()
def block(text_lines, name, n):
    i = next(k for k, l in enumerate(text_lines) if l.startswith(name))
    assert 'angstrom' in text_lines[i], text_lines[i]
    return text_lines[i + 1:i + 1 + n]
cell = block(lines, 'CELL_PARAMETERS', 3)
pos = block(lines, 'ATOMIC_POSITIONS', 12)
def volume(rows):
    a, b, c = [[float(x) for x in r.split()[:3]] for r in rows]
    return abs(a[0]*(b[1]*c[2]-b[2]*c[1]) - a[1]*(b[0]*c[2]-b[2]*c[0]) + a[2]*(b[0]*c[1]-b[1]*c[0]))
ref = block(open('02_scf.in.ref').read().splitlines(), 'CELL_PARAMETERS', 3)
print('volume_A3 new=%.3f ref=%.3f diff_percent=%.3f' % (volume(cell), volume(ref), 100*(volume(cell)/volume(ref)-1)))
for f in ('02_scf.in', '03_nscf_gap.in'):
    t = open(f).read()
    new = (t.split('CELL_PARAMETERS')[0] + 'CELL_PARAMETERS angstrom\n' + '\n'.join(cell)
           + '\n\nATOMIC_POSITIONS angstrom\n' + '\n'.join(pos) + '\n\nK_POINTS' + t.split('K_POINTS')[1])
    open(f, 'w').write(new)
PY

# 2) QE GPU 실행 환경 (MPI 는 바이너리 링크에서 읽는다)
type module >/dev/null 2>&1 || source /etc/profile.d/lmod.sh 2>/dev/null || source /opt/ohpc/admin/lmod/lmod/init/bash 2>/dev/null
module load gnu12/12.2.0 2>/dev/null
source "$REPO/tools/lib/qe_gpu_runtime.sh" && qe_gpu_require "$PW" || exit 2
export OMP_NUM_THREADS=1
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits -l 5 > gpumem.csv 2>/dev/null & SMI=$!

# 3) 계산
T0=$(date +%s)
run() { echo "$(date '+%F %T') start $1"; "$QE_GPU_MPIRUN" --oversubscribe --bind-to none -np 1 "$PW" -nk 1 -in "$1.in" > "$1.out" 2> "$1.err" && grep -aq "JOB DONE" "$1.out"; }
run 01_vcrelax && python3 carry.py > volume.txt && run 02_scf && run 03_nscf_gap
RC=$?
kill $SMI 2>/dev/null; wait $SMI 2>/dev/null

# 4) 요약
echo "RC=$RC WALL_S=$(( $(date +%s) - T0 ))" > done.txt
{ cat done.txt volume.txt 2>/dev/null
  grep -a -m1 "Program PWSCF" 01_vcrelax.out
  grep -a -m1 "GPU acceleration" 01_vcrelax.out
  grep -a "highest occupied, lowest unoccupied" 03_nscf_gap.out 2>/dev/null | tail -1 | awk '{v=$(NF-1); c=$NF; printf "VBM=%s CBM=%s gap_eV=%.4f (원 계산 3.9345)\n", v, c, c-v}'
} > result.txt
cat result.txt
[ $RC = 0 ] && rm -rf tmp
exit $RC
