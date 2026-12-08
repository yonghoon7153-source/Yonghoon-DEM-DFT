"""fcc (a) 의 (hkl) 평면 격자 원시 셀 · 화학식 층 간격 · 알갱이 ≥ 20 Å 원자 수 · 180° 회전 Σ 검산 (구조 기하만)."""
import itertools, math, sys
import numpy as np
a = float(sys.argv[1]) if len(sys.argv) > 1 else 10.08
P = 0.5 * a * np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], float)      # fcc 원시 (화학식 1 = 13 원자)
V = abs(np.linalg.det(P))
def plane(hkl):
    n = np.array(hkl, float); n /= np.linalg.norm(n)
    vs = []
    for c in itertools.product(range(-4, 5), repeat=3):
        v = np.array(c) @ P
        if np.linalg.norm(v) > 1e-6 and abs(v @ n) < 1e-6:
            vs.append(v)
    vs.sort(key=np.linalg.norm)
    v1 = vs[0]; best = None
    for v in vs[1:]:
        ar = np.linalg.norm(np.cross(v1, v))
        if ar > 1e-6 and (best is None or ar < best[0] - 1e-9):
            best = (ar, v)
    ar, v2 = best
    ang = math.degrees(math.acos(abs(v1 @ v2) / np.linalg.norm(v1) / np.linalg.norm(v2)))
    d = V / ar
    return np.linalg.norm(v1), np.linalg.norm(v2), ang, ar, d
def sigma(axis):
    h = [abs(int(x)) for x in axis]; s = sum(x * x for x in h)
    while s % 2 == 0: s //= 2
    return s
print(f"a {a} Å · 원시 부피 {V:.1f} Å³ (화학식 1)")
for hkl in ((1, 1, 1), (1, 1, 2), (2, 1, 0), (1, 1, 0), (1, 0, 0)):
    l1, l2, ang, ar, d = plane(hkl)
    nfu = math.ceil(20.0 / d)
    print(f"({''.join(map(str, hkl))}) Σ(180°) {sigma(hkl):2d} · 셀 {l1:.2f} × {l2:.2f} Å · 사잇각 {ang:.1f}° · 넓이 {ar:.1f} Å² · 층 간격 {d:.3f} Å · "
          f"알갱이 ≥ 20 Å = {nfu} 층 ({nfu * d:.1f} Å) → 쌍결정 {2 * nfu * 13} 원자")
