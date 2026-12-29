# 시험용 가짜 세트 (xTB 없이 · rdkit 으로 놓은 난수 시작) — 진짜 세트가 아니다.  python3 fakeset.py <사본> <세트 이름>
import os, sys
D, NAME = sys.argv[1:3]; sys.path.insert(0, D + "/tools/zn")
import zn_iodine as I
from zn_iodine import B, P, S
IN = D + "/db/inputs"; root = os.path.join(IN, NAME); pre, order = I.of(root); out = D + "/_search6"; keep = (S.n_atoms, dict(S.MAIN))
for n in I.SETS[pre]["훑음"]:
    sp, w, pk, tags = I.parse(n), I.spec(n), [], [("A", 3), ("B", 3)] if not I.parse(n)["two"] else [("A", 1), ("B", 1)]
    for c, m in tags:
        got, j = [], 0
        while len(got) < m:
            j += 1; at = I.place(sp, S.seed_of(n, c, j))
            if I.shape(at) == sp["main"]:
                got.append(at)
            assert j < 300, (n, I.shape(at))
        pk += [{"tag": f"{c}{i}", "batch": c, "rank": i, "k": i, "state": sp["main"], "atoms": at, "same_as": None} for i, at in enumerate(got, 1)]
    if len(pk) > 4:
        pk[4]["same_as"] = "A1"
    S.n_atoms, S.MAIN = I.n_atoms, {**keep[1], sp["kind"]: sp["main"]}; S.write(out, sp, [], pk, w["K"], w["pass"], {}); f = os.path.join(out, n, "SEARCH.json")
    if hasattr(I, "A"):                                                     # 둘째 훑기로만 짓는 판의 도구 (개정 7) 는 그 점수의 이름을 본다
        P.dump(f, {**P.load(f), "순위의_뜻": I.A.MEAN})
    print(n, "ok", flush=True)
S.n_atoms, S.MAIN = keep; I.adopt(order)
first = lambda st, n: P.read_xyz(os.path.join(IN, st, "starts", sorted(f for f in os.listdir(os.path.join(IN, st, "starts")) if f.startswith(n + "__"))[0]))
FROM = {"paa3rr_m": "zn_step2a_2026_12_24", "zn_paa3rr_m": "zn_step2a_2026_12_24", "paa3rr_h": "zn_step2d_2026_12_28", "i3_paa3rr_h": "zn_step2d_2026_12_28", "i3_paa3rr_m": "zn_step2d_2026_12_28", "cell": "zn_step3a_2026_12_28"}
take = lambda n: (B.rd_piece("pvdf", 5) if n == "pvdf" else first(FROM[n], n), {"E": -5.0, "G": -4.9, "폭": 0.02, "값": "s", "구조": "x"})
sp, h = I.build(root, [out], take); print("세트", len(sp), h[:12])
