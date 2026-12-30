#!/usr/bin/env python3
"""arrangement_scale.py - is the lattice model of letter HA on the right energy scale, and what does it then say about the two metal sites? No new calculation.

Run from the top of the repository (numpy, numba; about three minutes):  python3 -B kb/reviews/claude_HB_repro_2026_12_30/arrangement_scale.py

The model (kb/reviews/claude_HA_repro_2026_12_29/repro_ladder.py) puts Li on 116 tetrahedral voids with site and pair energies fitted to a public potential
(CHGNet). In HA its energy scale was unknown, so we tried factors from 0.15 to 1. The gauge stage now gives several hundred relaxed configurations of
Li7PS6 and of the host with the potential of this project (UMA), so the factor can be read off as a slope.
What it cannot do: metals are point charges in this model, configurations that are not minima of the real cell are counted as if they were, and the slope is
measured on low-energy configurations only."""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


B = load("bound", os.path.join(HERE, "arrangement_bound.py")); L = load("ladder", os.path.join(HERE, "../claude_HA_repro_2026_12_29/repro_ladder.py"))

if __name__ == "__main__":
    G = B.group()
    print("[1] energies of the relaxed configurations: UMA against the lattice model at factor 1 (eV per cell, copies removed)")
    for cell, name in (("Li7", "Li7PS6"), ("host", "Li6PS5Cl")):
        s, p, n, _ = L.model(cell, 1.0); lab, y = [], []
        for r in B.REC:                                      # labels in the stored framework, as the model was built (not the canonical ones)
            c, _, k = r["task"].partition("/")
            if c != cell or k[0] not in "rh":
                continue
            for e, pos in [(r["E"], r["pos"])] + [(q["E"], q["pos"]) for q in r.get("q", [])]:
                pos, el = np.array(pos), np.array(r["sym"]); d = B.mic(pos[el == "P"][:, None] - B.FRAME[None, :4]); j = np.linalg.norm(d, axis=-1).argmin(1)
                lab.append(tuple(sorted(int(i) for i in B.near(pos[el == "Li"] - d[np.arange(4), j].mean(0), B.V).argmin(1)))); y.append(e)
        best = {}
        for o, e in zip(lab, y):
            best[o] = min(e, best.get(o, 9e9))
        x = np.array([L.energy(s, p, np.array(o)) for o in best]); y = np.array(list(best.values())); ok = x < x.min() + 5   # two Li closer than 2.3 A carry a penalty in the model
        k, c = np.polyfit(x[ok], y[ok], 1); r = y[ok] - k * x[ok] - c; rng = np.random.default_rng(0)
        bs = [np.polyfit(x[ok][i], y[ok][i], 1)[0] for i in (rng.integers(ok.sum(), size=ok.sum()) for _ in range(400))]
        print(f"  {name:9s} configurations {ok.sum()}, slope {k:.2f} (bootstrap {np.quantile(bs, .05):.2f} to {np.quantile(bs, .95):.2f}), correlation {np.corrcoef(x[ok], y[ok])[0, 1]:.2f}, scatter {r.std():.3f} of {y[ok].std():.3f}")
    print("[2] arrangement share (eV; P site minus Li site per metal, with the factor 4 to 48 for the number of metal sites; host and Li7PS6 per formula unit)")
    for T in (723.0, 823.0):
        L.T0 = T
        for f in (0.6, 0.8, 1.0):
            a = {c: L.answer(L.model(c, f))[0] for c in ("Li7", "host", "P2", "Li2", "P3", "Li3", "P4", "Li4")}
            print(f"  {T:.0f} K, factor {f}: " + ", ".join(f"{m} {a['P' + q] - a['Li' + q] + L.KB * T * np.log(12):+.2f}" for q, m in (("2", "Zn"), ("3", "M3+"), ("4", "Ge"))) + f"; Li7PS6 {a['Li7'] / 4:+.2f} (Kam 2023 {-.2723 if T < 800 else -.3411:+.2f}), host {a['host'] / 4:+.2f}", flush=True)
