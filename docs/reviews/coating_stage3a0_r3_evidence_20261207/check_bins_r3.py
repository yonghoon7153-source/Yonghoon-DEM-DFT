#!/usr/bin/env python3
"""Stage 3A-0 r3 evidence (r3-b) - cap on the contiguous empty end bins of the delta_eq bin read-out (C3R2-P301).

Read-only.  No file writes, no subprocess, no network.  0 MPM time steps (histogram arithmetic; the real
P2G + pinned AM projection patch of check_gs_r2 [e3], imported unchanged).

r2 rule (check_gs_r2.bins_r2, imported unchanged): contiguous empty end bins are trimmed without a limit.
r3 rule (bins_r3 below): trim at most 2 bins per side and at most 4 in total; if more would have to be
trimmed, the read-out is undefined (defined = False, reason END_TRIM_OVER_CAP, both run lengths kept).
Basis: the quadratic B-spline physical halo is +-1.5 h -> a normal empty end run is <= ceil(1.5) = 2 per
side (agy COAT3A0-R2-P3-01).

Tests (expected values fixed before running; every case is run through both rules):
  [p1] agy counterexample (verify_coat3a0_r2 [6]): particles over 2 bins, defect halo over 40 bins
       -> r2 defined True (defect hidden) | r3 defined False.  Plus a 3-bin one-sided halo.
  [p2] normal halos: single crown node over the whole r2 disc, and the narrow contact-layer patches of
       check_gs_r2 [e3] (real P2G + pinned projection, 18/24/36c, L = 3/4/5/6/8 h) -> r3 still defined True.
  [p3] boundaries (synthetic, 10 bins): (left, right) empty runs (0,0) (1,1) (2,0) (0,2) (1,2) (2,2) -> True ·
       (3,0) (0,3) (3,1) (2,3) (3,2) (5,0) -> False · plus a middle hole (half rule unchanged) and all-empty.
"""
from __future__ import annotations

import hashlib
import math
import pathlib
import sys

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[3]
for sub in ("docs/reviews/agy_coating_stage3a0_r1_recheck_evidence_20261206",
            "docs/reviews/coating_stage3a0_r1_evidence_20261206",
            "docs/reviews/coating_stage3a0_r2_evidence_20261207"):
    sys.path.insert(0, str(REPO / sub))

import check_gs_r2 as gsr2  # noqa: E402  (r2 evidence, unchanged)

R_AM = gsr2.R_AM
DRAFT = REPO / "docs/reviews/coating_stage3a0_prereg_draft_20261206.md"
CAP_SIDE, CAP_TOTAL = 2, 4


def bins_r3(phi_nodes, phi_p, h, cap_side=CAP_SIDE, cap_total=CAP_TOTAL):
    """r2 bin construction unchanged; end trimming capped (one side <= cap_side, total <= cap_total)."""
    w = h / R_AM
    lo, hi = float(phi_nodes.min()), float(phi_nodes.max())
    if hi - lo < w:
        c = 0.5 * (lo + hi)
        lo, hi = c - 0.5 * w, c + 0.5 * w
    n = max(1, int(math.ceil((hi - lo) / w - 1e-12)))
    cnt = np.histogram(phi_p, bins=np.linspace(lo, hi, n + 1))[0]
    empty = cnt == 0
    if bool(empty.all()):
        return dict(n=n, left=n, right=0, trimmed=0, kept=0, kept_empty=0, defined=False, reason="ALL_EMPTY")
    left = int(np.argmax(~empty))
    right = int(np.argmax(~empty[::-1]))
    if left > cap_side or right > cap_side or left + right > cap_total:
        return dict(n=n, left=left, right=right, trimmed=0, kept=n, kept_empty=int(empty.sum()),
                    defined=False, reason="END_TRIM_OVER_CAP")
    kept = empty[left:n - right]
    ok = int(kept.sum()) * 2 <= len(kept)
    return dict(n=n, left=left, right=right, trimmed=left + right, kept=len(kept), kept_empty=int(kept.sum()),
                defined=ok, reason="OK" if ok else "HALF_EMPTY")


def synth(n_bins, left, right, holes=(), cells=24):
    """n_bins bins of width w = h/R_AM exactly; one particle at the centre of every non-empty bin."""
    h = 1.0 / round(cells / 0.06)
    w = h / R_AM
    phi_nodes = np.array([0.0, n_bins * w])
    filled = [i for i in range(left, n_bins - right) if i not in holes]
    phi_p = np.array([(i + 0.5) * w for i in filled]) if filled else np.array([-1.0])
    return phi_nodes, phi_p, h


def show(tag, r2, r3, expect):
    t2 = "PASS" if r2["defined"] == expect else "FAIL"
    t3 = "PASS" if r3["defined"] == expect else "FAIL"
    print(f"  {tag:58s} expect {str(expect):5s} | r2 n={r2['n']:2d} trimmed={r2.get('trimmed', 0):2d} defined={str(r2['defined']):5s} [{t2}]"
          f" | r3 left={r3['left']:2d} right={r3['right']:2d} defined={str(r3['defined']):5s} {r3['reason']:17s} [{t3}]")
    return t2 == "PASS", t3 == "PASS"


def main() -> None:
    print("=== (r3-b) delta_eq end-bin trimming cap (C3R2-P301) — r2 rule vs r3 rule (0 MPM steps) ===")
    print(f"draft sha256 = {hashlib.sha256(DRAFT.read_bytes()).hexdigest()}  ({DRAFT.relative_to(REPO)})")
    print(f"cap: one side <= {CAP_SIDE} bins, total <= {CAP_TOTAL} bins (quadratic B-spline halo +-1.5 h -> ceil(1.5) = 2 per side)")
    tally = {"r2": [0, 0], "r3": [0, 0]}

    def rec(ok2, ok3):
        tally["r2"][0] += ok2
        tally["r2"][1] += 1
        tally["r3"][0] += ok3
        tally["r3"][1] += 1

    print("\n[p1] defect halos (must be undefined)")
    h24 = 1.0 / 400.0
    w24 = h24 / R_AM
    phi_p = np.linspace(-0.8 * w24, 0.8 * w24, 30)
    phi_n = np.linspace(-20.0 * w24, 20.0 * w24, 41)
    rec(*show("agy [6]: particles 2 bins, halo 40 bins (24c)", gsr2.bins_r2(phi_n, phi_p, h24), bins_r3(phi_n, phi_p, h24), False))
    pn, pp, hh = synth(8, 3, 0)
    rec(*show("one-sided halo 3 bins (8 bins, 24c)", gsr2.bins_r2(pn, pp, hh), bins_r3(pn, pp, hh), False))

    print("\n[p2] normal halos (must stay defined) — whole r2 disc at a single crown node; check_gs_r2 [e3] patches")
    for c in (18, 24, 36):
        g = round(c / 0.06)
        h = 1.0 / g
        x, _, _, _ = gsr2.cs.seed_halfcell_int(gsr2.SE_R2, c)
        phi = np.arctan2(x[:, 0] - gsr2.AM_R2[0], x[:, 1] - gsr2.AM_R2[1])
        rec(*show(f"single crown node, whole disc, {c}c", gsr2.bins_r2(np.array([0.0]), phi, h),
                  bins_r3(np.array([0.0]), phi, h), True))
    worst = (0, 0)
    for c in (18, 24, 36):
        for Lh in (3, 4, 5, 6, 8):
            xp, phi_nn, n_act, pin_act, h = gsr2.patch_contact(Lh / round(c / 0.06), c)
            phi_pp = np.arctan2(xp[:, 0] - gsr2.AM_R2[0], xp[:, 1] - gsr2.AM_R2[1])
            r3 = bins_r3(phi_nn, phi_pp, h)
            worst = (max(worst[0], max(r3["left"], r3["right"])), max(worst[1], r3["left"] + r3["right"]))
            rec(*show(f"patch {c}c L={Lh}h (nodes {n_act} = pin {pin_act})", gsr2.bins_r2(phi_nn, phi_pp, h), r3, True))
    print(f"  -> largest normal end run in [p2]: one side {worst[0]} · total {worst[1]} (cap 2 · 4)")

    print("\n[p3] boundaries (synthetic, 10 bins at 24c; one particle per filled bin)")
    for (lft, rgt), exp in (((0, 0), True), ((1, 1), True), ((2, 0), True), ((0, 2), True), ((1, 2), True),
                            ((2, 2), True), ((3, 0), False), ((0, 3), False), ((3, 1), False), ((2, 3), False),
                            ((3, 2), False), ((5, 0), False)):
        pn, pp, hh = synth(10, lft, rgt)
        rec(*show(f"left {lft} right {rgt} (total {lft + rgt})", gsr2.bins_r2(pn, pp, hh), bins_r3(pn, pp, hh), exp))
    pn, pp, hh = synth(10, 1, 1, holes=(2, 3, 4, 5, 6))
    rec(*show("left 1 right 1, middle hole 5 of 8 kept bins (half rule)", gsr2.bins_r2(pn, pp, hh), bins_r3(pn, pp, hh), False))
    pn, pp, hh = synth(10, 1, 1, holes=(2, 3, 4, 5))
    rec(*show("left 1 right 1, middle hole 4 of 8 kept bins (half rule)", gsr2.bins_r2(pn, pp, hh), bins_r3(pn, pp, hh), True))
    pn, pp, hh = synth(10, 10, 0)
    rec(*show("all bins empty", gsr2.bins_r2(pn, pp, hh), bins_r3(pn, pp, hh), False))

    print(f"\nsummary: r2 rule {tally['r2'][0]}/{tally['r2'][1]} cases as expected | r3 rule {tally['r3'][0]}/{tally['r3'][1]}")


if __name__ == "__main__":
    main()
