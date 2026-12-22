import h29, json
from pathlib import Path
drv = h29.drv
root = h29.TREE
n = bad = 0
def scan(p):
    global n, bad
    raw = p.read_bytes()
    try:
        plain = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        print("  not plain JSON:", p.relative_to(root), type(exc).__name__); return
    n += 1
    try:
        strict = drv._loads_json_strict(raw)
        if repr(strict) != repr(plain):
            print("  DIFFERENT VALUES", p.relative_to(root)); bad += 1
    except Exception as exc:
        print("  REFUSED", p.relative_to(root), type(exc).__name__, exc); bad += 1
for d in ("docs/data/coating_stage3b0_20261213", "docs/data/coating_stage3b0_c0_diag_20261215", "docs/data/coating_stage3b0_r2_20261214",
          "docs/reviews/coating_stage3b0_c0_diag_20261215", "docs/reviews/coating_stage3b0_r2_run_20261213"):
    for p in sorted((root / d).rglob("*.json")):
        if p.name == "verdict_results.json":
            continue
        scan(p)
print("records read by the new reader:", n, "refused or different:", bad)
for tag, (rel, sha) in drv.REPLAY_REFS.items():
    print("replay reference", tag, "ok", type(drv._load_json_strict(root / rel)).__name__)
print("geometry record", type(drv._load_json_strict(root / drv.GEOM_S404_REL)).__name__)
# what the tool itself writes: start record, ending, receipt, note, summary, probe
import tempfile
with tempfile.TemporaryDirectory() as td:
    out = Path(td) / "out"
    h29.T._v2_write(drv, out, h29.T._v28_done(drv, h29.T.TAGS))
    drv.make_summary(out, wall_s=10**7)
    st = drv.prelaunch_rule(h29.T._probe_rec(36, drv.C0_PROBE_MS[36]), h29.T._probe_rec(48, drv.C0_PROBE_MS[48]), workers=9, slurm_mem_gb=32, steps=200)
    (out / "r3_probe.json").write_bytes(drv._json_bytes(st))
    k = 0
    for p in sorted(out.rglob("*.json")):
        drv._load_json_strict(p); k += 1
    print("records written by this tool, all read:", k)
