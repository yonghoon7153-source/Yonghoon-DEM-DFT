"""C2b — O-pOCV 진단 (설계서 §3-2 · §12-3 의 10): C/20 방전 (PyBaMM) 4 실행을 평형 U 모형으로 맞춰 치우침만 적는다. 판정 · 문장 없음.

사용: python -I c2b_pocv.py run  --out <폴더>      PyBaMM 4 실행 (연결 부피 1 · 0.95 · 0.9 · 0.8 · Wa 10 · G½)
      python -I c2b_pocv.py fit  --out <폴더>      적합 · 표"""
from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
for _p in (os.environ["C1_COPY"], str(HERE.parent / "c1_20261124"), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import c2b_ocv as B  # noqa: E402

WA, RATE, RNAME = 10.0, 1 / 20, "C/20"
M0 = (0.0,) + B.MS


def data_from_curve(qhat, V, sigma_V: float, board: str, cut: float | None = None) -> dict:
    """1 s 출력 → 등록 표집점에서 직선 보간 · 끝 전하 = 실행의 끝 (cut 이 있으면 장부의 Li 소진점과 비교해 이른 쪽). 잡음 0."""
    end = float(qhat[-1])
    if cut is not None:
        end = min(end, float(cut))
    q = B.qgrid(end)
    return {"q": q, "V": np.interp(q, qhat, V), "qobs": end, "sigma": sigma_V, "board": board}


def fit_point(d: dict, tab) -> dict:
    """점 추정 — c2b_ocv.global_best 뒤에 p 를 1e-5 간격으로 ±0.03 훑고 다듬는다 (분극으로 어긋난 자료의 좁은 골짜기까지)."""
    from scipy.optimize import minimize_scalar
    obj = B.Chi2(d, tab)
    b = B.global_best(obj, 7)
    f = lambda p: obj.g_p(p, B.lam_hat(obj, p))[0]           # noqa: E731
    out = {"p": b["p"], "lam": b["lam"], "chi2": b["chi2"]}
    ps = np.unique(np.concatenate([np.arange(max(0.25, b["p"] - 0.03), min(1.0, b["p"] + 0.03), 1e-5), [b["p"], 1.0]]))
    v = np.array([f(p) for p in ps])
    k = int(np.argmin(v))
    r = minimize_scalar(f, bounds=(ps[max(k - 1, 0)], ps[min(k + 1, ps.size - 1)]), method="bounded", options={"xatol": 1e-13, "maxiter": 300})
    for p, c in ((float(ps[k]), float(v[k])), (float(r.x), float(r.fun))):
        if c < out["chi2"]:
            out = {"p": p, "lam": B.lam_hat(obj, p), "chi2": c}
    return out


def st_run(out: Path):
    import c1_grid as G
    import c1_truth as tr
    R = B.REG
    model, solver, sim = tr.build_model("G05", output_variables=list(tr.QF_KEEP))
    base = tr.base_inputs(shape="G05", Wa=WA, x_mid=R["x_mid"])
    rows = []
    for m in M0:
        t0 = time.time()
        d = tr.knob_inputs("K", 1.0, base=base, theta=1.0 - m)
        r = G.run_b2(model, solver, sim, d, R, RATE, RNAME)
        rows.append({"m": m, **{k: v for k, v in r.items() if k not in ("t", "V", "QF")}, "elapsed_s": time.time() - t0})
        if r["status"] == "ok":
            np.savez_compressed(out / f"pocv_m{m:.2f}.npz", t=r["t"], V=r["V"], QF=r["QF"], I_A=RATE * R["I_1C_A"])
    B.dump({"runs": rows, "Q_win_C": tr.q_per_x() * B.DX, "I_1C_A": R["I_1C_A"]}, out / "pocv_runs.json")
    li = [x.get("li_rel", np.nan) for x in rows]
    ok = all(x["status"] == "ok" for x in rows) and max(li) <= 1e-6
    print("pocv run", "ok" if ok else "FAIL (해법 실패 또는 Li 수지 > 1e-6)")
    return 0 if ok else 3


def st_fit(out: Path):
    import json
    meta = json.loads((out / "pocv_runs.json").read_text())
    tab, rows = B.ocv_table(), []
    for board, kind, m in [("H", "부피", m) for m in M0] + [("F", "부피", m) for m in M0] + [("F", "Li 소진", m) for m in B.MS]:
        z = np.load(out / f"pocv_m{(0.0 if kind == 'Li 소진' else m):.2f}.npz")
        qhat = float(z["I_A"]) * z["t"] / meta["Q_win_C"]
        for s in B.SV:
            d = data_from_curve(qhat, z["V"], s, board, cut=(1.0 - m) if kind == "Li 소진" else None)
            best = fit_point(d, tab)
            ta, tl = (m, 0.0) if kind == "부피" else (0.0, m)
            rows.append({"board": board, "truth": kind, "m": m, "sigma_V": s, "n": int(d["q"].size), "q_end": d["qobs"], "a_hat": 1 - best["p"], "a_bias": 1 - best["p"] - ta,
                         "lam_hat": best["lam"] if board == "F" else None, "lam_bias": best["lam"] - tl if board == "F" else None,
                         "chi2_per_n": best["chi2"] / d["q"].size})
    B.dump(rows, out / "pocv_fit.json")
    with open(out / "c2b_pocv_bias.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.7g}" if isinstance(v, float) else v) for k, v in r.items()})
    print("pocv fit", len(rows), "줄")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=("run", "fit"))
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    Path(a.out).mkdir(parents=True, exist_ok=True)
    sys.exit({"run": st_run, "fit": st_fit}[a.stage](Path(a.out)))
