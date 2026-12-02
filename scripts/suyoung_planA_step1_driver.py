#!/usr/bin/env python3
"""Slim Plan A — Step A-1 driver and reader (2D unloading S/F/C1/C2 + U4 + U7 + U8).

DEVELOPMENT_DATA_ONLY. Wraps the byte-pinned registration driver
(`docs/reviews/suyoung_next_registrations_20261125/driver/driver.py`) and its
7 byte-pinned source files WITHOUT modifying a single byte of any pinned file.

Adds the three pre-registered Step A-1 capabilities:
  1. `AlwaysStickGapProjector` (C2, test-only negative control): identical to
     pinned gap-corrected F2 until a disk pair experiences a positive normal
     contact impulse (jn > 0); thereafter that pair sticks bilaterally at shared
     nodes (no separation, no Coulomb cap), conserving linear momentum and never
     increasing kinetic energy.
  2. `run_u7_arm` + `evaluate_u7` (②-b U7): G2 two-disk plastic compression to
     0.10 D/disk, followed by held top-plate load servo (F_hold +/- 5%) + clamped
     floor anvil + upper height-band one-way lateral pusher (+V0/4 to 0.5 D or
     1.0 D), separating inter-disk normal/tangential forces (`F_pair`) from plate
     loads (`top_force`, `bottom_force`, `pusher_force`).
  3. `run_u8_unit_check` + `run_u8_dense_arm` (②-c U8): exact DRD-07 unilateral
     vs bilateral overwrite unit test plus 16-cell 49-disk dense loading report.
  4. `parse_a1a_arm_metrics` + `evaluate_a1a_results`: m1 springback (sustained
     top_MPa <= 0.008 MPa via suffix-max), m2 secant unloading modulus, m3 open
     contact pairs, U4 (2D) unilateral top-plate check, and Q13 loading audit.
"""
import argparse
import csv
from dataclasses import asdict
import importlib.util
import io
import itertools
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import time
from types import SimpleNamespace

import numpy as np


REPO = Path(__file__).resolve().parents[1]
DRIVER_PATH = REPO / "docs" / "reviews" / "suyoung_next_registrations_20261125" / "driver" / "driver.py"
Q13_SUMMARY_PATH = REPO / "docs" / "reviews" / "suyoung_q13_return_20261125" / "summary.json"
LABEL = "DEVELOPMENT_DATA_ONLY"
THETA_MPA = 0.008
U7_POWER_MPA = 0.040
U7_EPS_PER_DISK = 0.10
U7_HOLD_AVG_STEPS = 40
U7_SERVO_DEFAULTS = dict(v_max_div=2, kp=4.0, ki=0.08, alpha=0.05, beta=0.20, h_min_over_d=0.95)


def _load_driver_module():
    spec = importlib.util.spec_from_file_location("suyoung_pinned_reg_driver", DRIVER_PATH)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


driver = _load_driver_module()


def load_engine(root=REPO):
    return driver.Engine(root)


# ---------------------------------------------------------------------------
# 1. C2 = Always-Stick F (test-only negative control; bilateral once touched)
# ---------------------------------------------------------------------------

def _impulse_changes_mixed(jn, jt, closing, slip, mu, bonded_mask):
    change_n = np.maximum(-jn, closing)
    low = (-mu * jn - jt) - mu * change_n
    high = (mu * jn - jt) + mu * change_n
    change_t = np.clip(slip, low, high)
    if np.any(bonded_mask):
        change_n = np.where(bonded_mask, closing, change_n)
        change_t = np.where(bonded_mask, slip, change_t)
    return change_n, change_t


def _polish_node_mixed(incoming, mass, incidence, normal, tangent, reduced_mass,
                       mu, jn, jt, guess_n, guess_t_raw, speed_tol, allowance, bonded_row):
    """Exact active-face fallback supporting mixed bonded (bilateral) and unbonded pairs."""
    pair_count = len(jn)
    directions = np.stack((normal, tangent), axis=1)
    jacobian = (incidence.T[:, None, :, None] * directions[:, :, None, :]).reshape(2 * pair_count, -1)
    inv_mass = 1.0 / np.repeat(mass, 2)
    scale = np.repeat(reduced_mass, 2)
    response = ((jacobian * inv_mass) @ jacobian.T) * scale
    eff_allow = np.where(bonded_row, 0.0, allowance)
    initial_closing = -(jacobian @ incoming.ravel())
    initial_closing[::2] -= eff_allow

    guess = []
    for idx_p, (pn, pt) in enumerate(zip(guess_n, guess_t_raw)):
        if bonded_row[idx_p]:
            guess.append("bonded")
        elif pn <= speed_tol:
            guess.append("open")
        elif mu == 0.0:
            guess.append("normal")
        elif abs(pt) <= mu * pn:
            guess.append("stick")
        else:
            guess.append("positive" if pt > 0.0 else "negative")

    def on_face(modes):
        equations, columns, base = [], [], []
        for pair, mode in enumerate(modes):
            if mode == "open":
                continue
            n, t = 2 * pair, 2 * pair + 1
            normal_col = np.zeros(2 * pair_count)
            normal_col[n] = 1.0
            if mode in ("positive", "negative"):
                normal_col[t] = mu if mode == "positive" else -mu
            columns.append(normal_col)
            equations.append(n)
            base.append(jn[pair])
            if mode in ("stick", "bonded"):
                tangent_col = np.zeros(2 * pair_count)
                tangent_col[t] = 1.0
                columns.append(tangent_col)
                equations.append(t)
                base.append(jt[pair])
        scaled_impulse = np.zeros(2 * pair_count)
        if columns:
            mapping = np.column_stack(columns)
            block = response[equations] @ mapping
            rhs = initial_closing[equations] - block @ base
            delta, *_ = np.linalg.lstsq(block, rhs, rcond=None)
            scaled_impulse = mapping @ (np.asarray(base) + delta)
        v = incoming + ((jacobian.T @ (scale * scaled_impulse)) * inv_mass).reshape(-1, 2)
        closing, slip = (-(jacobian @ v.ravel())).reshape(-1, 2).T
        closing = closing - eff_allow
        pn, pt = scaled_impulse.reshape(-1, 2).T
        dn, dt = _impulse_changes_mixed(pn, pt, closing, slip, mu, bonded_row)
        err = np.max(np.maximum(np.abs(dn), np.abs(dt)))
        if np.isfinite(err) and err <= speed_tol:
            return v, pn * reduced_mass, pt * reduced_mass
        return None

    res = on_face(guess)
    if res is not None:
        return res
    choices = ("open", "normal") if mu == 0.0 else ("open", "stick", "positive", "negative")
    free_pairs = [i for i in range(pair_count) if not bonded_row[i]]
    for idx_p in free_pairs:
        for mode in choices:
            if mode != guess[idx_p]:
                alt = guess.copy()
                alt[idx_p] = mode
                res = on_face(alt)
                if res is not None:
                    return res
    if len(mass) <= 5:
        for a, b in itertools.combinations(free_pairs, 2):
            for ma, mb in itertools.product(choices, repeat=2):
                if ma == guess[a] or mb == guess[b]:
                    continue
                alt = guess.copy()
                alt[a], alt[b] = ma, mb
                res = on_face(alt)
                if res is not None:
                    return res
    if len(free_pairs) <= 6:
        for modes_free in itertools.product(choices, repeat=len(free_pairs)):
            alt = guess.copy()
            for idx_p, m in zip(free_pairs, modes_free):
                alt[idx_p] = m
            res = on_face(alt)
            if res is not None:
                return res
    return None


def _simultaneous_mixed(incoming, mass, left, right, normal, mu, allowance, bonded_mask,
                        max_iter=512, abs_tol=1e-13, rel_tol=1e-11):
    """Multi-field nodal contact solver supporting mixed bonded and unbonded pairs."""
    node_count, body_count, _ = incoming.shape
    pairs = np.arange(len(left))
    incidence = np.zeros((body_count, len(pairs)))
    incidence[left, pairs] = -1.0
    incidence[right, pairs] = 1.0
    reduced_mass = 1.0 / (1.0 / mass[:, left] + 1.0 / mass[:, right])
    tangent = np.stack((-normal[:, :, 1], normal[:, :, 0]), axis=2)
    speed_scale = np.max(np.linalg.norm(incoming[:, left] - incoming[:, right], axis=2), axis=1)
    speed_tol = abs_tol + rel_tol * speed_scale
    eff_allow = np.where(bonded_mask, 0.0, allowance)
    jn = np.zeros((node_count, len(pairs)))
    jt = np.zeros_like(jn)
    jn_imp = np.zeros_like(jn)
    jt_imp = np.zeros_like(jt)
    velocity = incoming.copy()
    relax = 0.9 / (body_count - 1)
    polished_flags = np.zeros(node_count, dtype=bool)

    for iteration in range(max_iter + 1):
        relative = velocity[:, left] - velocity[:, right]
        closing = np.einsum("npi,npi->np", relative, normal) - eff_allow
        slip = np.einsum("npi,npi->np", relative, tangent)
        change_n, change_t = _impulse_changes_mixed(jn, jt, closing, slip, mu, bonded_mask)
        residual = np.maximum(np.abs(change_n), np.abs(change_t)).max(axis=1)
        if not np.isfinite(residual).all():
            raise ArithmeticError("nonfinite mixed multi-contact residual")
        converged = (residual <= speed_tol) | polished_flags
        if iteration == max_iter and iteration > 0:
            for idx in np.flatnonzero(~converged):
                polished = _polish_node_mixed(
                    incoming[idx], mass[idx], incidence, normal[idx], tangent[idx],
                    reduced_mass[idx], mu, jn[idx], jt[idx], jn[idx] + change_n[idx],
                    jt[idx] + slip[idx], speed_tol[idx], allowance[idx], bonded_mask[idx],
                )
                if polished is not None:
                    velocity[idx], jn_imp[idx], jt_imp[idx] = polished
                    polished_flags[idx] = True
                    converged[idx] = True
        if np.all(converged):
            unpol = ~polished_flags
            if np.any(unpol):
                jn_imp[unpol] = reduced_mass[unpol] * jn[unpol]
                jt_imp[unpol] = reduced_mass[unpol] * jt[unpol]
            frame = incoming[:, :1]
            initial_energy = np.sum(mass[:, :, None] * (incoming - frame) ** 2, axis=(1, 2))
            final_energy = np.sum(mass[:, :, None] * (velocity - frame) ** 2, axis=(1, 2))
            bound = 1e-11 * initial_energy + mass.sum(axis=1) * speed_tol ** 2
            if np.any(final_energy > initial_energy + bound):
                raise ArithmeticError("mixed nodal kinetic energy increased")
            return velocity, jn_imp, jt_imp
        if iteration == max_iter:
            raise ArithmeticError(
                f"mixed multi-contact residual unresolved after {iteration} updates; "
                f"worst ratio = {np.max((residual / speed_tol)[~converged]):.6g}"
            )
        change_n[converged] = 0.0
        change_t[converged] = 0.0
        jn += relax * change_n
        jt += relax * change_t
        impulse = reduced_mass[:, :, None] * (jn[:, :, None] * normal + jt[:, :, None] * tangent)
        velocity = incoming + (incidence @ impulse) / mass[:, :, None]


class AlwaysStickGapProjector:
    """C2 test-only negative control: gap-corrected F2 until first jn > 0, then bilateral stick."""

    def __init__(self, kernel, mu=0.5, gap_mod=None):
        self.base_kernel = kernel
        if gap_mod is None:
            gap_mod = driver.Engine(REPO).gap
        self.gap_projector = gap_mod.GapProjector(kernel)
        self.derived = self.gap_projector.derived
        self.mu = float(mu)
        self.bonded_pairs = set()
        self.calls = 0
        self.last_step_jn_sum = 0.0
        self.last_step_jt_sum = 0.0
        self.last_step_coulomb_excess = 0.0

    def project(self, boundary, dt, ids, nodes, mass, grad, vel, centers, friction):
        if not np.isfinite(dt) or dt <= 0.0:
            raise ValueError("invalid contact time step")
        if not np.isfinite(friction) or friction < 0.0:
            raise ValueError("invalid contact friction")
        self.last_step_jn_sum = 0.0
        self.last_step_jt_sum = 0.0
        self.last_step_coulomb_excess = 0.0
        if not len(mass):
            return
        if np.any(mass < 0.0) or not np.isfinite(mass).all():
            raise ValueError("invalid field mass")

        groups = np.asarray(boundary.groups)
        positions = np.asarray(boundary.positions)
        n_bodies = len(centers)
        verts = 256
        if (not n_bodies or groups.dtype.kind not in "iu" or groups.shape != (n_bodies * verts,)
                or positions.shape != (n_bodies * verts, 2) or not np.isfinite(positions).all()
                or not np.array_equal(groups, np.repeat(np.arange(n_bodies), verts))):
            raise ValueError("expected 256 transported, body-ordered boundary vertices per field")
        if np.any(ids < 0) or np.any(ids >= n_bodies):
            raise ValueError("field not bound to material surface")
        vertices = positions.reshape(n_bodies, verts, 2)

        def pair_limits(left_ids, right_ids, normals):
            shape = left_ids.shape
            a, b, direction = left_ids.ravel(), right_ids.ravel(), normals.reshape(-1, 2)
            result = np.empty(len(a), dtype=float)
            for start in range(0, len(a), 128):
                chunk = slice(start, start + 128)
                v_a = np.einsum("nvd,nd->nv", vertices[a[chunk]], direction[chunk])
                v_b = np.einsum("nvd,nd->nv", vertices[b[chunk]], direction[chunk])
                gap = v_b.min(axis=1) - v_a.max(axis=1)
                result[chunk] = np.maximum(gap, 0.0) / dt
            if not np.isfinite(result).all():
                raise ArithmeticError("nonfinite gap allowance")
            return result.reshape(shape)

        active = np.flatnonzero(mass > 1e-14 * mass.max())
        if len(active) < 2:
            self.calls += 1
            return

        body_pos = centers[ids[active]]
        order = active[np.lexsort((grad[active, 1], grad[active, 0],
                                   body_pos[:, 1], body_pos[:, 0], nodes[active]))]
        _, starts, counts = np.unique(nodes[order], return_index=True, return_counts=True)

        updates = []
        new_bonds = set()
        jn_total = 0.0
        jt_total = 0.0
        excess_total = 0.0

        for k in np.unique(counts[counts >= 2]):
            rows = order[starts[counts == k, None] + np.arange(k)]
            left, right = np.triu_indices(k, k=1)
            if k == 2:
                swap = ids[rows[:, 0]] > ids[rows[:, 1]]
                rows[swap] = rows[swap, ::-1]
            normal = self.derived._normals(rows, left, right, ids, mass, grad, centers)
            allowance = pair_limits(ids[rows[:, left]], ids[rows[:, right]], normal)

            if k == 2:
                a_rows, b_rows = rows[:, 0], rows[:, 1]
                a_ids, b_ids = ids[a_rows], ids[b_rows]
                is_bonded = np.array(
                    [(int(a), int(b)) in self.bonded_pairs for a, b in zip(a_ids, b_ids)],
                    dtype=bool,
                )
                va_out = vel[a_rows].copy()
                vb_out = vel[b_rows].copy()
                if np.any(~is_bonded):
                    un = ~is_bonded
                    va_u, vb_u, jn_u, jt_u = self.derived._pair_impulse(
                        mass[a_rows[un]], mass[b_rows[un]], vel[a_rows[un]], vel[b_rows[un]],
                        normal[un, 0], friction, allowance[un, 0],
                    )
                    va_out[un] = va_u
                    vb_out[un] = vb_u
                    jn_total += float(np.sum(jn_u))
                    jt_total += float(np.sum(np.abs(jt_u)))
                    for ai, bi, jv in zip(a_ids[un], b_ids[un], jn_u):
                        if jv > 0.0:
                            new_bonds.add((int(ai), int(bi)))
                if np.any(is_bonded):
                    bd = is_bonded
                    ma_b, mb_b = mass[a_rows[bd]], mass[b_rows[bd]]
                    va_b, vb_b = vel[a_rows[bd]], vel[b_rows[bd]]
                    n_b = normal[bd, 0]
                    rel = va_b - vb_b
                    inv = 1.0 / ma_b + 1.0 / mb_b
                    closing = np.sum(rel * n_b, axis=1)
                    jn_b = closing / inv
                    tan_vec = rel - closing[:, None] * n_b
                    jt_b = np.linalg.norm(tan_vec, axis=1) / inv
                    imp = rel / inv[:, None]
                    va_out[bd] = va_b - imp / ma_b[:, None]
                    vb_out[bd] = vb_b + imp / mb_b[:, None]
                    jn_total += float(np.sum(jn_b))
                    jt_total += float(np.sum(jt_b))
                    excess_total += float(np.sum(np.maximum(jt_b - friction * np.maximum(jn_b, 0.0), 0.0)))
                result = np.stack((va_out, vb_out), axis=1)
            else:
                left_ids = ids[rows[:, left]]
                right_ids = ids[rows[:, right]]
                bonded_mask = np.zeros(left_ids.shape, dtype=bool)
                for r_idx in range(left_ids.shape[0]):
                    for p_idx in range(left_ids.shape[1]):
                        ai, bi = int(left_ids[r_idx, p_idx]), int(right_ids[r_idx, p_idx])
                        pair_key = (ai, bi) if ai < bi else (bi, ai)
                        if pair_key in self.bonded_pairs:
                            bonded_mask[r_idx, p_idx] = True
                result, jn_imp, jt_imp = _simultaneous_mixed(
                    vel[rows], mass[rows], left, right, normal, friction, allowance, bonded_mask
                )
                jn_total += float(np.sum(jn_imp))
                jt_total += float(np.sum(np.abs(jt_imp)))
                excess_total += float(np.sum(np.maximum(np.abs(jt_imp) - friction * np.maximum(jn_imp, 0.0), 0.0)))
                for r_idx in range(left_ids.shape[0]):
                    for p_idx in range(left_ids.shape[1]):
                        if not bonded_mask[r_idx, p_idx] and jn_imp[r_idx, p_idx] > 0.0:
                            ai, bi = int(left_ids[r_idx, p_idx]), int(right_ids[r_idx, p_idx])
                            new_bonds.add((ai, bi) if ai < bi else (bi, ai))
            if not np.isfinite(result).all():
                raise ArithmeticError("nonfinite C2 contact velocity")
            updates.append((rows, result))

        for rows, result in updates:
            vel[rows] = result
        self.bonded_pairs.update(new_bonds)
        self.last_step_jn_sum = jn_total
        self.last_step_jt_sum = jt_total
        self.last_step_coulomb_excess = excess_total
        self.calls += 1


# ---------------------------------------------------------------------------
# 2. A-1a Runner (S / F2 / C1 via pinned driver; C2 via AlwaysStickGapProjector)
# ---------------------------------------------------------------------------

def run_c2_bed_or_mini_arm(engine, template_arm, out, schedule=None, kind="RUN", limit_s=None):
    """Run a C2 (always-stick F) arm matching `driver.run_arm` trace & receipt format."""
    driver.require(kind in ("RUN", "SMOKE", "TEST"), "run kind")
    driver.require(template_arm.contact == "F2", "pass the matched F2 Arm as template for C2")
    out = Path(out)
    out.mkdir()
    started_ns, start = time.time_ns(), time.monotonic()
    plan = engine.plan(template_arm)
    limit = plan["limit_s"] if limit_s is None else limit_s
    if limit is None:
        driver.require(kind == "TEST", "no registered limit")
        limit = math.inf

    c2_arm_dict = asdict(template_arm)
    c2_arm_dict["contact"] = "C2"
    c2_arm_dict["name"] = template_arm.name.replace("-F2-", "-C2-")

    steps_done, status, runner, rows = 0, "INCOMPLETE", None, []
    monitors = driver.Monitors(mini=template_arm.geometry != "BED")
    stop = dict(k_u=None, h_u=None, phi_u=None, bottom_pressure_E_u=None, first_native_target_step=None)
    c2_proj = None
    try:
        runner = driver.ArmRunner(engine, template_arm, observe=True)
        # Swap the F2 GapProjector with AlwaysStickGapProjector on this private runner instance only.
        c2_proj = AlwaysStickGapProjector(runner.kernel, mu=0.5, gap_mod=engine.gap)
        runner.projector = c2_proj
        rows = engine.schedule(template_arm, runner.total) if schedule is None else list(schedule)
        with (out / "trace.csv").open("x", encoding="ascii", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(driver.COLUMNS)
            initial = runner.initial_record()
            writer.writerow([driver.csv_value(initial[c]) for c in driver.COLUMNS])
            status = "COMPLETE"
            for i, (k, phase, height, wall) in enumerate(rows):
                if time.monotonic() - start >= limit:
                    status = "TIME_LIMIT"
                    break
                _, rec = runner.step(k, phase, height, wall, capture_pairs=i == len(rows) - 1)
                rec["interfield_normal_impulse"] = c2_proj.last_step_jn_sum
                steps_done = k
                writer.writerow([driver.csv_value(rec[c]) for c in driver.COLUMNS])
                if not k % 25:
                    stream.flush()
                monitors.update(k, rec)
                if phase == "LOAD" and template_arm.geometry == "BED":
                    stop.update(k_u=k, h_u=height, phi_u=rec["phi_m"], bottom_pressure_E_u=rec["bottom_pressure_E"])
                    if stop["first_native_target_step"] is None and rec["bottom_pressure_E"] >= engine.solver.TARGET:
                        stop["first_native_target_step"] = k
    except BaseException as exc:
        if out.is_dir() and not (out / "incomplete.json").exists():
            driver.write_json(out / "incomplete.json", dict(
                label=LABEL, arm=c2_arm_dict["name"], status="INCOMPLETE",
                steps_done=steps_done, reason=f"{type(exc).__name__}: {exc}",
            ))
        raise

    o = runner.observer
    unloading = None
    if template_arm.geometry == "BED":
        last = rows[steps_done - 1] if steps_done else None
        unloading = dict(
            **stop, unload_speed=engine.const.V0 / template_arm.unload_div,
            unload_steps_done=sum(1 for r in rows[:steps_done] if r[1] == "UNLOAD"),
            unload_travel_done=None if not last or stop["h_u"] is None or last[1] != "UNLOAD"
            else last[2] - stop["h_u"],
        )
    result = dict(
        label=LABEL, physics_result=False, registration="planA_step1_a1a", arm=c2_arm_dict,
        schedule_kind=kind, status=status, steps_scheduled=len(rows), steps_planned=plan["steps"],
        steps_done=steps_done, elapsed_s=time.monotonic() - start,
        limit_s=None if math.isinf(limit) else limit, started_ns=started_ns, ended_ns=time.time_ns(),
        plan=plan, dt=runner.dt, grid=runner.grid, points=len(runner.ids), disks=runner.geometry["disks"],
        box_width=runner.view.WIDTH, floor=runner.view.LO, initial_height=runner.geometry["h0"],
        sources=engine.source_record(), seed_sha256=runner.seed_sha256, boundary_sha256=runner.boundary_sha256,
        trace_sha256=driver.sha((out / "trace.csv").read_bytes()),
        final_state_sha256=driver.array_sha(runner.x, runner.v, runner.affine, runner.elastic),
        floor_audit=dict(runner.advance.audit),
        observer_calls=dict(other_walls=o.other_walls_calls, contact=o.contact_calls_total),
        c2_bonded_pair_count=len(c2_proj.bonded_pairs),
        monitors=monitors.summary(), first_force=None, unloading=unloading,
        last_step_pairs=o.pairs, environment=driver.environment(),
        stage3_go=False, three_dimensional_go=False,
        note="C2 test-only negative control (always-stick after first positive normal contact impulse)",
    )
    driver.write_json(out / "result.json", result)
    driver.write_json(out / "receipt.json", dict(
        driver.read_receipt(out, result),
        result_sha256=driver.sha((out / "result.json").read_bytes()),
    ))
    return result


def run_a1a_arm(engine, contact, cells, out, unload_div=1, kind="RUN", limit_s=None):
    """Run one Slim Plan A Step A-1a unloading arm: contact in (S, F2, C1, C2)."""
    driver.require(contact in ("S", "F2", "C1", "C2"), f"unsupported A-1a contact: {contact}")
    driver.require(cells in (12, 16, 24), f"Slim Plan A Step A-1a cells must be in (12, 16, 24), got {cells}")
    speed_tag = "V0" if unload_div == 1 else f"U{unload_div}"
    if contact == "C2":
        tpl = driver.Arm("reg2", f"R2-BED-F2-P-{speed_tag}-{cells:02d}", "BED", "F2", "P", cells, 1, unload_div)
        return run_c2_bed_or_mini_arm(engine, tpl, out, kind=kind, limit_s=limit_s)
    arm = driver.Arm("reg2", f"R2-BED-{contact}-P-{speed_tag}-{cells:02d}", "BED", contact, "P", cells, 1, unload_div)
    return driver.run_arm(engine, arm, out, kind=kind, limit_s=limit_s)


# ---------------------------------------------------------------------------
# 3. U7 Lateral Push-Off Under Held Top-Plate Load Servo (②-b)
# ---------------------------------------------------------------------------

def apply_u7_lateral_pusher(xy, mass, gv, x_push, y_band_lo, v_push):
    """One-way +x lateral pusher acting ONLY on active nodes with y >= y_band_lo."""
    mask = (xy[:, 1] >= y_band_lo) & (xy[:, 0] <= x_push) & (gv[:, 0] < v_push)
    before_x = gv[:, 0].copy()
    gv[mask, 0] = v_push
    dv_x = gv[:, 0] - before_x
    if mass is None:
        return dv_x
    return float(mass @ dv_x)


class TopPlateServo:
    """EMA-filtered, slew-damped PI velocity servo maintaining top-plate force near F_hold."""

    def __init__(self, f_hold, v_max, kp=4.0, ki=0.08, alpha=0.05, beta=0.20, h_min=0.095):
        if f_hold <= 0.0 or v_max <= 0.0:
            raise ValueError("servo requires positive f_hold and v_max")
        self.f_hold = float(f_hold)
        self.v_max = float(v_max)
        self.kp = float(kp)
        self.ki = float(ki)
        self.alpha = float(alpha)
        self.beta = float(beta)
        self.h_min = float(h_min)
        self.f_ema = float(f_hold)
        self.err_int = 0.0
        self.wall_speed = 0.0

    def update(self, f_top, height, dt):
        self.f_ema = (1.0 - self.alpha) * self.f_ema + self.alpha * float(f_top)
        rel_err = (self.f_hold - self.f_ema) / self.f_hold
        # Anti-windup integral accumulation only when plate is not saturated against free-fall drop
        if abs(rel_err) < 0.5:
            self.err_int = max(-2.0, min(2.0, self.err_int + rel_err * self.alpha))
        v_cmd = max(-self.v_max, min(self.v_max, (self.kp * rel_err + self.ki * self.err_int) * self.v_max))
        self.wall_speed = (1.0 - self.beta) * self.wall_speed + self.beta * v_cmd
        new_height = max(self.h_min, height - dt * self.wall_speed)
        if new_height == self.h_min and self.wall_speed > 0.0:
            self.wall_speed = 0.0
        return self.wall_speed, new_height


U7_COLUMNS = (
    "step", "time_code", "phase", "height", "u_press", "push_disp", "push_disp_over_D",
    "bottom_MPa", "top_MPa", "top_ema_MPa", "pusher_MPa",
    "f_pair_n_MPa", "f_pair_t_MPa", "f_pair_coulomb_excess_MPa",
    "sigma_yy_band_MPa", "p_band_MPa",
    "upper_dx_over_D", "lower_dx_over_D", "kinetic_energy", "momentum_y_residual",
    "two_field_nodes", "floor_max_penetration",
)


def run_u7_arm(engine, contact, cells, out, s_max_over_d=0.5,
               n_load_override=None, n_push_override=None,
               servo_cfg=None, kind="RUN", limit_s=7200.0):
    """Run one U7 two-disk lateral push-off arm (contact in F2, C2, S; cells in 8, 12, 16)."""
    driver.require(contact in ("F2", "C2", "S"), f"U7 contact must be F2, C2, or S, got {contact}")
    driver.require(kind in ("RUN", "SMOKE", "TEST"), "run kind")
    out = Path(out)
    out.mkdir()
    started_ns, start = time.time_ns(), time.monotonic()

    c = engine.const
    cfg = dict(U7_SERVO_DEFAULTS)
    if servo_cfg:
        cfg.update(servo_cfg)

    tpl_contact = "F2" if contact == "C2" else contact
    arm = driver.Arm("reg1", f"U7-G2-{contact}-P-V4-{cells:02d}", "G2", tpl_contact, "P", cells, 4)
    runner = driver.ArmRunner(engine, arm, observe=True)

    # Install C2 projector or exact F2 (jn, jt) recorder
    u7_pair_obs = dict(jn=0.0, jt=0.0, excess=0.0)
    c2_proj = None
    if contact == "C2":
        c2_proj = AlwaysStickGapProjector(runner.kernel, mu=0.5, gap_mod=engine.gap)
        runner.projector = c2_proj
    elif contact == "F2":
        orig_pair = runner.projector.derived._pair_impulse

        def tracked_pair(*args):
            res = orig_pair(*args)
            jn_arr, jt_arr = res[2], res[3]
            u7_pair_obs["jn"] += float(np.sum(jn_arr))
            u7_pair_obs["jt"] += float(np.sum(np.abs(jt_arr)))
            u7_pair_obs["excess"] += float(np.sum(np.maximum(np.abs(jt_arr) - 0.5 * np.maximum(jn_arr, 0.0), 0.0)))
            return res

        runner.projector.derived._pair_impulse = tracked_pair

    # Wrap _other_walls to add lower floor anvil + upper one-way lateral pusher during PUSH phase only
    push_state = dict(active=False, x_push=0.0, y_band_lo=0.0, v_push=0.0, push_dvs=[])
    prev_other_walls = runner.floor._other_walls
    anvil_y_cut = c.LO + 1.5 / runner.grid

    def u7_walls(solver, xy, gv, lid):
        prev_other_walls(solver, xy, gv, lid)
        if push_state["active"]:
            # Clamp bottom ~1.5 cells of lower disk horizontally (symmetric rough anvil)
            gv[xy[:, 1] <= anvil_y_cut, 0] = 0.0
            dv_x = apply_u7_lateral_pusher(
                xy, None, gv, push_state["x_push"], push_state["y_band_lo"], push_state["v_push"]
            )
            push_state["push_dvs"].append(dv_x)

    runner.floor._other_walls = u7_walls

    # Initial contact-plane band mask for S observation (|y_init - (LO + W7)| <= 1/grid)
    y_contact0 = c.LO + c.W7
    band_mask = np.abs(runner.x[:, 1] - y_contact0) <= (1.0 / runner.grid)
    lower_mask = runner.ids == 0
    upper_mask = runner.ids == 1
    lower_x0 = float(np.mean(runner.x[lower_mask, 0]))
    upper_x0 = float(np.mean(runner.x[upper_mask, 0]))

    dt = runner.dt
    v_load = c.V0 / 4.0
    v_push = c.V0 / 4.0
    h0 = runner.geometry["h0"]
    u_press_target = 2.0 * (U7_EPS_PER_DISK * c.D + 2.0 * c.GP)
    n_load = math.ceil(u_press_target / (v_load * dt)) if n_load_override is None else int(n_load_override)
    s_max = float(s_max_over_d) * c.D
    n_push = math.ceil(s_max / (v_push * dt)) if n_push_override is None else int(n_push_override)

    status = "COMPLETE"
    steps_done = 0
    load_top_forces = []
    f_hold = None
    smoke_dummy_f_hold = False
    servo = None
    height = h0
    x_push0 = None
    y_band_lo = None
    max_abs_res = 0.0
    max_pen = 0.0
    push_metrics = dict(
        min_f_pair_n_MPa=math.inf, max_coulomb_excess_MPa=0.0,
        max_s_band_tension_MPa=0.0,
        servo_rel_err_max=0.0, servo_rel_err_p95=0.0,
    )
    servo_errs = []

    try:
        with (out / "trace.csv").open("x", encoding="ascii", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(U7_COLUMNS)
            writer.writerow([
                0, 0.0, "INITIAL", h0, 0.0, 0.0, 0.0,
                0.0, 0.0, 0.0, 0.0,
                0.0 if contact != "S" else "", 0.0 if contact != "S" else "", 0.0 if contact != "S" else "",
                0.0 if contact == "S" else "", 0.0 if contact == "S" else "",
                0.0, 0.0, 0.0, 0.0, 0 if contact != "S" else "", 0.0,
            ])

            # Phase 1: LOAD
            for k in range(1, n_load + 1):
                if time.monotonic() - start >= limit_s:
                    status = "TIME_LIMIT"
                    break
                u7_pair_obs["jn"] = u7_pair_obs["jt"] = u7_pair_obs["excess"] = 0.0
                push_state["push_dvs"].clear()
                height = h0 - dt * k * v_load
                _, rec = runner.step(k, "LOAD", height, v_load, capture_pairs=False)
                steps_done = k
                load_top_forces.append(rec["top_force"])
                max_abs_res = max(max_abs_res, abs(rec["momentum_residual"]))
                max_pen = max(max_pen, rec["floor_max_penetration"])

                f_pair_n = f_pair_t = f_exc = None
                if contact == "C2":
                    f_pair_n = (c2_proj.last_step_jn_sum / dt) / c.D * c.E_MPA
                    f_pair_t = (c2_proj.last_step_jt_sum / dt) / c.D * c.E_MPA
                    f_exc = (c2_proj.last_step_coulomb_excess / dt) / c.D * c.E_MPA
                elif contact == "F2":
                    f_pair_n = (u7_pair_obs["jn"] / dt) / c.D * c.E_MPA
                    f_pair_t = (u7_pair_obs["jt"] / dt) / c.D * c.E_MPA
                    f_exc = (u7_pair_obs["excess"] / dt) / c.D * c.E_MPA
                s_band = p_band = None
                if contact == "S" and np.any(band_mask):
                    tau = runner.material.stress(runner.elastic[band_mask])
                    vol_j = runner.volume[band_mask] * np.linalg.det(runner.elastic[band_mask])
                    s_band = float(np.sum(runner.volume[band_mask] * tau[:, 1, 1]) / np.sum(vol_j)) * c.E_MPA
                    p_band = -s_band

                ux = (float(np.mean(runner.x[upper_mask, 0])) - upper_x0) / c.D
                lx = (float(np.mean(runner.x[lower_mask, 0])) - lower_x0) / c.D
                writer.writerow([
                    k, k * dt, "LOAD", height, h0 - height, 0.0, 0.0,
                    rec["bottom_MPa"], rec["top_MPa"], rec["top_MPa"], 0.0,
                    driver.csv_value(f_pair_n), driver.csv_value(f_pair_t), driver.csv_value(f_exc),
                    driver.csv_value(s_band), driver.csv_value(p_band),
                    ux, lx, rec["kinetic_energy"], rec["momentum_residual"],
                    driver.csv_value(rec["two_field_nodes"]), rec["floor_max_penetration"],
                ])
                if not k % 50:
                    stream.flush()

            # Initialize Phase 2: PUSH
            if status == "COMPLETE":
                tail_n = min(U7_HOLD_AVG_STEPS, len(load_top_forces))
                f_hold = float(np.mean(load_top_forces[-tail_n:])) if tail_n > 0 else 0.0
                if f_hold <= 0.0:
                    if kind == "RUN":
                        raise ValueError(f"U7 Phase 1 ended with non-positive F_hold={f_hold}")
                    f_hold = 1e-6
                    smoke_dummy_f_hold = True
                servo = TopPlateServo(
                    f_hold=f_hold,
                    v_max=c.V0 / cfg["v_max_div"],
                    kp=cfg["kp"],
                    ki=cfg["ki"],
                    alpha=cfg["alpha"],
                    beta=cfg["beta"],
                    h_min=cfg["h_min_over_d"] * c.D,
                )
                y_mid = c.LO + 0.5 * height
                y_band_lo = y_mid + 0.15 * c.D
                x_push0 = float(np.min(runner.x[upper_mask, 0]))
                push_state["active"] = True
                push_state["y_band_lo"] = y_band_lo
                push_state["v_push"] = v_push
                h_press_end = height

                for m in range(1, n_push + 1):
                    if time.monotonic() - start >= limit_s:
                        status = "TIME_LIMIT"
                        break
                    k = n_load + m
                    disp = m * dt * v_push
                    push_state["x_push"] = x_push0 + disp
                    push_state["push_dvs"].clear()
                    u7_pair_obs["jn"] = u7_pair_obs["jt"] = u7_pair_obs["excess"] = 0.0

                    wall_speed = servo.wall_speed
                    _, rec = runner.step(k, "PUSH", height, wall_speed, capture_pairs=m == n_push)
                    steps_done = k
                    # Update servo for next step based on measured top_force
                    _, height = servo.update(rec["top_force"], height, dt)

                    push_imp = sum(float(runner.observer.mass @ dv) for dv in push_state["push_dvs"])
                    pusher_MPa = (push_imp / dt) / c.D * c.E_MPA
                    top_ema_MPa = (servo.f_ema / c.D) * c.E_MPA
                    rel_err = abs(servo.f_ema - f_hold) / f_hold
                    servo_errs.append(rel_err)

                    max_abs_res = max(max_abs_res, abs(rec["momentum_residual"]))
                    max_pen = max(max_pen, rec["floor_max_penetration"])

                    f_pair_n = f_pair_t = f_exc = None
                    if contact == "C2":
                        f_pair_n = (c2_proj.last_step_jn_sum / dt) / c.D * c.E_MPA
                        f_pair_t = (c2_proj.last_step_jt_sum / dt) / c.D * c.E_MPA
                        f_exc = (c2_proj.last_step_coulomb_excess / dt) / c.D * c.E_MPA
                    elif contact == "F2":
                        f_pair_n = (u7_pair_obs["jn"] / dt) / c.D * c.E_MPA
                        f_pair_t = (u7_pair_obs["jt"] / dt) / c.D * c.E_MPA
                        f_exc = (u7_pair_obs["excess"] / dt) / c.D * c.E_MPA
                    if f_pair_n is not None:
                        push_metrics["min_f_pair_n_MPa"] = min(push_metrics["min_f_pair_n_MPa"], f_pair_n)
                        push_metrics["max_coulomb_excess_MPa"] = max(push_metrics["max_coulomb_excess_MPa"], f_exc)

                    s_band = p_band = None
                    if contact == "S" and np.any(band_mask):
                        tau = runner.material.stress(runner.elastic[band_mask])
                        vol_j = runner.volume[band_mask] * np.linalg.det(runner.elastic[band_mask])
                        s_band = float(np.sum(runner.volume[band_mask] * tau[:, 1, 1]) / np.sum(vol_j)) * c.E_MPA
                        p_band = -s_band
                        push_metrics["max_s_band_tension_MPa"] = max(push_metrics["max_s_band_tension_MPa"], s_band)

                    ux = (float(np.mean(runner.x[upper_mask, 0])) - upper_x0) / c.D
                    lx = (float(np.mean(runner.x[lower_mask, 0])) - lower_x0) / c.D
                    writer.writerow([
                        k, k * dt, "PUSH", height, h0 - h_press_end, disp, disp / c.D,
                        rec["bottom_MPa"], rec["top_MPa"], top_ema_MPa, pusher_MPa,
                        driver.csv_value(f_pair_n), driver.csv_value(f_pair_t), driver.csv_value(f_exc),
                        driver.csv_value(s_band), driver.csv_value(p_band),
                        ux, lx, rec["kinetic_energy"], rec["momentum_residual"],
                        driver.csv_value(rec["two_field_nodes"]), rec["floor_max_penetration"],
                    ])
                    if not k % 50:
                        stream.flush()
    except BaseException as exc:
        if out.is_dir() and not (out / "incomplete.json").exists():
            driver.write_json(out / "incomplete.json", dict(
                label=LABEL, arm=arm.name, status="INCOMPLETE",
                steps_done=steps_done, reason=f"{type(exc).__name__}: {exc}",
            ))
        raise

    if servo_errs:
        push_metrics["servo_rel_err_max"] = float(np.max(servo_errs))
        push_metrics["servo_rel_err_p95"] = float(np.percentile(servo_errs, 95))
    if math.isinf(push_metrics["min_f_pair_n_MPa"]):
        push_metrics["min_f_pair_n_MPa"] = None

    # Parse sustained release s_rel directly from written trace with full continuity & finiteness checks
    trace_raw = (out / "trace.csv").read_bytes()
    trace_info = _inspect_u7_trace_bytes(
        trace_raw, contact, expected_n_push=n_push, expected_n_load=n_load
    )
    s_rel = trace_info["s_rel"]

    result = dict(
        label=LABEL, physics_result=False, registration="planA_step1_u7",
        arm=dict(name=arm.name, contact=contact, cells=cells, s_max_over_d=s_max_over_d),
        schedule_kind=kind, status=status, steps_scheduled=n_load + n_push, steps_done=steps_done,
        n_load=n_load, n_push=n_push, elapsed_s=time.monotonic() - start, dt=dt, grid=runner.grid,
        f_hold_code=f_hold, f_hold_MPa=None if f_hold is None else (f_hold / c.D) * c.E_MPA,
        smoke_dummy_f_hold=smoke_dummy_f_hold,
        servo_cfg=cfg, x_push0=x_push0, y_band_lo=y_band_lo, anvil_y_cut=anvil_y_cut,
        s_rel=s_rel,
        u7_trace_valid=trace_info["valid"],
        u7_trace_error=trace_info["reason"],
        min_f_pair_n_MPa=push_metrics["min_f_pair_n_MPa"],
        max_tension_MPa=None if push_metrics["min_f_pair_n_MPa"] is None else max(0.0, -push_metrics["min_f_pair_n_MPa"]),
        max_coulomb_excess_MPa=push_metrics["max_coulomb_excess_MPa"],
        max_s_band_tension_MPa=push_metrics["max_s_band_tension_MPa"] if contact == "S" else None,
        servo_rel_err_max=push_metrics["servo_rel_err_max"],
        servo_rel_err_p95=push_metrics["servo_rel_err_p95"],
        c2_bonded_pair_count=len(c2_proj.bonded_pairs) if c2_proj is not None else None,
        monitors=dict(max_abs_momentum_residual=max_abs_res, max_floor_penetration=max_pen),
        sources=engine.source_record(), trace_sha256=driver.sha(trace_raw),
        final_state_sha256=driver.array_sha(runner.x, runner.v, runner.affine, runner.elastic),
        environment=driver.environment(), stage3_go=False, three_dimensional_go=False,
    )
    driver.write_json(out / "result.json", result)
    receipt = dict(
        label=LABEL, trace_sha256=result["trace_sha256"],
        result_sha256=driver.sha((out / "result.json").read_bytes()),
        rows=steps_done + 1,
    )
    driver.write_json(out / "receipt.json", receipt)
    return result


def _is_finite_number(val):
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def _inspect_u7_trace_bytes(raw_csv_bytes, contact, expected_n_push=None, expected_n_load=None):
    """Inspect a U7 trace and distinguish valid release, valid non-release, and technical defects (NSQ-SU-04 / SU13-G01)."""
    def _bad(reason, push_rows=0):
        return dict(
            valid=False, reason=reason, s_rel=None, push_rows=push_rows,
            min_f_n=None, max_tension=None, max_coulomb_excess=None,
        )

    try:
        reader = csv.DictReader(io.StringIO(raw_csv_bytes.decode("ascii"), newline=""))
        fieldnames = reader.fieldnames or []
        rows = list(reader)
    except Exception as exc:
        return _bad(f"decode_error:{exc}")
    col = "p_band_MPa" if contact == "S" else "f_pair_n_MPa"
    for req_col in ("step", "phase", "push_disp", col):
        if req_col not in fieldnames:
            return _bad(f"missing_required_column:{req_col}")
    push_rows = [r for r in rows if r.get("phase") == "PUSH"]
    if len(push_rows) < 2:
        return _bad(f"insufficient_push_rows:{len(push_rows)}", push_rows=len(push_rows))
    if expected_n_push is not None and len(push_rows) != int(expected_n_push):
        return _bad(f"push_row_count_mismatch:{len(push_rows)}!={int(expected_n_push)}", push_rows=len(push_rows))
    try:
        steps = [int(r["step"]) for r in push_rows]
    except (TypeError, ValueError):
        return _bad("non_integer_push_step", push_rows=len(push_rows))
    if expected_n_load is not None and steps[0] != int(expected_n_load) + 1:
        return _bad(f"push_start_step_mismatch:{steps[0]}!={int(expected_n_load) + 1}", push_rows=len(push_rows))
    for i in range(1, len(steps)):
        if steps[i] != steps[i - 1] + 1:
            return _bad(f"non_contiguous_push_step:{steps[i - 1]}->{steps[i]}", push_rows=len(push_rows))

    has_exc = "f_pair_coulomb_excess_MPa" in fieldnames
    vals = []
    disps = []
    excs = []
    for r in push_rows:
        try:
            v = float(r[col])
            d = float(r["push_disp"])
            ex = float(r["f_pair_coulomb_excess_MPa"]) if has_exc else None
        except (TypeError, ValueError):
            return _bad("unparseable_numeric", push_rows=len(push_rows))
        if (not math.isfinite(v)) or (not math.isfinite(d)) or (has_exc and not math.isfinite(ex)):
            return _bad("non_finite_push_value", push_rows=len(push_rows))
        vals.append(v)
        disps.append(d)
        if has_exc:
            excs.append(ex)
    for i in range(1, len(disps)):
        if disps[i] < disps[i - 1] - 1e-12:
            return _bad("non_monotonic_push_disp", push_rows=len(push_rows))

    min_fn = min(vals)
    max_tens = max(0.0, -min_fn)
    max_exc = max(excs) if has_exc else None

    # Suffix-max on |normal contact stress| so sustained tension never yields false release (P3-S5-01)
    n = len(vals)
    suffix_abs_max = [0.0] * n
    cur = -math.inf
    for i in range(n - 1, -1, -1):
        cur = max(cur, abs(vals[i]))
        suffix_abs_max[i] = cur
    s_rel = None
    for i in range(n):
        if suffix_abs_max[i] <= THETA_MPA:
            s_rel = disps[i]
            break
    return dict(
        valid=True, reason=None, s_rel=s_rel, push_rows=n,
        min_f_n=min_fn, max_tension=max_tens, max_coulomb_excess=max_exc,
    )


def _compute_u7_s_rel_from_bytes(raw_csv_bytes, contact, expected_n_push=None, expected_n_load=None):
    info = _inspect_u7_trace_bytes(
        raw_csv_bytes, contact, expected_n_push=expected_n_push, expected_n_load=expected_n_load
    )
    return info["s_rel"] if info["valid"] else None


def evaluate_u7_results(arms_by_key, d_disk=0.1):
    """Evaluate U7 decision code strictly per reg2 §4 thresholds."""
    required = (("F2", 12), ("F2", 16), ("C2", 12), ("C2", 16))
    for key in required:
        if key not in arms_by_key or arms_by_key[key].get("status") != "COMPLETE":
            return dict(decision="TECHNICAL_INCOMPLETE", missing_or_incomplete=list(key))

    f12, f16 = arms_by_key[("F2", 12)], arms_by_key[("F2", 16)]
    c12, c16 = arms_by_key[("C2", 12)], arms_by_key[("C2", 16)]

    # Guard technical trace validity, schedule completion, and finite numeric metrics (NSQ-SU-04 / SU13-G01)
    for key, arm in ((("F2", 12), f12), (("F2", 16), f16), (("C2", 12), c12), (("C2", 16), c16)):
        if arm.get("u7_trace_valid") is False:
            return dict(
                decision="TECHNICAL_INCOMPLETE",
                invalid_trace=dict(arm=list(key), reason=arm.get("u7_trace_error", "invalid_trace")),
            )
        if "steps_scheduled" in arm and "steps_done" in arm:
            if arm["steps_done"] != arm["steps_scheduled"]:
                return dict(
                    decision="TECHNICAL_INCOMPLETE",
                    step_count_mismatch=dict(arm=list(key), done=arm["steps_done"], scheduled=arm["steps_scheduled"]),
                )
        if "n_load" in arm and "n_push" in arm and "steps_done" in arm:
            if arm["n_push"] < 2 or arm["steps_done"] != int(arm["n_load"]) + int(arm["n_push"]):
                return dict(
                    decision="TECHNICAL_INCOMPLETE",
                    push_schedule_mismatch=dict(
                        arm=list(key), n_load=arm["n_load"], n_push=arm["n_push"], steps_done=arm["steps_done"]
                    ),
                )
        trace_bytes = arm.get("trace_bytes")
        if trace_bytes is None and arm.get("trace_path") is not None:
            tp = Path(arm["trace_path"])
            if not tp.is_file():
                return dict(decision="TECHNICAL_INCOMPLETE", missing_trace=dict(arm=list(key)))
            trace_bytes = tp.read_bytes()
        if trace_bytes is None and arm.get("u7_trace_valid") is not True:
            # NSQ-SU-04: refuse unverified legacy scalar-only records without trace bytes or u7_trace_valid=True
            return dict(
                decision="TECHNICAL_INCOMPLETE",
                unverified_trace=dict(arm=list(key), reason="missing_trace_or_u7_trace_valid_flag"),
            )
        for fld in ("min_f_pair_n_MPa", "max_tension_MPa", "max_coulomb_excess_MPa"):
            val = arm.get(fld)
            if not _is_finite_number(val):
                return dict(decision="TECHNICAL_INCOMPLETE", non_finite=dict(arm=list(key), field=fld))
        sr = arm.get("s_rel")
        if sr is not None and not _is_finite_number(sr):
            return dict(decision="TECHNICAL_INCOMPLETE", non_finite=dict(arm=list(key), field="s_rel"))
        if trace_bytes is not None:
            if arm.get("trace_sha256") is not None and driver.sha(trace_bytes) != arm["trace_sha256"]:
                return dict(
                    decision="TECHNICAL_INCOMPLETE",
                    trace_sha256_mismatch=dict(arm=list(key)),
                )
            tinfo = _inspect_u7_trace_bytes(
                trace_bytes,
                key[0],
                expected_n_push=arm.get("n_push"),
                expected_n_load=arm.get("n_load"),
            )
            if not tinfo["valid"]:
                return dict(
                    decision="TECHNICAL_INCOMPLETE",
                    invalid_trace=dict(arm=list(key), reason=tinfo["reason"]),
                )
            if tinfo["s_rel"] != arm.get("s_rel"):
                if not (
                    _is_finite_number(tinfo["s_rel"])
                    and _is_finite_number(arm.get("s_rel"))
                    and abs(tinfo["s_rel"] - arm["s_rel"]) <= 1e-12
                ):
                    return dict(
                        decision="TECHNICAL_INCOMPLETE",
                        s_rel_trace_mismatch=dict(arm=list(key), trace_s_rel=tinfo["s_rel"], arm_s_rel=arm.get("s_rel")),
                    )
            if abs(tinfo["min_f_n"] - arm["min_f_pair_n_MPa"]) > 1e-9 or abs(tinfo["max_tension"] - arm["max_tension_MPa"]) > 1e-9:
                return dict(
                    decision="TECHNICAL_INCOMPLETE",
                    force_trace_mismatch=dict(arm=list(key), trace_min_fn=tinfo["min_f_n"], arm_min_fn=arm["min_f_pair_n_MPa"]),
                )
            if tinfo["max_coulomb_excess"] is not None and abs(tinfo["max_coulomb_excess"] - arm["max_coulomb_excess_MPa"]) > 1e-9:
                return dict(
                    decision="TECHNICAL_INCOMPLETE",
                    coulomb_trace_mismatch=dict(arm=list(key), trace_exc=tinfo["max_coulomb_excess"], arm_exc=arm["max_coulomb_excess_MPa"]),
                )

    # 1. No tension in F2
    if f12["min_f_pair_n_MPa"] < -THETA_MPA or f16["min_f_pair_n_MPa"] < -THETA_MPA:
        return dict(decision="U7_FAIL_TENSION", f12_min_MPa=f12["min_f_pair_n_MPa"], f16_min_MPa=f16["min_f_pair_n_MPa"])

    # 2. Release achieved in F2 on both 12 and 16
    if f12["s_rel"] is None or f16["s_rel"] is None:
        return dict(decision="U7_FAIL_NO_RELEASE", s_rel_12=f12["s_rel"], s_rel_16=f16["s_rel"])

    # 3. Grid agreement |s_rel(12) - s_rel(16)| <= D/16
    grid_tol = d_disk / 16.0
    grid_diff = abs(f12["s_rel"] - f16["s_rel"])
    if not math.isfinite(grid_diff) or grid_diff > grid_tol:
        return dict(decision="U7_FAIL_GRID", grid_diff=grid_diff, grid_tol=grid_tol,
                    s_rel_12=f12["s_rel"], s_rel_16=f16["s_rel"])

    # 4. Discriminating power vs C2 (tension diff >= 0.04 MPa OR C2 Coulomb excess >= 0.04 MPa)
    power_by_grid = {}
    for g, fa, ca in ((12, f12, c12), (16, f16, c16)):
        dtens = ca["max_tension_MPa"] - fa["max_tension_MPa"]
        texc = ca["max_coulomb_excess_MPa"]
        power_by_grid[str(g)] = dict(
            tension_diff_MPa=dtens, c2_coulomb_excess_MPa=texc,
            power_ok=(dtens >= U7_POWER_MPA) or (texc >= U7_POWER_MPA),
        )
    if not all(v["power_ok"] for v in power_by_grid.values()):
        return dict(decision="U7_NO_POWER", grid_diff=grid_diff, grid_tol=grid_tol, power=power_by_grid)

    # Optional S observation (never part of gate!)
    s_obs = {}
    for g, fa in ((12, f12), (16, f16)):
        sa = arms_by_key.get(("S", g))
        if sa and sa.get("status") == "COMPLETE":
            s_tens = sa.get("max_s_band_tension_MPa")
            s_srel = sa.get("s_rel")
            s_approx_f = (
                s_tens is not None and s_tens <= U7_POWER_MPA
                and s_srel is not None and abs(s_srel - fa["s_rel"]) <= grid_tol
            )
            s_obs[str(g)] = dict(max_s_band_tension_MPa=s_tens, s_rel=s_srel, s_approx_f=s_approx_f)

    return dict(
        decision="U7_PASS", s_rel_12=f12["s_rel"], s_rel_16=f16["s_rel"],
        grid_diff=grid_diff, grid_tol=grid_tol, power=power_by_grid, s_observation=s_obs,
    )


# ---------------------------------------------------------------------------
# 4. U8 Unilateral vs Bilateral Plate Contact (②-c)
# ---------------------------------------------------------------------------

def bilateral_top_wall(xy, mass, gv, lid, v_plate):
    """Test-only negative control matching 3D production bilateral overwrite."""
    top = xy[:, 1] >= lid
    before_y = gv[:, 1].copy()
    gv[top, 1] = v_plate
    return float(np.sum(mass[top] * (before_y[top] - gv[top, 1])))


def run_u8_unit_check(engine):
    """Run DRD-07 exact unit counterexample plus loading & unloading auxiliary cases."""
    c = engine.const
    floor = engine.fresh(driver.FLOOR_PATH, "u8_unit_floor")
    u6 = engine.solver
    lid = c.LO + c.BED_WIDTH

    def eval_case(v_plate, v_node):
        mass = np.array([1.0])
        xy = np.array([[c.LO + 0.5 * c.BED_WIDTH, lid]])

        # 1) Pinned suyoung_u6_first_dev.walls (computes floor impulse; inspect top dv directly)
        gv1 = np.array([[0.0, v_node]])
        before1 = gv1[0, 1]
        u6.walls(mass, xy, gv1, lid, v_plate)
        j1 = float(mass[0] * (before1 - gv1[0, 1]))

        # 2) Pinned material_floor._other_walls (WALL_SPEED = -v_plate)
        gv2 = np.array([[0.0, v_node]])
        before2 = gv2[0, 1]
        view = SimpleNamespace(LO=c.LO, WIDTH=c.BED_WIDTH, WALL_SPEED=-v_plate)
        floor._other_walls(view, xy, gv2, lid)
        j2 = float(mass[0] * (before2 - gv2[0, 1]))

        # 3) Test-only bilateral overwrite negative control
        gv3 = np.array([[0.0, v_node]])
        j3 = bilateral_top_wall(xy, mass, gv3, lid, v_plate)

        return dict(
            inputs=dict(mass=1.0, v_plate=v_plate, v_node=v_node),
            unilateral_u6_walls=dict(v_after=float(gv1[0, 1]), plate_impulse=j1),
            unilateral_material_floor=dict(v_after=float(gv2[0, 1]), plate_impulse=j2),
            bilateral_negative_control=dict(v_after=float(gv3[0, 1]), plate_impulse=j3),
        )

    cases = dict(
        drd07_faster_downward_node=eval_case(v_plate=-1.0, v_node=-2.0),
        normal_downward_push=eval_case(v_plate=-1.0, v_node=0.0),
        unloading_upward_separation=eval_case(v_plate=1.0, v_node=0.0),
    )
    ce = cases["drd07_faster_downward_node"]
    ld = cases["normal_downward_push"]
    ul = cases["unloading_upward_separation"]
    ok = (
        abs(ce["unilateral_u6_walls"]["v_after"] - (-2.0)) < 1e-14
        and abs(ce["unilateral_u6_walls"]["plate_impulse"]) < 1e-14
        and abs(ce["unilateral_material_floor"]["v_after"] - (-2.0)) < 1e-14
        and abs(ce["unilateral_material_floor"]["plate_impulse"]) < 1e-14
        and abs(ce["bilateral_negative_control"]["v_after"] - (-1.0)) < 1e-14
        and abs(ce["bilateral_negative_control"]["plate_impulse"] - (-1.0)) < 1e-14
        and abs(ld["unilateral_material_floor"]["v_after"] - (-1.0)) < 1e-14
        and abs(ld["unilateral_material_floor"]["plate_impulse"] - 1.0) < 1e-14
        and abs(ld["bilateral_negative_control"]["v_after"] - (-1.0)) < 1e-14
        and abs(ld["bilateral_negative_control"]["plate_impulse"] - 1.0) < 1e-14
        and abs(ul["unilateral_material_floor"]["v_after"] - 0.0) < 1e-14
        and abs(ul["unilateral_material_floor"]["plate_impulse"] - 0.0) < 1e-14
        and abs(ul["bilateral_negative_control"]["v_after"] - 1.0) < 1e-14
        and abs(ul["bilateral_negative_control"]["plate_impulse"] - (-1.0)) < 1e-14
    )
    return dict(
        label=LABEL, status="U8_UNIT_PASS" if ok else "U8_UNIT_FAIL",
        cases=cases, sources=engine.source_record(),
    )


def run_u8_dense_arm(engine, contact, cells, out, n_load_override=None, kind="RUN", limit_s=7200.0):
    """Run one U8 dense 49-disk loading arm with bilateral top-plate overwrite (report-only)."""
    driver.require(contact in ("S", "F2"), f"U8 dense contact must be S or F2, got {contact}")
    driver.require(cells in (12, 16, 24), f"U8 dense cells must be 12, 16, or 24, got {cells}")
    out = Path(out)
    out.mkdir()
    started_ns, start = time.time_ns(), time.monotonic()

    arm = driver.Arm("reg2", f"U8-BED-{contact}-BI-V0-{cells:02d}", "BED", contact, "P", cells, 1, 1)
    runner = driver.ArmRunner(engine, arm, observe=True)

    # Replace ONLY the top-plate line inside _other_walls with bilateral overwrite; keep side walls & observer
    o = runner.observer

    def bilateral_observed_walls(solver, xy, gv, lid):
        before = gv.copy()
        top = xy[:, 1] >= lid
        gv[top, 1] = -solver.WALL_SPEED
        gv[(xy[:, 0] <= solver.LO) & (gv[:, 0] < 0), 0] = 0.0
        gv[(xy[:, 0] >= solver.LO + solver.WIDTH) & (gv[:, 0] > 0), 0] = 0.0
        o.dv.append(gv[:, 1] - before[:, 1])
        o.side += int(np.count_nonzero(gv[:, 0] != before[:, 0]))
        o.wall_speeds.append(solver.WALL_SPEED)
        o.lids.append(lid)
        o.other_walls_calls += 1

    runner.floor._other_walls = bilateral_observed_walls

    # Schedule: LOAD phase only (up to Phi_m >= 0.95)
    full_rows = engine.schedule(arm, runner.total, n_unload=0)
    rows = full_rows if n_load_override is None else full_rows[:int(n_load_override)]
    status = "COMPLETE"
    steps_done = 0
    monitors = driver.Monitors(mini=False)

    with (out / "trace.csv").open("x", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(driver.COLUMNS)
        initial = runner.initial_record()
        writer.writerow([driver.csv_value(initial[c]) for c in driver.COLUMNS])
        for k, phase, height, wall in rows:
            if time.monotonic() - start >= limit_s:
                status = "TIME_LIMIT"
                break
            _, rec = runner.step(k, phase, height, wall, capture_pairs=False)
            steps_done = k
            writer.writerow([driver.csv_value(rec[c]) for c in driver.COLUMNS])
            if not k % 50:
                stream.flush()
            monitors.update(k, rec)

    trace_raw = (out / "trace.csv").read_bytes()
    result = dict(
        label=LABEL, physics_result=False, registration="planA_step1_u8_dense",
        plate_rule="bilateral_overwrite",
        arm=asdict(arm), schedule_kind=kind, status=status,
        steps_scheduled=len(rows), steps_done=steps_done, elapsed_s=time.monotonic() - start,
        dt=runner.dt, grid=runner.grid, sources=engine.source_record(),
        trace_sha256=driver.sha(trace_raw),
        final_state_sha256=driver.array_sha(runner.x, runner.v, runner.affine, runner.elastic),
        monitors=monitors.summary(), environment=driver.environment(),
        stage3_go=False, three_dimensional_go=False,
    )
    driver.write_json(out / "result.json", result)
    driver.write_json(out / "receipt.json", dict(
        driver.read_receipt(out, result),
        result_sha256=driver.sha((out / "result.json").read_bytes()),
    ))
    return result


# ---------------------------------------------------------------------------
# 5. A-1a Reader (m1 springback, m2 secant modulus, m3 open pairs, U4, Q13)
# ---------------------------------------------------------------------------

def interpolate_load_pressure_at_phi(load_rows, target_phi):
    """Exact first-crossing linear interpolation of bottom_MPa vs phi_m during LOAD."""
    for i in range(1, len(load_rows)):
        phi0, p0 = float(load_rows[i - 1]["phi_m"]), float(load_rows[i - 1]["bottom_MPa"])
        phi1, p1 = float(load_rows[i]["phi_m"]), float(load_rows[i]["bottom_MPa"])
        if phi0 <= target_phi <= phi1 and phi1 > phi0:
            t = (target_phi - phi0) / (phi1 - phi0)
            return p0 + t * (p1 - p0)
    return None


def parse_a1a_arm_metrics(arm_dir):
    """Parse m1 (sustained h_sep & e), m2, m3, U4, and loading Phi_m pressures from one A-1a folder."""
    arm_dir = Path(arm_dir)
    res = json.loads((arm_dir / "result.json").read_text(encoding="ascii"))
    with (arm_dir / "trace.csv").open("r", encoding="ascii", newline="") as f:
        rows = list(csv.DictReader(f))

    load_rows = [r for r in rows if r["phase"] in ("INITIAL", "LOAD")]
    unload_rows = [r for r in rows if r["phase"] == "UNLOAD"]
    h_u = res["unloading"]["h_u"]
    p_u_mpa = res["unloading"]["bottom_pressure_E_u"] * 10.0

    # U4 (2D): count UNLOAD steps where top_MPa < -0.008 MPa
    neg_top_steps = [int(r["step"]) for r in unload_rows if float(r["top_MPa"]) < -THETA_MPA]
    min_top_unload = min((float(r["top_MPa"]) for r in unload_rows), default=None)

    # m1: sustained h_sep where top_MPa <= 0.008 MPa through end of UNLOAD (suffix-max!)
    n_u = len(unload_rows)
    h_sep = h_sep_step = e_springback = None
    if n_u > 0:
        top_vals = [float(r["top_MPa"]) for r in unload_rows]
        suffix_max = [0.0] * n_u
        cur = -math.inf
        for i in range(n_u - 1, -1, -1):
            cur = max(cur, top_vals[i])
            suffix_max[i] = cur
        for i in range(n_u):
            if suffix_max[i] <= THETA_MPA:
                h_sep = float(unload_rows[i]["height"])
                h_sep_step = int(unload_rows[i]["step"])
                e_springback = h_sep / h_u - 1.0
                break

    # m2: secant slope between first UNLOAD steps with bottom_MPa <= 0.9 P_u and <= 0.5 P_u
    m2_secant = None
    if n_u > 0 and p_u_mpa > 0.0:
        r90 = next((r for r in unload_rows if float(r["bottom_MPa"]) <= 0.9 * p_u_mpa), None)
        r50 = next((r for r in unload_rows if float(r["bottom_MPa"]) <= 0.5 * p_u_mpa), None)
        if r90 is not None and r50 is not None:
            eps90 = (float(r90["height"]) - h_u) / h_u
            eps50 = (float(r50["height"]) - h_u) / h_u
            if eps50 > eps90:
                m2_secant = abs((float(r90["bottom_MPa"]) - float(r50["bottom_MPa"])) / (eps50 - eps90))

    # m3: final bottom_MPa and open vs undetermined pairs
    final_bottom = float(unload_rows[-1]["bottom_MPa"]) if n_u > 0 else None
    pairs = res.get("last_step_pairs") or []
    open_pairs = sum(
        1 for p in pairs
        if p["two_field_nodes"] > 0 and p["multi_field_nodes"] == 0 and p["two_field_impulse_norm_sum"] == 0.0
    )
    active_pairs = sum(
        1 for p in pairs
        if p["two_field_nodes"] > 0 and p["multi_field_nodes"] == 0 and p["two_field_impulse_norm_sum"] > 0.0
    )
    undetermined_multi_pairs = sum(1 for p in pairs if p["multi_field_nodes"] > 0)

    # Loading pressures at Phi_m = 0.84, 0.90, 0.95
    load_pressures = {
        f"{phi:.2f}": interpolate_load_pressure_at_phi(load_rows, phi)
        for phi in (0.84, 0.90, 0.95)
    }

    return dict(
        status=res["status"],
        contact=res["arm"]["contact"],
        cells=res["arm"]["cells"],
        h_u=h_u,
        p_u_MPa=p_u_mpa,
        h_sep=h_sep,
        h_sep_step=h_sep_step,
        e_springback=e_springback,
        m2_secant_MPa=m2_secant,
        m3_final_bottom_MPa=final_bottom,
        m3_open_pairs=open_pairs,
        m3_active_pairs=active_pairs,
        m3_undetermined_multi_pairs=undetermined_multi_pairs,
        u4_negative_top_steps=len(neg_top_steps),
        u4_min_top_unload_MPa=min_top_unload,
        u4_pass=(len(neg_top_steps) == 0),
        load_pressures_MPa=load_pressures,
    )


def evaluate_a1a_results(arm_dirs_by_key, q13_path=Q13_SUMMARY_PATH):
    """Aggregate Slim Plan A Step A-1a unloading arms with Q13 cross-check and 16->24 drift."""
    metrics = {f"{c}_{g}": parse_a1a_arm_metrics(path) for (c, g), path in sorted(arm_dirs_by_key.items())}
    u4_pass_all = all(m["u4_pass"] for m in metrics.values())

    # Required arm sets (NSQ-SU-04): lock the full 8-arm set and required Q13 S/F2 16&24 set
    required_core_arms = {(c, g) for c in ("S", "F2", "C1", "C2") for g in (16, 24)}
    required_q13_arms = {(c, g) for c in ("S", "F2") for g in (16, 24)}
    present_keys = set(arm_dirs_by_key.keys())
    missing_core_arms = sorted(required_core_arms - present_keys)
    missing_q13_arms = sorted(required_q13_arms - present_keys)

    # Cross-check S and F2 loading pressures against Q13 summary.json (NSQ-SU-04: safe key & denom guards)
    q13_check = {}
    grid_idx_map = {12: 0, 16: 1, 24: 2, 36: 3}
    expected_q13_arms = sorted(
        required_q13_arms | {(c, g) for (c, g) in present_keys if c in ("S", "F2") and g in grid_idx_map}
    )
    expected_q13_pts = 3 * len(expected_q13_arms)
    checked_q13_pts = 0
    q13_error = None
    if missing_q13_arms:
        q13_ok = False
        q13_error = f"missing_required_q13_arms:{missing_q13_arms}"
    elif not Path(q13_path).is_file():
        q13_ok = False
        q13_error = "missing_q13_file"
    else:
        q13_ok = True
        try:
            q13 = json.loads(Path(q13_path).read_text(encoding="ascii"))
            if not isinstance(q13, dict):
                raise ValueError("q13 root is not dict")
        except Exception as exc:
            q13_ok = False
            q13_error = f"q13_parse_error:{exc}"
            q13 = {}
        if q13_ok:
            targets = q13.get("targets")
            if not isinstance(targets, dict):
                q13_ok = False
                q13_error = "missing_q13_targets"
            else:
                for (contact, cells) in expected_q13_arms:
                    q_arm = "S" if contact == "S" else "F"
                    gidx = grid_idx_map[cells]
                    m = metrics[f"{contact}_{cells}"]
                    diffs = {}
                    for phi_str in ("0.84", "0.90", "0.95"):
                        ref = None
                        try:
                            pts = targets[phi_str]["arms"][q_arm]["points_in_grid_order"]
                            ref = pts[gidx]["pressure_MPa"]
                        except (KeyError, IndexError, TypeError):
                            ref = None
                        got = m["load_pressures_MPa"].get(phi_str)
                        if (
                            not _is_finite_number(ref)
                            or ref <= 0.0
                            or not _is_finite_number(got)
                        ):
                            rel = None
                            q13_ok = False
                            if q13_error is None:
                                q13_error = f"invalid_q13_point:{contact}_{cells}@{phi_str}"
                        else:
                            rel = abs(got - ref) / ref
                            if not math.isfinite(rel) or rel > 1e-6:
                                q13_ok = False
                            else:
                                checked_q13_pts += 1
                        diffs[phi_str] = dict(ref_MPa=ref, got_MPa=got, rel_diff=rel)
                    q13_check[f"{contact}_{cells}"] = diffs
            if checked_q13_pts != expected_q13_pts:
                q13_ok = False
    # Also require all loaded arms to be COMPLETE when deciding
    all_complete = bool(metrics) and all(m.get("status") == "COMPLETE" for m in metrics.values())
    if not all_complete:
        q13_ok = False

    # Same-grid ratios and 16 -> 24 grid drift
    ratios = {}
    for g in (12, 16, 24):
        if f"S_{g}" in metrics and f"F2_{g}" in metrics:
            e_s = metrics[f"S_{g}"]["e_springback"]
            e_f = metrics[f"F2_{g}"]["e_springback"]
            entry = dict(e_S=e_s, e_F2=e_f,
                         S_over_F2=(e_s / e_f) if (_is_finite_number(e_s) and _is_finite_number(e_f) and e_s > 0 and e_f > 0) else None)
            for ctrl in ("C1", "C2"):
                if f"{ctrl}_{g}" in metrics:
                    e_c = metrics[f"{ctrl}_{g}"]["e_springback"]
                    entry[f"e_{ctrl}"] = e_c
                    entry[f"F2_over_{ctrl}"] = (e_f / e_c) if (_is_finite_number(e_f) and _is_finite_number(e_c) and e_f > 0 and e_c > 0) else None
            ratios[str(g)] = entry

    drift_16_24 = {}
    for c in ("S", "F2", "C1", "C2"):
        if f"{c}_16" in metrics and f"{c}_24" in metrics:
            e16 = metrics[f"{c}_16"]["e_springback"]
            e24 = metrics[f"{c}_24"]["e_springback"]
            drift_16_24[c] = abs(math.log(e24 / e16)) if (_is_finite_number(e16) and _is_finite_number(e24) and e16 > 0 and e24 > 0) else None

    # Slim decision code requires full 8-arm core set {S, F2, C1, C2} x {16, 24} + Q13 identity (NSQ-SU-04)
    complete_8_arms = (len(missing_core_arms) == 0)
    decision = "PARTIAL_REPORT_ONLY"
    if not all_complete or not q13_ok:
        decision = "TECHNICAL_INCOMPLETE"
    elif not complete_8_arms:
        decision = "PARTIAL_REPORT_ONLY"
    elif "24" in ratios and drift_16_24.get("S") is not None and drift_16_24.get("F2") is not None:
        band = max(0.08, 3.0 * max(drift_16_24["S"], drift_16_24["F2"]) + 0.04)
        sf24 = ratios["24"]["S_over_F2"]
        if sf24 is None or abs(math.log(sf24)) > band:
            decision = "SLIM_A1A_SF_SEPARATED"
        else:
            c_sep = False
            for ctrl in ("C1", "C2"):
                fc = ratios["24"].get(f"F2_over_{ctrl}")
                dc = drift_16_24.get(ctrl)
                if fc is None:
                    if f"{ctrl}_24" in metrics:
                        c_sep = True  # one arm separated while control failed to separate!
                elif dc is not None and abs(math.log(fc)) > max(0.08, 3.0 * max(drift_16_24["F2"], dc) + 0.04):
                    c_sep = True
            decision = "SLIM_A1A_SF_WITHIN_BAND_POWER_OK" if c_sep else "SLIM_A1A_NO_POWER_OR_DRIFT_DOMINATED"

    return dict(
        label=LABEL,
        physics_result=False,
        full_reg2_ladder_complete=False,
        not_physical_pellet_springback=True,
        stage3_go=False,
        three_dimensional_go=False,
        decision=decision,
        complete_8_arms=complete_8_arms,
        missing_core_arms=[list(k) for k in missing_core_arms],
        u4_pass_all=u4_pass_all,
        q13_loading_identity_ok=q13_ok,
        q13_error=q13_error,
        q13_loading_check=q13_check,
        same_grid_ratios=ratios,
        drift_16_24_ln=drift_16_24,
        arms=metrics,
    )


# ---------------------------------------------------------------------------
# 6. CLI
# ---------------------------------------------------------------------------

def main(argv=None):
    p = argparse.ArgumentParser(description="Slim Plan A Step A-1 driver (2D unloading S/F/C1/C2 + U4 + U7 + U8)")
    sub = p.add_subparsers(dest="mode", required=True)
    sub.add_parser("CHECK_ONLY", help="Verify pinned sources and run U8 unit gate (0 MPM steps)")
    sub.add_parser("U8_UNIT", help="Run DRD-07 U8 unit test and print JSON")

    sm = sub.add_parser("SMOKE", help="Tiny truncated wiring smoke across C2, U7, U8 dense")
    sm.add_argument("--out", type=Path)

    a1a = sub.add_parser("RUN_A1A", help="Run one A-1a 49-disk unloading arm")
    a1a.add_argument("--contact", required=True, choices=("S", "F2", "C1", "C2"))
    a1a.add_argument("--cells", required=True, type=int, choices=(12, 16, 24))
    a1a.add_argument("--unload-div", type=int, default=1, choices=(1, 4))
    a1a.add_argument("--out", required=True, type=Path)

    u7 = sub.add_parser("RUN_U7", help="Run one U7 2-disk lateral push-off arm")
    u7.add_argument("--contact", required=True, choices=("F2", "C2", "S"))
    u7.add_argument("--cells", required=True, type=int, choices=(8, 12, 16))
    u7.add_argument("--s-max-over-d", type=float, default=1.0)
    u7.add_argument("--out", required=True, type=Path)

    u8d = sub.add_parser("RUN_U8_DENSE", help="Run one U8 dense 49-disk bilateral top-plate loading arm")
    u8d.add_argument("--contact", required=True, choices=("S", "F2"))
    u8d.add_argument("--cells", required=True, type=int, choices=(12, 16, 24))
    u8d.add_argument("--out", required=True, type=Path)

    args = p.parse_args(argv)
    engine = load_engine(REPO)

    if args.mode == "CHECK_ONLY":
        u8 = run_u8_unit_check(engine)
        print(json.dumps(dict(
            label=LABEL, pinned_sources_ok=True, n_pinned_sources=len(engine.source_record()),
            u8_unit_status=u8["status"], mpm_steps=0,
        ), indent=2))
        return 0 if u8["status"] == "U8_UNIT_PASS" else 1

    if args.mode == "U8_UNIT":
        u8 = run_u8_unit_check(engine)
        print(json.dumps(u8, indent=2))
        return 0 if u8["status"] == "U8_UNIT_PASS" else 1

    if args.mode == "SMOKE":
        out = args.out if args.out else Path(tempfile.mkdtemp(prefix="suyoung_planA_step1_smoke_"))
        out.mkdir(parents=True, exist_ok=True)
        arm_f2 = driver.Arm("reg1", "SMOKE-G2-F2-08", "G2", "F2", "P", 8, 1)
        sched = engine.schedule(arm_f2, 1.0)[:4]
        r_c2 = run_c2_bed_or_mini_arm(engine, arm_f2, out / "c2", schedule=sched, kind="SMOKE")
        r_u7 = run_u7_arm(engine, "F2", 8, out / "u7_f2", n_load_override=6, n_push_override=4, kind="SMOKE")
        r_u8 = run_u8_dense_arm(engine, "S", 12, out / "u8_s12", n_load_override=4, kind="SMOKE")
        print(json.dumps(dict(
            smoke_status="PASS",
            c2_status=r_c2["status"], u7_status=r_u7["status"], u8_dense_status=r_u8["status"],
        ), indent=2))
        return 0

    if args.mode == "RUN_A1A":
        res = run_a1a_arm(engine, args.contact, args.cells, args.out, unload_div=args.unload_div, kind="RUN")
        print(f"A1A_DONE contact={args.contact} cells={args.cells} status={res['status']} elapsed_s={res['elapsed_s']:.1f}")
        return 0 if res["status"] == "COMPLETE" else 3

    if args.mode == "RUN_U7":
        res = run_u7_arm(engine, args.contact, args.cells, args.out, s_max_over_d=args.s_max_over_d, kind="RUN")
        print(f"U7_DONE contact={args.contact} cells={args.cells} status={res['status']} s_rel={res['s_rel']} "
              f"min_fn={res['min_f_pair_n_MPa']} exc={res['max_coulomb_excess_MPa']} elapsed_s={res['elapsed_s']:.1f}")
        return 0 if res["status"] == "COMPLETE" else 3

    if args.mode == "RUN_U8_DENSE":
        res = run_u8_dense_arm(engine, args.contact, args.cells, args.out, kind="RUN")
        print(f"U8_DENSE_DONE contact={args.contact} cells={args.cells} status={res['status']} elapsed_s={res['elapsed_s']:.1f}")
        return 0 if res["status"] == "COMPLETE" else 3

    return 2


if __name__ == "__main__":
    sys.exit(main())
