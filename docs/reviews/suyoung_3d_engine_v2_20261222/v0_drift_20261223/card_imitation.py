#!/usr/bin/env python3
"""The flying ball of V0 on one processor thread, with the parts of a step that differ on a card made switchable.  DEVELOPMENT_DATA_ONLY.  Not a model of any card: it asks how large each
difference could make the loss of momentum.  Prints change of the momentum and of the spin per step (500 steps, slope).

  order   points    point after point, as the engine does on one thread
          card      all points give to their 1st node, then all to their 2nd, .. , within one such round in a random order (the threads of a card work in step)
          loose     groups of 32 points in step inside, the groups up to 30 rounds apart
          mixed     point after point in one random order
  divide  true      momentum / mass, rounded once
          turned    momentum x float32(1 / mass), both rounded to the nearest number
          low q     the same, but 1 / mass is lowered by q of its last digit before it is rounded: what if a card's quick reciprocal errs to the low side
  sums    f32, f64  mass and momentum of the nodes
  gather  f32 (one rounding per multiply-add, as on a card), f64, or 'around': float32 differences from the middle node
  light   0: nodes lighter than a millionth of a point have no speed (the engine as it was), v: they keep it
  fused   weights and what a point gives with fused multiply-adds (one rounding for a x b + c), term by term as in the text that Taichi hands to a card (card_code.py)
The ground case is checked to be the engine itself, bit for bit.       usage: card_imitation.py > card_imitation.txt      (about 15 minutes)
                                                                       card_imitation.py fused     only the cases whose name has this word"""
import os
from pathlib import Path
import sys

os.environ.setdefault("TI_SKIP_VERSION_CHECK", "ON")
os.environ.setdefault("TI_FAST_MATH", "0")              # as in blocks 2 and 2c
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / "known_solutions")]
import numpy as np  # noqa: E402
import taichi as ti  # noqa: E402
import card_diagnosis as d  # noqa: E402
import common  # noqa: E402

eng = common.engine()


@ti.data_oriented
class Card(eng.Engine):
    def ready(self, order="points", divide="true", sums="f32", gather="plain", light="0", fused=False):
        self.divide, self.low, self.how, self.fused = divide.split()[0], float(divide.split()[1]) if " " in divide else 0.0, gather, fused
        n, rng, grid = self.n_pts, np.random.default_rng(0), (self.nx, self.ny, self.nz)
        self.bottom = self.cut_grid * (1e-6 if light == "v" else 1.0)
        self.pm, self.pa = ti.Vector.field(3, ti.f32, n), ti.Matrix.field(3, 3, ti.f32, n)
        self.add = ti.f64 if sums == "f64" else ti.f32
        self.gp, self.gm, self.gv = ti.Vector.field(3, self.add, grid), ti.field(self.add, grid), ti.Vector.field(3, ti.f32, grid)
        p, o, self.lists = np.arange(n), np.arange(27), []
        for _ in range(4 if order in ("card", "loose") else 1):
            if order in ("points", "mixed"):
                e = ((p if order == "points" else rng.permutation(n))[:, None] * 27 + o).ravel()
            elif order == "card":
                e = np.concatenate([rng.permutation(n) * 27 + k for k in o])
            else:
                late = rng.uniform(0, 30, (n + 31) // 32)[p // 32]
                e = np.argsort((late[:, None] + o + 0.01 * rng.random((n, 27))).ravel(), kind="stable")
            self.lists.append(e.astype(np.int32))
        self.turn = ti.field(ti.i32, n * 27)
        self.turn.from_numpy(self.lists[0])
        return self

    @ti.func
    def ma(self, a, b, c):
        """a x b + c, rounded once (the product of two float32 numbers is exact in float64)."""
        return ti.cast(ti.cast(a, ti.f64) * ti.cast(b, ti.f64) + ti.cast(c, ti.f64), ti.f32)

    @ti.kernel
    def points_first(self):
        """The part of a step that is the same everywhere: strain, stress, what a point has to give (engine: first half of _p2g, elastic)."""
        dt, inv_dx = self.dt, self.inv_dx
        ti.loop_config(serialize=True)
        for p in range(self.n_pts):
            b = self.body[p]
            H = self.F[p]
            H += dt * self.C[p] + (dt * self.C[p]) @ H
            U, sig, V = ti.svd(ti.Matrix.identity(ti.f32, 3) + H)
            eps = ti.Vector([ti.log(sig[0, 0]), ti.log(sig[1, 1]), ti.log(sig[2, 2])])
            self.F[p] = H
            s, mu, la = eps[0] + eps[1] + eps[2], self.b_mu[b], self.b_lam[b]
            tau = U @ ti.Matrix([[2.0 * mu * eps[0] + la * s, 0.0, 0.0], [0.0, 2.0 * mu * eps[1] + la * s, 0.0], [0.0, 0.0, 2.0 * mu * eps[2] + la * s]]) @ U.transpose()
            if ti.static(self.fused):
                for r, q in ti.static(ti.ndrange(3, 3)):
                    self.pa[p][r, q] = self.ma(self.b_mass[b], self.C[p][r, q], -dt * self.b_vol[b] * 4.0 * inv_dx * inv_dx * tau[r, q])
            else:
                self.pa[p] = -dt * self.b_vol[b] * 4.0 * inv_dx * inv_dx * tau + self.b_mass[b] * self.C[p]
            self.pm[p] = self.b_mass[b] * self.v[p]

    @ti.kernel
    def give(self):
        ti.loop_config(serialize=True)
        for i, j, k in ti.ndrange(self.nx, self.ny, self.nz):
            self.gm[i, j, k], self.gp[i, j, k] = 0.0, ti.Vector([0.0, 0.0, 0.0])
        ti.loop_config(serialize=True)
        for e in range(self.n_pts * 27):
            p, o = self.turn[e] // 27, self.turn[e] % 27
            i, j, k = o // 9, (o // 3) % 3, o % 3
            base, fx, w = self._stencil(self.x[p] * self.inv_dx)
            n = self._node(base, i, j, k)
            if ti.static(self.fused):
                for q in ti.static(range(3)):
                    w[1, q] = self.ma(-(fx[q] - 1.0), fx[q] - 1.0, 0.75)
                weight, d, m = w[i, 0] * w[j, 1] * w[k, 2], (ti.cast(ti.Vector([i, j, k]), ti.f32) - fx) * self.dx, self.b_mass[self.body[p]]
                for q in ti.static(range(3)):
                    self.gp[n][q] += ti.cast(weight * self.ma(m, self.v[p][q], self.ma(d[2], self.pa[p][q, 2], self.ma(d[1], self.pa[p][q, 1], d[0] * self.pa[p][q, 0]))), self.add)
                self.gm[n] += ti.cast(m * weight, self.add)
            else:
                weight = w[i, 0] * w[j, 1] * w[k, 2]
                self.gp[n] += ti.cast(weight * (self.pm[p] + self.pa[p] @ ((ti.cast(ti.Vector([i, j, k]), ti.f32) - fx) * self.dx)), self.add)
                self.gm[n] += ti.cast(weight * self.b_mass[self.body[p]], self.add)

    @ti.kernel
    def speeds(self):
        ti.loop_config(serialize=True)
        for i, j, k in ti.ndrange(self.nx, self.ny, self.nz):
            m, v = self.gm[i, j, k], ti.Vector([0.0, 0.0, 0.0])
            if m > self.bottom:
                if ti.static(self.divide == "true"):
                    v = ti.cast(self.gp[i, j, k] / m, ti.f32)
                else:
                    t = 1.0 / ti.cast(m, ti.f64)
                    last = ti.cast(2.0, ti.f64) ** (ti.floor(ti.log(t) / ti.log(ti.cast(2.0, ti.f64))) - 23.0)
                    v = ti.cast(self.gp[i, j, k], ti.f32) * ti.cast(t - self.low * last, ti.f32)
            self.gv[i, j, k] = v

    @ti.kernel
    def take(self, ly: ti.f64):
        dt, dx, inv_dx = self.dt, self.dx, self.inv_dx
        ti.loop_config(serialize=True)
        for p in range(self.n_pts):
            Xp = self.x[p] * inv_dx
            base = ti.cast(ti.floor(Xp - 0.5), ti.i32)
            fx = ti.cast(Xp - ti.cast(base, self.pos), ti.f32)
            w = [0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2]
            if ti.static(self.fused):
                w[1] = ti.Vector([self.ma(-(fx[q] - 1.0), fx[q] - 1.0, 0.75) for q in range(3)])
            v, v64, C, mid = ti.Vector([0.0, 0.0, 0.0]), ti.Vector([0.0, 0.0, 0.0], ti.f64), ti.Matrix.zero(ti.f32, 3, 3), self.gv[self._node(base, 1, 1, 1)]
            for i, j, k in ti.static(ti.ndrange(3, 3, 3)):
                weight, g = w[i][0] * w[j][1] * w[k][2], self.gv[self._node(base, i, j, k)]
                if ti.static(self.how == "plain"):
                    v += weight * g
                elif ti.static(self.how == "f32"):
                    v = ti.cast(ti.cast(weight, ti.f64) * ti.cast(g, ti.f64) + ti.cast(v, ti.f64), ti.f32)
                elif ti.static(self.how == "around"):
                    v += weight * (g - mid)
                else:
                    v64 += ti.cast(weight, ti.f64) * ti.cast(g, ti.f64)
                C += 4.0 * inv_dx * inv_dx * weight * g.outer_product((ti.cast(ti.Vector([i, j, k]), ti.f32) - fx) * dx)
            if ti.static(self.how == "around"):
                v += mid
            if ti.static(self.how == "f64"):
                v = ti.cast(v64, ti.f32)
            self.v[p], self.C[p] = v, C
            x = self.x[p] + dt * v
            self.x[p] = ti.cast(ti.Vector([x[0] - ti.floor(x[0]), x[1] - ti.floor(x[1] / ly) * ly, x[2]]), self.pos)

    def run(self, n, lid_v=0.0):
        for _ in range(int(n)):
            if len(self.lists) > 1:
                self.turn.from_numpy(self.lists[self.steps % len(self.lists)])
            self.points_first()
            self.give()
            self.speeds()
            self.take(self.ly)
            self.steps += 1


def main():
    eng.start("cpu", 1)
    a, b = eng.Engine(d.the_ball(eng)), Card(d.the_ball(eng)).ready()
    a.run(30, 0.0)
    b.run(30)
    print(f"fast_math {'on' if ti.cfg.fast_math else 'off'}; the ground case is the engine, bit for bit: {all(np.array_equal(getattr(a, k).to_numpy(), getattr(b, k).to_numpy()) for k in ('x', 'v', 'C', 'F'))}")
    d.STEPS, d.PARTS = 500, 5
    rest = dict(gather="f32", light="0")
    cases = [("the engine as it was, one thread", {}, {})] + [(f"order {o}", dict(order=o, **rest), {}) for o in ("points", "card", "loose", "mixed")] + [
        (f"order {o}, quotient by a rounded 1 / mass", dict(order=o, divide="turned", **rest), {}) for o in ("points", "card", "loose")] + [
        (f"order card, 1 / mass low by {q} of its last digit", dict(order="card", divide=f"low {q}", **rest), {}) for q in (0.05, 0.10, 0.115, 0.15, 0.25)] + [
        ("float64 sums", dict(sums="f64", **rest), {}), ("float64 sums, gather in float64", dict(sums="f64", gather="f64"), {}), ("float64 sums, light nodes keep their speed", dict(sums="f64", gather="f32", light="v"), {}),
        ("all three (= transfer 'double')", dict(sums="f64", gather="f64", light="v"), {}), ("the same, gather around the middle node", dict(sums="f64", gather="around", light="v"), {}),
        ("order card, float32 sums, the rest as 'double'", dict(order="card", gather="f64", light="v"), {}), ("float64 sums, but 1 / mass low by 0.115", dict(sums="f64", divide="low 0.115", gather="f64", light="v"), {}),
        ("fused, order card, float32 sums, true quotient", dict(order="card", fused=True, **rest), {}), ("fused, order card, 1 / mass low by 0.115 of its last digit", dict(order="card", divide="low 0.115", fused=True, **rest), {}),
        ("fused, as 'double' (= the engine of block 2c on a card)", dict(sums="f64", gather="f64", light="v", fused=True), {}), ("fused, as 'double', no spin", dict(sums="f64", gather="f64", light="v", fused=True), dict(spin=0.0)),
        ("no spin", dict(order="points", **rest), dict(spin=0.0)), ("no spin, order card", dict(order="card", **rest), dict(spin=0.0)), ("no spin, as 'double'", dict(sums="f64", gather="f64", light="v"), dict(spin=0.0))]
    for name, how, ball in [q for q in cases if len(sys.argv) < 2 or sys.argv[1] in q[0]]:
        eng.start("cpu", 1)
        f = d.fly(Card(d.the_ball(eng, **ball)).ready(**how))
        print(f"{name:60s} momentum {f['momentum_per_step']:+.2e}   spin " + ("-" if f["spin_per_step"] is None else f"{f['spin_per_step']:+.2e}"), flush=True)


if __name__ == "__main__":
    main()
