"""Shared helpers for the W1H s202 f_AM diagnosis pre-attack counterexamples (synthetic inputs only).

Translations of producer rules (scripts/suyoung_3d_am_benchmark.py, read-only):
  - quadratic B-spline weights  L4328-4330: base = floor(X - 0.5), fx = X - base,
        w = [0.5(1.5-fx)^2, 0.75-(fx-1)^2, 0.5(fx-0.5)^2]
  - lid (a) linear weight       L4442-4446: c = clamp(k + 0.5 - z_lid/dx, 0, 1)
  - lid (a') ramp W             L4433-4436: c = clamp((k + W/2 - z_lid/dx)/W, 0, 1)
  - AM point lattice            L3486-3493: offsets (j + 0.5)*dx/2, j = -n..n, mask r^2 <= R^2
Draft rules (preregistration_draft.md §3-§4) are coded as written; where the text is silent the
alternative readings are coded side by side (that is the point of some counterexamples).
"""
import math

import numpy as np

D_SE_UM = 1.0
R_AM_UM = 3.0
RHO_AM_REL = 4.85 / 1.64  # lab20261014 density generation (draft §3 common: m_AM = rho_am_rel * pvol)
CELLS = (10, 12, 14)
DX = {c: D_SE_UM / c for c in CELLS}          # um
S_PT = {c: DX[c] / 2.0 for c in CELLS}         # point lattice spacing (um)
SMALL, LARGE, SHARE = 0.025, 0.05, 0.025       # draft §4-1


def bspline_w(fx):
    return (0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2)


def e_weight(g_um, dx, lid_phase=0.0, W=None):
    """Static lid coupling weight e_p (draft §3-5) for points at depth g below the lid (g<0 = above).

    lid_phase = frac(z_lid/dx).  W=None -> R0 (producer linear); W=2,3 -> R1, R2 ramps.
    Only the z factor matters: x,y weights sum to 1 (draft §3-5)."""
    g = np.asarray(g_um, dtype=np.float64)
    L = 1000.0 + float(lid_phase)
    Z = L - g / dx
    base = np.floor(Z - 0.5)
    fx = Z - base
    w = bspline_w(fx)
    e = np.zeros_like(Z)
    for k in range(3):
        node = base + k
        if W is None:
            c = np.clip(node + 0.5 - L, 0.0, 1.0)
        else:
            c = np.clip((node + W / 2.0 - L) / W, 0.0, 1.0)
        e = e + w[k] * c
    return e


def am_grain_depths(cells, t_gap_um, shift=(0.0, 0.0, 0.0)):
    """Depths g (um, below lid) of the producer AM lattice points of one grain whose rigid top sits
    t_gap_um below the lid.  shift = lattice offset relative to the centre in units of the spacing
    (0 = producer seeding, no rotation).  Returns only points with g < 0.5 um (near-lid part)."""
    s = S_PT[cells]
    n = int(math.ceil(R_AM_UM / s))
    offs = (np.arange(-n, n + 1, dtype=np.float64) + 0.5) * s
    ox = offs + shift[0] * s
    oy = offs + shift[1] * s
    oz = offs + shift[2] * s
    gx, gy = np.meshgrid(ox, oy, indexing="ij")
    rr = (gx * gx + gy * gy).ravel()
    zc = t_gap_um + R_AM_UM  # centre depth below lid
    out = []
    for z in oz:
        g = zc - z
        if g >= 0.5 or z * z > R_AM_UM * R_AM_UM:
            continue
        k = int(np.count_nonzero(rr + z * z <= R_AM_UM * R_AM_UM))
        if k:
            out.append(np.full(k, g))
    return np.concatenate(out) if out else np.zeros(0)


def cap_volume(h):
    """Continuous spherical-cap volume of height h (um^3) on the AM sphere."""
    h = max(0.0, min(h, 2 * R_AM_UM))
    return math.pi * h * h * (3 * R_AM_UM - h) / 3.0


def classify(d):
    """Draft §4-2/§4-3/§4-4 coded as written.  d = dict with
    dmid202, eps101 (list of |eps_end| for s101 grids), nflip202, nflip101, dS010_202, dS010_101,
    dSR0_202, dSR0_101.  Returns dict of class results."""
    out = {}
    a = abs(d["dmid202"])
    out["i"] = "충족" if a < SMALL else ("미충족" if a >= LARGE else "판단 불가")
    if out["i"] == "충족" and any(abs(x) >= SMALL for x in d.get("eps101", [])):
        out["i_tag"] = "s202 고유 아님"
    sig202 = d["nflip202"] >= 1 or abs(d["dS010_202"]) >= SHARE
    sig101 = d["nflip101"] >= 1 or abs(d["dS010_101"]) >= SHARE
    out["ii"] = ("충족" if (sig202 and not sig101) else
                 "신호 · s202 고유 아님" if (sig202 and sig101) else "미충족")
    if out["ii"] == "미충족":
        r202, r101 = abs(d["dSR0_202"]), abs(d["dSR0_101"])
        out["iii"] = ("충족" if (r202 >= SHARE and r101 < SHARE) else
                      "신호 · s202 고유 아님" if (r202 >= SHARE and r101 >= SHARE) else "미충족")
    else:
        out["iii"] = "분리 불가"
    out["iv"] = "해당" if not any(out[k] == "충족" for k in ("i", "ii", "iii")) else "아님"
    if out["i"] == "충족" and out["iii"] == "충족":
        out["tag"] = "모순 · 판단 불가"
    return out
