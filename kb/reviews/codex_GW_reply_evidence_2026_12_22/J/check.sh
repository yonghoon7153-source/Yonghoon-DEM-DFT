#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
mkdir -p J
python3 -IB -c 'import platform, numpy, scipy, ase;print(platform.python_version(),numpy.__version__,scipy.__version__,ase.__version__)' > J/env.txt
for t in --selftest check shape geometry; do
 out="J/${t#--}.log"
 if python3 -IB source/tools/space/htcs_designs.py "$t" >"$out" 2>&1; then echo "$t OK"; else tail -10 "$out"; exit 1; fi
done
