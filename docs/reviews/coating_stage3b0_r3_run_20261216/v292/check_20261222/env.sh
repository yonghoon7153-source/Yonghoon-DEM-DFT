# Set A29 to a working copy of v29/attack_20261222 (its s/ holds h29.py) with the reviewed tree beside it as $A29/tree291b
# (commit 5ae7baa69, tool and runner 0e14e2afa; $A29/tree29 = v2.9, 0c1e11ec4), C291 to an empty scratch folder for the runs, and
# PY to a Python 3.10 with NumPy 1.26.4.  RUNNER_COPY=<another r3_run.sh> runs the same scripts on that runner.
# Never a real sbatch, never the gate seed.
export USER=tester OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 S3R3_SKIP_HEAVY=1 PYTHONDONTWRITEBYTECODE=1
unset SLURM_JOB_ID
: "${A29:?set A29}" "${PY:?set PY}" "${C291:?set C291}"
export A29_TREE="${A29_TREE:-$A29/tree291b}"
