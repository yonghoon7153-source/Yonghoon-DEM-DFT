#!/usr/bin/env python3
"""Independent adversarial verification for COAT3A0-R2-1207 (Stage 3A-0 preregistration r2).

Read-only, deterministic (fixed seed 20261207), 0 MPM time-integration steps, 0 subprocess/network/writes.
Blocks:
  [1] Draft SHA-256, findings.json consistency, G-E0 window bounds, r3 S3 geometry/step arithmetic.
  [2] Self-found S3 (COAT3A0-R2-P1-01): real 1-step project_top_blade_unilateral 1D equilibrium,
      G-C sensitivity across contact stiffness laws P ~ u_eff^alpha (P_dwell, Pbar_W, I_pinch, L_c),
      on-node fixes (0.4400 / 0.4300) vs half-node (0.4350) and per-grid snapping counterexamples.
  [3] Q2 (C3R1-P102 & COAT3A0-R2-P2-01): real 1-step stress-driven P2G + pinned AM projection on
      flat conformal + outer stress-free curved disc vs radially tapered loaded contact edges,
      plus At dt-ladder check.
  [4] Q4 (2) (C3R1-P202): 11,000-trial energy non-increase & cancellation stress test on real
      impact_pilot.project_disk_se_contact (fixed AM) and project_top_blade_unilateral.
  [5] Q5 & Q3 (C3R1-P203, C3R1-P201): unbanded vs [0.5, 2] f_1 FFT breakdown thresholds
      (exp drift, COM translation, 2nd radial mode) and short pulse dilution inside W_E.
  [6] Q7 (C3R1-P301 & COAT3A0-R2-P3-01): unbounded contiguous empty end-bin trimming counterexample
      and whole-disc overhanging non-contact halo median shift.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import sys

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "docs/reviews/agy_coating_stage3a0_r1_recheck_evidence_20261206"))
sys.path.insert(0, str(REPO / "docs/reviews/coating_stage3a0_r1_evidence_20261206"))
sys.path.insert(0, str(REPO / "docs/reviews/coating_stage3a0_r2_evidence_20261207"))

import verify_coat3a0_r1 as agy_r1  # noqa: E402
import check_gc_r1 as gcr1  # noqa: E402
import check_gs_r2 as gsr2  # noqa: E402

pilot = agy_r1.pilot
cl = agy_r1.cl
MAT = agy_r1.MAT
R_AM = agy_r1.R_AM
R_SE = agy_r1.R_SE
D_SE = 2.0 * R_SE
V_B = agy_r1.V_B
DT36 = agy_r1.DT36
AM_R2 = np.array([0.50, 0.220])
DRAFT = REPO / "docs/reviews/coating_stage3a0_prereg_draft_20261206.md"
FINDINGS = REPO / "docs/reviews/findings.json"
GRIDS = (300, 400, 600)
H_REF = 0.005
G0 = 0.003
H_NOM = D_SE + G0  # 0.063
Y_CR = 0.400
Y_B0 = 0.433 + R_SE + 0.5 * H_REF  # 0.4655
Y_REL_END = 0.433 + R_SE + 0.15 * H_NOM  # 0.47245
T1 = 0.041619
W_E = 10.0 * T1


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def blade_eq_1d_real_op(y_bend: float, g: int) -> float:
    """Exact 1D top-edge equilibrium delta_top/h under real pinned MAT.stencil + project_top_blade_unilateral."""
    h = 1.0 / g
    s = 0.5 * h

    def top_vy(y_top: float) -> float:
        ys = y_top - (np.arange(12) + 0.5) * s
        xs = np.full_like(ys, 0.5)
        pts = np.column_stack([xs, ys])
        nodes, w, _, _ = MAT.stencil(pts, g)
        key, slots = np.unique(nodes.ravel(), return_inverse=True)
        slots = slots.reshape(w.shape)
        m_p = np.ones(len(pts)) * (s * s)
        wm = m_p[:, None] * w
        flat = slots.ravel()
        mass = np.bincount(flat, weights=wm.ravel(), minlength=len(key))
        mom_y = np.bincount(flat, weights=(wm * 1e-4).ravel(), minlength=len(key))
        gv = np.zeros((len(key), 2))
        gv[:, 1] = np.divide(mom_y, mass, out=np.zeros_like(mom_y), where=mass > 0)
        xy = np.column_stack(np.divmod(key, g + 1)) / float(g)
        pilot.project_top_blade_unilateral(xy, mass, gv, y_bend, 0.0, 0.0, DT36, g, mu=0.0)
        return float(np.sum(w[0] * gv[slots[0], 1]))

    lo, hi = y_bend - 2.0 * h, y_bend + 3.0 * h
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if top_vy(mid) > 1e-12:
            lo = mid
        else:
            hi = mid
    return (y_bend - 0.5 * (lo + hi)) / h


def stress_patch_lc(L: float, c: int, r_center_h: float, r_edge_h: float, add_outer: bool = False) -> float:
    """Real 1-step stress-driven P2G + pinned AM projection on a curved patch (flat/outer or tapered)."""
    g = round(c / 0.06)
    h = 1.0 / g
    s = 0.5 * h
    half_ang = 0.5 * L / R_AM
    extra_s = 0.010 if add_outer else 0.0
    tot_half_ang = (0.5 * L + extra_s) / R_AM
    n_th = max(2, int(round((L + 2.0 * extra_s) / s)))
    n_r = max(2, int(round(0.025 / s)))
    th = np.linspace(-tot_half_ang, tot_half_ang, n_th, endpoint=False) + (tot_half_ang / n_th)
    u = th / half_ang
    r_eff = R_AM * R_SE / (R_AM + R_SE)
    pts_x, pts_y, facs, ths = [], [], [], []
    for t_val, u_val in zip(th, u):
        if add_outer:
            ex = max(0.0, abs(t_val * R_AM) - 0.5 * L)
            r0 = R_AM + r_center_h * h + (ex * ex) / (2.0 * r_eff)
        else:
            r0 = R_AM + (r_center_h + (r_edge_h - r_center_h) * (u_val * u_val)) * h
        rs = r0 + 0.25 * h + np.arange(n_r) * s
        pts_x.append(AM_R2[0] + rs * math.sin(t_val))
        pts_y.append(AM_R2[1] + rs * math.cos(t_val))
        fac_v = math.sqrt(max(0.0, 1.0 - u_val * u_val)) if abs(u_val) < 1.0 else 0.0
        facs.append(np.full(n_r, fac_v))
        ths.append(np.full(n_r, t_val))
    xp = np.column_stack([np.concatenate(pts_x), np.concatenate(pts_y)])
    fac = np.concatenate(facs)
    th_all = np.concatenate(ths)
    vol = np.full(len(xp), ((L + 2.0 * extra_s) * 0.025) / len(xp))
    st, ct = np.sin(th_all), np.cos(th_all)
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
    if not np.any(act):
        return 0.0
    s_arc = R_AM * np.arctan2(dx[act], dy[act])
    wj = jn[act]
    sb = float(np.sum(wj * s_arc) / np.sum(wj))
    return math.sqrt(12.0 * float(np.sum(wj * (s_arc - sb) ** 2) / np.sum(wj)))


def rule_at(x1: float, x2: float, x4: float, sat: float = 0.020) -> bool:
    d1, d2 = x2 - x1, x4 - x2
    if abs(d2) > 0.05 * abs(x4):
        return False
    if abs(d1) <= sat * abs(x4) and abs(d2) <= sat * abs(x4):
        return True
    if d1 * d2 <= 0.0:
        return False
    r = abs(d1) / abs(d2)
    return 1.414 <= r <= 8.0


def main() -> None:
    print("=== [AGY COAT3A0-R2-1207] Independent Adversarial Verification (0 MPM steps) ===")
    print(f"draft sha256 = {sha256_file(DRAFT)}  (docs/reviews/coating_stage3a0_prereg_draft_20261206.md)")

    # [1] findings.json + G-E0 window bounds + r3 S3 geometry/steps
    print("\n[1] findings.json status audit, G-E0 window bounds, and r3 S3 step/window arithmetic")
    fdata = json.loads(FINDINGS.read_text(encoding="utf-8"))
    items = fdata if isinstance(fdata, list) else fdata.get("findings", fdata.get("items", []))
    by_id = {x["id"]: x for x in items if isinstance(x, dict) and "id" in x}
    open_r1 = [f"C3R1-P{k}" for k in (101, 102, 201, 202, 203, 204, 301, 302, 303, 304)]
    reopen_r0 = ["C3A0-P102", "C3A0-P103"]
    claimed_r0 = [f"C3A0-P{k}" for k in (101, 201, 202, 203, 204, 301, 302, 303, 304)] + ["SELF-220", "SELF-221"]
    ok_open = all(by_id[i]["status"] == "open" for i in open_r1 + reopen_r0)
    ok_claimed = all(by_id[i]["status"] == "claimed_fixed" for i in claimed_r0)
    ok_self_sev = (by_id["SELF-220"]["severity"] == "P2" and by_id["SELF-221"]["severity"] == "P2")
    print(f"  findings.json match: open_12={ok_open} | claimed_fixed_11={ok_claimed} | SELF-220/221_P2={ok_self_sev}")

    # G-E0 window fit check across r2 E0 / E0t
    T_r2 = 6.709568
    dt24 = 0.35 / (400.0 * 1.94759)
    for label, dt_val in [("E0 dt36", DT36), ("E0t dt24", dt24), ("E0t dt24/2", dt24 / 2.0), ("E0t dt24/4", dt24 / 4.0)]:
        n_tot = math.ceil(T_r2 / dt_val)
        n_w = round(W_E / (T_r2 / n_tot))
        print(f"  G-E0 {label:10s}: n_steps={n_tot:5d} n_w={n_w:4d} 16*n_w={16*n_w:5d} <= n_steps: {16*n_w <= n_tot}")

    print("  r3 candidate geometries (18/24/36c common nodes = 1/100 multiples):")
    for label, u_net in [
        ("r2 current (39.50%, y_b=0.4363)", 0.0237),
        ("r3 opt-A1  (33.33%, y_b=0.4400)", 0.0200),
        ("r3 opt-A2  (50.00%, y_b=0.4300)", 0.0300),
        ("r2 A25     (23.75%, y_b=0.44575)", 0.01425),
        ("r3 A25-opt (16.67%, y_b=0.4500)", 0.0100),
    ]:
        y_bend = 0.460 - u_net
        u_pinch = Y_B0 - y_bend
        u_rel = Y_REL_END - y_bend
        t_p, t_d, t_r, t_h = u_pinch / V_B, 1.0, u_rel / V_B, 2.0
        t_tot = t_p + t_d + t_r + t_h
        n_a = [math.ceil(t_val / DT36) for t_val in (t_p, t_d, t_r, t_h)]
        n_e0 = math.ceil(t_tot / DT36)
        n_win = int(math.floor(t_tot / W_E))
        phis = [round((y_bend * g) % 1.0, 4) for g in (200, 300, 400, 600, 800)]
        phis = [0.0 if (abs(p) < 1e-9 or abs(p - 1.0) < 1e-9) else p for p in phis]
        print(f"    {label:32s}: u_pinch={u_pinch:.5f} T={t_tot:.5f} n_A={sum(n_a):5d} n_E0={n_e0:5d} win={n_win}+1 phis={phis}")

    # [2] Self-found S3 (COAT3A0-R2-P1-01)
    print("\n[2] Self-found S3 (COAT3A0-R2-P1-01): real-operator 1D blade eq & G-C breakdown")
    for label, y_bend in [
        ("r2  y_b=0.43630", 0.43630),
        ("A1  y_b=0.44000", 0.44000),
        ("A2  y_b=0.43000", 0.43000),
        ("A25 y_b=0.44575", 0.44575),
    ]:
        eqs = [blade_eq_1d_real_op(y_bend, g) for g in GRIDS]
        print(f"  real-op 1D eq delta_top/h ({label}): 18c={eqs[0]:+.4f}h 24c={eqs[1]:+.4f}h 36c={eqs[2]:+.4f}h")

    print("  P_dwell G-C sweep over P ~ u_eff^alpha (alpha in {0.50, 0.75, 1.00, 1.50} x c_AM in {0, 0.75, 2D}):")
    c_am_cases = [("blade_only", (0.0, 0.0, 0.0)), ("1D_AM", (0.75, 0.75, 0.75)), ("2D_AM", (1.69, 1.67, 1.64))]
    for label, y_bend, u_net in [
        ("r2  39.50% (0.4363)", 0.4363, 0.0237),
        ("A1  33.33% (0.4400)", 0.4400, 0.0200),
        ("A2  50.00% (0.4300)", 0.4300, 0.0300),
        ("Hlf 41.67% (0.4350)", 0.4350, 0.0250),
    ]:
        phis = [((y_bend * g) % 1.0) for g in GRIDS]
        phis = [0.0 if (abs(p) < 1e-12 or abs(p - 1.0) < 1e-12) else p for p in phis]
        rel_h = [0.75 + (0.0 if p == 0.0 else 1.0 - p) for p in phis]
        r_pass_cnt, gc_pass_cnt, sign_flips = 0, 0, 0
        r_vals = []
        summary_lines = []
        for cname, cam in c_am_cases:
            u_eff = [u_net - (rel_h[i] + cam[i]) / GRIDS[i] for i in range(3)]
            for alpha in (0.50, 0.75, 1.00, 1.50):
                vals = [max(u, 1e-12) ** alpha for u in u_eff]
                d1, d2 = vals[1] - vals[0], vals[2] - vals[1]
                r_val = abs(d1) / abs(d2) if abs(d2) > 1e-18 else float("inf")
                r_vals.append(r_val)
                same = (d1 * d2 > 0.0)
                if not same:
                    sign_flips += 1
                if same and 0.843 <= r_val <= 1.947:
                    r_pass_cnt += 1
                ok_gc = gcr1.rule_r1(vals[0], vals[1], vals[2], sat=0.005)
                if ok_gc:
                    gc_pass_cnt += 1
                if alpha == 0.50:
                    summary_lines.append(
                        f"    {cname:10s} a=0.50: d1={d1/vals[2]*100:+6.2f}% d2={d2/vals[2]*100:+6.2f}% R={r_val:5.3f} same={str(same):5s} GC={ok_gc}"
                    )
        print(f"  {label}: R_in_gate={r_pass_cnt:2d}/12 GC_pass={gc_pass_cnt:2d}/12 sign_flips={sign_flips} R_range=[{min(r_vals):.3f}, {max(r_vals):.3f}]")
        for ln in summary_lines:
            print(ln)

    print("  Staircase stroke (I_pinch, Pbar_W, P_dwell) at alpha=0.50, 1D_AM(0.75) vs blade_only(0):")
    for label, u_pinch, u_net in [
        ("r2  39.50%", 0.0292, 0.0237),
        ("A1  33.33%", 0.0255, 0.0200),
        ("A2  50.00%", 0.0355, 0.0300),
    ]:
        t_p = u_pinch / V_B
        n_p = math.ceil(t_p / DT36)
        dt_ph = t_p / n_p
        w_steps = max(1, round(0.05 * t_p / dt_ph))
        t_arr = np.arange(1, n_p + 1) * dt_ph
        yb = Y_B0 - V_B * t_arr
        for cname, c_am in [("1D_AM", 0.75), ("blade_only", 0.0)]:
            ip, pw, pd = [], [], []
            for g in GRIDS:
                h = 1.0 / g
                y_eff_top = np.ceil(yb * g - 1e-12) * h + 0.75 * h
                y_eff_bot = Y_CR - c_am * h
                u_eff = np.maximum(D_SE - (y_eff_top - y_eff_bot), 0.0)
                p = np.sqrt(u_eff)
                ip.append(float(np.sum(p) * dt_ph))
                csum = np.concatenate(([0.0], np.cumsum(p)))
                pw.append(float(np.max((csum[w_steps:] - csum[:-w_steps]) / w_steps)))
                pd.append(float(p[-1]))
            parts = []
            for mn, arr in [("I_pinch", ip), ("Pbar_W", pw), ("P_dwell", pd)]:
                d1, d2 = arr[1] - arr[0], arr[2] - arr[1]
                rv = abs(d1) / abs(d2) if abs(d2) > 1e-18 else float("inf")
                ok = gcr1.rule_r1(arr[0], arr[1], arr[2], sat=0.005)
                parts.append(f"{mn}(d1={d1/arr[2]*100:+.2f}%,d2={d2/arr[2]*100:+.2f}%,R={rv:.3f},{'PASS' if ok else 'FAIL'})")
            print(f"    {label} {cname:10s}: " + " | ".join(parts))

    # Per-grid snapping counterexample
    y_snap = [round(0.4363 * g) / g for g in GRIDS]
    u_snap = [D_SE - ((y_snap[i] + 0.75 / GRIDS[i]) - (Y_CR - 0.75 / GRIDS[i])) for i in range(3)]
    v_snap = [math.sqrt(u) for u in u_snap]
    ds1, ds2 = v_snap[1] - v_snap[0], v_snap[2] - v_snap[1]
    print(f"  Per-grid snap counterexample (y_snap={[round(y,5) for y in y_snap]}, a=0.50): d1={ds1/v_snap[2]*100:+.2f}% d2={ds2/v_snap[2]*100:+.2f}% R={abs(ds1)/abs(ds2):.3f} FAIL")

    # [3] Q2: Tapered curved contact patch + At dt-ladder
    print("\n[3] Q2 (C3R1-P102 & COAT3A0-R2-P2-01): stress-driven curved patch & At dt-ladder")
    Ls = np.linspace(0.035, 0.065, 50)
    for name, rc, re, outer in [
        ("Flat -1.50h (gcr2 [b4] baseline)", -1.50, -1.50, False),
        ("Flat -1.50h + outer stress-free disc", -1.50, -1.50, True),
        ("Flat -1.00h + outer stress-free disc", -1.00, -1.00, True),
        ("Tapered -1.50h -> -0.50h (loaded)", -1.50, -0.50, False),
        ("Tapered -1.50h ->  0.00h (loaded)", -1.50,  0.00, False),
        ("Tapered -1.00h ->  0.00h (loaded)", -1.00,  0.00, False),
    ]:
        f05, f20, md, md2 = 0, 0, 0.0, 0.0
        for L in Ls:
            x18 = stress_patch_lc(L, 18, rc, re, outer)
            x24 = stress_patch_lc(L, 24, rc, re, outer)
            x36 = stress_patch_lc(L, 36, rc, re, outer)
            if not gcr1.rule_r1(x18, x24, x36, sat=0.005):
                f05 += 1
            if not gcr1.rule_r1(x18, x24, x36, sat=0.020):
                f20 += 1
            md = max(md, abs(x24 - x18) / x36, abs(x36 - x24) / x36)
            md2 = max(md2, abs(x36 - x24) / x36)
        print(f"  {name:38s}: false FAIL r1(0.5%)={f05:2d}/50 -> r2(2.0%)={f20:2d}/50 | max|d|={md*100:5.2f}% max|d2|={md2*100:5.2f}%")

    for label, trip in [
        ("At C3-13 s202", (0.1758, 0.2371, 0.2321)),
        ("At C3-13 s101", (0.3565, 0.3951, 0.3794)),
        ("At true 6% drift", (1.12, 1.06, 1.00)),
        ("At wiggle +-1.9% (1.000,1.019,1.000)", (1.000, 1.019, 1.000)),
        ("At wiggle +-3.0% (1.000,1.030,1.000)", (1.000, 1.030, 1.000)),
    ]:
        print(f"  {label:38s}: sat 0.5%={rule_at(*trip, 0.005)} | sat 2.0%={rule_at(*trip, 0.020)}")

    # [4] Q4 (2): 11,000-trial energy non-increase & cancellation stress test
    print("\n[4] Q4 (2) (C3R1-P202): 11,000-trial subprojection energy non-increase stress test")
    rng = np.random.default_rng(20261207)
    g = 400
    h = 1.0 / g
    xs_n = 0.5 + np.arange(-5, 6) * h
    ys_n = 0.400 + np.arange(-2, 4) * h
    X, Y = np.meshgrid(xs_n, ys_n)
    xy_am = np.column_stack([X.ravel(), Y.ravel()])
    n_nodes = len(xy_am)
    am_fixed = pilot.RigidDisk(x=AM_R2.copy(), v=np.zeros(2), theta=0.0, omega=0.0, radius=R_AM, mass=math.inf, inertia=math.inf)

    max_am_rel, max_bl_rel, max_near_rel = -1e99, -1e99, -1e99
    for trial in range(4000):
        mass = rng.uniform(1e-7, 1e-4, size=n_nodes)
        gv0 = rng.normal(0.0, 0.05, size=(n_nodes, 2))
        mu = 0.0 if (trial % 4 == 0) else 0.5
        ns = (1, 6, 8)[trial % 3]
        gv = gv0.copy()
        k0 = 0.5 * float(np.sum(mass * np.sum(gv * gv, axis=1)))
        pilot.project_disk_se_contact(xy_am, mass, gv, am_fixed, DT36, g, mu=mu, bilateral=False, n_sweeps=ns)
        k1 = 0.5 * float(np.sum(mass * np.sum(gv * gv, axis=1)))
        max_am_rel = max(max_am_rel, (k1 - k0) / max(k0, 1e-30))

        mode = trial % 4
        vx_b, vy_b = ((0.0, -V_B), (0.0, 0.0), (0.0, +V_B), (+V_B, 0.0))[mode]
        y_b = float(rng.uniform(0.398, 0.408))
        gv = gv0.copy()
        k0 = 0.5 * float(np.sum(mass * np.sum(gv * gv, axis=1)))
        j_bn, j_bt = pilot.project_top_blade_unilateral(xy_am, mass, gv, y_b, vx_b, vy_b, DT36, g, mu=mu)
        k1 = 0.5 * float(np.sum(mass * np.sum(gv * gv, axis=1)))
        wb = j_bt * vx_b - j_bn * vy_b
        max_bl_rel = max(max_bl_rel, ((k1 - k0) - wb) / max(k0, abs(wb), 1e-30))

    dx = xy_am[:, 0] - AM_R2[0]
    dy = xy_am[:, 1] - AM_R2[1]
    dist = np.hypot(dx, dy)
    nx, ny = dx / dist, dy / dist
    tx, ty = -ny, nx
    allow = np.maximum(dist - R_AM, 0.0) / DT36
    for _ in range(2000):
        mass = rng.uniform(1e-7, 1e-4, size=n_nodes)
        eps_v = rng.uniform(-1e-12, 1e-8, size=n_nodes) * np.maximum(allow, 1.0)
        vn = -allow - eps_v
        vt = rng.normal(0.0, 1.0, size=n_nodes) * np.maximum(allow, 1.0)
        gv = np.column_stack([vn * nx + vt * tx, vn * ny + vt * ty])
        k0 = 0.5 * float(np.sum(mass * np.sum(gv * gv, axis=1)))
        pilot.project_disk_se_contact(xy_am, mass, gv, am_fixed, DT36, g, mu=0.5, bilateral=False, n_sweeps=8)
        k1 = 0.5 * float(np.sum(mass * np.sum(gv * gv, axis=1)))
        max_near_rel = max(max_near_rel, (k1 - k0) / max(k0, 1e-30))

    xy_c_am = np.vstack([
        np.array([[0.5, 0.400], [0.5 + h, 0.400]]),
        np.column_stack([np.full(1000, 0.5), np.linspace(0.415, 0.430, 1000)]),
    ])
    xy_c_bl = np.vstack([
        np.array([[0.5, 0.440]]),
        np.column_stack([np.full(1000, 0.5), np.linspace(0.400, 0.430, 1000)]),
    ])
    max_cam, max_cbl = -1e99, -1e99
    for _ in range(500):
        m_a = np.full(len(xy_c_am), 1e-6)
        gv_a = np.zeros((len(xy_c_am), 2))
        gv_a[2:] = rng.normal(0.0, 0.05, size=(1000, 2))
        gv_a[:2, 1] = -rng.uniform(1e-10, 1e-6, size=2)
        gv_a[:2, 0] = rng.normal(0.0, 0.05, size=2)
        k0 = 0.5 * float(np.sum(m_a * np.sum(gv_a * gv_a, axis=1)))
        pilot.project_disk_se_contact(xy_c_am, m_a, gv_a, am_fixed, DT36, g, mu=0.5, bilateral=False, n_sweeps=8)
        k1 = 0.5 * float(np.sum(m_a * np.sum(gv_a * gv_a, axis=1)))
        max_cam = max(max_cam, (k1 - k0) / k0)

        m_b = np.full(len(xy_c_bl), 1e-6)
        gv_b = np.zeros((len(xy_c_bl), 2))
        gv_b[1:] = rng.normal(0.0, 0.05, size=(1000, 2))
        gv_b[0, 1] = -V_B + rng.uniform(1e-10, 1e-6)
        gv_b[0, 0] = rng.normal(0.0, 0.05)
        k0 = 0.5 * float(np.sum(m_b * np.sum(gv_b * gv_b, axis=1)))
        j_bn, j_bt = pilot.project_top_blade_unilateral(xy_c_bl, m_b, gv_b, 0.440, V_B, -V_B, DT36, g, mu=0.5)
        k1 = 0.5 * float(np.sum(m_b * np.sum(gv_b * gv_b, axis=1)))
        wb = j_bt * V_B - j_bn * (-V_B)
        max_cbl = max(max_cbl, ((k1 - k0) - wb) / k0)

    print(f"  Fixed AM random (4000, mu in {{0,0.5}}, sweeps in {{1,6,8}}) : max dK/K0 = {max_am_rel:+.3e} (<= 0)")
    print(f"  Blade random (4000, PINCH/DWELL/RELEASE/SHEAR)          : max W/sc  = {max_bl_rel:+.3e} (<= 0)")
    print(f"  Fixed AM near-threshold allow>0 (2000, sweeps=8, mu=0.5): max dK/K0 = {max_near_rel:+.3e} (<= 0)")
    print(f"  Cancellation 1000 passive + tiny active (500+500 trials): AM={max_cam:+.3e} | Blade={max_cbl:+.3e} (<= 0)")

    # [5] Q5 FFT breakdown & Q3 short pulse dilution
    print("\n[5] Q5 (C3R1-P203) FFT unbanded vs [0.5, 2] f_1 & Q3 (C3R1-P201) short pulse dilution")
    n_sig = 22402
    t = np.arange(n_sig) * (T_r2 / n_sig)
    freqs = np.fft.rfftfreq(n_sig, d=T_r2 / n_sig)
    f1 = 1.0 / T1

    def peak_info(b: np.ndarray, band=None):
        spec = np.abs(np.fft.rfft(b))
        if band is None:
            k = 1 + int(np.argmax(spec[1:]))
        else:
            idx = np.flatnonzero((freqs >= band[0] * f1) & (freqs <= band[1] * f1))
            k = int(idx[int(np.argmax(spec[idx]))])
        return k, (1.0 / freqs[k]) / T1 - 1.0

    for label, b_sig in [
        ("exp-drift c0=0.40 (tau_b=0.8)", np.exp(-t / 0.8) * np.cos(2 * math.pi * f1 * t) + 0.40 * np.exp(-t / 2.0)),
        ("exp-drift c0=0.50 (tau_b=0.8)", np.exp(-t / 0.8) * np.cos(2 * math.pi * f1 * t) + 0.50 * np.exp(-t / 2.0)),
        ("COM-drift vcm/vb=0.20        ", np.exp(-t / 0.8) * np.cos(2 * math.pi * f1 * t) + 2 * (0.20 ** 2) * (V_B * T_r2 / R_SE) * (t / T_r2)),
        ("COM-drift vcm/vb=0.25        ", np.exp(-t / 0.8) * np.cos(2 * math.pi * f1 * t) + 2 * (0.25 ** 2) * (V_B * T_r2 / R_SE) * (t / T_r2)),
        ("2nd-mode a2=0.15 (f2=2.335f1)", 0.9 * np.exp(-t / 0.5) * np.cos(2 * math.pi * f1 * t) + 0.15 * np.exp(-t / 5.0) * np.cos(2 * math.pi * 2.335 * f1 * t)),
        ("2nd-mode a2=0.20 (f2=2.335f1)", 0.9 * np.exp(-t / 0.5) * np.cos(2 * math.pi * f1 * t) + 0.20 * np.exp(-t / 5.0) * np.cos(2 * math.pi * 2.335 * f1 * t)),
    ]:
        k0, e0 = peak_info(b_sig, None)
        k1, e1 = peak_info(b_sig, (0.5, 2.0))
        print(f"  FFT {label}: unbanded k={k0:3d} err={e0*100:+9.2f}% | band[0.5,2] k={k1:3d} err={e1*100:+6.2f}%")

    n_w_e0 = 1390
    for tau_s in (50, 138, 140):
        wm = 0.05 * (tau_s / n_w_e0)
        print(f"  Q3 +5% spike for {tau_s:3d}/{n_w_e0} steps (<=1 T1): window mean={wm*100:.3f}% -> {'FAIL' if wm > 0.005 else 'PASS (diluted)'}")

    # [6] Q7 unbounded end-bin trim & whole-disc overhang
    print("\n[6] Q7 (C3R1-P301 & COAT3A0-R2-P3-01): unbounded end-bin trim & whole-disc overhang")
    h24 = 1.0 / 400.0
    w_bin = h24 / R_AM
    phi_p = np.linspace(-0.8 * w_bin, 0.8 * w_bin, 30)
    phi_n_40 = np.linspace(-20.0 * w_bin, 20.0 * w_bin, 41)
    res_40 = gsr2.bins_r2(phi_n_40, phi_p, h24)
    print(f"  Buggy 40-bin halo over 2-bin particles -> bins_r2: {res_40}")
    for n_core in (6, 10, 20):
        core_grad = list(np.linspace(-1.70, -1.30, n_core))
        m0 = float(np.median(core_grad))
        m1 = float(np.median(core_grad + [0.50, 0.50]))
        print(f"  Whole-disc overhang (n_core={n_core:2d} + 2 halo bins at +0.5h): median {m0:.3f} -> {m1:.3f} ({(m1-m0)/abs(m0)*100:+.1f}%)")


if __name__ == "__main__":
    main()
