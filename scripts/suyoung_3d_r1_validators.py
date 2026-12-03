#!/usr/bin/env python3
"""Round 1 Remediation Validators (R1-02 Lossless 4-Slot+Spill & R1-04 Exact Areal Loading Budget).

DEVELOPMENT_DATA_ONLY. Pure-NumPy CPU reference implementations for verifying:
  - R1-02: Lossless 4-slot fast path + dynamic overflow spill buffer vs exact (node, grain_id)
    sorted full reduction across mass, APIC momentum (m_p * v_p + m_p * C_p @ dpos), and
    3D B-spline nodal mass gradient (m_p * grad_w_node) on the 6-sphere 1%-gap counterexample
    (4c, 5c, 6c), opposite-velocity checks, duplicate IDs, and random input permutations.
  - R1-04: Exact Q_A = H_0 * phi_0 * rho_solid * w_AM * C_sp areal capacity & active-mass
    budget for thick cathodes, distinguishing theoretical 1-Li ceiling feasibility from actual
    target-capacity attainment at assumed specific capacity C_sp.
"""
from collections import defaultdict
import numpy as np


def _bspline_w_gw_1d(fx, inv_dx):
    f = float(fx)
    id_x = float(inv_dx)
    w = (0.5 * (1.5 - f) ** 2, 0.75 - (f - 1.0) ** 2, 0.5 * (f - 0.5) ** 2)
    gw = ((1.5 - f) * id_x, 2.0 * (f - 1.0) * id_x, -(f - 0.5) * id_x)
    return w, gw


def p2g_exact_sorted_apic_numpy(pts_box, pvol, grain_ids, nx, ny, nz, vels=None, c_mats=None, masses=None):
    """Exact reference P2G reduction keyed by (i, j, k, grain_id) with zero slot cap (R1-02).

    Accumulates per-(node, grain_id):
      - mass_map[key]     : float  = sum(m_p * w)
      - momentum_map[key] : (3,)   = sum(w * (m_p * v_p + m_p * (C_p @ dpos)))
      - grad_map[key]     : (3,)   = sum(m_p * grad_w_node)
    """
    nx_i, ny_i, nz_i = int(nx), int(ny), int(nz)
    dx = 1.0 / float(nx_i)
    inv_dx = float(nx_i)
    pts = np.asarray(pts_box, dtype=np.float64)
    gids = np.asarray(grain_ids, dtype=np.int64)
    n_p = len(pts)
    if masses is None:
        mp_arr = np.full(n_p, float(pvol), dtype=np.float64)
    else:
        mp_arr = np.asarray(masses, dtype=np.float64)
    if vels is None:
        v_arr = np.zeros((n_p, 3), dtype=np.float64)
    else:
        v_arr = np.asarray(vels, dtype=np.float64)
    has_c = c_mats is not None
    c_arr = None if not has_c else np.asarray(c_mats, dtype=np.float64)

    mass_acc = defaultdict(float)
    mom_acc = {}
    grad_acc = {}

    for p in range(n_p):
        xp = pts[p] * inv_dx
        base = np.floor(xp - 0.5).astype(np.int64)
        fx = xp - base
        wx, gwx = _bspline_w_gw_1d(fx[0], inv_dx)
        wy, gwy = _bspline_w_gw_1d(fx[1], inv_dx)
        wz, gwz = _bspline_w_gw_1d(fx[2], inv_dx)
        gid = int(gids[p])
        mp = float(mp_arr[p])
        vp = v_arr[p]
        cp = c_arr[p] if has_c else None

        for i in range(3):
            ii = int((base[0] + i) % nx_i)
            dpx = (float(i) - fx[0]) * dx
            for j in range(3):
                jj = int((base[1] + j) % ny_i)
                dpy = (float(j) - fx[1]) * dx
                for k in range(3):
                    kk = max(0, min(nz_i - 1, int(base[2] + k)))
                    dpz = (float(k) - fx[2]) * dx
                    w = wx[i] * wy[j] * wz[k]
                    if w <= 0.0:
                        continue
                    key = (ii, jj, kk, gid)
                    dm = mp * w
                    mass_acc[key] += dm
                    if has_c:
                        dpos = np.array([dpx, dpy, dpz], dtype=np.float64)
                        dp_mom = w * (mp * vp + mp * (cp @ dpos))
                    else:
                        dp_mom = dm * vp
                    dg = np.array([
                        mp * (gwx[i] * wy[j] * wz[k]),
                        mp * (wx[i] * gwy[j] * wz[k]),
                        mp * (wx[i] * wy[j] * gwz[k]),
                    ], dtype=np.float64)
                    if key in mom_acc:
                        mom_acc[key] += dp_mom
                        grad_acc[key] += dg
                    else:
                        mom_acc[key] = dp_mom.copy()
                        grad_acc[key] = dg.copy()

    return dict(
        mass_map=dict(mass_acc),
        momentum_map=mom_acc,
        grad_map=grad_acc,
    )


def p2g_exact_sorted_numpy(pts_box, pvol, grain_ids, nx, ny, nz, vels=None, c_mats=None, masses=None, return_full=False):
    """Exact reference P2G reduction keyed by (i, j, k, grain_id) with zero slot cap (R1-02).

    Backward-compatible default (vels=None, c_mats=None, masses=None, return_full=False) returns
    mass_map dict directly; passing vels/c_mats/masses or return_full=True returns the full dict
    containing mass_map, momentum_map, and grad_map.
    """
    full = p2g_exact_sorted_apic_numpy(
        pts_box, pvol, grain_ids, nx, ny, nz, vels=vels, c_mats=c_mats, masses=masses
    )
    if bool(return_full) or (vels is not None) or (c_mats is not None) or (masses is not None):
        return full
    return full["mass_map"]


def p2g_4slot_with_spill_numpy(
    pts_box,
    pvol,
    grain_ids,
    nx,
    ny,
    nz,
    n_slots=4,
    drop_overflow=False,
    vels=None,
    c_mats=None,
    masses=None,
):
    """4-slot fast path + lossless overflow spill table across mass, APIC momentum, and mass gradient (R1-02).

    Set drop_overflow=True to reproduce the lossy 4-slot counterexample (drops mass, momentum, and gradient).
    """
    nx_i, ny_i, nz_i = int(nx), int(ny), int(nz)
    dx = 1.0 / float(nx_i)
    inv_dx = float(nx_i)
    pts = np.asarray(pts_box, dtype=np.float64)
    gids = np.asarray(grain_ids, dtype=np.int64)
    n_p = len(pts)
    if masses is None:
        mp_arr = np.full(n_p, float(pvol), dtype=np.float64)
    else:
        mp_arr = np.asarray(masses, dtype=np.float64)
    if vels is None:
        v_arr = np.zeros((n_p, 3), dtype=np.float64)
    else:
        v_arr = np.asarray(vels, dtype=np.float64)
    has_c = c_mats is not None
    c_arr = None if not has_c else np.asarray(c_mats, dtype=np.float64)

    # Fast-path per-node slots: dict[(i,j,k)] -> list of [gid, mass, mom(3,), grad(3,)]
    slots = {}
    spill_m = defaultdict(float)
    spill_p = {}
    spill_g = {}
    n_overflow_events = 0
    n_dropped_entries = 0
    dropped_mass = 0.0
    dropped_momentum = np.zeros(3, dtype=np.float64)
    dropped_grad = np.zeros(3, dtype=np.float64)

    for p in range(n_p):
        xp = pts[p] * inv_dx
        base = np.floor(xp - 0.5).astype(np.int64)
        fx = xp - base
        wx, gwx = _bspline_w_gw_1d(fx[0], inv_dx)
        wy, gwy = _bspline_w_gw_1d(fx[1], inv_dx)
        wz, gwz = _bspline_w_gw_1d(fx[2], inv_dx)
        gid = int(gids[p])
        mp = float(mp_arr[p])
        vp = v_arr[p]
        cp = c_arr[p] if has_c else None

        for i in range(3):
            ii = int((base[0] + i) % nx_i)
            dpx = (float(i) - fx[0]) * dx
            for j in range(3):
                jj = int((base[1] + j) % ny_i)
                dpy = (float(j) - fx[1]) * dx
                for k in range(3):
                    kk = max(0, min(nz_i - 1, int(base[2] + k)))
                    dpz = (float(k) - fx[2]) * dx
                    w = wx[i] * wy[j] * wz[k]
                    dm = mp * w
                    if dm <= 0.0:
                        continue
                    if has_c:
                        dpos = np.array([dpx, dpy, dpz], dtype=np.float64)
                        dp_mom = w * (mp * vp + mp * (cp @ dpos))
                    else:
                        dp_mom = dm * vp
                    dg = np.array([
                        mp * (gwx[i] * wy[j] * wz[k]),
                        mp * (wx[i] * gwy[j] * wz[k]),
                        mp * (wx[i] * wy[j] * gwz[k]),
                    ], dtype=np.float64)

                    node = (ii, jj, kk)
                    lst = slots.setdefault(node, [])
                    found = False
                    for entry in lst:
                        if entry[0] == gid:
                            entry[1] += dm
                            entry[2] += dp_mom
                            entry[3] += dg
                            found = True
                            break
                    if not found:
                        if len(lst) < int(n_slots):
                            lst.append([gid, dm, dp_mom.copy(), dg.copy()])
                        else:
                            n_overflow_events += 1
                            if drop_overflow:
                                n_dropped_entries += 1
                                dropped_mass += dm
                                dropped_momentum += dp_mom
                                dropped_grad += dg
                            else:
                                key = (ii, jj, kk, gid)
                                spill_m[key] += dm
                                if key in spill_p:
                                    spill_p[key] += dp_mom
                                    spill_g[key] += dg
                                else:
                                    spill_p[key] = dp_mom.copy()
                                    spill_g[key] = dg.copy()

    # Merge fast path + spill into unified (i, j, k, gid) -> (mass, momentum, grad) maps
    merged_m = {}
    merged_p = {}
    merged_g = {}
    for (ii, jj, kk), lst in slots.items():
        for gid, m_val, p_val, g_val in lst:
            key = (ii, jj, kk, gid)
            merged_m[key] = m_val
            merged_p[key] = p_val.copy()
            merged_g[key] = g_val.copy()
    for key, m_val in spill_m.items():
        if key in merged_m:
            merged_m[key] += m_val
            merged_p[key] += spill_p[key]
            merged_g[key] += spill_g[key]
        else:
            merged_m[key] = m_val
            merged_p[key] = spill_p[key].copy()
            merged_g[key] = spill_g[key].copy()

    return dict(
        mass_map=merged_m,
        momentum_map=merged_p,
        grad_map=merged_g,
        n_overflow_events=n_overflow_events,
        n_spill_unique_pairs=len(spill_m),
        n_dropped_entries=n_dropped_entries,
        dropped_mass=dropped_mass,
        dropped_momentum=dropped_momentum,
        dropped_grad=dropped_grad,
    )


def compute_areal_loading_budget(
    h0_um,
    phi0,
    w_am=0.85,
    rho_am_gcc=4.77,
    rho_se_gcc=1.87,
    c_sp_mah_g=200.0,
    target_qa_mah_cm2=8.0,
):
    """Exact areal mass & capacity budget Q_A = H_0 * phi_0 * rho_solid * w_AM * C_sp (R1-04).

    Distinguishes:
      - physically_feasible_1li     : whether required C_sp <= 275.51 mAh/g (1-Li theoretical limit)
      - meets_target_at_assumed_csp : whether actual Q_A at assumed c_sp_mah_g reaches target_qa_mah_cm2
      - target_feasible_both        : BOTH physically_feasible_1li AND meets_target_at_assumed_csp
    """
    w_se = 1.0 - float(w_am)
    rho_solid = 1.0 / (float(w_am) / float(rho_am_gcc) + w_se / float(rho_se_gcc))
    # H_0 in cm = h0_um * 1e-4; mass/area in g/cm^2 -> * 1000 = mg/cm^2
    m_am_mg_cm2 = (float(h0_um) * 1e-4) * float(phi0) * rho_solid * float(w_am) * 1000.0
    qa_mah_cm2 = (m_am_mg_cm2 * 1e-3) * float(c_sp_mah_g)
    req_c_sp_for_target = float(target_qa_mah_cm2) / max(m_am_mg_cm2 * 1e-3, 1e-12)
    h0_req_um = float(h0_um) * (float(target_qa_mah_cm2) / max(qa_mah_cm2, 1e-12))
    phi0_req = float(phi0) * (float(target_qa_mah_cm2) / max(qa_mah_cm2, 1e-12))
    # NCM811 1-Li theoretical specific capacity ceiling (275.51 mAh/g)
    qa_1li_ceiling = (m_am_mg_cm2 * 1e-3) * 275.51
    phys_1li = bool(req_c_sp_for_target <= 275.51)
    meets_assumed = bool(qa_mah_cm2 >= float(target_qa_mah_cm2) - 1e-6)
    return dict(
        rho_solid_gcc=round(rho_solid, 5),
        m_am_mg_cm2=round(m_am_mg_cm2, 4),
        qa_mah_cm2=round(qa_mah_cm2, 4),
        qa_1li_theoretical_ceiling=round(qa_1li_ceiling, 4),
        req_c_sp_for_target_mah_g=round(req_c_sp_for_target, 2),
        physically_feasible_1li=phys_1li,
        meets_target_at_assumed_csp=meets_assumed,
        target_feasible_both=bool(phys_1li and meets_assumed),
        shortfall_mah_cm2=round(max(0.0, float(target_qa_mah_cm2) - qa_mah_cm2), 4),
        h0_req_um_at_phi0=round(h0_req_um, 4),
        phi0_req_at_h0=round(phi0_req, 5),
    )
