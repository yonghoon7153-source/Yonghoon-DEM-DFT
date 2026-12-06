#!/bin/bash
#SBATCH -J k1_g0_vram
#SBATCH -p rtx3090
#SBATCH --qos=rtx3090-5
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 4
#SBATCH --gres=gpu:rtx3090:1
#SBATCH -t 01:00:00
#SBATCH -o %x_%j.out
# K1 (D-2026-12-01 · 개정 5) 시작 조건 ③ G0 selftest (ibb 에서 다시 · 도구 커밋 · 판 기록) + VRAM 드라이런 (416 · 1,404 원자 ·
#   default · turbo · 각 10 스텝). α (K1 결과) 를 내지 않는다. 판정 규칙 = tools/space/k1_vram_dryrun.py 머리 (결과 전).
# 쓰는 곳: ~/work/ibb_jobs/k1_g0_vram_<잡> 만 · 코드 = ~/work/k1_wt (tools · db 만 꺼낸 worktree · 커밋 고정).
# G0 가 다 통과하지 않으면 VRAM 을 돌리지 않는다 (멈춘다).
# 개정 6 (12-06 · 기계 kgy): Slurm 없이 bash 로 돈다 — K1_JOBDIR=<폴더> K1_MACHINE=kgy (판정 줄의 기계 이름 · env_record) ·
#   #SBATCH 줄은 bash 에서 주석이다. 공유 GPU 의 카드 표본은 다른 사람 몫을 포함한다 (gpu_at_start.txt 에 시작 때 표).
set -u
W=${K1_WT:-$HOME/work/k1_wt}; PY=${PY:-$HOME/apps/miniforge3/envs/uma/bin/python}
D=${K1_JOBDIR:-$HOME/work/ibb_jobs/k1_g0_vram_${SLURM_JOB_ID:-test}}; mkdir -p "$D" && cd "$D" || exit 1
export K1_MACHINE=${K1_MACHINE:-ibb}
export HF_HUB_OFFLINE=1 OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-4} PYTHONWARNINGS=ignore
echo "[$(date '+%F %T')] $K1_MACHINE · $(hostname) · $(nvidia-smi --query-gpu=name,driver_version,memory.used --format=csv,noheader 2>/dev/null | head -1) (시작 때 카드 사용)" | tee head.txt
nvidia-smi > gpu_at_start.txt 2>&1
( while :; do nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits >> gpumem.csv 2>/dev/null; sleep 2; done ) & SMI=$!   # 한 번씩 불러 바로 쓴다 (12-07: '-l 2' 는 버퍼에 남은 채 끊겨 0 바이트)
trap 'kill $SMI 2>/dev/null' EXIT
{ echo "commit $(git -C "$W" rev-parse HEAD 2>/dev/null || echo 없음)"
  ( cd "$W" && sha256sum tools/space/k1_alpha.py tools/modelc_v3/disorder_ensemble_diffusion.py tools/space/k1_vram_dryrun.py db/structures/comp1_V0_k444.xyz )
  "$PY" -c "import sys,torch,ase,numpy,importlib.metadata as m; print('python', sys.version.split()[0], '· torch', torch.__version__, '· fairchem-core', m.version('fairchem-core'), '· ase', ase.__version__, '· numpy', numpy.__version__)"
} > g0_env.txt 2>&1
"$PY" - <<'PY' > env_record.json 2>> g0_env.txt   # 시작 조건 ② (개정 5 · 6) — ibb Phase 6 env_record 와 같은 꼴 · 기계 이름은 K1_MACHINE
import json, hashlib, subprocess, sys, os, importlib.metadata as md
H = os.path.expanduser
def sha(p):
    try: return hashlib.sha256(open(H(p), 'rb').read()).hexdigest()
    except OSError: return None
lst = subprocess.run([sys.executable, '-m', 'pip', 'list', '--format=freeze'], capture_output=True, text=True).stdout
smi = subprocess.run(['nvidia-smi', '--query-gpu=name,driver_version', '--format=csv,noheader'], capture_output=True, text=True).stdout.strip()
v = {d: (md.version(d) if d in {x.metadata['Name'].lower() for x in md.distributions()} else None) for d in ('torch', 'fairchem-core', 'ase', 'numpy')}
pw = {p: sha(p) for p in ('~/apps/qe-7.4.1-gpu/bin/pw.x', '~/qe-7.4.1/bin/pw.x', '~/apps/qe-gpu/bin/pw.x') if os.path.exists(H(p))}
print(json.dumps({"machine": os.environ.get('K1_MACHINE'), "gpu_driver": smi, "pw_x_found_sha256": pw,
                  "uma_pip_list_sha256": hashlib.sha256(lst.encode()).hexdigest(), "versions": v, "python": sys.version.split()[0]}, ensure_ascii=False))
PY
echo "== G0 k1_alpha"; "$PY" "$W/tools/space/k1_alpha.py" --selftest > g0_k1_alpha.log 2>&1; tail -1 g0_k1_alpha.log
echo "== G0 드라이버"; "$PY" "$W/tools/modelc_v3/disorder_ensemble_diffusion.py" --selftest > g0_driver.log 2>&1; tail -1 g0_driver.log
GA=$(tail -1 g0_k1_alpha.log | xargs); GD=$(tail -1 g0_driver.log | xargs)
if [ "$GA" = "selftest: 221/221" ] && [ "$GD" = "selftest 48/48 통과" ]; then G0=pass; else G0=fail; fi
echo "G0 $G0 · k1_alpha '$GA' · 드라이버 '$GD'" | tee g0.txt
if [ "$G0" = pass ]; then
  for n in 2 3; do for mode in default turbo; do
    echo "== VRAM n=$n $mode"
    "$PY" "$W/tools/space/k1_vram_dryrun.py" run --n $n --mode $mode --steps 10 --out "$D" --device "${DEVICE:-cuda}" > "vram_${n}_${mode}.log" 2>&1
    echo "rc=$?" >> "vram_${n}_${mode}.log"; grep -a "^VRAM" "vram_${n}_${mode}.log" | tail -1
  done; done
fi
kill $SMI 2>/dev/null; sleep 1
"$PY" "$W/tools/space/k1_vram_dryrun.py" judge --dir "$D" --gpumem gpumem.csv --machine "$K1_MACHINE" | tee judge.txt
echo "RC=0 G0=$G0 WALL_S=$SECONDS" > done.txt; cat done.txt
