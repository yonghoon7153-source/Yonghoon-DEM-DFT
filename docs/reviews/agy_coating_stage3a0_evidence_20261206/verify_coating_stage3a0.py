#!/usr/bin/env python3
"""Independent zero-simulation verification & counterexample suite for COAT3A0-1206.

Reviewer: AGY independent cross-rebuttal (not Codex).
Target request: docs/reviews/coating_stage3a0_prereg_draft_20261206.md (review pin 1255e9743).
Simulations executed: 0 time-integration steps (only pure algebra, analytical Bessel
eigenmodes, single P2G/projection/G2P operator evaluations at dt=0 / 1 step, and
read-only JSON/code inspection).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))

import coating_mpm_impact_pilot as pilot  # noqa: E402
import suyoung_u6_first_dev as u6  # noqa: E402


def j0_j1(x: np.ndarray | float):
    """Spectral-accuracy midpoint quadrature for Bessel J0, J1 on [0, pi]."""
    n_q = 512
    t = np.linspace(0.0, math.pi, n_q, endpoint=False) + 0.5 * math.pi / n_q
    s = np.sin(t)
    xs = np.outer(np.atleast_1d(np.asarray(x, dtype=float)), s)
    j0 = np.mean(np.cos(xs), axis=1)
    j1 = np.mean(np.cos(t[None, :] - xs), axis=1)
    if np.ndim(x) == 0:
        return float(j0[0]), float(j1[0])
    return j0, j1


def seed_single_se_disk_halfcell(center, radius: float, grid: int):
    """Recommended half-cell-offset 2x2 seeding (eliminates 1-ULP IEEE-754 parity drop)."""
    spacing = 0.5 / float(grid)
    k = math.ceil(float(radius) / spacing)
    local = (np.arange(-k, k) + 0.5) * spacing
    pts = np.array(
        [
            (center[0] + dx, center[1] + dy)
            for dx in local
            for dy in local
            if dx * dx + dy * dy <= radius * radius
        ],
        dtype=float,
    )
    vols = np.full(len(pts), math.pi * float(radius) ** 2 / len(pts), dtype=float)
    return pts, vols


def main() -> None:
    mat = u6.load_material()
    E, NU, RHO = float(mat.E), float(mat.NU), float(mat.RHO)
    MU, LAM, YIELD = float(mat.MU), float(mat.LAM), float(mat.YIELD)
    sigma_y = 0.04 * E
    c_p = math.sqrt((LAM + 2.0 * MU) / RHO)
    c_s = math.sqrt(MU / RHO)
    v_b = 0.03 * c_s
    R_SE, R_AM = 0.03, 0.18
    D_SE = 2.0 * R_SE
    H_REF = 0.005

    print("=== [0] MATERIAL, CFL, SPEED, AND GEOMETRY CONSTANTS ===")
    print(f"E={E}, NU={NU}, RHO={RHO}, MU={MU:.8f}, LAM={LAM:.8f}")
    print(f"mat.YIELD={YIELD:.8f} (= 0.04*sqrt(2/3)={0.04*math.sqrt(2.0/3.0):.8f}), sigma_y={sigma_y:.4f}")
    print(f"c_p={c_p:.6f}, c_s={c_s:.6f}, v_b=0.03*c_s={v_b:.7f}")
    for c in (12, 18, 24, 36, 48):
        g = round(c / D_SE)
        dt_cfl = 0.35 / (g * c_p)
        print(f"  {c:2d}c: grid={g:3d}, h={1.0/g:.6f}, dt_CFL={dt_cfl:.8e}")
    u_ref = (sigma_y**2 / E) * math.pi * R_SE**2
    print(f"U_ref = (sigma_y^2/E)*pi*R_SE^2 = {u_ref:.6e}")

    print("\n=== [1] P1-01: E0 ANALYTICAL BESSEL BREATHING & 1-TRANSFER APIC AFFINE KE ===")
    alpha = 2.0 * MU / (LAM + 2.0 * MU)

    def f_eig(val: float) -> float:
        j0, j1 = j0_j1(val)
        return val * j0 - alpha * j1

    xs_scan = np.linspace(0.1, 80.0, 4000)
    vals = np.array([f_eig(float(v)) for v in xs_scan])
    roots = []
    for i in range(len(xs_scan) - 1):
        if vals[i] * vals[i + 1] < 0.0:
            a, b = float(xs_scan[i]), float(xs_scan[i + 1])
            fa = float(vals[i])
            for _ in range(60):
                m = 0.5 * (a + b)
                fm = f_eig(m)
                if fa * fm <= 0.0:
                    b = m
                else:
                    a, fa = m, fm
            roots.append(0.5 * (a + b))
            if len(roots) == 25:
                break
    roots_arr = np.array(roots, dtype=float)
    rho = (np.arange(2000) + 0.5) / 2000.0
    drho = 1.0 / 2000.0
    C_n, ke_frac = [], []
    for xn in roots_arr:
        _, phi = j0_j1(xn * rho)
        ip = float(np.sum(rho * rho * phi) * drho)
        n2 = float(np.sum(rho * phi * phi) * drho)
        cn = ip / n2
        C_n.append(cn)
        ke_frac.append((cn * cn * n2) / 0.25)
    C_n_arr = np.array(C_n)
    ke_frac_arr = np.array(ke_frac)
    omegas = roots_arr * c_p / R_SE
    ts = np.linspace(0.0, 6.7096, 50000)
    Eel_over_K0 = np.sum(ke_frac_arr[:, None] * (np.sin(omegas[:, None] * ts[None, :]) ** 2), axis=0)
    max_eel_frac = float(np.max(Eel_over_K0))
    t_max_eel = float(ts[int(np.argmax(Eel_over_K0))])
    _, j1_at_1 = j0_j1(roots_arr)
    eps_tt_R = (v_b / c_p) * np.sum(((C_n_arr / roots_arr) * j1_at_1)[:, None] * np.sin(omegas[:, None] * ts[None, :]), axis=0)
    max_eps_tt = float(np.max(np.abs(eps_tt_R)))
    max_dev_diff = (2.0 * (LAM + MU) / (LAM + 2.0 * MU)) * max_eps_tt
    max_dev_norm = max_dev_diff / math.sqrt(2.0)
    yield_norm_lim = YIELD / (2.0 * MU)
    print(f"alpha=2*MU/(LAM+2*MU)={alpha:.6f}, x1={roots_arr[0]:.6f}, T1=2*pi/w1={2.0*math.pi/omegas[0]:.6f}")
    print(f"Mode-1 KE fraction={ke_frac_arr[0]*100:.4f}%, 25-mode sum={np.sum(ke_frac_arr)*100:.6f}%")
    print(f"max_t E_el(t)/K_tot(0) on [0,6.7096] = {max_eel_frac:.6f} at t={t_max_eel:.6f}")
    print(f"Free boundary r=R_SE: max||dev||={max_dev_norm:.6f} vs yield_lim={yield_norm_lim:.6f} ({max_dev_norm/yield_norm_lim*100:.2f}%, D_pl=0 safe)")

    for c in (12, 18, 24, 36):
        g = round(c / D_SE)
        h = 1.0 / g
        ctr = np.array([0.5, 0.5])
        x, vol = pilot.seed_single_se_disk(ctr, R_SE, g)
        v0 = (v_b / R_SE) * (x - ctr[None, :])
        C0_ex = np.broadcast_to((v_b / R_SE) * np.eye(2), (len(x), 2, 2)).copy()
        E_tr0 = 0.5 * float(vol @ np.einsum("pi,pi->p", v0, v0))
        E_af0 = 0.5 * (h * h / 4.0) * float(vol @ np.einsum("pij,pij->p", C0_ex, C0_ex))
        ratio_af = E_af0 / E_tr0

        nodes, w, _grad, offset = mat.stencil(x, g)
        key, slots = np.unique(nodes.ravel(), return_inverse=True)
        slots = slots.reshape(w.shape)
        wm = vol[:, None] * w
        flat = slots.ravel()
        mass = np.bincount(flat, weights=wm.ravel(), minlength=len(key))

        out_pair = {}
        for tag, C_in in (("C0_zero", np.zeros_like(C0_ex)), ("C0_exact", C0_ex)):
            mp = wm[:, :, None] * v0[:, None, :] + (vol[:, None, None] * w[:, :, None]) * np.einsum("pij,pqj->pqi", C_in, offset)
            mom = np.column_stack([np.bincount(flat, weights=mp[:, :, d].ravel(), minlength=len(key)) for d in range(2)])
            gv = np.divide(mom, mass[:, None], out=np.zeros_like(mom), where=mass[:, None] > 0.0)
            vel_s = gv[slots]
            v1 = np.einsum("pq,pqi->pi", w, vel_s)
            C1 = 4.0 * g * g * np.einsum("pq,pqi,pqj->pij", w, vel_s, offset)
            Kt1 = 0.5 * float(vol @ np.einsum("pi,pi->p", v1, v1))
            Ka1 = 0.5 * (h * h / 4.0) * float(vol @ np.einsum("pij,pij->p", C1, C1))
            out_pair[tag] = (Kt1, Kt1 + Ka1)

        KtA, KtotA = out_pair["C0_zero"]
        _, KtotB = out_pair["C0_exact"]
        overshoot_B = max_eel_frac * ratio_af
        print(
            f"  {c:2d}c (n={len(x):4d}): E_aff/E_tr0={ratio_af*100:.4f}% | "
            f"CaseA(C0=0) 1-xfer dE_tr={(KtA-E_tr0)/E_tr0*100:+.4f}% dK_tot={(KtotA-E_tr0)/E_tr0*100:+.4f}% | "
            f"CaseB(C0=ex) 1-xfer dK_tot={(KtotB-(E_tr0+E_af0))/(E_tr0+E_af0)*100:+.2e}% turn-pt overshoot>={overshoot_B*100:+.4f}%"
        )

    print("\n=== [2] P1-02: seed_single_se_disk 1-ULP IEEE-754 CARDINAL POINT DROP vs HALF-CELL FIX ===")
    am_c = np.array([0.50, 0.22])
    g0 = 0.6 / 200.0
    print("  [Current impact_pilot.seed_single_se_disk]")
    for c in (12, 18, 24, 36, 48):
        g = round(c / D_SE)
        h = 1.0 / g
        sp = 0.5 / g
        ctr = np.array([0.50, am_c[1] + R_AM + g0 + R_SE])
        x, _ = pilot.seed_single_se_disk(ctr, R_SE, g)
        max_dy = float(np.max(np.abs(x[:, 1] - ctr[1])))
        min_gap = float(np.min(np.linalg.norm(x - am_c[None, :], axis=1)) - R_AM)
        min_dp = min_gap - 0.25 * h
        kept = (c * sp) ** 2 <= R_SE * R_SE
        print(
            f"    {c:2d}c (g={g:3d}): cardinal_kept={str(kept):5s} n={len(x):4d} "
            f"2*max|dy|={2*max_dy:.6f} ({(2*max_dy/D_SE-1)*100:+.2f}%) "
            f"min_gap={min_gap:.6f} (min_dp-g0)/h={(min_dp-g0)/h:+.3f}"
        )
    print("  [Recommended half-cell-offset seeding]")
    for c in (12, 18, 24, 36, 48):
        g = round(c / D_SE)
        h = 1.0 / g
        ctr = np.array([0.50, am_c[1] + R_AM + g0 + R_SE])
        x, _ = seed_single_se_disk_halfcell(ctr, R_SE, g)
        max_dy = float(np.max(np.abs(x[:, 1] - ctr[1])))
        min_gap = float(np.min(np.linalg.norm(x - am_c[None, :], axis=1)) - R_AM)
        min_dp = min_gap - 0.25 * h
        print(
            f"    {c:2d}c (g={g:3d}): n={len(x):4d} "
            f"2*max|dy|={2*max_dy:.6f} ({(2*max_dy/D_SE-1)*100:+.2f}%) "
            f"min_gap={min_gap:.6f} (min_dp-g0)/h={(min_dp-g0)/h:+.3f}"
        )

    print("\n=== [3] P1-03: G-C L_c QUANTIZATION COUNTEREXAMPLE (EXACT L_c* = CONST) ===")
    hs = [1.0 / 300.0, 1.0 / 400.0, 1.0 / 600.0]
    Lc_vals = np.linspace(0.035, 0.065, 1000)
    for mode, fac in (("node_h_quant", 1.0), ("particle_h2_quant", 0.5)):
        n_pass = 0
        ex = None
        for Lc_star in Lc_vals:
            xs = [2.0 * math.floor((0.5 * Lc_star) / (fac * h)) * (fac * h) for h in hs]
            d1, d2 = xs[1] - xs[0], xs[2] - xs[1]
            rel = abs(d2) / abs(xs[2])
            insens = (abs(d1) <= 1e-6 * abs(xs[2])) and (abs(d2) <= 1e-6 * abs(xs[2]))
            if insens:
                ok = True
            else:
                same_sign = (d1 * d2 > 0.0)
                R_val = abs(d1) / abs(d2) if abs(d2) > 0.0 else float("inf")
                ok = (rel <= 0.05) and same_sign and (0.843 <= R_val <= 1.947)
            if ok:
                n_pass += 1
            elif ex is None and rel <= 0.03:
                ex = (float(Lc_star), xs, d1, d2, rel, abs(d1) / abs(d2) if abs(d2) > 0.0 else float("inf"))
        print(f"  {mode}: G-C PASS {n_pass}/1000 ({n_pass/10:.1f}%), FALSE FAIL {1000-n_pass}/1000")
        if ex:
            Ls, xs, d1, d2, rel, Rv = ex
            print(f"    CE: L_c*={Ls:.5f} -> x18={xs[0]:.5f}, x24={xs[1]:.5f}, x36={xs[2]:.5f} | rel={rel*100:.2f}%, d1={d1:+.5f}, d2={d2:+.5f}, R={Rv}")

    print("\n=== [4] P2-01: 1-STEP BLADE CONTACT W_proj SIGN & CONTACT G2P DISSIPATION ===")
    for c in (12, 24, 36):
        g = round(c / D_SE)
        h = 1.0 / g
        dt = 0.35 / (g * c_p)
        ctr = np.array([0.50, am_c[1] + R_AM + g0 + R_SE])
        x, vol = pilot.seed_single_se_disk(ctr, R_SE, g)
        y_b = ctr[1] + R_SE + 0.2 * h
        vxb, vyb = 0.0, -v_b
        nodes, w, _grad, offset = mat.stencil(x, g)
        nn = (g + 1) ** 2
        key, slots = np.unique(nodes.ravel(), return_inverse=True)
        slots = slots.reshape(w.shape)
        wm = vol[:, None] * w
        flat = slots.ravel()
        mass = np.bincount(flat, weights=wm.ravel(), minlength=len(key))
        gv = np.zeros((len(key), 2), dtype=float)
        xy = np.column_stack(np.divmod(key % nn, g + 1)) / float(g)
        K_pre = 0.5 * float(mass @ np.einsum("ki,ki->k", gv, gv))
        j_bn, j_bt = pilot.project_top_blade_unilateral(xy, mass, gv, y_b, vxb, vyb, dt, g, mu=0.5)
        K_post = 0.5 * float(mass @ np.einsum("ki,ki->k", gv, gv))
        dKc = K_post - K_pre
        Wb_ex = j_bt * vxb + (-j_bn) * vyb
        Wb_bad = j_bt * vxb + (+j_bn) * vyb
        Wproj_ex = dKc - Wb_ex
        Wproj_bad = dKc - Wb_bad
        vel_s = gv[slots]
        v1 = np.einsum("pq,pqi->pi", w, vel_s)
        C1 = 4.0 * g * g * np.einsum("pq,pqi,pqj->pij", w, vel_s, offset)
        K_tr1 = 0.5 * float(vol @ np.einsum("pi,pi->p", v1, v1))
        K_af1 = 0.5 * (h * h / 4.0) * float(vol @ np.einsum("pij,pij->p", C1, C1))
        print(
            f"  {c:2d}c: W_b_ex={Wb_ex:.4e}, W_proj_ex={Wproj_ex:.4e} (<=0:{Wproj_ex<=0}), "
            f"W_proj_wrong_sign={Wproj_bad:+.4e} (>0!), "
            f"D_g2p_APIC/K_post={(K_post-(K_tr1+K_af1))/K_post*100:.2f}%, "
            f"(K_post-K_tr1)/K_post={(K_post-K_tr1)/K_post*100:.2f}%"
        )

    print("\n=== [5] P2-02 (3h vs eps) & P2-03 (G-theta SLOW REBOUND) ===")
    eps = 0.25 * R_SE
    for c in (12, 18, 24, 36):
        h = 1.0 / round(c / D_SE)
        print(f"  {c:2d}c: 1.5h={1.5*h:.5f}, 3h={3.0*h:.5f}, eps={eps:.5f}, 3h<=eps: {3.0*h <= eps + 1e-12}")
    for t_hf in (0.0, 1.0, 2.0):
        gap = 0.0045 + 0.0020 * t_hf
        if gap >= eps:
            span = 0.0
        else:
            R1, R2, d = R_AM + eps, R_SE, R_AM + R_SE + gap
            cos_a = (R1 * R1 + d * d - R2 * R2) / (2.0 * R1 * d)
            span = 2.0 * math.degrees(math.acos(max(-1.0, min(1.0, cos_a))))
        print(f"  G-theta slow rebound (v_reb=0.002, gap_0=0.0045): t_hold={t_hf:.1f}, gap={gap:.4f}, theta_gap={span:.2f} deg")

    print("\n=== [6] P3-02 (HERTZ EXACT SUBSURFACE YIELD), P3-04 (STEPS & 2B MEDIAN), & STAGE 2C JSON ===")
    us = np.linspace(0.0, 2.0, 20001)
    sxx = -((1.0 + 2.0 * us * us) / np.sqrt(1.0 + us * us) - 2.0 * us)
    syy = -1.0 / np.sqrt(1.0 + us * us)
    szz = NU * (sxx + syy)
    svm_3d = np.sqrt(0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2))
    svm_2d = math.sqrt(3.0 / 2.0) * (np.abs(sxx - syy) / math.sqrt(2.0))
    p0_2d = sigma_y / float(np.max(svm_2d))
    p0_3d = sigma_y / float(np.max(svm_3d))
    R_star = 1.0 / (1.0 / R_SE + 1.0 / R_AM)
    E_star = E / (1.0 - NU * NU)
    a_draft = 2.0 * R_star * sigma_y / E_star
    a_2d = 2.0 * R_star * p0_2d / E_star
    a_3d = 2.0 * R_star * p0_3d / E_star
    print(f"Hertz: R*={R_star:.6f}, E*={E_star:.6f}")
    print(f"  draft (p0=sy):     a={a_draft:.6f}, a/R*={a_draft/R_star:.4f}, a/h={[round(a_draft*round(c/D_SE),3) for c in (12,18,24,36,48)]}")
    print(f"  2D code J2 ({p0_2d/sigma_y:.3f}sy): a={a_2d:.6f}, a/R*={a_2d/R_star:.4f}, a/h={[round(a_2d*round(c/D_SE),3) for c in (12,18,24,36,48)]}")
    print(f"  3D pl-str  ({p0_3d/sigma_y:.3f}sy): a={a_3d:.6f}, a/R*={a_3d/R_star:.4f}, a/h={[round(a_3d*round(c/D_SE),3) for c in (12,18,24,36,48)]}")

    # Phase durations & step counts
    H = D_SE + g0
    u_pinch = 0.40 * H + 0.8 * H_REF
    u_rel = (0.15 * H - 0.5 * H_REF) + u_pinch
    T_p, T_d, T_r, T_h = u_pinch / v_b, 1.0, u_rel / v_b, 2.0
    T_sh = (1.2 * D_SE) / v_b
    dt36, dt24, dt12 = 0.35 / (600 * c_p), 0.35 / (400 * c_p), 0.35 / (200 * c_p)
    net_comp = (u_pinch - 0.5 * H_REF - g0) / D_SE
    print(f"Single-disk H={H:.4f}, u_pinch={u_pinch:.5f}, net_disk_comp={net_comp*100:.2f}% D_SE")
    print(f"Phase sums (ceil per phase vs ceil total):")
    for name, Ts, dt in (
        ("A (36c dt)", (T_p, T_d, T_r, T_h), dt36),
        ("At (24c dt)", (T_p, T_d, T_r, T_h), dt24),
        ("At (24c dt/2)", (T_p, T_d, T_r, T_h), 0.5 * dt24),
        ("At (24c dt/4)", (T_p, T_d, T_r, T_h), 0.25 * dt24),
        ("D1 (24c dt)", (T_p, T_sh, T_r, T_h), dt24),
        ("D2 (24c dt)", (T_p, T_d, T_r, T_h), dt24),
    ):
        per = [math.ceil(T / dt) for T in Ts]
        print(f"  {name:14s}: sum_per_phase={sum(per):6d} {per} vs ceil_total={math.ceil(sum(Ts)/dt):6d}")
    print(f"  B (12c, 24c): {math.ceil(1.0/dt12)}, {math.ceil(1.0/dt24)}")
    print(f"  D2 static friction threshold tan(5 deg) = {math.tan(math.radians(5.0)):.6f}")

    # Stage 2B receipts & Stage 2C JSON check
    s2b_dir = REPO / "docs/reviews/coating_mpm_cluster_stage2b_20261203/results/arm_receipts"
    ms2b = sorted(
        json.loads(fp.read_text(encoding="utf-8"))["elapsed_s"]
        / json.loads(fp.read_text(encoding="utf-8"))["steps_done"]
        * 1000.0
        for fp in sorted(s2b_dir.glob("*_result.json"))
    )
    print(f"Stage 2B (n={len(ms2b)}): min={ms2b[0]:.4f}, median={float(np.median(ms2b)):.4f}, max={ms2b[-1]:.4f} ms/step, max_ms/pt={ms2b[-1]/3087:.6f}")

    oa = json.loads((REPO / "docs/reviews/agy_master_handoff_20261206/results_summaries/stage2c_offline_analysis.json").read_text(encoding="utf-8"))
    exits = oa["qc"]["domain_exit_arms"]
    f_ex = [a for a in exits if a.startswith("C2C_F_")]
    s_ex = [a for a in exits if a.startswith("C2C_S_")]
    c313_1 = oa["evaluation"]["grid_convergence_triplets"]["s202_mu50"]["max_window_mean_pinch"]["F"]
    c313_2 = oa["evaluation"]["grid_convergence_triplets"]["s101_mu50"]["primary_peak_pinch"]["F"]
    print(f"Stage 2C C3-01: domain_exit={len(exits)} (F={len(f_ex)}/18, S={len(s_ex)}/18)")
    print(f"Stage 2C C3-13 #1 (s202 mu0.5 F win):  {c313_1['x12']:.6f} -> {c313_1['x18']:.6f} -> {c313_1['x24']:.6f} ({c313_1['status']})")
    print(f"Stage 2C C3-13 #2 (s101 mu0.5 F peak): {c313_2['x12']:.6f} -> {c313_2['x18']:.6f} -> {c313_2['x24']:.6f} ({c313_2['status']})")

    # Verify G-C R(p) bounds
    R_grid = lambda p: (4.0**p - 3.0**p) / (3.0**p - 2.0**p)
    print(f"G-C R_grid(0.5)={R_grid(0.5):.6f}, R_grid(3.0)={R_grid(3.0):.6f}; R_dt(0.5)={2**0.5:.6f}, R_dt(3.0)={2**3:.1f}")


if __name__ == "__main__":
    main()
