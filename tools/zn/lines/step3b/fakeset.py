# 시험용 가짜 세트 (xTB 없이 · rdkit 으로 놓은 난수 시작) — 진짜 세트가 아니다.  python3 fakeset.py <사본> <세트 이름>
import json, os, random, sys
D, NAME = sys.argv[1:3]; sys.path.insert(0, D + "/tools/zn")
import zn_rank as R
from zn_rank import B, P, S, T
R.adopt(R.of(NAME)); out = D + "/_search"; keep = (S.n_atoms, S.MAIN)
IN = D + "/db/inputs"; first = lambda st, n: P.read_xyz(os.path.join(IN, st, "starts", sorted(f for f in os.listdir(os.path.join(IN, st, "starts")) if f.startswith(n + "__"))[0]))
for n in R.SETS["zn_step3b"]:
    sp = R.parse(n); pk = []
    for c in "AB":
        got, j = [], 0
        while len(got) < 3:
            j += 1; at = B.place(sp, S.seed_of(n, c, j))
            if B.shape(at) == sp["main"]:
                got.append(at)
            assert j < 200, (n, B.shape(at))
        for i, at in enumerate(got, 1):
            pk.append({"tag": f"{c}{i}", "batch": c, "rank": i, "k": i, "state": sp["main"], "atoms": at, "same_as": None})
    pk[4]["same_as"] = "A1"
    S.n_atoms, S.MAIN = B.n_atoms, {**keep[1], sp["kind"]: sp["main"]}; S.write(out, sp, [], pk, B.RULE[sp["kind"]], B.RULE["pass"], {})
    print(n, "ok", flush=True)
S.n_atoms, S.MAIN = keep
at = {"paa3rr_m": first("zn_step2a_2026_12_24", "paa3rr_m"), "zn_paa3rr_m": first("zn_step2a_2026_12_24", "zn_paa3rr_m"), "paa3rr_h": first("zn_step2d_2026_12_28", "paa3rr_h"), "zn_paa3rr_h": first("zn_step2d_2026_12_28", "zn_paa3rr_h")}
R.adopt(R.of(NAME), lambda n: (at[n], {"E": -5.0, "G": -4.9, "폭": 0.02, "값": "s", "구조": "x"}))
print(P.build(os.path.join(IN, NAME), [out])[1])
