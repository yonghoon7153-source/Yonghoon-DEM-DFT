"""Near-threshold comparisons in BOTH rules and BOTH seeds at once (the authors test them apart).  Truth = my own plain judge on inputs whose
primary terms (one lid height per arm, one top per grain, four cells per seed) are really moved by up to 2e-9; integers in units of 1e-12."""
import sys, random, itertools
from fractions import Fraction as F
sys.path.insert(0, sys.argv[1] + "/v2_check"); import famdiag_rules_v2 as r
U = 10 ** 12; T, N, X, K = 25 * 10 ** 9, 10 ** 11, 25 * 10 ** 10, 1000       # 0.025, 0.10, 0.25, 1e-9
def judge(c2, c1, g2, g1):
    def sig(g): return any((a <= N and b > X) or (b <= N and a > X) for a, b in zip(*g))
    s2, s1 = sig(g2), sig(g1); ii = "미충족" if not s2 else "신호 · s202 고유 아님" if s1 else "충족"
    r12, r14, h12, h14, t = c2[1] - c2[0], c2[3] - c2[2], c2[2] - c2[0], c2[3] - c2[1], c2[3] - c2[0]       # order: (12;12) (14;12) (12;14) (14;14)
    q12, q14, k12, k14 = c1[1] - c1[0], c1[3] - c1[2], c1[2] - c1[0], c1[3] - c1[1]
    if s2 or abs(h12) >= T or abs(h14) >= T: iii = "분리 불가"
    elif (abs(r12) < T and abs(r14) < T) or (r12 <= -T and r14 <= -T): iii = "미충족"
    elif not (r12 >= T and r14 >= T) or t < T: iii = "판단 불가"
    elif s1 or abs(k12) >= T or abs(k14) >= T: iii = "판단 불가"
    elif abs(q12) < T and abs(q14) < T: iii = "충족"
    elif abs(q12) >= T and abs(q14) >= T and (q12 > 0) == (q14 > 0): iii = "신호 · s202 고유 아님"
    else: iii = "판단 불가"
    return ii, iii
rng = random.Random(4); e = lambda: rng.choice((0, 300, -300, 700, -700, 999, -999, 1000, -1000))
def cells():
    o = 3 * 10 ** 11; r1 = rng.choice((T + e(), T + e(), T + e(), 4 * 10 ** 10, 0)); g1 = rng.choice((0, 0, e(), T + e(), -T + e())); g2 = rng.choice((0, 0, e(), T + e(), -T + e()))
    return [o, o + r1, o + g1, o + r1 + g2]
def gaps():
    a = [rng.choice((N + e(), N + e(), 2 * 10 ** 10, U)), rng.choice((N + e(), U, U))]; b = [rng.choice((X + e(), X + e(), 4 * 10 ** 11, U)), rng.choice((X + e(), U, U))]
    return a, b
def knife_sides(c, g):          # comparisons listed as 'near' stay free, all others must keep their nominal side
    p = [c[1] - c[0], c[3] - c[2], c[2] - c[0], c[3] - c[1], c[3] - c[0]]
    keep = [(i, s, (p[i] >= T) if s > 0 else (p[i] <= -T)) for i in range(5) for s in (1, -1) if not (i == 4 and s < 0) and abs(p[i] - s * T) > K]
    kg = [(q, i, t, (x <= N) if t == N else (x > X)) for q in (0, 1) for i, x in enumerate(g[q]) for t in (N, X) if abs(x - t) > K]
    return keep, kg
def ok(c, g, keep, kg):
    p = [c[1] - c[0], c[3] - c[2], c[2] - c[0], c[3] - c[1], c[3] - c[0]]
    return all(((p[i] >= T) if s > 0 else (p[i] <= -T)) == v for i, s, v in keep) and all(((g[q][i] <= N) if t == N else (g[q][i] > X)) == v for q, i, t, v in kg)
tot = miss = extra = both = 0; ex = []
for _ in range(1500):
    c2, c1, g2, g1 = cells(), cells(), gaps(), gaps()
    k2, k1 = knife_sides(c2, g2), knife_sides(c1, g1)
    f2, f1 = (r.signal([F(x, U) for x in g[0]], [F(x, U) for x in g[1]]) for g in (g2, g1))
    key = ((12, 12), (14, 12), (12, 14), (14, 14)); d2, d1 = ({k: F(v, U) for k, v in zip(key, c)} for c in (c2, c1))
    want2, want3 = r.class_ii(f2, f1), r.class_iii(d2, d1, f2, f1)
    # truth: enumerate moved primaries on a coarse grid of +-2000 (2e-9) steps, random combinations
    see2, see3 = set(), set()
    for t in range(260):
        m2, m1 = ([x + rng.choice((0, 1500, -1500, 2000, -2000, 700, -700, 1000, -1000, 1)) for x in c] for c in (c2, c1))
        n2, n1 = ([[x + rng.choice((0, 2001, -2001)) for x in s] for s in g] for g in (g2, g1))
        if t == 0: m2, m1, n2, n1 = c2, c1, g2, g1
        if ok(m2, n2, *k2) and ok(m1, n1, *k1):
            a, b = judge(m2, m1, n2, n1); see2.add(a); see3.add(b)
    tot += 1; both += len(want2) > 1 and len(want3) > 1
    if not (see2 <= want2 and see3 <= want3): miss += 1; ex.append((c2, c1, g2, g1, see2, want2, see3, want3))
    if want2 != see2 or want3 != see3: extra += 1
print("inputs", tot, "· rule set misses a reachable class:", miss, "· sets not fully reproduced by 260 random moves:", extra, "· (ii) and (iii) both undecided:", both)
for x in ex[:3]: print(x)
# the not-reproduced sets again, with many more random moves
rng = random.Random(4); left = []
for _ in range(1500):
    c2, c1, g2, g1 = cells(), cells(), gaps(), gaps()
    k2, k1 = knife_sides(c2, g2), knife_sides(c1, g1)
    f2, f1 = (r.signal([F(x, U) for x in g[0]], [F(x, U) for x in g[1]]) for g in (g2, g1))
    d2, d1 = ({k: F(v, U) for k, v in zip(key, c)} for c in (c2, c1))
    want2, want3 = r.class_ii(f2, f1), r.class_iii(d2, d1, f2, f1)
    def grow(m, see2, see3, q):
        for t in range(m):
            m2, m1 = ([x + q.randrange(-2000, 2001) for x in c] for c in (c2, c1)); n2, n1 = ([[x + q.choice((0, 2001, -2001)) for x in s] for s in g] for g in (g2, g1))
            if ok(m2, n2, *k2) and ok(m1, n1, *k1):
                a, b = judge(m2, m1, n2, n1); see2.add(a); see3.add(b)
            if see2 == want2 and see3 == want3: return
    see2, see3, q = set(), set(), random.Random(_)
    see2.add(judge(c2, c1, g2, g1)[0]); see3.add(judge(c2, c1, g2, g1)[1]); grow(150, see2, see3, q)
    if see2 != want2 or see3 != want3: grow(6000, see2, see3, q)
    if see2 != want2 or see3 != want3: left.append((want2, see2, want3, see3, r.one(want3), r.one(see3), c2, c1, g2, g1))
print("still not reproduced after 6000 moves:", len(left), "· where the single answer would differ:", sum(x[4] != x[5] for x in left))
for x in left[:4]: print("  ", x)
