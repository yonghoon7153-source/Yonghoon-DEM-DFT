"""반대 시험 (틀린 경계 ±0.3 · ±0.7 로 묶으면 결과가 갈려야 한다) + 옮겨진 점에서 184 / 185 의 경계."""
import json
from collections import defaultdict, Counter
from pathlib import Path
B = Path("/home/user/Yonghoon-DEM-DFT/bms-balancing")
pa = json.loads((B / "evidence/reil_c4a_20261208/run/STORE_A.json").read_bytes())["phase_a"]
BOX = {"A0": ((0.6, 0.5, 0.005, 0.0), (1.1, 1.1, 0.5, 1.0)), "A1": ((0.3, 0.3, -0.5, -0.5), (1.5, 1.5, 1.5, 1.5))}
BOX["A2"] = BOX["A1"]
def q(x, reg, t):
    lo, hi = BOX[reg]
    return tuple(-1 if (v - (a + b) / 2) / ((b - a) / 2) <= -t else (1 if (v - (a + b) / 2) / ((b - a) / 2) >= t else 0) for v, a, b in zip(x, lo, hi))
def pt(x, reg):
    lo, hi = BOX[reg]
    return [(a + b) / 2 + k * (b - a) / 2 for k, a, b in zip(q(x, reg, 0.5), lo, hi)]
def ln(r):
    tb = (r.get("error") or {}).get("traceback") or []
    m = [int(f.split(":")[1]) for f in tb if isinstance(f, str) and f.startswith("util_LFP.py:")]
    return m[-1] if m else None
def oc(r):
    x = r.get("x")
    return (r.get("termination"), r.get("n_eval"), None if x is None else tuple(round(float(v), 12) for v in x), ln(r))
for t in (0.3, 0.5, 0.7):
    diff = 0
    for unit, rs in pa.items():
        reg = unit.split("|")[1]
        g = defaultdict(set)
        for r in rs:
            g[q(r["x0"], reg, t)].add(oc(r))
        diff += sum(1 for s in g.values() if len(s) > 1)
    print(f"threshold ±{t}: groups with differing outcomes = {diff}")
first_ok, f184, f185 = [], [], []
for unit, rs in pa.items():
    reg = unit.split("|")[1]
    for r in rs:
        p = pt(r["x0"], reg)
        rP, rN = p[2] / p[0], p[3] / p[1]
        if r.get("termination") == "solver_error" and r.get("n_eval") == 1:
            (f184 if ln(r) == 184 else f185).append((rP, rN, tuple(round(v, 3) for v in p)))
        else:
            first_ok.append((rP, rN))
print("first-eval OK at moved start: max d_P/m_P = %.4f · max d_N/m_N = %.4f" % (max(a for a, _ in first_ok), max(b for _, b in first_ok)))
print("first-eval fail @184 at moved start: min d_P/m_P = %.4f" % min(a for a, _, _ in f184), "· points", sorted(Counter(p for _, _, p in f184).items())[:6])
print("first-eval fail @185 at moved start: min d_N/m_N = %.4f · max d_P/m_P = %.4f" % (min(b for _, b, _ in f185), max(a for a, _, _ in f185)), "· points", sorted(Counter(p for _, _, p in f185).items())[:6])
