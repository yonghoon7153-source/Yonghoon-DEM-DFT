"""agy P0-3 · P0-5 재현 — 호스트 셀 대칭 (라이브러리 없이) · 두 배 셀 · 호스트 항 배수 · Cl 이 모자란 조성 · 꼭짓점 수 (에너지 계산 0)."""
import json, sys, itertools
from math import comb
from collections import Counter
from pathlib import Path
import numpy as np
R = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R/'tools/space')); sys.path.insert(0, str(R/'tools/cascade'))
import htcs_designs as h
from ase.io import read
at = read(R/'db/structures/comp1_V0_k444.cif'); F = at.get_scaled_positions() % 1; Z = at.numbers; a = at.cell.cellpar()[0]
ROT = [np.array([[s[i] if p[i] == j else 0 for j in range(3)] for i in range(3)]) for p in itertools.permutations(range(3)) for s in itertools.product((1, -1), repeat=3)]
def ops(tol):
    out = []; ref = np.where(Z == min(set(Z), key=lambda z: (Z == z).sum()))[0]
    for M in ROT:
        G = F @ M.T
        for r in ref:
            t = (F[r] - G[ref[0]]) % 1; H = (G + t) % 1
            d = H[:, None] - F[None]; d -= np.round(d); D = np.linalg.norm(d, axis=2)*a; D[Z[:, None] != Z[None]] = 9
            if (D.min(1) < tol).all() and len(set(D.argmin(1))) == len(Z): out.append((M, t))
    return out
for tol in (.01, .05, .1, .2):
    o = ops(tol); rots = {tuple(M.flatten()) for M, _ in o}; ms = [np.array(r).reshape(3, 3) for r in rots]
    inv = any((m == -np.eye(3)).all() for m in ms); perm = {tuple(int(i) for i in np.abs(m).argmax(1)) for m in ms}
    ty = Counter({(3, 1): '1', (-1, 1): '2', (1, -1): 'm', (-3, -1): '-1', (0, 1): '3', (1, 1): '4', (0, -1): '-3', (-1, -1): '-4'}[(int(np.trace(m)), round(np.linalg.det(m)))] for m in ms)
    print(f'허용 {tol} Å: 연산 {len(o)} (회전 {len(rots)} {dict(ty)}) · 반전 {inv} · 축을 바꾸는 순열 {sorted(perm)}')
o = ops(.1); rots = [M for M, _ in o]
same_dir = lambda i, j: any(abs(M)[j, i] == 1 for M in rots)
print('두 배로 늘린 축끼리 대칭으로 같은가: a~b', same_dir(0, 1), '· a~c', same_dir(0, 2), '· b~c', same_dir(1, 2))
print('두 배 셀에서 M 끼리 가장 가까운 거리 (Å):', {n: round(float(min(np.linalg.norm(np.array(v)@np.array(S)*a) for v in itertools.product((-2, -1, 0, 1, 2), repeat=3) if any(v))), 3)
      for n, S in {'2×1×1': [[2, 0, 0], [0, 1, 0], [0, 0, 1]], '면심 꼴 (110)(101)(011)': [[1, 1, 0], [1, 0, 1], [0, 1, 1]], '√2×√2×1': [[1, 1, 0], [1, -1, 0], [0, 0, 1]]}.items()})
# 호스트 항: 52 원자 호스트를 104 원자 셀에 한 번만 빼면
print(f'호스트 항을 두 배 하지 않을 때 어긋남: 호스트가 LP 위 0.040 eV/atom 이면 52 × 0.040 = {52*.040:.3f} eV (M 하나당 · 크기 안에서는 모든 M 에 똑같다)')
# 경쟁상이 먹는 Cl — 셀마다 Cl 4 개 · M 하나
print('Cl 4 개로 M 하나를 다 담을 수 있는 몫:', {f'q = {q}': {f'MCl{q}': round(min(1, 4/q), 2), 'MCl6 이 든 상 (Li3MCl6 따위)': round(4/6, 2)} for q in (3, 4, 5)})
# 도펀트가 들어갈 Li 자리의 이웃 — S/Cl 이 정렬된 호스트라 다 같은가
from ase.neighborlist import neighbor_list
sy = np.array(at.get_chemical_symbols()); I, J, D = neighbor_list('ijd', at, 3.2); ps = {b for x, b, d in zip(I, J, D) if sy[x] == 'P' and sy[b] == 'S' and d < 2.5}
kind = lambda k: 'Cl' if sy[k] == 'Cl' else ('PS4 의 S' if k in ps else '자유 S')
env = Counter(tuple(sorted(Counter(kind(b) for _, b in sorted((d, b) for x, b, d in zip(I, J, D) if x == l and sy[b] in ('S', 'Cl'))[:4]).items())) for l in np.where(sy == 'Li')[0])
print('Li 자리마다 가장 가까운 음이온 넷:', {' + '.join(f'{k} {n}' for k, n in e): c for e, c in env.items()})
# 꼭짓점 전수 (지금 도구) 대 상 수
print('꼭짓점 전수의 조합 수 C(상 수, 원소 5):', {n: f'{comb(n, 5):.2e}' for n in (20, 40, 60, 88, 150)})
