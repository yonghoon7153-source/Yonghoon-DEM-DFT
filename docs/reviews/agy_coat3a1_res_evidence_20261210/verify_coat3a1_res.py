#!/usr/bin/env python3
"""Independent pure-arithmetic verification script for COAT3A1-RES-1210.

Primary R1-R5 checks do NOT import scripts/coating_mpm_stage3a.py.
An isolated subprocess at the end cross-checks evaluate_stage3a1_suite(receipts)
against docs/data/coating_stage3a1_20261210/stage3a1_summary.json.
Deterministic output (no wall-clock timings, no host paths).
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
SEAL_DIR = REPO_ROOT / "docs/data/coating_stage3a1_20261210"
S3A0_REF = REPO_ROOT / "docs/data/coating_stage3a0_20261207/A_C36_MU50_DT36/arm_receipt.json"
PREREG_PATH = REPO_ROOT / "docs/reviews/coating_stage3a1_prereg_draft_20261209.md"
SCRIPT_PATH = REPO_ROOT / "scripts/coating_mpm_stage3a.py"
HIT2_SH_PATH = REPO_ROOT / "docs/reviews/coating_stage3a1_hit2_20261209/s3a1_hit2.sh"

EXPECTED_PREREG_SHA256 = "30aa060d9703ba19634f8b19e0024d7aa56d27c594c469bf03f9e72c72f56968"
EXPECTED_SCRIPT_SHA256 = "4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2"

# Locked physical constants from prereg v2 & suyoung_u6_first_dev.py (no import of solver)
E_MOD = 1.0
NU = 0.45
RHO = 1.0
LAM = E_MOD * NU / ((1.0 + NU) * (1.0 - 2.0 * NU))
MU_LAME = E_MOD / (2.0 * (1.0 + NU))
C_P = math.sqrt((LAM + 2.0 * MU_LAME) / RHO)
R_SE = 0.03
D_SE = 2.0 * R_SE
SIGMA_Y = 0.04 * E_MOD
ALPHA_B = 0.2
DT36_CFL = 0.35 / (600.0 * C_P)

ARM_ORDER = [
    "S3A1_C36_MU50_W0_SC05",
    "S3A1_C36_MU50_W1e4_SC05",
    "S3A1_C36_MU50_W3e4_SC05",
    "S3A1_C36_MU50_W1e3_SC05",
    "S3A1_C36_MU50_W3e3_SC05",
    "S3A1_C36_MU50_W1e2_SC05",
    "S3A1_C36_MU50_W1e3_SC10",
    "S3A1_C36_MU50_W3e3_SC10",
    "S3A1_C18_MU50_W3e3_SC05",
    "S3A1_C24_MU50_W3e3_SC05",
    "S3A1_C24_MU50_W3e3_SC05_DT2",
]

# (cells, mu, w_star, sigma_c_over_sigma_y, n_sub, dt_base, n_boundary_expected)
LOCKED_SPECS = {
    "S3A1_C36_MU50_W0_SC05":       (36, 0.5, 0.0,    0.5, 1, DT36_CFL,       200),
    "S3A1_C36_MU50_W1e4_SC05":     (36, 0.5, 1.0e-4, 0.5, 3, DT36_CFL,       200),
    "S3A1_C36_MU50_W3e4_SC05":     (36, 0.5, 3.0e-4, 0.5, 2, DT36_CFL,       200),
    "S3A1_C36_MU50_W1e3_SC05":     (36, 0.5, 1.0e-3, 0.5, 1, DT36_CFL,       200),
    "S3A1_C36_MU50_W3e3_SC05":     (36, 0.5, 3.0e-3, 0.5, 1, DT36_CFL,       200),
    "S3A1_C36_MU50_W1e2_SC05":     (36, 0.5, 1.0e-2, 0.5, 1, DT36_CFL,       200),
    "S3A1_C36_MU50_W1e3_SC10":     (36, 0.5, 1.0e-3, 1.0, 2, DT36_CFL,       200),
    "S3A1_C36_MU50_W3e3_SC10":     (36, 0.5, 3.0e-3, 1.0, 1, DT36_CFL,       200),
    "S3A1_C18_MU50_W3e3_SC05":     (18, 0.5, 3.0e-3, 0.5, 1, DT36_CFL,       100),
    "S3A1_C24_MU50_W3e3_SC05":     (24, 0.5, 3.0e-3, 0.5, 1, DT36_CFL,       132),
    "S3A1_C24_MU50_W3e3_SC05_DT2": (24, 0.5, 3.0e-3, 0.5, 1, 0.5 * DT36_CFL, 132),
}

PRIMARY_LADDER = [
    "S3A1_C36_MU50_W0_SC05",
    "S3A1_C36_MU50_W1e4_SC05",
    "S3A1_C36_MU50_W3e4_SC05",
    "S3A1_C36_MU50_W1e3_SC05",
    "S3A1_C36_MU50_W3e3_SC05",
    "S3A1_C36_MU50_W1e2_SC05",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    assert "coating_mpm_stage3a" not in sys.modules
    print("=== COAT3A1-RES-1210 INDEPENDENT PURE-ARITHMETIC VERIFICATION ===")

    summary = json.loads((SEAL_DIR / "stage3a1_summary.json").read_text("utf-8"))
    env_hit2 = json.loads((SEAL_DIR / "env_hit2.json").read_text("utf-8"))
    readme_txt = (SEAL_DIR / "README.md").read_text("utf-8")
    arms = {
        json.loads(p.read_text("utf-8"))["arm_id"]: json.loads(p.read_text("utf-8"))
        for p in sorted(SEAL_DIR.glob("S3A1_*/arm_receipt.json"))
    }
    assert sorted(arms.keys()) == sorted(ARM_ORDER), "Arm ID set mismatch"

    # ---------------- R1: Integrity, Hygiene, Provenance ----------------
    print("\n[R1] INTEGRITY, HYGIENE, PROVENANCE")
    sha_lines = [
        l for l in (SEAL_DIR / "SHA256SUMS.txt").read_text("utf-8").splitlines() if l.strip()
    ]
    listed: dict[str, str] = {}
    for line in sha_lines:
        digest, rel = line.split("  ", 1)
        listed[rel] = digest
    actual_files = sorted(
        p.relative_to(SEAL_DIR).as_posix()
        for p in SEAL_DIR.rglob("*")
        if p.is_file() and p.name != "SHA256SUMS.txt"
    )
    unlisted = sorted(set(actual_files) - set(listed.keys()))
    missing = sorted(set(listed.keys()) - set(actual_files))
    sha_bad = [
        (rel, exp, sha256_file(SEAL_DIR / rel))
        for rel, exp in sorted(listed.items())
        if (SEAL_DIR / rel).exists() and sha256_file(SEAL_DIR / rel) != exp
    ]
    print(
        f"SHA256SUMS: listed={len(listed)} actual={len(actual_files)} "
        f"unlisted={len(unlisted)} missing={len(missing)} mismatches={len(sha_bad)}"
    )
    assert len(listed) == 14 and not unlisted and not missing and not sha_bad

    priv_re = re.compile(
        r"(?:[A-Za-z]:\\Users|/home/[a-zA-Z0-9_.-]+|/mnt/[a-z]/Users"
        r"|@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}|\b\d{1,3}(?:\.\d{1,3}){3}\b"
        r"|ssh\s+-p|\b(?:kgy|gabia|ibb)\.[a-z0-9.-]+)",
        re.IGNORECASE,
    )
    cr_files: list[str] = []
    bom_files: list[str] = []
    priv_hits: list[tuple[str, int, str]] = []
    for p in sorted(SEAL_DIR.rglob("*")):
        if not p.is_file():
            continue
        raw = p.read_bytes()
        rel = p.relative_to(SEAL_DIR).as_posix()
        if b"\r" in raw:
            cr_files.append(rel)
        if raw.startswith(b"\xef\xbb\xbf"):
            bom_files.append(rel)
        for lineno, line in enumerate(raw.decode("utf-8").splitlines(), 1):
            for m in priv_re.finditer(line):
                priv_hits.append((rel, lineno, m.group(0)))
    print(f"Hygiene: CR={len(cr_files)} BOM={len(bom_files)} priv_hits={len(priv_hits)}")
    assert not cr_files and not bom_files and not priv_hits

    prereg_sha = sha256_file(PREREG_PATH)
    script_sha = sha256_file(SCRIPT_PATH)
    print(f"Prereg sha256 match: {prereg_sha == EXPECTED_PREREG_SHA256} ({prereg_sha})")
    print(f"Script sha256 match: {script_sha == EXPECTED_SCRIPT_SHA256} ({script_sha})")
    assert prereg_sha == EXPECTED_PREREG_SHA256 and script_sha == EXPECTED_SCRIPT_SHA256

    prov = summary["provenance"]
    p7 = prov["pinned_7_sources"]
    ch = prov["code_hashes"]
    prov_all = list(p7.items()) + list(ch.items())
    prov_bad = [
        (rel, exp, sha256_file(REPO_ROOT / rel) if (REPO_ROOT / rel).exists() else "MISSING")
        for rel, exp in prov_all
        if (not (REPO_ROOT / rel).exists()) or sha256_file(REPO_ROOT / rel) != exp
    ]
    print(
        f"Provenance: pinned_7={len(p7)} code_hashes={len(ch)} "
        f"matched={len(prov_all) - len(prov_bad)}/{len(prov_all)} mismatches={len(prov_bad)}"
    )
    assert len(p7) == 7 and len(ch) == 10 and not prov_bad

    # Inspect s3a1_hit2.sh L293 self-hash bug & env_hit2.json
    sh_lines = HIT2_SH_PATH.read_text("utf-8").splitlines()
    l293 = sh_lines[292]
    l293_self_hash_bug = (
        "find . -type f" in l293 and "> SHA256SUMS.txt" in l293 and "! -name" not in l293
    )
    empty_sha256 = hashlib.sha256(b"").hexdigest()
    print(f"s3a1_hit2.sh L293 self_hash_bug={l293_self_hash_bug} (empty_sha256={empty_sha256})")
    print(
        f"env_hit2: cpu_count={env_hit2['cpu_count']} mem_total_gb={env_hit2['mem_total_gb']} "
        f"mem_avail_gb={env_hit2['mem_avail_gb_at_bundle']} git_head_sha={prov['git_head_sha']}"
    )

    # Check README L71 elapsed_s sum arithmetic (COAT3A1-RES-P3-01)
    exact_sum_s = sum(arms[a]["elapsed_s"] for a in ARM_ORDER)
    table_round_sum_s = sum(round(arms[a]["elapsed_s"], 1) for a in ARM_ORDER)
    wall_s = float(summary["wall_s"])
    eff_par = exact_sum_s / wall_s
    m_l71 = re.search(r"단팔 합 `([0-9,]+\.\d+) s` → 실효 병렬화 `([0-9.]+)×`", readme_txt)
    readme_sum_s = float(m_l71.group(1).replace(",", "")) if m_l71 else float("nan")
    readme_par = float(m_l71.group(2)) if m_l71 else float("nan")
    print(
        f"Elapsed sum check (COAT3A1-RES-P3-01): exact_sum={exact_sum_s:.3f} s "
        f"(table_round_sum={table_round_sum_s:.1f} s) wall_s={wall_s:.2f} s "
        f"eff_par={eff_par:.4f}x | README_L71=({readme_sum_s:.1f} s, {readme_par:.2f}x) "
        f"diff={exact_sum_s - readme_sum_s:+.3f} s"
    )

    # ---------------- R2: Independent Pure-Arithmetic 5-Gate Recomputation ----------------
    print("\n[R2] INDEPENDENT 5-GATE PURE-ARITHMETIC RECOMPUTATION")

    # G1-NEG
    r_w0 = arms["S3A1_C36_MU50_W0_SC05"]
    g1_neg_cat = r_w0["separation"]["outcome_category"]
    g1_neg_gth = bool(r_w0["gate_Gtheta"]["pass"])
    g1_neg_th = float(r_w0["theta_react_hold_free_end_deg"]["eps"])
    g1_neg = (g1_neg_cat in ("SEPARATED", "DOMAIN_EXIT")) and g1_neg_gth and (g1_neg_th == 0.0)
    assert g1_neg == summary["gates"]["G1-NEG"]
    print(f"G1-NEG: pass={g1_neg} cat={g1_neg_cat} gate_Gtheta={g1_neg_gth} theta_react_eps={g1_neg_th}")

    # G1-LEDGER
    g1_ledger = True
    ledger_diffs: list[tuple[str, str, object, object]] = []
    max_tcoh_err = 0.0
    max_tratio_err = 0.0
    max_ap_err = 0.0
    max_id_res_all = 0.0
    for aid in ARM_ORDER:
        r = arms[aid]
        ad = r["adhesion"]
        ls = r["ledger_summary"]
        c_exp, mu_exp, ws_exp, sc_rat_exp, nsub_exp, dt_base_exp, nb_exp = LOCKED_SPECS[aid]
        w_ad_exp = ws_exp * SIGMA_Y * D_SE
        sc_exp = sc_rat_exp * SIGMA_Y
        dt_eff_exp = dt_base_exp / nsub_exp
        a_p_exp = 2.0 * math.pi * R_SE / nb_exp
        max_ap_err = max(max_ap_err, abs(ad["A_p"] - a_p_exp))

        if ws_exp == 0.0:
            t_ratio_ok = ad["T_coh"] is None and ad["T_coh_over_dt_eff"] is None
        else:
            m_p = math.pi * (R_SE ** 2) / r["n_particles"]
            delta_c = 2.0 * w_ad_exp / sc_exp
            delta_0 = ALPHA_B * delta_c
            k_coh = a_p_exp * sc_exp / delta_0
            t_coh_exp = 2.0 * math.pi * math.sqrt(m_p / k_coh)
            tr_exp = t_coh_exp / dt_eff_exp
            max_tcoh_err = max(max_tcoh_err, abs(ad["T_coh"] - t_coh_exp))
            max_tratio_err = max(max_tratio_err, abs(ad["T_coh_over_dt_eff"] - tr_exp))
            t_ratio_ok = (
                ad["T_coh_over_dt_eff"] is not None
                and math.isfinite(ad["T_coh_over_dt_eff"])
                and ad["T_coh_over_dt_eff"] >= 20.0
            )

        spec_ok = (
            r["status"] == "COMPLETE"
            and r["cells"] == c_exp
            and abs(r["mu"] - mu_exp) <= 1e-12
            and abs(r["w_ad"] - w_ad_exp) <= 1e-15 * max(1.0, abs(w_ad_exp))
            and abs(r["sigma_c"] - sc_exp) <= 1e-15 * max(1.0, abs(sc_exp))
            and r["contact_mode"] == "legacy_node"
            and ad["n_sub"] == nsub_exp
            and ad["n_boundary"] == nb_exp
            and abs(r["dt_eff"] - dt_eff_exp) <= 1e-15 * max(1.0, abs(dt_eff_exp))
            and t_ratio_ok
        )

        max_wb = float(ls["max_w_b"])
        tol_pi = 0.01 * max_wb
        tol_proj = 1e-9 * max_wb
        max_pi = float(ls["max_Pi"])
        pos_sub = float(ls["sum_pos_subproj"])
        d_coh = float(ls["cum_D_coh"])
        id_res = float(ls["max_identity_rel_residual"])
        max_id_res_all = max(max_id_res_all, id_res)
        min_jbn = float(r["min_j_bn"])

        gl_ok = (
            math.isfinite(max_pi) and max_pi <= tol_pi
            and math.isfinite(pos_sub) and pos_sub <= tol_proj
            and bool(ls["d_xfer_sign_ok"])
            and bool(ls["d_pl_sign_ok"])
            and bool(ls["d_coh_sign_ok"]) and math.isfinite(d_coh) and d_coh >= 0.0
            and math.isfinite(id_res) and id_res <= 1e-12
        )
        jbn_ok = math.isfinite(min_jbn) and min_jbn >= 0.0
        arm_ok = spec_ok and gl_ok and jbn_ok
        g1_ledger = g1_ledger and arm_ok

        sd = summary["details"]["G1-LEDGER"][aid]
        sgl = sd["gate_GL"]
        for k, mine, theirs in (
            ("pass", arm_ok, sd["pass"]),
            ("min_j_bn_ok", jbn_ok, sd["min_j_bn_ok"]),
            ("spec_ok", spec_ok, sd["spec_ok"]),
            ("gl_pass", gl_ok, sgl["pass"]),
            ("max_Pi", max_pi, sgl["max_Pi"]),
            ("tol_pi", tol_pi, sgl["tol_pi"]),
            ("sum_pos_subproj", pos_sub, sgl["sum_pos_subproj"]),
            ("tol_proj", tol_proj, sgl["tol_proj"]),
            ("cum_D_coh", d_coh, sgl["cum_D_coh"]),
            ("id_res", id_res, sgl["max_identity_rel_residual"]),
        ):
            if isinstance(mine, bool):
                if mine != theirs:
                    ledger_diffs.append((aid, k, mine, theirs))
            elif abs(mine - theirs) > 1e-30 * max(1.0, abs(theirs)):
                ledger_diffs.append((aid, k, mine, theirs))
    assert g1_ledger == summary["gates"]["G1-LEDGER"] and not ledger_diffs
    print(
        f"G1-LEDGER: pass={g1_ledger} (11/11) diffs={len(ledger_diffs)} "
        f"max_id_res={max_id_res_all:.3e} max_Tcoh_err={max_tcoh_err:.2e} "
        f"max_Tratio_err={max_tratio_err:.2e} max_Ap_err={max_ap_err:.2e}"
    )

    # G1-SIGMA
    g1_sigma = True
    for tag in ("W1e3", "W3e3"):
        r05 = arms[f"S3A1_C36_MU50_{tag}_SC05"]
        r10 = arms[f"S3A1_C36_MU50_{tag}_SC10"]
        sc_ok = abs(r05["sigma_c"] - 0.02) <= 1e-12 and abs(r10["sigma_c"] - 0.04) <= 1e-12
        c05 = r05["separation"]["outcome_category"]
        c10 = r10["separation"]["outcome_category"]
        dth = abs(r10["theta_react_hold_free_end_deg"]["eps"] - r05["theta_react_hold_free_end_deg"]["eps"])
        ok_p = sc_ok and (c05 == c10) and (dth <= 2.0)
        g1_sigma = g1_sigma and ok_p
        sd = summary["details"]["G1-SIGMA"][tag]
        diff = abs(dth - sd["delta_theta_deg"])
        assert ok_p == sd["pass"] and diff == 0.0
        print(f"G1-SIGMA {tag}: pass={ok_p} cats=({c05},{c10}) |dth|={dth:.15f} diff={diff:.1e}")
    assert g1_sigma == summary["gates"]["G1-SIGMA"]

    # G1-H
    r24 = arms["S3A1_C24_MU50_W3e3_SC05"]
    r36 = arms["S3A1_C36_MU50_W3e3_SC05"]
    c24 = r24["separation"]["outcome_category"]
    c36 = r36["separation"]["outcome_category"]
    dth_h = abs(r36["theta_react_hold_free_end_deg"]["eps"] - r24["theta_react_hold_free_end_deg"]["eps"])
    g1_h = (c24 == c36) and (dth_h <= 3.0)
    sh = summary["details"]["G1-H"]
    assert g1_h == summary["gates"]["G1-H"] and abs(dth_h - sh["delta_theta_deg"]) == 0.0
    print(f"G1-H: pass={g1_h} cats=({c24},{c36}) |dth|={dth_h:.15f} diff=0.0e+00")

    # G1-MONO
    cats = [arms[a]["separation"]["outcome_category"] for a in PRIMARY_LADDER]
    seen_att = False
    cat_mono = True
    for c in cats:
        if c == "ATTACHED":
            seen_att = True
        elif seen_att:
            cat_mono = False
            break
    trans_obs = (cats[0] in ("SEPARATED", "DOMAIN_EXIT")) and ("ATTACHED" in cats[1:])
    mono_w = {}
    for wk in ("eps_half", "eps", "eps_double"):
        vals = [arms[a]["theta_react_hold_free_end_deg"][wk] for a in PRIMARY_LADDER]
        steps = [vals[i + 1] - vals[i] for i in range(len(vals) - 1)]
        mono_w[wk] = all(s >= -1.0 for s in steps)
        assert mono_w[wk] == summary["details"]["G1-MONO"]["monotonic_by_width"][wk]
        print(f"G1-MONO {wk:10s}: ok={mono_w[wk]} min_step={min(steps):+.6f} deg")
    g1_mono = all(mono_w.values()) and cat_mono and trans_obs
    assert g1_mono == summary["gates"]["G1-MONO"]
    verdict_indep = "3A1_PASS" if all([g1_neg, g1_ledger, g1_sigma, g1_h, g1_mono]) else "3A1_HOLD"
    assert verdict_indep == summary["verdict"]
    print(f"G1-MONO: pass={g1_mono} cats={cats} cat_mono={cat_mono} trans={trans_obs}")
    print(f"OVERALL PURE-ARITHMETIC VERDICT: {verdict_indep} (matches summary={summary['verdict']})")

    # ---------------- R3: W0 <-> 3A-0 Bit Match, Full-Rupture Work, 11-Arm Table ----------------
    print("\n[R3] W0 <-> 3A-0 BIT MATCH, FULL-RUPTURE D_COH, 11-ARM LAMBDA & README TABLE")
    s3a0 = json.loads(S3A0_REF.read_text("utf-8"))
    w0_keys = (
        "final_state_sha256", "I_pinch", "P_dwell", "L_c_jn", "L_c_theta", "P_bar_W",
        "delta_eq", "delta_eq_over_h", "e_tot_release_start", "ke_release_start",
        "ke_release_end", "max_ke", "sim_time", "steps_done", "final_shape",
    )
    w0_diffs = [k for k in w0_keys if r_w0[k] != s3a0[k]]
    sep_step_eq = r_w0["separation"]["separation_step"] == s3a0["separation"]["separation_step"]
    assert not w0_diffs and sep_step_eq
    print(
        f"W0 vs 3A-0 A_C36_MU50_DT36: exact_match=True ({len(w0_keys)+1}/{len(w0_keys)+1} fields) "
        f"final_state_sha256={r_w0['final_state_sha256']} sep_step={r_w0['separation']['separation_step']}"
    )

    for aid in ("S3A1_C36_MU50_W1e4_SC05", "S3A1_C36_MU50_W3e4_SC05"):
        r = arms[aid]
        n_rup = r["adhesion"]["ruptured_particles_end"]
        theory = n_rup * r["adhesion"]["A_p"] * r["w_ad"]
        d_coh = r["ledger_summary"]["cum_D_coh"]
        rel_err = abs(d_coh - theory) / theory
        print(
            f"Full-rupture {aid}: n_rup={n_rup} theory={theory:.15e} "
            f"cum_D_coh={d_coh:.15e} rel_err={rel_err:.3e}"
        )

    lam_diffs = []
    ke_pcts = []
    for aid in ARM_ORDER:
        r = arms[aid]
        etot = r["e_tot_release_start"]
        ljn = r["w_ad"] * r["L_c_jn"] / etot
        lth = r["w_ad"] * r["L_c_theta"] / etot
        lrat = r["L_c_theta"] / r["L_c_jn"]
        ke_pct = 100.0 * r["ke_release_start"] / etot
        ke_pcts.append((ke_pct, aid))
        sd = summary["details"]["lambda_dual"][aid]
        for k, mv in (("Lambda_jn", ljn), ("Lambda_theta", lth), ("L_c_theta_over_L_c_jn", lrat)):
            if abs(mv - sd[k]) != 0.0:
                lam_diffs.append((aid, k, mv, sd[k]))
    assert not lam_diffs
    ke_pcts.sort()
    print(
        f"lambda_dual 11-arm exact diffs vs summary: {len(lam_diffs)} | "
        f"ke_release_start/e_tot_release_start = {ke_pcts[0][0]:.4f}% ({ke_pcts[0][1]}) .. "
        f"{ke_pcts[-1][0]:.4f}% ({ke_pcts[-1][1]})"
    )

    # README §2 table cell-by-cell check (11 x 13 = 143 cells)
    table_rows = [l for l in readme_txt.splitlines() if l.startswith("| `S3A1_")]
    cell_mismatches = []
    for row in table_rows:
        cols = [c.strip() for c in row.strip("|").split("|")]
        aid = cols[0].strip("`")
        r = arms[aid]
        ad = r["adhesion"]
        ls = r["ledger_summary"]
        etot = r["e_tot_release_start"]
        ljn = r["w_ad"] * r["L_c_jn"] / etot
        lth = r["w_ad"] * r["L_c_theta"] / etot
        lrat = r["L_c_theta"] / r["L_c_jn"]
        th = r["theta_react_hold_free_end_deg"]
        comp = r["theta_react_hold_free_end_comp_only_deg"]["eps"]
        gap = r["theta_gap_hold_free_end_deg"]["eps"]
        tr = ad["T_coh_over_dt_eff"]
        tr_str = "∞" if tr is None else f"{tr:.2f}"
        lth_exp = f"**`{lth:.5f}`** (`{lrat:.4f}`)" if "**" in cols[7] else f"`{lth:.5f}` (`{lrat:.4f}`)"
        checks = {
            "cat": (cols[1].replace("*", "").strip("`"), r["separation"]["outcome_category"]),
            "sc": (cols[3], f"{ad['sigma_c_over_sigma_y']:.1f}"),
            "c": (cols[4], str(r["cells"])),
            "nsub_tr": (cols[5], f"`{ad['n_sub']}` (`{tr_str}`)"),
            "ljn": (cols[6].replace("*", "").strip("`"), f"{ljn:.5f}"),
            "lth_rat": (cols[7], lth_exp),
            "thr": (cols[8].strip("`"), f"{th['eps_half']:.2f} / {th['eps']:.2f} / {th['eps_double']:.2f}"),
            "comp": (cols[9].strip("`"), f"{comp:.2f}"),
            "gap": (cols[10].strip("`"), f"{gap:.2f}"),
            "car": (cols[11].strip("`"), f"{ad['contacted_particles_max']} / {ad['active_coh_particles_max']} / {ad['ruptured_particles_end']}"),
            "dcoh": (cols[12].strip("`"), f"{ls['cum_D_coh']:.3e}"),
            "idres": (cols[13].strip("`"), f"{ls['max_identity_rel_residual']:.2e}"),
            "ts": (cols[14].strip("`").replace(",", ""), f"{r['elapsed_s']:.1f}"),
        }
        for k, (got, exp) in checks.items():
            if got != exp:
                cell_mismatches.append((aid, k, got, exp))
    assert len(table_rows) == 11 and not cell_mismatches
    print(f"README §2 table cell-by-cell check: 143/143 exact match (mismatches={len(cell_mismatches)})")

    # ---------------- R4: P2-03 & 24c vs 24c DT2 ----------------
    print("\n[R4] COAT3A1-IMPL2-P2-03 & 24c vs 24c DT2 ADVERSARIAL METRICS")
    r1e2 = arms["S3A1_C36_MU50_W1e2_SC05"]
    r24d = arms["S3A1_C24_MU50_W3e3_SC05_DT2"]
    r18 = arms["S3A1_C18_MU50_W3e3_SC05"]
    d_p203 = r1e2["theta_react_hold_free_end_deg"]["eps"] - r36["theta_react_hold_free_end_deg"]["eps"]
    d_24dt = r24d["theta_react_hold_free_end_deg"]["eps"] - r24["theta_react_hold_free_end_deg"]["eps"]
    d_24dt_36 = r24d["theta_react_hold_free_end_deg"]["eps"] - r36["theta_react_hold_free_end_deg"]["eps"]
    d_24gap = r24d["theta_gap_hold_free_end_deg"]["eps"] - r24["theta_gap_hold_free_end_deg"]["eps"]
    d_24dcoh_ratio = r24d["ledger_summary"]["cum_D_coh"] / r24["ledger_summary"]["cum_D_coh"]
    d_24cmy_over_h = (r24d["final_shape"]["cm_y"] - r24["final_shape"]["cm_y"]) / r24["h"]
    print(
        f"P2-03 (36c W1e2 vs W3e3): dtheta_react={d_p203:+.6f} deg | "
        f"comp_only=({r1e2['theta_react_hold_free_end_comp_only_deg']['eps']:.4f}, {r36['theta_react_hold_free_end_comp_only_deg']['eps']:.4f}) | "
        f"theta_gap=({r1e2['theta_gap_hold_free_end_deg']['eps']:.4f}, {r36['theta_gap_hold_free_end_deg']['eps']:.4f}) | "
        f"D_coh=({r1e2['ledger_summary']['cum_D_coh']:.3e}, {r36['ledger_summary']['cum_D_coh']:.3e})"
    )
    print(
        f"24c vs 24c_DT2: dtheta_react={d_24dt:+.6f} deg | comp_only=({r24['theta_react_hold_free_end_comp_only_deg']['eps']:.4f} -> "
        f"{r24d['theta_react_hold_free_end_comp_only_deg']['eps']:.4f}) | dtheta_gap={d_24gap:+.6f} deg | "
        f"cum_D_coh_ratio={d_24dcoh_ratio:.4f}x | d_cmy/h={d_24cmy_over_h:+.4f} | "
        f"24c_DT2_vs_36c={d_24dt_36:+.6f} deg | 18c_vs_36c={r18['theta_react_hold_free_end_deg']['eps'] - r36['theta_react_hold_free_end_deg']['eps']:+.6f} deg"
    )
    print(
        f"delta_eq/h across W3e3_SC05: 18c={r18['delta_eq_over_h']:.5f} "
        f"24c={r24['delta_eq_over_h']:.5f} 24c_DT2={r24d['delta_eq_over_h']:.5f} 36c={r36['delta_eq_over_h']:.5f}"
    )

    # ---------------- R5: Protocol & Forbidden Phrases ----------------
    print("\n[R5] PROTOCOL FLAGS, FORBIDDEN PHRASES, C3-14 COUNTS")
    req_tokens = [
        "DEVELOPMENT_DATA_ONLY", "physics_result: false", "stage3_go: false",
        "three_dimensional_go: false", "3A0_HOLD", "NOT_MET", "[미확인]",
        "C3-11", "C3-14", "C3R1-P302", "Λ_jn", "Λ_θ",
    ]
    missing_tokens = [t for t in req_tokens if t not in readme_txt]
    bad_phrases = ["DFT 앵커", "DFT anchor", "물리 검증 완료", "Stage 3 GO", "3D GO"]
    bad_hits = [b for b in bad_phrases if b.lower() in readme_txt.lower()]
    json_flag_bad = []
    for name, obj in [("stage3a1_summary.json", summary)] + [(a, arms[a]) for a in ARM_ORDER]:
        if not (
            obj.get("label") == "DEVELOPMENT_DATA_ONLY"
            and obj.get("physics_result") is False
            and obj.get("stage3_go") is False
            and obj.get("three_dimensional_go") is False
        ):
            json_flag_bad.append(name)
    prim_counts = {
        c: sum(1 for a in PRIMARY_LADDER if arms[a]["separation"]["outcome_category"] == c)
        for c in ("SEPARATED", "ATTACHED", "DOMAIN_EXIT")
    }
    all_counts = {
        c: sum(1 for a in ARM_ORDER if arms[a]["separation"]["outcome_category"] == c)
        for c in ("SEPARATED", "ATTACHED", "DOMAIN_EXIT")
    }
    assert not missing_tokens and not bad_hits and not json_flag_bad
    print(
        f"Protocol: missing_tokens={len(missing_tokens)} bad_phrases={len(bad_hits)} "
        f"json_flag_bad={len(json_flag_bad)} C3-14_primary={prim_counts} C3-14_all={all_counts}"
    )

    # ---------------- Isolated evaluate_stage3a1_suite Cross-Check ----------------
    print("\n[ISOLATED CROSS-CHECK] evaluate_stage3a1_suite(receipts)")
    sub_code = (
        "import json, sys; from pathlib import Path; "
        "root = Path(sys.argv[1]); seal = root / 'docs/data/coating_stage3a1_20261210'; "
        "sys.path.insert(0, str(root / 'scripts')); "
        "import coating_mpm_stage3a as s3a; "
        "recs = {json.loads(p.read_text('utf-8'))['arm_id']: json.loads(p.read_text('utf-8')) "
        "for p in sorted(seal.glob('S3A1_*/arm_receipt.json'))}; "
        "summary = json.loads((seal / 'stage3a1_summary.json').read_text('utf-8')); "
        "ev = s3a.evaluate_stage3a1_suite(recs); "
        "diffs = [k for k in ev if summary.get(k) != ev[k]]; "
        "print(f'verdict={ev[\"verdict\"]} gates={ev[\"gates\"]} diffs={len(diffs)}'); "
        "assert not diffs"
    )
    env = dict(os.environ)
    for k in (
        "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS",
    ):
        env[k] = "1"
    proc = subprocess.run(
        [sys.executable, "-c", sub_code, str(REPO_ROOT)],
        capture_output=True, text=True, env=env, check=True,
    )
    print(proc.stdout.strip())
    print("\nALL_CHECKS_PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
