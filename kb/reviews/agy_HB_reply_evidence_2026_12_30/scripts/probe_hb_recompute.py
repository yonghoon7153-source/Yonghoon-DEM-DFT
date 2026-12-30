#!/usr/bin/env python3
"""Independent from-scratch audit & recomputation of HB gauge stage (no imports from metal_site.py or reread.py)."""
import gzip
import json
import math
import os
import re
from collections import Counter
import numpy as np

REPO = os.environ.get("REPO_ROOT", ".")
BASE = os.environ.get("BASE_DIR", "")
INP = os.path.join(REPO, "db/inputs/cascade_metal_site_2026_12_29")
RAW = os.path.join(REPO, "db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901")
GAUGE_JSON = os.path.join(REPO, "db/properties/cascade_metal_site_gauge_reading_2026_12_30.json")
PREREG_JSON = os.path.join(REPO, "db/properties/cascade_metal_site_dft_prereg_2026_12_29.json")
RECONCILE_MD = os.path.join(REPO, "kb/reviews/claude_HA_reconcile_cascade_metal_site_card_2026_12_29.md")
DECISIONS_JSON = os.path.join(BASE, "hb_decisions.json") if BASE and os.path.exists(os.path.join(BASE, "hb_decisions.json")) else os.path.join(REPO, "db/governance/decisions.json")

# CODATA 2018 exact / standard constants
H_SI = 6.62607015e-34       # J s
KB_SI = 1.380649e-23        # J / K
QE_SI = 1.602176634e-19     # C
RY_EV = 13.605693122994     # eV / Ry
BOHR_A = 0.529177210903     # A / Bohr
KB_EV = KB_SI / QE_SI       # 8.617333262145179e-5 eV/K
H_EVTHZ = H_SI * 1e12 / QE_SI  # 4.135667696923859e-3 eV/THz
EV_A3_TO_GPA = QE_SI * 1e21    # 160.2176634 GPa / (eV/A^3)

def read_gz(p):
    with gzip.open(p, "rt", encoding="utf-8", errors="replace") as f:
        return f.read()

print("=" * 80)
print("1. RULES_TEXT VERBATIM CHECK (hb_decisions.json vs HA reconcile §4)")
print("=" * 80)
_dobj = json.load(open(DECISIONS_JSON, encoding="utf-8"))
decs = _dobj if isinstance(_dobj, list) else _dobj.get("decisions", _dobj.get("items", []))
amend = next(d for d in decs if d["id"] == "D-2026-12-29-cascade-metal-site-dft-amend1")
md_text = open(RECONCILE_MD, encoding="utf-8").read()
m_sec4 = re.search(r"## 4\. 다시 쓴 개정 1 \(전문 · 사용자 확인 12-29\)\n\n(.*?)\n\n## 5\. 다음 차례", md_text, re.S)
assert m_sec4, "Could not locate §4 in reconcile md"
sec4_text = m_sec4.group(1)
rt = amend["rules_text"]
print(f"Exact verbatim match? {sec4_text == rt}")
if sec4_text != rt:
    print(f"len(sec4)={len(sec4_text)}, len(rules_text)={len(rt)}")
    import difflib
    for ln in difflib.unified_diff(sec4_text.splitlines(), rt.splitlines(), fromfile="reconcile_sec4", tofile="rules_text"):
        print(ln)

# Also check machine block in decisions vs prereg
prereg = json.load(open(PREREG_JSON, encoding="utf-8"))
print(f"amend1.machine == prereg['2_규칙']['원장의_수']? {amend['machine'] == prereg['2_규칙']['원장의_수']}")
# Check W = 0.2681 vs sqrt(0.12^2 + 3*0.10^2 + 2*0.05^2 + 0.15^2)
W_exact = math.sqrt(0.12**2 + 3*0.10**2 + 2*0.05**2 + 0.15**2)
print(f"W_exact = {W_exact:.10f}, amend1.machine['W'] = {amend['machine']['W']}, diff = {W_exact - amend['machine']['W']:+.6e}")

print("\n" + "=" * 80)
print("2. RAW QE PARSING (ALL 22 DFT FOLDERS) & CROSS-CHECK AGAINST dft.jsonl.gz")
print("=" * 80)
run_meta = json.load(open(os.path.join(RAW, "run.json"), encoding="utf-8"))
dft_jsonl = {r["job"]: r for r in map(json.loads, filter(None, read_gz(os.path.join(RAW, "dft.jsonl.gz")).splitlines()))}
uma_jsonl = {r["task"]: r for r in map(json.loads, filter(None, read_gz(os.path.join(RAW, "uma.jsonl.gz")).splitlines()))}
cost_jsonl = [json.loads(ln) for ln in filter(None, read_gz(os.path.join(RAW, "cost.jsonl.gz")).splitlines())]

dft_root = os.path.join(RAW, "dft")
dirs = sorted(os.listdir(dft_root))
print(f"Found {len(dirs)} DFT directories; dft.jsonl.gz has {len(dft_jsonl)} records.")
assert len(dirs) == len(dft_jsonl)

parsed_dft = {}
hdr = f"{'Job':<10} {'Calc':<5} {'Nat':>3} {'nK':>3} {'k-grid':<13} {'V(A^3)':>8} {'E(eV)':>14} {'P(GPa)':>8} {'FmaxN':>7} {'FmaxC':>7} {'-TS(Ry)':>10} {'nSCF':>4} {'Wall(s)':>7} {'OK'}"
print(hdr)
print("-" * len(hdr))

pp_run_md5 = {el: info["md5"] for el, info in run_meta["pp"].items()}
pp_run_file = {el: info["file"] for el, info in run_meta["pp"].items()}

for dname in dirs:
    dpath = os.path.join(dft_root, dname)
    files = sorted(os.listdir(dpath))
    job = dname.replace("__", "/")
    assert files == ["x.in.gz", "x.out.gz"], f"Unexpected files in {dname}: {files}"
    xin = read_gz(os.path.join(dpath, "x.in.gz"))
    xout = read_gz(os.path.join(dpath, "x.out.gz"))

    calc = re.search(r"calculation\s*=\s*'(\w+)'", xin).group(1)
    nat_in = int(re.search(r"nat\s*=\s*(\d+)", xin).group(1))
    ecutwfc_in = float(re.search(r"ecutwfc\s*=\s*([\d.]+)", xin).group(1))
    ecutrho_in = float(re.search(r"ecutrho\s*=\s*([\d.]+)", xin).group(1))
    degauss_in = float(re.search(r"degauss\s*=\s*([\d.]+)", xin).group(1))
    nspin_in = int(re.search(r"nspin\s*=\s*(\d+)", xin).group(1))
    nosym_in = ".true." in re.search(r"nosym\s*=\s*(\S+)", xin).group(1)
    k_line = xin.split("K_POINTS automatic\n")[1].splitlines()[0].strip()

    lines_in = xin.splitlines()
    ic = lines_in.index("CELL_PARAMETERS angstrom")
    cell = np.array([[float(x) for x in lines_in[ic + 1 + r].split()] for r in range(3)])
    V = abs(float(np.linalg.det(cell)))

    ip = lines_in.index("ATOMIC_POSITIONS angstrom")
    pos_in_rows = [lines_in[ip + 1 + r].split() for r in range(nat_in)]
    sym_in = [r[0] for r in pos_in_rows]
    pos_in = np.array([[float(x) for x in r[1:4]] for r in pos_in_rows])

    # Parse x.out
    ver = re.search(r"Program PWSCF v\.(\S+) starts", xout).group(1)
    gpu_ok = "GPU acceleration is ACTIVE" in xout
    job_done = "JOB DONE." in xout
    noconv = "convergence NOT achieved" in xout
    ecutwfc_out = float(re.search(r"kinetic-energy cutoff\s*=\s*([\d.]+)", xout).group(1))
    ecutrho_out = float(re.search(r"charge density cutoff\s*=\s*([\d.]+)", xout).group(1))
    nat_out = int(re.search(r"number of atoms/cell\s*=\s*(\d+)", xout).group(1))
    nk_out = int(re.search(r"number of k points=\s*(\d+)", xout).group(1))
    md5s_out = re.findall(r"PseudoPot\.\s*#\s*\d+\s+for\s+(\S+)\s+read from file:\s*\n\s*(\S+)\s*\n\s*MD5 check sum:\s*([0-9a-f]{32})", xout)
    for el, path_upf, md5_upf in md5s_out:
        assert md5_upf == pp_run_md5[el], f"MD5 mismatch for {job} {el}"
        assert os.path.basename(path_upf) == pp_run_file[el], f"UPF name mismatch for {job} {el}"

    energies_Ry = [float(x) for x in re.findall(r"^!\s+total energy\s+=\s+([-\d.]+)\s+Ry", xout, re.M)]
    pressures_kbar = [float(x) for x in re.findall(r"total\s+stress\s+\(Ry/bohr\*\*3\)\s+\(kbar\)\s+P=\s*([-\d.]+)", xout)]
    ts_Ry = [float(x) for x in re.findall(r"smearing contrib\. \(-TS\)\s*=\s*([-\d.]+)\s*Ry", xout)]

    # Extract final forces (after last '!')
    last_bang = xout.rfind("\n!")
    k_frc = xout.rfind("Forces acting on atoms (cartesian axes, Ry/au):")
    assert k_frc > last_bang, f"No final forces in {job}"
    f_rows = []
    for ln in xout[k_frc:].splitlines()[1:]:
        mf = re.match(r"^\s*atom\s+\d+\s+type\s+\d+\s+force =\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)", ln)
        if mf:
            f_rows.append([float(mf.group(j)) for j in (1, 2, 3)])
            if len(f_rows) == nat_in:
                break
    assert len(f_rows) == nat_in
    f_arr = np.array(f_rows) * (RY_EV / BOHR_A)
    fmax_norm = float(np.linalg.norm(f_arr, axis=1).max())
    fmax_comp = float(np.abs(f_arr).max())

    # Final positions if relax
    bfgs_ok = True
    pos_final = pos_in
    if calc == "relax":
        bfgs_ok = ("bfgs converged" in xout) and ("Begin final coordinates" in xout) and ("End final coordinates" in xout)
        m_fin = re.search(r"Begin final coordinates.*?ATOMIC_POSITIONS \(angstrom\)\s*\n(.*?)End final coordinates", xout, re.S)
        assert m_fin, f"No final coordinates block in {job}"
        fin_rows = [ln.split() for ln in m_fin.group(1).strip().splitlines()]
        assert len(fin_rows) == nat_in
        pos_final = np.array([[float(x) for x in r[1:4]] for r in fin_rows])
        # Verify final energy line matches last ! total energy
        m_fe = re.search(r"Final energy\s*=\s*([-\d.]+)\s*Ry", xout)
        assert abs(float(m_fe.group(1)) - energies_Ry[-1]) < 1e-5

    # Wall time
    m_w = re.search(r"PWSCF\s+:(.*?)CPU(.*?)WALL", xout)
    wall_str = m_w.group(2).strip()
    wall_s = 0.0
    for val, unit in re.findall(r"([\d.]+)\s*([hms])", wall_str):
        wall_s += float(val) * {"h": 3600.0, "m": 60.0, "s": 1.0}[unit]

    E_eV = energies_Ry[-1] * RY_EV
    P_GPa = pressures_kbar[-1] / 10.0

    # Cross-check against dft.jsonl.gz
    rec = dft_jsonl[job]
    assert abs(E_eV - rec["E"]) < 1e-10, f"E diff {job}"
    assert abs(P_GPa - rec["P"]) < 1e-10, f"P diff {job}"
    assert abs(V - rec["V"]) < 1e-5, f"V diff {job}"
    assert abs(fmax_norm - rec["fmax"]) < 1e-10, f"fmax diff {job}"
    assert abs(abs(ts_Ry[-1]) - rec["ts"]) < 1e-12, f"ts diff {job}"
    assert len(energies_Ry) == rec["n_scf"], f"n_scf diff {job}"
    assert abs(wall_s - rec["wall_s"]) < 0.05, f"wall_s diff {job}: {wall_s} vs {rec['wall_s']}"
    assert np.abs(pos_final - np.array(rec["pos"])).max() < 1e-5, f"pos diff {job}"

    ok = (ver == "7.4.1" and gpu_ok and job_done and not noconv and bfgs_ok
          and ecutwfc_in == ecutwfc_out == 52.0 and ecutrho_in == ecutrho_out == 520.0
          and degauss_in == 0.01 and nspin_in == 1 and nosym_in and nat_in == nat_out and abs(ts_Ry[-1]) < 1e-5)

    print(f"{job:<10} {calc:<5} {nat_in:>3} {nk_out:>3} {k_line:<13} {V:>8.2f} {E_eV:>14.6f} {P_GPa:>+8.4f} {fmax_norm:>7.4f} {fmax_comp:>7.4f} {ts_Ry[-1]:>+10.2e} {len(energies_Ry):>4} {wall_s:>7.1f} {'OK' if ok else 'FAIL'}")
    parsed_dft[job] = dict(calc=calc, nat=nat_in, nk=nk_out, k_line=k_line, V=V, cell=cell,
                           E_Ry=energies_Ry[-1], E=E_eV, P=P_GPa, fmax_norm=fmax_norm, fmax_comp=fmax_comp,
                           ts=ts_Ry[-1], n_scf=len(energies_Ry), wall_s=wall_s, sym=sym_in, pos_in=pos_in, pos=pos_final,
                           src=rec["src"])

print("All 22 pw.x outputs verified against dft.jsonl.gz (100% match to <1e-10 eV).")
print(f"Max relax force (vector norm, metal_site.py): {max(r['fmax_norm'] for j, r in parsed_dft.items() if '/x' in j):.6f} eV/A")
print(f"Max relax force (max component, reread.py):   {max(r['fmax_comp'] for j, r in parsed_dft.items() if '/x' in j):.6f} eV/A")

print("\n" + "=" * 80)
print("3. PHONON / VIBRATIONAL FREE ENERGY FROM SCRATCH (STORED IN uma.jsonl.gz)")
print("=" * 80)
vib_tasks = sorted(k for k in uma_jsonl if "/v" in k)
print(f"Phonon tasks in uma.jsonl.gz ({len(vib_tasks)}): {vib_tasks}")
print("(NOTE: All phonons are computed by UMA uma-s-1p1/omat finite displacements, NOT DFT!)")

def calc_fvib(freq_lists, T, floor=0.5, replace_gamma=True):
    """Independent harmonic Bose-Einstein F_vib (eV/cell)."""
    def mode_F(nu_arr):
        nu = np.asarray(nu_arr, float)
        if floor is not None:
            nu = np.maximum(nu, floor)
        # If no floor, only valid for strictly positive frequencies
        if np.any(nu <= 0):
            return np.nan
        hw = nu * H_EVTHZ
        if T == 0:
            return 0.5 * hw
        # Use exact stable form: 0.5*hw + kT * ln(1 - exp(-hw/(kT)))
        return 0.5 * hw + KB_EV * T * np.log(-np.expm1(-hw / (KB_EV * T)))
    f_q = [mode_F(q) for q in freq_lists]
    tot = sum(float(np.sum(x)) for x in f_q)
    if replace_gamma:
        # Replace 3 dropped acoustic modes at Gamma with mean of lowest 3 modes at non-Gamma q-points
        add_g = float(np.mean([float(np.sum(x[:3])) for x in f_q[1:]]))
        tot += add_g
    return tot / len(freq_lists)

print(f"\n{'Task':<10} {'nQ':>3} {'Reps':<10} {'Nat':>3} {'P_UMA':>8} {'fmax':>7} {'Push':>4} {'min(G)':>7} {'min(all)':>8} {'<0.5':>4} {'<1.0':>4} {'F0/fu':>8} {'F723/fu':>9} {'F823/fu':>9} {'dF(0->823)':>11} {'lift1.0':>8} {'G_rep_823':>10}")
vib_summary = {}
for t in vib_tasks:
    r = uma_jsonl[t]
    c = t.split("/")[0]
    fq = r["freq_THz"]
    all_f = np.concatenate([np.asarray(x, float) for x in fq])
    n_lt05 = int(np.sum(all_f < 0.5))
    n_lt10 = int(np.sum(all_f < 1.0))
    n_neg = int(np.sum(all_f < 0.0))
    fu_uma = 4  # All UMA cells (Li7, host, beta, Li2S conv, LiCl conv) have 4 formula units!
    f0 = calc_fvib(fq, 0, 0.5) / fu_uma
    f723 = calc_fvib(fq, 723, 0.5) / fu_uma
    f823 = calc_fvib(fq, 823, 0.5) / fu_uma
    f823_1 = calc_fvib(fq, 823, 1.0) / fu_uma
    f823_nf = calc_fvib(fq, 823, None) / fu_uma
    f823_norep = calc_fvib(fq, 823, 0.5, replace_gamma=False) / fu_uma
    lift_cell = (f823_1 - f823) * fu_uma
    grep_fu = f823 - f823_norep
    print(f"{t:<10} {len(fq):>3} {str(r['reps']):<10} {r['n']:>3} {r['P']:>+8.3f} {r['fmax']:>7.4f} {len(r['push']):>4} {min(fq[0]):>7.3f} {all_f.min():>8.3f} {n_lt05:>4} {n_lt10:>4} {f0:>+8.4f} {f723:>+9.4f} {f823:>+9.4f} {f823-f0:>+11.4f} {lift_cell:>+8.4f} {grep_fu:>+10.5f}")
    if n_lt10 > 0:
        low_modes = [(qi, [round(x, 4) for x in q if x < 1.0]) for qi, q in enumerate(fq) if any(x < 1.0 for x in q)]
        print(f"    -> modes < 1.0 THz in {t}: {low_modes}")
    if r["push"]:
        print(f"    -> imaginary-mode pushes in {t}: {r['push']}")
    vib_summary[t] = dict(f0=f0, f723=f723, f823=f823, f823_1=f823_1, f823_nf=f823_nf, f823_norep=f823_norep,
                          f0_norep=calc_fvib(fq, 0, 0.5, False)/fu_uma,
                          f0_nf=calc_fvib(fq, 0, None)/fu_uma,
                          f723_nf=calc_fvib(fq, 723, None)/fu_uma,
                          P_uma=r["P"], E_uma=r["E"], fq=fq, n=r["n"])

print("\n" + "=" * 80)
print("4. LiCl 7-VOLUME BIRCH-MURNAGHAN EOS FIT")
print("=" * 80)
licl_V = np.array([parsed_dft[f"LiCl/p{i}"]["V"] for i in range(7)])
licl_E = np.array([parsed_dft[f"LiCl/p{i}"]["E"] for i in range(7)])
licl_P = np.array([parsed_dft[f"LiCl/p{i}"]["P"] for i in range(7)])
for i in range(7):
    print(f"  LiCl/p{i}: a_conv={(4*licl_V[i])**(1/3):.6f} A, V_prim={licl_V[i]:.6f} A^3, E={licl_E[i]:.8f} eV, P={licl_P[i]:+.4f} GPa")

# Polynomial fit in x = V^(-2/3) (exact 3rd-order Birch-Murnaghan parameterization!)
x = licl_V ** (-2.0 / 3.0)
coef = np.polyfit(x, licl_E, 3)
d1 = np.polyder(coef)
d2p = np.polyder(d1)
roots = [z.real for z in np.roots(d1) if abs(z.imag) < 1e-12 and np.polyval(d2p, z.real) > 0]
x0 = roots[0]
V0_licl = x0 ** (-1.5)
E0_licl = float(np.polyval(coef, x0))
a0_licl = (4 * V0_licl) ** (1.0 / 3.0)
d2E_dV2 = float(np.polyval(d2p, x0)) * (2.0 / 3.0 * V0_licl ** (-5.0 / 3.0)) ** 2
B0_licl_exact = V0_licl * d2E_dV2 * EV_A3_TO_GPA
B0_licl_code = V0_licl * d2E_dV2 * 160.21766
# Also compute B0' from 3rd derivative
# E(f) = E0 + (9/2) V0 B0 f^2 [1 + (B0'-4) f], where f = 0.5*((V0/V)^(2/3) - 1) = 0.5*(x/x0 - 1)
# Expand around x0: E(x) = E0 + (9/8) V0 B0 (x/x0 - 1)^2 + (9/16) V0 B0 (B0'-4) (x/x0 - 1)^3
# So c3 = (9/16) V0 B0 (B0'-4) / x0^3  and  d2/2 = (9/8) V0 B0 / x0^2
# Thus B0' - 4 = 2 * x0 * (6 * coef[0]) / (3 * np.polyval(d2p, x0)) = 4 * x0 * coef[0] / np.polyval(d2p, x0)
Bp_licl = 4.0 + 4.0 * x0 * coef[0] / float(np.polyval(d2p, x0))
res_licl = float(np.abs(np.polyval(coef, x) - licl_E).max())
print(f"BM3 fit: V0={V0_licl:.8f} A^3, a0={a0_licl:.8f} A, E0={E0_licl:.8f} eV, B0={B0_licl_exact:.6f} GPa (code 160.21766: {B0_licl_code:.6f}), B0'={Bp_licl:.4f}, max_res={res_licl:.2e} eV")

# Also check nonlinear scipy curve_fit for BM3
from scipy.optimize import curve_fit
def bm3_func(V, E0, V0, B0, Bp):
    eta = (V0 / V) ** (2.0 / 3.0)
    return E0 + (9.0 * V0 * (B0 / EV_A3_TO_GPA) / 16.0) * ((eta - 1.0)**3 * Bp + (eta - 1.0)**2 * (6.0 - 4.0 * eta))
popt, _ = curve_fit(bm3_func, licl_V, licl_E, p0=[E0_licl, V0_licl, B0_licl_exact, 4.0])
print(f"BM3 nonlinear check: E0={popt[0]:.8f}, V0={popt[1]:.8f}, B0={popt[2]:.6f} GPa, B0'={popt[3]:.4f}, max_res={np.abs(bm3_func(licl_V, *popt) - licl_E).max():.2e}")

print("\n" + "=" * 80)
print("5. FULL GAUGE RECOMPUTATION (REACTION X, SHIFT, EPS, E, W, K-MESH, PRESSURE)")
print("=" * 80)
# Pick winners of x0/x1 for Li7, host, beta
winners = {}
for c in ("Li7", "host", "beta"):
    cands = [parsed_dft[f"{c}/x{i}"] for i in range(2) if f"{c}/x{i}" in parsed_dft]
    for i, r in enumerate(cands):
        print(f"  {c}/x{i} (src={r['src']}): E={r['E']:.6f} eV/cell ({r['E']/4:.6f}/fu), P={r['P']:+.4f} GPa, fmax={r['fmax_norm']:.5f} eV/A")
    w = min(cands, key=lambda r: r["E"])
    winners[c] = w
    print(f"  -> WINNER {c}: src={w['src']}, E={w['E']:.6f} eV/cell, P={w['P']:+.4f} GPa")

# Check s0, s1, s2 single points too
print("\nSingle-point DFT vs UMA energies:")
for c in ("Li7", "host"):
    print(f"  [{c}]")
    for i in range(3):
        u = uma_jsonl[f"{c}/v{i}"]
        s = parsed_dft[f"{c}/s{i}"]
        print(f"    v{i} (from {u['src']}): E_UMA={u['E']:.6f} (d={u['E']-uma_jsonl[f'{c}/v0']['E']:+.6f}), E_DFT_sp={s['E']:.6f} (d={s['E']-parsed_dft[f'{c}/s0']['E']:+.6f}), P_UMA={u['P']:+.3f}, P_DFT={s['P']:+.3f}")

def p_corr(r, B_list):
    """Exact P^2 V / (2 B) in eV/cell."""
    return sum(r["P"]**2 * r["V"] / (2.0 * b) / 160.21766 for b in B_list) / len(B_list)

B_PAIR = (21.7, 32.5)
for c in ("Li7", "host", "beta"):
    r = winners[c]
    c21 = p_corr(r, (21.7,))
    c32 = p_corr(r, (32.5,))
    cavg = p_corr(r, B_PAIR)
    print(f"  Pressure corr {c} (P={r['P']:+.4f} GPa, V={r['V']:.2f} A^3): B=21.7 -> -{c21:.6f} eV/cell (-{c21/4:.6f}/fu); B=32.5 -> -{c32:.6f} (-{c32/4:.6f}/fu); avg -> -{cavg:.6f} (-{cavg/4:.6f}/fu)")

li2s_r = parsed_dft["Li2S/p0"]
c_li2s = p_corr(li2s_r, (40.0,))  # B0(Li2S) ~ 40-46 GPa
print(f"  Li2S/p0 pressure: P={li2s_r['P']:+.4f} GPa, V={li2s_r['V']:.4f} A^3 (NOT pressure-corrected in code; at B=40 GPa corr would be -{c_li2s:.6f} eV/fu)")

# Electronic energies per fu
e_raw = {
    "Li7": winners["Li7"]["E"] / 4.0,
    "host": winners["host"]["E"] / 4.0,
    "beta": winners["beta"]["E"] / 4.0,
    "Li2S": parsed_dft["Li2S/p0"]["E"],
    "LiCl": E0_licl,
}
e_pcorr = {
    "Li7": (winners["Li7"]["E"] - p_corr(winners["Li7"], B_PAIR)) / 4.0,
    "host": (winners["host"]["E"] - p_corr(winners["host"], B_PAIR)) / 4.0,
    "beta": (winners["beta"]["E"] - p_corr(winners["beta"], B_PAIR)) / 4.0,
    "Li2S": parsed_dft["Li2S/p0"]["E"],
    "LiCl": E0_licl,
}

X_e_raw = e_raw["Li7"] - e_raw["beta"] - 2.0 * e_raw["Li2S"]
X_e = e_pcorr["Li7"] - e_pcorr["beta"] - 2.0 * e_pcorr["Li2S"]

# Winner vib tasks
v_win = {
    "Li7": f"Li7/v{winners['Li7']['src']}",
    "host": f"host/v{winners['host']['src']}",
    "beta": "beta/v0",
    "Li2S": "Li2S/v0",
    "LiCl": "LiCl/v0",
}
print(f"\nWinner vib tasks: {v_win}")

X_KAM = {0: 0.199, 723: 0.1465, 823: 0.1370}
C7_KAM = {723: -0.2723, 823: -0.3411}
HIGHT = {723: -0.0659, 823: -0.0954}
G_KAM = {T: -X_KAM[T] - C7_KAM[T] + HIGHT[T] for T in (723, 823)}
COUNT_HOST = (-0.34, -0.06)

Xv = {}
X_tot = {}
for T in (0, 723, 823):
    f = {c: calc_fvib(uma_jsonl[v_win[c]]["freq_THz"], T, 0.5) / 4.0 for c in e_raw}
    Xv[T] = f["Li7"] - f["beta"] - 2.0 * f["Li2S"]
    X_tot[T] = X_e + Xv[T]

shift = {T: 2.0 * (X_KAM[T] - X_tot[T]) for T in (723, 823)}
dvib = Xv[823] - Xv[0]

print(f"\nX_energy_raw = {X_e_raw:+.6f} eV/fu")
print(f"X_energy     = {X_e:+.6f} eV/fu  (pressure correction changed X_energy by {X_e - X_e_raw:+.6f} eV/fu)")
for T in (0, 723, 823):
    print(f"T={T:3d} K: X_vib={Xv[T]:+.6f}, X={X_tot[T]:+.6f}, X_Kam={X_KAM[T]:+.4f}" + (f", shift=2*(Kam-X)={shift[T]:+.6f}" if T else ""))
print(f"dvib (0->823 K) = {dvib:+.6f} eV/fu (Kam = -0.062000, diff = {dvib - (-0.062):+.6f} eV/fu, tol = +-0.100)")

# Shift without pressure correction and by B=21.7 / 32.5
for label, Blist in [("raw (no P corr)", None), ("B=21.7 GPa", (21.7,)), ("B=32.5 GPa", (32.5,))]:
    if Blist is None:
        xe = X_e_raw
    else:
        xe = (winners["Li7"]["E"] - p_corr(winners["Li7"], Blist))/4 - (winners["beta"]["E"] - p_corr(winners["beta"], Blist))/4 - 2*e_raw["Li2S"]
    s723 = 2*(X_KAM[723] - (xe + Xv[723]))
    s823 = 2*(X_KAM[823] - (xe + Xv[823]))
    print(f"  Shift [{label:<15}]: 723 K = {s723:+.6f}, 823 K = {s823:+.6f}")

# Decompose dvib by species!
print("\n--- SPECIES DECOMPOSITION OF X_vib AND dvib(0 -> 823 K) ---")
for c, coeff, nat_fu in [("Li7", +1, 14), ("beta", -1, 8), ("Li2S", -2, 3)]:
    v0 = calc_fvib(uma_jsonl[v_win[c]]["freq_THz"], 0, 0.5) / 4.0
    v723 = calc_fvib(uma_jsonl[v_win[c]]["freq_THz"], 723, 0.5) / 4.0
    v823 = calc_fvib(uma_jsonl[v_win[c]]["freq_THz"], 823, 0.5) / 4.0
    dv_c = v823 - v0
    v0_nr = calc_fvib(uma_jsonl[v_win[c]]["freq_THz"], 0, 0.5, False) / 4.0
    v823_nr = calc_fvib(uma_jsonl[v_win[c]]["freq_THz"], 823, 0.5, False) / 4.0
    print(f"  {c:<5} (coeff {coeff:+d}, {nat_fu:2d} at/fu): F0={v0:+.6f} ({v0/nat_fu:+.5f}/at), F823={v823:+.6f} ({v823/nat_fu:+.5f}/at), dF(0->823)={dv_c:+.6f} ({dv_c/nat_fu:+.5f}/at) | contrib={coeff*dv_c:+.6f} | Gamma-repl in dF: {coeff*((v823-v0)-(v823_nr-v0_nr)):+.6f}")

# Effective mean log frequency (geometric mean omega) per species!
print("\n--- EFFECTIVE GEOMETRIC MEAN PHONON FREQUENCY (THz) PER SPECIES ---")
for c in ("Li7", "host", "beta", "Li2S", "LiCl"):
    fq = uma_jsonl[v_win[c]]["freq_THz"]
    # Build effective full mode array matching fvib (with Gamma acoustic replacement)
    arrs = [np.maximum(np.asarray(q, float), 0.5) for q in fq]
    g_rep = np.mean([np.log(q[:3]) for q in arrs[1:]], axis=0)
    log_mean = (sum(np.sum(np.log(q)) for q in arrs) + np.sum(g_rep)) / (len(fq) * 3 * uma_jsonl[v_win[c]]["n"])
    w_geom = math.exp(log_mean)
    all_pos = np.concatenate(arrs)
    print(f"  {c:<5}: w_geom={w_geom:.4f} THz, mean={all_pos.mean():.4f} THz, median={np.median(all_pos):.4f} THz, min={all_pos.min():.4f}, max={all_pos.max():.4f}, P_UMA={uma_jsonl[v_win[c]]['P']:+.3f} GPa")

# Check high-T analytical estimate: dF_vib/fu = sum_i c_i * 3 * N_i * kT * ln(w_geom_i)
# Notice 14 - 8 - 2*3 = 0 atoms! So atom count cancels identically, and in classical limit:
# X_vib(T) = 3 * kT * [14 ln(w_Li7) - 8 ln(w_beta) - 6 ln(w_Li2S)]!
w_g = {}
for c in ("Li7", "beta", "Li2S"):
    fq = uma_jsonl[v_win[c]]["freq_THz"]
    arrs = [np.maximum(np.asarray(q, float), 0.5) for q in fq]
    g_rep = np.mean([np.log(q[:3]) for q in arrs[1:]], axis=0)
    w_g[c] = math.exp((sum(np.sum(np.log(q)) for q in arrs) + np.sum(g_rep)) / (len(fq) * 3 * uma_jsonl[v_win[c]]["n"]))
classical_823 = 3 * KB_EV * 823 * (14*math.log(w_g["Li7"]) - 8*math.log(w_g["beta"]) - 6*math.log(w_g["Li2S"]))
print(f"  Classical high-T limit 3 kT [14 ln(w_Li7) - 8 ln(w_beta) - 6 ln(w_Li2S)] at 823 K = {classical_823:+.6f} eV/fu (exact quantum X_vib(823) = {Xv[823]:+.6f})")
print(f"  Note: 14 ln(w_Li7) - 8 ln(w_beta) - 6 ln(w_Li2S) = {14*math.log(w_g['Li7']) - 8*math.log(w_g['beta']) - 6*math.log(w_g['Li2S']):+.4f}; ratio w_Li7 / (w_beta^(8/14) * w_Li2S^(6/14)) = {w_g['Li7'] / (w_g['beta']**(8/14) * w_g['Li2S']**(6/14)):.4f}")

# Check floor sensitivity on X_vib and eps
for fl_name, fl in [("None (no floor)", None), ("0.5 THz", 0.5), ("1.0 THz", 1.0)]:
    f8 = {c: calc_fvib(uma_jsonl[v_win[c]]["freq_THz"], 823, fl) / 4.0 for c in e_raw}
    f0 = {c: calc_fvib(uma_jsonl[v_win[c]]["freq_THz"], 0, fl) / 4.0 for c in e_raw}
    xv8 = f8["Li7"] - f8["beta"] - 2*f8["Li2S"]
    xv0 = f0["Li7"] - f0["beta"] - 2*f0["Li2S"]
    print(f"  Floor={fl_name:<15}: X_vib(0)={xv0:+.6f}, X_vib(823)={xv8:+.6f}, dvib={xv8-xv0:+.6f}, F_host(823)={f8['host']:+.6f}")

# Host epsilon, E, W
print("\n--- HOST EPSILON, E, W ---")
eps = {}
for T in (723, 823):
    f = {c: calc_fvib(uma_jsonl[v_win[c]]["freq_THz"], T, 0.5) / 4.0 for c in e_raw}
    # Reaction: beta-Li3PS4(+h) + Li2S + LiCl - host(+arr)
    eps_0_elec = e_pcorr["beta"] + e_pcorr["Li2S"] + e_pcorr["LiCl"] - e_pcorr["host"]
    eps_0_vib = f["beta"] + f["Li2S"] + f["LiCl"] - f["host"]
    r_vals = [eps_0_elec + eps_0_vib + HIGHT[T] - (y * T / 823.0) for y in COUNT_HOST]
    u_vals = [v - 0.5 * (X_KAM[T] - X_tot[T]) for v in r_vals]
    eps[T] = dict(raw=sorted(r_vals), lo=min(u_vals), hi=max(u_vals), elec=eps_0_elec, vib=eps_0_vib)
    E_T = max(0.25, max(u_vals) + 0.05)
    print(f"  T={T} K: eps_elec={eps_0_elec:+.6f}, eps_vib={eps_0_vib:+.6f}, h={HIGHT[T]:+.4f}, -0.5*(X_Kam-X)={-0.5*(X_KAM[T]-X_tot[T]):+.6f}")
    print(f"    raw=[{min(r_vals):+.6f}, {max(r_vals):+.6f}], shifted=[{min(u_vals):+.6f}, {max(u_vals):+.6f}], g/2={G_KAM[T]/2:+.6f}, E={E_T:.6f}")
    print(f"    lo <= g/2? {min(u_vals) <= G_KAM[T]/2} | hi <= g/2? {max(u_vals) <= G_KAM[T]/2} (2*hi - g = {2*max(u_vals) - G_KAM[T]:+.6f})")

add_W = 2.0 * max(0.0, -0.15 - eps[823]["lo"])
W_tot = W_exact + add_W
print(f"  add_W = {add_W:.6f}, W = {W_exact:.6f} + {add_W:.6f} = {W_tot:.6f} eV (W_max = 0.47, headroom = {0.47 - W_tot:.6f} eV)")

# Verify gauge identity: 4*eps* - 4*eps_raw == -2*(X_Kam - X) = -shift
for T in (723, 823):
    assert abs((4*eps[T]["lo"] - 4*eps[T]["raw"][0]) - (-shift[T])) < 1e-12
print("  Gauge identity 4*(eps* - eps_raw) = -shift verified to <1e-12 eV.")

# Denser k-mesh check
print("\n--- DENSER K-MESH CHECK (3x3x3 unshifted vs 2x2x2 shifted) ---")
a_kd = (parsed_dft["Li7/kd"]["E"] - winners["Li7"]["E"]) / 4.0
h_kd = (parsed_dft["host/kd"]["E"] - winners["host"]["E"]) / 4.0
k_shift = -2.0 * a_kd
k_eps = a_kd / 2.0 - h_kd
print(f"  Li7 (3x3x3 - 2x2x2):  {a_kd*4:+.6f} eV/cell ({a_kd:+.6f} eV/fu)")
print(f"  host (3x3x3 - 2x2x2): {h_kd*4:+.6f} eV/cell ({h_kd:+.6f} eV/fu)")
print(f"  k_change: shift={k_shift:+.6f} eV, eps={k_eps:+.6f} eV (dense_k threshold = 0.02 eV -> {max(abs(k_shift), abs(k_eps)) > 0.02})")

# ML-vs-DFT atomic displacements
print("\n--- UMA -> DFT ATOMIC DISPLACEMENTS ---")
for c in ("Li7", "host", "beta"):
    w = winners[c]
    u_pos = np.asarray(uma_jsonl[v_win[c]]["pos"], float)
    d_pos = w["pos"]
    cell = w["cell"]
    inv = np.linalg.inv(cell)
    diff = (d_pos - u_pos) @ inv
    diff = (diff - np.round(diff)) @ cell
    diff_c = diff - np.median(diff, axis=0)
    dists = np.linalg.norm(diff_c, axis=1)
    imax = int(np.argmax(dists))
    print(f"  {c:<5} (vs {v_win[c]}): max_disp={dists[imax]:.6f} A (atom {imax} {w['sym'][imax]}), rms={np.sqrt(np.mean(dists**2)):.6f} A, median_drift={np.linalg.norm(np.median(diff, axis=0)):.6f} A")

# Li2S vs old mesh
cells_inp = json.load(open(os.path.join(INP, "cells.json"), encoding="utf-8"))
print(f"\nLi2S_vs_old_mesh: {e_raw['Li2S']:.6f} - {cells_inp['Li2S_old_eV']:.6f} = {e_raw['Li2S'] - cells_inp['Li2S_old_eV']:+.6f} eV/fu")

# GPU hours from cost.jsonl.gz
print("\n--- COST.JSONL.GZ GPU HOURS BREAKDOWN ---")
tot_s = sum(c["s"] for c in cost_jsonl)
uma_s = sum(c["s"] for c in cost_jsonl if c["what"] in uma_jsonl)
dft_s = sum(c["s"] for c in cost_jsonl if c["what"] in dft_jsonl)
other_c = [c for c in cost_jsonl if c["what"] not in uma_jsonl and c["what"] not in dft_jsonl]
print(f"  Records: {len(cost_jsonl)} | Total: {tot_s:.1f} s ({tot_s/3600:.4f} h)")
print(f"  UMA ({sum(1 for c in cost_jsonl if c['what'] in uma_jsonl)} tasks): {uma_s:.1f} s ({uma_s/3600:.4f} h)")
print(f"  DFT ({sum(1 for c in cost_jsonl if c['what'] in dft_jsonl)} jobs):  {dft_s:.1f} s ({dft_s/3600:.4f} h)  [sum of pw.x WALL = {sum(r['wall_s'] for r in parsed_dft.values()):.1f} s ({sum(r['wall_s'] for r in parsed_dft.values())/3600:.4f} h)]")
print(f"  Other cost entries: {other_c}")

# Exact diff against cascade_metal_site_gauge_reading_2026_12_30.json
print("\n" + "=" * 80)
print("6. EXACT FIELD-BY-FIELD COMPARISON VS gauge_reading_2026_12_30.json")
print("=" * 80)
G = json.load(open(GAUGE_JSON, encoding="utf-8"))["gauge"]
checks = [
    ("X_energy_raw", X_e_raw, G["X_energy_raw"]),
    ("X_energy", X_e, G["X_energy"]),
    ("X_vib[0]", Xv[0], G["X_vib"]["0"]),
    ("X_vib[723]", Xv[723], G["X_vib"]["723"]),
    ("X_vib[823]", Xv[823], G["X_vib"]["823"]),
    ("X[0]", X_tot[0], G["X_eV_per_fu"]["0"]),
    ("X[723]", X_tot[723], G["X_eV_per_fu"]["723"]),
    ("X[823]", X_tot[823], G["X_eV_per_fu"]["823"]),
    ("shift[723]", shift[723], G["shift"]["723"]),
    ("shift[823]", shift[823], G["shift"]["823"]),
    ("dvib_0_823", dvib, G["dvib_0_823"]),
    ("eps[723].raw[0]", eps[723]["raw"][0], G["eps_host"]["723"]["raw"][0]),
    ("eps[723].raw[1]", eps[723]["raw"][1], G["eps_host"]["723"]["raw"][1]),
    ("eps[723].lo", eps[723]["lo"], G["eps_host"]["723"]["lo"]),
    ("eps[723].hi", eps[723]["hi"], G["eps_host"]["723"]["hi"]),
    ("eps[823].raw[0]", eps[823]["raw"][0], G["eps_host"]["823"]["raw"][0]),
    ("eps[823].raw[1]", eps[823]["raw"][1], G["eps_host"]["823"]["raw"][1]),
    ("eps[823].lo", eps[823]["lo"], G["eps_host"]["823"]["lo"]),
    ("eps[823].hi", eps[823]["hi"], G["eps_host"]["823"]["hi"]),
    ("add_W", add_W, G["add_W"]),
    ("Li2S_vs_old_mesh", e_raw["Li2S"] - cells_inp["Li2S_old_eV"], G["Li2S_vs_old_mesh"]),
    ("LiCl.a", a0_licl, G["LiCl"]["a"]),
    ("LiCl.B0_GPa(code160.21766)", B0_licl_code, G["LiCl"]["B0_GPa"]),
    ("LiCl.fit_residual_eV", res_licl, G["LiCl"]["fit_residual_eV"]),
    ("P_GPa.Li7", winners["Li7"]["P"], G["P_GPa"]["Li7"]),
    ("P_GPa.host", winners["host"]["P"], G["P_GPa"]["host"]),
    ("P_GPa.beta", winners["beta"]["P"], G["P_GPa"]["beta"]),
    ("k_change.shift", k_shift, G["k_change"]["shift"]),
    ("k_change.eps", k_eps, G["k_change"]["eps"]),
]
max_err = 0.0
for name, mine, tool in checks:
    err = abs(mine - tool)
    max_err = max(max_err, err)
    print(f"  {name:<26}: mine={mine:+.6f}  json={tool:+.6f}  diff={mine-tool:+.2e}")
print(f"Max abs diff across all 29 scalar fields: {max_err:.2e}")
