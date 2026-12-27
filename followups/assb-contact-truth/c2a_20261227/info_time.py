"""두 순수 가설을 가르는 신호가 전류를 바꾼 뒤 언제 나오나 `[해석 · 사후 · 판정 아님]`.
잡음 없는 순수 면적 truth (P = 0.5) 를 순수 j₀ 모형 (w 와 판의 군더더기를 다시 맞춤) 으로 맞춘 나머지 r(t) 를 두고, 전류를 바꾼 순간 (펄스 시작 · 휴지 시작) 부터 잰 시각 t 까지의 ∫r² dt 가 전체의 50 % · 90 % 가 되는 t 를 낸다.
표집 간격과 무관하게 보려고 시간 간격을 무게로 곱해 맞춘다. 입력은 이미 푼 마디뿐이다 (새 해 0). 진단 전용 · 인용 금지. 사용: python -B info_time.py --out <묶음 폴더> --tables <표 폴더>"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar

import recount_c2a3 as R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--tables", required=True)
    a = ap.parse_args()
    cur = json.loads((R.HERE.parent / "c1_20261124" / "spikes6" / "s6_registered.json").read_text())["pulse_I_A"]
    tp, tr = R.times(10.0), R.times(60.0)
    keep = lambda t: np.flatnonzero(t > 1e-9)                                                        # noqa: E731
    ip, ir = keep(tp), keep(tr)
    t = np.concatenate([tp[ip], tr[ir]])
    wt = np.concatenate([np.diff(tp)[ip - 1], np.diff(tr)[ir - 1]])                                   # 표본 하나가 맡는 시간 (앞 표본과의 간격)
    idx, q, rows = np.concatenate([ip, tp.size + ir]), np.sqrt(wt), []
    order = np.argsort(t, kind="stable")
    for c in range(4):
        V = R.nodes(a.out, c)
        for p in range(12):
            S = R.Surf(V[:, :, p], idx)
            y = R.data(a.out, c, p, "s1")[idx]
            for j in (0, 1):
                X = R.regress(R.PANEL[j], ip.size, idx.size, cur[R.PULSES[p][1] + R.PULSES[p][2]]) * q[:, None]

                def res(w):
                    r = (y - S(0.0, w)) * q
                    return r - X @ np.linalg.solve(X.T @ X, X.T @ r) if X.shape[1] else r
                g = np.linspace(-1.5, -0.5, 21)
                v = [float(res(w) @ res(w)) for w in g]
                k = int(np.argmin(v))
                m = minimize_scalar(lambda w: float(res(w) @ res(w)), bounds=(g[max(k - 1, 0)], g[min(k + 1, 20)]), method="bounded", options={"xatol": 1e-9})
                e = res(m.x) ** 2
                cum = np.cumsum(e[order]) / e.sum()
                at = lambda f: float(t[order][np.searchsorted(cum, f)])                                # noqa: E731
                rows.append({"cell": R.label(c, p), "panel": R.PANEL[j], "w_hat": float(m.x), "r2_V2s": float(e.sum()), "z_1ms_1mV_균일": float(np.sqrt(e.sum() / 1e-3) / 1e-3), "t50_s": at(0.5), "t90_s": at(0.9),
                             "휴지몫": float(e[ip.size:].sum() / e.sum()), "0.1s_뒤_몫": float(e[t > 0.1].sum() / e.sum()), "10ms_뒤_몫": float(e[t > 0.01].sum() / e.sum())})
    T = Path(a.tables)
    with open(T / "info_time.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader()
        w.writerows({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)
    for pn in ("N0", "N1"):
        for wa in ("Wa10", "Wa0.1"):
            for amp in ("lin", "taf"):
                x = [r for r in rows if r["panel"] == pn and f"|{wa}|" in r["cell"] and f"|{amp}" in r["cell"]]
                f3 = lambda k, s=1.0: " / ".join(f"{s * z:.3g}" for z in np.percentile([r[k] for r in x], [0, 50, 100]))      # noqa: E731
                print(pn, wa, amp, "n", len(x), "t50 ms", f3("t50_s", 1e3), "· t90 ms", f3("t90_s", 1e3), "· 0.1 s 뒤 몫", f3("0.1s_뒤_몫"), "· 휴지 몫", f3("휴지몫"))


if __name__ == "__main__":
    main()
