#!/usr/bin/env python3
"""Round 1 Remediation Validators (R1-02 Lossless 4-Slot+Spill & R1-04 Exact Areal Loading Budget).

DEVELOPMENT_DATA_ONLY. Pure-NumPy CPU reference implementations for verifying:
  - R1-02: Lossless 4-slot fast path + dynamic overflow spill buffer vs exact (node, grain_id)
    sorted full reduction on the 6-sphere 1%-gap counterexample (4c, 5c, 6c).
  - R1-04: Exact Q_A = H_0 * phi_0 * rho_solid * w_AM * C_sp areal capacity & active-mass
    budget for thick cathodes (eliminating physically impossible >275.5 mAh/g loadings).
"""
import math
from collections import defaultdict
import numpy as np


def p2g_exact_sorted_numpy(pts_box, pvol, grain_ids, nx, ny, nz):
    """Exact reference P2G reduction keyed by (node_flat, grain_id) with zero slot cap (R1-02)."""
    inv_dx = float(nx)
    acc = defaultdict(float)
    for p in range(len(pts_box)):
        xp = pts_box[p] * inv_dx
        base = np.floor(xp - 0.5).astype(np.int64)
        fx = xp - base
        wx = (0.5 * (1.5 - fx[0]) ** 2, 0.75 - (fx[0] - 1.0) ** 2, 0.5 * (fx[0] - 0.5) ** 2)
        wy = (0.5 * (1.5 - fx[1]) ** 2, 0.75 - (fx[1] - 1.0) ** 2, 0.5 * (fx[1] - 0.5) ** 2)
        wz = (0.5 * (1.5 - fx[2]) ** 2, 0.75 - (fx[2] - 1.0) ** 2, 0.5 * (fx[2] - 0.5) ** 2)
        gid = int(grain_ids[p])
        for i in range(3):
            ii = int((base[0] + i) % nx)
            for j in range(3):
                jj = int((base[1] + j) % ny)
                for k in range(3):
                    kk = max(0, min(int(nz) - 1, int(base[2] + k)))
                    w = wx[i] * wy[j] * wz[k]
                    if w > 0.0:
                        acc[(ii, jj, kk, gid)] += float(pvol) * w
    return dict(acc)


def p2g_4slot_with_spill_numpy(pts_box, pvol, grain_ids, nx, ny, nz, n_slots=4, drop_overflow=False):
    """4-slot fast path + lossless overflow spill table (or lossy drop_overflow=True for counterexample check)."""
    inv_dx = float(nx)
    # Fast-path 4-slot storage per active node: dict[(i,j,k)] -> list of [gid, mass]
    slots = {}
    spill = defaultdict(float)
    n_overflow_events = 0
    n_dropped_entries = 0
    dropped_mass = 0.0

    for p in range(len(pts_box)):
        xp = pts_box[p] * inv_dx
        base = np.floor(xp - 0.5).astype(np.int64)
        fx = xp - base
        wx = (0.5 * (1.5 - fx[0]) ** 2, 0.75 - (fx[0] - 1.0) ** 2, 0.5 * (fx[0] - 0.5) ** 2)
        wy = (0.5 * (1.5 - fx[1]) ** 2, 0.75 - (fx[1] - 1.0) ** 2, 0.5 * (fx[1] - 0.5) ** 2)
        wz = (0.5 * (1.5 - fx[2]) ** 2, 0.75 - (fx[2] - 1.0) ** 2, 0.5 * (fx[2] - 0.5) ** 2)
        gid = int(grain_ids[p])
        for i in range(3):
            ii = int((base[0] + i) % nx)
            for j in range(3):
                jj = int((base[1] + j) % ny)
                for k in range(3):
                    kk = max(0, min(int(nz) - 1, int(base[2] + k)))
                    dm = float(pvol) * (wx[i] * wy[j] * wz[k])
                    if dm <= 0.0:
                        continue
                    node = (ii, jj, kk)
                    lst = slots.setdefault(node, [])
                    found = False
                    for entry in lst:
                        if entry[0] == gid:
                            entry[1] += dm
                            found = True
                            break
                    if not found:
                        if len(lst) < int(n_slots):
                            lst.append([gid, dm])
                        else:
                            n_overflow_events += 1
                            if drop_overflow:
                                n_dropped_entries += 1
                                dropped_mass += dm
                            else:
                                spill[(ii, jj, kk, gid)] += dm

    # Merge fast path + spill into unified (i, j, k, gid) -> mass map
    merged = {}
    for (ii, jj, kk), lst in slots.items():
        for gid, m_val in lst:
            merged[(ii, jj, kk, gid)] = m_val
    for key, m_val in spill.items():
        merged[key] = merged.get(key, 0.0) + m_val

    return dict(
        mass_map=merged,
        n_overflow_events=n_overflow_events,
        n_spill_unique_pairs=len(spill),
        n_dropped_entries=n_dropped_entries,
        dropped_mass=dropped_mass,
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

    Also computes required initial height H_0_req (at fixed phi_0) and required initial solid
    fraction phi_0_req (at fixed H_0) to achieve target_qa_mah_cm2 honestly.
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
    return dict(
        rho_solid_gcc=round(rho_solid, 5),
        m_am_mg_cm2=round(m_am_mg_cm2, 4),
        qa_mah_cm2=round(qa_mah_cm2, 4),
        qa_1li_theoretical_ceiling=round(qa_1li_ceiling, 4),
        req_c_sp_for_target_mah_g=round(req_c_sp_for_target, 2),
        physically_feasible_1li=bool(req_c_sp_for_target <= 275.51),
        h0_req_um_at_phi0=round(h0_req_um, 2),
        phi0_req_at_h0=round(phi0_req, 5),
    )
