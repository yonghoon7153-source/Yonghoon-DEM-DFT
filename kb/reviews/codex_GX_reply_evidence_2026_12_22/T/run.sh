#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
python3 -IB -c 'import platform, numpy, scipy, ase;print(platform.python_version(),numpy.__version__,scipy.__version__,ase.__version__)' > T/env.txt
for t in --selftest check; do
 out="T/${t#--}.log"
 if python3 -IB source/tools/space/htcs_designs.py "$t" >"$out" 2>&1; then tail -3 "$out"; else tail -10 "$out"; exit 1; fi
done
