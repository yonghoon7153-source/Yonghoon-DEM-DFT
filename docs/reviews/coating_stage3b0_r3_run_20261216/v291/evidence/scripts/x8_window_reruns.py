"""How many other arms' reruns may be between their folder and their first record before an arm's own, permitted rerun is refused at that moment?
(--rerun-check answers at once; the job's guard looks again, test_174.)"""
import h29, tempfile
from pathlib import Path
from h29 import T, drv, ids
J = T._V28_LAUNCH
for n in range(0, 9):
    with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
        out = Path(td) / "out"
        T._v2_write(drv, out, T._v28_cut(drv, T.TAGS, env=drv.env_record()))
        for t in [t for t in T.TAGS if t != "R1"][:n]:
            (out / ids[t] / "attempt_2").mkdir()
        ra = drv.rerun_allowed(drv.load_out(out), ids["R1"], accounting={J: "TIMEOUT"})
        print(n, "other reruns just starting -> R1 may run:", ra.get("allowed"), ra.get("reason") or "")
