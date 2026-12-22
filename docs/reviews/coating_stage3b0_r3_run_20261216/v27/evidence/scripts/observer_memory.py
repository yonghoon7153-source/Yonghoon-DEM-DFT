#!/usr/bin/env python3
"""A MemoryError at every line of the r3 observer during one step (DEVELOPMENT_DATA_ONLY; short unregistered smoke runs, 12c,
s202, 30 PINCH / 20 DWELL / 2 RELEASE / 2 HOLD_FREE steps - not an arm).

    python3 -B docs/reviews/coating_stage3b0_r3_run_20261216/v27/evidence/scripts/observer_memory.py [workers]

Run from a tree root.  Eleven steps (first / middle / last of PINCH, DWELL 1 · 10 · 11 · 20, both of RELEASE and HOLD_FREE); one
run per line event of the tool's own functions from that step's kernel call to the next one's.  Printed: class, next action and
first reasons with the number of positions - the registration's rule is TECH-resource wherever it occurs (L343).  About 1,400
runs: 15 - 30 minutes on 3 cores."""
from __future__ import annotations

import collections
import multiprocessing
import sys

sys.path.insert(0, ".")
import scripts.test_coating_mpm_stage3b0_r3 as T  # noqa: E402

DRV, CM, R2 = T._drv(), T.cm, T.r2
DT = CM.dt_cfl(12)
PHASES = [("PINCH", 30, DT, 0.0, -CM.V_B), ("DWELL", 20, DT, 0.0, 0.0), ("RELEASE", 2, DT, 0.0, CM.V_B), ("HOLD_FREE", 2, DT, 0.0, 0.0)]
STEPS = (("PINCH", 1), ("PINCH", 15), ("PINCH", 30), ("DWELL", 1), ("DWELL", 10), ("DWELL", 11), ("DWELL", 20), ("RELEASE", 1),
         ("RELEASE", 2), ("HOLD_FREE", 1), ("HOLD_FREE", 2))
Y0 = float(R2.build_stage3b_r2_cluster_geometry(seed=202, cells=12)["y_top0"])
ENGINE = CM.load_engine(T.REPO)


def one(job):
    phase, k, n = job
    st = {"on": False, "n": 0, "hit": None}

    def at_line(frame, event, _arg):
        if event == "line" and st["on"] and st["hit"] is None:
            st["n"] += 1
            if st["n"] == n:
                st["hit"] = frame.f_code.co_name
                raise MemoryError("synthetic")
        return at_line

    def calls(frame, _event, _arg):
        ours = frame.f_code.co_filename == DRV.__file__ and frame.f_code.co_name not in ("run_r3_arm", "run_smoke")
        return at_line if ours else None

    def hook(_obs, **kw):
        st["on"] = kw["phase"] == phase and kw["phase_step"] == k
    sys.settrace(calls)
    try:
        rec = DRV.run_smoke(ENGINE, cells=12, seed=202, phases=PHASES, y_blade0=Y0, y_b_end_snap=None, test_hook=hook)
    finally:
        sys.settrace(None)
    if st["hit"] is None:
        return job, None
    res = DRV.classify_attempt(rec, None, None, check_identity=False, run_record_required=False)
    return job, (res["class"], DRV.resolve_arm([res]).get("next_action"), tuple(res["tech_reasons"][:3]))


def main() -> int:
    print(f"tool sha256 {T._sha256(T.Path(DRV.__file__))[:16]}")
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    tally: dict = collections.OrderedDict()
    with multiprocessing.get_context("fork").Pool(n) as pool:
        for job, r in pool.imap(one, [(p, k, i) for p, k in STEPS for i in range(1, 131)], chunksize=5):
            if r is not None:
                tally.setdefault(r, collections.Counter())[f"{job[0]} {job[1]}"] += 1
    for (cls, nxt, why), where in tally.items():
        print(f"{cls} {nxt} {','.join(why)} · {sum(where.values())} positions · " + " · ".join(f"{s}: {c}" for s, c in where.items()))
    print(f"positions {sum(sum(c.values()) for c in tally.values())} · classes {sorted({k[0] for k in tally})}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
