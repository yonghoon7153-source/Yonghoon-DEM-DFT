"""구조만 본다 (relaxed_structures 의 격자 · 좌표) — 에너지 · sigma · bandgap 키는 읽지 않는다.
① 111_0.45 가 면내 반 이동 (a/2 · b/2 · (a+b)/2) 으로 자기 자신과 겹치나 (겹치면 156 원자 원시 셀)
② 열린 상태 (셀 경계 z=0 을 연다) 의 형식 전하 쌍극자 p_z/A (Li +1 · P +5 · S −2 · Cl −1) — 셀 c 안 데카르트 z 그대로
③ 알갱이 (z<c/2 · z≥c/2) 화학량론."""
import json, sys
import numpy as np
Q = {"Li": 1, "P": 5, "S": -2, "Cl": -1}
def load(p):
    d = json.load(open(p, encoding="utf-8"))["relaxed_structures"]
    L = np.array(d["lattice"]["matrix"], float)
    el = [s["species"][0]["element"] for s in d["sites"]]
    f = np.array([s["abc"] for s in d["sites"]], float)
    return L, el, f
def overlap(L, el, f, t, tol):
    g = (f + t) % 1.0
    worst = 0.0
    for e in set(el):
        A = f[[i for i, x in enumerate(el) if x == e]]; B = g[[i for i, x in enumerate(el) if x == e]]
        dd = B[:, None, :] - A[None, :, :]; dd -= np.round(dd)
        r = np.linalg.norm(dd @ L, axis=2).min(axis=1)
        worst = max(worst, r.max())
    return worst
for name in sys.argv[2:]:
    L, el, f = load(f"{sys.argv[1]}/{name}.json")
    A = np.linalg.norm(np.cross(L[0], L[1])); c = L[2, 2]
    z = (f[:, 2] % 1.0) * c
    q = np.array([Q[e] for e in el], float)
    pz = float((q * z).sum())
    cnt = lambda m: {e: sum(1 for i, x in enumerate(el) if x == e and m[i]) for e in ("Li", "P", "S", "Cl")}
    lo = z < c / 2
    print(f"{name}: N {len(el)} · A {A:.3f} Å² · c {c:.3f} Å · 전하 합 {q.sum():+.0f} · 열린 상태 p_z/A {pz / A:+.4f} e/Å")
    print(f"   아래 알갱이 {cnt(lo)} · 위 {cnt(~lo)}")
    for lab, t in (("a/2", (0.5, 0, 0)), ("b/2", (0, 0.5, 0)), ("(a+b)/2", (0.5, 0.5, 0))):
        print(f"   면내 이동 {lab:8s} 겹침 최악 {overlap(L, el, f, np.array(t), 0.1):.3f} Å")
