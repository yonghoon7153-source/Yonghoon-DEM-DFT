#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent narrow-recheck verification & counterexample suite for RINT2-PV3R-1130.

Stdlib-only (exact rational arithmetic via fractions.Fraction).
Does NOT open verdict_results.json or any sealed Rint sigma / R_j values.
Does NOT emit any private paths, hostnames, accounts, or emails.
"""
from fractions import Fraction
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[3]
OUT_DIR = Path(__file__).resolve().parent


def solve_rational_linear(A, b):
    n = len(b)
    M = [[Fraction(A[i][j]) for j in range(n)] + [Fraction(b[i])] for i in range(n)]
    for col in range(n):
        piv = next((r for r in range(col, n) if M[r][col] != 0), None)
        if piv is None:
            raise ValueError(f"Singular matrix at col {col}")
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= pv
        for r in range(n):
            if r != col and M[r][col] != 0:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def build_Lb(n, edges, bot, top):
    L = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    b = [Fraction(0) for _ in range(n)]
    for u, v, g in edges:
        g = Fraction(g)
        L[u][u] += g
        L[v][v] += g
        L[u][v] -= g
        L[v][u] -= g
    for u, gb in bot:
        gb = Fraction(gb)
        L[u][u] += gb
        b[u] += gb
    for u, gt in top:
        gt = Fraction(gt)
        L[u][u] += gt
    return L, b


def test_q1_setprofile_edge_cases():
    """Directly test CPython sys.setprofile behavior on _assemble return paths:
    (1) normal return, (2) early reason return (new unbound), (3) exception unwind (arg is None),
    (4) nested counterfactual=True call, and (5) restoring pre-existing profiler.
    """
    class MockAssembler:
        def _assemble(self, mode="normal", counterfactual=False):
            rep = [0, 1, 2]
            kept = [True, True, False]
            if mode == "early_reason":
                return {"reason": "no_through_component"}, {"n_contracted": 0}
            if mode == "exception":
                raise RuntimeError("boom_before_new")
            new = [0, 1, -1]
            Ab2 = [0]
            At2 = [1]
            if mode == "with_nested_cf" and not counterfactual:
                self._assemble(mode="normal", counterfactual=True)
            return {"Ab": [0], "At": [1], "n_dof": 2}, {"sys": {"Ab": [0], "At": [1], "n": 2}}

    def run_profiled(asm, mode):
        events_seen = []
        captured = []
        target_code = MockAssembler._assemble.__code__
        old_prof = sys.getprofile()

        def prof(frame, event, arg):
            if event == "return" and frame.f_code is target_code:
                loc = frame.f_locals
                events_seen.append({
                    "mode": mode,
                    "is_target_self": loc.get("self") is asm,
                    "counterfactual": bool(loc.get("counterfactual", False)),
                    "arg_is_none": arg is None,
                    "has_new": "new" in loc,
                    "is_reason_ret": isinstance(arg, tuple) and len(arg) == 2 and isinstance(arg[0], dict) and ("reason" in arg[0]),
                })
                # Strict fail-closed guard:
                if (loc.get("self") is asm and not loc.get("counterfactual", False)
                        and isinstance(arg, tuple) and len(arg) == 2
                        and isinstance(arg[0], dict) and "reason" not in arg[0]
                        and all(k in loc for k in ("rep", "kept", "new", "Ab2", "At2"))):
                    captured.append({
                        "rep": list(loc["rep"]),
                        "kept": list(loc["kept"]),
                        "new": list(loc["new"]),
                        "Ab2": list(loc["Ab2"]),
                        "At2": list(loc["At2"]),
                    })

        raised = False
        sys.setprofile(prof)
        try:
            asm._assemble(mode=mode)
        except RuntimeError:
            raised = True
        finally:
            sys.setprofile(old_prof)
        return {"raised": raised, "events_seen": events_seen, "captured_count": len(captured), "profiler_restored": sys.getprofile() is old_prof}

    asm = MockAssembler()
    out = {
        "normal": run_profiled(asm, "normal"),
        "early_reason": run_profiled(asm, "early_reason"),
        "exception_unwind": run_profiled(asm, "exception"),
        "nested_counterfactual": run_profiled(asm, "with_nested_cf"),
    }
    # Signed vs absolute non-face junction share cancellation example (Q1 ③)
    I_bot = Fraction(1, 1)
    I_nf_up = Fraction(2, 5)     # +0.4 I_bot upward
    I_nf_dn = Fraction(-2, 5)    # -0.4 I_bot downward
    out["nonface_cancellation_example"] = {
        "I_bot": str(I_bot),
        "nonface_edges": [str(I_nf_up), str(I_nf_dn)],
        "signed_net_share": float((I_nf_up + I_nf_dn) / I_bot),
        "abs_magnitude_share": float((abs(I_nf_up) + abs(I_nf_dn)) / I_bot),
    }
    return out


def test_q2_generalized_kirchhoff_sign_and_residual():
    """Exact rational verification of revised Doc 3 §2-3 Check 2:
      I_plane(k+1/2) + sum_{bot: k_e>k} I_bot,e + sum_{top: k_e<=k} I_top,e - I_bot == -sum_{z_i<=k} r_i
    Test (A) 2 disconnected columns (col 0: k=0..3, col 1: k=0..2, G=1, gb=gt=2) — exact solution,
    Test (B) Same stepped-top network + 2-layer-jumping vv_junction (node 0 @ k=0 -> node 5 @ k=2) +
             non-converged arbitrary phi (r = b - L phi != 0) across all planes k=0,1,2.
    """
    # Nodes: col 0 -> 0(k=0), 1(k=1), 2(k=2), 3(k=3); col 1 -> 4(k=0), 5(k=1), 6(k=2)
    node_z = {0: 0, 1: 1, 2: 2, 3: 3, 4: 0, 5: 1, 6: 2}
    edges_a = [(0, 1, 1), (1, 2, 1), (2, 3, 1), (4, 5, 1), (5, 6, 1)]
    bot = [(0, 2), (4, 2)]  # k_bot = {0, 0}
    top = [(3, 2), (6, 2)]  # k_top = {3, 2} -> col 1 top contact is at k=2 < 3!

    def eval_case(edges, phi_override=None):
        L, b = build_Lb(7, edges, bot, top)
        phi = solve_rational_linear(L, b) if phi_override is None else [Fraction(x) for x in phi_override]
        # residual r = b - L phi
        r = [b[i] - sum(L[i][j] * phi[j] for j in range(7)) for i in range(7)]
        I_bot = sum(Fraction(gb) * (Fraction(1) - phi[u]) for u, gb in bot)
        I_top = sum(Fraction(gt) * phi[u] for u, gt in top)
        planes = {}
        for k in range(3):  # z = 0.5, 1.5, 2.5
            I_plane = Fraction(0)
            for u, v, g in edges:
                zu, zv = node_z[u], node_z[v]
                if min(zu, zv) <= k < max(zu, zv):
                    sgn = 1 if zv > zu else -1
                    I_plane += Fraction(sgn) * Fraction(g) * (phi[u] - phi[v])
            I_bot_above = sum(Fraction(gb) * (Fraction(1) - phi[u]) for u, gb in bot if node_z[u] > k)
            I_top_below = sum(Fraction(gt) * phi[u] for u, gt in top if node_z[u] <= k)
            lhs_plus = I_plane + I_bot_above + I_top_below
            lhs_minus = I_plane + I_bot_above - I_top_below
            neg_half_r = -sum(r[i] for i in range(7) if node_z[i] <= k)
            planes[f"z={k+0.5}"] = {
                "I_plane": str(I_plane),
                "I_bot_above": str(I_bot_above),
                "I_top_below": str(I_top_below),
                "lhs_plus": str(lhs_plus),
                "lhs_minus": str(lhs_minus),
                "lhs_plus_minus_Ibot": str(lhs_plus - I_bot),
                "neg_halfspace_resid": str(neg_half_r),
                "plus_residual_identity_exact": (lhs_plus - I_bot) == neg_half_r,
                "minus_residual_identity_exact": (lhs_minus - I_bot) == neg_half_r,
            }
        return {"I_bot": str(I_bot), "I_top": str(I_top), "planes": planes}

    # Part A: exact 2-column stepped-top (matches request §2 & Doc 3 §2-3)
    res_a = eval_case(edges_a)
    # Part B: add 2-layer-jumping vv_junction (node 0 @ k=0 -> node 6 @ k=2, G_j=1) AND arbitrary perturbed phi!
    edges_b = edges_a + [(0, 6, 1)]
    res_b_exact = eval_case(edges_b)
    phi_arb = [Fraction(9, 10), Fraction(7, 10), Fraction(2, 5), Fraction(1, 5),
               Fraction(4, 5), Fraction(1, 2), Fraction(1, 3)]
    res_b_approx = eval_case(edges_b, phi_override=phi_arb)
    return {
        "case_a_stepped_top_exact": res_a,
        "case_b_2layer_jump_exact": res_b_exact,
        "case_b_2layer_jump_arbitrary_phi": res_b_approx,
    }


def test_q3_q4_s0_numbers():
    sbe = json.loads((REPO / "docs/data/rint2_s0_sbe_20261108/files/sdcp/ca1_s0_sbe_20261106_memfix/s0_stage1_kit_SBE_vgcf100.json").read_text(encoding="utf-8"))
    dbe = json.loads((REPO / "docs/data/rint2_s0_dbe_20261118/files/a2/s0_stage2_kit_DBE_sdcp1um_vgcf100.summary.json").read_text(encoding="utf-8"))

    V = (50.0 ** 2) * 72.534
    v_sdcp = float(dbe["inputs"]["metrics"]["vol_um3"]["SDCP"])
    v_vgcf = float(dbe["inputs"]["metrics"]["vol_um3"]["VGCF"])
    v_vgcf_delta = v_vgcf * 0.00531
    dv_sbe_dbe = (float(dbe["inputs"]["metrics"]["vol_um3"]["PTFE"]) + v_sdcp) - float(sbe["inputs"]["metrics"]["vol_um3"]["PTFE"])

    # Q4 S0 percentages
    sbe_off = sbe["raster"]["cells_by_sid"]["off"]
    dbe_off = dbe["raster"]["cells_by_sid"]["off"]
    sbe_ptfe_cells = sbe["ledger"]["alpha"]["off_grid_ptfe_point_cells"]
    dbe_ptfe_cells = dbe["ledger"]["alpha"]["off_grid_ptfe_point_cells"]

    return {
        "q3_porosity": {
            "V_um3": V,
            "sdcp_pct": round(100.0 * v_sdcp / V, 4),
            "arm2_vgcf_delta_um3": round(v_vgcf_delta, 4),
            "arm2_vgcf_delta_pct": round(100.0 * v_vgcf_delta / V, 4),
            "arm2_minus_dbe_pred_pp": round(100.0 * (v_sdcp + v_vgcf_delta) / V, 4),
            "arm2_minus_dbe_resid_pp": round((8.599 - 7.368) - 100.0 * (v_sdcp + v_vgcf_delta) / V, 4),
            "sbe_minus_dbe_pred_pp": round(100.0 * dv_sbe_dbe / V, 4),
            "sbe_minus_dbe_resid_pp": round((7.86 - 7.368) - 100.0 * dv_sbe_dbe / V, 4),
        },
        "q4_s0_off_grid_ptfe_cells": {
            "sbe_se_count": int(sbe_ptfe_cells["6"]),
            "sbe_se_pct": round(100.0 * int(sbe_ptfe_cells["6"]) / int(sbe_off["6"]), 4),
            "dbe_se_count": int(dbe_ptfe_cells["6"]),
            "dbe_se_pct": round(100.0 * int(dbe_ptfe_cells["6"]) / int(dbe_off["6"]), 4),
            "dbe_sdcp_count": int(dbe_ptfe_cells["5"]),
            "dbe_sdcp_pct": round(100.0 * int(dbe_ptfe_cells["5"]) / int(dbe_off["5"]), 4),
            "sbe_capsule_ratio": round(float(sbe["ledger"]["capsule"]["volume_ratio"]), 6),
            "dbe_capsule_ratio": round(float(dbe["ledger"]["capsule"]["volume_ratio"]), 6),
        },
        "q5_off_grid_present_sids": {
            "sbe_off_sids": sorted(int(k) for k in sbe_off.keys()),
            "dbe_off_sids": sorted(int(k) for k in dbe_off.keys()),
        },
    }


def test_q5_viewer_fscT_mismatch_example():
    """Demonstrate the residual viewer3d.js L10358-10359 p998 colorbar-label mismatch
    (already noted as an observation in Doc 3 §4 L91, outside 5905135f9's SELF-206 scope).
    """
    # Exact ionic scenario from viewer3d.js comment L10327-10329:
    sgA, jTopA = 5.534e-4, 0.886  # Case A (SBE): lower sigma_ion, higher j_top
    sgB, jTopB = 5.580e-4, 0.873  # Case B (DBE): higher sigma_ion, lower j_top
    smx = max(jTopA, jTopB)
    kA, kB = jTopA / smx, jTopB / smx
    color_ceiling_case = "A" if jTopA >= jTopB else "B"
    # viewer3d.js L10359 for refSel === 'p998' (is1C=false): ((sgB || 0) >= (sgA || 0)) ? fB3 : fA3
    label_case_L10359 = "B" if sgB >= sgA else "A"
    return {
        "case_A": {"sigma_ion": sgA, "j_top": jTopA, "kA": round(kA, 6)},
        "case_B": {"sigma_ion": sgB, "j_top": jTopB, "kB": round(kB, 6)},
        "rendered_color_ceiling_case": color_ceiling_case,
        "L10359_label_case_under_p998": label_case_L10359,
        "ceiling_vs_label_mismatch": color_ceiling_case != label_case_L10359,
    }


def main():
    summary = {
        "review_id": "RINT2-PV3R-1130",
        "q1_setprofile_and_nonface": test_q1_setprofile_edge_cases(),
        "q2_kirchhoff_sign_and_residual": test_q2_generalized_kirchhoff_sign_and_residual(),
        "q3_q4_s0_numbers": test_q3_q4_s0_numbers(),
        "q5_viewer_fscT_residual_note": test_q5_viewer_fscT_mismatch_example(),
    }
    (OUT_DIR / "verification_summary.json").write_bytes(
        (json.dumps(summary, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    )

    q1 = summary["q1_setprofile_and_nonface"]
    q2 = summary["q2_kirchhoff_sign_and_residual"]
    q34 = summary["q3_q4_s0_numbers"]
    q5 = summary["q5_viewer_fscT_residual_note"]

    print("=== RINT2-PV3R-1130 NARROW RECHECK VERIFICATION ===")
    print(f"[Q1] setprofile normal captured={q1['normal']['captured_count']}, early_reason captured={q1['early_reason']['captured_count']} (has_new={q1['early_reason']['events_seen'][0]['has_new']})")
    print(f"     exception_unwind raised={q1['exception_unwind']['raised']}, events_seen={q1['exception_unwind']['events_seen']} -> captured={q1['exception_unwind']['captured_count']}, profiler_restored={q1['exception_unwind']['profiler_restored']}")
    print(f"     nested_counterfactual captured={q1['nested_counterfactual']['captured_count']} (total return events={len(q1['nested_counterfactual']['events_seen'])})")
    print(f"     nonface cancellation: signed={q1['nonface_cancellation_example']['signed_net_share']} vs abs={q1['nonface_cancellation_example']['abs_magnitude_share']}")

    pa = q2["case_a_stepped_top_exact"]
    print(f"[Q2] Stepped-top exact (I_bot={pa['I_bot']}): z=2.5 lhs_plus={pa['planes']['z=2.5']['lhs_plus']} (exact={pa['planes']['z=2.5']['plus_residual_identity_exact']}), lhs_minus={pa['planes']['z=2.5']['lhs_minus']} (exact={pa['planes']['z=2.5']['minus_residual_identity_exact']})")
    pb = q2["case_b_2layer_jump_arbitrary_phi"]
    print(f"     2-layer jump + arbitrary non-converged phi (I_bot={pb['I_bot']}):")
    for pk, pv in pb["planes"].items():
        print(f"       {pk}: lhs_plus-I_bot={pv['lhs_plus_minus_Ibot']}, -sum(r_i)={pv['neg_halfspace_resid']}, plus_exact={pv['plus_residual_identity_exact']}, minus_exact={pv['minus_residual_identity_exact']}")

    print(f"[Q3] Porosity: V={q34['q3_porosity']['V_um3']} um3, sdcp={q34['q3_porosity']['sdcp_pct']}%, arm2_vgcf={q34['q3_porosity']['arm2_vgcf_delta_pct']}%, arm2-DBE={q34['q3_porosity']['arm2_minus_dbe_pred_pp']}%p (resid {q34['q3_porosity']['arm2_minus_dbe_resid_pp']}), SBE-DBE={q34['q3_porosity']['sbe_minus_dbe_pred_pp']}%p (resid {q34['q3_porosity']['sbe_minus_dbe_resid_pp']})")
    print(f"[Q4] S0 off-grid PTFE point cells: SBE SE={q34['q4_s0_off_grid_ptfe_cells']['sbe_se_count']} ({q34['q4_s0_off_grid_ptfe_cells']['sbe_se_pct']}%), DBE SE={q34['q4_s0_off_grid_ptfe_cells']['dbe_se_count']} ({q34['q4_s0_off_grid_ptfe_cells']['dbe_se_pct']}%), DBE SDCP={q34['q4_s0_off_grid_ptfe_cells']['dbe_sdcp_count']} ({q34['q4_s0_off_grid_ptfe_cells']['dbe_sdcp_pct']}%)")
    print(f"[Q5] viewer3d L10359 p998 residual note: color_ceiling={q5['rendered_color_ceiling_case']} vs label={q5['L10359_label_case_under_p998']} (mismatch={q5['ceiling_vs_label_mismatch']})")


if __name__ == "__main__":
    main()
