"""주기 셀에 놓은 점전하만으로 본 셀 크기 효과 (agy P0-2 의 확인) — 우리 UMA 값은 쓰지도 찍지도 않는다. 도펀트 = +q, 공공 = −1, 유전율 하나로 가린다.
  python3 -B kb/reviews/claude_HC_repro_2026_12_30/repro_ewald.py"""
import itertools, math, os, re, sys, types
import numpy as np
R = os.environ.get("HC_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); os.chdir(R); sys.path.insert(0, os.path.join(R, "tools/doping"))
import li2s_stage1 as T
a = types.SimpleNamespace(expect_seal="0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe", expect_plan=None, cmd="read", manifest=None)
for k in ("shard", "run", "raw", "out", "selftest"): setattr(a, k, None)
ctx, src, plan = T._open(a); run = T.load_raw(ctx, src, plan, "db/raw/li2s_cathode_doping_stage1_2026_12_28/kgy_END_0")
KE = 14.399645                                                       # e²/(4πε₀) eV·Å
def psi(r, A, eta):
    """전하 1 의 주기 배열이 r 에 만드는 퍼텐셜 (바탕 전하로 중화) · r = 0 이면 자기 것을 뺀 값."""
    V, B = abs(np.linalg.det(A)), 2 * np.pi * np.linalg.inv(A).T; s, n = 0.0, range(-6, 7)
    for c in itertools.product(n, repeat=3):
        d = np.linalg.norm(r + np.array(c) @ A)
        if d > 1e-9: s += math.erfc(eta * d) / d
        if any(c):
            g = np.array(c) @ B; g2 = g @ g; s += 4 * np.pi / V * math.exp(-g2 / 4 / eta ** 2) / g2 * math.cos(g @ r)
    return s - math.pi / V / eta ** 2 - (2 * eta / math.sqrt(math.pi) if np.linalg.norm(r) < 1e-9 else 0.0)
def energy(q, X, A):
    """주기 셀 하나에 든 점전하들의 에너지 (eV · 유전율 1)."""
    eta = 1.8 / abs(np.linalg.det(A)) ** (1 / 3); e = 0.5 * sum(x * x for x in q) * psi(np.zeros(3), A, eta)
    return KE * (e + sum(q[i] * q[j] * psi(X[i] - X[j], A, eta) for i in range(len(q)) for j in range(i)))
a0 = 5.7; F = a0 / 2 * np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0.0]]); nacl = energy([1, -1], [np.zeros(3), np.full(3, a0 / 2)], F)
print(f"확인: NaCl 의 마델룽 상수 {-nacl * (a0 / 2) / KE:.4f} (알려진 값 1.7476)")
Q = {"Zn_8c": 1, "Mg_8c": 1, "Al_8c": 2, "Ga_8c": 2, "Cl_4a": 1, "Br_4a": 1}; EPS = (6.0, 10.0, 14.0)
def points(k, n, V):
    f = run.sys(k, n).fam; c = f.cell; u = ctx["a_uma"] / 4.0
    return [Q[k]] + [-1] * len(V), [np.asarray(f.p0, float) * u] + [np.asarray(c.Li[i], float) * u for i in V], np.asarray(c.L, float) * u
def images(k, n, v):
    """도펀트에서 공공까지 — 가까운 상부터 거리와 개수."""
    _, X, A = points(k, n, [v]); d = sorted(round(float(np.linalg.norm(X[1] - X[0] + np.array(c) @ A)), 3) for c in itertools.product(range(-2, 3), repeat=3))
    return [(x, d.count(x)) for x in sorted(set(d))[:3]]
def inf(q, X): return KE * sum(q[i] * q[j] / np.linalg.norm(X[i] - X[j]) for i in range(len(q)) for j in range(i))
def near(X, A):
    """공공을 도펀트에서 가장 가까운 상으로 옮긴다."""
    return [X[0]] + [min((x + np.array(c) @ A for c in itertools.product(range(-2, 3), repeat=3)), key=lambda y: np.linalg.norm(y - X[0])) for x in X[1:]]
en = lambda r: r["energy"]["value"]
print("1 C* 의 공공과 풀어낸 자리 — 도펀트까지의 거리 (Å × 개수 · 가까운 상부터)")
state = {}
for k in Q:
    for n in (3, 4):
        b = run.base(k, n); rel = [r for t, r in run.rec.items() if t.startswith(f"rel:{k}@{n}:") and r["state"] == "ok"]; r = min(rel, key=en); state[k, n] = (sorted(b["v"]), sorted(r["V"]), r)
        gone, new = set(b["v"]) - set(r["V"]), set(r["V"]) - set(b["v"])
        print(f"  {k[:2]} {n}×{n}×{n}: C* " + " · ".join(f"V{v} " + ", ".join(f"{d:.2f}×{m}" for d, m in images(k, n, v)[:2]) for v in b["v"]) + f" | 옮긴 것 V{sorted(gone)} → V{sorted(new)} " + ", ".join(f"{d:.2f}×{m}" for v in new for d, m in images(k, n, v)[:2]))
print("2 점전하만으로 본 결합 비용 (풀어낸 상태 − C*) 의 셀 크기 효과 (eV)")
print("  도펀트 | 3×3×3 → 4×4×4 의 변화, 유전율 14 · 10 · 6 | 4×4×4 에서 한없이 큰 셀까지 남은 것 (유전율 10) | 남은 몫")
for k in Q:
    b = {}
    for n in (3, 4):
        c, r, _ = state[k, n]; e = [energy(*points(k, n, v)) for v in (c, r)]; b[n] = e[1] - e[0]
    q, X, A = points(k, 4, state[k, 4][0]); X = near(X, A); lone = [i for i, v in enumerate(state[k, 4][0]) if v in set(state[k, 4][0]) - set(state[k, 4][1])][0] + 1
    keep = [i for i in range(len(q)) if i != lone]; binf = inf([q[i] for i in keep], [X[i] for i in keep]) - inf(q, X)
    print(f"  {k[:2]} | " + " · ".join(f"{(b[4] - b[3]) / e:+.3f}" for e in (14.0, 10.0, 6.0)) + f" | {(binf - b[4]) / 10:+.3f} | {100 * (binf - b[4]) / (binf - b[3]):.0f} %")
