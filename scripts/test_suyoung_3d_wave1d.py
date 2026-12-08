#!/usr/bin/env python3
"""Unit tests for Wave 1D (lab20261014 density generation + Mach 0.0025 M3 qualification).

Follows TDD-first discipline (Claude Wave 1D conditional PRE_GPU_GO condition 2):
  - A-1: Values read from scripts/additives.py (no hardcoded 4.85 / 1.64 in benchmark)
  - A-2 / A-3: Unspecified dens_gen is legacy bit-identical with NO new keys;
               lab20261014 records dens_gen, dens_g_cm3, dens_carried_from_gen1,
               rho_am_rel, se_vol_frac_target, se_vol_frac_realized in receipt & NPZ
  - A-4: Wave 1D verifier & evaluators reject missing/wrong/mixed dens_gen as TECH_ERROR
  - A-5: generate_composite_3d_packing fails closed when n_se != n_se_target
  - B-1 / B-2: KE reduction ratio, velocity exponent, and mu=0.0 control role labeling
  - C3: Unchanged thresholds (0.00505 fails), split mechanical vs transport verdicts,
        Delta z_after_load / dx diagnostic, and tau2 geometric mean & std(ln tau2).
"""
from __future__ import annotations

import ast
import copy
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

import additives  # noqa: E402
import suyoung_3d_am_benchmark as bm  # noqa: E402
import suyoung_3d_wave1d as w1d  # noqa: E402


def _make_synthetic_w1d_receipt(
    arm_name: str,
    *,
    phi: float = 0.695,
    f_am: float = 0.77,
    tau2: float = 25.0,
    p_top: float = 0.308,
    p_bot: float = 0.301,
    ke_am: float = 0.0028,
    ke_se: float = 0.0006,
    z_floor_box: float | None = None,
    z_after_load_box: float = 0.558,
    z_bed_load_um: float = 10.66,
    z_bed_unload_um: float = 11.90,
    pack_sha256: str | None = None,
    dens_gen: str | None = "lab20261014",
    k_se: int | None = None,
):
    spec = w1d.WAVE1D_REGISTERED_ARMS[arm_name]
    common = w1d.WAVE1D_COMMON_SPEC
    cells = spec["cells_per_d_se"]
    lx = common["box_um"][0]
    nx = int(round(lx * cells))
    dx = 1.0 / float(nx)
    sh = spec["shift_dx"]
    if z_floor_box is None:
        z_floor_base_cells = max(2, int(round(0.50 / (1.0 / cells))))
        z_floor_box = (float(z_floor_base_cells) + sh[2]) * dx
    clk = bm.compute_3way_physical_clock_schedule(
        am_model=common["am_model"],
        lx_um=lx,
        d_se_um=common["d_se_um"],
        cells_per_d_se=cells,
        e_se_gpa=common["e_se_gpa"],
        nu_se=common["nu_se"],
        e_am_gpa=common["e_am_gpa"],
        nu_am=common["nu_am"],
        platen_mach=spec["platen_mach"],
        dens_gen="lab20261014",
    )
    spr_pct = round(100.0 * (z_bed_unload_um - z_bed_load_um) / z_bed_load_um, 3)
    if pack_sha256 is None:
        pack_sha256 = f"{spec['seed']:064x}"
    rec_d = additives.dens_record("lab20261014")
    rho_am_rel = rec_d["dens_g_cm3"]["AM"] / rec_d["dens_g_cm3"]["SE"]
    se_vf_tgt = (0.20 / rec_d["dens_g_cm3"]["SE"]) / (0.80 / rec_d["dens_g_cm3"]["AM"] + 0.20 / rec_d["dens_g_cm3"]["SE"])
    kse_use = common["k_se_by_seed"][spec["seed"]] if k_se is None else k_se
    kam_use = common["k_am"]
    arm = dict(
        label=w1d.WAVE1D_LABEL_DEFAULT,
        physics_result=False,
        stage3_go=False,
        three_dimensional_go=False,
        name=arm_name,
        am_model=common["am_model"],
        arch="cuda",
        seed=spec["seed"],
        box_um=list(common["box_um"]),
        d_am_um=common["d_am_um"],
        d_se_um=common["d_se_um"],
        am_wt_actual=0.80002,
        n_am=16,
        n_se=2555,
        pack_sha256=pack_sha256,
        cells_per_d_se=cells,
        grid=[nx, nx, int(round(18.0 * cells)) + 12],
        dx_um=round(lx / float(nx), 5),
        grid_origin_shift_dx=list(sh),
        z_floor_box=round(z_floor_box, 6),
        z_floor_um=round(z_floor_box * lx, 5),
        z_after_load_box=round(z_after_load_box, 6),
        z_lid_load_target_um=round((z_after_load_box - z_floor_box) * lx, 6),
        n_fields=kam_use + kse_use,
        k_am=kam_use,
        k_se=kse_use,
        e_se_gpa=common["e_se_gpa"],
        nu_se=common["nu_se"],
        sigma_y_se_gpa=common["sigma_y_se_gpa"],
        e_am_gpa=common["e_am_gpa"],
        nu_am=common["nu_am"],
        target_gpa=common["target_gpa"],
        rho_am_rel=round(rho_am_rel, 5),
        mu_se_se=common["mu_se_se"],
        mu_am_se=spec["mu_am_se"],
        mu_am_am=common["mu_am_am"],
        damp_load_dev_zeta=common["damp_load_dev_zeta"],
        damp_unload_zeta=common["damp_unload_zeta"],
        platen_mach=spec["platen_mach"],
        dt=clk["dt"],
        dt_se_ref=clk["dt_se_ref"],
        dt_clock_ref=clk["dt_clock_ref"],
        v_wall=clk["v_wall"],
        t_hold_phys_target=round(clk["hold_time_phys_target"], 6),
        t_hold_phys=round(clk["hold_time_phys_target"], 6),
        reached_target=True,
        phi_at_target=phi,
        p_top_at_target_gpa=p_top,
        p_bot_at_target_gpa=p_bot,
        force_balance_rel_at_target=round(abs(p_top - p_bot) / p_top, 4),
        f_am_top_at_target=f_am,
        f_am_bot_at_target=f_am,
        p_top_hold_end_gpa=round(p_top * 0.92, 5),
        p_bot_hold_end_gpa=round(p_bot * 0.96, 5),
        f_am_top_hold_end=f_am,
        z_bed_load_um=z_bed_load_um,
        z_bed_unload_um=z_bed_unload_um,
        springback_pct=spr_pct,
        detached=True,
        detach_stabilization_complete=True,
        detach_extra_steps_remaining=0,
        recontact_after_detach=False,
        recontact_event_count=0,
        nonfinite_count=0,
        ke_am_over_wext_target=ke_am,
        ke_se_over_wext_target=ke_se,
        # W1DE-P201: mirror the real producer receipt — the voxel downsample factor lives ONLY at
        # voxel_load.downsample_used (run_am_3way_benchmark writes no top-level voxel_downsample key).
        voxel_load=dict(
            am_vox_source="deformed_mpm_points",
            se_percolating=True,
            fv_converged=True,
            se_grain_ids_valid=True,
            tau2_bulk_fv=tau2,
            a_real_over_a_am=0.35,
            vox_grid=[nx, nx, 68],
            downsample_used=1,
        ),
        verdict=dict(u4_real_load_verified=True),
        status="AM_3WAY_PASS",
        trace=[
            dict(phase="load_target", step=1000, p_top_gpa=p_top, p_bot_gpa=p_bot, phi=phi),
        ],
    )
    if dens_gen is not None:
        dr = additives.dens_record(dens_gen) if dens_gen in additives.DENS_GENERATIONS else {"dens_gen": dens_gen, "dens_g_cm3": {"AM": 4.77, "SE": 1.87}, "dens_carried_from_gen1": []}
        arm["dens_gen"] = dr["dens_gen"]
        arm["dens_g_cm3"] = dr["dens_g_cm3"]
        arm["dens_carried_from_gen1"] = dr["dens_carried_from_gen1"]
        arm["se_vol_frac_target"] = round(se_vf_tgt, 6)
        arm["se_vol_frac_realized"] = round(se_vf_tgt, 6)
    return arm


class TestWave1DDensityAndEvaluators(unittest.TestCase):
    def test_a1_no_hardcoded_lab_densities_in_benchmark(self):
        """A-1: suyoung_3d_am_benchmark.py must read lab densities from additives.py, never hardcode 4.85 or 1.64."""
        src = (_THIS_DIR / "suyoung_3d_am_benchmark.py").read_text(encoding="utf-8")
        tree = ast.parse(src)
        floats = {
            node.value
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, float)
        }
        self.assertNotIn(4.85, floats, "4.85 must come from additives.dens('lab20261014'), not hardcoded")
        self.assertNotIn(1.64, floats, "1.64 must come from additives.dens('lab20261014'), not hardcoded")

    def test_a1_a2_a3_packing_legacy_vs_lab20261014(self):
        """A-1/A-2/A-3: dens_gen=None keeps legacy keys & counts; lab20261014 gives 42.51 vol% SE & rho_am_rel=2.9573."""
        # Small fast box (4 AM spheres) to test exact formulas quickly
        pk_leg = bm.generate_composite_3d_packing(
            lx_um=14.0, ly_um=14.0, lz_um=14.0, d_am_um=6.0, d_se_um=1.0,
            am_wt_frac=0.80, n_am_target=4, seed=101,
        )
        for k in ("dens_gen", "dens_g_cm3", "dens_carried_from_gen1", "se_vol_frac_target", "se_vol_frac_realized"):
            self.assertNotIn(k, pk_leg, f"Legacy default packing must NOT contain new key {k!r}")
        self.assertEqual(pk_leg["n_se"], pk_leg["n_se_target"])

        pk_lab = bm.generate_composite_3d_packing(
            lx_um=14.0, ly_um=14.0, lz_um=14.0, d_am_um=6.0, d_se_um=1.0,
            am_wt_frac=0.80, n_am_target=4, seed=101, dens_gen="lab20261014",
        )
        ref = additives.dens_record("lab20261014")
        self.assertEqual(pk_lab["dens_gen"], "lab20261014")
        self.assertEqual(pk_lab["dens_g_cm3"], ref["dens_g_cm3"])
        self.assertEqual(pk_lab["dens_carried_from_gen1"], ref["dens_carried_from_gen1"])
        expected_ratio = ref["dens_g_cm3"]["AM"] / ref["dens_g_cm3"]["SE"]
        self.assertAlmostEqual(pk_lab["rho_am_rel"], expected_ratio, places=6)
        self.assertAlmostEqual(pk_lab["rho_am_rel"], 2.957317, places=5)
        expected_se_vf = (0.20 / 1.64) / (0.80 / 4.85 + 0.20 / 1.64)
        self.assertAlmostEqual(pk_lab["se_vol_frac_target"], expected_se_vf, places=5)
        self.assertAlmostEqual(pk_lab["se_vol_frac_realized"], 0.4251, places=3)
        self.assertEqual(pk_lab["n_se"], pk_lab["n_se_target"])
        # Unknown generation name (including legacy_477_187!) must fail closed
        with self.assertRaises(SystemExit):
            bm.generate_composite_3d_packing(
                lx_um=14.0, ly_um=14.0, lz_um=14.0, n_am_target=4, seed=101, dens_gen="legacy_477_187"
            )

    def test_a3_initial_state_clock_and_npz_density_plumbing(self):
        """A-3: prepare_shifted_3way_initial_state, clock schedule, and save_benchmark_state_npz respect dens_gen."""
        st_leg = bm.prepare_shifted_3way_initial_state(
            am_model="full_mpm", lx_um=14.0, ly_um=14.0, lz_um=14.0, n_am_target=4, cells_per_d_se=4, seed=101,
        )
        st_lab = bm.prepare_shifted_3way_initial_state(
            am_model="full_mpm", lx_um=14.0, ly_um=14.0, lz_um=14.0, n_am_target=4, cells_per_d_se=4, seed=101,
            dens_gen="lab20261014",
        )
        self.assertAlmostEqual(float(st_leg["am_m_box"][0] / st_leg["am_vol_box"][0]), 4.77 / 1.87, places=10)
        self.assertAlmostEqual(float(st_lab["am_m_box"][0] / st_lab["am_vol_box"][0]), 4.85 / 1.64, places=10)

        clk_leg = bm.compute_3way_physical_clock_schedule(
            am_model="full_mpm", lx_um=20.0, d_se_um=1.0, cells_per_d_se=6,
            e_se_gpa=22.06, nu_se=0.36, e_am_gpa=140.0, nu_am=0.25, platen_mach=0.0025,
        )
        clk_lab = bm.compute_3way_physical_clock_schedule(
            am_model="full_mpm", lx_um=20.0, d_se_um=1.0, cells_per_d_se=6,
            e_se_gpa=22.06, nu_se=0.36, e_am_gpa=140.0, nu_am=0.25, platen_mach=0.0025,
            dens_gen="lab20261014",
        )
        # Heavier AM slows AM wave speed by sqrt(rho_lab/rho_leg) -> dt increases by same factor
        self.assertAlmostEqual(clk_lab["dt"] / clk_leg["dt"], math.sqrt((4.85 / 1.64) / (4.77 / 1.87)), places=6)

        with tempfile.TemporaryDirectory() as td:
            p_leg = Path(td) / "leg.npz"
            p_lab = Path(td) / "lab.npz"
            base_kw = dict(
                se_pts_load=np.zeros((2, 3), dtype=np.float32),
                se_pts_ul=np.zeros((2, 3), dtype=np.float32),
                se_gids=np.array([0, 1], dtype=np.int32),
                se_fids=np.array([0, 1], dtype=np.int32),
                am_centers_load_box=np.zeros((1, 3), dtype=np.float32),
                am_centers_ul_box=np.zeros((1, 3), dtype=np.float32),
                am_radii_box=np.array([0.1], dtype=np.float32),
                z_floor_box=0.025, z_after_load=0.55, z_bed_ul_um=11.0, dx=0.01,
                lx_um=20.0, ly_um=20.0, lz_um=18.0, nx=120, ny=120, pvol_se_box=1e-6,
            )
            bm.save_benchmark_state_npz(p_leg, **base_kw)
            bm.save_benchmark_state_npz(
                p_lab, **base_kw,
                dens_meta=dict(
                    **additives.dens_record("lab20261014"),
                    rho_am_rel=4.85 / 1.64,
                    se_vol_frac_target=0.425072,
                    se_vol_frac_realized=0.425072,
                ),
            )
            with np.load(p_leg, allow_pickle=False) as z0:
                self.assertNotIn("dens_gen", z0.files)
            with np.load(p_lab, allow_pickle=False) as z1:
                self.assertEqual(str(z1["dens_gen"]), "lab20261014")
                self.assertAlmostEqual(float(z1["rho_am_rel"][0]), 4.85 / 1.64, places=6)
                self.assertAlmostEqual(float(z1["se_vol_frac_target"][0]), 0.425072, places=6)

    def test_a5_fail_closed_short_se_packing(self):
        """A-5: generate_composite_3d_packing must raise RuntimeError when n_se < n_se_target."""
        with self.assertRaises(RuntimeError) as ctx:
            bm.generate_composite_3d_packing(
                lx_um=8.0, ly_um=8.0, lz_um=7.0, d_am_um=6.0, d_se_um=1.0,
                am_wt_frac=0.50, n_am_target=1, seed=101, dens_gen="lab20261014",
            )
        self.assertIn("SE", str(ctx.exception))

    def test_a4_reject_missing_wrong_and_mixed_dens_gen(self):
        """A-4: Wave 1D verifier & evaluators reject missing dens_gen, non-lab20261014, and mixed generations."""
        a_v = _make_synthetic_w1d_receipt("w1d_m3_mu25_v0025_s101", dens_gen="lab20261014")
        a_vh = _make_synthetic_w1d_receipt("w1d_m3_mu25_v00125_s101", dens_gen="lab20261014", ke_am=0.0007, ke_se=0.00015)

        # Missing dens_gen -> TECH_ERROR
        a_missing = _make_synthetic_w1d_receipt("w1d_m3_mu25_v0025_s101", dens_gen=None)
        res_m = w1d.evaluate_w1d_quasistatic_gate(a_missing, a_vh, pair_role="primary_mu25", require_exact_arm_names=True)
        self.assertEqual(res_m["outcome_class"], "TECH_ERROR")
        self.assertFalse(res_m["m3_quasistatic_go"])

        # Wrong generation (gen1) -> TECH_ERROR
        a_gen1 = _make_synthetic_w1d_receipt("w1d_m3_mu25_v00125_s101", dens_gen="gen1", ke_am=0.0007, ke_se=0.00015)
        res_g1 = w1d.evaluate_w1d_quasistatic_gate(a_v, a_gen1, pair_role="primary_mu25", require_exact_arm_names=True)
        self.assertEqual(res_g1["outcome_class"], "TECH_ERROR")
        self.assertTrue(any("dens_gen" in r for r in res_g1["technical_error_reasons"]))

        # Verify arm bundle rejects missing dens_gen in JSON or NPZ
        with tempfile.TemporaryDirectory() as td:
            jp = Path(td) / "arm.json"
            np_p = Path(td) / "arm.npz"
            bm.save_benchmark_state_npz(
                np_p,
                se_pts_load=np.zeros((2, 3), dtype=np.float32),
                se_pts_ul=np.zeros((2, 3), dtype=np.float32),
                se_gids=np.array([0, 1], dtype=np.int32),
                se_fids=np.array([0, 1], dtype=np.int32),
                am_centers_load_box=np.zeros((1, 3), dtype=np.float32),
                am_centers_ul_box=np.zeros((1, 3), dtype=np.float32),
                am_radii_box=np.array([0.1], dtype=np.float32),
                z_floor_box=a_v["z_floor_box"], z_after_load=a_v["z_after_load_box"],
                z_bed_ul_um=a_v["z_bed_unload_um"], z_bed_load_um=a_v["z_bed_load_um"],
                dx=1.0 / 120.0, lx_um=20.0, ly_um=20.0, lz_um=18.0, nx=120, ny=120, pvol_se_box=1e-6,
                pack_sha256=a_v["pack_sha256"], seed=101, am_model="full_mpm",
                arm_name="w1d_m3_mu25_v0025_s101", mu_am_se=0.25, platen_mach=0.0025, cells_per_d_se=6,
                # Intentionally omit dens_meta!
            )
            a_copy = copy.deepcopy(a_v)
            a_copy["state_npz_sha256"] = bm._sha256_file_hex(np_p)
            jp.write_text(json.dumps(a_copy), encoding="utf-8")
            vr = w1d.verify_wave1d_arm_bundle("w1d_m3_mu25_v0025_s101", jp, np_p)
            self.assertFalse(vr["verified"])
            self.assertTrue(any("npz_missing_dens_gen" in r for r in vr["fail_reasons"]))

    def test_c3_split_mechanical_vs_transport_verdict_and_ke_ratio(self):
        """C3 & B-2: Mechanical GO + Transport HOLD are reported separately; KE reduction ratio computed."""
        a_v = _make_synthetic_w1d_receipt("w1d_m3_mu25_v0025_s101", phi=0.695, f_am=0.77, tau2=25.0, ke_am=0.0028)
        a_vh = _make_synthetic_w1d_receipt("w1d_m3_mu25_v00125_s101", phi=0.698, f_am=0.76, tau2=19.0, ke_am=0.0007, ke_se=0.00015)
        res = w1d.evaluate_w1d_quasistatic_gate(a_v, a_vh, pair_role="primary_mu25", require_exact_arm_names=True)
        self.assertEqual(res["outcome_class"], "SCIENTIFIC_HOLD")
        self.assertEqual(res["mechanical_verdict"], "GO")
        self.assertEqual(res["transport_verdict"], "SCIENTIFIC_HOLD")
        self.assertFalse(res["m3_quasistatic_go"])
        self.assertAlmostEqual(res["ke_am_reduction_ratio"], 4.0, places=3)
        self.assertAlmostEqual(res["ke_am_velocity_exponent"], 2.0, places=3)
        self.assertEqual(res["pair_role_class"], "primary_gate")

        # mu=0.0 control pair must carry report_only_friction_control role & sliding flag when ratio < 3.0
        b_v = _make_synthetic_w1d_receipt("w1d_m3_mu00_v0025_s101", ke_am=0.0085, tau2=20.0)
        b_vh = _make_synthetic_w1d_receipt("w1d_m3_mu00_v00125_s101", ke_am=0.0040, ke_se=0.0003, tau2=19.5)
        res_mu0 = w1d.evaluate_w1d_quasistatic_gate(b_v, b_vh, pair_role="control_mu00", require_exact_arm_names=True)
        self.assertEqual(res_mu0["pair_role_class"], "report_only_friction_control")
        self.assertTrue(res_mu0["non_inertial_sliding_mixed"])
        self.assertAlmostEqual(res_mu0["ke_am_reduction_ratio"], 0.0085 / 0.0040, places=4)

    def test_c3_shift_threshold_unchanged_and_dz_diagnostic(self):
        """C3: 0.5 dx shift |dPhi| = 0.00505 must STILL fail (< 0.005 unchanged) and report dh/dx."""
        base = _make_synthetic_w1d_receipt("w1d_m3_mu25_v0025_s101", phi=0.68641, z_after_load_box=0.564687, tau2=25.0)
        ref = _make_synthetic_w1d_receipt("w1d_m3_mu25_v0025_8c", phi=0.68900, z_after_load_box=0.560000, tau2=24.0)
        sh = _make_synthetic_w1d_receipt("w1d_m3_mu25_v0025_6c_sh05", phi=0.68136, z_after_load_box=0.572855, tau2=25.05)
        gs = w1d.evaluate_w1d_grid_shift(base, ref, sh, require_exact_arm_names=True)
        self.assertEqual(gs["outcome_class"], "SCIENTIFIC_HOLD")
        self.assertEqual(gs["mechanical_verdict"], "SCIENTIFIC_HOLD")
        self.assertEqual(gs["transport_verdict"], "GO")
        self.assertAlmostEqual(gs["shift_dh_over_dx"], 0.480, places=2)

    def test_c3_multiseed_tau2_log_stats(self):
        """C3: 3-seed summary reports geometric mean and sample std of ln(tau2) alongside arithmetic CV%."""
        a1 = _make_synthetic_w1d_receipt("w1d_m3_mu25_v0025_s101", tau2=37.25)
        a2 = _make_synthetic_w1d_receipt("w1d_m3_mu25_v0025_s202", tau2=18.22)
        a3 = _make_synthetic_w1d_receipt("w1d_m3_mu25_v0025_s303", tau2=140.94)
        ms = w1d.evaluate_w1d_multiseed_summary([a1, a2, a3], require_exact_arm_names=True)
        self.assertEqual(ms["outcome_class"], "GO")
        tlog = ms["summary"]["tau2_bulk_fv_log_stats"]
        exp_gmean = math.exp((math.log(37.25) + math.log(18.22) + math.log(140.94)) / 3.0)
        exp_lstd = float(np.std([math.log(37.25), math.log(18.22), math.log(140.94)], ddof=1))
        self.assertAlmostEqual(tlog["geom_mean"], exp_gmean, places=3)
        self.assertAlmostEqual(tlog["ln_std"], exp_lstd, places=3)
        self.assertAlmostEqual(tlog["max_over_min"], 140.94 / 18.22, places=3)


_W1D_ARCHIVE = _THIS_DIR.parent / "docs" / "data" / "suyoung_3d_wave1d_ibb_20261207"
_RECONTACT_LINKED_TECH = ("_status_not_pass:'AM_3WAY_INCOMPLETE'", "_u4_real_load_verified_not_true")


def _load_w1d_archive_arm(arm_name: str) -> dict:
    return json.loads((_W1D_ARCHIVE / f"{arm_name}.json").read_text(encoding="utf-8"))


class TestW1DEP201DownsampleField(unittest.TestCase):
    """W1DE-P201 (12-08 ledger, agy label W1D-EVAL-P2): the producer writes the voxel downsample factor
    ONLY at voxel_load.downsample_used; the Wave 1D evaluator read a top-level voxel_downsample key that
    real receipts never carry, so every real arm got a spurious TECH_ERROR reason.  Fix = read the real
    field, fail-closed (missing / bool / float / str / != 1 stays a technical error)."""

    @staticmethod
    def _qc_tech(arm: dict) -> list[str]:
        tech: list[str] = []
        w1d._check_w1d_arm_qc("arm", arm, tech, [], [])
        return tech

    def test_p201_real_field_only_is_accepted(self):
        """Minimal record with the field only at voxel_load.downsample_used == 1 -> no downsample reason."""
        arm = _make_synthetic_w1d_receipt("w1d_m3_mu25_v0025_s101")
        self.assertNotIn("voxel_downsample", arm)
        self.assertEqual(arm["voxel_load"]["downsample_used"], 1)
        tech = self._qc_tech(arm)
        self.assertEqual([r for r in tech if "downsample" in r], [], tech)

    def test_p201_missing_field_stays_tech_error(self):
        """Missing voxel_load.downsample_used stays a technical error (fail-closed) in QC and in the gate."""
        arm = _make_synthetic_w1d_receipt("w1d_m3_mu25_v0025_s101")
        del arm["voxel_load"]["downsample_used"]
        tech = self._qc_tech(arm)
        self.assertIn("missing:arm.voxel_load.downsample_used", tech)
        a_vh = _make_synthetic_w1d_receipt("w1d_m3_mu25_v00125_s101", ke_am=0.0007, ke_se=0.00015)
        res = w1d.evaluate_w1d_quasistatic_gate(arm, a_vh, pair_role="primary_mu25", require_exact_arm_names=True)
        self.assertEqual(res["outcome_class"], "TECH_ERROR")
        self.assertTrue(any("downsample" in r for r in res["technical_error_reasons"]))

    def test_p201_downsample_not_1_still_rejected(self):
        """downsample_used != 1 (or bool / float / str / negative / None) is rejected; a stale top-level
        voxel_downsample=1 must not mask a bad real field (the pre-fix code read only the top-level key)."""
        for bad in (2, 0, -1, True, 1.0, "1", None):
            arm = _make_synthetic_w1d_receipt("w1d_m3_mu25_v0025_s101")
            arm["voxel_load"]["downsample_used"] = bad
            tech = self._qc_tech(arm)
            self.assertTrue(any("downsample" in r for r in tech), f"downsample_used={bad!r} accepted: {tech}")
        arm = _make_synthetic_w1d_receipt("w1d_m3_mu25_v0025_s101")
        arm["voxel_downsample"] = 1
        arm["voxel_load"]["downsample_used"] = 2
        tech = self._qc_tech(arm)
        self.assertTrue(any("downsample" in r for r in tech), f"stale top-level key masked downsample_used=2: {tech}")

    def test_p201_archived_wave1d_receipts_schema(self):
        """Schema contract on the 10 archived Wave 1D producer receipts: no top-level voxel_downsample key,
        voxel_load.downsample_used == 1 on 10/10, and the fixed QC raises no downsample reason."""
        names = sorted(w1d.WAVE1D_REGISTERED_ARMS)
        self.assertEqual(len(names), 10)
        for nm in names:
            arm = _load_w1d_archive_arm(nm)
            self.assertNotIn("voxel_downsample", arm, nm)
            self.assertEqual(arm["voxel_load"].get("downsample_used"), 1, nm)
            tech = self._qc_tech(arm)
            self.assertEqual([r for r in tech if "downsample" in r], [], f"{nm}: {tech}")

    def test_p201_fix_does_not_rejudge_wave1d(self):
        """Guard (NOT a re-judgment): the 1st author recorded Wave 1D = TECH_ERROR from the archived evals/
        outputs (12-08).  With the field fix the five registered evaluations on the archived receipts stay
        TECH_ERROR, and the only technical reasons left are the recontact-linked ones (status
        AM_3WAY_INCOMPLETE / u4_real_load_verified false).  A Wave 1E recontact rule must not leak here."""
        a = {nm: _load_w1d_archive_arm(nm) for nm in w1d.WAVE1D_REGISTERED_ARMS}
        results = {}
        for role, (nv, nvh, _cls) in w1d.WAVE1D_QS_REGISTERED_PAIRS.items():
            results[f"qs_{role}"] = w1d.evaluate_w1d_quasistatic_gate(
                a[nv], a[nvh], pair_role=role, require_exact_arm_names=True
            )
        results["grid_shift"] = w1d.evaluate_w1d_grid_shift(
            a["w1d_m3_mu25_v0025_s101"], a["w1d_m3_mu25_v0025_8c"], a["w1d_m3_mu25_v0025_6c_sh05"],
            shifted_8c=a["w1d_m3_mu25_v0025_8c_sh05"], require_exact_arm_names=True,
        )
        results["seeds"] = w1d.evaluate_w1d_multiseed_summary(
            [a["w1d_m3_mu25_v0025_s101"], a["w1d_m3_mu25_v0025_s202"], a["w1d_m3_mu25_v0025_s303"]],
            require_exact_arm_names=True,
        )
        self.assertEqual(len(results), 5)
        for key, res in results.items():
            self.assertEqual(res["outcome_class"], "TECH_ERROR", key)
            tech = res["technical_error_reasons"]
            self.assertTrue(tech, key)
            for r in tech:
                self.assertTrue(r.endswith(_RECONTACT_LINKED_TECH), f"{key}: unexpected technical reason {r!r}")
        self.assertEqual(results["grid_shift"]["diagnostic_8c_shift"]["tech_reasons"], [])


if __name__ == "__main__":
    unittest.main()
