#!/usr/bin/env python3
"""검사용 (기하만) — W_ad Ag–C|Li 쌍의 셀 고르기를 '빠진 부분격자 목록' 과 '온전한 목록' 으로 견준다. 에너지 · W 를 읽지 않는다.

  python3 compare.py <prov|s0dir> <prereg|a5> <쌍>     한 줄 (json)
  xargs -P 3 -L 1 python3 compare.py < pairs.txt | sort > result.jsonl     전부 다시 (약 1 분)

prov = 사전등록 잠정 격자 · s0dir = agc_li.py 의 시험 격자 (S0 첫 판이 움직인 방향). 실제 S0 격자는 저장소에 없다.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools/wad"))
import agc_li as A  # noqa: E402

B = A.B
OLD = B.hnf2


def full(n):
    return [np.array([[a, 0], [b, n // a]]) for a in range(1, n + 1) if n % a == 0 for b in range(a)]


tag, table, pair = sys.argv[1:4]
L = dict(A.PROV) if tag == "prov" else A.s0dir_lattice()
out = {}
for name, f in (("old", OLD), ("full", full)):
    B.hnf2 = f
    try:
        r, P, Lf = A.pick_match(pair, L, table)
        m = B.coincidence_match(P, Lf, NP=A.pick_row(pair, L, table)[5], NL=80, max_aspect=6.0)
        out[name] = {"area": round(float(r["area_A2"]), 1), "nLi": r["nLi_per_layer"], "eps": [round(float(x), 2) for x in r["eps_principal_pct"]],
                     "n_found": len(m), "smallest_area": round(float(m[0]["area_A2"]), 1)}
    except A.SlabError as e:
        out[name] = {"none": str(e)[:70]}
print(json.dumps({"lat": tag, "table": table, "pair": pair, **out}, ensure_ascii=False))
