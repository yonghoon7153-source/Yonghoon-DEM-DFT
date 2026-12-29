"""S 와 Cl 을 두 쌍 바꾼 무늬 — 자리 둘레의 Cl 수 (agy P1-5). python3 repro_scl.py <저장소>"""
import sys, itertools, collections
from ase.io import read
from ase.neighborlist import neighbor_list
h = read(sys.argv[1] + '/db/structures/comp1_V0_k444.xyz'); s = h.get_chemical_symbols(); D = h.get_all_distances(mic=True); idx = lambda e: [i for i, x in enumerate(s) if x == e]
P, cl, Li = idx('P'), idx('Cl'), idx('Li'); free = [i for i in idx('S') if min(D[i][p] for p in P) > 3]; ia, ib, _ = neighbor_list('ijd', h, 5.9); pairs = list(itertools.product(itertools.combinations(cl, 2), itertools.combinations(free, 2)))
print('자유 S', len(free), '· Cl', len(cl), '· 바꿀 수 있는 무늬', len(pairs))
seen = collections.Counter()
for A, B in pairs:
    c = (set(cl) - set(A)) | set(B); aroundP = tuple(sorted(sum(1 for j in ib[ia == p] if j in cl and j in c) for p in P))      # 4a 자리 여섯 (되풀이 상까지)
    aroundLi = collections.Counter(int(min(cl, key=lambda j: D[i][j]) in c) + int(min(free, key=lambda j: D[i][j]) in c) for i in Li); seen[(aroundP, tuple(sorted(aroundLi.items())))] += 1
for (p, l), v in seen.most_common(): print(f'무늬 {v:2d} 가지: P 넷 둘레의 4a 자리 여섯에 든 Cl 수 {list(p)} · Li 의 가장 가까운 4a 와 자유 자리 둘에 든 Cl 수 → Li 의 수 {dict(l)}')
