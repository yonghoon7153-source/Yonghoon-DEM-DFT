"""agy P0-6 재현 — 'M 에서 4.5 Å 안' 을 모두 / 하나라도 로 읽을 때 배치 수와, 뽑기가 가까운 배치를 덮는 비율 (에너지 계산 0)."""
import sys, itertools
from math import comb
from pathlib import Path
import numpy as np
R = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
from ase.io import read
at = read(R/'db/structures/comp1_V0_k444.cif'); A = at.cell.array; sy = np.array(at.get_chemical_symbols()); F = at.get_scaled_positions() % 1
L = F[sy == 'Li']; Cl = F[sy == 'Cl']; n = len(L)
def dd(X, Y): d = X[:, None]-Y[None]; d -= np.round(d); return np.linalg.norm(d @ A, axis=2)
ops = []
for p in itertools.permutations(range(3)):
    for s in itertools.product((1, -1), repeat=3):
        M = np.array([[s[i] if p[i] == j else 0 for j in range(3)] for i in range(3)])
        for c in Cl:
            t = c - M @ Cl[0]; ok = True
            for e in ('Cl', 'P', 'S', 'Li'):
                X = F[sy == e]; D = dd((X @ M.T + t) % 1, X); g = D.argmin(1)
                if D.min(1).max() > .2 or len(set(g)) != len(X): ok = False; break
            if ok: ops.append(g)
ops = np.array(ops); DM = dd(L, L); cnt = {}
for q in (3, 4):
    seen = set(); tot = {'전체': 0, '모두 4.5 Å 안': 0, '하나라도 4.5 Å 안': 0}
    for m in range(n):
        for v in itertools.combinations([x for x in range(n) if x != m], q-1):
            if (m, v) in seen: continue
            seen.update((g[m], tuple(sorted(g[list(v)]))) for g in ops)
            near = [DM[m, x] <= 4.5 for x in v]; tot['전체'] += 1; tot['모두 4.5 Å 안'] += all(near); tot['하나라도 4.5 Å 안'] += any(near)
    cnt[q] = tot; print(f'Li 자리 q = {q}:', tot)
    for k in ('모두 4.5 Å 안', '하나라도 4.5 Å 안'):
        N = tot[k]; print(f'   절반 (20) 을 {k} 에서 뽑을 때 한 묶음이 덮는 비율 {min(1, 20/N):.3f} · 낮은 배치 3 개가 거기 있을 때 두 묶음 다 놓칠 확률 {(comb(max(N-3, 0), 20)/comb(N, 20))**2 if N > 20 else 0:.3f}')
