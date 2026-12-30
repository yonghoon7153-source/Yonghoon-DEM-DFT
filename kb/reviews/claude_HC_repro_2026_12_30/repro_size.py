"""HC 두 회신이 짚은 것 가운데 1 단계 원자료로 다시 셀 수 있는 것 — 에너지는 찍지 않고 이름과 크기의 갈래만 찍는다.
  python3 -B kb/reviews/claude_HC_repro_2026_12_30/repro_size.py"""
import collections, itertools, math, os, re, sys, types
import numpy as np
R = os.environ.get("HC_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); os.chdir(R); sys.path.insert(0, os.path.join(R, "tools/doping"))
import li2s_stage1 as T
a = types.SimpleNamespace(expect_seal="0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe", expect_plan=None, cmd="read", manifest=None)
for k in ("shard", "run", "raw", "out", "selftest"): setattr(a, k, None)
ctx, src, plan = T._open(a); run = T.load_raw(ctx, src, plan, "db/raw/li2s_cathode_doping_stage1_2026_12_28/kgy_END_0")
TOP = ["Zn_8c", "Al_8c", "Ga_8c", "Mg_8c", "Cl_4a", "Br_4a"]; name = lambda k: k.split("_")[0]; TIE = 0.05
en = lambda r: r["energy"]["value"] if isinstance(r["energy"], dict) else r["energy"]
def terms(k, n):
    e2, e3 = run.e2(k, n)["E2"]["value"], run.e3(k, n)
    return -e2, e3["E3_far_KRA"]["value"], e3["E3_escape_min"]["value"] if e3["escape_present"] else None
V = {n: {k: terms(k, n) for k in TOP} for n in (3, 4)}
key = {n: {k: max(b + f, x if x is not None else -9) for k, (b, f, x) in V[n].items()} for n in V}

print("1 어느 셀에서 갈리는 짝인가 (0.05 eV 를 넘는 짝)")
for lab, S5 in (("다섯", TOP[:5]), ("여섯", TOP)):
    P = list(itertools.combinations(S5, 2)); d = lambda n, p: key[n][p[0]] - key[n][p[1]]
    s = {n: {p for p in P if abs(d(n, p)) > TIE} for n in (3, 4)}
    print(f"  {lab}: 짝 {len(P)} · 3×3×3 {len(s[3])} · 4×4×4 {len(s[4])} · 둘 다 {len(s[3] & s[4])} · 둘 다 갈리면서 뒤집힘 {sum(d(3, p) * d(4, p) < 0 for p in s[3] & s[4])}")
    print("    4×4×4 에서만:", " ".join(f"{name(x)}–{name(y)}" for x, y in sorted(s[4] - s[3])), "| 3×3×3 에서만:", " ".join(f"{name(x)}–{name(y)}" for x, y in sorted(s[3] - s[4])))

print("2 층 (1.0 eV) 을 4×4×4 의 E1 로 다시 세면")
for k in run.rows:
    if f"cs:{k}@4" not in run.rec: continue
    e3, e4 = run.e1(k)["E1_corr"].get("value"), run.e1(k, 4)["E1_corr"].get("value")
    if e3 is None or e4 is None: continue
    if (e3 > 1.0) != (e4 > 1.0) or abs(e4 - 1.0) < 0.05: print(f"  {name(k):3s} 3×3×3 {'위' if e3 > 1 else '아래'} → 4×4×4 {'위' if e4 > 1 else '아래'} · 4×4×4 에서 선까지 {'<0.02' if abs(e4 - 1) < .02 else '<0.05'} eV · 3×3×3 에서 선까지 {'<0.02' if abs(e3 - 1) < .02 else '<0.05' if abs(e3 - 1) < .05 else '<0.10' if abs(e3 - 1) < .1 else '<0.20'} eV")
near = [name(k) + ("" if run.e1(k)["E1_corr"]["value"] < 1 else "↑") for k in run.rows if run.e1(k)["E1_corr"].get("value") is not None and abs(run.e1(k)["E1_corr"]["value"] - 1.0) < 0.15]
print("  3×3×3 에서 선까지 0.15 eV (R3 의 허용 차) 안:", " ".join(near), "(↑ = 선 위)")

print("3 열쇠에서 결합 (−E2) 의 몫")
for n in (3, 4):
    b, f, t = (np.array([x for x in col]) for col in (([V[n][k][0] for k in TOP]), ([V[n][k][1] for k in TOP]), ([key[n][k] for k in TOP])))
    print(f"  {n}×{n}×{n}: 분산의 {100 * np.cov(b, t, bias=True)[0, 1] / t.var():.1f} % · 탈출 항이 열쇠를 정한 도펀트 {sum(V[n][k][2] is not None and V[n][k][2] > V[n][k][0] + V[n][k][1] for k in TOP)}")
def groups(d):
    g = []
    for k in sorted(d, key=lambda k: (d[k], k)):
        if g and d[k] - d[g[-1][0]] < TIE: g[-1].append(k)
        else: g.append([k])
    return g
KV = {k: run.rows[k]["kv"] for k in TOP}; E1 = {k: run.e1_used(k)["E1_corr"]["value"] for k in TOP}
order = lambda d: [k for g in groups(d) for k in sorted(g, key=lambda k: (-KV[k], E1[k], name(k)))]
show = lambda d: " ".join("[" + " ".join(name(k) for k in sorted(g, key=lambda k: d[k])) + "]" for g in groups(d))
kT = lambda T_: 8.617333e-5 * T_
print("4 다른 열쇠로 세면 (4×4×4) — 묶음 (앞 묶음의 첫째에서 0.05 eV 안) 과 앞의 다섯")
alt = {"등록한 열쇠": key[4], "−E2 만": {k: V[4][k][0] for k in TOP}, "−E2/2 + 먼 홉 (묽은 쪽의 겉보기 활성화 에너지)": {k: V[4][k][0] / 2 + V[4][k][1] for k in TOP},
       "탈출만 (공공이 덫 사이로 겹칠 때)": {k: V[4][k][2] if V[4][k][2] is not None else 0.0 for k in TOP}}
for T_ in (773,): alt[f"−E2/2 + 먼 홉 + E1/2·(300/{T_}) (녹는 양까지 · 300 K 눈금)"] = {k: V[4][k][0] / 2 + V[4][k][1] + E1[k] / 2 * 300 / T_ for k in TOP}
for lab, d in alt.items(): print(f"  {lab}: {show(d)} · 값의 차례 {' < '.join(name(k) for k in sorted(d, key=d.get))} · 등록한 묶음 규칙의 앞 다섯 {' '.join(name(k) for k in order(d)[:5])}")
print("  등록한 열쇠의 묶음 3×3×3:", show(key[3]), "| −E2 만 3×3×3:", show({k: V[3][k][0] for k in TOP}))
