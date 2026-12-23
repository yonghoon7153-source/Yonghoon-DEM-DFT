#!/usr/bin/env python3
"""XTB=<xtb> OUT=<folder> turn_waters.py <species> <parents> <rounds> <per round> <procs> — does a second stage beat more random starts?
Reads w_<species>.json of measure.py (960 starts). Its first 240 starts are batch A (odd) and B (even), 120 each. In every round each batch takes its <parents> lowest distinct structures so far,
turns one or two waters about their Zn-O axis (every third time also the ligand about its Zn-O axis), relaxes again with GFN2-xTB and keeps everything.
Prints the lowest energy of each batch after every round relative to the lowest of all random starts. Scratch look only (seeds are fixed)."""
import json, math, os, random, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'tools', 'zn'))
import zn_search as Z
from zn_starts import xtb_opt, dist
from concurrent.futures import ProcessPoolExecutor
X = os.environ.get('XTB', 'xtb'); W = os.environ.get('OUT', '.'); EV = 27.211386245988
def turn(a, idx, o, ang):
    ax = Z.unit(Z.sub(a[o][1], a[0][1])); c = a[o][1]
    return [(e, Z.add(c, Z.rot(ax, ang, Z.sub(p, c))) if i in idx else p) for i, (e, p) in enumerate(a)]
def vary(a, nl, rng, lig):
    """a = Zn + ligand (nl atoms) + 5 waters (O H H). Turn 1-2 waters; lig: also the ligand about Zn-O. Refuse bad contacts."""
    for _ in range(200):
        b = a
        for w in rng.sample(range(5), rng.choice((1, 2))):
            o = 1 + nl + 3 * w; b = turn(b, (o + 1, o + 2), o, rng.uniform(0.4, 2 * math.pi - 0.4))
        if lig:
            o = min((i for i in range(1, 1 + nl) if a[i][0] == 'O'), key=lambda i: dist(a[i][1], a[0][1])); b = turn(b, tuple(i for i in range(1, 1 + nl) if i != o), o, rng.uniform(0.4, 2 * math.pi - 0.4))
        frag = [0] + [1] * nl + [2 + i // 3 for i in range(15)]
        if min(dist(b[i][1], b[j][1]) - (1.6 if 'H' in (b[i][0], b[j][0]) else 2.4) for i in range(1, len(b)) for j in range(i) if j > 0 and frag[i] != frag[j]) > 0: return b
    return None
def one(job):
    name, b, r, i, a, q, nl = job; rng = random.Random(f'{name}|refine|{b}|{r}|{i}'); s = vary(a, nl, rng, i % 3 == 2)
    if s is None: return None, '✗ no room', None
    x = xtb_opt(X, s, q, True); st = Z.state_of('ZnL', s, x[0] if x else None)
    return (x[1] if x else None), st, (x[0] if x else None)
if __name__ == '__main__':
    name, np_, rounds, per, pr = sys.argv[1], *map(int, sys.argv[2:6]); t0 = time.time()
    R = json.load(open(f'{W}/w_{name}.json')); e0 = min(x[0] for x in R if x[1] == 'cn6_l1'); R = R[:240]; sp = Z.parse_name(name); nl = len(R[0][2] or R[1][2]) - 16
    B = {b: [(x[0], [(e, list(p)) for e, p in x[2]]) for k, x in enumerate(R) if x[1] == 'cn6_l1' and ('A' if k % 2 else 'B') == b] for b in 'AB'}
    low = lambda: ' · '.join(f"{b} {(min(B[b], key=lambda x: x[0])[0] - e0) * EV:+.3f}" for b in 'AB')
    print('start (120 random each):', low(), 'eV above the lowest of all random starts', flush=True); log = []
    with ProcessPoolExecutor(pr) as ex:
        for r in range(rounds):
            jobs = []
            for b in 'AB':
                kept = []
                for x in sorted(B[b], key=lambda x: x[0]):
                    if not any(Z.same(x, g) for g in kept): kept.append(x)
                    if len(kept) == np_: break
                jobs += [(name, b, r, i, kept[i % len(kept)][1], sp['q'], nl) for i in range(per)]
            for j, (e, st, at) in zip(jobs, ex.map(one, jobs)):
                log.append((j[1], r, j[3], e, st))
                if st == 'cn6_l1': B[j[1]].append((e, at))
            print(f'round {r + 1}: {low()} · {time.time() - t0:.0f} s', flush=True)
    json.dump({'log': log, 'low': {b: [(x[0], x[1]) for x in sorted(B[b], key=lambda x: x[0])[:40]] for b in 'AB'}}, open(f'{W}/turn_{name}.json', 'w'), ensure_ascii=False)
