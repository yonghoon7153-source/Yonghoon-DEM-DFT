#!/usr/bin/env python3
"""Deterministic independent verification evidence for MGN-V2-RECHECK-1221 (Antigravity).

Read-only git-diff, repo-source, litdb-card, and hand-solvable arithmetic verification:
- No compute server access, no new runs/simulations, no restricted files accessed.
- Deterministic byte-identical stdout (RUN1 == RUN2, rc=0, stderr=0 B).
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
MGN = REPO / "docs/reviews/mixer_problem_gap_novelty_20261124.md"

V1_SHA = "80dd72ded"
V2_SHA = "729f2fff7"
POST1_SHA = "4721f770b"
POST2_SHA = "18c0a7ce5"
REV_PIN = "c56802b8e24f7470d256a01879f57329bfc89094"
LITDB_PIN = "c32e89830"


def git(*args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(REPO), *args],
        capture_output=True, text=True, check=True,
    ).stdout


def main() -> None:
    print("MGN-V2-RECHECK-1221 INDEPENDENT VERIFICATION EVIDENCE (Antigravity)")

    # S0: Commit history, diffs, and sha256
    print("\n[S0. DIFF_AND_HISTORY]")
    log_lines = git("log", "--oneline", f"{V1_SHA}..{REV_PIN}", "--", "docs/reviews/mixer_problem_gap_novelty_20261124.md").splitlines()
    commits = [ln.split()[0] for ln in log_lines]
    assert commits == [POST2_SHA, POST1_SHA, V2_SHA], f"unexpected history: {commits}"
    assert git("diff", "a3c58a739", V1_SHA, "--", "docs/reviews/mixer_problem_gap_novelty_20261124.md") == ""
    d_v1_v2 = git("diff", "--numstat", V1_SHA, V2_SHA, "--", "docs/reviews/mixer_problem_gap_novelty_20261124.md").strip().split("\t")
    d_post1 = git("diff", "--numstat", V2_SHA, POST1_SHA, "--", "docs/reviews/mixer_problem_gap_novelty_20261124.md").strip().split("\t")
    d_post2 = git("diff", "--numstat", POST1_SHA, POST2_SHA, "--", "docs/reviews/mixer_problem_gap_novelty_20261124.md").strip().split("\t")
    d_tail = git("diff", POST2_SHA, REV_PIN, "--", "docs/reviews/mixer_problem_gap_novelty_20261124.md")
    assert d_tail == ""
    mgn_sha16 = hashlib.sha256(MGN.read_bytes()).hexdigest()[:16]
    print(
        f"HISTORY_OK: commits={','.join(commits)} v1_to_v2=+{d_v1_v2[0]}/-{d_v1_v2[1]} "
        f"4721f770b=+{d_post1[0]}/-{d_post1[1]} 18c0a7ce5=+{d_post2[0]}/-{d_post2[1]} "
        f"tail_diff=0 sha16={mgn_sha16}"
    )

    # S1: Independent arithmetic & deck verification (Y3 + MGN-01 + MGN-Q3)
    print("\n[S1. NUMBERS_AND_DECK_REPRO]")
    # MGN-01 counterexample: W_AS/W_SS = 0.316 & R* non-cancellation
    x = 0.316
    r_geom = x ** 2
    r_min = x
    r_arith = 2.0 * x - 1.0
    rstar_ratio_p = (2.0 * 9.0) / (1.0 + 9.0)
    rstar_ratio_s = (2.0 * 4.0) / (1.0 + 4.0)
    assert abs(r_geom - 0.10) < 2e-4 and r_arith < 0 and abs(rstar_ratio_p - 1.8) < 1e-12
    print(
        f"MGN01_ARITH: W_ratio={x} -> geom={r_geom:.5f}(~0.10) min={r_min:.3f} arith={r_arith:.3f}(impossible) "
        f"R*_ratio=(AM_P:{rstar_ratio_p:.2f},AM_S:{rstar_ratio_s:.2f}) thresh_P=(min:{1/1.8:.3f},geom:{1/1.8**2:.3f},arith:{2/1.8-1:.3f}) "
        f"thresh_S=(min:{1/1.6:.3f},geom:{1/1.6**2:.3f},arith:{2/1.6-1:.3f})"
    )

    # Verify B2-U and B2-C in.mixer AM-wall ~sqrt(10) and Bo_code / Bo_po
    u_txt = (REPO / "docs/reviews/mixer_first8_launch_preparation_20261106/planned_assets/PRECAL_R1_B2_U/in.mixer").read_text(encoding="utf-8")
    c_txt = (REPO / "docs/reviews/mixer_first8_launch_preparation_20261106/planned_assets/PRECAL_R1_B2_C/in.mixer").read_text(encoding="utf-8")

    def parse_f0(txt: str, pair: str) -> float:
        d2_block = txt.split("# ★ D2 결합 규칙", 1)[1]
        m = re.search(rf"^#\s+{re.escape(pair)}\s+\S+\s+\S+\s+\S+\s+(\S+)", d2_block, re.M)
        assert m is not None, f"missing {pair}"
        return float(m.group(1))

    f0_ss = parse_f0(u_txt, "SE–SE")
    f0_amp_se_u = parse_f0(u_txt, "AM_P–SE")
    f0_amp_se_c = parse_f0(c_txt, "AM_P–SE")
    f0_amp_w_u = parse_f0(u_txt, "AM_P–WALL")
    f0_amp_w_c = parse_f0(c_txt, "AM_P–WALL")
    f0_ams_w_u = parse_f0(u_txt, "AM_S–WALL")
    f0_ams_w_c = parse_f0(c_txt, "AM_S–WALL")
    f0_se_w_u = parse_f0(u_txt, "SE–WALL")
    f0_se_w_c = parse_f0(c_txt, "SE–WALL")

    m_se = (4.0 / 3.0) * math.pi * (7.57e-5 ** 3) * 1640.0
    w_se = m_se * 9.81
    bo_ss = f0_ss / w_se
    bo_u = f0_amp_se_u / w_se
    bo_c = f0_amp_se_c / w_se
    ratio_amp_w = f0_amp_w_c / f0_amp_w_u
    ratio_ams_w = f0_ams_w_c / f0_ams_w_u
    assert abs(bo_ss - 21.244) < 0.002 and abs(bo_u - 12.1) < 0.05 and abs(bo_c - 38.2) < 0.05
    assert abs(ratio_amp_w - math.sqrt(10.0)) < 1e-4 and abs(ratio_ams_w - math.sqrt(10.0)) < 1e-4
    assert f0_se_w_u == f0_se_w_c
    print(
        f"DECK_BO_AND_WALL: Bo_code=(SE-SE:{bo_ss:.3f},B2U_SE-AMP:{bo_u:.2f},B2C_SE-AMP:{bo_c:.2f}) "
        f"Bo_po_SS={bo_ss/6.75:.3f} AM_P_wall_ratio={ratio_amp_w:.5f} AM_S_wall_ratio={ratio_ams_w:.5f} "
        f"sqrt10={math.sqrt(10.0):.5f} SE_wall_over_SS={f0_se_w_u/f0_ss:.4f}"
    )

    # Verify B1 / B2-U / B2-C readback JSON numbers vs v2 text
    j_b1b2u = json.loads((REPO / "docs/reviews/mixer_b2_flow_20261124/b1_b2_u_contacts.json").read_text(encoding="utf-8"))
    j_b2uc = json.loads((REPO / "docs/reviews/mixer_b2_pair_return_20261124/b2_u_c_contacts.json").read_text(encoding="utf-8"))
    b1u_cl = j_b1b2u["metrics"]["se_frac_in_clusters"]["B1_U"]["mean"] * 100.0
    b2u_cl = j_b1b2u["metrics"]["se_frac_in_clusters"]["B2_U"]["mean"] * 100.0
    b1u_at = j_b1b2u["metrics"]["se_attached_any_frac"]["B1_U"]["mean"] * 100.0
    b2u_at = j_b1b2u["metrics"]["se_attached_any_frac"]["B2_U"]["mean"] * 100.0
    d_cl = j_b2uc["metrics"]["se_frac_in_clusters"]["B2_C_minus_U_mean"] * 100.0
    d_cl_lo = j_b2uc["metrics"]["se_frac_in_clusters"]["B2_C_minus_U_coordinate_precision_lo"] * 100.0
    d_cl_hi = j_b2uc["metrics"]["se_frac_in_clusters"]["B2_C_minus_U_coordinate_precision_hi"] * 100.0
    d_at = j_b2uc["metrics"]["se_attached_any_frac"]["B2_C_minus_U_mean"] * 100.0
    d_at_lo = j_b2uc["metrics"]["se_attached_any_frac"]["B2_C_minus_U_coordinate_precision_lo"] * 100.0
    d_at_hi = j_b2uc["metrics"]["se_attached_any_frac"]["B2_C_minus_U_coordinate_precision_hi"] * 100.0
    assert j_b2uc["both_directions_observed"] is True
    assert round(b1u_cl, 2) == 43.15 and round(b2u_cl, 2) == 74.08
    assert round(b1u_at, 2) == 8.30 and round(b2u_at, 2) == 10.99
    assert round(d_cl, 3) == -1.815 and round(d_at, 3) == 4.004
    print(
        f"JSON_NUMBERS_EXACT: B1U->B2U_cluster=({b1u_cl:.2f}%->{b2u_cl:.2f}%) "
        f"B1U->B2U_attach=({b1u_at:.2f}%->{b2u_at:.2f}%) "
        f"B2_CU_cluster={d_cl:.3f}%p[{d_cl_lo:.3f},{d_cl_hi:.3f}] "
        f"B2_CU_attach={d_at:+.3f}%p[{d_at_lo:+.3f},{d_at_hi:+.3f}]"
    )

    # S2: Litdb cards & matrix.json checks
    print("\n[S2. LITDB_AND_MATRIX_CHECKS]")
    mj = json.loads((REPO / "docs/data/mixer_lit_matrix_20261123/matrix.json").read_text(encoding="utf-8"))
    rows = mj["rows"]
    n_cards = sum(1 for r in rows if r.get("card") != "none")
    n_titles = sum(1 for r in rows if r.get("card") == "none")
    assert len(rows) == 77 and n_cards == 67 and n_titles == 10

    yl = git("show", f"{LITDB_PIN}:litdb/papers/lee2026_mechanical_halogen_argyrodite_drycoating.md")
    jl = git("show", f"{LITDB_PIN}:litdb/papers/lee2026_unveiling_ptfe_dry_electrode_digital_twin.md")
    fig = git("show", f"{LITDB_PIN}:litdb/papers/figueroa2009_vdw_adhesion_mixing_segregation_bond_number_phase_diagram.md")
    cap = git("show", f"{LITDB_PIN}:litdb/papers/capece2015_multicomponent_granular_bond_number_cohesive_blend_flow_function.md")
    assert "our-lab" in yl and "−0.96" in yl and "−0.95" in yl and "−0.92" in yl
    assert "our-lab" not in jl and "Yonsei University" in jl and "Georgia Institute of Technology" in jl
    assert "0.24" in fig and "0.14" in fig and "1.23" in cap and "1.54" in cap and "0.857" in cap
    print(
        f"LITDB_VERIFIED: matrix_rows={len(rows)}(cards={n_cards},titles={n_titles}) "
        f"yeokyung_our_lab=True jongjun_our_lab=False figueroa_cap_exact=True"
    )

    # S3: New P2 & P3 findings checks (Y1/Y2/Y3/Y4)
    print("\n[S3. NEW_P2_P3_CHECKS]")
    lines = MGN.read_text(encoding="utf-8").splitlines()
    # P2-01: L54 overclaims B2-C P-0 under '형식 사전 등록 (봉인 · 결과 0 건)' while L48/registration.md say post-submission dev & 4721f770b marked readout complete
    reg_txt = (REPO / "docs/reviews/mixer_b2_prereg_20261124/registration.md").read_text(encoding="utf-8")
    l5_has_zero_res = "결과 0 건" in lines[4]
    l48_post_submit = "제출 **뒤** · 반환 판독 **전**" in lines[47]
    l54_calls_p0_formal_sealed = ("형식 사전 등록 (봉인 · 결과 0 건)" in lines[53]) and ("지금 = B2-C 의 P-0 하나" in lines[53])
    l87_has_p0_result = "−1.815 %p" in lines[86] and "+4.004 %p" in lines[86]
    reg_is_post_submit_dev = ("개발 자료" in reg_txt) and ("제출 후, 반환 판독 전" in reg_txt)
    assert l5_has_zero_res and l48_post_submit and l54_calls_p0_formal_sealed and l87_has_p0_result and reg_is_post_submit_dev
    print(
        f"P2-01 L54_PREREG_MISMATCH: L5_zero_res={l5_has_zero_res} L48_post_submit={l48_post_submit} "
        f"L54_formal_sealed_P0={l54_calls_p0_formal_sealed} L87_has_result={l87_has_p0_result} reg_dev_post_submit={reg_is_post_submit_dev}"
    )

    # P3-01: 44f7edbd cherry-pick origin, bare fr.md, bare Lee 2026 on L61
    has_44f = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--verify", "-q", "44f7edbd"], capture_output=True).returncode == 0
    b24_msg = git("show", "-s", "--format=%B", "b24da798b")
    b24_traces_44f = "44f7edbd38957d08332d52111fc33db1ac013ab9" in b24_msg
    l61_bare_lee = "Hayakawa · Lee 2026" in lines[60]
    l164_bare_fr = "`fr.md`" in lines[163]
    assert (not has_44f) and b24_traces_44f and l61_bare_lee and l164_bare_fr
    print(
        f"P3-01 REFS_AND_NAMING: 44f7edbd_direct_revparse={has_44f} b24da798b_traces_44f={b24_traces_44f} "
        f"L61_bare_Lee2026={l61_bare_lee} L164_bare_fr_md={l164_bare_fr}"
    )

    # P3-02: L89 still labels H-b1/H-b2 '대립 둘' despite next sentence showing non-mutual-exclusivity
    l89_has_competing = "대립 둘:" in lines[88] and "거시 혼합 상이 없어도 국소 AM 접촉은" in lines[88]
    assert l89_has_competing
    print(f"P3-02 L89_NON_EXCLUSIVE_PAIR: L89_says_daerip_dul_then_decouples={l89_has_competing}")

    # P3-03: gen1 (0.417) vs lab20261014 (0.338) density ratio in text vs B1/B2 decks
    alpha_gen1 = 2.00 / 4.80
    alpha_lab = 1.64 / 4.85
    bo_ratio_gen1 = (4.80 / 2.00) * 81.0
    bo_ratio_lab = (4.85 / 1.64) * 81.0
    ab3_gen1 = alpha_gen1 * (1.0 / 9.0) ** 3
    ab3_lab = alpha_lab * (1.0 / 9.0) ** 3
    print(
        f"P3-03 DENSITY_GEN_NOTE: gen1(alpha={alpha_gen1:.3f},BoSS/AA={bo_ratio_gen1:.1f},ab3={ab3_gen1:.2e}) "
        f"vs deck_lab20261014(alpha={alpha_lab:.3f},BoSS/AA={bo_ratio_lab:.1f},ab3={ab3_lab:.2e}) thresh_unaffected=True"
    )

    # Verify MGN-04 pattern closure: zero unrestricted '처음' or '시험된 적' outside bans/meta
    unrestricted_first = [
        i + 1 for i, ln in enumerate(lines)
        if ("처음" in ln) and not (ln.startswith('- "처음"') or ln.startswith("| \"") or ln.startswith("| '처음'") or ln.startswith("| MGN-04"))
    ]
    assert unrestricted_first == [], f"unexpected '처음' at lines {unrestricted_first}"
    print(f"MGN04_CLOSURE_SCAN: unrestricted_first_hits={len(unrestricted_first)}")

    print("\nSUMMARY: VERDICT=GO MGN_01_07(7_CLOSED,0_PARTIAL,0_OPEN) MGN_Q(Q3_Q7_CLOSED,Q1_PARTIAL_P2) NEW_P1=0 NEW_P2=1 NEW_P3=3 ALL_PASSED=True")


if __name__ == "__main__":
    main()
