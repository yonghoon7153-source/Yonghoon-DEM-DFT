#!/usr/bin/env python3
"""Independent deterministic verification & counterexamples for MXD3-EXPREQ-1223.

Reads only authorized repository files under the review pin, makes zero mutations
to the repository, runs no DEM simulations, and touches no restricted files.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REQ_DIR = ROOT / "docs/reviews/mixer_d3_experiment_request_20261223"
R1B3_DIR = ROOT / "docs/data/mixer_d3_r1b3_readout_436522_20261223"
B1_PATH = ROOT / "docs/reviews/mixer_b1_pair_return_20261122/readback.json"
B2_MAP_PATH = ROOT / "docs/reviews/mixer_b2_pair_return_20261124/b2_u_c_contacts.json"
B2_N3_PATH = ROOT / "docs/data/mixer_b2_readout_400600_20261209/out/readout.json"
PLAN_PATH = ROOT / "docs/reviews/mixer_precal_map_draft_evidence_20261104/planning_arithmetic.json"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def g_curv(r_probe: float, r_sub_se: float, r_sub_ncm: float) -> float:
    rstar_se = r_probe if math.isinf(r_sub_se) else (r_probe * r_sub_se) / (r_probe + r_sub_se)
    rstar_ncm = r_probe if math.isinf(r_sub_ncm) else (r_probe * r_sub_ncm) / (r_probe + r_sub_ncm)
    return rstar_ncm / rstar_se


def rumpf_geom(r_asp: float, r_probe: float, h0: float) -> float:
    return (r_asp * r_probe) / (r_asp + r_probe) + r_probe / ((1.0 + r_asp / h0) ** 2)


def main() -> int:
    print("=== MXD3-EXPREQ-1223 INDEPENDENT VERIFICATION ===")

    # ------------------------------------------------------------------
    # 1. Target fingerprints & recompute_check.py
    # ------------------------------------------------------------------
    print("\n[1] TARGET FINGERPRINTS & RECOMPUTE CHECK")
    for rel in (
        "docs/reviews/mixer_d3_experiment_request_20261223/request.md",
        "docs/reviews/mixer_d3_experiment_request_20261223/README.md",
        "docs/reviews/mixer_d3_experiment_request_20261223/make_fig.py",
        "docs/reviews/mixer_d3_experiment_request_20261223/fig_request.csv",
        "docs/reviews/mixer_d3_experiment_request_20261223/fig_request.png",
        "docs/reviews/mixer_d3_experiment_request_20261223/fig_request.svg",
    ):
        p = ROOT / rel
        print(f"  {rel}: bytes={p.stat().st_size} sha256={sha256_file(p)}")

    rc_chk = subprocess.run(
        [sys.executable, "-I", str(R1B3_DIR / "recompute_check.py"), str(ROOT)],
        capture_output=True,
        text=True,
        check=True,
    )
    last_line = rc_chk.stdout.strip().splitlines()[-1]
    assert last_line == "problems: 0", last_line
    print(f"  recompute_check.py: rc={rc_chk.returncode} tail={last_line!r}")

    # Non-mutating make_fig.py check in isolated temp dir
    with tempfile.TemporaryDirectory(prefix="mxd3_fig_chk_") as td:
        sub = Path(td) / "docs/reviews/mixer_d3_experiment_request_20261223"
        sub.mkdir(parents=True)
        src = (REQ_DIR / "make_fig.py").read_text(encoding="utf-8")
        patched = src.replace("ROOT = HERE.parents[2]", f"ROOT = Path({str(ROOT)!r})")
        (sub / "make_fig.py").write_text(patched, encoding="utf-8")
        r_fig = subprocess.run(
            [sys.executable, "-B", str(sub / "make_fig.py")],
            capture_output=True,
            text=True,
            check=True,
        )
        csv_orig = (REQ_DIR / "fig_request.csv").read_bytes()
        csv_new = (sub / "fig_request.csv").read_bytes()
        assert csv_orig == csv_new
        missing_glyph_warns = r_fig.stderr.count("missing from font(s)")
        print(
            f"  make_fig.py (non-mutating): rc={r_fig.returncode} "
            f"csv_byte_identical={csv_orig == csv_new} csv_bytes={len(csv_orig)} "
            f"font_selected={r_fig.stdout.strip()!r} missing_glyph_warnings={missing_glyph_warns}"
        )

    # ------------------------------------------------------------------
    # 2. A1: Primary source vs fig_request.csv & n=1 vs n=3 at 21x
    # ------------------------------------------------------------------
    print("\n[2] A1 PRIMARY SOURCE AUDIT & 21x n=1 VS n=3 COMPARISON")
    r1b3 = json.loads((R1B3_DIR / "out/readout.json").read_text(encoding="utf-8"))
    b1 = json.loads(B1_PATH.read_text(encoding="utf-8"))
    b2_map = json.loads(B2_MAP_PATH.read_text(encoding="utf-8"))
    b2_n3 = json.loads(B2_N3_PATH.read_text(encoding="utf-8"))
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))

    csv_rows = list(csv.DictReader((REQ_DIR / "fig_request.csv").read_text(encoding="utf-8").splitlines()))
    assert len(csv_rows) == 6
    max_csv_err = 0.0
    for row in csv_rows:
        ind = row["indicator"]
        bo = float(row["se_se_force_over_weight"])
        if math.isclose(bo, 0.21244):
            src_u = 100.0 * b1["arms"]["U"]["contact"][ind]["bin1_mean"]
            src_c = 100.0 * b1["arms"]["C"]["contact"][ind]["bin1_mean"]
        elif math.isclose(bo, 21.244):
            src_u = 100.0 * b2_map["metrics"][ind]["B2_U"]["mean"]
            src_c = 100.0 * b2_map["metrics"][ind]["B2_C"]["mean"]
        elif math.isclose(bo, 212.44):
            src_u = 100.0 * r1b3["indicators"]["main"][ind]["U"]["bin1_mean"]
            src_c = 100.0 * r1b3["indicators"]["main"][ind]["C"]["bin1_mean"]
        else:
            raise AssertionError(f"Unexpected Bo: {bo}")
        src_n0 = 100.0 * r1b3["indicators"]["main"][ind]["N0"]["bin1_mean"]
        for got_s, exp_v in (
            (row["weak_ncm_percent"], src_u),
            (row["equal_ncm_percent"], src_c),
            (row["no_attraction_percent"], src_n0),
        ):
            assert got_s == f"{exp_v:.4f}", (ind, bo, got_s, f"{exp_v:.4f}")
            max_csv_err = max(max_csv_err, abs(float(got_s) - exp_v))
    print(f"  fig_request.csv 6x3 cells exact 4-dp match: True (max_round_diff={max_csv_err:.6f} %)")

    # Exact rounding of request.md headline numbers
    r3_att_u = 100.0 * r1b3["indicators"]["main"]["se_attached_any_frac"]["U"]["bin1_mean"]
    r3_att_c = 100.0 * r1b3["indicators"]["main"]["se_attached_any_frac"]["C"]["bin1_mean"]
    r3_cl_u = 100.0 * r1b3["indicators"]["main"]["se_frac_in_clusters"]["U"]["bin1_mean"]
    r3_cl_c = 100.0 * r1b3["indicators"]["main"]["se_frac_in_clusters"]["C"]["bin1_mean"]
    print(
        f"  R1_B3 (212.44, n=1): attached U={r3_att_u:.4f}% ({r3_att_u:.1f}%) C={r3_att_c:.4f}% ({r3_att_c:.1f}%)"
        f" | clusters U={r3_cl_u:.4f}% ({r3_cl_u:.1f}%) C={r3_cl_c:.4f}% ({r3_cl_c:.1f}%)"
    )

    # B1 coordinate rounding intervals (zero inclusion -> "구분 안 됨")
    for ind in ("se_attached_any_frac", "se_frac_in_clusters"):
        u = b1["arms"]["U"]["contact"][ind]
        c = b1["arms"]["C"]["contact"][ind]
        lo = 100.0 * (c["bin1_mean_lo"] - u["bin1_mean_hi"])
        hi = 100.0 * (c["bin1_mean_hi"] - u["bin1_mean_lo"])
        diff = 100.0 * (c["bin1_mean"] - u["bin1_mean"])
        assert lo <= 0.0 <= hi
        print(f"  B1 (0.21244, n=1) {ind}: C-U={diff:+.4f}%p coord_range=[{lo:+.2f}, {hi:+.2f}]%p (includes_0=True)")

    # 21x comparison: Figure 1 (n=1 seed 32452843) vs Section 4 (n=3 B2 readout 400600)
    for ind in ("se_attached_any_frac", "se_frac_in_clusters"):
        u1 = 100.0 * b2_map["metrics"][ind]["B2_U"]["mean"]
        c1 = 100.0 * b2_map["metrics"][ind]["B2_C"]["mean"]
        d1 = 100.0 * b2_map["metrics"][ind]["B2_C_minus_U_mean"]
        us = [b2_n3["pairs"][p]["metrics"][ind]["U_percent"] for p in ("B2S2", "B2S3", "B2S4")]
        cs = [b2_n3["pairs"][p]["metrics"][ind]["C_percent"] for p in ("B2S2", "B2S3", "B2S4")]
        u3 = sum(us) / 3.0
        c3 = sum(cs) / 3.0
        m3 = b2_n3["aggregate"]["metrics"][ind]
        ci = m3["ci95_pp"]
        print(
            f"  21x {ind}: fig1_n1(U={u1:.4f}%,C={c1:.4f}%,d={d1:+.4f}%p) vs "
            f"sec4_n3(U={u3:.4f}%,C={c3:.4f}%,d={m3['seed_mean_pp']:+.4f}%p,ci95=[{ci[0]:+.3f},{ci[1]:+.3f}]%p,cat={m3['category']})"
        )
    print(f"  B2 n=3 aggregate both_practical_directions={b2_n3['aggregate']['both_practical_directions']}")

    # SJKR Bo_code vs Bo_po = Bo_code / 6.75 & real 1um SE Bo vs CGF=151.4 parcel
    # Analytic SJKR pull-off: maximize A*d - A*d0^(-1/2)*d^(3/2) -> d_po = (4/9)*d0 -> F_po = (4/27)*A*d0 = (1/6.75)*F_coh(d0)
    sjkr_ratio = Fraction(27, 4)
    assert sjkr_ratio == Fraction(675, 100)
    bo_codes = plan["Bo_proposals"]
    bo_pos = plan["Bo_po_proposals"]
    for bc, bp in zip(bo_codes, bo_pos):
        assert abs(bc / float(sjkr_ratio) - bp) < 1e-12
    rho_se = 1640.0
    g = 9.81
    r_real = 0.5e-6
    cgf = 151.4
    gamma_se_cons = 0.010
    f_real = 1.5 * math.pi * (2.0 * gamma_se_cons) * (r_real / 2.0)
    w_real = (4.0 / 3.0) * math.pi * (r_real ** 3) * rho_se * g
    bo_real = f_real / w_real
    print(
        f"  SJKR Bo_code/Bo_po={sjkr_ratio} ({float(sjkr_ratio):.2f}): "
        f"Bo_code={bo_codes} -> Bo_po={[round(x, 4) for x in bo_pos]}"
    )
    print(
        f"  Real 1um SE (lab20261014 rho=1640, gamma=10 mJ/m^2): "
        f"Bo_real={bo_real:.3e} vs CGF^2={cgf**2:.1f} (parcel diameter={2*r_real*cgf*1e6:.1f} um)"
    )

    # ------------------------------------------------------------------
    # 3. MXD3EXA-P101 (P1): AFM pull-off force ratio curvature & roughness reversal
    # ------------------------------------------------------------------
    print("\n[3] MXD3EXA-P101 (P1) AFM CURVATURE & ROUGHNESS COUNTEREXAMPLES")
    w_r010 = math.sqrt(0.10)
    w_r100 = math.sqrt(1.00)
    thresh_p = 1.0 / 1.8
    thresh_s = 1.0 / 1.6
    print(
        f"  Model W_AS/W_SS (flat equal-R*): r=0.10 -> {w_r010:.4f}, r=1.00 -> {w_r100:.4f}; "
        f"thresholds: AM_P={thresh_p:.4f} (r={thresh_p**2:.5f}), AM_S={thresh_s:.4f} (r={thresh_s**2:.5f})"
    )
    # Cross-check planning_arithmetic.json illustrative sphere-sphere ratios
    pa_010 = next(x for x in plan["force_ratios_illustrative"] if math.isclose(x["rho"], 0.1))
    assert abs(pa_010["AM_P"] - 1.8 * w_r010) < 1e-12
    assert abs(pa_010["AM_S"] - 1.6 * w_r010) < 1e-12

    for label, rp, rse, rncm in (
        ("flat_SE_vs_flat_NCM (Rp=2.5um)", 2.5, math.inf, math.inf),
        ("powder_Rp0.5um_vs_SE0.5_AMP4.5", 0.5, 0.5, 4.5),
        ("powder_Rp0.5um_vs_SE0.5_AMS2.0", 0.5, 0.5, 2.0),
        ("powder_Rp2.5um_vs_SE0.5_AMP4.5", 2.5, 0.5, 4.5),
        ("powder_Rp2.5um_vs_SE0.5_AMS2.0", 2.5, 0.5, 2.0),
        ("flat_SE_vs_part_AMS2.0_Rp2.0um", 2.0, math.inf, 2.0),
    ):
        gc = g_curv(rp, rse, rncm)
        f010 = gc * w_r010
        f100 = gc * w_r100
        flip_u = f010 > 0.56
        flip_c = f100 < 0.56
        print(
            f"  {label:32s}: G_curv={gc:.4f} | r=0.10 -> F_ratio={f010:.4f} (>0.56_flip={flip_u}) "
            f"| r=1.00 -> F_ratio={f100:.4f} (<0.56_flip={flip_c})"
        )

    # Rumpf roughness reversal on macroscopically flat substrates
    h0 = 0.3e-9
    rp_m = 2.5e-6
    gr_uncoated = rumpf_geom(80e-9, rp_m, h0) / rumpf_geom(20e-9, rp_m, h0)
    fr_uncoated = gr_uncoated * w_r010
    gr_coated = rumpf_geom(15e-9, rp_m, h0) / rumpf_geom(60e-9, rp_m, h0)
    fr_coated = gr_coated * w_r100
    assert fr_uncoated > 1.0 and fr_coated < 0.56
    print(
        f"  Rumpf_flat_uncoated (ra_SE=20nm, ra_NCM=80nm, Rp=2.5um): "
        f"geom_ratio={gr_uncoated:.4f} | W_ratio={w_r010:.4f} -> F_ratio={fr_uncoated:.4f} (flips >0.56 & >1.0)"
    )
    print(
        f"  Rumpf_flat_coated   (ra_SE=60nm, ra_cNCM=15nm, Rp=2.5um): "
        f"geom_ratio={gr_coated:.4f} | W_ratio={w_r100:.4f} -> F_ratio={fr_coated:.4f} (flips <0.56 & <0.3)"
    )

    # ------------------------------------------------------------------
    # 4. MXD3EXA-P102 (P1): Precision gap, intermediate split, missing coated branch
    # ------------------------------------------------------------------
    print("\n[4] MXD3EXA-P102 (P1) PRECISION GAP, BIMODAL SPLIT & COATED BRANCH")
    hw = 0.30
    sep_03_10 = (0.3 + hw) < (1.0 - hw)
    obs_mid = 0.50
    ci_lo, ci_hi = obs_mid - hw, obs_mid + hw
    straddles_both = (ci_lo < thresh_p < ci_hi) and (ci_lo < thresh_s < ci_hi)
    assert sep_03_10 and straddles_both
    print(
        f"  Precision half_width=+/-{hw:.2f}: separates 0.3 vs 1.0={sep_03_10} "
        f"([0.00,0.60] vs [0.70,1.30]), but obs=0.50 -> [{ci_lo:.2f},{ci_hi:.2f}] straddles 0.56 & 0.63={straddles_both}"
    )

    w_mid = 0.59
    f_amp = 1.8 * w_mid
    f_ams = 1.6 * w_mid
    assert f_amp > 1.0 and f_ams < 1.0
    print(
        f"  Intermediate W_ratio={w_mid:.2f} (r={w_mid**2:.4f}): "
        f"AM_P force_ratio={f_amp:.3f} (>1, SE-AM wins) vs AM_S force_ratio={f_ams:.3f} (<1, SE-SE wins)"
    )
    print("  Coated-failure counterexample: (A=strong, B_uncoated=0.30, B_coated=0.32) -> sec3 has no coated-NCM check")

    # ------------------------------------------------------------------
    # 5. MXD3EXA-P103 (P1): Collinear friction-cohesion & finite-grid S=empty
    # ------------------------------------------------------------------
    print("\n[5] MXD3EXA-P103 (P1) COLLINEARITY (D3K-01) & FINITE-GRID GAP")
    # Linearized local model: dHR = a1*d(lnBo) + b1*d(mu_r), dTheta = a2*d(lnBo) + b2*d(mu_r)
    a1, b1 = 0.08, 0.40
    a2, b2 = 6.0, 30.0
    det = a1 * b2 - a2 * b1
    assert abs(det) < 1e-12
    det_clean = 0.0 if abs(det) < 1e-15 else det
    d_ln_bo = math.log(3.0)   # 3x higher Bo
    d_mu_r = -(a1 / b1) * d_ln_bo
    d_hr = a1 * d_ln_bo + b1 * d_mu_r
    d_th = a2 * d_ln_bo + b2 * d_mu_r
    assert abs(d_hr) < 1e-12 and abs(d_th) < 1e-12
    print(
        f"  Collinear Jacobian (b1/a1={b1/a1:.1f} == b2/a2={b2/a2:.1f}, det={det_clean:.1f}): "
        f"Bo x3.00 (d_lnBo={d_ln_bo:+.4f}) + d_mu_r={d_mu_r:+.4f} -> dHR={d_hr:.1e}, dTheta={d_th:.1e} (identical T1 & T2)"
    )
    gap_ratio = bo_codes[1] / bo_codes[0]
    print(
        f"  Unsimulated map gap: Bo_code[0]={bo_codes[0]} -> Bo_code[1]={bo_codes[1]} "
        f"(factor={gap_ratio:.1f}x, 0 simulations inside)"
    )

    # ------------------------------------------------------------------
    # 6. MXD3EXA-P204 (P2): Polar / non-geometric-mean counterexample
    # ------------------------------------------------------------------
    print("\n[6] MXD3EXA-P204 (P2) OWENS-WENDT POLAR COUNTEREXAMPLE")
    gd_se, gp_se = 40.0, 0.0
    gd_ncm, gp_ncm = 4.0, 36.0
    w_ss = 2.0 * (gd_se + gp_se)
    w_aa = 2.0 * (gd_ncm + gp_ncm)
    w_as = 2.0 * (math.sqrt(gd_se * gd_ncm) + math.sqrt(gp_se * gp_ncm))
    r_app = (w_as / w_ss) ** 2
    ncm_over_se_true = w_aa / w_ss
    ncm_over_se_gm = r_app
    print(
        f"  SE=(d=40,p=0), NCM=(d=4,p=36) mJ/m^2: W_AS/W_SS={w_as/w_ss:.4f} (implied r_GM={r_app:.4f}) "
        f"vs true W_AA/W_SS={ncm_over_se_true:.4f} ({ncm_over_se_true/ncm_over_se_gm:.1f}x geometric-mean prediction)"
    )

    print("\nALL_CHECKS_DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
