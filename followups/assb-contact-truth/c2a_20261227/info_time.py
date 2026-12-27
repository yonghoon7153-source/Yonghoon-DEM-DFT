"""두 순수 가설을 가르는 신호가 전류를 바꾼 뒤 언제 나오나 `[해석 · 사후 · 판정 아님]`.
잡음 없는 순수 면적 truth (P = 0.5) 를 순수 j₀ 모형 (w 와 판의 군더더기를 다시 맞춤) 으로 맞춘 나머지 r 을 두고, 전류를 바꾼 순간 (펄스 시작 · 휴지 시작) 부터 잰 시각 t 까지의 Σr² 이 전체에서 차지하는 몫을 센다.
표본은 본 적합이 실제로 쓴 것 그대로다 — Δt 마다 따로 (10 ms 보다 촘촘하면 0.5 s 까지만 Δt, 그 뒤는 10 ms). 그래서 몫은 Δt 에 따라 달라진다. w 가 푼 범위의 끝에 걸렸는지도 적는다.
입력은 이미 푼 마디뿐이다 (새 해 0). 진단 전용 · 인용 금지. 사용: python -B info_time.py --out <묶음 폴더> --tables <표 폴더>"""
import argparse
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar

import recount_c2a3 as R


def one(job):
    out, c, cur = job
    V, rows = R.nodes(out, c), []
    tp, tr = R.times(10.0), R.times(60.0)
    for d in range(4):                                                                                # 1 s 는 가르는 칸이 없어 뺀다
        idx, n1 = R.sample(float(R.DT[d]))
        t = np.concatenate([tp, tr])[idx]
        order = np.argsort(t, kind="stable")
        for p in range(12):
            S, y = R.Surf(V[:, :, p], idx), R.data(out, c, p, "s1")[idx]
            for j in range(3):
                X = R.regress(R.PANEL[j], n1, idx.size, cur[R.PULSES[p][1] + R.PULSES[p][2]])

                def res(w):
                    r = y - S(0.0, w)
                    return r - X @ np.linalg.solve(X.T @ X, X.T @ r) if X.shape[1] else r
                g = np.linspace(-1.5, -0.5, 21)
                v = [float(res(w) @ res(w)) for w in g]
                k = int(np.argmin(v))
                m = minimize_scalar(lambda w: float(res(w) @ res(w)), bounds=(g[max(k - 1, 0)], g[min(k + 1, 20)]), method="bounded", options={"xatol": 1e-9})
                w = float(m.x) if m.fun <= v[k] else float(g[k])
                e = res(w) ** 2
                cum = np.cumsum(e[order]) / e.sum()
                rows.append({"cell": R.label(c, p), "dt": float(R.DT[d]), "panel": R.PANEL[j], "w_hat": w, "w_끝에_걸림": min(w + 1.5, -0.5 - w) < 1e-4, "z_1mV": float(np.sqrt(e.sum()) / 1e-3),
                             **{f"t{q}_s": float(t[order][min(np.searchsorted(cum, q / 100), t.size - 1)]) for q in (50, 90)}, "0.1s_뒤_몫": float(e[t > 0.1 + 1e-9].sum() / e.sum()), "휴지_몫": float(e[n1:].sum() / e.sum())})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--tables", required=True)
    a = ap.parse_args()
    cur = json.loads((R.HERE.parent / "c1_20261124" / "spikes6" / "s6_registered.json").read_text())["pulse_I_A"]
    with ProcessPoolExecutor(2) as ex:
        rows = [r for x in ex.map(one, [(a.out, c, cur) for c in range(4)]) for r in x]
    with open(Path(a.tables) / "info_time.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader()
        w.writerows({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)
    for pn in R.PANEL:
        for dt in sorted({r["dt"] for r in rows}):
            for wa in ("Wa10", "Wa0.1"):
                x = [r for r in rows if r["panel"] == pn and r["dt"] == dt and f"|{wa}|" in r["cell"]]
                m = lambda k, s=1.0: f"{s * float(np.median([r[k] for r in x])):.3g}"                  # noqa: E731
                print(pn, f"Δt {dt:g}", wa, "n", len(x), "절반 ms", m("t50_s", 1e3), "· 90 % ms", m("t90_s", 1e3), "· 0.1 s 뒤", m("0.1s_뒤_몫"), "· 끝에 걸림", sum(r["w_끝에_걸림"] for r in x))


if __name__ == "__main__":
    main()
