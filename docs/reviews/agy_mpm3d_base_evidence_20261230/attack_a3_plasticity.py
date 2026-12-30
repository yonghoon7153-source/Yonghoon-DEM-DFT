"""Attack A3: Live Taichi 1.7.3 & constitutive tests of Engine v2 plasticity return mapping (F - I, 3rd-order g, float32).

Tests all three requested known-answer problems:
  A3-1: Laterally confined uniaxial compression (oedometer) in REAL Engine up to large compressive strain (eps_zz = -0.05 .. -0.50)
        Compare Engine Cauchy & Kirchhoff stresses, von Mises stress, and det(F) against exact Hencky elastoplastic analytical solution!
  A3-2: Large simple shear (gamma up to 5.0) using Engine's EXACT float32 return-mapping equations (H = F-I, 3rd-order g, U @ diag(g) @ U^T Fp):
        Compare yield-surface drift (tau_eq vs sigma_y), volume drift det(I+H)-1, plastic work, and Taylor step-size error vs float64 exact!
  A3-3: Thick-walled elastoplastic spherical shell under internal/external pressure (exact analytical Hill 1950 / Lame solution, b/a=2):
        Integrate radial equilibrium + Engine's EXACT compiled Taichi float32 return-mapping kernel across 64 radial shells!
        Compare radial stress, hoop stress, collapse pressure p_c = 2*sigma_y*ln(b/a), yield surface accuracy (Cauchy vs Kirchhoff), and det(F)!
"""
import math
import os
import sys
from pathlib import Path

os.environ["TI_SKIP_VERSION_CHECK"] = "ON"

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))

import numpy as np  # noqa: E402
import taichi as ti  # noqa: E402

import suyoung_3d_engine_v2 as eng  # noqa: E402

eng.start(arch="cpu", threads=1)


# Exact replica of Engine._p2g lines 809-837 as a standalone Taichi kernel to test arbitrary deformation paths (simple shear & spherical shell)
@ti.kernel
def engine_return_step(
    H_f: ti.template(),
    C_f: ti.template(),
    dt: ti.f32,
    mu_p: ti.f32,
    la_p: ti.f32,
    sy: ti.f32,
    tau_out: ti.template(),
    eps_out: ti.template(),
    wp_out: ti.template(),
):
    one = ti.Matrix.identity(ti.f32, 3)
    for p in H_f:
        H = H_f[p]
        H += dt * C_f[p] + (dt * C_f[p]) @ H
        Fp = one + H
        U, sig, V = ti.svd(Fp)
        eps = ti.Vector([
            ti.log(ti.min(ti.max(sig[0, 0], 1e-3), 1e3)),
            ti.log(ti.min(ti.max(sig[1, 1], 1e-3), 1e3)),
            ti.log(ti.min(ti.max(sig[2, 2], 1e-3), 1e3)),
        ])
        tr = (eps[0] + eps[1] + eps[2]) / 3.0
        dev = eps - ti.Vector([tr, tr, tr])
        dev_norm = ti.sqrt(dev[0] ** 2 + dev[1] ** 2 + dev[2] ** 2 + 1e-16)
        y_strain = sy / (ti.sqrt(6.0) * mu_p)
        if dev_norm > y_strain:
            ch = dev * (y_strain / dev_norm - 1.0)
            g = ch * (1.0 + 0.5 * ch * (1.0 + ch / 3.0))
            H += U @ ti.Matrix([[g[0], 0.0, 0.0], [0.0, g[1], 0.0], [0.0, 0.0, g[2]]]) @ (U.transpose() @ Fp)
            eps += ch
            wp_out[p] += ti.cast(mu_p * (dev_norm - y_strain) * (dev_norm + y_strain), ti.f64)
        H_f[p] = H
        tr_sum = eps[0] + eps[1] + eps[2]
        tau = U @ ti.Matrix([
            [2.0 * mu_p * eps[0] + la_p * tr_sum, 0.0, 0.0],
            [0.0, 2.0 * mu_p * eps[1] + la_p * tr_sum, 0.0],
            [0.0, 0.0, 2.0 * mu_p * eps[2] + la_p * tr_sum],
        ]) @ U.transpose()
        tau_out[p] = tau
        eps_out[p] = eps


def vm_stress(s: np.ndarray) -> float:
    dev = s - (np.trace(s) / 3.0) * np.eye(3)
    return math.sqrt(1.5 * float(np.sum(dev * dev)))


def test_oedometer_real_engine():
    print("=== A3-1: Laterally confined uniaxial compression (oedometer) in REAL Engine ===")
    # Homogeneous SE block filling periodic x-y box (1 x 1 x 1 um), compressed to 5%, 15%, 30%, 50% strain!
    mat = eng.material_se(e_gpa=22.06, nu=0.36, sigma_y_gpa=0.426)
    mu = mat.e_gpa / (2.0 * (1.0 + mat.nu))
    lam = mat.e_gpa * mat.nu / ((1.0 + mat.nu) * (1.0 - 2.0 * mat.nu))
    K = lam + 2.0 * mu / 3.0
    sy = mat.sigma_y_gpa

    bodies = [eng.Box(lo_um=(0.0, 0.0, 0.0), hi_um=(1.0, 1.0, 1.0), material=0)]
    bed = eng.bed_from_bodies(bodies, materials=(mat,), friction=np.array([[0.0]]), box_um=(1.0, 1.0, 1.2), cells_per_um=6, lid_um=1.0)
    e = eng.Engine(bed, contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap", transfer="double", damping=0.05)
    c_p, _ = eng.wave_speeds(mat)
    v_lid = 0.005 * c_p

    # Exact Hencky elastoplastic oedometer:
    # F = diag(1, 1, J), eps_vol = ln(J) < 0. Yield when |eps_zz_dev| * sqrt(3/2) > y_strain, i.e. 2*mu*|ln J| > sy -> |ln J| > sy/(2*mu)
    # After yield: Kirchhoff stress has p_K = -K*ln(J), tau_zz = K*ln(J) - (2/3)*sy, tau_xx = K*ln(J) + (1/3)*sy
    #   Kirchhoff von Mises: tau_eq = sy (exact!)
    #   Cauchy stress sigma = tau / J -> Cauchy von Mises: sigma_eq = sy / J !!
    print(f"Material SE: E={mat.e_gpa} GPa, nu={mat.nu}, mu={mu:.4f}, K={K:.4f}, sigma_y={sy} GPa (yield onset at |ln J|={sy/(2*mu):.5f})")
    print(f"{'eng_eps':>8s} {'J_eng':>7s} {'J_F':>7s} {'p_lid':>8s} {'p_in':>8s} {'sig(J_F)':>9s} {'err_in%':>8s} {'tau_eq':>8s} {'sig_eq':>8s} {'sig_eq/sy':>9s}")
    targets = [0.01, 0.05, 0.15, 0.30, 0.50]
    for tgt in targets:
        h_tgt = 1.0 - tgt
        z_tgt = bed.z_floor + h_tgt / bed.lx_um
        while e.z_lid > z_tgt:
            n_st = max(1, min(40, int(math.ceil((e.z_lid - z_tgt) / (v_lid * e.dt)))))
            e.run(n_st, -v_lid, move=lambda z, v: max(z_tgt, z + v * e.dt))
        # Settle cleanly at fixed height
        e.frame()
        e.run(250, 0.0)
        fr = e.frame()
        rd = e.readings()
        # Read actual F = I + H at interior points (middle half of height)
        x_um = e._um(e.x.to_numpy())
        H = e.F.to_numpy()
        mid = (x_um[:, 2] > 0.25 * h_tgt) & (x_um[:, 2] < 0.75 * h_tgt)
        Fm = H[mid] + np.eye(3)
        Js = np.linalg.det(Fm)
        J_mean = float(Js.mean())
        # Recompute Kirchhoff & Cauchy stress from F in float64
        tau_eqs, sig_eqs, sig_zzs = [], [], []
        for Fp in Fm:
            U, s, _ = np.linalg.svd(Fp)
            eps = np.log(s)
            tr = eps.sum()
            tau = U @ np.diag(2 * mu * eps + lam * tr) @ U.T
            J = float(np.prod(s))
            sig = tau / J
            tau_eqs.append(vm_stress(tau))
            sig_eqs.append(vm_stress(sig))
            sig_zzs.append(-sig[2, 2])
        # Exact Hencky analytical evaluated at actual interior J_mean
        lnJ = math.log(J_mean)
        if abs(lnJ) <= sy / (2.0 * mu):
            tau_zz_ex = (lam + 2.0 * mu) * lnJ
        else:
            tau_zz_ex = K * lnJ - (2.0 / 3.0) * sy
        sig_zz_ex = -tau_zz_ex / J_mean
        p_lid = fr["p_lid_gpa"]
        sig_zz_mean = float(np.mean(sig_zzs))
        err_in = (sig_zz_mean - sig_zz_ex) / sig_zz_ex * 100.0
        print(
            f"{tgt:8.2f} {h_tgt:7.4f} {J_mean:7.4f} {p_lid:8.4f} {sig_zz_mean:8.4f} {sig_zz_ex:9.4f} {err_in:+8.3f} "
            f"{np.mean(tau_eqs):8.5f} {np.mean(sig_eqs):8.5f} {np.mean(sig_eqs)/sy:9.5f}"
        )


def test_large_simple_shear():
    print("\n=== A3-2: Large simple shear (gamma up to 5.0) — Engine float32 H=F-I & 3rd-order g ===")
    mat = eng.material_se(e_gpa=22.06, nu=0.36, sigma_y_gpa=0.426)
    mu = mat.e_gpa / (2.0 * (1.0 + mat.nu))
    lam = mat.e_gpa * mat.nu / ((1.0 + mat.nu) * (1.0 - 2.0 * mat.nu))
    sy = mat.sigma_y_gpa
    tau_y = sy / math.sqrt(3.0)
    # Test across different per-step shear increments dgamma:
    #   1e-4 (typical slow MPM), 1e-3 (fast shear), 1e-2 (very large step), 5e-2 (extreme shock step)
    print(f"Exact simple shear plateau: tau_xz = sigma_y/sqrt(3) = {tau_y:.6f} GPa, tau_eq = {sy:.6f} GPa, det(F_e) = 1.000000")
    print(f"{'dgamma':>8s} {'gamma':>6s} {'steps':>7s} {'tau_eq':>9s} {'err_sy%':>9s} {'tau_xz':>9s} {'det(Fe)-1':>11s} {'wp_err%':>9s}")
    for dgamma in (1e-4, 1e-3, 1e-2, 5e-2):
        H_f = ti.Matrix.field(3, 3, ti.f32, shape=(1,))
        C_f = ti.Matrix.field(3, 3, ti.f32, shape=(1,))
        tau_f = ti.Matrix.field(3, 3, ti.f32, shape=(1,))
        eps_f = ti.Vector.field(3, ti.f32, shape=(1,))
        wp_f = ti.field(ti.f64, shape=(1,))
        H_f.fill(0.0)
        wp_f.fill(0.0)
        C_np = np.zeros((1, 3, 3), dtype=np.float32)
        C_np[0, 0, 2] = 1.0  # du_x / dz = 1 -> simple shear in x-z
        C_f.from_numpy(C_np)

        checkpoints = [0.5, 1.0, 2.0, 5.0]
        cur_step = 0
        for g_tgt in checkpoints:
            tgt_steps = int(round(g_tgt / dgamma))
            while cur_step < tgt_steps:
                engine_return_step(H_f, C_f, float(dgamma), float(mu), float(lam), float(sy), tau_f, eps_f, wp_f)
                cur_step += 1
            H = H_f.to_numpy()[0].astype(np.float64)
            F = np.eye(3) + H
            detF = float(np.linalg.det(F))
            tau = tau_f.to_numpy()[0].astype(np.float64)
            teq = vm_stress(tau)
            # Recompute stress from ACTUAL stored F = I+H (to catch any drift between H and eps!)
            U, s, _ = np.linalg.svd(F)
            ep = np.log(s)
            tr = ep.sum()
            tau_from_F = U @ np.diag(2 * mu * ep + lam * tr) @ U.T
            teq_F = vm_stress(tau_from_F)
            # Exact total plastic work = tau_y * (gamma - gamma_y) where gamma_y = tau_y / mu
            gamma_y = tau_y / mu
            wp_exact = tau_y * max(0.0, g_tgt - gamma_y)
            wp_got = float(wp_f[0])
            wp_err = (wp_got - wp_exact) / wp_exact * 100.0
            print(
                f"{dgamma:8.4f} {g_tgt:6.1f} {cur_step:7d} {teq_F:9.6f} {(teq_F/sy - 1)*100:+9.4f} "
                f"{tau_from_F[0,2]:9.6f} {detF - 1.0:+11.3e} {wp_err:+9.4f}"
            )


def test_thick_walled_spherical_shell():
    print("\n=== A3-3: Thick-walled elastoplastic spherical shell (b/a = 2, Hill 1950 analytical) ===")
    # Radial spherical symmetry: b/a = 2.0 (a = 0.5, b = 1.0).
    # Apply radial expansion u_a at inner radius a (equiv. internal pressure p_i = int_a^b 2*(sig_theta - sig_r)/r dr)
    # Using exact spherical kinematics:
    #   Under nearly incompressible / elastic-plastic radial displacement field, solve quasi-static radial equilibrium
    #   using 128 radial shells where EVERY shell's stress & plastic state is updated by Engine's EXACT compiled Taichi
    #   float32 return-mapping kernel (`engine_return_step`)!
    mat = eng.material_se(e_gpa=22.06, nu=0.36, sigma_y_gpa=0.426)
    mu = mat.e_gpa / (2.0 * (1.0 + mat.nu))
    lam = mat.e_gpa * mat.nu / ((1.0 + mat.nu) * (1.0 - 2.0 * mat.nu))
    K = lam + 2.0 * mu / 3.0
    sy = mat.sigma_y_gpa

    a0, b0 = 0.5, 1.0
    N = 32
    p_y_ex = (2.0 / 3.0) * sy * (1.0 - (a0 / b0) ** 3)
    p_c_ex = 2.0 * sy * math.log(b0 / a0)

    r0_node = np.linspace(a0, b0, N + 1)
    dr0 = np.diff(r0_node)

    H_f = ti.Matrix.field(3, 3, ti.f32, shape=(N,))
    C_f = ti.Matrix.field(3, 3, ti.f32, shape=(N,))
    tau_f = ti.Matrix.field(3, 3, ti.f32, shape=(N,))
    eps_f = ti.Vector.field(3, ti.f32, shape=(N,))
    wp_f = ti.field(ti.f64, shape=(N,))
    H_f.fill(0.0)
    wp_f.fill(0.0)

    r_node = r0_node.copy()
    v_node = np.zeros(N + 1, dtype=np.float64)
    c_p, _ = eng.wave_speeds(mat)
    dt = 0.25 * float(dr0.min()) / c_p
    V0_el = (4.0 / 3.0) * math.pi * (r0_node[1:] ** 3 - r0_node[:-1] ** 3)
    M_node = np.zeros(N + 1, dtype=np.float64)
    M_node[:-1] += 0.5 * mat.rho * V0_el
    M_node[1:] += 0.5 * mat.rho * V0_el

    print(f"Analytical Hill (1950): p_yield={p_y_ex:.5f} GPa, p_collapse=2*sy*ln(2)={p_c_ex:.5f} GPa (N={N}, settled equilibrium)")
    print(
        f"{'ua/a0%':>7s} {'yld/N':>7s} {'c/a':>6s} {'p_int':>8s} {'p_r0':>8s} {'p_Hill':>8s} {'p_coll':>8s} "
        f"{'err%':>7s} {'tau_err%':>8s} {'sig/sy':>7s} {'J_Fe':>7s}"
    )

    def advance_shell(n_sub: int, v_inner: float, damp: float):
        nonlocal r_node, v_node
        sig_r = sig_t = tau_np = None
        for _ in range(n_sub):
            v_node[0] = v_inner
            r_el = 0.5 * (r_node[:-1] + r_node[1:])
            dr_el = r_node[1:] - r_node[:-1]
            v_el = 0.5 * (v_node[:-1] + v_node[1:])
            C_np = np.zeros((N, 3, 3), dtype=np.float32)
            C_np[:, 0, 0] = (v_node[1:] - v_node[:-1]) / dr_el
            C_np[:, 1, 1] = v_el / r_el
            C_np[:, 2, 2] = v_el / r_el
            C_f.from_numpy(C_np)
            engine_return_step(H_f, C_f, float(dt), float(mu), float(lam), float(sy), tau_f, eps_f, wp_f)
            tau_np = tau_f.to_numpy().astype(np.float64)
            V_cur = (4.0 / 3.0) * math.pi * (r_node[1:] ** 3 - r_node[:-1] ** 3)
            J_cur = V_cur / V0_el
            sig_r = tau_np[:, 0, 0] / J_cur
            sig_t = tau_np[:, 1, 1] / J_cur
            ri, rj = r_node[:-1], r_node[1:]
            dP_dvi = -V_cur * sig_r / dr_el + (4.0 * math.pi / 3.0) * sig_t * dr_el * (2.0 * ri + rj)
            dP_dvj = +V_cur * sig_r / dr_el + (4.0 * math.pi / 3.0) * sig_t * dr_el * (ri + 2.0 * rj)
            f_net = np.zeros(N + 1, dtype=np.float64)
            f_net[:-1] -= dP_dvi
            f_net[1:] -= dP_dvj
            v_node[1:] = (v_node[1:] + dt * f_net[1:] / M_node[1:]) / (1.0 + damp)
            v_node[0] = v_inner
            r_node += dt * v_node
        return sig_r, sig_t, tau_np

    prev_pct = 0.0
    for tgt_pct in (0.3, 0.8, 1.5, 3.0, 5.0):
        du = (tgt_pct - prev_pct) / 100.0 * a0
        n_ramp = 400
        v_in = du / (n_ramp * dt)
        advance_shell(n_ramp, v_in, damp=0.005)
        sig_r, sig_t, tau_np = advance_shell(3000, 0.0, damp=0.008)
        prev_pct = tgt_pct

        r_el = 0.5 * (r_node[:-1] + r_node[1:])
        dr_el = r_node[1:] - r_node[:-1]
        p_eq = float(np.sum(2.0 * (sig_t - sig_r) * dr_el / r_el))
        p_inner = float(-sig_r[0])
        a_cur, b_cur = float(r_node[0]), float(r_node[-1])
        p_c_cur = 2.0 * sy * math.log(b_cur / a_cur)
        H_np = H_f.to_numpy().astype(np.float64)
        J_F = np.linalg.det(H_np + np.eye(3))
        tau_eq = np.abs(tau_np[:, 1, 1] - tau_np[:, 0, 0])
        sig_eq = np.abs(sig_t - sig_r)
        yielded = wp_f.to_numpy() > 0.0
        n_yld = int(yielded.sum())
        max_tau_err = float(np.max(np.abs(tau_eq[yielded] / sy - 1.0)) * 100.0) if n_yld else 0.0
        mean_sig_ratio = float(np.mean(sig_eq[yielded] / sy)) if n_yld else 0.0
        mean_JF = float(np.mean(J_F[yielded])) if n_yld else 1.0
        c_est = float(r_node[n_yld]) if n_yld else a_cur
        if n_yld == 0:
            r3 = (a0 / b0) ** 3
            p_hill = (a_cur - a0) / a0 * mat.e_gpa * (1.0 - r3) / ((1.0 - 2.0 * mat.nu) * r3 + 0.5 * (1.0 + mat.nu))
        else:
            p_hill = (2.0 / 3.0) * sy * (1.0 - (c_est / b_cur) ** 3 + 3.0 * math.log(c_est / a_cur))
        err_hill_pct = (p_eq - p_hill) / p_hill * 100.0
        print(
            f"{(a_cur - a0) / a0 * 100.0:7.2f} {n_yld:3d}/{N:<3d} {c_est / a_cur:6.3f} {p_eq:8.5f} {p_inner:8.5f} {p_hill:8.5f} {p_c_cur:8.5f} "
            f"{err_hill_pct:+7.2f} {max_tau_err:8.4f} {mean_sig_ratio:7.4f} {mean_JF:7.4f}"
        )


if __name__ == "__main__":
    test_oedometer_real_engine()
    test_large_simple_shear()
    test_thick_walled_spherical_shell()
