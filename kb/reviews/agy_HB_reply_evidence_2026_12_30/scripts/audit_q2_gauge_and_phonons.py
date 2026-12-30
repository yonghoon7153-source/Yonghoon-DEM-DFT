#!/usr/bin/env python3
"""Independent audit of Q2: gauge shift decomposition, pressure corrections,
UMA-vs-DFT energy comparisons, and mode-by-mode phonon diagnostics."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
import gzip
import json
import math
import os
import numpy as np

RAW = f"{_REPO_ROOT}/db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901"
INP = f"{_REPO_ROOT}/db/inputs/cascade_metal_site_2026_12_29"
GAUGE_JSON = f"{_REPO_ROOT}/db/properties/cascade_metal_site_gauge_reading_2026_12_30.json"

KB = 8.617333262e-5
H_EVTHZ = 4.135667696e-3
X_KAM = {0: 0.199, 723: 0.1465, 823: 0.1370}
C7_KAM = {723: -0.2723, 823: -0.3411}
HIGHT = {723: -0.0659, 823: -0.0954}
DVIB_KAM = -0.062
B_GPA = (21.7, 32.5)
FU = {"Li7": 4, "host": 4, "beta": 4, "LiCl": 1, "Li2S": 1}

uma = {r["task"]: r for r in (json.loads(l) for l in gzip.open(f"{RAW}/uma.jsonl.gz", "rt"))}
dft = {r["job"]: r for r in (json.loads(l) for l in gzip.open(f"{RAW}/dft.jsonl.gz", "rt"))}
gauge_ref = json.load(open(GAUGE_JSON))

def fvib(freq, T, floor=0.5):
    def f(v):
        e = np.maximum(np.asarray(v, float), floor) * H_EVTHZ
        return e / 2.0 if T == 0 else e / 2.0 + KB * T * np.log1p(-np.exp(-e / (KB * T)))
    s = [f(v) for v in freq]
    return float((sum(x.sum() for x in s) + np.mean([x[:3].sum() for x in s[1:]])) / len(freq))

def bm3(V, E):
    x = np.asarray(V, float) ** (-2.0 / 3.0)
    c = np.polyfit(x, np.asarray(E, float), 3)
    d1 = np.polyder(c)
    r = [z.real for z in np.roots(d1) if abs(z.imag) < 1e-12 and np.polyval(np.polyder(d1), z.real) > 0 and x.min() < z.real < x.max()]
    v0 = r[0] ** -1.5
    d2 = np.polyval(np.polyder(d1), r[0]) * (2.0 / 3.0 * v0 ** (-5.0 / 3.0)) ** 2
    return float(v0), float(np.polyval(c, r[0])), float(v0 * d2 * 160.21766), float(np.abs(np.polyval(c, x) - E).max())

def p_corr(r, B=None):
    if B == 0:
        return 0.0
    bs = B_GPA if B is None else (B,)
    return -sum(r["P"] ** 2 * r["V"] / (2.0 * b) / 160.21766 for b in bs) / len(bs)

print("=== 1. EXACT GAUGE & SHIFT DECOMPOSITION ===")
li7_fin = min((dft[f"Li7/x{i}"] for i in range(2)), key=lambda r: r["E"])
host_fin = min((dft[f"host/x{i}"] for i in range(2)), key=lambda r: r["E"])
beta_fin = min((dft[f"beta/x{i}"] for i in range(2)), key=lambda r: r["E"])
li2s_fin = dft["Li2S/p0"]
licl_v0, licl_e0, licl_B0, licl_res = bm3([dft[f"LiCl/p{i}"]["V"] for i in range(7)], [dft[f"LiCl/p{i}"]["E"] for i in range(7)])

print(f"Selected DFT minima: Li7={li7_fin['job']} (src={li7_fin['src']}), host={host_fin['job']} (src={host_fin['src']}), beta={beta_fin['job']}")
print(f"beta/x0 vs beta/x1: E(x0)={dft['beta/x0']['E']:.6f}, E(x1)={dft['beta/x1']['E']:.6f}, diff={(dft['beta/x1']['E']-dft['beta/x0']['E'])/4:+.6f} eV/fu")
print(f"LiCl BM3: a={(4*licl_v0)**(1/3):.6f} A, E0={licl_e0:.6f} eV/fu, B0={licl_B0:.3f} GPa, max_res={licl_res:.2e} eV")

E_raw = {
    "Li7": li7_fin["E"] / 4.0,
    "host": host_fin["E"] / 4.0,
    "beta": beta_fin["E"] / 4.0,
    "Li2S": li2s_fin["E"],
    "LiCl": licl_e0,
}
dE_P = {
    "Li7": p_corr(li7_fin) / 4.0,
    "host": p_corr(host_fin) / 4.0,
    "beta": p_corr(beta_fin) / 4.0,
    "Li2S": 0.0,
    "LiCl": 0.0,
}
E_corr = {k: E_raw[k] + dE_P[k] for k in E_raw}

print("\nPressure corrections per f.u. (eV/fu):")
for k, r in [("Li7", li7_fin), ("host", host_fin), ("beta", beta_fin), ("Li2S", li2s_fin)]:
    pc_217 = p_corr(r, 21.7) / FU[k]
    pc_325 = p_corr(r, 32.5) / FU[k]
    print(f"  {k:5s}: P={r['P']:+7.3f} GPa, V={r['V']:7.2f} A^3 -> dE_P(21.7)={pc_217:+.6f}, dE_P(32.5)={pc_325:+.6f}, avg={dE_P[k]:+.6f} eV/fu")

X_elec_raw = E_raw["Li7"] - E_raw["beta"] - 2 * E_raw["Li2S"]
X_elec_corr = E_corr["Li7"] - E_corr["beta"] - 2 * E_corr["Li2S"]
print(f"\nX_elec_raw  = {X_elec_raw:+.6f} eV/fu (gauge_json: {gauge_ref['gauge']['X_energy_raw']:+.6f})")
print(f"X_elec_corr = {X_elec_corr:+.6f} eV/fu (gauge_json: {gauge_ref['gauge']['X_energy']:+.6f})")
print(f"dE_P on X   = {X_elec_corr - X_elec_raw:+.6f} eV/fu (2x = {2*(X_elec_corr - X_elec_raw):+.6f} eV)")

F = {}
for c, task in [("Li7", f"Li7/v{li7_fin['src']}"), ("host", f"host/v{host_fin['src']}"), ("beta", "beta/v0"), ("Li2S", "Li2S/v0"), ("LiCl", "LiCl/v0")]:
    for T in (0, 723, 823):
        F[c, T] = fvib(uma[task]["freq_THz"], T, 0.5) / 4.0

X_vib = {T: F["Li7", T] - F["beta", T] - 2 * F["Li2S", T] for T in (0, 723, 823)}
X_tot = {T: X_elec_corr + X_vib[T] for T in (0, 723, 823)}

print("\nExact decomposition of X(T) and shift(T) = 2 * (X_Kam(T) - X_ours(T)):")
print(f"{'T(K)':>5s} | {'X_ours':>9s} {'X_Kam':>9s} {'Kam-ours':>9s} {'shift=2x':>9s} | {'dX_0K(2x)':>10s} {'dX_vib(2x)':>11s} {'%from_vib':>10s}")
shift_0 = 2.0 * (X_KAM[0] - X_tot[0])
for T in (0, 723, 823):
    diff = X_KAM[T] - X_tot[T]
    sh = 2.0 * diff
    kam_dv = X_KAM[T] - X_KAM[0]
    our_dv = X_vib[T] - X_vib[0]
    sh_vib = 2.0 * (kam_dv - our_dv)
    pct = (sh_vib / sh * 100.0) if T > 0 else 0.0
    print(f"{T:5d} | {X_tot[T]:+9.6f} {X_KAM[T]:+9.6f} {diff:+9.6f} {sh:+9.6f} | {shift_0:+10.6f} {sh_vib:+11.6f} {pct:9.2f}%")

print("\nBreakdown of X_ours(0K) and X_ours(823K):")
print(f"  X_elec_raw (static PBE)       = {X_elec_raw:+.6f} eV/fu")
print(f"  + P-corr (-P^2V/2B on Li7)    = {X_elec_corr - X_elec_raw:+.6f} eV/fu  -> X_elec_corr = {X_elec_corr:+.6f}")
print(f"  + X_vib(0K) = dZPE (UMA)      = {X_vib[0]:+.6f} eV/fu  -> X_ours(0K)  = {X_tot[0]:+.6f} (vs Kam 0K {X_KAM[0]:+.6f})")
print(f"  + dX_vib(0->723K) (UMA)       = {X_vib[723]-X_vib[0]:+.6f} eV/fu  (vs Kam {X_KAM[723]-X_KAM[0]:+.6f}, gap = {(X_KAM[723]-X_KAM[0])-(X_vib[723]-X_vib[0]):+.6f})")
print(f"  + dX_vib(0->823K) (UMA)       = {X_vib[823]-X_vib[0]:+.6f} eV/fu  (vs Kam {X_KAM[823]-X_KAM[0]:+.6f}, gap = {(X_KAM[823]-X_KAM[0])-(X_vib[823]-X_vib[0]):+.6f})")
print(f"  Distance to DVIB_TOL=0.10 STOP: {0.10 - abs((X_vib[823]-X_vib[0]) - DVIB_KAM):.6f} eV/fu remaining ({abs((X_vib[823]-X_vib[0]) - DVIB_KAM)/0.10*100:.1f}% of STOP margin consumed)")

print("\n=== 2. MODE-BY-MODE PHONON DIAGNOSTICS (WHERE DOES dvib = -0.1479 COME FROM?) ===")
NAT_FU = {"Li7": 14, "host": 13, "beta": 8, "Li2S": 3, "LiCl": 2}
for c, task in [("Li7", "Li7/v0"), ("Li7_v1", "Li7/v1"), ("Li7_v2", "Li7/v2"),
                ("host", "host/v0"), ("host_v1", "host/v1"), ("host_v2", "host/v2"),
                ("beta", "beta/v0"), ("Li2S", "Li2S/v0"), ("LiCl", "LiCl/v0")]:
    base = c.split("_")[0]
    fq = uma[task]["freq_THz"]
    all_f = np.concatenate([np.asarray(b) for b in fq])
    f0 = fvib(fq, 0, 0.5) / 4.0
    f723 = fvib(fq, 723, 0.5) / 4.0
    f823 = fvib(fq, 823, 0.5) / 4.0
    f823_fl1 = fvib(fq, 823, 1.0) / 4.0
    df823 = f823 - f0
    n_lt1 = int((all_f < 1.0).sum())
    n_lt2 = int((all_f < 2.0).sum())
    # Geometric mean frequency over positive modes (THz)
    pos_f = np.maximum(all_f, 0.5)
    w_geom = float(np.exp(np.mean(np.log(pos_f))))
    print(f"  {task:8s} (nq={len(fq):2d}, nat/fu={NAT_FU[base]:2d}): min={all_f.min():6.3f} (G={min(fq[0]):6.3f}), <1THz:{n_lt1:3d}, <2THz:{n_lt2:3d}, w_geom={w_geom:6.3f} THz | ZPE={f0:+.4f}, dF(0->823)={df823:+.4f} eV/fu ({df823/NAT_FU[base]:+.4f}/atom), fl1-fl0.5={(f823_fl1-f823)*4:+.5f} eV/cell")

# Check thermal vib difference across Li7/v0,v1,v2 and host/v0,v1,v2!
print("\n=== 3. VIBRATIONAL FREE ENERGY VARIATION ACROSS MINIMA (v0, v1, v2) ===")
for base in ("Li7", "host"):
    vals = []
    for i in range(3):
        t = f"{base}/v{i}"
        e_uma = uma[t]["E"]
        f0 = fvib(uma[t]["freq_THz"], 0, 0.5)
        f723 = fvib(uma[t]["freq_THz"], 723, 0.5)
        f823 = fvib(uma[t]["freq_THz"], 823, 0.5)
        e_sp = dft[f"{base}/s{i}"]["E"]
        e_rx = None
        for j in range(2):
            if dft[f"{base}/x{j}"]["src"] == i:
                e_rx = dft[f"{base}/x{j}"]["E"]
        vals.append((i, e_uma, e_sp, e_rx, f0, f723, f823))
    print(f"\n{base} (all energies in eV per 4-f.u. cell, relative to v0):")
    v0 = vals[0]
    for i, eu, esp, erx, f0, f723, f823 in vals:
        rx_str = f"{erx - v0[3]:+.4f}" if (erx is not None and v0[3] is not None) else "   N/A"
        print(f"  v{i}: dE_UMA={eu-v0[1]:+.4f}, dE_DFT_sp={esp-v0[2]:+.4f}, dE_DFT_rx={rx_str} | dF_vib(0)={f0-v0[4]:+.4f}, dF_vib(723)={f723-v0[5]:+.4f}, dF_vib(823)={f823-v0[6]:+.4f}")
    # Check dvib_0_823 if Li7 used v1 or v2
    if base == "Li7":
        print("  Effect on reaction dvib(0->823) if Li7/v1 or v2 used:")
        for i in range(3):
            dv_i = (fvib(uma[f"Li7/v{i}"]["freq_THz"], 823, 0.5) - fvib(uma[f"Li7/v{i}"]["freq_THz"], 0, 0.5)) / 4.0 \
                   - (F["beta", 823] - F["beta", 0]) - 2 * (F["Li2S", 823] - F["Li2S", 0])
            print(f"    Li7/v{i}: dvib(0->823) = {dv_i:+.6f} eV/fu (gap from -0.062: {dv_i - DVIB_KAM:+.6f})")

# Check floor=1.0 THz sensitivity on dvib and shift!
print("\n=== 4. FLOOR 0.5 vs 1.0 THz SENSITIVITY ON GAUGE ===")
for fl in (0.5, 1.0):
    f_li7_0, f_li7_8 = fvib(uma["Li7/v0"]["freq_THz"], 0, fl)/4, fvib(uma["Li7/v0"]["freq_THz"], 823, fl)/4
    f_be_0, f_be_8 = fvib(uma["beta/v0"]["freq_THz"], 0, fl)/4, fvib(uma["beta/v0"]["freq_THz"], 823, fl)/4
    f_l2_0, f_l2_8 = fvib(uma["Li2S/v0"]["freq_THz"], 0, fl)/4, fvib(uma["Li2S/v0"]["freq_THz"], 823, fl)/4
    f_ho_8 = fvib(uma["host/v0"]["freq_THz"], 823, fl)/4
    xv0 = f_li7_0 - f_be_0 - 2*f_l2_0
    xv8 = f_li7_8 - f_be_8 - 2*f_l2_8
    print(f"  floor={fl:.1f} THz: X_vib(0)={xv0:+.6f}, X_vib(823)={xv8:+.6f}, dvib={xv8-xv0:+.6f}, host F_vib(823)={f_ho_8:+.6f}")

# Check host q-points with modes < 1.0 THz
print("\n=== 5. HOST/v0 AND Li7/v0 LOWEST MODES PER q-POINT ===")
for t in ("host/v0", "host/v1", "host/v2", "Li7/v0", "beta/v0"):
    fq = uma[t]["freq_THz"]
    mins = [round(min(b), 3) for b in fq]
    lt1 = [int(sum(x < 1.0 for x in b)) for b in fq]
    print(f"  {t:8s}: min_THz_per_q={mins}, count<1THz={lt1}")
