#!/usr/bin/env python3
"""Stage 3A-0 r2 evidence (r2-e) - G-S contamination by the AM crown phase, bin edges, T5 per call.

Read-only.  No file writes, no subprocess, no network.  0 MPM time steps (static root finding on the
pinned stencil + projection, single P2G / projection operators).

The agy counterexample functions are imported unchanged from the agy evidence script
(docs/reviews/agy_coating_stage3a0_r1_recheck_evidence_20261206/verify_coat3a0_r1.py) so the
verdict's counterexamples are re-run as they are.

Blocks
  [e1] 1D crown unilateral equilibrium delta_eq/h (agy eq_delta_1d) at r1 (AM 0.217) vs r2 (AM 0.220)
       -> the G-S rule of section 4-4 applied to the three grids.
  [e2] 2D curved-arc equilibrium median delta_eq/h (agy curved_arc_eq_delta) for L_c 0.015 .. 0.060.
  [e3] bin edges (C3R1-P301): single reaction node; narrow patch contact (real P2G + projection,
       particles = contact layer only) -> r1 bins (floor, no trim) vs r2 bins (max(1, ceil),
       single-node padding, contiguous empty end bins trimmed).
  [e4] T5 per call: st1 / st2 reaction-node counts vs the pinned active_nodes (agy [5] state, AM 0.220).
  [e5] self-found, outside the agy verdict (question only, no rule change): the blade's DWELL face
       y_b,end = disc top + 0.5 H_REF - u_pinch has a grid phase that differs between 18 / 24 / 36c in
       r0 = r2 and in r1.  Mirror of agy eq_delta_1d (blade above, material below, the pinned blade
       projection) -> top equilibrium delta_top/h and the effective-compression change vs an on-node face.
"""
from __future__ import annotations

import hashlib
import math
import pathlib
import sys

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "docs/reviews/agy_coating_stage3a0_r1_recheck_evidence_20261206"))

import verify_coat3a0_r1 as agy  # noqa: E402  (imports pinned modules + r1 evidence; no side effects)

cs, cl, pilot, MAT = agy.cs, agy.cl, agy.pilot, agy.MAT
R_AM, R_SE, V_B = agy.R_AM, agy.R_SE, agy.V_B
DT36 = agy.DT36
DRAFT = REPO / "docs/reviews/coating_stage3a0_prereg_draft_20261206.md"
AM_R2 = np.array([0.50, 0.220])
SE_R2 = np.array([0.50, 0.433])


def gs_category(d_over_h):
    """section 4-4 G-S on delta_eq/h for 18/24/36c (theta clause not modelled; |delta| > 0.1h already
    excludes PASS).  OFFSET = not PASS, same non-zero sign, each within +-20 % of the mean."""
    h = {18: 1 / 300, 24: 1 / 400, 36: 1 / 600}
    d = dict(zip((18, 24, 36), d_over_h))
    pass_ = all(abs(v) <= 0.1 for v in d.values()) and \
        abs(d[18]) * h[18] >= abs(d[24]) * h[24] >= abs(d[36]) * h[36]
    mean = sum(d_over_h) / 3.0
    dev = max(abs(v - mean) / abs(mean) for v in d_over_h) if mean != 0 else math.inf
    same = all(v > 0 for v in d_over_h) or all(v < 0 for v in d_over_h)
    if pass_:
        return "PASS", dev
    if same and dev <= 0.20:
        return "O(h)_OFFSET", dev
    return "FAIL", dev


def bins_r1(phi_nodes, phi_p, h):
    w = h / R_AM
    lo, hi = float(phi_nodes.min()), float(phi_nodes.max())
    n = int(math.floor((hi - lo) / w))
    if n == 0:
        return dict(n=0, empty=0, defined=False)
    cnt = np.histogram(phi_p, bins=np.linspace(lo, hi, n + 1))[0]
    e = int((cnt == 0).sum())
    return dict(n=n, empty=e, defined=e * 2 <= n)


def bins_r2(phi_nodes, phi_p, h):
    w = h / R_AM
    lo, hi = float(phi_nodes.min()), float(phi_nodes.max())
    if hi - lo < w:                                   # single node (or narrower than one bin): pad +-w/2
        c = 0.5 * (lo + hi)
        lo, hi = c - 0.5 * w, c + 0.5 * w
    n = max(1, int(math.ceil((hi - lo) / w - 1e-12)))
    cnt = np.histogram(phi_p, bins=np.linspace(lo, hi, n + 1))[0]
    empty = cnt == 0
    i0, i1 = 0, n
    while i0 < n and empty[i0]:
        i0 += 1
    while i1 > i0 and empty[i1 - 1]:
        i1 -= 1
    kept = empty[i0:i1]
    return dict(n=n, empty=int(empty.sum()), trimmed=i0 + (n - i1), kept=len(kept),
                kept_empty=int(kept.sum()), defined=len(kept) > 0 and int(kept.sum()) * 2 <= len(kept))


def patch_contact(L, c, roff_h=-1.0):
    """agy [3c] patch (real P2G with a synthetic compressive layer + one projection) at the r2 AM."""
    g = round(c / 0.06)
    h = 1.0 / g
    s = 0.5 * h
    half_ang = 0.5 * L / R_AM
    n_th = max(2, int(round(L / s)))
    n_r = max(2, int(round(0.025 / s)))
    th = np.linspace(-half_ang, half_ang, n_th, endpoint=False) + (half_ang / n_th)
    rs = R_AM + 0.25 * h + roff_h * h + np.arange(n_r) * s
    TH, RR = np.meshgrid(th, rs, indexing="ij")
    xp = np.column_stack([AM_R2[0] + RR.ravel() * np.sin(TH.ravel()), AM_R2[1] + RR.ravel() * np.cos(TH.ravel())])
    vol = np.full(len(xp), (L * 0.025) / len(xp))
    fac = np.sqrt(np.maximum(0.0, 1.0 - (TH.ravel() / half_ang) ** 2))
    st, ct = np.sin(TH.ravel()), np.cos(TH.ravel())
    F = np.broadcast_to(np.eye(2), (len(xp), 2, 2)).copy()
    F[:, 0, 0] -= 0.04 * fac * st * st
    F[:, 0, 1] -= 0.04 * fac * st * ct
    F[:, 1, 0] -= 0.04 * fac * st * ct
    F[:, 1, 1] -= 0.04 * fac * ct * ct
    key, slots, w, off, mass, gv, xy = cl.p2g(xp, vol, np.zeros_like(xp), np.zeros((len(xp), 2, 2)), g, stress_dt=DT36, F=F)
    gv0 = gv.copy()
    am = pilot.RigidDisk(x=AM_R2.copy(), v=np.zeros(2), theta=0.0, omega=0.0, radius=R_AM, mass=math.inf, inertia=math.inf)
    st1 = pilot.project_disk_se_contact(xy, mass, gv, am, DT36, g, mu=0.5, bilateral=False, n_sweeps=6)
    dx, dy = xy[:, 0] - AM_R2[0], xy[:, 1] - AM_R2[1]
    dist = np.hypot(dx, dy)
    nx = np.where(dist > 1e-12, dx / dist, 0.0)
    ny = np.where(dist > 1e-12, dy / dist, 1.0)
    jn = mass * ((gv[:, 0] - gv0[:, 0]) * nx + (gv[:, 1] - gv0[:, 1]) * ny)
    act = jn > 0.0
    return xp, np.arctan2(dx[act], dy[act]), int(act.sum()), st1["active_nodes"], h


def eq_delta_1d_blade(c: int, y_b: float, a0: float = 0.08) -> float:
    """Mirror of agy eq_delta_1d for the flat blade (pinned project_top_blade_unilateral, vy_blade = 0):
    a particle column below the blade, uniform upward grid velocity a0*dt, nodes with y >= y_b - h are
    candidates, allow = max(y_b - y_node, 0)/dt.  Returns delta_top/h = (y_b - material top edge)/h at
    the shallowest position where the top particle no longer moves up (negative = above the face)."""
    g = round(c / 0.06)
    h = 1.0 / g
    s = 0.5 * h

    def v_top(dp_h: float) -> float:
        ys = y_b - 0.25 * h - dp_h * h - np.arange(20) * s
        yg = ys * g
        base = np.floor(yg - 0.5).astype(int)
        f = yg - base
        w = np.column_stack([0.5 * (1.5 - f) ** 2, 0.75 - (f - 1.0) ** 2, 0.5 * (f - 0.5) ** 2])
        nodes = base[:, None] + np.array([0, 1, 2])[None, :]
        key, inv = np.unique(nodes.ravel(), return_inverse=True)
        inv = inv.reshape(nodes.shape)
        gv = np.full(len(key), a0 * DT36)
        yn = key * h
        for k in range(len(key)):
            if yn[k] >= y_b - h:
                allow = max(y_b - yn[k], 0.0) / DT36
                vc = gv[k] - allow
                if vc > 0.0:
                    gv[k] -= vc
        return float(np.sum(w[0] * gv[inv[0]]))

    lo, hi = -2.5, 1.5
    for _ in range(55):
        mid = 0.5 * (lo + hi)
        if v_top(mid) <= 1e-12:
            lo = mid
        else:
            hi = mid
    return lo


def main() -> None:
    print("=== (r2-e) G-S crown-phase contamination, bin edges, T5 per call (0 MPM steps) ===")
    print(f"draft sha256 = {hashlib.sha256(DRAFT.read_bytes()).hexdigest()}  ({DRAFT.relative_to(REPO)})")

    print("\n[e1] 1D crown unilateral equilibrium delta_eq/h (agy eq_delta_1d) -> G-S rule (18/24/36c)")
    for label, y_am in (("r1 AM=0.217", 0.217), ("r2 AM=0.220", 0.220)):
        ds = [agy.eq_delta_1d(c, y_am) for c in (18, 24, 36)]
        rec = [agy.eq_delta_1d(c, y_am) for c in (12, 48)]
        cat, dev = gs_category(ds)
        print(f"  {label}: 18c={ds[0]:+.3f}h 24c={ds[1]:+.3f}h 36c={ds[2]:+.3f}h | max dev from mean {dev * 100:.1f}% -> {cat}"
              f"  (record: 12c={rec[0]:+.3f}h 48c={rec[1]:+.3f}h)")

    print("\n[e2] 2D curved-arc equilibrium median delta_eq/h (agy curved_arc_eq_delta) -> G-S rule")
    for L in (0.015, 0.025, 0.030, 0.035, 0.040, 0.050, 0.060):
        out = []
        for y_am in (0.217, 0.220):
            ds = [agy.curved_arc_eq_delta(c, y_am, L) for c in (18, 24, 36)]
            cat, dev = gs_category(ds)
            out.append(f"AM={y_am:.3f} ({ds[0]:+.2f},{ds[1]:+.2f},{ds[2]:+.2f}) dev={dev * 100:4.1f}% {cat:11s}")
        print(f"  L={L:.3f}: " + " | ".join(out))

    print("\n[e3] bin edges (C3R1-P301): r1 = floor bins, no trim | r2 = max(1, ceil) bins, +-w/2 single-node pad, end empty bins trimmed")
    for c in (18, 24, 36):
        g = round(c / 0.06)
        h = 1.0 / g
        x, _, _, _ = cs.seed_halfcell_int(SE_R2, c)
        phi_p = np.arctan2(x[:, 0] - AM_R2[0], x[:, 1] - AM_R2[1])
        r1 = bins_r1(np.array([0.0]), phi_p, h)
        r2 = bins_r2(np.array([0.0]), phi_p, h)
        print(f"  single crown node, {c}c, particles = whole r2 disc: r1 n={r1['n']} defined={r1['defined']}"
              f" | r2 n={r2['n']} empty={r2['empty']} defined={r2['defined']}")
    worst_r1 = 0.0
    for c in (18, 24, 36):
        for Lh in (3, 4, 5, 6, 8):
            xp, phi_n, n_act, pin_act, h = patch_contact(Lh / round(c / 0.06), c)
            phi_p = np.arctan2(xp[:, 0] - AM_R2[0], xp[:, 1] - AM_R2[1])
            r1 = bins_r1(phi_n, phi_p, h)
            r2 = bins_r2(phi_n, phi_p, h)
            frac = r1["empty"] / max(r1["n"], 1)
            worst_r1 = max(worst_r1, frac)
            print(f"  narrow patch {c}c L={Lh}h (particles = contact layer only): reaction nodes {n_act} (= pin active_nodes {pin_act})"
                  f" span={(phi_n.max() - phi_n.min()) * R_AM / h:.2f}h | r1 n={r1['n']} empty={r1['empty']} ({frac * 100:.0f}%) defined={r1['defined']}"
                  f" | r2 n={r2['n']} trimmed end={r2['trimmed']} kept={r2['kept']} kept empty={r2['kept_empty']} defined={r2['defined']}")
    print(f"  -> worst r1 empty fraction in this model = {worst_r1 * 100:.0f}% (the end bins beyond the layer; not > 50 % here)")

    print("\n[e4] T5 per call (agy [5] state at AM 0.220): count(m dv.n > 0) per projection call vs pinned active_nodes")
    g = 400
    am_c = AM_R2.copy()
    se_c = np.array([0.50, 0.220 + R_AM + R_SE - 0.002])
    x, vol, _, _ = cs.seed_halfcell_int(se_c, 24)
    v = np.zeros_like(x)
    v[:, 1] = -V_B
    key, slots, w, off, mass, gv, xy = cl.p2g(x, vol, v, np.zeros((len(x), 2, 2)), g)
    am = pilot.RigidDisk(x=am_c.copy(), v=np.zeros(2), theta=0.0, omega=0.0, radius=R_AM, mass=math.inf, inertia=math.inf)
    dx, dy = xy[:, 0] - am_c[0], xy[:, 1] - am_c[1]
    dist = np.hypot(dx, dy)
    nx, ny = np.where(dist > 1e-12, dx / dist, 0.0), np.where(dist > 1e-12, dy / dist, 1.0)
    pre1 = gv.copy()
    st1 = pilot.project_disk_se_contact(xy, mass, gv, am, DT36, g, mu=0.5, bilateral=False, n_sweeps=6)
    post1 = gv.copy()
    pilot.project_top_blade_unilateral(xy, mass, gv, se_c[1] - R_SE + 0.005, 0.0, -2.0 * V_B, DT36, g, mu=0.5)
    pre2 = gv.copy()
    st2 = pilot.project_disk_se_contact(xy, mass, gv, am, DT36, g, mu=0.5, bilateral=False, n_sweeps=6)
    post2 = gv.copy()
    a1 = mass * ((post1[:, 0] - pre1[:, 0]) * nx + (post1[:, 1] - pre1[:, 1]) * ny) > 0.0
    a2 = mass * ((post2[:, 0] - pre2[:, 0]) * nx + (post2[:, 1] - pre2[:, 1]) * ny) > 0.0
    print(f"  st1: count={int(a1.sum())} pin active_nodes={st1['active_nodes']} (match {int(a1.sum()) == st1['active_nodes']})"
          f" | st2: count={int(a2.sum())} pin active_nodes={st2['active_nodes']} (match {int(a2.sum()) == st2['active_nodes']})"
          f" | |st1 U st2|={int((a1 | a2).sum())} vs sum {st1['active_nodes'] + st2['active_nodes']}"
          f" -> T5 = per call; the reaction-node set of section 4-3 = the union")

    print("\n[e5] blade DWELL face phase (self-found · outside the agy verdict · question only)")
    H, H_REF, G0 = 0.063, 0.005, 0.6 / 200.0
    u_pinch = 0.40 * H + 0.8 * H_REF
    net = u_pinch - 0.5 * H_REF - G0
    print(f"  u_pinch={u_pinch:.4f} · net disc compression={net:.4f} ({net / 0.06 * 100:.2f}% D_SE)")
    print(f"  check: same mirror model with the face on a node -> delta_top/h = {eq_delta_1d_blade(24, 0.44):+.3f} (AM side, agy: -0.750)")
    for label, se_y in (("r0 = r2 (SE 0.433)", 0.433), ("r1 (SE 0.430)", 0.430)):
        y_end = se_y + R_SE + 0.5 * H_REF - u_pinch
        parts = []
        for c in (18, 24, 36):
            g = round(c / 0.06)
            h = 1.0 / g
            phi = (y_end * g) % 1.0
            d = eq_delta_1d_blade(c, y_end)
            dcomp = (d - (-0.75)) * h                       # vs an on-node face (-0.75h)
            parts.append(f"{c}c phi_b={phi:.2f} delta_top={d:+.3f}h eff.compression {dcomp / net * 100:+.1f}%")
        print(f"  {label}: y_b,end={y_end:.4f} | " + " | ".join(parts))
    print("  -> the AM crown is on a node in r2 (phi_cr = 0), the blade face is not (r0 = r2 and r1 alike):"
          " a non-monotone O(h) offset of the effective compression remains on the blade side.")


if __name__ == "__main__":
    main()
