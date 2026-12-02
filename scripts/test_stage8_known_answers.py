#!/usr/bin/env python3
"""
Stage 8 Known-Answer Verification Suite (T0-T6) — Repo-Committed Quality Gate.
Verifies all analytical benchmarks & adversarial counterexamples from Claude reviews:
  - T0 (P1-S8-0): jkr_contact_radius_lammps with dR = delta * Reff recovers exact zero-load a0.
  - T1 (P1-S8-1): Exact JKR pull-off work coefficients c_fl = 0.4413, c_fg = 0.6367, ratio = 0.6931.
  - T2 (P1-S8-3): Straight pore channel -> transport_tortuosity_tau2 = eps / (D_eff/D0) = 1.00000.
  - T3 (P2-S8-6): Z-blocked slab -> D_eff_x = 0.0 (no fake z-wrapping in transverse diffusion).
  - T4 (P2-S8-6): Single spherical pore (D = 500 nm) -> inscribed_max_diameter_nm matches D within grid tolerance.
  - T5 (P1-S8-4): Analytical 3-sphere series resistor chain -> exact Kirchhoff network conductance (rel_err < 1e-12).
  - T6 (N-P1-2):  Floating 1x1x2 voxel island + straight channel (f = 0.0625) AND floating 2-node pair in network
                  -> exact analytical answer with zero singularity/NaN corruption.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carbon_peel_stage1_run as s1
import carbon_peel_stage2_run as s2
import carbon_peel_stage8_postproc_A1_A3 as a3


def test_T0_jkr_contact_radius() -> dict:
    R_eff = 0.05  # um
    E_star_kPa = 2.0e6  # 2 GPa in units micro (kPa = pg/(um*us^2))
    W_Jm2 = 0.332
    gamma_micro = W_Jm2 * 1000.0  # LAMMPS granular jkr gamma = W/2? Check: s1 uses gamma = W/2 * 1e3
    # Wait: in s1.jkr_contact_radius_lammps, LAMMPS uses gamma_lmp = W/2 in micro units (1 J/m^2 = 1000 pg/us^2)
    # Verify with ptbl from s2 directly!
    ptbl = s2.build_pair_table_custom(W_cc=W_Jm2, W_agc=0.493, E_cb_gpa=5.0, E_cnf_gpa=20.0)
    _, _, _, gamma, Emix = ptbl[(2, 2)]  # CB-CB
    # Analytical zero-load contact radius: a0 = (9 * pi * W * R*^2 / (2 * E*))^(1/3)
    # In units micro: W_micro = 2 * gamma (since gamma = W/2 * 1000)
    W_micro = 2.0 * gamma
    a0_theory = (9.0 * math.pi * W_micro * (R_eff ** 2) / (2.0 * Emix)) ** (1.0 / 3.0)
    # At zero load (F = 0), delta0 = a0^2 / (3 * R*)
    delta0 = (a0_theory ** 2) / (3.0 * R_eff)
    a_fixed = a3.s1.jkr_contact_radius_lammps(R_eff, Emix, gamma, delta0 * R_eff)
    rel_err = abs(a_fixed - a0_theory) / a0_theory
    assert rel_err < 1e-12, f"T0 FAIL: a_fixed={a_fixed}, a0_theory={a0_theory}, rel_err={rel_err}"
    return {"id": "T0", "status": "PASS", "a0_nm": round(a0_theory * 1e3, 4), "a_fixed_nm": round(a_fixed * 1e3, 4), "rel_err": rel_err}


def test_T1_jkr_pulloff_work() -> dict:
    R_eff = 0.05
    E_star_kPa = 2.0e6
    W = 0.332
    R_m = R_eff * 1e-6
    E_Pa = E_star_kPa * 1e3
    a0_m = (9.0 * math.pi * W * (R_m ** 2) / (2.0 * E_Pa)) ** (1.0 / 3.0)
    scale = W * math.pi * (a0_m ** 2)
    c_fl = a3.jkr_force_controlled_pulloff_work_J(R_eff, E_star_kPa, W) / scale
    c_fg = a3.jkr_exact_pulloff_work_J(R_eff, E_star_kPa, W) / scale
    ratio = c_fl / c_fg
    assert abs(c_fl - 0.441271) < 1e-4, f"T1 FAIL c_fl={c_fl}"
    assert abs(c_fg - 0.636683) < 1e-4, f"T1 FAIL c_fg={c_fg}"
    assert abs(ratio - 0.693079) < 1e-4, f"T1 FAIL ratio={ratio}"
    return {"id": "T1", "status": "PASS", "c_fl": round(c_fl, 5), "c_fg": round(c_fg, 5), "ratio": round(ratio, 5)}


def test_T2_straight_channel_tau2() -> dict:
    # Straight square channel occupying 4x4 of 16x16 cross-section along z (nz=12)
    mask = np.zeros((12, 16, 16), dtype=bool)
    mask[:, 4:8, 4:8] = True
    eps = float(np.mean(mask))
    deff = a3._solve_voxel_diffusion_axis(mask, axis=0)
    tau2 = eps / deff
    assert abs(deff - eps) < 1e-12, f"T2 FAIL deff={deff} vs eps={eps}"
    assert abs(tau2 - 1.0) < 1e-12, f"T2 FAIL tau2={tau2}"
    return {"id": "T2", "status": "PASS", "eps": eps, "D_eff_over_D0": round(deff, 6), "tau2": round(tau2, 6)}


def test_T3_no_z_wrap_in_xy() -> dict:
    # Only z=0 and z=nz-1 open; middle z blocked; x-path blocked at x=4 -> D_eff_x MUST be 0 (no z-wrap!)
    mask = np.zeros((8, 10, 6), dtype=bool)
    mask[0, :, :] = True
    mask[-1, :, :] = True
    # Block x=4 on z=0 and z=-1? Even better: z=0 open for x in [0..5], z=-1 open for x in [5..9]
    # If z wrapped periodically, x=0..5 (z=0) would connect to x=5..9 (z=-1) and create a fake x-percolation!
    mask[:, :, :] = False
    mask[0, 0:6, :] = True
    mask[-1, 5:10, :] = True
    deff_x = a3._solve_voxel_diffusion_axis(mask, axis=1)
    assert deff_x == 0.0, f"T3 FAIL: fake z-wrap gave D_eff_x={deff_x}"
    return {"id": "T3", "status": "PASS", "D_eff_x": deff_x}


def test_T4_spherical_pore_inscribed_diameter() -> dict:
    dx = 0.020  # 20 nm
    n = 40
    coords = (np.arange(n) + 0.5) * dx
    zz, xx, yy = np.meshgrid(coords, coords, coords, indexing="ij")
    c = 0.5 * n * dx
    R = 0.25  # D = 500 nm
    pore = ((zz - c) ** 2 + (xx - c) ** 2 + (yy - c) ** 2) <= (R ** 2)
    stats = a3.compute_pore_diameter_stats(pore, dx, dx, dx)
    d_max = stats["inscribed_max_diameter_nm"]
    assert abs(d_max - 500.0) <= 40.0, f"T4 FAIL: inscribed_max_diameter_nm={d_max}"
    return {"id": "T4", "status": "PASS", "D_true_nm": 500.0, "inscribed_max_diameter_nm": d_max}


def test_T5_network_series_resistor_known_answer() -> dict:
    # 3-sphere vertical chain (id 1 = bot, id 2 = free middle, id 3 = top) -> exact analytical series conductance!
    ptbl = s2.build_pair_table_custom(W_cc=0.332, W_agc=0.493, E_cb_gpa=5.0, E_cnf_gpa=20.0)
    r = 0.07  # CB radius (um)
    d12 = 2.0 * r - 0.002  # overlap 2 nm
    d23 = 2.0 * r - 0.005  # overlap 5 nm
    z1 = 0.10
    z2 = z1 + d12
    z3 = z2 + d23
    z_lo, z_hi = z1 - r, z3 + r
    A_app = 1.0
    atoms = np.array([
        [1, 2, 0.5, 0.5, z1, r],
        [2, 2, 0.5, 0.5, z2, r],
        [3, 2, 0.5, 0.5, z3, r],
    ], dtype=np.float64)
    pairs = [
        (1, 2, 2, 2, d12, 1.0),
        (2, 3, 2, 2, d23, 1.0),
    ]
    # Exact analytical series conductance
    _, _, _, gamma, Emix = ptbl[(2, 2)]
    Reff = 0.5 * r
    gs = []
    for dist in (d12, d23):
        delta = 2.0 * r - dist
        ac = s1.jkr_contact_radius_lammps(Reff, Emix, gamma, delta * Reff)
        r_tot = (2.0 / (math.pi * r)) + (1.0 / (2.0 * ac))
        gs.append(1.0 / r_tot)
    g_series = (gs[0] * gs[1]) / (gs[0] + gs[1])
    sig_exact = g_series * (z_hi - z_lo) / A_app
    sig_num = a3._solve_bulk_plus_holm_network_dimensionless(atoms, pairs, ptbl, z_lo, z_hi, A_app)
    rel_err = abs(sig_num - sig_exact) / sig_exact
    assert rel_err < 1e-12, f"T5 FAIL: sig_num={sig_num}, sig_exact={sig_exact}, rel_err={rel_err}"
    return {"id": "T5", "status": "PASS", "sig_exact": round(sig_exact, 8), "sig_num": round(sig_num, 8), "rel_err": rel_err}


def test_T6_floating_2cluster_singularity_guard() -> dict:
    # T6a (Claude N-P1-2 exact counterexample): straight channel f = 1/16 = 0.0625 + floating 1x1x2 island!
    mask = np.zeros((8, 4, 4), dtype=bool)
    mask[:, 0, 0] = True          # straight channel spanning z=0..7 -> f_true = 1/16 = 0.0625
    mask[3:5, 2, 2] = True        # floating 1x1x2 island touching neither face!
    f_voxel = a3._solve_voxel_diffusion_axis(mask, axis=0)
    assert abs(f_voxel - 0.0625) < 1e-12, f"T6a FAIL: floating 1x1x2 corrupted f_voxel={f_voxel} (expected 0.0625)"

    # Also test periodic transverse wrap spanning path along z: enters at (z=0..3, x=0, y=0) -> wraps to (z=3..7, x=3, y=0)
    mask_wrap = np.zeros((8, 4, 4), dtype=bool)
    mask_wrap[0:4, 0, 0] = True
    mask_wrap[3:8, 3, 0] = True   # adjacent to x=0 via periodic x!
    mask_wrap[3:5, 1, 2] = True   # plus another floating 1x1x2 island!
    f_wrap = a3._solve_voxel_diffusion_axis(mask_wrap, axis=0)
    assert f_wrap > 0.01 and f_wrap < 0.0625, f"T6a-wrap FAIL: periodic spanning path lost or corrupted, f_wrap={f_wrap}"

    # T6b (Network solver): 3-sphere chain + disconnected floating 2-sphere island in the middle!
    ptbl = s2.build_pair_table_custom(W_cc=0.332, W_agc=0.493, E_cb_gpa=5.0, E_cnf_gpa=20.0)
    r = 0.07
    d12 = 2.0 * r - 0.002
    d23 = 2.0 * r - 0.005
    z1 = 0.10
    z2 = z1 + d12
    z3 = z2 + d23
    z_lo, z_hi = z1 - r, z3 + r
    A_app = 1.0
    atoms_base = np.array([
        [1, 2, 0.5, 0.5, z1, r],
        [2, 2, 0.5, 0.5, z2, r],
        [3, 2, 0.5, 0.5, z3, r],
    ], dtype=np.float64)
    pairs_base = [(1, 2, 2, 2, d12, 1.0), (2, 3, 2, 2, d23, 1.0)]
    sig_base = a3._solve_bulk_plus_holm_network_dimensionless(atoms_base, pairs_base, ptbl, z_lo, z_hi, A_app)

    # Add floating 2-sphere cluster (ids 4, 5) in interior, touching neither bot nor top
    atoms_float = np.vstack([
        atoms_base,
        np.array([
            [4, 2, 0.1, 0.1, z2, r],
            [5, 2, 0.1 + d12, 0.1, z2, r],
        ], dtype=np.float64),
    ])
    pairs_float = pairs_base + [(4, 5, 2, 2, d12, 1.0)]
    sig_float = a3._solve_bulk_plus_holm_network_dimensionless(atoms_float, pairs_float, ptbl, z_lo, z_hi, A_app)
    rel_err = abs(sig_float - sig_base) / sig_base
    assert rel_err < 1e-12, f"T6b FAIL: floating 2-node cluster corrupted sig_float={sig_float} vs {sig_base}"

    # T6c (P3-01 / CE-5): duplicate reverse-order pair (2, 1) must not double-count conductance
    pairs_dup = pairs_base + [(2, 1, 2, 2, d12, 1.0)]
    sig_dup = a3._solve_bulk_plus_holm_network_dimensionless(atoms_base, pairs_dup, ptbl, z_lo, z_hi, A_app)
    dup_rel_err = abs(sig_dup - sig_base) / sig_base
    assert dup_rel_err < 1e-12, f"T6c FAIL: duplicate pair corrupted sig_dup={sig_dup} vs {sig_base}"
    return {
        "id": "T6",
        "status": "PASS",
        "f_voxel_with_1x1x2_island": round(f_voxel, 6),
        "f_voxel_periodic_wrap": round(f_wrap, 6),
        "net_rel_err_with_floating_pair": rel_err,
        "net_rel_err_with_duplicate_pair": dup_rel_err,
    }


def test_T7_mode2_zero_and_tiny_peak_guard() -> dict:
    """NSQ-W8-02: tiny peak (tau=1e-8, sig=4e-8 -> ratio=4.0) and zero peak must NEVER pass."""
    import tempfile
    import carbon_peel_stage8_mode2_run as m2

    def _make_trace(path: Path, tau_mpa: float, sig_mpa: float) -> None:
        # Fx_top_nN = tau_MPa * A_app_um2 * 1e3 = tau_MPa * 4000
        fx = tau_mpa * 4000.0
        fz = sig_mpa * 4000.0
        lines = ["# step time_ns ux_um uz_um Fx_top_nN Fz_top_nN Fx_bot_nN Fz_bot_nN n_inter"]
        for i in range(20):
            ux = 0.04 * i  # 0.0 .. 0.76 um (>= 10 samples in tail)
            lines.append(f"{i*100} {i*1.0:.4f} {ux:.6f} 0.0 {fx:.12e} {fz:.12e} {fx:.12e} {fz:.12e} 10")
        path.write_text("\n".join(lines) + "\n", encoding="ascii")

    with tempfile.TemporaryDirectory() as td:
        p_tiny = Path(td) / "tiny.txt"
        _make_trace(p_tiny, 1e-8, 4e-8)
        r_tiny = m2.parse_shear_trace(p_tiny, A_app_um2=4.0, mode_tag="mode2_freez")
        assert abs(r_tiny["max_abs_sigzz_over_taumax"] - 4.0) < 1e-6, f"T7a FAIL: {r_tiny}"
        assert r_tiny["gate_status"] != "PASS", f"T7a FAIL: tiny peak passed! {r_tiny}"

        p_zero = Path(td) / "zero.txt"
        _make_trace(p_zero, 0.0, 0.0)
        r_zero = m2.parse_shear_trace(p_zero, A_app_um2=4.0, mode_tag="mode2_freez")
        assert r_zero["max_abs_sigzz_over_taumax"] is None, f"T7b FAIL: {r_zero}"
        assert r_zero["gate_status"] == "INDETERMINATE_NONPOSITIVE_PEAK", f"T7b FAIL: {r_zero}"
    return {
        "id": "T7",
        "status": "PASS",
        "tiny_peak_ratio": r_tiny["max_abs_sigzz_over_taumax"],
        "tiny_peak_gate": r_tiny["gate_status"],
        "zero_peak_gate": r_zero["gate_status"],
    }


def main() -> None:
    results = [
        test_T0_jkr_contact_radius(),
        test_T1_jkr_pulloff_work(),
        test_T2_straight_channel_tau2(),
        test_T3_no_z_wrap_in_xy(),
        test_T4_spherical_pore_inscribed_diameter(),
        test_T5_network_series_resistor_known_answer(),
        test_T6_floating_2cluster_singularity_guard(),
        test_T7_mode2_zero_and_tiny_peak_guard(),
    ]
    print(json.dumps({"suite": "Stage 8 Known-Answer Suite (T0-T7)", "passed": len(results), "total": len(results), "results": results}, indent=2))


if __name__ == "__main__":
    main()
