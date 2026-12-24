"""C2b — O-eq 묶음 판정 (설계서 §3-6 · §12-3) 과 표. O-eq 결과를 열기 전에 고정했다. 진단 전용 · 인용 금지.

사용: python -I c2b_judge.py <oeq.jsonl> <출력 폴더>      rc 0 = 규칙 ①–③ · 항등 짝이 모두 섬 · 3 = 하나라도 실패 · 4 = 묶음이 미완"""
from __future__ import annotations

import csv
import json
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
for _p in (os.environ["C1_COPY"], str(HERE.parent / "c1_20261124"), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import c2b_ocv as B  # noqa: E402

CASES = {c["key"]: c for c in B.truth_cases()}
KS = ("u", "l", "lam", "a")
UL_MODES = ("u_x0", "u_xtop", "l_li", "l_de", "pair")            # u ↔ ℓ 가 갈리지 않아야 하는 27 사례의 모드


def _id(r):
    return f"{r['key']}|sV{r['sigma_V']:g}"


def identity_gap() -> float:
    """항등 짝의 자료 차 (V · 끝 전하) 최대 — 중단 규칙 ②(d)."""
    tab, g = B.ocv_table(), 0.0
    for m in B.MS:
        q1, v1, e1 = B.clean_curve(CASES[f"F|u_x0|{m:.2f}"], tab)
        q2, v2, e2 = B.clean_curve(CASES[f"F|pair|{m:.2f}"], tab)
        g = max(g, float(np.max(np.abs(v1 - v2))) if q1.size == q2.size else np.inf, abs(e1 - e2))
    return g


def ledger_gap() -> float:
    return max(abs(sum(L[k] for k in ("connected", "isolated", "dead", "plated", "lost")) - B.X0) / B.X0 for L in map(B.ledger, CASES.values()))


def verdict(rows: list[dict]) -> dict:
    want, got = Counter(B.jobs()), Counter((r["key"], r["sigma_V"], r["r"]) for r in rows)
    v = {"complete": want == got, "n_rows": len(rows), "n_expected": sum(want.values())}
    real = [r for r in rows if r["r"] is not None]
    for i in (1, 2, 3):
        sel = [r for r in real if r["rules"][f"r{i}"] is not None]
        ids = sorted({_id(r) for r in sel})
        bad = sorted({_id(r) for r in sel if not r["rules"][f"r{i}"]})
        v[f"rule_{i}"] = {"n": len(ids), "n_realizations": len(sel), "failed": bad, "pass": (not bad and bool(ids)) if v["complete"] else None}
    g, L = identity_gap(), ledger_gap()
    v["identity"] = {"max_gap": g, "limit": 1e-12, "pass": bool(g <= 1e-12)}
    v["ledger"] = {"max_rel": L, "limit": 1e-12, "pass": bool(L <= 1e-12)}
    v["sentence_allowed"] = bool(v["complete"] and all(v[f"rule_{i}"]["pass"] for i in (1, 2, 3)) and v["identity"]["pass"] and v["ledger"]["pass"])
    # 규칙 ④ — 판정이 아니라 발견으로 센다
    tw = [(r, k) for r in real if "two_way" in r for k in KS]
    bad = [(r, k) for r, k in tw if not r["two_way"][k]["ok"]]
    v["harness"] = {"n": len(tw), "n_bad": len(bad), "by_mode": dict(Counter(k for _, k in bad)),
                    "by_sigma": {f"{s:g}": sum(1 for r, _ in bad if r["sigma_V"] == s) for s in B.SV},
                    "n_error": sum(1 for r, k in bad if "error" in r["two_way"][k]),
                    "n_under": sum(1 for r, k in bad if "span" in r["two_way"][k] and r["two_way"][k]["span"] < 0.9 * r["iv"][k]["width"] - 1e-9),
                    "n_over": sum(1 for r, k in bad if "span" in r["two_way"][k] and r["two_way"][k]["span"] > r["iv"][k]["width"] + 1e-3 + 1e-9)}
    ul = [r for r in real if CASES[r["key"]]["mode"] in UL_MODES and r.get("ms")]
    v["multistart"] = {"n": len(ul), "n_not_flat": sum(1 for r in ul if r["ms"]["cls"] != "flat_valley"),
                       "classes": {f"{s:g}": dict(Counter(r["ms"]["cls"] for r in ul if r["sigma_V"] == s)) for s in B.SV}}
    # 진단 — 정밀 구간의 덮음률 (기대 95 %)
    cov = {}
    for k in ("a", "lam"):
        x = [(r["refined"][k][0] - 1e-12 <= B.truth_modes(CASES[r["key"]])[k] <= r["refined"][k][1] + 1e-12) for r in real
             if k in r.get("refined", {}) and CASES[r["key"]]["m"] > 0]
        cov[k] = {"n": len(x), "covered": int(sum(x))}
    v["refined_coverage"] = cov
    return v


def tables(rows: list[dict], out: Path):
    rows = sorted(rows, key=lambda r: (list(CASES).index(r["key"]), r["sigma_V"], -1 if r["r"] is None else r["r"]))
    with open(out / "c2b_cases.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["key", "board", "mode", "m", "sigma_V", "realization", "n_points", "chi2_min", "p_hat", "lam_hat"]
                   + [f"{k}_{x}" for k in KS for x in ("lo", "hi", "width", "pieces")] + ["rule1", "rule2", "rule3"]
                   + [f"two_way_{k}" for k in KS] + [f"harness_ok_{k}" for k in KS] + ["ms_class", "ms_n_near", "ms_spread_near", "ms_excess_chi2", "elapsed_s"])
        for r in rows:
            c, ms = CASES[r["key"]], r.get("ms")
            w.writerow([r["key"], c["board"], c["mode"], c["m"], f"{r['sigma_V']:g}", "noise0" if r["r"] is None else r["r"], r["n"], f"{r['chi2_min']:.6g}",
                        f"{r['p_hat']:.9f}", f"{r['lam_hat']:.9f}"]
                       + [x for k in KS for x in (r["iv"][k]["lo"], r["iv"][k]["hi"], f"{r['iv'][k]['width']:.3f}", r["iv"][k]["n_pieces"])]
                       + ["" if r["rules"][f"r{i}"] is None else int(r["rules"][f"r{i}"]) for i in (1, 2, 3)]
                       + ([(f"{r['two_way'][k]['span']:.6f}" if "span" in r["two_way"][k] else "error") for k in KS] + [int(r["two_way"][k]["ok"]) for k in KS]
                          if "two_way" in r else [""] * 8)
                       + ([ms["cls"], ms["n_near"], f"{ms['spread_near']:.4f}", f"{ms['chi2_best'] - r['chi2_min']:.4g}"] if ms else [""] * 4)
                       + [f"{r['elapsed_s']:.1f}"])
    with open(out / "c2b_summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["key", "sigma_V", "m"] + [f"{k}_{x}" for k in KS for x in ("lo_max", "hi_min", "width_min", "width_max")]
                   + ["rule1", "rule2", "rule3", "ms_classes"] + [f"noise0_{k}" for k in KS])
        for key in CASES:
            for s in B.SV:
                g = [r for r in rows if r["key"] == key and r["sigma_V"] == s]
                re, z = [r for r in g if r["r"] is not None], [r for r in g if r["r"] is None]
                if not re:
                    continue
                w.writerow([key, f"{s:g}", CASES[key]["m"]]
                           + [y for k in KS for y in (max(r["iv"][k]["lo"] for r in re), min(r["iv"][k]["hi"] for r in re),
                                                      f"{min(r['iv'][k]['width'] for r in re):.3f}", f"{max(r['iv'][k]['width'] for r in re):.3f}")]
                           + ["" if re[0]["rules"][f"r{i}"] is None else f"{sum(r['rules'][f'r{i}'] for r in re)}/{len(re)}" for i in (1, 2, 3)]
                           + [" ".join(f"{k}:{n}" for k, n in sorted(Counter(r["ms"]["cls"] for r in re).items())) if re[0].get("ms") else ""]
                           + [f"[{z[0]['iv'][k]['lo']}, {z[0]['iv'][k]['hi']}]" if z else "" for k in KS])


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(x) for x in src.read_text().splitlines() if x.strip()]
    v = verdict(rows)
    B.dump(v, out / "c2b_verdict.json")
    tables(rows, out)
    print("complete", v["complete"], "· rule 1–3", [v[f"rule_{i}"]["pass"] for i in (1, 2, 3)], "· identity", v["identity"]["pass"], "· sentence", v["sentence_allowed"])
    sys.exit(4 if not v["complete"] else (0 if v["sentence_allowed"] else 3))


if __name__ == "__main__":
    main()
