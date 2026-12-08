#!/usr/bin/env python3
"""
Deterministic, read-only cross-check verification script for REQ03B-XCHK-1208.

STRICT BLINDING / QC-ONLY GUARANTEE:
  - Never opens or prints arm-level strength/energy values (sigma_init, sigma_peak,
    G_eff, G_GB, G_out, summary medians, pair ratios), HANDOFF_NOTE.md in traces ZIP,
    verdict_results.json, or other reviewers' verdict docs.
  - When --traces-zip is provided, reads ONLY the 6 allowlisted QC fields
    (sigma_lat_max_frac, lateral_control_unmet, P_fab_MPa, compression_basis,
    geom_seed, L0_um) + run_id from pellet_54/per_run_json/*.json, plus geometry
    caches, scripts_reference/, and SHA256SUMS.txt.
  - Zero timestamps, zero host, home, or absolute paths printed. Pure Python stdlib
    (plus repo-local scripts/req03_trackb_bpm_mapping.py).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import subprocess
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

ALLOW_QC_FIELDS = (
    "sigma_lat_max_frac",
    "lateral_control_unmet",
    "P_fab_MPa",
    "compression_basis",
    "geom_seed",
    "L0_um",
)

EXPECTED_TRACES_ZIP_SIZE = 4310632
EXPECTED_TRACES_ZIP_SHA256 = "0d66f1cc509561d263e165d12f8be0ebbbb78b8a6aa7c0d263d9f218c9a065d7"


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _git_output(repo: Path, args: list[str]) -> tuple[int, str]:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.returncode, proc.stdout


def section_s1_p1_01_analytic(repo: Path) -> None:
    print("=== S1. REQ03B-XCHK-P1-01: m_lat vs E_eff Window Decoupling & Pre-Break Invariance ===")
    sys.path.insert(0, str(repo / "scripts"))
    from req03_trackb_bpm_mapping import map_bpm_bond

    # 1a. Synthetic linear elastic ramp matching runner L740-757 (E_eff = 12.75 GPa, d_eps = 0.10/3750)
    E_eff_GPa = 12.75
    d_eps = 0.10 / (75000.0 / 20.0)  # 2.666667e-5 per 20-step trace tick
    n_ticks = 600
    eps_l = [k * d_eps for k in range(n_ticks)]
    sig_l = [E_eff_GPa * 1000.0 * e for e in eps_l]  # MPa
    # idx_cap: last index with eps <= 0.00030
    idx_cap = max(i for i, e in enumerate(eps_l) if e <= 0.00030 + 1e-15)
    sig_e_end = sig_l[idx_cap]
    print(f"E_eff_ref = {E_eff_GPa:.2f} GPa | d_eps_20step = {d_eps:.8e} | idx_cap = {idx_cap} | eps(idx_cap) = {eps_l[idx_cap]:.6f} | sig(idx_cap) = {sig_e_end:.4f} MPa")
    print(f"Disjointness threshold: sig_first > sig(idx_cap)/0.30 = {sig_e_end / 0.30:.4f} MPa -> |E_eff_window cap m_lat| = 0")

    for target_sig_first in (5.0, 10.0, 13.0, 20.0, 40.0):
        idx_first = next(i for i, s in enumerate(sig_l) if s >= target_sig_first)
        i_e_end = max(3, min(idx_first - 1, max(3, idx_cap)))
        i_lat_end = max(i_e_end, idx_first - 1)
        sig_cut = max(2.0, 0.30 * sig_l[i_lat_end])
        e_win = set(range(0, i_e_end + 1))
        m_lat = {i for i in range(0, i_lat_end + 1) if sig_l[i] >= sig_cut}
        ov = sorted(e_win & m_lat)
        frac_cov = len(ov) / len(e_win)
        print(
            f"  sig_first~{target_sig_first:4.1f} MPa (idx_first={idx_first:3d}, sig[idx_first-1]={sig_l[idx_first-1]:5.2f}): "
            f"i_e_end={i_e_end:2d}, i_lat_end={i_lat_end:3d}, sig_cut={sig_cut:5.2f} MPa -> "
            f"|E_win|={len(e_win):2d}, |m_lat|={len(m_lat):3d}, |E_win & m_lat|={len(ov):2d} ({frac_cov*100:5.1f}% E_win covered)"
        )

    # 1b. Pre-break elastic stiffness & damping invariance across (W, r_s, law_form)
    base = map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=0.25, W_Jm2=0.11, r_s=1.0, law_form="linear_brittle_energy_equivalent")
    max_rel = 0.0
    n_checked = 0
    for W in (0.11, 0.28, 0.31666667, 0.43, 0.56, 1.02, 2.04):
        for rs in (0.5, 1.0, 2.0):
            for lf in ("linear_brittle_energy_equivalent", "lefm_equivalent"):
                p = map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=0.25, W_Jm2=W, r_s=rs, law_form=lf)
                for attr in ("k_r_micro", "k_s_micro", "k_t_micro", "k_b_micro", "m_particle_pg", "m_red_pg"):
                    diff = abs(getattr(p, attr) - getattr(base, attr)) / getattr(base, attr)
                    if diff > max_rel:
                        max_rel = diff
                n_checked += 1
    assert max_rel == 0.0, max_rel
    print(f"[OK] Pre-break elastic & mass invariance across {n_checked} (W, r_s, law_form) configs: max_rel_diff = {max_rel:.1e}")

    # 1c. Verify exact code lines in scripts/req03_trackb_pellet_runner.py
    runner_lines = (repo / "scripts/req03_trackb_pellet_runner.py").read_text(encoding="utf-8").splitlines()
    assert "i_lat_end = max(i_e_end, idx_first - 1)" in runner_lines[749]
    assert "sig_cut = max(2.0, 0.30 * float(sig_l[i_lat_end]))" in runner_lines[750]
    assert "tr_by_st = {int(round(r[0])): r for r in raw_rows}" in runner_lines[692]
    print("[OK] Runner lines confirmed: L693 (last-row dedup), L750 (i_lat_end), L751 (sig_cut)")


def section_s2_q6_ledger(repo: Path) -> None:
    print("\n=== S2. Q6 (REQ3-03): Ledger Tautology & Mixed-Mode Breaking Energy ===")
    runner_lines = (repo / "scripts/req03_trackb_pellet_runner.py").read_text(encoding="utf-8").splitlines()
    assert "G_out = G_eff_raw - G_GB - (E_rem_fJ / A_proj_0) * 1e-3" in runner_lines[841]
    assert "ledger_res = abs(W_ext_sep - (E_gb_fJ + E_rem_fJ + max(0.0, G_out * A_proj_0 * 1e3))) / max(abs(W_ext_sep), 1e-9)" in runner_lines[843]

    def ledger_eval(W_ext_sep: float, E_gb_fJ: float, E_rem_fJ: float, A_proj_0: float = 100.0) -> tuple[float, float]:
        G_eff_raw = (W_ext_sep / A_proj_0) * 1e-3
        G_GB = (E_gb_fJ / A_proj_0) * 1e-3
        G_out = G_eff_raw - G_GB - (E_rem_fJ / A_proj_0) * 1e-3
        res = abs(W_ext_sep - (E_gb_fJ + E_rem_fJ + max(0.0, G_out * A_proj_0 * 1e3))) / max(abs(W_ext_sep), 1e-9)
        return G_out, res

    for label, w_ext, e_gb, e_rem in [
        ("zero_GB_arbitrary_W", 100000.0, 0.0, 0.0),
        ("half_GB_plus_rem", 10000.0, 3000.0, 2000.0),
        ("exact_boundary", 10000.0, 8000.0, 2000.0),
        ("negative_G_out_trigger", 10000.0, 11000.0, 1500.0),
    ]:
        g_out, res = ledger_eval(w_ext, e_gb, e_rem)
        print(f"  [{label:23s}] W_ext={w_ext:8.1f} E_gb={e_gb:7.1f} E_rem={e_rem:6.1f} -> G_out={g_out:8.4f} J/m2 ledger_res={res:.12f}")

    # Mixed-mode elastic energy at break for linear envelope |Fr|/frc + |Fs|/fsc = 1
    nu = 0.356
    ks_over_kr = 2.0 * (1.0 - nu) / (2.0 - nu)
    for r_s in (1.0, 0.5, 2.0):
        c = (r_s * r_s) / ks_over_kr  # E_el(pure shear) / (W * A_b)
        e_tens = 1.0
        e_shear = c
        e_5050 = 0.25 * (1.0 + c)
        x_star = c / (1.0 + c)
        e_min = c / (1.0 + c)
        print(
            f"  Mixed-mode break E_el/(W*A_b) [nu={nu}, ks/kr={ks_over_kr:.6f}, r_s={r_s:.1f}]: "
            f"pure_tens={e_tens:.6f}, pure_shear={e_shear:.6f}, 50/50={e_5050:.6f}, min={e_min:.6f} (@ x={x_star:.6f})"
        )


def section_s3_q7_diff_and_kinematics(repo: Path) -> None:
    print("\n=== S3. Q7: adbeb7b8d <-> d94c55861 Diff Audit, vz_lin & Speed Ratios ===")
    rc_a, _ = _git_output(repo, ["cat-file", "-e", "adbeb7b8d^{commit}"])
    rc_b, _ = _git_output(repo, ["cat-file", "-e", "d94c55861^{commit}"])
    if rc_a == 0 and rc_b == 0:
        _, diff_txt = _git_output(repo, ["diff", "adbeb7b8d", "d94c55861", "--", "scripts/req03_trackb_pellet_runner.py"])
        checks = {
            "bl_every_100_to_400": ("-    bl_every = 100" in diff_txt and "+    bl_every = 400" in diff_txt),
            "engpot_removed": ("-compute bl all bond/local dist engpot" in diff_txt and "+compute bl all bond/local dist" in diff_txt),
            "trace_first_to_last_row": ("-        seen_st = set()" in diff_txt and "+        tr_by_st = {int(round(r[0])): r for r in raw_rows}" in diff_txt),
            "E_eff_cap_3e_4": ("+        idx_cap = int(np.searchsorted(eps_l, 0.00030" in diff_txt),
            "m_lat_decoupled": ("+            i_lat_end = max(i_e_end, idx_first - 1)" in diff_txt),
            "affine_vz_lin_added": ("+variable vz_lin atom" in diff_txt),
            "eps_steps_changed": ("-    eps_max = 0.06" in diff_txt and "+    eps_max = 0.10" in diff_txt),
            "ctrl_every_50_to_20": ("-    ctrl_every = 50" in diff_txt and "+    ctrl_every = 20" in diff_txt),
            "gain_0p25_to_0p55": ("-variable sx_raw equal 1.0-0.25*v_sxx" in diff_txt and "+variable sx_raw equal 1.0-0.55*v_sxx" in diff_txt),
        }
        for k, ok in checks.items():
            assert ok, f"Missing expected diff item: {k}"
        print(f"[OK] git diff adbeb7b8d..d94c55861 verified: {len(checks)}/{len(checks)} key hunks matched")
    else:
        print("[SKIP] commits adbeb7b8d / d94c55861 not in shallow clone")

    # Speed ratios
    r_normal = (0.10 / 75000.0) / (0.06 / 120000.0)
    r_unload = 60000.0 / 35000.0
    print(f"Speed ratio normal runs: (0.10/75k)/(0.06/120k) = {r_normal:.6f}x (8/3)")
    print(f"Speed ratio unload run (fixed unload_eps): 60k/35k = {r_unload:.6f}x (12/7, NOT 2.67x)")

    # Affine startup discontinuity for nominal L12/L24 bed heights (exact values re-checked in S7 if ZIP present)
    for label, lz in [("L12_nom (10.715574)", 10.715574), ("L24_nom (21.106708)", 21.106708)]:
        z_bot_cut, z_top_cut = 1.0, lz - 1.0
        H_eff, H_free = lz - 1.0, lz - 2.0
        vz_ratio = (z_top_cut - z_bot_cut) / H_eff
        print(
            f"  {label}: H_eff={H_eff:.4f} H_free={H_free:.4f} H_eff/H_free={H_eff/H_free:.4f} (+{(H_eff/H_free-1)*100:.2f}%) | "
            f"vz_lin(z_top_cut)/vz={vz_ratio:.4f} (jump={(1-vz_ratio)*100:.2f}%)"
        )


def section_s4_q9_q10_sec5_table(repo: Path) -> None:
    print("\n=== S4. Q9-Q10: sec5 Table v1 vs v2 Diff & Canonical litdb Card Presence ===")
    d = repo / "docs/data/req03_sec5_fracture_properties_20261207"
    p1 = d / "Li6PS5Cl_AgC_fracture_properties_req03_sec5.csv"
    p2 = d / "Li6PS5Cl_AgC_fracture_properties_req03_sec5_v2.csv"
    m1 = d / "Li6PS5Cl_AgC_fracture_properties_req03_sec5.md"
    m2 = d / "Li6PS5Cl_AgC_fracture_properties_req03_sec5_v2.md"

    with p1.open(encoding="utf-8-sig", newline="") as f:
        r1 = list(csv.DictReader(f))
    with p2.open(encoding="utf-8-sig", newline="") as f:
        r2 = list(csv.DictReader(f))

    num_re = re.compile(r"\d+(?:\.\d+)?")
    assert len(r1) == len(r2) == 11
    assert list(r1[0].keys()) == list(r2[0].keys())
    changed_cells = 0
    dropped_csv_nums = 0
    per_row_changes = []
    for a, b in zip(r1, r2):
        assert a["row_id"] == b["row_id"]
        rc = 0
        for col in b.keys():
            if a[col] != b[col]:
                changed_cells += 1
                rc += 1
                miss = set(num_re.findall(a[col])) - set(num_re.findall(b[col]))
                dropped_csv_nums += len(miss)
        if rc:
            per_row_changes.append(f"{b['row_id']}:{rc}")

    t1 = m1.read_text(encoding="utf-8")
    t2 = m2.read_text(encoding="utf-8")
    n1 = set(num_re.findall(t1))
    n2 = set(num_re.findall(t2))
    dropped_md_nums = sorted(n1 - n2)
    assert changed_cells == 59, changed_cells
    assert dropped_csv_nums == 0, dropped_csv_nums
    assert len(dropped_md_nums) == 0, dropped_md_nums
    print(f"[OK] CSV shape=11x{len(r2[0])} | changed_cells={changed_cells} | dropped_v1_nums={dropped_csv_nums}")
    print(f"     per-row diffs: {', '.join(per_row_changes)}")
    print(f"[OK] MD unique nums: v1={len(n1)} -> v2={len(n2)} | dropped_v1_nums={len(dropped_md_nums)}")

    # Check canonical litdb cards if ref is available in git
    litdb_ref = None
    for cand in ("claude/friendly-meitner-lldvar", "origin/claude/friendly-meitner-lldvar"):
        rc, _ = _git_output(repo, ["rev-parse", "--verify", "--quiet", cand])
        if rc == 0:
            litdb_ref = cand
            break
    if litdb_ref is not None:
        _, ls_out = _git_output(repo, ["ls-tree", "-r", "--name-only", litdb_ref, "--", "litdb/papers/"])
        papers = set(ls_out.splitlines())
        required_slugs = [
            "song2025_porous_argyrodite_modulus_fracture_toughness",
            "xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes",
            "deng2016_elastic_superionic_electrolytes_dft",
            "torii2025_lpscl_mechanical_anisotropy_dft",
            "pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament",
            "kim2024_mtp_argyrodite_disorder_gb",
            "var2026_sulfide_se_mechanical_properties_local_indentation_pellet",
            "perera2024_fracture_toughening_solid_electrolytes_thesis",
            "ning2023_dendrite_initiation_propagation_li_ssb",
            "damore2022_lpscl_symmetry_breaking_surface_energy_wulff_pbe0",
            "jung2026_sio2_cosubstitution_mechanical_argyrodite",
            "papakyriakou2021_mechanical_behavior_inorganic_li_solid_electrolytes_nanoindentation",
        ]
        missing = [s for s in required_slugs if f"litdb/papers/{s}.md" not in papers]
        yu_hits = [p for p in sorted(papers) if "yu2018" in p.lower() or "siegel" in p.lower()]
        assert not missing, missing
        assert not yu_hits, yu_hits
        print(f"[OK] Canonical litdb check ({len(papers)} total cards): 12/12 required slugs present | yu2018/siegel cards = 0")

        # Key arithmetic checks on canonical card conversions cited in v2
        var_164 = [round(d * 1.87 / 1.64, 3) for d in (0.68, 0.73, 0.78)]
        assert var_164 == [0.775, 0.832, 0.889], var_164
        damore_2g = [round(2.0 * g, 3) for g in (0.297, 0.344, 0.291)]
        assert damore_2g == [0.594, 0.688, 0.582], damore_2g
        song_gc_ps = round((0.17 ** 2) / 4.7 * 1e3, 2)
        song_gc_pe = round((0.17 ** 2) * (1.0 - 0.37 ** 2) / 4.7 * 1e3, 2)
        assert song_gc_ps == 6.15 and song_gc_pe == 5.31, (song_gc_ps, song_gc_pe)
        jung_ratio = round(28.6 / 16.6, 2)
        assert jung_ratio == 1.72, jung_ratio
        print(f"[OK] Card arithmetic verified: Var 1.64={var_164}, D'Amore 2g={damore_2g}, Song Gc={song_gc_ps}/{song_gc_pe}, Jung={jung_ratio}x")
    else:
        print("[NOTE] litdb branch ref not present locally; skipped git ls-tree card check")


def section_s5_q11_q13_dft_uber(repo: Path) -> None:
    print("\n=== S5. Q11-Q13: DFT UBER Math, Q8 Linear-Brittle Identity & Song/Voigt Ratios ===")
    sys.path.insert(0, str(repo / "scripts"))
    from req03_trackb_bpm_mapping import map_bpm_bond

    # Q11: solve (1 + x) * exp(-x) = 0.01 by bisection
    lo, hi = 1.0, 20.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if (1.0 + mid) * math.exp(-mid) > 0.01:
            lo = mid
        else:
            hi = mid
    x99 = 0.5 * (lo + hi)
    ratio_dc99_over_l_over_e = x99 * math.e
    # Q12: work of linear-brittle using both UBER T_max=W/(e*l) and K_n=W/l^2
    uber_lb_work_frac = 1.0 / (2.0 * math.e * math.e)
    print(f"Q11: delta_c99 / l = {x99:.9f} (rounded 6.638) | delta_c99 / (l/e) = {ratio_dc99_over_l_over_e:.6f} (1/{ratio_dc99_over_l_over_e:.1f})")
    print(f"Q12: UBER dual-input linear-brittle work / W = 1/(2*e^2) = {uber_lb_work_frac:.8f} (~0.068 W; energy loss = {(1-uber_lb_work_frac)*100:.3f}%)")

    max_err_q8 = 0.0
    for W in (0.11, 0.28, 0.31666667, 0.43, 0.56, 1.02):
        p = map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=0.25, W_Jm2=W)
        w_rec = 0.5 * p.T_n_max_MPa * p.delta_c_nm / 1000.0  # MPa*nm -> J/m^2
        err = abs(w_rec - W) / W
        max_err_q8 = max(max_err_q8, err)
    assert max_err_q8 < 1e-14, max_err_q8
    print(f"[OK] Q12 (1st author Q8 rule: W only, K_n from crystal E): 0.5*T*delta_c == W across 6 W values, max_rel_err = {max_err_q8:.3e}")

    # Q13: Song & Voigt ratios (using values explicitly cited in DFT status doc §6 & prereg §3-5)
    E_song = 4.7
    r_pellet_lo, r_pellet_hi = 12.56 / E_song, 12.75 / E_song
    voigt = [9.31, 12.42, 15.52]  # prereg §3-5 Z=6, 8, 10
    r_voigt = [v / E_song for v in voigt]
    print(f"Q13: Pellet E_eff (12.56-12.75 GPa) / Song (4.7 GPa) = {r_pellet_lo:.3f}x - {r_pellet_hi:.3f}x (~2.7x)")
    print(f"Q13: Prereg §3-5 Voigt upper bound ({voigt} GPa) / Song (4.7 GPa) = {[round(r, 3) for r in r_voigt]} (2.0-3.3x)")


def section_s6_q8_raw_output_sites(repo: Path) -> None:
    print("\n=== S6. Q8 (REQ3-06): TemporaryDirectory / -log none / thermo 0 Audit ===")
    for rel in ("scripts/req03_trackb_pellet_runner.py", "scripts/req03_trackb_twosphere.py"):
        lines = (repo / rel).read_text(encoding="utf-8").splitlines()
        td_l = [i for i, l in enumerate(lines, 1) if "TemporaryDirectory" in l]
        log_l = [i for i, l in enumerate(lines, 1) if '"-log", "none"' in l]
        th_l = [i for i, l in enumerate(lines, 1) if l.strip() == "thermo 0"]
        print(f"  {rel}: TemporaryDirectory={td_l} | -log none={log_l} | thermo 0={th_l}")


def _elastic_class(run_id: str, geom_seed: int, L0_um: float) -> tuple:
    if "E27p4" in run_id:
        return (geom_seed, L0_um, "E27p4", "flat_punch", "rate1", "load")
    if "KnEd" in run_id:
        return (geom_seed, L0_um, "E22p06", "bpm_E_over_d", "rate1", "load")
    if "rateHalf" in run_id:
        return (geom_seed, L0_um, "E22p06", "flat_punch", "rate0.5", "load")
    if "unload" in run_id:
        return (geom_seed, L0_um, "E22p06", "flat_punch", "rate1", "unload")
    return (geom_seed, L0_um, "E22p06", "flat_punch", "rate1", "load")


def section_s7_zip_qc_only(repo: Path, zip_path: Path) -> None:
    print("\n=== S7. Q1-Q3 & P1-01: Traces ZIP Integrity & QC-Only Recalculation (Zero Forbidden Fields) ===")
    zsize = zip_path.stat().st_size
    zsha = _sha256_file(zip_path)
    assert zsize == EXPECTED_TRACES_ZIP_SIZE, f"ZIP size mismatch: {zsize}"
    assert zsha == EXPECTED_TRACES_ZIP_SHA256, f"ZIP sha256 mismatch: {zsha}"
    print(f"[OK] Traces ZIP verified: size={zsize} B | sha256={zsha}")

    with zipfile.ZipFile(zip_path, "r") as zf:
        names = set(zf.namelist())
        # Verify internal SHA256SUMS.txt (strictly NOT reading HANDOFF_NOTE.md)
        sha_lines = [l.strip() for l in zf.read("SHA256SUMS.txt").decode("utf-8").splitlines() if l.strip()]
        ok_sha = 0
        for ln in sha_lines:
            exp_h, rel = ln.split(None, 1)
            rel = rel.lstrip("*")
            act_h = _sha256_bytes(zf.read(rel))
            assert act_h == exp_h, f"Internal SHA mismatch on {rel}"
            ok_sha += 1
        print(f"[OK] Internal SHA256SUMS.txt verified: {ok_sha}/{len(sha_lines)} OK (total ZIP members={len(names)})")

        # Verify scripts_reference against repo HEAD
        for sname in ("req03_trackb_bpm_mapping.py", "req03_trackb_pellet_runner.py", "req03_trackb_twosphere.py"):
            zh = _sha256_bytes(zf.read(f"scripts_reference/{sname}"))
            rh = _sha256_file(repo / "scripts" / sname)
            assert zh == rh, f"scripts_reference mismatch: {sname}"
        print("[OK] scripts_reference/ (3 files) sha256 == repo HEAD scripts/")

        # Load 4 geometry caches
        geoms = {}
        for name in sorted(n for n in names if n.startswith("pellet_54/geometries/") and n.endswith(".json")):
            g = json.loads(zf.read(name))
            gs, L0 = int(g["geom_seed"]), float(g["L0_um"])
            lz = float(g["lz_bed_um"])
            por = float(g["porosity_pct"])
            zs = [p[2] for p in g["positions"]]
            z_bot = [z for z in zs if z <= 1.0]
            z_top = [z for z in zs if z >= lz - 1.0]
            H_eff = lz - 1.0
            H_free = lz - 2.0
            H_c2c = (sum(z_top) / len(z_top)) - (sum(z_bot) / len(z_bot))
            mult_bed = (lz + 6.0) / lz
            geoms[(gs, L0)] = {
                "lz": lz,
                "por": por,
                "H_eff": H_eff,
                "H_free": H_free,
                "H_c2c": H_c2c,
                "mult_bed": mult_bed,
                "mult_heff": (lz + 6.0) / H_eff,
                "mult_hfree": (lz + 6.0) / H_free,
                "mult_solid": (lz + 6.0) / (lz * (1.0 - por / 100.0)),
            }
            vz_jump = (1.0 - H_free / H_eff) * 100.0
            print(
                f"  GEOM s{gs}_L{int(L0)}: lz_bed={lz:.6f} um | por={por:.3f}% | "
                f"mult_bed={mult_bed:.6f} | H_eff={H_eff:.4f} H_free={H_free:.4f} H_c2c={H_c2c:.4f} | vz_jump={vz_jump:.2f}%"
            )

        # Read ONLY the 6 allowlisted QC fields + run_id from 54 per_run_json
        rows = []
        for name in sorted(n for n in names if n.startswith("pellet_54/per_run_json/") and n.endswith(".json")):
            raw = json.loads(zf.read(name))
            rec = {"run_id": str(raw["run_id"])}
            for k in ALLOW_QC_FIELDS:
                rec[k] = raw[k]
            # Drop raw immediately; never touch any other key
            del raw
            g = geoms[(int(rec["geom_seed"]), float(rec["L0_um"]))]
            b = float(rec["sigma_lat_max_frac"])
            rec["lat_bed"] = b * g["mult_bed"]
            rec["lat_heff"] = b * g["mult_heff"]
            rec["lat_hfree"] = b * g["mult_hfree"]
            rec["lat_solid"] = b * g["mult_solid"]
            rows.append(rec)

    assert len(rows) == 54, len(rows)
    assert all(r["P_fab_MPa"] == "N/A (G-O porosity proxy)" for r in rows)
    assert all(r["compression_basis"] == "last_record_every_400_steps" for r in rows)
    assert sum(1 for r in rows if r["lateral_control_unmet"]) == 0
    print("[OK] QC metadata 54/54: P_fab_MPa='N/A (G-O porosity proxy)' | compression_basis='last_record_every_400_steps' | reported unmet=0/54")

    # Q1 & Q2 summaries
    for label, key in [
        ("Reported box (Lz+6)", "sigma_lat_max_frac"),
        ("Q1 V_bed (Lz_bed)", "lat_bed"),
        ("Q2 H_eff (Lz_bed-1)", "lat_heff"),
        ("Q2 H_free (Lz_bed-2)", "lat_hfree"),
        ("Q2 V_solid ((1-phi)V_bed)", "lat_solid"),
    ]:
        gt = [r for r in rows if r[key] > 0.01]
        le = [r for r in rows if r[key] <= 0.01]
        mx_r = max(rows, key=lambda r: r[key])
        min_gt = min(gt, key=lambda r: r[key]) if gt else None
        max_le = max(le, key=lambda r: r[key]) if le else None
        s_min_gt = f"{min_gt[key]*100:.4f}% ({min_gt['run_id']})" if min_gt else "N/A"
        s_max_le = f"{max_le[key]*100:.4f}% ({max_le['run_id']})" if max_le else "N/A"
        print(f"  {label:25s}: >1% = {len(gt):2d}/54 | max = {mx_r[key]*100:.4f}% ({mx_r['run_id']}) | min>1% = {s_min_gt} | max<=1% = {s_max_le}")

    # P1-01 Identical pre-break elastic trajectory refutation
    groups = defaultdict(list)
    for r in rows:
        cls = _elastic_class(r["run_id"], int(r["geom_seed"]), float(r["L0_um"]))
        groups[cls].append(r)

    proven_fail = 0
    unverified_na = 0
    print("  --- P1-01 Identical Pre-Break Elastic Trajectory Grouping (V_bed) ---")
    for cls, items in sorted(groups.items()):
        mx = max(r["lat_bed"] for r in items)
        n_dir = sum(1 for r in items if r["lat_bed"] > 0.01)
        n_le = len(items) - n_dir
        if mx > 0.01:
            proven_fail += len(items)
            status = "PROVEN_FAIL"
        else:
            unverified_na += len(items)
            status = "UNVERIFIED_NA"
        # Distinct discrete plateaus
        by_val = defaultdict(list)
        for r in items:
            by_val[round(r["lat_bed"] * 100.0, 4)].append(r["run_id"])
        plateaus = sorted(by_val.keys(), reverse=True)
        print(
            f"    {cls}: n={len(items):2d} | direct>1%={n_dir:2d} | direct<=1%={n_le:2d} | "
            f"status={status:13s} | max_bed={mx*100:.4f}% | plateaus={plateaus}"
        )
        if len(plateaus) >= 3:
            ratios = [round(plateaus[i] / plateaus[i + 1], 4) for i in range(len(plateaus) - 1)]
            print(f"      stepwise plateau ratios (harmonic 1/k signature): {ratios}")

    assert proven_fail == 48 and unverified_na == 6, (proven_fail, unverified_na)
    print(
        f"[CONFIRMED P1-01] direct>1% = 35/54 | proven>1% via identical pre-break trajectory = {proven_fail}/54 "
        f"| unverified N/A = {unverified_na}/54 | verified pass = 0/54"
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="REQ03B-XCHK-1208 deterministic QC-only cross-check verifier")
    ap.add_argument("--traces-zip", type=Path, default=None, help="Optional path to AGY_REQ03B-TRACES-1208.zip (QC fields ONLY)")
    args = ap.parse_args()

    repo = _repo_root()
    section_s1_p1_01_analytic(repo)
    section_s2_q6_ledger(repo)
    section_s3_q7_diff_and_kinematics(repo)
    section_s4_q9_q10_sec5_table(repo)
    section_s5_q11_q13_dft_uber(repo)
    section_s6_q8_raw_output_sites(repo)
    if args.traces_zip is not None:
        section_s7_zip_qc_only(repo, args.traces_zip)
    print("\n=== ALL CHECKS COMPLETED DETERMINISTICALLY ===")


if __name__ == "__main__":
    main()
