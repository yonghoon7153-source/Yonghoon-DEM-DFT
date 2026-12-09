#!/usr/bin/env python3
"""Print the measured values behind the layer-B tests of scripts/test_suyoung_3d_bc_fix.py (report only).

DEVELOPMENT_DATA_ONLY · 개발 자료 · 판정 아님.  Reads (or makes) the cached small CPU runs of one mode through the
test module's own helpers (same run configs, same cache keys), then prints: floor run 6c (lowest material point vs
the nominal floor), z-shift pair 8c (absolute lid / mean AM centre change) and the lid spike-crossing table.

    BCFIX_MODE=legacy|fixed BCFIX_RUN_DIR=DIR TI_CPU_MAX_NUM_THREADS=1 VENV_PY bcfix_measure.py
"""
from __future__ import annotations

import hashlib
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "scripts"))

import test_suyoung_3d_bc_fix as T  # noqa: E402


def main():
    mode = T.MODE
    print(f"BCFIX measure mode={mode} producer_sha256="
          f"{hashlib.sha256((REPO / 'scripts/suyoung_3d_am_benchmark.py').read_bytes()).hexdigest()}")
    rec, npz = T.ensure_run("f6")
    print(f"f6  6c: reached={rec['reached_target']} steps={rec['steps_load']}/{rec['steps_hold']}/{rec['steps_unload']} "
          f"phi_at_target={rec['phi_at_target']} p_top/p_bot_at_target={rec['p_top_at_target_gpa']}/{rec['p_bot_at_target_gpa']} "
          f"min z vs nominal floor={T.min_z_rel_floor_dx(npz):+.4f} dx (bound for a floor fixed at z_base: -0.5) "
          f"floor_plane_k={rec.get('floor_plane_k')} lid_bc={rec.get('lid_bc')}")
    rec0, _ = T.ensure_run("s8_0")
    other = "s8_1" if mode == "fixed" else "s8_h"
    rec1, _ = T.ensure_run(other)
    l0, a0 = T.absolute_heights_dx(rec0)
    l1, a1 = T.absolute_heights_dx(rec1)
    s = rec1["grid_origin_shift_dx"][2]
    print(f"s8  8c: sz 0 vs sz {s}: lid {l0:.4f} -> {l1:.4f} ({l1 - l0:+.4f} dx) · mean AM centre {a0:.4f} -> {a1:.4f} "
          f"({a1 - a0:+.4f} dx) · reached {rec0['reached_target']}/{rec1['reached_target']} "
          f"steps_load {rec0['steps_load']}/{rec1['steps_load']} phi_at_target {rec0['phi_at_target']}/{rec1['phi_at_target']}")
    for J in (0.004, 0.008, 0.012, 0.020):
        T.JUMP_GPA = J
        lk = T.lid_spike_lock(rec0)
        print(f"s8_0 lid: jumps >= {J * 1000:.0f} MPa: n={lk['n_jumps']} by quarter after crossing {lk['quarters']} "
              f"tail={lk['tail']:.3e} locked={lk['locked']} (rows {lk['n_rows']})")
        # post hoc (added after the fixed-mode result, report only, not a test): the most crowded quarter, any phase
        q = lk["quarters"]
        if lk["n_jumps"]:
            qi = max(range(4), key=lambda i: q[i])
            t_any = min(1.0, 4.0 * T.binom_tail(q[qi], lk["n_jumps"]))
            print(f"      post hoc any-quarter: most crowded quarter Q{qi + 1} {q[qi]}/{lk['n_jumps']} · "
                  f"4 x binomial tail = {t_any:.3e}")
    T.JUMP_GPA = 0.012
    # post hoc: mean / max p_top rise per quarter over every load row (no threshold)
    nx = int(rec0["grid"][0])
    lx = float(rec0["box_um"][0])
    rows = [r for r in rec0["trace"] if r["phase"] == "load"]
    z = np.array([(float(rec0["z_floor_box"]) + float(r["z_lid_um"]) / lx) * nx for r in rows])
    dp = np.diff(np.array([float(r["p_top_gpa"]) for r in rows]))
    qa = np.minimum((np.ceil(z[1:]) - z[1:]) * 4.0, 3.999999).astype(int)
    parts = []
    for i in range(4):
        sel = dp[qa == i]
        parts.append(f"Q{i + 1} n {sel.size} mean {1000 * sel.mean():+.2f} max {1000 * sel.max():+.2f}" if sel.size else f"Q{i + 1} n 0")
    print("s8_0 lid post hoc: p_top rise per load row by quarter after crossing [MPa]: " + " · ".join(parts)
          + f" · largest rise {1000 * dp.max():.2f} MPa")
    print("end")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
