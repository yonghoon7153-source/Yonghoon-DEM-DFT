"""FE reconcile: independent reproduction of the reviewer's geometry / combinatorics claims for antifluorite Li2S.
Own construction (not the reviewer's script): conventional cubic coordinates in units of a/4, primitive-fcc supercell n x n x n,
stabiliser of the dopant site found by testing all 48 signed permutations against both sublattices (not assumed),
orbit counts by Burnside (cycle index) AND, where small enough, by brute-force canonical forms. numpy only.
Limits: pure geometry at an ideal (unrelaxed) lattice; a = our QE PBE vc-relax value (46.42437 A^3 per primitive cell).
"""
import itertools, math, sys
import numpy as np

V_PRIM = 46.42437                      # A^3, db/inputs/li2s_neb_cellconv_2026_10_09/relaxed/li2s_mp-1153/01_vcrelax.out (final)
A_CONV = (4 * V_PRIM) ** (1 / 3)       # conventional lattice constant
U = A_CONV / 4                         # length of one a/4 unit

def build(n):
    P = np.array([[0, 2, 2], [2, 0, 2], [2, 2, 0]])          # primitive fcc vectors in a/4 units (rows)
    L = n * P
    base = np.array([i * P[0] + j * P[1] + k * P[2] for i in range(n) for j in range(n) for k in range(n)])
    S = base.copy()
    Li = np.vstack([base + 1, base - 1])                       # 8c: S +- (1,1,1)
    B4 = base + 2                                              # 4b: S + (2,2,2)
    return L, S, Li, B4

def reducer(L):
    Linv = np.linalg.inv(L.astype(float))
    def red(r):
        f = np.asarray(r, float) @ Linv
        f = f - np.floor(f + 1e-9)
        return np.rint(f @ L).astype(int)
    def key(r):
        return tuple(map(tuple, red(np.atleast_2d(r))))
    return red, key, Linv

def mic(L, Linv, d):
    d = np.atleast_2d(np.asarray(d, float))
    f = d @ Linv
    f = f - np.rint(f)
    best = None
    for s in itertools.product((-1, 0, 1), repeat=3):
        c = (f + np.array(s)) @ L
        dd = np.sqrt((c ** 2).sum(1))
        best = dd if best is None else np.minimum(best, dd)
    return best * U

OPS = [np.array([[sg[i] if perm[i] == j else 0 for j in range(3)] for i in range(3)])
       for perm in itertools.permutations(range(3)) for sg in itertools.product((-1, 1), repeat=3)]

def stabiliser(L, S, Li, p0):
    red, key, _ = reducer(L)
    Sset, Liset = set(key(S)), set(key(Li))
    out = []
    for R in OPS:
        if set(key(p0 + (S - p0) @ R.T)) == Sset and set(key(p0 + (Li - p0) @ R.T)) == Liset:
            out.append(R)
    return out

def perms(L, pts, p0, ops):
    red, key, _ = reducer(L)
    idx = {k: i for i, k in enumerate(key(pts))}
    return [np.array([idx[k] for k in key(p0 + (pts - p0) @ R.T)]) for R in ops]

def burnside(pl, subset_idx, k):
    sub = set(subset_idx); tot = 0
    for p in pl:
        seen, cyc = set(), []
        for x in sub:
            if x in seen: continue
            c, cur = 0, x
            while cur not in seen:
                seen.add(cur); cur = int(p[cur]); c += 1
            cyc.append(c)
        poly = np.zeros(k + 1, dtype=object); poly[0] = 1
        for c in cyc:
            new = poly.copy()
            for t in range(k + 1 - c):
                new[t + c] += poly[t]
            poly = new
        tot += poly[k]
    assert tot % len(pl) == 0
    return tot // len(pl)

def brute_subsets(pl, subset_idx, k):
    combos = np.array(list(itertools.combinations(sorted(subset_idx), k)), dtype=np.int64)
    best = None
    M = max(int(max(p)) for p in pl) + 1
    for p in pl:
        img = np.sort(p[combos], axis=1)
        code = np.zeros(len(img), dtype=np.int64)
        for c in range(k): code = code * M + img[:, c]
        best = code if best is None else np.minimum(best, code)
    return len(np.unique(best)), len(combos)

def main():
    out = {}
    for n in (3, 4):
        L, S, Li, B4 = build(n)
        red, key, Linv = reducer(L)
        print(f"=== primitive {n}x{n}x{n}: Li {len(Li)} S {len(S)} total {len(Li)+len(S)} · a = {A_CONV:.4f} A (ours) ===")
        V = abs(np.linalg.det(L.astype(float))) * U ** 3
        A1 = np.linalg.norm(L[0]) * U
        h = V / (np.linalg.norm(np.cross(L[1], L[2])) * U ** 2)
        print(f"  |A_i| {A1:.3f} A · h_perp {h:.3f} A · V {V:.1f} A^3")
        d8 = Li[0]                                   # an 8c site (1,1,1)
        d4b = B4[0]
        dLi8 = mic(L, Linv, Li - d8)
        sh = sorted({round(x, 3) for x in dLi8})
        print("  8c->Li shells:", [(s, int((np.abs(dLi8 - s) < 1e-3).sum())) for s in sh])
        first8 = np.where(np.abs(dLi8 - A_CONV / 2) < 1e-3)[0]
        dLi4 = mic(L, Linv, Li - d4b)
        first4 = np.where(np.abs(dLi4 - math.sqrt(3) / 4 * A_CONV) < 1e-3)[0]
        dS = S[0]
        dLiS = mic(L, Linv, Li - dS)
        firstS = np.where(np.abs(dLiS - math.sqrt(3) / 4 * A_CONV) < 1e-3)[0]
        def nn_edges(ix):
            e = 0
            for i, j in itertools.combinations(ix, 2):
                if abs(mic(L, Linv, Li[i] - Li[j])[0] - A_CONV / 2) < 1e-3: e += 1
            return e
        print(f"  first shell sizes 8c/4b/4a: {len(first8)}/{len(first4)}/{len(firstS)} · <100> (a/2) edges inside: "
              f"{nn_edges(first8)}/{nn_edges(first4)}/{nn_edges(firstS)}")
        st8, st4 = stabiliser(L, S, Li, d8), stabiliser(L, S, Li, d4b)
        print(f"  stabiliser sizes (tested, not assumed): 8c {len(st8)} · 4b {len(st4)}")
        # far hops: <100> NN Li pairs, excluding the dopant site itself for 8c
        def far_hop(dist, excl):
            best = (-1, None)
            for i in range(len(Li)):
                if i in excl: continue
                for j in range(i + 1, len(Li)):
                    if j in excl: continue
                    if abs(mic(L, Linv, Li[i] - Li[j])[0] - A_CONV / 2) < 1e-3:
                        m = min(dist[i], dist[j])
                        if m > best[0] + 1e-9: best = (m, (round(min(dist[i], dist[j]), 3), round(max(dist[i], dist[j]), 3)))
            return best[1]
        print(f"  best max-min <100> far hop around 8c: {far_hop(dLi8, {0})} · around 4b: {far_hop(dLi4, set())}")
        if n == 3:
            far = int(np.argmax(dLi8))
            nb = [round(dLi8[j], 3) for j in range(len(Li)) if abs(mic(L, Linv, Li[far] - Li[j])[0] - A_CONV / 2) < 1e-3]
            print(f"  farthest Li from 8c at {dLi8[far]:.3f} A ({int((np.abs(dLi8 - dLi8[far]) < 1e-3).sum())} site) · its <100> NBs at {sorted(nb)}")
            pl8 = perms(L, Li, d8, st8)
            pl4 = perms(L, Li, d4b, st4)
            plS8 = perms(L, S, d8, st8)
            others = [i for i in range(len(Li)) if i != 0]
            out8 = [i for i in others if i not in set(first8)]
            out4 = [i for i in range(len(Li)) if i not in set(first4)]
            r = {}
            r["Zr8c+3V"] = (burnside(pl8, others, 3), brute_subsets(pl8, others, 3))
            r["Zr8c+3V outside 1st"] = (burnside(pl8, out8, 3), brute_subsets(pl8, out8, 3))
            r["Zr4b+4V"] = (burnside(pl4, list(range(len(Li))), 4), brute_subsets(pl4, list(range(len(Li))), 4))
            r["Zr4b+4V outside 1st"] = (burnside(pl4, out4, 4), None)
            r["M5+_8c+4V"] = (burnside(pl8, others, 4), None)
            r["M5+_4b+5V"] = (burnside(pl4, list(range(len(Li))), 5), None)
            for kk, (b, bf) in r.items():
                print(f"  orbits {kk:>22}: Burnside {b:,}" + (f" · brute {bf[0]:,} of raw {bf[1]:,}" if bf else ""))
            # Cu_Li + I_S + V_Li: pairs (S site, Li site != Cu) under the 8c stabiliser
            codes = set()
            for s in range(len(S)):
                for v in others:
                    codes.add(min((int(ps[s]), int(pv[v])) for ps, pv in zip(plS8, pl8)))
            print(f"  orbits Cu_Li+I_S+V_Li: brute {len(codes)} of raw {len(S)*len(others)}")
            # Cu/I 'far from both' metrics
            dSCu = mic(L, Linv, S - d8)
            for dci in sorted({round(x, 3) for x in dSCu}):
                cand = np.where(np.abs(dSCu - dci) < 1e-3)[0]
                orbit_reps = sorted({min(int(ps[s]) for ps in plS8) for s in cand})
                for s in orbit_reps:
                    dI = mic(L, Linv, Li - S[s]); dC = dLi8
                    mm = np.minimum(dI, dC); sm = dI + dC
                    mm[0] = sm[0] = -1
                    A = set(np.where(np.abs(mm - mm.max()) < 1e-3)[0]); Bs = set(np.where(np.abs(sm - sm.max()) < 1e-3)[0])
                    c1 = set(np.where(np.abs(dC - A_CONV / 2) < 1e-3)[0]); i1 = set(np.where(np.abs(dI - math.sqrt(3) / 4 * A_CONV) < 1e-3)[0]) - {0}
                    print(f"  Cu-I {dci:.3f} A (orbit rep S{s}): |Cu1| {len(c1)} |I1| {len(i1)} overlap {len(c1 & i1)} · "
                          f"max-min {mm.max():.3f} A x{len(A)} · max-sum {sm.max():.3f} A x{len(Bs)} · shared {len(A & Bs)}")
    kT = 8.617333262e-5 * 773
    print(f"=== arithmetic · kT(773 K) = {kT:.5f} eV ===")
    for x, lab in ((1/54, 'cation 1/54'), (1/27, 'anion 1/27'), (1/128, 'cation 1/128'), (1/64, 'anion 1/64')):
        print(f"  kT ln(1/x) {lab}: {kT*math.log(1/x):.4f} eV")
    print(f"  Zr + 3 free V (mass action, x_V = 3x): {kT*(math.log(54) + 3*math.log(18)):.4f} eV · Cu + I + V free: {kT*(2*math.log(54)+math.log(27)):.4f} eV")
    V3 = 27 * V_PRIM
    for B in (40.0,):
        for P in (0.5, 1.0, 1.5, 2.0):
            print(f"  dE_V = -P^2 V/(2B) at P {P} GPa, B {B} GPa, V {V3:.1f} A^3: {-(P**2)*V3/(2*B)*6.241509e-3*1000:.1f} meV")
    print(f"  15 meV/atom x 81 atoms = {0.015*81:.3f} eV per cell")
    Bsup = np.eye(3) / 3
    for q, lab in (((0, 0, 0), 'Gamma-only'), ((0.5, 0, 0.5), 'half-step in B (2x2x2 mesh point)')):
        print(f"  supercell k {lab}: unfolds to primitive k with components (q_i + n)/3 -> X=(1/2,0,1/2) reachable: "
              f"{all(abs(((qi + nn) / 3) % 1 - xi) < 1e-9 for qi, xi, nn in zip(q, (0.5, 0, 0.5), (1, 0, 1)))}")

if __name__ == "__main__":
    main()
