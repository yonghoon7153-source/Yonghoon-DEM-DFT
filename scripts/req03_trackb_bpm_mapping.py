#!/usr/bin/env python3
"""
REQ03B-R2-1207 (Li6PS5Cl 1 um GB Track B) — Fail-closed SI -> LAMMPS `units micro`
BPM parameter mapping tool and shared nonbonded-overlap / crack-closure analyzer.

Conforms strictly to:
  docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md (r2, §2-2, §3-4, §5-2, §5-3)
  docs/collab/agy_to_claude/20261207-0430_req03b-r2-review-import.md (P2-01, P2-02)
"""
from __future__ import annotations

import math
from dataclasses import dataclass, asdict
from typing import Iterable, Optional

# Exact SI -> LAMMPS `units micro` (um, pg, us) conversion factors
L_SI_TO_UM = 1e6         # m -> um
T_SI_TO_US = 1e6         # s -> us
V_SI_TO_MICRO = 1.0      # m/s == um/us
RHO_SI_TO_MICRO = 1e-3   # kg/m^3 -> pg/um^3 (1 g/cm^3 = 1 pg/um^3)
F_SI_TO_MICRO = 1e9      # N -> nN (pg*um/us^2)
P_SI_TO_MICRO = 1e-3     # Pa -> kPa (pg/(um*us^2)); 1 MPa = 1e3, 1 GPa = 1e6
W_SI_TO_MICRO = 1e3      # J/m^2 -> pg/us^2 (1 MPa*nm = 1)
K_SI_TO_MICRO = 1e3      # N/m -> pg/us^2
KN_MPANM_TO_MICRO = 1e6  # 1 MPa/nm = 1e6 kPa/um
TAU_SI_TO_MICRO = 1e15   # N*m -> pg*um^2/us^2
E_SI_TO_MICRO = 1e15     # J -> fJ (pg*um^2/us^2)

# Preregistered Xie 2024 Table S3 Li6PS5Cl 11-format table (§2-0)
XIE2024_TABLE_S3 = [
    {"gb_id": "xie_111_stoich", "xie_hkl": "(111)", "stoich": "stoich", "sigma_gb": 0.32, "gamma": 0.22, "W_sep": 0.11, "cubic_hkl": "{110}", "kind": "polarity_inversion_C2_110", "sigma_csl": "Sigma1", "theta_ideal": 0.0, "theta_meas": 0.02},
    {"gb_id": "xie_010_stoich", "xie_hkl": "(010)", "stoich": "stoich", "sigma_gb": 0.40, "gamma": 0.34, "W_sep": 0.28, "cubic_hkl": "{110}", "kind": "polarity_inversion_C2_110", "sigma_csl": "Sigma1", "theta_ideal": 0.0, "theta_meas": 0.02},
    {"gb_id": "xie_110_stoich", "xie_hkl": "(110)", "stoich": "stoich", "sigma_gb": 0.18, "gamma": 0.37, "W_sep": 0.56, "cubic_hkl": "{100}", "kind": "translation_C2_100", "sigma_csl": "Sigma1", "theta_ideal": 0.0, "theta_meas": 1.98},
    {"gb_id": "xie_02m1_Spoor", "xie_hkl": "(02-1)", "stoich": "S_poor", "sigma_gb": 0.09, "gamma": 0.29, "W_sep": 0.48, "cubic_hkl": "{110}", "kind": "polarity_inversion_C2_110", "sigma_csl": "Sigma1", "theta_ideal": 0.0, "theta_meas": 2.20},
    {"gb_id": "xie_20m1_Srich", "xie_hkl": "(20-1)", "stoich": "S_rich", "sigma_gb": 0.30, "gamma": 0.66, "W_sep": 1.02, "cubic_hkl": "{110}", "kind": "polarity_inversion_C2_110", "sigma_csl": "Sigma1", "theta_ideal": 0.0, "theta_meas": 2.15},
    {"gb_id": "xie_11m1_Spoor", "xie_hkl": "(11-1)", "stoich": "S_poor", "sigma_gb": 0.21, "gamma": 0.44, "W_sep": 0.67, "cubic_hkl": "{100}", "kind": "translation_C2_100", "sigma_csl": "Sigma1", "theta_ideal": 0.0, "theta_meas": 0.29},
    {"gb_id": "xie_11m1_Srich", "xie_hkl": "(11-1)", "stoich": "S_rich", "sigma_gb": 0.33, "gamma": 0.52, "W_sep": 0.71, "cubic_hkl": "{100}", "kind": "translation_C2_100", "sigma_csl": "Sigma1", "theta_ideal": 0.0, "theta_meas": 0.89},
    {"gb_id": "xie_130_Spoor",  "xie_hkl": "(130)",  "stoich": "S_poor", "sigma_gb": 0.37, "gamma": 0.34, "W_sep": 0.31, "cubic_hkl": "{210}", "kind": "csl_twist", "sigma_csl": "Sigma5", "theta_ideal": 36.87, "theta_meas": 37.47},
    {"gb_id": "xie_130_Srich",  "xie_hkl": "(130)",  "stoich": "S_rich", "sigma_gb": 0.23, "gamma": 0.36, "W_sep": 0.50, "cubic_hkl": "{210}", "kind": "csl_twist", "sigma_csl": "Sigma5", "theta_ideal": 36.87, "theta_meas": 37.87},
    {"gb_id": "xie_230_Spoor",  "xie_hkl": "(230)",  "stoich": "S_poor", "sigma_gb": 0.42, "gamma": 0.42, "W_sep": 0.42, "cubic_hkl": "{510}", "kind": "csl_twist", "sigma_csl": "Sigma13", "theta_ideal": 22.62, "theta_meas": 21.70},
    {"gb_id": "xie_320_Spoor",  "xie_hkl": "(320)",  "stoich": "S_poor", "sigma_gb": 0.54, "gamma": 0.36, "W_sep": 0.19, "cubic_hkl": "{510}", "kind": "csl_twist", "sigma_csl": "Sigma13", "theta_ideal": 22.62, "theta_meas": 23.75},
]


class MappingValidationError(ValueError):
    """Fail-closed validation error for REQ03B-R2 mapping inputs (T7)."""


def _check_pos_finite(name: str, val: float) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise MappingValidationError(f"{name} must be numeric, got {type(val).__name__}")
    v = float(val)
    if not math.isfinite(v) or v <= 0.0:
        raise MappingValidationError(f"{name} must be finite and > 0, got {val!r}")
    return v


@dataclass(frozen=True)
class BPMBondParams:
    # Inputs
    E_GPa: float
    nu: float
    R_um: float
    a_um: float
    W_Jm2: float
    rho_g_cm3: float
    r_s: float
    law_form: str
    smooth: bool
    Kn_law: str
    # Derived physical / SI quantities
    E_star_GPa: float
    G_shear_GPa: float
    A_b_um2: float
    z0_um: float
    K_n_MPa_per_nm: float
    T_n_max_MPa: float
    delta_c_nm: float
    # LAMMPS `units micro` quantities (um, pg, us)
    k_r_micro: float
    k_s_micro: float
    k_t_micro: float
    k_b_micro: float
    f_rc_micro: float
    f_sc_micro: float
    tau_tc_micro: float
    tau_bc_micro: float
    u_c_um: float
    u_sc_um: float
    W_Ab_fJ: float
    m_particle_pg: float
    m_red_pg: float
    T_b_ns: float
    # LEFM single-GB K_Ic conversions (plane strain)
    K_Ic_E_MPa_sqrt_m: float
    K_Ic_Ehalf_MPa_sqrt_m: float

    def to_dict(self) -> dict:
        return asdict(self)


def map_bpm_bond(
    E_GPa: float = 22.06,
    nu: float = 0.356,
    R_um: float = 0.5,
    a_um: float = 0.25,
    W_Jm2: float = 0.43,
    rho_g_cm3: float = 1.64,
    r_s: float = 1.0,
    law_form: str = "linear_brittle_energy_equivalent",
    smooth: bool = False,
    Kn_law: str = "flat_punch",
    check_triple: Optional[tuple[float, float, float]] = None,
) -> BPMBondParams:
    """Fail-closed REQ03B-R2 mapping (§2-2 & §5-2).

    Optional `check_triple = (K_n_MPa_per_nm, T_n_max_MPa, G_Jm2)`:
    verifies consistency |G - T^2/(2K)| / G <= 1e-9 (in consistent units), else raises.
    """
    E = _check_pos_finite("E_GPa", E_GPa)
    nu_v = _check_pos_finite("nu", nu)
    if nu_v >= 0.5:
        raise MappingValidationError(f"nu must be < 0.5, got {nu_v}")
    R = _check_pos_finite("R_um", R_um)
    a = _check_pos_finite("a_um", a_um)
    if a >= R:
        raise MappingValidationError(f"a_um ({a}) must be strictly < R_um ({R}) so z0 > 0")
    W = _check_pos_finite("W_Jm2", W_Jm2)
    if not (0.01 <= W <= 10.0):
        raise MappingValidationError(f"W_Jm2 ({W}) outside valid physical range [0.01, 10.0] J/m^2")
    rho = _check_pos_finite("rho_g_cm3", rho_g_cm3)
    rs = _check_pos_finite("r_s", r_s)

    if law_form not in ("linear_brittle_energy_equivalent", "lefm_equivalent"):
        raise MappingValidationError(f"Unknown law_form: {law_form!r}")
    if Kn_law not in ("flat_punch", "bpm_E_over_d"):
        raise MappingValidationError(f"Unknown Kn_law: {Kn_law!r}")
    if not isinstance(smooth, bool):
        raise MappingValidationError(f"smooth must be bool, got {smooth!r}")

    if check_triple is not None:
        K_in, T_in, G_in = (_check_pos_finite("K_in", check_triple[0]),
                            _check_pos_finite("T_in", check_triple[1]),
                            _check_pos_finite("G_in", check_triple[2]))
        # 1 J/m^2 = 1000 MPa*nm -> G_from_KT in J/m^2 = (T^2 / (2*K)) / 1000
        G_from_KT = (T_in * T_in) / (2.0 * K_in * 1000.0)
        if abs(G_in - G_from_KT) / G_in > 1e-9:
            raise MappingValidationError(
                f"Inconsistent triple (K={K_in}, T={T_in}, G={G_in}): T^2/(2K)={G_from_KT:.12g} J/m^2"
            )

    E_si = E * 1e9
    G_shear_si = E_si / (2.0 * (1.0 + nu_v))
    E_star_si = E_si / (2.0 * (1.0 - nu_v * nu_v))

    R_si = R * 1e-6
    a_si = a * 1e-6
    A_b_si = math.pi * a_si * a_si
    z0_si = 2.0 * math.sqrt(R_si * R_si - a_si * a_si)

    # Normal stiffness (§2-2): primary flat_punch vs sensitivity bpm_E_over_d
    if Kn_law == "flat_punch":
        k_r_si = 2.0 * E_star_si * a_si
    else:
        k_r_si = E_si * A_b_si / z0_si
    K_n_si = k_r_si / A_b_si  # Pa/m = 1e-15 MPa/nm -> MPa/nm = K_n_si * 1e-15
    K_n_MPa_nm = K_n_si * 1e-15

    # Shear stiffness (§2-2 & §3-3 RQ3BR-P202): ALWAYS primary Mindlin 4 G a / (2 - nu)
    k_s_si = 4.0 * G_shear_si * a_si / (2.0 - nu_v)

    # Normal rupture strength & critical force
    if smooth:
        # smooth yes: w(B) = 1 - B^4 -> ∫_0^{u_c} k_r u (1 - (u/u_c)^4) du = (1/3) f_rc^2 / k_r = W * A_b
        f_rc_si = math.sqrt(3.0 * k_r_si * W * A_b_si)
    else:
        f_rc_base = math.sqrt(2.0 * k_r_si * W * A_b_si)
        f_rc_si = f_rc_base * (math.sqrt(2.0) if law_form == "lefm_equivalent" else 1.0)

    T_n_max_si = f_rc_si / A_b_si
    T_n_max_MPa = T_n_max_si * 1e-6
    u_c_si = f_rc_si / k_r_si
    delta_c_nm = u_c_si * 1e9

    f_sc_si = rs * f_rc_si
    u_sc_si = f_sc_si / k_s_si

    # Bending / twisting: non-governing large thresholds (§2-2, matching B3 scaling)
    k_t_si = 0.5 * k_s_si * a_si * a_si
    k_b_si = 0.25 * k_r_si * a_si * a_si
    tau_tc_si = 1.0e4 * f_rc_si * a_si
    tau_bc_si = 1.0e4 * f_rc_si * a_si

    # Mass & dimer period (§3-6, §5-3)
    rho_si = rho * 1000.0
    m_si = (4.0 / 3.0) * math.pi * (R_si ** 3) * rho_si
    m_red_si = 0.5 * m_si
    T_b_si = 2.0 * math.pi * math.sqrt(m_red_si / k_r_si)

    # Single-GB LEFM K_Ic (plane strain)
    K_Ic_E = math.sqrt(E_si * W / (1.0 - nu_v * nu_v)) * 1e-6
    K_Ic_Ehalf = math.sqrt(0.5 * E_si * W / (1.0 - nu_v * nu_v)) * 1e-6

    return BPMBondParams(
        E_GPa=E,
        nu=nu_v,
        R_um=R,
        a_um=a,
        W_Jm2=W,
        rho_g_cm3=rho,
        r_s=rs,
        law_form=law_form,
        smooth=smooth,
        Kn_law=Kn_law,
        E_star_GPa=E_star_si * 1e-9,
        G_shear_GPa=G_shear_si * 1e-9,
        A_b_um2=A_b_si * 1e12,
        z0_um=z0_si * 1e6,
        K_n_MPa_per_nm=K_n_MPa_nm,
        T_n_max_MPa=T_n_max_MPa,
        delta_c_nm=delta_c_nm,
        k_r_micro=k_r_si * K_SI_TO_MICRO,
        k_s_micro=k_s_si * K_SI_TO_MICRO,
        k_t_micro=k_t_si * TAU_SI_TO_MICRO,
        k_b_micro=k_b_si * TAU_SI_TO_MICRO,
        f_rc_micro=f_rc_si * F_SI_TO_MICRO,
        f_sc_micro=f_sc_si * F_SI_TO_MICRO,
        tau_tc_micro=tau_tc_si * TAU_SI_TO_MICRO,
        tau_bc_micro=tau_bc_si * TAU_SI_TO_MICRO,
        u_c_um=u_c_si * L_SI_TO_UM,
        u_sc_um=u_sc_si * L_SI_TO_UM,
        W_Ab_fJ=W * A_b_si * E_SI_TO_MICRO,
        m_particle_pg=m_si * 1e15,
        m_red_pg=m_red_si * 1e15,
        T_b_ns=T_b_si * 1e9,
        K_Ic_E_MPa_sqrt_m=K_Ic_E,
        K_Ic_Ehalf_MPa_sqrt_m=K_Ic_Ehalf,
    )


def hertz_force_micro(delta_um: float, R_um: float, E_GPa: float, nu: float) -> float:
    """Exact Hertz normal force in `units micro` (nN) for two identical spheres of radius R_um."""
    if delta_um <= 0.0:
        return 0.0
    E_star_si = (E_GPa * 1e9) / (2.0 * (1.0 - nu * nu))
    R_star_si = 0.5 * (R_um * 1e-6)
    d_si = delta_um * 1e-6
    F_si = (4.0 / 3.0) * E_star_si * math.sqrt(R_star_si) * (d_si ** 1.5)
    return F_si * F_SI_TO_MICRO


def analyze_nonbonded_and_closure(
    positions_um: dict[int, tuple[float, float, float]],
    initial_bonds: dict[tuple[int, int], tuple[float, float]],
    active_bonds: set[tuple[int, int]],
    R_um: float,
    E_GPa: float,
    nu: float,
    f_rc_med_micro: float,
    box_xy: Optional[tuple[float, float]] = None,
) -> dict:
    """Shared REQ03B-R2 §3-4 nonbonded-overlap & crack-closure diagnostic analyzer.

    Parameters
    ----------
    positions_um : {atom_id: (x, y, z)} in um
    initial_bonds : {(min_id, max_id): (r0_um, u_c_um)} for all initially bonded pairs
    active_bonds : set of (min_id, max_id) still intact at this step
    R_um : particle radius (um)
    f_rc_med_micro : median initial bond rupture force (nN)
    box_xy : optional (Lx, Ly) for periodic minimum-image x, y distances
    """
    ids = sorted(positions_um.keys())
    n = len(ids)
    two_R = 2.0 * R_um
    n_nb_never = 0
    n_nb_broken = 0
    n_closure = 0
    max_nb_pen_never_um = 0.0
    max_closure_over_dc = 0.0
    max_closure_frac = 0.0

    for i_idx in range(n):
        ai = ids[i_idx]
        xi, yi, zi = positions_um[ai]
        for j_idx in range(i_idx + 1, n):
            aj = ids[j_idx]
            pair = (ai, aj) if ai < aj else (aj, ai)
            if pair in active_bonds:
                continue
            xj, yj, zj = positions_um[aj]
            dx = xj - xi
            dy = yj - yi
            dz = zj - zi
            if box_xy is not None:
                lx, ly = box_xy
                if lx > 0.0:
                    dx -= lx * round(dx / lx)
                if ly > 0.0:
                    dy -= ly * round(dy / ly)
            r = math.sqrt(dx * dx + dy * dy + dz * dz)

            if pair in initial_bonds:
                # Broken bond pair
                if r < two_R:
                    n_nb_broken += 1
                r0_um, u_c_um = initial_bonds[pair]
                if r < r0_um:
                    n_closure += 1
                    cl_um = r0_um - r
                    cl_over_dc = cl_um / u_c_um
                    if cl_over_dc > max_closure_over_dc:
                        max_closure_over_dc = cl_over_dc
                    if cl_um / r0_um > max_closure_frac:
                        max_closure_frac = cl_um / r0_um
            else:
                # Never-bonded pair
                if r < two_R:
                    n_nb_never += 1
                    pen = two_R - r
                    if pen > max_nb_pen_never_um:
                        max_nb_pen_never_um = pen

    F_H_max = hertz_force_micro(max_nb_pen_never_um, R_um, E_GPa, nu)
    rho_nb = F_H_max / f_rc_med_micro if f_rc_med_micro > 0.0 else 0.0
    rho_cl = max_closure_over_dc
    rho_max = max(rho_nb, rho_cl)
    if rho_max < 0.1:
        cls = "none"
    elif rho_max < 1.0:
        cls = "qualified"
    else:
        cls = "pure_bond_network"

    return {
        "n_nb_overlap_never": n_nb_never,
        "n_nb_overlap_broken": n_nb_broken,
        "n_nonbonded_overlap": n_nb_never + n_nb_broken,
        "n_broken_closure": n_closure,
        "max_nb_pen_never_nm": max_nb_pen_never_um * 1000.0,
        "max_closure_over_dc": rho_cl,
        "max_closure_frac": max_closure_frac,
        "F_H_max_never_nN": F_H_max,
        "rho_nb": rho_nb,
        "rho_cl": rho_cl,
        "rho_omitted_max": rho_max,
        "omitted_repulsion_class": cls,
    }
