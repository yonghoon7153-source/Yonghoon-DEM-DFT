#!/usr/bin/env python3
"""2D Coating MPM Mini-Pilot: Single Rigid Curved AM + Elastoplastic SE Impact & Pinch-Shear Flattening.

DEVELOPMENT_DATA_ONLY (physics_result=False, stage3_go=False, three_dimensional_go=False).
Reads the 7 byte-pinned suyoung source files via driver.py WITHOUT modifying a single byte.
Bridges dry elastic DEM S1-A collision/pinch diagnostics to elastoplastic J2 MPM flattening.
"""
import argparse
import csv
from dataclasses import dataclass
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
import time

import numpy as np


REPO = Path(__file__).resolve().parents[1]
DRIVER_PATH = REPO / "docs" / "reviews" / "suyoung_next_registrations_20261125" / "driver" / "driver.py"
LABEL = "DEVELOPMENT_DATA_ONLY"


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


driver = _load_module("suyoung_pinned_reg_driver_coat_mpm", DRIVER_PATH)


def load_engine(root=REPO):
    return driver.Engine(root)


# ---------------------------------------------------------------------------
# 1. Rigid Body & Exact Conservative A'-0 Unilateral Rigid-SE / Blade Contact
# ---------------------------------------------------------------------------

@dataclass
class RigidDisk:
    x: np.ndarray     # (2,)
    v: np.ndarray     # (2,)
    theta: float
    omega: float
    radius: float
    mass: float       # math.inf for clamped anvil
    inertia: float    # math.inf for clamped anvil


def project_disk_se_contact(xy, mass, gv, am: RigidDisk, dt, grid, mu=0.5, bilateral=False, bonded=None, n_sweeps=8):
    """Conservative A'-0 unilateral (or test-only bilateral) rigid-AM to SE-node contact.

    Uses exact lever arm d_vec = p_k - X_AM so linear momentum, angular momentum about
    origin, and kinetic energy non-increase hold to machine precision when AM is free.
    Returns (jn_sum, jt_abs_sum, coulomb_excess, active_nodes, min_node_jn).
    """
    if len(mass) == 0:
        return dict(jn_sum=0.0, jt_abs_sum=0.0, coulomb_excess=0.0, active_nodes=0, min_node_jn=0.0)
    max_m = float(np.max(mass))
    if max_m <= 0.0:
        return dict(jn_sum=0.0, jt_abs_sum=0.0, coulomb_excess=0.0, active_nodes=0, min_node_jn=0.0)
    active = np.flatnonzero(mass > 1e-14 * max_m)
    if len(active) == 0:
        return dict(jn_sum=0.0, jt_abs_sum=0.0, coulomb_excess=0.0, active_nodes=0, min_node_jn=0.0)

    h_cell = 1.0 / float(grid)
    cutoff = am.radius + 1.5 * h_cell
    dx = xy[active, 0] - float(am.x[0])
    dy = xy[active, 1] - float(am.x[1])
    d2 = dx * dx + dy * dy
    hits = np.flatnonzero(d2 <= cutoff * cutoff)
    if len(hits) == 0:
        return dict(jn_sum=0.0, jt_abs_sum=0.0, coulomb_excess=0.0, active_nodes=0, min_node_jn=0.0)

    inv_mr = 0.0 if math.isinf(am.mass) else 1.0 / float(am.mass)
    inv_ir = 0.0 if math.isinf(am.inertia) else 1.0 / float(am.inertia)
    is_bonded = bool(bilateral and bonded is not None and bonded[0])

    n_cand = len(hits)
    cand_k = np.empty(n_cand, dtype=int)
    cand_nx = np.empty(n_cand, dtype=float)
    cand_ny = np.empty(n_cand, dtype=float)
    cand_dist = np.empty(n_cand, dtype=float)
    cand_allow = np.empty(n_cand, dtype=float)
    cand_inv_n = np.empty(n_cand, dtype=float)
    cand_inv_t = np.empty(n_cand, dtype=float)

    for p, h_i in enumerate(hits):
        k = int(active[h_i])
        dist = math.sqrt(float(d2[h_i]))
        if dist < 1e-12:
            nx, ny, dist_eff = 0.0, 1.0, am.radius
        else:
            nx, ny, dist_eff = float(dx[h_i]) / dist, float(dy[h_i]) / dist, dist
        inv_mk = 1.0 / float(mass[k])
        cand_k[p] = k
        cand_nx[p] = nx
        cand_ny[p] = ny
        cand_dist[p] = dist_eff
        cand_allow[p] = max(dist - am.radius, 0.0) / dt
        cand_inv_n[p] = inv_mk + inv_mr
        cand_inv_t[p] = inv_mk + inv_mr + (dist_eff * dist_eff) * inv_ir

    jn_acc = np.zeros(n_cand, dtype=float)
    jt_acc = np.zeros(n_cand, dtype=float)

    for _ in range(n_sweeps):
        for p in range(n_cand):
            k = cand_k[p]
            nx, ny = cand_nx[p], cand_ny[p]
            tx, ty = -ny, nx
            dist = cand_dist[p]
            mk = float(mass[k])

            vrx = float(am.v[0]) + am.omega * (dist * tx)
            vry = float(am.v[1]) + am.omega * (dist * ty)
            rel_x = float(gv[k, 0]) - vrx
            rel_y = float(gv[k, 1]) - vry

            v_n = rel_x * nx + rel_y * ny
            if is_bonded:
                djn = -v_n / cand_inv_n[p]
                jn_acc[p] += djn
            else:
                v_close = -v_n - cand_allow[p]
                jn_new = max(0.0, jn_acc[p] + v_close / cand_inv_n[p])
                djn = jn_new - jn_acc[p]
                jn_acc[p] = jn_new

            if djn != 0.0:
                gv[k, 0] += (djn / mk) * nx
                gv[k, 1] += (djn / mk) * ny
                if inv_mr > 0.0:
                    am.v[0] -= (djn * inv_mr) * nx
                    am.v[1] -= (djn * inv_mr) * ny

            # Recompute relative velocity after normal update (orthogonal in flat plane, clean for coupling)
            v_t = rel_x * tx + rel_y * ty
            if is_bonded:
                djt = -v_t / cand_inv_t[p]
                jt_acc[p] += djt
            else:
                lim = mu * jn_acc[p]
                if lim == 0.0:
                    jt_new = 0.0
                else:
                    jt_trial = jt_acc[p] - v_t / cand_inv_t[p]
                    jt_new = max(-lim, min(lim, jt_trial))
                djt = jt_new - jt_acc[p]
                jt_acc[p] = jt_new

            if djt != 0.0:
                gv[k, 0] += (djt / mk) * tx
                gv[k, 1] += (djt / mk) * ty
                if inv_mr > 0.0:
                    am.v[0] -= (djt * inv_mr) * tx
                    am.v[1] -= (djt * inv_mr) * ty
                if inv_ir > 0.0:
                    am.omega -= (dist * djt) * inv_ir

    if bilateral and bonded is not None and np.any(jn_acc > 0.0):
        bonded[0] = True

    excess = np.maximum(np.abs(jt_acc) - mu * np.maximum(jn_acc, 0.0), 0.0)
    return dict(
        jn_sum=float(np.sum(jn_acc)),
        jt_abs_sum=float(np.sum(np.abs(jt_acc))),
        coulomb_excess=float(np.sum(excess)),
        active_nodes=int(np.count_nonzero(jn_acc != 0.0)),
        min_node_jn=float(np.min(jn_acc)) if n_cand else 0.0,
    )


def project_top_blade_unilateral(xy, mass, gv, y_blade, vx_blade, vy_blade, dt, grid, mu=0.5):
    """Strictly unilateral Coulomb horizontal blade at y = y_blade pushing downward (-y).

    Normal pointing into SE is (0, -1). Blade never pulls SE upward (jn >= 0 always).
    Returns (jn_sum, jt_sum) where jn_sum >= 0 is downward normal impulse on SE.
    """
    h_cell = 1.0 / float(grid)
    pad = 1.0 * h_cell
    hits = np.flatnonzero((mass > 0.0) & (xy[:, 1] >= y_blade - pad))
    if len(hits) == 0:
        return 0.0, 0.0
    jn_sum = 0.0
    jt_sum = 0.0
    for k in hits:
        mk = float(mass[k])
        gap = max(y_blade - float(xy[k, 1]), 0.0)
        allow = gap / dt
        # Approach velocity into blade: (gv_y - vy_blade) - allow > 0
        v_close = (float(gv[k, 1]) - vy_blade) - allow
        if v_close <= 0.0:
            continue
        jn = mk * v_close
        gv[k, 1] -= v_close
        jn_sum += jn
        if mu > 0.0:
            v_slip = float(gv[k, 0]) - vx_blade
            jt_stick = -mk * v_slip
            lim = mu * jn
            jt = max(-lim, min(lim, jt_stick))
            gv[k, 0] += jt / mk
            jt_sum += jt
    return jn_sum, jt_sum


# ---------------------------------------------------------------------------
# 2. SE Seeding, Shape PCA Metrics & Conformal Coverage Arc
# ---------------------------------------------------------------------------

def seed_single_se_disk(center, radius, grid):
    """Seed MPM material points at 0.5/grid spacing with exact disk area."""
    spacing = 0.5 / float(grid)
    k = math.ceil(float(radius) / spacing)
    local = np.arange(-k, k + 1) * spacing
    pts = np.array([
        (center[0] + dx, center[1] + dy)
        for dx in local
        for dy in local
        if dx * dx + dy * dy <= radius * radius
    ], dtype=float)
    vols = np.full(len(pts), math.pi * float(radius) ** 2 / len(pts), dtype=float)
    return pts, vols


def compute_shape_metrics(x, vols, d_se):
    """Compute mass-weighted PCA major/minor equivalent diameters and aspect ratio.

    For a uniform 2D disk of diameter D, variance along any axis is (D/4)^2, so
    4 * sqrt(lambda) == D and AR = D_major / D_minor == 1.0000 exactly.
    """
    w = vols / float(np.sum(vols))
    cm = np.sum(w[:, None] * x, axis=0)
    dx = x - cm[None, :]
    cov = np.einsum("p,pi,pj->ij", w, dx, dx)
    evals = np.linalg.eigvalsh(cov)
    lam_min = max(float(evals[0]), 1e-18)
    lam_max = max(float(evals[1]), lam_min)
    d_minor = 4.0 * math.sqrt(lam_min)
    d_major = 4.0 * math.sqrt(lam_max)
    ar = d_major / d_minor
    flat_pct = (1.0 - d_minor / float(d_se)) * 100.0
    return dict(
        cm_x=float(cm[0]),
        cm_y=float(cm[1]),
        d_major=d_major,
        d_minor=d_minor,
        aspect_ratio=ar,
        flat_pct=flat_pct,
    )


def compute_conformal_arc_deg(x, am_center, am_radius, grid):
    """Angular span (deg) of SE points within R_AM + 1.5/grid of the curved AM surface."""
    dx = x[:, 0] - float(am_center[0])
    dy = x[:, 1] - float(am_center[1])
    dist = np.sqrt(dx * dx + dy * dy)
    near = dist <= (am_radius + 1.5 / float(grid))
    n_near = int(np.count_nonzero(near))
    if n_near < 2:
        return 0.0, n_near
    # Angles around vertical +y crown (0 deg = top crown, signed in [-pi, pi])
    ang = np.arctan2(dx[near], dy[near])
    span_deg = float(np.degrees(np.max(ang) - np.min(ang)))
    return span_deg, n_near


def compute_se_plastic_strain_proxy(elastic):
    """Mean Frobenius norm of deviatoric logarithmic-like strain proxy from J2 elastic F_e."""
    # Green-Lagrange / small-strain proxy: 0.5*(F_e^T F_e - I), trace-free part norm
    ftf = np.einsum("pji,pjk->pik", elastic, elastic)
    eps = 0.5 * (ftf - np.eye(2)[None, :, :])
    tr = 0.5 * (eps[:, 0, 0] + eps[:, 1, 1])
    eps_dev = eps.copy()
    eps_dev[:, 0, 0] -= tr
    eps_dev[:, 1, 1] -= tr
    return float(np.mean(np.sqrt(np.einsum("pij,pij->p", eps_dev, eps_dev))))


# ---------------------------------------------------------------------------
# 3. Single-SE + Curved-AM Coupled MPM Stepper
# ---------------------------------------------------------------------------

class CoatingMPMStepper:
    def __init__(self, engine, se_center, r_se, se_v0, am: RigidDisk, grid, dt, mu=0.5, bilateral=False):
        self.engine = engine
        self.mat = engine.solver.model  # byte-pinned 3a J2 plastic SE (E=1, nu=0.45, sigma_y=0.04)
        self.grid = int(grid)
        self.dt = float(dt)
        self.mu = float(mu)
        self.bilateral = bool(bilateral)
        self.bonded = [False]
        self.am = am
        self.r_se = float(r_se)

        self.x, self.volume = seed_single_se_disk(se_center, r_se, self.grid)
        self.v = np.broadcast_to(np.asarray(se_v0, dtype=float), self.x.shape).copy()
        self.affine = np.zeros((len(self.x), 2, 2), dtype=float)
        self.elastic = np.broadcast_to(np.eye(2), self.affine.shape).copy()
        self.se_mass = float(np.sum(self.volume))

    def total_linear_momentum(self):
        p = np.sum(self.volume[:, None] * self.v, axis=0)
        if not math.isinf(self.am.mass):
            p = p + self.am.mass * self.am.v
        return p

    def total_angular_momentum(self):
        # Exact APIC total angular momentum: orbital (x x v) + quadratic B-spline affine spin D_p (C_10 - C_01)
        d_p = 1.0 / (4.0 * float(self.grid) * float(self.grid))
        l_se = float(np.sum(self.volume * (
            self.x[:, 0] * self.v[:, 1] - self.x[:, 1] * self.v[:, 0]
            + d_p * (self.affine[:, 1, 0] - self.affine[:, 0, 1])
        )))
        l_am = 0.0
        if not math.isinf(self.am.mass):
            l_am = float(self.am.mass * (self.am.x[0] * self.am.v[1] - self.am.x[1] * self.am.v[0]))
        if not math.isinf(self.am.inertia):
            l_am += float(self.am.inertia * self.am.omega)
        return l_se + l_am

    def kinetic_energy(self):
        ke_se = 0.5 * float(self.volume @ np.einsum("pi,pi->p", self.v, self.v))
        ke_am = 0.0
        if not math.isinf(self.am.mass):
            ke_am += 0.5 * float(self.am.mass * (self.am.v[0] ** 2 + self.am.v[1] ** 2))
        if not math.isinf(self.am.inertia):
            ke_am += 0.5 * float(self.am.inertia * (self.am.omega ** 2))
        return ke_se + ke_am, ke_se, ke_am

    def step(self, blade=None):
        """Advance one MPM-Rigid step. blade=(y_blade, vx_blade, vy_blade) or None."""
        grid, dt = self.grid, self.dt
        nodes, weights, _grad, offset = self.mat.stencil(self.x, grid)
        nn = (grid + 1) ** 2
        key, slots = np.unique(nodes.ravel(), return_inverse=True)
        slots = slots.reshape(weights.shape)
        wm = self.volume[:, None] * weights
        transfer = self.volume[:, None, None] * (self.affine - dt * 4.0 * grid * grid * self.mat.stress(self.elastic))
        momentum = wm[:, :, None] * self.v[:, None, :] + weights[:, :, None] * np.einsum("pij,pqj->pqi", transfer, offset)
        flat = slots.ravel()

        mass = np.bincount(flat, weights=wm.ravel(), minlength=len(key))
        mom = np.column_stack([np.bincount(flat, weights=momentum[:, :, d].ravel(), minlength=len(key)) for d in range(2)])
        gv = np.divide(mom, mass[:, None], out=np.zeros_like(mom), where=mass[:, None] > 0.0)
        xy = np.column_stack(np.divmod(key % nn, grid + 1)) / float(grid)

        # Rigid AM <-> SE unilateral (or test-only bilateral) contact + optional upper blade
        st_am = project_disk_se_contact(
            xy, mass, gv, self.am, dt, grid, mu=self.mu,
            bilateral=self.bilateral, bonded=self.bonded, n_sweeps=8,
        )
        j_blade_n = 0.0
        j_blade_t = 0.0
        if blade is not None:
            yb, vxb, vyb = blade
            j_blade_n, j_blade_t = project_top_blade_unilateral(
                xy, mass, gv, yb, vxb, vyb, dt, grid, mu=self.mu
            )
            # Re-project AM contact after blade pass so neither surface penetrates
            st_am2 = project_disk_se_contact(
                xy, mass, gv, self.am, dt, grid, mu=self.mu,
                bilateral=self.bilateral, bonded=self.bonded, n_sweeps=6,
            )
            st_am["jn_sum"] += st_am2["jn_sum"]
            st_am["jt_abs_sum"] += st_am2["jt_abs_sum"]
            st_am["coulomb_excess"] += st_am2["coulomb_excess"]
            st_am["min_node_jn"] = min(st_am["min_node_jn"], st_am2["min_node_jn"])

        # G2P + kinematics
        velocity = gv[slots]
        self.v = np.einsum("pq,pqi->pi", weights, velocity)
        self.affine = 4.0 * grid * grid * np.einsum("pq,pqi,pqj->pij", weights, velocity, offset)
        self.x = self.x + dt * self.v
        self.elastic = self.mat.plastic_project((np.eye(2) + dt * self.affine) @ self.elastic)
        if not math.isinf(self.am.mass):
            self.am.x = self.am.x + dt * self.am.v
        if not math.isinf(self.am.inertia):
            self.am.theta += dt * self.am.omega

        if not np.isfinite(self.x).all() or not np.isfinite(self.am.x).all():
            raise ArithmeticError("nonfinite state in CoatingMPMStepper")

        return dict(
            am_jn=st_am["jn_sum"],
            am_jt=st_am["jt_abs_sum"],
            am_exc=st_am["coulomb_excess"],
            am_min_node_jn=st_am["min_node_jn"],
            blade_jn=j_blade_n,
            blade_jt=j_blade_t,
        )


# ---------------------------------------------------------------------------
# 4. Regime A (Free Inertial Impact) & Regime B (Pinch-and-Shear Coating)
# ---------------------------------------------------------------------------

IMPACT_COLS = (
    "step", "time", "f_am_n_over_syD", "f_am_t_over_syD", "coulomb_exc_over_syD",
    "se_cm_x", "se_cm_y", "se_vx", "se_vy", "am_x", "am_y", "am_vx", "am_vy", "am_omega",
    "aspect_ratio", "flat_pct", "theta_cov_deg", "ke_tot", "lin_mom_res", "ang_mom_res",
)

PINCH_COLS = (
    "step", "time", "phase", "y_blade", "blade_x_disp_over_D",
    "p_blade_n_over_sy", "p_blade_t_over_sy", "f_am_n_over_syD",
    "se_cm_x", "se_cm_y", "aspect_ratio", "flat_pct", "theta_cov_deg", "ke_se",
)


def run_impact_arm(
    engine,
    arm_id,
    vn_over_cs,
    angle_deg=0.0,
    mu=0.5,
    bilateral=False,
    cells=12,
    out=None,
    n_steps_override=None,
):
    """Regime A: Free-flight impact of elastoplastic SE onto free moving rigid curved AM."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()

    c = engine.const
    mat = engine.solver.model
    d_se = c.D  # 0.10
    r_se = 0.5 * d_se
    r_am = 3.0 * r_se  # 0.15 (3:1 2D curved substrate prototype)
    grid = round(cells / d_se)
    dt = engine.u6b.step_size(type("S", (), {"DIAMETER": d_se, "model": mat})(), cells)

    c_s = math.sqrt(mat.MU / mat.RHO)
    sigma_y = 0.04 * mat.E
    v_n = float(vn_over_cs) * c_s
    v_t = v_n * math.tan(math.radians(float(angle_deg)))
    y_star = (mat.RHO * v_n * v_n) / sigma_y

    am_center = np.array([0.50, 0.30], dtype=float)
    gap0 = 1.6 / float(grid)
    se_center = np.array([0.50, 0.30 + r_am + r_se + gap0], dtype=float)
    m_am = 2.5 * math.pi * r_am * r_am
    am = RigidDisk(
        x=am_center.copy(), v=np.zeros(2, dtype=float), theta=0.0, omega=0.0,
        radius=r_am, mass=m_am, inertia=0.5 * m_am * r_am * r_am,
    )
    stepper = CoatingMPMStepper(
        engine, se_center, r_se, np.array([v_t, -v_n]), am, grid, dt, mu=mu, bilateral=bilateral
    )

    p0 = stepper.total_linear_momentum().copy()
    l0 = stepper.total_angular_momentum()
    ke0, _, _ = stepper.kinetic_energy()
    sh0 = compute_shape_metrics(stepper.x, stepper.volume, d_se)

    # Duration: approach + contact + post-rebound settle
    t_approach = gap0 / max(v_n, 1e-6)
    t_contact_est = 3.5 * d_se / c_s + 1.5 * d_se / max(v_n, 0.05 * c_s)
    t_post = 1.8 * d_se / c_s
    n_steps = math.ceil((t_approach + t_contact_est + t_post) / dt) if n_steps_override is None else int(n_steps_override)
    # Cap post-separation free flight so oblique particles never approach domain boundary [0, 1]
    min_fn = math.inf
    max_fn = 0.0
    max_load_step = 0
    theta_at_max_load = 0.0
    max_exc = 0.0
    peak_cov_deg = 0.0
    max_arc_step = 0
    peak_ar = sh0["aspect_ratio"]
    max_p_res = 0.0
    max_l_res = 0.0
    had_contact = False
    post_sep_steps = 0
    post_sep_target = math.ceil((1.2 * d_se / c_s) / dt)
    steps_done = 0

    with (out / "trace.csv").open("w", encoding="ascii", newline="") as f:
        w = csv.writer(f)
        w.writerow(IMPACT_COLS)
        w.writerow([
            0, 0.0, 0.0, 0.0, 0.0,
            sh0["cm_x"], sh0["cm_y"], v_t, -v_n,
            am.x[0], am.x[1], 0.0, 0.0, 0.0,
            sh0["aspect_ratio"], sh0["flat_pct"], 0.0, ke0, 0.0, 0.0,
        ])
        for k in range(1, n_steps + 1):
            st = stepper.step(blade=None)
            steps_done = k
            fn_norm = (st["am_jn"] / dt) / (sigma_y * d_se)
            ft_norm = (st["am_jt"] / dt) / (sigma_y * d_se)
            exc_norm = (st["am_exc"] / dt) / (sigma_y * d_se)
            min_fn = min(min_fn, fn_norm)
            max_exc = max(max_exc, exc_norm)

            sh = compute_shape_metrics(stepper.x, stepper.volume, d_se)
            cov_deg, _ = compute_conformal_arc_deg(stepper.x, am.x, am.radius, grid)
            # CT14-01: track registered arc at first maximum normal load separately from whole-trace max arc
            if fn_norm > max_fn:
                max_fn = fn_norm
                max_load_step = k
                theta_at_max_load = cov_deg
            if cov_deg > peak_cov_deg:
                peak_cov_deg = cov_deg
                max_arc_step = k
            peak_ar = max(peak_ar, sh["aspect_ratio"])

            ke_tot, _, _ = stepper.kinetic_energy()
            p_res = float(np.linalg.norm(stepper.total_linear_momentum() - p0))
            l_res = abs(stepper.total_angular_momentum() - l0)
            max_p_res = max(max_p_res, p_res)
            max_l_res = max(max_l_res, l_res)

            se_v = np.sum(stepper.volume[:, None] * stepper.v, axis=0) / stepper.se_mass
            w.writerow([
                k, k * dt, fn_norm, ft_norm, exc_norm,
                sh["cm_x"], sh["cm_y"], float(se_v[0]), float(se_v[1]),
                float(am.x[0]), float(am.x[1]), float(am.v[0]), float(am.v[1]), float(am.omega),
                sh["aspect_ratio"], sh["flat_pct"], cov_deg, ke_tot, p_res, l_res,
            ])

            if fn_norm > 1e-4:
                had_contact = True
                post_sep_steps = 0
            elif had_contact and abs(fn_norm) < 1e-6:
                post_sep_steps += 1
                if n_steps_override is None and post_sep_steps >= post_sep_target:
                    break
            # Safety guard against domain border
            if float(np.max(stepper.x[:, 0])) > 0.94 or float(np.max(stepper.x[:, 1])) > 0.94:
                break

    trace_raw = (out / "trace.csv").read_bytes()
    sh_end = compute_shape_metrics(stepper.x, stepper.volume, d_se)
    cov_end, _ = compute_conformal_arc_deg(stepper.x, am.x, am.radius, grid)
    ke_end, ke_se_end, ke_am_end = stepper.kinetic_energy()
    se_v_end = np.sum(stepper.volume[:, None] * stepper.v, axis=0) / stepper.se_mass
    e_n = float(se_v_end[1] - am.v[1]) / v_n
    f_diss = 1.0 - (ke_end / ke0) if ke0 > 0.0 else 0.0

    res = dict(
        label=LABEL,
        physics_result=False,
        stage3_go=False,
        three_dimensional_go=False,
        registration="coating_mpm_impact_pilot_20261202",
        regime="A_FREE_IMPACT",
        arm_id=arm_id,
        status="COMPLETE",
        vn_over_cs=float(vn_over_cs),
        y_star=y_star,
        angle_deg=float(angle_deg),
        mu=float(mu),
        contact="BILATERAL" if bilateral else "A_PRIME_0",
        cells=int(cells),
        grid=grid,
        dt=dt,
        n_se_points=len(stepper.x),
        r_am_over_r_se=3.0,
        rho_am_over_rho_se=2.5,
        steps_done=steps_done,
        elapsed_s=time.monotonic() - t0,
        e_n=e_n,
        f_diss=f_diss,
        ar_initial=sh0["aspect_ratio"],
        ar_peak=peak_ar,
        ar_final=sh_end["aspect_ratio"],
        flat_pct_initial=sh0["flat_pct"],
        flat_pct_final=sh_end["flat_pct"],
        flat_change_pp=sh_end["flat_pct"] - sh0["flat_pct"],
        max_load_step=max_load_step,
        max_arc_step=max_arc_step,
        theta_cov_at_max_load_deg=theta_at_max_load,
        theta_cov_whole_trace_max_deg=peak_cov_deg,
        theta_cov_peak_deg=peak_cov_deg,
        theta_cov_final_deg=cov_end,
        max_f_am_n_over_syD=0.0 if math.isinf(max_fn) else max_fn,
        min_f_am_n_over_syD=0.0 if math.isinf(min_fn) else min_fn,
        max_coulomb_exc_over_syD=max_exc,
        end_am_omega=float(am.omega),
        end_am_theta_deg=float(math.degrees(am.theta)),
        monitors=dict(max_lin_mom_res=max_p_res, max_ang_mom_res=max_l_res),
        sources=engine.source_record(),
        trace_sha256=driver.sha(trace_raw),
    )
    # Save compact final point cloud snapshot (for local visual inspection / audit)
    np.savez_compressed(
        out / "final_state.npz",
        se_x=stepper.x, am_x=am.x, am_r=np.array([am.radius]), am_theta=np.array([am.theta]),
    )
    driver.write_json(out / "result.json", res)
    driver.write_json(out / "receipt.json", dict(
        label=LABEL, trace_sha256=res["trace_sha256"],
        result_sha256=driver.sha((out / "result.json").read_bytes()), rows=steps_done + 1,
    ))
    return res


def run_pinch_shear_arm(
    engine,
    arm_id,
    pinch_over_d=0.35,
    shear_over_d=0.60,
    mu=0.5,
    cells=12,
    out=None,
    n_steps_override=None,
):
    """Regime B: Confined pinch + tangential shear + unilateral blade release on curved AM."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()

    c = engine.const
    mat = engine.solver.model
    d_se = c.D  # 0.10
    r_se = 0.5 * d_se
    r_am = 3.0 * r_se  # 0.15
    grid = round(cells / d_se)
    dt = engine.u6b.step_size(type("S", (), {"DIAMETER": d_se, "model": mat})(), cells)
    c_s = math.sqrt(mat.MU / mat.RHO)
    sigma_y = 0.04 * mat.E

    am_center = np.array([0.50, 0.25], dtype=float)
    y_crown = am_center[1] + r_am  # 0.40
    se_center = np.array([0.50, y_crown + r_se + 0.5 / float(grid)], dtype=float)
    am = RigidDisk(
        x=am_center.copy(), v=np.zeros(2, dtype=float), theta=0.0, omega=0.0,
        radius=r_am, mass=math.inf, inertia=math.inf,
    )
    stepper = CoatingMPMStepper(
        engine, se_center, r_se, np.zeros(2, dtype=float), am, grid, dt, mu=mu, bilateral=False
    )
    sh0 = compute_shape_metrics(stepper.x, stepper.volume, d_se)

    v_pinch = 0.03 * c_s
    v_shear = 0.03 * c_s
    y_blade0 = se_center[1] + r_se + 0.5 / float(grid)
    u_pinch = float(pinch_over_d) * d_se + 1.0 / float(grid)
    u_shear = float(shear_over_d) * d_se
    u_rel = 0.30 * d_se

    if n_steps_override is None:
        n_pinch = math.ceil(u_pinch / (v_pinch * dt))
        n_shear = math.ceil(u_shear / (v_shear * dt)) if u_shear > 0.0 else 0
        n_rel = math.ceil(u_rel / (v_pinch * dt))
    else:
        n_pinch = int(n_steps_override)
        n_shear = int(n_steps_override) if u_shear > 0.0 else 0
        n_rel = int(n_steps_override)

    y_blade = y_blade0
    x_blade_disp = 0.0
    peak_p_blade = 0.0
    max_load_step = 0
    theta_at_max_load = 0.0
    min_blade_n = math.inf
    min_am_n = math.inf
    peak_cov_deg = 0.0
    max_arc_step = 0
    peak_ar = sh0["aspect_ratio"]
    cov_at_pinch_end = 0.0
    cov_at_shear_end = 0.0
    steps_done = 0

    with (out / "trace.csv").open("w", encoding="ascii", newline="") as f:
        w = csv.writer(f)
        w.writerow(PINCH_COLS)
        w.writerow([0, 0.0, "INITIAL", y_blade, 0.0, 0.0, 0.0, 0.0, sh0["cm_x"], sh0["cm_y"], sh0["aspect_ratio"], sh0["flat_pct"], 0.0, 0.0])

        phases = [("PINCH", n_pinch, 0.0, -v_pinch)]
        if n_shear > 0:
            phases.append(("SHEAR", n_shear, v_shear, 0.0))
        phases.append(("RELEASE", n_rel, 0.0, v_pinch))

        for phase, n_ph, vxb, vyb in phases:
            for _ in range(n_ph):
                steps_done += 1
                y_blade += vyb * dt
                x_blade_disp += vxb * dt
                st = stepper.step(blade=(y_blade, vxb, vyb))
                p_bn = (st["blade_jn"] / dt) / (sigma_y * d_se)
                p_bt = (st["blade_jt"] / dt) / (sigma_y * d_se)
                f_amn = (st["am_jn"] / dt) / (sigma_y * d_se)
                min_blade_n = min(min_blade_n, p_bn)
                min_am_n = min(min_am_n, f_amn)

                sh = compute_shape_metrics(stepper.x, stepper.volume, d_se)
                cov_deg, _ = compute_conformal_arc_deg(stepper.x, am.x, am.radius, grid)
                # CT14-01: track registered arc at first maximum normal load separately from whole-trace max arc
                if p_bn > peak_p_blade:
                    peak_p_blade = p_bn
                    max_load_step = steps_done
                    theta_at_max_load = cov_deg
                if cov_deg > peak_cov_deg:
                    peak_cov_deg = cov_deg
                    max_arc_step = steps_done
                peak_ar = max(peak_ar, sh["aspect_ratio"])
                _, ke_se, _ = stepper.kinetic_energy()
                w.writerow([
                    steps_done, steps_done * dt, phase, y_blade, x_blade_disp / d_se,
                    p_bn, p_bt, f_amn, sh["cm_x"], sh["cm_y"],
                    sh["aspect_ratio"], sh["flat_pct"], cov_deg, ke_se,
                ])
            if phase == "PINCH":
                cov_at_pinch_end, _ = compute_conformal_arc_deg(stepper.x, am.x, am.radius, grid)
            elif phase == "SHEAR":
                cov_at_shear_end, _ = compute_conformal_arc_deg(stepper.x, am.x, am.radius, grid)

    trace_raw = (out / "trace.csv").read_bytes()
    sh_end = compute_shape_metrics(stepper.x, stepper.volume, d_se)
    cov_end, n_near_end = compute_conformal_arc_deg(stepper.x, am.x, am.radius, grid)
    res = dict(
        label=LABEL,
        physics_result=False,
        stage3_go=False,
        three_dimensional_go=False,
        registration="coating_mpm_impact_pilot_20261202",
        regime="B_PINCH_SHEAR",
        arm_id=arm_id,
        status="COMPLETE",
        pinch_over_d=float(pinch_over_d),
        shear_over_d=float(shear_over_d),
        mu=float(mu),
        cells=int(cells),
        grid=grid,
        dt=dt,
        n_se_points=len(stepper.x),
        r_am_over_r_se=3.0,
        steps_done=steps_done,
        n_pinch=n_pinch,
        n_shear=n_shear,
        n_rel=n_rel,
        elapsed_s=time.monotonic() - t0,
        ar_initial=sh0["aspect_ratio"],
        ar_peak=peak_ar,
        ar_final=sh_end["aspect_ratio"],
        flat_pct_initial=sh0["flat_pct"],
        flat_pct_final=sh_end["flat_pct"],
        flat_change_pp=sh_end["flat_pct"] - sh0["flat_pct"],
        se_cm_dx_over_D=(sh_end["cm_x"] - sh0["cm_x"]) / d_se,
        max_load_step=max_load_step,
        max_arc_step=max_arc_step,
        theta_cov_at_max_load_deg=theta_at_max_load,
        theta_cov_whole_trace_max_deg=peak_cov_deg,
        theta_cov_pinch_end_deg=cov_at_pinch_end,
        theta_cov_shear_end_deg=cov_at_shear_end if n_shear > 0 else cov_at_pinch_end,
        theta_cov_peak_deg=peak_cov_deg,
        theta_cov_final_deg=cov_end,
        n_near_am_final=n_near_end,
        peak_p_blade_over_sy=0.0 if math.isinf(peak_p_blade) else peak_p_blade,
        min_blade_n_over_sy=0.0 if math.isinf(min_blade_n) else min_blade_n,
        min_am_n_over_sy=0.0 if math.isinf(min_am_n) else min_am_n,
        sources=engine.source_record(),
        trace_sha256=driver.sha(trace_raw),
    )
    np.savez_compressed(
        out / "final_state.npz",
        se_x=stepper.x, am_x=am.x, am_r=np.array([am.radius]),
    )
    driver.write_json(out / "result.json", res)
    driver.write_json(out / "receipt.json", dict(
        label=LABEL, trace_sha256=res["trace_sha256"],
        result_sha256=driver.sha((out / "result.json").read_bytes()), rows=steps_done + 1,
    ))
    return res


def run_all_pilot_arms(out_root):
    engine = load_engine(REPO)
    out_root = Path(out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    t_all = time.monotonic()

    impact_specs = [
        ("IMP_V002_A0_MU05_G12", 0.02, 0.0, 0.5, False, 12),
        ("IMP_V008_A0_MU05_G12", 0.08, 0.0, 0.5, False, 12),
        ("IMP_V020_A0_MU05_G12", 0.20, 0.0, 0.5, False, 12),
        ("IMP_V020_A30_MU05_G12", 0.20, 30.0, 0.5, False, 12),
        ("IMP_V020_A45_MU05_G12", 0.20, 45.0, 0.5, False, 12),
        ("IMP_V020_A0_BILAT_G12", 0.20, 0.0, 0.5, True, 12),
        ("IMP_V020_A0_MU05_G16", 0.20, 0.0, 0.5, False, 16),
    ]
    pinch_specs = [
        ("PINCH35_NORM_MU05_G12", 0.35, 0.00, 0.5, 12),
        ("PINCH35_SHEAR60_MU05_G12", 0.35, 0.60, 0.5, 12),
        ("PINCH35_SHEAR60_MU00_G12", 0.35, 0.60, 0.0, 12),
        ("PINCH35_SHEAR60_MU05_G16", 0.35, 0.60, 0.5, 16),
    ]

    results = {}
    for arm_id, vn, ang, mu, bilat, cells in impact_specs:
        r = run_impact_arm(engine, arm_id, vn, ang, mu, bilat, cells, out=out_root / arm_id)
        results[arm_id] = r
        print(
            f"[DONE] {arm_id}: Y*={r['y_star']:.4f} e_n={r['e_n']:.3f} f_diss={r['f_diss']:.3f} "
            f"AR={r['ar_final']:.3f} flat={r['flat_pct_final']:.1f}% "
            f"cov@Pmax={r['theta_cov_at_max_load_deg']:.1f}deg cov_max={r['theta_cov_whole_trace_max_deg']:.1f}deg "
            f"min_fn={r['min_f_am_n_over_syD']:.4f} wall={r['elapsed_s']:.1f}s",
            flush=True,
        )

    for arm_id, pinch, shear, mu, cells in pinch_specs:
        r = run_pinch_shear_arm(engine, arm_id, pinch, shear, mu, cells, out=out_root / arm_id)
        results[arm_id] = r
        print(
            f"[DONE] {arm_id}: AR={r['ar_final']:.3f} flat={r['flat_pct_final']:.1f}% "
            f"cov@Pmax={r['theta_cov_at_max_load_deg']:.1f}deg cov_max={r['theta_cov_whole_trace_max_deg']:.1f}deg "
            f"cov_end={r['theta_cov_final_deg']:.1f}deg "
            f"P_pk/sy={r['peak_p_blade_over_sy']:.2f} min_bn={r['min_blade_n_over_sy']:.4f} "
            f"wall={r['elapsed_s']:.1f}s",
            flush=True,
        )

    summary = dict(
        label=LABEL,
        physics_result=False,
        stage3_go=False,
        three_dimensional_go=False,
        registration="coating_mpm_impact_pilot_20261202",
        n_arms=len(results),
        wall_s=round(time.monotonic() - t_all, 2),
        arms=results,
    )
    driver.write_json(out_root / "pilot_summary.json", summary)
    return summary


def main(argv=None):
    p = argparse.ArgumentParser(description="2D Coating MPM Mini-Pilot (Single Rigid AM + Plastic SE)")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("CHECK_ONLY", help="Verify 7 byte-pinned suyoung sources (0 MPM steps)")
    ra = sub.add_parser("RUN_ALL", help="Run all 11 preregistered Coating MPM mini-pilot arms")
    ra.add_argument("--out", required=True, type=Path)
    args = p.parse_args(argv)

    engine = load_engine(REPO)
    if args.cmd == "CHECK_ONLY":
        print(json.dumps(dict(
            label=LABEL, pinned_sources_ok=True, n_pinned_sources=len(engine.source_record()), mpm_steps=0
        ), indent=2))
        return 0
    if args.cmd == "RUN_ALL":
        run_all_pilot_arms(args.out)
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
