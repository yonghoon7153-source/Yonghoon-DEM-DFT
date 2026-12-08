"""가설 시험 — COBYQA (scale=True · initial_tr_radius=1.0) 가 첫 평가 전에 x0 의 좌표마다 {하한 · 중앙 · 상한} 으로 옮긴다면,
같은 unit 안에서 옮겨진 점이 같은 run 들은 결과 (n_eval · 종료 · 최종 x · 값 · 오류 행) 가 같아야 한다. 커밋된 STORE_A 만 읽음 · 실행 0."""
import json
from collections import defaultdict, Counter
from pathlib import Path
B = Path("/home/user/Yonghoon-DEM-DFT/bms-balancing")
pa = json.loads((B / "evidence/reil_c4a_20261208/run/STORE_A.json").read_bytes())["phase_a"]
BOX = {"A0": ((0.6, 0.5, 0.005, 0.0), (1.1, 1.1, 0.5, 1.0)), "A1": ((0.3, 0.3, -0.5, -0.5), (1.5, 1.5, 1.5, 1.5))}
BOX["A2"] = BOX["A1"]
def snap(x, reg):
    lo, hi = BOX[reg]
    out = []
    for v, a, b in zip(x, lo, hi):
        s = (v - (a + b) / 2) / ((b - a) / 2)
        out.append(-1 if s <= -0.5 else (1 if s >= 0.5 else 0))
    return tuple(out)
def ln(r):
    tb = (r.get("error") or {}).get("traceback") or []
    m = [int(f.split(":")[1]) for f in tb if isinstance(f, str) and f.startswith("util_LFP.py:")]
    return m[-1] if m else None
def outcome(r):
    x = r.get("x")
    return (r.get("termination"), r.get("n_eval"), None if x is None else tuple(round(float(v), 12) for v in x),
            None if r.get("value") is None else round(float(r["value"]), 12), ln(r))
tot_groups = multi = consistent = 0
bad = []
distinct = Counter()
for unit, rs in pa.items():
    reg = unit.split("|")[1]
    g = defaultdict(list)
    for r in rs:
        g[snap(r["x0"], reg)].append(r)
    distinct[len(g)] += 1
    for key, members in g.items():
        tot_groups += 1
        if len(members) > 1:
            multi += 1
            outs = {outcome(r) for r in members}
            if len(outs) == 1:
                consistent += 1
            else:
                bad.append((unit, key, len(members), len(outs)))
print("units", len(pa), "· distinct snapped starts per unit:", dict(sorted(distinct.items())))
print("groups", tot_groups, "· groups with ≥2 runs", multi, "· identical outcome within group", consistent, "· differing", len(bad))
for b in bad[:8]:
    print("  differ:", b)
# 대조: 옮김 없이 (raw x0) 결과가 같은 run 쌍이 있는가 — 같은 unit 안 서로 다른 x0 인데 결과가 완전히 같은 쌍 수
same_pairs = 0
for unit, rs in pa.items():
    c = Counter(outcome(r) for r in rs if r.get("termination") != "solver_error")
    same_pairs += sum(v - 1 for v in c.values() if v > 1)
print("converged runs whose full outcome duplicates another run in the same unit:", same_pairs)
