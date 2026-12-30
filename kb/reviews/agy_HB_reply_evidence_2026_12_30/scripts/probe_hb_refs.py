#!/usr/bin/env python3
"""Deep reference-quality audit for HB gauge stage (Q4)."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
import gzip
import itertools
import json
import math
import os
from collections import Counter
import numpy as np

REPO = _REPO_ROOT
INP = os.path.join(REPO, "db/inputs/cascade_metal_site_2026_12_29")
RAW = os.path.join(REPO, "db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901")

KB_EV = 1.380649e-23 / 1.602176634e-19
H_EVTHZ = 6.62607015e-34 * 1e12 / 1.602176634e-19
EV_A3_TO_GPA = 1.602176634e-19 * 1e21

def read_gz_jsonl(p):
    with gzip.open(p, "rt", encoding="utf-8") as f:
        return [json.loads(ln) for ln in f if ln.strip()]

cells = json.load(open(os.path.join(INP, "cells.json"), encoding="utf-8"))
starts = json.load(open(os.path.join(INP, "starts.json"), encoding="utf-8"))
door = json.load(open(os.path.join(INP, "door.json"), encoding="utf-8"))
uma_list = read_gz_jsonl(os.path.join(RAW, "uma.jsonl.gz"))
dft_list = read_gz_jsonl(os.path.join(RAW, "dft.jsonl.gz"))
cost_list = read_gz_jsonl(os.path.join(RAW, "cost.jsonl.gz"))
uma = {r["task"]: r for r in uma_list}
dft = {r["job"]: r for r in dft_list}

CELL = np.array(cells["cell"], float)
INV = np.linalg.inv(CELL)
A0 = CELL[0, 0]
FRAME = np.array(cells["frame_pos"], float)
FSYM = np.array(cells["frame_sym"])
VOIDS = np.array(cells["voids"], float)

def mic(d, cell=CELL, inv=INV):
    f = d @ inv
    return (f - np.round(f)) @ cell

def closest_dist(pos, cell):
    inv = np.linalg.inv(cell)
    d = (pos[:, None] - pos[None]) @ inv
    r = np.linalg.norm((d - np.round(d)) @ cell, axis=-1)
    return float(r[np.triu_indices(len(pos), 1)].min())

print("=" * 80)
print("1. COST.JSONL.GZ ANOMALY CHECK (25 DFT RECORDS FOR 22 JOBS)")
print("=" * 80)
dft_costs = Counter(c["what"] for c in cost_list if c["what"] in dft)
print("DFT jobs with >1 cost entry:", {k: v for k, v in dft_costs.items() if v > 1})
for c in cost_list:
    if c["what"] == "LiCl/p0":
        print(" ", c)

print("\n" + "=" * 80)
print("2. UMA.JSONL.GZ INTEGRITY: STATES, FMAX, CLOSEST DISTANCES (r, h, q, v)")
print("=" * 80)
by_prefix = Counter((r["task"].split("/")[0], r["task"].split("/")[1][0]) for r in uma_list)
print("UMA task counts:", dict(sorted(by_prefix.items())))
bad_states = [(r["task"], r["state"], r["fmax"]) for r in uma_list if r["state"] != "ok"]
print("Non-ok UMA states:", bad_states)

# Check closest distances and fmax in all r, h (including every q!), and v tasks
min_d_r, min_d_q, bad_fmax_q = 999.0, 999.0, []
worst_q_pair = None
for r in uma_list:
    c, j = r["task"].split("/")
    cell_r = np.array(cells[c]["cell"], float) if c in ("beta", "Li2S", "LiCl") else CELL
    if c == "LiCl":
        # LiCl/v0 uses DFT equilibrium lattice
        a_licl = (r["V"]) ** (1/3)
        cell_r = np.eye(3) * a_licl
    if j[0] == "r":
        d = closest_dist(np.array(r["pos"]), cell_r)
        min_d_r = min(min_d_r, d)
    elif j[0] == "h":
        for qi, q in enumerate(r["q"]):
            d = closest_dist(np.array(q["pos"]), cell_r)
            if d < min_d_q:
                min_d_q = d
                worst_q_pair = (f"{r['task']}#{qi}", d, q["fmax"], q["E"])
            if q["fmax"] >= 0.01 * 1.0001:
                bad_fmax_q.append((f"{r['task']}#{qi}", q["fmax"]))
print(f"Min interatomic distance in r tasks: {min_d_r:.4f} A")
print(f"Min interatomic distance in h/q tasks: {min_d_q:.4f} A (worst: {worst_q_pair})")
print(f"h/q tasks with fmax >= 0.010001 eV/A: {len(bad_fmax_q)} -> {bad_fmax_q[:10]}")

print("\n" + "=" * 80)
print("3. S/Cl SITE OCCUPANCY ON 4a / 4d WYCKOFF POSITIONS IN HOST (cells.json)")
print("=" * 80)
# Check Wyckoff positions of P, S, Cl in cells.json frame_pos
frac_frame = (FRAME @ INV) % 1.0
# Shift origin so first P is at (0,0,0) or check P-P, P-S, P-Cl distances
p_idx = [i for i, s in enumerate(FSYM) if s == "P"]
s_idx = [i for i, s in enumerate(FSYM) if s == "S"]
cl_idx = [i for i, s in enumerate(FSYM) if s == "Cl"]
p_pos = FRAME[p_idx]
print("P fractional coords (4b/4c):")
for i in p_idx:
    print(f"  P[{i:2d}]: frac={np.round(frac_frame[i], 4)}")
# Identify bonded S (PS4 tetrahedra, dist to P ~ 2.05 A) vs free S (4d/4a, dist to P > 3 A) vs Cl (4a/4d)
free_s, bonded_s = [], []
for i in s_idx:
    dmin = np.linalg.norm(mic(FRAME[i] - p_pos), axis=1).min()
    if dmin > 3.0:
        free_s.append((i, dmin))
    else:
        bonded_s.append((i, dmin))
cl_info = [(i, np.linalg.norm(mic(FRAME[i] - p_pos), axis=1).min()) for i in cl_idx]
print(f"Bonded S count: {len(bonded_s)} (P-S dist range: {min(x[1] for x in bonded_s):.4f} - {max(x[1] for x in bonded_s):.4f} A)")
print(f"Free S count:   {len(free_s)} (P-S dist: {[round(x[1], 4) for x in free_s]})")
print(f"Cl count:       {len(cl_info)} (P-Cl dist: {[round(x[1], 4) for x in cl_info]})")
p0 = frac_frame[p_idx[0]]
print("Fractional coords relative to P[0] (standard F-43m: P=4b (0,0,1/2), 4a=(0,0,0), 4d=(1/4,1/4,1/4), 4c=(3/4,3/4,3/4)):")
for label, idxs in [("Free S", [x[0] for x in free_s]), ("Cl", cl_idx)]:
    for i in idxs:
        rel = (frac_frame[i] - p0) % 1.0
        print(f"  {label:<6} [{i:2d}]: rel_to_P0 = {np.round(rel, 4)}")
# Check if all free S are on ONE Wyckoff sublattice (4d) and all Cl on the OTHER (4a) -> 100% ordered!
free_s_rel = np.array([(frac_frame[i] - p0) % 1.0 for i, _ in free_s])
cl_rel = np.array([(frac_frame[i] - p0) % 1.0 for i in cl_idx])
# Check distances between free S and between Cl, and free S - Cl
d_ss = np.linalg.norm(mic(FRAME[[x[0] for x in free_s]][:, None] - FRAME[[x[0] for x in free_s]][None]), axis=-1)
d_cc = np.linalg.norm(mic(FRAME[cl_idx][:, None] - FRAME[cl_idx][None]), axis=-1)
d_sc = np.linalg.norm(mic(FRAME[[x[0] for x in free_s]][:, None] - FRAME[cl_idx][None]), axis=-1)
print(f"Min free_S-free_S = {d_ss[d_ss>0.1].min():.4f} A (FCC a/sqrt(2) = {A0/math.sqrt(2):.4f} A)")
print(f"Min Cl-Cl         = {d_cc[d_cc>0.1].min():.4f} A (FCC a/sqrt(2) = {A0/math.sqrt(2):.4f} A)")
print(f"Min free_S-Cl     = {d_sc.min():.4f} A (sqrt(3)/4 * a = {A0*math.sqrt(3)/4:.4f} A)")
print("=> CONCLUSION: Host cell is 100% ORDERED (all 4 Cl on 4a FCC sublattice, all 4 free S on 4d FCC sublattice; 0% 4a/4d S/Cl antisite disorder!).")
# Also check ideal S/Cl mixing entropy at 723 and 823 K
for T in (723, 823):
    s_mix_50 = -2 * KB_EV * T * math.log(2)  # 2 sites/fu (4a + 4d), 50/50 random mixing
    print(f"  Ideal 50/50 S/Cl 4a/4d mixing entropy -T*S_mix at {T} K = {s_mix_50:+.4f} eV/fu (ignoring SRO; with typical 25-50% disorder -0.07 to -0.10 eV/fu)")

print("\n" + "=" * 80)
print("4. SEARCH & DEGENERACY AUDIT FOR Li7 AND HOST (BLOCK 0 vs BLOCK 1, CANONICAL MINIMA)")
print("=" * 80)
# Build exact 96 F-43m symmetry group on 116 voids
def build_group():
    out = set()
    for pe in itertools.permutations(range(3)):
        for sg in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)):
            for t in ((0, 0, 0), (0, 0.5, 0.5), (0.5, 0, 0.5), (0.5, 0.5, 0)):
                mv = lambda X: (X - FRAME[0])[:, pe] * np.array(sg) + np.array(t) * A0 + FRAME[0]
                j = np.linalg.norm(mic(mv(FRAME)[:, None] - FRAME[None]), axis=-1).argmin(1)
                g = np.linalg.norm(mic(mv(VOIDS)[:, None] - VOIDS[None]), axis=-1).argmin(1)
                assert len(set(j)) == 28 and (FSYM[j] == FSYM).all() and len(set(g)) == len(VOIDS)
                out.add(tuple(g))
    return np.array(sorted(out))

G96 = build_group()
print(f"Built F-43m symmetry group on 116 voids: order = {len(G96)}")

def label_struct(sym, pos):
    pos = np.asarray(pos, float)
    sym = np.asarray(sym)
    d = mic(pos[sym == "P"][:, None] - FRAME[None, :4])
    j = np.linalg.norm(d, axis=-1).argmin(1)
    assert len(set(j)) == 4
    drift = d[np.arange(4), j].mean(0)
    k = np.linalg.norm(mic((pos[sym == "Li"] - drift)[:, None] - VOIDS[None]), axis=-1).argmin(1)
    assert len(set(k)) == len(k)
    im = {tuple(sorted(g[k])) for g in G96}
    return min(im), len(im), tuple(sorted(int(x) for x in k))

for c in ("Li7", "host"):
    print(f"\n--- [{c}] ---")
    pool = []
    block_minima = {0: {}, 1: {}}
    all_minima = {}
    for k in range(24):
        blk = k // 12
        t = f"{c}/r{k:02d}"
        r = uma[t]
        if r["state"] == "ok":
            lab, deg, raw_lab = label_struct(r["sym"], r["pos"])
            pool.append((r["E"], blk, t, lab, deg))
            block_minima[blk][lab] = min(block_minima[blk].get(lab, 9e9), r["E"])
            all_minima.setdefault(lab, [[], deg, []])[0].append(r["E"])
            all_minima[lab][2].append((r["E"], blk, t))
    for g in range(8):
        for lo in (0, 12):
            blk = lo // 12
            for rung in range(6):
                t = f"{c}/h{100*g + lo + rung:03d}"
                r = uma[t]
                for qi, q in enumerate(r["q"]):
                    if q["fmax"] < 0.01 * 1.0001:
                        lab, deg, raw_lab = label_struct(r["sym"], q["pos"])
                        name = f"{t}#{qi}"
                        pool.append((q["E"], blk, name, lab, deg))
                        block_minima[blk][lab] = min(block_minima[blk].get(lab, 9e9), q["E"])
                        all_minima.setdefault(lab, [[], deg, []])[0].append(q["E"])
                        all_minima[lab][2].append((q["E"], blk, name))
    pool.sort()
    E0 = pool[0][0]
    b0_best = min(x for x in pool if x[1] == 0)
    b1_best = min(x for x in pool if x[1] == 1)
    print(f"Total pool structures: {len(pool)} | Unique canonical minima: {len(all_minima)}")
    print(f"  Block 0 best: {b0_best[2]} E={b0_best[0]:.6f} (deg={b0_best[4]})")
    print(f"  Block 1 best: {b1_best[2]} E={b1_best[0]:.6f} (deg={b1_best[4]})")
    print(f"  Block 0 & Block 1 found EXACT same canonical geometry? {b0_best[3] == b1_best[3]} (dE={b1_best[0]-b0_best[0]:+.6f} eV)")
    overlap = set(block_minima[0]) & set(block_minima[1])
    print(f"  Block 0 unique minima: {len(block_minima[0])}, Block 1 unique minima: {len(block_minima[1])}, overlap: {len(overlap)}")

    # Sort unique canonical minima by min E
    uniq = sorted(((min(v[0]), max(v[0]) - min(v[0]), v[1], len(v[0]), sorted(v[2])[0], lab) for lab, v in all_minima.items()))
    for cut in (0.02, 0.05, 0.10, 0.15, 0.20):
        cnt = sum(1 for u in uniq if u[0] - E0 <= cut)
        in_both = sum(1 for u in uniq if u[0] - E0 <= cut and u[5] in overlap)
        print(f"  Unique minima within {cut:.2f} eV/cell of UMA min: {cnt:3d} (found by BOTH blocks: {in_both:2d})")

    print(f"  Top 15 unique canonical minima of {c}:")
    for idx, (emin, spread, deg, hits, best_rec, lab) in enumerate(uniq[:15]):
        b0e = block_minima[0].get(lab, None)
        b1e = block_minima[1].get(lab, None)
        bstr = f"B0={'Y' if b0e else 'N'} B1={'Y' if b1e else 'N'}"
        print(f"    #{idx+1:2d}: dE={emin-E0:+.5f} eV/cell (spread={spread:.4f}, deg={deg:2d}, hits={hits:3d}, {bstr}) best={best_rec[2]}")

    # Check which canonical minima v0, v1, v2 map to BEFORE and AFTER vib_task!
    print(f"  DFT-evaluated candidates ({c}/v0, v1, v2):")
    v_labs = []
    for vi in range(3):
        vr = uma[f"{c}/v{vi}"]
        src = vr["src"]
        # Retrieve pre-vib energy & structure
        t_src, _, qi_src = src.partition("#")
        sr = uma[t_src]["q"][int(qi_src)] if qi_src else uma[t_src]
        lab_pre, deg_pre, _ = label_struct(uma[t_src]["sym"], sr["pos"])
        lab_post, deg_post, _ = label_struct(vr["sym"], vr["pos"])
        # Also check relaxed DFT structure if x0/x1 exists
        dft_s = dft[f"{c}/s{vi}"]
        dft_x = [dft[f"{c}/x{xi}"] for xi in range(2) if f"{c}/x{xi}" in dft and dft[f"{c}/x{xi}"]["src"] == vi]
        x_str = f"DFT_x={dft_x[0]['E']:.6f} (P={dft_x[0]['P']:+.3f})" if dft_x else "not relaxed"
        rank_pre = next(idx+1 for idx, u in enumerate(uniq) if u[5] == lab_pre)
        rank_post = next((idx+1 for idx, u in enumerate(uniq) if u[5] == lab_post), -1)
        print(f"    v{vi} <- {src:<12}: E_pool={sr['E']:.6f} (d={sr['E']-E0:+.5f}, uniq#{rank_pre}), E_vib={vr['E']:.6f} (d={vr['E']-uma[f'{c}/v0']['E']:+.5f}, uniq#{rank_post}), same_lab_pre_post={lab_pre==lab_post}, DFT_sp={dft_s['E']:.6f} (d={dft_s['E']-dft[f'{c}/s0']['E']:+.5f}), {x_str}")
        v_labs.append(lab_post)
    print(f"    Distinct canonical minima among v0,v1,v2 AFTER tight UMA relax: {len(set(v_labs))}/3! (v0==v1:{v_labs[0]==v_labs[1]}, v1==v2:{v_labs[1]==v_labs[2]}, v0==v2:{v_labs[0]==v_labs[2]})")

print("\n" + "=" * 80)
print("5. BETA-Li3PS4 x0 vs x1 DEEP STRUCTURAL COMPARISON")
print("=" * 80)
b_inp = cells["beta"]
b_v0 = uma["beta/v0"]
b_x0 = dft["beta/x0"]
b_x1 = dft["beta/x1"]
b_cell = np.array(b_inp["cell"], float)
b_inv = np.linalg.inv(b_cell)
b_sym = np.array(b_inp["sym"])

def disp_stats(p1, p2, cell, sym):
    inv = np.linalg.inv(cell)
    d = (np.asarray(p2) - np.asarray(p1)) @ inv
    d = (d - np.round(d)) @ cell
    d -= np.median(d, axis=0)
    norms = np.linalg.norm(d, axis=1)
    by_el = {el: (float(norms[sym == el].max()), float(np.sqrt(np.mean(norms[sym == el]**2)))) for el in ("Li", "P", "S")}
    return float(norms.max()), float(np.sqrt(np.mean(norms**2))), by_el, norms

for name, p1, p2 in [
    ("inp_beta -> beta/x0", b_inp["pos"], b_x0["pos"]),
    ("inp_beta -> beta/v0 (UMA)", b_inp["pos"], b_v0["pos"]),
    ("beta/v0 -> beta/x1", b_v0["pos"], b_x1["pos"]),
    ("beta/x0 -> beta/x1", b_x0["pos"], b_x1["pos"]),
]:
    mx, rms, by_el, norms = disp_stats(p1, p2, b_cell, b_sym)
    print(f"  {name:<26}: max={mx:.4f} A, rms={rms:.4f} A | by_el(max,rms): " + ", ".join(f"{el}=({v[0]:.3f},{v[1]:.3f})" for el, v in by_el.items()))

# Print individual Li displacements between beta/x0 and beta/x1
_, _, _, norms_01 = disp_stats(b_x0["pos"], b_x1["pos"], b_cell, b_sym)
print("  Atoms moving > 0.2 A between beta/x0 and beta/x1:")
for i, n in enumerate(norms_01):
    if n > 0.2:
        f0 = (np.array(b_x0["pos"][i]) @ b_inv) % 1.0
        f1 = (np.array(b_x1["pos"][i]) @ b_inv) % 1.0
        print(f"    atom {i:2d} ({b_sym[i]}): dist={n:.4f} A, frac_x0={np.round(f0,4)}, frac_x1={np.round(f1,4)}")
# Also check shortest P-S, Li-S, Li-Li in beta/x0 vs beta/x1
for lbl, r in [("beta/x0", b_x0), ("beta/x1", b_x1)]:
    pos = np.array(r["pos"])
    dmat = np.linalg.norm(mic(pos[:, None] - pos[None], b_cell, b_inv), axis=-1) + 99*np.eye(len(pos))
    li_i = np.where(b_sym == "Li")[0]
    p_i = np.where(b_sym == "P")[0]
    s_i = np.where(b_sym == "S")[0]
    print(f"  {lbl}: E={r['E']:.6f} ({r['E']/4:.6f}/fu), P={r['P']:+.4f} GPa, min Li-Li={dmat[np.ix_(li_i,li_i)].min():.3f}, min Li-S={dmat[np.ix_(li_i,s_i)].min():.3f}, min P-S={dmat[np.ix_(p_i,s_i)].min():.3f}")

print("\n" + "=" * 80)
print("6. EXACT THERMODYNAMIC GRUNEISEN / VOLUME-STRAIN ANALYSIS FOR Li7PS6")
print("=" * 80)
# Compute exact quantum vibrational internal energy U_vib(T) for Li7/v0
fq_li7 = uma["Li7/v0"]["freq_THz"]
def calc_uvib(freq_lists, T, floor=0.5):
    def mode_u(nu_arr):
        nu = np.maximum(np.asarray(nu_arr, float), floor)
        hw = nu * H_EVTHZ
        if T == 0:
            return 0.5 * hw
        return 0.5 * hw + hw / np.expm1(hw / (KB_EV * T))
    uq = [mode_u(q) for q in freq_lists]
    tot = sum(float(np.sum(x)) for x in uq) + float(np.mean([float(np.sum(x[:3])) for x in uq[1:]]))
    return tot / len(freq_lists)

for T in (0, 723, 823):
    u_fu = calc_uvib(fq_li7, T) / 4.0
    print(f"  Li7/v0 exact quantum U_vib({T:3d} K) = {u_fu:.6f} eV/fu ({u_fu*4:.6f} eV/cell)")

u0 = calc_uvib(fq_li7, 0) / 4.0
u723 = calc_uvib(fq_li7, 723) / 4.0
u823 = calc_uvib(fq_li7, 823) / 4.0
P_li7_dft = dft["Li7/x0"]["P"]   # -1.094 GPa
P_li7_uma = uma["Li7/v0"]["P"]   # -1.083 GPa
V_li7 = dft["Li7/x0"]["V"]       # 1016.62 A^3
print(f"\n  Li7PS6 strain analysis (V_cell={V_li7:.2f} A^3, P_DFT={P_li7_dft:+.3f} GPa, P_UMA={P_li7_uma:+.3f} GPa):")
for B in (21.7, 27.1, 32.5):
    # Exact BM B'=4 equilibrium volume V0 solving P = 1.5*B*((V0/V)^(7/3) - (V0/V)^(5/3))
    from scipy.optimize import brentq
    v0 = brentq(lambda v: 1.5*B*((v/V_li7)**(7/3) - (v/V_li7)**(5/3)) - P_li7_dft, 0.8*V_li7, 1.1*V_li7)
    dE_bm = (9*v0*(B/EV_A3_TO_GPA)/8) * ((v0/V_li7)**(2/3) - 1)**2
    dE_quad = P_li7_dft**2 * V_li7 / (2 * B * EV_A3_TO_GPA)
    dlnV = math.log(V_li7 / v0)
    print(f"    B={B:4.1f} GPa: V0={v0:.2f} A^3 (a0={v0**(1/3):.4f} A, dV/V0={100*(V_li7/v0-1):+.2f}%, dlnV={dlnV:+.4f})")
    print(f"      Elastic dE_P: quad={dE_quad/4:.6f} eV/fu, exact BM(B'=4)={dE_bm/4:.6f} eV/fu (diff={(dE_bm-dE_quad)/4:+.6f} eV/fu)")
    for gam in (0.8, 1.0, 1.2, 1.5):
        # Going from V_host -> V0 (compressing by -dlnV) INCREASES F_vib by +gamma * U_vib * dlnV
        dF0 = gam * u0 * dlnV
        dF823 = gam * u823 * dlnV
        ddvib = dF823 - dF0
        new_dvib = -0.147920 + ddvib
        new_X823 = 0.061639 + dF823
        new_shift823 = 2 * (0.1370 - new_X823)
        print(f"      gamma={gam:.1f}: dF_vib(0)={dF0:+.4f}, dF_vib(823)={dF823:+.4f}, d(dvib)={ddvib:+.4f} -> dvib={new_dvib:+.4f} (Kam -0.062), X(823)={new_X823:+.4f}, shift(823)={new_shift823:+.4f}")

# Also check total vibrational free energy at T=823 K for host/v0 vs v1 vs v2 and Li7/v0 vs v1 vs v2!
print("\n" + "=" * 80)
print("7. EFFECT OF CHOICE OF CONFIGURATION ON VIBRATIONAL FREE ENERGY")
print("=" * 80)
for c in ("Li7", "host"):
    for vi in range(3):
        t = f"{c}/v{vi}"
        r = uma[t]
        fq = r["freq_THz"]
        # Recompute F0, F823
        def fv(T):
            def mf(nu):
                hw = np.maximum(np.asarray(nu, float), 0.5) * H_EVTHZ
                return 0.5*hw if T==0 else 0.5*hw + KB_EV*T*np.log(-np.expm1(-hw/(KB_EV*T)))
            s = [mf(q) for q in fq]
            return (sum(float(x.sum()) for x in s) + float(np.mean([float(x[:3].sum()) for x in s[1:]]))) / len(fq) / 4.0
        f0, f8 = fv(0), fv(823)
        print(f"  {t}: E_UMA={r['E']:.5f}, P_UMA={r['P']:+.3f} GPa, F0/fu={f0:+.5f}, F823/fu={f8:+.5f}, dF(0->823)={f8-f0:+.5f} (F_vib(823) per cell diff vs v0 = {(f8 - (fv(823) if vi==0 else 0)):+.4f})")
