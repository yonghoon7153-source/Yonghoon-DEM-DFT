"""장부 H5 · 용량 오차 0.5 % · 흩어짐 0.3 % 의 거짓 죽음 0.051 이 어느 줄인지, 그 줄과 검산이 고른 줄을 여러 번 (20 만 · 200 만) 뽑으면 얼마인지.
사용: ledger_row_check.py <c3_20261228 폴더>"""
import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
import c3_ledger as L

S, C = 5e-3, 3e-3
sel = [c for c in L.cases() if L.bundle(c)[0] == "H5" and c["s_cell"] == C]
r = sorted(((L.judge_case(c, S, 1000)["L4"]["false_death"], c["id"]) for c in sel), reverse=True)
print(len(sel), "줄 · 1,000 번 뽑은 값이 큰 셋:", r[:3])


def many(c, n, parts):
    k, hits, tot = L.nominal(c), 0, 0
    for i in range(parts):
        d = L.draw(dict(c, id=f"{c['id']}|다시 {i}"), S, n)
        rp = d["r"] - d["r0"][:, None]
        lo, hi, contra = L.rule_l4(d["m"], rp, L.margins(S, C, True))
        v = L.count(lo, hi, contra, d["l"][:, -1])
        hits += v["false_death"] * n; tot += n
    p = hits / tot
    return p, (p * (1 - p) / tot) ** 0.5


ids = [r[0][1], r[1][1], "늦은 계단|없음|0.1|0.1|0.3|0.3|떨어짐|0.003"]
by = {c["id"]: c for c in sel}
for i in dict.fromkeys(ids):
    p, se = many(by[i], 200_000, 10)
    print(f"{i}: 1,000 번 {dict((b, a) for a, b in r)[i]} · 200 만 번 {p:.5f} ± {se:.5f}")
