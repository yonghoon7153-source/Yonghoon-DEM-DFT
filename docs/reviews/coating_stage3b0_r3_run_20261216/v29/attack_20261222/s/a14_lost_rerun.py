"""What an arm becomes when the number of the job that ran it is never recorded: attempt 1 of the launch, attempt 1 of a late first run, attempt 2;
and whether a fixed tool (a new pin) opens it again."""
import h29, tempfile
from pathlib import Path
from h29 import T, drv, ids
cur = drv.env_record(); J = T._V28_LAUNCH
def read(suite, tag, known, lost, state):
    with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
        out = Path(td) / "out"; T._v2_write(drv, out, suite); inp = drv.load_out(out)
        res = []
        for acc in ({**known, lost: state}, known):
            fin = drv.resolve_suite(inp, accounting=acc)["per_arm"][ids[tag]]; ra = drv.rerun_allowed(inp, ids[tag], accounting=acc); rn = drv.rerun_allowed(inp, ids[tag], accounting=acc, pin="f" * 64)
            res.append(f"{fin['class']} {fin.get('next_action')} | next run {ra['allowed']} | in a fixed tool {rn['allowed']} {rn.get('reason') or ''}")
        return res
rest = lambda t: T._v28_done(drv, [x for x in T.TAGS if x != t], vals=T.s202_values())
for st in ("NODE_FAIL", "TIMEOUT", "CANCELLED", "OUT_OF_MEMORY"):
    a = read(T._v28_cut(drv, T.TAGS, env=cur, job="700001"), "R1", {}, "700001", st)
    b = read({**rest("R4"), "R4": [{"attempt": 1, "receipt": None, "run_record": T.run_record(drv, "R4", env=cur, cause="STARTED", job_id="700001", earlier_job_states={J: "COMPLETED"})}]}, "R4", {J: "COMPLETED"}, "700001", st)
    c = read({**rest("R1"), "R1": [*T._v28_cut(drv, ["R1"], env=cur)["R1"], {"attempt": 2, "receipt": None, "run_record": T.run_record(drv, "R1", attempt=2, env=cur, cause="STARTED", job_id="700001", earlier_job_states={J: "TIMEOUT"})}]}, "R1", {J: "TIMEOUT"}, "700001", st)
    for label, r in (("launch, attempt 1", a), ("late first run  ", b), ("rerun, attempt 2 ", c)):
        print(f"{st:13s} {label}: number recorded -> {r[0]}\n{'':32s} number lost     -> {r[1]}")
