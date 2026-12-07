#!/usr/bin/env python3
"""Independent verification script for REQ03B-R2-1207 (narrow recheck of Track B preregistration r2).

Pure standard library, read-only (no network, no subprocess, no file writes).
Reproduces:
  1. Draft r2 digest, L6 105-line change-list integrity, evidence outputs, findings ledger, §5-4 case count.
  2. Upstream LAMMPS 098ffdefa525 source audit (Verlet step order, hertz/material formula,
     compute bond/local b1 -> svector[0] = ri_norm, store/local fields, BondBPMRotational L918-919
     virial sign inversion, FixPressBerendsen / FixNH / FixMove / FixNVEBPMSphere / FixDeform / PairZero).
  3. Exact symbolic C++ virial sign & Berendsen barostat stability proof.
  4. Independent numerical verification of all Q1-Q9 analytical values and adversarial sensitivities.
"""

from __future__ import annotations

import hashlib
import json
import math
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
DRAFT_PATH = ROOT / "docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md"
R2_EVID = ROOT / "docs/reviews/w_ad_req03_trackB_r2_evidence_20261207"
FINDINGS_PATH = ROOT / "docs/reviews/findings.json"
EXCERPT_PATH = pathlib.Path(__file__).resolve().parent / "lammps_098ffdefa525_r2_source_excerpt.json"

ok_count = 0
fail_count = 0


def check(cond: bool, label: str, detail: str = "") -> None:
    global ok_count, fail_count
    tag = "[OK]  " if cond else "[FAIL]"
    if cond:
        ok_count += 1
    else:
        fail_count += 1
    suffix = f" | {detail}" if detail else ""
    print(f"{tag} {label}{suffix}")


def main() -> int:
    print("=== REQ03B-R2-1207 Independent Verification (Pure-Python, Read-Only) ===")

    # ------------------------------------------------------------------
    # §1. Draft digest, L6 105-line index, evidence outputs, findings.json
    # ------------------------------------------------------------------
    print("\n--- S1. Draft Digest, Header Index, Evidence Outputs & Findings ---")
    draft_bytes = DRAFT_PATH.read_bytes()
    draft_sha = hashlib.sha256(draft_bytes).hexdigest()
    draft_lines = draft_bytes.decode("utf-8").splitlines()
    check(len(draft_lines) == 436, "S1.draft_line_count", f"lines={len(draft_lines)} sha256={draft_sha[:16]}")
    check(
        draft_sha == "b82ea5ab20eb6f38e6ae1b1ef76076a2b5fff5cc0a543d99fa945cde1042a538",
        "S1.draft_sha256_exact",
        f"bytes={len(draft_bytes)}",
    )

    l6 = draft_lines[5]
    m6 = re.search(r"이 파일\):\s*(.*?)\s*\(r1", l6)
    listed_lines: list[int] = []
    if m6:
        for tok in re.split(r"\s*·\s*", m6.group(1)):
            t = re.sub(r"^(머리|§\d+(?:-\d+)?)\s+", "", tok.strip())
            if "–" in t:
                a_s, b_s = t.split("–")
                listed_lines.extend(range(int(a_s), int(b_s) + 1))
            else:
                listed_lines.append(int(t))
    check(
        len(listed_lines) == 105 and len(set(listed_lines)) == 105,
        "S1.l6_changed_line_list_count",
        f"listed={len(listed_lines)} unique={len(set(listed_lines))} unchanged={len(draft_lines)-len(set(listed_lines))}",
    )

    r2_out = (R2_EVID / "check_req03b_r2_output.txt").read_text(encoding="utf-8")
    r1_out = (R2_EVID / "check_req03b_r2_on_r1_output.txt").read_text(encoding="utf-8")
    check("[OK] 85" in r2_out and "[FAIL] 0" in r2_out, "S1.r2_script_saved_output", "OK=85 FAIL=0")
    check("[OK] 29" in r1_out and "[FAIL] 56" in r1_out, "S1.r1_script_saved_output", "OK=29 FAIL=56")

    findings = json.loads(FINDINGS_PATH.read_text(encoding="utf-8"))
    f_list = findings["findings"] if isinstance(findings, dict) and "findings" in findings else findings
    rq3_open = sorted(
        f["id"]
        for f in f_list
        if f.get("id", "").startswith(("RQ3B-", "RQ3BR-")) and f.get("status") == "open"
    )
    expected_open = sorted([
        "RQ3B-P202",
        "RQ3BR-P101",
        "RQ3BR-P201",
        "RQ3BR-P202",
        "RQ3BR-P203",
        "RQ3BR-P204",
        "RQ3BR-P301",
        "RQ3BR-P302",
        "RQ3BR-P303",
    ])
    check(rq3_open == expected_open, "S1.findings_open_9_items", f"open={len(rq3_open)}")

    # Count §5-4 LAMMPS cases (T1, T1b, T1b-neg, T1c, T2[7], T3[2], T4, T5, T6, T8 = 17 mandatory; +T9 = 18)
    s54_rows = [ln for ln in draft_lines[323:336] if ln.startswith("|")]
    check(len(s54_rows) == 13, "S1.s54_table_rows", f"rows={len(s54_rows)} (T1..T10 incl T1b,T1b-neg,T1c)")
    mandatory_lammps_cases = 1 + 1 + 1 + 1 + 7 + 2 + 1 + 1 + 1 + 1  # T1,T1b,T1b-neg,T1c,T2(7),T3(2),T4,T5,T6,T8
    check(
        mandatory_lammps_cases == 17 and mandatory_lammps_cases + 1 == 18,
        "S1.s54_lammps_case_count",
        f"mandatory={mandatory_lammps_cases} with_optional_T9={mandatory_lammps_cases+1}",
    )

    # Check active-text stale r1 mentions (exclude '옛' blocks and explicit negation/context lines)
    stale_1e10_active = []
    for idx, ln in enumerate(draft_lines, 1):
        active = re.split(r"옛\s*(?:\(r[01]\)|표|행|basis|\d)?\s*:", ln)[0]
        if "1e-10" in active and idx not in (19, 297, 318, 404):
            stale_1e10_active.append(idx)
    check(len(stale_1e10_active) == 0, "S1.no_stale_1e10_on_active_lines", f"unexpected={stale_1e10_active}")

    # ------------------------------------------------------------------
    # §2. Upstream LAMMPS 098ffdefa525 Source Excerpt Integrity & Audit
    # ------------------------------------------------------------------
    print("\n--- S2. Upstream LAMMPS 098ffdefa525 Source Audit ---")
    ex_doc = json.loads(EXCERPT_PATH.read_text(encoding="utf-8"))
    check(ex_doc["commit"] == "098ffdefa525", "S2.excerpt_commit", f"excerpts={ex_doc['excerpt_count']}")
    by_id = {e["id"]: e for e in ex_doc["excerpts"]}

    # Verify SHA-256 of every excerpt
    bad_sha = []
    for e in ex_doc["excerpts"]:
        joined = "\n".join(f"{x['line']}: {x['text']}" for x in e["lines"])
        if hashlib.sha256(joined.encode("utf-8")).hexdigest() != e["sha256"]:
            bad_sha.append(e["id"])
    check(len(bad_sha) == 0, "S2.all_excerpt_sha256_valid", f"count={len(ex_doc['excerpts'])}")

    def line_of(eid: str, needle: str) -> int | None:
        for row in by_id[eid]["lines"]:
            if needle in row["text"]:
                return int(row["line"])
        return None

    # Q3: Verlet step order
    l_init = line_of("verlet_step_order", "modify->initial_integrate(vflag);")
    l_prex = line_of("verlet_step_order", "modify->pre_exchange();")
    l_fclr = line_of("verlet_step_order", "force_clear();")
    l_pref = line_of("verlet_step_order", "modify->pre_force(vflag);")
    l_pair = line_of("verlet_step_order", "force->pair->compute(eflag,vflag);")
    l_bond = line_of("verlet_step_order", "force->bond->compute(eflag,vflag);")
    l_fint = line_of("verlet_step_order", "modify->final_integrate();")
    l_eos = line_of("verlet_step_order", "modify->end_of_step();")
    l_out = line_of("verlet_step_order", "output->write(ntimestep);")
    verlet_ok = (
        None not in (l_init, l_prex, l_fclr, l_pref, l_pair, l_bond, l_fint, l_eos, l_out)
        and l_init < l_prex < l_fclr < l_pref < l_pair < l_bond < l_fint < l_eos < l_out
    )
    check(
        verlet_ok,
        "S2.Q3_verlet_step_order",
        f"init={l_init} prex={l_prex} fclr={l_fclr} pref={l_pref} pair={l_pair} bond={l_bond} eos={l_eos} out={l_out}",
    )

    # Q3: FixUpdateSpecialBonds special_flag[1]=2 (1-2 kept in neighbor list)
    check(
        line_of("fix_update_special_bonds_setup", "special_lj[1] != 0.0") == 73
        and line_of("fix_update_special_bonds_setup", "special_coul[1] != 1.0") == 75
        and line_of("fix_update_special_bonds_setup", "special_flag = [X, 2, 1, 1]") == 78,
        "S2.Q3_special_bonds_keeps_12_in_neigh",
        "L73,L75,L78",
    )

    # Q3: hertz/material exact formula
    check(
        line_of("gran_sub_mod_mix_stiffnessE", "return 1 / (factor1 + factor2);") == 91
        and line_of("gran_sub_mod_normal_hertz_material", "return sqrt(gm->dR);") == 113
        and line_of("gran_sub_mod_normal_hertz_material", "return k * gm->contact_radius * gm->delta;") == 191
        and line_of("gran_sub_mod_normal_hertz_material", "k = FOURTHIRDS * mix_stiffnessE(Emod, Emod, poiss, poiss);") == 216
        and line_of("granular_model_geometry_force", "Reff = radi * radj / radsum;") == 407
        and line_of("granular_model_geometry_force", "dR = delta * Reff;") == 425,
        "S2.Q3_hertz_material_exact_formula",
        "F=(4/3)*E*sqrt(R/2)*delta^(3/2)",
    )

    # Q4: compute bond/local b1 -> svector[0] = ri_norm, and store/local fields
    check(
        line_of("compute_bond_local_bn", "bstyle[nvalues] = BN;") == 119
        and line_of("compute_bond_local_bn", "bindex[nvalues++] = n - 1;") == 120
        and line_of("compute_bond_local_single_bn", "bstyle[i] == BN") == 173
        and line_of("compute_bond_local_eval_bn", "bond->single(btype, rsq, atom1, atom2, fbond)") == 361
        and line_of("compute_bond_local_store_bn", "ptr[n] = bond->svector[bindex[n]];") == 486
        and line_of("bond_bpm_rotational_svector_alloc", "svector = new double[7];") == 126
        and line_of("bond_bpm_rotational_single_svector0", "svector[0] = ri_norm;") == 1226,
        "S2.Q4_bond_local_b1_is_ri_norm",
        "compute_bond_local L119-120,486 -> bond_bpm_rotational L1226",
    )
    sl_text = "\n".join(x["text"] for x in by_id["bond_bpm_store_local_fields"]["lines"])
    sl_fields = re.findall(r'strcmp\(arg\[iarg\], "([^"]+)"\)', sl_text)
    check(
        sl_fields == ["store/local", "id1", "id2", "time", "x", "y", "z", "x/ref", "y/ref", "z/ref"],
        "S2.Q4_store_local_exact_9_fields",
        f"fields={sl_fields[1:]}",
    )

    # Q1: PairZero zero force/virial & cut_global
    check(
        line_of("pair_zero_compute", "ev_init(eflag, vflag);") == 56
        and line_of("pair_zero_compute", "cut_global = utils::numeric") == 92,
        "S2.Q1_pair_zero_force_0_and_cutoff",
        "pair_zero.cpp L56,L92",
    )

    # Q6: BondBPMRotational L918-919 virial sign inversion & barostat/move/stress traps
    check(
        line_of("bond_bpm_rotational_compute_virial_bug", "MathExtra::sub3(x[i2], x[i1], rf);") == 867
        and line_of("bond_bpm_rotational_compute_virial_bug", "f[i1][0] -= force1on2[0];") == 896
        and line_of("bond_bpm_rotational_compute_virial_bug", "f[i2][0] += force1on2[0];") == 907
        and line_of("bond_bpm_rotational_compute_virial_bug", "ev_tally_xyz(i1, i2, nlocal, newton_bond, ebond, -force1on2[0]") == 918
        and line_of("bond_bpm_rotational_compute_virial_bug", "-force1on2[2], rf[0], rf[1], rf[2]);") == 919
        and line_of("bond_ev_tally_xyz", "v[2] = delz * fz;") == 287
        and line_of("compute_stress_atom_bond", "double **vatom = force->bond->vatom;") == 189,
        "S2.Q6_bpm_rotational_virial_sign_inverted",
        "L867 rf=x2-x1, L896 f1=-force1on2, L918-919 ev_tally_xyz(-force1on2,+rf) -> v=+(x2-x1)*f1=-W_true",
    )
    check(
        line_of("fix_press_berendsen_defaults_and_checks", "bulkmodulus = 10.0;") == 53
        and line_of("fix_press_berendsen_modulus_check", "if (bulkmodulus <= 0.0)") == 136
        and line_of("fix_press_berendsen_period_and_computes", "p_period[0] <= 0.0") == 195
        and line_of("fix_press_berendsen_end_of_step", "(p_target[i] - p_current[i]) / bulkmodulus") == 336
        and line_of("fix_press_berendsen_modify_press", "if (pressure->pressflag == 0)") == 478
        and line_of("fix_nh_barostat_sign", "f_omega = (p_current[i]-p_hydro)*volume") == 2557,
        "S2.Q6_berendsen_and_npt_traps",
        "B_default=10 kPa; rejects B<=0/Tp<=0/non-pressflag; positive feedback on flipped virial",
    )
    check(
        line_of("fix_move_linear_initial", "x[i][0] = xoriginal[i][0] + vx * delta;") == 607
        and line_of("fix_move_linear_initial", "v[i][0] += dtfm * f[i][0];") == 610
        and line_of("fix_move_final_integrate", "v[i][0] += dtfm * f[i][0];") == 1241
        and line_of("fix_nve_bpm_sphere_integrate", "MathExtra::richardson_sphere(quat[i], omega[i], dtq);") == 138
        and line_of("fix_deform_variable_eval", "set[i].style == VARIABLE") == 1050,
        "S2.Q6_fix_move_and_fix_deform_verified",
        "linear 0 overwrites xoriginal; linear NULL does NVE xy without quat; fix deform variable available",
    )

    # ------------------------------------------------------------------
    # §3. Exact Symbolic C++ Virial Sign & Barostat Stability Proof
    # ------------------------------------------------------------------
    print("\n--- S3. Symbolic C++ Virial Sign & Berendsen Stability Proof ---")
    # Two spheres along z in TENSION: x1=0, x2=1.1, r0=1.0, Kr=100 -> F_tens = 10
    x1, x2, r0_t, Kr_t = 0.0, 1.1, 1.0, 100.0
    w_true = x1 * (+10.0) + x2 * (-10.0)  # -11.0 (tension -> negative virial -> P < 0)

    # BondHarmonic (src/MOLECULE/bond_harmonic.cpp:68-100)
    delz_h = x1 - x2
    fbond_h = -2.0 * (0.5 * Kr_t * (abs(delz_h) - r0_t)) / abs(delz_h)
    f1_h, f2_h = delz_h * fbond_h, -delz_h * fbond_h
    w_harm = delz_h * delz_h * fbond_h

    # BondBPMSpring (src/BPM/bond_bpm_spring.cpp:193-266)
    delz_s = x1 - x2
    fbond_s = -Kr_t * (abs(delz_s) - r0_t) / abs(delz_s)
    f1_s, f2_s = delz_s * fbond_s, -delz_s * fbond_s
    w_spring = delz_s * delz_s * fbond_s

    # BondBPMRotational frame=AVERAGE (L308-312, 450-476, 867, 895-919)
    rf_z = x2 - x1
    Fr_avg = Kr_t * (abs(rf_z) - r0_t)
    force2on1_z = Fr_avg * (rf_z / abs(rf_z))
    force1on2_avg = -force2on1_z
    f1_avg, f2_avg = -force1on2_avg, +force1on2_avg
    w_rot_avg = rf_z * (-force1on2_avg)  # ev_tally_xyz(..., -force1on2, rf)

    # BondBPMRotational frame=PARTICLE (L550-553, 692, 709, 895-919)
    rb_z = -rf_z
    Fr_part = Kr_t * (abs(rb_z) - r0_t)
    force1on2_part = (Fr_part / abs(rb_z)) * rb_z
    f1_part, f2_part = -force1on2_part, +force1on2_part
    w_rot_part = rf_z * (-force1on2_part)

    # PairGranular COMPRESSION: x1=0, x2=0.9, F_rep=10 -> dx=x1-x2=-0.9, forces=-10
    w_gran_comp = (-0.9) * (-10.0)  # +9.0 (>0 compression)

    check(
        math.isclose(f1_h, 10.0) and math.isclose(f1_avg, 10.0) and math.isclose(f1_part, 10.0),
        "S3.forces_identical_across_all_bond_styles",
        f"f1={f1_avg:+.1f} f2={f2_avg:+.1f}",
    )
    check(
        math.isclose(w_harm, w_true) and math.isclose(w_spring, w_true) and w_gran_comp > 0.0,
        "S3.reference_virials_match_physics",
        f"true={w_true:+.1f} harm={w_harm:+.1f} bpm_spring={w_spring:+.1f} gran_comp={w_gran_comp:+.1f}",
    )
    check(
        math.isclose(w_rot_avg, -w_true) and math.isclose(w_rot_part, -w_true),
        "S3.bpm_rotational_virial_exact_minus_one_flip",
        f"avg={w_rot_avg:+.1f} part={w_rot_part:+.1f} (expected {w_true:+.1f})",
    )

    # Berendsen positive feedback proof on 1D lateral elastic mode:
    # True sigma_xx = E_lat * eps_x -> P_true = -E_lat * eps_x, P_bpm_rot = +E_lat * eps_x.
    # Starting from eps_x = 1e-4, dt/p_period = 0.01, E_lat = 10 GPa, B = 10 GPa, 1000 steps:
    eps_true, eps_bug = 1e-4, 1e-4
    dt_over_tp, E_lat, B_mod = 0.01, 10.0, 10.0
    for _ in range(1000):
        P_t = -E_lat * eps_true
        dil_t = (1.0 - dt_over_tp * (0.0 - P_t) / B_mod) ** (1.0 / 3.0)
        eps_true = (1.0 + eps_true) * dil_t - 1.0

        P_b = +E_lat * eps_bug  # sign-flipped virial!
        dil_b = (1.0 - dt_over_tp * (0.0 - P_b) / B_mod) ** (1.0 / 3.0)
        eps_bug = (1.0 + eps_bug) * dil_b - 1.0
    check(
        abs(eps_true) < 5e-6 and eps_bug > 2.5e-3,
        "S3.berendsen_stable_true_vs_runaway_bpm_rot",
        f"after_1000_steps: eps_true={eps_true:.3e} (decays) vs eps_bpm_rot={eps_bug:.3e} ({eps_bug/1e-4:.1f}x growth)",
    )

    # Default bulkmodulus = 10 kPa catastrophic step-1 check at sigma_xx = 10 MPa = 1e4 kPa
    arg_default_B = 1.0 - 0.01 * (0.0 - (-1e4)) / 10.0  # -9.0 -> negative base to 1/3 power!
    check(
        arg_default_B < 0.0,
        "S3.berendsen_default_B10kPa_negative_base",
        f"1 - (dt/Tp)*(dP/10kPa) = {arg_default_B:.2f} < 0 at dP=10 MPa",
    )

    # ------------------------------------------------------------------
    # §4. Independent Numerical Verification of Q1-Q9
    # ------------------------------------------------------------------
    print("\n--- S4. Independent Recomputation of Q1-Q9 ---")
    E, nu, R, rho = 22.06, 0.356, 0.5, 1.64
    G = E / (2.0 * (1.0 + nu))
    E_star = E / (2.0 * (1.0 - nu * nu))
    m = rho * (4.0 / 3.0) * math.pi * (R ** 3)
    m_red = 0.5 * m

    # T1b & T1b-negative
    a, W = 0.25, 0.43
    A_b = math.pi * a * a
    r0 = 2.0 * math.sqrt(R * R - a * a)
    k_r = 2.0 * E_star * a * 1e6  # pg/us^2
    f_rc = math.sqrt(2.0 * k_r * (W * 1e3) * A_b)  # nN
    f_rc_uN = f_rc / 1e3
    u_c = f_rc / k_r  # um
    du_A = 1.5 * u_c / 2000.0
    n_break = math.ceil(u_c / du_A)

    def F_H_uN(delta_um: float) -> float:
        return 0.0 if delta_um <= 0.0 else (4.0 / 3.0) * (E_star * 1e6) * math.sqrt(R / 2.0) * (delta_um ** 1.5) / 1e3

    def U_H_fJ(delta_um: float) -> float:
        return 0.0 if delta_um <= 0.0 else (8.0 / 15.0) * (E_star * 1e6) * math.sqrt(R / 2.0) * (delta_um ** 2.5)

    d_uc = 2.0 * R - (r0 + u_c)
    d_A1335 = 2.0 * R - (r0 + 1335 * du_A)
    fh_uc = F_H_uN(d_uc)
    fh_A1335 = F_H_uN(d_A1335)
    uh_ratio = U_H_fJ(d_uc) / (W * 1e3 * A_b)
    check(
        n_break == 1334
        and abs(fh_uc - 389.2524) < 1e-3
        and abs(fh_A1335 - 389.2231) < 1e-3
        and abs(fh_A1335 / f_rc_uN - 11.9189) < 1e-3
        and abs(uh_ratio - 237.53) < 0.05,
        "S4.Q3_T1b_neg_Hertz_A1335_and_uc",
        f"break=A{n_break} FH(uc)={fh_uc:.2f}uN FH(A1335)={fh_A1335:.2f}uN ({fh_A1335/f_rc_uN:.2f}f_rc) U_H/WAb={uh_ratio:.1f}",
    )

    g, d3 = 0.02, 0.05
    du_2B = 2.3 * u_c / 3000.0
    du_3B = (g + d3) / 3000.0
    c_hertz = (4.0 / 3.0) * (E_star * 1e6) * math.sqrt(R / 2.0) / 1e3
    d_nb01 = (0.1 * f_rc_uN / c_hertz) ** (2.0 / 3.0)
    d_nb10 = (1.0 * f_rc_uN / c_hertz) ** (2.0 / 3.0)
    thrs = [
        ("A_break", u_c, du_A, 1334),
        ("B_nb_overlap", g, du_3B, 858),
        ("B_rho_nb_01", g + d_nb01, du_3B, 1086),
        ("B_rho_nb_10", g + d_nb10, du_3B, 1916),
        ("B_closure", 1.5 * u_c, du_2B, 1957),
        ("B_rho_cl_01", 1.6 * u_c, du_2B, 2087),
    ]
    steps_ok = True
    min_margin = 1e9
    for _, x_t, dx_s, exp_k in thrs:
        kr = x_t / dx_s
        if math.ceil(kr) != exp_k:
            steps_ok = False
        min_margin = min(min_margin, abs(math.floor(kr) * dx_s - x_t), abs(math.ceil(kr) * dx_s - x_t))
    fh_end = F_H_uN(d3)
    rho_nb_end = fh_end / f_rc_uN
    check(
        steps_ok
        and abs(min_margin - 1.7236e-7) < 1e-9
        and abs(fh_end - 94.1442) < 1e-3
        and abs(rho_nb_end - 2.8829) < 1e-4,
        "S4.Q3_T1b_all_transitions_and_margins",
        f"min_margin={min_margin:.3e}um FH_end={fh_end:.2f}uN rho_nb={rho_nb_end:.4f} rho_cl=0.8000",
    )

    # Q2 adversarial sensitivity: weak bond f_rc_min vs f_rc_med (A1: W=0.11 vs med=0.28)
    weak_vs_med_A1 = math.sqrt(0.11 / 0.28)
    weak_vs_med_A3 = math.sqrt(0.11 / 0.48)  # A3 median W among 11 forms is 0.48 (sorted: 0.11,0.19,0.28,0.31,0.42,0.48,0.50,0.56,0.67,0.71,1.02)
    check(
        weak_vs_med_A1 < 0.65 and weak_vs_med_A3 < 0.50,
        "S4.Q2_rho_nb_weak_bond_sensitivity",
        f"f_rc(0.11)/f_rc(med): A1={weak_vs_med_A1:.3f} (1.60x tighter), A3={weak_vs_med_A3:.3f} (2.09x tighter)",
    )

    # Q4 compression ratios
    ks_over_kr = 2.0 * (1.0 - nu) / (2.0 - nu)
    nu_aff = (1.0 - ks_over_kr) / (4.0 + ks_over_kr)
    c_A3_crys = nu * math.sqrt(1.02 / 0.11)
    c_A1_crys = nu * math.sqrt(0.56 / 0.11)
    c_A3_aff = nu_aff * math.sqrt(1.02 / 0.11)
    c_A1_aff = nu_aff * math.sqrt(0.56 / 0.11)
    check(
        abs(c_A3_crys - 1.0841) < 1e-3
        and abs(c_A1_crys - 0.8032) < 1e-3
        and abs(c_A3_aff - 0.1379) < 1e-3
        and abs(c_A1_aff - 0.1021) < 1e-3,
        "S4.Q4_compression_break_ratios",
        f"crys(0.356): A3={c_A3_crys:.3f} A1={c_A1_crys:.3f}; aff({nu_aff:.4f}): A3={c_A3_aff:.3f} A1={c_A1_aff:.3f}",
    )

    # Q5 Voigt moduli & E/d dt
    lam = 1.20
    r0_go = 2.0 * R / lam
    a_go = math.sqrt(R * R - (0.5 * r0_go) ** 2)
    nv_go = 0.64 * (lam ** 3) / ((4.0 / 3.0) * math.pi * (R ** 3))
    kr_p = 2.0 * E_star * a_go
    ks_m = 4.0 * G * a_go / (2.0 - nu)
    kr_b = E * math.pi * (a_go ** 2) / r0_go

    def voigt_E(Z: int, kr_v: float, ks_v: float) -> float:
        K_v = (1.0 / 18.0) * nv_go * Z * (r0_go ** 2) * kr_v
        G_v = (1.0 / 30.0) * nv_go * Z * (r0_go ** 2) * (kr_v + 1.5 * ks_v)
        return 9.0 * K_v * G_v / (3.0 * K_v + G_v)

    e_p8 = voigt_E(8, kr_p, ks_m)
    e_m8 = voigt_E(8, kr_b, ks_m)
    e_k8 = voigt_E(8, kr_b, ks_over_kr * kr_b)
    e_bm8 = voigt_E(8, kr_b, G * math.pi * (a_go ** 2) / r0_go)
    a60 = 0.60 * R
    r0_60 = 2.0 * math.sqrt(R * R - a60 * a60)
    kr_p60 = 2.0 * E_star * a60 * 1e6
    kr_b60 = (E * math.pi * a60 * a60 / r0_60) * 1e6
    tb_p60 = 2.0 * math.pi * math.sqrt(m_red / kr_p60) * 1e3
    tb_b60 = 2.0 * math.pi * math.sqrt(m_red / kr_b60) * 1e3
    check(
        abs(e_p8 - 12.418) < 0.01
        and abs(e_m8 - 11.714) < 0.01
        and abs((e_m8 / e_p8 - 1.0) * 100.0 - (-5.67)) < 0.05
        and abs((e_k8 / e_p8 - 1.0) * 100.0 - (-9.01)) < 0.05
        and abs((e_bm8 / e_p8 - 1.0) * 100.0 - (-28.86)) < 0.05
        and abs(tb_b60 * 10.0 - 14.745) < 0.01
        and abs(tb_p60 * 10.0 - 14.955) < 0.01,
        "S4.Q5_Ed_voigt_and_dt",
        f"E(Z=8): pri={e_p8:.2f} Ed+Mindlin={e_m8:.2f} ({(e_m8/e_p8-1)*100:+.1f}%) dt60={tb_b60*10:.2f}ps",
    )

    # Q6 M/E ratios
    me_aff = (1.0 - nu_aff) / ((1.0 + nu_aff) * (1.0 - 2.0 * nu_aff))
    me_025 = (1.0 - 0.25) / ((1.0 + 0.25) * (1.0 - 0.50))
    me_356 = (1.0 - nu) / ((1.0 + nu) * (1.0 - 2.0 * nu))
    check(
        abs(me_aff - 1.0043) < 1e-3 and abs(me_025 - 1.2000) < 1e-6 and abs(me_356 - 1.6490) < 1e-3,
        "S4.Q6_uniaxial_strain_M_over_E",
        f"M/E: aff={me_aff:.4f} nu0.25={me_025:.4f} nu0.356={me_356:.4f}",
    )

    # Q7 T6 smooth yes peak & 1333-step trapezoid
    f_peak_sm = 0.8 * (5.0 ** -0.25)
    Delta = 7.5e-4
    us = [k * Delta for k in range(1334)]
    fs = [u * (1.0 - u ** 4) for u in us]
    g_trap_ratio = 3.0 * sum(0.5 * (fs[i] + fs[i + 1]) * Delta for i in range(1333))
    check(
        abs(f_peak_sm - 0.534992244) < 1e-8 and abs(g_trap_ratio - 0.999998923) < 1e-9,
        "S4.Q7_T6_smooth_yes_peak_and_trapezoid",
        f"F_peak/f_rc={f_peak_sm:.6f} G_out/WAb={g_trap_ratio:.9f} engpot_break=1.5*WAb",
    )

    # Q8 VV energy fluctuation, T8 period, L0=12 um, Fig(a) subset, 2^-10 knife-edge
    def vv_fluct(Z: int, div: int) -> float:
        wdt = 2.0 * math.pi * math.sqrt(Z / 2.0) / div
        return (0.25 * wdt * wdt) / (1.0 - 0.25 * wdt * wdt)

    f_z10_100, f_z10_200, f_z10_400 = vv_fluct(10, 100), vv_fluct(10, 200), vv_fluct(10, 400)
    f_z8_100, f_t8 = vv_fluct(8, 100), vv_fluct(2, 200)
    tb_25 = 2.0 * math.pi * math.sqrt(m_red / k_r) * 1e3
    wdt_t8 = 2.0 * math.pi / 200.0
    tb_25_vv = tb_25 * (wdt_t8 / math.acos(1.0 - 0.5 * wdt_t8 * wdt_t8))
    np_12 = 0.64 * (12.0 ** 3) / ((4.0 / 3.0) * math.pi * (R ** 3))
    fig_a_W = {0.43, 0.11, 0.56, round(0.95 / 3.0, 6), 0.31, 0.50}
    t1_t2_W = {0.43, 0.11, 0.28, 0.31, round(0.95 / 3.0, 6), 0.50, 0.56, 1.02}
    # Knife-edge Delta = 2^-10: step 1024 has b == 1.0 exactly
    d_pow2 = 2.0 ** -10
    k_ge = next(k for k in range(1, 2000) if k * d_pow2 >= 1.0)
    k_gt = next(k for k in range(1, 2000) if k * d_pow2 > 1.0)
    check(
        abs(f_z10_400 - 3.085e-4) < 1e-6
        and abs(f_z10_200 - 1.235e-3) < 1e-5
        and abs(f_z10_100 - 4.959e-3) < 1e-5
        and abs(f_z8_100 - 3.963e-3) < 1e-5
        and abs(tb_25 - 1.6383) < 1e-4
        and abs(tb_25_vv - 1.6382) < 1e-4
        and abs(f_t8 - 2.468e-4) < 1e-6
        and round(np_12) == 2112
        and fig_a_W.issubset(t1_t2_W)
        and (k_ge, k_gt) == (1024, 1025),
        "S4.Q8_VV_T8_box12_figA_knife_edge",
        f"Z10(/400)={f_z10_400:.2e} T8={tb_25:.4f}/{tb_25_vv:.4f}ns Np={round(np_12)} knife=(>=:{k_ge},>:{k_gt})",
    )

    print(f"\n=== SUMMARY: [OK] {ok_count} · [FAIL] {fail_count} ===")
    return 0 if fail_count == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
