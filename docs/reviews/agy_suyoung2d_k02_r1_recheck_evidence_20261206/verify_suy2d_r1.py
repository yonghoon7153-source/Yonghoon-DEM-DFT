#!/usr/bin/env python3
"""
Independent zero-simulation verification & counterexample suite for
SUY2D-R1-1206 (`docs/reviews/agy_suyoung2d_k02_r1_recheck_request_20261206.md`).

Pure Python 3 standard library only (reads repo files via repo-relative paths,
imports `check_k02_r1_rules` read-only, runs 0 MPM steps, writes 0 files).
"""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path


def main() -> None:
    here = Path(__file__).resolve().parent
    repo = here.parents[2]

    r1_doc_path = repo / "docs/reviews/suyoung_2d_k10g24_k02unload_decision_20261206.md"
    r1_script_path = repo / "docs/reviews/suyoung_2d_k10g24_k02_r1_evidence_20261206/check_k02_r1_rules.py"
    r1_out_path = repo / "docs/reviews/suyoung_2d_k10g24_k02_r1_evidence_20261206/check_k02_r1_rules_output.txt"
    drv_path = repo / "scripts/suyoung_planA_step2_driver.py"
    w1c_prereg_path = repo / "docs/reviews/suyoung_3d_wave1c_m3_qual_20261204/preregistration.md"
    bm3d_path = repo / "scripts/suyoung_3d_am_benchmark.py"

    print("=========================================================================")
    print("AGY INDEPENDENT RECHECK SUITE — SUY2D-R1-1206 (0 MPM steps)")
    print("=========================================================================")

    # 1. Byte-exact reproduction of check_k02_r1_rules.py
    proc = subprocess.run(
        [sys.executable, "-I", "-B", "-X", "utf8", str(r1_script_path)],
        cwd=str(repo),
        capture_output=True,
        check=True,
    )
    actual_bytes = proc.stdout.replace(b"\r\n", b"\n")
    expected_bytes = r1_out_path.read_bytes().replace(b"\r\n", b"\n")
    assert actual_bytes == expected_bytes, "check_k02_r1_rules output mismatch!"
    out_sha = hashlib.sha256(actual_bytes).hexdigest()
    scr_sha = hashlib.sha256(r1_script_path.read_bytes()).hexdigest()
    print(f"[1] check_k02_r1_rules.py rc=0, byte-exact=True")
    print(f"    script_sha256={scr_sha}")
    print(f"    output_sha256={out_sha}")

    # 2. Exhaustive 81-state audit of classify_r1 (Q1 / SUY2D-P1-01 & Q6 / SUY2D-P2-04)
    sys.path.insert(0, str(r1_script_path.parent))
    import check_k02_r1_rules as cr1  # noqa: E402

    e_max = 0.178259
    state_vals = {"clean": 0.140, "marginal": 0.175, "censored": None}
    leaks = 0
    non_clean = 0
    for s1, e1 in state_vals.items():
        for s2, e2 in state_vals.items():
            for s3, e3 in state_vals.items():
                for s4, e4 in state_vals.items():
                    arms = {
                        ("A", 12): dict(e=e1, e_max=e_max),
                        ("A", 16): dict(e=e2, e_max=e_max),
                        ("F", 12): dict(e=e3, e_max=e_max),
                        ("F", 16): dict(e=e4, e_max=e_max),
                    }
                    verdict, _ = cr1.classify_r1(arms, near_cap_rule=True)
                    if (s1, s2, s3, s4) != ("clean", "clean", "clean", "clean"):
                        non_clean += 1
                        if verdict != "미정":
                            leaks += 1
    assert non_clean == 80 and leaks == 0
    print(f"[2] 81-state exhaustive classify_r1 audit: non_clean={non_clean}/81, leaks_to_verdict={leaks}")

    # 3. Independent check of P3-01 nuance: censored A16 + marginal F16 one_sided report
    arms_cm = {
        ("A", 12): dict(e=0.140, e_max=e_max),
        ("A", 16): dict(e=None, e_max=e_max),
        ("F", 12): dict(e=0.140, e_max=e_max),
        ("F", 16): dict(e=0.175, e_max=e_max),
    }
    v_cm, info_cm = cr1.classify_r1(arms_cm, near_cap_rule=True)
    print(f"[3] P3-01 nuance (A16 censored + F16 marginal u={0.175/e_max:.4f}): verdict={v_cm}, one_sided={info_cm['one_sided']}")

    # 4. P2-01 counterexample: Python NaN in driver's smax & u4_neg_steps (Q5 / SUY2D-P2-03)
    drv_lines = drv_path.read_text(encoding="utf-8").splitlines()
    assert "c_p = math.sqrt(mat.LAM + 2.0 * mat.MU)" in drv_lines[1258]
    assert "dt = 0.30 / (grid * c_p)" in drv_lines[1260]
    assert "if p_top < -1e-4:" in drv_lines[1388]
    assert "cur = max(cur, tops[i])" in drv_lines[1425]
    print("[4] Pinned driver line checks (L1259 c_p, L1261 dt=0.30/(grid*c_p), L1389 U4, L1426 max): OK")

    def sim_driver_smax(tops: list[float], heights: list[float], h_u: float) -> tuple[int, float | None, float | None]:
        u4_neg = sum(1 for p in tops if p < -1e-4)
        cur = -math.inf
        smax = [0.0] * len(tops)
        for i in range(len(tops) - 1, -1, -1):
            cur = max(cur, tops[i])
            smax[i] = cur
        h_sep = e_sp = None
        for i in range(len(tops)):
            if smax[i] <= 1e-3:
                h_sep = heights[i]
                e_sp = h_sep / h_u - 1.0
                break
        return u4_neg, h_sep, e_sp

    h_u_ex = 0.589030
    hts = [h_u_ex + 0.01 * k for k in range(1, 5)]
    u4_a, hs_a, es_a = sim_driver_smax([0.2, 0.1, 0.05, float("nan")], hts, h_u_ex)
    rec_a = dict(
        status="COMPLETE", hit_cap=False, phi_m_at_target=0.831875,
        h_u=h_u_ex, h_sep=hs_a, e_springback=es_a, n_unload_rows=4, u4_neg_top_steps=u4_a,
    )
    t1_a = cr1.tech_r1(rec_a, n_unload_expected=4)
    print(f"    P2-01 CE-NaN-end: tops=[0.2,0.1,0.05,nan] -> u4_neg={u4_a}, h_sep={hs_a:.6f}, e={es_a:.6f}, tech_r1={t1_a}")
    assert u4_a == 0 and hs_a is not None and math.isfinite(es_a) and t1_a == []

    u4_b, hs_b, es_b = sim_driver_smax([0.2, float("nan"), 0.05, 0.0], hts, h_u_ex)
    rec_b = dict(
        status="COMPLETE", hit_cap=False, phi_m_at_target=0.831875,
        h_u=h_u_ex, h_sep=hs_b, e_springback=es_b, n_unload_rows=4, u4_neg_top_steps=u4_b,
    )
    t1_b = cr1.tech_r1(rec_b, n_unload_expected=4)
    print(f"    P2-01 CE-NaN-mid: tops=[0.2,nan,0.05,0.0] -> u4_neg={u4_b}, h_sep={hs_b:.6f}, e={es_b:.6f}, tech_r1={t1_b}")
    assert u4_b == 0 and hs_b is not None and math.isfinite(es_b) and t1_b == []

    # 5. Wave 1C preregistration & 3D benchmark line checks (Q4 / SUY2D-P2-02 & Q10)
    w1c_lines = w1c_prereg_path.read_text(encoding="utf-8").splitlines()
    bm3d_lines = bm3d_path.read_text(encoding="utf-8").splitlines()
    assert "k_se=8" in w1c_lines[43] and "full_mpm" in w1c_lines[43]
    assert "springback_pct" in w1c_lines[75]
    assert "u4_real_load_verified == True" in w1c_lines[79] and "detached == True" in w1c_lines[79]
    assert "springback_pct" in w1c_lines[86]
    assert "WAVE1C_COMMON_SPEC = dict(" in bm3d_lines[1973]
    assert "spr_pct =" in bm3d_lines[4669]
    assert "springback_pct=" in bm3d_lines[4831]
    print("[5] Wave 1C preregistration (L44,76,80,87) & 3D benchmark (L1974-1993,4670,4832) line checks: OK")

    # 6. Check r1 §3 L163 threshold & stale text on §7 L233 (Q6, Q10)
    e_max_a12 = 0.15 * 0.70 / 0.586750
    e_95 = 0.95 * e_max_a12
    assert abs(e_95 - 0.170004) < 5e-7
    r1_lines = r1_doc_path.read_text(encoding="utf-8").splitlines()
    stale_l233 = "1저자 확인 대상" in r1_lines[232]
    confirmed_l236 = "1저자 12-07 확인" in r1_lines[235]
    print(f"[6] s101 g12 A 0.95*e_max = {e_95:.6f} (r1 L163 0.170004); P3-02 stale L233={stale_l233} vs L236 confirmed={confirmed_l236}")

    # 7. Band formula independent arithmetic check (Q3 / SUY2D-P2-01)
    # Check worst-case ratio of two-arm opposite-sign p=0.72 (known limitation in §7)
    rho_nom = 16.0 / 12.0
    m_072 = 1.0 / (rho_nom ** 0.72 - 1.0)
    d_opp = 1.2 * (12.0 ** -0.72 - 16.0 ** -0.72)
    l_opp = 2.0 * 1.2 * (16.0 ** -0.72)
    b_opp = cr1.band_r1(d_opp, d_opp)
    print(
        f"[7] Band arithmetic: m(0.72, 4/3)={m_072:.4f}; documented limitation (opp-sign p=0.72, c=+-1.2): "
        f"Delta={d_opp:.5f}, L(16)={l_opp:.5f} > band_r1={b_opp:.5f} (known limit in r1 §3/§7)"
    )
    print("\nALL INDEPENDENT SUY2D-R1 CHECKS COMPLETED (0 MPM steps).")


if __name__ == "__main__":
    main()
