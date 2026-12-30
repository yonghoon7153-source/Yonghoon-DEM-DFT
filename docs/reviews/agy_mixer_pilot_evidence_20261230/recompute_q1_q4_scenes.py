#!/usr/bin/env python3
"""Independent verification of MIXPILOT-1230 scenes, CSVs, C4 decomposition, and metrics (Q1-Q4).

Usage:
    python3 recompute_q1_q4_scenes.py --pack-dir <path_to_extracted_MIXPILOT_1230_pack>
"""
import argparse
import csv
import glob
import json
import math
import os
import re
from collections import defaultdict

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

CG = 151.4e-6
CORE_R = {1: 4.5 * CG, 2: 2.0 * CG}
RUNS_ROT = ("M83_U", "M83_C", "X25_C", "X50_C", "SE2_N0")
RUNS_STOP = ("M83stop_U", "M83stop_C", "M30stop_U", "M30stop_C", "X25stop_C", "X50stop_C")
SHELL_FRAC = {
    "M83_U": 0.0, "M83_C": 0.0, "SE2_N0": 0.0,
    "X25_C": 0.25, "X50_C": 0.50,
    "M83stop_U": 0.0, "M83stop_C": 0.0, "M30stop_U": 0.0, "M30stop_C": 0.0,
    "X25stop_C": 0.25, "X50stop_C": 0.50,
}


def sphere_overlap_vol(R, r, d):
    """Exact intersection volume of sphere(R) with spheres(r) at center distances d."""
    v = np.zeros_like(d, dtype=np.float64)
    ins = d <= np.abs(R - r)
    v[ins] = (4.0 / 3.0) * np.pi * np.minimum(R, r[ins]) ** 3
    mid = (~ins) & (d < R + r)
    dm = d[mid]
    rm = r[mid]
    v[mid] = (
        np.pi * (R + rm - dm) ** 2
        * (dm * dm + 2.0 * dm * (R + rm) - 3.0 * (rm - R) ** 2)
        / (12.0 * dm)
    )
    return v


def analyze_scene(npz_path, has_shell, compute_uni=True, uni_cutoffs=(0.3,)):
    """Compute independent contact, cluster, per-AM, bed-dilation, and uniformity metrics."""
    z = np.load(npz_path)
    t = z["type"].astype(np.int64)
    P = z["pos"].astype(np.float64)
    r = z["radius"].astype(np.float64)
    step = int(z["step"])

    se_idx = np.flatnonzero(t == 3)
    amP_idx = np.flatnonzero(t == 1)
    amS_idx = np.flatnonzero(t == 2)
    am_idx = np.flatnonzero(t < 3)

    Ps = P[se_idx]
    rs = r[se_idx]
    n_se = len(se_idx)
    n_P = len(amP_idx)
    n_S = len(amS_idx)

    # 1. Independent SE-SE contact graph (strict d < r_i + r_j)
    se_tree = cKDTree(Ps)
    cand_ss = se_tree.query_pairs(2.0 * rs.max() * (1.0 + 1e-12), output_type="ndarray")
    if len(cand_ss):
        d2 = np.sum((Ps[cand_ss[:, 0]] - Ps[cand_ss[:, 1]]) ** 2, axis=1)
        ok = d2 < (rs[cand_ss[:, 0]] + rs[cand_ss[:, 1]]) ** 2
        pairs_ss = cand_ss[ok]
    else:
        pairs_ss = np.empty((0, 2), dtype=np.int64)

    adj = coo_matrix(
        (np.ones(len(pairs_ss), dtype=np.int8), (pairs_ss[:, 0], pairs_ss[:, 1])),
        shape=(n_se, n_se),
    )
    n_comp, labels = connected_components(adj, directed=False)
    comp_sizes = np.bincount(labels)
    part_sz = comp_sizes[labels]

    cl = float(np.mean(part_sz >= 2))
    cl_ge3 = float(np.mean(part_sz >= 3))
    cl_ge5 = float(np.mean(part_sz >= 5))
    cl_ge10 = float(np.mean(part_sz >= 10))
    cl_ge50 = float(np.mean(part_sz >= 50))
    big = float(comp_sizes.max() / n_se)
    mean_size = float(n_se / n_comp)
    s2_weight = float(np.sum(comp_sizes.astype(np.float64) ** 2) / n_se)
    if len(comp_sizes) > 1:
        max_i = int(np.argmax(comp_sizes))
        rest = np.delete(comp_sizes, max_i).astype(np.float64)
        s2_excl_max = float(np.sum(rest ** 2) / np.sum(rest)) if np.sum(rest) > 0 else 0.0
    else:
        s2_excl_max = 0.0
    cn_ss = float(2.0 * len(pairs_ss) / n_se)

    # 2. Independent AM-SE contacts (strict d < r_AM + r_SE)
    touch_any = np.zeros(n_se, dtype=bool)
    se_am_deg = np.zeros(n_se, dtype=np.int64)
    per_map = {}
    hit_map = {}
    tot_om = 0.0
    tot_area_r2 = 0.0
    tot_am_area_actual = 0.0
    tot_am_area_core = 0.0

    for k, name in ((1, "P"), (2, "S")):
        idx = amP_idx if k == 1 else amS_idx
        Rk = r[idx]
        Rmax = float(Rk.max())
        per = np.zeros(len(idx), dtype=np.int64)
        hit = np.zeros(n_se, dtype=bool)
        nbrs = se_tree.query_ball_point(P[idx], Rmax + rs.max() * (1.0 + 1e-12))
        for i, cand in enumerate(nbrs):
            if not cand:
                continue
            cand_arr = np.asarray(cand, dtype=np.int64)
            dd2 = np.sum((Ps[cand_arr] - P[idx[i]]) ** 2, axis=1)
            ok = dd2 < (Rk[i] + rs[cand_arr]) ** 2
            good = cand_arr[ok]
            if len(good):
                hit[good] = True
                se_am_deg[good] += 1
                per[i] = len(good)
        touch_any |= hit
        per_map[name] = per
        hit_map[name] = hit
        s_ratio = float(rs.max() / (Rmax + rs.max()))
        om = 0.5 * (1.0 - math.sqrt(1.0 - s_ratio * s_ratio))
        tot_om += float(per.sum()) * om * (Rmax ** 2)
        tot_area_r2 += len(idx) * (Rmax ** 2)
        tot_am_area_actual += float(np.sum(4.0 * np.pi * Rk ** 2))
        tot_am_area_core += len(idx) * 4.0 * np.pi * (CORE_R[k] ** 2)

    on = float(touch_any.mean())
    cov = float(tot_om / tot_area_r2)
    n_contacts_am_se = int(per_map["P"].sum() + per_map["S"].sum())
    n_unique_se_on_am = int(touch_any.sum())
    multi_contact_ratio = float(n_contacts_am_se / n_unique_se_on_am) if n_unique_se_on_am else 0.0
    se_multi_am_frac = float(np.mean(se_am_deg >= 2))

    # Compare contact_area_pct formulas:
    # (A) unique touching SE cross-section / actual AM surface area
    # (B) unique touching SE cross-section / bare core AM surface area
    # (C) all AM-SE contact pairs cross-section / actual AM surface area
    se_cross = float(np.pi * (rs[0] ** 2))
    ca_unique_actual = 100.0 * (n_unique_se_on_am * se_cross) / tot_am_area_actual
    ca_unique_core = 100.0 * (n_unique_se_on_am * se_cross) / tot_am_area_core
    ca_pairs_actual = 100.0 * (n_contacts_am_se * se_cross) / tot_am_area_actual

    # 3. AM-AM coordination
    Pa = P[am_idx]
    ra = r[am_idx]
    cand_aa = cKDTree(Pa).query_pairs(2.0 * ra.max() * (1.0 + 1e-12), output_type="ndarray")
    if len(cand_aa):
        d2 = np.sum((Pa[cand_aa[:, 0]] - Pa[cand_aa[:, 1]]) ** 2, axis=1)
        ok = d2 < (ra[cand_aa[:, 0]] + ra[cand_aa[:, 1]]) ** 2
        cn_aa = float(2.0 * ok.sum() / len(am_idx))
    else:
        cn_aa = 0.0

    # 4. Per-AM SE volume CV (for 9 um AM_P and 4 um AM_S)
    v_se_part = (4.0 / 3.0) * np.pi * (rs[0] ** 3)
    per_am_stats = {}
    for k, name in ((1, "P"), (2, "S")):
        idx = amP_idx if k == 1 else amS_idx
        Rk = float(r[idx[0]])
        v_shell = (4.0 / 3.0) * np.pi * (Rk ** 3 - CORE_R[k] ** 3) if has_shell else 0.0
        v_free_arr = per_map[name].astype(np.float64) * v_se_part
        v_tot_arr = v_shell + v_free_arr
        cv_tot = float(v_tot_arr.std() / v_tot_arr.mean()) if v_tot_arr.mean() > 0 else float("nan")
        cv_free = float(v_free_arr.std() / v_free_arr.mean()) if v_free_arr.mean() > 0 else float("nan")
        # Shell fraction of total SE held by this AM class
        shell_share = float(v_shell / v_tot_arr.mean()) if v_tot_arr.mean() > 0 else 0.0
        per_am_stats[name] = dict(
            cv_tot=cv_tot,
            cv_free=cv_free,
            mean_free_n=float(per_map[name].mean()),
            sd_free_n=float(per_map[name].std()),
            v_shell_in_se_units=float(v_shell / v_se_part),
            shell_share=shell_share,
            bare=float(np.mean(per_map[name] == 0)),
        )

    # 5. Bed dilation / vertical segregation diagnostics
    z_se = Ps[:, 2]
    z_am = Pa[:, 2]
    # Drum axis is x; radius RD=12.58 mm, half-length LH=2.517 mm
    bed_stats = dict(
        z_se_mean_mm=float(z_se.mean() * 1e3),
        z_am_mean_mm=float(z_am.mean() * 1e3),
        z_se_minus_am_mm=float((z_se.mean() - z_am.mean()) * 1e3),
        z_se_p90_mm=float(np.percentile(z_se, 90) * 1e3),
        z_all_p90_minus_p10_mm=float((np.percentile(P[:, 2], 90) - np.percentile(P[:, 2], 10)) * 1e3),
        r_se_mean_mm=float(np.hypot(Ps[:, 1], Ps[:, 2]).mean() * 1e3),
        r_am_mean_mm=float(np.hypot(Pa[:, 1], Pa[:, 2]).mean() * 1e3),
    )

    out = dict(
        step=step, n_se=n_se, n_P=n_P, n_S=n_S,
        cl=cl, cl_ge3=cl_ge3, cl_ge5=cl_ge5, cl_ge10=cl_ge10, cl_ge50=cl_ge50,
        big=big, mean_size=mean_size, s2_weight=s2_weight, s2_excl_max=s2_excl_max,
        cn_ss=cn_ss, cn_aa=cn_aa,
        on=on, on_P=float(hit_map["P"].mean()), on_S=float(hit_map["S"].mean()),
        cov=cov,
        bare_P=per_am_stats["P"]["bare"], bare_S=per_am_stats["S"]["bare"],
        n_per_P=per_am_stats["P"]["mean_free_n"], n_per_S=per_am_stats["S"]["mean_free_n"],
        ca_unique_actual=ca_unique_actual, ca_unique_core=ca_unique_core, ca_pairs_actual=ca_pairs_actual,
        multi_contact_ratio=multi_contact_ratio, se_multi_am_frac=se_multi_am_frac,
        per_am=per_am_stats,
        bed=bed_stats,
        pairs_ss=pairs_ss,
    )

    # 6. Independent spatial uniformity (uni.py equivalent + cutoff sensitivity)
    if compute_uni:
        RD = 12.58e-3
        LH = 2.517e-3
        rc = np.where(t == 1, CORE_R[1], np.where(t == 2, CORE_R[2], 0.0))
        V = (4.0 / 3.0) * np.pi * (r ** 3)
        s_vol = np.where(t == 3, 1.0, (1.0 - (rc / r) ** 3) if has_shell else 0.0)
        Vt = float(V.sum())
        phi_global = float((V * s_vol).sum() / Vt)
        g_buslik = float((V * V * (s_vol - phi_global) ** 2).sum() / Vt)
        tr_all = cKDTree(P)

        uni = {"phi_global": phi_global}
        for w in (15, 20, 30):
            R = 0.5 * w * CG
            Vw = (4.0 / 3.0) * np.pi * (R ** 3)
            h = R
            ax = np.arange(-RD, RD + h / 2.0, h)
            zz = np.arange(-math.floor((LH - R) / h) * h, LH - R + 1e-12, h) if LH > R else np.array([0.0])
            X, Y, Z = np.meshgrid(ax, ax, zz, indexing="ij")
            C = np.c_[Z.ravel(), X.ravel(), Y.ravel()]
            C = C[np.hypot(C[:, 1], C[:, 2]) + R <= RD]
            nbrs_w = tr_all.query_ball_point(C, R + float(r.max()))
            win_tot = []
            win_se = []
            for c, l in zip(C, nbrs_w):
                if not l:
                    continue
                l_arr = np.asarray(l, dtype=np.int64)
                d = np.sqrt(np.sum((P[l_arr] - c) ** 2, axis=1))
                ov = sphere_overlap_vol(R, r[l_arr], d)
                tot = float(ov.sum())
                if tot <= 0.0:
                    continue
                se_ov = ov * (t[l_arr] == 3)
                if has_shell:
                    k_am = t[l_arr] < 3
                    if np.any(k_am):
                        rc_sub = np.where(k_am, rc[l_arr], 1e-9)
                        core_ov = sphere_overlap_vol(R, rc_sub, d)
                        se_ov = np.where(k_am, ov - core_ov, se_ov)
                win_tot.append(tot)
                win_se.append(float(se_ov.sum()))
            win_tot = np.asarray(win_tot, dtype=np.float64)
            win_se = np.asarray(win_se, dtype=np.float64)
            win_sf = win_tot / Vw
            win_ph = win_se / win_tot

            w_res = {}
            for cut in uni_cutoffs:
                m = win_sf > cut
                if np.sum(m) < 2:
                    w_res[cut] = dict(n=int(np.sum(m)), cv=float("nan"), mean=float("nan"), rnd=float("nan"), mean_sf=float("nan"))
                else:
                    ph_m = win_ph[m]
                    vs_m = win_tot[m]
                    cv_val = float(ph_m.std() / ph_m.mean())
                    rnd_val = float(math.sqrt(float(np.mean(g_buslik / vs_m))) / phi_global)
                    w_res[cut] = dict(
                        n=int(np.sum(m)),
                        cv=cv_val,
                        mean=float(ph_m.mean()),
                        rnd=rnd_val,
                        ratio=float(cv_val / rnd_val),
                        mean_sf=float(win_sf[m].mean()),
                        excl_se_frac=float(win_se[~m].sum() / win_se.sum()) if win_se.sum() > 0 else 0.0,
                        excl_am_frac=float((win_tot[~m] - win_se[~m]).sum() / (win_tot - win_se).sum()) if (win_tot - win_se).sum() > 0 else 0.0,
                    )
            uni[w] = w_res
        out["uni"] = uni

    return out


def random_thinning_null(n_se, pairs_ss, keep_frac, n_trials=40, seed=12345):
    """Pure-dilution null model: keep random subset of free SE with fixed positions."""
    rng = np.random.default_rng(seed)
    n_keep = int(round(n_se * keep_frac))
    cls, bigs, s2s, cnss, mszs = [], [], [], [], []
    u = pairs_ss[:, 0] if len(pairs_ss) else np.empty(0, dtype=np.int64)
    v = pairs_ss[:, 1] if len(pairs_ss) else np.empty(0, dtype=np.int64)
    for _ in range(n_trials):
        keep = np.zeros(n_se, dtype=bool)
        idx = rng.choice(n_se, size=n_keep, replace=False)
        keep[idx] = True
        remap = np.full(n_se, -1, dtype=np.int64)
        remap[idx] = np.arange(n_keep, dtype=np.int64)
        if len(u):
            m = keep[u] & keep[v]
            uu = remap[u[m]]
            vv = remap[v[m]]
        else:
            uu = np.empty(0, dtype=np.int64)
            vv = np.empty(0, dtype=np.int64)
        adj = coo_matrix((np.ones(len(uu), dtype=np.int8), (uu, vv)), shape=(n_keep, n_keep))
        nc, lab = connected_components(adj, directed=False)
        sz = np.bincount(lab)
        cls.append(float(np.mean(sz[lab] >= 2)))
        bigs.append(float(sz.max() / n_keep))
        s2s.append(float(np.sum(sz.astype(np.float64) ** 2) / n_keep))
        cnss.append(float(2.0 * len(uu) / n_keep))
        mszs.append(float(n_keep / nc))
    return dict(
        cl=float(np.mean(cls)),
        big=float(np.mean(bigs)),
        s2=float(np.mean(s2s)),
        cn_ss=float(np.mean(cnss)),
        mean_size=float(np.mean(mszs)),
    )


def load_csv(path):
    rows = {}
    ordered = []
    with open(path, "r", encoding="utf-8") as f:
        rdr = csv.DictReader(f)
        for r in rdr:
            d = {k: (int(v) if k in ("step", "n_se") else float(v)) for k, v in r.items()}
            rows[d["step"]] = d
            ordered.append(d)
    return rows, ordered


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack-dir", required=True, help="Directory of extracted MIXPILOT-1230 pack")
    ap.add_argument("--json-out", default=None, help="Optional JSON summary output path")
    args = ap.parse_args()
    pack = args.pack_dir

    print("=" * 88)
    print("Q1. EXACT SCENE-TO-CSV RECOMPUTATION CHECK (50 rotating scenes vs *_last100.csv)")
    print("=" * 88)

    rot_data = {}
    csv_data = {}
    max_diffs = defaultdict(float)

    for run in RUNS_ROT:
        csv_map, csv_rows = load_csv(os.path.join(pack, f"{run}_last100.csv"))
        csv_data[run] = (csv_map, csv_rows)
        files = sorted(glob.glob(os.path.join(pack, "frames", f"{run}_*.npz")))
        has_shell = run.startswith("X")
        res_list = [analyze_scene(f, has_shell, compute_uni=True, uni_cutoffs=(0.0, 0.1, 0.2, 0.3, 0.4)) for f in files]
        rot_data[run] = res_list

        run_diffs = defaultdict(float)
        ca_diff_actual = 0.0
        ca_diff_core = 0.0
        ca_diff_pairs = 0.0
        for res in res_list:
            row = csv_map[res["step"]]
            for k in ("cl", "on", "cov", "bare_P", "bare_S", "big", "mean_size", "cn_ss", "n_per_P", "n_per_S", "n_se"):
                d = abs(res[k] - row[k])
                run_diffs[k] = max(run_diffs[k], d)
                max_diffs[k] = max(max_diffs[k], d)
            ca_diff_actual = max(ca_diff_actual, abs(res["ca_unique_actual"] - row["contact_area_pct"]))
            ca_diff_core = max(ca_diff_core, abs(res["ca_unique_core"] - row["contact_area_pct"]))
            ca_diff_pairs = max(ca_diff_pairs, abs(res["ca_pairs_actual"] - row["contact_area_pct"]))

        print(f"\n[{run}] matched {len(res_list)}/{len(files)} scenes | n_P={res_list[0]['n_P']} n_S={res_list[0]['n_S']} n_SE={res_list[0]['n_se']}")
        print("  max|recompute - CSV|:",
              " ".join(f"{k}={run_diffs[k]:.2e}" for k in ("cl", "on", "cov", "bare_P", "bare_S", "big", "mean_size", "cn_ss")))
        print(f"  contact_area_pct max|diff|: unique/actual_AM={ca_diff_actual:.2e} | unique/core_AM={ca_diff_core:.4f} | all_pairs/actual_AM={ca_diff_pairs:.4f}")
        print(f"  multi-contact ratio (all AM-SE pairs / unique touching SE) = {np.mean([x['multi_contact_ratio'] for x in res_list]):.4f} "
              f"(SE touching >=2 AM: {100*np.mean([x['se_multi_am_frac'] for x in res_list]):.2f}%)")

    print("\n--- Overall max|recompute - CSV| across all 50 rotating scenes ---")
    for k, v in sorted(max_diffs.items()):
        print(f"  {k:<12s}: {v:.3e}")

    print("\n" + "=" * 88)
    print("Q1b. CSV 100-FRAME MEAN/SD & CONVERGENCE (Q1..Q4 quarters) vs 10-FRAME SUBSET")
    print("=" * 88)
    for run in RUNS_ROT:
        _, rows = csv_data[run]
        res10 = rot_data[run]
        m_cl = np.mean([r["cl"] for r in rows]) * 100
        sd_cl = np.std([r["cl"] for r in rows]) * 100
        m_on = np.mean([r["on"] for r in rows]) * 100
        m_ca = np.mean([r["contact_area_pct"] for r in rows])
        sd_ca = np.std([r["contact_area_pct"] for r in rows])
        m_cov = np.mean([r["cov"] for r in rows]) * 100
        q_cl = [np.mean([r["cl"] for r in rows[i*25:(i+1)*25]]) * 100 for i in range(4)]
        q_ca = [np.mean([r["contact_area_pct"] for r in rows[i*25:(i+1)*25]]) for i in range(4)]
        m10_cl = np.mean([x["cl"] for x in res10]) * 100
        m10_ca = np.mean([x["ca_unique_actual"] for x in res10])
        m10_ca_pairs = np.mean([x["ca_pairs_actual"] for x in res10])
        cv20_10 = np.mean([x["uni"][20][0.3]["cv"] for x in res10])
        rnd20_10 = np.mean([x["uni"][20][0.3]["rnd"] for x in res10])
        mean20_10 = np.mean([x["uni"][20][0.3]["mean"] for x in res10])
        print(f"{run:<7s} | 100f: cl={m_cl:5.2f}±{sd_cl:4.2f}%  on={m_on:5.2f}%  ca={m_ca:5.2f}±{sd_ca:4.2f}%  cov={m_cov:5.2f}% | "
              f"10f: cl={m10_cl:5.2f}% ca={m10_ca:5.2f}% ca_pairs={m10_ca_pairs:5.2f}% cv20={cv20_10:.3f} (rnd={rnd20_10:.3f}, mean={mean20_10:.3f})")
        print(f"        | quarters cl=[{', '.join(f'{v:.1f}' for v in q_cl)}]  ca=[{', '.join(f'{v:.2f}' for v in q_ca)}]")

    print("\n" + "=" * 88)
    print("Q1c. STOPPED BED SCENES (stop/, 18 scenes = 6 runs x 3 final frames)")
    print("=" * 88)
    stop_data = {}
    for run in RUNS_STOP:
        files = sorted(glob.glob(os.path.join(pack, "stop", f"{run}_*.npz")))
        has_shell = run.startswith("X")
        res_list = [analyze_scene(f, has_shell, compute_uni=True, uni_cutoffs=(0.0, 0.1, 0.2, 0.3, 0.4)) for f in files]
        stop_data[run] = res_list
        cl = np.mean([x["cl"] for x in res_list]) * 100
        on = np.mean([x["on"] for x in res_list]) * 100
        ca = np.mean([x["ca_unique_actual"] for x in res_list])
        ca_p = np.mean([x["ca_pairs_actual"] for x in res_list])
        cov = np.mean([x["cov"] for x in res_list]) * 100
        cvP_tot = np.mean([x["per_am"]["P"]["cv_tot"] for x in res_list])
        cvP_free = np.mean([x["per_am"]["P"]["cv_free"] for x in res_list])
        cvS_tot = np.mean([x["per_am"]["S"]["cv_tot"] for x in res_list])
        bareP = np.mean([x["bare_P"] for x in res_list]) * 100
        bareS = np.mean([x["bare_S"] for x in res_list]) * 100
        cv20 = np.mean([x["uni"][20][0.3]["cv"] for x in res_list])
        rnd20 = np.mean([x["uni"][20][0.3]["rnd"] for x in res_list])
        mean20 = np.mean([x["uni"][20][0.3]["mean"] for x in res_list])
        big = np.mean([x["big"] for x in res_list]) * 100
        cn_ss = np.mean([x["cn_ss"] for x in res_list])
        s2 = np.mean([x["s2_weight"] for x in res_list])
        mc = np.mean([x["multi_contact_ratio"] for x in res_list])
        print(f"{run:<10s} (n={len(res_list)}) | cl={cl:5.2f}%  on={on:5.2f}%  ca={ca:5.2f}% (pairs={ca_p:5.2f}%, mc={mc:.3f})  cov={cov:5.2f}% | "
              f"cvP_tot={cvP_tot:.3f} (free={cvP_free:.3f}) cvS_tot={cvS_tot:.3f} | bareP={bareP:4.1f}% bareS={bareS:4.1f}% | "
              f"cv20={cv20:.3f} (rnd={rnd20:.3f}, ratio={cv20/rnd20:.3f}, mean={mean20:.3f}) | big={big:5.2f}% cn_ss={cn_ss:.3f} S2={s2:.1f}")

    print("\n" + "=" * 88)
    print("Q3. C4 DECOMPOSITION (72 -> 47 -> 27 %): ACCOUNTING vs SURFACE vs DILUTION vs EXTRA")
    print("=" * 88)
    # 100-frame exact CSV means
    m_u = {k: np.mean([r[k] for r in csv_data["M83_U"][1]]) for k in ("cl", "on", "big", "mean_size", "cn_ss", "contact_area_pct")}
    m_c = {k: np.mean([r[k] for r in csv_data["M83_C"][1]]) for k in ("cl", "on", "big", "mean_size", "cn_ss", "contact_area_pct")}
    m_25 = {k: np.mean([r[k] for r in csv_data["X25_C"][1]]) for k in ("cl", "on", "big", "mean_size", "cn_ss", "contact_area_pct")}
    m_50 = {k: np.mean([r[k] for r in csv_data["X50_C"][1]]) for k in ("cl", "on", "big", "mean_size", "cn_ss", "contact_area_pct")}
    m_n0 = {k: np.mean([r[k] for r in csv_data["SE2_N0"][1]]) for k in ("cl", "on", "big", "mean_size", "cn_ss", "contact_area_pct")}

    for label, x, mx in (("X25_C (x=0.25)", 0.25, m_25), ("X50_C (x=0.50)", 0.50, m_50)):
        tot_u = m_u["cl"] * 100.0
        tot_acct = (1.0 - x) * m_u["cl"] * 100.0
        tot_surf = (1.0 - x) * m_c["cl"] * 100.0
        tot_obs = (1.0 - x) * mx["cl"] * 100.0
        d_total = tot_obs - tot_u
        d_acct = tot_acct - tot_u
        d_surf = tot_surf - tot_acct
        d_rem = tot_obs - tot_surf
        print(f"\n{label}:")
        print(f"  Total cl_all: M83_U={tot_u:.2f}% -> acct_only={tot_acct:.2f}% -> +surf(M83_C)={tot_surf:.2f}% -> obs={tot_obs:.2f}%")
        print(f"  Delta total = {d_total:+.2f}%p:")
        print(f"    (1) Accounting/definition (-x*cl_U) : {d_acct:+.2f}%p ({100*d_acct/d_total:.1f}% of drop)")
        print(f"    (2) Surface switch (M83_U->M83_C)   : {d_surf:+.2f}%p ({100*d_surf/d_total:.1f}% of drop; free cl: {m_u['cl']*100:.2f}->{m_c['cl']*100:.2f}%)")
        print(f"    (3) Free-SE drop (M83_C->X_C)       : {d_rem:+.2f}%p ({100*d_rem/d_total:.1f}% of drop; free cl: {m_c['cl']*100:.2f}->{mx['cl']*100:.2f}%)")
        # Linear dilution benchmark on cn_ss
        cn_pred_lin = (1.0 - x) * m_c["cn_ss"]
        print(f"  Free-SE cn_ss: M83_C={m_c['cn_ss']:.4f}, linear dilution (1-x)*cn_ss(M83_C)={cn_pred_lin:.4f}, OBS={mx['cn_ss']:.4f} (ratio obs/lin={mx['cn_ss']/cn_pred_lin:.4f})")

    # Monte Carlo pure-dilution (random thinning) on the 10 frames of M83_C, M83_U, SE2_N0, and stop/M83stop_C
    print("\n--- Monte Carlo Random-Thinning Null Model (pure concentration drop at fixed positions, 40 trials/frame) ---")
    for base_name, base_list in (("M83_C (rot,10f)", rot_data["M83_C"]), ("M83_U (rot,10f)", rot_data["M83_U"]), ("SE2_N0 (rot,10f)", rot_data["SE2_N0"]), ("M83stop_C (stop,3f)", stop_data["M83stop_C"])):
        for x, comp_name, comp_list in (
            (0.25, "X25_C" if "rot" in base_name else "X25stop_C", rot_data["X25_C"] if "rot" in base_name else stop_data["X25stop_C"]),
            (0.50, "X50_C" if "rot" in base_name else "X50stop_C", rot_data["X50_C"] if "rot" in base_name else stop_data["X50stop_C"]),
        ):
            nulls = [random_thinning_null(fr["n_se"], fr["pairs_ss"], 1.0 - x, n_trials=40, seed=1000 + i) for i, fr in enumerate(base_list)]
            n_cl = np.mean([d["cl"] for d in nulls]) * 100
            n_big = np.mean([d["big"] for d in nulls]) * 100
            n_s2 = np.mean([d["s2"] for d in nulls])
            n_cn = np.mean([d["cn_ss"] for d in nulls])
            obs_cl = np.mean([fr["cl"] for fr in comp_list]) * 100
            obs_big = np.mean([fr["big"] for fr in comp_list]) * 100
            obs_s2 = np.mean([fr["s2_weight"] for fr in comp_list])
            obs_cn = np.mean([fr["cn_ss"] for fr in comp_list])
            print(f"  Thin {base_name:<20s} keep={1-x:.2f} -> NULL: cl={n_cl:5.2f}% big={n_big:5.2f}% S2={n_s2:6.1f} cn_ss={n_cn:.3f} | "
                  f"OBS {comp_name:<9s}: cl={obs_cl:5.2f}% big={obs_big:5.2f}% S2={obs_s2:6.1f} cn_ss={obs_cn:.3f} | "
                  f"diff(OBS-NULL) cl={obs_cl-n_cl:+.2f}%p cn_ss={obs_cn-n_cn:+.3f}")

    # Also test: analytical constant-shell dilution null for C8 per-AM CV!
    print("\n" + "=" * 88)
    print("Q4a. C8 PER-AM SE CV DECOMPOSITION (DETERMINISTIC SHELL CONSTANT OFFSET vs REAL MIXING)")
    print("=" * 88)
    for tag, dmap, base_u, base_c, x25, x50 in (
        ("ROTATING (10f)", rot_data, "M83_U", "M83_C", "X25_C", "X50_C"),
        ("STOPPED  (3f)", stop_data, "M83stop_U", "M83stop_C", "X25stop_C", "X50stop_C"),
    ):
        print(f"\n[{tag}]")
        for run in (base_u, base_c, x25, x50) + (("M30stop_U", "M30stop_C") if "STOP" in tag else ("SE2_N0",)):
            rl = dmap[run]
            p_tot = np.mean([x["per_am"]["P"]["cv_tot"] for x in rl])
            p_free = np.mean([x["per_am"]["P"]["cv_free"] for x in rl])
            p_sh = np.mean([x["per_am"]["P"]["shell_share"] for x in rl])
            p_vsh = np.mean([x["per_am"]["P"]["v_shell_in_se_units"] for x in rl])
            p_nf = np.mean([x["per_am"]["P"]["mean_free_n"] for x in rl])
            s_tot = np.mean([x["per_am"]["S"]["cv_tot"] for x in rl])
            s_free = np.mean([x["per_am"]["S"]["cv_free"] for x in rl])
            s_sh = np.mean([x["per_am"]["S"]["shell_share"] for x in rl])
            print(f"  {run:<10s}: 9um CV_tot={p_tot:.3f} (CV_free={p_free:.3f}, shell_eq={p_vsh:5.1f} SE, free_n={p_nf:5.2f}, shell_share={100*p_sh:4.1f}%) | "
                  f"4um CV_tot={s_tot:.3f} (CV_free={s_free:.3f}, shell_share={100*s_sh:4.1f}%)")
        # Analytic null: what if X25/X50 kept M83_C's exact free-SE CV (or M83_U's) and simply added constant V_shell while scaling free_n by (1-x)?
        for ref_name in (base_u, base_c):
            ref_nf = np.mean([x["per_am"]["P"]["mean_free_n"] for x in dmap[ref_name]])
            ref_sd = np.mean([x["per_am"]["P"]["sd_free_n"] for x in dmap[ref_name]])
            for xn, x in ((x25, 0.25), (x50, 0.50)):
                vsh = np.mean([y["per_am"]["P"]["v_shell_in_se_units"] for y in dmap[xn]])
                obs_nf = np.mean([y["per_am"]["P"]["mean_free_n"] for y in dmap[xn]])
                obs_cv = np.mean([y["per_am"]["P"]["cv_tot"] for y in dmap[xn]])
                # Case A: same free CV as ref at observed mean_free_n
                cv_null_same_free_cv = (ref_sd / ref_nf) * obs_nf / (vsh + obs_nf)
                # Case B: pure Poisson free contacts at observed mean_free_n
                cv_null_poisson = math.sqrt(obs_nf) / (vsh + obs_nf)
                print(f"    Null({ref_name}->{xn}): if free_CV unchanged={cv_null_same_free_cv:.3f}, if Poisson free={cv_null_poisson:.3f}, OBS={obs_cv:.3f}")

    print("\n" + "=" * 88)
    print("Q4b. BETTER AGGLOMERATION METRICS (CLUSTER SIZE DISTRIBUTION, S2, BIG, CN_SS, BARE_AM)")
    print("=" * 88)
    print(f"{'Run':<10s} | {'cl>=2':>6s} {'ge3':>6s} {'ge5':>6s} {'ge10':>6s} {'ge50':>6s} | {'big':>6s} {'msz':>5s} {'S2':>7s} {'S2_ex':>6s} {'cn_ss':>5s} | {'bareP':>5s} {'bareS':>5s} | {'tot>=2':>6s} {'tot>=5':>6s} {'tot>=10':>7s}")
    for group_name, dmap in (("ROTATING (10f)", rot_data), ("STOPPED (3f)", stop_data)):
        print(f"--- {group_name} ---")
        for run, rl in dmap.items():
            x = SHELL_FRAC[run]
            cl2 = np.mean([r["cl"] for r in rl]) * 100
            cl3 = np.mean([r["cl_ge3"] for r in rl]) * 100
            cl5 = np.mean([r["cl_ge5"] for r in rl]) * 100
            cl10 = np.mean([r["cl_ge10"] for r in rl]) * 100
            cl50 = np.mean([r["cl_ge50"] for r in rl]) * 100
            big = np.mean([r["big"] for r in rl]) * 100
            msz = np.mean([r["mean_size"] for r in rl])
            s2 = np.mean([r["s2_weight"] for r in rl])
            s2e = np.mean([r["s2_excl_max"] for r in rl])
            cn = np.mean([r["cn_ss"] for r in rl])
            bp = np.mean([r["bare_P"] for r in rl]) * 100
            bs = np.mean([r["bare_S"] for r in rl]) * 100
            print(f"{run:<10s} | {cl2:6.2f} {cl3:6.2f} {cl5:6.2f} {cl10:6.2f} {cl50:6.2f} | {big:6.2f} {msz:5.2f} {s2:7.1f} {s2e:6.1f} {cn:5.2f} | {bp:5.1f} {bs:5.1f} | {(1-x)*cl2:6.2f} {(1-x)*cl5:6.2f} {(1-x)*cl10:7.2f}")

    print("\n" + "=" * 88)
    print("Q4c. SPATIAL UNIFORMITY (20 um WINDOW) CUTOFF SENSITIVITY & SEGREGATION / DILATION BIAS")
    print("=" * 88)
    for group_name, dmap in (("ROTATING (10f)", rot_data), ("STOPPED (3f)", stop_data)):
        print(f"\n--- {group_name} ---")
        for run, rl in dmap.items():
            phi = rl[0]["uni"]["phi_global"]
            zdiff = np.mean([r["bed"]["z_se_minus_am_mm"] for r in rl])
            rdiff = np.mean([r["bed"]["r_se_mean_mm"] - r["bed"]["r_am_mean_mm"] for r in rl])
            hbed = np.mean([r["bed"]["z_all_p90_minus_p10_mm"] for r in rl])
            print(f"  {run:<10s} (phi_glob={phi:.4f}, z_SE-z_AM={zdiff:+.3f}mm, r_SE-r_AM={rdiff:+.3f}mm, bed_p90-p10={hbed:.2f}mm)")
            for cut in (0.0, 0.1, 0.2, 0.3, 0.4):
                n_w = np.mean([r["uni"][20][cut]["n"] for r in rl])
                cv_w = np.mean([r["uni"][20][cut]["cv"] for r in rl])
                mn_w = np.mean([r["uni"][20][cut]["mean"] for r in rl])
                rnd_w = np.mean([r["uni"][20][cut]["rnd"] for r in rl])
                rat_w = np.mean([r["uni"][20][cut]["ratio"] for r in rl])
                ex_se = np.mean([r["uni"][20][cut]["excl_se_frac"] for r in rl]) * 100
                ex_am = np.mean([r["uni"][20][cut]["excl_am_frac"] for r in rl]) * 100
                print(f"    sf>{cut:.1f}: n={n_w:5.1f} cv20={cv_w:.3f} rnd={rnd_w:.3f} cv/rnd={rat_w:.3f} mean_SE={mn_w:.3f} (excl SE={ex_se:4.1f}% AM={ex_am:4.1f}%)")

    if args.json_out:
        summary = {
            "max_diffs_50frames": dict(max_diffs),
            "rot_100f_means": {
                r: {k: float(np.mean([row[k] for row in csv_data[r][1]])) for k in csv_data[r][1][0] if k != "step"}
                for r in RUNS_ROT
            },
        }
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)


if __name__ == "__main__":
    main()
