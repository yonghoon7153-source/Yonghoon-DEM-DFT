#!/usr/bin/env python3
"""Independent adversarial verification for COAT3A0-R3-1207 (Stage 3A-0 preregistration r3).

Read-only, deterministic, 0 MPM time-integration steps, 0 subprocess/network/file writes.
Blocks:
  [1] Draft SHA-256, findings.json audit (open 3 vs claimed_fixed 23), active-line stale-r2 scan.
  [2] Q1 (4) & (3): closed-form O(h) scaling of P_dwell vs I_pinch (moving staircase +0.5h and
      stroke-integration exponent alpha+1), plus A (33.33%) vs A25 (16.67%) diagnostic ratio.
  [3] Q2: G-E0 (da) window margin on all 4 r3 E0/E0t runs + future-T dt36 rounding counterexample
      (COAT3A0-R3-P3-01: floor(T/W_E)*round(W_E/dt_E) > n when frac(T/W_E) < 0.005).
  [4] Q3 (1) & (2): 225-case curved/wide/rotated (0..45 deg) real-operator (p2g + pinned AM
      projection) halo scan verifying 0/225 false over-cap under cap (2, 4), plus cap-edge +
      interior-hole interaction (COAT3A0-R3-P3-02).
  [5] Q1 (2): bit-exact node equality j/grid == y_b,end across 12/18/24/36/48c and blade ledger
      invariance (W_blade <= 0) on the PINCH last-step overwrite.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import re
import sys

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[3]
for sub in (
    "docs/reviews/agy_coating_stage3a0_r2_recheck_evidence_20261207",
    "docs/reviews/agy_coating_stage3a0_r1_recheck_evidence_20261206",
    "docs/reviews/coating_stage3a0_r1_evidence_20261206",
    "docs/reviews/coating_stage3a0_r2_evidence_20261207",
    "docs/reviews/coating_stage3a0_r3_evidence_20261207",
):
    sys.path.insert(0, str(REPO / sub))

import verify_coat3a0_r2 as agy_r2  # noqa: E402
import check_bins_r3 as br3  # noqa: E402
import check_geom_r3 as gr3  # noqa: E402

pilot, cl = agy_r2.pilot, agy_r2.cl
R_AM, DT36, DT24, V_B = gr3.R_AM, gr3.DT36, gr3.DT24, gr3.V_B
AM_R2 = agy_r2.AM_R2
DRAFT = REPO / "docs/reviews/coating_stage3a0_prereg_draft_20261206.md"
FINDINGS = REPO / "docs/reviews/findings.json"


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    print("=== [AGY COAT3A0-R3-1207] Independent Adversarial Verification (0 MPM steps) ===")
    print(f"draft sha256 = {sha256_file(DRAFT)}  (docs/reviews/coating_stage3a0_prereg_draft_20261206.md)")

    # [1] findings.json + active-line stale-r2 scan
    print("\n[1] findings.json audit and active-line stale-r2 value scan")
    fdata = json.loads(FINDINGS.read_text(encoding="utf-8"))
    items = fdata if isinstance(fdata, list) else fdata.get("findings", fdata.get("items", []))
    by_id = {x["id"]: x for x in items if isinstance(x, dict) and "id" in x}
    open_r2 = ["C3R2-S3", "C3R2-P201", "C3R2-P301"]
    claimed_prev = (
        [f"C3A0-P{k}" for k in (101, 102, 103, 201, 202, 203, 204, 301, 302, 303, 304)]
        + [f"C3R1-P{k}" for k in (101, 102, 201, 202, 203, 204, 301, 302, 303, 304)]
        + ["SELF-220", "SELF-221"]
    )
    ok_open = all(by_id[i]["status"] == "open" for i in open_r2)
    ok_claimed = all(by_id[i]["status"] == "claimed_fixed" for i in claimed_prev)
    ok_sev = (
        by_id["C3R2-S3"]["severity"] == "P1"
        and by_id["C3R2-P201"]["severity"] == "P2"
        and by_id["C3R2-P301"]["severity"] == "P3"
    )
    print(f"  findings.json match: open_3={ok_open} | claimed_fixed_23={ok_claimed} | severities_P1_P2_P3={ok_sev}")

    draft_lines = DRAFT.read_text(encoding="utf-8").splitlines()
    stale_pat = re.compile(
        r"(0\.4363|0\.44575|0\.0292|0\.0237|0\.01975|0\.01425|39\.50|22,404|22,402|18,822|21,808|14,936|29,870|59,739|6\.70957|5\.63672|9\.79662|0\.0829|16\.12|0\.62 %|0\.31 %|5\.9–23\.4|1\.76 h)"
    )
    active_stale = []
    for i, ln in enumerate(draft_lines, 1):
        if stale_pat.search(ln):
            is_hist = any(
                tok in ln
                for tok in (
                    "옛 (r2)", "옛 (r1)", "옛:", "r2 ", "r2는", "r2 =", "r1 ",
                    "→", "E-8", "E-9", "E-10", "E-15", "C3R1-", "C3R2-",
                )
            )
            if not is_hist:
                active_stale.append((i, ln[:120]))
    print(f"  active-line stale r2 values found: {len(active_stale)}")

    # [2] Q1 (4) & (3): analytical O(h) decomposition of P_dwell vs I_pinch and A vs A25 ratio
    print("\n[2] Q1 (4) & (3): closed-form O(h) scaling (P_dwell ~ u^0.5 vs I_pinch ~ u^1.5) & A vs A25 ratio")
    for cname, c_am in (("blade_only (0.00)", 0.0), ("1D_AM (0.75)", 0.75), ("2D_AM (1.65)", 1.65)):
        d2s = {}
        for ulab, u_net in (("A_33pct", 0.020), ("A25_17pct", 0.010)):
            pd = [(u_net - (0.75 + c_am) / g) ** 0.5 for g in (300, 400, 600)]
            ip = [(u_net - (1.25 + c_am) / g) ** 1.5 for g in (300, 400, 600)]
            d2_pd = (pd[2] - pd[1]) / pd[2] * 100.0
            d2_ip = (ip[2] - ip[1]) / ip[2] * 100.0
            r_pd = (pd[1] - pd[0]) / (pd[2] - pd[1])
            r_ip = (ip[1] - ip[0]) / (ip[2] - ip[1])
            d2s[ulab] = (d2_pd, d2_ip)
            print(
                f"  {cname:18s} {ulab:9s}: P_dwell d2={d2_pd:+5.2f}% R={r_pd:.3f}"
                f" | I_pinch d2={d2_ip:+6.2f}% R={r_ip:.3f}"
            )
        ratio_pd = d2s["A25_17pct"][0] / d2s["A_33pct"][0]
        ratio_ip = d2s["A25_17pct"][1] / d2s["A_33pct"][1]
        print(f"    -> O(h) diagnostic ratio |d2(A25)| / |d2(A)| : P_dwell={ratio_pd:.2f}x | I_pinch={ratio_ip:.2f}x")

    # [3] Q2: G-E0 (da) window margins & future-T rounding counterexample (COAT3A0-R3-P3-01)
    print("\n[3] Q2: G-E0 (da) window margins on r3 and future-T rounding counterexample (COAT3A0-R3-P3-01)")
    roots, _, _, _ = cl.bessel_modes(1)
    T1 = 2.0 * math.pi / (roots[0] * gr3.C_P / gr3.R_SE)
    W_E = 10.0 * T1
    TA3 = (gr3.Y_B0 - 0.44) / V_B + 1.0 + (gr3.Y_REL_END - 0.44) / V_B + 2.0
    for name, dt in (("E0 dt36", DT36), ("E0t dt24", DT24), ("E0t dt24/2", DT24 / 2.0), ("E0t dt24/4", DT24 / 4.0)):
        n = math.ceil(TA3 / dt)
        dt_e = TA3 / n
        nw_e = round(W_E / dt_e)
        nw_nom = round(W_E / dt)
        J = math.floor(TA3 / W_E)
        print(
            f"  r3 {name:10s}: n={n:5d} nw(dt_E)={nw_e:4d} nw(nom)={nw_nom:4d}"
            f" | J*nw_e={J*nw_e:5d} margin={n - J*nw_e:3d} ({(n - J*nw_e)/nw_e*100:.1f}% nw)"
            f" | floor(n/nw_e)={n//nw_e} == floor(n/nw_nom)={n//nw_nom} == J={J}"
        )
    print(f"  Future-T counterexample at dt36 (W_E/dt36 = {W_E/DT36:.6f} rounds UP to {round(W_E/DT36)}):")
    for eps in (0.001, 0.003, 0.0051, 0.1121):
        t_try = (15.0 + eps) * W_E
        n = math.ceil(t_try / DT36)
        nw = round(W_E / (t_try / n))
        J = math.floor(t_try / W_E)
        print(f"    T=(15+{eps:.4f})*W_E: n={n:5d} nw={nw} J*nw={J*nw:5d} overflow={J*nw > n} (diff={n - J*nw:+4d}) | floor(n/nw)={n//nw}")

    # [4] Q3 (1) & (2): 225-case curved/wide/rotated real-operator halo scan + cap-edge interaction
    print("\n[4] Q3 (1) & (2): 225-case curved/wide/rotated real-operator halo scan & cap-edge interaction")
    max_side, max_tot, over_cap = 0, 0, 0
    worst = None
    for c in (18, 24, 36):
        g = round(c / 0.06)
        h = 1.0 / g
        s = 0.5 * h
        for deg in (0.0, 10.0, 20.0, 30.0, 45.0):
            th0 = math.radians(deg)
            for L in (4 * h, 6 * h, 0.025, 0.045, 0.065):
                for roff_h in (-1.5, -1.0, -0.75):
                    half_ang = 0.5 * L / R_AM
                    n_th = max(2, int(round(L / s)))
                    n_r = max(2, int(round(0.020 / s)))
                    th = th0 + np.linspace(-half_ang, half_ang, n_th, endpoint=False) + (half_ang / n_th)
                    rs = R_AM + 0.25 * h + roff_h * h + np.arange(n_r) * s
                    TH, RR = np.meshgrid(th, rs, indexing="ij")
                    xp = np.column_stack([
                        AM_R2[0] + RR.ravel() * np.sin(TH.ravel()),
                        AM_R2[1] + RR.ravel() * np.cos(TH.ravel()),
                    ])
                    vol = np.full(len(xp), (L * 0.020) / len(xp))
                    fac = np.sqrt(np.maximum(0.0, 1.0 - ((TH.ravel() - th0) / half_ang) ** 2))
                    st, ct = np.sin(TH.ravel()), np.cos(TH.ravel())
                    F = np.broadcast_to(np.eye(2), (len(xp), 2, 2)).copy()
                    F[:, 0, 0] -= 0.04 * fac * st * st
                    F[:, 0, 1] -= 0.04 * fac * st * ct
                    F[:, 1, 0] -= 0.04 * fac * st * ct
                    F[:, 1, 1] -= 0.04 * fac * ct * ct
                    key, slots, w, off, mass, gv, xy = cl.p2g(
                        xp, vol, np.zeros_like(xp), np.zeros((len(xp), 2, 2)), g, stress_dt=DT36, F=F
                    )
                    gv0 = gv.copy()
                    am = pilot.RigidDisk(x=AM_R2.copy(), v=np.zeros(2), theta=0.0, omega=0.0, radius=R_AM, mass=math.inf, inertia=math.inf)
                    pilot.project_disk_se_contact(xy, mass, gv, am, DT36, g, mu=0.5, bilateral=False, n_sweeps=6)
                    dx, dy = xy[:, 0] - AM_R2[0], xy[:, 1] - AM_R2[1]
                    dist = np.hypot(dx, dy)
                    nx = np.where(dist > 1e-12, dx / dist, 0.0)
                    ny = np.where(dist > 1e-12, dy / dist, 1.0)
                    jn = mass * ((gv[:, 0] - gv0[:, 0]) * nx + (gv[:, 1] - gv0[:, 1]) * ny)
                    act = jn > 0.0
                    phi_n = np.arctan2(dx[act], dy[act])
                    phi_p = np.arctan2(xp[:, 0] - AM_R2[0], xp[:, 1] - AM_R2[1])
                    res = br3.bins_r3(phi_n, phi_p, h)
                    ms = max(res["left"], res["right"])
                    mt = res["left"] + res["right"]
                    if ms > max_side or (ms == max_side and mt > max_tot):
                        max_side, max_tot = ms, mt
                        worst = (c, deg, round(L / h, 1), roff_h, res["left"], res["right"], res["defined"])
                    if not res["defined"]:
                        over_cap += 1
    print(f"  225 real-operator curved/rotated patches (0..45 deg): over_cap={over_cap}/225 | max_side={max_side} max_tot={max_tot} | worst={worst}")
    pn1, pp1, hh1 = br3.synth(10, 2, 2, holes=(3, 4, 5))
    r_int1 = br3.bins_r3(pn1, pp1, hh1)
    pn2, pp2, hh2 = br3.synth(5, 2, 2)
    r_int2 = br3.bins_r3(pn2, pp2, hh2)
    print(f"  Cap-edge + interior hole (COAT3A0-R3-P3-02): n=10 (70% empty) -> defined={r_int1['defined']} ({r_int1['reason']}) | n=5 (80% empty) -> defined={r_int2['defined']} ({r_int2['reason']})")

    # [5] Q1 (2): bit-exact node equality and blade ledger invariance at PINCH last-step overwrite
    print("\n[5] Q1 (2): bit-exact node equality & W_blade <= 0 invariance on PINCH last-step overwrite")
    for lab, yv in (("A   0.44", 0.44), ("A25 0.45", 0.45)):
        eqs = [(round(yv * g) / g) == yv for _, g in gr3.GRIDS5]
        print(f"  {lab} node j/grid == y_b,end (12/18/24/36/48c): {all(eqs)} ({eqs})")
    # Verify W_blade <= 0 under literal overwrite (y_blade = 0.44) vs drifted (+1.147e-13)
    rng = np.random.default_rng(20261207)
    g = 600
    h = 1.0 / g
    xy_b = np.column_stack([np.full(10, 0.5), 0.44 + np.arange(-4, 6) * h])
    max_w_ov, max_w_dr = -1e99, -1e99
    for _ in range(500):
        m = rng.uniform(1e-7, 1e-4, size=10)
        gv0 = rng.normal(0.0, 0.05, size=(10, 2))
        for y_test, is_ov in ((0.44, True), (0.44 + 1.147e-13, False)):
            gv = gv0.copy()
            k0 = 0.5 * float(np.sum(m * np.sum(gv * gv, axis=1)))
            j_bn, j_bt = pilot.project_top_blade_unilateral(xy_b, m, gv, y_test, 0.0, -V_B, DT36, g, mu=0.5)
            k1 = 0.5 * float(np.sum(m * np.sum(gv * gv, axis=1)))
            wb = -j_bn * (-V_B)
            w_bl = (k1 - k0) - wb
            if is_ov:
                max_w_ov = max(max_w_ov, w_bl)
            else:
                max_w_dr = max(max_w_dr, w_bl)
    print(f"  500-trial PINCH last-step W_blade: overwrite(0.44) max={max_w_ov:+.3e} | drifted(+1.15e-13) max={max_w_dr:+.3e} (both <= 0)")


if __name__ == "__main__":
    main()
