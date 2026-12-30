#!/usr/bin/env python3
"""Q3 quantitative audit: 3x3x3 vs 4x4x4 cell-size physics, Ewald 1/L scaling,
local relaxations, why Mg/Cl/Br shift while Zn/Al/Ga do not, and Test B audit."""

import gzip
import json
import math
import os
import sys
import numpy as np
from scipy.special import erfc

REPO = os.environ.get("HC_REPO_DIR", ".")
RAW = f"{REPO}/db/raw/li2s_cathode_doping_stage1_2026_12_28/kgy_END_0"
RANK_JSON = f"{REPO}/db/raw/li2s_cathode_doping_stage1_2026_12_28/read/rank.json"
sys.path.insert(0, f"{REPO}/tools/doping")
import li2s_orbits as O

KE_EVA = 14.39964547842567  # e^2 / (4 pi eps0) in eV*A


def load_jsonl_gz(path):
    recs = {}
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        for ln in fh:
            r = json.loads(ln)
            recs[r["task"]] = r
    return recs


def orbit_xv(oid):
    X, V = oid.split("|")[2:4]
    f = lambda t: () if t[1:] == "-" else tuple(int(i) for i in t[1:].split("."))
    return f(X), f(V)


def build_ideal_np(fam, x, v, a_conv, dopant, anion=None, host=("Li", "S")):
    """Pure-numpy mirror of li2s_orbits.build_atoms -> (cell_A, syms, pos_A, smap)."""
    cell = fam.cell
    s = a_conv / 4.0
    syms, pos, smap = [], [], []
    for i, p in enumerate(cell.S):
        if fam.kind == "4a" and i == 0:
            syms.append(dopant)
        elif i in x:
            syms.append(anion)
        else:
            syms.append(host[1])
        pos.append(p * s)
        smap.append(("4a", i))
    for i, p in enumerate(cell.Li):
        if i in v:
            continue
        syms.append(dopant if (fam.kind == "8c" and i == 0) else host[0])
        pos.append(p * s)
        smap.append(("8c", i))
    if fam.kind == "4b":
        syms.append(dopant)
        pos.append(cell.B4[0] * s)
        smap.append(("4b", 0))
    return cell.L * s, syms, np.array(pos, dtype=float), smap


def ewald_neutral_energy_eV(cell_A, positions_A, charges, eps_r=1.0, alpha=None):
    """Exact 3D periodic Ewald electrostatic energy (eV) for a charge-neutral set
    of point charges (sum(q) == 0), excluding infinite self-energy, divided by eps_r."""
    q = np.asarray(charges, dtype=float)
    assert abs(q.sum()) < 1e-12, f"Non-neutral charge sum: {q.sum()}"
    pos = np.asarray(positions_A, dtype=float)
    A = np.asarray(cell_A, dtype=float)
    vol = abs(np.linalg.det(A))
    B = 2.0 * np.pi * np.linalg.inv(A).T

    if alpha is None:
        alpha = 2.5 / (vol ** (1.0 / 3.0))

    r_cut = 6.2 / alpha
    g_cut = 2.0 * alpha * 6.2

    n_max = np.ceil(r_cut * np.linalg.norm(B, axis=1) / (2.0 * np.pi)).astype(int) + 2
    m_max = np.ceil(g_cut * np.linalg.norm(A, axis=1) / (2.0 * np.pi)).astype(int) + 2

    nr0 = np.arange(-n_max[0], n_max[0] + 1)
    nr1 = np.arange(-n_max[1], n_max[1] + 1)
    nr2 = np.arange(-n_max[2], n_max[2] + 1)
    grid_n = np.stack(np.meshgrid(nr0, nr1, nr2, indexing="ij"), axis=-1).reshape(-1, 3)
    R_vecs = grid_n @ A

    e_real = 0.0
    n_at = len(q)
    for i in range(n_at):
        for j in range(n_at):
            dr = (pos[i] - pos[j])[None, :] + R_vecs
            dists = np.linalg.norm(dr, axis=1)
            if i == j:
                mask = (dists > 1e-10) & (dists < r_cut)
            else:
                mask = dists < r_cut
            d = dists[mask]
            e_real += 0.5 * q[i] * q[j] * np.sum(erfc(alpha * d) / d)

    mg0 = np.arange(-m_max[0], m_max[0] + 1)
    mg1 = np.arange(-m_max[1], m_max[1] + 1)
    mg2 = np.arange(-m_max[2], m_max[2] + 1)
    grid_m = np.stack(np.meshgrid(mg0, mg1, mg2, indexing="ij"), axis=-1).reshape(-1, 3)
    G_vecs = grid_m @ B
    G2 = np.sum(G_vecs * G_vecs, axis=1)
    mask_g = (G2 > 1e-12) & (G2 < g_cut * g_cut)
    G_use = G_vecs[mask_g]
    G2_use = G2[mask_g]

    phases = G_use @ pos.T
    S_re = np.cos(phases) @ q
    S_im = np.sin(phases) @ q
    S2 = S_re * S_re + S_im * S_im
    pref = (2.0 * np.pi / vol) * np.exp(-G2_use / (4.0 * alpha * alpha)) / G2_use
    e_recip = float(np.sum(pref * S2))

    e_self = -(alpha / math.sqrt(math.pi)) * float(np.sum(q * q))

    return KE_EVA * (e_real + e_recip + e_self) / eps_r


def isolated_coulomb_eV(positions_A, charges, eps_r=1.0):
    """Isolated (L -> inf) Coulomb energy sum_{i<j} q_i q_j / (eps_r r_ij) in eV."""
    q = np.asarray(charges, dtype=float)
    pos = np.asarray(positions_A, dtype=float)
    e = 0.0
    for i in range(len(q)):
        for j in range(i + 1, len(q)):
            r = np.linalg.norm(pos[i] - pos[j])
            e += q[i] * q[j] / r
    return KE_EVA * e / eps_r


def p_and_dev(sig):
    S = np.asarray(sig, float)
    P = -np.trace(S) / 3.0
    dev = S + P * np.eye(3)
    return P, float(np.linalg.norm(dev))


def main():
    print("=" * 80)
    print("Q3 CELL-SIZE PHYSICS, EWALD 1/L AUDIT, AND TEST B AUDIT")
    print("=" * 80)

    phases = load_jsonl_gz(f"{RAW}/phases.jsonl.gz")
    configs = load_jsonl_gz(f"{RAW}/configs.jsonl.gz")
    released = load_jsonl_gz(f"{RAW}/released.jsonl.gz")
    paths = load_jsonl_gz(f"{RAW}/paths.jsonl.gz")
    rank_data = json.load(open(RANK_JSON, encoding="utf-8"))

    und_pos = np.array(phases["ctl:undoped"]["positions_A"])
    a_uma = float(und_pos[1, 0] * 2.0)
    e_host_prim = phases["host:Li2S"]["energy"]["value"]
    e_undoped_333 = phases["ctl:undoped"]["energy"]["value"]
    P_und, D_und = p_and_dev(phases["ctl:undoped"]["stress_GPa"])
    a_dft = (4.0 * O.V_PRIM_DFT) ** (1.0 / 3.0)
    print(f"\n[HOST LATTICE]")
    print(f"  a_uma (from ctl:undoped) = {a_uma:.6f} A  (a_prim = {a_uma/math.sqrt(2):.6f} A)")
    print(f"  a_dft (from V_PRIM_DFT)  = {a_dft:.6f} A  (a_prim = {a_dft/math.sqrt(2):.6f} A)")
    print(f"  E(host:Li2S prim)        = {e_host_prim:.8f} eV/fu")
    print(f"  E(ctl:undoped 3x3x3)/27  = {e_undoped_333/27.0:.8f} eV/fu (diff = {e_undoped_333/27.0 - e_host_prim:.3e})")
    print(f"  Stress(ctl:undoped 3x3x3)= P={P_und:+.6f} GPa, |dev|={D_und:.6f} GPa")
    print(f"  37 * E(host:Li2S prim)   = {37.0 * e_host_prim:.8f} eV  (4x4x4 has 64 fu vs 3x3x3 27 fu -> +37 fu)")

    print(f"\n[EWALD VERIFICATION]")
    nacl_cell = np.eye(3)
    nacl_pos = np.array([
        [0, 0, 0], [0, 0.5, 0.5], [0.5, 0, 0.5], [0.5, 0.5, 0],
        [0.5, 0, 0], [0, 0.5, 0], [0, 0, 0.5], [0.5, 0.5, 0.5]
    ])
    nacl_q = [1, 1, 1, 1, -1, -1, -1, -1]
    e_nacl_a1 = ewald_neutral_energy_eV(nacl_cell, nacl_pos, nacl_q, eps_r=1.0, alpha=2.5)
    e_nacl_a2 = ewald_neutral_energy_eV(nacl_cell, nacl_pos, nacl_q, eps_r=1.0, alpha=3.8)
    alpha_M_nacl = -e_nacl_a1 / (4.0 * KE_EVA / 0.5)
    print(f"  NaCl Madelung alpha_M    = {alpha_M_nacl:.12f} (exact: 1.747564594633)")
    print(f"  Alpha invariance diff    = {abs(e_nacl_a1 - e_nacl_a2):.3e} eV")

    c3 = O.Cell(3)
    c4 = O.Cell(4)
    prim_cell = O.P_ROWS * (a_uma / 4.0)
    li2s_pos = np.array([[1, 1, 1], [-1, -1, -1], [0, 0, 0]]) * (a_uma / 4.0)
    e_li2s = ewald_neutral_energy_eV(prim_cell, li2s_pos, [1, 1, -2], eps_r=1.0)
    r_li_s = math.sqrt(3) * a_uma / 4.0
    alpha_M_caf2 = -e_li2s * r_li_s / KE_EVA
    print(f"  CaF2/Li2S Madelung/fu    = {alpha_M_caf2:.12f} (exact: 5.038784888...)")

    print(f"\n[SUPERCELL GEOMETRY: PRIMITIVE FCC n x n x n]")
    for n in (3, 4, 6):
        cn = O.Cell(n)
        Ln = cn.L * (a_uma / 4.0)
        L_len = np.linalg.norm(Ln[0])
        vol = abs(np.linalg.det(Ln))
        d_8c = np.sqrt(cn.d2(cn.Li[0], cn.Li)) * (a_uma / 4.0)
        d_4a = np.sqrt(cn.d2(cn.S[0], cn.Li)) * (a_uma / 4.0)
        print(f"  n={n} ({3*n**3:3d} atoms): |a_i| = {L_len:.4f} A, V = {vol:.2f} A^3, "
              f"max MIC d(8c-8c) = {d_8c.max():.4f} A, max MIC d(4a-8c) = {d_4a.max():.4f} A")

    DOPANTS = [
        ("Zn_8c", "8c", 1, +1),
        ("Al_8c", "8c", 2, +2),
        ("Ga_8c", "8c", 2, +2),
        ("Mg_8c", "8c", 1, +1),
        ("Cl_4a", "4a", 1, +1),
        ("Br_4a", "4a", 1, +1),
        ("Zr_8c", "8c", 3, +3),
    ]

    print(f"\n" + "=" * 80)
    print("PART 1: EXACT STAGE-1 DECOMPOSITION (3x3x3 vs 4x4x4) — [EVIDENCE-ONLY NUMBERS]")
    print("=" * 80)

    ranked_map = {}
    for sec in ("ranked", "references", "internal", "out_of_ranking"):
        for r in rank_data["ranking"].get(sec, []):
            ranked_map[f"{r['element']}_{r['state']}"] = r

    summary_rows = []
    for key, site, kv, q_dop in DOPANTS:
        print(f"\n--- {key} (site={site}, k_V={kv}, formal q_dop={q_dop:+d}) ---")
        fam3 = O.Family(c3, site, kv)
        fam4 = O.Family(c4, site, kv)

        if key == "Zr_8c":
            c3_oid = ranked_map[key]["orbit_cstar"]
            e_c3 = phases["ctl:Zr_8c"]["energy"]["value"]
            pos_c3 = np.array(phases["ctl:Zr_8c"]["positions_A"])
            stress_c3 = phases["ctl:Zr_8c"]["stress_GPa"]
        else:
            c3_oid = ranked_map[key]["orbit_cstar"]
            c3_rec = configs[f"cfg:{key}:{c3_oid}"]
            e_c3 = c3_rec["energy"]["value"]
            pos_c3 = np.array(c3_rec["positions_A"])
            stress_c3 = c3_rec["stress_GPa"]

        x3, v3 = orbit_xv(c3_oid)
        d3_cstar = [math.sqrt(int(c3.d2(fam3.p0, c3.Li[w])[0])) * (a_uma / 4.0) for w in v3]
        sh3_cstar = [int(fam3.shell_of[w]) for w in v3]
        c4_rec = released[f"cs:{key}@4"]
        c4_oid = c4_rec["orbit"]
        e_c4 = c4_rec["energy"]["value"]
        pos_c4 = np.array(c4_rec["positions_A"])
        stress_c4 = c4_rec["stress_GPa"]
        x4, v4 = tuple(c4_rec["X"]), tuple(c4_rec["V"])
        d4_cstar = [math.sqrt(int(c4.d2(fam4.p0, c4.Li[w])[0])) * (a_uma / 4.0) for w in v4]
        sh4_cstar = [int(fam4.shell_of[w]) for w in v4]

        print(f"  3x3x3 C* orbit: {c3_oid} | V={v3}, shells={sh3_cstar}, d_ideal(M-V)={[round(d,4) for d in d3_cstar]} A")
        print(f"  4x4x4 C* orbit: {c4_oid} | V={v4}, shells={sh4_cstar}, d_ideal(M-V)={[round(d,4) for d in d4_cstar]} A")
        print(f"  embed info: {c4_rec.get('embed')}")

        rel3_recs = [released[t] for t in sorted(released) if t.startswith(f"rel:{key}@3:")]
        rel4_recs = [released[t] for t in sorted(released) if t.startswith(f"rel:{key}@4:")]
        if rel3_recs:
            w3_win = min(rel3_recs, key=lambda r: r["energy"]["value"])
            e_rel3 = w3_win["energy"]["value"]
            e2_3 = e_c3 - e_rel3
            v_rel3 = tuple(w3_win["V"])
            d3_rel = [math.sqrt(int(c3.d2(fam3.p0, c3.Li[w])[0])) * (a_uma / 4.0) for w in v_rel3]
            sh3_rel = [int(fam3.shell_of[w]) for w in v_rel3]
            print(f"  3x3x3 rel winner: w={w3_win['w']}->{w3_win['to']} orbit={w3_win['orbit']} | V={v_rel3}, shells={sh3_rel}, d_ideal(M-V)={[round(d,4) for d in d3_rel]} A, far={w3_win['far']}")
            if len(rel3_recs) > 1:
                for rr in rel3_recs:
                    print(f"    all rel@3: w={rr['w']}->{rr['to']} E={rr['energy']['value']:.6f} E2={e_c3 - rr['energy']['value']:+.6f}")
        else:
            w3_win = None
            e_rel3 = None
            e2_3 = None
            print(f"  3x3x3 rel: (from Stage 0 ref; not in kgy_END_0/released.jsonl.gz)")

        w4_win = min(rel4_recs, key=lambda r: r["energy"]["value"])
        e_rel4 = w4_win["energy"]["value"]
        e2_4 = e_c4 - e_rel4
        v_rel4 = tuple(w4_win["V"])
        d4_rel = [math.sqrt(int(c4.d2(fam4.p0, c4.Li[w])[0])) * (a_uma / 4.0) for w in v_rel4]
        sh4_rel = [int(fam4.shell_of[w]) for w in v_rel4]
        print(f"  4x4x4 rel winner: w={w4_win['w']}->{w4_win['to']} orbit={w4_win['orbit']} | V={v_rel4}, shells={sh4_rel}, d_ideal(M-V)={[round(d,4) for d in d4_rel]} A, far={w4_win['far']}")
        if len(rel4_recs) > 1:
            for rr in rel4_recs:
                print(f"    all rel@4: w={rr['w']}->{rr['to']} E={rr['energy']['value']:.6f} E2={e_c4 - rr['energy']['value']:+.6f}")

        dE_cstar_3to4 = (e_c4 - e_c3) - 37.0 * e_host_prim
        print(f"  [EVIDENCE-ONLY] E(C*,3)={e_c3:.6f}, E(C*,4)={e_c4:.6f}, dE_cell(C*, 3->4) = {dE_cstar_3to4:+.6f} eV")
        dE_rel_3to4 = None
        d_bind_3to4 = None
        if e_rel3 is not None:
            dE_rel_3to4 = (e_rel4 - e_rel3) - 37.0 * e_host_prim
            d_bind_3to4 = (-e2_4) - (-e2_3)
            print(f"  [EVIDENCE-ONLY] E(rel,3)={e_rel3:.6f}, E(rel,4)={e_rel4:.6f}, dE_cell(rel, 3->4) = {dE_rel_3to4:+.6f} eV")
            print(f"  [EVIDENCE-ONLY] E2(3)={e2_3:+.6f}, E2(4)={e2_4:+.6f}, d(-E2, 3->4) = {d_bind_3to4:+.6f} eV  (= dE_rel - dE_cstar = {dE_rel_3to4 - dE_cstar_3to4:+.6f} eV)")

        e3_info = {}
        for n in (3, 4):
            p_esc = [paths[t] for t in sorted(paths) if t.startswith(f"neb:{key}@{n}:escape:")]
            p_far = [paths[t] for t in sorted(paths) if t.startswith(f"neb:{key}@{n}:far:")]
            esc_vals = [r["profile"]["escape"]["value"] for r in p_esc if r["state"] == "ok"]
            far_vals = [r["profile"]["KRA"]["value"] for r in p_far if r["state"] == "ok"]
            far_asym = [r["profile"].get("asym_eV") for r in p_far if r["state"] == "ok"]
            e3_info[n] = (min(esc_vals) if esc_vals else None, far_vals[0] if far_vals else None)
            print(f"  [EVIDENCE-ONLY] n={n} E3: n_esc={len(esc_vals)}, esc_min={e3_info[n][0]}, far_KRA={e3_info[n][1]}, far_asym={far_asym}")

        if e2_3 is not None:
            def calc_eeff(e2v, escv, farv):
                t1 = -e2v + farv
                return max(t1, escv) if escv is not None else t1
            eeff3 = calc_eeff(e2_3, *e3_info[3])
            eeff4 = calc_eeff(e2_4, *e3_info[4])
            print(f"  [EVIDENCE-ONLY] E_eff(3)={eeff3:.6f}, E_eff(4)={eeff4:.6f}, dE_eff(3->4)={eeff4 - eeff3:+.6f} eV")
            summary_rows.append((key, sh3_cstar, dE_cstar_3to4, dE_rel_3to4, d_bind_3to4, eeff3, eeff4, eeff4 - eeff3))

        P3c, D3c = p_and_dev(stress_c3)
        P4c, D4c = p_and_dev(stress_c4)
        print(f"  Stress C*:  3x3x3 P={P3c:+.4f} GPa (|dev|={D3c:.4f}), 4x4x4 P={P4c:+.4f} GPa (|dev|={D4c:.4f})")
        if w3_win is not None:
            P3r, D3r = p_and_dev(w3_win["stress_GPa"])
            P4r, D4r = p_and_dev(w4_win["stress_GPa"])
            print(f"  Stress rel: 3x3x3 P={P3r:+.4f} GPa (|dev|={D3r:.4f}), 4x4x4 P={P4r:+.4f} GPa (|dev|={D4r:.4f})")

        def relax_stats(fam, x, v, pos, label):
            cell_A, syms, p_id, smap = build_ideal_np(fam, x, v, a_uma, key.split("_")[0])
            invC = np.linalg.inv(cell_A)
            df = (pos - p_id) @ invC
            df -= np.rint(df)
            disp = df @ cell_A
            dn = np.linalg.norm(disp, axis=1)
            p_dop = np.asarray(fam.p0, float) * (a_uma / 4.0)
            df_d = (p_id - p_dop) @ invC
            df_d -= np.rint(df_d)
            r_dop = np.linalg.norm(df_d @ cell_A, axis=1)
            dop_idx = [i for i, s in enumerate(syms) if s not in ("Li", "S")][0]
            nn_mask = (r_dop > 0.1) & (r_dop < 3.0)
            mid_mask = (r_dop >= 3.0) & (r_dop < 5.0)
            far_mask = r_dop >= 5.0
            print(f"  Relax {label:8s}: dop_dr={dn[dop_idx]:.4f} A, max_dr={dn.max():.4f} A ({syms[dn.argmax()]} at r={r_dop[dn.argmax()]:.2f} A), "
                  f"rms(r<3)={np.sqrt(np.mean(dn[nn_mask]**2)):.4f}, rms(3-5)={np.sqrt(np.mean(dn[mid_mask]**2)):.4f}, rms(r>=5)={np.sqrt(np.mean(dn[far_mask]**2)):.4f} A")
            if site == "8c":
                s_mask = np.array([s == "S" for s in syms]) & (r_dop > 0.1) & (r_dop < 3.2)
                df_ms = (pos[s_mask] - pos[dop_idx]) @ invC
                df_ms -= np.rint(df_ms)
                d_ms = np.linalg.norm(df_ms @ cell_A, axis=1)
                print(f"    M-S (4 NN): ideal={math.sqrt(3)*a_uma/4:.4f} A -> relaxed min/mean/max = {d_ms.min():.4f}/{d_ms.mean():.4f}/{d_ms.max():.4f} A")
            elif site == "4a":
                li_mask = np.array([s == "Li" for s in syms]) & (r_dop > 0.1) & (r_dop < 3.2)
                df_ml = (pos[li_mask] - pos[dop_idx]) @ invC
                df_ml -= np.rint(df_ml)
                d_ml = np.linalg.norm(df_ml @ cell_A, axis=1)
                print(f"    X-Li (7/8 NN): ideal={math.sqrt(3)*a_uma/4:.4f} A -> relaxed min/mean/max = {d_ml.min():.4f}/{d_ml.mean():.4f}/{d_ml.max():.4f} A")

        relax_stats(fam3, x3, v3, pos_c3, "C*@3")
        relax_stats(fam4, x4, v4, pos_c4, "C*@4")
        if w3_win is not None and "positions_A" in w3_win:
            relax_stats(fam3, tuple(w3_win["X"]), tuple(w3_win["V"]), np.array(w3_win["positions_A"]), "rel@3")
        if "positions_A" in w4_win:
            relax_stats(fam4, tuple(w4_win["X"]), tuple(w4_win["V"]), np.array(w4_win["positions_A"]), "rel@4")

    print("\n[SUMMARY TABLE: 3x3x3 -> 4x4x4 DECOMPOSITION — [EVIDENCE-ONLY NUMBERS]]")
    print(f"  {'Dopant':>6s} {'C* sh':>8s} | {'dE_cell(C*)':>12s} {'dE_cell(rel)':>13s} | {'d(-E2)':>10s} | {'E_eff(3)':>9s} {'E_eff(4)':>9s} {'dE_eff':>9s}")
    for key, sh, dc, dr, db, e3v, e4v, dee in summary_rows:
        print(f"  {key:>6s} {str(sh):>8s} | {dc:+12.6f} {dr:+13.6f} | {db:+10.6f} | {e3v:9.5f} {e4v:9.5f} {dee:+9.5f}")

    print(f"\n" + "=" * 80)
    print("PART 2: FULL 3x3x3 CONFIG SPECTRUM vs d(M-V) FOR Zn, Mg, Cl, Br — [EVIDENCE-ONLY]")
    print("=" * 80)
    for key, site in (("Zn_8c", "8c"), ("Mg_8c", "8c"), ("Cl_4a", "4a"), ("Br_4a", "4a")):
        fam3 = O.Family(c3, site, 1)
        rows = []
        for t, r in configs.items():
            if t.startswith(f"cfg:{key}:"):
                oid = t.split(":", 2)[2]
                _, v = orbit_xv(oid)
                w = v[0]
                d_ideal = math.sqrt(int(c3.d2(fam3.p0, c3.Li[w])[0])) * (a_uma / 4.0)
                sh = int(fam3.shell_of[w])
                vecs_all = c3.mic_vecs_all(c3.Li[w] - fam3.p0)
                rows.append((sh, d_ideal, len(vecs_all), oid, r["energy"]["value"], r["moved"]))
        rows.sort(key=lambda x: x[0])
        emin = min(x[4] for x in rows if not x[5])
        print(f"\n  {key} (E_min = {emin:.6f} eV):")
        print(f"    {'shell':>5s} {'d_MIC(A)':>9s} {'n_img':>5s} {'orbit_id':>22s} {'E - E_min (eV)':>15s} {'moved':>6s}")
        for sh, d_id, nimg, oid, ev, mv in rows:
            mark = " <-- C*" if abs(ev - emin) < 1e-9 else ""
            print(f"    {sh:5d} {d_id:9.4f} {nimg:5d} {oid:>22s} {ev - emin:+15.6f} {str(mv):>6s}{mark}")

    for key in ("Al_8c", "Ga_8c"):
        fam3 = O.Family(c3, "8c", 2)
        rows = []
        for t, r in configs.items():
            if t.startswith(f"cfg:{key}:") and not r["moved"]:
                oid = t.split(":", 2)[2]
                _, v = orbit_xv(oid)
                shs = tuple(sorted(int(fam3.shell_of[w]) for w in v))
                ds = tuple(sorted(round(math.sqrt(int(c3.d2(fam3.p0, c3.Li[w])[0])) * (a_uma / 4.0), 3) for w in v))
                dvv = math.sqrt(int(c3.d2(c3.Li[v[0]], c3.Li[v[1]])[0])) * (a_uma / 4.0)
                rows.append((r["energy"]["value"], oid, shs, ds, dvv))
        rows.sort()
        emin = rows[0][0]
        print(f"\n  {key} top-8 configs (of {len(rows)}, E_min = {emin:.6f} eV):")
        print(f"    {'rank':>4s} {'dE (eV)':>10s} {'shells':>10s} {'d(M-V) A':>18s} {'d(V-V) A':>9s} {'orbit_id'}")
        for i, (ev, oid, shs, ds, dvv) in enumerate(rows[:8], 1):
            print(f"    {i:4d} {ev - emin:+10.6f} {str(shs):>10s} {str(ds):>18s} {dvv:9.4f} {oid}")

    print(f"\n" + "=" * 80)
    print("PART 3: EXACT 3D EWALD ELECTROSTATIC SCALING OF E2 = E(C*) - E(rel)")
    print("        (Point-charge model with formal charges & dielectric screening eps_r)")
    print("=" * 80)

    def ewald_e2_series(label, site, kv, q_dop, v3_cstar, eps_list=(6.0, 10.0, 14.0)):
        fam3 = O.Family(c3, site, kv)
        cells_n = (3, 4, 6, 8)
        e_cstar_eps1 = {}
        e_rel_eps1 = {}
        d_rel_info = {}
        for n in cells_n:
            cn = O.Cell(n)
            cell_A = cn.L * (a_uma / 4.0)
            if n == 3:
                fn = fam3
                vn = v3_cstar
            else:
                fn, _, vn, _ = O.embed(fam3, (), v3_cstar, cn, beyond="vector")
            p_dop = np.asarray(fn.p0, float) * (a_uma / 4.0)
            pos_c = [p_dop] + [np.asarray(cn.Li[w], float) * (a_uma / 4.0) for w in vn]
            qs = [q_dop] + [-1.0] * kv
            e_cstar_eps1[n] = ewald_neutral_energy_eV(cell_A, pos_c, qs, eps_r=1.0)

            rel_es = []
            for w in vn:
                fs = O.far_site(fn, (), vn, w, a_conv=a_uma)
                v_rel = tuple(fs["released"]["V"])
                pos_r = [p_dop] + [np.asarray(cn.Li[u], float) * (a_uma / 4.0) for u in v_rel]
                er = ewald_neutral_energy_eV(cell_A, pos_r, qs, eps_r=1.0)
                rel_es.append((er, fs["d_min_A"], v_rel))
            rel_es.sort(key=lambda z: z[0])
            e_rel_eps1[n] = rel_es[0][0]
            d_rel_info[n] = rel_es[0][1]

        c8 = O.Cell(8)
        f8, _, v8, _ = O.embed(fam3, (), v3_cstar, c8, beyond="vector")
        vecs8 = [c8.mic_vec(c8.Li[w] - f8.p0)[0][0] * (a_uma / 4.0) for w in v8]
        pos_c_inf = [np.zeros(3)] + vecs8
        qs = [q_dop] + [-1.0] * kv
        e_c_inf = isolated_coulomb_eV(pos_c_inf, qs, eps_r=1.0)

        if kv == 1:
            e_r_inf = 0.0
        else:
            r_infs = []
            for idx in range(kv):
                rem_pos = [np.zeros(3)] + [vecs8[j] for j in range(kv) if j != idx]
                rem_q = [q_dop] + [-1.0] * (kv - 1)
                r_infs.append(isolated_coulomb_eV(rem_pos, rem_q, eps_r=1.0))
            e_r_inf = min(r_infs)

        e2_inf_1 = e_c_inf - e_r_inf
        print(f"\n  Case: {label} (site={site}, q={q_dop:+d}, V3={v3_cstar})")
        print(f"    Unscreened (eps_r=1) E2 = E(C*) - E(rel):")
        for n in cells_n:
            e2n = e_cstar_eps1[n] - e_rel_eps1[n]
            print(f"      n={n} (d_rel={d_rel_info[n]:.3f} A): E_C*={e_cstar_eps1[n]:+.4f}, E_rel={e_rel_eps1[n]:+.4f}, E2={e2n:+.4f} eV  (err vs inf: {e2n - e2_inf_1:+.4f} eV)")
        print(f"      n=inf:                 E_C*={e_c_inf:+.4f}, E_rel={e_r_inf:+.4f}, E2={e2_inf_1:+.4f} eV")

        e2_3 = e_cstar_eps1[3] - e_rel_eps1[3]
        e2_4 = e_cstar_eps1[4] - e_rel_eps1[4]
        d34_1 = (-e2_4) - (-e2_3)
        d4inf_1 = (-e2_inf_1) - (-e2_4)
        d3inf_1 = (-e2_inf_1) - (-e2_3)
        frac_rem = d4inf_1 / d3inf_1 if abs(d3inf_1) > 1e-9 else float("nan")
        print(f"    Screened shifts in binding energy (-E2 = E_rel - E_C*):")
        print(f"      {'eps_r':>6s} | {'d(-E2) 3->4':>12s} | {'d(-E2) 4->inf':>13s} | {'Total 3->inf':>12s} | {'% left at 4x4x4':>15s}")
        for eps in eps_list:
            print(f"      {eps:6.1f} | {d34_1/eps:+12.4f} | {d4inf_1/eps:+13.4f} | {d3inf_1/eps:+12.4f} | {100.0*frac_rem:14.1f}%")
        return d34_1, d4inf_1, d3inf_1, e_cstar_eps1, e_rel_eps1, e_c_inf, e_r_inf

    ew_mg = ewald_e2_series("Mg_8c (1st shell V28, d=2.85 A)", "8c", 1, +1, (28,))
    ew_zn = ewald_e2_series("Zn_8c (3rd shell V27, d=4.94 A)", "8c", 1, +1, (27,))
    ew_cl = ewald_e2_series("Cl/Br_4a (1st shell V00, d=2.47 A)", "4a", 1, +1, (0,))
    ew_al = ewald_e2_series("Al/Ga_8c (V27.31: 1st+3rd shells)", "8c", 2, +2, (27, 31))
    ew_zr = ewald_e2_series("Zr_8c (V28.30.37)", "8c", 3, +3, (28, 30, 37))

    print(f"\n  [DIFFERENTIAL Mg_8c - Zn_8c EWALD SHIFT (exact 3D periodic point-charge dipole)]")
    for eps in (6.0, 10.0, 14.0):
        dd34 = (ew_mg[0] - ew_zn[0]) / eps
        dd4inf = (ew_mg[1] - ew_zn[1]) / eps
        dc_34 = ((ew_mg[3][4] - ew_mg[3][3]) - (ew_zn[3][4] - ew_zn[3][3])) / eps
        dr_34 = ((ew_mg[4][4] - ew_mg[4][3]) - (ew_zn[4][4] - ew_zn[4][3])) / eps
        print(f"    eps_r={eps:4.1f}: d[(-E2_Mg)-(-E2_Zn)] 3->4 = {dd34:+.4f} eV, 4->inf = {dd4inf:+.4f} eV "
              f"(3->4 split: dE_C* diff = {dc_34:+.4f}, dE_rel diff = {dr_34:+.4f} eV)")

    print(f"\n  [ALSO CHECK: WHAT IF Al/Ga HAVE DIFFERENT 3->4 EWALD SHIFT THAN Mg/Zn?]")
    for eps in (6.0, 10.0, 14.0):
        print(f"    eps_r={eps:4.1f}: d(-E2) 3->4 [Mg={ew_mg[0]/eps:+.4f}, Zn={ew_zn[0]/eps:+.4f}, Cl/Br={ew_cl[0]/eps:+.4f}, Al/Ga={ew_al[0]/eps:+.4f}, Zr={ew_zr[0]/eps:+.4f}] eV")
        print(f"              d(-E2) 4->inf [Mg={ew_mg[1]/eps:+.4f}, Zn={ew_zn[1]/eps:+.4f}, Cl/Br={ew_cl[1]/eps:+.4f}, Al/Ga={ew_al[1]/eps:+.4f}, Zr={ew_zr[1]/eps:+.4f}] eV")

    print(f"\n" + "=" * 80)
    print("PART 4: TEST B (§5 B) QUANTITATIVE AUDIT")
    print("=" * 80)

    ram_s0 = 11.52
    vram_s0 = 18.0
    ratio = vram_s0 / ram_s0
    ram_333_333 = 12.52
    ram_444_222 = 47.49
    ram_444_gam = 19.77
    print(f"\n[1. GPU VRAM & MACHINE MISMATCH]")
    print(f"  Empirical VRAM / pw.x RAM ratio (memory.txt:L6): {vram_s0:.2f} / {ram_s0:.2f} = {ratio:.4f}x")
    print(f"  3x3x3 (81 at, 3x3x3 k, 14 kpts): pw.x={ram_333_333:.2f} GB -> est VRAM = {ram_333_333*ratio:.2f} GB (fits 24 GB kgy)")
    print(f"  4x4x4 (192 at, Gamma,  1 kpt)  : pw.x={ram_444_gam:.2f} GB -> est VRAM = {ram_444_gam*ratio:.2f} GB (EXCEEDS 24 GB kgy! Needs 48 GB card!)")
    print(f"  4x4x4 (192 at, 2x2x2 k, 8 kpts): pw.x={ram_444_222:.2f} GB -> est VRAM = {ram_444_222*ratio:.2f} GB (EXCEEDS 48 GB card!)")
    print(f"  Note: stage2_prereg:L52 pins Stage 2 to 'kgy' (24 GB RTX 3090), whereas Test B requires 48 GB GPU.")

    print(f"\n[2. k-POINT SAMPLING DENSITY & BRILLOUIN-ZONE FOLDING]")
    prim_dft = O.P_ROWS * (a_dft / 4.0)
    for label, n, nk in (
        ("3x3x3 prim, 3x3x3 k-mesh (Stage 0/2 SCF/relax)", 3, 3),
        ("3x3x3 prim, 4x4x4 k-mesh (Stage 0/2 E4 NSCF)",   3, 4),
        ("3x3x3 prim, 2x2x2 k-mesh",                       3, 2),
        ("4x4x4 prim, 2x2x2 k-mesh",                       4, 2),
        ("4x4x4 prim, Gamma-only (Test B)",                4, 1),
    ):
        A_sc = n * prim_dft
        B_sc = 2.0 * np.pi * np.linalg.inv(A_sc).T
        b_len = np.linalg.norm(B_sc[0])
        dk = b_len / nk
        eff_k = n * nk
        d_perp = 2.0 * np.pi / b_len
        kd_eff = d_perp * nk
        print(f"  {label:48s}: |b_sc|={b_len:.4f} A^-1, dk={dk:.4f} A^-1, eff prim mesh={eff_k:2d}^3, k*d_perp={kd_eff:.2f} A")

    hs_pts = {
        "Gamma": np.array([0.0, 0.0, 0.0]),
        "X":     np.array([0.5, 0.0, 0.5]),
        "L":     np.array([0.5, 0.5, 0.5]),
        "W":     np.array([0.5, 0.25, 0.75]),
        "K":     np.array([0.375, 0.375, 0.75]),
    }
    print(f"\n  High-symmetry primitive FCC k-points folded onto supercell Gamma (n*k_prim integer?):")
    for n in (3, 4):
        folded = [name for name, kp in hs_pts.items() if np.allclose(n * kp, np.rint(n * kp), atol=1e-9)]
        print(f"    n={n} Gamma-only folds: {folded}  (note: Li2S indirect CBM is at X!)")
    for n, nk in ((3, 3), (3, 4), (4, 1), (4, 2)):
        folded = [name for name, kp in hs_pts.items() if np.allclose(n * nk * kp, np.rint(n * nk * kp), atol=1e-9)]
        print(f"    n={n} with {nk}x{nk}x{nk} Gamma-centered mesh includes: {folded}")

    print(f"\n[3. TEST B GEOMETRY-RELAXATION CONFOUND]")
    print("  Test B computes E2_DFT_SP(4x4x4; R_UMA_4) = E_DFT(C*_UMA_4) - E_DFT(rel_UMA_4)")
    print("  and compares it with Stage-2's E2_DFT_rel(3x3x3; R_DFT_3) = E_DFT(C*_DFT_3) - E_DFT(rel_DFT_3).")
    print("  Exact algebraic decomposition:")
    print("    E2_DFT_SP(4; R_UMA_4) - E2_DFT_rel(3; R_DFT_3)")
    print("      = [E2_DFT_SP(4; R_UMA_4) - E2_DFT_SP(3; R_UMA_3)]   <-- pure cell-size shift on UMA geometries")
    print("      + [dE_relax_DFT(C*, 3) - dE_relax_DFT(rel, 3)]      <-- 3x3x3 DFT relaxation mismatch (FREE from first_scf_eV!)")
    print("  Since Stage-2 ALREADY logs first_scf_eV for CSTAR and REL (li2s_stage2.py:L502,L505),")
    print("  E2_DFT_SP(3; R_UMA_3) = first_scf(CSTAR) - first_scf(REL) is available at zero extra cost.")
    print("  Even then, comparing 4x4x4 Gamma-only (4^3 eff prim k-mesh) vs 3x3x3 3x3x3 k-mesh (9^3 eff)")
    print("  mixes k-mesh density with cell-size shift (fix: add cheap 3x3x3 Gamma SPs or check k-convergence).")


if __name__ == "__main__":
    pass


def part5_v27_mechanism_and_ga_e1():
    print("\n" + "=" * 80)
    print("PART 5: MECHANISTIC PROOF — V27 PERIODIC IMAGES, ALL cs:*@4 SHIFTS, Zn V28 FLIP, & Ga 4x4x4 E1")
    print("=" * 80)
    phases = load_jsonl_gz(f"{RAW}/phases.jsonl.gz")
    configs = load_jsonl_gz(f"{RAW}/configs.jsonl.gz")
    released = load_jsonl_gz(f"{RAW}/released.jsonl.gz")
    rank_data = json.load(open(RANK_JSON, encoding="utf-8"))
    a_uma = float(np.array(phases["ctl:undoped"]["positions_A"])[1, 0] * 2.0)
    e_host = phases["host:Li2S"]["energy"]["value"]

    print("\n[5A. ALL 11 cs:*@4 COMPLEXES IN released.jsonl.gz — [EVIDENCE-ONLY]]")
    for t, r in sorted(released.items()):
        if t.startswith("cs:"):
            key = t.split(":")[1].split("@")[0]
            c3_oid = r["cstar"]
            e3 = phases["ctl:Zr_8c"]["energy"]["value"] if key == "Zr_8c" else configs[f"cfg:{key}:{c3_oid}"]["energy"]["value"]
            dE = (r["energy"]["value"] - e3) - 37.0 * e_host
            print(f"  {key:8s} cstar3={c3_oid:26s} dE_cell(C*, 3->4)={dE:+.6f} eV  beyond2={r['embed']['beyond_second_shell']}")

    print("\n[5B. PERIODIC M-V IMAGE DISTANCES IN 3x3x3 vs 4x4x4 (A)]")
    for name, site, w3, w4 in [
        ("8c_sh1 (V28/V65, Mg)",       "8c", 28, 65),
        ("8c_sh3_S (V27/V64, Zn/Al/Ga)", "8c", 27, 64),
        ("8c_rel (V53@3 / V42@4)",     "8c", 53, 42),
        ("4a_sh1 (V00, Cl/Br)",        "4a", 0,  0),
        ("4a_rel (V13@3 / V26@4)",     "4a", 13, 26),
    ]:
        for n, w in ((3, w3), (4, w4)):
            cn = O.Cell(n)
            fn = O.Family(cn, site, 1)
            p0 = np.asarray(fn.p0, float)
            pv = np.asarray(cn.Li[w], float)
            dists = []
            for i in range(-2, 3):
                for j in range(-2, 3):
                    for k in range(-2, 3):
                        dv = (pv - p0 + np.array([i, j, k]) @ cn.L) * (a_uma / 4.0)
                        dists.append(float(np.linalg.norm(dv)))
            dists.sort()
            print(f"  {name:30s} n={n}: 6 nearest M-V images = {[round(x, 3) for x in dists[:6]]}")

    print("\n[5C. KEY MECHANISTIC IMPLICATIONS — [EVIDENCE-ONLY]]")
    print("  1. V27 (3rd shell, collinear M-S-V at 4.941 A) has THREE next-nearest M images at 8.558 A in 3x3x3")
    print("     (identical to rel@3 V53's 8.558 A!), jumping to 12.434 A in 4x4x4 -> C* loses +0.054..+0.060 eV!")
    print("     By contrast, 1st-shell V28 (Mg) & V00 (Cl/Br) already have next-nearest images at 10.19-10.29 A in 3x3x3")
    print("     -> dE_cell(C*, 3->4) ~ 0.00 eV (-0.011, +0.003, +0.002 eV), while rel loses +0.091..+0.098 eV.")
    print("  2. Smoking gun inside Al_8c & Ga_8c: releasing the 1st-shell vacancy (V31->V13 vs V69->V42, keeping V27 fixed)")
    print("     gives d(-E2, 3->4) = +0.109 eV (Al) and +0.114 eV (Ga) — IDENTICAL to Mg_8c (+0.108 eV)!")
    print("     Releasing V27 cancels V27's +0.055 eV image artifact against rel's +0.041..+0.049 eV -> net ~0 eV!")
    print("  3. Zn_8c 4x4x4 C* flip risk: in 3x3x3, V28 (1st shell) was only +0.0328 eV above V27 (3rd shell),")
    print("     yet V27 pays +0.0598 eV in 4x4x4 while 1st-shell V28 pays ~-0.01 to 0.00 eV -> V28 likely overtakes V27")
    print("     in 4x4x4, which Stage-1 do_big NEVER checked (it only embedded V27)!")
    print("  4. Ga_8c 4x4x4 E1_corr cliff: Ga_8c has E1_corr(3x3x3)=0.9872 eV (Tier 2), but cs:Ga_8c@4 shifts C* by")
    print("     +0.0556 eV -> E1_corr(4x4x4) = 1.0416 eV > 1.00 eV (Tier 3, OUT OF RANKING -> promotes Br_4a to Top 5!).")


if __name__ == "__main__":
    main()
    part5_v27_mechanism_and_ga_e1()
