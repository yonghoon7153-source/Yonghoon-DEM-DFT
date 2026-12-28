"""고친 뒤의 4 단 표 (어긋남 두 쪽) 를 판정 쪽 검산이 적분으로 구한 담는 비율과 견준다. 세는 기준은 규칙대로 — 그 쪽 부호에서 문장이 나오는 몫이 5 % 이상인 줄만.
사용: rung4_vs_exact.py <c3_20261228 폴더>"""
import csv
import sys

B = sys.argv[1]
f = lambda s: float(s) if s not in ("", None) else None
ex = list(csv.DictReader(open(f"{B}/verify_judge/out/c3c_cover_exact.csv", encoding="utf-8")))
cells = list(csv.DictReader(open(f"{B}/tables/c3c_cells.csv", encoding="utf-8")))
diff, near = [], []
for c in cells:
    xs = [(f(r["cover_" + s]), r["id"], s) for r in ex if (r["app"], r["soc"], r["noise"], r["t1"], r["t2"]) == (c["app"], c["soc"], c["noise"], c["t1"], c["t2"])
          for s in ("against", "toward") if (f(r["share_" + s]) or 0) >= 0.05 and f(r["cover_" + s]) is not None]
    lo = min(xs) if xs else (None, None, None)
    exact = bool(xs) and lo[0] >= 0.90
    if str(exact) != c["rung4"]:
        diff.append((c["app"], c["soc"], c["noise"], f"t1 {c['t1']} t2 {c['t2']}", "표", c["rung4"], c["min_cover"], "적분", lo))
    if lo[0] is not None and c["min_cover"] not in ("", None):
        near.append((abs(float(c["min_cover"]) - lo[0]), c["app"], c["soc"], c["noise"], c["t1"], c["t2"]))
print(f"칸 {len(cells)} · 4 단이 선 칸 (표) {sum(c['rung4'] == 'True' for c in cells)} · 가장 낮은 담는 비율의 가장 큰 차 {max(near)[0]:.4f} · 판정이 다른 칸 {len(diff)}")
for d in diff:
    print("  ", *d)
