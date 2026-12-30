"""Glued elastic bodies whose load share is known: does the count on the grain maps say what it is?

    python3 -B scripts/test_suyoung_3d_elastic_share.py --selftest       # NumPy, seconds
    python3 -B scripts/test_suyoung_3d_elastic_share.py --mutants        # break the count on purpose: every fault must turn a test red
"""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import suyoung_3d_elastic_share as X

SHARP = dict(residual=1e-9)


def oed(e, nu):
    lam, mu = X.lame(e, nu)
    return lam + 2 * mu


def scattered(shape, parts, seed=1):
    return np.random.default_rng(seed).choice(3, shape, p=parts).astype(np.uint8)


class Element(unittest.TestCase):
    H = (0.3, 0.5, 0.7)

    def test_the_energy_of_an_even_strain(self):
        k_lam, k_mu, middle = X.element(self.H)
        at = np.array(X.NODES) * self.H
        for seed in range(4):
            g = np.random.default_rng(seed).normal(size=(3, 3))                       # du_i / dx_j
            u, e = (at @ g.T).reshape(24), 0.5 * (g + g.T)
            v = np.prod(self.H)
            self.assertAlmostEqual(u @ k_lam @ u, v * np.trace(g) ** 2, places=10)
            self.assertAlmostEqual(u @ k_mu @ u, v * 2 * (e * e).sum(), places=10)
            np.testing.assert_allclose(middle.T @ (at @ g.T), g.T, atol=1e-12)

    def test_only_the_six_ways_to_move_a_stiff_brick_cost_nothing(self):
        k_lam, k_mu, _ = X.element(self.H)
        k = 1.3 * k_lam + 0.7 * k_mu
        np.testing.assert_allclose(k, k.T, atol=1e-13)
        w = np.linalg.eigvalsh(k)
        self.assertLess(abs(w[:6]).max(), 1e-12)
        self.assertGreater(w[6], 1e-3)


class Known(unittest.TestCase):
    def test_the_two_numbers_of_an_isotropic_body(self):
        lam, mu = X.lame(22.06, 0.36)
        self.assertAlmostEqual(mu, 22.06 / 2.72, places=12)
        self.assertAlmostEqual(lam, 2 * mu * 0.36 / 0.28, places=12)
        self.assertAlmostEqual(mu * (3 * lam + 2 * mu) / (lam + mu), 22.06, places=10)

    def test_one_material_shares_by_volume(self):
        kind = scattered((6, 5, 8), (0, 0.4, 0.6))
        got, _ = X.elastic(kind, (1.0, 0.8), 1.3, am=X.SE, se=X.SE)
        self.assertAlmostEqual(got["share"], (kind[:, :, 2:6] == 1).mean(), places=12)
        self.assertAlmostEqual(got["am_volume_share"], (kind[:, :, 2:6] == 1).mean(), places=12)
        self.assertAlmostEqual(got["stiffness_gpa"], oed(*X.SE), places=9)
        self.assertAlmostEqual(got["se_load_over_pressure"], 1.0, places=12)

    def test_layers_carry_the_same_stress(self):
        kind = np.ones((4, 4, 12), np.uint8)
        kind[:, :, :5] = 2
        got, _ = X.elastic(kind, (1, 1), 1.0, **SHARP)
        self.assertAlmostEqual(got["share"], 4 / 6, places=9)                             # the band is the voxels 3 to 8, SE ends with voxel 4
        self.assertAlmostEqual(got["stiffness_gpa"], 1 / (5 / 12 / oed(*X.SE) + 7 / 12 / oed(*X.AM)), places=8)

    def test_plates_that_stand_side_by_side(self):
        """Endless plates along y and z, together as wide as before: one strain along z, one stress across them."""
        f, (la, ma), (ls, ms) = 3 / 8, X.lame(*X.AM), X.lame(*X.SE)
        kind = np.full((8, 3, 6), 2, np.uint8)
        kind[1:4] = 1
        x_am = -(1 - f) * (la - ls) / ((1 - f) * (la + 2 * ma) + f * (ls + 2 * ms))        # strain across the AM plate when the strain along z is 1
        s_am, s_se = la * x_am + la + 2 * ma, -ls * x_am * f / (1 - f) + ls + 2 * ms
        got, _ = X.elastic(kind, (1, 1), 1.0, **SHARP)
        self.assertAlmostEqual(got["share"], f * s_am / (f * s_am + (1 - f) * s_se), places=8)
        self.assertAlmostEqual(got["stiffness_gpa"], f * s_am + (1 - f) * s_se, places=6)
        self.assertAlmostEqual(got["se_load_over_pressure"], s_se / got["stiffness_gpa"], places=7)

    def test_a_pillar_with_free_sides_and_a_piece_that_touches_nothing(self):
        kind = np.zeros((9, 9, 8), np.uint8)
        kind[1:4, 1:4] = 1
        kind[6:8, 6:8, 3:5] = 2
        got, u = X.elastic(kind, (1, 1), 1.0, **SHARP)
        self.assertAlmostEqual(got["stiffness_gpa"], X.AM[0] * 9 / 81, places=6)          # it widens freely: Young's modulus, not the one of a body held at its sides
        self.assertAlmostEqual(got["share"], 1.0, places=9)
        self.assertTrue(np.isfinite(u).all())


class Search(unittest.TestCase):
    KIND = scattered((10, 12, 14), (0.2, 0.4, 0.4))
    ONE = X.elastic(KIND, (1.0, 1.2), 1.5, **SHARP)[0]

    def test_the_same_force_goes_through_every_layer(self):
        self.assertLess(self.ONE["layers_apart"], 1e-6)
        self.assertGreater(X.elastic(self.KIND, (1.0, 1.2), 1.5, most=3)[0]["layers_apart"], X.FORCE)
        self.assertFalse(X.elastic(self.KIND, (1.0, 1.2), 1.5, most=3)[0]["held"])

    def test_the_answer_does_not_ask_where_the_search_began(self):
        wide, u = X.elastic(X.halved(self.KIND), (1.0, 1.2), 1.5)
        got, _ = X.elastic(self.KIND, (1.0, 1.2), 1.5, start=u, **SHARP)
        self.assertAlmostEqual(got["share"], self.ONE["share"], places=7)
        self.assertLess(X.elastic(self.KIND, (1.0, 1.2), 1.5, start=u)[0]["steps"], X.elastic(self.KIND, (1.0, 1.2), 1.5)[0]["steps"])

    def test_the_usual_end_of_the_search_is_near_enough(self):
        self.assertLess(abs(X.elastic(self.KIND, (1.0, 1.2), 1.5)[0]["share"] - self.ONE["share"]), 2e-4)

    def test_the_box_has_no_beginning(self):
        for turned in (np.roll(self.KIND, 3, 0), np.roll(self.KIND, 5, 1), self.KIND[:, :, ::-1], self.KIND[::-1]):
            self.assertAlmostEqual(X.elastic(turned, (1.0, 1.2), 1.5, **SHARP)[0]["share"], self.ONE["share"], places=7)
        self.assertAlmostEqual(X.elastic(self.KIND.transpose(1, 0, 2), (1.2, 1.0), 1.5, **SHARP)[0]["share"], self.ONE["share"], places=7)

    def test_how_many_layers_are_taken_at_once_does_not_matter(self):
        body = X.Body(np.where(self.KIND, 1.0, 0.0), np.where(self.KIND, 0.7, 0.0), (0.1, 0.2, 0.3))
        u = np.random.default_rng(3).normal(size=(3, 10, 12, 15))
        f = body.forces(u)
        for n in (1, 5, 100):
            body.layers = n
            np.testing.assert_allclose(body.forces(u), f, atol=1e-12)
        np.testing.assert_allclose(f.sum((1, 2, 3)), 0.0, atol=1e-10)

    def test_stiffer_am_takes_more(self):
        one, two = (X.elastic(self.KIND, (1.0, 1.2), 1.5, am=(e, 0.25))[0]["share"] for e in (22.06, 140.0))
        self.assertGreater(two, one + 0.1)


class Voxels(unittest.TestCase):
    def test_twice_as_wide(self):
        kind = np.zeros((4, 2, 3), np.uint8)
        kind[0:2, :, 0:2] = [[[1, 2], [1, 2]], [[0, 0], [0, 0]]]                          # four of eight, two and two: solid, AM
        kind[2:4, :, 0:2] = [[[1, 2], [2, 0]], [[0, 0], [0, 0]]]                          # three of eight: pore
        kind[0, 0, 2], kind[2, 0, 2], kind[3, 0, 2] = 2, 2, 1                             # the last layer stands for two: two of eight, four of eight
        np.testing.assert_array_equal(X.halved(kind), [[[1, 0]], [[0, 1]]])
        kind[3, 1, 2] = 2
        self.assertEqual(X.halved(kind)[1, 0, 1], 2)

    def test_displacements_on_a_finer_grid(self):
        z = np.linspace(0, 1, 6)
        u = np.zeros((3, 8, 4, 6))
        u[2] = -z
        u[0] = np.cos(2 * np.pi * np.arange(8) / 8)[:, None, None]
        v = X.carried(u, (16, 8, 10))
        self.assertEqual(v.shape, (3, 16, 8, 11))
        np.testing.assert_allclose(v[2], np.broadcast_to(-np.linspace(0, 1, 11), v[2].shape), atol=1e-14)
        np.testing.assert_allclose(v[0, ::2, 0, 0], u[0, :, 0, 0], atol=1e-14)
        self.assertAlmostEqual(v[0, 15, 0, 0], 0.5 * (u[0, 7, 0, 0] + u[0, 0, 0, 0]))     # across the side of the box

    def test_the_uppermost_voxel_is_cut_by_the_lid(self):
        grain, is_am = np.ones((2, 2, 5), np.uint16), [True, False]
        grain[:, :, 1:] = 2
        grain[0, 0, 1] = 0
        self.assertEqual(X.kinds_of(grain, is_am, 1.07, 0.25).shape, (2, 2, 4))
        kind = X.kinds_of(grain, is_am, 1.13, 0.25)
        self.assertEqual(kind.shape, (2, 2, 5))
        self.assertEqual([kind[0, 0, 0], kind[0, 0, 1], kind[0, 0, 2]], [1, 0, 2])
        with self.assertRaises(SystemExit):
            X.kinds_of(grain, is_am, 2.0, 0.25)
        with self.assertRaises(SystemExit):
            X.kinds_of(grain, [True], 1.13, 0.25)

    def test_a_bed_that_carries_nothing(self):
        kind = scattered((4, 4, 8), (0.2, 0.4, 0.4))
        kind[:, :, 4] = 0                                                              # nothing goes through this layer
        got, _ = X.elastic(kind, (1, 1), 1.0, **SHARP)
        self.assertFalse(got["held"])
        self.assertIn("읽지 않는다", X.words("a", dict(wide=got)))

    def test_only_the_middle_half_is_read(self):
        kind = np.full((2, 2, 8), 2, np.uint8)
        kind[:, :, [0, 1, 6, 7]] = 1
        push = np.ones((2, 2, 8))
        self.assertEqual(X.shares(kind, push, 1.0, None)["share"], 0.0)
        kind[0, 0, 2] = 1
        push[0, 0, 2] = 3.0
        got = X.shares(kind, push, 1.0, None)
        self.assertAlmostEqual(got["share"], 3 / 18)
        self.assertAlmostEqual(got["am_volume_share"], 1 / 16)


class Shell(unittest.TestCase):
    """The tar file of stage 4: two maps, one of them with a reading beside it."""

    @staticmethod
    def a_map(run, seed):
        kind = scattered((8, 8, 9), (0.15, 0.45, 0.4), seed)
        return dict(label="DEVELOPMENT_DATA_ONLY", physics_result=False, run=run, cells_per_d_se=8, voxel_um=0.125, height_um=1.1, sides_um=(1.0, 1.0), is_am=[True, False], grain=kind.astype(np.uint16))

    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: subprocess.run(["rm", "-r", str(self.d)]))
        for run, seed in (("s101_c8", 1), ("s202_c12", 2)):
            np.savez_compressed(self.d / f"{run}.npz", **self.a_map(run, seed))
        reading = json.dumps(dict(run="s202_c12", window=dict(share=0.914))).encode()
        with tarfile.open(self.d / "back.tgz", "w:gz") as tf:
            for run in ("s101_c8", "s202_c12"):
                tf.add(self.d / f"{run}.npz", f"out/maps/{run}_a1.npz")
            m = tarfile.TarInfo("out/readings/s202_c12.json")
            m.size = len(reading)
            tf.addfile(m, io.BytesIO(reading))

    def call(self, *a):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = X.main([str(q) for q in a])
        return code, out.getvalue()

    def test_from_the_tar_file(self):
        code, said = self.call("--tar", self.d / "back.tgz", "--save", self.d / "all.json")
        self.assertEqual(code, 0, said)
        rows = said.splitlines()
        self.assertTrue(rows[0].startswith("s101_c8: ") and "침대" not in rows[0], said)
        self.assertTrue(rows[1].startswith("s202_c12: ") and "침대 0.914" in rows[1], said)
        kept = json.loads((self.d / "all.json").read_text(encoding="utf-8"))
        self.assertEqual((kept["s202_c12"]["bed_share"], kept["s202_c12"]["physics_result"], kept["s101_c8"]["cells_per_d_se"]), (0.914, False, 8))
        self.assertEqual(kept["s202_c12"]["fine"]["voxels"], [8, 8, 9])
        self.assertIn(f"탄성 {kept['s202_c12']['fine']['share']:.3f}", rows[1])

    def test_one_run_and_the_quick_look(self):
        code, said = self.call("--tar", self.d / "back.tgz", "s101_c8", "--coarse")
        self.assertEqual((code, len(said.splitlines())), (0, 2), said)
        self.assertNotIn("두 배로", said)
        with self.assertRaises(SystemExit) as e:
            self.call("--tar", self.d / "back.tgz", "s303_c8")
        self.assertIn("NO_MAP: s303_c8", str(e.exception))

    def test_a_map_by_itself_says_the_same(self):
        one = self.call(self.d / "s101_c8.npz")[1].splitlines()[0]
        two = self.call("--tar", self.d / "back.tgz", "s101_c8")[1].splitlines()[0]
        self.assertEqual(one.split(" 걸음")[0], two.split(" 걸음")[0])

    def test_the_words_written_down_before(self):
        self.assertIn("항복하고 미끄러진", X.meaning(0.80))
        self.assertIn("얇은 침대", X.meaning(0.91))
        for q in (0.74, 0.86, 0.90):
            self.assertIn("어느 쪽도 아니다", X.meaning(q))

    def test_a_search_that_did_not_end_is_not_read(self):
        got = dict(share=0.8, am_volume_share=0.6, se_load_over_pressure=0.7, steps=3, wall_s=1.0, layers_apart=0.04, held=False)
        self.assertIn("읽지 않는다", X.words("a", dict(wide=got)))


FAULTS = {"one lame for the other": ("return e * nu / ((1 + nu) * (1 - 2 * nu)), e / (2 * (1 + nu))", "return e / (2 * (1 + nu)), e * nu / ((1 + nu) * (1 - 2 * nu))"),
          "no shear across": ("w * (np.outer(d[:, b], d[:, a]) + (gg if a == b else 0.0))", "w * (gg if a == b else 0.0)"),
          "the far side of the box forgotten": ("        out[:, 0] += out[:, nx]\n", ""),
          "the lid slides off": ("self.free[2, :, :, [0, nz]] = False", "self.free[2, :, :, 0] = False"),
          "grains stick to the lid": ("self.free[2, :, :, [0, nz]] = False", "self.free[:, :, :, [0, nz]] = False"),
          "stress without the volume part": ("(self._flat(self.lam, a, b)[0] * div + ", "("),
          "stress with half the shear": ("2.0 * self._flat(self.mu, a, b)[0] * zz", "self._flat(self.mu, a, b)[0] * zz"),
          "the whole height is read": ("BAND = (0.25, 0.75)", "BAND = (0.0, 1.0)"),
          "AM and SE changed": ("np.choose(kind, [0.0, la, ls])", "np.choose(kind, [0.0, ls, la])"),
          "pores carry": ("np.choose(kind, [0.0, ma, ms])", "np.choose(kind, [ms, ma, ms])"),
          "solid from three of eight": ("solid >= 4", "solid >= 3"),
          "AM only by majority": ("2 * am >= solid", "2 * am > solid"),
          "the last layer lost": ("kind = np.concatenate([kind, kind[:, :, -1:]], 2)", "kind = kind[:, :, :-1]"),
          "a step not taken back": ("p = z + (rz / before) * p", "p = z"),
          "the cut voxel always there": ("math.floor(height / voxel + 0.5)", "math.ceil(height / voxel)"),
          "grain numbers from nought": ("np.concatenate([[False], is_am])[g]", "np.concatenate([is_am, [False]])[g]"),
          "the finer grid not turned": ("(low + 1) % m", "np.minimum(low + 1, m - 1)"),
          "the search never looked at": ('got["layers_apart"] <= FORCE', "True"),
          "the bed of another run": ("out[str(q[\"run\"])] = (q, shares_of.get(str(q[\"run\"])))", "out[str(q[\"run\"])] = (q, next(iter(shares_of.values()), None))"),
          "the line of the thin bed moved": ("share > 0.90", "share > 0.85"),
          "SE load over the load of all": ("over(b_se, n_se * pressure)", "over(b_se, b_am + b_se)")}


def mutants():
    """Every fault in a copy of the count, the tests against that copy; first a copy without a fault: it must pass."""
    source, missed = (HERE / "suyoung_3d_elastic_share.py").read_text(encoding="utf-8"), []
    for name, (was, now) in {"(none)": ("FORCE", "FORCE"), **FAULTS}.items():
        if source.count(was) < 1:
            raise SystemExit(f"the text for the fault '{name}' is not in the count: {was}")
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "suyoung_3d_elastic_share.py").write_text(source.replace(was, now), encoding="utf-8")
            (Path(d) / Path(__file__).name).write_text(Path(__file__).read_text(encoding="utf-8"), encoding="utf-8")
            out = subprocess.run([sys.executable, "-B", str(Path(d) / Path(__file__).name)], capture_output=True, text=True, timeout=600)
        red = out.returncode != 0
        print(f"{'red  ' if red else 'GREEN'} {name}", flush=True)
        missed += [] if red != (name == "(none)") else [name]
    raise SystemExit(f"{len(missed)} faults not noticed: {missed}" if missed else 0)


if __name__ == "__main__":
    if "--mutants" in sys.argv:
        mutants()
    if "--selftest" in sys.argv:
        sys.argv.remove("--selftest")
    unittest.main()
