"""C1: histories at a pin boundary, real records on disk through the tool's writer, every stage (permission before / evaluation after)."""
from common import *
A, B = T._V2_OLD_ENV, T._V2_NEW_ENV
others = {t: T._v2_att(drv, t, 1, vals=VALS, env=A) for t in TAGS if t != "R1"}
def old(atts):
    for a in atts:
        if a["receipt"] is not None:
            T._make_old_pin(drv, a["receipt"], a["run_record"])
    return atts
def tt(i, env=A):
    a = T._v2_att(drv, "R1", i, vals=VALS, env=env); a["receipt"]["physics_result"] = True; return a
def fail(i, env=A): return T._v24_fail(drv, "R1", i, vals=VALS, env=env)
def ok(i, env=A): return T._v2_att(drv, "R1", i, vals=VALS, env=env)
def nan(i, env=A): return T._v2_nan_load(drv, "R1", i, vals=VALS, env=env)
cases = (
    ("[TT, FAIL] in the old pin, then OK in the new pin", old([tt(1), fail(2)])),
    ("[TT, OK] in the old pin, then OK in the new pin", old([tt(1), ok(2)])),
    ("[TT, TT] in the old pin, then OK in the new pin", old([tt(1), tt(2)])),
    ("[TT, NaN] in the old pin, then OK in the new pin", old([tt(1), nan(2)])),
    ("[NaN, FAIL] in the old pin (same env: the FAIL stands)", old([nan(1), fail(2)])),
    ("[OK, FAIL] in the old pin", old([ok(1), fail(2)])),
    ("[FAIL] in the old pin", old([fail(1)])),
)
for label, hist in cases:
    with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
      with mock.patch.object(drv, "env_record", lambda: dict(A)):
        out = Path(td) / "out"
        # was the second run allowed at all?  (asked in the old pin, first run only)
        T._v2_write(drv, out, {**{t: [a] for t, a in others.items()}, "R1": hist[:1]})
        oldpin = (hist[0]["receipt"] or hist[0]["run_record"])["input_pin"]
        pre2 = drv.rerun_allowed(drv.load_out(out), AID["R1"], pin=oldpin)
        if len(hist) > 1:
            T._v2_write(drv, out, {"R1": hist[1:]})
        pre3 = drv.rerun_allowed(drv.load_out(out), AID["R1"])
        T._v2_write(drv, out, {"R1": [ok(len(hist) + 1)]})
      if True:
        v, cls = verdict(out)
        fin = drv.resolve_suite(drv.load_out(out))["per_arm"][AID["R1"]]
        vr = None
        drv.make_summary(out, wall_s=0); vr = cli("--verify-out", "--out", str(out))[0]
        b = drv.make_bundle(out_dir=out, run_dir=Path(td), dest=Path(td) / "b.tgz", partial=False, extra_paths=[], deny_tokens=[])[0]
        print(f"{VNAME} {label}\n     second run allowed in the old pin: {pre2['allowed']} {pre2.get('reason') or ''} | new pin allowed: {pre3['allowed']} {pre3.get('reason') or ''} | after: {cls['R1']} {(fin.get('tech_reasons') or [])[:1]} {v} verify {vr} formal bundle {b}")
