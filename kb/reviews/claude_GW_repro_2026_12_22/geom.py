"""기하 두 가지: ① S ↔ Cl 을 맞바꿔도 G2 (P–S 넷 < 2.5 Å · 부피) 를 넘는 수 ② 'M 에서 4.5 Å 안' 의 두 읽기 — 우리 host_geometry 와 같은 구멍 · 대칭으로 센다."""
import itertools, sys, numpy as np
from pathlib import Path
from scipy.spatial import Delaunay
from ase.io import read
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R/'tools/space')); import htcs_designs as h
a = read(str(R/h.HOST_CIF)); cell = a.cell.array; sy = np.array(a.get_chemical_symbols()); fr = a.get_scaled_positions() % 1
dist = lambda f, o: np.linalg.norm(((o-f) - np.round(o-f)) @ cell, axis=1)
by = {e: fr[sy == e] for e in ('Li', 'P', 'S', 'Cl')}
def ps(S): return [int((dist(p, S) < 2.5).sum()) for p in by['P']]
assert ps(by['S']) == [4]*4
n = 0
for i in range(len(by['S'])):
    for j in range(len(by['Cl'])):
        S = by['S'].copy(); S[i] = by['Cl'][j]; n += ps(S) == [4]*4
print('G2 를 넘는 S ↔ Cl 맞바꿈', n, '/', len(by['S'])*len(by['Cl']))
sh = np.array(list(itertools.product((-1, 0, 1), repeat=3))); pts = (np.vstack([by['S'], by['Cl']])[:, None] + sh[None]).reshape(-1, 3) @ cell
holes = []
for t in Delaunay(pts).simplices:
    v = pts[t]; m = 2*(v[1:]-v[0])
    if abs(np.linalg.det(m)) < 1e-6: continue
    f = np.linalg.solve(m, (v[1:]**2).sum(1) - (v[0]**2).sum()) @ np.linalg.inv(cell)
    if np.all(f >= -1e-6) and np.all(f < 1-1e-6): holes.append(f)
empty = np.array([f for f in holes if dist(f, by['Li']).min() >= h.VOID_LI and dist(f, by['P']).min() >= h.VOID_P])
lat = np.vstack([by['Li'], empty]); nl = 24
def image(rot, t, x, tol):
    out = []
    for y in (x @ rot.T + t) % 1:
        d = dist(y, x); out.append(int(d.argmin()) if d.min() <= tol else -1)
    return out if -1 not in out and len(set(out)) == len(x) else None
ops = []
for perm in itertools.permutations(range(3)):
    for sg in itertools.product((1, -1), repeat=3):
        rot = np.zeros((3, 3)); rot[range(3), perm] = sg
        for c in by['Cl']:
            t = c - rot @ by['Cl'][0]
            if all(image(rot, t, by[e], .2) for e in ('Cl', 'P', 'S', 'Li')): ops.append((image(rot, t, lat, .4), image(rot, t, by['P'], .2)))
print('구멍', len(holes), '빈 자리', len(empty), '대칭', len(ops))
DL = np.array([dist(x, lat) for x in lat]); DP = np.array([dist(p, lat) for p in by['P']])
def count(confs, which, D):
    seen, tot, al, an = set(), 0, 0, 0
    for m, v in confs:
        if (m, v) in seen: continue
        tot += 1; seen.update((g[which][m], frozenset(g[0][x] for x in v)) for g in ops)
        near = [D[m][x] <= 4.5 for x in v]; al += all(near); an += any(near)
    return tot, al, an
C = itertools.combinations
for q in (3, 4): print(f'Li{q} (배치 · 전부 4.5 Å 안 · 하나라도)', count(((m, frozenset(v)) for m in range(nl) for v in C([x for x in range(nl) if x != m], q-1)), 0, DL))
far = [(i, j) for i in range(nl, len(lat)) for j in range(i+1, len(lat)) if DL[i][j] >= h.ADD_GAP]
print('P3', count(((p, frozenset(c)) for p in range(4) for c in far), 1, DP)); print('P7', count(((p, frozenset(c)) for p in range(4) for c in C(range(nl), 2)), 1, DP))
