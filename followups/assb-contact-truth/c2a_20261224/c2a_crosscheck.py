"""사후 대조 (판정 없음): 진짜 자료의 무작위 단위에서 묶음 계산을 §2-6 의 글자대로 한 계산 (세 구간 Brent · 직접 잔차 — 시험 파일의 독립된 구현) 과 맞대 본다.
대조하는 값: χ²_min · Λ_K · Λ_A · 구간 양 끝에서의 χ² − χ²_min (= 3.84 여야 한다). 진단 전용 · 인용 금지."""
import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import test_c2a as T  # noqa: E402

F, J, K = T.F, T.J, T.K


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    for k in ("nodes", "fit", "tables"):
        ap.add_argument(f"--{k}", required=True)
    ap.add_argument("--grid", default="std")
    ap.add_argument("--n", type=int, default=96)
    a = ap.parse_args(argv)
    rng = np.random.default_rng(20261224)
    G, rows = {}, []
    for c in range(a.n):
        i, p, d, t, s, j, m = (int(rng.integers(0, n)) for n in (4, 12, 5, 4, 2, 3, K.M))
        d = c % 5                                            # Δt 다섯을 고르게
        sh, wa = K.GROUPS[i]
        if i not in G:
            G[i] = F.load_group(a.nodes, sh, wa, a.grid)
        g, dt, sg, pn, tn = G[i], K.DTS[d], K.SIGS[s], K.PANELS[j], K.TRUTHS[t]
        idx, i_t = F.sampling(dt, g["n_pulse"], F.current(p))
        Vn, X, cell = g["V"][:, p][:, idx], T._X(pn, i_t), K.cell_name(sh, wa, K.PULSES[p])
        y = T.ob.noisy(g["truth"][tn][p][idx], sg, K.noise_seed(tn, cell, dt, sg, m))
        lit = lambda x: T._literal_prof(y, Vn, g["basis"], X, float(x), sg)[0]                   # noqa: E731
        with np.load(F._paths(a.fit, "prof", sh, wa, p, d)) as z:
            o = {f: float(z[f][t, s, j, m]) for f in ("chi2_min", "s_hat", "lam_K", "lam_A", "lo", "hi", "wall")}
        lo, hi = max(o["s_hat"] - 0.005, -1.0), min(o["s_hat"] + 0.005, 4.0)
        cm = min(lit(o["s_hat"]), float(minimize_scalar(lit, bounds=(lo, hi), method="bounded", options={"xatol": 1e-11}).fun))
        e = [abs(lit(o[k]) - cm - F.CHI1) for k, w in (("lo", 1), ("hi", 2)) if not int(o["wall"]) & w]
        rows.append({"cell": cell, "truth": tn, "dt": dt, "sigma": sg, "panel": pn, "m": m, "chi2_min": cm, "d_chi2_min": o["chi2_min"] - cm,
                     "lam_K": o["lam_K"], "d_lam_K": o["lam_K"] - (lit(0.0) - cm), "lam_A": o["lam_A"], "d_lam_A": o["lam_A"] - (lit(1.0) - cm), "d_ends": max(e, default=0.0)})
    J.wcsv(Path(a.tables) / "crosscheck_literal.csv", rows)
    near = [r for r in rows if max(r["lam_K"], r["lam_A"]) <= 1e5]
    res = {"n": len(rows), "max_abs_d_chi2_min": max(abs(r["d_chi2_min"]) for r in rows), "max_abs_d_ends": max(r["d_ends"] for r in rows),
           "n_lam_below_1e5": len(near), "max_abs_d_lam (Λ ≤ 1e5)": max(max(abs(r["d_lam_K"]), abs(r["d_lam_A"])) for r in near),
           "max_rel_d_lam (전체)": max(max(abs(r["d_lam_K"]) / max(r["lam_K"], 1.0), abs(r["d_lam_A"]) / max(r["lam_A"], 1.0)) for r in rows)}
    J.jdump(Path(a.tables) / "crosscheck_literal.json", res)
    print("묶음 ↔ 글자대로:", res, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
