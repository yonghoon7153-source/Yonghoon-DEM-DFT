#!/usr/bin/env python3
"""
HA-1 Audit Script 3: Q9 (Amendment 1 A-F), Q5 (Controls 10), Q6 & Q7 (Stopping after Al/La)
- Sec 1: §7 A Vibrations: quantum harmonic f(nu, T), exact bias of unfilled vs 3N/(3N-3) fill
         vs BZ-integrated Debye+Einstein spectra on D_T, X_ours, and D*; 0.5 THz floor perverse bonus.
- Sec 2: §7 C Check 1 & W Budget: exact L84 verification, W error-slot collision bug (dead zone up to
         0.20 eV & dropped entropy uncertainty), and 3-way aggregation inconsistency.
- Sec 3: §7 E Check 8 (416-atom cell size): local-perturbation mismatch, 3-candidate selection bias,
         fail-open fallback, and exact dipole-dipole / elastic image sums for 1x1x1 (52), 2x1x1 (104), 2x2x2 (416).
- Sec 4: Q5 Control Gate 10 pass-region & bias counterexamples; Q7 non-monotonicity of {Al,Ga,In,Y,La}.
"""
import math
import numpy as np

KB = 8.617333262e-5         # eV / K
H_EV_THZ = 4.135667696e-3   # h * (1 THz) in eV


def section(title: str) -> None:
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def f_mode(nu_thz: np.ndarray, T: float) -> np.ndarray:
    """Quantum harmonic free energy per mode: kT * ln(2 sinh(h*nu / (2 kT)))."""
    nu = np.asarray(nu_thz, dtype=float)
    x = (H_EV_THZ * nu) / (2.0 * KB * T)
    # Use log(2*sinh(x)) = x + log(1 - exp(-2x)) for numerical stability
    return KB * T * (x + np.log(1.0 - np.exp(-2.0 * x)))


def audit_sec7a_vibrations() -> None:
    section("1. AMENDMENT 1 SEC 7A: VIBRATIONS (3N/(3N-3) FILL BIAS & 0.5 THz FLOOR PERVERSE BONUS)")
    print("--- (a) Quantum harmonic free energy per mode f(nu, T) in eV/mode ---")
    print(f"{'nu (THz)':>10s} | {'f(723 K)':>10s} | {'f(823 K)':>10s} | {'Bonus vs 2.0 THz (823 K)':>24s}")
    print("-" * 64)
    f2_823 = float(f_mode(2.0, 823.0))
    for nu in [0.2, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0, 8.0, 12.0, 17.0]:
        f7 = float(f_mode(nu, 723.0))
        f8 = float(f_mode(nu, 823.0))
        print(f"{nu:10.2f} | {f7:+10.4f} | {f8:+10.4f} | {f8 - f2_823:+24.4f}")

    print("\n--- (b) Perverse bonus for imaginary/soft modes clamped to 0.5 THz ---")
    for ref_nu in [1.5, 2.0, 3.0]:
        b7 = float(f_mode(0.5, 723.0) - f_mode(ref_nu, 723.0))
        b8 = float(f_mode(0.5, 823.0) - f_mode(ref_nu, 823.0))
        print(f"  Clamping 1 imaginary mode to 0.5 THz vs real {ref_nu:.1f} THz mode: "
              f"{b7:+.4f} eV/mode (723 K) | {b8:+.4f} eV/mode (823 K)")
        print(f"    -> 3 imaginary modes in M_P (0 in M_Li) gives spurious {3*b8:+.4f} eV shift at 823 K!")

    print("\n--- (c) Exact mode-count & acoustic-vs-optical bias: Unfilled vs 3N/(3N-3) vs BZ-integrated ---")
    # Build realistic Debye-acoustic + Einstein-optical phonon models for:
    #   Li2S (96-atom 2x2x2 supercell, 32 fu, a_sc=11.42 A): acoustic up to 4.5 THz, Li/S optical 5-13 THz
    #   beta-Li3PS4 (128-atom 1x2x2 supercell, 16 fu, L~13 A): acoustic up to 2.8 THz, Li 3-10 THz, PS4 bend/stretch 6-17.5 THz
    #   Li7PS6 (56-atom 4-fu cell, a=10.0 A): acoustic up to 2.2 THz, soft Li 1.5-8 THz, PS4 6-17.5 THz
    #   M_P (54-atom 4-fu cell, 3+) & M_Li (50-atom 4-fu cell, 3+): same argyrodite lattice, M_P has 3 PS4 + 1 MS4 + 26 Li,
    #     M_Li has 4 PS4 + 21 Li (so M_P has 1 fewer stiff PS4 (~15-17 THz) and 5 more soft Li (~2-7 THz)!)
    # Compare Gamma-only sampling on the EXACT supercell (dropping 3 q=0 modes) vs 4x4x4 q-mesh BZ integration!
    def simulate_crystal(name, n_atoms, n_fu, v_sound_ratio, nu_deb_max, opt_freqs):
        """
        Model 3 acoustic branches on a 3D cubic BZ with Debye dispersion nu(q) = nu_deb_max * |q|/q_max
        plus (3*n_atoms - 3) optical modes at Gamma, and exact dispersionless optical branches on a 4x4x4 q-mesh.
        At Gamma (1x1x1 q-mesh): the 3 acoustic modes sit at q=0 (nu=0, dropped!); the remaining 3*n_atoms - 3
        modes are the optical + folded zone-boundary acoustic modes of the supercell.
        On an MxMxM q-mesh (true thermodynamic limit): the 3 acoustic branches have 3*M^3 modes (only 3 at q=0
        are dropped -> 3/(3*n_atoms*M^3) negligible!), giving the EXACT BZ-integrated acoustic contribution!
        Wait: the supercell already folded M_sc^3 primitive cells into 1 supercell; here the 3 missing modes
        at supercell Gamma represent the volume element around q=0 of width (2*pi/L_sc) where nu(q) in [0, nu_ac_edge]!
        For a supercell of size L_sc, the 3 modes missing at supercell Gamma span q in [-pi/L, pi/L]^3
        with Debye cutoff nu_edge ~ (c_s / (2*L_sc)) * (6/pi)^(1/3) ~ 0.6 - 1.5 THz!
        """
        # Exact acoustic contribution of the 3 lowest branches inside the supercell 1st BZ (averaged over 16x16x16 q-grid)
        q1d = (np.arange(16) + 0.5) / 16.0 - 0.5  # shifted grid avoiding q=0
        qx, qy, qz = np.meshgrid(q1d, q1d, q1d, indexing="ij")
        qnorm = np.sqrt(qx**2 + qy**2 + qz**2)
        qnorm_max = np.sqrt(3) * 0.5
        # 3 polarizations (2 transverse at 0.65 * nu_edge, 1 longitudinal at 1.0 * nu_edge)
        nu_t = 0.65 * nu_deb_max * (qnorm / qnorm_max) * v_sound_ratio
        nu_l = 1.00 * nu_deb_max * (qnorm / qnorm_max) * v_sound_ratio
        # Exact BZ average of the 3 supercell acoustic modes (per supercell)
        res = {}
        for T in (723.0, 823.0):
            f_ac_3 = float(2.0 * np.mean(f_mode(nu_t, T)) + 1.0 * np.mean(f_mode(nu_l, T)))
            f_opt_all = float(np.sum(f_mode(opt_freqs, T)))
            assert len(opt_freqs) == 3 * n_atoms - 3
            F_true = f_ac_3 + f_opt_all
            F_unfilled = f_opt_all
            F_filled = f_opt_all * (3.0 * n_atoms) / (3.0 * n_atoms - 3.0)
            res[T] = {
                "F_true": F_true, "F_unfilled": F_unfilled, "F_filled": F_filled,
                "f_ac_per_mode": f_ac_3 / 3.0, "f_bar_per_mode": f_opt_all / (3.0 * n_atoms - 3.0),
                "n_atoms": n_atoms, "n_fu": n_fu,
            }
        return res

    rng = np.random.default_rng(123)
    # Construct physically realistic (3N-3) non-zero Gamma mode spectra (in THz)
    # Li2S (96 atoms, 32 fu, L~11.4 A): strong Li-S optical modes 4-13 THz, folded acoustic 1.8-4.5 THz
    opt_li2s = np.concatenate([
        np.linspace(1.8, 4.5, 45),   # folded acoustic / low S
        np.linspace(4.5, 9.5, 140),  # S/Li modes
        np.linspace(9.5, 13.5, 100), # high Li modes
    ])  # 285 = 3*96 - 3
    # beta-Li3PS4 (128 atoms, 16 fu, L~13 A): 16 PS4 (16*9=144 internal modes 5.5-17.5 THz), Li & librations 1.5-10 THz
    opt_lps = np.concatenate([
        np.linspace(1.5, 3.5, 45),   # folded acoustic / PS4 translations
        np.linspace(3.5, 8.5, 192),  # Li modes + PS4 bend/libration
        np.linspace(11.5, 17.5, 144),# PS4 stretch
    ])  # 381 = 3*128 - 3
    # Li7PS6 (56 atoms, 4 fu, L~10 A): 4 PS4 (36 stretch), 28 soft Li (1.2-9 THz), free S
    opt_li7 = np.concatenate([
        np.linspace(1.2, 3.0, 27),
        np.linspace(3.0, 8.5, 102),
        np.linspace(11.5, 17.2, 36),
    ])  # 165 = 3*56 - 3
    # M_P (54 atoms, 3+, 4 fu, L~10 A): 3 PS4 (27 stretch), 1 MS4 (9 med-high 6-11 THz), 26 Li (1.2-8.5 THz)
    opt_mp = np.concatenate([
        np.linspace(1.2, 3.0, 27),
        np.linspace(3.0, 8.5, 96),
        np.linspace(6.5, 10.5, 9),
        np.linspace(11.5, 17.2, 27),
    ])  # 159 = 3*54 - 3
    # M_Li (50 atoms, 3+, 4 fu, L~10 A): 4 PS4 (36 stretch), 21 Li (1.3-8.5 THz)
    opt_mli = np.concatenate([
        np.linspace(1.3, 3.0, 24),
        np.linspace(3.0, 8.5, 87),
        np.linspace(11.5, 17.2, 36),
    ])  # 147 = 3*50 - 3

    crystals = {
        "Li2S":   simulate_crystal("Li2S",   96, 32, 1.0, 2.2, opt_li2s),
        "Li3PS4": simulate_crystal("Li3PS4", 128, 16, 1.0, 1.5, opt_lps),
        "Li7PS6": simulate_crystal("Li7PS6", 56,  4, 1.0, 1.2, opt_li7),
        "M_P":    simulate_crystal("M_P",    54,  4, 1.0, 1.2, opt_mp),
        "M_Li":   simulate_crystal("M_Li",   50,  4, 1.0, 1.2, opt_mli),
    }

    print(f"{'Phase (N atoms, fu)':22s} | {'f_ac/mode':>9s} | {'f_bar/mode':>10s} | {'3*(f_bar-f_ac)':>14s} | {'Dropped/fu':>10s}")
    print("-" * 76)
    for k, d in crystals.items():
        c = d[823.0]
        lbl = f"{k} ({c['n_atoms']}, {c['n_fu']} fu)"
        print(f"{lbl:22s} | {c['f_ac_per_mode']:+9.4f} | "
              f"{c['f_bar_per_mode']:+10.4f} | {3*(c['f_bar_per_mode']-c['f_ac_per_mode']):+14.4f} | {3.0/c['n_fu']:10.4f}")

    # Evaluate reactions X_ours, D_T, and D* = D_T - 2*X_ours (vib part) at 723 K and 823 K!
    for T in (723.0, 823.0):
        print(f"\n  Reaction vibrational free energy bias at T = {T:.0f} K (eV):")
        def rxn_vals(mode_key):
            F_li2s = crystals["Li2S"][T][mode_key] / 32.0
            F_lps = crystals["Li3PS4"][T][mode_key] / 16.0
            F_li7 = crystals["Li7PS6"][T][mode_key] / 4.0
            F_mp = crystals["M_P"][T][mode_key]
            F_mli = crystals["M_Li"][T][mode_key]
            X_vib = F_li7 - F_lps - 2.0 * F_li2s
            D_vib = F_mp + F_lps - F_mli - 4.0 * F_li2s
            Dstar_vib = D_vib - 2.0 * X_vib  # = F_mp + 3 F_lps - F_mli - 2 F_li7
            return X_vib, D_vib, Dstar_vib

        X_tr, D_tr, Ds_tr = rxn_vals("F_true")
        X_un, D_un, Ds_un = rxn_vals("F_unfilled")
        X_fi, D_fi, Ds_fi = rxn_vals("F_filled")
        print(f"    {'Quantity':24s} | {'True BZ':>9s} | {'Unfilled':>9s} (err)     | {'3N/(3N-3)':>9s} (err)")
        print("    " + "-" * 72)
        for lbl, tr, un, fi in [
            ("X_ours (Li7PS6 gauge)", X_tr, X_un, X_fi),
            ("D_T (M_Li+4Li2S->M_P)", D_tr, D_un, D_fi),
            ("D* vib (D_T - 2*X_ours)", Ds_tr, Ds_un, Ds_fi),
        ]:
            print(f"    {lbl:24s} | {tr:+9.4f} | {un:+9.4f} ({un-tr:+.4f}) | {fi:+9.4f} ({fi-tr:+.4f})")
        print(f"    Note: Dropped-mode count imbalance in X_ours = 3/4 - 3/16 - 6/32 = +0.375 modes/fu!")
        print(f"          Dropped-mode count imbalance in D_T    = (3 + 3/16) - (3 + 12/32) = -0.1875 modes!")
        print(f"          Dropped-mode count imbalance in D*     = (3 + 9/16) - (3 + 6/4) = -0.9375 modes!")


def audit_sec7c_w_budget() -> None:
    section("2. AMENDMENT 1 SEC 7C: W BUDGET VERIFICATION & ERROR-SLOT COLLISION BUG")
    slots = [
        ("배치 (conf entropy, L65 +/-0.20)", 0.20),
        ("눈금 (Kam digitizing + r2SCAN)",   0.12),
        ("진동의 남은 몫 (vib residual)",     0.10),
        ("S/Cl 섞임 (S/Cl disorder)",        0.10),
        ("셀 크기 (cell size)",              0.10),
        ("DFT 설정과 찾기 (DFT + search!)",  0.05),
        ("고온꼴과 열팽창 (highT + thermal)", 0.05),
    ]
    ss_base = sum(v**2 for _, v in slots)
    W0 = math.sqrt(ss_base)
    print(f"Baseline L84 quadrature W0 = sqrt({ss_base:.4f}) = {W0:.6f} eV (card: 0.30 eV)")
    for name, v in slots:
        print(f"  {name:36s}: {v:.2f} (v^2 = {v**2:.4f})")

    print("\nError-slot collision in §7 C: replaces 0.20^2 (conf ENTROPY!) with max(0.20, sqrt(gap_P^2+gap_Li^2))^2")
    print("instead of keeping entropy 0.20^2 intact and adding search gaps in quadrature (or replacing 0.05^2):")
    print(f"{'gap_P':>6s} | {'gap_Li':>6s} | {'rss_gap':>7s} | {'W_§7C':>7s} | {'W_quad_add':>10s} | "
          f"{'W_rep0.05':>9s} | {'Underest(add)':>13s} | {'Stop(>0.50)?'}")
    print("-" * 92)
    ss_other_020 = ss_base - 0.20**2  # 0.0494
    ss_other_005 = ss_base - 0.05**2  # 0.0869
    for gp, gl in [(0.00, 0.00), (0.10, 0.10), (0.14, 0.14), (0.18, 0.08),
                   (0.20, 0.15), (0.25, 0.25), (0.30, 0.30), (0.35, 0.25)]:
        rss = math.hypot(gp, gl)
        w_7c = math.sqrt(ss_other_020 + max(0.20, rss)**2)
        w_add = math.sqrt(ss_base + rss**2)
        w_r05 = math.sqrt(ss_other_005 + max(0.05, rss)**2)
        stop_str = f"§7C:{w_7c>0.50!s:5s} / Quad:{w_add>0.50!s:5s}"
        print(f"{gp:6.2f} | {gl:6.2f} | {rss:7.4f} | {w_7c:7.4f} | {w_add:10.4f} | "
              f"{w_r05:9.4f} | {w_7c - w_add:+13.4f} | {stop_str}")

    print("\n3-way W aggregation inconsistency across Card + Amendment 1:")
    print("  (1) L84 baseline: quadrature sqrt(sum sigma_i^2) = 0.299 eV")
    print("  (2) L219 (Gates 6-2 and 9): LINEAR addition ('그대로 더한다') on top of W!")
    print("  (3) §7 C (Check 1): max-replacement of WRONG 0.20 slot (dead zone up to rss_gap=0.20 eV!).")


def audit_sec7e_cell_size() -> None:
    section("3. AMENDMENT 1 SEC 7E: CELL SIZE (52 -> 104 -> 416 ATOMS) & IMAGE INTERACTION SCALING")
    # Compute direct lattice dipole-dipole & 1/r^3 elastic image sums for:
    #   1x1x1 cubic (52 atoms, L = [1, 1, 1] * a)
    #   2x1x1 tetragonal (104 atoms, L = [2, 1, 1] * a)
    #   2x2x2 cubic (416 atoms, L = [2, 2, 2] * a)
    # Note: charge-neutral defect (q_net = 0) has NO 1/L monopole term.
    # Leading finite-size image terms:
    #   (i)  Isotropic elastic / scalar 1/r^3 interaction: S_iso = sum_{R != 0} (a / |R|)^3  (converges? Wait: 1/r^3 log-diverges
    #        unless screened; elastic dipole-dipole is traceless / quadrupolar-like ~ (3 cos^2 theta - 1)/r^3 or ~ 1/V!)
    #   (ii) Dipole-dipole interaction U_dd = (p^2 / (4 pi eps0 eps_r)) * [ (1/2) sum_{R!=0} (1 - 3 (p_hat.R_hat)^2)/R^3
    #        + (2 pi / (3 V)) ]  (conducting/tin-foil boundary vs spherical-shell summation!).
    #   Compute spherical-cutoff shell sum S_dip(p_hat; R_cut) = sum_{0 < |R| <= R_cut} (1 - 3 (p_hat.R_hat)^2) / |R|^3
    #   plus the depolarization term 4*pi/(3*V) (exact Makov-Payne / Leslie-Gillan neutral dipole formula:
    #   for cubic 1x1x1: S_dip(spherical) = 0 identically by cubic symmetry, leaving U_cubic = + (2 pi p^2)/(3 eps_r V)!
    #   For tetragonal 2x1x1: S_dip(spherical) != 0 and CHANGES SIGN between p || x (long) and p || y,z (short)!!)
    a = 10.0551  # Angstrom (L30)
    # 1 e*A dipole -> e^2 / (4 pi eps0) = 14.399645 eV*A; assume static dielectric eps_r = 10 (typical sulfide)
    ke = 14.399645
    eps_r = 10.0
    p_eA = 3.0  # e.g. M^{3+} displaced by ~1-1.5 A from 2 Li vacancies -> dipole p ~ 3 e*A

    def dipole_energy(L_mult, p_dir, Rmax=40):
        """
        Compute exact periodic dipole-dipole interaction (tin-foil / Ewald k->0 omitted vs vacuum sphere):
        In spherical summation (exact Ewald k!=0 + real space, with metallic/tin-foil BC, i.e. standard DFT periodic cell):
          E_int(p) = (p^2 / (2 eps_r)) * ke * [ sum_{0<|R|<=Rmax} (1 - 3 (p.R)^2 / R^2) / R^3  +  (4 pi / (3 V)) ]
        Wait: check sign! Two parallel dipoles aligned side-by-side (p perp R) REPEL (+1/R^3),
        head-to-tail (p || R) ATTRACT (-2/R^3). For cubic lattice in tin-foil (VASP/QE standard):
          sum_{sphere} (1 - 3 cos^2 theta)/R^3 = 0 by cubic symmetry, and tin-foil BC adds - (4 pi / (3 V))?
        Let's verify: in Makov & Payne (PRB 51, 4014 (1995), Eq. 15) for a neutral dipole in cubic cell with tin-foil BC:
          E_per - E_isol = - (2 pi p^2) / (3 eps_r V)  (ATTRACTIVE in tin-foil / metallic BC, since surface depolarization is shorted!).
        For non-cubic cell (2x1x1), spherical sum S_sph(p_hat) = sum_{0<|R|<=Rmax} (1 - 3 cos^2)/R^3 is NONZERO,
        giving E_per - E_isol = (ke * p^2 / (2 eps_r)) * [ S_sph(p_hat) - 4 pi / (3 V) ]!
        """
        Lx, Ly, Lz = [m * a for m in L_mult]
        V = Lx * Ly * Lz
        nx = int(Rmax * a / Lx) + 1
        ny = int(Rmax * a / Ly) + 1
        nz = int(Rmax * a / Lz) + 1
        ix = np.arange(-nx, nx + 1) * Lx
        iy = np.arange(-ny, ny + 1) * Ly
        iz = np.arange(-nz, nz + 1) * Lz
        X, Y, Z = np.meshgrid(ix, iy, iz, indexing="ij")
        R2 = X**2 + Y**2 + Z**2
        mask = (R2 > 1e-6) & (R2 <= (Rmax * a)**2)
        X, Y, Z, R2 = X[mask], Y[mask], Z[mask], R2[mask]
        R = np.sqrt(R2)
        p_hat = np.array(p_dir, dtype=float)
        p_hat /= np.linalg.norm(p_hat)
        cos_t = (p_hat[0] * X + p_hat[1] * Y + p_hat[2] * Z) / R
        S_sph = float(np.sum((1.0 - 3.0 * cos_t**2) / (R**3)))
        surf = -4.0 * math.pi / (3.0 * V)
        # Note: E_self_image = (1/2) * ke * p^2 / eps_r * (S_sph + surf)
        E_eV = 0.5 * (ke * p_eA**2 / eps_r) * (S_sph + surf)
        return S_sph * (a**3), surf * (a**3), E_eV

    print(f"Neutral defect dipole p = {p_eA:.1f} e*A, eps_r = {eps_r:.1f}, host a = {a:.4f} A (tin-foil / standard DFT BC):")
    print(f"{'Cell (atoms)':20s} | {'Dipole dir':>10s} | {'a^3*S_sph':>10s} | {'a^3*Surf':>10s} | {'E_img (eV)':>11s} | {'Fraction of 1x1x1'}")
    print("-" * 88)
    _, _, E_111 = dipole_energy((1, 1, 1), (1, 0, 0))
    for cname, L_m, dirs in [
        ("1x1x1 (52 at)",  (1, 1, 1), [("any [100]", (1, 0, 0))]),
        ("2x1x1 (104 at)", (2, 1, 1), [("p || x(2a)", (1, 0, 0)), ("p || y(a)", (0, 1, 0)), ("p || [111]", (1, 1, 1))]),
        ("2x2x2 (416 at)", (2, 2, 2), [("any [100]", (1, 0, 0))]),
    ]:
        for d_lbl, d_vec in dirs:
            s_sph, s_surf, e_ev = dipole_energy(L_m, d_vec)
            print(f"{cname:20s} | {d_lbl:>10s} | {s_sph:+10.4f} | {s_surf:+10.4f} | {e_ev:+11.4f} | {e_ev/E_111:+10.3f}")

    print("\nKEY GEOMETRIC FINDING FOR 104-ATOM (2x1x1) DFT CHECK (L191):")
    print("  - In 2x2x2 (416 at), cubic symmetry preserves S_sph = 0 and image error drops cleanly by 1/8 (87.5% removed).")
    print("  - In 2x1x1 (104 at), cubic symmetry BREAKS: S_sph != 0 with OPPOSITE signs for p||x vs p||y,z!")
    print("    * If dipole points along the SHORT axis (y or z, dist=a), E_img is LARGER in magnitude (+108% of 1x1x1!)"
          " or flips sign if p||x (long axis, +67% OPPOSITE SIGN!)!")
    print("    * Thus a 2x1x1 (104-atom) DFT cell is a DANGEROUS anisotropic proxy for 2x2x2 (416-atom) finite-size shift!")


def audit_q5_q7_controls_and_stopping() -> None:
    section("4. Q5 (CONTROL GATE 10) & Q7 (STOPPING RULE AFTER Al & La)")
    W0 = 0.30
    g823 = 0.115
    g723 = 0.06
    print("--- Q5: Control Gate 10 (L205) Pass Region ---")
    print("Pass conditions (L205):")
    print(f"  1) D*(Zn) not in Line 4/5 => D*(Zn) > -(W + 2g) = -{W0 + 2*g823:.2f} eV (823 K) / -{W0 + 2*g723:.2f} eV (723 K)")
    print(f"  2) D*(Ge) not in Line 1/2 => D*(Ge) < +W        = +{W0:.2f} eV")
    print("  3) D*(Zn) > D*(Ge)")
    print("\nConcrete large-bias / wrong-sign counterexamples that PASS Gate 10 (at W=0.30, 823 K):")
    cases = [
        ("True unbiased (Zn=+0.15, Ge=-0.35)",           +0.15, -0.35),
        ("Massive -0.60 eV systematic bias (toward P!)", -0.45, -0.95),
        ("Massive +0.60 eV systematic bias (toward Li!)",+0.75, +0.25),
        ("WRONG SIGN on Zn (-0.50 eV!), Ge=-0.55 eV",    -0.50, -0.55),
        ("WRONG SIGN on Ge (+0.28 eV!), Zn=+0.29 eV",    +0.29, +0.28),
        ("Pure noise near 0 (Zn=+0.01, Ge=-0.01)",       +0.01, -0.01),
    ]
    for desc, dz, dg in cases:
        ok = (dz > -(W0 + 2 * g823)) and (dg < W0) and (dz > dg)
        print(f"  {desc:48s}: Zn={dz:+.2f}, Ge={dg:+.2f} -> PASS={ok}")
    print(f"\nPerverse W-expansion effect: if W inflates to 0.45 eV (via 6-2 / 9 / 7C),")
    print(f"  Gate 10 widens to D*(Zn) > -{0.45 + 2*g823:.2f} eV and D*(Ge) < +0.45 eV (1.13 eV dead band!).")

    print("\n--- Q7: Non-Monotonicity of {Al, Ga, In, Y, La} vs Stopping Rule (L226, L268) ---")
    # Shannon ionic radii (Angstrom), valence electron configuration, and size mismatch to P5+ (r_IV=0.17) and Li+ (r_IV=0.59)
    r_P4 = 0.17
    r_Li4 = 0.59
    ions = [
        ("Al3+", "2p6 (hard acid)",     0.39, 0.535, "ionic / hard"),
        ("Ga3+", "3d10 (thiophilic!)",  0.47, 0.620, "strong covalent tet GaS4"),
        ("In3+", "4d10 (thiophilic)",   0.62, 0.800, "covalent tet InS4; ~Li+ size!"),
        ("Y3+",  "4p6/d0 (hard acid)",  0.75, 0.900, "prefers 6-coord YS6 (no tet LiYS2)"),
        ("La3+", "5p6/d0 (hard acid)",  0.90, 1.032, "prefers 6-8 coord (no tet LiLaS2)"),
    ]
    print(f"{'Ion':>5s} | {'Shell':20s} | {'r_IV':>5s} | {'r_VI':>5s} | {'|r_IV-r_P|':>10s} | {'|r_IV-r_Li|':>11s} | Sulfide chemistry")
    print("-" * 98)
    for ion, sh, r4, r6, chem in ions:
        print(f"{ion:>5s} | {sh:20s} | {r4:5.2f} | {r6:5.3f} | {abs(r4-r_P4):10.2f} | {abs(r4-r_Li4):11.2f} | {chem}")
    print("\nWhy stopping when Al and La both fall in Line 3 (-0.53, +0.30) [width 0.83 eV!] is scientifically invalid:")
    print("  1. Two-site mismatch is NON-MONOTONIC: |r_IV - r(Li+)| has a deep interior minimum at In3+ (0.03 A)")
    print("     and Ga3+ (0.12 A), while Al3+ (-0.20 A) and La3+ (+0.31 A) are both mismatched to Li+!")
    print("  2. Electronic-shell discontinuity (HSAB): Ga3+ (3d10) and In3+ (4d10) have filled shallow d-shells")
    print("     with strong covalent d-p/sp3 tetrahedral thiophilicity (GaS4) that Al3+ (2p6 hard acid) lacks.")
    print("  3. Concrete scenario: Al3+ = -0.35 eV (Line 3) and La3+ = +0.20 eV (Line 3) trigger STOP (L226),")
    print("     MISSING Ga3+ = -0.65 eV cleanly inside Line 4 (decisive P-site preference in P-site formula)!")


if __name__ == "__main__":
    audit_sec7a_vibrations()
    audit_sec7c_w_budget()
    audit_sec7e_cell_size()
    audit_q5_q7_controls_and_stopping()
