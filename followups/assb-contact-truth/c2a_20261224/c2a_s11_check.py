"""사후 점검 (판정 없음 · 멈춘 뒤에 씀): S11 (a)′ 의 어긋남이 적합 코드의 결함인지 본다. 규칙 · 문턱 · 고정한 코드는 건드리지 않는다.
(1) 적합을 거치지 않는 값 — 정밀 자료와 표준 자료 (같은 truth) 의 전압 차 ΔV: 최대 · Σ ΔV² / (0.1 mV)² (Δt 0.1 ms 표본).
(2) 글자대로 한 계산 (세 구간 Brent · 직접 잔차 — 시험 파일의 독립된 구현) 으로 다시 구한 자기 가설의 Λ = χ²_prof(s_true) − χ²_min 과 자리 ŝ → S11 이 쓴 값
(반올림하지 않은 fit/s11_rows.json) 과 비교.
대상: 큰 진폭 펄스 6 × 순수 truth 2 × 판 3 = 36 줄 (S11 (a)′ 의 어긋난 35 줄이 모두 여기 있다). 진단 전용 · 인용 금지."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import test_c2a as T  # noqa: E402

F, J, K, N = T.F, T.J, T.K, T.N


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--nodes", required=True)
    ap.add_argument("--rows", required=True, help="fit/s11_rows.json")
    ap.add_argument("--tables", required=True)
    ap.add_argument("--grid", required=True)
    a = ap.parse_args(argv)
    sh, wa = N.FINE_GROUP
    g = F.load_group(a.nodes, sh, wa, a.grid)
    S = {(r["variant"], r["truth"], r["pulse"], r["panel"]): r for r in json.loads(Path(a.rows).read_text()) if (r["dt"], r["sigma"]) == (1e-4, 1e-4)}
    dv, lit = [], []
    for t in N.FINE_TRUTHS:
        for v in N.FINE:
            fine = np.load(Path(a.nodes) / "fine" / f"{v}_{t}.npz")["V"]
            for p in range(12):
                idx, _ = F.sampling(1e-4, g["n_pulse"], 1.0)
                e = fine[p][idx] - g["truth"][t][p][idx]
                dv.append({"variant": v, "truth": t, "pulse": J.pulse_text(p), "max_abs_dV": float(np.max(np.abs(e))), "sum_dV2_over_s2": float(e @ e) / 1e-8, "n": idx.size})
    J.wcsv(Path(a.tables) / "s11_dV.csv", dv)
    for t in ("s0", "s1"):
        fine = np.load(Path(a.nodes) / "fine" / f"a_{t}.npz")["V"]
        for p in range(12):
            if K.PULSES[p][1] != "taf":
                continue
            idx, i_t = F.sampling(1e-4, g["n_pulse"], F.current(p))
            Vn = g["V"][:, p][:, idx]
            for pn in K.PANELS:
                r = S[("a", t, p, pn)]
                f = lambda s: T._literal_prof(fine[p][idx], Vn, g["basis"], T._X(pn, i_t), float(s), 1e-4)[0]      # noqa: E731,B023
                z = minimize_scalar(f, bounds=(K.s_true(t) - 0.01, K.s_true(t) + 0.01), method="bounded", options={"xatol": 1e-9})
                own = float(r["lam_K"] if t == "s0" else r["lam_A"])
                L = f(K.s_true(t)) - z.fun
                lit.append({"truth": t, "pulse": J.pulse_text(p), "panel": pn, "s_hat_표": float(r["s_hat"]), "s_hat_글자대로": float(z.x), "lam_own_표": own, "lam_own_글자대로": float(L),
                            "chi2_min_표": float(r["chi2_min"]), "chi2_min_글자대로": float(z.fun), "배제_표": own > F.CHI1, "배제_글자대로": bool(L > F.CHI1)})
                print(lit[-1]["truth"], lit[-1]["pulse"], pn, f"Λ {own:.4g} ↔ {L:.4g}", flush=True)
    J.wcsv(Path(a.tables) / "s11_literal_check.csv", lit)
    bad = sum(x["배제_표"] != x["배제_글자대로"] for x in lit)
    J.jdump(Path(a.tables) / "s11_literal_check.json", {"n": len(lit), "n_배제_다름": bad, "max_abs_d_lam": max(abs(x["lam_own_표"] - x["lam_own_글자대로"]) for x in lit),
                                                       "max_abs_d_s": max(abs(x["s_hat_표"] - x["s_hat_글자대로"]) for x in lit), "max_abs_d_chi2_min": max(abs(x["chi2_min_표"] - x["chi2_min_글자대로"]) for x in lit)})
    print(f"글자대로 한 계산과 배제 판정이 다른 줄 {bad} / {len(lit)} · Λ 차의 최대 {max(abs(x['lam_own_표'] - x['lam_own_글자대로']) for x in lit):.2g} · ŝ 차의 최대 {max(abs(x['s_hat_표'] - x['s_hat_글자대로']) for x in lit):.2g}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
