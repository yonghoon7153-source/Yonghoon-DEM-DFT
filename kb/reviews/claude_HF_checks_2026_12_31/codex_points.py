"""Codex 의 HF 회신이 짚은 것 가운데 결론에 닿는 넷을 우리 손으로 다시 본다 (리뷰어의 코드는 안 쓴다). python3 codex_points.py <저장소>
 1  G0 의 네 분자: 불소가 어느 탄소에 붙었나 (논문 = Zhang 2022 의 그림 S1: DFDMC CH2F/CH2F · TFDMC CHF2/CH2F)
 2  Na–FEC 의 C–F 고비 시작에서 이웃한 고리 결합 (c2) 이 이미 열려 있나
 3  염 [Na3(PF6)2]+ 의 둘째 P 쪽 P–F 에 고비 시작이 있나
 4  결합이 끊기는 장벽이 커서 어떤 전위에서도 1 s-1 에 못 닿는 가짜 분자가 판독에서 '먼저' 가 되나"""
import json, math, os, sys
R_ = os.path.abspath(sys.argv[1]); sys.dont_write_bytecode = True; sys.path.insert(0, R_ + "/tools/sib"); import red_orca as R
B = R_ + "/db/inputs/sib_reduction_2026_12_30/"; d = json.load(open(B + "SET.json", encoding="utf-8")); sp = {s["name"]: s for s in d["species"]}; xyz = lambda i: R.read_xyz(B + f"starts/{i}.xyz")
print("1. G0 — 두 끝 탄소에 붙은 F 의 수")
for n in ("g0_fec", "g0_mfdmc", "g0_dfdmc", "g0_tfdmc"):
    got = set()
    for x in (x for x in d["starts"] if x["species"] == n):
        a = xyz(x["id"]); C = [i for i, (e, _) in enumerate(a) if e == "C"]; O = [p for e, p in a if e == "O"]; F = [p for e, p in a if e == "F"]; ends = [i for i in C if sum(math.dist(a[i][1], p) < 1.7 for p in O) < 2]; got.add(tuple(sorted(sum(min(C, key=lambda j: math.dist(a[j][1], p)) == i for p in F) for i in ends)))
    want = {"g0_fec": (0, 1), "g0_mfdmc": (0, 1), "g0_dfdmc": (1, 1), "g0_tfdmc": (1, 2)}[n]; print(f"  {n:9s} 우리 {sorted(got)} · 논문 {want} · {'같다' if got == {want} else '⛔ 다른 이성질체다'} · 시작 {sum(x['species'] == n for x in d['starts'])}")
print("2. Na–FEC 의 C–F 고비 시작에서 c2 (Å · 끊긴 것으로 치는 길이 %.3f)" % (R.RULE["broken"] * sp["na_fec"]["bonds"]["c2"][2]))
for x in d["starts"]:
    if x["species"] in ("na_fec", "li_fec") and x["kind"] == "t" and x["bond"] == "f": a = xyz(x["id"]); b = sp[x["species"]]["bonds"]; print(f"  {x['id']:14s} c2 {math.dist(a[b['c2'][0]][1], a[b['c2'][1]][1]):.3f} · C–F {math.dist(a[b['f'][0]][1], a[b['f'][1]][1]):.3f}")
s = sp["na3_pf6_2"]; P = [i for i, e in enumerate(s["atoms"]) if e == "P"]; print("3. 염의 P", len(P), "개 · 고비 시작이 있는 P–F 의 P:", sorted({P.index(next(i for i in s["bonds"][x["bond"]][:2] if i in P)) + 1 for x in d["starts"] if x["species"] == "na3_pf6_2" and x["kind"] == "t"}))
print("4. 가짜 분자 둘 (값은 다 지어낸 것): X 는 장벽 0.80 eV · Y 는 0.50 eV · 전자를 받는 전위는 X 가 0.60 V 높다"); H = R.EV


def toy(E1, Bv): return {"p": [{"dG": 0., "lam": None, **{l: 0. for l in ("v", "m", "v10", "v65")}}], "b": [{"dG": 0., "lam": 1.0 / H, **{l: -(E1 + R.RULE["Eabs"]["Na"]) / H for l in ("v", "m", "v10", "v65")}}], "t:c1": [{"dG": 0., **{l: (-(E1 + R.RULE["Eabs"]["Na"]) + Bv) / H for l in ("v", "m", "v10", "v65")}}]}


q = {"cation": "Na", "carbonyl": [0, 1, 2, 3]}; A, C = ({c: R.potentials(q, toy(*v), *c) for c in R.COMBO} for v in ((.60, .80), (0., .50))); r = R.pair(A, C); top = R.KTH * math.exp(-.80 / R.KT)
print(f"  판독: {r['판정']} · 평균 {r['main']:+.2f} V · 조합 {len(R.COMBO)} · 그런데 X 가 낼 수 있는 가장 큰 빠르기는 {top:.2f} s⁻¹ 이다 (1 에 못 닿는다) · 1 s⁻¹ 의 장벽 {R.delta(1.0):.3f} · 0.01 s⁻¹ 의 장벽 {R.delta(.01):.3f} eV")
