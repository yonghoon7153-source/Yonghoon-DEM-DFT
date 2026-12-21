"""Hand-solvable inputs through the authors' reference rules."""
import sys
from fractions import Fraction as F
sys.path.insert(0, sys.argv[1] + "/v2_check"); import famdiag_rules_v2 as r
deep = [1.0] * 16
def run(lab, g2=(deep, deep), g1=(deep, deep), c2=(.5, .5, .5, .5), c1=(.5, .5, .5, .5), mid2=((5300,) * 3, (5300,) * 3), same=None):
    """cells in the order S(12;12) S(14;12) S(12;14) S(14;14)"""
    k = ((12, 12), (14, 12), (12, 14), (14, 14)); a, b = dict(zip(k, c2)), dict(zip(k, c1)); f, h = r.signal(*g2), r.signal(*g1)
    row = lambda m, e: [m[0]] + list(m) + [e]
    d = r.diffs(row(mid2[0], 5300), row(mid2[1], 5881)); i, t = r.class_i(d, r.diffs(row((8098,) * 3, 8098), row((8098,) * 3, 8078)), r.diffs(row(mid2[0], 5300), row(mid2[1], 5881), r.BREAKS))
    ii, iii = r.one(r.class_ii(f, h)), r.one(r.class_iii(a, b, f, h)); p = {q: round(float(v), 4) for q, v in r.parts(a).items()}
    tags = t + r.tags_ii(f, h) + r.tags_iii(a, b, h, same) + r.tags_both(i, iii)
    print("%-66s (i) %s | (ii) %s | (iii) %s | (iv) %s | 표지 %s | %s N_in %d N_out %d" % (lab, i, ii, iii, r.class_iv(i, ii, iii), tags, p, f.n_in, f.n_out))
g = lambda *x: list(x) + [1.0] * (16 - len(x))
run("H1 외톨이 점 하나: 알갱이 몸통 0.50 (두 격자) · 14c 에서 점 하나만 0.05", (g(.50), g(.05)))
run("H2 14c 에서 AM 이 떨어짐 0.00 → 0.30 · 정적 총차 −0.04", (g(0.0), g(.30)), c2=(.14, .14, .10, .10))
run("H3 한 알 들어오고 한 알 나감 (닿은 수 1 ↔ 1)", (g(0.0, .30), g(.30, 0.0)))
run("H4 유지 중 같음 + 한 알 접촉 → 두 부류", (g(.30), g(0.0)))
run("H4b 유지 중 같음 + 표현 신호 → 두 부류 + '모순 · 판단 불가'", c2=(.20, .23, .20, .23), same=[.03] * 4)
run("H5 표현이 도약 전부 (0.108 → 0.1329 · 응력 비 일정이면 f 0.5300 → 0.5881)", c2=(.108, .1329, .108, .1329), mid2=((5300,) * 3, (5881,) * 3))
run("H6 rep +0.030 가운데 격자 간격 몫 +0.0249 (83 %)", c2=(.20, .23, .20, .23), same=[.0249] * 4, mid2=((5300,) * 3, (5881,) * 3))
run("H7 유지 끝 무렵 AM 이 12c 에서 0.20 um 물러남 (접촉 사건)", (g(.20), g(0.0)), c2=(.14, .14, .18, .18))
run("H9 접촉 신호 + 큰 구름 몫 → 표의 첫 줄 표지는 '—'", (g(.30), g(0.0)), c2=(.10, .10, .15, .15))
run("H10 1 nm 차: 0.2500 um 은 '멀지 않음'", (g(.25), g(0.0)))
run("H11 0.099 → 0.251 um (이동 0.152)", (g(.251), g(.099)))
run("H12 0.101 → 1.000 um (이동 0.899)", (g(1.0), g(.101)))
