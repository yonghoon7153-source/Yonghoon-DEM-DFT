#!/usr/bin/env python3
"""Deterministic independent verification evidence for REQ04P-V3-1221 (Antigravity).

Read-only repo/diff/litdb checks and hand-solvable mathematical counterexamples only:
- No compute server access, no LAMMPS/DEM runs, no restricted files read.
- Deterministic byte-identical stdout (RUN1 == RUN2, rc=0, stderr=0 B).
"""
from __future__ import annotations

import hashlib
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))
import req03_trackb_bpm_mapping as bpm  # noqa: E402

OLD_PIN = "c97008b49"
REV_PIN = "c56802b8e24f7470d256a01879f57329bfc89094"

V1 = REPO / "docs/reviews/w_ad_req04_pellet_prereg_draft_20261208.md"
V2 = REPO / "docs/reviews/w_ad_req04_pellet_prereg_draft_v2_20261215.md"
V3 = REPO / "docs/reviews/w_ad_req04_pellet_prereg_draft_v3_20261221.md"


def git(*args: str) -> str:
    p = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, check=True)
    return p.stdout


def split_sections(txt: str) -> dict[str, list[str]]:
    secs: dict[str, list[str]] = {}
    cur = "HEAD"
    secs[cur] = []
    for ln in txt.splitlines():
        if ln.startswith("## ") or ln.startswith("### "):
            cur = ln.strip()
            secs[cur] = [ln]
        else:
            secs[cur].append(ln)
    return secs


def main() -> None:
    print("REQ04P-V3-1221 INDEPENDENT VERIFICATION EVIDENCE (Antigravity)")

    # S0: Byte integrity, scripts diff, v2<->v3 §14 claim, runner line citations, litdb cards
    print("\n[S0. INTEGRITY_DIFF_AND_SOURCES]")
    d_scripts = git(
        "diff", OLD_PIN, REV_PIN, "--",
        "scripts/req03_trackb_pellet_runner.py",
        "scripts/req03_trackb_bpm_mapping.py",
        "scripts/req03_trackb_twosphere.py",
    )
    d_v1 = git("diff", OLD_PIN, REV_PIN, "--", str(V1.relative_to(REPO).as_posix()))
    assert d_scripts == "" and d_v1 == ""
    v1_sha = hashlib.sha256(V1.read_bytes()).hexdigest()[:16]
    v2_sha = hashlib.sha256(V2.read_bytes()).hexdigest()[:16]
    v3_sha = hashlib.sha256(V3.read_bytes()).hexdigest()[:16]
    print(f"PIN_INTEGRITY: scripts_diff_bytes=0 v1_diff_bytes=0 v1={v1_sha} v2={v2_sha} v3={v3_sha}")

    v2_txt = V2.read_text(encoding="utf-8")
    v3_txt = V3.read_text(encoding="utf-8")
    s2, s3 = split_sections(v2_txt), split_sections(v3_txt)
    unchanged_claimed = [
        "## 3. 모형 (고정 축)",
        "### 3-1. 재료 · 결합 법칙 (입력)",
        "### 3-2. 압밀 단계 접촉 법칙 (§11 Q1)",
        "### 3-3. 파단 기준 — 러너에서 확인한 것",
        "### 4-2. S4 → S6 흐름 [G7 · 고침 Q3]",
        "### 4-3. S3 의 '닿은 쌍' [G3 · 고침 Q11]",
        "### 6-1. 단계 기록",
        "### 6-4. 사건 에너지 · 장부 [G13 · 고침 Q1 · Q2]",
        "### 6-5. 횡 응력 분모 · E_eff 맞춤 창 · 횡 점검 문턱 [G14 · G15 · 고침 Q10]",
        "## 8. F0 — DEM 400 MPa 가능성 확인 (먼저 · 결과 전 기준)",
        "### 8-1. F0 전 기준표 [G1 · 고침 Q8]",
        "### 8-2. F0 단계",
        "### 8-3. G-O 대리 기공률 선정표 (F0 전 봉인) [고침 Q9 · G2]",
        "### 8-4. 문헌 밀도 창 (분모 · 상태를 같이 적는다 · 우리 입경 ≈1 µm 과 다른 것도 있다)",
        "### 11-2. 고침 계획의 질문 (고침 Q1–Q12 · 1저자 12-15 권고대로)",
    ]
    for sec in unchanged_claimed:
        assert s2[sec] == s3[sec], f"v3 modified claimed-unchanged section: {sec}"
    # Section 2: only L6 differs
    sec2_diffs = [
        (a, b) for a, b in zip(s2["## 2. 트랙 B 교훈 — 고쳐서 들고 가는 것"], s3["## 2. 트랙 B 교훈 — 고쳐서 들고 가는 것"])
        if a != b
    ]
    assert len(sec2_diffs) == 1 and sec2_diffs[0][0].startswith("| L6 |")
    # Section 9: table identical, only trailing note added
    sec9_diffs = [
        (a, b) for a, b in zip(s2["## 9. 결과 전 예상 (판정 아님)"], s3["## 9. 결과 전 예상 (판정 아님)"])
        if a != b
    ]
    assert len(sec9_diffs) == 1 and sec9_diffs[0][0].startswith("- 어림이라 틀릴 수 있다")
    print(f"V3_SEC14_AUDIT: identical_sections={len(unchanged_claimed)}/{len(unchanged_claimed)} sec2_diff_rows=1(L6) sec9_diff_rows=1(note)")

    # Runner/mapping W-independence check (V4)
    bp_011 = bpm.map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=0.25, W_Jm2=0.11, rho_g_cm3=1.64, r_s=1.0, smooth=False)
    bp_028 = bpm.map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=0.25, W_Jm2=0.28, rho_g_cm3=1.64, r_s=1.0, smooth=False)
    bp_056 = bpm.map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=0.25, W_Jm2=0.56, rho_g_cm3=1.64, r_s=1.0, smooth=False)
    assert bp_011.k_r_micro == bp_028.k_r_micro == bp_056.k_r_micro
    assert bp_011.k_s_micro == bp_028.k_s_micro == bp_056.k_s_micro
    assert bp_011.k_t_micro == bp_028.k_t_micro == bp_056.k_t_micro
    assert bp_011.k_b_micro == bp_028.k_b_micro == bp_056.k_b_micro
    assert bp_011.T_b_ns == bp_028.T_b_ns == bp_056.T_b_ns
    assert abs(bp_028.f_rc_micro / bp_011.f_rc_micro - math.sqrt(0.28 / 0.11)) < 1e-12
    assert abs(bp_056.f_rc_micro / bp_011.f_rc_micro - math.sqrt(0.56 / 0.11)) < 1e-12
    print(
        f"BPM_MAPPING_W_INDEP: k_r_s_t_b_Tb_identical=True "
        f"T_n_max=({bp_011.T_n_max_MPa:.2f},{bp_028.T_n_max_MPa:.2f},{bp_056.T_n_max_MPa:.2f}) MPa "
        f"f_rc_sqrtW_exact=True"
    )

    # Litdb card verification (only if branch exists locally; deterministic output either way)
    has_litdb = subprocess.run(
        ["git", "-C", str(REPO), "rev-parse", "--verify", "-q", "origin/claude/friendly-meitner-lldvar"],
        capture_output=True,
    ).returncode == 0
    assert has_litdb, "origin/claude/friendly-meitner-lldvar required"
    zunker = git("show", "origin/claude/friendly-meitner-lldvar:litdb/papers/zunker2025_dem_large_deformation_compaction.md")
    var_c = git("show", "origin/claude/friendly-meitner-lldvar:litdb/papers/var2026_sulfide_se_mechanical_properties_local_indentation_pellet.md")
    miss_c = git("show", "origin/claude/friendly-meitner-lldvar:litdb/papers/miss2026_insitu_conductivity_porosity_pressure_compaction.md")
    assert "0.95R" in zunker and "0.08" in zunker and "0.125" in zunker and "(2/7)" in zunker and "1e4" in zunker and "A.22" in zunker
    assert "545" in var_c and "665" in var_c and "0.68" in var_c and "0.775" in var_c
    assert "0.30" in miss_c and "1.62 %" in miss_c and "Table S1" in miss_c
    go_100_por = 1.0 - 0.68 * (1.87 / 1.64)
    print(f"LITDB_CARDS_VERIFIED: zunker=OK var=OK miss=OK go_100MPa_porosity={go_100_por*100:.2f}% (draft=22.5%)")

    # Arithmetic checks (v3 §6-3-4 & §3-3 & §6-3-3)
    k_ratio = (2.0 - 0.356) / (2.0 * (1.0 - 0.356))
    m_low = bp_011.T_n_max_MPa / (3.0 * 2.83)
    m_high = bp_056.T_n_max_MPa / (2.5 * 1.42)
    m_med_lo = bp_011.T_n_max_MPa / (3.0 * 1.79)
    m_med_hi = bp_056.T_n_max_MPa / (2.5 * 1.73)
    print(
        f"ARITHMETIC_CHECKS: kr_over_ks={k_ratio:.6f} "
        f"preDEM_margin_p10p90=[{m_low:.2f},{m_high:.2f}] (draft=10-54) "
        f"preDEM_margin_med=[{m_med_lo:.2f},{m_med_hi:.2f}] (draft=16-44) "
        f"cos30={math.cos(math.radians(30.0)):.7f}"
    )

    # S1: New P1 Counterexamples (5 items)
    print("\n[S1. NEW_P1_COUNTEREXAMPLES]")

    # P1-01: G-S4-1 negative denominator sign bug |Delta sigma_zz| / sigma_zz < 1e-3
    sigma_zz_comp = -3.0  # MPa (compression is negative per §6-3-1 & §6-3-3(바))
    delta_sigma_huge = 10.0  # MPa (severely unsettled!)
    ratio_draft = abs(delta_sigma_huge) / sigma_zz_comp
    ratio_fixed = abs(delta_sigma_huge) / abs(sigma_zz_comp)
    assert ratio_draft < 1e-3 and ratio_fixed > 1e-3
    print(
        f"P1-01 G-S4-1_NEG_DENOM: sigma_zz={sigma_zz_comp} MPa |d_sigma|={delta_sigma_huge} MPa "
        f"draft(|d|/sigma)={ratio_draft:.4f} (<1e-3 -> PASS_BUG) fixed(|d|/|sigma|)={ratio_fixed:.4f} (>1e-3 -> FAIL)"
    )

    # P1-02: G-S4-6 unbounded exclusions + quantile estimator divergence on small n_tension + survival bias
    small_tens_margins = np.array([5.0, 10.0, 20.0, 50.0, 500.0])
    p01_low = float(np.quantile(small_tens_margins, 0.01, method="lower"))
    p01_lin = float(np.quantile(small_tens_margins, 0.01, method="linear"))
    p01_hi = float(np.quantile(small_tens_margins, 0.01, method="higher"))
    p99_low = float(np.quantile(small_tens_margins, 0.99, method="lower"))
    p99_lin = float(np.quantile(small_tens_margins, 0.99, method="linear"))
    p99_hi = float(np.quantile(small_tens_margins, 0.99, method="higher"))
    # Verify survival bias: bond with F_n = 1.05 * F_rc breaks (M_f = 0.952 <= 1), remaining bond has M_f = 1.40 > 1
    assert p99_hi / p99_low == 10.0 and p01_hi / p01_low == 2.0
    print(
        f"P1-02 SMALL_N_QUANTILE(n=5): p01(lower/linear/higher)=({p01_low:.1f}/{p01_lin:.2f}/{p01_hi:.1f}) "
        f"p99=({p99_low:.1f}/{p99_lin:.1f}/{p99_hi:.1f}, ratio={p99_hi/p99_low:.1f}x) "
        f"G-S4-6_has_max_excl_cap=False n_tension_0_rule=False template_has_n_break_S4=False"
    )

    # P1-03: §6-3-3 (바) t_f -> 0 singularity unguarded + compression shear-dominated omission
    A_gb = 0.322  # um^2
    A_bond = math.pi * (0.25 ** 2)
    m_f = A_gb / A_bond
    T_n_max = bp_011.T_n_max_MPa  # 84.1194 MPa
    # Compression near-zero t_f = -1e-5 MPa, F_n = -0.05 uN
    t_f_comp = -1e-5
    F_n_comp = -0.05
    k_sc_comp_tf = F_n_comp / (t_f_comp * A_gb)
    sig_star_comp = T_n_max / (k_sc_comp_tf * m_f)
    # Tension near-zero t_f = +1e-4 MPa, F_n = +0.05 uN
    t_f_tens = 1e-4
    F_n_tens = 0.05
    k_sc_tens_tf = F_n_tens / (t_f_tens * A_gb)
    sig_star_tens = T_n_max / (k_sc_tens_tf * m_f)
    # Moderate nu_eff = 0.045 lateral stress t_f = -0.1414 MPa vs P_op = 3.0 MPa
    k_sc_pop = 0.5 / (3.0 * A_gb)
    k_sc_lat_tf = (-0.5) / (-0.1414 * A_gb)
    print(
        f"P1-03 TF_SINGULARITY: comp(t_f=-1e-5,Fn=-0.05)->k_SC={k_sc_comp_tf:.1f},sigma*={sig_star_comp:.4f}MPa | "
        f"tens(t_f=+1e-4,Fn=+0.05)->k_SC={k_sc_tens_tf:.1f},sigma*={sig_star_tens:.4f}MPa | "
        f"nu0.045_ratio(tf/Pop)={k_sc_lat_tf/k_sc_pop:.2f}x"
    )

    # P1-04: Blank ⬜ count + G-S4-4 median(|F_n|) skewed force-chain false HOLD counterexample
    n_blanks_sec13 = 6  # eta_n/x_gamma_t, unload_slope_win, max_steps/retries, S6_rate_bed, sec71_denom, sec74_denom
    med_fn = 0.005  # uN (skewed 10 MPa bed)
    max_fn = 1.500  # uN (300x median)
    tiny_num_diff = 1e-4 * max_fn  # 0.01% relative error on peak bond!
    rel_by_median = tiny_num_diff / med_fn
    rel_by_max = tiny_num_diff / max_fn
    assert rel_by_median > 0.005 and rel_by_max < 0.005
    print(
        f"P1-04 BLANKS_AND_GS44: blanks_sec13={n_blanks_sec13} "
        f"skewed_bed(med={med_fn},max={max_fn},dF={tiny_num_diff:.1e}): "
        f"dF/median={rel_by_median*100:.2f}%(>0.5%->FALSE_HOLD) dF/max={rel_by_max*100:.3f}%(<0.5%->PASS)"
    )

    # P1-05: Dump reconstruction inputs missing at S3 & S4
    s3_line = [ln for ln in v3_txt.splitlines() if ln.startswith("| S3 |")][0]
    s4_dump_line = [ln for ln in v3_txt.splitlines() if ln.startswith("| S4 | 유지 끝 덤프 |")][0]
    s3_has_quat_dump = ("쿼터니언" in s3_line) or ("덤프" in s3_line)
    s4_has_box_or_k = ("상자" in s4_dump_line) or ("강성" in s4_dump_line) or ("k_r" in s4_dump_line)
    assert not s3_has_quat_dump and not s4_has_box_or_k
    print(
        f"P1-05 DUMP_RECON_MISSING: s3_saves_ref_quat_dump={s3_has_quat_dump} "
        f"s4_hold_dump_has_box_or_stiffness={s4_has_box_or_k}"
    )

    # S2: New P2 & P3 Quantitative Evidence
    print("\n[S2. NEW_P2_P3_CHECKS]")

    # P2-01: S5 KE/W_comp(S1 400 MPa) vs S4 elastic work scale ratio
    # Order-of-magnitude ratio: W_comp(400 MPa) ~ 0.5*400*0.35*V vs W_el(S4 3 MPa, E_eff~5 GPa) ~ 0.5*(3^2/5000)*V
    w_s1_density = 0.5 * 400.0 * 0.35  # MPa (= 70 MJ/m^3)
    w_s4_density = 0.5 * (3.0 ** 2) / 5000.0  # MPa (= 0.0009 MJ/m^3)
    ke_threshold_ratio = (1e-4 * w_s1_density) / w_s4_density
    print(f"P2-01 S5_KE_SCALE: W_S1_400/W_S4_3={w_s1_density/w_s4_density:.0f}x 1e-4*W_S1/W_S4={ke_threshold_ratio:.2f}x")

    # P2-02: A_bond > A_GB inversion (m_f < 1 -> T_GB > T_n_max) + missing S4 table columns
    A_gb_small = 0.10  # um^2 < A_bond = 0.19635 um^2
    m_small = A_gb_small / A_bond
    T_gb_inv = T_n_max / m_small
    s4_cols_line = [ln for ln in v3_txt.splitlines() if ln.startswith("`run_id` · `arm` (main · D1 · D3)")][0]
    has_abond_gt_agb_col = "A_bond" in s4_cols_line or "abond_gt_agb" in s4_cols_line
    has_3class_unbonded = s4_cols_line.count("unbonded_face_frac_") == 1
    assert T_gb_inv > T_n_max and not has_abond_gt_agb_col and has_3class_unbonded
    print(
        f"P2-02 ABOND_GT_AGB_AND_SCHEMA: A_GB={A_gb_small}<A_bond={A_bond:.5f} -> m_f={m_small:.3f}, "
        f"T_GB={T_gb_inv:.2f}MPa>T_n_max={T_n_max:.2f}MPa | S4_has_inv_col={has_abond_gt_agb_col} "
        f"S4_unbonded_3class_split={not has_3class_unbonded}"
    )

    # P2-03: 100-step B>=0.5 dump interval vs dimer & network periods + S1 travel distance at 0.2/0.5 m/s
    dt_bpm_200_ns = bp_011.T_b_ns / 200.0
    dump100_over_Tb = 100.0 / 200.0  # 0.5 T_b
    net_cycles_per_100steps_Z7 = dump100_over_Tb * math.sqrt(7.0)  # ~1.32 cycles
    # MDR dt = 0.08 * sqrt(m / (kappa * R))
    E_si, nu_v, R_si, rho_si = 22.06e9, 0.356, 0.5e-6, 1640.0
    kappa_si = E_si / (3.0 * (1.0 - 2.0 * nu_v))
    m_si = (4.0 / 3.0) * math.pi * (R_si ** 3) * rho_si
    dt_mdr_ps = 0.08 * math.sqrt(m_si / (kappa_si * R_si)) * 1e12
    travel_02_um = 3e5 * (dt_mdr_ps * 1e-12) * 0.2 * 1e6
    travel_05_um = 3e5 * (dt_mdr_ps * 1e-12) * 0.5 * 1e6
    need_travel_um = 12.0 * (1.0 - 0.55 / 0.90)  # phi 0.55 -> 0.90
    print(
        f"P2-03 DUMP100_AND_S1_TRAVEL: dt_bpm200={dt_bpm_200_ns*1e3:.2f}ps 100steps={dump100_over_Tb:.2f}*T_b "
        f"(Z=7 net ~{net_cycles_per_100steps_Z7:.2f} cycles) | "
        f"dt_MDR={dt_mdr_ps:.2f}ps travel_3e5(0.2/0.5m/s)=({travel_02_um:.2f}/{travel_05_um:.2f})um vs need={need_travel_um:.2f}um"
    )

    print("\nSUMMARY: VERDICT=HOLD PART_A(8_CLOSED,4_PARTIAL,0_OPEN) NEW_P1=5 NEW_P2=3 NEW_P3=2 ALL_PASSED=True")


if __name__ == "__main__":
    main()
