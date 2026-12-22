#!/usr/bin/env python3
"""What v2.7 must not change (DEVELOPMENT_DATA_ONLY; no registered run): the evaluation of nine honest synthetic sets, and the
result of three short unregistered smoke runs.  Prints hashes; run it from the root of the v2.6 tree and of the v2.7 tree
(both with the v2.7 test file, whose helpers are used) and compare the two outputs.

    python3 -B docs/reviews/coating_stage3b0_r3_run_20261216/v27/evidence/scripts/honest_sets.py

Masked: 64-digit hashes (tool pin, record hashes) in the evaluation; clock fields in the smoke runs."""
from __future__ import annotations

import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, ".")
import scripts.test_coating_mpm_stage3b0_r3 as T  # noqa: E402

DRV = T._drv()
VALS = T.s202_values()


def suite(over: dict | None = None) -> dict:
    s = {t: [T._v2_att(DRV, t, 1, vals=VALS)] for t in T.TAGS}
    s.update(over or {})
    return s


def digest(obj) -> str:
    txt = json.dumps(obj, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(re.sub(r"\b[0-9a-f]{64}\b", "<sha>", txt).encode("utf-8")).hexdigest()[:16]


def main() -> int:
    limit = T._v2_att(DRV, "R9", 1, vals=VALS, cause="TIME_LIMIT",
                      core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))
    changed = T._v26_first_runs(DRV, VALS, T._V2_OLD_ENV)
    for t in T.TAGS:
        changed[t].append(T._v24_new(DRV, t, vals=VALS))
    sets = {
        "clean": suite(),
        "R1 zero load": suite({"R1": [T._v2_att(DRV, "R1", 1, vals={**VALS, "R1": {**VALS["R1"], "P_dwell": 0.0}})]}),
        "R7 non-finite twice": suite({"R7": [T._v2_nan_load(DRV, "R7", i, vals=VALS) for i in (1, 2)]}),
        "R7 non-finite once": suite({"R7": [T._v2_nan_load(DRV, "R7", 1, vals=VALS)]}),
        "R7 non-finite, then clean": suite({"R7": [T._v2_nan_load(DRV, "R7", 1, vals=VALS), T._v2_att(DRV, "R7", 2, vals=VALS)]}),
        "R7 kernel exception twice": suite({"R7": [T._v26_exc_att(DRV, T._v23_kernel_ex(), i, calls=T._R7_R5) for i in (1, 2)]}),
        "R7 signal once": suite({"R7": [T._v26_exc_att(DRV, T._v23_signal_ex(DRV), 1, calls=0)]}),
        "R9 wall limit, then clean": suite({"R9": [limit, T._v2_att(DRV, "R9", 2, vals=VALS)]}),
        "nine-arm environment change": changed,
    }
    for name, s in sets.items():
        with tempfile.TemporaryDirectory() as td:
            T._v2_write(DRV, Path(td), s)
            ev = DRV.evaluate_r3(DRV.load_out(Path(td)))
        print(f"evaluation · {name} · {ev['verdict']} · {digest(ev)}")
    cm, r2 = T.cm, T.r2
    engine = cm.load_engine(T.REPO)
    for cells, seed in ((12, 202), (12, 101), (18, 202)):   # never the gate seed 404 (corrected 12-22, CA27-13)
        assert seed in (101, 202), "control seeds only"
        dt = cm.dt_cfl(cells)
        phases = [("PINCH", 60, dt, 0.0, -cm.V_B), ("DWELL", 40, dt, 0.0, 0.0), ("RELEASE", 20, dt, 0.0, cm.V_B),
                  ("HOLD_FREE", 20, dt, 0.0, 0.0)]
        gm = r2.build_stage3b_r2_cluster_geometry(seed=seed, cells=cells)
        rec = DRV.run_smoke(engine, cells=cells, seed=seed, phases=phases, y_blade0=float(gm["y_top0"]), y_b_end_snap=None)
        core = {k: v for k, v in rec["core_result_raw"].items() if k not in ("elapsed_s", "ms_per_step")}
        print(f"smoke {cells}c s{seed} · {rec['status']} · P_dwell {core['P_dwell'].hex()} · core result {digest(core)} · "
              f"observer {digest(rec['observer'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
