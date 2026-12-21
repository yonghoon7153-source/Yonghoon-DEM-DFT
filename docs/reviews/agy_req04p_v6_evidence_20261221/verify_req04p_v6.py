#!/usr/bin/env python3
"""Deterministic read-only verification script for REQ04P-V6-1221 (Antigravity review).

Reads ONLY allowed repository files (v6, v5, v6_changes, bpm mapping, pellet runner).
Never touches restricted result paths, never modifies repo files, stdlib-only.
"""
from __future__ import annotations

import fractions
import hashlib
import math
import pathlib
import re
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[3]
V6_PATH = REPO / "docs/reviews/w_ad_req04_pellet_prereg_draft_v6_20261221.md"
V5_PATH = REPO / "docs/reviews/w_ad_req04_pellet_prereg_draft_v5_20261221.md"
V6_MAP_PATH = REPO / "docs/reviews/w_ad_req04_pellet_v6_changes_20261221.md"
RUNNER_PATH = REPO / "scripts/req03_trackb_pellet_runner.py"
MAPPING_PATH = REPO / "scripts/req03_trackb_bpm_mapping.py"

if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from scripts.req03_trackb_bpm_mapping import MappingValidationError, map_bpm_bond  # noqa: E402


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def is_v6_history_line(lno: int) -> bool:
    return (
        (13 <= lno <= 24)
        or (46 <= lno <= 65)
        or (549 <= lno <= 622)
        or (712 <= lno <= 716)
        or (748 <= lno <= 836)
    )


def main() -> int:
    v6_bytes = V6_PATH.read_bytes()
    v5_bytes = V5_PATH.read_bytes()
    map_bytes = V6_MAP_PATH.read_bytes()

    v6_lines = v6_bytes.decode("utf-8").splitlines()
    v5_lines = v5_bytes.decode("utf-8").splitlines()
    map_lines = map_bytes.decode("utf-8").splitlines()

    print("=== [1] TARGET FILES, HASHES, ARITHMETIC REPRO, & HYGIENE ===")
    print(f"v6:     lines={len(v6_lines)} bytes={len(v6_bytes)} sha256={sha256_bytes(v6_bytes)}")
    print(f"v5:     lines={len(v5_lines)} bytes={len(v5_bytes)} sha256={sha256_bytes(v5_bytes)}")
    print(f"v6_map: lines={len(map_lines)} bytes={len(map_bytes)} sha256={sha256_bytes(map_bytes)}")

    # Extract and independently run v6_changes sec 4 python block
    py_start = map_lines.index("```python") + 1
    py_end = map_lines.index("```", py_start)
    txt_start = map_lines.index("```text", py_end) + 1
    txt_end = map_lines.index("```", txt_start)
    py_code = ("\n".join(map_lines[py_start:py_end]) + "\n").encode("utf-8")
    printed_out = ("\n".join(map_lines[txt_start:txt_end]) + "\n").encode("utf-8")
    with tempfile.NamedTemporaryFile(mode="wb", suffix=".py", delete=False) as tf:
        tf.write(py_code)
        tmp_py = pathlib.Path(tf.name)
    try:
        r1 = subprocess.run([sys.executable, "-B", "-I", str(tmp_py)], capture_output=True, check=True)
        r2 = subprocess.run([sys.executable, "-B", "-I", str(tmp_py)], capture_output=True, check=True)
    finally:
        tmp_py.unlink(missing_ok=True)
    print(
        f"v6_map_sec4_py:  sha256={sha256_bytes(py_code)} "
        f"match_claimed={sha256_bytes(py_code) == '363e52a3494e87df95040bab1597952a37784a28d1bd6e4c895938b0de883ad2'}"
    )
    print(
        f"v6_map_sec4_out: sha256={sha256_bytes(r1.stdout)} "
        f"run1_eq_run2={r1.stdout == r2.stdout} "
        f"eq_printed={r1.stdout == printed_out} "
        f"match_claimed={sha256_bytes(r1.stdout) == 'db1ffe0509ef3b724e65278889881e164590e2ec19d7032617eb9eac115199ba'}"
    )

    priv_pat = re.compile(
        "("
        + "/" + "home/"
        + "|" + "/" + "mnt/[a-z]/"
        + r"|[A-Za-z]:\\|@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|\b\d{1,3}(?:\.\d{1,3}){3}\b)",
        re.IGNORECASE,
    )
    for label, raw in [("v6", v6_bytes), ("v6_map", map_bytes)]:
        crlf = raw.count(b"\r\n")
        bom = raw.startswith(b"\xef\xbb\xbf")
        hits = sum(1 for ln in raw.decode("utf-8").splitlines() if priv_pat.search(ln))
        print(f"hygiene_{label}: crlf={crlf} bom={bom} priv_hits={hits}")

    print("\n=== [2] PART A2/A3: v5 -> v6 MAPPED LINES (116 PLACES) & WONTFIX CHECKS ===")
    eq_ok = eq_bad = s_cnt = r_cnt = 0
    for ln in map_lines[45:73]:
        if not ln.startswith("| `"):
            continue
        cols = [c.strip() for c in ln.split("|")[1:-1]]
        for l5_s, l6_s, op in re.findall(r"L(\d+)→L(\d+)([=SR])", cols[2]):
            l5, l6 = int(l5_s), int(l6_s)
            if op == "=":
                if v5_lines[l5 - 1] == v6_lines[l6 - 1]:
                    eq_ok += 1
                else:
                    eq_bad += 1
            elif op == "S":
                s_cnt += 1
            elif op == "R":
                r_cnt += 1
    print(f"mapped_116: eq_ok={eq_ok} eq_bad={eq_bad} S={s_cnt} R={r_cnt} total={eq_ok + eq_bad + s_cnt + r_cnt}")
    print(f"PA4-06_wontfix_L669_has_wcheck_no_pair={'wcheck_no_pair' in v6_lines[668]}")
    print(f"R04VA-P302_wontfix_L478_eq_v5_L392={v6_lines[477] == v5_lines[391]}")

    print("\n=== [3] P1-01: WEAK-GB HANDOVER TABLE (L412) vs G-S4-5 (L421) / G-S4-6 (L422) / L426 / L391 ===")
    l412 = v6_lines[411]
    l421 = v6_lines[420]
    required_cols = [
        ("omitted_repulsion_class", "G-S4-5 L421 & L426 & L391"),
        ("force_source", "G-S4-5 L421"),
        ("force_sign_test", "G-S4-5 L421"),
        ("pressure_history", "sec7-2 L391"),
        ("n_excluded_source", "G-S4-6 L422 & PA4-05"),
        ("n_excluded_geom", "G-S4-6 L422 & PA4-05"),
        ("frac_excluded_geom_S3", "G-S4-6 L422"),
        ("frac_excluded_geom_S4_increment", "G-S4-6 L422 & PA4-12"),
        ("exclusion_reasons", "G-S4-6 L422 & PA4-05"),
        ("n_break_S4", "G-S4-5 L421 & L426"),
        ("n_break_cum_since_S3", "L412 present (cumulative only)"),
    ]
    missing_cnt = 0
    for col, src in required_cols:
        present = col in l412
        if not present:
            missing_cnt += 1
        print(f"  col {col:32s}: in_L412={str(present):5s} ({src})")
    print(f"  missing_required_cols={missing_cnt}")
    print(
        f"  G-S4-5_L421_mentions_6-3-5_load_ratio_template={'6-3-5' in l421} "
        f"| mentions_6-3-6_primary_weak_gb_template={'6-3-6' in l421}"
    )

    print("\n=== [4] P1-02: AREA-WEIGHTED QUANTILE TIES, FLOAT64 VALUE FLIP, & qa_flags ===")
    def q_area_map_code(v: list[float], A: list[float], k: int) -> tuple[float, bool, bool, int]:
        pairs = sorted(zip(v, range(len(v)), A))
        tot = sum(A)
        c = 0.0
        for m, (x, _fid, a) in enumerate(pairs, start=1):
            c += a
            if 100.0 * c >= k * tot:
                return x, m == 1, m == len(pairs), m
        return pairs[-1][0], False, True, len(pairs)

    def q_area_text_grouped_exact(
        v: list[float], A_frac: list[fractions.Fraction], k: int
    ) -> tuple[float, bool, bool, int]:
        groups: dict[float, fractions.Fraction] = {}
        for x, a in zip(v, A_frac):
            groups[x] = groups.get(x, fractions.Fraction(0)) + a
        keys = sorted(groups)
        tot = sum(A_frac)
        c = fractions.Fraction(0)
        for g, x in enumerate(keys, start=1):
            c += groups[x]
            if 100 * c >= k * tot:
                return x, g == 1, g == len(keys), g
        raise RuntimeError("unreachable")

    # 4a: Tie-grouping mismatch on v6_map's OWN toy example
    v_toy = [0.0, 0.0, 0.3, 0.5, 0.6]
    A_toy_f = [fractions.Fraction(6, 100), fractions.Fraction(6, 100),
               fractions.Fraction(3, 10), fractions.Fraction(3, 10), fractions.Fraction(3, 10)]
    r_map_toy = q_area_map_code(v_toy, [float(a) for a in A_toy_f], 10)
    r_txt_toy = q_area_text_grouped_exact(v_toy, A_toy_f, 10)
    print(f"  4a_toy_k10: map_ungrouped={r_map_toy[:3]} (m={r_map_toy[3]}) vs text_grouped={r_txt_toy[:3]} (g={r_txt_toy[3]})")

    # 4b: Face-ID permutation flips q_eq_min under map code
    v_perm = [0.0, 0.0, 0.5]
    r_p1 = q_area_map_code(v_perm, [0.05, 0.15, 0.80], 10)
    r_p2 = q_area_map_code(v_perm, [0.15, 0.05, 0.80], 10)
    print(f"  4b_perm_k10: A=[0.05,0.15,0.80]->q_eq_min={r_p1[1]} (m={r_p1[3]}) vs A=[0.15,0.05,0.80]->q_eq_min={r_p2[1]} (m={r_p2[3]})")

    # 4c: Float64 knife-edge VALUE flip (100.0 * c >= k * tot)
    knife_cases = [
        ("k=10 A=[0.011,0.011,0.198]", [0.0, 0.0, 0.5],
         [fractions.Fraction(11, 1000), fractions.Fraction(11, 1000), fractions.Fraction(198, 1000)], 10),
        ("k=50 A=[0.009,0.009,0.009,0.027]", [0.0, 0.0, 0.0, 0.5],
         [fractions.Fraction(9, 1000)] * 3 + [fractions.Fraction(27, 1000)], 50),
        ("k=90 A=[0.1]*10", [0.0] * 9 + [0.5], [fractions.Fraction(1, 10)] * 10, 90),
    ]
    for label, vv, Af, kk in knife_cases:
        xm, _, _, mm = q_area_map_code(vv, [float(a) for a in Af], kk)
        xe, _, _, gg = q_area_text_grouped_exact(vv, Af, kk)
        print(f"  4c_knife {label}: exact_val={xe} (g={gg}) vs float64_val={xm} (m={mm})")

    # 4d: qa_flags occurrence check in v6
    qa_lines = [i + 1 for i, ln in enumerate(v6_lines) if "qa_flags" in ln]
    print(f"  4d_qa_flags_lines_in_v6={qa_lines} (defined_in_L362_or_L544={('qa_flags' in v6_lines[361]) or ('qa_flags' in v6_lines[543])})")

    print("\n=== [5] P1-03: DENOMINATOR SPLITS (orient_bin & bonded_faces) & 24-COL FACE_LIST RECONSTRUCTION ===")
    frac_bin_top = 1.0 - 0.866
    print(
        f"  5a_orient_bin |n_z|>=0.866 (isotropic share {frac_bin_top:.4f}): "
        f"bin_denom ub_count=0.3000 ub_area=0.0900 vs "
        f"global_denom ub_count={0.30*frac_bin_top:.4f} ub_area={0.09*frac_bin_top:.4f} "
        f"(ratio={1.0/frac_bin_top:.2f}x)"
    )
    for ub_a in (0.09, 0.50):
        ratio = 1.0 / (1.0 - ub_a)
        print(f"  5b_bonded_faces_phi_area_total (unbonded_area={ub_a:.2f}): bonded_denom/all_denom={ratio:.4f} ({(ratio-1)*100:+.2f}%)")

    # 5c: 2-bond face identical phi_f, different sigma_face
    E_GPa, nu, W = 22.06, 0.356, 0.11
    Estar = (E_GPa * 1e9) / (2.0 * (1.0 - nu * nu))
    def Tmax_MPa(a_um: float, w: float) -> float:
        return math.sqrt(4.0 * Estar * w / (math.pi * a_um * 1e-6)) * 1e-6
    AGB = 0.322
    fA = [0.10, 0.25]
    a_eq = math.sqrt((0.10**2 + 0.25**2) / 2.0)
    fB = [a_eq, a_eq]
    phi_A = sum(math.pi * a * a for a in fA) / AGB
    phi_B = sum(math.pi * a * a for a in fB) / AGB
    sig_A = sum(Tmax_MPa(a, W) * math.pi * a * a for a in fA) / AGB
    sig_B = sum(Tmax_MPa(a, W) * math.pi * a * a for a in fB) / AGB
    print(f"  5c_faceA a={fA}: phi={phi_A:.6f} sigma_face={sig_A:.4f} MPa")
    print(f"  5c_faceB a=[{a_eq:.6f},{a_eq:.6f}]: phi={phi_B:.6f} sigma_face={sig_B:.4f} MPa (diff={(sig_B/sig_A - 1)*100:+.2f}%)")

    print("\n=== [6] P1-04: O18 a_c >= R CRASH & RUNNER 80-BIN LINEAR QUANTIZATION / CLAMP ===")
    try:
        map_bpm_bond(E_GPa=E_GPa, nu=nu, R_um=0.5, a_um=0.5, W_Jm2=0.11, rho_g_cm3=1.64, r_s=1.0)
        crash_msg = "NO_ERROR"
    except MappingValidationError as exc:
        crash_msg = f"MappingValidationError: {exc}"
    print(f"  6a_map_bpm_bond(a=0.50, R=0.50): {crash_msg}")
    for d_over_R in (0.90, 0.95):
        a_geo = 0.5 * math.sqrt(2.0 * d_over_R - d_over_R * d_over_R)
        print(f"  6b_overlap d/R={d_over_R:.2f} at R=0.50um: a_geo={a_geo:.4f}um (>0.495 clamp={a_geo > 0.495})")

    # Exact reproduction of runner L384-396 (n_a_bins = 80 linear bins, a_lo = max(1e-3, min), a_hi = min(0.495, max))
    runner_txt = RUNNER_PATH.read_text(encoding="utf-8")
    print(
        f"  6c_runner_clamps_present: "
        f"a_lo_1e-3={'a_lo = max(1e-3, float(np.min(a_arr)))' in runner_txt} "
        f"a_hi_0.495={'a_hi = min(0.495, float(np.max(a_arr)))' in runner_txt} "
        f"n_a_bins_80={'n_a_bins: int = 80' in runner_txt}"
    )
    for a_min, a_max, a_test in [(1e-4, 0.35, 1e-4), (0.005, 0.35, 0.005), (0.01, 0.35, 0.01), (0.05, 0.52, 0.52)]:
        a_lo = max(1e-3, a_min)
        a_hi = min(0.495, a_max)
        hi_end = a_hi + 1e-9
        edges = [a_lo + (hi_end - a_lo) * k / 80.0 for k in range(81)]
        centers = [0.5 * (edges[k] + edges[k + 1]) for k in range(80)]
        # np.searchsorted(edges, a_test, side="right") - 1 clipped to [0, 79]
        bidx = 0
        for k, e in enumerate(edges):
            if a_test >= e:
                bidx = k
        bidx = max(0, min(79, bidx))
        a_bin = centers[bidx]
        print(
            f"  6d_quant(min={a_min}, max={a_max}, test={a_test}): "
            f"a_bin={a_bin:.5f} | a_ratio={a_bin/a_test:.3f} "
            f"phi_ratio={(a_bin/a_test)**2:.3f} Frc_ratio={(a_bin/a_test)**1.5:.3f}"
        )

    print("\n=== [7] P2-01, C3 WORD-SCAN, E4/E6 ARITHMETIC, & P3-01 CHECKS ===")
    # 7a: Multi-bond parallel linear-brittle peak force vs sum(F_rc)
    def kr_N_m(a_um: float) -> float:
        return 2.0 * Estar * (a_um * 1e-6)
    def Frc_uN(a_um: float, w: float) -> float:
        return Tmax_MPa(a_um, w) * math.pi * a_um * a_um
    def df_um(a_um: float, w: float) -> float:
        # F_rc (uN) / k_r (N/m = uN/um) -> um
        return Frc_uN(a_um, w) / kr_N_m(a_um)
    for a1, a2 in [(0.05, 0.25), (0.10, 0.25), (0.12, 0.25)]:
        sum_frc = Frc_uN(a1, 0.11) + Frc_uN(a2, 0.11)
        u1 = df_um(a1, 0.11)
        f_first = (kr_N_m(a1) + kr_N_m(a2)) * u1
        f_second = Frc_uN(a2, 0.11)
        f_peak = max(f_first, f_second)
        print(
            f"  7a_parallel(a1={a1},a2={a2}): sum_Frc={sum_frc:.4f}uN "
            f"F_first={f_first:.4f}({f_first/sum_frc*100:.1f}%) "
            f"F_peak={f_peak:.4f}({f_peak/sum_frc*100:.1f}%) "
            f"overestimate={(sum_frc/f_peak - 1)*100:.1f}%"
        )

    # 7b: Uncapped phi_f > 1 on small faces in comp_fixed025
    for agb_s in (0.10, 0.059):
        phi_s = math.pi * 0.25**2 / agb_s
        sig_s = Tmax_MPa(0.25, 0.11) * phi_s
        print(f"  7b_uncapped_phi(a=0.25, A_GB={agb_s}): phi={phi_s:.3f} G_face={phi_s:.3f}*W sigma_face={sig_s:.1f} MPa")

    # 7c: C3 word scan (non-history lines) & tag counts
    v6_txt = v6_bytes.decode("utf-8")
    for w_tok in ["버팀", "여유", "M_f", "판단"]:
        nh = [i + 1 for i, ln in enumerate(v6_lines) if (w_tok in ln and not is_v6_history_line(i + 1))]
        print(f"  7c_word '{w_tok}': non_hist_count={len(nh)}")
    print(
        f"  7c_tags_bracket: purpose={v6_txt.count('[v6 · 목적 정정]')} "
        f"d1={v6_txt.count('[v6 · D1 주 팔]')} name={v6_txt.count('[v6 · 이름]')}"
    )

    # 7d: P3-01 stale L408 phrase & litdb presence check
    print(f"  7d_L408_has_stale_phrase_위_넘김_표={'위 넘김 표' in v6_lines[407]}")
    for card in [
        "perera2024_fracture_toughening_solid_electrolytes_thesis.md",
        "ning2023_dendrite_initiation_propagation_li_ssb.md",
        "song2025_porous_argyrodite_modulus_fracture_toughness.md",
    ]:
        print(f"  7d_litdb_in_pin_tree({card}): {(REPO / 'litdb/papers' / card).exists()}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
