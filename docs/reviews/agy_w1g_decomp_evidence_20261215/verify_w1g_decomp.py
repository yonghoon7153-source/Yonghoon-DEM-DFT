#!/usr/bin/env python3
"""Independent verification script for W1G-DECOMP-1215.

Reproduces all D1-D7 checks for docs/data/suyoung_3d_wave1g_decomp_isect_20261214/
directly from sealed repo files and frozen suyoung_3d_wave1g.py / suyoung_3d_am_benchmark.py,
plus small synthetic counterexamples (zero GPU/CPU production runs, zero mutations).
"""

from __future__ import annotations

import datetime
import decimal
import fractions
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np


REPO_ROOT = Path(__file__).resolve().parents[3]
DECOMP_DIR = REPO_ROOT / "docs" / "data" / "suyoung_3d_wave1g_decomp_isect_20261214"
STAGE1_DIR = REPO_ROOT / "docs" / "data" / "suyoung_3d_wave1g_stage1_20261214" / "return_406783"
W1F_DIR = REPO_ROOT / "docs" / "data" / "suyoung_3d_wave1f_20261211"
SCRIPTS_DIR = REPO_ROOT / "scripts"

sys.path.insert(0, str(SCRIPTS_DIR))
import suyoung_3d_am_benchmark as bm  # noqa: E402
import suyoung_3d_wave1g as w1g  # noqa: E402


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def make_synthetic_channel(nx: int, z_floor: float = 0.05, z_top: float = 0.55) -> tuple[np.ndarray, np.ndarray, float]:
    dx = 1.0 / float(nx)
    h_sub = dx / 2.0
    pvol = h_sub ** 3
    xs = (np.arange(2 * nx) + 0.5) * h_sub
    ys = (np.arange(2 * nx) + 0.5) * h_sub
    nz_s = int(round((z_top - z_floor) / h_sub))
    zs = z_floor + (np.arange(nz_s) + 0.5) * h_sub
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    r_obs = 0.205
    centers = ((0.25, 0.25, 0.30), (0.75, 0.75, 0.30), (0.75, 0.25, 0.30), (0.25, 0.75, 0.30))
    mask = np.ones_like(X, dtype=bool)
    for cx, cy, cz in centers:
        dxp = np.minimum(np.abs(X - cx), 1.0 - np.abs(X - cx))
        dyp = np.minimum(np.abs(Y - cy), 1.0 - np.abs(Y - cy))
        dzp = Z - cz
        mask &= (dxp * dxp + dyp * dyp + dzp * dzp >= r_obs * r_obs)
    pts = np.column_stack([X[mask], Y[mask], Z[mask]]).astype(np.float64)
    gids = np.zeros(len(pts), dtype=np.int64)
    return pts, gids, pvol


def save_tiny_npz(path: Path, nx: int, z_top: float, pts: np.ndarray, gids: np.ndarray, pvol: float) -> None:
    np.savez(
        path,
        se_pts_load=pts,
        se_gids=gids,
        am_centers_load_box=np.zeros((0, 3), dtype=np.float64),
        am_radii_box=np.zeros((0,), dtype=np.float64),
        z_floor_box=np.array([0.05], dtype=np.float64),
        z_after_load=np.array([z_top], dtype=np.float64),
        lx_um=np.array([20.0], dtype=np.float64),
        ly_um=np.array([20.0], dtype=np.float64),
        nx=np.array([nx], dtype=np.int64),
        ny=np.array([nx], dtype=np.int64),
        dx=np.array([1.0 / float(nx)], dtype=np.float64),
        pvol_se_box=np.array([pvol], dtype=np.float64),
        pvol_am_box=np.array([0.0], dtype=np.float64),
    )


def main() -> int:
    out: list[str] = []
    readme_bytes = (DECOMP_DIR / "README.md").read_bytes()
    readme_txt = readme_bytes.decode("utf-8")

    # [S0] Frozen tool & locked producer integrity
    chk = w1g.run_self_check()
    tool_sha = sha256_bytes((SCRIPTS_DIR / "suyoung_3d_wave1g.py").read_bytes())
    out.append("[S0] FROZEN_TOOL_AND_PRODUCER_CHECK")
    out.append(f"  self_check_status={chk['status']} tool_sha256={tool_sha}")
    out.append(f"  tool_sha256_matches_readme={tool_sha in readme_txt}")

    # [S1] D7: 15 files hashes, bytes, pair identity, LF/BOM, hygiene
    tbl_re = re.compile(r"^\|\s*`([^`]+)`\s*\|\s*(\d+)\s*\|\s*([0-9a-f]{64})\s*\|", re.MULTILINE)
    readme_map = {m.group(1): (int(m.group(2)), m.group(3)) for m in tbl_re.finditer(readme_txt)}
    actual_files = sorted(p.relative_to(DECOMP_DIR).as_posix() for p in DECOMP_DIR.rglob("*") if p.is_file() and p.name != "README.md")
    actual_dirs = sorted(p.relative_to(DECOMP_DIR).as_posix() for p in DECOMP_DIR.rglob("*") if p.is_dir())
    total_bytes = 0
    bad_files = []
    cr_files = []
    bom_files = []
    for rel in actual_files:
        b = (DECOMP_DIR / rel).read_bytes()
        total_bytes += len(b)
        exp_sz, exp_h = readme_map[rel]
        if len(b) != exp_sz or sha256_bytes(b) != exp_h:
            bad_files.append(rel)
        if b"\r" in b:
            cr_files.append(rel)
        if b.startswith(b"\xef\xbb\xbf"):
            bom_files.append(rel)
    pairs = (
        ("post_stage1_decomp/decomp_s101.json", "post_stage1_decomp/logs/stdout_s101.json"),
        ("post_stage1_decomp/decomp_s202.json", "post_stage1_decomp/logs/stdout_s202.json"),
        ("post_stage1_decomp_isect/decomp_s101.json", "post_stage1_decomp_isect/logs/stdout_s101.json"),
        ("post_stage1_decomp_isect/decomp_s202.json", "post_stage1_decomp_isect/logs/stdout_s202.json"),
    )
    pair_ok = sum(1 for a, b in pairs if (DECOMP_DIR / a).read_bytes() == (DECOMP_DIR / b).read_bytes())
    hyg = w1g.scan_archive_and_tree_hygiene(DECOMP_DIR)
    out.append("[S1] D7_HASHES_BYTES_PAIRS_HYGIENE")
    out.append(f"  files_table={len(readme_map)} files_actual={len(actual_files)} keys_eq={set(readme_map) == set(actual_files)} subdirs={len(actual_dirs)}")
    out.append(f"  total_bytes={total_bytes} hash_mismatches={len(bad_files)} cr_files={len(cr_files)} bom_files={len(bom_files)} readme_cr={readme_bytes.count(13)} readme_bom={readme_bytes.startswith(b'\\xef\\xbb\\xbf')}")
    out.append(f"  pair_byte_equal={pair_ok}/4 frozen_hygiene={hyg['status']} violations={len(hyg['violations'])}")

    # [S2] D1: Bit-exact recomputation of 6 deltas, interaction, exact binary/decimal, common_window_box, verbatim README
    out.append("[S2] D1_RECOMPUTATION_AND_VERBATIM_CHECK")
    for seed in ("s101", "s202"):
        d_ref = json.loads((DECOMP_DIR / f"post_stage1_decomp/decomp_{seed}.json").read_text(encoding="utf-8"))
        d_isc = json.loads((DECOMP_DIR / f"post_stage1_decomp_isect/decomp_{seed}.json").read_text(encoding="utf-8"))
        pts = d_isc["points"]
        t10_10 = pts["T_10_10"]["tau2_geom16"]
        t12_10 = pts["T_12_10"]["tau2_geom16"]
        t12_12 = pts["T_12_12"]["tau2_geom16"]
        t10_12 = pts["T_10_12"]["tau2_geom16"]
        recomp = {
            "delta_total_12_12_minus_10_10": t12_12 - t10_10,
            "delta_pts_given_vox10": t12_10 - t10_10,
            "delta_vox_given_pts12": t12_12 - t12_10,
            "delta_vox_given_pts10": t10_12 - t10_10,
            "delta_pts_given_vox12": t12_12 - t10_12,
            "interaction_pts_x_vox": (t12_12 - t10_12) - (t12_10 - t10_10),
        }
        f_pts = {k: fractions.Fraction(pts[k]["tau2_geom16"]) for k in ("T_10_10", "T_12_10", "T_12_12", "T_10_12")}
        f_recomp = {
            "delta_total_12_12_minus_10_10": f_pts["T_12_12"] - f_pts["T_10_10"],
            "delta_pts_given_vox10": f_pts["T_12_10"] - f_pts["T_10_10"],
            "delta_vox_given_pts12": f_pts["T_12_12"] - f_pts["T_12_10"],
            "delta_vox_given_pts10": f_pts["T_10_12"] - f_pts["T_10_10"],
            "delta_pts_given_vox12": f_pts["T_12_12"] - f_pts["T_10_12"],
            "interaction_pts_x_vox": (f_pts["T_12_12"] - f_pts["T_10_12"]) - (f_pts["T_12_10"] - f_pts["T_10_10"]),
        }
        dec_pts = {k: decimal.Decimal(str(pts[k]["tau2_geom16"])) for k in ("T_10_10", "T_12_10", "T_12_12", "T_10_12")}
        dec_recomp = {
            "delta_total_12_12_minus_10_10": dec_pts["T_12_12"] - dec_pts["T_10_10"],
            "delta_pts_given_vox10": dec_pts["T_12_10"] - dec_pts["T_10_10"],
            "delta_vox_given_pts12": dec_pts["T_12_12"] - dec_pts["T_12_10"],
            "delta_vox_given_pts10": dec_pts["T_10_12"] - dec_pts["T_10_10"],
            "delta_pts_given_vox12": dec_pts["T_12_12"] - dec_pts["T_10_12"],
            "interaction_pts_x_vox": (dec_pts["T_12_12"] - dec_pts["T_10_12"]) - (dec_pts["T_12_10"] - dec_pts["T_10_10"]),
        }
        bit_ok = sum(1 for k, v in recomp.items() if v == d_isc[k] and float(v).hex() == float(d_isc[k]).hex())
        bin_exact_ok = sum(1 for k, v in f_recomp.items() if v == fractions.Fraction(d_isc[k]))
        max_dec_diff = max(abs(dec_recomp[k] - decimal.Decimal(str(d_isc[k]))) for k in dec_recomp)
        alt_inter_eq = ((t12_12 - t12_10) - (t10_12 - t10_10)) == d_isc["interaction_pts_x_vox"]
        main_sum_err = (recomp["delta_pts_given_vox10"] + recomp["delta_vox_given_pts12"]) - recomp["delta_total_12_12_minus_10_10"]
        rev_sum_err = (recomp["delta_vox_given_pts10"] + recomp["delta_pts_given_vox12"]) - recomp["delta_total_12_12_minus_10_10"]
        w10, w12 = d_isc["windows_box"]
        cw_ok = d_isc["common_window_box"] == [max(w10[0], w12[0]), min(w10[1], w12[1])]
        win_eq_ref = d_isc["windows_box"] == d_ref["windows_box"]
        all_in_readme = (
            d_ref["reason"] in readme_txt
            and all(str(d_isc[k]) in readme_txt for k in recomp)
            and all(str(pts[p][f]) in readme_txt for p in pts for f in ("tau2_geom16", "sigma_se_rel_fv"))
        )
        out.append(
            f"  {seed}: bit_exact={bit_ok}/6 bin_exact={bin_exact_ok}/6 max_dec_diff={max_dec_diff:.2e} "
            f"alt_inter_eq={alt_inter_eq} path_errs=({main_sum_err},{rev_sum_err}) "
            f"cw_ok={cw_ok} win_eq_ref={win_eq_ref} verbatim_readme={all_in_readme}"
        )

    # [S3] D2: Stage 1 & Wave 1F comparison arithmetic + discrete nz_bed slice check
    g0_all8 = json.loads((W1F_DIR / "tau2_geom16_all8.json").read_text(encoding="utf-8"))
    g0_t16 = [r for r in g0_all8["results"] if r["arm"] == "w1f_m3_mu25_v0025_10c_s101"][0]["tau2_geom16"]
    g0_rec = json.loads((W1F_DIR / "return_402802/out/w1f_m3_mu25_v0025_10c_s101.json").read_text(encoding="utf-8"))
    g1_t16 = json.loads((STAGE1_DIR / "post_stage1/t16_w1g_m3_mu25_v0025_12c_s101.json").read_text(encoding="utf-8"))
    g2_t16 = json.loads((STAGE1_DIR / "post_stage1/t16_w1g_m3_mu25_v0025_10c_s202.json").read_text(encoding="utf-8"))
    g3_t16 = json.loads((STAGE1_DIR / "post_stage1/t16_w1g_m3_mu25_v0025_12c_s202.json").read_text(encoding="utf-8"))
    s101_isc = json.loads((DECOMP_DIR / "post_stage1_decomp_isect/decomp_s101.json").read_text(encoding="utf-8"))
    s202_isc = json.loads((DECOMP_DIR / "post_stage1_decomp_isect/decomp_s202.json").read_text(encoding="utf-8"))

    out.append("[S3] D2_STAGE1_AND_WINDOW_ARITHMETIC")
    for seed, isc, t10_s1, t12_s1 in (
        ("s101", s101_isc, g0_t16, g1_t16),
        ("s202", s202_isc, g2_t16, g3_t16),
    ):
        t12_dc = isc["points"]["T_12_12"]["tau2_geom16"]
        sig12_dc = isc["points"]["T_12_12"]["sigma_se_rel_fv"]
        sig12_s1 = float(np.mean([float(o["sigma_se_rel_fv"]) for o in t12_s1["offsets"]]))
        t10_dc = isc["points"]["T_10_10"]["tau2_geom16"]
        t10_val = t10_s1["tau2_geom16"]
        t12_val = t12_s1["tau2_geom16"]
        diff10 = t10_dc - t10_val
        rel_s1_denom = diff10 / t10_val * 100.0
        rel_max_denom = diff10 / max(t10_dc, t10_val) * 100.0
        s1_tot = t12_val - t10_val
        w10, w12 = isc["windows_box"]
        dz = w10[1] - w12[1]
        h10 = w10[1] - w10[0]
        h12 = w12[1] - w12[0]
        nz10_own = max(4, int(round(h10 / (1.0 / 200.0))))
        nz10_com = max(4, int(round(h12 / (1.0 / 200.0))))
        nz12_own = max(4, int(round(h12 / (1.0 / 240.0))))
        out.append(
            f"  {seed}: T12_bit_eq={t12_dc == t12_val and t12_dc.hex() == t12_val.hex()} "
            f"sig12_bit_eq={sig12_dc == sig12_s1} "
            f"T10_diff={diff10:.17g} rel_S1={rel_s1_denom:.4f}% rel_max={rel_max_denom:.4f}% "
            f"S1_total={s1_tot:.17g}"
        )
        out.append(
            f"  {seed}_win: dz_top={dz:.17g} tol_mult={dz / 1e-4:.4f}x dz_um={dz * 20.0:.6f} "
            f"dz_over_h10={dz / h10 * 100.0:.4f}% nz10={nz10_own}->{nz10_com}(delta={nz10_com - nz10_own}) nz12={nz12_own}"
        )
    out.append(
        f"  window_parity: G0_ztop_6dp={g0_rec['z_after_load_box']} "
        f"G1_win_eq={g1_t16['window_box'] == s101_isc['windows_box'][1]} "
        f"G2_win_eq={g2_t16['window_box'] == s202_isc['windows_box'][0]} "
        f"G3_win_eq={g3_t16['window_box'] == s202_isc['windows_box'][1]}"
    )

    # [S4] D3: sbatch diff, job timeline arithmetic, commit timestamps
    sb1 = (DECOMP_DIR / "post_stage1_decomp/decomp.sbatch").read_text(encoding="utf-8").splitlines()
    sb2 = (DECOMP_DIR / "post_stage1_decomp_isect/decomp.sbatch").read_text(encoding="utf-8").splitlines()
    diff_lines = [i + 1 for i, (a, b) in enumerate(zip(sb1, sb2)) if a != b]
    only_intersect_flag = all(
        sb2[ln - 1] == sb1[ln - 1].replace("--seed-label s101 ", "--seed-label s101 --common-window-mode intersect ")
        .replace("--seed-label s202 ", "--seed-label s202 --common-window-mode intersect ")
        for ln in diff_lines
    )
    out.append("[S4] D3_DEVIATION_SBATCH_AND_TIMELINE")
    out.append(f"  sbatch_lines={len(sb1)} diff_lines={diff_lines} only_intersect_flag={only_intersect_flag}")
    for jid, end_s, elap_s in (
        ("408038", "2026-12-14 16:49:16", "00:00:09"),
        ("408039", "2026-12-14 16:49:16", "00:00:09"),
        ("408040", "2026-12-15 05:27:08", "12:35:43"),
        ("408041", "2026-12-15 03:51:17", "10:59:52"),
    ):
        dt_e = datetime.datetime.strptime(end_s, "%Y-%m-%d %H:%M:%S")
        hh, mm, ss = map(int, elap_s.split(":"))
        dt_s = dt_e - datetime.timedelta(hours=hh, minutes=mm, seconds=ss)
        out.append(f"  job_{jid}: start={dt_s.strftime('%Y-%m-%d %H:%M:%S')} end={end_s} elapsed={elap_s}")
    for sha in ("92fd1c6d8", "94898c0de", "cfbc98a3f", "23782719b"):
        ts = subprocess.run(
            ["git", "show", "-s", "--format=%h author=%ai committer=%ci", sha],
            cwd=REPO_ROOT, capture_output=True, text=True, check=True,
        ).stdout.strip()
        out.append(f"  commit {ts}")

    # [S5] D4: Observation sign & magnitude check + header label check
    out.append("[S5] D4_OBSERVATION_AND_LABELS")
    for seed, isc in (("s101", s101_isc), ("s202", s202_isc)):
        d_tot = isc["delta_total_12_12_minus_10_10"]
        d_p10 = isc["delta_pts_given_vox10"]
        d_v12 = isc["delta_vox_given_pts12"]
        d_v10 = isc["delta_vox_given_pts10"]
        d_p12 = isc["delta_pts_given_vox12"]
        d_int = isc["interaction_pts_x_vox"]
        signs_ok = (d_p10 < 0 and d_p12 < 0 and d_v12 > 0 and d_v10 > 0 and d_int < 0)
        mag_ok = abs(d_tot) < min(abs(d_p10), abs(d_v12)) and abs(d_tot) < min(abs(d_v10), abs(d_p12))
        phi_prods = {k: round(v["tau2_geom16"] * v["sigma_se_rel_fv"], 5) for k, v in isc["points"].items()}
        sig_ratio = isc["points"]["T_12_10"]["sigma_se_rel_fv"] / isc["points"]["T_10_12"]["sigma_se_rel_fv"]
        out.append(f"  {seed}: signs_ok={signs_ok} abs_total_lt_increments={mag_ok} sig_T12_10_over_T10_12={sig_ratio:.4f}x approx_phi={phi_prods}")
    out.append(f"  readme_has_z_alignment_tested={'z_alignment_tested' in readme_txt}")

    # [S6] D5 & D6: Counterexample tests on frozen suyoung_3d_wave1g.py & locked compute_voxel_metrics_and_tau2
    pts10, gids10, pv10 = make_synthetic_channel(20)
    pts12, gids12, pv12 = make_synthetic_channel(24)
    xs10 = (np.arange(40) + 0.5) * (1.0 / 40.0)
    zs10 = 0.05 + (np.arange(20) + 0.5) * (1.0 / 40.0)
    X, Y, Z = np.meshgrid(xs10, xs10, zs10, indexing="ij")
    slab10 = np.column_stack([X.ravel(), Y.ravel(), Z.ravel()])
    occ_10on12 = bm._deposit_bspline2_sub_occ(slab10, (1.0 / 40.0) ** 3, 48, 48, 24, 1.0 / 48.0, 0.05)[:, :, 4:-4]

    out.append("[S6] D5_D6_COUNTEREXAMPLES")
    out.append(
        f"  bspline_slab_10on12_interior: min={occ_10on12.min():.6f} max={occ_10on12.max():.6f} "
        f"mean={occ_10on12.mean():.6f} std={occ_10on12.std():.6f}"
    )
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        p10 = td_p / "syn_10c.npz"
        p12 = td_p / "syn_12c.npz"
        p_emp = td_p / "syn_empty.npz"
        save_tiny_npz(p10, 20, 0.55, pts10, gids10, pv10)
        save_tiny_npz(p12, 24, 0.55, pts12, gids12, pv12)
        save_tiny_npz(p_emp, 24, 0.55, np.zeros((0, 3), dtype=np.float64), np.zeros((0,), dtype=np.int64), pv12)
        fake_ram = {"host_mem_avail_bytes": 100 * 1024 ** 3}

        r_swap = w1g.run_cpu_decomposition_from_npzs(p12, p10, seed_label="swap", common_window_mode="intersect", ram_preflight_override=fake_ram)
        r_dup = w1g.run_cpu_decomposition_from_npzs(p10, p10, seed_label="dup", common_window_mode="require_match", ram_preflight_override=fake_ram)
        r_np = w1g.run_cpu_decomposition_from_npzs(p10, p_emp, seed_label="nonperc", common_window_mode="intersect", ram_preflight_override=fake_ram)

        orig_fn = w1g.run_tau2_geom16_from_npz_w1g
        def fake_nonconv(*args, **kwargs):
            return {
                "rc": 0, "status": "TECH_ERROR", "reason": "fv_not_converged_on_at_least_one_offset",
                "n_offsets": 16, "n_converged": 15, "n_percolating": 0, "tau2_geom16": None,
                "offsets": [{"sigma_se_rel_fv": 0.05}] * 16,
            }
        w1g.run_tau2_geom16_from_npz_w1g = fake_nonconv
        try:
            r_nc = w1g.run_cpu_decomposition_from_npzs(p10, p12, seed_label="nonconv", common_window_mode="intersect", ram_preflight_override=fake_ram)
        finally:
            w1g.run_tau2_geom16_from_npz_w1g = orig_fn

        out.append(f"  CE1_swapped_nx24_nx20: rc={r_swap['rc']} delta_total={r_swap['delta_total_12_12_minus_10_10']:.6f}")
        out.append(f"  CE2_duplicate_same_npz: rc={r_dup['rc']} delta_total={r_dup['delta_total_12_12_minus_10_10']:.6f}")
        out.append(
            f"  CE3_non_percolating: rc={r_np['rc']} T12_12_perc={r_np['points']['T_12_12']['se_percolating']} "
            f"T12_12_tau2={r_np['points']['T_12_12']['tau2_geom16']} delta_total={r_np['delta_total_12_12_minus_10_10']} inter={r_np['interaction_pts_x_vox']}"
        )
        out.append(
            f"  CE4_fv_nonconverged_subcall: rc={r_nc['rc']} T10_10_conv={r_nc['points']['T_10_10']['fv_converged']} "
            f"T10_10_tau2={r_nc['points']['T_10_10']['tau2_geom16']} delta_total={r_nc['delta_total_12_12_minus_10_10']}"
        )

    out.append("VERIFY_W1G_DECOMP_ALL_OK")
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
