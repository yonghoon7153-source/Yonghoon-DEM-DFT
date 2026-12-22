#!/usr/bin/env python3
"""GW-1 Audit Script 3: Q6 Search Protocol, 4.5 A Near-M Coverage, G1 Median Loophole & 104-atom Explosion."""
import itertools
import json
from collections import Counter
from math import comb
from pathlib import Path
import numpy as np
from ase.io import read
from scipy.spatial import Delaunay

ROOT = Path("/tmp/gw_review_cd0a03148")
OUT = Path("/tmp/gw_probe_1/q6_audit.json")

card = json.loads((ROOT / "db/properties/space_htcs_estimand_2026_12_22.json").read_text())
designs_doc = json.loads((ROOT / "db/properties/space_htcs_designs.json").read_text())

a = read(str(ROOT / "db/structures/comp1_V0_k444.cif"))
cell = a.cell.array
sy = np.array(a.get_chemical_symbols())
fr = a.get_scaled_positions() % 1.0
by = {e: fr[sy == e] for e in ("Li", "P", "S", "Cl")}

def dist(f, others):
    d = others - f
    return np.linalg.norm((d - np.round(d)) @ cell, axis=1)

shifts = np.array(list(itertools.product((-1, 0, 1), repeat=3)))
pts = (np.vstack([by["S"], by["Cl"]])[:, None, :] + shifts[None]).reshape(-1, 3) @ cell
inv, holes = np.linalg.inv(cell), []
for tet in Delaunay(pts).simplices:
    v = pts[tet]
    m = 2 * (v[1:] - v[0])
    if abs(np.linalg.det(m)) < 1e-6:
        continue
    f = np.linalg.solve(m, (v[1:] ** 2).sum(1) - (v[0] ** 2).sum()) @ inv
    if np.all(f >= -1e-6) and np.all(f < 1 - 1e-6):
        holes.append(f)
empty = np.array([f for f in holes if dist(f, by["Li"]).min() >= 2.0 and dist(f, by["P"]).min() >= 2.6])
li, p_pos, n_li = by["Li"], by["P"], len(by["Li"])
lattice = np.vstack([li, empty])

def image(rot, t, x, tol):
    out = [int(d.argmin()) if (d := dist(y, x)).min() <= tol else -1 for y in (x @ rot.T + t) % 1]
    return out if -1 not in out and len(set(out)) == len(x) else None

ops = []
for perm in itertools.permutations(range(3)):
    for sg in itertools.product((1, -1), repeat=3):
        rot = np.zeros((3, 3))
        for i, j in enumerate(perm):
            rot[i, j] = sg[i]
        for c in by["Cl"]:
            t = c - rot @ by["Cl"][0]
            if all(image(rot, t, by[e], 0.2) for e in ("Cl", "P", "S", "Li")):
                g = image(rot, t, lattice, 0.4), image(rot, t, p_pos, 0.2)
                assert g[0] is not None
                ops.append(g)

def orbit_reps(confs, which):
    seen, reps = set(), []
    for c in confs:
        if c not in seen:
            reps.append(c)
            seen.update((g[which][c[0]], frozenset(g[0][x] for x in c[1])) for g in ops)
    return reps

e_idx = list(range(n_li, len(lattice)))
far = sorted((i, j) for i in e_idx for j in e_idx if i < j and dist(lattice[i], lattice[[j]])[0] >= 2.0)

reps = {
    "Li1": orbit_reps(((m, frozenset()) for m in range(n_li)), 0),
    "Li2": orbit_reps(((m, frozenset(v)) for m in range(n_li) for v in itertools.combinations([x for x in range(n_li) if x != m], 1)), 0),
    "Li3": orbit_reps(((m, frozenset(v)) for m in range(n_li) for v in itertools.combinations([x for x in range(n_li) if x != m], 2)), 0),
    "Li4": orbit_reps(((m, frozenset(v)) for m in range(n_li) for v in itertools.combinations([x for x in range(n_li) if x != m], 3)), 0),
    "P3":  orbit_reps(((p, frozenset(c)) for p in range(4) for c in far), 1),
    "P4":  orbit_reps(((p, frozenset([c])) for p in range(4) for c in e_idx), 1),
    "P5":  orbit_reps(((p, frozenset()) for p in range(4)), 1),
    "P6":  orbit_reps(((p, frozenset([c])) for p in range(4) for c in range(n_li)), 1),
    "P7":  orbit_reps(((p, frozenset(c)) for p in range(4) for c in itertools.combinations(range(n_li), 2)), 1),
}

print("=== 1. EXACT ORBIT COUNTS, COVERAGE & 4.5 A NEAR-M SUBSET COUNTS ===")
near_report = {}
print(f"{'Cls':4s} {'Orbits':6s} {'Cov(40)':8s} | {'Near(ALL<=4.5)':14s} {'Near(ANY<=4.5)':14s} | {'P(miss top1)':12s} {'P(miss top5)':12s}")
for k, rlist in reps.items():
    K = len(rlist)
    cov = min(1.0, 40.0 / K)
    is_p = k.startswith("P")
    n_all = n_any = 0
    for m_idx, defs in rlist:
        m_pos = p_pos[m_idx] if is_p else lattice[m_idx]
        if not defs:
            continue
        ds = [float(dist(m_pos, lattice[[x]])[0]) for x in defs]
        n_all += int(all(d <= 4.5 for d in ds))
        n_any += int(any(d <= 4.5 for d in ds))
    p_miss1 = 0.0 if K <= 40 else (comb(K - 1, 40) / comb(K, 40))
    p_miss5 = 0.0 if K <= 40 else (comb(K - 5, 40) / comb(K, 40) if K - 5 >= 40 else 0.0)
    near_report[k] = {
        "n_orbits": K, "coverage_40_pct": round(100*cov, 2),
        "near_M_all_le_4p5": n_all, "near_M_any_le_4p5": n_any,
        "p_miss_top1_uniform": round(p_miss1, 4), "p_miss_top5_uniform": round(p_miss5, 4),
    }
    print(f"{k:4s} {K:6d} {100*cov:7.2f}% | {n_all:14d} {n_any:14d} | {p_miss1:12.4f} {p_miss5:12.4f}")

li_neighbors_45 = sorted(Counter(int((dist(li[i], li) <= 4.5).sum() - 1) for i in range(n_li)).items())
p_voids_45 = sorted(Counter(int((dist(p_pos[i], empty) <= 4.5).sum()) for i in range(4)).items())
p_li_45 = sorted(Counter(int((dist(p_pos[i], li) <= 4.5).sum()) for i in range(4)).items())
print(f"\nNeighbors <= 4.5 A: Li->Li {li_neighbors_45}, P->void {p_voids_45}, P->Li {p_li_45}")

stab_p0 = [g for g in ops if g[1][0] == 0]
p5_pad_seen, p5_pad_n = set(), 0
for v in range(n_li):
    for e in e_idx:
        if (v, e) not in p5_pad_seen:
            p5_pad_n += 1
            p5_pad_seen.update((g[0][v], g[0][e]) for g in stab_p0)
print(f"P5 stabilizer={len(stab_p0)}, distinct 1-Li-moved padding configs={p5_pad_n} (needs 39; selection rule UNSPECIFIED)")

ids = {d["id"]: d for d in designs_doc["designs"]}
ctr = [c for c in card["machine (도구가 읽는 칸)"]["controls"] if c["class"] != "기록만"]
sampled_cells = []
for c in ctr:
    d = ids[c["id"]]
    for cell_obj in d["cells"]:
        cls = f"{cell_obj['site']}{d['q']}"
        K = near_report[cls]["n_orbits"]
        if K > 40:
            sampled_cells.append({"id": c["id"], "class_label": c["class"], "cell_class": cls, "K": K})
cls_counts = Counter(x["cell_class"] for x in sampled_cells)
print(f"\n=== 2. G1(b) SAMPLED CONTROL CELLS ({len(sampled_cells)} cells) ===")
print("Breakdown:", dict(cls_counts))
for x in sampled_cells:
    print(f"  {x['id']:4s} ({x['class_label']:7s}) {x['cell_class']} (K={x['K']}, cov={4000/x['K']:.1f}%)")

rng = np.random.default_rng(42)
mc_results = {}
print("\n=== 3. MONTE CARLO SAMPLING OVERSHOOT & G1(b) FALSE-PASS TEST (10,000 trials) ===")
for model_name in ("narrow_basin_m3_gap0p40", "smooth_exp_scale0p50"):
    mc_results[model_name] = {}
    for cls in ("Li2", "P3", "Li3", "Li4"):
        K = near_report[cls]["n_orbits"]
        n_samp = min(40, K)
        if model_name == "narrow_basin_m3_gap0p40":
            E_pop = np.concatenate([np.array([0.0, 0.02, 0.04]), 0.40 + rng.exponential(0.25, size=K-3)])
        else:
            raw = rng.exponential(0.50, size=K)
            E_pop = np.sort(raw - raw.min())
        overshoots_1, diffs = [], []
        both_miss_and_tight = 0
        for _ in range(10000):
            b1 = E_pop[rng.choice(K, size=n_samp, replace=False)].min()
            b2 = E_pop[rng.choice(K, size=n_samp, replace=False)].min()
            overshoots_1.append(b1)
            d12 = abs(b1 - b2)
            diffs.append(d12)
            if b1 > 0.30 and b2 > 0.30 and d12 <= 0.10:
                both_miss_and_tight += 1
        mc_results[model_name][cls] = {
            "K": K, "mean_overshoot_eV": round(float(np.mean(overshoots_1)), 4),
            "p90_overshoot_eV": round(float(np.quantile(overshoots_1, 0.90)), 4),
            "median_batch_diff_eV": round(float(np.median(diffs)), 4),
            "p90_batch_diff_eV": round(float(np.quantile(diffs, 0.90)), 4),
            "frac_diff_le_0p10": round(float(np.mean(np.array(diffs) <= 0.10)), 4),
            "frac_false_pass_both_gt0p30_diff_le0p10": round(both_miss_and_tight / 10000.0, 4),
        }
        r = mc_results[model_name][cls]
        print(f"  {model_name:24s} {cls:3s} (K={K:4d}): E[overshoot]={r['mean_overshoot_eV']:.3f}, med|d12|={r['median_batch_diff_eV']:.3f}, P(|d12|<=0.10)={r['frac_diff_le_0p10']:.3f}, P(both>0.30 & |d12|<=0.10)={r['frac_false_pass_both_gt0p30_diff_le0p10']:.3f}")

raw_104 = {
    "Ag1_Li1": 48, "Y3_Li3": 48 * comb(47, 2), "Y3_P3": 8 * comb(56, 2),
    "Si4_Li4": 48 * comb(47, 3), "Si4_P4": 8 * 56,
}
print("\n=== 4. G5 104-ATOM SUPERCELL RAW CONFIGURATION COUNTS ===")
for k, v in raw_104.items():
    print(f"  {k:10s}: raw={v:>9,d} (even /16 sym ops ≈ {v//16:>7,d}; 40 starts = {min(100.0, 40*1600/v):.4f}%)")

g5_cells = sum(len(ids[x]["cells"]) for x in ("Ag1", "Si4", "Y3"))
print(f"G5 dopants Ag1, Si4, Y3 actually have {g5_cells} cells (Ag1:1, Si4:2, Y3:2), whereas card counts '크기 확인 3'!")

OUT.write_text(json.dumps({
    "near_M_and_coverage": near_report, "sampled_control_cells": sampled_cells,
    "sampled_control_class_counts": dict(cls_counts), "p5_pad_orbits": p5_pad_n,
    "mc_sampling_bias": mc_results, "raw_104_configs": raw_104, "g5_actual_cell_count": g5_cells,
}, indent=2, ensure_ascii=False))
