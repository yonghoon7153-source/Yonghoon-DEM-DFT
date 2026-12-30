#!/usr/bin/env python3
"""arrangement_bound.py - a one-sided, assumption-light number for the lithium arrangement share, from configurations we already relaxed. No new calculation.

Run from the top of the repository:  python3 -B kb/reviews/claude_HB_repro_2026_12_30/arrangement_bound.py

Idea. If every relaxed minimum i of the fixed cell (energy E_i, g_i symmetry copies) had the same vibrational free energy, the arrangement share would be
    F(T) - E_0 = -kT ln sum_i g_i exp(-(E_i - E_0) / kT)   summed over ALL minima.
We only know the minima that our search and our ladders met. Leaving terms out of a sum of positive numbers makes it smaller, so the number printed here is
an upper limit of the share: the true share is at least this negative.
Copies are counted with the ideal symmetry of the framework (F-43m, 96 operations in the cell): in our relaxations the framework moves too, so an operation
applied to a whole relaxed structure gives another minimum of the same energy. A minimum is labelled by the tetrahedral void nearest to each Li.
"merged" = minima within 0.003 eV of each other are counted once, in case one minimum received two labels. This can only make the limit weaker.

What it cannot do: vibrational differences between minima, anharmonic motion, minima never met (the true share is more negative, we do not know by how much)."""
import gzip
import itertools
import json
import os

import numpy as np

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../..")
C = json.load(open(os.path.join(REPO, "db/inputs/cascade_metal_site_2026_12_29/cells.json"), encoding="utf-8"))
REC = [json.loads(ln) for ln in gzip.open(os.path.join(REPO, "db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901/uma.jsonl.gz"), "rt", encoding="utf-8")]
V, FRAME, CELL, SYM = np.array(C["voids"]), np.array(C["frame_pos"])[:28], np.array(C["cell"]), np.array(C["frame_sym"])[:28]
INV, A0, KB = np.linalg.inv(CELL), CELL[0, 0], 8.617333e-5
mic = lambda d: ((d @ INV) - np.round(d @ INV)) @ CELL
near = lambda X, Y: np.linalg.norm(mic(X[:, None] - Y[None]), axis=-1)


def group():
    """96 permutations of the 116 voids. The stored framework is a relaxed (distorted) one, so each image is matched to the nearest void; the match must be one to one."""
    out = set()
    for pe in itertools.permutations(range(3)):
        for sg in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)):
            for t in ((0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0)):
                move = lambda X: (X - FRAME[0])[:, pe] * np.array(sg) + np.array(t) * A0 + FRAME[0]
                j, g = near(move(FRAME), FRAME).argmin(1), near(move(V), V).argmin(1)
                assert len(set(j)) == 28 and (SYM[j] == SYM).all() and len(set(g)) == len(V)
                out.add(tuple(g))
    return np.array(sorted(out))


def minima(cell, group_):
    """relaxed starts (r..) and quenched ladder configurations (h..) -> {canonical label: [energies, copies]}"""
    got = {}
    for r in REC:
        c, _, n = r["task"].partition("/")
        if c != cell or n[0] not in "rh":
            continue
        for e, pos in [(r["E"], r["pos"])] + [(q["E"], q["pos"]) for q in r.get("q", [])]:
            pos, s = np.array(pos), np.array(r["sym"])
            d = mic(pos[s == "P"][:, None] - FRAME[None, :4]); j = np.linalg.norm(d, axis=-1).argmin(1)
            assert len(set(j)) == 4
            k = near(pos[s == "Li"] - d[np.arange(4), j].mean(0), V).argmin(1)
            assert len(set(k)) == len(k)
            im = {tuple(sorted(g[k])) for g in group_}
            got.setdefault(min(im), [[], len(im)])[0].append(e)
    return got


def share(E, g, T):
    return -KB * T * np.log((np.array(g) * np.exp(-(np.array(E) - min(E)) / KB / T)).sum()) / 4


def merged(E, g):
    out = []
    for e, n in sorted(zip(E, g)):
        if out and e - out[-1][0] <= .003:
            out[-1][1] = max(out[-1][1], n)
        else:
            out.append([e, n])
    return zip(*out)


if __name__ == "__main__":
    G = group(); print("symmetry operations", len(G), "- closed under multiplication", {tuple(a[b]) for a in G[:12] for b in G} <= set(map(tuple, G)))
    A = {}
    for cell, name in (("Li7", "Li7PS6"), ("host", "Li6PS5Cl")):
        M = minima(cell, G); E, g = [min(x[0]) for x in M.values()], [x[1] for x in M.values()]
        print(f"{name}: relaxed records {sum(len(x[0]) for x in M.values())}, different minima {len(E)}, with copies {sum(g)}, largest energy spread inside one label {max(max(x[0]) - min(x[0]) for x in M.values()):.3f} eV per cell")
        for T, kam in ((723, -0.2723), (823, -0.3411)):
            A[cell, T] = share(E, g, T), share(*merged(E, g), T)
            print(f"  {T} K: share at most {A[cell, T][0]:+.3f} eV per formula unit, merged {A[cell, T][1]:+.3f}" + (f"   (Kam 2023, all arrangements: {kam:+.3f})" if cell == "Li7" else "   (our rule uses -0.06 at 823 K as the weak end)" if T == 823 else ""))
    R = json.load(open(os.path.join(REPO, "db/properties/cascade_metal_site_gauge_reading_2026_12_30.json"), encoding="utf-8"))
    print("effect on W (0.268 + twice the shortfall of the low end of the host tolerance below -0.15 eV):")
    lo = -0.227                                              # low end at 823 K in the gauge reading, with a share of -0.06
    for name, a in (("rule now", -0.06), ("merged", A["host", 823][1]), ("not merged", A["host", 823][0])):
        x = lo + (-0.06 - a); print(f"  {name:10s} share {a:+.3f} -> low end {x:+.3f} eV -> W {0.268 + 2 * max(0, -0.15 - x):.3f} eV")
