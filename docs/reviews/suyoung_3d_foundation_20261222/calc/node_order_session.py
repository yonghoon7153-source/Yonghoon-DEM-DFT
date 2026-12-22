"""My own copy of the 3D node rule (scripts/suyoung_3d_am_benchmark.py resolve_multifield_node, L4247-4289), float64, and the
simultaneous frictionless answer (smallest mass-weighted change under all pair constraints), for random corners of 3-4 bodies.
How much does the outgoing velocity depend on the numbering?  No bed, no engine."""
import itertools, numpy as np
rng = np.random.default_rng(20261222)

def rule(m, n, v, mu, order):
    """m masses, n[a][b] unit normal a->b (fixed by geometry), v velocities; `order` = which body has which field number."""
    v = v.copy(); K = len(m); sw = 1 if K == 2 else 8
    for _ in range(sw):
        for x in range(K):
            for y in range(x + 1, K):
                a, b = order[x], order[y]
                nab = n[a][b]
                rel = v[a] - v[b]; vn = rel @ nab
                if vn > 0:
                    ms = m[a] * m[b] / (m[a] + m[b]); jn = ms * vn
                    vt = rel - vn * nab; t = np.linalg.norm(vt)
                    j = jn * nab + (min(mu * jn, ms * t) / t * vt if mu > 0 and t > 1e-12 else 0)
                    v[a] -= j / m[a]; v[b] += j / m[b]
    return v

def pgs(m, n, v, order, sweeps=4000):
    """Accumulated normal impulses (never negative): converges to the one frictionless answer, whatever the order."""
    v = v.copy(); K = len(m); lam = {}
    for _ in range(sweeps):
        for x in range(K):
            for y in range(x + 1, K):
                a, b = order[x], order[y]; key = (a, b) if a < b else (b, a)
                nab = n[a][b]; ms = m[a] * m[b] / (m[a] + m[b])
                old = lam.get(key, 0.0); new = max(0.0, old + ms * ((v[a] - v[b]) @ nab)); d = new - old; lam[key] = new
                v[a] -= d * nab / m[a]; v[b] += d * nab / m[b]
    return v

for K in (3, 4):
    spread, off, spread_mu, pg = [], [], [], []
    for _ in range(400):
        c = rng.normal(size=(K, 3)); c -= c.mean(0); c /= np.linalg.norm(c, axis=1)[:, None]      # bodies around a node
        m = rng.uniform(0.3, 1.0, K)
        n = [[(c[b] - c[a]) / max(np.linalg.norm(c[b] - c[a]), 1e-9) for b in range(K)] for a in range(K)]
        v = -c * rng.uniform(0.5, 1.0, (K, 1))                                                     # all move to the node, speed <= 1
        perms = list(itertools.permutations(range(K)))
        r0 = np.array([rule(m, n, v, 0.0, p) for p in perms]); r1 = np.array([rule(m, n, v, 0.25, p) for p in perms])
        spread.append(np.linalg.norm(r0[:, None] - r0[None], axis=-1).max()); spread_mu.append(np.linalg.norm(r1[:, None] - r1[None], axis=-1).max())
        if _ < 40:
            ref = np.array([pgs(m, n, v, p) for p in perms]); pg.append(np.linalg.norm(ref[:, None] - ref[None], axis=-1).max())
            off.append(np.linalg.norm(r0 - ref[0], axis=-1).max())
    q = lambda a: " ".join(f"{x:.3f}" for x in np.percentile(a, [10, 50, 90, 100]))
    print(f"{K} bodies at one node, speeds 0.5-1: change of an outgoing velocity by numbering alone (p10 p50 p90 max)")
    print(f"   present rule, friction 0    : {q(spread)}\n   present rule, friction 0.25 : {q(spread_mu)}")
    print(f"   accumulated impulses        : max {max(pg):.1e}   |  present rule minus that answer: {q(off)}")
