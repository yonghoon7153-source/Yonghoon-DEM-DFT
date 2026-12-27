"""다중 시작이 끝난 자리는 적합 상자의 벽인가 `[사후 · 판정 아님]` — '여덟이 한자리에 모였다' 와 '일부가 오지 못했다' 의 까닭을 본다.
상자 = 적합이 찾는 범위 (u = log₂ f_A 가 −2 … 0.5 · w = log₂ P 가 −1.5 … −0.5). (가) 저장된 38,400 번 모두에서 가장 좋은 해가 상자의 벽에 있는지 센다 (새 적합 0). (나) 갈린 조건인데 여덟이 다 오지 못한 것 가운데 무작위 표본을 같은 씨앗으로 다시 돌려,
오지 못한 시작점이 어디서 끝났는지 본다 (시작점마다의 자리는 저장하지 않았기 때문이다 · 얼린 적합 코드를 그대로 부른다). 진단 전용 · 인용 금지. 사용: python -B ms_walls.py --out <묶음 폴더> --tables <표 폴더> [--n 표본 수]"""
import argparse
import csv
import json
import os
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, os.environ["C2A"])
import c2_knobs as K  # noqa: E402
import c2a_fit as F  # noqa: E402

EPS = 1e-3
CLS = ("unique_min", "flat_valley", "multimodal", "other")


def place(u, w):
    a, b = min(u - F.U_LO, F.U_HI - u) < EPS, min(w - F.W_LO, F.W_HI - w) < EPS
    return "모서리" if a and b else "w 벽" if b else "u 벽" if a else "안쪽"


def rerun(job):
    out, sh, wa, picks = job
    g, rows = F.load_group(out, sh, wa, (Path(out) / "grid.txt").read_text().strip()), []          # 본 적합이 쓴 격자 (c2a_run4.sh 와 같은 파일에서 읽는다)
    for p, d, i, s, m in picks:
        dt, t, cell = K.DTS[d], K.TRUTHS[i], K.cell_name(sh, wa, K.PULSES[p])
        idx, _, us = F.units(g, p, dt, ("N1",))
        Y, sig, ms = F.data_block(g["truth"][t][p][idx], t, cell, dt)
        q, rp2 = us["N1"].reduce(Y)
        c = next(k for k in range(Y.shape[1]) if K.SIGS.index(sig[k]) == s and int(ms[k]) == m)
        r = F.multistart(F.Scalar(us["N1"], q[c], sig[c]), F._ms_seed(t, cell, dt, sig[c], m))
        best = min(r, key=lambda x: x["chi2"])
        with np.load(F._paths(Path(out) / "fit", "ms", sh, wa, p, d)) as z:
            same = abs(best["chi2"] + rp2[c] / sig[c] ** 2 - z["chi2"][i, s, m]) < 1e-6 and abs(best["coord"][0] - z["s"][i, s, m]) < 1e-9
        rows.append({"같음": bool(same), "못 온 것": [(place(*x["x"]), x["chi2"] - best["chi2"]) for x in r if x["chi2"] > best["chi2"] + 1.0]})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--tables", required=True)
    ap.add_argument("--n", type=int, default=240)
    a = ap.parse_args()
    T, V = Path(a.tables), {}
    for t in K.TRUTHS:
        with open(T / f"cells_{t.replace('.', 'p')}.csv", encoding="utf-8", newline="") as h:
            V.update({(t, r["cell"], float(r["dt"]), float(r["sigma"])): r["verdict"] for r in csv.DictReader(h) if r["panel"] == "N1"})
    N, pool = Counter(), {k: [] for k in K.GROUPS}
    for sh, wa in K.GROUPS:
        for p in range(len(K.PULSES)):
            for d, dt in enumerate(K.DTS):
                with np.load(F._paths(Path(a.out) / "fit", "ms", sh, wa, p, d)) as z:
                    s_, w_, c_ = z["s"], z["w"], z["cls"].astype(int)
                for i, t in enumerate(K.TRUTHS):
                    for s, sg in enumerate(K.SIGS):
                        v = V[(t, K.cell_name(sh, wa, K.PULSES[p]), dt, sg)]
                        for m in range(K.M):
                            N[(v, CLS[c_[i, s, m]], place(s_[i, s, m] * w_[i, s, m], w_[i, s, m]))] += 1
                            if v == "분리" and CLS[c_[i, s, m]] == "other":
                                pool[(sh, wa)].append((p, d, i, s, m))
    where = {v: {c: {q: N[(v, c, q)] for q in ("안쪽", "w 벽", "u 벽", "모서리")} for c in CLS} for v in ("분리", "경계", "비분리")}
    rng = np.random.default_rng(20261227)
    jobs = [(a.out, sh, wa, [x[k] for k in sorted(rng.choice(len(x), a.n // 4, replace=False))]) for (sh, wa), x in pool.items()]
    with ProcessPoolExecutor(4) as ex:
        rows = [r for x in ex.map(rerun, jobs) for r in x]
    far = [q for r in rows for q in r["못 온 것"]]
    res = {"가장 좋은 해의 자리": where, "표본": {"n": len(rows), "저장된 해와 같음": sum(r["같음"] for r in rows), "못 온 시작점": len(far), "자리": dict(Counter(q[0] for q in far)), "χ² 차의 중앙값": float(np.median([q[1] for q in far]))}}
    (T / "ms_walls.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for v in where:
        for c in CLS:
            print(v, c, where[v][c], "합", sum(where[v][c].values()))
    print(res["표본"])
    if res["표본"]["저장된 해와 같음"] != len(rows):
        raise SystemExit("다시 돌린 해가 저장된 해와 다르다")


if __name__ == "__main__":
    main()
