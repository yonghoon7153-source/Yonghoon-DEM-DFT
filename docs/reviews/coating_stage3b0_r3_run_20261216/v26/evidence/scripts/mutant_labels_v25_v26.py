#!/usr/bin/env python3
"""Why some v2.5-list mutant counts differ between the v25 and v26 records (DEVELOPMENT_DATA_ONLY, tests only).

(1) For every V / K mutant whose failing labels are complete in both committed records (v25 keeps the first 12, v26 the
    first 16), print the label difference straight from v25/evidence/mutants_v25.jsonl and v26/evidence/mutants_v26.jsonl.
(2) For the mutants cut in a record (V08 · V16), apply the same old / new text (the v26 list) to git-archive copies of
    44bd559f3 (v2.5) and b7f7b40c2 (v2.6), regenerate the block in each copy, run the mutant's tests and keep every
    failing label.

    python3 -B docs/reviews/coating_stage3b0_r3_run_20261216/v26/evidence/scripts/mutant_labels_v25_v26.py \
        <repository work tree> <empty scratch folder outside the repository>

The repository is never written; the copies live in the scratch folder.  Output = text on stdout, no absolute paths.
"""
import json, os, re, runpy, subprocess, sys, time
from collections import Counter
from pathlib import Path

WT, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
if WT in (OUT, *OUT.parents) or (OUT.exists() and any(OUT.iterdir())):
    sys.exit("STOP scratch folder must be empty and outside the repository")
D = WT / "docs/reviews/coating_stage3b0_r3_run_20261216"
M = runpy.run_path(str(D / "v26/mutants_v26.py"))
H = M["H"]
PATHS = ("scripts docs/reviews/coating_stage3b0_c0_diag_20261215 docs/reviews/coating_stage3b0_r2_run_20261213 "
         "docs/reviews/coating_stage3b0_r3_run_20261216 docs/reviews/suyoung_next_registrations_20261125/driver "
         "docs/reviews/suyoung_floor_contact_20261123 docs/reviews/suyoung_u6a_gates_20261123 "
         "docs/reviews/suyoung_u6b_setting2_20261123 docs/data/coating_stage3b0_20261213 "
         "docs/data/coating_stage3b0_c0_diag_20261215 docs/data/coating_stage3b0_r2_20261214 "
         "docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md").split()
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"


def rows(p):
    return {r["id"]: r for r in (json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()) if "id" in r}


A, B = rows(D / "v25/evidence/mutants_v25.jsonl"), rows(D / "v26/evidence/mutants_v26.jsonl")
print("# (1) committed records, labels complete in both (v25 n_fail <= 12 and v26 n_fail <= 16)")
cut = []
for mid in A:
    a, b = A[mid], B[mid]
    if a["n_fail"] > 12 or b["n_fail"] > 16:
        cut.append(mid)
        continue
    ca, cb = Counter(a["failing"]), Counter(b["failing"])
    print(f"{mid}  v25 {a['n_fail']}  v26 {b['n_fail']}  only v25 {json.dumps(sorted((ca - cb).elements()), ensure_ascii=False)}"
          f"  only v26 {json.dumps(sorted((cb - ca).elements()), ensure_ascii=False)}")
print(f"# (2) cut in a record: {' '.join(cut)} - re-run on copies of 44bd559f3 (v2.5) and b7f7b40c2 (v2.6), all labels kept")
for mid in cut:
    _id, old, new, tests, _what = [m for m in M["MUTATIONS"] if m[0] == mid][0]
    got = {}
    for tag, commit in (("v25", "44bd559f3"), ("v26", "b7f7b40c2")):
        dest = OUT / f"{mid}_{tag}"
        dest.mkdir(parents=True)
        arc = subprocess.run(["git", "-C", str(WT), "archive", commit, *PATHS], capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", str(dest)], input=arc, check=True)
        p = dest / "scripts/coating_mpm_stage3b0_r3.py"
        src = p.read_text(encoding="utf-8")
        assert src.count(old) == 1, (mid, tag, src.count(old))
        p.write_text(src.replace(old, new), encoding="utf-8")
        mk = H["_maker"](dest)
        pr = subprocess.run([sys.executable, "-B", "-m", "unittest", *H["_test_ids"](dest, tests)], cwd=str(dest),
                            env=H["_env"](), capture_output=True, text=True, timeout=1800)
        out = (pr.stdout + pr.stderr).replace(str(dest), "<tree>")
        labels = []
        for ln in out.splitlines():
            if ln.startswith(("FAIL:", "ERROR:")):
                m = re.search(r"\.(test_\d+)\w*\) \[(.*)\]\s*$", ln) or re.search(r"\.(test_\d+)\w*\)\s*$", ln)
                labels.append(f"{m.group(1)} [{m.group(2)}]" if (m and m.lastindex == 2) else (m.group(1) if m else ln[:160]))
        ran = " | ".join(ln for ln in out.splitlines() if ln.startswith(("Ran ", "OK", "FAILED")))
        got[tag] = Counter(labels)
        print(f"{mid} {tag} ({commit}): maker rc {mk} · tests rc {pr.returncode} · n_fail {len(labels)} · {ran}")
    print(f"{mid}  only v25 {json.dumps(sorted((got['v25'] - got['v26']).elements()), ensure_ascii=False)}")
    print(f"{mid}  only v26 {json.dumps(sorted((got['v26'] - got['v25']).elements()), ensure_ascii=False)}")
