#!/usr/bin/env python3
"""shell2_build.py <xtb binary> <new folder> <starts per state> <workers> - fill the second shell of our relaxed step-4 structures with twelve explicit
waters (hydrogen-bonded to the first shell where possible) and relax the cluster with GFN2-xTB in a water continuum. Method test: prints only whether the
relaxation finished and how many water / carboxylate oxygens are left in the first shell. No energy is printed.
What it cannot do: it does not search the hydrogen-bond network (a few starts per state), and GFN2 is not our DFT level."""
import json, math, os, random, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); XTB, W = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]) + '/'
SRC = os.path.join(HERE, '../../../db/structures/zn_step4_relaxed_2026_12_30/')
KIND = {'w6': 2, 'w5_out1': 2, 'coo_w5': 1, 'coo_w4_out1': 1}
sub = lambda a, b: [x - y for x, y in zip(a, b)]; add = lambda a, b, k=1.0: [x + k * y for x, y in zip(a, b)]
nrm = lambda a: math.sqrt(sum(x * x for x in a)); unit = lambda a: [x / nrm(a) for x in a]; dist = lambda a, b: nrm(sub(a, b))
cross = lambda a, b: [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def read(p):
    L = open(p).read().split('\n'); n = int(L[0]); return [(l.split()[0], [float(x) for x in l.split()[1:4]]) for l in L[2:2 + n]]
def write(p, at): open(p, 'w').write(f'{len(at)}\n\n' + ''.join(f'{e} {x[0]:.6f} {x[1]:.6f} {x[2]:.6f}\n' for e, x in at))
def waters(at):
    H = [i for i, a in enumerate(at) if a[0] == 'H']; out = []
    for i, a in enumerate(at):
        if a[0] == 'O':
            h = [j for j in H if dist(a[1], at[j][1]) < 1.25]
            if len(h) == 2: out.append((i, h))
    return out
def cn(at):
    z = next(a[1] for a in at if a[0] == 'Zn'); w = {i for i, _ in waters(at)}
    near = [i for i, a in enumerate(at) if a[0] == 'O' and dist(a[1], z) < 2.60]
    return sum(i in w for i in near), sum(i not in w for i in near)
def fill(at, n, rng):
    at = list(at)
    for _ in range(4000):
        if n == 0: return at
        O = [i for i, a in enumerate(at) if a[0] == 'O']; z = next(a[1] for a in at if a[0] == 'Zn')
        ws = waters(at); first = [w for w in ws if dist(at[w[0]][1], z) < 2.6]
        cand = [(i, h) for i, hs in first for h in hs if not any(j != i and dist(at[h][1], at[j][1]) < 2.15 for j in O)]
        if not cand: cand = [(i, h) for i, hs in ws for h in hs if not any(j != i and dist(at[h][1], at[j][1]) < 2.15 for j in O)]
        i, h = rng.choice(cand); u = unit(sub(at[h][1], at[i][1])); u = unit(add(u, [rng.gauss(0, .15) for _ in range(3)])); p = add(at[h][1], u, 1.78)
        t = unit(cross(u, [rng.gauss(0, 1) for _ in range(3)])); half = math.radians(52.25); hs = [add(p, [math.cos(half) * a + s * math.sin(half) * b for a, b in zip(u, t)], 0.97) for s in (1, -1)]
        if any(dist(p, a[1]) < (2.45 if a[0] in 'OC' else 3.0 if a[0] == 'Zn' else 1.6) for a in at) or any(dist(q, a[1]) < 1.55 for q in hs for a in at): continue
        at += [('O', p), ('H', hs[0]), ('H', hs[1])]; n -= 1
    return None
def one(job):
    k, s = job; d = W + f'x/{k}_{s}'; os.makedirs(d, exist_ok=True); rng = random.Random(f'{k}-{s}')
    if not os.path.exists(d + '/done.json'):
        at = None
        while at is None: at = fill(read(SRC + k + '.xyz'), 12, rng)
        write(d + '/s.xyz', at); t = time.time()
        r = subprocess.run([XTB, 's.xyz', '--chrg', str(KIND[k]), '--gfn', '2', '--cosmo', 'water', '--opt', '--cycles', '800'], cwd=d, capture_output=True, text=True, env=dict(os.environ, OMP_NUM_THREADS='1', OMP_STACKSIZE='2G'))
        ok = 'GEOMETRY OPTIMIZATION CONVERGED' in r.stdout and os.path.exists(d + '/xtbopt.xyz')
        e = [l for l in r.stdout.split('\n') if 'TOTAL ENERGY' in l]
        json.dump({'ok': ok, 'E': float(e[-1].split()[3]) if e else None, 'cn': cn(read(d + '/xtbopt.xyz')) if ok else None, 's': round(time.time() - t)}, open(d + '/done.json', 'w'))
    j = json.load(open(d + '/done.json')); print(k, s, 'relaxed' if j['ok'] else 'not finished', 'first shell (water, carboxylate):', j['cn'], flush=True); return j
if __name__ == '__main__':
    n, p = int(sys.argv[3]), int(sys.argv[4])
    with ThreadPoolExecutor(p) as ex: list(ex.map(one, [(k, s) for s in range(n) for k in KIND]))
