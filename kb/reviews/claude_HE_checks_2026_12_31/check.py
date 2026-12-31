"""HE 의 두 회신이 짚은 것 가운데 결론에 닿는 것을 우리 코드로 다시 본다 (own.py 의 선형 계획을 쓴다 · 리뷰어의 코드는 안 쓴다). python3 check.py <저장소>  (CPU 1 분쯤)
 1  D: 산화물 전체 = 산소 + 금속 자신 + Li2S · P2S5 의 차 — Li 금속 쪽에서 나쁜 21 건은 무엇 때문인가 · 자리를 다 Li / 다 P 로 세면
 2  금속 자신의 몫: 원자당으로 나눌 때 늘어난 원자 수가 만드는 몫 (묽어짐) 을 빼면 · 호스트 화학식 넷마다로 세면
 3  B: 금속 없이 바꾼 것의 몫 — 호스트에서 바꿀 때와, 두 자리의 조성에서 금속 황화물만 뺀 것끼리 견줄 때
 4  A: 산소의 몫 (%) 과 산소의 수 · 원자 하나당
 5  결정의 높이: 산소 없는 결정도 평형 상보다 높을 때 뒤집히는 높이 차 (Al2O3)
 6  원자당이 아니라 셀 (호스트 화학식 넷 · Cl 넷) 마다로 세면: 산소의 몫 · 자리의 몫 · 산화물 전체 · 금속 자신의 몫의 부호가 그대로인가 (전극이 남아돌 때)"""
import json, os, sys
R = os.path.abspath(sys.argv[1]); D = os.path.join(R, "kb/reviews/claude_HE_repro_2026_12_30"); sys.argv = [sys.argv[0], R, "/dev/null"]; sys.path.insert(0, D); sys.dont_write_bytecode = True
import numpy as np
import own as W
W.P = W.PD("GGA_GGA+U"); P, S = W.P, {"half": W.LCO, "li": W.LI}; name = {"half": "Li0.5NiO2", "li": "Li 금속"}; N = lambda c: sum(c.values()); m3 = lambda v: f"{min(v):+.2f} / {np.median(v):+.2f} / {max(v):+.2f}"


def plain(q, n, site):
    a, b = (-q * n / 2, 0.) if site == "Li" else ((5 - q) * n / 2, -n / 2); c = dict(W.HOST); c["Li"] += 2 * a; c["S"] += a + 5 * b; c["P"] += 2 * b; return c


E = lambda c, s: P.react(c, S[s])[0] * 1e3; rows = {}
for r in W.OX:
    m, q, n, k, t = r["metal"], r["q"], r["n"], r["k"], r["site"]; o = {"t": t, "k": k, "q": q, "n": n}
    for s in S:
        h = E(W.HOST, s); o[s] = {}
        for u in ("Li", "P"):
            X, M, F = W.cell(m, q, n, u, k), W.cell(m, q, n, u), plain(q, n, u); eX, eM, eF = E(X, s), E(M, s), E(F, s); xF = P.react(F, S[s])
            add = N(M) - N(F); el = xF[1]                       # el = 섞인 원자 가운데 전해질의 몫
            dil = -eF * (add * el / N(F)) / (1 + add * el / N(F))                                                              # 반응하지 않는 원자를 그만큼 더하기만 했을 때 원자당 값이 오르는 양 (섞는 비는 그대로)
            o[s][u] = {"전체": eX - h, "산소": eX - eM, "금속": eM - eF, "수지": eF - h, "묽어짐": dil, "h": h}
    rows[r["species"]] = o
print("== 1. 산화물 전체 (호스트보다 덜 반응하나) 를 셋으로 가른 것 — meV/원자")
for s in S:
    own = {k: v[s][v["t"]] for k, v in rows.items()}; print(f"  {name[s]}: 덜 반응 {sum(x['전체'] > 0 for x in own.values())}/36 · 다 Li 로 {sum(v[s]['Li']['전체'] > 0 for v in rows.values())} · 다 P 로 {sum(v[s]['P']['전체'] > 0 for v in rows.values())} · 산소의 몫 부호 Li {sum(v[s]['Li']['산소'] > 0 for v in rows.values())} · P {sum(v[s]['P']['산소'] > 0 for v in rows.values())}")
b = lambda u: sum(min(v[s][u or v["t"]]["전체"] for s in S) > 0 for v in rows.values()); print("  양쪽 다 덜 반응:", b(None), "· 다 Li 로", b("Li"), "· 다 P 로", b("P"))
own = {k: v["li"][v["t"]] for k, v in rows.items()}; bad = {k: x for k, x in own.items() if x["전체"] <= 0}
print(f"  Li 금속 쪽에서 나쁜 {len(bad)} 건: 수지 하나가 산소를 넘는 것 {sum(-x['수지'] > x['산소'] for x in bad.values())} · 금속 자신의 몫이 도리어 좋은 것 {sum(x['금속'] > 0 for x in bad.values())} · 금속 자신의 몫이 산소를 넘는 것 {[k for k, x in bad.items() if -x['금속'] > x['산소']]}")
x = own["Al2O3"]; print("  Al2O3 (Li 금속 쪽): 산소 {산소:+.2f} · 금속 {금속:+.2f} · 수지 {수지:+.2f} = 전체 {전체:+.2f}".format(**x))
print("  좋은 것 가운데 금속 자신의 몫이 산소보다 나쁜 것 (P 자리):", [k for k, x in own.items() if x["전체"] > 0 and x["산소"] + x["금속"] < 0])
print("== 2. 금속 자신의 몫 (Li2S · P2S5 를 같게 둔 차) — 최소 / 가운데 / 최대, 양수인 수")
for s in S:
    for lab, g in (("적힌 대로 (원자당)", lambda x: x["금속"]), ("묽어짐을 뺀 것", lambda x: x["금속"] - x["묽어짐"])):
        v = [g(q[s][q["t"]]) for q in rows.values()]; al = [g(q[s][u]) for q in rows.values() for u in ("Li", "P")]; print(f"  {name[s]:10s} {lab:16s} 우리 자리 {m3(v)} · 양수 {sum(y > 0.05 for y in v)}/36 | 두 자리 다 {m3(al)} · 양수 {sum(y > 0.05 for y in al)}/72" + ("  양수: " + ", ".join(k for k, q in rows.items() if g(q[s]["Li"]) > 0.05) if lab[0] == "묽" else ""))
print("  Li 금속 쪽 · 금속을 Li 자리로: " + " · ".join(f"{k} {rows[k]['li']['Li']['금속']:+.1f} (묽어짐 {rows[k]['li']['Li']['묽어짐']:+.1f})" for k in ("Na2O", "CaO", "SrO", "BaO", "Al2O3", "Sc2O3", "Y2O3", "La2O3", "Nd2O3")))
print("== 3. B — 금속 없이 바꾼 것 / 원래 두 조성의 차")
for s in S:
    a1, a2 = [], []
    for r in W.OX:
        n, q = r["n"], r["q"]; g = E(W.cell(r["metal"], q, n, "P"), s) - E(W.cell(r["metal"], q, n, "Li"), s); bare = {"Li": 24 + 5 * n, "P": 4 - n, "S": 20, "Cl": 4}
        a1.append((E(bare, s) - E(W.HOST, s)) / g); a2.append((E(plain(q, n, "P"), s) - E(plain(q, n, "Li"), s)) / g)
    print(f"  {name[s]:10s} 호스트에서 바꾸면 {m3(a1)} · 두 자리에서 금속 황화물만 빼고 견주면 {m3(a2)}")
print("== 4. A — 산소의 몫 (호스트 반응 에너지의 %)")
seen = W.SEEN
for s in S:
    q = {k: 100 * v[s][v["t"]]["산소"] / -v[s][v["t"]]["h"] for k, v in rows.items()}; a = [x for k, x in q.items() if k not in seen]; per = [x / rows[k]["k"] for k, x in q.items() if k not in seen]
    print(f"  {name[s]:10s} 29 건 {min(a):.1f} – {max(a):.1f} % (가운데 {np.median(a):.1f}) · 산소 하나에 {min(per):.2f} – {max(per):.2f} % · 산소의 수와의 R² {np.corrcoef([rows[k]['k'] for k in q if k not in seen], a)[0, 1] ** 2:.2f} · 산소의 수 {sorted({rows[k]['k'] for k in q})}")
print("== 5. 결정의 높이 (Al2O3 · 산소 있는 결정이 산소 하나에 몇 eV 더 높으면 부호가 뒤집히나)")
r = next(x for x in W.OX if x["species"] == "Al2O3"); X, M = W.cell("Al", 3, 2, r["site"], 3), W.cell("Al", 3, 2, r["site"])
for s in S:
    out = []
    for h0 in (0., .0761, .1, .2):
        lo, hi = 0., 6.; base = P.react(M, S[s], up=h0 * N(M))[0]
        for _ in range(40):
            mid = (lo + hi) / 2; lo, hi = (mid, hi) if P.react(X, S[s], up=h0 * N(M) + mid * 3)[0] >= base else (lo, mid)
        out.append(f"{h0:.3f} → {lo:.3f}")
    lo, hi = 0., 40.; base = P.react(M, S[s])[0]
    for _ in range(40):
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if P.react(X, S[s], up=mid)[0] >= base else (lo, mid)
    print(f"  {name[s]:10s} 산소 없는 결정의 높이 (eV/원자) → 문턱 (eV/O): " + " · ".join(out) + f" | 산소 있는 결정이 평형 상보다 {lo / N(X) * 1e3:.1f} meV/원자 안이면 부호가 안 뒤집힌다")
print("== 6. 셀 하나 (Cl 넷) 마다 · 전극이 남아돌 때 (eV/셀)")
for s in S:
    C = lambda c: P.react(c, S[s], excess=True)[0] * N(c); h = C(W.HOST); o, g, a, me, gd = [], [], [], [], []
    for r in W.OX:
        m, q, n, k, t = r["metal"], r["q"], r["n"], r["k"], r["site"]; X, L_, P_ = W.cell(m, q, n, t, k), W.cell(m, q, n, "Li"), W.cell(m, q, n, "P"); M = P_ if t == "P" else L_
        o.append(C(X) - C(M)); g.append(C(P_) - C(L_)); a.append(C(X) - h); me.append(C(M) - C(plain(q, n, t)))
        eL = P.react(L_, S[s]); d = (N(P_) - N(L_)) * eL[1] / N(L_); gd.append(-eL[0] * d / (1 + d) / (E(P_, s) / 1e3 - eL[0]))
    print(f"  {name[s]:10s} 호스트 {h:.2f} · 산소의 몫 {m3(o)} (양수 {sum(x > 1e-6 for x in o)}/36) · 자리의 몫 {m3(g)} (양수 {sum(x > 1e-6 for x in g)}/36) · 전체 (양수 {sum(x > 1e-6 for x in a)}/36) · 금속 자신 {m3(me)} (양수 {sum(x > 1e-3 for x in me)}/36) | 원자당 자리의 몫 가운데 묽어짐 {100 * min(gd):.0f} – {100 * max(gd):.0f} % (가운데 {100 * np.median(gd):.0f})")
C2 = lambda c, s: P.react(c, S[s], excess=True)[0] * N(c); hh = {s: C2(W.HOST, s) for s in S}; tot = lambda u: [[C2(W.cell(r["metal"], r["q"], r["n"], u or r["site"], r["k"]), s) > hh[s] for s in S] for r in W.OX]
print("  셀마다로 센 산화물 전체 (양쪽 다 덜 반응): " + " · ".join(f"{k} {sum(all(x) for x in tot(u))}/36" for k, u in (("우리 표의 자리", None), ("다 Li 로", "Li"), ("다 P 로", "P"))))
