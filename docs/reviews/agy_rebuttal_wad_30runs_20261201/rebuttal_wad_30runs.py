#!/usr/bin/env python3
"""
Generate complete 60-row cell-by-cell relative-diff CSV (energy_matched + full_detach)
and comprehensive Task 3 label audit across CSV + all 6 stage preregistration/results docs.
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import sys
BASE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("./outputs")
OUT.mkdir(parents=True, exist_ok=True)

REV = BASE / "docs/reviews"
S1 = REV / "dft_carbon_peel_stage1_20261130"
S2 = REV / "dft_carbon_peel_stage2_20261130"
S3 = REV / "dft_carbon_peel_stage3_20261201"
ALL30 = S3 / "peel_summary_all_30runs.csv"


def find_curve(cid: str) -> Path:
    for d in (S1, S2, S3):
        p = d / f"peel_curve_{cid}.csv"
        if p.exists():
            return p
    raise FileNotFoundError(cid)


def rel_pct(rec: float, rep: float) -> float:
    if abs(rep) < 1e-15:
        return 0.0 if abs(rec) < 1e-15 else float("inf")
    return 100.0 * (rec - rep) / abs(rep)


def ols(pts: list[tuple[float, float]]) -> float:
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    xm, ym = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - xm) ** 2 for x in xs)
    sxy = sum((x - xm) * (y - ym) for x, y in zip(xs, ys))
    return (sxy / sxx) if sxx > 1e-16 else float("nan")


def main() -> None:
    with ALL30.open("r", encoding="utf-8", newline="") as f:
        all_rows = list(csv.DictReader(f))

    # Cache per-case recomputation
    cache = {}
    for r in all_rows:
        cid = r["case_id"]
        if cid in cache:
            continue
        mode = r["mode"]
        W_cc = float(r["W_CC_Jm2"])
        raw = list(csv.DictReader(find_curve(cid).open(encoding="utf-8")))
        steps = [int(x["step"]) for x in raw]
        sigmas = [float(x["sigma_MPa"]) for x in raw]
        dbands = [float(x["disp_band_um"]) for x in raw]
        db_strs = [x["disp_band_um"] for x in raw]
        dgrips = [float(x["disp_grip_um"]) for x in raw]
        ninters = [int(x["n_contacts_interlayer"]) for x in raw]

        idx_zero = 0
        dz = dz_g = 0.0
        if mode == "A":
            for k, s in enumerate(sigmas):
                if s >= 0.0:
                    idx_zero = k
                    dz = dbands[k]
                    dz_g = dgrips[k]
                    break

        idx_max = max(range(idx_zero, len(sigmas)), key=lambda k: sigmas[k])
        smax = sigmas[idx_max]
        dmax = dbands[idx_max] - dz

        # sigma_first on curve CSV & on snapshot grid
        n0 = ninters[idx_zero]
        snap_step = 4000 if (cid == "S1_pouch1_B_s101_vhalf") else (2850 if cid == "S3_dcnf150_pouch1_B_s101" else 2000)
        sf_csv = smax
        for k in range(idx_zero, len(raw)):
            if ninters[k] < n0:
                if sigmas[k] > 0.0:
                    sf_csv = sigmas[k]
                break
        sf_snap = smax
        for k in range(idx_zero, len(raw)):
            if steps[k] % snap_step == 0 and ninters[k] < n0:
                if sigmas[k] > 0.0:
                    sf_snap = sigmas[k]
                    break

        # K: direct CSV & excluding "-0.0000000"
        pts_csv = [(dbands[k] - dz, sigmas[k]) for k in range(idx_zero, idx_max + 1) if 0.1 * smax <= sigmas[k] <= 0.5 * smax and (dbands[k] - dz) >= 0.0]
        if len(pts_csv) < 3:
            pts_csv = [(dbands[k] - dz, sigmas[k]) for k in range(idx_zero, max(idx_zero + 2, idx_max + 1))]
        K_csv = ols(pts_csv)

        pts_no = [(dbands[k] - dz, sigmas[k]) for k in range(idx_zero, idx_max + 1) if 0.1 * smax <= sigmas[k] <= 0.5 * smax and (dbands[k] - dz) >= 0.0 and not (mode == "B" and db_strs[k].startswith("-"))]
        if len(pts_no) < 3:
            pts_no = [(dbands[k] - dz, sigmas[k]) for k in range(idx_zero, max(idx_zero + 2, idx_max + 1))]
        K_no = ols(pts_no)
        K_rng_no = f"[{min(p[0] for p in pts_no):.5f}, {max(p[0] for p in pts_no):.5f}]"

        # G_DEM exact (x0>=0 & x1>=0) & all-x (no x>=0 filter) & G_grip
        G_exact = sum(0.5 * (max(0.0, sigmas[k - 1]) + max(0.0, sigmas[k])) * (dbands[k] - dbands[k - 1]) for k in range(max(1, idx_zero + 1), len(raw)) if (dbands[k - 1] - dz) >= 0.0 and (dbands[k] - dz) >= 0.0)
        G_allx = sum(0.5 * (max(0.0, sigmas[k - 1]) + max(0.0, sigmas[k])) * (dbands[k] - dbands[k - 1]) for k in range(max(1, idx_zero + 1), len(raw)))
        G_grip = sum(0.5 * (max(0.0, sigmas[k - 1]) + max(0.0, sigmas[k])) * (dgrips[k] - dgrips[k - 1]) for k in range(max(1, idx_zero + 1), len(raw)) if (dgrips[k - 1] - dz_g) >= 0.0 and (dgrips[k] - dz_g) >= 0.0)

        # delta_full
        dfull = dbands[-1] - dz
        found = False
        for k in range(idx_max, len(raw)):
            if ninters[k] == 0:
                dfull = dbands[k] - dz
                found = True
                break
        if not found:
            for k in range(idx_max + 1, len(raw)):
                if sigmas[k] <= 0.01 * smax:
                    dfull = dbands[k] - dz
                    break

        cache[cid] = {
            "sf_csv": sf_csv, "sf_snap": sf_snap, "smax": smax, "dmax": dmax, "dfull": dfull,
            "K_csv": K_csv, "K_no": K_no, "K_rng_no": K_rng_no,
            "G_exact": G_exact, "G_allx": G_allx, "G_grip": G_grip,
            "G_over_W": G_exact / W_cc,
            "delta_0_csv": smax / K_csv, "delta_0_no": smax / K_no,
            "df_en": 2.0 * G_exact / smax, "G_czm_en": G_exact,
            "G_czm_full": 0.5 * smax * dfull,
            "G_czm_full_ratio": (0.5 * smax * dfull) / max(G_exact, 1e-12),
            "end_sigma": sigmas[-1], "end_dg": dgrips[-1],
        }

    out_rows = []
    for r in all_rows:
        cid = r["case_id"]
        c = cache[cid]
        df_def = r["delta_f_def"]
        rec_df = c["df_en"] if df_def == "energy_matched" else c["dfull"]
        rec_gczm = c["G_czm_en"] if df_def == "energy_matched" else c["G_czm_full"]
        rec_gratio = 1.0 if df_def == "energy_matched" else c["G_czm_full_ratio"]
        out_rows.append({
            "case_id": cid,
            "delta_f_def": df_def,
            "rep_sigma_first": r["sigma_first_MPa"],
            "rec_sigma_first_snap": f"{c['sf_snap']:.6f}",
            "rel_sigma_first_snap_pct": f"{rel_pct(c['sf_snap'], float(r['sigma_first_MPa'])):+.4f}",
            "rep_sigma_max": r["sigma_max_MPa"],
            "rec_sigma_max": f"{c['smax']:.6f}",
            "rel_sigma_max_pct": f"{rel_pct(c['smax'], float(r['sigma_max_MPa'])):+.5f}",
            "rep_delta_at_max": r["delta_at_max_um"],
            "rec_delta_at_max": f"{c['dmax']:.7f}",
            "rel_delta_at_max_pct": f"{rel_pct(c['dmax'], float(r['delta_at_max_um'])):+.4f}",
            "rep_delta_full": r["delta_full_um"],
            "rec_delta_full": f"{c['dfull']:.7f}",
            "rel_delta_full_pct": f"{rel_pct(c['dfull'], float(r['delta_full_um'])):+.4f}",
            "rep_K": r["K_MPa_per_um"],
            "rec_K_csv": f"{c['K_csv']:.4f}",
            "rel_K_csv_pct": f"{rel_pct(c['K_csv'], float(r['K_MPa_per_um'])):+.4f}",
            "rec_K_noneg0": f"{c['K_no']:.4f}",
            "rel_K_noneg0_pct": f"{rel_pct(c['K_no'], float(r['K_MPa_per_um'])):+.4f}",
            "rep_K_range": r["K_fit_range_um"],
            "rec_K_range_noneg0": c["K_rng_no"],
            "rep_G_dem": r["G_dem_J_m2"],
            "rec_G_dem_exact": f"{c['G_exact']:.7f}",
            "rel_G_dem_exact_pct": f"{rel_pct(c['G_exact'], float(r['G_dem_J_m2'])):+.5f}",
            "rec_G_dem_allx": f"{c['G_allx']:.7f}",
            "rel_G_dem_allx_pct": f"{rel_pct(c['G_allx'], float(r['G_dem_J_m2'])):+.4f}",
            "rec_G_grip": f"{c['G_grip']:.7f}",
            "rep_delta_0": r["delta_0_um"],
            "rec_delta_0_noneg0": f"{c['delta_0_no']:.7f}",
            "rel_delta_0_noneg0_pct": f"{rel_pct(c['delta_0_no'], float(r['delta_0_um'])):+.4f}",
            "rep_delta_f": r["delta_f_um"],
            "rec_delta_f": f"{rec_df:.7f}",
            "rel_delta_f_pct": f"{rel_pct(rec_df, float(r['delta_f_um'])):+.4f}",
            "rep_G_czm": r["G_czm_J_m2"],
            "rec_G_czm": f"{rec_gczm:.7f}",
            "rel_G_czm_pct": f"{rel_pct(rec_gczm, float(r['G_czm_J_m2'])):+.4f}",
            "rep_G_czm_over_G_dem": r["G_czm_over_G_dem"],
            "rec_G_czm_over_G_dem": f"{rec_gratio:.5f}",
            "rel_G_czm_ratio_pct": f"{rel_pct(rec_gratio, float(r['G_czm_over_G_dem'])):+.4f}",
            "end_sigma_MPa": f"{c['end_sigma']:.6f}",
            "end_disp_grip_um": f"{c['end_dg']:.5f}",
        })

    out_path = OUT / "recomputed_all_60rows_diff.csv"
    with out_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()))
        w.writeheader()
        w.writerows(out_rows)
    print(f"Wrote {len(out_rows)} rows x {len(out_rows[0])} cols -> {out_path}")

    # Check sigma_first_snap discrepancies!
    sf_mism = [(r["case_id"], r["rep_sigma_first"], r["rec_sigma_first_snap"], r["rel_sigma_first_snap_pct"]) for r in out_rows if r["delta_f_def"] == "energy_matched" and abs(float(r["rel_sigma_first_snap_pct"])) > 0.1]
    print(f"sigma_first_snap diffs > 0.1%: {len(sf_mism)}/30")
    for x in sf_mism:
        print("  SF_DIFF:", x)

    # Full doc label matrix (6 markdown files)
    print("\n=== LABEL MATRIX ACROSS ALL 6 STAGE DOCS ===")
    docs = [
        S1 / "stage1_preregistration.md",
        S1 / "stage1_results.md",
        S2 / "stage2_preregistration.md",
        S2 / "stage2_results.md",
        S3 / "stage3_preregistration.md",
        S3 / "stage3_results.md",
    ]
    pats = {
        "결합제 없음": r"결합제\s*없음",
        "45C 가정 [미확인]": r"45\s*°?C.*미확인",
        "0.6931x": r"0\.6931",
        "W_CC 기저면": r"기저면",
        "0.370 방법이 섞인 비": r"방법이\s*섞인\s*비",
        "실제 입자 1:1": r"1:1",
        "엔진 표지": r"(LAMMPS|granular\s+jkr|bpm/rotational)",
    }
    for dp in docs:
        txt = dp.read_text(encoding="utf-8")
        res = {k: ("OK" if re.search(p, txt) else "MISS") for k, p in pats.items()}
        print(f"  {dp.name:28s}: {res}")


if __name__ == "__main__":
    main()
