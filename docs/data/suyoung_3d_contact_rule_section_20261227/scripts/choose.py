"""Which vertical cut stands best for the whole bed?  Every plane every 0.05 um along x and along y; for each its empty share in the two pressed states against the mean
over all planes, and what lies in it.  Written before the runs were finished: the ranking looks at likeness to the whole bed, not at roundness.  Scratch."""
import json, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from grains import area
from cuts import shares


def table(S, step=0.05):
    rows = []
    for axis in (0, 1):
        for at in np.arange(0.5 * step, S["poured"].bed.period[axis], step):
            r = dict(axis=axis, at=round(float(at), 4))
            for k, s in S.items():
                q = shares(s, axis, at, s.lid)
                r[k] = {m: round(q[m], 4) for m in ("empty", "am", "se", "twice")}
                big = {}
                for b in q["grains"]:
                    big[b] = sum(abs(area(p)) for p in s.loops(b, axis, at))
                r[k]["am_large"] = int(sum(v > 1.5 for b, v in big.items() if s.bed.is_am[b]))
                r[k]["se_grains"] = int(sum(v > 0.15 for b, v in big.items() if not s.bed.is_am[b]))
            rows.append(r)
    return rows


def ranked(rows, keys=("old_held", "new_held")):
    mean = {k: {m: float(np.mean([r[k][m] for r in rows])) for m in ("empty", "am", "se", "twice")} for k in rows[0] if k not in ("axis", "at")}
    for r in rows:
        r["off"] = round(max(max(abs(r[k][m] - mean[k][m]) for m in ("empty", "am", "se")) for k in keys), 4)
        r["ok"] = all(r[k]["am_large"] >= 2 and r[k]["se_grains"] >= 5 for k in keys)
    return mean, sorted(rows, key=lambda r: (not r["ok"], r["off"]))


def sheet(S, cuts, keys, path, shades=None):
    rng = np.random.default_rng(0)
    bed = S[keys[0]].bed
    col = plt.cm.Purples(np.linspace(0.3, 1.0, bed.n))[rng.permutation(bed.n)] if shades is None else [shades.get(b, (.6, .6, .6)) for b in range(bed.n)]
    fig, ax = plt.subplots(len(keys), len(cuts), figsize=(3.1 * len(cuts), 2.6 * len(keys)), squeeze=False)
    for c, r in enumerate(cuts):
        for i, k in enumerate(keys):
            a, s, W = ax[i, c], S[k], bed.period[1 - r["axis"]]
            for b in [b for b in range(bed.n) if not bed.is_am[b]] + [b for b in range(bed.n) if bed.is_am[b]]:
                for q in s.loops(b, r["axis"], r["at"]):
                    for sh in (-W, 0, W):
                        a.fill(q[:, 0] + sh, q[:, 1], fc="0.62" if bed.is_am[b] else col[b], ec="k", lw=0.5)
            a.set_xlim(0, W); a.set_ylim(-0.05, s.lid + 0.15); a.set_aspect("equal"); a.axhline(0, color="k", lw=1); a.axhline(s.lid, color="k", lw=1)
            a.set_xticks(range(5)); a.set_yticks([]); a.tick_params(labelsize=6)
            a.set_title(f"{'xy'[r['axis']]}={r['at']:.3f} {k} empty {r[k]['empty']:.3f} off {r['off']:.3f}", fontsize=7)
    plt.tight_layout(); plt.savefig(path, dpi=75); plt.close(fig)
