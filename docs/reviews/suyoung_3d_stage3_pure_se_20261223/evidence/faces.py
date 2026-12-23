"""How near the two faces of a contact stand, from the material points alone (surface points taken away play no part).  For every point of one grain near the other: along the local normal, the
distance to the nearest point of the other grain in the column in front of it (0.6 cell wide).  Two faces that touch and hold their points half a spacing (0.25 cell) inside stand 0.5 cells apart;
below 0 the grains reach into each other.   usage: faces.py REFERENCE_STATE STATE TAKEN_JSON WORDS"""
import sys, json
import numpy as np
NX = 15
def near(d): d[..., :2] -= np.round(d[..., :2]); return d
def grains(path):
    with np.load(path, allow_pickle=False) as st: x = st["x"].astype(float)
    return x.reshape(24, -1, 3)
def face(p, q):
    """(smallest, 5 % smallest, median) distance of the faces of two grains in cells, and how many points took part."""
    d = near(q[None] - p[:, None]) * NX; r = np.sqrt((d ** 2).sum(-1)); a = np.where(r.min(1) < 1.0)[0]
    if len(a) < 4: return None
    out = []
    for k in a:
        cq = d[k][r[k] < 1.5].mean(0); e = near(p - p[k]) * NX; cp = e[np.sqrt((e ** 2).sum(-1)) < 1.5].mean(0); n = cq - cp; n /= np.linalg.norm(n) + 1e-12
        s = d[k] @ n; side = np.sqrt(np.maximum((d[k] ** 2).sum(-1) - s ** 2, 0)); near_col = (side < 0.6) & (np.abs(s) < 3.0)
        if near_col.any(): out.append(s[near_col].min())
    out = np.array(out); return (out.min(), np.quantile(out, 0.05), np.median(out), len(out)) if len(out) else None
if __name__ == "__main__":
    ref, run, taken = grains(sys.argv[1]), grains(sys.argv[2]), json.load(open(sys.argv[3])); rows = []
    pairs = [(i, j) for i in range(24) for j in range(i + 1, 24)]; hit = {tuple(map(int, k.split("-"))): len(v) for k, v in taken["taken"].items()}
    A = {p: face(ref[p[0]], ref[p[1]]) for p in pairs}; B = {p: face(run[p[0]], run[p[1]]) for p in pairs}
    both = [p for p in pairs if A[p] and B[p]]
    for words, k in (("faces that lost points on purpose", [p for p in both if p in hit]), ("the other faces", [p for p in both if p not in hit])):
        if not k: continue
        a, b = np.array([A[p][:3] for p in k]), np.array([B[p][:3] for p in k])
        print(f"{sys.argv[4]}: {words} ({len(k)}): nearest approach, cells: deepest {b[:, 0].min():+.2f} (untouched run {a[:, 0].min():+.2f}); median face {np.median(b[:, 0]):+.2f} ({np.median(a[:, 0]):+.2f}); middle of the faces {np.median(b[:, 2]):+.3f} ({np.median(a[:, 2]):+.3f}); change per face of the nearest approach: mean {np.mean(b[:, 0] - a[:, 0]):+.3f}, most negative {np.min(b[:, 0] - a[:, 0]):+.2f}, of the middle: mean {np.mean(b[:, 2] - a[:, 2]):+.4f}, most negative {np.min(b[:, 2] - a[:, 2]):+.3f}")
    worst = sorted((p for p in both if p in hit), key=lambda p: -hit[p])[:3]
    for p in worst: print(f"      contact {p}: {hit[p]} of {taken['sizes']['%d-%d' % p]} face points taken; nearest {B[p][0]:+.2f} ({A[p][0]:+.2f}), 5 % {B[p][1]:+.2f} ({A[p][1]:+.2f}), middle {B[p][2]:+.3f} ({A[p][2]:+.3f}) cells")
