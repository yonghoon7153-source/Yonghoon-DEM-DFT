"""Li₂S 1 단계 순위를 읽은 뒤 스스로 해 본 확인 (HC 요청서의 3 절). 에너지는 찍지 않고 크기의 갈래만 찍는다.
  python3 -B kb/reviews/claude_HC_repro_2026_12_30/checks.py
① 열쇠 max(탈출, −E2 + 먼 홉) 에서 어느 항이 값을 정하나 ② 셀을 3×3×3 에서 4×4×4 로 키우면 열쇠와 차례가 바뀌나
③ 가장 낮은 배치 가까이에 다른 배치가 몇 개 있나 ④ 어느 짝이 비기나 ⑤ Mg 와 Zn 의 차이는 어느 상태에서 오나."""
import itertools, os, re, sys, types
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); os.chdir(R); sys.path.insert(0, os.path.join(R, "tools/doping"))
import li2s_stage1 as T
a = types.SimpleNamespace(expect_seal="0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe", expect_plan=None, cmd="read", manifest=None)
for k in ("shard", "run", "raw", "out", "selftest"): setattr(a, k, None)
ctx, src, plan = T._open(a); run = T.load_raw(ctx, src, plan, "db/raw/li2s_cathode_doping_stage1_2026_12_28/kgy_END_0")
TOP = ["Zn_8c", "Al_8c", "Ga_8c", "Mg_8c", "Cl_4a", "Br_4a"]; name = lambda k: k.split("_")[0]
EDGE = (0.02, 0.05, 0.10, 0.20)
def size(x):
    x = abs(x); lo = 0.0
    for e in EDGE:
        if x < e: return f"{lo:.2f}-{e:.2f}" if lo else f"<{e:.2f}"
        lo = e
    return f">{lo:.2f}"
sg = lambda x: ("+" if x > 0 else "-") + size(x)
en = lambda r: r["energy"]["value"] if isinstance(r["energy"], dict) else r["energy"]
def terms(k, n):
    e2, e3 = run.e2(k, n)["E2"]["value"], run.e3(k, n); far = e3["E3_far_KRA"]["value"]; esc = e3["E3_escape_min"]["value"] if e3["escape_present"] else None
    return esc, -e2 + far, -e2, far
V = {n: {k: terms(k, n) for k in TOP} for n in (3, 4)}; key = {n: {k: max(t[1], t[0] if t[0] is not None else t[1]) for k, t in V[n].items()} for n in V}
print("1 term that sets the key (4x4x4):"); [print("  ", name(k), "binding + far hop" if t[0] is None or t[1] > t[0] else "escape", "| escape term absent" if t[0] is None else f"| gap between the two terms {size(t[1]-t[0])} eV") for k, t in V[4].items()]
print("2 change of the key, 3x3x3 -> 4x4x4 (eV):"); [print("  ", name(k), "key", sg(key[4][k]-key[3][k]), "| binding", sg(V[4][k][2]-V[3][k][2]), "| far hop", sg(V[4][k][3]-V[3][k][3])) for k in TOP]
for n in (3, 4): print(f"  order by raw key, {n}x{n}x{n}:", " < ".join(name(k) for k in sorted(TOP, key=key[n].get)))
P = list(itertools.combinations(TOP, 2)); dk = lambda n, p: key[n][p[0]] - key[n][p[1]]
print("  pairs apart by more than 0.05 eV in both cells that reverse:", [f"{name(x)}-{name(y)}" for x, y in P if dk(3, (x, y))*dk(4, (x, y)) < 0 and min(abs(dk(3, (x, y))), abs(dk(4, (x, y)))) > 0.05] or "none")
print("3 other arrangements close to the lowest (3x3x3):"); E = {k: [] for k in TOP}
for t, r in run.rec.items():
    m = re.match(r"cfg:([A-Z][a-z]?_\w\w):", t)
    if m and m.group(1) in E and not r["moved"]: E[m.group(1)].append(en(r))
for k, v in E.items(): v.sort(); print("  ", name(k), "of", len(v), "| within 0.05 / 0.10 / 0.15 eV:", " / ".join(str(sum(x - v[0] < w for x in v[1:])) for w in (0.05, 0.10, 0.15)))
for n in (3, 4): print(f"4 ties (< 0.05 eV), {n}x{n}x{n}:", ", ".join(f"{name(x)}-{name(y)}" for x, y in P if abs(dk(n, (x, y))) < 0.05))
c3 = {e: en(next(r for t, r in run.rec.items() if t.startswith(f"cfg:{e}_8c:") and t.endswith("|" + o))) for e, o in (("Mg", "V28"), ("Zn", "V27"))}; c4 = {e: en(run.rec[f"cs:{e}_8c@4"]) for e in ("Mg", "Zn")}
r3 = {"Mg": en(run.rec["rel:Mg_8c@3:28"]), "Zn": en(run.rec["rel:Zn_8c@3:27"])}; r4 = {"Mg": en(run.rec["rel:Mg_8c@4:65"]), "Zn": en(run.rec["rel:Zn_8c@4:64"])}; d = lambda x: x["Mg"] - x["Zn"]
print("5 (Mg - Zn) energy difference, change with the cell: lowest arrangement", size(d(c4)-d(c3)), "| released state", size(d(r4)-d(r3)), "eV")
print("  released vacancy site, same for both:", run.rec["rel:Mg_8c@3:28"]["orbit"] == run.rec["rel:Zn_8c@3:27"]["orbit"] and run.rec["rel:Mg_8c@4:65"]["orbit"] == run.rec["rel:Zn_8c@4:64"]["orbit"])
