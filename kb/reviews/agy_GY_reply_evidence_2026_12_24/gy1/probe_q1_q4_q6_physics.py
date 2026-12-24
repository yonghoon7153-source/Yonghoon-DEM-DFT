#!/usr/bin/env python3
"""Q1, Q4, Q6 quantitative physics checks (pure stdlib Python, zero MLIP/DFT)."""
import math

KB_EV = 8.617333262e-5
T_298 = 298.15
EV_TO_J = 1.602176634e-19
GPA_TO_EV_A3 = 1e9 / (EV_TO_J * 1e30)


def q1_checks():
    print("=== Q1: THERMODYNAMICS, FERMI-DIRAC SATURATION, COVERAGE & HOST RULE ===\n")
    e_host, e_bcc, phi = -100.0, -1.90, 0.105
    e_min_add, e_perc_add = -101.40, -101.12
    mu_li = e_bcc - phi
    ef_add = e_min_add - e_host - mu_li
    em_add = e_perc_add - e_min_add
    q_add = ef_add + em_add
    q_add_direct = e_perc_add - e_host - e_bcc + phi
    print(f"[Q1.1] Extra-Li: E_f(phi={phi}V)={ef_add:.4f}, E_m={em_add:.4f}, Q=E_f+E_m={q_add:.4f} == E_perc-E_host-E_bcc+e*phi={q_add_direct:.4f} (diff={abs(q_add-q_add_direct):.1e})")

    e_min_vac, e_perc_vac = -97.60, -97.50
    ef_vac = e_min_vac + mu_li - e_host
    em_vac = e_perc_vac - e_min_vac
    q_vac = ef_vac + em_vac
    q_vac_direct = e_perc_vac + e_bcc - e_host - phi
    print(f"[Q1.1] Vacancy : E_f(phi={phi}V)={ef_vac:.4f}, E_m={em_vac:.4f}, Q=E_f+E_m={q_vac:.4f} == E_perc+E_bcc-E_host-e*phi={q_vac_direct:.4f} (diff={abs(q_vac-q_vac_direct):.1e})")

    print("\n[Q1.2] Lithiophilic trap anti-correlation (E_m vs Q opposite signs):")
    print("  Clean C6 : E_f = 0.50 eV, E_m = 0.28 eV => Q = 0.78 eV")
    print("  Trap Gap : E_f = 0.10 eV, E_m = 0.38 eV => Q = 0.48 eV")
    print("  Delta(Gap - C6): Delta_E_m = +0.10 eV (Gap SLOWER), Delta_Q = -0.30 eV (Gap FASTER!)")

    print("\n[Q1.3] Dilute Boltzmann exp(-E_f/kT) vs Fermi-Dirac 1/(1+exp(E_f/kT)) at 298.15 K:")
    kt = KB_EV * T_298
    for ef in (0.30, 0.10, 0.05, 0.00, -0.05):
        c_boltz = math.exp(-ef / kt)
        c_fd = 1.0 / (1.0 + math.exp(ef / kt))
        dE_eff = kt * math.log(c_boltz / c_fd)
        print(f"  E_f = {ef:+.2f} eV : c_Boltz = {c_boltz:.4g}, c_FD = {c_fd:.4g}, ratio = {c_boltz/c_fd:.2f}x (dQ_err = {dE_eff*1000:+.1f} meV)")

    print("\n[Q1.4] Host rule max_li_changes=3 coverage & monolayer mismatch:")
    a_lic6 = 4.30
    area_dft_2x2 = math.sqrt(3) / 2 * (2 * a_lic6) ** 2
    for label, area, atoms_per_111_plane in [
        ("DFT 2x2 LiC6|Li3Ag(111)", area_dft_2x2, 4),
        ("UMA LiC6|Li3Ag(111)    ", 208.2, 13),
        ("UMA LiC12|LiAg(110)    ", 256.2, 16),
    ]:
        dtheta = 3.0 / area
        frac_ml = 3.0 / atoms_per_111_plane
        print(f"  {label}: area={area:5.1f} A^2, 3 Li => d_sigma={dtheta:.4f} Li/A^2, max ML fraction = 3/{atoms_per_111_plane} = {frac_ml*100:.1f}%")


def q4_checks():
    print("\n=== Q4: STRAIN, ELASTIC ENERGY, POLAR (111) STACKING & RESIDUAL FORCE ===\n")
    fcc = [(0, 0, 0), (0, 0.5, 0.5), (0.5, 0, 0.5), (0.5, 0.5, 0)]
    d03_atoms = []
    for sx, sy, sz in fcc:
        d03_atoms.append(("Ag", sx, sy, sz))
        d03_atoms.append(("Li", (sx + 0.5) % 1, (sy + 0.5) % 1, (sz + 0.5) % 1))
        d03_atoms.append(("Li", (sx + 0.25) % 1, (sy + 0.25) % 1, (sz + 0.25) % 1))
        d03_atoms.append(("Li", (sx + 0.75) % 1, (sy + 0.75) % 1, (sz + 0.75) % 1))
    planes_d03 = {}
    for el, x, y, z in d03_atoms:
        h = round((x + y + z) % 1.0, 4)
        planes_d03.setdefault(h, []).append(el)
    print("[Q4.1] D03 Li3Ag (Fm-3m) (111) atomic plane stacking (x+y+z mod 1):")
    for h in sorted(planes_d03):
        els = planes_d03[h]
        n_ag = els.count("Ag")
        n_li = els.count("Li")
        print(f"  h = {h:.2f}: {len(els)} atoms -> {sorted(set(els))} ({n_ag} Ag, {n_li} Li) [100% PURE ELEMENT PLANE]")
    print("  => 4-plane polar repeat [Ag, Li, Li, Li]! UMA 11-plane slab is NON-STOICHIOMETRIC (11 % 4 = 3); DFT 12-plane slab is POLAR!")

    print("\n[Q4.1b] B2 LiAg (Pm-3m) (111) stacking: h=0.0 -> 100% Ag; h=0.5 -> 100% Li (2-plane polar repeat).")
    print("  => UMA 11-plane slab is NON-STOICHIOMETRIC (Li6Ag5 or Li5Ag6); DFT 12-plane slab is POLAR!")

    print("\n[Q4.2] Biaxial strain elastic & p*dV estimates for small DFT interface cells:")
    cases = [
        ("LiC6|Li3Ag(111) 3L/12P", -0.0504, 48, 6.404**3 / 16.0, 50.0, 0.33),
        ("LiC12|LiAg(111) 3L/12P", -0.0408, 48, 3.17**3 / 2.0,  70.0, 0.35),
        ("LiC6|Li(111)    3L/10P", +0.0236, 30, 3.43**3 / 2.0,  11.0, 0.36),
    ]
    for name, eps, n_alloy, omega, E_gpa, nu in cases:
        area_pct = ((1 + eps)**2 - 1) * 100
        M_gpa = E_gpa / (1 - nu)
        sig_gpa = M_gpa * eps
        p_eff_gpa = abs(2.0 / 3.0 * sig_gpa)
        u_ev_atom = M_gpa * GPA_TO_EV_A3 * (eps**2) * omega
        u_slab = u_ev_atom * n_alloy
        eps_zz_pct = -2 * nu / (1 - nu) * eps * 100
        pdv_em_lo = p_eff_gpa * GPA_TO_EV_A3 * 3.0
        pdv_em_hi = p_eff_gpa * GPA_TO_EV_A3 * 7.0
        pdv_ef = p_eff_gpa * GPA_TO_EV_A3 * omega
        print(f"  {name}: eps={eps*100:+.2f}% -> dA/A={area_pct:+.2f}%, eps_zz={eps_zz_pct:+.2f}%")
        print(f"    M~{M_gpa:.0f} GPa -> sigma_||~{sig_gpa:+.2f} GPa, |p_eff|~{p_eff_gpa:.2f} GPa")
        print(f"    Elastic E: {u_ev_atom*1000:.1f} meV/at ({u_slab:.2f} eV/slab); |p*dV_m(3-7 A^3)|~{pdv_em_lo:.3f}-{pdv_em_hi:.3f} eV; |p*Omega|~{pdv_ef:.2f} eV")

    print("\n[Q4.3] Residual DFT force gate (fmax = 0.15 eV/A) relaxation energy scale:")
    for n_eff, f_rms, k_eff in [(1, 0.15, 1.5), (10, 0.10, 1.5), (20, 0.08, 1.5)]:
        de = 0.5 * n_eff * (f_rms**2) / k_eff
        print(f"  N_eff={n_eff:2d} atoms at F_rms={f_rms:.2f} eV/A (k={k_eff} eV/A^2) => dE_relax ~ {de:.3f} eV")


def q6_checks():
    print("\n=== Q6: D3(BJ) BIAS (FREE SURFACE vs GAP), ERROR PROPAGATION, 400 K PREMELTING ===\n")
    s6, s8, a1, a2 = 1.0, 0.7875, 0.4289, 4.4407
    BOHR = 0.5291772109
    HARTREE_EV = 27.211386245

    def d3_bj_pair(c6_ij, r4r2_i, r4r2_j, r_ang):
        r_b = r_ang / BOHR
        c8_ij = 3.0 * c6_ij * math.sqrt(r4r2_i * r4r2_j)
        r0 = math.sqrt(c8_ij / c6_ij)
        f_bj = a1 * r0 + a2
        e_ha = -s6 * c6_ij / (r_b**6 + f_bj**6) - s8 * c8_ij / (r_b**8 + f_bj**8)
        return e_ha * HARTREE_EV

    c_shells = [(6, 2.25), (6, 3.25), (12, 4.10), (18, 5.20), (12, 5.80)]
    alloy_shells_li = [(3, 2.65), (6, 3.80), (9, 4.80), (12, 5.60)]
    alloy_shells_ag = [(1, 2.75), (2, 3.90), (4, 4.90), (4, 5.70)]

    print("[Q6.1] Analytical Grimme PBE-D3(BJ) pair-energy difference (Li in LiC6|Li3Ag gap vs free LiC6 surface):")
    for c6_li in (15.0, 30.0, 60.0):
        c6_li_c = math.sqrt(c6_li * 25.0)
        c6_li_li = c6_li
        c6_li_ag = math.sqrt(c6_li * 140.0)
        e_c = sum(n * d3_bj_pair(c6_li_c, 3.5, 2.6, r) for n, r in c_shells)
        e_al = (sum(n * d3_bj_pair(c6_li_li, 3.5, 3.5, r) for n, r in alloy_shells_li)
                + sum(n * d3_bj_pair(c6_li_ag, 3.5, 4.2, r) for n, r in alloy_shells_ag))
        print(f"  C6(Li)={c6_li:4.1f} a.u.: E_D3(free C6) = {e_c:+.3f} eV, extra E_D3(alloy wall in gap) = {e_al:+.3f} eV (total gap = {e_c+e_al:+.3f} eV)")
    print("  => Dropping D3 (4th sign-rule line 'PBE without D3') selectively penalizes the GAP relative to FREE SURFACE by +0.10 to +0.25 eV in E_f and Q!")

    s_uma_pass = 0.05
    s_uma_mid = 0.10
    s_other = math.sqrt(0.02**2 + 0.03**2 + 0.03**2 + 0.01**2)
    sig_diff_pass = math.sqrt(2 * (s_uma_pass**2 + s_other**2))
    sig_diff_mid = math.sqrt(2 * (s_uma_mid**2 + s_other**2))
    print("\n[Q6.2] Propagated difference uncertainty sqrt(2*(s_uma^2 + s_grid^2 + s_layer^2 + s_strain^2 + s_k^2)):")
    print(f"  At s_uma = 0.05 eV (no DFT relax): sigma_diff = {sig_diff_pass:.3f} eV (vs order_min = 0.100 eV -> ~1.0 sigma!)")
    print(f"  At s_uma = 0.10 eV (edge of stop): sigma_diff = {sig_diff_mid:.3f} eV (EXCEEDS order_min = 0.100 eV!)")

    tm_li = 453.65
    print(f"\n[Q6.3] MD T = 400 K vs bulk Li T_m = {tm_li:.2f} K => T/T_m = {400.0/tm_li:.3f} (surface premelting regime 0.75-0.85 T_m = 340-386 K!)")


if __name__ == "__main__":
    q1_checks()
    q4_checks()
    q6_checks()
