#!/usr/bin/env python3
"""Stage 3A-0 r2 evidence (r2-c) - G-E0 windows and period read-out, G-L per-subprojection, G-theta tail.

Read-only.  No file writes, no subprocess, no network.  0 MPM time steps (closed-form Bessel modes +
modal symplectic-Euler surrogate, single P2G / projection / G2P operators, synthetic signals, arithmetic).
The agy counterexamples are re-run with the agy evidence module imported unchanged.

Blocks
  [c1] G-E0 (da) (C3R1-P201): r1 = first vs last window only | r2 = max over the 16 non-overlapping
       windows of W_E = 10 T_1 (+ the end window, agy [1a] form) of |<E + D_xfer>_j - E(0)| <= 0.5 % E(0).
       Clean surrogate 7/7 and the counterexamples CE-1A (+5 % on step 1) / CE-1B (+10 % mid-run).
  [c2] G-E0 (ra) (C3R1-P203): r1 = b(t) sign crossings | r2 = FFT main peak of b(t) (DC excluded);
       crossings kept as an auxiliary count with exact zeros carrying the previous sign.
       Clean 7/7, exact zero, damped + 0.1 % noise (agy), and power: plane-stress wave speed.
  [c3] G-L (na) (C3R1-P202): lumped W_proj vs W_st1 / W_blade / W_st2 - agy [4a] injected st2 bug at
       r1 and r2 geometry, and an active state where all three projections act (agy [5] state).
  [c4] clean one-step ledger at the r2 geometry (AM 0.220, SE 0.433), 12 / 18 / 24 / 36c: identity,
       W_blade = -1/2 W_b (E-3, T11), D_G2P/K_gc (E-11).
  [c5] E-10 two-face DWELL arithmetic (C3R1-P303, agy [4c]).
  [c6] G-theta (C3R1-P204): tail window = last ceil(5 T_1 / dt_HOLD_FREE) steps of HOLD_FREE; agy [6]
       Case A / Case B plus a clean separated case; tail step counts per run type.
"""
from __future__ import annotations

import hashlib
import math
import pathlib
import sys

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "docs/reviews/agy_coating_stage3a0_r1_recheck_evidence_20261206"))

import verify_coat3a0_r1 as agy  # noqa: E402  (agy counterexample module, unchanged)

cs, cl, pilot, MAT = agy.cs, agy.cl, agy.pilot, agy.MAT
E, NU, RHO = agy.E, agy.NU, agy.RHO
C_P, V_B, R_SE, R_AM, D_SE = agy.C_P, agy.V_B, agy.R_SE, agy.R_AM, agy.D_SE
DT36, DT24 = agy.DT36, agy.DT24
DRAFT = REPO / "docs/reviews/coating_stage3a0_prereg_draft_20261206.md"
AM_R2 = np.array([0.50, 0.220])
SE_R2 = np.array([0.50, 0.433])
TOL = 0.005


def windows(Es, nw):
    n_win = len(Es) // nw
    return [float(np.mean(Es[j * nw:(j + 1) * nw])) for j in range(n_win)] + [float(np.mean(Es[-nw:]))], n_win


def r1_drift(Es, nw, E0):
    return abs(float(np.mean(Es[-nw:]) - np.mean(Es[:nw]))) / E0


def r2_allwin(Es, nw, E0):
    w, _ = windows(Es, nw)
    return max(abs(v - E0) for v in w) / E0


def t_crossings_r1(b, dt):
    sgn = np.sign(b)
    idx = np.flatnonzero(sgn[:-1] * sgn[1:] < 0)
    tc = (idx + b[idx] / (b[idx] - b[idx + 1])) * dt
    return (2.0 * (tc[-1] - tc[0]) / (len(tc) - 1) if len(tc) > 1 else math.nan), len(tc)


def crossings_aux_r2(b):
    """auxiliary count: exact zeros carry the previous non-zero sign."""
    sgn = np.sign(b).astype(float)
    for k in range(1, len(sgn)):
        if sgn[k] == 0.0:
            sgn[k] = sgn[k - 1]
    return int(np.count_nonzero(sgn[:-1] * sgn[1:] < 0))


def t_fft_r2(b, dt):
    spec = np.abs(np.fft.rfft(b))
    freqs = np.fft.rfftfreq(len(b), d=dt)
    k = int(np.argmax(spec[1:])) + 1
    return 1.0 / freqs[k], freqs[1]


def main() -> None:
    print("=== (r2-c) G-E0 windows / FFT period, G-L per subprojection, G-theta tail window (0 MPM steps) ===")
    print(f"draft sha256 = {hashlib.sha256(DRAFT.read_bytes()).hexdigest()}  ({DRAFT.relative_to(REPO)})")
    roots, C_m, frac, ip = cl.bessel_modes(25)
    om_all = roots * C_P / R_SE
    T1 = 2.0 * math.pi / om_all[0]
    W_E = 10.0 * T1
    print(f"T_1 = {T1:.6f} · W_E = 10 T_1 = {W_E:.5f} · E0 length T = {cl.T_A:.6f} = {cl.T_A / W_E:.2f} W_E")

    print("\n[c1] G-E0 (da): r1 first-vs-last window | r2 max over all windows (16 non-overlapping + end window)")
    rows = [(f"E0 {c}c dt36", c, DT36) for c in (12, 18, 24, 36)] + [
        ("E0t 24c dt", 24, DT24), ("E0t 24c dt/2", 24, DT24 / 2.0), ("E0t 24c dt/4", 24, DT24 / 4.0)]
    keep_36 = P_36 = Es_36 = None
    store = {}
    for name, c, dt in rows:
        h = 1.0 / round(c / D_SE)
        keep = roots <= math.pi * R_SE / h
        om, fr = om_all[keep], frac[keep]
        n = math.ceil(cl.T_A / dt)
        Es, P = cl.symplectic_modal(om, np.sqrt(2.0 * fr), dt, n)
        nw = int(round(W_E / dt))
        _, n_win = windows(Es, nw)
        d1 = r1_drift(Es, nw, Es[0])
        d2 = r2_allwin(Es, nw, Es[0])
        theo = float(np.sum(fr * (om * dt / 2.0) ** 2 / (1.0 - (om * dt / 2.0) ** 2)) / np.sum(fr))
        store[name] = (keep, P, dt, c)
        if name == "E0 36c dt36":
            keep_36, P_36, Es_36 = keep, P, Es
        print(f"  {name:13s}: windows {n_win}+1 of {nw} steps | r1 drift {d1 * 100:.4f}% ({'PASS' if d1 <= TOL else 'FAIL'})"
              f" | r2 max|<E>_j-E0|/E0 {d2 * 100:.4f}% ({'PASS' if d2 <= TOL else 'FAIL'}) | theory (w dt/2)^2 mean {theo * 100:.4f}%")
    E0 = Es_36[0]
    nw = int(round(W_E / DT36))
    Es_jump = Es_36.copy()
    Es_jump[1:] += 0.05 * E0
    tn = np.linspace(0.0, 1.0, len(Es_36))
    Es_bump = Es_36 + 0.10 * E0 * np.exp(-0.5 * ((tn - 0.5) / 0.08) ** 2)
    for name, Es in (("CE-1A +5% from step 1", Es_jump), ("CE-1B +10% mid-run bump", Es_bump)):
        d1 = r1_drift(Es, nw, E0)
        d2 = r2_allwin(Es, nw, E0)
        print(f"  {name:24s}: r1 {d1 * 100:.4f}% ({'PASS = false PASS' if d1 <= TOL else 'FAIL'}) | r2 {d2 * 100:.4f}% ({'PASS' if d2 <= TOL else 'FAIL = caught'})")

    print("\n[c2] G-E0 (ra): r1 sign-crossing period | r2 FFT main peak (aux: crossings with exact zeros carried)")
    for name, (keep, P, dt, c) in store.items():
        h = 1.0 / round(c / D_SE)
        b_amp = C_m[keep] * ip[keep]
        b = P @ (b_amp / np.sqrt(2.0 * frac[keep]))
        t_r1, n_c = t_crossings_r1(b, dt)
        t_r2, df = t_fft_r2(b, dt)
        tol = h / R_SE
        print(f"  {name:13s}: r1 T/T1-1={t_r1 / T1 - 1:+.2e} ({n_c} crossings) | r2 FFT T/T1-1={t_r2 / T1 - 1:+.2e}"
              f" (bin df/f1={df * T1 * 100:.2f}%) tol h/R_SE={tol:.3f} -> {'PASS' if abs(t_r2 / T1 - 1) <= tol else 'FAIL'}")
    b_amp = C_m[keep_36] * ip[keep_36]
    b36 = P_36 @ (b_amp / np.sqrt(2.0 * frac[keep_36]))
    sgn = np.sign(b36)
    idx = np.flatnonzero(sgn[:-1] * sgn[1:] < 0)
    b_z = b36.copy()
    b_z[idx[10]] = 0.0
    tz1, nz1 = t_crossings_r1(b_z, DT36)
    tz2, _ = t_fft_r2(b_z, DT36)
    print(f"  exact zero at one sample (36c): r1 crossings {len(idx)} -> {nz1} (T/T1-1 {tz1 / T1 - 1:+.2e})"
          f" | r2 aux crossings {crossings_aux_r2(b_z)} | r2 FFT T/T1-1 {tz2 / T1 - 1:+.2e}")
    rng = np.random.default_rng(42)
    t_arr = np.arange(len(b36)) * DT36
    b_dn = b36 * np.exp(-t_arr / 0.8) + 1e-3 * b36[0] * rng.normal(size=len(b36))
    td1, nd1 = t_crossings_r1(b_dn, DT36)
    td2, _ = t_fft_r2(b_dn, DT36)
    tol36 = (1.0 / 600) / R_SE
    print(f"  damped tau=0.8 + 0.1% noise (agy, 36c): r1 {nd1} crossings T/T1-1 {td1 / T1 - 1:+.2%} ({'PASS' if abs(td1 / T1 - 1) <= tol36 else 'FAIL = false FAIL'})"
          f" | r2 FFT T/T1-1 {td2 / T1 - 1:+.2%} ({'PASS' if abs(td2 / T1 - 1) <= tol36 else 'FAIL'})")
    c_p_ps = math.sqrt(E / (RHO * (1.0 - NU * NU)))
    om_ps = om_all[keep_36] * (c_p_ps / C_P)
    _, P_ps = cl.symplectic_modal(om_ps, np.sqrt(2.0 * frac[keep_36]), DT36, math.ceil(cl.T_A / DT36))
    b_ps = P_ps @ (b_amp / np.sqrt(2.0 * frac[keep_36]))
    tps, _ = t_fft_r2(b_ps, DT36)
    print(f"  power: plane-stress wave speed (c_p {c_p_ps:.4f} vs {C_P:.4f}) 36c: r2 FFT T/T1-1 {tps / T1 - 1:+.2%}"
          f" ({'PASS = missed' if abs(tps / T1 - 1) <= tol36 else 'FAIL = caught'})")

    print("\n[c3] G-L (na): lumped W_proj vs per-subprojection W_st1 / W_blade / W_st2 (sum of positive parts <= 1e-9 max W_b)")

    def one_step(se, am_c, c, blade_dy, vyb, inject):
        g = round(c / D_SE)
        h, dt = 1.0 / g, 0.35 / (g * C_P)
        x, vol, _, _ = cs.seed_halfcell_int(se, c)
        v = np.zeros_like(x)
        if blade_dy is None:                       # agy [5] active state: disc moving down, blade inside
            v[:, 1] = -V_B
        C = np.zeros((len(x), 2, 2))
        F = np.broadcast_to(np.eye(2), C.shape).copy()
        am = pilot.RigidDisk(x=am_c.copy(), v=np.zeros(2), theta=0.0, omega=0.0, radius=R_AM, mass=math.inf, inertia=math.inf)
        key, slots, w, off, mass, gv, xy = cl.p2g(x, vol, v, C, g, stress_dt=dt, F=F)
        kgf = cl.grid_ke(mass, gv)
        pilot.project_disk_se_contact(xy, mass, gv, am, dt, g, mu=0.5, bilateral=False, n_sweeps=6)
        k_a = cl.grid_ke(mass, gv)
        y_b = (se[1] + R_SE + blade_dy * h) if blade_dy is not None else (se[1] - R_SE + 0.005)
        j_bn, j_bt = pilot.project_top_blade_unilateral(xy, mass, gv, y_b, 0.0, vyb, dt, g, mu=0.5)
        k_b = cl.grid_ke(mass, gv)
        W_b = j_bt * 0.0 - j_bn * vyb
        pilot.project_disk_se_contact(xy, mass, gv, am, dt, g, mu=0.5, bilateral=False, n_sweeps=6)
        if inject:                                   # agy [4a] form: +0.25 W_b into the lowest node after st2
            k = int(np.argmin(xy[:, 1]))
            gv[k, 1] += math.sqrt(2.0 * (0.25 * W_b) / mass[k])
        kgc = cl.grid_ke(mass, gv)
        W_st1, W_blade, W_st2 = k_a - kgf, (k_b - k_a) - W_b, kgc - k_b
        return W_b, (kgc - kgf) - W_b, W_st1, W_blade, W_st2

    for label, se, am_c, c, bdy, vyb in (
        ("agy [4a] r1 geometry 24c first blade step", cs.SE_R1, cs.AM_R1, 24, 0.2, -V_B),
        ("same at the r2 geometry 24c", SE_R2, AM_R2, 24, 0.2, -V_B),
        ("active state (agy [5]) 24c: AM + blade + AM all act", np.array([0.50, 0.220 + R_AM + R_SE - 0.002]), AM_R2, 24, None, -2.0 * V_B),
    ):
        for inject in (False, True):
            W_b, lump, a1, ab, a2 = one_step(se, am_c, c, bdy, vyb, inject)
            r1_ok = max(lump, 0.0) <= 1e-9 * W_b
            r2_ok = (max(a1, 0.0) + max(ab, 0.0) + max(a2, 0.0)) <= 1e-9 * W_b
            tag = "injected st2 +0.25 W_b" if inject else "clean code            "
            print(f"  {label:52s} {tag}: W_b={W_b:.3e} | lumped W_proj/W_b={lump / W_b:+.4f} r1 {'PASS' if r1_ok else 'FAIL'}"
                  f" | W_st1/W_b={a1 / W_b:+.4f} W_blade/W_b={ab / W_b:+.4f} W_st2/W_b={a2 / W_b:+.4f} r2 {'PASS' if r2_ok else 'FAIL'}")

    print("\n[c4] clean one-step ledger at the r2 geometry (blade 0.2h above the disc top, v = 0): identity, E-3, E-11")
    for c in (12, 18, 24, 36):
        g = round(c / D_SE)
        h, dt = 1.0 / g, 0.35 / (g * C_P)
        x, vol, _, _ = cs.seed_halfcell_int(SE_R2, c)
        v0 = np.zeros_like(x)
        C0 = np.zeros((len(x), 2, 2))
        F0 = np.broadcast_to(np.eye(2), C0.shape).copy()
        am = pilot.RigidDisk(x=AM_R2.copy(), v=np.zeros(2), theta=0.0, omega=0.0, radius=R_AM, mass=math.inf, inertia=math.inf)
        _, _, _, _, m0, gv0, _ = cl.p2g(x, vol, v0, C0, g)
        kg0 = cl.grid_ke(m0, gv0)
        key, sl, w, off, mass, gv, xy = cl.p2g(x, vol, v0, C0, g, stress_dt=dt, F=F0)
        kgf = cl.grid_ke(mass, gv)
        pilot.project_disk_se_contact(xy, mass, gv, am, dt, g, mu=0.5, bilateral=False, n_sweeps=6)
        k_a = cl.grid_ke(mass, gv)
        jbn, jbt = pilot.project_top_blade_unilateral(xy, mass, gv, SE_R2[1] + R_SE + 0.2 * h, 0.0, -V_B, dt, g, mu=0.5)
        k_b = cl.grid_ke(mass, gv)
        pilot.project_disk_se_contact(xy, mass, gv, am, dt, g, mu=0.5, bilateral=False, n_sweeps=6)
        kgc = cl.grid_ke(mass, gv)
        v1, C1 = cl.g2p(gv, sl, w, off, g)
        kp1 = cl.apic_ke(vol, v1, C1, h)
        Ftr = (np.eye(2)[None] + dt * C1) @ F0
        Fn = MAT.plastic_project(Ftr)
        utr, u1 = float(vol @ cl.psi_fcr(Ftr)), float(vol @ cl.psi_fcr(Fn))
        W_b = -jbn * (-V_B)
        W_proj = (kgc - kgf) - W_b
        D_p2g, D_g2p, D_pl = 0.0 - kg0, kgc - kp1, utr - u1
        R_t = (kgf - kg0) + utr
        res = abs((kp1 + u1) - (W_b + W_proj - D_p2g - D_g2p - D_pl + R_t))
        print(f"  {c:2d}c: W_b={W_b:.4e} W_st1={k_a - kgf:+.1e} W_blade/W_b={((k_b - k_a) - W_b) / W_b:+.4f} W_st2={kgc - k_b:+.1e}"
              f" | D_G2P/K_gc={D_g2p / kgc * 100:.2f}% | identity residual {res:.1e}")

    print("\n[c5] E-10 two-face half-node DWELL arithmetic (agy [4c]: p = 0.08 = 2 sigma_y, L = 0.05, T_dwell 1.0, dt = dt36)")
    p_est, L_est, u_comp, T_dwell = 0.08, 0.05, 0.0237, 1.0
    Wb_est = p_est * L_est * u_comp
    T_eff = 0.5 * (u_comp / V_B) + T_dwell
    for cg in (18, 24, 36):
        hg = 1.0 / round(cg / D_SE)
        rt = 2.0 * (L_est / hg) * (T_eff / DT36) * (DT36 * p_est * hg) ** 2 / (2.0 * 0.5 * RHO * hg * hg)
        print(f"  {cg}c: R_t_est / W_b_est = {rt / Wb_est:.2f}  (C_eff = {DT36 * C_P / hg:.3f} · grows ~1/h at fixed dt)")

    print("\n[c6] G-theta tail window = last ceil(5 T_1 / dt_HOLD_FREE) steps of HOLD_FREE (5 T_1 = %.5f)" % (5 * T1))
    for name, dt in (("A / A25 18-36c (dt_CFL(36c))", DT36), ("At 24c dt", DT24), ("At 24c dt/2", DT24 / 2), ("At 24c dt/4", DT24 / 4)):
        n_hf = math.ceil(2.0 / dt)
        dt_hf = 2.0 / n_hf
        n_tail = math.ceil(5 * T1 / dt_hf)
        print(f"  {name:30s}: HOLD_FREE {n_hf} steps -> tail {n_tail} steps ({n_tail / n_hf * 100:.1f}% of HOLD_FREE)")
    n_hf = math.ceil(2.0 / DT36)
    dt_hf = 2.0 / n_hf
    n_tail = math.ceil(5 * T1 / dt_hf)
    t = np.arange(n_hf) * dt_hf
    act_A = np.zeros(n_hf, dtype=int)
    act_A[-2:] = 1
    act_B = (np.sin(2.0 * math.pi * t / T1) > 0.309).astype(int)
    act_B[-1] = 0
    act_C = np.zeros(n_hf, dtype=int)
    act_C[:40] = 1                                # separates in the first 40 steps, never returns

    def recontact(a):
        first_free = int(np.argmax(a == 0)) if np.any(a == 0) else len(a)
        return int(a[first_free:].sum())

    for name, a in (("Case A: graze on the last 2 steps", act_A), ("Case B: 40% chattering, free on the last step", act_B),
                    ("Case C: separates early, never returns", act_C)):
        r1 = "PASS" if a[-1] == 0 else "FAIL"
        frac_tail = float(a[-n_tail:].mean())
        r2 = "PASS" if frac_tail == 0.0 else "FAIL"
        print(f"  {name:46s}: r1 last step {r1} | r2 tail active_step_frac_tail={frac_tail * 100:.2f}% -> {r2}"
              f" | recontact_steps_in_hold_free={recontact(a)} | active steps in HOLD_FREE={int(a.sum())}")


if __name__ == "__main__":
    main()
