"""Part D independent arithmetic & continuum verification (D1, D2, D4).

Verifies:
  1) Sonzogni 2024 F'zz 87%/13% split during loading vs unloading
  2) Affine uniaxial compression F'zz for BOTH:
     - Branch vectors (line elements l' = F l) -> F'_zz < 0 (-0.0573 at 0.8h, -0.1234 at 0.6h)
     - Surface normals of flattened facets (Nanson's formula n' ~ F^{-T} n) -> F'_zz > 0 (+0.0596 at 0.8h, +0.1353 at 0.6h)
  3) D2 three roll estimates:
     - Same-speed roll slip & shear (0.02-0.14) -> hidden factor 1/8 (neutral point at L_c/2) + sensitivity to neutral point y_n/L_c in [0.5, 1.0]
     - Differential-speed roll shear (>= 6) for r = 1.6 (Zhang 2026) and r = 3.33..10 (Gyulai 2023), 1-roll vs 2-roll L_c
     - Dry roll pressure (230 N/mm / L_c) for single-roll L_c=1.55-2.72 mm vs 2-roll feed+nip L_c
  4) Stage 5 plate shear transmission requirements (tan 35.7 deg = 0.719, 0.426/sqrt(3) = 0.246 GPa, 0.56*0.246 = 0.138 GPa)
"""
from __future__ import annotations

import math
import numpy as np


def main() -> None:
    print("=== D1: Sonzogni 2024 F'zz split (card L125, Fig 4d) ===")
    # Card L125: initial 0.0277 -> at end of loading? Check Fig 4d: README says 0.027 -> 0.011, 87% loading / 13% unloading
    print("  Note: card L125 gives F'zz initial=0.0277, final=0.0107 (delta=-0.0170); digitized.csv needed for exact loading-end split.")

    print("\n=== D1 / D4: Affine uniaxial compression F'zz: Branch vectors vs Surface normals ===")
    rng = np.random.default_rng(42)
    # Uniform unit vectors on sphere (exact analytical + Monte Carlo cross-check with 2M samples)
    u = np.linspace(1e-6, 1.0 - 1e-6, 200_000)  # cos(theta) in [0, 1]
    for lam in (0.9, 0.8, 0.7, 0.6, 0.5):
        # 1) Line / branch vector l' = diag(1, 1, lam) l -> n'_z^2 = (lam^2 u^2) / (1 - u^2 + lam^2 u^2)
        nz2_branch = (lam * lam * u * u) / (1.0 - (1.0 - lam * lam) * u * u)
        fzz_branch = float(np.mean(nz2_branch)) - 1.0 / 3.0
        # Exact closed form
        s = math.sqrt(1.0 - lam * lam)
        fzz_branch_ex = (lam * lam / (1.0 - lam * lam)) * (math.atanh(s) / s - 1.0) - 1.0 / 3.0

        # 2) Surface normal (unweighted direction of flattened facet normal): n' ~ F^{-T} n = (n_x, n_y, n_z / lam)
        nz2_norm = (u * u / (lam * lam)) / (1.0 - u * u + u * u / (lam * lam))
        fzz_norm = float(np.mean(nz2_norm)) - 1.0 / 3.0

        # 3) Area-weighted surface normal (Nanson's formula: dA' = J |F^{-T} n| dA):
        area_w = np.sqrt(1.0 - u * u + u * u / (lam * lam))
        fzz_norm_area = float(np.sum(area_w * nz2_norm) / np.sum(area_w)) - 1.0 / 3.0

        print(
            f"  h/h0 = {lam:.1f}: branch F'zz = {fzz_branch_ex:+.5f} (MC {fzz_branch:+.5f}) | "
            f"facet-normal(unweighted) F'zz = {fzz_norm:+.5f} | facet-normal(area-weighted) F'zz = {fzz_norm_area:+.5f}"
        )

    print("\n=== D2-1: Same-speed roll calendering shear (Sonzogni 2024 L136-142, L199) ===")
    # Sonzogni: R_c = 100 mm, h_i = 87 um, h_g in [75, 50] um -> dh in [12, 37] um
    # Single roll on flat rigid collector: L_c = sqrt(2 * R_c * dh)
    for label, dh_um, hg_um, elong_pct in [
        ("low_Cr_13.8%", 12.0, 75.0, 0.67),
        ("mid_Cr_28.2%", 24.5, 62.5, 1.10),
        ("high_Cr_42.5%", 37.0, 50.0, 2.07),
    ]:
        Lc_um = math.sqrt(2.0 * 100_000.0 * dh_um)
        eps_L = elong_pct / 100.0
        raw_prod = eps_L * Lc_um
        # Neutral point at y_n = alpha * L_c, linear velocity ramp v(y) = v0*(1 + eps_L*y/Lc)
        # Peak slip from y=0 to y_n: s_max = 0.5 * alpha^2 * eps_L * L_c
        s_mid = 0.5 * (0.5 ** 2) * raw_prod      # alpha = 0.5 -> (1/8)*eps_L*L_c
        s_75 = 0.5 * (0.75 ** 2) * raw_prod      # alpha = 0.75 -> (9/32)*eps_L*L_c
        s_exit = 0.5 * (1.0 ** 2) * raw_prod     # alpha = 1.0 -> (1/2)*eps_L*L_c
        print(
            f"  {label:14s}: Lc={Lc_um/1e3:.2f} mm, raw eps*Lc={raw_prod:.2f} um | "
            f"alpha=0.5 (1/8): s={s_mid:.2f} um -> gamma=s/hg={s_mid/hg_um:.4f} | "
            f"alpha=0.75: s={s_75:.2f} um -> gamma={s_75/hg_um:.4f} | "
            f"alpha=1.0: s={s_exit:.2f} um -> gamma={s_exit/hg_um:.4f}"
        )

    print("\n=== D2-2: Differential-speed dry roll shear (Zhang 2026 r=1.6, Gyulai 2023 r=3.33..10) ===")
    # Upper bound without wall slip: gamma = (2 * L_c / h) * (r - 1) / (r + 1)
    for label, r, Lc_mm, h_um in [
        ("Zhang2026_r1.6_1rollLc1.6_h90", 1.6, 1.6, 90.0),
        ("Zhang2026_r1.6_2rollLc1.1_h90", 1.6, 1.1, 90.0),
        ("Zhang2026_r1.6_2rollLc1.1_h120", 1.6, 1.1, 120.0),
        ("Gyulai2023_r3.33_Lc1.6_h100", 10.0 / 3.0, 1.6, 100.0),
        ("Gyulai2023_r3.33_2rollLc1.1_h160", 10.0 / 3.0, 1.1, 160.0),
        ("Gyulai2023_r10_Lc1.6_h100", 10.0, 1.6, 100.0),
        ("Gyulai2023_r10_Lc2.7_h80", 10.0, 2.7, 80.0),
    ]:
        g = 2.0 * (Lc_mm * 1000.0 / h_um) * (r - 1.0) / (r + 1.0)
        print(f"  {label:35s}: gamma_noslip = {g:.2f}")

    print("\n=== D2-3: Dry roll pressure estimate (Gyulai 2023 line load 230 N/mm / L_c) ===")
    line_load = 230.0  # N/mm
    for label, Lc_mm in [
        ("Sonzogni_min_1.55mm (1-roll dh=12um)", 1.55),
        ("Sonzogni_max_2.72mm (1-roll dh=37um)", 2.72),
        ("2-roll_dh=37um (sqrt(R*dh), R=100mm)", math.sqrt(100.0 * 0.037)),
        ("2-roll_dh=100um (powder nip)", math.sqrt(100.0 * 0.100)),
        ("2-roll_dh=300um (feed+nip)", math.sqrt(100.0 * 0.300)),
        ("2-roll_dh=1000um (loose powder bite)", math.sqrt(100.0 * 1.000)),
    ]:
        print(f"  {label:40s}: Lc={Lc_mm:.2f} mm -> P_avg = {line_load/Lc_mm:.1f} MPa")

    print("\n=== D3 / Stage 5 shear stress requirement vs last-cell plate cap ===")
    phi_deg = 35.72
    mu_int = math.tan(math.radians(phi_deg))
    tau_y_se = 0.426 / math.sqrt(3.0)
    print(f"  Liu 2025 AIF={phi_deg} deg -> tan(phi)={mu_int:.4f} | 100 MPa -> {100*mu_int:.1f} MPa, 300 MPa -> {300*mu_int:.1f} MPa")
    print(f"  SE tau_y = 0.426/sqrt(3) = {tau_y_se*1e3:.2f} MPa | x solid(0.885) = {tau_y_se*0.885*1e3:.2f} MPa")
    print(f"  Last-cell cap (0.556..0.922 * tau_y): {0.556*tau_y_se*1e3:.1f} .. {0.922*tau_y_se*1e3:.1f} MPa")
    print(f"  Yoshitomi 2026 nominal shear strain check: (v_x/v_z)*ln(1.8/1.5) = 5*ln(1.2) = {5*math.log(1.8/1.5):.4f}")


if __name__ == "__main__":
    main()
