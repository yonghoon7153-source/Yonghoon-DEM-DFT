"""Independent reading of the TEXT (tables parsed from the Markdown file itself) against v2_check rules."""
import re, sys, itertools
from fractions import Fraction as F
sys.path.insert(0, sys.argv[1] + "/v2_check")
import famdiag_rules_v2 as r
doc = open(sys.argv[1] + "/preregistration_draft_v2.md", encoding="utf-8").read().split("\n")

# ---- (i) the 25-cell table, read from the document --------------------------------------------
i0 = next(i for i, l in enumerate(doc) if l.startswith("| `d(1/3)`"))
rows = [[c.strip() for c in l.strip().strip("|").split(" | ")] for l in doc[i0 + 2:i0 + 7]]
assert len(rows) == 5 and all(len(x) == 6 for x in rows), [len(x) for x in rows]
T, H = F(1, 40), F(1, 20)
def cell(d):               # column / row header text of the table
    if d <= -H: return 0
    if d <= -T: return 1
    if d < T: return 2
    if d < H: return 3
    return 4
def want_i(a, b):
    s = rows[cell(a)][1 + cell(b)]
    cls = "충족" if s.startswith("**`충족`") else "미충족" if s.startswith("**`미충족`") else "판단 불가" if s.startswith("판단 불가") else "?"
    return cls, ("부호 반전" in s)
e = [F(0), F(1, 10**12), -F(1, 10**12), F(1, 10**6), -F(1, 10**6), F(1, 600000), -F(1, 600000)]
vals = sorted({s * t + x for s in (1, -1) for t in (T, H) for x in e} | {F(0), F(3, 100), -F(3, 100), F(1, 10), -F(1, 10), F(581, 10000)})
bad = 0
for a, b in itertools.product(vals, repeat=2):
    got = r.class_i((a, b), (F(0), F(0)))
    w = want_i(a, b)
    if (got[0], "부호 반전" in got[1]) != w: bad += 1; print("(i) differs", float(a), float(b), got, w)
print("(i) table read from the document vs class_i: pairs", len(vals) ** 2, "different", bad)
bad = 0
for a, b in itertools.product(vals, repeat=2):
    got = r.class_i((F(0), F(0)), (a, b))
    want = "판단 불가" if abs(a) >= T or abs(b) >= T else "충족"
    bad += got[0] != want
print("(i) control line: pairs", len(vals) ** 2, "different", bad)

# ---- (iii) the ten rows, written again from the text (not from the module) ----------------------
def rows_iii(s, k, c2, c1):
    """s = (rep12, rep14, geo12, geo14, total) of s202, k = of s101, c2/c1 = contact signal -> row, class, tag column"""
    r12, r14, g12, g14, tot = s; q12, q14, h12, h14, _ = k
    if c2: return 1, "분리 불가", ""
    if abs(g12) >= T or abs(g14) >= T: return 2, "분리 불가", "구름 몫 큼"
    if abs(r12) < T and abs(r14) < T: return 3, "미충족", ""
    if r12 <= -T and r14 <= -T: return 4, "미충족", "rep 반대 부호"
    if not (r12 >= T and r14 >= T): return 5, "판단 불가", "rep 불분명"
    if tot < T: return 6, "판단 불가", "총차 작음"
    if c1 or abs(h12) >= T or abs(h14) >= T: return 7, "판단 불가", "대조 기준 아님"
    if abs(q12) < T and abs(q14) < T: return 8, "충족", ""
    if abs(q12) >= T and abs(q14) >= T and (q12 > 0) == (q14 > 0): return 9, "신호 · s202 고유 아님", ("대조 rep 부호 반대" if q12 < 0 else "")
    return 10, "판단 불가", ""
eps = F(1, 10**6)
v = [-F(1, 20), -T - eps, -T + eps, F(0), T - eps, T + eps, F(1, 20)]
def cells(rep12, g12, g14):
    o = F(1, 2)
    return {(12, 12): o, (14, 12): o + rep12, (12, 14): o + g12, (14, 14): o + rep12 + g14}
def five(c):
    return (c[14, 12] - c[12, 12], c[14, 14] - c[12, 14], c[12, 14] - c[12, 12], c[14, 14] - c[14, 12], c[14, 14] - c[12, 12])
near, deep = r.signal([F(0)] + [F(1)] * 15, [F(1)] * 16), r.signal([F(1)] * 16, [F(1)] * 16)
S = [cells(*x) for x in itertools.product(v, repeat=3)]
# control beds: one representative of each combination of (rep sign pair, geo size)
import collections
rep = {}
for c in S:
    f5 = five(c); key = tuple((x >= T) - (x <= -T) for x in f5[:4]); rep.setdefault(key, c)
print("s202 beds", len(S), "· control kinds", len(rep))
n = bad = tagbad = 0; hit = collections.Counter(); ex = {}
for c in S:
    for k in rep.values():
        for c2, c1 in itertools.product((0, 1), repeat=2):
            f2, f1 = (near if c2 else deep), (near if c1 else deep)
            row, cls, tag = rows_iii(five(c), five(k), c2, c1)
            got = r.one(r.class_iii(c, k, f2, f1)); tags = r.tags_iii(c, k, f1)
            n += 1; hit[row] += 1; bad += got != cls
            decided = [t for t in tags if t in ("구름 몫 큼", "rep 반대 부호", "rep 불분명", "총차 작음")]
            if decided != ([tag] if tag in ("구름 몫 큼", "rep 반대 부호", "rep 불분명", "총차 작음") else []):
                tagbad += 1; ex.setdefault((row, tuple(decided), tag), [float(x) for x in five(c)])
            if ("대조 rep 부호 반대" in tags) != (tag == "대조 rep 부호 반대"):
                ex.setdefault(("sign tag", row, tuple(tags)), [float(x) for x in five(c)] + [float(x) for x in five(k)])
print("(iii) rows re-read from the text vs class_iii: inputs", n, "· class different", bad, "· rows hit", dict(hit))
print("(iii) tag column differs from the row that decided:", tagbad)
for a, b in ex.items(): print("   e.g.", a, b)
