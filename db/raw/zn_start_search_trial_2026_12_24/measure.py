#!/usr/bin/env python3
"""XTB=<xtb> OUT=<folder> measure.py <species> <starts> <procs> — GFN2-xTB relax many starts of the search tool once, then draw batches of K from them:
how far apart are the lowest energies of two independent batches (the card's search width), and how far is each batch from the lowest of all? Scratch look only."""
import json, os, random, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'tools', 'zn'))
import zn_search as Z
from zn_starts import xtb_opt
from concurrent.futures import ProcessPoolExecutor
X = os.environ.get('XTB', 'xtb'); W = os.environ.get('OUT', '.')          # xTB 의 자리 · 구조와 에너지를 둘 곳
def one(a):
    name, k = a; sp = Z.parse_name(name)
    r = Z._one((X, sp, 'A' if k % 2 else 'B', 1000 + k))
    return (r['e'], r['state'], r['atoms'])
if __name__ == '__main__':
    name, n, pr = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); t0 = time.time()
    with ProcessPoolExecutor(pr) as ex: R = list(ex.map(one, [(name, k) for k in range(n)], chunksize=2))
    json.dump(R, open(f'{W}/w_{name}.json', 'w'))
    main = Z.MAIN[Z.parse_name(name)['kind']]; E = [27.2114 * e for e, s, _ in R if s == main]; e0 = min(E); E = [e - e0 for e in E]
    cnt = {}
    for _, s, _ in R: cnt[s] = cnt.get(s, 0) + 1
    print(f"{name}: {n} starts, {time.time() - t0:.0f} s · " + ' · '.join(f'{a} {b}' for a, b in sorted(cnt.items())) + ' · lowest (eV): ' + ' '.join(f'{e:.3f}' for e in sorted(E)[:12]), flush=True)
    rng = random.Random(1)
    for K in (12, 24, 48, 96, len(E) // 2):
        if 2 * K > len(E): continue
        w, f = [], []
        for _ in range(2000):
            s = rng.sample(E, 2 * K); a, b = min(s[:K]), min(s[K:]); w.append(abs(a - b)); f.append(min(a, b))
        w.sort(); f.sort(); q = lambda v, p: v[int(p * (len(v) - 1))]
        print(f'  two batches of {K:3d}: width median {q(w, .5):.3f}, 90 % {q(w, .9):.3f} eV · width > 0.05 eV in {100 * sum(x > .05 for x in w) / len(w):3.0f} % · best of both above the lowest: median {q(f, .5):.3f}, 90 % {q(f, .9):.3f} eV', flush=True)
