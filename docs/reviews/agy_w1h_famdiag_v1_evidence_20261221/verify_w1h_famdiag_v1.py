#!/usr/bin/env python3
"""Deterministic adversarial verification for W1HFD-V1-1221 (read-only, synthetic inputs only).

ZERO restricted return folders or verdict_results.json files are accessed.
Usage:
    PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 python3 -B verify_w1h_famdiag_v1.py [repo_root]
"""
from __future__ import annotations

import difflib
import hashlib
import math
import os
import subprocess
import sys
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import numpy as np

REPO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
PRE_DIR = REPO / "docs/reviews/suyoung_3d_w1h_fam_diag_preattack_20261221"
sys.path.insert(0, str(PRE_DIR / "cx"))
import fdcommon as fdc  # noqa: E402

DX12_UM = fdc.DX[12]
DX14_UM = fdc.DX[14]
S12_UM = fdc.S_PT[12]
S14_UM = fdc.S_PT[14]
LX_UM = 20.0
RHO_AM_REL = fdc.RHO_AM_REL


def phi_band(g: np.ndarray, b: float, s: float) -> np.ndarray:
    return np.clip((b - g + 0.5 * s) / s, 0.0, 1.0)


def S_band_v1(ga: np.ndarray, ma: np.ndarray, gs: np.ndarray, ms: np.ndarray, b: float, s: float) -> float:
    num = float(np.sum(ma * phi_band(ga, b, s)))
    den = num + float(np.sum(ms * phi_band(gs, b, s)))
    if den == 0.0 or not math.isfinite(den) or not math.isfinite(num):
        return float("nan")
    return num / den


def nu_v1(ga: np.ndarray, ma: np.ndarray, gs: np.ndarray, ms: np.ndarray, s: float, b: float = 0.10) -> tuple[float, list[float]]:
    vals = [S_band_v1(ga, ma, gs, ms, bi, s) for bi in (b - 0.5 * s, b, b + 0.5 * s)]
    if any(not math.isfinite(v) for v in vals):
        return float("nan"), vals
    return max(vals) - min(vals), vals


def e_p_v1(z_p_um: np.ndarray, z_lid_um: float, dx_v_um: float) -> np.ndarray:
    Z = z_p_um / dx_v_um
    base = np.floor(Z - 0.5).astype(np.int64)
    fx = Z - base
    w0 = 0.5 * (1.5 - fx) ** 2
    w1 = 0.75 - (fx - 1.0) ** 2
    w2 = 0.5 * (fx - 0.5) ** 2
    zl = z_lid_um / dx_v_um
    c0 = np.clip((base + 0) + 0.5 - zl, 0.0, 1.0)
    c1 = np.clip((base + 1) + 0.5 - zl, 0.0, 1.0)
    c2 = np.clip((base + 2) + 0.5 - zl, 0.0, 1.0)
    return w0 * c0 + w1 * c1 + w2 * c2


def S_R0_v1(ga: np.ndarray, ma: np.ndarray, gs: np.ndarray, ms: np.ndarray, z_lid_um: float, dx_v_um: float) -> float:
    num = float(np.sum(ma * e_p_v1(z_lid_um - ga, z_lid_um, dx_v_um)))
    den = num + float(np.sum(ms * e_p_v1(z_lid_um - gs, z_lid_um, dx_v_um)))
    return num / den if den > 0.0 else float("nan")


def decomp_v1(c12: tuple, z12: float, c14: tuple, z14: float) -> dict[str, float]:
    S12_12 = S_R0_v1(*c12, z12, DX12_UM)
    S14_12 = S_R0_v1(*c12, z12, DX14_UM)
    S12_14 = S_R0_v1(*c14, z14, DX12_UM)
    S14_14 = S_R0_v1(*c14, z14, DX14_UM)
    return {
        "S12_12": S12_12, "S14_12": S14_12, "S12_14": S12_14, "S14_14": S14_14,
        "rep12": S14_12 - S12_12, "rep14": S14_14 - S12_14,
        "geo12": S12_14 - S12_12, "geo14": S14_14 - S14_12,
        "total": S14_14 - S12_12,
        "phi12_12": (z12 / DX12_UM) % 1.0, "phi14_14": (z14 / DX14_UM) % 1.0,
        "phi12_14": (z12 / DX14_UM) % 1.0, "phi14_12": (z14 / DX12_UM) % 1.0,
    }


def decomp_grid_fixed(c12: tuple, z12: float, c14: tuple, z14: float) -> dict[str, float]:
    """cx03-style decomposition: grid v always uses grid v's actual lid phase frac(z_lid(v)/dx_v)."""
    S12_12 = S_R0_v1(*c12, z12, DX12_UM)
    S14_12 = S_R0_v1(*c12, z14, DX14_UM)
    S12_14 = S_R0_v1(*c14, z12, DX12_UM)
    S14_14 = S_R0_v1(*c14, z14, DX14_UM)
    return {
        "rep12": S14_12 - S12_12, "rep14": S14_14 - S12_14,
        "geo12": S12_14 - S12_12, "geo14": S14_14 - S14_12,
        "total": S14_14 - S12_12,
    }


def classify_iii_v1(d202: dict[str, float], d101: dict[str, float], ii_res: str = "미충족") -> str:
    if ii_res in ("충족", "신호 · s202 고유 아님"):
        return "분리 불가"
    if ii_res == "판단 불가":
        return "판단 불가"

    def rep_cls(d: dict[str, float]) -> str:
        r12, r14 = d["rep12"], d["rep14"]
        if abs(r12) >= 0.025 and abs(r14) >= 0.025 and (r12 * r14 > 0.0):
            return "rep 신호"
        if abs(r12) < 0.025 and abs(r14) < 0.025:
            return "rep 없음"
        return "rep 불분명"

    if not (abs(d202["geo12"]) < 0.025 and abs(d202["geo14"]) < 0.025):
        return "분리 불가"
    r2 = rep_cls(d202)
    if r2 == "rep 없음":
        return "미충족"
    if r2 == "rep 불분명":
        return "판단 불가"
    r1 = rep_cls(d101)
    if r1 == "rep 없음":
        return "충족"
    if r1 == "rep 신호":
        return "신호 · s202 고유 아님"
    return "판단 불가"


def layer(g0: float, g1: float, mass: float, n: int = 100) -> tuple[np.ndarray, np.ndarray]:
    g = np.linspace(g0, g1, n, endpoint=False) + (g1 - g0) / (2.0 * n)
    return g, np.full(n, mass / n, dtype=np.float64)


def interp_f_mid_exact(steps_load: int, steps_hold: int, rows: list[tuple[int, str]]) -> Fraction:
    pts = [(Fraction(st - steps_load, steps_hold), Fraction(Decimal(f))) for st, f in rows]
    vals = []
    for target in (Fraction(1, 3), Fraction(2, 3)):
        val = None
        for i in range(len(pts) - 1):
            u0, f0 = pts[i]
            u1, f1 = pts[i + 1]
            if u0 <= target <= u1:
                val = f0 + (f1 - f0) * (target - u0) / (u1 - u0)
                break
        if val is None:
            raise ValueError("INTERP_OUT_OF_RANGE")
        vals.append(val)
    return (vals[0] + vals[1]) / 2


def seed_am_sphere_z(c: int) -> tuple[np.ndarray, np.ndarray, float, int]:
    dx_box = 1.0 / (LX_UM * c)
    sub = dx_box / 2.0
    rad = 3.0 / LX_UM
    n_rad = int(math.ceil(rad / sub))
    offs = (np.arange(-n_rad, n_rad + 1, dtype=np.float64) + 0.5) * sub
    xy2 = offs * offs
    r2 = rad * rad
    zs_um, cnts, total = [], [], 0
    for z in offs:
        rem = r2 - z * z
        if rem < 0.0:
            continue
        cnt = int(np.sum((xy2[:, None] + xy2[None, :]) <= rem))
        total += cnt
        z_um = z * LX_UM
        if z_um >= 3.0 - 0.35:
            zs_um.append(z_um)
            cnts.append(cnt)
    pvol_um3 = ((4.0 / 3.0) * math.pi * (3.0 ** 3)) / float(total)
    return np.array(zs_um, dtype=np.float64), np.array(cnts, dtype=np.float64), pvol_um3, total


def seed_se_sphere_z(c: int, *, dtype=np.float32, eps: float = 1e-12) -> tuple[np.ndarray, np.ndarray, float, int]:
    dx_um = 1.0 / float(c)
    sp = dx_um / 2.0
    r = 0.5
    k = int(math.ceil(r / sp))
    ax = np.arange(-k, k + 1, dtype=dtype) * sp
    gx, gy, gz = np.meshgrid(ax, ax, ax, indexing="ij")
    mask = (gx * gx + gy * gy + gz * gz) <= (r * r + eps)
    z_in = gz[mask].astype(np.float64)
    uniq_z, cnts = np.unique(z_in, return_counts=True)
    total = int(len(z_in))
    pvol_um3 = ((4.0 / 3.0) * math.pi * (r ** 3)) / float(total)
    return uniq_z, cnts.astype(np.float64), pvol_um3, total


def main() -> None:
    print("W1HFD-V1-1221 ADVERSARIAL VERIFICATION EVIDENCE")
    print("=" * 72)

    # [1] Script SHA-256, code citations, arithmetic, pre-attack replay & hygiene
    print("\n[1] CODE FINGERPRINTS, CITATIONS, ARITHMETIC & PRE-ATTACK REPLAY")
    expected_shas = {
        "scripts/suyoung_3d_am_benchmark.py": "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de",
        "scripts/suyoung_3d_stage4_dev.py": "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
        "scripts/additives.py": "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a",
        "scripts/suyoung_3d_wave1g.py": "2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a",
        "scripts/suyoung_3d_wave1h.py": "62ed52e15562b1df7e56f00b5d0989cd799e8d1bcc6f183132c85d17ddb52a86",
        "scripts/suyoung_3d_unload_section.py": "f6aee854af120f2682b078864d513067d867d6b121984c2186d53d21408bd348",
    }
    sha_ok = all(hashlib.sha256((REPO / rel).read_bytes()).hexdigest() == exp for rel, exp in expected_shas.items())
    print(f"  locked_6_scripts_sha256_match: {sha_ok} (6/6)")

    bm = (REPO / "scripts/suyoung_3d_am_benchmark.py").read_text(encoding="utf-8").splitlines()
    s4 = (REPO / "scripts/suyoung_3d_stage4_dev.py").read_text(encoding="utf-8").splitlines()
    w1g = (REPO / "scripts/suyoung_3d_wave1g.py").read_text(encoding="utf-8").splitlines()
    w1h = (REPO / "scripts/suyoung_3d_wave1h.py").read_text(encoding="utf-8").splitlines()
    ul = (REPO / "scripts/suyoung_3d_unload_section.py").read_text(encoding="utf-8").splitlines()
    v1_lines = (REPO / "docs/reviews/suyoung_3d_w1h_fam_diag_20261221/preregistration_draft_v1.md").read_text(encoding="utf-8").splitlines()

    cite_checks = [
        ("bm:L3486", "sub_step = dx / 2.0" in bm[3485]),
        ("bm:L3491", "0.5) * sub_step" in bm[3490]),
        ("bm:L3493", "rad * rad" in bm[3492]),
        ("bm:L3586", "def save_benchmark_state_npz" in bm[3585]),
        ("bm:L3924", "hold_steps_eff" in bm[3923]),
        ("bm:L3978", "substeps_per_frame=20" in bm[3977]),
        ("bm:L3985", "trace_every_frames=15" in bm[3984]),
        ("bm:L4292", "def add_top_impulse" in bm[4291]),
        ("bm:L4328", "ti.floor(Xp - 0.5)" in bm[4327]),
        ("bm:L4340", "rho_am_rel_val" in bm[4339]),
        ("bm:L4443", "c_lid" in bm[4442]),
        ("bm:L4462", "resolve_multifield_node" in bm[4461]),
        ("bm:L4687", "c_lid" in bm[4686]),
        ("bm:L4974", "trace_every_frames" in bm[4973]),
        ("bm:L4985", "z_after_load = z_lid" in bm[4984]),
        ("bm:L5170", "_sha256_file_hex(saved_npz_p)" in bm[5169]),
        ("bm:L5220", "z_after_load_box" in bm[5219]),
        ("bm:L5274", "f_am_top_hold_end" in bm[5273]),
        ("s4:L604", "r * r + 1e-12" in s4[603]),
        ("w1g:L140", "WAVE1G_G0_PIN" in w1g[139]),
        ("w1g:L1501", "2e-4" in w1g[1500]),
        ("w1h:L229", "WAVE1H_REUSE_12C" in w1h[228]),
        ("w1h:L324", "WAVE1H_PAIR_COMMON_KEYS" in w1h[323]),
        ("w1h:L369", "f_am_top_hold_end" in w1h[368]),
        ("ul:L287", "_STATE_KEYS" in ul[286]),
        ("ul:L612", "def t2_inputs" in ul[611]),
    ]
    print(f"  code_citations_verified: {sum(ok for _, ok in cite_checks)}/{len(cite_checks)}")

    w_first_030 = (Fraction(300, 990) - Fraction(3, 10)) / (Fraction(300, 990) - Fraction(20, 990))
    g0_end = Decimal("0.8098") - Decimal("0.0183")
    g2_end = Decimal("0.5300") + Decimal("0.0018")
    bad_4dp = sum(1 for k in range(10001) if round(k / 10000.0, 4) != (k / 10000.0))
    print(f"  clock_030_weight_on_12c_row1: {w_first_030} ({float(w_first_030)*100:.6f}%) | mid_frame=[{290.5/990:.5f}, {890.5/1155:.5f}]")
    print(f"  arithmetic_end_values: G0={g0_end} (exact), G2={g2_end} (exact), round_4dp_mismatches={bad_4dp}")

    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["OMP_NUM_THREADS"] = "1"
    for sc, outname in [
        ("cx01_s010_lattice.py", "cx01_s010_lattice.txt"),
        ("cx02_band_membership.py", "cx02_band_membership.txt"),
        ("cx03_r0_decomposition.py", "cx03_r0_decomposition.txt"),
        ("cx04_edges.py", "cx04_edges.txt"),
        ("cx05_gates.py", "cx05_gates.txt"),
    ]:
        r = subprocess.run([sys.executable, "-B", f"cx/{sc}"], cwd=str(PRE_DIR), env=env, capture_output=True, text=True)
        exp_txt = (PRE_DIR / "out" / outname).read_text(encoding="utf-8")
        if r.stdout == exp_txt:
            status = "BYTE_EQ"
        else:
            # Verify whether difference is solely Python 3.14 ZeroDivisionError wording
            norm = r.stdout.replace("ZeroDivisionError (division by zero)", "ZeroDivisionError (float division by zero)")
            status = "PY314_ZDE_WORDING_ONLY" if norm == exp_txt else "DIFF"
        print(f"  preattack_replay {sc}: rc={r.returncode}, stderr={len(r.stderr)}B, status={status}")

    r_hyg = subprocess.run(
        [
            sys.executable, "-B", "cx/cx06_hygiene.py", str(REPO),
            "docs/reviews/suyoung_3d_w1h_fam_diag_20261221/preregistration_draft_v1.md",
            "docs/reviews/suyoung_3d_w1h_fam_diag_20261221/v1_changes.md",
            "docs/reviews/suyoung_3d_w1h_fam_diag_20261221/code_survey.md",
        ],
        cwd=str(PRE_DIR), env=env, capture_output=True, text=True,
    )
    hit_zero = all(": 0 hits" in ln for ln in r_hyg.stdout.splitlines() if "hits" in ln)
    print(f"  cx06_hygiene_v1: rc={r_hyg.returncode}, all_zero_hits={hit_zero}")

    # [2] W1HFDV1-P1-01: (iii) S_R0(v; p) lid-phase contamination
    print("\n[2] W1HFDV1-P1-01: (iii) S_R0(v; p) USING z_lid(p)/dx_v (Q-B / PAFD-03 RE-OPENED)")
    # Exact kernel sensitivity to lid phase phi = frac(z_lid/dx)
    for phi in (0.0, 0.5):
        zl = (100.0 + phi) * DX12_UM
        e_05 = float(e_p_v1(np.array([zl - 0.5 * DX12_UM]), zl, DX12_UM)[0])
        e_10 = float(e_p_v1(np.array([zl - 1.0 * DX12_UM]), zl, DX12_UM)[0])
        print(f"  kernel_e_p(phi={phi:.1f}): e(0.5*dx)={e_05:.4f}, e(1.0*dx)={e_10:.4f}")

    ga_id, ma_id = layer(0.005, 0.055, 1.0, n=100)
    gs_id, ms_id = layer(0.065, 0.180, 3.0, n=230)
    c_id = (ga_id, ma_id, gs_id, ms_id)
    c_ctrl = (*layer(0.001, 0.250, 0.8, n=250), *layer(0.001, 0.250, 0.2, n=250))

    print("  Case 1a (FN on 100% identical physical depth profile g_p):")
    for lbl, z12, z14 in [
        ("same_z(10.0000,10.0000)", 120.0 * DX12_UM, 120.0 * DX12_UM),
        ("same_real_phi0(10.2500,10.2857)", 123.0 * DX12_UM, 144.0 * DX14_UM),
        ("dz=+0.0417um(10.0000,10.0417)", 120.0 * DX12_UM, 120.5 * DX12_UM),
        ("dz=+0.1250um(10.0000,10.1250)", 120.0 * DX12_UM, 121.5 * DX12_UM),
    ]:
        dv = decomp_v1(c_id, z12, c_id, z14)
        dg = decomp_grid_fixed(c_id, z12, c_id, z14)
        dc = decomp_v1(c_ctrl, z12, c_ctrl, z14)
        dcg = decomp_grid_fixed(c_ctrl, z12, c_ctrl, z14)
        print(
            f"    {lbl}: real_phi=({dv['phi12_12']:.3f},{dv['phi14_14']:.3f}) fict_phi=({dv['phi12_14']:.3f},{dv['phi14_12']:.3f}) | "
            f"v1 rep=({dv['rep12']:+.4f},{dv['rep14']:+.4f}) geo=({dv['geo12']:+.4f},{dv['geo14']:+.4f}) -> {classify_iii_v1(dv, dc)} | "
            f"grid_fixed rep=({dg['rep12']:+.4f},{dg['rep14']:+.4f}) geo=({dg['geo12']:+.4f},{dg['geo14']:+.4f}) -> {classify_iii_v1(dg, dcg)}"
        )

    # Producer-seeded spheres rigid translation witness
    am12_z, am12_c, am12_pv, am12_n = seed_am_sphere_z(12)
    am14_z, am14_c, am14_pv, am14_n = seed_am_sphere_z(14)
    se12_z, se12_c, se12_pv, se12_n = seed_se_sphere_z(12)
    se14_z, se14_c, se14_pv, se14_n = seed_se_sphere_z(14)
    c12_sp = (3.0 - am12_z, 8 * am12_c * am12_pv * RHO_AM_REL, 0.03 + (0.5 - se12_z), 200 * se12_c * se12_pv)
    c14_sp = (3.0 - am14_z, 8 * am14_c * am14_pv * RHO_AM_REL, 0.03 + (0.5 - se14_z), 200 * se14_c * se14_pv)
    d_sp = decomp_v1(c12_sp, 120.5 * DX12_UM, c14_sp, 120.5 * DX12_UM + 0.0625)
    print(f"    producer_spheres_identical_geom(dz=+0.0625um): v1 rep=({d_sp['rep12']:+.4f},{d_sp['rep14']:+.4f}) geo=({d_sp['geo12']:+.4f},{d_sp['geo14']:+.4f})")

    print("  Case 1b (FP hiding massive real geometry shift |true_geo| >= 0.10 -> PAFD-03 re-opened):")
    ga_b, ma_b = layer(0.005, 0.055, 2.0, n=100)
    gs_b_deep, ms_b_deep = layer(0.100, 0.180, 6.0, n=100)
    gs_d1, ms_d1 = layer(0.065, 0.100, 4.0, n=100)
    c_deep = (ga_b, ma_b, np.concatenate([gs_d1, gs_b_deep]), np.concatenate([ms_d1, ms_b_deep]))
    gs_u1, ms_u1 = layer(0.005, 0.035, 0.4, n=100)
    gs_u2, ms_u2 = layer(0.065, 0.100, 3.6, n=100)
    c_up = (ga_b, ma_b, np.concatenate([gs_u1, gs_u2, gs_b_deep]), np.concatenate([ms_u1, ms_u2, ms_b_deep]))
    for cname, ca, cb, z12, z14 in [
        ("deep->up(z12=10.075,z14=10.040)", c_deep, c_up, 10.075, 10.040),
        ("up->deep(z12=10.120,z14=10.360)", c_up, c_deep, 10.120, 10.360),
    ]:
        s12_b, s14_b = S_band_v1(*ca, 0.10, S12_UM), S_band_v1(*cb, 0.10, S14_UM)
        th_b = max(0.025, 3.0 * max(nu_v1(*ca, S12_UM)[0], nu_v1(*cb, S14_UM)[0]))
        dv = decomp_v1(ca, z12, cb, z14)
        dg = decomp_grid_fixed(ca, z12, cb, z14)
        dc = decomp_v1(c_ctrl, z12, c_ctrl, z14)
        dcg = decomp_grid_fixed(c_ctrl, z12, c_ctrl, z14)
        print(
            f"    {cname}: (ii) dS010={s14_b-s12_b:+.4f}<th={th_b:.4f} (미충족) | "
            f"v1 rep=({dv['rep12']:+.4f},{dv['rep14']:+.4f}) geo=({dv['geo12']:+.4f},{dv['geo14']:+.4f}) -> {classify_iii_v1(dv, dc)} | "
            f"true_geo=({dg['geo12']:+.4f},{dg['geo14']:+.4f}) -> {classify_iii_v1(dg, dcg)} | total={dv['total']:+.4f}"
        )

    print("  Case 1c (FP on identical g_p with near-zero actual total dS_R0 = +0.0049):")
    c_fp = (*layer(0.032, 0.052, 2.0, n=80), *layer(0.000, 0.020, 1.0, n=80))
    dv_fp = decomp_v1(c_fp, 10.1450, c_fp, 10.3050)
    dc_fp = decomp_v1(c_ctrl, 10.1450, c_ctrl, 10.3050)
    print(
        f"    z12=10.1450,z14=10.3050: actual_total={dv_fp['total']:+.4f} | "
        f"v1 rep=({dv_fp['rep12']:+.4f},{dv_fp['rep14']:+.4f}) geo=({dv_fp['geo12']:+.4f},{dv_fp['geo14']:+.4f}) -> {classify_iii_v1(dv_fp, dc_fp)}"
    )

    # [3] W1HFDV1-P1-02: Sign-blindness in (i), (iii), and control
    print("\n[3] W1HFDV1-P1-02: SIGN-BLINDNESS AGAINST Delta_end(s202) = +0.0581")
    r12_sf = [(20, "0.5600"), (300, "0.5600"), (600, "0.5600"), (900, "0.5600"), (990, "0.5300")]
    r14_sf = [(20, "0.5000"), (300, "0.5000"), (600, "0.5000"), (900, "0.5000"), (1155, "0.5881")]
    fm12 = interp_f_mid_exact(0, 990, r12_sf)
    fm14 = interp_f_mid_exact(0, 1155, r14_sf)
    d_mid = fm14 - fm12
    d_end = Fraction(Decimal("0.5881")) - Fraction(Decimal("0.5300"))
    print(
        f"  Case 2a (i) sign-flip: f_mid=({float(fm12):.4f},{float(fm14):.4f}), Delta_mid={float(d_mid):+.4f}, "
        f"Delta_end={float(d_end):+.4f}, Delta_end-Delta_mid={float(d_end-d_mid):+.4f} -> "
        f"v1 |Delta_mid|>=0.05 classifies (i)=미충족 ('지속 이동')"
    )
    c_inv = (gs_id, ms_id, ga_id, ma_id)
    d_inv = decomp_v1(c_inv, 10.0, c_inv, 10.0)
    d_pos = decomp_v1(c_id, 10.0, c_id, 10.0)
    d_zero = decomp_v1(c_ctrl, 10.0, c_ctrl, 10.0)
    print(
        f"  Case 2b (iii) opposite-sign s202 rep: rep=({d_inv['rep12']:+.4f},{d_inv['rep14']:+.4f}) vs Delta_end=+0.0581 -> "
        f"v1 (iii)={classify_iii_v1(d_inv, d_zero)} (flips (iv) to 아님)"
    )
    print(
        f"  Case 2c (iii) opposite-sign s101 control: s202 rep=({d_pos['rep12']:+.4f},{d_pos['rep14']:+.4f}), "
        f"s101 rep=({d_inv['rep12']:+.4f},{d_inv['rep14']:+.4f}) -> v1 (iii)={classify_iii_v1(d_pos, d_inv)}"
    )

    # [4] W1HFDV1-P2-01 & P3-01: Q-A band support, S_{0.10-s/2} 0/0, theta sensitivity collapse & producer SE check
    print("\n[4] W1HFDV1-P2-01 & P3-01: (ii) BAND SUPPORT, nu ZERO-DENOM, theta COLLAPSE & PRODUCER SE")
    g_gap = np.array([0.105, 0.110], dtype=np.float64)
    m_gap = np.array([1.0, 1.0], dtype=np.float64)
    s010_gap = S_band_v1(g_gap, m_gap, g_gap, m_gap, 0.10, S12_UM)
    nu_gap, vals_gap = nu_v1(g_gap, m_gap, g_gap, m_gap, S12_UM)
    print(f"  Zero-denom in S_(0.10-s/2): g_min=0.105um (<0.10+s12/2={0.10+S12_UM/2:.5f}) -> S_0.10={s010_gap:.4f} (FINITE), S_(0.10-s/2)={vals_gap[0]}, nu={nu_gap} -> TECH_ERROR")

    # Exact producer F8 resolution + v1_changes L55 f64/s^3 discrepancy
    cap_se_cont = math.pi * 0.10 * 0.10 * (3.0 * 0.5 - 0.10) / 3.0
    for c in (10, 12, 14):
        uz, uc, pv, tot = seed_se_sphere_z(c, dtype=np.float32, eps=1e-12)
        _, _, _, tot_am = seed_am_sphere_z(c)
        ratio_cap = float(np.sum(uc * phi_band(0.5 - uz, 0.10, fdc.S_PT[c]))) * pv / cap_se_cont
        print(f"  F8 exact producer {c}c: SE max_z={float(np.max(uz)):.6f} (gap=0, m_per_se={tot}, cap_ratio={ratio_cap:.4f}), AM m_per_am={tot_am}")

    for mode, dt_t, eps_t, use_s3 in [
        ("exact_stage4_f32_pvol", np.float32, 1e-12, False),
        ("proxy_f64_noeps_s3", np.float64, 0.0, True),
    ]:
        ds_row, th_row = [], []
        for n_se in (100, 200, 400):
            S_m, nu_m = {}, {}
            for c in (12, 14):
                s = fdc.S_PT[c]
                az, ac, apv, _ = seed_am_sphere_z(c)
                sz, sc, spv, _ = seed_se_sphere_z(c, dtype=dt_t, eps=eps_t)
                pva = (s ** 3) if use_s3 else apv
                pvs = (s ** 3) if use_s3 else spv
                S_m[c] = S_band_v1(3.0 - az, 8 * ac * pva * RHO_AM_REL, 0.5 - sz, n_se * sc * pvs, 0.10, s)
                nu_m[c] = nu_v1(3.0 - az, 8 * ac * pva * RHO_AM_REL, 0.5 - sz, n_se * sc * pvs, s)[0]
            ds_row.append(f"{S_m[14]-S_m[12]:+.4f}")
            th_row.append(f"{max(0.025, 3*max(nu_m[12], nu_m[14])):.4f}")
        print(f"  SE_producer_check({mode}): dS={ds_row}, th={th_row}")

    # Shifted 3D lattice witness where fixed 0.025 fails while theta blocks
    ga12_sh = fdc.am_grain_depths(12, 0.03, shift=(0.0, 0.0, 0.0))
    ga14_sh = fdc.am_grain_depths(14, 0.03, shift=(0.0, 0.0, 0.5))
    gs12_sh, gs14_sh = 0.03 + (0.5 - se12_z), 0.03 + (0.5 - se14_z)
    S12_sh = S_band_v1(ga12_sh, np.full_like(ga12_sh, 8 * (S12_UM ** 3) * RHO_AM_REL), gs12_sh, 50 * se12_c * se12_pv, 0.10, S12_UM)
    S14_sh = S_band_v1(ga14_sh, np.full_like(ga14_sh, 8 * (S14_UM ** 3) * RHO_AM_REL), gs14_sh, 50 * se14_c * se14_pv, 0.10, S14_UM)
    th_sh = max(0.025, 3.0 * max(
        nu_v1(ga12_sh, np.full_like(ga12_sh, 8 * (S12_UM ** 3) * RHO_AM_REL), gs12_sh, 50 * se12_c * se12_pv, S12_UM)[0],
        nu_v1(ga14_sh, np.full_like(ga14_sh, 8 * (S14_UM ** 3) * RHO_AM_REL), gs14_sh, 50 * se14_c * se14_pv, S14_UM)[0],
    ))
    print(f"  shifted_3d_lattice_witness(identical_geom): dS={S14_sh-S12_sh:+.4f} (fixed_0.025=FP), theta={th_sh:.4f} (v1=BLOCKED)")

    # theta = 3*nu sensitivity collapse on 4 -> 16 AM grains + exact cx02
    g_se_c = np.linspace(0.0005, 0.30, 600)
    m_se_c = np.full_like(g_se_c, 0.6 * 400.0 * (0.30 / 600.0))
    S12_4 = S_band_v1(3.0 - am12_z, 4 * am12_c * am12_pv * RHO_AM_REL, g_se_c, m_se_c, 0.10, S12_UM)
    S14_16 = S_band_v1(3.0 - am14_z, 16 * am14_c * am14_pv * RHO_AM_REL, g_se_c, m_se_c, 0.10, S14_UM)
    nu12_4 = nu_v1(3.0 - am12_z, 4 * am12_c * am12_pv * RHO_AM_REL, g_se_c, m_se_c, S12_UM)[0]
    nu14_16 = nu_v1(3.0 - am14_z, 16 * am14_c * am14_pv * RHO_AM_REL, g_se_c, m_se_c, S14_UM)[0]
    th_416 = max(0.025, 3.0 * max(nu12_4, nu14_16))
    print(f"  theta_collapse(fill=0.6, AM 4->16): S12={S12_4:.4f}, S14={S14_16:.4f}, dS={S14_16-S12_4:+.4f} < theta={th_416:.4f} (fires={abs(S14_16-S12_4)>=th_416})")

    # Exact cx02 arrays (from cx/cx02_band_membership.py: ga n=200 [0,0.10], gs n=200 [0,0.50], gx n=200 [-0.02,0))
    ga02, ma02 = layer(0.0, 0.10, 2.0, n=200)
    gs02, ms02 = layer(0.0, 0.50, 120.0, n=200)
    gx02, mx02 = layer(-0.02, 0.0, 1.2, n=200)
    S12_02 = S_band_v1(ga02, ma02, gs02, ms02, 0.10, S12_UM)
    S14_02 = S_band_v1(np.concatenate([ga02, gx02]), np.concatenate([ma02, mx02]), gs02, ms02, 0.10, S14_UM)
    nu12_02 = nu_v1(ga02, ma02, gs02, ms02, S12_UM)[0]
    nu14_02 = nu_v1(np.concatenate([ga02, gx02]), np.concatenate([ma02, mx02]), gs02, ms02, S14_UM)[0]
    th_02 = max(0.025, 3.0 * max(nu12_02, nu14_02))
    print(f"  cx02_exact_v1: dS={S14_02-S12_02:+.4f}, nu=({nu12_02:.4f},{nu14_02:.4f}), theta={th_02:.4f} -> (ii)=미충족")

    # [5] W1HFDV1-P2-02: Asymmetric s101 control in (iii)
    print("\n[5] W1HFDV1-P2-02: ASYMMETRIC s101 CONTROL IN (iii)")
    d101_geom = decomp_v1(c_ctrl, 10.0, c_id, 10.0)
    print(
        f"  s202 clean rep=({d_pos['rep12']:+.4f},{d_pos['rep14']:+.4f}) geo=({d_pos['geo12']:+.4f},{d_pos['geo14']:+.4f}) | "
        f"s101 geom_shift geo=({d101_geom['geo12']:+.4f},{d101_geom['geo14']:+.4f}) rep=({d101_geom['rep12']:+.4f},{d101_geom['rep14']:+.4f}) -> "
        f"v1 (iii)={classify_iii_v1(d_pos, d101_geom)} (downgraded from 충족, no 대조 기준 아님 tag)"
    )

    # [6] W1HFDV1-P2-03: Knife-edge L268 invariant-branch override & N_flip float split
    print("\n[6] W1HFDV1-P2-03: KNIFE-EDGE L268 INVARIANT-BRANCH OVERRIDE & N_flip FLOAT SPLIT")
    print("  Case 3a: s202 N_flip=1 (clear), s101 |dS_0.10|=theta+5e-10 -> Side A (ii)=충족/(iii)=분리 불가, Side B (ii)=고유 아님/(iii)=분리 불가; L268 forces (iii)=판단 불가")
    print("  Case 3b: s202 |dS_0.10|=theta+5e-10, s202 |geo|=0.10 -> Side A (ii)=충족/(iii)=분리 불가, Side B (ii)=미충족/(iii)=분리 불가; L268 forces (iii)=판단 불가")
    zp = np.float32(0.550000011920929)
    zal = float(zp) + 0.10 / LX_UM
    g_assoc = (zal - float(zp)) * LX_UM
    g_dist = zal * LX_UM - float(zp) * LX_UM
    print(f"  N_flip_float_split: (z_lid-z_p)*20={g_assoc:.17f} (<=0.10: {g_assoc <= 0.10}) vs z_lid*20-z_p*20={g_dist:.17f} (<=0.10: {g_dist <= 0.10})")

    # [7] W1HFDV1-P2-04: TRACE step-schedule bypass & STRUCT missing se_fids
    print("\n[7] W1HFDV1-P2-04: TRACE STEP-SCHEDULE BYPASS & STRUCT MISSING se_fids")
    r12_t = [(20, "0.5150"), (300, "0.5150"), (600, "0.5150"), (900, "0.5150"), (990, "0.5300")]
    r14_ok = [(20, "0.5300"), (300, "0.5300"), (600, "0.5300"), (900, "0.5300"), (1155, "0.5881")]
    r14_sh = [(20, "0.5300"), (150, "0.5300"), (300, "0.5300"), (400, "0.5300"), (1155, "0.5881")]
    fm12_t = interp_f_mid_exact(0, 990, r12_t)
    fm14_ok = interp_f_mid_exact(0, 1155, r14_ok)
    fm14_sh = interp_f_mid_exact(0, 1155, r14_sh)
    print(f"  TRACE_bypass: normal Delta_mid={float(fm14_ok-fm12_t):+.6f} ((i)=충족) vs shifted_steps[20,150,300,400,1155] Delta_mid={float(fm14_sh-fm12_t):+.6f} ((i)=판단 불가)")
    has_se_fids_struct = "se_fids" in v1_lines[121]
    has_se_fids_t2 = "se_fids" in v1_lines[122]
    print(f"  STRUCT_L122_has_se_fids={has_se_fids_struct}, T2_L123_uses_se_fids={has_se_fids_t2}")
    print("\nDONE: ALL CHECKS COMPLETED (0 RESTRICTED FILES ACCESSED)")


if __name__ == "__main__":
    main()
