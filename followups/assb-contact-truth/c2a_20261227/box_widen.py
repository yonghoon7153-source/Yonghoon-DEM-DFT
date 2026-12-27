"""틀린 가설을 배제한 것이 '푼 범위의 끝' 덕분은 아닌가 `[사후 · 판정 아님]`.
적합은 반응 저항의 배율을 푼 범위 (w = log₂P 가 −1.5 … −0.5 · 저항 1.4 – 2.8 배) 안에서만 찾는다. 틀린 가설의 w 가 그 끝에 걸리면, 더 넓게 찾았을 때 그 가설이 살아날 수 있다.
여기서는 잡음 없는 자료에서 틀린 순수 가설까지의 거리 z 를 (가) 푼 범위와 (나) 바깥으로 0.25 씩 넓힌 범위 (w −1.75 … −0.25 · 저항 1.2 – 3.4 배) 에서 따로 내 견준다. (나) 의 바깥은 스플라인을 이어 그은 값이라 푼 해가 아니다 — 얼마나 믿을지는
바깥쪽 두 마디를 뺀 스플라인으로 같은 거리 (0.25) 를 이어 그어 진짜 해와 견준 차로 적는다. 새 해 0. 진단 전용 · 인용 금지. 사용: python -B box_widen.py --out <묶음 폴더> --tables <표 폴더>"""
import argparse
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.interpolate import make_interp_spline

import recount_c2a3 as R

LINES = {"s1": ("j0",), "s0": ("면적",), "s0.5": ("j0", "면적")}                                       # 참값 → 배제해야 하는 순수 가설


def one(job):
    out, c, cur = job
    V, rows, w9 = R.nodes(out, c), [], np.arange(-12, -3) / 8.0
    grid = np.round(np.linspace(-1.75, -0.25, 121), 6)
    for d in range(4):
        idx, n1 = R.sample(float(R.DT[d]))
        for p in range(12):
            fam = {"j0": V[16][:, p][:, idx], "면적": np.array([V[8 + (k - 4), k, p][idx] for k in range(9)])}        # 순수 j₀ 선 u = 0 · 순수 면적 선 u = w 위의 마디 아홉
            for j in range(3):
                X = R.regress(R.PANEL[j], n1, idx.size, cur[R.PULSES[p][1] + R.PULSES[p][2]])
                Q = np.linalg.qr(X)[0] if X.shape[1] else np.zeros((idx.size, 0))
                pro = lambda y: y - (y @ Q) @ Q.T                                                     # noqa: E731
                F = {k: pro(v) for k, v in fam.items()}
                for tn, hyp in LINES.items():
                    y = pro(R.data(out, c, p, tn)[idx])
                    for h in hyp:
                        z = np.linalg.norm(y - make_interp_spline(w9, F[h], k=3, axis=0)(grid), axis=1) / 1e-3
                        inside = (grid >= -1.5) & (grid <= -0.5)
                        k = int(np.argmin(z))
                        rows.append({"cell": R.label(c, p), "dt": float(R.DT[d]), "panel": R.PANEL[j], "truth": tn, "틀린_가설": h, "z_푼범위": float(z[inside].min()), "w_푼범위": float(grid[inside][np.argmin(z[inside])]),
                                     "z_넓힌범위": float(z[k]), "w_넓힌범위": float(grid[k])})
                if j == 0:                                                                            # 이어 긋기의 믿음성: 끝의 두 마디를 빼고 그은 값 ↔ 진짜 해
                    for h, v in fam.items():
                        up = np.linalg.norm(make_interp_spline(w9[:7], v[:7], k=3, axis=0)(-0.5) - v[8]) / 1e-3
                        lo = np.linalg.norm(make_interp_spline(w9[2:], v[2:], k=3, axis=0)(-1.5) - v[0]) / 1e-3
                        rows.append({"cell": R.label(c, p), "dt": float(R.DT[d]), "panel": "이어긋기", "truth": "", "틀린_가설": h, "z_푼범위": float(up), "w_푼범위": -0.5, "z_넓힌범위": float(lo), "w_넓힌범위": -1.5})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--tables", required=True)
    a = ap.parse_args()
    cur = json.loads((R.HERE.parent / "c1_20261124" / "spikes6" / "s6_registered.json").read_text())["pulse_I_A"]
    with ProcessPoolExecutor(2) as ex:
        rows = [r for x in ex.map(one, [(a.out, c, cur) for c in range(4)]) for r in x]
    T = Path(a.tables)
    with open(T / "box_widen.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader()
        w.writerows({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)
    S, res = json.loads((T / "summary.json").read_text(encoding="utf-8"))["sentences"], []
    for x in S:                                                                                       # 문장이 선 자리마다: 잡음 σ_V 로 나눈 거리의 최소
        r = [q for q in rows if q["panel"] == x["panel"] and q["dt"] == x["dt"] and (q["truth"] == "s0.5") == (x["kind"] == "mixed")]
        res.append({"kind": x["kind"], "dt": x["dt"], "sigma": x["sigma"], "panel": x["panel"], "z_푼범위_최소": min(q["z_푼범위"] for q in r) * 1e-3 / x["sigma"], "z_넓힌범위_최소": min(q["z_넓힌범위"] for q in r) * 1e-3 / x["sigma"],
                    "끝에_걸린_수": sum(min(q["w_푼범위"] + 1.5, -0.5 - q["w_푼범위"]) < 1e-6 for q in r), "of": len(r)})
        print(res[-1])
    e = [q for q in rows if q["panel"] == "이어긋기"]
    res = {"문장마다": res, "이어긋기의_차_1mV_단위_최대": {f"{dt:g}": [max(q["z_푼범위"] for q in e if q["dt"] == dt), max(q["z_넓힌범위"] for q in e if q["dt"] == dt)] for dt in sorted({q["dt"] for q in e})}}
    print("순수 문장", min(q["z_넓힌범위_최소"] for q in res["문장마다"] if q["kind"] == "pure"), "반반 문장", min(q["z_넓힌범위_최소"] for q in res["문장마다"] if q["kind"] == "mixed"), "이어 긋기의 차", res["이어긋기의_차_1mV_단위_최대"])
    (T / "box_widen.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
