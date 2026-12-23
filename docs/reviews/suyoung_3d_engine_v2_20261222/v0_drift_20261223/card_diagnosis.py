#!/usr/bin/env python3
"""Where does the flying ball of V0 lose its momentum on a card?  A few minutes on one card.  DEVELOPMENT_DATA_ONLY, physics_result false.
Written before anything of it ran on a card.  No pass line: it tells causes apart (how the numbers are read: plan2c.md in gpu_stage2_20261223).

1 reciprocal  1 / x for every float32 from 1 to 2, against the true value: how often is the last digit wrong, to which side, how much on average.  On a
              card the engine's quotient momentum / mass is momentum x (this 1 / mass); the same is then asked at the masses the ball's nodes have
2 account     single steps of the flight taken apart: what every part of a step adds to the momentum of the ball, in parts of that momentum
                weights    the float32 weights of a point do not add up to 1
                sums       mass and momentum of a node are added up in float32, in the order in which the points arrive
                quotient   momentum / mass as this processor computes it, against the true quotient of the same two numbers
                light      nodes lighter than a millionth of a point get no speed
                gather     the speed of a point is added up in float32
              The engine as it is and the engine with transfer='double' start such a step from the same state; the second one adds up the same
              float32 numbers in float64, which is exact.  So the five add up to the change of the momentum in this step, to the last digit
3 flights     the same flight with one thing changed at a time: change of the momentum and of the spin per step, time of a step
The result is written after every part, so that a run that breaks off leaves what it had."""
import argparse
from contextlib import redirect_stdout
from dataclasses import replace
import io
import time

import numpy as np

import common

CELLS = 16                      # per diameter, as in V0
SAMPLES, EVERY = 100, 10        # account: so many single steps, one after every so many steps of the flight
STEPS, PARTS = 2000, 10         # flights: 0.4 of a turn
LAST_X = 23                     # reciprocal: 2^23 numbers = every float32 from 1 to 2
EXPECTED = dict(as_it_is="-1.1e-8, spin -8e-9 (blocks 1 and 2)", true_quotient="about -1.5e-9", double_sums="off by the error of the quick 1 / mass at the exactly added masses, less 1.6e-9; any size up to 6e-8",
                double_sums_true_quotient="about -1.6e-9", double="within 2e-10", double_and_point_speeds="as 'double'", mixed_points="about as 'as_it_is'",
                no_spin="another size: with one speed everywhere the rounding of the float32 sums repeats too (imitated: -1.2e-8 without any error of the quotient)",
                other_mass="another size, perhaps another sign: the last digit of 1 / mass is another one")      # if the quotient is the cause; from the same step on a processor (README.md of this folder)


def the_ball(eng, spin=1.0, heavier=1.0, mixed=None):
    """Bed of v0_flight.py.  heavier: stiffness and density times this number (same speeds, same step).  mixed: seed; points stored in a random order."""
    mat = eng.Material("SE_elastic", 22.06 * heavier, 0.36, 1e6, 1.0 * heavier)
    cp, _ = eng.wave_speeds(mat)
    omega = spin * 0.05 * cp / (0.5 / 1.5)
    bed = eng.bed_from_bodies([eng.Sphere((0.9, 0.75, 1.0), 0.5, 0, velocity=(0.05 * cp, 0.02 * cp, -0.004 * cp), spin=(0.0, 0.6 * omega, 0.8 * omega))], materials=(mat,),
                              friction=((0.0,),), box_um=(1.5, 1.5, 2.0), cells_per_um=CELLS, lid_um=1.95)
    if mixed is not None:
        q = np.random.default_rng(mixed).permutation(len(bed.x))
        bed = replace(bed, x=bed.x[q], v=bed.v[q], C=bed.C[q], body=bed.body[q])
    return bed


# --- 1 -----------------------------------------------------------------------------------------------------------------------------------------------------------------

def reciprocals(eng, x):
    """float32(1 / x) as the processor in use computes it."""
    import taichi as ti
    n = len(x)
    a, r = ti.field(ti.f32, n), ti.field(ti.f32, n)
    a.from_numpy(np.asarray(x, dtype=np.float32))

    @ti.kernel
    def turn_over():
        for i in range(n):
            r[i] = 1.0 / a[i]
    turn_over()
    return r.to_numpy()


def how_wrong(x, r):
    """x, r float32.  Everything in float64, where r x and 1 / x are known well enough to tell."""
    X, best = x.astype(np.float64), (1.0 / x.astype(np.float64)).astype(np.float32)
    return dict(numbers=len(x), too_small=float((r < best).mean()), too_large=float((r > best).mean()), mean_error=float((r.astype(np.float64) * X - 1.0).mean()),
                mean_error_of_the_nearest=float((best.astype(np.float64) * X - 1.0).mean()), worst_in_last_digits=float(np.abs((r.astype(np.float64) - 1.0 / X) / np.spacing(best)).max()))


# --- 2 -----------------------------------------------------------------------------------------------------------------------------------------------------------------

def account(eng, bed):
    """Mean and its uncertainty of the parts named above, per step; and the masses of the full nodes met on the way, added up in float32 and in float64."""
    a, b = eng.Engine(bed), eng.Engine(bed, transfer="double")
    host = lambda f: f.to_numpy().astype(np.float64)
    point, rows, masses = float(a.b_mass.to_numpy()[0]), [], ([], [])
    for _ in range(SAMPLES):
        a.run(EVERY, 0.0)
        st = a.state()
        b.set_state(st)
        k, before = a._k_hi(), point * host(a.v).sum(0)
        a._p2g(k)
        b._p2g(k)
        (p, m), (P, M) = ((host(q.grid_p).reshape(-1, 3), host(q.grid_m).ravel()) for q in (a, b))
        a._grid_speeds(k, 0.0)
        b._grid_speeds(k, 0.0)
        v = host(a.grid_v).reshape(-1, 3)
        for q in (a, b):
            q._g2p(q.ly)
        on = m > a.cut_grid
        true = p[on] / m[on][:, None]
        moved = (M[on][:, None] * v[on]).sum(0)
        parts = dict(weights=P.sum(0) - before, sums=(M[on][:, None] * true - P[on]).sum(0), quotient=(M[on][:, None] * (v[on] - true)).sum(0), light=-P[~on].sum(0), gather=point * host(a.v).sum(0) - moved,
                     all=point * host(a.v).sum(0) - before, all_with_transfer_double=point * host(b.v).sum(0) - before)
        rows.append([float(q @ before / (before @ before)) for q in parts.values()])
        full = M > 0.999 * M.max()
        for mine, q in zip(masses, (m, M)):
            mine.append(q[full].astype(np.float32))
        a.set_state(st)                                                                    # the engine itself takes this step in the next round
    r = np.array(rows)
    return dict(steps=len(r), **{k: dict(mean=float(r[:, i].mean()), uncertainty=float(r[:, i].std() / max(1, len(r) - 1) ** 0.5)) for i, k in enumerate(parts)}), *(np.concatenate(q) for q in masses)


# --- 3 -----------------------------------------------------------------------------------------------------------------------------------------------------------------

def variants(eng):
    """name -> function that makes the engine.  Not in the engine itself: what only tells causes apart."""
    import taichi as ti

    @ti.data_oriented
    class TrueQuotient(eng.Engine):
        @ti.func
        def _over(self, p, m):
            """Not float32(float64 / float64): that is made into a float32 quotient again on the way to the card."""
            return ti.cast(p, ti.f64) * (ti.cast(1.0, ti.f64) / ti.cast(m, ti.f64))

    @ti.data_oriented
    class QuickQuotient(eng.Engine):
        @ti.func
        def _over(self, p, m):
            return ti.cast(p, ti.f32) / ti.cast(m, ti.f32)

    def as_before_but_for_the_sums(sim):
        sim.gather, sim.cut_speed = ti.f32, sim.cut_grid
        return sim

    def point_speeds(sim):
        sim.v = ti.Vector.field(3, ti.f64, sim.n_pts)
        sim.v.from_numpy(sim.bed.v.astype(np.float64))
        return sim
    ball = lambda **k: the_ball(eng, **k)
    return dict(as_it_is=lambda: eng.Engine(ball()), true_quotient=lambda: TrueQuotient(ball()), double_sums=lambda: as_before_but_for_the_sums(QuickQuotient(ball(), transfer="double")),
                double_sums_true_quotient=lambda: as_before_but_for_the_sums(eng.Engine(ball(), transfer="double")), double=lambda: eng.Engine(ball(), transfer="double"),
                double_and_point_speeds=lambda: point_speeds(eng.Engine(ball(), transfer="double")), mixed_points=lambda: eng.Engine(ball(mixed=1)), no_spin=lambda: eng.Engine(ball(spin=0.0)),
                other_mass=lambda: eng.Engine(ball(heavier=1.5)))


def fly(sim):
    """Slope of the momentum along itself and of the spin along itself, per step; time of a step without the first part (it is compiled there)."""
    def read():
        v, C = sim.v.to_numpy().astype(float), sim.C.to_numpy().astype(float)
        x = sim._around(sim.points() - sim.body_centre(0)) / sim.bed.lx_um
        own = np.stack([C[:, 2, 1] - C[:, 1, 2], C[:, 0, 2] - C[:, 2, 0], C[:, 1, 0] - C[:, 0, 1]], 1).sum(0)
        return v.sum(0), np.cross(x, v - v.mean(0)).sum(0) + 0.25 * sim.dx ** 2 * own
    along = lambda q, q0: float(q @ q0 / (q0 @ q0) - 1.0)
    p0, L0 = read()
    spins, rows, times = np.linalg.norm(L0) > 1e-3 * np.linalg.norm(p0), [(0, 0.0, 0.0)], []
    for _ in range(PARTS):
        t0 = time.perf_counter()
        sim.run(STEPS // PARTS, 0.0)
        times.append((time.perf_counter() - t0) / (STEPS // PARTS))
        p, L = read()
        rows.append((sim.steps, along(p, p0), along(L, L0) if spins else 0.0))
    r = np.array(rows)
    slope = lambda i: float(np.polyfit(r[:, 0], r[:, i], 1)[0])
    return dict(points=sim.n_pts, steps=sim.steps, momentum_per_step=slope(1), spin_per_step=slope(2) if spins else None, momentum_change=float(np.abs(p - p0).max() / np.linalg.norm(p0)),
                ms_per_step=1e3 * float(np.median(times[1:])) if len(times) > 1 else None)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--arch", default="cpu")
    ap.add_argument("--out", default=str(common.HERE.parent / "v0_drift_20261223" / "out"))
    a = ap.parse_args()
    eng = common.engine()
    start = lambda: eng.start(a.arch, 1 if a.arch == "cpu" else None)
    res = dict(complete=False, flights={})

    def note(words, **new):
        res.update(new)
        with redirect_stdout(io.StringIO()):
            common.write("card_diagnosis", a.out, dict(cells_per_diameter=CELLS, account_steps=SAMPLES, flight_steps=STEPS, expected=EXPECTED), {}, res, {})
        print(words, flush=True)
    say = lambda q: f"last digit too small in {100 * q['too_small']:.1f} %, too large in {100 * q['too_large']:.1f} % of {q['numbers']} numbers, mean error {q['mean_error']:+.1e} (nearest float32: {q['mean_error_of_the_nearest']:+.1e})"
    start()
    x = (np.arange(1 << LAST_X, dtype=np.uint32) * (1 << (23 - LAST_X)) + 0x3F800000).view(np.float32)
    q = how_wrong(x, reciprocals(eng, x))
    note("1 / x from 1 to 2: " + say(q), reciprocal=q)
    start()
    parts, *masses = account(eng, the_ball(eng))
    note("account of a step: " + ", ".join(f"{k} {v['mean']:+.1e} (+- {v['uncertainty']:.0e})" for k, v in parts.items() if k != "steps"), account=parts)
    for name, x in zip(("node", "exact_node"), masses):
        q = how_wrong(x, reciprocals(eng, x))
        note(f"1 / mass of the full nodes, added up in float{32 if name == 'node' else 64}: " + say(q), **{f"reciprocal_at_the_{name}_masses": q})
    for name in variants(eng):
        start()
        t0 = time.perf_counter()
        res["flights"][name] = f = fly(variants(eng)[name]())
        note(f"{name}: momentum {f['momentum_per_step']:+.1e} per step" + (f", spin {f['spin_per_step']:+.1e}" if f["spin_per_step"] is not None else "") + (f", {f['ms_per_step']:.2f} ms a step" if f["ms_per_step"] else "") + f" ({time.perf_counter() - t0:.0f} s)")
    note("done", complete=True)


if __name__ == "__main__":
    main()
