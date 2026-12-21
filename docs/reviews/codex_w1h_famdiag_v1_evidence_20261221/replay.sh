# Run from repository root with CPython 3.13.18 and NumPy 2.5.3.
set -euo pipefail
D=docs/reviews/suyoung_3d_w1h_fam_diag_20261221
P=docs/reviews/suyoung_3d_w1h_fam_diag_preattack_20261221
E=docs/reviews/codex_w1h_famdiag_v1_evidence_20261221
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH=.
{
    python3 -B -c 'import numpy,sys;print(sys.version.split()[0],numpy.__version__)'
    for i in "$P"/cx/cx0[1-5]*.py; do
        n=$(basename "$i" .py)
        python3 -B "$i" | cmp - "$P/out/$n.txt"
        echo "SAME $n"
        sha256sum "$P/out/$n.txt"
    done
    python3 -B "$P/cx/cx06_hygiene.py" . "$D/preregistration_draft_v1.md" "$D/v1_changes.md"
    sha256sum "$D"/{code_survey,preregistration_draft,preregistration_draft_v1,v1_changes}.md scripts/suyoung_3d_{am_benchmark,stage4_dev,wave1g,wave1h}.py scripts/additives.py
} | cmp - "$E/baseline.txt"
echo "baseline equal"
for n in sources band timing cross; do
    python3 -B "$E/$n.py" | cmp - "$E/$n.txt"
    sha256sum "$E/$n.txt"
done
