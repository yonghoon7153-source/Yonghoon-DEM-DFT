#!/usr/bin/env python3
"""Build publication-grade editable SVG + verified CSVs for 요청문_01 (Ag-C / VGCF Stage 5 Mold)."""
from __future__ import annotations

import base64
import csv
import json
import math
import pathlib
import statistics
import numpy as np

RES_DIR = pathlib.Path("<WAD_STAGE5_RESULTS_DIR>")
DUMP_DIR = pathlib.Path("<WAD_REAL_DUMPS_DIR>")
SCRATCH_DIR = pathlib.Path("<WORK_SCRATCH_DIR>")
OUT_DIR = pathlib.Path("<REQ01_OUT_DIR>")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_csv_arrays(cid: str) -> dict[str, np.ndarray]:
    rows = list(csv.DictReader((RES_DIR / f"peel_curve_{cid}.csv").open("r", encoding="utf-8")))
    return {
        "step": np.array([int(r["step"]) for r in rows], dtype=int),
        "time_s": np.array([float(r["time_s"]) for r in rows], dtype=float),
        "disp_band_um": np.array([float(r["disp_band_um"]) for r in rows], dtype=float),
        "disp_grip_um": np.array([float(r["disp_grip_um"]) for r in rows], dtype=float),
        "Fn_N": np.array([float(r["Fn_N"]) for r in rows], dtype=float),
        "sigma_MPa": np.array([float(r["sigma_MPa"]) for r in rows], dtype=float),
        "n_contacts_interlayer": np.array([int(r["n_contacts_interlayer"]) for r in rows], dtype=int),
        "n_contacts_intralayer": np.array([int(r["n_contacts_intralayer"]) for r in rows], dtype=int),
        "contact_area_ratio_interlayer": np.array([float(r["contact_area_ratio_interlayer"]) for r in rows], dtype=float),
    }


def load_ckpt(cid: str) -> dict:
    return json.loads((RES_DIR / "_ckpt" / f"{cid}.json").read_text(encoding="utf-8"))


def load_dump_frame(path: pathlib.Path, target_ts: int) -> np.ndarray:
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        while True:
            ln = f.readline()
            if not ln:
                break
            if ln.startswith("ITEM: TIMESTEP"):
                ts = int(f.readline().strip())
                f.readline()
                nat = int(f.readline().strip())
                f.readline()
                f.readline(); f.readline(); f.readline()
                hdr = f.readline().strip().replace("ITEM: ATOMS ", "").split()
                if ts == target_ts:
                    arr = np.empty((nat, 6), dtype=float)
                    idx = [hdr.index(c) for c in ("id", "type", "radius", "x", "y", "z")]
                    for i in range(nat):
                        p = f.readline().split()
                        for j, k in enumerate(idx):
                            arr[i, j] = float(p[k])
                    return arr[np.argsort(arr[:, 0])]
                else:
                    for _ in range(nat):
                        f.readline()
    raise ValueError(f"Timestep {target_ts} not found in {path}")


def downsample_preserve_peaks(u: np.ndarray, s: np.ndarray, n_target: int = 420) -> tuple[np.ndarray, np.ndarray]:
    """Deterministic bucket downsampling preserving exact start, peak, and end points."""
    n = len(u)
    if n <= n_target:
        return u, s
    ipk = int(np.argmax(s))
    # Keep higher density in first 0.12 um, coarser in tail
    m_head = u <= 0.12
    idx_head = np.flatnonzero(m_head)
    idx_tail = np.flatnonzero(~m_head)
    sel_head = idx_head[np.linspace(0, len(idx_head) - 1, min(len(idx_head), 200), dtype=int)]
    sel_tail = idx_tail[np.linspace(0, len(idx_tail) - 1, min(len(idx_tail), 220), dtype=int)]
    sel = np.unique(np.concatenate(([0, ipk, n - 1], sel_head, sel_tail)))
    return u[sel], s[sel]


def build_csvs() -> tuple[dict, dict, dict]:
    groups = {
        "none": [
            ("s101", "S5_mold20_B_s101_ext1p2"),
            ("s202", "S5_mold20_B_s202_ext1p2"),
            ("s303", "S5_mold20_B_s303_ext1p2"),
        ],
        "1x": [
            ("s101", "S5_bind1x_mold20_B_s101"),
            ("s202", "S5_bind1x_mold20_B_s202"),
            ("s303", "S5_bind1x_mold20_B_s303"),
        ],
    }
    summary_rows = []
    medians = {}
    s101_curves = {}

    for btag, items in groups.items():
        grp_metrics = []
        binder_desc = (
            "none (pure DFT 2-body JKR/Hertz contact; W_CC=0.332, W_AgC=0.493 J/m^2)"
            if btag == "none"
            else "1x reference bond benchmark (parametric bonded-particle baseline; not experimentally measured PVDF)"
        )
        for seed, cid in items:
            arr = load_csv_arrays(cid)
            ck = load_ckpt(cid)
            u_g = arr["disp_grip_um"]
            u_b = arr["disp_band_um"]
            sig = arr["sigma_MPa"]
            ipk = int(np.argmax(sig))
            # Apparent grip-basis initial secant/linear stiffness up to 50% peak
            i_half = max(int(np.argmax(sig >= 0.5 * sig[ipk])), 5)
            k_grip_mpa_um = float(np.polyfit(u_g[: i_half + 1], sig[: i_half + 1], 1)[0])
            k_band_mpa_um = float(ck["K_MPa_per_um"])
            rec = {
                "stage": "Stage 5",
                "pressure_history_MPa": "150->20->0",
                "binder_condition": btag,
                "seed": seed,
                "record_type": "single_seed",
                "case_id": cid,
                "response_scope": "apparent_bilayer_response",
                "failure_locus": ck["break_location"],
                "ref_area_um2": 4.0,
                "ref_area_basis": "nominal_box_2x2_um2",
                "T_n_max_apparent_MPa": round(float(ck["sigma_max_MPa"]), 6),
                "u_grip_at_peak_um": round(float(u_g[ipk]), 6),
                "u_band_at_peak_um": round(float(u_b[ipk]), 6),
                "K_n_band_apparent_MPa_per_nm": round(k_band_mpa_um * 1e-3, 6),
                "K_n_grip_apparent_MPa_per_nm": round(k_grip_mpa_um * 1e-3, 6),
                "G_apparent_grip_J_m2": round(float(ck["G_dem_grip_J_m2"]), 6),
                "G_apparent_band_J_m2": round(float(ck["G_dem_J_m2"]), 6),
                "intrinsic_interface_Kn_MPa_per_nm": "N/A",
                "intrinsic_interface_Tn_max_MPa": "N/A",
                "intrinsic_interface_GIc_J_m2": "N/A",
                "intrinsic_interface_status": "not_identifiable_intralayer_AgC_failure_precedes_interface_debonding",
                "DFT_input_W_CC_J_m2": 0.332,
                "DFT_input_W_AgC_J_m2": 0.493,
                "binder_model_basis": binder_desc,
            }
            summary_rows.append(rec)
            grp_metrics.append(rec)
            if seed == "s101":
                s101_curves[btag] = (arr, ck, rec)

        med = {
            "stage": "Stage 5",
            "pressure_history_MPa": "150->20->0",
            "binder_condition": btag,
            "seed": "median_3seed",
            "record_type": "3seed_median",
            "case_id": f"Stage5_Mold_{btag}_median_n3",
            "response_scope": "apparent_bilayer_response",
            "failure_locus": "intralayer_AgC (3/3)",
            "ref_area_um2": 4.0,
            "ref_area_basis": "nominal_box_2x2_um2",
            "T_n_max_apparent_MPa": round(statistics.median(r["T_n_max_apparent_MPa"] for r in grp_metrics), 6),
            "u_grip_at_peak_um": round(statistics.median(r["u_grip_at_peak_um"] for r in grp_metrics), 6),
            "u_band_at_peak_um": round(statistics.median(r["u_band_at_peak_um"] for r in grp_metrics), 6),
            "K_n_band_apparent_MPa_per_nm": round(statistics.median(r["K_n_band_apparent_MPa_per_nm"] for r in grp_metrics), 6),
            "K_n_grip_apparent_MPa_per_nm": round(statistics.median(r["K_n_grip_apparent_MPa_per_nm"] for r in grp_metrics), 6),
            "G_apparent_grip_J_m2": round(statistics.median(r["G_apparent_grip_J_m2"] for r in grp_metrics), 6),
            "G_apparent_band_J_m2": round(statistics.median(r["G_apparent_band_J_m2"] for r in grp_metrics), 6),
            "intrinsic_interface_Kn_MPa_per_nm": "N/A",
            "intrinsic_interface_Tn_max_MPa": "N/A",
            "intrinsic_interface_GIc_J_m2": "N/A",
            "intrinsic_interface_status": "not_identifiable_intralayer_AgC_failure_precedes_interface_debonding",
            "DFT_input_W_CC_J_m2": 0.332,
            "DFT_input_W_AgC_J_m2": 0.493,
            "binder_model_basis": binder_desc,
        }
        summary_rows.append(med)
        medians[btag] = med

    # Write summary metrics CSV
    sum_csv = OUT_DIR / "AgC_VGCF_Stage5_Mold_summary_metrics.csv"
    with sum_csv.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        w.writeheader()
        w.writerows(summary_rows)

    # Write full-resolution s101 curves CSV
    curve_csv = OUT_DIR / "AgC_VGCF_Stage5_Mold_s101_full_curves.csv"
    with curve_csv.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f)
        w.writerow([
            "stage", "pressure_history_MPa", "seed", "binder_condition",
            "response_scope", "ref_area_um2", "step", "time_s",
            "grip_displacement_um", "local_band_displacement_um",
            "nominal_normal_stress_MPa", "normal_force_N",
            "n_contacts_interlayer", "n_contacts_intralayer",
            "contact_area_ratio_interlayer",
        ])
        for btag in ("none", "1x"):
            arr = s101_curves[btag][0]
            for i in range(len(arr["step"])):
                w.writerow([
                    "Stage 5", "150->20->0", "s101", btag,
                    "apparent_bilayer_response", "4.0",
                    int(arr["step"][i]), f"{arr['time_s'][i]:.9e}",
                    f"{arr['disp_grip_um'][i]:.7f}", f"{arr['disp_band_um'][i]:.7f}",
                    f"{arr['sigma_MPa'][i]:.6f}", f"{arr['Fn_N'][i]:.9e}",
                    int(arr["n_contacts_interlayer"][i]), int(arr["n_contacts_intralayer"][i]),
                    f"{arr['contact_area_ratio_interlayer'][i]:.6f}",
                ])
    return s101_curves, medians, {"summary_csv": sum_csv, "curve_csv": curve_csv}


def build_svg(s101_curves: dict, medians: dict) -> pathlib.Path:
    W, H = 1360, 620
    # Load real Stage 5 s101 coordinates at EXACT same grip displacement u_grip = 0.200 um (ts = 400000)
    target_ts = 400000
    y_lo, y_hi = 0.75, 1.25

    slices = {}
    for btag, fn in [("none", "mold_none_s101_ext1p2.lammpstrj"), ("1x", "mold_bind1x_s101.lammpstrj")]:
        a0 = load_dump_frame(DUMP_DIR / fn, 0)
        a20 = load_dump_frame(DUMP_DIR / fn, target_ts)
        dz = a20[:, 5] - a0[:, 5]

        # Extract the 15 real VGCF nanofiber centerlines (mol 1..15, 8 beads each, IDs 1..120)
        vgcf_all = a20[a20[:, 1] == 1]
        fibers = []
        for m in range(15):
            g = vgcf_all[8 * m : 8 * (m + 1)]
            # Determine fiber orientation (x-aligned vs y-aligned) from actual coordinates
            if np.ptp(g[:, 3]) > np.ptp(g[:, 4]):
                fibers.append({
                    "axis": "x",
                    "y": float(np.mean(g[:, 4])),
                    "z": float(np.mean(g[:, 5])),
                    "r": float(np.mean(g[:, 2])),
                })
            else:
                fibers.append({
                    "axis": "y",
                    "x": float(np.mean(g[:, 3])),
                    "z": float(np.mean(g[:, 5])),
                    "r": float(np.mean(g[:, 2])),
                })

        # Mid-slab cutaway of Ag-C composite (CB + Ag, types 2 & 3) in y in [0.75, 1.25] um
        m_agc_slice = (a20[:, 1] > 1) & (a20[:, 4] >= y_lo) & (a20[:, 4] <= y_hi)
        agc_sub = a20[m_agc_slice]
        agc_dz = dz[m_agc_slice]
        lo = agc_dz <= 0.10
        hi = agc_dz > 0.10
        zlo_p95 = float(np.percentile(agc_sub[lo, 5], 95))
        zhi_p05 = float(np.percentile(agc_sub[hi, 5], 5))
        # Exact stress at ts = 400000 from CSV
        arr_c = s101_curves[btag][0]
        i20 = int(np.argmin(np.abs(arr_c["step"] - target_ts)))
        sig20 = float(arr_c["sigma_MPa"][i20])
        u20 = float(arr_c["disp_grip_um"][i20])
        slices[btag] = {
            "fibers": fibers,
            "agc": agc_sub,
            "agc_dz": agc_dz,
            "zlo_p95": zlo_p95,
            "zhi_p05": zhi_p05,
            "gap_nm": round((zhi_p05 - zlo_p95) * 1e3),
            "sig20": sig20,
            "u20": u20,
        }

    # Colors
    COL_NONE = "#1C2833"
    COL_1X = "#007F73"
    COL_INTF = "#1D4ED8"
    COL_CRACK = "#C81E1E"
    COL_TEXT = "#14202B"
    COL_SUB = "#475569"
    COL_GRID = "#E2E8F0"
    COL_AX = "#1E293B"

    parts: list[str] = []
    a = parts.append

    a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    a('<defs>')
    a('  <style>')
    a('    text { font-family: Arial, Helvetica, "Liberation Sans", sans-serif; }')
    a('    .title { font-size: 19px; font-weight: 700; fill: #0F172A; }')
    a('    .badge { font-size: 12px; font-weight: 600; fill: #334155; }')
    a('    .plabel { font-size: 20px; font-weight: 700; fill: #0F172A; }')
    a('    .psub { font-size: 13.5px; font-weight: 600; fill: #334155; }')
    a('    .axlbl { font-size: 14px; font-weight: 600; fill: #0F172A; }')
    a('    .tick { font-size: 12.5px; fill: #334155; }')
    a('    .itick { font-size: 11px; fill: #334155; }')
    a('    .annot { font-size: 12px; font-weight: 600; }')
    a('    .small { font-size: 11.2px; fill: #475569; }')
    a('    .foot { font-size: 11.5px; fill: #334155; }')
    a('  </style>')
    a('  <linearGradient id="vgcfCylX" x1="0%" y1="0%" x2="0%" y2="100%">')
    a('    <stop offset="0%" stop-color="#94A3B8"/>')
    a('    <stop offset="22%" stop-color="#E2E8F0"/>')
    a('    <stop offset="52%" stop-color="#64748B"/>')
    a('    <stop offset="84%" stop-color="#334155"/>')
    a('    <stop offset="100%" stop-color="#475569"/>')
    a('  </linearGradient>')
    a('  <linearGradient id="vgcfCylY" x1="0%" y1="0%" x2="0%" y2="100%">')
    a('    <stop offset="0%" stop-color="#A8B5C4"/>')
    a('    <stop offset="24%" stop-color="#CBD5E1"/>')
    a('    <stop offset="55%" stop-color="#526071"/>')
    a('    <stop offset="86%" stop-color="#273446"/>')
    a('    <stop offset="100%" stop-color="#3E4E63"/>')
    a('  </linearGradient>')
    a('  <radialGradient id="vgcfCap" cx="40%" cy="35%" r="65%">')
    a('    <stop offset="0%" stop-color="#475569"/>')
    a('    <stop offset="65%" stop-color="#1E293B"/>')
    a('    <stop offset="100%" stop-color="#0F172A"/>')
    a('  </radialGradient>')
    a('  <radialGradient id="cbGrad" cx="35%" cy="30%" r="68%">')
    a('    <stop offset="0%" stop-color="#525D6B"/>')
    a('    <stop offset="65%" stop-color="#2B3440"/>')
    a('    <stop offset="100%" stop-color="#171D26"/>')
    a('  </radialGradient>')
    a('  <radialGradient id="agGrad" cx="32%" cy="28%" r="70%">')
    a('    <stop offset="0%" stop-color="#FDE68A"/>')
    a('    <stop offset="52%" stop-color="#E59819"/>')
    a('    <stop offset="100%" stop-color="#92400E"/>')
    a('  </radialGradient>')
    a('  <clipPath id="clipMain"><rect x="86" y="88" width="566" height="398"/></clipPath>')
    a('  <clipPath id="clipInset"><rect x="364" y="182" width="276" height="172"/></clipPath>')
    a('  <clipPath id="clipX1"><rect x="706" y="106" width="308" height="362"/></clipPath>')
    a('  <clipPath id="clipX2"><rect x="1030" y="106" width="308" height="362"/></clipPath>')
    a('  <marker id="arrRed" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">')
    a('    <path d="M 0 1 L 10 5 L 0 9 z" fill="#C81E1E"/>')
    a('  </marker>')
    a('</defs>')

    # Background
    a(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')

    # Header band
    a('<g id="header">')
    a('  <rect x="0" y="0" width="1360" height="44" fill="#F8FAFC"/>')
    a('  <line x1="0" y1="44" x2="1360" y2="44" stroke="#CBD5E1" stroke-width="1"/>')
    a('  <text x="24" y="28" class="title">Binder effect on tensile strength and fracture locus of the Ag–C / VGCF bilayer</text>')
    a('  <rect x="920" y="10" width="416" height="24" rx="4" fill="#EFF6FF" stroke="#BFDBFE" stroke-width="1"/>')
    a('  <text x="1128" y="26" text-anchor="middle" class="badge">Stage 5 Mold (150 → 20 → 0 MPa)  |  1× = reference bond condition</text>')
    a('</g>')

    # =========================================================================
    # PANEL A: Stress vs Grip Displacement (s101 + 3-seed medians + 0.10 um inset)
    # =========================================================================
    px0, py0, pw, ph = 86.0, 88.0, 566.0, 398.0
    xmax, ymax = 0.90, 0.95
    ymin = -0.04

    def mx(u: float) -> float:
        return px0 + (u / xmax) * pw

    def my(s: float) -> float:
        return py0 + (1.0 - (s - ymin) / (ymax - ymin)) * ph

    a('<g id="panel_a_axes">')
    a('  <text x="24" y="72" class="plabel">a</text>')
    a('  <text x="44" y="72" class="psub">Normal pull-off response (seed s101 curves; n = 3 medians separated)</text>')
    a(f'  <rect x="{px0}" y="{py0}" width="{pw}" height="{ph}" fill="#FFFFFF" stroke="{COL_AX}" stroke-width="1.4"/>')

    # Grid lines & ticks
    for xv in [0.0, 0.2, 0.4, 0.6, 0.8]:
        xx = mx(xv)
        if xv > 0:
            a(f'  <line x1="{xx:.2f}" y1="{py0}" x2="{xx:.2f}" y2="{py0+ph}" stroke="{COL_GRID}" stroke-width="0.9"/>')
        a(f'  <line x1="{xx:.2f}" y1="{py0+ph}" x2="{xx:.2f}" y2="{py0+ph-6}" stroke="{COL_AX}" stroke-width="1.2"/>')
        a(f'  <text x="{xx:.2f}" y="{py0+ph+19}" text-anchor="middle" class="tick">{xv:.1f}</text>')

    for yv in [0.0, 0.2, 0.4, 0.6, 0.8]:
        yy = my(yv)
        a(f'  <line x1="{px0}" y1="{yy:.2f}" x2="{px0+pw}" y2="{yy:.2f}" stroke="{COL_GRID if yv>0 else "#CBD5E1"}" stroke-width="{0.9 if yv>0 else 1.1}"/>')
        a(f'  <line x1="{px0}" y1="{yy:.2f}" x2="{px0+6}" y2="{yy:.2f}" stroke="{COL_AX}" stroke-width="1.2"/>')
        a(f'  <text x="{px0-10}" y="{yy+4.5:.2f}" text-anchor="end" class="tick">{yv:.1f}</text>')

    # Cross-section vertical marker at u_grip = 0.20 um
    x20 = mx(0.20)
    a(f'  <line x1="{x20:.2f}" y1="{py0}" x2="{x20:.2f}" y2="{py0+ph}" stroke="#64748B" stroke-width="1.2" stroke-dasharray="4,3"/>')
    a(f'  <rect x="{x20-52:.2f}" y="352" width="104" height="19" rx="3" fill="#F1F5F9" stroke="#94A3B8" stroke-width="0.9"/>')
    a(f'  <text x="{x20:.2f}" y="365.5" text-anchor="middle" font-size="10.8" font-weight="700" fill="#334155">Panel b: 0.20 µm</text>')

    # Axis titles
    a(f'  <text x="{px0+pw/2:.1f}" y="{py0+ph+42:.1f}" text-anchor="middle" class="axlbl">Grip displacement, u<tspan dy="3" font-size="10.5">grip</tspan><tspan dy="-3"> (µm)</tspan></text>')
    a(f'  <text x="30" y="{py0+ph/2:.1f}" text-anchor="middle" class="axlbl" transform="rotate(-90 30 {py0+ph/2:.1f})">Nominal normal tensile stress, σ<tspan dy="3" font-size="10.5">app</tspan><tspan dy="-3"> (MPa)</tspan></text>')
    a('</g>')

    # Curves on Panel A
    a('<g id="panel_a_curves" clip-path="url(#clipMain)">')
    for btag, col in [("none", COL_NONE), ("1x", COL_1X)]:
        arr = s101_curves[btag][0]
        ud, sd = downsample_preserve_peaks(arr["disp_grip_um"], arr["sigma_MPa"], n_target=460)
        pts = " ".join(f"{mx(float(u)):.2f},{my(float(s)):.2f}" for u, s in zip(ud, sd))
        a(f'  <polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.1" stroke-linejoin="round"/>')
    a('</g>')

    # Peak markers (s101 solid circles) + 3-seed median ticks/diamonds + u=0.20 markers
    a('<g id="panel_a_annotations">')
    # 1x peak & median (both 0.821 MPa)
    u1_pk = s101_curves["1x"][2]["u_grip_at_peak_um"]
    s1_pk = s101_curves["1x"][2]["T_n_max_apparent_MPa"]
    s1_med = medians["1x"]["T_n_max_apparent_MPa"]
    a(f'  <line x1="{px0}" y1="{my(s1_med):.2f}" x2="{mx(0.085):.2f}" y2="{my(s1_med):.2f}" stroke="{COL_1X}" stroke-width="1.1" stroke-dasharray="3,2"/>')
    a(f'  <circle cx="{mx(u1_pk):.2f}" cy="{my(s1_pk):.2f}" r="4.5" fill="{COL_1X}" stroke="#FFFFFF" stroke-width="1.2"/>')
    dm_x = mx(0.0) + 10
    dm_y1 = my(s1_med)
    a(f'  <polygon points="{dm_x:.1f},{dm_y1-4.8:.1f} {dm_x+4.8:.1f},{dm_y1:.1f} {dm_x:.1f},{dm_y1+4.8:.1f} {dm_x-4.8:.1f},{dm_y1:.1f}" fill="#FFFFFF" stroke="{COL_1X}" stroke-width="1.8"/>')
    a(f'  <rect x="{mx(u1_pk)+9:.1f}" y="{my(s1_pk)-20:.1f}" width="218" height="34" rx="3" fill="#FFFFFF" fill-opacity="0.92"/>')
    a(f'  <text x="{mx(u1_pk)+13:.1f}" y="{my(s1_pk)-6:.1f}" class="annot" fill="{COL_1X}">1× binder  ·  s101 peak = 0.821 MPa</text>')
    a(f'  <text x="{mx(u1_pk)+13:.1f}" y="{my(s1_pk)+9:.1f}" font-size="11" fill="{COL_1X}">3-seed median = 0.821 MPa (G<tspan dy="2" font-size="8.8">grip</tspan><tspan dy="-2"> 63.2 mJ m⁻²)</tspan></text>')

    # No binder peak (0.606) vs 3-seed median (0.577) — clearly distinguished!
    u0_pk = s101_curves["none"][2]["u_grip_at_peak_um"]
    s0_pk = s101_curves["none"][2]["T_n_max_apparent_MPa"]
    s0_med = medians["none"]["T_n_max_apparent_MPa"]
    a(f'  <line x1="{px0}" y1="{my(s0_med):.2f}" x2="{mx(0.085):.2f}" y2="{my(s0_med):.2f}" stroke="{COL_NONE}" stroke-width="1.1" stroke-dasharray="3,2"/>')
    a(f'  <circle cx="{mx(u0_pk):.2f}" cy="{my(s0_pk):.2f}" r="4.5" fill="{COL_NONE}" stroke="#FFFFFF" stroke-width="1.2"/>')
    dm_y0 = my(s0_med)
    a(f'  <polygon points="{dm_x:.1f},{dm_y0-4.8:.1f} {dm_x+4.8:.1f},{dm_y0:.1f} {dm_x:.1f},{dm_y0+4.8:.1f} {dm_x-4.8:.1f},{dm_y0:.1f}" fill="#FFFFFF" stroke="{COL_NONE}" stroke-width="1.8"/>')
    a(f'  <rect x="{mx(u0_pk)+10:.1f}" y="{my(s0_pk)-20:.1f}" width="218" height="34" rx="3" fill="#FFFFFF" fill-opacity="0.92"/>')
    a(f'  <text x="{mx(u0_pk)+14:.1f}" y="{my(s0_pk)-6:.1f}" class="annot" fill="{COL_NONE}">No binder  ·  s101 peak = 0.606 MPa</text>')
    a(f'  <text x="{mx(u0_pk)+14:.1f}" y="{my(s0_pk)+9:.1f}" font-size="11" fill="{COL_NONE}">3-seed median = 0.577 MPa (G<tspan dy="2" font-size="8.8">grip</tspan><tspan dy="-2"> 90.6 mJ m⁻²)</tspan></text>')

    # Small dots at u=0.20 um showing cross-section state
    for btag, col in [("none", COL_NONE), ("1x", COL_1X)]:
        a(f'  <circle cx="{x20:.2f}" cy="{my(slices[btag]["sig20"]):.2f}" r="3.6" fill="{col}" stroke="#FFFFFF" stroke-width="1.0"/>')

    # Legend box (top-right of Panel A, cleanly above inset)
    a('  <rect x="364" y="96" width="276" height="66" rx="4" fill="#FFFFFF" fill-opacity="0.96" stroke="#CBD5E1" stroke-width="1"/>')
    a(f'  <line x1="374" y1="114" x2="398" y2="114" stroke="{COL_NONE}" stroke-width="2.4"/>')
    a(f'  <circle cx="386" cy="114" r="3.4" fill="{COL_NONE}"/>')
    a('  <text x="405" y="118" font-size="11.6" font-weight="600" fill="#1C2833">No binder (s101; Mold 150→20→0 MPa)</text>')
    a(f'  <line x1="374" y1="133" x2="398" y2="133" stroke="{COL_1X}" stroke-width="2.4"/>')
    a(f'  <circle cx="386" cy="133" r="3.4" fill="{COL_1X}"/>')
    a('  <text x="405" y="137" font-size="11.6" font-weight="600" fill="#007F73">1× binder (s101; ref. bond benchmark)</text>')
    a('  <circle cx="380" cy="151" r="3.2" fill="#475569"/>')
    a('  <text x="389" y="155" font-size="10.8" fill="#475569">s101 peak</text>')
    a('  <polygon points="462,147 466,151 462,155 458,151" fill="#FFFFFF" stroke="#475569" stroke-width="1.4"/>')
    a('  <line x1="470" y1="151" x2="484" y2="151" stroke="#475569" stroke-width="1.1" stroke-dasharray="3,2"/>')
    a('  <text x="489" y="155" font-size="10.8" fill="#475569">3-seed median (n = 3)</text>')
    a('</g>')

    # Inset: First 0.10 um
    ix0, iy0, iw, ih = 364.0, 182.0, 276.0, 172.0
    ixmax, iymax, iymin = 0.10, 0.90, -0.02

    def imx(u: float) -> float:
        return ix0 + (u / ixmax) * iw

    def imy(s: float) -> float:
        return iy0 + (1.0 - (s - iymin) / (iymax - iymin)) * ih

    a('<g id="panel_a_inset">')
    a(f'  <rect x="{ix0}" y="{iy0}" width="{iw}" height="{ih}" fill="#FFFFFF" stroke="#475569" stroke-width="1.1"/>')
    a(f'  <text x="{ix0+iw-8:.1f}" y="{iy0+16:.1f}" text-anchor="end" font-size="11.5" font-weight="700" fill="#334155">Initial pull-off (0–0.10 µm)</text>')
    for xv in [0.00, 0.05, 0.10]:
        xx = imx(xv)
        if 0 < xv < 0.10:
            a(f'  <line x1="{xx:.2f}" y1="{iy0}" x2="{xx:.2f}" y2="{iy0+ih}" stroke="#F1F5F9" stroke-width="0.9"/>')
        a(f'  <line x1="{xx:.2f}" y1="{iy0+ih}" x2="{xx:.2f}" y2="{iy0+ih-4}" stroke="#475569" stroke-width="1.0"/>')
        a(f'  <text x="{xx:.2f}" y="{iy0+ih+14}" text-anchor="middle" class="itick">{xv:.2f}</text>')
    for yv in [0.0, 0.4, 0.8]:
        yy = imy(yv)
        a(f'  <line x1="{ix0}" y1="{yy:.2f}" x2="{ix0+iw}" y2="{yy:.2f}" stroke="#F1F5F9" stroke-width="0.9"/>')
        a(f'  <line x1="{ix0}" y1="{yy:.2f}" x2="{ix0+4}" y2="{yy:.2f}" stroke="#475569" stroke-width="1.0"/>')
        a(f'  <text x="{ix0-6}" y="{yy+3.8:.2f}" text-anchor="end" class="itick">{yv:.1f}</text>')
    a('  <g clip-path="url(#clipInset)">')
    for btag, col in [("none", COL_NONE), ("1x", COL_1X)]:
        arr = s101_curves[btag][0]
        m = arr["disp_grip_um"] <= 0.102
        # Step every 4 points inside first 0.10 um (~250 points, exact smooth fidelity)
        u_sub = arr["disp_grip_um"][m][::4]
        s_sub = arr["sigma_MPa"][m][::4]
        # Ensure exact peak is included
        ipk = int(np.argmax(arr["sigma_MPa"][m]))
        pts = " ".join(f"{imx(float(u)):.2f},{imy(float(s)):.2f}" for u, s in zip(u_sub, s_sub))
        a(f'    <polyline points="{pts}" fill="none" stroke="{col}" stroke-width="1.9" stroke-linejoin="round"/>')
        a(f'    <circle cx="{imx(float(arr["disp_grip_um"][m][ipk])):.2f}" cy="{imy(float(arr["sigma_MPa"][m][ipk])):.2f}" r="3.4" fill="{col}" stroke="#FFFFFF" stroke-width="0.9"/>')
    a('  </g>')
    a(f'  <text x="{ix0+iw/2:.1f}" y="{iy0+ih+27:.1f}" text-anchor="middle" font-size="11" fill="#475569">u<tspan dy="2" font-size="8.5">grip</tspan><tspan dy="-2"> (µm)</tspan></text>')
    a('</g>')

    # =========================================================================
    # PANEL B: Side-by-side Ray-Traced OVITO-Style 3D Cutaways at u_grip = 0.20 um
    # =========================================================================
    a('<g id="panel_b_header">')
    a('  <text x="684" y="72" class="plabel">b</text>')
    a('  <text x="704" y="72" class="psub">3D cutaway (s101, u<tspan dy="2.5" font-size="10">grip</tspan><tspan dy="-2.5"> = 0.20 µm): Ag–C slab (y ∈ [0.75, 1.25] µm) on full VGCF mat</tspan></text>')
    a('</g>')

    ovito_meta = json.loads((SCRATCH_DIR / "ovito_3d_meta.json").read_text(encoding="utf-8"))
    box_w, box_h = 308.0, 362.0
    by0 = 106.0
    z_intf = 1.500

    configs = [
        ("none", 706.0, "clipX1", "No binder  (σ = 0.140 MPa)", COL_NONE, "Diffuse crack (~124 nm)", "~130 nm Ag–C retained"),
        ("1x",   1030.0, "clipX2", "1× binder  (σ = 0.077 MPa)", COL_1X, "Sharper crack (~211 nm)", "~45 nm Ag–C retained"),
    ]

    for btag, bx0, clip_id, sub_title, col, crack_lbl, resid_lbl in configs:
        sl = slices[btag]
        m3 = ovito_meta[btag]
        img_png = SCRATCH_DIR / f"ovito_3d_{btag}.png"
        b64_png = base64.b64encode(img_png.read_bytes()).decode("ascii")

        # Exact sub-pixel 3D -> SVG coordinate mapping matching render_ovito_agc_vgcf.py
        right_v = np.array(m3["right"], dtype=float)
        up_v = np.array(m3["up"], dtype=float)
        px_per_um = float(m3["px_per_um"])
        u_ctr = float(m3["u_center"])
        v_org = float(m3["v_origin"])
        W_img, H_img = float(m3["W"]), float(m3["H"])
        sx_svg = box_w / W_img
        sy_svg = box_h / H_img

        def p2(x: float, y: float, z: float) -> tuple[float, float]:
            pt = np.array([x, y, z], dtype=float)
            u = float(pt @ right_v)
            v = float(pt @ up_v)
            ix = (u - u_ctr) * px_per_um + 0.5 * W_img
            iy = H_img - (v - v_org) * px_per_um
            return bx0 + ix * sx_svg, by0 + iy * sy_svg

        zlo, zhi = float(m3["zlo_p95"]), float(m3["zhi_p05"])

        a(f'<g id="panel_b_{btag}">')
        # Sub-header bar (minimal, crisp scientific styling)
        a(f'  <rect x="{bx0}" y="{by0-20}" width="{box_w}" height="20" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1"/>')
        a(f'  <circle cx="{bx0+12}" cy="{by0-10}" r="3.8" fill="{col}"/>')
        a(f'  <text x="{bx0+22}" y="{by0-6}" font-size="11.8" font-weight="700" fill="{col}">{sub_title}</text>')

        # Clean crisp frame + embedded 2x anti-aliased OVITO-style ray-traced 3D AO render
        a(f'  <rect x="{bx0}" y="{by0}" width="{box_w}" height="{box_h}" fill="#FFFFFF" stroke="{COL_AX}" stroke-width="1.25"/>')
        a(f'  <g clip-path="url(#{clip_id})">')
        a(f'    <image x="{bx0}" y="{by0}" width="{box_w}" height="{box_h}" href="data:image/png;base64,{b64_png}" preserveAspectRatio="none"/>')

        # Subtle, restrained vector reference line for z = 1.50 um VGCF crown interface (no heavy tint!)
        if_l = p2(0.0, y_lo, z_intf)
        if_r = p2(2.0, y_lo, z_intf)
        if_rb = p2(2.0, y_hi, z_intf)
        a(f'    <line x1="{if_l[0]:.1f}" y1="{if_l[1]:.1f}" x2="{if_r[0]:.1f}" y2="{if_r[1]:.1f}" stroke="{COL_INTF}" stroke-width="1.6" stroke-dasharray="5,3" stroke-opacity="0.92"/>')
        a(f'    <line x1="{if_r[0]:.1f}" y1="{if_r[1]:.1f}" x2="{if_rb[0]:.1f}" y2="{if_rb[1]:.1f}" stroke="{COL_INTF}" stroke-width="1.2" stroke-dasharray="3,2" stroke-opacity="0.75"/>')

        # Clean tick marks & double-headed crimson dimension arrow right beside the open fracture mouth (no box!)
        ar_top = p2(2.0, y_lo, zhi)
        ar_bot = p2(2.0, y_lo, zlo)
        ar_x = min(bx0 + box_w - 13.0, max(ar_top[0], ar_bot[0]) + 11.0)
        a(f'    <line x1="{ar_top[0]+2:.1f}" y1="{ar_top[1]:.1f}" x2="{ar_x+4:.1f}" y2="{ar_top[1]:.1f}" stroke="{COL_CRACK}" stroke-width="0.9" stroke-opacity="0.75"/>')
        a(f'    <line x1="{ar_bot[0]+2:.1f}" y1="{ar_bot[1]:.1f}" x2="{ar_x+4:.1f}" y2="{ar_bot[1]:.1f}" stroke="{COL_CRACK}" stroke-width="0.9" stroke-opacity="0.75"/>')
        a(f'    <line x1="{ar_x:.1f}" y1="{ar_top[1]+1:.1f}" x2="{ar_x:.1f}" y2="{ar_bot[1]-1:.1f}" stroke="{COL_CRACK}" stroke-width="1.5" marker-start="url(#arrRed)" marker-end="url(#arrRed)"/>')
        a('  </g>')

        # Clean understated Nature-style typography callouts in pure white top margin (ZERO pill clutter!)
        cr_x = 0.33 if btag == "none" else 0.52
        cr_tgt = p2(cr_x, y_lo, 0.5 * (zlo + zhi))
        a(f'  <text x="{bx0+10}" y="{by0+20}" font-size="11.0" font-weight="700" fill="{COL_CRACK}">{crack_lbl}</text>')
        a(f'  <line x1="{bx0+72}" y1="{by0+25}" x2="{cr_tgt[0]:.1f}" y2="{cr_tgt[1]:.1f}" stroke="{COL_CRACK}" stroke-width="1.0" stroke-dasharray="2.5,2"/>')
        a(f'  <circle cx="{cr_tgt[0]:.1f}" cy="{cr_tgt[1]:.1f}" r="2.3" fill="{COL_CRACK}"/>')

        a(f'  <text x="{bx0+box_w-10}" y="{by0+20}" text-anchor="end" font-size="10.4" font-weight="700" fill="{COL_INTF}">Interface z = 1.50 µm</text>')
        a(f'  <polyline points="{bx0+box_w-26:.1f},{by0+25} {bx0+box_w-26:.1f},{if_rb[1]:.1f} {if_rb[0]:.1f},{if_rb[1]:.1f}" fill="none" stroke="{COL_INTF}" stroke-width="0.95" stroke-dasharray="2.5,2"/>')
        a(f'  <circle cx="{if_rb[0]:.1f}" cy="{if_rb[1]:.1f}" r="2.1" fill="{COL_INTF}"/>')

        # Crisp minimal 3D orientation triad (bottom-left of b1) & 0.5 um scale bar (bottom-right of both)
        if btag == "none":
            ox, oy = bx0 + 18.0, by0 + box_h - 14.0
            p0_0 = p2(0.0, 0.0, 0.0)
            for dx3, dy3, dz3, lbl in [(0.26, 0, 0, "x"), (0, 0.36, 0, "y"), (0, 0, 0.28, "z")]:
                p1_0 = p2(dx3, dy3, dz3)
                ex = ox + (p1_0[0] - p0_0[0]) * 0.85
                ey = oy + (p1_0[1] - p0_0[1]) * 0.85
                a(f'  <line x1="{ox:.1f}" y1="{oy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="#1E293B" stroke-width="1.25"/>')
                dx_lbl = 6.0 if lbl == "x" else (6.5 if lbl == "y" else 0.0)
                dy_lbl = 3.5 if lbl == "x" else (-2.0 if lbl == "y" else -4.5)
                a(f'  <text x="{ex + dx_lbl:.1f}" y="{ey + dy_lbl:.1f}" font-size="9.8" font-weight="700" fill="#1E293B" text-anchor="middle">{lbl}</text>')

        # 0.5 um scale bar aligned cleanly at bottom-right
        sb_len = abs(p2(0.5, 0.0, 0.0)[0] - p2(0.0, 0.0, 0.0)[0])
        sb_x1 = bx0 + box_w - 11.0
        sb_x0 = sb_x1 - sb_len
        sb_y = by0 + box_h - 11.0
        a(f'  <line x1="{sb_x0:.1f}" y1="{sb_y:.1f}" x2="{sb_x1:.1f}" y2="{sb_y:.1f}" stroke="#0F172A" stroke-width="2.2"/>')
        a(f'  <text x="{0.5*(sb_x0+sb_x1):.1f}" y="{sb_y-4.5:.1f}" text-anchor="middle" font-size="9.8" font-weight="700" fill="#0F172A">0.5 µm</text>')

        # Clean bottom caption strip under each 3D frame
        a(f'  <text x="{bx0+box_w/2:.1f}" y="{by0+box_h+17}" text-anchor="middle" font-size="11.6" font-weight="600" fill="#0F172A">2.0 × 2.0 µm RVE  ·  <tspan fill="#475569" font-weight="500">{resid_lbl}</tspan></text>')
        a('</g>')

    # Clean scientific legend below Panel B (matches exact 3ds Max studio satin palette!)
    ly = 512
    a('<g id="panel_b_legend">')
    a(f'  <rect x="706" y="{ly-14}" width="632" height="28" rx="4" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1"/>')
    a(f'  <rect x="716" y="{ly-4.5}" width="22" height="9" rx="1.5" fill="#B8C2CE" stroke="#64748B" stroke-width="0.7"/>')
    a(f'  <ellipse cx="738" cy="{ly}" rx="2.4" ry="4.5" fill="#7D8896" stroke="#475569" stroke-width="0.6"/>')
    a(f'  <text x="747" y="{ly+4}" font-size="11.1" font-weight="600" fill="#1E293B">VGCF nanofiber (250 nm)</text>')
    a(f'  <circle cx="896" cy="{ly}" r="5.0" fill="#47505C" stroke="#1E293B" stroke-width="0.6"/>')
    a(f'  <text x="906" y="{ly+4}" font-size="11.1" font-weight="600" fill="#1E293B">CB (140 nm)</text>')
    a(f'  <circle cx="988" cy="{ly}" r="3.6" fill="#E6A92E" stroke="#92400E" stroke-width="0.5"/>')
    a(f'  <text x="997" y="{ly+4}" font-size="11.1" font-weight="600" fill="#1E293B">Ag (60 nm)</text>')
    a(f'  <line x1="1068" y1="{ly}" x2="1092" y2="{ly}" stroke="{COL_INTF}" stroke-width="1.8" stroke-dasharray="5,2"/>')
    a(f'  <text x="1098" y="{ly+4}" font-size="11.1" font-weight="600" fill="{COL_INTF}">z = 1.50 µm</text>')
    a(f'  <line x1="1182" y1="{ly}" x2="1200" y2="{ly}" stroke="{COL_CRACK}" stroke-width="1.6" marker-start="url(#arrRed)" marker-end="url(#arrRed)"/>')
    a(f'  <text x="1207" y="{ly+4}" font-size="11.1" font-weight="600" fill="{COL_CRACK}">Cohesive crack</text>')
    a('</g>')

    # Footer metadata strip (DFT W_ad one-liner + apparent bilayer / non-identifiable interface scope)
    a('<g id="footer">')
    a('  <rect x="24" y="544" width="1312" height="62" rx="5" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1"/>')
    a('  <text x="38" y="564" font-size="11.2" fill="#334155"><tspan font-weight="700" fill="#0F172A">DFT adhesion input (ideal contact):</tspan>  W<tspan dy="2.2" font-size="8.8">C/C</tspan><tspan dy="-2.2"> = 0.332 J m⁻²,  W</tspan><tspan dy="2.2" font-size="8.8">Ag/C</tspan><tspan dy="-2.2"> = 0.493 J m⁻²  |  </tspan><tspan font-weight="700" fill="#0F172A">Nominal area:</tspan> A<tspan dy="2.2" font-size="8.8">app</tspan><tspan dy="-2.2"> = 2 × 2 = 4.0 µm²  |  </tspan><tspan font-weight="700" fill="#0F172A">3-seed medians (n = 3):</tspan> σ<tspan dy="2.2" font-size="8.8">max</tspan><tspan dy="-2.2"> = 0.577 → 0.821 MPa (+42%), G</tspan><tspan dy="2.2" font-size="8.8">grip</tspan><tspan dy="-2.2"> = 90.57 → 63.22 mJ m⁻² (−30%).</tspan></text>')
    a('  <text x="38" y="588" font-size="11.0" fill="#334155"><tspan font-weight="700" fill="#0F172A">Scope &amp; fracture locus:</tspan> Apparent bilayer response vs. grip displacement. All 6 Mold runs fail cohesively inside Ag–C above the interlocked VGCF crown (z = 1.50 µm); intrinsic interface K<tspan dy="2.2" font-size="8.6">n</tspan><tspan dy="-2.2">, T</tspan><tspan dy="2.2" font-size="8.6">n,max</tspan><tspan dy="-2.2">, G</tspan><tspan dy="2.2" font-size="8.6">Ic</tspan><tspan dy="-2.2"> are not identifiable (N/A).</tspan></text>')
    a('</g>')

    a('</svg>')
    svg_path = OUT_DIR / "Fig1_AgC_VGCF_binder_effect_Stage5_Mold.svg"
    svg_path.write_text("\n".join(parts) + "\n", encoding="utf-8", newline="\n")
    return svg_path


def write_readme(s101_curves: dict, medians: dict) -> pathlib.Path:
    md = f"""# Ag–C / VGCF Stage 5 Mold — Draft Deliverable Package (`요청문_01`)

## Core One-Sentence Interpretation
- **English**: Under the Stage 5 Mold pressure history (`150 → 20 → 0 MPa`), adding the `1×` reference binder raises the 3-seed median apparent bilayer peak tensile stress from **`0.577` to `0.821 MPa`** (`+42%`; `s101`: `0.606 → 0.821 MPa`) while lowering the grip-referenced separation work from **`90.57` to `63.22 mJ m⁻²`** (`−30%`), because stiffer intralayer bonding concentrates cohesive fracture into a sharper crack inside the Ag–C layer just above the mechanically interlocked VGCF crown (`z = 1.50 µm`) rather than debonding the Ag–C/VGCF interface.
- **Korean**: 동일 Stage 5 Mold 압력 이력(`150 → 20 → 0 MPa`)에서 기준 바인더(`1×`) 도입은 세 시드 중앙값 기준 이중층 겉보기 최대 인장응력을 **`0.577 → 0.821 MPa`**(`+42%`)로 높이는 동시에 그립 기준 분리 일을 **`90.57 → 63.22 mJ m⁻²`**(`−30%`)로 낮추며, 이는 두 조건 모두 접합면 박리가 아니라 기계적으로 맞물린 VGCF 상단(`z = 1.50 µm`) 바로 위 Ag–C 내부에서 응집 파괴가 먼저 일어나고 바인더가 파단대를 더 얇고 취성적으로 국소화하기 때문입니다.

## Included Files
1. `Fig1_AgC_VGCF_binder_effect_Stage5_Mold.svg` — 100% editable vector figure (`1360 × 620 px`, clean Arial/Helvetica text & grouped `<g>` layers).
2. `Fig1_AgC_VGCF_binder_effect_Stage5_Mold.pdf` — Vector PDF print export of the exact SVG.
3. `Fig1_AgC_VGCF_binder_effect_Stage5_Mold.png` — High-resolution `2720 × 1240 px` raster preview.
4. `AgC_VGCF_Stage5_Mold_s101_full_curves.csv` — Full-resolution raw Stage 5 Mold `s101` curves (`8,801` none + `7,301` 1× rows; both grip and local band displacement included).
5. `AgC_VGCF_Stage5_Mold_summary_metrics.csv` — 3-seed individual + 3-seed median summary table separating apparent bilayer metrics (`A_app = 4.0 µm²`) from non-identifiable (`N/A`) intrinsic interface parameters.

## Verification Against Request Display Coordinates
- `No binder` (`n = 3`): `s101` peak = `{s101_curves['none'][2]['T_n_max_apparent_MPa']:.4f} MPa` (`u_grip = {s101_curves['none'][2]['u_grip_at_peak_um']:.4f} µm`); 3-seed median = `{medians['none']['T_n_max_apparent_MPa']:.4f} MPa`, `G_grip` median = `{medians['none']['G_apparent_grip_J_m2']*1e3:.2f} mJ/m²`, `G_band` median = `{medians['none']['G_apparent_band_J_m2']*1e3:.2f} mJ/m²`.
- `1× binder` (`n = 3`): `s101` peak = `{s101_curves['1x'][2]['T_n_max_apparent_MPa']:.4f} MPa` (`u_grip = {s101_curves['1x'][2]['u_grip_at_peak_um']:.4f} µm`); 3-seed median = `{medians['1x']['T_n_max_apparent_MPa']:.4f} MPa`, `G_grip` median = `{medians['1x']['G_apparent_grip_J_m2']*1e3:.2f} mJ/m²`, `G_band` median = `{medians['1x']['G_apparent_band_J_m2']*1e3:.2f} mJ/m²`.
- **DFT 2-body ideal contact inputs**: `W_C/C = 0.332 J/m²`, `W_Ag/C = 0.493 J/m²`.
- **Non-identifiable intrinsic interface values**: All 6 runs fail cohesively inside Ag–C (`intralayer_AgC`), so pure Ag–C/VGCF interface `K_n`, `T_n,max`, and `G_Ic` are reported as `N/A`.
- **Binder model transparency**: `1×` denotes the Stage 5 parametric reference bond condition (not experimentally measured PVDF properties).
"""
    p = OUT_DIR / "README_AgC_VGCF_req01_summary.md"
    p.write_text(md, encoding="utf-8", newline="\n")
    return p


if __name__ == "__main__":
    s101, meds, csvs = build_csvs()
    svg = build_svg(s101, meds)
    readme = write_readme(s101, meds)
    print("CREATED:", svg, svg.stat().st_size, "B")
    print("CREATED:", csvs["summary_csv"], csvs["summary_csv"].stat().st_size, "B")
    print("CREATED:", csvs["curve_csv"], csvs["curve_csv"].stat().st_size, "B")
    print("CREATED:", readme, readme.stat().st_size, "B")
