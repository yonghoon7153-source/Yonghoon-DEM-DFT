#!/usr/bin/env python3
"""Unit tests for REQ03B-R2-1207 Track B BPM mapping & shared nonbonded/closure analyzer."""
from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from req03_trackb_bpm_mapping import (
    MappingValidationError,
    XIE2024_TABLE_S3,
    analyze_nonbonded_and_closure,
    hertz_force_micro,
    map_bpm_bond,
)


class TestReq03TrackBMapping(unittest.TestCase):
    def test_prereg_reference_values_sec2_3_and_5_3(self) -> None:
        # §2-3 & §5-3: E=22.06 GPa, nu=0.356, R=0.5 um, a=0.25 um, W=0.43 J/m^2, rho=1.64
        p = map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=0.25, W_Jm2=0.43, rho_g_cm3=1.64)
        self.assertAlmostEqual(p.E_star_GPa, 12.6307, places=3)
        self.assertAlmostEqual(p.A_b_um2, 0.196350, places=5)
        self.assertAlmostEqual(p.z0_um, 0.8660254, places=6)
        self.assertAlmostEqual(p.K_n_MPa_per_nm, 32.1640, places=3)
        self.assertAlmostEqual(p.T_n_max_MPa, 166.3161, places=3)
        self.assertAlmostEqual(p.delta_c_nm, 5.1709, places=3)
        self.assertAlmostEqual(p.W_Ab_fJ, 84.4303, places=3)
        self.assertAlmostEqual(p.T_b_ns, 1.63827, places=4)
        self.assertAlmostEqual(p.k_s_micro / p.k_r_micro, 2.0 * (1.0 - 0.356) / (2.0 - 0.356), places=12)

    def test_bpm_E_over_d_keeps_mindlin_ks_fixed(self) -> None:
        # RQ3BR-P202: E/d arm MUST keep k_s identical to primary Mindlin 4 G a / (2 - nu)
        p_main = map_bpm_bond(a_um=0.25, W_Jm2=0.43, Kn_law="flat_punch")
        p_ed = map_bpm_bond(a_um=0.25, W_Jm2=0.43, Kn_law="bpm_E_over_d")
        self.assertAlmostEqual(p_ed.k_s_micro, p_main.k_s_micro, places=12)
        self.assertNotAlmostEqual(p_ed.k_r_micro, p_main.k_r_micro, places=2)

    def test_lefm_equivalent_is_sqrt2_strength(self) -> None:
        p_en = map_bpm_bond(a_um=0.25, W_Jm2=0.43, law_form="linear_brittle_energy_equivalent")
        p_le = map_bpm_bond(a_um=0.25, W_Jm2=0.43, law_form="lefm_equivalent")
        self.assertAlmostEqual(p_le.T_n_max_MPa / p_en.T_n_max_MPa, math.sqrt(2.0), places=12)

    def test_t7_negative_rejections(self) -> None:
        bad_cases = [
            dict(check_triple=(32.16, 166.3, 0.99)),
            dict(W_Jm2=float("nan")),
            dict(E_GPa=float("inf")),
            dict(a_um=-0.1),
            dict(W_Jm2=0.0),
            dict(R_um=0.5, a_um=0.5),
            dict(W_Jm2=430.0),
        ]
        for kw in bad_cases:
            with self.assertRaises(MappingValidationError):
                map_bpm_bond(**kw)

    def test_xie_table_s3_counts(self) -> None:
        self.assertEqual(len(XIE2024_TABLE_S3), 11)
        stoich = [r for r in XIE2024_TABLE_S3 if r["stoich"] == "stoich"]
        self.assertEqual(len(stoich), 3)
        self.assertTrue(all(r["sigma_csl"] == "Sigma1" for r in stoich))

    def test_shared_analyzer_t1b_endpoints(self) -> None:
        p = map_bpm_bond(a_um=0.25, W_Jm2=0.43)
        # End of T1b Stage B: atom 2 at z0 - 0.8*u_c, atom 3 at 2R - 0.05 (50 nm overlap)
        d = analyze_nonbonded_and_closure(
            {1: (0.0, 0.0, 0.0), 2: (0.0, 0.0, p.z0_um - 0.8 * p.u_c_um), 3: (2.0 * p.R_um - 0.05, 0.0, 0.0)},
            {(1, 2): (p.z0_um, p.u_c_um)},
            set(),
            p.R_um, p.E_GPa, p.nu, p.f_rc_micro,
        )
        self.assertEqual(d["n_nb_overlap_never"], 1)
        self.assertEqual(d["n_nb_overlap_broken"], 1)
        self.assertEqual(d["n_broken_closure"], 1)
        self.assertAlmostEqual(d["max_nb_pen_never_nm"], 50.0, places=9)
        self.assertAlmostEqual(d["rho_cl"], 0.8, places=9)
        self.assertAlmostEqual(d["rho_nb"], hertz_force_micro(0.05, 0.5, 22.06, 0.356) / p.f_rc_micro, places=9)
        self.assertEqual(d["omitted_repulsion_class"], "pure_bond_network")


if __name__ == "__main__":
    unittest.main(verbosity=2)
