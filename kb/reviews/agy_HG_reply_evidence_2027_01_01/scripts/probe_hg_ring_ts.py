#!/usr/bin/env python3
"""probe_hg_ring_ts.py — 5-membered ring TS physics & Item 4/5/8 audit (Q5) on ACTUAL SET.json geometries."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
_WORK_DIR = _os.environ.get("WORK_DIR", _OUT_DIR)
import json
import math
import os
import shutil
import sys
import numpy as np

REPO = _REPO_ROOT
sys.path.insert(0, os.path.join(REPO, "tools", "sib"))

import red_orca as R
import red_read as M
import red_list as L
import test_red_read as TR

SET1 = os.path.join(REPO, "db/inputs/sib_reduction_2026_12_30")
SET2 = os.path.join(REPO, "db/inputs/sib_reduction_more_2026_12_31")
doc1 = json.load(open(os.path.join(SET1, "SET.json"), encoding="utf-8"))
doc2 = json.load(open(os.path.join(SET2, "SET.json"), encoding="utf-8"))
sp1 = {s["name"]: s for s in doc1["species"]}
sp2 = {s["name"]: s for s in doc2["species"]}

MASS = {"H": 1.008, "Li": 6.941, "C": 12.011, "O": 15.999, "F": 18.998, "Na": 22.990, "P": 30.974}

def load_xyz(root, sid):
    return R.read_xyz(os.path.join(root, "starts", sid + ".xyz"))

def normalize_mode(vec):
    """Normalize Cartesian displacement vector as ORCA NORMAL MODES does (||v||_2 = 1)."""
    n = math.sqrt(sum(c * c for v in vec for c in v))
    return [[c / n for c in v] for v in vec]

def remove_com_translation(atoms, vec):
    """Project out rigid center-of-mass translation."""
    ms = [MASS[e] for e, _ in atoms]
    Mtot = sum(ms)
    com = [sum(m * v[q] for m, v in zip(ms, vec)) / Mtot for q in range(3)]
    return [[v[q] - com[q] for q in range(3)] for v in vec]

def unit_vec(p, q):
    u = np.array(p) - np.array(q)
    return u / np.linalg.norm(u)

print("=" * 80)
print("PART 1: ACTUAL RING GEOMETRY & ITEM 8 GRAPH/NEW-BOND AUDIT")
print("=" * 80)
for label, root, sdoc in (("SET1", SET1, doc1), ("SET2", SET2, doc2)):
    for s in sdoc["species"]:
        name = s["name"]
        st = [x for x in sdoc["starts"] if x["species"] == name]
        p_st = next((x for x in st if x["mult"] == 1), st[0])
        a = load_xyz(root, p_st["id"])
        at = [e for e, _ in a]; P = [p for _, p in a]
        g = M.graph(at, P)
        mine = {tuple(sorted(v[:2])) for v in s["bonds"].values()}
        outside = sorted((i, j, round(r, 4)) for (i, j), r in g.items() if (i, j) not in mine)
        # Check non-bonded non-metal distances closest to RULE2['new'] = 1.15 * (RAD[i] + RAD[j])
        closest_nb = []
        for i in range(len(at)):
            for j in range(i + 1, len(at)):
                if (i, j) not in g and at[i] in M.RAD and at[j] in M.RAD:
                    d = math.dist(P[i], P[j])
                    thr = M.RULE2["new"] * (M.RAD[at[i]] + M.RAD[at[j]])
                    closest_nb.append((d / thr, f"{at[i]}{i}-{at[j]}{j}", d, thr))
        closest_nb.sort()
        top_nb = closest_nb[0] if closest_nb else None
        if name in ("na_ec", "na_pc", "na_fec", "na_vc", "na_emc", "na_dmc", "na2_pf6", "na3_pf6_2", "g0_fec", "g0r_dfdmc", "g0r_tfdmc"):
            co_len = [r for (i, j, r) in outside if {at[i], at[j]} == {"C", "O"}]
            cc_len = [r for (i, j, r) in outside if at[i] == at[j] == "C"]
            print(f"  [{label}] {name:10s} ({p_st['id']:16s}): total_bonds={len(g):2d} in_table={len(mine):2d} outside={len(outside):2d} "
                  f"C=O={co_len} C-C={cc_len} closest_nonbond={top_nb[1]}({top_nb[2]:.2f}A vs thr {top_nb[3]:.2f}A, ratio={top_nb[0]:.2f})")

# Test Na-F / Na-O close contact in fit() (confirming Item 8 'new' ignores metals)
print("\nItem 8 metal-contact test (Na-F forming 1.85 Å NaF ion pair in na_fec t:f):")
s_fec = sp1["na_fec"]
a_fec_p = load_xyz(SET1, "na_fec__p1")
ref_fec = M.graph([e for e, _ in a_fec_p], [p for _, p in a_fec_p])
a_fec_naf = [(e, list(p)) for e, p in a_fec_p]
# Move F6 (idx 6) to 1.85 Å from Na0 (idx 0), while stretching C5-F6 to 1.85 Å
u_na_f = unit_vec(a_fec_naf[6][1], a_fec_naf[0][1])
a_fec_naf[0] = ("Na", (np.array(a_fec_naf[6][1]) - 1.85 * u_na_f).tolist())
v_f = [[0.0]*3 for _ in a_fec_naf]
u_cf = unit_vec(a_fec_naf[5][1], a_fec_naf[6][1])
v_f[5] = (0.3 * u_cf).tolist(); v_f[6] = (-0.7 * u_cf).tolist()
spin_fec = [1.0 if i == 2 else 0.0 for i in range(len(a_fec_naf))]
bad_naf, note_naf = M.fit(s_fec, "t:f", a_fec_naf, spin_fec, v_f, ref_fec)
print(f"  Na-F distance = {math.dist(a_fec_naf[0][1], a_fec_naf[6][1]):.2f} Å -> fit() bad={bad_naf}, note={note_naf}")

# Test C=O stretched 1.11x (typical radical anion b: 1.21 -> 1.34 Å) vs 1.31x (1.58 Å)
a_ec_p = load_xyz(SET1, "na_ec__p1")
ref_ec = M.graph([e for e, _ in a_ec_p], [p for _, p in a_ec_p])
for mult in (1.11, 1.29, 1.31):
    a_mod = [(e, list(p)) for e, p in a_ec_p]
    r0_co = math.dist(a_mod[1][1], a_mod[2][1])
    u_co = unit_vec(a_mod[1][1], a_mod[2][1])
    shift = (mult - 1.0) * r0_co * u_co
    a_mod[1] = ("O", (np.array(a_mod[1][1]) + shift).tolist())
    a_mod[0] = ("Na", (np.array(a_mod[0][1]) + shift).tolist())
    bad_co, _ = M.fit(sp1["na_ec"], "b", a_mod, [1.0 if i == 2 else 0.0 for i in range(11)], None, ref_ec)
    print(f"  na_ec b with C=O stretched {mult:.2f}x ({mult*r0_co:.3f} Å): fit() bad={bad_co}")

# Test C-C stretched in VC (C=C 1.33 -> 1.50 Å is 1.13x, safe; 1.75 Å is 1.31x -> rejected)
a_vc_p = load_xyz(SET1, "na_vc__p1")
ref_vc = M.graph([e for e, _ in a_vc_p], [p for _, p in a_vc_p])
r0_cc_vc = math.dist(a_vc_p[4][1], a_vc_p[5][1])
print(f"  na_vc C=C ref length = {r0_cc_vc:.4f} Å -> 1.30x reject threshold = {1.30*r0_cc_vc:.4f} Å")

print("\n" + "=" * 80)
print("PART 2: COUPLED 5-MEMBERED RING TS DISPLACEMENT MODES & SHARE (ITEM 4)")
print("=" * 80)

def analyze_mode(name, s, a, vec, ref, spin, label):
    vec = normalize_mode(remove_com_translation(a, vec))
    W = {q: M.share(a, vec, i, j) for q, (i, j, _) in s["bonds"].items()}
    top = max(W, key=W.get)
    bad, note = M.fit(s, f"t:{top}", a, spin, vec, ref)
    # Also compute actual bond stretch when pushed by RULE2['push'] = 0.20 Å (max-atom norm!)
    max_atom_disp = max(math.hypot(*u) for u in vec)
    k_push = M.RULE2["push"] / max_atom_disp
    i0, j0, r0 = s["bonds"][top]
    p_plus  = [(e, [p[q] + k_push * u[q] for q in range(3)]) for (e, p), u in zip(a, vec)]
    p_minus = [(e, [p[q] - k_push * u[q] for q in range(3)]) for (e, p), u in zip(a, vec)]
    r_ts = math.dist(a[i0][1], a[j0][1])
    dr_plus  = math.dist(p_plus[i0][1],  p_plus[j0][1])  - r_ts
    dr_minus = math.dist(p_minus[i0][1], p_minus[j0][1]) - r_ts
    max_atom_idx = max(range(len(vec)), key=lambda idx: math.hypot(*vec[idx]))
    print(f"\n  [{name}] {label}:")
    print(f"    top={top}, W={ {k: round(v, 3) for k, v in W.items()} }")
    print(f"    fit() bad={bad}, note={note}")
    print(f"    largest-moving atom = {a[max_atom_idx][0]}{max_atom_idx} (|v|={max_atom_disp:.3f}) -> push=0.20 Å gives Δr({top}) = {dr_plus:+.3f} / {dr_minus:+.3f} Å")

# 2A: EC coupled c1 + e1 + carbonyl re-planarization + CH2 wag (mass-weighted realistic mode)
a_ec_t = load_xyz(SET1, "na_ec__t1_c1")
s_ec = sp1["na_ec"]
spin_ec = [1.0 if i == 2 else 0.0 for i in range(len(a_ec_t))]
# Build realistic coupled c1 (2-3) + e1 (3-4) + C2 pyramidalization + H7,H8 rehybridization
P = np.array([p for _, p in a_ec_t])
# Normal to ring plane
n_ring = np.cross(P[3] - P[2], P[6] - P[2]); n_ring /= np.linalg.norm(n_ring)
u_c1 = unit_vec(P[2], P[3])   # C2-O3
u_e1 = unit_vec(P[3], P[4])   # O3-C4
# Case 2A-1: Moderate coupled ring opening c1 + e1 + carbonyl flattening (out-of-plane C2,O1) + H7,H8 swing
vec_ec_coupled = np.zeros((len(a_ec_t), 3))
vec_ec_coupled[2] = +0.30 * u_c1 + 0.35 * n_ring          # C2 moves along c1 and re-planarizes
vec_ec_coupled[1] = +0.20 * u_c1 - 0.25 * n_ring          # O1=C2 swings
vec_ec_coupled[3] = -0.35 * u_c1 + 0.25 * u_e1            # O3 moves away from C2 and slightly toward/away C4
vec_ec_coupled[4] = -0.25 * u_e1 - 0.10 * n_ring          # C4 moves
vec_ec_coupled[7] = -0.25 * u_e1 + 0.70 * n_ring          # H7 on C4 (light H, 3.5x M^{-1/2} amplitude!)
vec_ec_coupled[8] = -0.25 * u_e1 - 0.65 * n_ring          # H8 on C4
vec_ec_coupled[5] = +0.10 * n_ring                        # C5 puckers
vec_ec_coupled[9] = +0.30 * n_ring                        # H9
vec_ec_coupled[10]= +0.30 * n_ring                        # H10
analyze_mode("na_ec", s_ec, a_ec_t, vec_ec_coupled.tolist(), ref_ec, spin_ec,
             "Coupled c1+e1 ring opening + C=O re-planarization + H7/H8 CH2 umbrella")

# Case 2A-2: EC e1 ring opening (O3-C4) where CH2 (C4,H7,H8) flattens strongly (light H dominates Cartesian norm!)
a_ec_te = load_xyz(SET1, "na_ec__t1_e1")
P_e = np.array([p for _, p in a_ec_te])
u_e1e = unit_vec(P_e[3], P_e[4])
n_re = np.cross(P_e[3] - P_e[2], P_e[6] - P_e[2]); n_re /= np.linalg.norm(n_re)
vec_ec_e1 = np.zeros((len(a_ec_te), 3))
vec_ec_e1[3] = +0.28 * u_e1e
vec_ec_e1[4] = -0.32 * u_e1e + 0.15 * n_re
vec_ec_e1[7] = -0.32 * u_e1e + 0.95 * unit_vec(P_e[7], P_e[4]) * 0.1 + 0.90 * n_re   # H7 flattens to sp2
vec_ec_e1[8] = -0.32 * u_e1e - 0.85 * n_re                                            # H8 flattens to sp2
vec_ec_e1[5] = +0.12 * n_re
vec_ec_e1[9] = +0.35 * n_re
vec_ec_e1[10]= +0.35 * n_re
vec_ec_e1[2] = +0.15 * u_e1e - 0.25 * n_re
vec_ec_e1[1] = +0.12 * u_e1e + 0.20 * n_re
analyze_mode("na_ec", s_ec, a_ec_te, vec_ec_e1.tolist(), ref_ec, spin_ec,
             "e1 (O3-C4) ring opening with strong CH2 sp3->sp2 H7/H8 flattening")

# Case 2B: FEC concerted c2 + f cleavage (c2 share ~0.55, f share ~0.45)
a_fec_tc2 = load_xyz(SET1, "na_fec__t1_c2")
Pf = np.array([p for _, p in a_fec_tc2])
u_c2f = unit_vec(Pf[2], Pf[7])   # c2 = C2-O7
u_ff  = unit_vec(Pf[5], Pf[6])   # f  = C5-F6
vec_fec_conc = np.zeros((len(a_fec_tc2), 3))
vec_fec_conc[2] = +0.42 * u_c2f
vec_fec_conc[7] = -0.45 * u_c2f
vec_fec_conc[5] = +0.32 * u_ff
vec_fec_conc[6] = -0.39 * u_ff
analyze_mode("na_fec", s_fec, a_fec_tc2, vec_fec_conc.tolist(), ref_fec, spin_fec,
             "Concerted c2 + f cleavage (target c2 share ~0.55, f share ~0.45)")

# Case 2C: VC concerted CO extrusion (c1 and c2 breaking simultaneously!)
a_vc_tc = load_xyz(SET1, "na_vc__t1_c1")
s_vc = sp1["na_vc"]
Pv = np.array([p for _, p in a_vc_tc])
u_vc1 = unit_vec(Pv[2], Pv[3])   # c1 = C2-O3
u_vc2 = unit_vec(Pv[2], Pv[6])   # c2 = C2-O6
# Symmetric extrusion: C2=O1 (and Na0) moves away from O3-C4=C5-O6
u_ext = unit_vec(Pv[2], 0.5 * (Pv[3] + Pv[6]))
vec_vc_co = np.zeros((len(a_vc_tc), 3))
vec_vc_co[2] = +0.45 * u_ext
vec_vc_co[1] = +0.45 * u_ext
vec_vc_co[0] = +0.30 * u_ext
vec_vc_co[3] = -0.35 * u_ext
vec_vc_co[6] = -0.35 * u_ext
vec_vc_co[4] = -0.20 * u_ext
vec_vc_co[5] = -0.20 * u_ext
vec_vc_co[7] = -0.20 * u_ext
vec_vc_co[8] = -0.20 * u_ext
spin_vc = [1.0 if i == 2 else 0.0 for i in range(len(a_vc_tc))]
analyze_mode("na_vc", s_vc, a_vc_tc, vec_vc_co.tolist(), ref_vc, spin_vc,
             "Concerted CO extrusion (c1 + c2 breaking symmetrically)")

# Case 2D: EMC rigid O5-C6 (e2) cleavage (16 atoms! Ethyl radical C6-C7-H5 rigidly translating + CH2 flattening!)
a_emc_te2 = load_xyz(SET1, "na_emc__t1_e2")
s_emc = sp1["na_emc"]
ref_emc = M.graph([e for e, _ in load_xyz(SET1, "na_emc__p1")], [p for _, p in load_xyz(SET1, "na_emc__p1")])
Pe = np.array([p for _, p in a_emc_te2])
u_emce2 = unit_vec(Pe[5], Pe[6])   # O5-C6
# Identify ethyl atoms (C6, C7, and H's attached to C6, C7)
g_emc = M.graph([e for e, _ in load_xyz(SET1, "na_emc__p1")], [p for _, p in load_xyz(SET1, "na_emc__p1")])
et_atoms = {6, 7}
for (i, j) in g_emc:
    if i in (6, 7) and s_emc["atoms"][j] == "H": et_atoms.add(j)
    if j in (6, 7) and s_emc["atoms"][i] == "H": et_atoms.add(i)
m_et = sum(MASS[s_emc["atoms"][i]] for i in et_atoms)
m_rest = sum(MASS[s_emc["atoms"][i]] for i in range(len(a_emc_te2)) if i not in et_atoms)
# Pure rigid separation (ZERO internal distortion!)
vec_emc_rigid = np.zeros((len(a_emc_te2), 3))
for i in range(len(a_emc_te2)):
    vec_emc_rigid[i] = (-1.0 / m_et if i in et_atoms else +1.0 / m_rest) * u_emce2
spin_emc = [1.0 if i == 3 else 0.0 for i in range(len(a_emc_te2))]
analyze_mode("na_emc", s_emc, a_emc_te2, vec_emc_rigid.tolist(), ref_emc, spin_emc,
             f"PURE rigid O5-C6 cleavage (ethyl={len(et_atoms)} atoms, rest={len(a_emc_te2)-len(et_atoms)} atoms, ZERO H-wag)")
# Now add realistic α-CH2 flattening on the 2 H's attached to C6!
c6_hs = [j for (i, j) in g_emc if i == 6 and s_emc["atoms"][j] == "H"] + [i for (i, j) in g_emc if j == 6 and s_emc["atoms"][i] == "H"]
perp = np.cross(u_emce2, np.array([1.0, 0.0, 0.0]))
if np.linalg.norm(perp) < 0.1: perp = np.cross(u_emce2, np.array([0.0, 1.0, 0.0]))
perp /= np.linalg.norm(perp)
vec_emc_flat = vec_emc_rigid.copy()
scale_et = np.linalg.norm(vec_emc_rigid[6])
for idx_k, h_idx in enumerate(c6_hs):
    vec_emc_flat[h_idx] += (2.5 * scale_et) * (perp if idx_k == 0 else -perp)
analyze_mode("na_emc", s_emc, a_emc_te2, vec_emc_flat.tolist(), ref_emc, spin_emc,
             "O5-C6 cleavage + realistic α-CH2 pyramidal->planar H inversion (drops share < 0.20!)")

    # Add a realistic O5-C6 cleavage where α-CH2 flattening is slightly stronger (drops share < 0.20!)
vec_emc_flat2 = vec_emc_rigid.copy()
for idx_k, h_idx in enumerate(c6_hs):
    vec_emc_flat2[h_idx] += (3.0 * scale_et) * (perp if idx_k == 0 else -perp)
analyze_mode("na_emc", s_emc, a_emc_te2, vec_emc_flat2.tolist(), ref_emc, spin_emc,
             "O5-C6 cleavage + 3.0x α-CH2 H inversion (FALSELY REJECTED by share < 0.20!)")

print("\n" + "=" * 80)
print("PART 3: DIRECT red_read.py PUSH (ITEM 5) END-TO-END TESTS (Q5 a, b, c)")
print("=" * 80)
OUT_ROOT = _WORK_DIR
shutil.rmtree(OUT_ROOT, ignore_errors=True)
os.makedirs(OUT_ROOT, exist_ok=True)
keep = dict(os.environ); led = R.Z.LEDGER

try:
    # Build custom minimal World with na_fec (actual SET1 topology!) and na2_pf6!
    T = os.path.join(OUT_ROOT, "w")
    os.makedirs(T, exist_ok=True)
    R.Z.LEDGER = os.path.join(T, "led.json")
    R.dump(R.Z.LEDGER, {"decisions": [
        {"id": R.DECISION, "decision_state": "active", "ratification": {"state": "ratified"}, "card_sha256": R.sha(R.CARD)},
        {"id": M.AMEND, "decision_state": "active", "ratification": {"state": "ratified"}},
    ]})
    os.environ["ZN_ORCA_TEST_HOST"] = "cores=10,load=1.0,mem=60000,disk=100"
    orca = R.Z.fake_install(os.path.join(T, "inst"))
    open(orca, "w").write(f"#!/usr/bin/env bash\nexec {sys.executable} -B {os.path.join(REPO, 'tools/sib/fake_red.py')} \"$@\"\n")
    os.environ["PATH"] = os.path.join(T, "inst", "bin") + os.pathsep + os.environ["PATH"]
    plan_f, log_f = os.path.join(T, "plan.json"), os.path.join(T, "log")
    os.environ.update(FAKE_RED=plan_f, FAKE_RED_LOG=log_f)

    # Prepare actual na_fec geometries for:
    #   (a) Concerted c2+f broken end (BOTH c2 AND f > 1.30x)
    #   (b1) Ring-opening broken end where C-C (outside table!) ALSO breaks > 1.30x AND Na detaches to 5.0 Å!
    #   (b2) Closed end stopped at noopt with FLAT carbonyl (360°) & stretched C=O (1.40x) & Na detached (5.0 Å)!
    #   (b3) Broken end where electron transferred to Na (spin=1.0 on Na, 0.0 on mol)!
    #   (c) Salt na2_pf6 push backward to closed geometry with electron on Na (a-like)!
    a_fec_p_real = load_xyz(SET1, "na_fec__p1")
    a_fec_b_real = load_xyz(SET1, "na_fec__b1")
    a_fec_t_real = load_xyz(SET1, "na_fec__t1_c2")

    # (a) Both c2 (2-7) and f (5-6) stretched > 1.30x
    a_conc_broken = [(e, list(p)) for e, p in a_fec_t_real]
    # Stretch O7 away from C2 along C2->O7, and F6 away from C5 along C5->F6
    u27 = unit_vec(a_conc_broken[7][1], a_conc_broken[2][1])
    u56 = unit_vec(a_conc_broken[6][1], a_conc_broken[5][1])
    a_conc_broken[7] = ("O", (np.array(a_conc_broken[2][1]) + 2.2 * u27).tolist())
    a_conc_broken[6] = ("F", (np.array(a_conc_broken[5][1]) + 2.2 * u56).tolist())
    f_conc_broken = os.path.join(T, "fec_conc_broken.xyz"); open(f_conc_broken, "w").write(R.xyz_text(a_conc_broken))

    # (b1) c2 broken + C4-C5 (outside table!) broken to 2.5 Å + Na detached to 6.0 Å
    a_bad_broken = [(e, list(p)) for e, p in a_conc_broken]
    u45 = unit_vec(a_bad_broken[5][1], a_bad_broken[4][1])
    a_bad_broken[4] = ("C", (np.array(a_bad_broken[5][1]) - 2.5 * u45).tolist())
    a_bad_broken[0] = ("Na", [a_bad_broken[0][1][0] + 6.0, a_bad_broken[0][1][1], a_bad_broken[0][1][2]])
    f_bad_broken = os.path.join(T, "fec_bad_broken.xyz"); open(f_bad_broken, "w").write(R.xyz_text(a_bad_broken))

    # (b2) Flat carbonyl (p geometry has angle sum ~360°!) + C=O stretched 1.40x + Na detached 6.0 Å!
    a_bad_closed = [(e, list(p)) for e, p in a_fec_p_real]
    u12 = unit_vec(a_bad_closed[1][1], a_bad_closed[2][1])
    r0_co = math.dist(a_bad_closed[1][1], a_bad_closed[2][1])
    a_bad_closed[1] = ("O", (np.array(a_bad_closed[2][1]) + 1.40 * r0_co * u12).tolist())
    a_bad_closed[0] = ("Na", [a_bad_closed[0][1][0] + 6.0, a_bad_closed[0][1][1], a_bad_closed[0][1][2]])
    f_bad_closed = os.path.join(T, "fec_bad_closed.xyz"); open(f_bad_closed, "w").write(R.xyz_text(a_bad_closed))

    f_fec_b = os.path.join(T, "fec_b.xyz"); open(f_fec_b, "w").write(R.xyz_text(a_fec_b_real))

    # (c) na2_pf6 real geometry + broken f6 geometry
    s_pf6 = sp1["na2_pf6"]
    a_pf6_p = load_xyz(SET1, "na2_pf6__p1")
    a_pf6_t = load_xyz(SET1, "na2_pf6__t1_f6")
    a_pf6_o = load_xyz(SET1, "na2_pf6__o1_f6")
    f_pf6_p = os.path.join(T, "pf6_p.xyz"); open(f_pf6_p, "w").write(R.xyz_text(a_pf6_p))
    f_pf6_o = os.path.join(T, "pf6_o.xyz"); open(f_pf6_o, "w").write(R.xyz_text(a_pf6_o))

    # Create synthetic SET with na_fec (3 TS starts to test 5a, 5b-noopt/outside, 5b-spin-on-Na) and na2_pf6!
    Sdir = os.path.join(T, "set")
    sp_list = [dict(s_fec, cc=False), dict(s_pf6, cc=False)]
    st_list = [
        ({"id": "na_fec__p1", "species": "na_fec", "kind": "p", "bond": None, "q": 1, "mult": 1}, a_fec_p_real),
        ({"id": "na_fec__b1", "species": "na_fec", "kind": "b", "bond": None, "q": 0, "mult": 2}, a_fec_b_real),
        ({"id": "na_fec__t1_c2", "species": "na_fec", "kind": "t", "bond": "c2", "q": 0, "mult": 2}, a_fec_t_real),
        ({"id": "na_fec__t2_c2", "species": "na_fec", "kind": "t", "bond": "c2", "q": 0, "mult": 2}, a_fec_t_real),
        ({"id": "na_fec__t3_c2", "species": "na_fec", "kind": "t", "bond": "c2", "q": 0, "mult": 2}, a_fec_t_real),
        ({"id": "na2_pf6__p1", "species": "na2_pf6", "kind": "p", "bond": None, "q": 1, "mult": 1}, a_pf6_p),
        ({"id": "na2_pf6__t1_f6", "species": "na2_pf6", "kind": "t", "bond": "f6", "q": 0, "mult": 2}, a_pf6_t),
    ]
    TR.put_set(Sdir, sp_list, st_list)
    Q = {
        "probe": {"스핀": [0.0, 0.0, 1.0, 0.0]},
        "na_fec__p1": {"E": 0.0},
        "na_fec__b1": {"E": -0.06, "스핀": spin_fec, "수준": {"lam": 0.03}},
        # t1_c2: Concerted c2+f broken on fp, clean b on fm
        "na_fec__t1_c2": {"E": -0.050, "스핀": spin_fec, "떨림": [2, 7]},
        "na_fec__t1_c2.fp": {"E": -0.050, "꼴": f_conc_broken, "스핀": spin_fec},
        "na_fec__t1_c2.fm": {"E": -0.050, "꼴": f_fec_b,       "스핀": spin_fec},
        # t2_c2: Broken end breaks outside-table C4-C5 & detaches Na; closed end runs normally first, then we patch .out to realistic ORCA MaxIter-60 noopt (has cycle-60 coords + spin + noopt error!)
        "na_fec__t2_c2": {"E": -0.048, "스핀": spin_fec, "떨림": [2, 7]},
        "na_fec__t2_c2.fp": {"E": -0.048, "꼴": f_bad_broken, "스핀": spin_fec},
        "na_fec__t2_c2.fm": {"E": -0.048, "꼴": f_bad_closed, "스핀": spin_fec},
        # t3_c2: Broken end has electron transferred to Na (spin=1.0 on Na, 0.0 on mol)!
        "na_fec__t3_c2": {"E": -0.046, "스핀": spin_fec, "떨림": [2, 7]},
        "na_fec__t3_c2.fp": {"E": -0.046, "꼴": f_conc_broken, "스핀": [1.0] + [0.0]*10},
        "na_fec__t3_c2.fm": {"E": -0.046, "꼴": f_fec_b,       "스핀": spin_fec},
        # na2_pf6: closed end relaxes to unbroken geometry with electron on Na (since PF6- has no bound radical anion b!)
        "na2_pf6__p1": {"E": 0.0},
        "na2_pf6__t1_f6": {"E": -0.04, "스핀": [0.0, 0.0, 1.0] + [0.0]*6, "떨림": [2, 8]},
        "na2_pf6__t1_f6.fp": {"E": -0.04, "꼴": f_pf6_o, "스핀": [0.0, 0.0, 1.0] + [0.0]*6},
        "na2_pf6__t1_f6.fm": {"E": -0.04, "꼴": f_pf6_p, "스핀": [1.0, 0.0, 0.0] + [0.0]*6},
    }
    R.dump(plan_f, Q)
    W = os.path.join(T, "w1")
    r_run = R.Runner(Sdir, W, orca)
    try:
        TR.quiet(lambda: r_run.go(), T)
    finally:
        r_run.unlock()

    # Manually build list containing fp & fm for ALL 4 TS starts so we can inspect Pool.end() and Pool.linked() on each!
    pool = M.Pool([(Sdir, W)])
    Dlist = os.path.join(T, "list")
    os.makedirs(os.path.join(Dlist, "inputs"))
    jobs = []
    for xid in ("na_fec__t1_c2", "na_fec__t2_c2", "na_fec__t3_c2", "na2_pf6__t1_f6"):
        sp_n = xid.split("__")[0]
        x = next(y for y in pool.starts[sp_n] if y["id"] == xid)
        for lv in ("fp", "fm"):
            nm, txt = pool.text(x, lv)
            open(os.path.join(Dlist, "inputs", nm + ".inp"), "w", encoding="ascii").write(txt)
            jobs.append({"name": nm, "species": sp_n, "lev": lv, "natoms": len(pool.sp[sp_n]["atoms"]), "big": False})
    R.dump(os.path.join(Dlist, "LIST.json"), {"schema": "sib_red_list/v1", "결정": M.AMEND, "앞_세트의_봉인": pool.seals, "jobs": jobs})
    F = ["LIST.json"] + sorted("inputs/" + f for f in os.listdir(os.path.join(Dlist, "inputs")))
    open(os.path.join(Dlist, "SHA256SUMS"), "w", encoding="ascii").write("".join(f"{R.sha(os.path.join(Dlist, f))}  {f}\n" for f in F))

    Vdir = os.path.join(T, "v1")
    lr = L.ListRunner(Dlist, Vdir, orca)
    try:
        TR.quiet(lambda: lr.go(), T)
    finally:
        lr.unlock()

    # Patch na_fec__t2_c2.fm into a REALISTIC ORCA MaxIter-60 `noopt` output:
    #   keeps cycle-60 CARTESIAN COORDINATES + LOEWDIN SPIN, strips CONVERGED & TERMINATED NORMALLY,
    #   adds `The optimization did not converge`, AND ALSO strips CPCM Epsilon line (proving noopt bypasses solvent check too!)
    fm_dir = os.path.join(Vdir, "na_fec__t2_c2.fm")
    fm_out = os.path.join(fm_dir, "na_fec__t2_c2.fm.out")
    txt_fm = open(fm_out, encoding="utf-8").read()
    txt_fm = txt_fm.replace("***        THE OPTIMIZATION HAS CONVERGED     ***", "")
    txt_fm = txt_fm.replace("*** FINAL ENERGY EVALUATION AT THE STATIONARY POINT ***", "")
    txt_fm = txt_fm.replace("****ORCA TERMINATED NORMALLY****", "The optimization did not converge but reached the maximum\nORCA finished by error termination in GSTEP")
    txt_fm = txt_fm.replace("CPCM SOLVATION MODEL", "REMOVED_SOLVENT_HEADER").replace("30.0000", "99.9999")
    open(fm_out, "w", encoding="utf-8").write(txt_fm)
    rec_fm = R.load(os.path.join(fm_dir, "receipt.json"))
    rec_fm.update(state="failed", code="noopt", rc=1, out_sha256=R.sha(fm_out))
    R.dump(os.path.join(fm_dir, "receipt.json"), rec_fm)

    p2 = M.Pool([(Sdir, W)], [Vdir])
    for xid, desc in [
        ("na_fec__t1_c2", "Q5(a) Concerted c2+f broken on fp (o:c2+f), clean b on fm"),
        ("na_fec__t2_c2", "Q5(b) fp breaks outside C4-C5 & detaches Na; fm hits REALISTIC noopt (FLAT 360° carbonyl, 1.40x C=O, detached Na, corrupted CPCM!)"),
        ("na_fec__t3_c2", "Q5(b) fp breaks c2+f BUT electron transferred to Na (Na spin=1.0, mol spin=0.0!)"),
        ("na2_pf6__t1_f6", "Q5(c) Salt na2_pf6 has no bound b -> fm relaxes to unbroken geometry with e- on Na (a-state)"),
    ]:
        sp_n = xid.split("__")[0]
        x = next(y for y in p2.starts[sp_n] if y["id"] == xid)
        rfp = p2.row(x, "fp"); rfm = p2.row(x, "fm")
        st = p2.row(x, p2.glev(x))["state"]
        lnk = p2.linked(x, st)
        print(f"\n  {desc}:")
        print(f"    TS state={st} | fp=(ok={rfp['ok']}, 끝={rfp.get('끝')}) | fm=(ok={rfm['ok']}, 끝={rfm.get('끝')}) -> linked() = {lnk}")
        if xid == "na_fec__t2_c2":
            print(f"    (Compare fit() on fp geom: {M.fit(s_fec, 'o:c2+f', a_bad_broken, spin_fec, None, ref_fec)})")
            print(f"    (Compare fit() on fm geom: {M.fit(s_fec, 'b', a_bad_closed, spin_fec, None, ref_fec)}; carbonyl angle={R.shape(s_fec, a_bad_closed, spin_fec)['각']:.1f}°)")
finally:
    R.Z.LEDGER = led
    os.environ.clear(); os.environ.update(keep)
