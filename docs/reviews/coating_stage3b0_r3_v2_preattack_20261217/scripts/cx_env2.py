"""PA note: a TECH-arm rerun made in another software environment that FAILs (per-arm L) - the minority FAIL stands."""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import T, d, emit
OLD, NEW = T._V2_OLD_ENV, T._V2_NEW_ENV
def la_fail(c):
    T.set_ledger_positive(c, blade=1.0e-10)   # far above the L-A (a) limit -> per-arm L FAIL
suite = {t: [T._v2_att(d, t, 1, env=OLD)] for t in T.TAGS}
suite["R1"] = [T._v2_nan_load(d, "R1", 1, env=OLD),
               T._v2_att(d, "R1", 2, env=NEW, core_mut=la_fail, rows=[T.row("PINCH", 7, 7, 1.0e-10)])]
with tempfile.TemporaryDirectory() as td:
    root = Path(td); T._v2_write(d, root, suite)
    summ = d.make_summary(root, wall_s=0)
    aid = d.spec_by_tag()["R1"]["arm_id"]
    emit("E5_tech_arm_rerun_other_env_fail_stands", verdict=summ["verdict"], reasons=summ.get("reasons"),
         r1=(summ.get("arms") or {}).get(aid))
