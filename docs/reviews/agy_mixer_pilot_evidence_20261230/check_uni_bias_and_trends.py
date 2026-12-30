#!/usr/bin/env python3
"""Verify uni.py denominator mismatch (ph.mean vs phi), wall-shell SE enrichment, and time-averaged per-AM CV.

Usage:
    python3 check_uni_bias_and_trends.py --pack-dir <extracted_pack_dir>
"""
import argparse
import csv
import glob
import math
import os

import numpy as np
from scipy.spatial import cKDTree

CG = 151.4e-6
CORE_R = {1: 4.5 * CG, 2: 2.0 * CG}
RD = 12.58e-3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack-dir", required=True)
    args = ap.parse_args()
    pack = args.pack_dir

    print("=" * 88)
    print("1. WALL-SHELL SE ENRICHMENT (r_xy > RD - 1.514 mm excluded by 20 um sphere centers)")
    print("=" * 88)
    R20 = 10.0 * CG  # 1.514 mm
    r_inner = RD - R20

    for group, subdir, runs in (
        ("ROTATING (10f)", "frames", ("M83_U", "M83_C", "X25_C", "X50_C", "SE2_N0")),
        ("STOPPED  (3f)", "stop", ("M83stop_U", "M83stop_C", "M30stop_U", "M30stop_C", "X25stop_C", "X50stop_C")),
    ):
        print(f"\n--- {group} ---")
        for run in runs:
            fs = sorted(glob.glob(os.path.join(pack, subdir, f"{run}_*.npz")))
            has_sh = run.startswith("X")
            phi_in_list, phi_out_list, v_out_share, tavg_list = [], [], [], []
            perP_all = []
            for f in fs:
                z = np.load(f)
                t = z["type"]
                P = z["pos"]
                r = z["radius"]
                rc = np.where(t == 1, CORE_R[1], np.where(t == 2, CORE_R[2], 0.0))
                V = (4.0 / 3.0) * np.pi * (r ** 3)
                s = np.where(t == 3, 1.0, (1.0 - (rc / r) ** 3) if has_sh else 0.0)
                rho_r = np.hypot(P[:, 1], P[:, 2])
                m_out = rho_r > r_inner
                m_in = ~m_out
                phi_in = float((V[m_in] * s[m_in]).sum() / V[m_in].sum())
                phi_out = float((V[m_out] * s[m_out]).sum() / V[m_out].sum()) if np.any(m_out) else float("nan")
                phi_in_list.append(phi_in)
                phi_out_list.append(phi_out)
                v_out_share.append(float(V[m_out].sum() / V.sum()))
                # Also check axial end-wall layer (|x| > R20 = 1.514 mm, completely unsampled by uni.py 20um spheres centered at x=0)
                m_xout = np.abs(P[:, 0]) > R20
                m_xin = ~m_xout
                tavg_list.append((
                    float((V[m_xin] * s[m_xin]).sum() / V[m_xin].sum()),
                    float((V[m_xout] * s[m_xout]).sum() / V[m_xout].sum()) if np.any(m_xout) else float("nan"),
                    float(V[m_xout].sum() / V.sum()),
                ))

                # Per-AM_P SE volume for time-averaging check
                se = np.flatnonzero(t == 3)
                amP = np.flatnonzero(t == 1)
                Ps = P[se]
                rs = r[se]
                Rp = float(r[amP[0]])
                tr = cKDTree(Ps)
                cntP = np.zeros(len(amP), dtype=np.float64)
                for i, l in enumerate(tr.query_ball_point(P[amP], Rp + rs[0] * (1.0 + 1e-12))):
                    if l:
                        la = np.asarray(l, dtype=np.int64)
                        d2 = np.sum((Ps[la] - P[amP[i]]) ** 2, axis=1)
                        cntP[i] = float(np.sum(d2 < (Rp + rs[la]) ** 2))
                v_se = (4.0 / 3.0) * np.pi * (rs[0] ** 3)
                v_sh = (4.0 / 3.0) * np.pi * (Rp ** 3 - CORE_R[1] ** 3) if has_sh else 0.0
                perP_all.append(v_sh + cntP * v_se)
            arr = np.asarray(perP_all)
            cv_inst = float(np.mean([row.std() / row.mean() for row in arr]))
            am_tmean = arr.mean(axis=0)
            cv_tavg = float(am_tmean.std() / am_tmean.mean())
            x_in_se = np.mean([q[0] for q in tavg_list])
            x_out_se = np.mean([q[1] for q in tavg_list])
            x_out_sh = 100.0 * np.mean([q[2] for q in tavg_list])
            print(f"  {run:<10s}: r_in/out={np.mean(phi_in_list):.3f}/{np.mean(phi_out_list):.3f} | "
                  f"x_mid(|x|<=1.51mm)={x_in_se:.3f} x_endwall(|x|>1.51mm)={x_out_se:.3f} (endwall_vol={x_out_sh:4.1f}%) | "
                  f"per-AM9 CV: inst={cv_inst:.3f} -> time_avg={cv_tavg:.3f}")

    print("\n" + "=" * 88)
    print("2. UNI.PY DENOMINATOR MISMATCH AUDIT (result_partial.json 100-frame 20 um values)")
    print("=" * 88)
    # Exact values from docs/data/mixer_size_pilot_20261229/result_partial.json (100 frames)
    rows = [
        ("M83_U", 0.3374357790024451, 0.3378362594908853, 0.2789781713500965, 0.39960829038094964),
        ("M83_C", 0.30535565341836296, 0.3429534936306971, 0.28015792738128753, 0.39960829038094964),
        ("X25_C", 0.2744130850417504, 0.3641028325480017, 0.22988539108806422, 0.39971495910801597),
        ("X50_C", 0.2127098819268727, 0.3872126617527308, 0.18139485077736628, 0.39959670803104164),
    ]
    print(f"  {'Run':<6s} {'cv(uni.py)':>10s} {'mean':>7s} {'phi':>7s} {'rnd':>7s} | {'cv/rnd(raw)':>11s} {'cv_phi':>8s} {'cv_phi/rnd':>10s} {'bias_fac(phi/mean)':>18s}")
    for nm, cv, mn, rnd, phi in rows:
        cv_phi = cv * (mn / phi)
        print(f"  {nm:<6s} {cv:10.4f} {mn:7.4f} {phi:7.4f} {rnd:7.4f} | {cv/rnd:11.4f} {cv_phi:8.4f} {cv_phi/rnd:10.4f} {phi/mn:18.4f}")

    print("\n" + "=" * 88)
    print("3. 100-FRAME TIME-SERIES STATIONARITY & DISCONTINUITY CHECK (*_last100.csv)")
    print("=" * 88)
    for run in ("M83_U", "M83_C", "X25_C", "X50_C", "SE2_N0"):
        with open(os.path.join(pack, f"{run}_last100.csv"), "r", encoding="utf-8") as f:
            data = list(csv.DictReader(f))
        steps = np.array([int(r["step"]) for r in data])
        cl = np.array([float(r["cl"]) * 100 for r in data])
        ca = np.array([float(r["contact_area_pct"]) for r in data])
        x = np.arange(len(data), dtype=float)
        slope_cl = float(np.polyfit(x, cl, 1)[0]) * 99.0  # total linear drift over 100 frames
        slope_ca = float(np.polyfit(x, ca, 1)[0]) * 99.0
        max_jump_cl = float(np.max(np.abs(np.diff(cl))))
        max_jump_ca = float(np.max(np.abs(np.diff(ca))))
        step_diffs = np.unique(np.diff(steps))
        print(f"  {run:<7s}: steps={steps[0]}..{steps[-1]} (dstep={step_diffs.tolist()}) | "
              f"100f drift: cl={slope_cl:+5.2f}%p ca={slope_ca:+5.2f}%p | max_step_jump: cl={max_jump_cl:4.2f}%p ca={max_jump_ca:4.2f}%p")


if __name__ == "__main__":
    main()
