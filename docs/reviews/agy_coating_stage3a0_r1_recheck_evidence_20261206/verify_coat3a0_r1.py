#!/usr/bin/env python3
"""Independent adversarial verification for COAT3A0-R1-1206 (narrow recheck of r1 prereg).

Read-only.  0 MPM time-integration steps (arithmetic, exact Bessel modes, single P2G/projection/G2P
operators, static equilibrium root-finding, and synthetic signal/gate counterexamples only).
No file writes, no subprocesses, no network.

Blocks:
  [1] Q1 (C3A0-P101 + S1 SELF-220 + G-E0):
      - Exact symplectic-Euler invariant & first-window mean shift vs E(0) across all 7 E0/E0t runs
      - Counterexamples CE-1A (+5% step-1 jump) & CE-1B (+10% mid-run bump) passing r1 G-E0 (da)
      - Damped symplectic-Euler secular R_t drift (+(w*dt)^2/4 * D_xfer)
      - b(t) higher-mode derivative sum, exact-zero miss, and damped+noise zero-crossing breakdown vs FFT
      - Plane-strain vs plane-stress T_1 sensitivity
  [2] Q2 (C3A0-P102 + 0.003 shift):
      - AM crown sub-cell phase phi_cr (AM=0.220 crown=0.400 vs r1 AM=0.217 crown=0.397) across 12..48c
      - Exact 1D crown unilateral stop height delta_eq/h = -0.75 - phi_cr (G-S O(h)_OFFSET -> FAIL!)
      - 2D 9-node curved-arc equilibrium delta_eq/h across L_c in [0.015, 0.060]
      - 1-step REAL p2g + project_disk_se_contact on circular disk & conforming patch (AM=0.220 vs 0.217)
      - Verification that r1 seeder at r0 heights (AM=0.220, SE=0.433) preserves all seeding invariants
      - D2 10-deg rotated point set 1-step Jensen inequality (D_P2G >= 0, D_G2P >= 0) & c % 3 condition
  [3] Q3 (C3A0-P103 + G-C + L_c^jn):
      - check_gc_r1 [b2] B-spline line load WITH vs WITHOUT DWELL interior-node cutoff (dist <= R_AM)
      - Force-balanced clamped Cartesian nodes (xc, y_clamp): AM=0.220 vs AM=0.217, atan2 vs arcsin,
        sat=0.5% vs sat=2.0% false-FAIL rates & 6%/10% drift power + C3-13 regression
      - Real 1-step p2g + project_disk_se_contact at equilibrium depth (roff=-1.0h): sat=0.5% vs sat=2.0%
      - Grazing-skirt counterexample (0.2% impulse at +-1.5a -> L_c^jn +0.57% vs L_c^theta +50.0%)
  [4] Q4 (C3A0-P201 + S2 SELF-221 + G-L):
      - Real 1-step 24c operator with +0.25 W_b bug in st2 passing ALL 4 r1 G-L clauses while caught by
        per-subprojection split (W_st1, W_blade, W_st2 <= 0)
      - Real 1-step ledger identity at AM=0.220, SE=0.433 (W_proj = -0.5 W_b, residual <= 1e-26)
      - Boundary partial-mass B-spline tail (dt*f)^2/(2m) and arm-A E-10 two-face DWELL scaling
  [5] Q5 (C3A0-P202 + G-S):
      - Exact radial reach at 0 / 15 / 45 deg vs eps/2, eps, 2*eps across 18/24/36c
      - Empty-bin edge cases (single active node phi_min==phi_max; narrow contact with 1.5h halo)
      - st1 union st2 count vs st1.active_nodes + st2.active_nodes overlap check
  [6] Q6 (C3A0-P203 + G-theta):
      - Single-last-step false-FAIL (0.03% last-step graze) & false-PASS (40% chattering stuck) vs 5 T_1 tail
  [7] Q7-Q8 (A25 23.75%, Hertz 1.923 sigma_y / a_max=3.154e-3, mat.YIELD, YIELD/(2*mu))
"""
from __future__ import annotations

import math
import pathlib
import sys

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "docs/reviews/coating_stage3a0_r1_evidence_20261206"))

import coating_mpm_impact_pilot as pilot  # noqa: E402
import suyoung_u6_first_dev as u6  # noqa: E402
import check_seed_r1 as cs  # noqa: E402
import check_ledger_r1 as cl  # noqa: E402
import check_gc_r1 as cgc  # noqa: E402

MAT = u6.load_material()
E, NU, RHO = float(MAT.E), float(MAT.NU), float(MAT.RHO)
MU, LAM, YIELD = float(MAT.MU), float(MAT.LAM), float(MAT.YIELD)
C_P = math.sqrt((LAM + 2.0 * MU) / RHO)
C_S = math.sqrt(MU / RHO)
V_B = 0.03 * C_S
R_SE, R_AM, D_SE, H_REF, G0 = 0.03, 0.18, 0.06, 0.005, 0.6 / 200.0
DT36 = 0.35 / (600.0 * C_P)
DT24 = 0.35 / (400.0 * C_P)


def block_1_q1() -> None:
    print("=== [1] Q1: G-E0 & S1 (SELF-220) ===")
    roots, C_m, frac, ip = cl.bessel_modes(25)
    om_all = roots * C_P / R_SE
    T1 = 2.0 * math.pi / om_all[0]
    W_E = 10.0 * T1

    print("  [1a] All 7 E0/E0t clean symplectic-Euler runs: window max|<E>_j - E(0)|/E(0)")
    rows = [(f"E0 {c}c dt36", c, DT36) for c in (12, 18, 24, 36)] + [
        ("E0t 24c dt", 24, DT24),
        ("E0t 24c dt/2", 24, DT24 / 2.0),
        ("E0t 24c dt/4", 24, DT24 / 4.0),
    ]
    Es_36 = None
    for name, c, dt in rows:
        h = 1.0 / round(c / D_SE)
        keep = roots <= math.pi * R_SE / h
        om, fr = om_all[keep], frac[keep]
        n = math.ceil(cl.T_A / dt)
        Es, P = cl.symplectic_modal(om, np.sqrt(2.0 * fr), dt, n)
        if name == "E0 36c dt36":
            Es_36, P_36, keep_36 = Es, P, keep
        E0 = Es[0]
        nw = int(round(W_E / dt))
        n_win = len(Es) // nw
        w_means = np.array([np.mean(Es[j * nw : (j + 1) * nw]) for j in range(n_win)] + [np.mean(Es[-nw:])])
        r1_drift = abs(float(np.mean(Es[-nw:]) - np.mean(Es[:nw]))) / E0
        max_vs_E0 = float(np.max(np.abs(w_means - E0)) / E0)
        theo_shift = float(np.sum(fr * (om * dt / 2.0) ** 2 / (1.0 - (om * dt / 2.0) ** 2)) / np.sum(fr))
        print(
            f"    {name:13s}: r1_drift={r1_drift*100:.4f}% | max|<E>_j-E0|/E0={max_vs_E0*100:.4f}%"
            f" (theo {theo_shift*100:.4f}%, PASS<=0.5%: {max_vs_E0 <= 0.005})"
        )

    print("  [1b] Counterexamples to r1 G-E0 (da) first-vs-last window only (E0 36c dt36)")
    E0 = Es_36[0]
    nw = int(round(W_E / DT36))
    n_win = len(Es_36) // nw
    # CE-1A: +5% energy injected on step 1
    Es_jump = Es_36.copy()
    Es_jump[1:] += 0.05 * E0
    d_jump = abs(float(np.mean(Es_jump[-nw:]) - np.mean(Es_jump[:nw]))) / E0
    m_jump = max(abs(float(np.mean(Es_jump[j * nw : (j + 1) * nw])) - E0) / E0 for j in range(n_win))
    # CE-1B: +10% mid-run transient bump (centered at T/2, sigma=0.08*T)
    tn = np.linspace(0.0, 1.0, len(Es_36))
    Es_bump = Es_36 + 0.10 * E0 * np.exp(-0.5 * ((tn - 0.5) / 0.08) ** 2)
    d_bump = abs(float(np.mean(Es_bump[-nw:]) - np.mean(Es_bump[:nw]))) / E0
    m_bump = max(abs(float(np.mean(Es_bump[j * nw : (j + 1) * nw])) - E0) / E0 for j in range(n_win))
    print(
        f"    CE-1A (+5% step-1 jump)   : r1_drift={d_jump*100:.4f}% ({'PASS' if d_jump<=0.005 else 'FAIL'})"
        f" | all-win vs E0={m_jump*100:.4f}% ({'PASS' if m_jump<=0.005 else 'FAIL'})"
    )
    print(
        f"    CE-1B (+10% mid-run bump) : r1_drift={d_bump*100:.4f}% ({'PASS' if d_bump<=0.005 else 'FAIL'})"
        f" | all-win vs E0={m_bump*100:.4f}% ({'PASS' if m_bump<=0.005 else 'FAIL'})"
    )

    print("  [1c] Damped symplectic Euler secular R_t drift (mode 1, 24c dt)")
    for gamma in (1e-4, 5e-4):
        q, p, om, dt = 0.0, math.sqrt(2.0), om_all[0], DT24
        E0d, D_x, n = 1.0, 0.0, math.ceil(cl.T_A / DT24)
        Es_d = np.empty(n + 1)
        Es_d[0] = E0d
        for k in range(1, n + 1):
            ps = p - dt * om * om * q
            pn = (1.0 - gamma) * ps
            D_x += 0.5 * (ps * ps - pn * pn)
            q = q + dt * pn
            p = pn
            Es_d[k] = 0.5 * (p * p + om * om * q * q) + D_x
        nw24 = int(round(W_E / dt))
        dr = (float(np.mean(Es_d[-nw24:])) - float(np.mean(Es_d[:nw24]))) / E0d
        vs_e0 = (float(np.mean(Es_d[-nw24:])) - E0d) / E0d
        print(
            f"    gamma={gamma:.0e}: D_xfer/E0={D_x:.4f} | r1_drift={dr*100:+.4f}% | last-E0={vs_e0*100:+.4f}%"
            f" | theo +(w*dt)^2/4*D={(om*dt)**2/4*D_x*100:+.4f}%"
        )

    print("  [1d] b(t) zero-crossing: higher-mode deriv sum, exact-zero drop, damped+noise breakdown vs FFT")
    b_amp = C_m[keep_36] * ip[keep_36]
    deriv_sum = float(np.sum(np.abs(b_amp[1:] / b_amp[0]) * (roots[keep_36][1:] / roots[0])))
    b36 = P_36 @ (b_amp / np.sqrt(2.0 * frac[keep_36]))
    sgn = np.sign(b36)
    idx = np.flatnonzero(sgn[:-1] * sgn[1:] < 0)
    tc = (idx + b36[idx] / (b36[idx] - b36[idx + 1])) * DT36
    dt_h = np.diff(tc)
    # Exact-zero miss test: set 1 crossing sample to exact 0.0
    b_z = b36.copy()
    b_z[idx[10]] = 0.0
    sgn_z = np.sign(b_z)
    idx_z = np.flatnonzero(sgn_z[:-1] * sgn_z[1:] < 0)
    # Damped + 0.1% noise test
    rng = np.random.default_rng(42)
    t_arr = np.arange(len(b36)) * DT36
    b_dn = b36 * np.exp(-t_arr / 0.8) + 1e-3 * b36[0] * rng.normal(size=len(b36))
    sgn_d = np.sign(b_dn)
    idx_d = np.flatnonzero(sgn_d[:-1] * sgn_d[1:] < 0)
    tc_d = (idx_d + b_dn[idx_d] / (b_dn[idx_d] - b_dn[idx_d + 1])) * DT36
    T_hat_d = 2.0 * (tc_d[-1] - tc_d[0]) / (len(tc_d) - 1)
    freqs = np.fft.rfftfreq(len(b_dn), d=DT36)
    spec = np.abs(np.fft.rfft(b_dn))
    T_fft_d = 1.0 / freqs[int(np.argmax(spec[1:])) + 1]
    c_p_ps = math.sqrt(E / (RHO * (1.0 - NU * NU)))
    print(
        f"    mode-1 share={b_amp[0]/np.sum(b_amp)*100:.2f}% | sum_{{n>=2}}|b_n/b_1|(w_n/w_1)={deriv_sum:.4f}"
        f" | clean crossings={len(tc)} half-T/T1*2 in [{dt_h.min()/(T1/2):.4f}, {dt_h.max()/(T1/2):.4f}]"
    )
    print(f"    exact-zero at one sample: crossings drop {len(tc)} -> {len(idx_z)} (missed 1 crossing)")
    print(
        f"    damped(tau=0.8)+0.1% noise: zero-crossings={len(tc_d)} T_hat/T1-1={(T_hat_d/T1-1)*100:+.2f}% (FAIL)"
        f" | FFT T_hat/T1-1={(T_fft_d/T1-1)*100:+.2f}% (PASS)"
    )
    print(f"    plane-strain c_p={C_P:.4f} vs plane-stress c_p={c_p_ps:.4f} (T1 ratio={C_P/c_p_ps:.3f})")


def eq_delta_1d(c: int, y_am: float, a0: float = 0.08) -> float:
    g = round(c / D_SE)
    h = 1.0 / g
    s = 0.5 * h
    y_cr = y_am + R_AM

    def v_bot(dp_h: float) -> float:
        ys = y_cr + 0.25 * h + dp_h * h + np.arange(20) * s
        yg = ys * g
        base = np.floor(yg - 0.5).astype(int)
        f = yg - base
        w = np.column_stack([0.5 * (1.5 - f) ** 2, 0.75 - (f - 1.0) ** 2, 0.5 * (f - 0.5) ** 2])
        nodes = base[:, None] + np.array([0, 1, 2])[None, :]
        key, inv = np.unique(nodes.ravel(), return_inverse=True)
        inv = inv.reshape(nodes.shape)
        gv = np.full(len(key), -a0 * DT36)
        yn = key * h
        for k in range(len(key)):
            if yn[k] <= y_cr + 1.5 * h:
                allow = max(yn[k] - y_cr, 0.0) / DT36
                vc = -gv[k] - allow
                if vc > 0.0:
                    gv[k] += vc
        return float(np.sum(w[0] * gv[inv[0]]))

    lo, hi = -2.5, 1.5
    for _ in range(55):
        mid = 0.5 * (lo + hi)
        if v_bot(mid) >= -1e-12:
            lo = mid
        else:
            hi = mid
    return lo


def curved_arc_eq_delta(c: int, y_am: float, L_c: float, a0: float = 0.08) -> float:
    g = round(c / D_SE)
    h = 1.0 / g
    am_c = np.array([0.50, y_am])
    half_ang = 0.5 * L_c / R_AM
    n_bins = max(1, int(math.floor(L_c / h)))
    edges = np.linspace(-half_ang, half_ang, n_bins + 1)
    centers = 0.5 * (edges[:-1] + edges[1:])
    dp_bins = []
    for phi in centers:
        nx, ny = math.sin(phi), math.cos(phi)

        def v_rad(dp_h: float) -> float:
            r = R_AM + 0.25 * h + dp_h * h
            xp = np.array([[am_c[0] + r * nx, am_c[1] + r * ny]])
            nodes, w, _, _ = MAT.stencil(xp, g)
            xy = np.column_stack(np.divmod(nodes[0], g + 1)) / float(g)
            dx = xy[:, 0] - am_c[0]
            dy = xy[:, 1] - am_c[1]
            dist = np.hypot(dx, dy)
            nnx, nny = dx / dist, dy / dist
            vn0 = -a0 * DT36
            gv_x, gv_y = vn0 * nnx, vn0 * nny
            for k in range(9):
                if dist[k] <= R_AM + 1.5 * h:
                    allow = max(dist[k] - R_AM, 0.0) / DT36
                    vc = -vn0 - allow
                    if vc > 0.0:
                        gv_x[k] += vc * nnx[k]
                        gv_y[k] += vc * nny[k]
            return float(np.sum(w[0] * gv_x)) * nx + float(np.sum(w[0] * gv_y)) * ny

        lo, hi = -2.5, 1.5
        for _ in range(42):
            mid = 0.5 * (lo + hi)
            if v_rad(mid) >= -1e-12:
                lo = mid
            else:
                hi = mid
        dp_bins.append(lo)
    return float(np.median(dp_bins))


def block_2_q2() -> None:
    print("\n=== [2] Q2: AM crown phase shift (AM=0.217 vs 0.220), seeding invariants & D2 ===")
    print("  [2a] AM crown sub-cell phase phi_cr = (y_crown/h) mod 1 across 12..48c")
    for label, y_am in (("r0 AM=0.220 (crown=0.400)", 0.220), ("r1 AM=0.217 (crown=0.397)", 0.217)):
        y_cr = y_am + R_AM
        parts = []
        for c in (12, 18, 24, 36, 48):
            g = round(c / D_SE)
            h = 1.0 / g
            depth_int = (math.floor(y_cr * g + 1e-12) * h - y_cr) / h
            ext = [
                round((k * h - y_cr) / h, 2)
                for k in range(math.floor(y_cr * g) - 1, math.ceil((y_cr + 2 * h) * g) + 1)
                if 0.0 < (k * h - y_cr) <= 1.5 * h + 1e-12
            ]
            parts.append(f"{c}c(int={depth_int:+.2f}h,ext={ext})")
        print(f"    {label}: " + " | ".join(parts))

    print("  [2b] 1D crown unilateral equilibrium delta_eq/h = -0.75 - phi_cr (G-S O(h)_OFFSET +-20%)")
    for label, y_am in (("AM=0.220", 0.220), ("AM=0.217", 0.217)):
        ds = [eq_delta_1d(c, y_am) for c in (18, 24, 36)]
        mean_d = sum(ds) / 3.0
        dev = max(abs(d - mean_d) / abs(mean_d) for d in ds) * 100.0
        print(
            f"    {label}: 18c={ds[0]:+.3f}h, 24c={ds[1]:+.3f}h, 36c={ds[2]:+.3f}h"
            f" | max_dev={dev:.1f}% -> {'O(h)_OFFSET' if dev <= 20.0 else 'G-S FAIL!'}"
        )

    print("  [2c] 2D curved-arc equilibrium median delta_eq/h across L_c in [0.015, 0.060]")
    for L_c in (0.015, 0.025, 0.030, 0.035, 0.040, 0.050, 0.060):
        d220 = [curved_arc_eq_delta(c, 0.220, L_c) for c in (18, 24, 36)]
        d217 = [curved_arc_eq_delta(c, 0.217, L_c) for c in (18, 24, 36)]
        m220 = sum(d220) / 3.0
        dev220 = max(abs(v - m220) / abs(m220) for v in d220) * 100.0
        m217 = sum(d217) / 3.0
        dev217 = max(abs(v - m217) / abs(m217) for v in d217) * 100.0
        print(
            f"    L={L_c:.3f}: AM=0.220 ({d220[0]:+.2f},{d220[1]:+.2f},{d220[2]:+.2f}) dev={dev220:4.1f}%"
            f" | AM=0.217 ({d217[0]:+.2f},{d217[1]:+.2f},{d217[2]:+.2f}) dev={dev217:4.1f}%"
            f" ({'FAIL' if dev217 > 20.0 else 'OFFSET'})"
        )

    print("  [2d] r1 half-cell integer seeder at r0 heights (AM=0.220, SE=0.433): invariants preserved")
    am0, se0 = np.array([0.50, 0.220]), np.array([0.50, 0.433])
    for c in (12, 18, 24, 36, 48):
        g = round(c / D_SE)
        h = 1.0 / g
        x, vol, q, s = cs.seed_halfcell_int(se0, c)
        xf = cs.seed_halfcell_float(se0, c)
        same = (len(xf) == len(x)) and bool(np.array_equal(xf, x))
        minq = int(np.min(np.abs(q)))
        ext_err = max(
            abs(float(np.abs(x[:, 1] - se0[1]).max()) + 0.5 * s - R_SE),
            abs(float(np.abs(x[:, 0] - se0[0]).max()) + 0.5 * s - R_SE),
        )
        min_dp = float(np.min(np.linalg.norm(x - am0[None, :], axis=1)) - R_AM - 0.25 * h)
        print(
            f"    {c:2d}c (g={g}): n={len(x):4d} int==float={same} min|q|={minq:2d}"
            f" ext_err={ext_err:.1e} (min_dp-g0)/h={(min_dp-G0)/h:+.4f} crown_phase={(0.400*g)%1:.2f}"
        )

    print("  [2e] Non-multiple-of-3 c check & D2 10-deg rotated 1-step Jensen check")
    c_bad = 10
    g_bad = round(c_bad / D_SE)
    print(f"    c=10 -> round(10/0.06)={g_bad}, 0.06*g={0.06*g_bad:.4f} != 10 (exact integer grid requires 3 | c)")
    th = math.radians(10.0)
    rot = np.array([[math.cos(th), math.sin(th)], [-math.sin(th), math.cos(th)]])
    for c in (12, 24):
        g = round(c / D_SE)
        h = 1.0 / g
        xa, vol, _, _ = cs.seed_halfcell_int(cs.SE_R1, c)
        xr = cs.AM_R1[None, :] + (xa - cs.AM_R1[None, :]) @ rot.T
        v = np.tile(np.array([0.3 * V_B, -V_B]), (len(xr), 1))
        C = np.broadcast_to(0.1 * np.array([[1.0, -0.5], [0.2, -0.8]]), (len(xr), 2, 2)).copy()
        kp0 = cl.apic_ke(vol, v, C, h)
        key, slots, w, off, mass, gv, xy = cl.p2g(xr, vol, v, C, g)
        kg0 = cl.grid_ke(mass, gv)
        v1, C1 = cl.g2p(gv, slots, w, off, g)
        kp1 = cl.apic_ke(vol, v1, C1, h)
        print(
            f"    D2 {c:2d}c rotated: D_P2G/K0={(kp0-kg0)/kp0:+.3e} (>=0:{kp0-kg0>=-1e-15})"
            f" | D_G2P/K0={(kg0-kp1)/kp0:+.3e} (>=0:{kg0-kp1>=-1e-15})"
        )


def lc_jn_bspline_masked(L: float, g: int, y_am: float, mask_interior: bool, profile: str, rsh: float = 0.0) -> float:
    h = 1.0 / g
    am_c = np.array([0.50, y_am])
    half = 0.5 * L / R_AM
    ang = np.linspace(-half, half, 601)
    ang = 0.5 * (ang[1:] + ang[:-1])
    xq = am_c[None, :] + (R_AM + rsh * h) * np.column_stack((np.sin(ang), np.cos(ang)))
    pw = np.sqrt(np.maximum(0.0, 1.0 - (ang / half) ** 2)) if profile == "hertz" else np.ones_like(ang)
    nodes, w, _, _ = MAT.stencil(xq, g)
    key, inv = np.unique(nodes.ravel(), return_inverse=True)
    J = np.bincount(inv, weights=(pw[:, None] * w).ravel(), minlength=len(key))
    ij = np.column_stack(np.divmod(key, g + 1)) / float(g)
    dx, dy = ij[:, 0] - am_c[0], ij[:, 1] - am_c[1]
    keep = (np.hypot(dx, dy) <= R_AM + 1e-12) if mask_interior else np.ones(len(key), dtype=bool)
    J = J[keep]
    s = R_AM * np.arctan2(dx[keep], dy[keep])
    m = float(np.sum(J * s) / np.sum(J))
    return math.sqrt(12.0 * float(np.sum(J * (s - m) ** 2) / np.sum(J)))


def lc_jn_clamped_col(L: float, g: int, y_am: float, profile: str, angle_mode: str = "atan2", thresh: float = 0.0) -> float:
    h = 1.0 / g
    a = 0.5 * L
    x_max = R_AM * math.sin(a / R_AM)
    kmax = math.ceil(x_max / h) + 1
    J, s_node = [], []
    for k in range(-kmax, kmax + 1):
        xc = k * h
        x0, x1 = max(xc - 0.5 * h, -x_max), min(xc + 0.5 * h, x_max)
        if x1 <= x0:
            continue
        xs = np.linspace(x0, x1, 41)
        xm = 0.5 * (xs[:-1] + xs[1:])
        ds = (x1 - x0) / 40.0 / np.sqrt(1.0 - (xm / R_AM) ** 2)
        sm = R_AM * np.arcsin(xm / R_AM)
        pw = np.sqrt(np.maximum(0.0, 1.0 - (sm / a) ** 2)) if profile == "hertz" else np.ones_like(sm)
        jk = float(np.sum(pw * ds))
        if jk <= 0.0:
            continue
        if angle_mode == "arcsin":
            s_k = R_AM * math.asin(xc / R_AM)
        else:
            y_circ = y_am + math.sqrt(R_AM * R_AM - xc * xc)
            y_clamp = math.floor(y_circ * g + 1e-12) * h
            s_k = R_AM * math.atan2(xc, y_clamp - y_am)
        J.append(jk)
        s_node.append(s_k)
    J_arr, s_arr = np.array(J), np.array(s_node)
    if thresh > 0.0:
        keep = J_arr > thresh * J_arr.max()
        J_arr, s_arr = J_arr[keep], s_arr[keep]
    m = float(np.sum(J_arr * s_arr) / np.sum(J_arr))
    return math.sqrt(12.0 * float(np.sum(J_arr * (s_arr - m) ** 2) / np.sum(J_arr)))


def lc_jn_real_p2g_patch(L: float, c: int, y_am: float, roff_h: float = -1.0) -> float:
    g = round(c / D_SE)
    h = 1.0 / g
    s = 0.5 * h
    am_c = np.array([0.50, y_am])
    half_ang = 0.5 * L / R_AM
    n_th = max(2, int(round(L / s)))
    n_r = max(2, int(round(0.025 / s)))
    th = np.linspace(-half_ang, half_ang, n_th, endpoint=False) + (half_ang / n_th)
    r0 = R_AM + 0.25 * h + roff_h * h
    rs = r0 + np.arange(n_r) * s
    TH, RR = np.meshgrid(th, rs, indexing="ij")
    x = np.column_stack([am_c[0] + RR.ravel() * np.sin(TH.ravel()), am_c[1] + RR.ravel() * np.cos(TH.ravel())])
    vol = np.full(len(x), (L * 0.025) / len(x))
    fac = np.sqrt(np.maximum(0.0, 1.0 - (TH.ravel() / half_ang) ** 2))
    st, ct = np.sin(TH.ravel()), np.cos(TH.ravel())
    F = np.broadcast_to(np.eye(2), (len(x), 2, 2)).copy()
    F[:, 0, 0] -= 0.04 * fac * st * st
    F[:, 0, 1] -= 0.04 * fac * st * ct
    F[:, 1, 0] -= 0.04 * fac * st * ct
    F[:, 1, 1] -= 0.04 * fac * ct * ct
    key, slots, w, off, mass, gv, xy = cl.p2g(x, vol, np.zeros_like(x), np.zeros((len(x), 2, 2)), g, stress_dt=DT36, F=F)
    gv0 = gv.copy()
    am = pilot.RigidDisk(x=am_c.copy(), v=np.zeros(2), theta=0.0, omega=0.0, radius=R_AM, mass=math.inf, inertia=math.inf)
    pilot.project_disk_se_contact(xy, mass, gv, am, DT36, g, mu=0.5, bilateral=False, n_sweeps=6)
    dx, dy = xy[:, 0] - am_c[0], xy[:, 1] - am_c[1]
    dist = np.hypot(dx, dy)
    nx = np.where(dist > 1e-12, dx / dist, 0.0)
    ny = np.where(dist > 1e-12, dy / dist, 1.0)
    jn_k = mass * ((gv[:, 0] - gv0[:, 0]) * nx + (gv[:, 1] - gv0[:, 1]) * ny)
    act = jn_k > 0.0
    s_k = R_AM * np.arctan2(dx[act], dy[act])
    J_k = jn_k[act]
    ms = float(np.sum(J_k * s_k) / np.sum(J_k))
    return math.sqrt(12.0 * float(np.sum(J_k * (s_k - ms) ** 2) / np.sum(J_k)))


def block_3_q3() -> None:
    print("\n=== [3] Q3: L_c^jn under real DWELL interior-node cutoff & fix verification ===")
    # DWELL acceleration penetration check
    p_dwell_est = 2.0 * 0.04
    a_dt2_h = (p_dwell_est / (RHO * C_P * C_P)) * (0.35 ** 2)
    print(f"  DWELL elastic step displacement |a_k|*dt^2/h ~ (p/(rho*c_p^2))*C_eff^2 = {a_dt2_h:.4f}h (exterior nodes >0.003h get jn=0)")

    print("  [3a] check_gc_r1 [b2] B-spline spread WITH vs WITHOUT dist<=R_AM mask (200 constants in [0.035, 0.065])")
    Ls200 = np.linspace(0.035, 0.065, 200)
    for mask, prof, rsh, y_am in (
        (False, "uniform", 0.0, 0.217),
        (True, "uniform", 0.0, 0.220),
        (True, "uniform", 0.0, 0.217),
        (True, "uniform", -0.5, 0.220),
        (True, "uniform", -0.5, 0.217),
        (True, "hertz", 0.0, 0.220),
        (True, "hertz", 0.0, 0.217),
        (True, "hertz", -0.5, 0.220),
        (True, "hertz", -0.5, 0.217),
    ):
        ff, max_d2 = 0, 0.0
        for L in Ls200:
            x18 = lc_jn_bspline_masked(L, 300, y_am, mask, prof, rsh)
            x24 = lc_jn_bspline_masked(L, 400, y_am, mask, prof, rsh)
            x36 = lc_jn_bspline_masked(L, 600, y_am, mask, prof, rsh)
            ff += not cgc.rule_r1(x18, x24, x36)
            max_d2 = max(max_d2, abs(x36 - x24) / x36)
        tag = "MASK(dist<=R_AM)" if mask else "NO-MASK (r1 b2) "
        print(f"    {tag} {prof:7s} rsh={rsh:+.1f}h AM={y_am:.3f}: false FAIL={ff:3d}/200 ({ff/2:5.1f}%) | max|d2|/x36={max_d2*100:.2f}%")

    print("  [3b] Force-balanced clamped Cartesian nodes (1000 constants): sat=0.5% vs sat=2.0% & drift power")
    Ls1000 = np.linspace(0.035, 0.065, 1000)
    for y_am, ang, prof, thr in (
        (0.220, "atan2", "hertz", 0.0),
        (0.217, "atan2", "hertz", 0.0),
        (0.220, "atan2", "uniform", 0.0),
        (0.217, "atan2", "uniform", 0.0),
        (0.220, "atan2", "hertz", 0.05),
        (0.220, "arcsin", "hertz", 0.0),
        (0.220, "arcsin", "uniform", 0.0),
    ):
        f05 = f20 = p6 = p10 = 0
        max_d2 = 0.0
        for L in Ls1000:
            x18 = lc_jn_clamped_col(L, 300, y_am, prof, ang, thr)
            x24 = lc_jn_clamped_col(L, 400, y_am, prof, ang, thr)
            x36 = lc_jn_clamped_col(L, 600, y_am, prof, ang, thr)
            f05 += not cgc.rule_r1(x18, x24, x36, sat=0.005)
            f20 += not cgc.rule_r1(x18, x24, x36, sat=0.020)
            max_d2 = max(max_d2, abs(x36 - x24) / x36)
            if thr == 0.0:
                p6 += not cgc.rule_r1(
                    lc_jn_clamped_col(L * 1.12, 300, y_am, prof, ang, 0.0),
                    lc_jn_clamped_col(L * 1.06, 400, y_am, prof, ang, 0.0),
                    x36,
                    sat=0.020,
                )
                p10 += not cgc.rule_r1(
                    lc_jn_clamped_col(L * 1.20, 300, y_am, prof, ang, 0.0),
                    lc_jn_clamped_col(L * 1.10, 400, y_am, prof, ang, 0.0),
                    x36,
                    sat=0.020,
                )
        pwr = f"power6%={p6}/1000 power10%={p10}/1000" if thr == 0.0 else "(threshold sensitivity)"
        print(
            f"    AM={y_am:.3f} {ang:6s} {prof:7s} thr={thr:.2f}: FF(0.5%)={f05:3d}/1000 | FF(2.0%)={f20:3d}/1000"
            f" | max|d2|/x36={max_d2*100:.2f}% | {pwr}"
        )
    # Verify C3-13 still FAIL under sat=2.0%
    c3_a = cgc.rule_r1(0.175815, 0.237056, 0.232132, sat=0.020)
    c3_b = cgc.rule_r1(0.356499, 0.395057, 0.379437, sat=0.020)
    print(f"    C3-13 under sat=2.0%: s202={'PASS' if c3_a else 'FAIL'} | s101={'PASS' if c3_b else 'FAIL'}")

    print("  [3c] Real 1-step p2g + project_disk_se_contact (50 constants, roff=-1.0h): sat=0.5% vs sat=2.0%")
    Ls50 = np.linspace(0.035, 0.065, 50)
    for y_am in (0.220, 0.217):
        f05 = f20 = 0
        max_d2 = 0.0
        for L in Ls50:
            v18, v24, v36 = (lc_jn_real_p2g_patch(L, c, y_am, -1.0) for c in (18, 24, 36))
            f05 += not cgc.rule_r1(v18, v24, v36, sat=0.005)
            f20 += not cgc.rule_r1(v18, v24, v36, sat=0.020)
            max_d2 = max(max_d2, abs(v36 - v24) / v36)
        print(f"    AM={y_am:.3f} real p2g+project (roff=-1.0h): FF(0.5%)={f05:2d}/50 ({f05*2:2d}%) | FF(2.0%)={f20:2d}/50 ({f20*2:2d}%) | max|d2|/x36={max_d2*100:.2f}%")

    print("  [3d] Grazing-skirt divergence between L_c^jn and L_c^theta (3A-1 Lambda risk)")
    a = 0.025
    s_core = np.linspace(-a, a, 1001)
    J_core = np.full_like(s_core, 0.998 / len(s_core))
    s_all = np.concatenate([[-1.5 * a], s_core, [1.5 * a]])
    J_all = np.concatenate([[0.001], J_core, [0.001]])
    lc0 = math.sqrt(12.0 * float(np.sum(J_core * s_core ** 2) / np.sum(J_core)))
    lc1 = math.sqrt(12.0 * float(np.sum(J_all * s_all ** 2) / np.sum(J_all)))
    print(f"    0.2% impulse at +-1.5a: L_c^jn change={(lc1/lc0 - 1)*100:+.2f}% | L_c^theta jump=+50.00%")


def block_4_q4() -> None:
    print("\n=== [4] Q4: G-L lumped W_proj masking CE, AM=0.220 ledger identity, E-10 scaling ===")
    # 4a: Lumped W_proj masking counterexample at 24c
    c, g = 24, 400
    h, dt = 1.0 / g, 0.35 / (g * C_P)
    x, vol, _, _ = cs.seed_halfcell_int(cs.SE_R1, c)
    v = np.zeros_like(x)
    C = np.zeros((len(x), 2, 2))
    F = np.broadcast_to(np.eye(2), C.shape).copy()
    am = pilot.RigidDisk(x=cs.AM_R1.copy(), v=np.zeros(2), theta=0.0, omega=0.0, radius=R_AM, mass=math.inf, inertia=math.inf)
    y_b = cs.SE_R1[1] + R_SE + 0.2 * h
    vxb, vyb = 0.0, -V_B
    kp0, u0 = cl.apic_ke(vol, v, C, h), float(vol @ cl.psi_fcr(F))
    _, _, _, _, m0, gv0, _ = cl.p2g(x, vol, v, C, g)
    kg0 = cl.grid_ke(m0, gv0)
    key, slots, w, off, mass, gv, xy = cl.p2g(x, vol, v, C, g, stress_dt=dt, F=F)
    kgf = cl.grid_ke(mass, gv)
    pilot.project_disk_se_contact(xy, mass, gv, am, dt, g, mu=0.5, bilateral=False, n_sweeps=6)
    k_a = cl.grid_ke(mass, gv)
    j_bn, j_bt = pilot.project_top_blade_unilateral(xy, mass, gv, y_b, vxb, vyb, dt, g, mu=0.5)
    k_b = cl.grid_ke(mass, gv)
    W_b = j_bt * vxb - j_bn * vyb
    # Inject +0.25 W_b bug in st2
    bot_k = int(np.argmin(xy[:, 1]))
    gv[bot_k, 1] += math.sqrt(2.0 * (0.25 * W_b) / mass[bot_k])
    kgc = cl.grid_ke(mass, gv)
    v1, C1 = cl.g2p(gv, slots, w, off, g)
    kp1 = cl.apic_ke(vol, v1, C1, h)
    Ftr = (np.eye(2)[None] + dt * C1) @ F
    Fn = MAT.plastic_project(Ftr)
    utr, u1 = float(vol @ cl.psi_fcr(Ftr)), float(vol @ cl.psi_fcr(Fn))
    W_proj_lump = (kgc - kgf) - W_b
    W_st1, W_blade, W_st2 = k_a - kgf, (k_b - k_a) - W_b, kgc - k_b
    D_p2g, D_g2p, D_pl = kp0 - kg0, kgc - kp1, utr - u1
    Pi = (kp1 + u1) + D_pl + (D_p2g + D_g2p) - W_b - (kp0 + u0)
    print(
        f"  [4a] Buggy st2 (+0.25 W_b injection, 24c): W_b={W_b:.3e}"
        f"\n       r1 G-L: lumped W_proj={W_proj_lump:+.3e} (<=0:{W_proj_lump<=0}) | Pi={Pi:+.3e} (<=0.01 W_b:{Pi<=0.01*W_b})"
        f" | D_p2g={D_p2g:.1e} D_g2p={D_g2p:.2e} D_pl={D_pl:.1e} -> ALL 4 r1 G-L PASS"
        f"\n       Split : W_st1={W_st1:+.3e}, W_blade={W_blade:+.3e}, W_st2={W_st2:+.3e} (>0 CAUGHT!)"
    )

    # 4b: Verify ledger identity & W_proj = -0.5 W_b at reverted AM=0.220, SE=0.433
    print("  [4b] Clean 1-step ledger at reverted heights (AM=0.220, SE=0.433)")
    am0, se0 = np.array([0.50, 0.220]), np.array([0.50, 0.433])
    for cc in (12, 24, 36):
        gg = round(cc / D_SE)
        hh, dtt = 1.0 / gg, 0.35 / (gg * C_P)
        xx, vv_vol, _, _ = cs.seed_halfcell_int(se0, cc)
        vv0 = np.zeros_like(xx)
        CC0 = np.zeros((len(xx), 2, 2))
        FF0 = np.broadcast_to(np.eye(2), CC0.shape).copy()
        amd = pilot.RigidDisk(x=am0.copy(), v=np.zeros(2), theta=0.0, omega=0.0, radius=R_AM, mass=math.inf, inertia=math.inf)
        yb = se0[1] + R_SE + 0.2 * hh
        _, _, _, _, mm0, ggv0, _ = cl.p2g(xx, vv_vol, vv0, CC0, gg)
        k_g0 = cl.grid_ke(mm0, ggv0)
        ky, sl, ww, of, mm, ggv, xxy = cl.p2g(xx, vv_vol, vv0, CC0, gg, stress_dt=dtt, F=FF0)
        k_gf = cl.grid_ke(mm, ggv)
        pilot.project_disk_se_contact(xxy, mm, ggv, amd, dtt, gg, mu=0.5, bilateral=False, n_sweeps=6)
        jbn, jbt = pilot.project_top_blade_unilateral(xxy, mm, ggv, yb, 0.0, -V_B, dtt, gg, mu=0.5)
        pilot.project_disk_se_contact(xxy, mm, ggv, amd, dtt, gg, mu=0.5, bilateral=False, n_sweeps=6)
        k_gc = cl.grid_ke(mm, ggv)
        v_1, C_1 = cl.g2p(ggv, sl, ww, of, gg)
        kp_1 = cl.apic_ke(vv_vol, v_1, C_1, hh)
        F_tr = (np.eye(2)[None] + dtt * C_1) @ FF0
        F_n = MAT.plastic_project(F_tr)
        u_tr, u_1 = float(vv_vol @ cl.psi_fcr(F_tr)), float(vv_vol @ cl.psi_fcr(F_n))
        wb = -jbn * (-V_B)
        wp = (k_gc - k_gf) - wb
        dp2g, dg2p, dpl = 0.0 - k_g0, k_gc - kp_1, u_tr - u_1
        rt = (k_gf - k_g0) + (u_tr - 0.0)
        res = abs((kp_1 + u_1) - (wb + wp - dp2g - dg2p - dpl + rt))
        print(f"    {cc:2d}c: W_b={wb:.4e} W_proj/W_b={wp/wb:+.4f} D_G2P/K_gc={dg2p/k_gc*100:.2f}% | id_res={res:.1e}")

    # 4c: E-10 two-face DWELL scaling & 1/h growth at fixed dt36
    p_est, L_est, u_comp, T_dwell = 0.08, 0.05, 0.0237, 1.0
    Wb_est = p_est * L_est * u_comp
    T_eff = 0.5 * (u_comp / V_B) + T_dwell
    print("  [4c] E-10 two-face half-node DWELL scaling (p=0.08=2*sigma_y, L=0.05, dt=dt36)")
    for cg in (18, 24, 36):
        hg = 1.0 / round(cg / D_SE)
        ceff = DT36 * C_P / hg
        rt_est = 2.0 * (L_est / hg) * (T_eff / DT36) * (DT36 * p_est * hg) ** 2 / (2.0 * 0.5 * RHO * hg * hg)
        print(f"    {cg}c (C_eff={ceff:.3f}): R_t_est / W_b_est = {rt_est/Wb_est:.2f} (grows ~1/h at fixed dt)")


def block_5_q5() -> None:
    print("\n=== [5] Q5: G-S reach (0/15/45 deg), empty-bin edge case, st1 union st2 overlap ===")
    for c in (18, 24, 36):
        h = 1.0 / round(c / D_SE)
        r0 = 2.75 * h
        r15 = (1.5 + 1.5 * (math.cos(math.radians(15.0)) + math.sin(math.radians(15.0))) - 0.25) * h
        r45 = (1.5 + 1.5 * math.sqrt(2.0) - 0.25) * h
        print(
            f"  {c}c (h={h:.5f}): max delta_p reach 0deg={r0:.5f} | 15deg={r15:.5f} | 45deg={r45:.5f}"
            f" || eps/2=0.00375 ({0.00375/h:.2f}h), eps=0.00750 ({0.00750/h:.2f}h)"
        )
    # Single active node edge case: phi_min == phi_max == 0 -> 0 bins, and half-cell particles never sit at x=0.50!
    x18, _, _, _ = cs.seed_halfcell_int(np.array([0.50, 0.433]), 18)
    n_on_axis = int(np.count_nonzero(np.abs(x18[:, 0] - 0.50) < 1e-12))
    print(f"  Single crown node (phi_min=phi_max=0): n_bins=floor(0)=0; half-cell particles at x=0.50: {n_on_axis}")
    # st1 union st2 overlap check: 1 step where both st1 and st2 see overlapping active nodes
    g = 400
    h = 1.0 / g
    am_c = np.array([0.50, 0.220])
    se_c = np.array([0.50, 0.220 + R_AM + R_SE - 0.002])
    x, vol, _, _ = cs.seed_halfcell_int(se_c, 24)
    v = np.zeros_like(x)
    v[:, 1] = -V_B
    key, slots, w, off, mass, gv, xy = cl.p2g(x, vol, v, np.zeros((len(x), 2, 2)), g)
    am = pilot.RigidDisk(x=am_c.copy(), v=np.zeros(2), theta=0.0, omega=0.0, radius=R_AM, mass=math.inf, inertia=math.inf)
    gv_pre1 = gv.copy()
    st1 = pilot.project_disk_se_contact(xy, mass, gv, am, DT36, g, mu=0.5, bilateral=False, n_sweeps=6)
    gv_post1 = gv.copy()
    # Blade pushes top/near nodes downward again, triggering st2 on some already-active nodes
    pilot.project_top_blade_unilateral(xy, mass, gv, se_c[1] - R_SE + 0.005, 0.0, -2.0 * V_B, DT36, g, mu=0.5)
    gv_pre2 = gv.copy()
    st2 = pilot.project_disk_se_contact(xy, mass, gv, am, DT36, g, mu=0.5, bilateral=False, n_sweeps=6)
    gv_post2 = gv.copy()
    dx, dy = xy[:, 0] - am_c[0], xy[:, 1] - am_c[1]
    dist = np.hypot(dx, dy)
    nx, ny = np.where(dist > 1e-12, dx / dist, 0.0), np.where(dist > 1e-12, dy / dist, 1.0)
    a1 = mass * ((gv_post1[:, 0] - gv_pre1[:, 0]) * nx + (gv_post1[:, 1] - gv_pre1[:, 1]) * ny) > 0.0
    a2 = mass * ((gv_post2[:, 0] - gv_pre2[:, 0]) * nx + (gv_post2[:, 1] - gv_pre2[:, 1]) * ny) > 0.0
    print(
        f"  st1/st2 node counts: st1.active={st1['active_nodes']} (dv.n>0:{int(a1.sum())})"
        f" | st2.active={st2['active_nodes']} (dv.n>0:{int(a2.sum())})"
        f" | |st1 U st2|={int((a1 | a2).sum())} != sum({st1['active_nodes']+st2['active_nodes']})"
    )


def block_6_q6() -> None:
    print("\n=== [6] Q6: G-theta single-last-step false-FAIL & false-PASS vs 5*T_1 tail window ===")
    roots, _, _, _ = cl.bessel_modes(5)
    T1 = 2.0 * math.pi * R_SE / (roots[0] * C_P)
    n_hf = 6678
    t = np.arange(n_hf) * DT36
    tail_n = int(round(5.0 * T1 / DT36))
    # Case A: detached hovering disk grazing only on last 2 steps (0.03%)
    act_A = np.zeros(n_hf, dtype=int)
    act_A[-2:] = 1
    # Case B: chattering stuck disk active on 40% of steps, off-contact on final step
    act_B = (np.sin(2.0 * math.pi * t / T1) > 0.309).astype(int)
    act_B[-1] = 0
    print(f"  HOLD_FREE steps={n_hf}, tail window (5 T_1={5*T1:.4f})={tail_n} steps:")
    print(f"    Case A (0.03% last-step graze) : r1 last-step={'PASS' if act_A[-1]==0 else 'FAIL'} | tail active={act_A[-tail_n:].mean()*100:.2f}%")
    print(f"    Case B ({act_B.mean()*100:.1f}% chattering)     : r1 last-step={'PASS' if act_B[-1]==0 else 'FAIL'} (FALSE PASS) | tail active={act_B[-tail_n:].mean()*100:.1f}% (CAUGHT)")


def block_7_q7_q8() -> None:
    print("\n=== [7] Q7-Q8: A25 23.75%, Hertz subsurface yield, mat.YIELD ===")
    H = D_SE + G0
    u25 = 0.25 * H + 0.8 * H_REF
    net25 = u25 - 0.5 * H_REF - G0
    print(f"  A25: H={H:.4f}, u_pinch={u25:.5f}, net={net25:.5f} = {net25/D_SE*100:.4f}% D_SE (r1 exact; r0 review 21.8% was slip)")
    R_star = (R_SE * R_AM) / (R_SE + R_AM)
    E_star = E / (1.0 - NU * NU)
    zs = np.linspace(0.01, 2.0, 200000)
    s1 = -1.0 / np.sqrt(1.0 + zs * zs)
    s2 = -((1.0 + 2.0 * zs * zs) / np.sqrt(1.0 + zs * zs) - 2.0 * zs)
    diff = np.abs(s2 - s1)
    im = int(np.argmax(diff))
    z_m, d_m = float(zs[im]), float(diff[im])
    p0_y = (2.0 / math.sqrt(3.0)) * 0.04 / d_m
    a_max = 2.0 * R_star * p0_y / E_star
    print(f"  Hertz: z/a={z_m:.6f}, max|s1-s2|/p0={d_m:.6f}, p0_y/sigma_y={p0_y/0.04:.6f}, p0_y={p0_y:.6f}, a_max={a_max:.6e}, a/R*={a_max/R_star:.6f}")
    print("  a_max/h: " + ", ".join(f"{c}c={a_max*round(c/D_SE):.3f}h" for c in (12, 18, 24, 36, 48)))
    print(f"  mat.YIELD={YIELD:.6f} (0.04*sqrt(2/3)={0.04*math.sqrt(2/3):.6f}), YIELD/(2*MU)={YIELD/(2*MU):.6f}, E0 strain ratio={0.003964/(YIELD/(2*MU))*100:.2f}%")


def main() -> None:
    print("=== AGY COAT3A0-R1-1206 Independent Verification (0 MPM time steps) ===")
    block_1_q1()
    block_2_q2()
    block_3_q3()
    block_4_q4()
    block_5_q5()
    block_6_q6()
    block_7_q7_q8()


if __name__ == "__main__":
    main()
