#!/usr/bin/env python3
"""Stage 3A-0 r1 evidence (c) - energy ledger with the APIC affine term.

Read-only.  0 MPM time steps (only single P2G / projection / G2P operator evaluations,
closed-form Bessel modes and few-DOF discrete maps).  No file writes.

[c1] E0 one transfer (P2G -> G2P, dt = 0) with the r1 seeding: D_P2G, D_G2P >= 0 (Jensen),
     case A affine_0 = 0 vs case B affine_0 = (v_b/R_SE) I.
[c2] continuous-time Bessel breathing: turning-point overshoot of E = E_kin + E_el with the
     affine term excluded (r0) vs included (r1).
[c3] discrete symplectic-Euler modal surrogate (same time stepping as the code: force at x_n,
     new velocity, then x_{n+1} = x_n + dt v_{n+1}): r0 G-E0 (max |E - E0| <= 0.5 %) vs r1 G-E0
     (window drift <= 0.5 %, W_E = 10 T_1) and the period read from b(t) zero crossings.
[c4] contact one step (agy verify [4] form) with the r1 seeding and geometry: full per-step
     ledger, identity residual, J_b sign.
[c5] 1D chain toy (symplectic Euler + the code's unilateral wall / blade projections, no
     transfer, no plasticity): r0 G-L residual r vs r1 created-energy Pi through PINCH + DWELL.
"""
from __future__ import annotations

import math
import pathlib
import sys

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(HERE))

import coating_mpm_impact_pilot as pilot  # noqa: E402
import suyoung_u6_first_dev as u6  # noqa: E402
from check_seed_r1 import seed_halfcell_int, AM_R1, SE_R1  # noqa: E402

MAT = u6.load_material()
E, NU, RHO = float(MAT.E), float(MAT.NU), float(MAT.RHO)
MU, LAM, YIELD = float(MAT.MU), float(MAT.LAM), float(MAT.YIELD)
C_P = math.sqrt((LAM + 2 * MU) / RHO)
C_S = math.sqrt(MU / RHO)
V_B = 0.03 * C_S
R_SE, R_AM, D_SE, H_REF, G0 = 0.03, 0.18, 0.06, 0.005, 0.6 / 200.0
_H = D_SE + G0
_U_P = 0.40 * _H + 0.8 * H_REF
T_A = _U_P / V_B + 1.0 + (0.15 * _H - 0.5 * H_REF + _U_P) / V_B + 2.0   # arm A four-phase total = E0 length


def j0_j1(x):
    n_q = 512
    t = np.linspace(0.0, math.pi, n_q, endpoint=False) + 0.5 * math.pi / n_q
    xs = np.outer(np.atleast_1d(np.asarray(x, dtype=float)), np.sin(t))
    return np.mean(np.cos(xs), axis=1), np.mean(np.cos(t[None, :] - xs), axis=1)


def bessel_modes(n_modes=25):
    alpha = 2.0 * MU / (LAM + 2.0 * MU)
    f = lambda v: float(v * j0_j1(v)[0][0] - alpha * j0_j1(v)[1][0])
    xs = np.linspace(0.1, 80.0, 4000)
    vals = np.array([f(v) for v in xs])
    roots = []
    for i in range(len(xs) - 1):
        if vals[i] * vals[i + 1] < 0.0:
            a, b, fa = float(xs[i]), float(xs[i + 1]), float(vals[i])
            for _ in range(60):
                m = 0.5 * (a + b)
                fm = f(m)
                if fa * fm <= 0.0:
                    b = m
                else:
                    a, fa = m, fm
            roots.append(0.5 * (a + b))
            if len(roots) == n_modes:
                break
    roots = np.array(roots)
    rho = (np.arange(2000) + 0.5) / 2000.0
    drho = 1.0 / 2000.0
    C, frac, ip_all = [], [], []
    for xn in roots:
        phi = j0_j1(xn * rho)[1]
        ip = float(np.sum(rho * rho * phi) * drho)
        n2 = float(np.sum(rho * phi * phi) * drho)
        C.append(ip / n2)
        frac.append((ip / n2) ** 2 * n2 / 0.25)
        ip_all.append(ip)
    return roots, np.array(C), np.array(frac), np.array(ip_all)


def psi_fcr(F):
    s = np.linalg.svd(F, compute_uv=False)
    J = np.prod(s, axis=1)
    return MU * np.sum((s - 1.0) ** 2, axis=1) + 0.5 * LAM * (J - 1.0) ** 2


def apic_ke(vol, v, C, h):
    return 0.5 * float(vol @ (np.einsum("pi,pi->p", v, v) + 0.25 * h * h * np.einsum("pij,pij->p", C, C)))


def p2g(x, vol, v, C, g, stress_dt=None, F=None):
    """Same operation order as the pinned steppers (impact_pilot L344-L355 · stage2c L1955-L1975)."""
    nodes, w, _grad, off = MAT.stencil(x, g)
    key, slots = np.unique(nodes.ravel(), return_inverse=True)
    slots = slots.reshape(w.shape)
    wm = vol[:, None] * w
    if stress_dt is None:
        transfer = vol[:, None, None] * C
    else:
        transfer = vol[:, None, None] * (C - stress_dt * 4.0 * g * g * MAT.stress(F))
    mom_p = wm[:, :, None] * v[:, None, :] + w[:, :, None] * np.einsum("pij,pqj->pqi", transfer, off)
    flat = slots.ravel()
    mass = np.bincount(flat, weights=wm.ravel(), minlength=len(key))
    mom = np.column_stack([np.bincount(flat, weights=mom_p[:, :, d].ravel(), minlength=len(key)) for d in range(2)])
    gv = np.divide(mom, mass[:, None], out=np.zeros_like(mom), where=mass[:, None] > 0.0)
    nn = (g + 1) ** 2
    xy = np.column_stack(np.divmod(key % nn, g + 1)) / float(g)
    return key, slots, w, off, mass, gv, xy


def g2p(gv, slots, w, off, g):
    vel = gv[slots]
    v1 = np.einsum("pq,pqi->pi", w, vel)
    C1 = 4.0 * g * g * np.einsum("pq,pqi,pqj->pij", w, vel, off)
    return v1, C1


def grid_ke(mass, gv):
    return 0.5 * float(mass @ np.einsum("ki,ki->k", gv, gv))


def block_c1_c2(modes):
    roots, C, frac, _ = modes
    om = roots * C_P / R_SE
    ts = np.linspace(0.0, T_A, 50000)
    eel = np.sum(frac[:, None] * np.sin(om[:, None] * ts[None, :]) ** 2, axis=0)
    max_eel = float(eel.max())
    print("[c1] E0 one transfer with the r1 seeding (centre (0.5, 0.5); D = dissipation >= 0 by Jensen)")
    print("[c2] continuous-time turning-point overshoot of E_kin + E_el (max E_el/K_tot = %.6f)" % max_eel)
    for c in (12, 18, 24, 36):
        g = round(c / D_SE)
        h = 1.0 / g
        ctr = np.array([0.5, 0.5])
        x, vol, _, _ = seed_halfcell_int(ctr, c)
        v0 = (V_B / R_SE) * (x - ctr[None, :])
        C_ex = np.broadcast_to((V_B / R_SE) * np.eye(2), (len(x), 2, 2)).copy()
        e_tr = 0.5 * float(vol @ np.einsum("pi,pi->p", v0, v0))
        e_af = apic_ke(vol, np.zeros_like(v0), C_ex, h)
        out = {}
        for tag, C0 in (("A", np.zeros_like(C_ex)), ("B", C_ex)):
            kp0 = apic_ke(vol, v0, C0, h)
            key, slots, w, off, mass, gv, xy = p2g(x, vol, v0, C0, g)
            kg0 = grid_ke(mass, gv)
            v1, C1 = g2p(gv, slots, w, off, g)
            kp1 = apic_ke(vol, v1, C1, h)
            et1 = 0.5 * float(vol @ np.einsum("pi,pi->p", v1, v1))
            out[tag] = (kp0, kg0, kp1, et1)
        kA = out["A"]
        kB = out["B"]
        print(f"  {c:2d}c n={len(x):4d} E_aff/E_tr={e_af / e_tr * 100:.4f}% | A(C0=0): D_P2G/K0={(kA[0] - kA[1]) / kA[0]:+.3e}"
              f" D_G2P/K0={(kA[1] - kA[2]) / kA[0]:+.3e} dE_tr={(kA[3] - e_tr) / e_tr * 100:+.4f}% |"
              f" B(C0=exact): D_P2G/K0={(kB[0] - kB[1]) / kB[0]:+.2e} D_G2P/K0={(kB[1] - kB[2]) / kB[0]:+.2e}"
              f" | overshoot r0 (affine out) {max_eel * e_af / e_tr * 100:+.4f}% / r1 (affine in) +0 (exact in continuous time)")


def symplectic_modal(om, p0, dt, nsteps):
    """per-mode symplectic Euler, q0 = 0: p_{k+1} = p_k - dt w^2 q_k ; q_{k+1} = q_k + dt p_{k+1}."""
    q = np.zeros_like(p0)
    p = p0.copy()
    E = np.empty(nsteps + 1)
    P = np.empty((nsteps + 1, len(p0)))
    E[0] = float(np.sum(0.5 * p * p + 0.5 * om * om * q * q))
    P[0] = p
    w2 = om * om
    for k in range(1, nsteps + 1):
        p = p - dt * w2 * q
        q = q + dt * p
        E[k] = float(np.sum(0.5 * p * p + 0.5 * w2 * q * q))
        P[k] = p
    return E, P


def block_c3(modes):
    """Modes kept = radial wavelength >= 2h, i.e. x_n <= pi R_SE / h (grid-representable)."""
    roots, C, frac, ip = modes
    om_all = roots * C_P / R_SE
    T1 = 2.0 * math.pi / om_all[0]
    T_TOT = T_A
    W_E = 10.0 * T1
    dt36 = 0.35 / (600 * C_P)
    dt24 = 0.35 / (400 * C_P)
    print("\n[c3] discrete symplectic-Euler modal surrogate (Bessel modes with x_n <= pi R_SE/h, zero transfer dissipation)")
    print(f"  T_1 = 2 pi R_SE/(x_1 c_p) = {T1:.6f}  (x_1 = {roots[0]:.6f}); W_E = 10 T_1 = {W_E:.5f}; T = {T_TOT:.6f}")
    rows = [(f"E0 {c}c, dt_CFL(36c)", c, dt36) for c in (12, 18, 24, 36)]
    rows += [("E0t 24c dt", 24, dt24), ("E0t 24c dt/2", 24, dt24 / 2), ("E0t 24c dt/4", 24, dt24 / 4)]
    for name, c, dt in rows:
        h = 1.0 / round(c / D_SE)
        keep = roots <= math.pi * R_SE / h
        om, fr, Cn, ipn = om_all[keep], frac[keep], C[keep], ip[keep]
        n = math.ceil(T_TOT / dt)
        p0 = np.sqrt(2.0 * fr)
        Es, P = symplectic_modal(om, p0, dt, n)
        E0 = Es[0]
        dev = float(np.max(np.abs(Es - E0)) / E0)
        nw = int(round(W_E / dt))
        drift = abs(float(np.mean(Es[-nw:]) - np.mean(Es[:nw]))) / E0
        env = float(np.sum(fr * om * dt / 2.0) / np.sum(fr))
        b = P @ (Cn * ipn / np.sqrt(2.0 * fr))
        sgn = np.sign(b)
        idx = np.flatnonzero(sgn[:-1] * sgn[1:] < 0)
        tc = (idx + b[idx] / (b[idx] - b[idx + 1])) * dt
        T_hat = 2.0 * (tc[-1] - tc[0]) / (len(tc) - 1)
        print(f"  {name:22s} dt={dt:.6e} steps={n:6d} modes={int(keep.sum()):2d} (KE left out {(1 - fr.sum()) * 100:.4f}%)"
              f" | w1 dt/2={om[0] * dt / 2 * 100:.3f}% env={env * 100:.3f}%"
              f" | r0 max|E-E0|/E0={dev * 100:.3f}% ({'PASS' if dev <= 0.005 else 'FAIL'} at 0.5%)"
              f" | r1 window drift={drift * 100:.1e}% ({'PASS' if drift <= 0.005 else 'FAIL'})"
              f" | b crossings={len(tc)} T_hat/T_1-1={T_hat / T1 - 1:+.1e}")


def block_c4():
    print("\n[c4] contact one step (agy [4] form) with the r1 seeding and geometry: per-step ledger")
    for c in (12, 24, 36):
        g = round(c / D_SE)
        h = 1.0 / g
        dt = 0.35 / (g * C_P)
        x, vol, _, _ = seed_halfcell_int(SE_R1, c)
        v = np.zeros_like(x)
        C = np.zeros((len(x), 2, 2))
        F = np.broadcast_to(np.eye(2), C.shape).copy()
        am = pilot.RigidDisk(x=AM_R1.copy(), v=np.zeros(2), theta=0.0, omega=0.0, radius=R_AM,
                             mass=math.inf, inertia=math.inf)
        y_b = SE_R1[1] + R_SE + 0.2 * h
        vxb, vyb = 0.0, -V_B
        kp0 = apic_ke(vol, v, C, h)
        u0 = float(vol @ psi_fcr(F))
        # observation-only P2G without stress, then the state P2G (same order as the code)
        _, _, _, _, mass0, gv0, _ = p2g(x, vol, v, C, g)
        kg0 = grid_ke(mass0, gv0)
        key, slots, w, off, mass, gv, xy = p2g(x, vol, v, C, g, stress_dt=dt, F=F)
        kgf = grid_ke(mass, gv)
        st1 = pilot.project_disk_se_contact(xy, mass, gv, am, dt, g, mu=0.5, bilateral=False, n_sweeps=6)
        k_a = grid_ke(mass, gv)
        j_bn, j_bt = pilot.project_top_blade_unilateral(xy, mass, gv, y_b, vxb, vyb, dt, g, mu=0.5)
        k_b = grid_ke(mass, gv)
        st2 = pilot.project_disk_se_contact(xy, mass, gv, am, dt, g, mu=0.5, bilateral=False, n_sweeps=6)
        kgc = grid_ke(mass, gv)
        v1, C1 = g2p(gv, slots, w, off, g)
        kp1 = apic_ke(vol, v1, C1, h)
        Ftr = (np.eye(2)[None] + dt * C1) @ F
        Fn = MAT.plastic_project(Ftr)
        utr = float(vol @ psi_fcr(Ftr))
        u1 = float(vol @ psi_fcr(Fn))
        W_b = j_bt * vxb + (-j_bn) * vyb                # J_b = (j_bt, -j_bn)
        W_b_wrong = j_bt * vxb + (+j_bn) * vyb
        W_proj = (kgc - kgf) - W_b
        W_proj_wrong = (kgc - kgf) - W_b_wrong
        D_p2g, D_g2p, D_pl = kp0 - kg0, kgc - kp1, utr - u1
        W_el, dU = kgf - kg0, utr - u0
        R_t = W_el + dU
        lhs = (kp1 + u1) - (kp0 + u0)
        rhs = W_b + W_proj - D_p2g - D_g2p - D_pl + R_t
        print(f"  {c:2d}c: W_b={W_b:.4e} W_proj={W_proj:.4e} (<=0 {W_proj <= 0}) | wrong sign W_proj={W_proj_wrong:+.4e}"
              f" | AM st1/st2 dK={k_a - kgf:.1e}/{kgc - k_b:.1e} | D_P2G={D_p2g:.1e} D_G2P={D_g2p:.4e}"
              f" (D_G2P/K_gc={D_g2p / kgc * 100:.2f}%) D_pl={D_pl:.1e} R_t={R_t:.3e} | identity residual {abs(lhs - rhs):.1e}")


def block_c5():
    """1D chain: N springs over D_SE, end masses half.  Wall at y = 0 (unilateral, allow = gap/dt),
    blade from above (unilateral, allow = gap/dt, blade position updated before the projection),
    order = force -> wall -> blade -> wall -> positions (the code's st1 / blade / st2 order)."""
    print("\n[c5] 1D chain toy: symplectic Euler + the code's unilateral projections (no transfer, no plasticity)")
    M_P = LAM + 2.0 * MU                               # P-wave modulus -> chain wave speed = c_p
    for cells in (12, 24):
        h = D_SE / cells
        n = cells + 1
        m = np.full(n, RHO * h)
        m[0] = m[-1] = 0.5 * RHO * h
        k = M_P / h
        dt = 0.35 * h / C_P
        y = G0 + h * np.arange(n)                     # bottom node g0 above the wall
        v = np.zeros(n)
        y_b = y[-1] + 0.5 * H_REF
        u_pinch = 0.5 * H_REF + G0 + 0.01 * D_SE      # close both gaps, then 1 % strain
        n_p, n_d = math.ceil(u_pinch / V_B / dt), math.ceil(1.0 / dt)
        dtp = (u_pinch / V_B) / n_p
        E0 = 0.0
        Wb = Dc = Rt = 0.0
        max_wb = 0.0
        r0_max = 0.0
        pi_max, pi_min = -math.inf, math.inf
        id_max = 0.0
        K = lambda vv: 0.5 * float(np.sum(m * vv * vv))
        U = lambda yy: 0.5 * k * float(np.sum((np.diff(yy) - h) ** 2))
        for phase, nst, dts, vyb in (("PINCH", n_p, dtp, -V_B), ("DWELL", n_d, dt, 0.0)):
            for _ in range(nst):
                e_old = K(v) + U(y)
                ext = np.diff(y) - h
                f = np.zeros(n)
                f[:-1] += k * ext
                f[1:] -= k * ext
                vstar = v + dts * f / m
                w_el = K(vstar) - K(v)
                vv = vstar.copy()
                y_b += vyb * dts
                # wall (st1)
                allow = max(y[0], 0.0) / dts
                vc = -vv[0] - allow
                if vc > 0.0:
                    vv[0] += vc
                # blade
                allow = max(y_b - y[-1], 0.0) / dts
                vc = (vv[-1] - vyb) - allow
                jbn = 0.0
                if vc > 0.0:
                    jbn = m[-1] * vc
                    vv[-1] -= vc
                # wall (st2)
                allow = max(y[0], 0.0) / dts
                vc = -vv[0] - allow
                if vc > 0.0:
                    vv[0] += vc
                wb = -jbn * vyb
                w_proj = (K(vv) - K(vstar)) - wb
                y_new = y + dts * vv
                du = U(y_new) - U(y)
                rt = w_el + du
                y, v = y_new, vv
                Wb += wb
                Dc += -w_proj
                Rt += rt
                max_wb = max(max_wb, Wb)
                e_new = K(v) + U(y)
                id_max = max(id_max, abs((e_new - e_old) - (wb + w_proj + rt)))
                r0 = e_new + Dc - Wb - E0                 # r0 G-L residual (= sum R_t here)
                pi = e_new - Wb - E0                      # r1 created energy (= sum (R_t + W_proj))
                r0_max = max(r0_max, abs(r0))
                pi_max = max(pi_max, pi)
                pi_min = min(pi_min, pi)
        print(f"  {cells}c-like chain: steps PINCH {n_p} + DWELL {n_d} | max W_b={max_wb:.3e} | sum R_t={Rt:.3e} D_c={Dc:.3e}"
              f" | r0 max|r|/maxW_b={r0_max / max_wb:.2f} ({'PASS' if r0_max <= 0.01 * max_wb else 'FAIL'} at 1%)"
              f" | r1 Pi/maxW_b in [{pi_min / max_wb:+.4f}, {pi_max / max_wb:+.2e}] ({'PASS' if pi_max <= 0.01 * max_wb else 'FAIL'})"
              f" | identity max residual {id_max:.1e}")


def main() -> None:
    print("=== (c) energy ledger r1 (0 MPM steps) ===")
    print(f"E={E} NU={NU} RHO={RHO} c_p={C_P:.6f} c_s={C_S:.6f} v_b={V_B:.7f} YIELD/(2MU)={YIELD / (2 * MU):.6f}")
    modes = bessel_modes()
    block_c1_c2(modes)
    block_c3(modes)
    block_c4()
    block_c5()


if __name__ == "__main__":
    main()
