"""REIL-COBYQA-START-v1 회신의 새 셈을 우리 쪽에서 따로 다시 셈 — 커밋된 STORE_A · C5 ROWS · P0_RESULT 만 읽음 (util · COBYQA · 저장소 코드 실행 0).
모형: COBYQA (scale True) 의 시작점 옮김 (models.py :45–67) + 첫 보간점 2n+1 (:70–90 · 평가 순서 k = 0..2n) + util 빈 조각 조건 m · q_max − d ≤ 0 (PE 먼저 · 184 → NE · 185)."""
import json
from collections import Counter, defaultdict
from pathlib import Path

B = Path("/home/user/Yonghoon-DEM-DFT/bms-balancing")
p0 = json.loads((B / "evidence/reil_p0_20261006/P0_RESULT.json").read_bytes())
QP, QN = float(p0["max_q"]["float"]), float(p0["q_NE_hc_max_record_only"])
BOX = {"A0": ((0.6, 0.5, 0.005, 0.0), (1.1, 1.1, 0.5, 1.0)), "A1": ((0.3, 0.3, -0.5, -0.5), (1.5, 1.5, 1.5, 1.5))}
BOX["A2"] = BOX["A1"]


def move(x0, reg, r):
    lo, hi = BOX[reg]
    s = [(v - (a + b) / 2) / ((b - a) / 2) for v, a, b in zip(x0, lo, hi)]
    vxl = [v <= -1 + r / 2 for v in s]
    s = [-1.0 if f else (min(-1 + r, 1.0) if v <= -1 + r else v) for v, f in zip(s, vxl)]
    vxu = [v >= 1 - r / 2 for v in s]
    s = [1.0 if f else (max(1 - r, -1.0) if v >= 1 - r else v) for v, f in zip(s, vxu)]
    return s, vxl, vxu


def init_points(s, vxl, vxu, r):
    n = len(s)
    pts = [list(s)]
    for k in range(n):
        p = list(s); p[k] += -r if vxu[k] else r; pts.append(p)
    for k in range(n):
        p = list(s); p[k] += 2 * r if vxl[k] else (-2 * r if vxu[k] else -r); pts.append(p)
    return pts


def unscale(p, reg):
    lo, hi = BOX[reg]
    return [(a + b) / 2 + v * (b - a) / 2 for v, a, b in zip(p, lo, hi)]


def fail_line(x):
    mP, mN, dP, dN = x
    if mP * QP - dP <= 0:
        return 184
    if mN * QN - dN <= 0:
        return 185
    return None


def predict(x0, reg, r):
    s, vxl, vxu = move(x0, reg, r)
    for k, p in enumerate(init_points(s, vxl, vxu, r)):
        ln = fail_line(unscale(p, reg))
        if ln:
            return k + 1, ln
    return None


def util_line(r):
    tb = (r.get("error") or {}).get("traceback") or []
    m = [int(f.split(":")[1]) for f in tb if isinstance(f, str) and f.startswith("util_LFP.py:")]
    return m[-1] if m else None


pa = json.loads((B / "evidence/reil_c4a_20261208/run/STORE_A.json").read_bytes())["phase_a"]
print(f"q_max PE {QP!r} · NE {QN!r}")
# (a) 처음 9 평가 예측 — J_V A1 · A2
ok = bad = 0; tab = Counter()
for unit, rs in pa.items():
    obj, reg, _ = unit.split("|")
    if not (obj == "J_V" and reg in ("A1", "A2")):
        continue
    for r in rs:
        pr = predict(r["x0"], reg, 1.0)
        actual = (r["n_eval"], util_line(r)) if (r.get("termination") == "solver_error" and r["n_eval"] <= 9) else None
        if pr is None:
            good = actual is None and r["n_eval"] >= 10
            tab["survive init-9"] += 1
        else:
            good = actual == pr
            tab[f"n_eval {pr[0]} @{pr[1]}"] += 1
        ok += good; bad += (not good)
print("(a) init-9 prediction J_V A1/A2:", ok, "match ·", bad, "mismatch ·", dict(sorted(tab.items())))
raw = sum(1 for u, rs in pa.items() if u.startswith("J_V|A1") or u.startswith("J_V|A2") for r in rs if fail_line(r["x0"]))
print("    raw x0 would fail at first eval:", raw, "/ 2816")
# (b) seed 0 · 1 의 옮겨진 점
for unit in ("J_V|A0|0", "J_V|A1|0"):
    reg = unit.split("|")[1]
    by = defaultdict(set)
    for r in pa[unit]:
        by[r["seed"]].add(tuple(move(r["x0"], reg, 1.0)[0]))
    s0, s1 = by[0], by[1]
    print(f"(b) {unit}: seed0 {len(s0)} · seed1 {len(s1)} · overlap {len(s0 & s1)} · union {len(s0 | s1)}")
# (c) 고유 유효 해
uniq = defaultdict(list)
for unit, rs in pa.items():
    obj, reg, _ = unit.split("|")
    v = [r for r in rs if r.get("witness") == "valid"]
    d = {tuple(round(float(a), 12) for a in r["x"]) for r in v}
    uniq[f"{obj}|{reg}"].append((len(v), len(d)))
print("(c) valid / distinct valid x per unit (min–max):", {k: (min(a for a, _ in v), max(a for a, _ in v), min(b for _, b in v), max(b for _, b in v)) for k, v in sorted(uniq.items())})
# (d) C5 시범
c5 = json.loads((B / "evidence/reil_c5_pilot_20261006/ROWS.json").read_bytes())
g = defaultdict(list)
for r in c5:
    g[tuple(move(r["x0"], "A0", 1.0)[0])].append(r)
sig = lambda r: (r.get("termination"), r.get("n_eval"), r.get("nfev"), None if r.get("x") is None else tuple(float(a) for a in r["x"]), r.get("fun"))
multi = [m for m in g.values() if len(m) > 1]
same = sum(1 for m in multi if len({sig(r) for r in m}) == 1)
hist = Counter(len(m) for m in g.values())
big = max(g.items(), key=lambda kv: len(kv[1]))
ev = [r["n_eval"] for r in c5]
evu = [m[0]["n_eval"] for m in g.values()]
print(f"(d) C5: rows {len(c5)} · moved points {len(g)} · multi groups {len(multi)} identical {same} · duplicates {len(c5) - len(g)} · size hist {dict(sorted(hist.items()))} · "
      f"largest {big[0]} × {len(big[1])} (n_eval {big[1][0]['n_eval']}) · mean n_eval {sum(ev) / len(ev):.2f} → per moved point {sum(evu) / len(evu):.2f}")
# (e) r 표 — A1 · A2 배열 (J_V|A1|0 의 x0 128)
for reg_unit in ("J_V|A0|0", "J_V|A1|0"):
    reg = reg_unit.split("|")[1]
    x0s = [r["x0"] for r in pa[reg_unit]]
    for rr in (1.0, 0.5, 0.25, 0.2, 0.1, 0.05):
        mv = [move(x, reg, rr)[0] for x in x0s]
        sc = [[(v - (a + b) / 2) / ((b - a) / 2) for v, a, b in zip(x, *BOX[reg])] for x in x0s]
        unmoved = sum(1 for m, s in zip(mv, sc) if all(abs(a - b) < 1e-15 for a, b in zip(m, s)))
        e1 = sum(1 for x in x0s if (predict(x, reg, rr) or (0,))[0] == 1)
        e9 = sum(1 for x in x0s if predict(x, reg, rr) is not None)
        print(f"(e) {reg} r={rr}: distinct x_base {len({tuple(m) for m in mv})} · unmoved {unmoved} · eval1 err {e1} · init9 err {e9}")
