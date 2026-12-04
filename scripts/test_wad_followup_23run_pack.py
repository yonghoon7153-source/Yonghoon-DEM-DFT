#!/usr/bin/env python3
"""Comprehensive offline regression, adversarial tamper, lock, and C-01 tests for carbon_peel_followup_23run_pack.py."""
from __future__ import annotations

import copy
import json
import os
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import carbon_peel_followup_23run_pack as pack
import carbon_peel_stage6b_fcr_sweep_run as s6b


# ---------------------------------------------------------------------------
# Synthetic LAMMPS Artifact Generators (100% schema-faithful, zero LAMMPS binary)
# ---------------------------------------------------------------------------
def _make_bond_dump_text(rows: list[tuple[int, int, int]]) -> str:
    hdr = (
        "ITEM: TIMESTEP\n0\n"
        f"ITEM: NUMBER OF ENTRIES\n{len(rows)}\n"
        "ITEM: BOX BOUNDS pp pp ff\n0.0 2.0\n0.0 2.0\n-0.25 4.0\n"
        "ITEM: ENTRIES index c_bprop[1] c_bprop[2] c_bprop[3]\n"
    )
    body = "".join(f"{i} {bt} {a1} {a2}\n" for i, (bt, a1, a2) in enumerate(rows, 1))
    return hdr + body


def _make_pairs_dump_text(step: int, n_inter: int, dist_inter: float = 0.190) -> str:
    """Create a valid LAMMPS local pairs dump with n_inter (type1=1, type2=2) touching pairs + 2 intra pairs."""
    rows: list[str] = []
    idx = 1
    for k in range(n_inter):
        rows.append(f"{idx} {k + 1} {200 + k} 1 2 {dist_inter:.6f} 12.5")
        idx += 1
    rows.append(f"{idx} 1 2 1 1 0.245000 5.0")
    idx += 1
    rows.append(f"{idx} 200 201 2 2 0.135000 4.0")
    return (
        f"ITEM: TIMESTEP\n{step}\n"
        f"ITEM: NUMBER OF ENTRIES\n{len(rows)}\n"
        "ITEM: BOX BOUNDS pp pp ff\n0.0 2.0\n0.0 2.0\n-0.25 4.0\n"
        "ITEM: ENTRIES index c_ploc[1] c_ploc[2] c_ploc[3] c_ploc[4] c_pdat[1] c_pdat[2]\n"
        + "\n".join(rows)
        + "\n"
    )


def _make_atoms_key_dump_text(dz_grip: float, n_agc: int, n_agc_up: int, n_cnf: int = 20, n_cnf_dn: int = 20) -> str:
    """Create a 2-frame atoms_key.dump giving exact frac_agc_up = n_agc_up/n_agc & frac_cnf_dn = n_cnf_dn/n_cnf."""
    thresh = 0.5 * max(dz_grip, 0.05)
    n_tot = n_cnf + n_agc
    f0 = [
        "ITEM: TIMESTEP\n0\n"
        f"ITEM: NUMBER OF ATOMS\n{n_tot}\n"
        "ITEM: BOX BOUNDS pp pp ff\n0.0 2.0\n0.0 2.0\n-0.25 4.0\n"
        "ITEM: ATOMS id type x y z"
    ]
    f1 = [
        "ITEM: TIMESTEP\n1000\n"
        f"ITEM: NUMBER OF ATOMS\n{n_tot}\n"
        "ITEM: BOX BOUNDS pp pp ff\n0.0 2.0\n0.0 2.0\n-0.25 4.0\n"
        "ITEM: ATOMS id type x y z"
    ]
    for i in range(1, n_cnf + 1):
        z0 = 0.5
        dz = 0.0 if i <= n_cnf_dn else (thresh + 0.10)
        f0.append(f"{i} 1 0.5 0.5 {z0:.6f}")
        f1.append(f"{i} 1 0.5 0.5 {z0 + dz:.6f}")
    for j in range(1, n_agc + 1):
        aid = n_cnf + j
        z0 = 1.8
        dz = (thresh + 0.15) if j <= n_agc_up else 0.0
        f0.append(f"{aid} 2 0.5 0.5 {z0:.6f}")
        f1.append(f"{aid} 2 0.5 0.5 {z0 + dz:.6f}")
    return "\n".join(f0) + "\n" + "\n".join(f1) + "\n"


def _make_pull_trace_text(peak_sigma_MPa: float, end_sigma_MPa: float, n_steps: int = 20, end_disp: float = 0.60) -> str:
    """Create a valid Mode-B pull_trace.txt (A_app = 4 um^2 => F_nN = sigma_MPa * 4000)."""
    lines = ["step time_us disp_band_um disp_grip_um F_top_nN F_bot_nN ke"]
    peak_i = n_steps // 3
    for i in range(n_steps + 1):
        st = i * 200
        t_us = st * 5.0e-6
        dg = end_disp * (i / n_steps)
        db = 0.8 * dg
        if i == 0:
            sig = 0.0
        elif i <= peak_i:
            sig = peak_sigma_MPa * (i / peak_i)
        else:
            frac = (i - peak_i) / max(1, n_steps - peak_i)
            sig = peak_sigma_MPa * (1.0 - frac) + end_sigma_MPa * frac
        f_top = sig * 4000.0
        f_bot = f_top * 0.995
        lines.append(f"{st} {t_us:.8f} {db:.7f} {dg:.7f} {f_top:.6f} {f_bot:.6f} 0.001000")
    return "\n".join(lines) + "\n"


def _make_shear_trace_text(mode_tag: str, max_disp: float, tau_peak: float = 0.92, end_tau: float = 0.07) -> str:
    """Create a valid 9-column Stage 8 shear_trace.txt."""
    lines = ["step time_us ux_um uz_um Fx_top_nN Fz_top_nN Fx_bot_nN Fz_bot_nN ke"]
    n_pts = 40
    for i in range(n_pts + 1):
        st = i * 200
        t_us = st * 5.0e-6
        frac = i / n_pts
        if mode_tag == "mix45":
            ux = max_disp * 0.70710678 * frac
            uz = ux
            sig = (0.45 * (1.0 - frac)) if i > 0 else 0.0
            tau = (0.48 * (1.0 - frac)) if i > 0 else 0.0
            if i == n_pts:
                sig = 0.0005
                tau = 0.0005
        else:
            ux = max_disp * frac
            uz = 0.35 * frac
            if i == 0:
                tau = 0.0
            elif i <= 8:
                tau = tau_peak * (i / 8.0)
            elif frac < 0.75:
                f2 = (frac - 8.0 / n_pts) / max(1e-6, 0.75 - 8.0 / n_pts)
                tau = tau_peak * (1.0 - f2) + end_tau * f2
            else:
                tau = end_tau
            sig = 0.02 * tau_peak * (1.0 if i % 2 == 0 else -1.0) if i > 0 else 0.0
        fx = tau * 4000.0
        fz = sig * 4000.0
        lines.append(f"{st} {t_us:.8f} {ux:.6f} {uz:.6f} {fx:.6f} {fz:.6f} {fx:.6f} {fz:.6f} 0.001")
    return "\n".join(lines) + "\n"


def _build_mock_lammps_runner(call_counter: list[str], sleep_s: float = 0.0):
    """Return a drop-in replacement for pack._run_lammps_with_deadline that emits realistic outputs."""
    full_bonds = [(1, 100 + i, 101 + i) for i in range(120)] + [(2, 1 + i, 50 + i) for i in range(28)]

    def _fake_run(lmp_bin: str, deck_filename: str, cwd: Path, deadline_monotonic: float | None):
        if sleep_s > 0.0:
            time.sleep(sleep_s)
        if deadline_monotonic is not None and time.monotonic() >= deadline_monotonic:
            return -9, "", "timeout", sleep_s, True

        deck_txt = (cwd / deck_filename).read_text(encoding="utf-8")
        call_counter.append(f"{cwd.name}:{deck_filename}")

        if deck_filename == "in.shear":
            # Track 8B1_EXT
            is_mix45 = "move linear 0.03535534" in deck_txt or "ftot_now" in deck_txt
            mode_tag = "mix45" if is_mix45 else "mode2_freez"
            max_disp = 1.60 if is_mix45 else 0.80
            tr_txt = _make_shear_trace_text(mode_tag, max_disp=max_disp)
            (cwd / "shear_trace.txt").write_text(tr_txt, encoding="utf-8", newline="\n")
            last = tr_txt.splitlines()[-1].split()
            ux_end, uz_end, fx_end, fz_end = last[2], last[3], last[4], last[5]
            stdout = "\n".join(
                [
                    "STATE_FORM Ptop=148.5 Pbot=147.9 ztop=2.45",
                    "STATE_OPER Ptop=20.1 Pbot=19.9 ztop=2.55",
                    "STATE_GRIP ngrip=835 z_p95=2.82 z_raw_max=2.91 z_cut=2.57 z_hi=2.97",
                    "STATE_ZERO z_agc_top=2.82 z_cnf_top=1.55 ke=0.002 Pbot=0.0001",
                    f"STATE_DONE ux={ux_end} uz={uz_end} Fx={fx_end} Fz={fz_end}",
                ]
            ) + "\n"
            return 0, stdout, "", 0.02, False

        # Track 6C vs Track 7C
        is_6c = "bonds_after_form.dump" in deck_txt
        if is_6c:
            is_pouch = "Phase 0a (Pouch)" in deck_txt
            if is_pouch:
                p_form, p_oper, sig_pk, end_sig = 0.98, 0.98, 0.28, 0.0005
                b_after = full_bonds
                n_up, n_cnf_dn = 98, 20
            else:
                p_form, p_oper = 146.2, 20.1
                # Determine F_cr scale from bond_coeff 2 line
                if "4.800000e+03" in deck_txt:  # 4x
                    sig_pk, end_sig, b_after, n_up, n_cnf_dn = 0.62, 0.0008, full_bonds, 68, 20
                elif "2.400000e+03" in deck_txt:  # 2x
                    sig_pk, end_sig, b_after, n_up, n_cnf_dn = 0.52, 0.0008, full_bonds[:-15], 72, 20
                else:  # 1x
                    sig_pk, end_sig, b_after, n_up, n_cnf_dn = 0.21, 0.0005, full_bonds[:-35], 95, 8
            (cwd / "bonds_init.dump").write_text(_make_bond_dump_text(full_bonds), encoding="utf-8", newline="\n")
            for st_name in ("after_form", "after_oper", "after_unload", "end_peel"):
                (cwd / f"bonds_{st_name}.dump").write_text(_make_bond_dump_text(b_after), encoding="utf-8", newline="\n")
            (cwd / "pull_trace.txt").write_text(_make_pull_trace_text(sig_pk, end_sig), encoding="utf-8", newline="\n")
            (cwd / "pairs_peak_comp.dump").write_text(_make_pairs_dump_text(0, 40, 0.185), encoding="utf-8", newline="\n")
            p0 = _make_pairs_dump_text(0, 30, 0.192)
            p1 = _make_pairs_dump_text(4000, 18, 0.193)
            (cwd / "pairs_step0.dump").write_text(p0, encoding="utf-8", newline="\n")
            (cwd / "pairs.dump").write_text(p0 + p1, encoding="utf-8", newline="\n")
            (cwd / "atoms_key.dump").write_text(
                _make_atoms_key_dump_text(0.60, n_agc=100, n_agc_up=n_up, n_cnf=20, n_cnf_dn=n_cnf_dn),
                encoding="utf-8",
                newline="\n",
            )
            stdout = "\n".join(
                [
                    f"STATE_BONDS_INIT nb={len(full_bonds)}",
                    f"STATE_FORM Ptop={p_form + 0.1:.3f} Pbot={p_form - 0.1:.3f} ztop=2.50",
                    f"STATE_BONDS_AFTER_FORM nb={len(b_after)}",
                    f"STATE_OPER Ptop={p_oper + 0.05:.3f} Pbot={p_oper - 0.05:.3f} ztop=2.55",
                    f"STATE_BONDS_AFTER_OPER nb={len(b_after)}",
                    "STATE_GRIP ngrip=612 z_raw_max=2.85 z_cut=2.60",
                    f"STATE_ZERO z_agc_top=2.85 z_cnf_top=1.50 z_int=1.40 ke=0.001 Pbot=0.0002 nb={len(b_after)}",
                    f"STATE_BONDS_AFTER_UNLOAD nb={len(b_after)}",
                    f"STATE_BONDS_END_PEEL nb={len(b_after)}",
                ]
            ) + "\n"
            return 0, stdout, "", 0.02, False

        # Track 7C
        p_tgt = 35.0
        for cand_p in (20.0, 25.0, 30.0, 35.0):
            if f"B2 P_lam={cand_p:.1f} MPa" in deck_txt:
                p_tgt = cand_p
                break
        # Transition cleanly between 25 (f_up=0.86) and 30 (f_up=0.72)
        n_up = 88 if p_tgt <= 20.0 else (85 if p_tgt <= 25.0 else (72 if p_tgt <= 30.0 else 68))
        sig_pk = 0.61 if p_tgt <= 25.0 else 0.58
        (cwd / "pull_trace.txt").write_text(_make_pull_trace_text(sig_pk, 0.0005), encoding="utf-8", newline="\n")
        (cwd / "pairs_peak_comp.dump").write_text(_make_pairs_dump_text(0, 35, 0.188), encoding="utf-8", newline="\n")
        p0 = _make_pairs_dump_text(0, 28, 0.192)
        p1 = _make_pairs_dump_text(4000, 20, 0.193)
        (cwd / "pairs.dump").write_text(p0 + p1, encoding="utf-8", newline="\n")
        (cwd / "atoms_key.dump").write_text(
            _make_atoms_key_dump_text(0.60, n_agc=100, n_agc_up=n_up, n_cnf=20, n_cnf_dn=20),
            encoding="utf-8",
            newline="\n",
        )
        p_act = p_tgt * 0.99
        stdout = "\n".join(
            [
                "STATE_BONDS_INIT nb=136",
                f"STATE_FORM Ptop={p_act + 0.1:.4f} Pbot={p_act - 0.1:.4f} ztop=2.60",
                f"STATE_OPER Ptop={p_act + 0.1:.4f} Pbot={p_act - 0.1:.4f} ztop=2.60",
                "STATE_GRIP ngrip=740 z_p95=2.84 z_raw_max=2.92 z_cut=2.59 z_hi=2.99",
                "STATE_ZERO z_agc_top=2.84 z_cnf_top=1.55 z_int=1.45 ke=0.001 Pbot=0.0001 nb=136",
                "STATE_BONDS_END nb=136",
            ]
        ) + "\n"
        return 0, stdout, "", 0.02, False

    return _fake_run


def _write_fake_nw_caches(nw_dir: Path) -> None:
    """Create valid settled nonwoven caches (using real canonical s101 file + deterministic s202/s303)."""
    nw_dir.mkdir(parents=True, exist_ok=True)
    real_s101 = pack.REPO_ROOT / pack.DEFAULT_NW_S101_REL
    (nw_dir / "_settled_nonwoven_cnf_s101.json").write_bytes(real_s101.read_bytes())
    for sd in (202, 303):
        nw0 = dict(pack.s6.build_nonwoven_initial_cnf(seed=sd))
        nw0["bot_grip_ids"] = list(range(1, 25))
        nw0["n_cross_bonds"] = 20
        nw0["settled_height_um"] = 1.63
        (nw_dir / f"_settled_nonwoven_cnf_s{sd}.json").write_text(json.dumps(nw0) + "\n", encoding="utf-8")


def _refresh_arm_artifact_hashes(arm_dir: Path, rec: dict[str, Any]) -> None:
    """Recompute artifact_sha256s in receipt.json (simulates an attacker updating hashes after tampering!)."""
    art_sha: dict[str, str] = {}
    for fp in sorted(arm_dir.rglob("*"), key=lambda x: x.relative_to(arm_dir).as_posix()):
        if fp.is_file() and fp.name != "receipt.json":
            art_sha[fp.relative_to(arm_dir).as_posix()] = pack._sha256_file(fp)
    rec["artifact_sha256s"] = art_sha
    (arm_dir / "receipt.json").write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")


class TestWadFollowup23RunPack(unittest.TestCase):
    def test_01_spec_matrix_isolation_and_check_only(self) -> None:
        specs = pack.build_followup_23run_specs()
        self.assertEqual(len(specs), 23)
        self.assertEqual(len({s["case_id"] for s in specs}), 23)
        # Longest-first: TRACK_8B1_EXT 3 runs at slots 0..2
        self.assertEqual([s["track_id"] for s in specs[:3]], [pack.TRACK_8B1] * 3)
        self.assertEqual(sum(1 for s in specs if s["track_id"] == pack.TRACK_7C), 12)
        self.assertEqual(sum(1 for s in specs if s["track_id"] == pack.TRACK_6C), 8)
        self.assertEqual(sum(1 for s in specs if s["track_id"] == pack.TRACK_8B1), 3)
        # Hard Hertz cap & track isolation tags
        for sp in specs:
            self.assertLessEqual(float(sp["P_form_MPa"]), 150.0)
            if sp["track_id"] == pack.TRACK_7C:
                self.assertTrue(sp["p95_grip"])
                self.assertEqual(sp["min_ngrip"], 300)
                self.assertEqual(sp["max_disp_um"], 1.40)
            elif sp["track_id"] == pack.TRACK_6C:
                self.assertIn(sp["seed"], (202, 303))
                self.assertIn(sp["condition_tag"], pack.CONDITIONS_6C)
                self.assertEqual(sp["min_ngrip"], 100)
            else:
                self.assertEqual(sp["study_status"], "EXPLORATORY_POST_STRUCTURAL_HOLD")
                self.assertEqual(sp["prereg_b1_disposition"], "STRUCTURAL_HOLD_FINAL")
                self.assertTrue(sp["p95_grip"])
                self.assertEqual(sp["min_ngrip"], 300)
        chk = pack.run_check_only(qualify_lmp=False, lmp_bin="lmp_serial")
        self.assertEqual(chk["status"], "PASS")
        self.assertEqual(chk["n_specs_total"], 23)
        self.assertEqual(chk["production_steps_run"], 0)
        self.assertEqual(chk["canonical_nw_s101_sha256"], pack.CANONICAL_NW_S101_SHA256)

    def test_02_track_7c_c01_bracketing_greyzone_nonmonotone_and_truncation(self) -> None:
        def _arm(sd: int, pf: float, f_up: float, brk: str, *, p_act: float | None = None, trunc: bool = False, f_cnf: float = 1.0) -> dict[str, Any]:
            return {
                "case_id": f"S7C_plam{int(pf)}_B_s{sd}_p95",
                "seed": sd,
                "P_fab_target_MPa": pf,
                "P_fab_actual_MPa": pf * 0.99 if p_act is None else p_act,
                "Pbot_after_unload_MPa": 0.0001,
                "grip_method": "z_p95_binary_search_ngrip_ge_300",
                "n_top_grip": 720,
                "truncated": trunc,
                "break_location": brk,
                "frac_agc_moved_up_exact": f_up,
                "frac_cnf_stayed_bot_exact": f_cnf,
                "interfacial_contact_loss_frac": 0.25,
                "sigma_max_MPa": 0.60,
                "end_sigma_MPa": 0.02 if trunc else 0.001,
                "closing_stress_pct": 3.33 if trunc else 0.17,
                "G_dem_J_m2": 0.032,
                "G_dem_grip_J_m2": 0.080,
                "dup_steps": 0,
                "nonfinite_count": 0,
                "exact_dR_step0": {"A_real_over_A_app_exact_dR": 0.035},
                "exact_dR_peak_comp": {"p95_delta_over_R_all": 0.18, "max_delta_over_R_all": 0.42},
            }

        # s101: clean strict 5 MPa bracket [25, 30]
        # s202: historical 0.80224 grey-zone at 20 MPa -> UNBRACKETED_GREY_ZONE_ENDPOINT!
        # s303: interior grey-zone at 25 MPa (exact boundary 0.78!) -> WIDENED_BRACKET_DUE_TO_GREY_ZONE [20, 30]
        arms = [
            _arm(101, 20.0, 0.88, "mixed"),
            _arm(101, 25.0, 0.84, "mixed"),
            _arm(101, 30.0, 0.73, "intralayer_AgC"),
            _arm(101, 35.0, 0.69, "intralayer_AgC"),
            _arm(202, 20.0, 0.80224, "mixed"),
            _arm(202, 25.0, 0.74, "intralayer_AgC"),
            _arm(202, 30.0, 0.71, "intralayer_AgC"),
            _arm(202, 35.0, 0.68, "intralayer_AgC"),
            _arm(303, 20.0, 0.86, "mixed"),
            _arm(303, 25.0, 0.78, "intralayer_AgC"),  # exact closed lower grey-zone boundary!
            _arm(303, 30.0, 0.72, "intralayer_AgC"),
            _arm(303, 35.0, 0.67, "intralayer_AgC"),
        ]
        ev = pack.evaluate_track_7c({a["case_id"]: a for a in arms})
        self.assertEqual(ev["per_seed"]["s101"]["status"], "STRICT_5MPa_BRACKET_QUALIFIED")
        self.assertEqual(ev["per_seed"]["s101"]["bracket_nominal_MPa"], [25.0, 30.0])
        self.assertEqual(ev["per_seed"]["s101"]["bracket_half_width_nominal_MPa"], 2.5)
        self.assertEqual(
            ev["per_seed"]["s101"]["half_width_semantics"],
            "BRACKETING_INTERVAL_HALF_WIDTH_ONLY_NOT_CI_OR_ESTIMATION_ERROR",
        )
        self.assertEqual(ev["per_seed"]["s202"]["status"], "UNBRACKETED_GREY_ZONE_ENDPOINT")
        self.assertIsNone(ev["per_seed"]["s202"]["bracket_nominal_MPa"])
        self.assertEqual(ev["per_seed"]["s202"]["grey_zone_pressures_MPa"], [20.0])
        self.assertEqual(ev["per_seed"]["s303"]["status"], "WIDENED_BRACKET_DUE_TO_GREY_ZONE")
        self.assertEqual(ev["per_seed"]["s303"]["bracket_nominal_MPa"], [20.0, 30.0])
        self.assertFalse(ev["per_seed"]["s303"]["strict_5mpa_bracket_achieved"])
        # Because s202 is unbracketed, 3-seed envelope MUST be None!
        self.assertIsNone(ev["three_seed_bracket_envelope_nominal_MPa"])

        # Non-monotone reversal, truncated arm, and out-of-tolerance pressure MUST all yield bracket=None
        nonmono = [
            _arm(101, 20.0, 0.88, "mixed"),
            _arm(101, 25.0, 0.72, "intralayer_AgC"),
            _arm(101, 30.0, 0.85, "mixed"),
            _arm(101, 35.0, 0.69, "intralayer_AgC"),
        ]
        ev_nm = pack.evaluate_track_7c({a["case_id"]: a for a in nonmono})
        self.assertEqual(ev_nm["per_seed"]["s101"]["status"], "NON_MONOTONE_OR_UNCLASSIFIABLE")
        self.assertIsNone(ev_nm["per_seed"]["s101"]["bracket_nominal_MPa"])

        trunc_ladder = [
            _arm(101, 20.0, 0.88, "mixed", trunc=True),
            _arm(101, 25.0, 0.85, "mixed"),
            _arm(101, 30.0, 0.72, "intralayer_AgC"),
            _arm(101, 35.0, 0.69, "intralayer_AgC"),
        ]
        ev_tr = pack.evaluate_track_7c({a["case_id"]: a for a in trunc_ladder})
        self.assertEqual(ev_tr["per_seed"]["s101"]["status"], "INCOMPLETE_OR_INVALID_LADDER")
        self.assertIsNone(ev_tr["per_seed"]["s101"]["arms"][0]["G_dem_J_m2_untruncated"])
        self.assertEqual(ev_tr["per_seed"]["s101"]["arms"][0]["G_dem_J_m2_observed"], 0.032)

        bad_p = [
            _arm(101, 20.0, 0.88, "mixed", p_act=23.0),
            _arm(101, 25.0, 0.85, "mixed"),
            _arm(101, 30.0, 0.72, "intralayer_AgC"),
            _arm(101, 35.0, 0.69, "intralayer_AgC"),
        ]
        ev_bp = pack.evaluate_track_7c({a["case_id"]: a for a in bad_p})
        self.assertEqual(ev_bp["per_seed"]["s101"]["status"], "INCOMPLETE_OR_INVALID_LADDER")

    def test_03_track_6c_missing_marker_and_dump_rejected_on_resume_and_analyze(self) -> None:
        """Codex C-01 / R2-6B03 explicit requirement: missing marker or dump MUST stay None & be rejected on resume."""
        with tempfile.TemporaryDirectory(prefix="wad23_t03_") as td:
            out_dir = Path(td) / "out"
            calls: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls)):
                rc = pack.main(
                    [
                        "--mode", "run-all",
                        "--out-dir", str(out_dir),
                        "--tracks", pack.TRACK_6C,
                        "--workers", "2",
                        "--skip-lmp-qualify",
                        "--confirm-design-go",
                    ]
                )
            self.assertEqual(rc, 0)
            self.assertEqual(len(calls), 8)
            # Subset run MUST NOT write canonical summary!
            self.assertFalse((out_dir / pack.CANONICAL_SUMMARY_NAME).exists())
            sub_sum = json.loads((out_dir / "wad_followup_subset_track_6c_multiseed_summary.json").read_text(encoding="utf-8"))
            t6 = sub_sum["evaluation"]["track_6c_multiseed"]
            self.assertEqual(t6["n_verified_arms"], 8)
            self.assertEqual(t6["historical_s101_record"]["s6_vs_s6b_p1_repro"]["stage6_broken_total"], 43)
            self.assertEqual(t6["historical_s101_record"]["s6b_p2_strict_2x_history"]["mold4x_ratio_vs_pouch"], 1.990141)
            self.assertEqual(t6["per_seed"]["s202"]["same_seed_pouch_denominator_case_id"], "S6C_fcr1x_pouch1_s202")
            self.assertTrue(t6["per_seed"]["s202"]["conditions"]["mold_4x"]["strict_gt_2p0x_met"])

            # Attack A: Remove STATE_BONDS_AFTER_FORM from engine_state_markers.txt AND refresh artifact_sha256s!
            cid_a = "S6C_fcr1x_mold20_s202"
            arm_a = out_dir / "arms" / cid_a
            rec_a = json.loads((arm_a / "receipt.json").read_text(encoding="utf-8"))
            m_txt = (arm_a / "engine_state_markers.txt").read_text(encoding="utf-8")
            m_stripped = "\n".join(ln for ln in m_txt.splitlines() if not ln.startswith("STATE_BONDS_AFTER_FORM")) + "\n"
            (arm_a / "engine_state_markers.txt").write_text(m_stripped, encoding="utf-8")
            _refresh_arm_artifact_hashes(arm_a, rec_a)

            # Attack B: Delete bonds_raw/bonds_after_oper.dump on another arm!
            cid_b = "S6C_fcr2x_all_mold20_s202"
            arm_b = out_dir / "arms" / cid_b
            (arm_b / "bonds_raw" / "bonds_after_oper.dump").unlink()

            # Attack C: Truncate bonds_raw/bonds_after_unload.dump to 0 bytes on a third arm!
            cid_c = "S6C_fcr4x_all_mold20_s303"
            arm_c = out_dir / "arms" / cid_c
            (arm_c / "bonds_raw" / "bonds_after_unload.dump").write_text("", encoding="utf-8")

            # 1) ANALYZE_ONLY MUST leave all 3 unverified with None live bond audits/stats!
            rc_an = pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir), "--tracks", pack.TRACK_6C])
            self.assertEqual(rc_an, 0)
            an = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            self.assertEqual(an["n_verified_arms"], 5)
            # Check Attack A: missing marker -> lammps_bonds_var=None, dump_matches_lammps=None, engine_marker_present=False!
            aud_a = an["unverified_diagnostics"][cid_a]["live_bond_stage_type_audit"]["stages"]["after_form"]
            self.assertIs(aud_a["engine_marker_present"], False)
            self.assertIsNone(aud_a["lammps_bonds_var"])
            self.assertIsNone(aud_a["dump_matches_lammps"])
            # Check Attack B: missing dump -> total=None, dump_matches=None, transition=None!
            aud_b = an["unverified_diagnostics"][cid_b]["live_bond_stage_type_audit"]
            self.assertIsNone(aud_b["stages"]["after_oper"]["total"])
            self.assertIsNone(aud_b["transitions"]["after_form_to_after_oper"]["broken_total"])
            # Check Attack C: 0-byte dump -> dump_parse_ok=False, total=None, vgcf_bond_stats post_comp=None!
            stats_c = an["unverified_diagnostics"][cid_c]["live_vgcf_bond_stats"]
            self.assertIsNone(stats_c["nbonds_vgcf_post_comp"])
            self.assertIsNone(stats_c["nbonds_broken_comp"])

            # 2) RUN_ALL resume MUST reject & quarantine ONLY those 3 corrupted arms and rerun ONLY 3 (reusing 5)!
            calls_resume: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls_resume)):
                rc2 = pack.main(
                    [
                        "--mode", "run-all",
                        "--out-dir", str(out_dir),
                        "--tracks", pack.TRACK_6C,
                        "--workers", "2",
                        "--skip-lmp-qualify",
                        "--confirm-design-go",
                    ]
                )
            self.assertEqual(rc2, 0)
            self.assertEqual(len(calls_resume), 3)
            q_dirs = list((out_dir / "_preserved_incomplete").iterdir())
            self.assertEqual(len(q_dirs), 3)

    def test_04_full_23run_canonical_idempotency_and_co_tamper_rejection(self) -> None:
        with tempfile.TemporaryDirectory(prefix="wad23_t04_") as td:
            out_dir = Path(td) / "out"
            nw_dir = Path(td) / "nw"
            _write_fake_nw_caches(nw_dir)

            # 0) Guard check: RUN_ALL without --confirm-design-go MUST fail rc=1 with 0 outputs
            rc_guard = pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--skip-lmp-qualify"])
            self.assertEqual(rc_guard, 1)
            self.assertFalse(out_dir.exists())

            # 1) Full 23-run canonical RUN_ALL
            calls: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls)):
                rc = pack.main(
                    [
                        "--mode", "run-all",
                        "--out-dir", str(out_dir),
                        "--nw-cache-dir", str(nw_dir),
                        "--workers", "4",
                        "--skip-lmp-qualify",
                        "--confirm-design-go",
                    ]
                )
            self.assertEqual(rc, 0)
            self.assertEqual(len(calls), 23)
            sum_p = out_dir / pack.CANONICAL_SUMMARY_NAME
            self.assertTrue(sum_p.is_file())
            self.assertTrue((out_dir / pack.CANONICAL_RECEIPT_NAME).is_file())
            self.assertTrue((out_dir / pack.CANONICAL_REPORT_NAME).is_file())
            summary = json.loads(sum_p.read_text(encoding="utf-8"))
            self.assertEqual(summary["status"], "COMPLETE")
            self.assertEqual(summary["n_verified_arms"], 23)
            self.assertEqual(summary["evaluation"]["track_7c_bridge"]["n_seeds_strict_5mpa_bracket_qualified"], 3)
            self.assertEqual(summary["evaluation"]["track_7c_bridge"]["three_seed_bracket_envelope_nominal_MPa"], [25.0, 30.0])

            # 2) Immediate second RUN_ALL executes 0 LAMMPS calls (100% verified reuse!)
            calls2: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls2)):
                rc2 = pack.main(
                    [
                        "--mode", "run-all",
                        "--out-dir", str(out_dir),
                        "--nw-cache-dir", str(nw_dir),
                        "--workers", "4",
                        "--skip-lmp-qualify",
                        "--confirm-design-go",
                    ]
                )
            self.assertEqual(rc2, 0)
            self.assertEqual(len(calls2), 0)
            orig_summary_bytes = sum_p.read_bytes()

            # 3) Adversarial co-tampering (update BOTH receipt.json AND artifact_sha256s!) on 5 distinct vectors:
            #    (a) 7C sigma_max_MPa tampered in receipt
            arm_t1 = out_dir / "arms" / "S7C_plam25_B_s101_p95"
            r1 = json.loads((arm_t1 / "receipt.json").read_text(encoding="utf-8"))
            r1["sigma_max_MPa"] = 9.99999
            _refresh_arm_artifact_hashes(arm_t1, r1)

            #    (b) 7C break_location & frac_agc_moved_up_exact tampered in receipt
            arm_t2 = out_dir / "arms" / "S7C_plam30_B_s101_p95"
            r2 = json.loads((arm_t2 / "receipt.json").read_text(encoding="utf-8"))
            r2["break_location"] = "mixed"
            r2["frac_agc_moved_up_exact"] = 0.91
            _refresh_arm_artifact_hashes(arm_t2, r2)

            #    (c) 7C P_fab_target_MPa metadata tampered in receipt (keeping spec_sha256 unchanged!)
            arm_t3 = out_dir / "arms" / "S7C_plam20_B_s202_p95"
            r3 = json.loads((arm_t3 / "receipt.json").read_text(encoding="utf-8"))
            r3["P_fab_target_MPa"] = 25.0
            _refresh_arm_artifact_hashes(arm_t3, r3)

            #    (d) 7C CSV last row n_contacts_interlayer tampered (while updating artifact_sha256s!)
            arm_t4 = out_dir / "arms" / "S7C_plam35_B_s303_p95"
            csv_p = arm_t4 / "peel_curve_S7C_plam35_B_s303_p95.csv"
            csv_lines = csv_p.read_text(encoding="utf-8").splitlines()
            cols = csv_lines[-1].split(",")
            cols[6] = "999"  # n_contacts_interlayer column
            csv_lines[-1] = ",".join(cols)
            csv_p.write_text("\n".join(csv_lines) + "\n", encoding="utf-8")
            r4 = json.loads((arm_t4 / "receipt.json").read_text(encoding="utf-8"))
            _refresh_arm_artifact_hashes(arm_t4, r4)

            #    (e) 8B1_EXT STATE_DONE ux mismatched vs shear_trace (and hashes refreshed!)
            arm_t5 = out_dir / "arms" / "S8_mix45_mold20_s101_v0p05_p95_ext"
            mp5 = arm_t5 / "engine_state_markers.txt"
            mp5.write_text(mp5.read_text(encoding="utf-8").replace("ux=1.131371", "ux=0.111111"), encoding="utf-8")
            r5 = json.loads((arm_t5 / "receipt.json").read_text(encoding="utf-8"))
            _refresh_arm_artifact_hashes(arm_t5, r5)

            # ANALYZE_ONLY MUST reject ALL 5 tampered arms AND leave canonical summary untouched!
            rc_an = pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir)])
            self.assertEqual(rc_an, 0)
            self.assertEqual(sum_p.read_bytes(), orig_summary_bytes)
            an = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            self.assertEqual(an["n_verified_arms"], 18)
            for bad_id in (
                "S7C_plam25_B_s101_p95",
                "S7C_plam30_B_s101_p95",
                "S7C_plam20_B_s202_p95",
                "S7C_plam35_B_s303_p95",
                "S8_mix45_mold20_s101_v0p05_p95_ext",
            ):
                self.assertIn(bad_id, an["unverified_diagnostics"])

            #    (f) Tampering nw_cache/_settled_nonwoven_cnf_s202.json MUST invalidate all s202 7C/8B1 arms!
            nw_202 = out_dir / "nw_cache" / "_settled_nonwoven_cnf_s202.json"
            nw_202.write_text(nw_202.read_text(encoding="utf-8") + " ", encoding="utf-8")
            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir)]), 0)
            an2 = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            for s202_id in ("S7C_plam25_B_s202_p95", "S7C_plam30_B_s202_p95", "S7C_plam35_B_s202_p95", "S8_mode2_freez_mold20_s202_v0p025_p95"):
                self.assertIn(s202_id, an2["unverified_diagnostics"])
                self.assertIn("nw_settled_sha256_mismatch", an2["unverified_diagnostics"][s202_id]["reasons"])

    def test_05_os_kernel_lock_live_contention_and_crash_recovery(self) -> None:
        with tempfile.TemporaryDirectory(prefix="wad23_t05_") as td:
            out_dir = Path(td) / "out"
            ready_file = Path(td) / "ready.flag"
            crash_file = Path(td) / "crash.flag"
            holder_code = f"""
import os, sys, time
from pathlib import Path
sys.path.insert(0, {str(SCRIPT_DIR)!r})
import carbon_peel_followup_23run_pack as pack
lk = pack.OutDirLock(Path({str(out_dir)!r}), "HOLDER")
lk.__enter__()
Path({str(ready_file)!r}).write_text("LOCKED", encoding="utf-8")
while not Path({str(crash_file)!r}).exists():
    time.sleep(0.05)
os._exit(67)
"""
            proc = subprocess.Popen([sys.executable, "-c", holder_code])
            try:
                t0 = time.monotonic()
                while not ready_file.exists():
                    if time.monotonic() - t0 > 10.0:
                        raise RuntimeError("Lock holder failed to signal ready")
                    time.sleep(0.05)

                # While live holder owns OS lock, BOTH ANALYZE_ONLY & RUN_ALL MUST fail rc=1!
                self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir)]), 1)
                self.assertFalse((out_dir / pack.OFFLINE_ANALYSIS_NAME).exists())
                self.assertEqual(
                    pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--skip-lmp-qualify", "--confirm-design-go"]),
                    1,
                )

                # Trigger abrupt os._exit(67) crash in holder (lockfile stays on disk!)
                crash_file.write_text("NOW", encoding="utf-8")
                rc_child = proc.wait(timeout=10.0)
                self.assertEqual(rc_child, 67)
                self.assertTrue((out_dir / pack.LOCK_FILENAME).is_file())

                # Next ANALYZE_ONLY MUST recover cleanly immediately (OS kernel released lock on crash!)
                self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir)]), 0)
                self.assertTrue((out_dir / pack.OFFLINE_ANALYSIS_NAME).is_file())
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()

    def test_06_time_limit_partial_recovery_and_stale_staging_quarantine(self) -> None:
        with tempfile.TemporaryDirectory(prefix="wad23_t06_") as td:
            out_dir = Path(td) / "out"
            stale = out_dir / ".staging" / "S6C_stale_leftover"
            stale.mkdir(parents=True)
            (stale / "partial.txt").write_text("half written", encoding="utf-8")

            calls: list[str] = []
            # Each arm sleeps 0.25s with workers=1 and limit-s=0.40s -> 1st completes, remaining time out -> rc=2!
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls, sleep_s=0.25)):
                rc = pack.main(
                    [
                        "--mode", "run-all",
                        "--out-dir", str(out_dir),
                        "--tracks", pack.TRACK_6C,
                        "--workers", "1",
                        "--limit-s", "0.40",
                        "--skip-lmp-qualify",
                        "--confirm-design-go",
                    ]
                )
            self.assertEqual(rc, 2)
            sub_sum = json.loads((out_dir / "wad_followup_subset_track_6c_multiseed_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(sub_sum["status"], "PARTIAL_TIME_LIMIT")
            self.assertGreaterEqual(sub_sum["n_verified_arms"], 1)
            self.assertLess(sub_sum["n_verified_arms"], 8)
            self.assertGreater(len(sub_sum["time_limited_arms"]), 0)
            # Stale staging dir MUST have been moved into _preserved_incomplete!
            self.assertFalse(stale.exists())
            q_names = [p.name for p in (out_dir / "_preserved_incomplete").iterdir()]
            self.assertTrue(any("S6C_stale_leftover" in n for n in q_names))

    def test_07_prior_archive_order_independence_and_conflict_rejection(self) -> None:
        with tempfile.TemporaryDirectory(prefix="wad23_t07_") as td:
            tp = Path(td)
            out_dir = tp / "out"
            nw_dir = tp / "nw"
            _write_fake_nw_caches(nw_dir)

            # Produce verified 8B1_EXT arms so rate pairs exercise prior archive data
            calls: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls)):
                rc = pack.main(
                    [
                        "--mode", "run-all",
                        "--out-dir", str(out_dir),
                        "--nw-cache-dir", str(nw_dir),
                        "--tracks", pack.TRACK_8B1,
                        "--workers", "2",
                        "--skip-lmp-qualify",
                        "--confirm-design-go",
                    ]
                )
            self.assertEqual(rc, 0)

            rec_202 = {"case_id": "S8_mode2_freez_mold20_s202_v0p05_p95", "tau_max_MPa": 0.94153, "G_II_excess_protocol_J_m2": 0.106601}
            rec_303 = {"case_id": "S8_mode2_freez_mold20_s303_v0p05_p95", "tau_max_MPa": 0.95263, "G_II_excess_protocol_J_m2": 0.111643}
            j_a = tp / "_done_S8_mode2_freez_mold20_s202_v0p05_p95.json"
            j_a.write_text(json.dumps(rec_202, sort_keys=True) + "\n", encoding="utf-8")
            t_b = tp / "prior_b.tar.gz"
            with tarfile.open(t_b, "w:gz") as tf:
                p_sum = tp / "stage8_b1_multiseed_pack_summary.json"
                p_sum.write_text(json.dumps({"cases": [rec_202, rec_303]}, sort_keys=True) + "\n", encoding="utf-8")
                tf.add(p_sum, arcname="out_stage8_b1/stage8_b1_multiseed_pack_summary.json")

            # Order [j_a, t_b] vs [t_b, j_a] MUST give identical evaluation!
            self.assertEqual(
                pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir), "--prior-archive", str(j_a), "--prior-archive", str(t_b)]),
                0,
            )
            ev1 = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))["evaluation"]
            self.assertIn("s202", ev1["track_8b1_ext_exploratory"]["optional_same_seed_rate_pairs_from_prior_archive"])
            self.assertIn("s303", ev1["track_8b1_ext_exploratory"]["optional_same_seed_rate_pairs_from_prior_archive"])

            self.assertEqual(
                pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir), "--prior-archive", str(t_b), "--prior-archive", str(j_a)]),
                0,
            )
            ev2 = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))["evaluation"]
            self.assertEqual(ev1, ev2)

            # Conflicting bytes for same case_id MUST fail rc=1 in BOTH orders and write ZERO offline file!
            (out_dir / pack.OFFLINE_ANALYSIS_NAME).unlink()
            j_bad = tp / "conflict.json"
            rec_202_bad = dict(rec_202, tau_max_MPa=0.50000)
            j_bad.write_text(json.dumps(rec_202_bad, sort_keys=True) + "\n", encoding="utf-8")
            for pair in ([str(j_bad), str(t_b)], [str(t_b), str(j_bad)]):
                rc_c = pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir), "--prior-archive", pair[0], "--prior-archive", pair[1]])
                self.assertEqual(rc_c, 1)
                self.assertFalse((out_dir / pack.OFFLINE_ANALYSIS_NAME).exists())

    def test_08_qualify_lammps_binary_pass_and_fail(self) -> None:
        with self.assertRaises(RuntimeError):
            pack.qualify_lammps_binary("/nonexistent/path/to/lmp_serial")

        with tempfile.TemporaryDirectory(prefix="wad23_t08_") as td:
            tp = Path(td)
            if os.name == "nt":
                fake_ok = tp / "fake_lmp_ok.cmd"
                fake_ok.write_text(
                    "@echo off\r\n"
                    "if \"%1\"==\"-help\" (\r\n"
                    "  echo Large-scale Atomic/Molecular Massively Parallel Simulator - 2 Aug 2023\r\n"
                    "  exit /b 0\r\n"
                    ")\r\n"
                    "(\r\n"
                    "  echo ITEM: TIMESTEP\r\n"
                    "  echo 0\r\n"
                    "  echo ITEM: NUMBER OF ENTRIES\r\n"
                    "  echo 1\r\n"
                    "  echo ITEM: BOX BOUNDS pp pp ff\r\n"
                    "  echo 0 2\r\n"
                    "  echo 0 2\r\n"
                    "  echo -0.25 4\r\n"
                    "  echo ITEM: ENTRIES index c_bprop[1] c_bprop[2] c_bprop[3]\r\n"
                    "  echo 1 1 1 2\r\n"
                    ") > bonds_qual.dump\r\n"
                    "echo STATE_QUAL_BONDS nb=1\r\n"
                    "exit /b 0\r\n",
                    encoding="utf-8",
                )
                fake_bad = tp / "fake_lmp_bad.cmd"
                fake_bad.write_text("@echo off\r\necho missing bpm\r\nexit /b 0\r\n", encoding="utf-8")
            else:
                fake_ok = tp / "fake_lmp_ok.sh"
                fake_ok.write_text(
                    "#!/bin/sh\n"
                    "if [ \"$1\" = \"-help\" ]; then echo 'Large-scale Atomic/Molecular Massively Parallel Simulator - 2 Aug 2023'; exit 0; fi\n"
                    "cat <<'EOF' > bonds_qual.dump\n"
                    "ITEM: TIMESTEP\n0\nITEM: NUMBER OF ENTRIES\n1\nITEM: BOX BOUNDS pp pp ff\n0 2\n0 2\n-0.25 4\n"
                    "ITEM: ENTRIES index c_bprop[1] c_bprop[2] c_bprop[3]\n1 1 1 2\nEOF\n"
                    "echo 'STATE_QUAL_BONDS nb=1'\n"
                    "exit 0\n",
                    encoding="utf-8",
                    newline="\n",
                )
                fake_ok.chmod(fake_ok.stat().st_mode | stat.S_IEXEC)
                fake_bad = tp / "fake_lmp_bad.sh"
                fake_bad.write_text("#!/bin/sh\necho 'missing bpm'\nexit 0\n", encoding="utf-8", newline="\n")
                fake_bad.chmod(fake_bad.stat().st_mode | stat.S_IEXEC)

            q = pack.qualify_lammps_binary(str(fake_ok))
            self.assertTrue(q["qualified"])
            self.assertEqual(q["production_steps_run"], 0)
            self.assertEqual(len(q["lammps_bin_sha256"]), 64)

            with self.assertRaises(RuntimeError):
                pack.qualify_lammps_binary(str(fake_bad))


if __name__ == "__main__":
    unittest.main()
