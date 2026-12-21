"""Power of the v2 procedure on my own synthetic beds with ONE planted cause of the observed size (s202 +0.0581, s101 -0.0020).
Everything about the real beds is unknown; the nuisance levels are swept, never read from any run.
Classes come from the authors' own reference rules (famdiag_rules_v2), not from a rewrite."""
import sys, numpy as np
from fractions import Fraction as F
sys.path.insert(0, sys.argv[1] + "/v2_check"); sys.path.insert(0, ".")
import famdiag_rules_v2 as r, mybeds as mb
rng = np.random.default_rng(20261221)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 400
TOPS = sys.argv[3] if len(sys.argv) > 3 else "flat"          # flat = AM tops flattened under the lid · above = undeformed, part of the mass above the lid
flat = (lambda z, w=.04: (z + np.sqrt(z * z + w * w)) / 2) if TOPS == "flat" else (lambda z: z)
PH, SE12 = mb.se_table(12); _, SE14 = mb.se_table(14); SE = {12: SE12, 14: SE14}

def shares(g12, g14, fill, p12, p14):
    """four cells for arrays of beds: g?? (n, grains) rigid gaps of the 12c / 14c cloud; NaN = no grain"""
    out = {}
    for c, g in ((12, g12), (14, g14)):
        d, k, m = mb.am_layers(c); z = flat(np.nan_to_num(g, nan=9.0)[..., None] + d)
        for v, p in ((12, p12), (14, p14)):
            am = (mb.weight(z, 1 / v, p[:, None, None]) * k * m).sum((1, 2)); out[v, c] = am / (am + fill * np.interp(p, PH, SE[v]))
    return out

def bed(n, lo, hi, sg):
    k = rng.integers(lo, hi + 1, n); g = rng.uniform(-.10, -.04, (n, 16)); g[np.arange(16)[None] >= k[:, None]] = np.nan
    e12, e14 = rng.normal(0, 1, (2, n, 16)) * sg
    # the lid itself stops at a slightly different height relative to all grains: common part of the same size
    c12, c14 = rng.normal(0, 1, (2, n, 1)) * sg
    return g + e12 + c12, g + e14 + c14, rng.uniform(.6, .95, n), rng.random(n), rng.random(n)

def force(s, f12):       # constant stress ratio, fitted on the 12c arm: static share -> force share of the 14c arm
    o = f12 / (1 - f12) * (1 - s[12, 12]) / s[12, 12]; x = o * s[14, 14] / (1 - s[14, 14]); return x / (1 + x)

def top(g, c):           # highest point of a grain (first layer, flattened); missing grain = deep
    return np.where(np.isnan(g), 1.0, flat(np.nan_to_num(g) + .25 / c))

def frames(mean, sf, end):       # stored 4-digit rows: first, 15, 30, 45, last
    x = mean + rng.normal(0, 1, 5) * sf; x[4] = end; return [int(round(v * 1e4)) for v in x]

def classify(i, cs, ck, gs, gk, prof, sf, sf1):
    """prof(u) = planted 14c - 12c difference at hold fraction u"""
    m2, m1 = .53, .8098
    u = {12: np.array([20, 300, 600, 900, 990]) / 990, 14: np.array([20, 300, 600, 900, 1155]) / 1155}
    a = frames(m2, sf, .5300); b = frames(m2 + np.array([prof(x) for x in u[14]]), sf, .5881)
    a1 = frames(m1, sf1, .8098); b1 = frames(m1 - .002, sf1, .8078)
    ci = r.class_i(r.diffs(a, b), r.diffs(a1, b1))[0]
    f, h = r.signal(*gs), r.signal(*gk)
    c2 = {k: float(v[i]) for k, v in cs.items()}; c1 = {k: float(v[i]) for k, v in ck.items()}
    return ci, r.one(r.class_ii(f, h)), r.one(r.class_iii(c2, c1, f, h)), r.tags_iii(c2, c1, h)

def tally(rows, right):
    n = len(rows); met = [tuple(q for q, x in zip(("i", "ii", "iii"), row[:3]) if x == r.MET) for row in rows]
    t = dict(right=sum(m == (right,) for m in met), both=sum(right in m and len(m) > 1 for m in met),
             wrong=sum(len(m) > 0 and right not in m for m in met), none=sum(len(m) == 0 for m in met))
    return {k: round(100 * v / n) for k, v in t.items()}, met

lev = {"조용함": (.002, .002), "보통": (.010, .006), "거침": (.030, .015)}      # (grain-lid gap noise per grid [um], frame noise of f)
print("beds per cell", N, "· AM tops:", TOPS)
if __name__ == "__main__":
    for name, (sg, sf) in lev.items():
        # ---- causes that leave the static layer alone except for nuisance
        for cause, right, prof in (("(iv) 응력 몫이 처음부터 다름 (지속)", None, lambda u: .0581), ("(iv) 유지 중 0 에서 고르게 자람", None, lambda u: .0581 * u)):
            g12, g14, fi, p, q = bed(N, 5, 9, sg); h12, h14, fk, p1, q1 = bed(N, 9, 14, sg)
            cs, ck = shares(g12, g14, fi, p, q), shares(h12, h14, fk, p1, q1)
            rows = [classify(i, cs, ck, (top(g12[i], 12), top(g14[i], 14)), (top(h12[i], 12), top(h14[i], 14)), prof, sf, sf) for i in range(N)]
            t, met = tally(rows, "x"); three = {k: round(100 * sum(x[2] == k for x in rows) / N) for k in (r.MET, r.NOT, r.UNK, r.INSEP, r.BOTH)}
            print("%s | %-34s | 이름 댐 없음 %3d %% · 틀린 이름 %3d %% | (iii) %s" % (name, cause, t["none"], t["wrong"], three), flush=True)
        # ---- time fluctuation: the jump is a k-sigma event of independent frames, same mean on both grids
        for ks in (1.0, 1.5, 2.0, 3.0):
            s = .0581 / (2 ** .5 * ks)
            g12, g14, fi, p, q = bed(N, 5, 9, sg); h12, h14, fk, p1, q1 = bed(N, 9, 14, sg)
            cs, ck = shares(g12, g14, fi, p, q), shares(h12, h14, fk, p1, q1)
            for lab, s1 in (("s101 도 같은 크기", s), ("s101 은 절반", s / 2)):
                rows = [classify(i, cs, ck, (top(g12[i], 12), top(g14[i], 14)), (top(h12[i], 12), top(h14[i], 14)), lambda u: 0.0, s, s1) for i in range(N)]
                t, met = tally(rows, "i")
                print("%s | (i) 시간 요동 · 도약 = %.1f 시그마 · %s | 맞음 %3d %% · 맞음+딴 이름 %d %% · 틀림 %d %% · 이름 없음 %3d %%" % (name, ks, lab, t["right"], t["both"], t["wrong"], t["none"]), flush=True)
        # ---- one AM grain touches the lid on 14c only
        for lo, hi in ((.12, .25), (.25, .50)):
            g12, g14, fi, p, q = bed(N, 5, 9, sg); h12, h14, fk, p1, q1 = bed(N, 9, 14, sg)
            g12 = g12.copy(); g12[:, 0] = rng.uniform(lo, hi, N) - .25 / 12 + rng.normal(0, 1, N) * sg   # highest point lo..hi um below the 12c lid
            cs, ck = shares(g12, g14, fi, p, q), shares(h12, h14, fk, p1, q1)
            for lab, prof in (("유지 전부터", lambda u: .0581), ("유지 끝 무렵", lambda u: .0581 if u > .8 else 0.0)):
                rows = [classify(i, cs, ck, (top(g12[i], 12), top(g14[i], 14)), (top(h12[i], 12), top(h14[i], 14)), prof, sf, sf) for i in range(N)]
                t, met = tally(rows, "ii")
                print("%s | (ii) AM 한 알 접촉 · 12c 에서 맨 위 점 %.2f–%.2f um · %s | 맞음 %3d %% · 맞음+딴 이름 %3d %% · 틀림 %3d %% · 이름 없음 %3d %%" % (name, lo, hi, lab, t["right"], t["both"], t["wrong"], t["none"]), flush=True)
        # ---- representation: identical rigid geometry (+ nuisance), force share follows the static share; keep beds that show the two observed jumps
        keep2, keep1, tries = [], [], 0
        while (len(keep2) < N or len(keep1) < N) and tries < 400:
            tries += 1
            B = bed(4000, 5, 9, sg); s = shares(*B); d = force(s, .53) - .53
            for i in np.flatnonzero(abs(d - .0581) < .006): keep2.append(([x[i] for x in B], {k: v[i] for k, v in s.items()}))
            B = bed(4000, 9, 14, sg); s = shares(*B); d = force(s, .8098) - .8098
            for i in np.flatnonzero(abs(d + .002) < .006): keep1.append(([x[i] for x in B], {k: v[i] for k, v in s.items()}))
        n = min(N, len(keep2), len(keep1)); rows = []
        for i in range(n):
            (b2, c2), (b1, c1) = keep2[i], keep1[i]
            rows.append(classify(0, {k: np.array([v]) for k, v in c2.items()}, {k: np.array([v]) for k, v in c1.items()}, (top(b2[0], 12), top(b2[1], 14)), (top(b1[0], 12), top(b1[1], 14)), lambda u: .0581, sf, sf))
        t, met = tally(rows, "iii"); three = {k: round(100 * sum(x[2] == k for x in rows) / max(n, 1)) for k in (r.MET, r.NOT, r.UNK, r.INSEP, r.BOTH)}
        pure = np.mean([abs(c[12, 14] - c[12, 12]) < .025 and abs(c[14, 14] - c[14, 12]) < .025 for _, c in keep2[:n]]) if n else 0
        print("%s | (iii) 표현 (힘 몫 = 정적 몫) · 두 시드의 관측 도약을 내는 침대 %d (시도 %d) | 맞음 %3d %% · 맞음+딴 이름 %d %% · 틀림 %d %% · 이름 없음 %3d %% | (iii) %s" % (name, n, 4000 * tries, t["right"], t["both"], t["wrong"], t["none"], three), flush=True)
