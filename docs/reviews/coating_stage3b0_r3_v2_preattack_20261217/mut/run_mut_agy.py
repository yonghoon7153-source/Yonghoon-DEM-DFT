"""agy v1 custom mutations N01-N05 (+ N07 with the v2 runner anchor) re-run on v2: targeted v1 tests + the 18 v2 tests."""
import ast, json, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_mut as R

muts = json.load(open(R.HERE / "agy_custom_muts.json", encoding="utf-8"))
muts = [m for m in muts if m["id"] in ("N01", "N02", "N03", "N04", "N05")]
muts.append({"id": "N07v2", "file": "docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh",
             "old": '    verify_code_pins || { echo "STOP code pins"; return 2; }\n    slurm_checks 1 1 || { echo "STOP slurm checks (rerun = one cpu, one worker)"; return 2; }',
             "new": '    true || { echo "STOP code pins"; return 2; }\n    slurm_checks 1 1 || { echo "STOP slurm checks (rerun = one cpu, one worker)"; return 2; }',
             "tests": ["test_41_block_sync_md5_and_pins", "test_47_rerun_single_arm_guarded_by_evaluator"]})
tree = ast.parse((R.TREE / "scripts/test_coating_mpm_stage3b0_r3.py").read_text(encoding="utf-8"))
where = {fn.name: cls.name for cls in tree.body if isinstance(cls, ast.ClassDef) for fn in cls.body if isinstance(fn, ast.FunctionDef)}
only = sys.argv[1].split(",") if len(sys.argv) > 1 else None
for m in muts:
    if only and m["id"] not in only:
        continue
    f = R.TREE / m["file"]
    orig = f.read_bytes()
    kit_orig = {k: (R.TREE / k).read_bytes() for k in R.KIT}
    drv_orig = (R.TREE / R.DRV).read_bytes()
    txt = orig.decode("utf-8")
    n = txt.count(m["old"])
    if n != 1:
        print(json.dumps({"id": m["id"], "applied": False, "occurrences": n}), flush=True); continue
    targeted = [f"{where[t]}.{t}" for t in m["tests"] if t in where]
    missing = [t for t in m["tests"] if t not in where]
    t0 = time.time()
    try:
        f.write_text(txt.replace(m["old"], m["new"], 1), encoding="utf-8")
        mk = subprocess.run([sys.executable, R.MK], cwd=str(R.TREE), env=R.env(), capture_output=True, text=True, timeout=120).returncode
        saved = R.V2_TESTS
        R.V2_TESTS = targeted + saved
        try:
            rc, failed, msgs = R.run_tests()
        finally:
            R.V2_TESTS = saved
    finally:
        f.write_bytes(orig)
        (R.TREE / R.DRV).write_bytes(drv_orig)
        for k, b in kit_orig.items():
            (R.TREE / k).write_bytes(b)
    print(json.dumps({"id": m["id"], "applied": True, "maker_rc": mk, "tests_rc": rc, "result": "KILLED" if rc != 0 else "SURVIVED",
                      "failed": failed, "missing_test_names": missing, "msgs": msgs[:3], "secs": round(time.time() - t0, 1)}), flush=True)
