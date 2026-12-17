"""PA-P1-01 suite-level: a return-site record whose returned value is a finite number (impossible after the frozen
sanitizer), repeated on attempts 1 and 2 of a C-ladder arm -> suite verdict.  Synthetic receipts only."""
import sys, tempfile, contextlib, io
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import T, d, emit
for tag, path in (("R3", "P_bar_W"), ("R8", "n_attached")):
    suite = {t: [T._v2_att(d, t, 1)] for t in T.TAGS}
    suite[tag] = [T._v2_att(d, tag, i, extra_records=[T.nf(path)]) for i in (1, 2)]
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        T._v2_write(d, root, suite)
        inp = d.load_out(root)
        summ = d.make_summary(root, wall_s=0)
        aid = d.spec_by_tag()[tag]["arm_id"]
        with contextlib.redirect_stdout(io.StringIO()):
            vrc = d.main(["--verify-out", "--out", str(root)])
        rec1 = inp[aid][0]["receipt"]
        emit("C10s_suite_return_record_vs_finite_value", tag=tag, path=path, value_in_receipt=rec1["core_result_raw"].get(path),
             verdict=summ["verdict"], reasons=summ.get("reasons"), gates=summ.get("gates"),
             arm=(summ.get("arms") or {}).get(aid), verify_rc=vrc, expected="3B0_R3_TECH_HOLD")
