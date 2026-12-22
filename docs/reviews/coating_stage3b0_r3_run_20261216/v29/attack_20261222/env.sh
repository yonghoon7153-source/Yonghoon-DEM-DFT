# Set A29 to an empty working copy of this folder and PY to a Python 3.10 with NumPy 1.26.4; $A29/tree = the reviewed tree
# (commit 0c1e11ec4), $A29/tree28 = the tree before it (bcd069816).  Never a real sbatch, never the gate seed.
export USER=tester OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 S3R3_SKIP_HEAVY=1 PYTHONDONTWRITEBYTECODE=1
unset SLURM_JOB_ID
: "${A29:?set A29}" "${PY:?set PY}"
