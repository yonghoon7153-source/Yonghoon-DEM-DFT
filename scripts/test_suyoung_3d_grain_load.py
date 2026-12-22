#!/usr/bin/env python3
"""Tests of scripts/suyoung_3d_grain_load.py (per-grain lid load record).  Synthetic / small CPU beds only.

  LayerA        no Taichi: pins, anchors, named changes, arguments, rounding bounds, checks, files
  LayerB        Taichi CPU: hand-made states with known answers on the record kernels
  LayerC1..C6   Taichi CPU: the real program on small beds, every run in its own process on ONE thread
                C1 bit identity   C2 record and command line   C3 hand-made beds   C4 wrong attributions   C5 full state
                C6 fixed hold, shifted origin, a broken record, a run ended early
  LayerD        compiled code: every task of the program is the same with and without the record, record tasks write no
                program field
  LayerE        a replaced function goes through the same mechanism and the record still holds
  LayerF        the program's other wall modes (float32 floor test, whole-layer lid, wide smooth lid ramp), four CPU threads

  python scripts/test_suyoung_3d_grain_load.py --selftest           everything
  python scripts/test_suyoung_3d_grain_load.py LayerA LayerB        chosen classes

One CPU thread is the setting in which the locked program repeats itself bit for bit; with several threads two runs of the
locked program itself differ (float32 atomic adds in no fixed order).  The first run compiles kernels (about a minute per
kernel variant), later runs take them from Taichi's cache.
"""
import contextlib
import glob
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

try:
    import taichi  # noqa: F401
    HAVE_TI = True
except ImportError:
    HAVE_TI = False

needs_ti = unittest.skipUnless(HAVE_TI, "Taichi not installed")

VOLATILE = ("run_s", "total_s", "steps_per_sec", "gpu_mem_after_alloc", "gpu_mem_end", "save_state_path")
#: small bed: 4 AM grains of 1.2 um, 4 cells per SE diameter, two-stage servo as in the arms, loads AM against the lid
BED = dict(name="gl_test", am_model="full_mpm", lx_um=2.5, ly_um=2.5, lz_um=3.0, d_am_um=1.2, n_am_target=4, seed=101,
           dens_gen="lab20261014", mu_am_se=0.25, platen_mach=0.015, arch="cpu", target_gpa=0.05, cells_per_d_se=4,
           max_load_steps=1500, hold_steps=60, max_unload_steps=100, trace_every_frames=5, floor_bc="k_floor",
           lid_bc="linear", lid_control="two_stage_servo", grid_origin_shift_dx=[0.0, 0.0, 0.0])
HAND = dict(BED, name="gl_hand", target_gpa=5.0, max_load_steps=900, hold_steps=24, max_unload_steps=20)
#: hand-made beds (centres in um above the floor): 2 AM of 1.2 um, 4 SE of 1.0 um, highest point 3.2 um in each (the program
#: bakes the starting height into its kernel through the unloading damping: one height = one compilation for all four)
_LOW = [(0.0, 1.25, 0.55), (1.25, 0.0, 0.55)]
PACKS = {
    # AM 0 is the only grain the lid can reach, AM 1 lies near the floor
    "one_on_top": ([(1.25, 1.25, 2.6), (0.0, 0.0, 0.7)], [(1.25, 1.25, 1.45), (0.0, 0.0, 1.9), *_LOW]),
    # shifted by half the box (5 cells in x and y) this bed falls onto itself: both AM grains must carry the same load
    "two_equal": ([(0.625, 0.625, 2.6), (1.875, 1.875, 2.6)],
                  [(0.625, 0.625, 1.45), (1.875, 1.875, 1.45), (0.625, 1.875, 0.55), (1.875, 0.625, 0.55)]),
    # AM 0 is pushed down onto AM 1.  Centres 2.0 um apart (> 1.7 um, the program's limit for neighbours): one colour, and
    # 3.2 cells between the surfaces: no common node at the start.  1.65 um apart: two colours
    "stack_one_colour": ([(1.25, 1.25, 2.6), (1.25, 1.25, 0.6)], [(0.0, 0.0, 0.55), (0.0, 0.0, 1.75), *_LOW]),
    "stack_two_colours": ([(1.25, 1.25, 2.6), (1.25, 1.25, 0.95)], [(0.0, 0.0, 0.55), (0.0, 0.0, 1.75), *_LOW]),
}
#: fields the locked program makes, in this order: x v C F fid ph grid_v grid_m grid_grad, 9 rigid-AM, 15 sums and counters
N_PROGRAM_FIELDS = 33
CONTACT_DEF = "    def resolve_multifield_node(i: ti.i32, j: ti.i32, k: ti.i32):"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------------------
# One run in its own process (called by this file itself: --drive SPEC.json)
# ---------------------------------------------------------------------------

def reversed_contact_text(gl, text: str) -> str:
    """The program's contact function with the field pairs taken in the opposite order (for LayerE only)."""
    old = gl.function_text(text, CONTACT_DEF)[2]
    new = old.replace("for a in ti.static(range(n_fields)):", "for a in ti.static(range(n_fields - 1, -1, -1)):")
    new = new.replace("for b in ti.static(range(a + 1, n_fields)):", "for b in ti.static(range(n_fields - 1, a, -1)):")
    assert new != old
    return new


def hand_pack(which: str):
    am, se = (np.asarray(q, dtype=np.float64) for q in PACKS[which])

    def generate_composite_3d_packing(**kw):
        h = sha(am.tobytes() + se.tobytes())
        return dict(am_centers_um=am, am_radii_um=np.full(len(am), 0.6), se_centers_um=se, se_radii_um=np.full(len(se), 0.5),
                    n_am=len(am), n_se=len(se), pack_sha256=h, am_wt_actual=0.8, se_vol_frac_target=0.4, se_vol_frac_realized=0.4)
    return generate_composite_3d_packing


def drive(spec_path: str) -> int:
    spec = json.loads(Path(spec_path).read_text())
    out = Path(spec["out"])
    import taichi as ti
    made = []                        # every field made in this process, in order (Vector.field goes through Matrix.field)
    scalar_field, matrix_field = ti.field, ti.Matrix.__dict__["field"].__func__

    def kept(f):
        made.append(f)
        return f
    ti.field = lambda *a, **k: kept(scalar_field(*a, **k))
    ti.Matrix.field = classmethod(lambda cls, *a, **k: kept(matrix_field(cls, *a, **k)))
    cfg = dict(spec["cfg"], save_state_path=str(out / "state.npz"))
    session = None
    if spec["mode"] == "locked":
        import suyoung_3d_am_benchmark as mod
    else:
        import suyoung_3d_grain_load as gl
        text = gl.read_locked_text()
        reps = ()
        if spec.get("replace") == "reversed_contact":
            old = gl.function_text(text, CONTACT_DEF)[2]
            reps = (gl.Replacement("contact", CONTACT_DEF, gl.sha256_text(old), reversed_contact_text(gl, text)),)
        text = gl.program_text(spec["mode"] == "on", replacements=reps)
        if spec["mode"] == "on":
            apply_mutant(gl, spec.get("mutant"))
            session = gl.RecordSession(gl.RecordOptions(**spec.get("options", {})), receipt=out / "receipt.json",
                                       head_base=gl._head_base(text, ["RUN_3WAY"], gl.check_pins(), reps))
        mod = gl.load_program(text, session.attach if session else None)
    if spec.get("pack"):
        mod.generate_composite_3d_packing = hand_pack(spec["pack"])
    res = mod.run_am_3way_benchmark(**cfg)
    (out / "receipt.json").write_text(json.dumps(res, indent=2) + "\n")
    # the fields the program itself made (the record makes its own ones after them)
    if spec["mode"] != "on" and len(made) != N_PROGRAM_FIELDS:
        raise RuntimeError(f"the program made {len(made)} fields")
    end = {f"f{i:02d}": f.to_numpy() for i, f in enumerate(made[:N_PROGRAM_FIELDS])}
    np.savez(out / "fields.npz", **end)
    if session is not None:
        head = session.write(receipt_path=out / "receipt.json", program_rc=0)
        print("DRIVE", head["status"], ",".join(head["checks"]["failed"]))
        if spec.get("continue_from_states"):
            continue_from_state(session, res, cfg, out, made, end, mod.compute_two_stage_servo_velocity)
    return 0


def apply_mutant(gl, mutant):
    """Wrong attributions, put in at the data level (same compiled kernels)."""
    build, read = gl.build_bins, gl.GrainLoadRecorder.read_frame
    if mutant == "drop_grain_0":          # the points of AM grain 0 are left out of the record
        def bins(gid, n, size):
            b = build(gid, n, size)
            if len(b["counts"]) == 4:     # the AM call (4 grains)
                off = b["grain"] == 0
                b["hi"] = np.where(off, b["lo"], b["hi"]).astype(np.int32)
            return b
        gl.build_bins = bins
    elif mutant == "shuffle_all":         # every per-grain number goes to another grain number
        def rows(self, *a):
            r = read(self, *a)
            return {k: (np.roll(v, 1, axis=0) if k in gl._GRAIN_KEYS else v) for k, v in r.items()}
        gl.GrainLoadRecorder.read_frame = rows
    elif mutant == "shuffle_loads":       # only the loads go to another grain number
        def rows2(self, *a):
            r = read(self, *a)
            r["p_top_grain_gpa"] = np.roll(r["p_top_grain_gpa"], 1)
            return r
        gl.GrainLoadRecorder.read_frame = rows2
    elif mutant == "host_error":          # the host part of the record breaks in the hold
        def broken(self, phase, *a):
            if phase == "hold":
                raise ZeroDivisionError
            return read(self, phase, *a)
        gl.GrainLoadRecorder.read_frame = broken
    elif mutant == "stopped_in_unload":   # as if the job were ended during the unloading
        def stopped(self, phase, *a):
            if phase == "unload":
                raise KeyboardInterrupt
            return read(self, phase, *a)
        gl.GrainLoadRecorder.read_frame = stopped
    elif mutant is not None:
        raise ValueError(mutant)


def continue_from_state(session, res, cfg, out, made, end, servo):
    """Put the saved states back and go on with the program's own compiled substep: unloading from the end of the hold, and
    the whole hold (with the lid servo) from the end of loading."""
    from taichi.lang import impl
    from taichi.lang.enums import AutodiffMode
    # Taichi keeps a gradient twin of every kernel: take the plain one
    kernel, = [k for k in impl.get_runtime().kernels if k.func.__name__ == "substep_kernel" and k.autodiff_mode == AutodiffMode.NONE]
    fields, m, dx = dict(zip(("x", "v", "C", "F"), made)), session.recorder.meta, 1.0 / session.recorder.meta["nx"]

    def start(when):
        st = np.load(out / f"receipt.grain_load.state_{when}.npz")
        for k, f in fields.items():
            f.from_numpy(st[k])
        return st, float(st["z_lid_box"]), float(st["dt"]), float(st["v_wall"])

    def same(want):
        return {k: bool(np.array_equal(f.to_numpy(), want[k])) for k, f in fields.items()}

    st, z, dt, v_wall = start("hold_end")
    for _ in range(int(res["steps_unload"])):
        z_next = min(m["z_lid_init_box"] + 5.0 * dx, z + v_wall * dt)
        kernel(z_next, (z_next - z) / dt, 1)
        z = z_next
    print("CONTINUE unload", json.dumps(same({k: end[f"f{i:02d}"] for i, k in enumerate(fields)})))

    st, z, dt, v_wall = start("load_end")
    p_top, left, v_slow = float(st["p_top_last_frame_gpa"]), int(res["steps_hold"]), 0.25 * v_wall
    p_se, p_am = made[22], made[23]                       # frame_ptop_se_sum, frame_ptop_am_sum
    while left > 0:
        n = min(20, left)
        p_se[None], p_am[None] = 0.0, 0.0
        v = servo(p_top, cfg["target_gpa"], v_slow, 0.5)
        for _ in range(n):
            z_next = max(m["z_floor_box"] + 3.0 * dx, min(m["z_lid_init_box"], z + v * dt))
            kernel(z_next, (z_next - z) / dt, 2)
            z = z_next
        p_top = float(p_se[None]) / float(n) + float(p_am[None]) / float(n)
        left -= n
    want = np.load(out / "receipt.grain_load.state_hold_end.npz")
    print("CONTINUE hold", json.dumps(dict(same(want), z_lid=z == float(want["z_lid_box"]), p_top=p_top == float(want["p_top_last_frame_gpa"]))))


_TMP = None


def workdir() -> Path:
    global _TMP
    if _TMP is None:
        _TMP = Path(tempfile.mkdtemp(prefix="gl_tests_"))
    return _TMP


def env1(threads: int = 1, **more):
    return dict(os.environ, TI_CPU_MAX_NUM_THREADS=str(threads), TI_SKIP_VERSION_CHECK="ON", **more)


_RUNS: dict = {}


def runs(**specs) -> dict:
    """Run specs (two processes at a time), each once per test session; returns {tag: folder}."""
    todo = [t for t in specs if t not in _RUNS]
    for i in range(0, len(todo), 2):
        procs = []
        for tag in todo[i:i + 2]:
            d = workdir() / tag
            d.mkdir()
            (d / "spec.json").write_text(json.dumps(dict(specs[tag], out=str(d))))
            log = open(d / "log.txt", "wb")
            procs.append((tag, d, log, subprocess.Popen([sys.executable, str(HERE / Path(__file__).name), "--drive", str(d / "spec.json")],
                                                        stdout=log, stderr=subprocess.STDOUT, env=env1(specs[tag].get("threads", 1)))))
        for tag, d, log, p in procs:
            rc = p.wait()
            log.close()
            if rc != 0:
                raise RuntimeError(f"{tag} rc={rc}: " + (d / "log.txt").read_text()[-1500:])
            _RUNS[tag] = d
    return {t: _RUNS[t] for t in specs}


def stable_receipt(d: Path) -> str:
    r = json.loads((d / "receipt.json").read_text())
    for k in VOLATILE:
        r.pop(k, None)
    return json.dumps(r, sort_keys=True)


def head_and_arrays(d: Path):
    import suyoung_3d_grain_load as gl
    return gl.read_record(d / "receipt.grain_load.json")


# ---------------------------------------------------------------------------
# Layer A - no Taichi
# ---------------------------------------------------------------------------

class LayerA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import suyoung_3d_grain_load as gl
        cls.gl = gl
        cls.text = gl.read_locked_text()

    def code(self, fn, *a, **k):
        with self.assertRaises(self.gl.GrainLoadError) as c:
            fn(*a, **k)
        return c.exception.args[0]

    def test_a01_locked_program_is_the_pinned_one(self):
        import suyoung_3d_wave1h as w1h
        got = sha((HERE / "suyoung_3d_am_benchmark.py").read_bytes())
        self.assertEqual(got, "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de")
        self.assertEqual(got, self.gl.LOCKED_PROGRAM_SHA256)
        self.assertEqual(got, w1h.WAVE1H_PRODUCER_SHA256["suyoung_3d_am_benchmark.py"])
        self.assertIn("suyoung_3d_wave1g.py", self.gl.check_pins())

    def test_a02_one_changed_byte_stops(self):
        raw = bytearray((HERE / "suyoung_3d_am_benchmark.py").read_bytes())
        raw[len(raw) // 2] ^= 1
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.py"
            p.write_bytes(bytes(raw))
            self.assertEqual(self.code(self.gl.program_text, True, p), "LOCKED_PROGRAM_SHA256_MISMATCH")
            self.assertEqual(self.code(self.gl.program_text, False, p), "LOCKED_PROGRAM_SHA256_MISMATCH")

    def test_a03_every_anchor_once_and_the_insertions_are_the_whole_difference(self):
        gl, new = self.gl, self.gl.program_text(True)
        old_lines, new_lines = self.text.split("\n"), new.split("\n")
        self.assertEqual(len(gl.INSERTIONS), 9)
        for ins in gl.INSERTIONS:
            self.assertEqual(old_lines.count(ins.anchor), 1, ins.name)
            self.assertEqual(old_lines.count(ins.line), 0, ins.name)
            self.assertEqual(new_lines.count(ins.line), 1, ins.name)
            at = new_lines.index(ins.line)
            self.assertEqual(new_lines[at - 1 if ins.where == "after" else at + 1], ins.anchor, ins.name)
        self.assertEqual(len(new_lines), len(old_lines) + 9)
        added = {ins.line for ins in gl.INSERTIONS}
        self.assertEqual([ln for ln in new_lines if ln not in added], old_lines)
        self.assertEqual(gl.REPLACEMENTS, ())

    def test_a04_missing_or_doubled_anchor_stops(self):
        for ins in self.gl.INSERTIONS:
            lines = self.text.split("\n")
            at = lines.index(ins.anchor)
            gone, twice = lines[:at] + lines[at + 1:], lines[:at] + [ins.anchor] + lines[at:]
            for bad in (gone, twice):
                self.assertEqual(self.code(self.gl.apply_changes, "\n".join(bad)), f"ANCHOR_COUNT_NOT_ONE:{ins.name}")

    def test_a05_record_off_is_the_locked_text(self):
        self.assertEqual(sha(self.gl.program_text(False).encode()), self.gl.LOCKED_PROGRAM_SHA256)

    def test_a06_named_replacement_of_one_function(self):
        gl = self.gl
        a, b, old = gl.function_text(self.text, CONTACT_DEF)
        self.assertEqual(self.text.split("\n")[a - 1], "    @ti.func")
        self.assertEqual(old.split("\n")[-1].strip(), "grid_v[b, i, j, k] = vb + j_vec / mb")
        self.assertEqual(self.text.split("\n")[b:b + 2], ["", "    @ti.func"])
        same = gl.Replacement("contact", CONTACT_DEF, gl.sha256_text(old), old)
        self.assertEqual(gl.apply_changes(self.text, gl.INSERTIONS, (same,)), gl.program_text(True))
        new = reversed_contact_text(gl, self.text)
        rep = same._replace(new_text=new)
        out = gl.program_text(True, replacements=(rep,))
        self.assertEqual(out.count(new), 1)
        self.assertEqual(gl.remove_insertions(out).replace(new, old), self.text)   # both kinds of change, nothing else
        for bad, want in ((same._replace(old_sha256="0" * 64), "REPLACED_FUNCTION_TEXT_DIFFERS:contact"),
                          (same._replace(anchor=CONTACT_DEF + " "), "ANCHOR_COUNT_NOT_ONE:contact"),
                          (same._replace(anchor="    init_F()"), "ANCHOR_IS_NO_FUNCTION:contact"),
                          (same._replace(new_text=old.replace("resolve_multifield_node", "other")), "REPLACEMENT_IS_NOT_THE_SAME_FUNCTION:contact"),
                          (same._replace(new_text=old + "\n"), "REPLACEMENT_IS_NOT_THE_SAME_FUNCTION:contact"),
                          (same._replace(new_text=old[4:]), "REPLACEMENT_IS_NOT_THE_SAME_FUNCTION:contact"),
                          (same._replace(new_text=old + "\n    x = 1"), "REPLACEMENT_IS_NOT_THE_SAME_FUNCTION:contact")):
            self.assertEqual(self.code(gl.apply_changes, self.text, gl.INSERTIONS, (bad,)), want)
        twice = self.text + "\n" + CONTACT_DEF + "\n        pass"
        self.assertEqual(self.code(gl.apply_changes, twice, (), (same,)), "ANCHOR_COUNT_NOT_ONE:contact")

    def test_a07_arm_arguments_are_the_frozen_ones(self):
        import suyoung_3d_am_benchmark as bm
        import suyoung_3d_wave1g as w1g
        import suyoung_3d_wave1h as w1h
        gl, seen = self.gl, {}
        keep = bm.run_am_3way_benchmark
        try:
            for arm in gl.ARMS:
                args = gl.arm_args(arm, Path("out"))
                want = (w1h.build_arm_cli_args_w1h if arm in w1h.WAVE1H_NEW_ARMS else w1g.build_arm_cli_args)(arm, out_dir=Path("out"))
                self.assertEqual(args, want)

                def stub(**kw):
                    seen.update(kw)
                    raise KeyboardInterrupt
                bm.run_am_3way_benchmark = stub
                with self.assertRaises(KeyboardInterrupt):
                    bm.main(args)
                self.assertEqual((seen["name"], seen["cells_per_d_se"], seen["seed"]), (arm, int(arm.split("_")[4][:2]), int(arm[-3:])))
                self.assertEqual((seen["am_model"], seen["floor_bc"], seen["lid_bc"], seen["lid_control"], seen["platen_mach"]),
                                 ("full_mpm", "k_floor", "linear", "two_stage_servo", 0.0025))
        finally:
            bm.run_am_3way_benchmark = keep
        self.assertEqual(self.code(gl.arm_args, "w1g_m3_mu25_v0025_10c_s202", Path("out")), "ARM_NOT_REGISTERED")
        for bad in ("/tmp/x", "~/x", "../x"):
            self.assertEqual(self.code(gl.arm_args, gl.ARMS[0], Path(bad)), "OUT_DIR_NOT_RELATIVE")

    def test_a07b_run_arm_hands_over_exactly_that_list(self):
        gl, seen = self.gl, []
        keep = gl.run_program
        try:
            gl.run_program = lambda argv, **k: seen.append((argv, k)) or 0
            self.assertEqual(gl.main(["RUN_ARM", "--arm", gl.ARMS[3], "--out-dir", "o", "--load-frames", "80", "--full-state", "both"]), 0)
            self.assertEqual(gl.main(["RUN_ARM", "--arm", gl.ARMS[0], "--out-dir", "o"]), 0)
        finally:
            gl.run_program = keep
        self.assertEqual(seen[0], (gl.arm_args(gl.ARMS[3], Path("o")), dict(record=True, options=gl.RecordOptions(80, 15, "both"))))
        self.assertEqual(seen[1], (gl.arm_args(gl.ARMS[0], Path("o")), dict(record=True, options=gl.RecordOptions())))

    def test_a08_public_arguments_hold_no_folder(self):
        gl = self.gl
        a = gl.parse_program_args(gl.arm_args(gl.ARMS[0], Path("some/deep/folder")))
        b = gl.parse_program_args(gl.arm_args(gl.ARMS[0], Path("out")))
        self.assertEqual(a["public"], b["public"])
        self.assertNotIn("deep", json.dumps(a["public"]))
        self.assertEqual(gl.args_sha256(a["public"]), gl.args_sha256(b["public"]))
        self.assertNotEqual(gl.args_sha256(a["public"]), gl.args_sha256(a["public"][:-1] + ["cpu"]))
        base = ["RUN_3WAY", "--name", "x", "--am-model", "full_mpm"]
        for argv, want in ((["U10_UNIT"], "PROGRAM_COMMAND_NOT_RUN_3WAY"), (base, "PROGRAM_OUT_MISSING"),
                           (base + ["--ou", "x.json"], "PROGRAM_OPTION_UNKNOWN"), (base + ["--name", "y"], "PROGRAM_OPTION_TWICE"),
                           (base + ["--out"], "PROGRAM_OPTION_WITHOUT_VALUE"), (base + ["--out", "--save-state"], "PROGRAM_OPTION_WITHOUT_VALUE")):
            self.assertEqual(self.code(gl.parse_program_args, argv), want)

    def test_a09_refusals_before_any_work(self):
        gl = self.gl
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "r.json"
            argv = ["RUN_3WAY", "--name", "x", "--am-model", "full_mpm", "--out", str(out), "--save-state", str(Path(d) / "r.npz")]
            for name in ("r.json", "r.npz", "r.grain_load.json", "r.grain_load.npz", "r.grain_load.partial.npz", "r.grain_load.state_hold_end.npz"):
                (Path(d) / name).write_text("old result")
                self.assertEqual(self.code(gl.run_program, argv), "OUTPUT_EXISTS")
                self.assertEqual((Path(d) / name).read_text(), "old result")
                (Path(d) / name).unlink()
            self.assertEqual(self.code(gl.run_program, [a.replace("full_mpm", "hard_rigid") for a in argv]), "RECORD_NEEDS_FULL_MPM")
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(gl.main(["RUN", "--", "RUN_3WAY", "--bad", "1"]), 2)
            self.assertIn("PROGRAM_OPTION_UNKNOWN", err.getvalue())
        for bad in (dict(load_frames=-1), dict(census_every=1.5), dict(bin_points=0), dict(full_state="x"), dict(load_frames=True)):
            self.assertTrue(self.code(gl.RecordOptions(**bad).validate).startswith("RECORD_OPTION_INVALID"))

    def test_a10_bins_cover_every_point_once_and_stay_in_one_grain(self):
        gl = self.gl
        gid = np.repeat(np.arange(5), [7, 1, 20, 3, 9])
        for size in (1, 4, 1000):
            b = gl.build_bins(gid, 5, size)
            seen = np.concatenate([np.arange(a, z) for a, z in zip(b["lo"], b["hi"])])
            self.assertTrue(np.array_equal(seen, np.arange(40)))
            self.assertTrue(all(np.all(gid[a:z] == g) for a, z, g in zip(b["lo"], b["hi"], b["grain"])))
            self.assertLessEqual(int(np.max(b["hi"] - b["lo"])), size)
        self.assertEqual(self.code(gl.build_bins, np.array([0, 1, 0]), 2, 4), "POINTS_NOT_GRAIN_AFTER_GRAIN")
        self.assertEqual(self.code(gl.build_bins, np.array([0, 0, 2]), 3, 4), "GRAIN_WITHOUT_POINTS")

    def test_a11_program_bound_holds_for_float32_sums_in_any_order(self):
        """The derived bound against real float32 sums: 300 random frames, random order, tree and chain summation."""
        gl, rng = self.gl, np.random.default_rng(3)
        worst = 0.0
        for case in range(300):
            n, n_sub = int(rng.integers(1, 3000)), int(rng.integers(1, 21))
            frame, exact = np.float32(0.0), 0.0
            for _ in range(n_sub):
                t = (rng.random(n) ** 6 * 10.0 ** rng.uniform(-9, 0)).astype(np.float32)
                exact += float(np.sum(t.astype(np.float64)))
                rng.shuffle(t)
                if case % 2:
                    s = np.float32(0.0)
                    for part in np.array_split(t, 7):              # thread-local sums, then their sum
                        s = np.float32(s + np.add.accumulate(part, dtype=np.float32)[-1] if len(part) else s)
                else:
                    s = np.add.accumulate(t, dtype=np.float32)[-1]
                frame = np.float32(frame + np.float32(s * np.float32(3.7)))
            exact *= float(np.float32(3.7))
            b = gl.program_sum_bound(n, n_sub, max(float(frame), exact), 0.0, 0.0, nz=24, lid_slope=0.0)[0]
            self.assertLessEqual(abs(float(frame) - exact), b)
            worst = max(worst, abs(float(frame) - exact) / b)
        self.assertGreater(worst, 1.0e-3)      # not so wide that it says nothing
        self.assertLess(gl.program_sum_bound(20000, 20, 1.0, 2.0, 1.6, nz=269, lid_slope=1.0)[0], 2.0e-3)
        self.assertEqual(gl.program_sum_bound(10 ** 8, 20, 1.0, 0.0, 0.0, nz=9, lid_slope=0.0)[0], math.inf)
        self.assertEqual(gl.program_sum_bound(0, 20, 0.0, 0.0, 0.0, nz=9, lid_slope=0.0)[0], 0.0)

    def test_a12_lid_weight_rounding_term_covers_other_evaluation_orders(self):
        rng = np.random.default_rng(5)
        f = np.float32
        for nz, nx in ((24, 10), (269, 280)):
            z = rng.uniform(0.3, 0.95, 4000) * nz / nx
            k = np.round(z * nx + rng.uniform(-0.5, 0.5, 4000))
            z32, inv = z.astype(f), f(nx)
            exact = k + 0.5 - z32.astype(np.float64) * nx
            two = f(f(k) + f(0.5)) - z32 * inv                       # as written
            swapped = f(f(k) - z32 * inv) + f(0.5)                    # reassociated
            other = f(k) + f(f(0.5) - z32 * inv)                      # reassociated the other way
            half = 2.0 * (nz + 1) * self.gl.U32
            for c in (two, swapped, other):
                self.assertLessEqual(float(np.max(np.abs(c.astype(np.float64) - exact))), half)

    def synthetic(self, n_rows=6, n_am=3):
        """A consistent little record made by hand (no Taichi)."""
        gl, rng = self.gl, np.random.default_rng(1)
        rec = gl.RecordSession().recorder
        self.assertIsNone(rec)
        meta = dict(n_am=n_am, nx=10, ny=10, nz=24, dx_um=0.25, lx_um=2.5, ly_um=2.5, lid_half_cells=0.5, lid_slope=1.0, n_bins=3,
                    options=dict(bin_points=1024))
        rows = []
        for i in range(n_rows):
            g, b = rng.random(n_am) * 0.01, rng.random(n_am) * 0.01
            rows.append(dict(
                phase=0 if i < 2 else 1 if i < 4 else 2, frame=(7 + i) if i < 2 else i - 1 if i < 4 else 15 * (i - 3), step=20 * (i + 1),
                n_sub=20, z_lid_box=0.9, z_lid_um=2.0, p_top_se_gpa=0.01, p_top_am_gpa=float(g.sum()), p_bot_se_gpa=0.0,
                p_bot_am_gpa=float(b.sum()), p_top_grain_gpa=g, p_bot_grain_gpa=b, n_pts_lid=np.array([3] * n_am), n_pts_floor=np.array([3] * n_am), lid_weight_pts=g * 0 + 1,
                gap_lid_um=g * 0 + 0.1, gap_floor_um=g * 0 + 0.1, centre_um=rng.random((n_am, 3)), node_top_gpa=float(g.sum()),
                node_bot_gpa=float(b.sum()), shared_top_gpa=0.0, shared_bot_gpa=0.0, mass_top_gpa=float(g.sum()), mass_bot_gpa=float(b.sum()),
                spread_top_gpa=0.1, spread_bot_gpa=0.1, unweighted_top_gpa=0.02, n_nodes_top=50, n_nodes_bot=50, n_shared_top=0,
                n_shared_bot=0, pts_node_max=40))
        nodes = np.array([[90, 10, 2, 1, 3], [20, 5, 1, 0, 1], [15, 4, 1, 0, 0]])
        census = [dict(phase=1, frame=1, step=60, nodes=nodes, open_am=0, pairs=[(0, 2, 7)]),
                  dict(phase=1, frame=2, step=80, nodes=nodes, open_am=0, pairs=[(0, 2, 9), (1, 2, 1)])]
        fake = type("R", (), dict(n_am=n_am, grain_field=np.zeros(n_am, int), bins=dict(counts=np.full(n_am, 9)),
                                  grain_radius_um=np.full(n_am, 0.6), meta=meta))
        return rows, census, fake, meta

    def test_a13_checks_accept_the_right_and_catch_the_wrong(self):
        gl = self.gl
        rows, census, fake, meta = self.synthetic()
        good = gl.rows_to_arrays(rows, census, fake)
        ck = gl.evaluate_checks(good, meta)
        self.assertTrue(ck["ok"], ck["failed"])

        def failed(change):
            a = {k: v.copy() for k, v in good.items()}
            change(a)
            return gl.evaluate_checks(a, meta)["failed"]

        def drop(a):
            a["p_top_grain_gpa"][3, 1] = 0.0
        self.assertEqual(failed(drop), ["program_top", "split_top"])

        def far(a):
            a["gap_lid_um"][3, 1] = 0.8            # a loaded grain 3.2 cells below the lid
        self.assertEqual(failed(far), ["reach_top"])

        def not_there(a):
            a["n_pts_lid"][3, 1] = 0               # carries load, has no point at the lid
        self.assertEqual(failed(not_there), ["contact_top"])

        def nan(a):
            a["p_bot_grain_gpa"][0, 0] = np.nan
        self.assertIn("finite", failed(nan))

        def lost_points(a):
            a["mass_bot_gpa"][2] *= 0.99
        self.assertEqual(failed(lost_points), ["mass_bot"])

        def lost_frame(a):
            a["frame"][3] = 3
        self.assertEqual(failed(lost_frame), ["frames"])

        def odd_census(a):
            a["census_nodes"][0, 0, 1] = 95
        self.assertEqual(failed(odd_census), ["census"])
        self.assertEqual(gl.census_summary(good)["am_pairs_of_one_colour_at_common_nodes"],
                         [{"grains": [0, 2], "colour": 0, "first_census_step": 60, "most_nodes": 9},
                          {"grains": [1, 2], "colour": 0, "first_census_step": 80, "most_nodes": 1}])

    def test_a14_files_read_back_and_a_changed_file_stops(self):
        gl = self.gl
        rows, census, fake, meta = self.synthetic()
        arr = gl.rows_to_arrays(rows, census, fake)
        with tempfile.TemporaryDirectory() as d:
            p = gl.record_paths(Path(d) / "arm.json")
            self.assertEqual((p["npz"].name, p["head"].name), ("arm.grain_load.npz", "arm.grain_load.json"))
            gl.write_record(p["npz"], p["head"], arr, {"schema": gl.SCHEMA, "sha256": {}, "meta": meta})
            head, back = gl.read_record(p["head"])
            self.assertEqual(sorted(back), sorted(gl.COLUMNS))
            for k in arr:
                self.assertTrue(np.array_equal(arr[k], back[k]) and arr[k].dtype == back[k].dtype, k)
            raw = bytearray(p["npz"].read_bytes())
            raw[len(raw) // 2] ^= 1
            p["npz"].write_bytes(bytes(raw))
            self.assertEqual(self.code(gl.read_record, p["head"]), "RECORD_NPZ_SHA256_MISMATCH")
            self.assertEqual([q.name for q in Path(d).glob(".tmp*")], [])


# ---------------------------------------------------------------------------
# Layer B - hand-made states on the record kernels
# ---------------------------------------------------------------------------

@needs_ti
class LayerB(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import suyoung_3d_grain_load as gl
        cls.gl = gl

    def run_state(self, st, **opt):
        import taichi as ti
        ti.init(arch=ti.cpu, default_fp=ti.f32, cpu_max_num_threads=1, log_level=ti.ERROR)
        return self.gl.run_unit_state(ti, st, options=self.gl.RecordOptions(bin_points=opt.pop("bin_points", 5)))

    #: one SE point out of the way (every state needs one of each kind)
    SE = [(0, (6.0, 6.0, 4.0))]

    def test_b01_one_point_by_hand(self):
        """Point on node (3, 3, 8): z weights 1/8, 3/4, 1/8 on layers 7, 8, 9.  Lid at 8.25 cells: lid weight 0, 1/4, 1.
        All nodes rise at 0.02, the lid sinks at 0.01.  Load per wall step = m * 0.03 * (3/4 * 1/4 + 1/8 * 1), two steps."""
        st = self.gl.unit_state([(0, (3.0, 3.0, 8.0))], self.SE, z_lid_cells=8.25, v_plate=-0.01, vz=0.02)
        row, _ = self.run_state(st)
        want = 2.0 * 3.0 * 0.03 * (0.75 * 0.25 + 0.125 * 1.0)
        self.assertAlmostEqual(row["p_top_grain_gpa"][0] / want, 1.0, places=6)
        self.assertEqual(row["p_bot_grain_gpa"][0], 0.0)
        self.assertEqual((int(row["n_pts_lid"][0]), row["n_nodes_top"]), (1, 2 * 18))     # 9 nodes in each of layers 8 and 9
        self.assertAlmostEqual(row["lid_weight_pts"][0], 0.75 * 0.25 + 0.125, places=6)
        self.assertAlmostEqual(row["gap_lid_um"][0], 0.25, places=6)                      # lengths in cells here
        self.assertTrue(np.allclose(row["centre_um"][0], (3.0, 3.0, 6.0), atol=1e-6))     # z above the floor plane (2)

    def test_b02_floor_by_hand(self):
        """Point on node layer 3, floor plane 2: only layer 2 (z weight 1/8) is pinned; nodes sink at 0.02."""
        st = self.gl.unit_state([(0, (3.0, 3.0, 3.0))], self.SE, z_lid_cells=9.0, vz=-0.02)
        row, _ = self.run_state(st)
        self.assertAlmostEqual(row["p_bot_grain_gpa"][0] / (2.0 * 3.0 * 0.125 * 0.02), 1.0, places=6)
        self.assertEqual(row["p_top_grain_gpa"][0], 0.0)
        self.assertAlmostEqual(row["gap_floor_um"][0], 1.0, places=6)

    def test_b03_one_under_the_lid_two_equal_one_out_of_reach(self):
        gl = self.gl
        one = gl.unit_state([(0, (2.0, 2.0, 8.0)), (1, (5.0, 5.0, 5.5))], self.SE, vz=0.02)
        row, _ = self.run_state(one)
        self.assertGreater(row["p_top_grain_gpa"][0], 0.0)
        self.assertEqual(row["p_top_grain_gpa"][1], 0.0)                                   # exactly zero, not small
        self.assertEqual(row["p_top_grain_gpa"][0], row["p_top_grain_gpa"].sum())
        self.assertEqual((int(row["n_pts_lid"][1]), row["shared_top_gpa"], row["n_shared_top"]), (0, 0.0, 0))
        two = gl.unit_state([(0, (1.0, 1.0, 8.0)), (0, (5.0, 5.0, 8.0))], self.SE, vz=0.02)   # one colour, no common node
        row, _ = self.run_state(two)
        self.assertAlmostEqual(row["p_top_grain_gpa"][0] / row["p_top_grain_gpa"].sum(), 0.5, places=6)
        self.assertEqual((row["shared_top_gpa"], row["n_shared_top"]), (0.0, 0))

    def test_b04_common_node_is_split_by_mass(self):
        """Three points of grain 0 and one point of grain 1 on the same spot, one colour: 3 to 1.  Two colours: each its own."""
        gl, spot = self.gl, (3.0, 3.0, 8.0)
        row, cen = self.run_state(gl.unit_state([(0, [spot] * 3), (0, spot)], self.SE, vz=0.02))
        self.assertAlmostEqual(row["p_top_grain_gpa"][0] / row["p_top_grain_gpa"][1], 3.0, places=9)
        self.assertAlmostEqual(row["shared_top_gpa"] / row["node_top_gpa"], 1.0, places=12)
        self.assertEqual(row["n_shared_top"], 18)                                          # the 9 + 9 loaded nodes
        self.assertEqual(cen["pairs"], [(0, 1, 27)])
        row, cen = self.run_state(gl.unit_state([(0, [spot] * 3), (1, spot)], self.SE, vz=0.02))
        self.assertAlmostEqual(row["p_top_grain_gpa"][0] / row["p_top_grain_gpa"][1], 3.0, places=6)
        self.assertEqual((row["shared_top_gpa"], row["n_shared_top"], cen["pairs"]), (0.0, 0, []))

    def test_b05_split_follows_the_node_not_the_grain_total(self):
        """Grains one cell apart in x, only the plane i = 3 moves up: there grain 0 has 3/4, grain 1 has 1/8 of a point: 6 to 1."""
        gl = self.gl
        vz = np.full((8, 8, 8, 12), -0.5)
        vz[:, 3] = 0.02
        row, _ = self.run_state(gl.unit_state([(0, (3.0, 3.0, 8.0)), (0, (4.0, 3.0, 8.0))], self.SE, vz=vz, z_lid_cells=8.25))
        self.assertAlmostEqual(row["p_top_grain_gpa"][0] / row["p_top_grain_gpa"][1], 6.0, places=9)

    def test_b06_node_census_by_hand(self):
        """A point on a node fills 27 nodes.  Same colour two cells apart: one plane of 9 nodes in common."""
        gl = self.gl
        A, B = (3.0, 3.0, 5.0), (5.0, 3.0, 5.0)
        far = [(3, (6.0, 6.0, 9.0))]                                                      # SE point, 27 nodes of its own
        bed, lid2, lidw = 0, 1, 2
        _, c = self.run_state(gl.unit_state([(0, A), (0, B)], far))
        self.assertEqual(c["nodes"][bed].tolist(), [27 + 27 - 9 + 27, 0, 0, 9, 0])          # pushed together, one colour: counted
        self.assertEqual(c["pairs"], [(0, 1, 9)])
        _, c = self.run_state(gl.unit_state([(0, A), (1, B)], far))
        self.assertEqual(c["nodes"][bed].tolist(), [72, 9, 0, 0, 0])                        # two colours: two bodies, no same-colour node
        self.assertEqual(c["pairs"], [])
        _, c = self.run_state(gl.unit_state([(0, A), (1, A)], [(0, A), (3, (6.0, 6.0, 9.0))]))
        self.assertEqual(c["nodes"][bed].tolist(), [54, 0, 27, 0, 0])                       # three bodies at one node
        _, c = self.run_state(gl.unit_state([(0, A)], [(2, B), (2, (5.0, 4.0, 5.0)), (3, (6.0, 6.0, 9.0))]))
        self.assertEqual(c["nodes"][bed].tolist()[4], 18)                                   # SE pair of one colour, one cell apart in y
        self.assertEqual(c["nodes"][bed].tolist()[3], 0)
        # lid at 8.25 cells: the far point (layers 8, 9, 10) has 9 nodes in the two layers under the lid (7, 8) and 27 with lid weight
        self.assertEqual((int(c["nodes"][lid2][0]), int(c["nodes"][lidw][0])), (9, 27))

    def test_b07_census_uses_the_contact_mass_cut(self):
        """Grain 0 at x = 4.5 + e reaches the common plane i = 6 with weight 0.5 e^2; its masses there are 3 * 0.5 e^2 * (wy wz),
        wy wz = 1/64 (4 corners), 3/32 (4 edges), 9/16 (centre).  Cut 1e-4: e = 0.02 leaves the centre only, e = 0.2 all nine."""
        gl = self.gl
        for e, n in ((0.02, 1), (0.2, 9)):
            masses = [3.0 * 0.5 * e * e * a * b for a in (0.125, 0.75, 0.125) for b in (0.125, 0.75, 0.125)]
            self.assertEqual(sum(m > 1.0e-4 for m in masses), n)
            _, c = self.run_state(gl.unit_state([(0, (4.5 + e, 3.0, 5.0)), (0, (7.0, 3.0, 5.0))], self.SE))
            self.assertEqual((c["pairs"], int(c["nodes"][0][3])), ([(0, 1, n)], n))

    def test_b08_random_states_all_wall_modes(self):
        """Every wall mode of the program, wrap around the box, common nodes, two and three bodies: against plain NumPy."""
        res = self.gl.unit_check("cpu")
        self.assertEqual(res["status"], "GRAIN_LOAD_UNIT_OK", json.dumps(res))
        self.assertEqual(sorted(res["cases"]), ["legacy", "linear", "ramp3", "smooth2"])

    def test_b09_work_split_does_not_change_the_answer(self):
        st = self.gl.unit_cases()[0][1]
        (a, ca), (b, cb) = self.run_state(st, bin_points=1), self.run_state(st, bin_points=1000)
        self.assertTrue(np.allclose(a["p_top_grain_gpa"], b["p_top_grain_gpa"], rtol=1e-14, atol=0.0))
        self.assertTrue(np.array_equal(ca["nodes"], cb["nodes"]))

    def test_b10_code_mutants_fail(self):
        """The hand-made answers and UNIT are sharp: each wrong rule below is caught."""
        src = (HERE / "suyoung_3d_grain_load.py").read_text()
        mutants = {
            "lid weight forgotten": ("q = ti.cast(m, f64) * ti.cast(c, f64) * dv", "q = ti.cast(m, f64) * dv"),
            "lid speed forgotten": ("dv = ti.cast(vz - v_plate_z, f64)", "dv = ti.cast(vz, f64)"),
            "one wall step only": ("            add_node_loads(z_lid, v_plate_z)\n            if ti.static(which == 1):",
                                   "            if ti.static(which == 1):\n                add_node_loads(z_lid, v_plate_z)"),
            "equal split at common nodes": ("node_w[f, i, j, r] += wt\n", "node_w[f, i, j, r] += 1.0\n"),
            "box edge not wrapped": ("i = (bx + di + nx) % nx\n                                        wxz",
                                     "i = ti.max(0, ti.min(nx - 1, bx + di))\n                                        wxz"),
            "loads to the next grain": ("return np.bincount(grain, weights", "return np.bincount((grain + 1) % n_am, weights"),
            "three bodies counted as two": ("                        if n >= 3:\n                            count[s, 2] += 1",
                                            "                        if n >= 4:\n                            count[s, 2] += 1"),
            "same colour without mass cut": ("return n >= 2", "return n >= 1"),
        }
        code = "import sys; sys.path[:0] = sys.argv[1:3]; import gl_mutant as m; print('RES', m.unit_check('cpu')['status'])"
        with tempfile.TemporaryDirectory() as d:
            jobs = []
            for i, (name, (old, new)) in enumerate(mutants.items()):
                self.assertEqual(src.count(old), 1, name)
                folder = Path(d) / str(i)
                folder.mkdir()
                (folder / "gl_mutant.py").write_text(src.replace(old, new).replace(
                    "_THIS_DIR = Path(__file__).resolve().parent", f"_THIS_DIR = Path({str(HERE)!r})", 1))
                jobs.append((name, [sys.executable, "-c", code, str(folder), str(HERE)]))
            for i in range(0, len(jobs), 2):
                procs = [(n, subprocess.Popen(c, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env1())) for n, c in jobs[i:i + 2]]
                for name, p in procs:
                    o, e = p.communicate()
                    self.assertIn("RES GRAIN_LOAD_UNIT_FAILED", o, f"{name}: {o[-300:]} {e[-600:]}")


# ---------------------------------------------------------------------------
# Layer C - the real program on small beds
# ---------------------------------------------------------------------------

@needs_ti
class LayerC1(unittest.TestCase):
    """Bit identity: locked program, locked program again, record off, record on."""

    @classmethod
    def setUpClass(cls):
        cls.d = runs(locked=dict(mode="locked", cfg=BED), on=dict(mode="on", cfg=BED),
                     locked_again=dict(mode="locked", cfg=BED), off=dict(mode="off", cfg=BED))

    def same(self, a, b):
        self.assertEqual(stable_receipt(self.d[a]), stable_receipt(self.d[b]))
        self.assertEqual(sha((self.d[a] / "state.npz").read_bytes()), sha((self.d[b] / "state.npz").read_bytes()))
        with np.load(self.d[a] / "fields.npz") as x, np.load(self.d[b] / "fields.npz") as y:
            self.assertEqual(len(x.files), N_PROGRAM_FIELDS)
            for k in x.files:
                self.assertEqual((x[k].dtype, x[k].shape, x[k].tobytes()), (y[k].dtype, y[k].shape, y[k].tobytes()), k)

    def test_c11_locked_program_repeats_itself_on_one_thread(self):
        self.same("locked", "locked_again")

    def test_c12_record_off(self):
        self.same("locked", "off")

    def test_c13_record_on(self):
        self.same("locked", "on")

    def test_c14_the_run_is_a_fair_one(self):
        r = json.loads((self.d["locked"] / "receipt.json").read_text())
        self.assertTrue(r["reached_target"] and r["lid_stage2_latched"])
        self.assertGreater(r["f_am_top_hold_end"], 0.1)           # AM really carries lid load
        self.assertGreater(min(r["steps_load"], r["steps_hold"], r["steps_unload"]), 40)


@needs_ti
class LayerC2(unittest.TestCase):
    """The record of the same run, the files and the command line."""

    @classmethod
    def setUpClass(cls):
        import suyoung_3d_grain_load as gl
        cls.gl, cls.d = gl, runs(locked=dict(mode="locked", cfg=BED), on=dict(mode="on", cfg=BED))["on"]
        cls.head, cls.a = gl.read_record(cls.d / "receipt.grain_load.json")
        cls.receipt = json.loads((cls.d / "receipt.json").read_text())

    def test_c21_sum_rule_on_every_frame(self):
        a, ck = self.a, self.head["checks"]
        self.assertEqual((self.head["status"], ck["failed"]), ("GRAIN_LOAD_OK", []))
        self.assertGreater(len(a["step"]), 40)
        for s in ("top", "bot"):
            d = np.abs(a[f"p_{s}_grain_gpa"].sum(axis=1) - a[f"p_{s}_am_gpa"])
            self.assertTrue(np.all(d <= a[f"bound_program_{s}_gpa"]))
            loaded = a[f"p_{s}_am_gpa"] > 1.0e-3
            self.assertGreater(int(loaded.sum()), 20)
            self.assertLess(float(np.max(a[f"bound_program_{s}_gpa"][loaded] / a[f"p_{s}_am_gpa"][loaded])), 1.0e-3)
            self.assertLess(ck[f"split_{s}"]["worst_diff_over_load"], 1.0e-12)
        self.assertGreater(int(np.sum(a["p_top_grain_gpa"].max(axis=0) > 0.0)), 0)
        print("C2 worst |grains - program| / load: lid %.2e floor %.2e; / bound: lid %.3f floor %.3f" % tuple(
            ck[f"program_{s}"][k] for k in ("worst_diff_over_load", "worst_diff_over_bound") for s in ("top", "bot")))

    def test_c22_frames_kept(self):
        a, r = self.a, self.receipt
        load, hold, unload = (a["frame"][a["phase"] == p] for p in range(3))
        self.assertEqual(load.tolist(), list(range(r["steps_load"] // 20 + 1 - len(load), r["steps_load"] // 20 + 1)))
        self.assertEqual(len(load), min(60, r["steps_load"] // 20))
        self.assertEqual(hold.tolist(), list(range(1, math.ceil(r["steps_hold"] / 20) + 1)))
        self.assertEqual(int(a["n_sub"][a["phase"] == 1].sum()), r["steps_hold"])
        self.assertEqual(a["step"][a["phase"] == 2].tolist(), [t["step"] for t in r["trace"] if t["phase"].startswith("unload")])
        self.assertEqual(self.head["checks"]["trace"]["rows_failed"], 0)
        self.assertGreater(self.head["checks"]["trace"]["rows_compared"], 5)

    def test_c23_census_equals_a_recount_of_the_final_state(self):
        """Last census row = end of the run: recount in NumPy from the program's own final node masses and points."""
        a, m = self.a, self.head["meta"]
        with np.load(self.d / "fields.npz") as f:
            x, fid, grid_m = f["f00"], f["f04"], f["f07"]
        self.assertEqual(grid_m.shape, (m["n_fields"], m["nx"], m["ny"], m["nz"]))
        pv_am = self.head["meta"]["contact_mass_cut_over_am_point"]
        with np.load(self.d / "state.npz") as s:
            m_se, m_am = float(s["pvol_se_box"][0]), float(s["pvol_am_box"][0]) * float(s["rho_am_rel"][0])
            owner = np.concatenate([s["am_gids"], s["se_gids"]])
        cut = np.float32(m_se * 1.0e-4)
        self.assertAlmostEqual(pv_am, m_se * 1.0e-4 / m_am, places=12)
        n = np.sum(grid_m > cut, axis=0)
        row = a["census_nodes"][-1]
        self.assertEqual(int(a["census_step"][-1]), sum(self.receipt[k] for k in ("steps_load", "steps_hold", "steps_unload")))
        self.assertEqual(row[0, :3].tolist(), [int(np.sum(n >= 1)), int(np.sum(n == 2)), int(np.sum(n >= 3))])
        k = int(math.floor(float(a["z_lid_box"][-1]) * m["nx"]))
        two = n[:, :, k - 1:k + 1]
        self.assertEqual(row[1, :3].tolist(), [int(np.sum(two >= 1)), int(np.sum(two == 2)), int(np.sum(two >= 3))])
        self.assertGreater(int(row[0, 2]), 0)
        # same colour: grain by grain masses from the points
        by: dict = {}
        c = x.astype(np.float64) * m["nx"]
        b = np.floor(c - 0.5).astype(int)
        g = c - b
        w = np.stack([0.5 * (1.5 - g) ** 2, 0.75 - (g - 1.0) ** 2, 0.5 * (g - 0.5) ** 2], axis=-1)
        for q in np.ndindex(3, 3, 3):
            wt = w[:, 0, q[0]] * w[:, 1, q[1]] * w[:, 2, q[2]] * np.where(fid < m["k_am"], m_am, m_se)
            node = np.stack([(b[:, 0] + q[0]) % m["nx"], (b[:, 1] + q[1]) % m["ny"], np.clip(b[:, 2] + q[2], 0, m["nz"] - 1)], axis=1)
            for p in range(len(x)):
                key = (int(fid[p]), *map(int, node[p]), int(owner[p]))
                by[key] = by.get(key, 0.0) + float(wt[p])
        grains: dict = {}
        for (f_, i, j, k_, o), mass in by.items():
            if mass > cut:
                grains.setdefault((f_, i, j, k_), []).append(o)
        am = {n_[1:] for n_, o in grains.items() if len(o) > 1 and n_[0] < m["k_am"]}
        se = {n_[1:] for n_, o in grains.items() if len(o) > 1 and n_[0] >= m["k_am"]}
        self.assertEqual(row[0, 3:].tolist(), [len(am), len(se)])
        last = a["census_pair_row"] == len(a["census_step"]) - 1
        self.assertEqual(int(a["census_pair_nodes"][last].sum()), len([1 for n_, o in grains.items() if len(o) > 1 and n_[0] < m["k_am"]]))

    def test_c24_command_line_end_to_end(self):
        d = workdir() / "cli"
        d.mkdir(exist_ok=True)
        args = ["RUN_3WAY", "--name", "cli", "--am-model", "full_mpm", "--lx", "2.5", "--ly", "2.5", "--lz", "3.0", "--d-am", "1.2",
                "--n-am", "4", "--seed", "101", "--dens-gen", "lab20261014", "--mu-am-se", "0.25", "--platen-mach", "0.015", "--arch",
                "cpu", "--target-gpa", "0.05", "--cells", "4", "--max-load-steps", "1500", "--hold-steps", "60", "--max-unload-steps",
                "100", "--floor-bc", "k_floor", "--lid-bc", "linear", "--lid-control", "two_stage_servo", "--out", "o/cli.json",
                "--save-state", "o/cli.npz"]
        tool = [sys.executable, str(HERE / "suyoung_3d_grain_load.py")]
        for q in ("o", "off"):
            shutil.rmtree(d / q, ignore_errors=True)
        p = subprocess.run(tool + ["RUN", "--load-frames", "7", "--census-every", "10", "--"] + args, cwd=d, env=env1(), capture_output=True, text=True)
        last = json.loads(p.stdout.strip().split("\n")[-1])
        rec = json.loads((d / "o/cli.json").read_text())
        self.assertEqual((last["grain_load"], last["failed_checks"], last["rows"]["load"]), ("GRAIN_LOAD_OK", [], 7))
        self.assertEqual(p.returncode, 0 if rec["verdict"]["u4_real_load_verified"] else 1)       # the program's own exit code
        self.assertEqual(sorted(q.name for q in (d / "o").iterdir()), ["cli.grain_load.json", "cli.grain_load.npz", "cli.json", "cli.npz"])
        head = json.loads((d / "o/cli.grain_load.json").read_text())
        self.assertEqual(head["sha256"]["receipt"], sha((d / "o/cli.json").read_bytes()))
        self.assertEqual(head["sha256"]["state_npz"], sha((d / "o/cli.npz").read_bytes()))
        self.assertEqual(head["sha256"]["grain_load_tool"], sha((HERE / "suyoung_3d_grain_load.py").read_bytes()))
        self.assertEqual(head["sha256"]["locked_program"], self.gl.LOCKED_PROGRAM_SHA256)
        self.assertEqual(head["sha256"]["arguments"], self.gl.args_sha256(head["arguments"]))
        self.assertEqual((head["record_only"], head["source_changes"]["replacements"]), (True, []))
        v = subprocess.run(tool + ["VERIFY", "--head", "o/cli.grain_load.json", "--receipt", "o/cli.json"], cwd=d, env=env1(), capture_output=True, text=True)
        self.assertEqual((v.returncode, json.loads(v.stdout)["status"]), (0, "GRAIN_LOAD_VERIFY_OK"))
        again = subprocess.run(tool + ["RUN", "--"] + args, cwd=d, env=env1(), capture_output=True, text=True)
        self.assertEqual((again.returncode, "OUTPUT_EXISTS" in again.stderr), (2, True))
        off = subprocess.run(tool + ["RUN", "--record", "off", "--"] + [q.replace("o/cli", "off/cli") for q in args], cwd=d, env=env1(), capture_output=True, text=True)
        self.assertEqual(json.loads(off.stdout.strip().split("\n")[-1])["grain_load"], "GRAIN_LOAD_RECORD_OFF")
        self.assertEqual(sorted(q.name for q in (d / "off").iterdir()), ["cli.json", "cli.npz"])
        self.assertEqual((d / "off/cli.npz").read_bytes(), (d / "o/cli.npz").read_bytes())
        (d / "o/cli.json").write_text(json.dumps(dict(rec, f_am_top_hold_end=0.9)))
        v = subprocess.run(tool + ["VERIFY", "--head", "o/cli.grain_load.json", "--receipt", "o/cli.json"], cwd=d, env=env1(), capture_output=True, text=True)
        self.assertEqual(v.returncode, 3)
        self.assertIn("RECEIPT_SHA256_MISMATCH", v.stdout)

    def test_c25_no_path_host_or_account_in_the_record(self):
        import getpass
        import socket
        text = (self.d / "receipt.grain_load.json").read_text()
        blob = b"".join(np.load(self.d / "receipt.grain_load.npz")[k].tobytes() for k in self.a)
        words = {str(HERE), str(workdir()), str(Path.home()), socket.gethostname()}
        try:
            words.add(getpass.getuser())
        except Exception:  # noqa: BLE001
            pass
        for word in words - {"root", ""}:
            self.assertNotIn(word, text)
            self.assertNotIn(word.encode(), blob)
        self.assertEqual(re.findall(r"(?:^|[\"\s=:(])(?:/|~/|[A-Za-z]:\\)[A-Za-z]", text), [])
        self.assertNotIn("@", text)


@needs_ti
class LayerC3(unittest.TestCase):
    """Hand-made beds in the real program: the answer is known."""

    @classmethod
    def setUpClass(cls):
        cls.d = runs(**{k: dict(mode="on", cfg=HAND, pack=k, options=dict(census_every=1)) for k in PACKS})

    def test_c31_the_only_grain_at_the_lid_carries_all(self):
        head, a = head_and_arrays(self.d["one_on_top"])
        self.assertEqual(head["status"], "GRAIN_LOAD_OK")
        top = a["p_top_grain_gpa"]
        loaded = a["p_top_am_gpa"] > 0.0
        self.assertGreater(int(loaded.sum()), 10)
        self.assertGreater(float(top[:, 0].max()), 0.05)
        self.assertTrue(np.all(top[:, 1] == 0.0))                                   # out of reach: exactly zero, always
        self.assertTrue(np.all(a["n_pts_lid"][:, 1] == 0))
        self.assertTrue(np.array_equal(top[:, 0], top.sum(axis=1)))
        self.assertTrue(np.all(np.abs(top[loaded, 0] / a["p_top_am_gpa"][loaded] - 1.0) < 1.0e-6))
        self.assertGreater(float(a["gap_lid_um"][:, 1].min()), 0.75)

    def test_c32_two_equal_grains_carry_half_each(self):
        head, a = head_and_arrays(self.d["two_equal"])
        self.assertEqual((head["status"], a["grain_field"].tolist()), ("GRAIN_LOAD_OK", [0, 0]))     # one colour, still told apart
        loaded = a["p_top_am_gpa"] > 1.0e-4
        self.assertGreater(int(loaded.sum()), 20)
        share = a["p_top_grain_gpa"][loaded, 0] / a["p_top_grain_gpa"][loaded].sum(axis=1)
        self.assertLess(float(np.max(np.abs(share - 0.5))), 1.0e-3)
        # at 4 cells per um the lid zone is as deep as the grain radius: a trace of the load sits on nodes both grains touch
        self.assertLess(float(np.max(a["shared_top_gpa"][loaded] / a["p_top_am_gpa"][loaded])), 1.0e-4)

    def test_c33_same_colour_grains_pushed_together_are_counted(self):
        head, a = head_and_arrays(self.d["stack_one_colour"])
        self.assertEqual((head["status"], a["grain_field"].tolist()), ("GRAIN_LOAD_OK", [0, 0]))
        same = a["census_nodes"][:, 0, 3]
        self.assertEqual(int(same[0]), 0)                                           # apart at the start
        self.assertGreater(int(same[a["census_phase"] == 1].min()), 9)              # together in the hold
        self.assertTrue(np.all(a["census_pair_grains"] == [0, 1]))
        self.assertEqual(int(a["census_pair_nodes"][-1]), int(same[a["census_pair_row"][-1]]))
        self.assertEqual(head["census_at_hold_end"]["am_pairs_of_one_colour_at_common_nodes"][0]["grains"], [0, 1])
        self.assertEqual(float(a["p_top_grain_gpa"][:, 1].max()), 0.0)              # the lid still touches grain 0 only

    def test_c34_grains_of_two_colours_are_not(self):
        head, a = head_and_arrays(self.d["stack_two_colours"])
        self.assertEqual((head["status"], a["grain_field"].tolist()), ("GRAIN_LOAD_OK", [0, 1]))
        self.assertEqual((int(a["census_nodes"][:, 0, 3].max()), len(a["census_pair_row"])), (0, 0))
        two = a["census_nodes"][:, 0, 1] + a["census_nodes"][:, 0, 2]
        self.assertGreater(int(two[a["census_phase"] == 1].min()), int(two[0]))     # they meet as two bodies


@needs_ti
class LayerC4(unittest.TestCase):
    """Wrong attributions in the real program end with a failed check, the physics still runs to the end."""

    @classmethod
    def setUpClass(cls):
        cls.d = runs(locked=dict(mode="locked", cfg=BED), m_drop=dict(mode="on", cfg=BED, mutant="drop_grain_0"),
                     m_all=dict(mode="on", cfg=BED, mutant="shuffle_all"), m_loads=dict(mode="on", cfg=BED, mutant="shuffle_loads"),
                     m_hand=dict(mode="on", cfg=HAND, pack="one_on_top", mutant="shuffle_loads", options=dict(census_every=1)))

    def failed(self, tag):
        head = json.loads((self.d[tag] / "receipt.grain_load.json").read_text())
        self.assertEqual(head["status"], "GRAIN_LOAD_CHECK_FAILED")
        return head["checks"]["failed"]

    def test_c41_one_grain_dropped(self):
        self.assertIn("split_top", self.failed("m_drop"))
        self.assertIn("program_top", self.failed("m_drop"))

    def test_c42_grain_numbers_shuffled(self):
        self.assertEqual(self.failed("m_all"), ["centres"])          # the sums cannot see it, the receipt's centres do

    def test_c43_loads_shuffled(self):
        self.assertEqual(self.failed("m_loads"), ["contact_top"])                       # the wrong grain is near the lid, but not at it
        self.assertEqual(self.failed("m_hand"), ["contact_top", "reach_top"])
        _, a = head_and_arrays(self.d["m_hand"])
        self.assertGreater(float(a["p_top_grain_gpa"][:, 1].max()), 0.0)                # the hand-made answer (zero) is missed

    def test_c44_physics_untouched_by_a_failing_record(self):
        for tag in ("m_drop", "m_all", "m_loads"):
            self.assertEqual(stable_receipt(self.d[tag]), stable_receipt(self.d["locked"]))


@needs_ti
class LayerC5(unittest.TestCase):
    """Full states: from them the program's own substep repeats the hold and the unloading bit for bit."""

    @classmethod
    def setUpClass(cls):
        cls.d = runs(state=dict(mode="on", cfg=BED, options=dict(full_state="both"), continue_from_states=True))["state"]

    def test_c51_saved_with_hash_and_complete(self):
        head, a = head_and_arrays(self.d)
        self.assertEqual(sorted(head["full_states"]), ["hold_end", "load_end"])
        r = json.loads((self.d / "receipt.json").read_text())
        for when, step in (("load_end", r["steps_load"]), ("hold_end", r["steps_load"] + r["steps_hold"])):
            st = head["full_states"][when]
            p = self.d / st["file"]
            self.assertEqual((sha(p.read_bytes()), p.stat().st_size, st["step"]), (st["sha256"], st["bytes"], step))
            with np.load(p) as z:
                self.assertEqual(sorted(z.files), sorted(["x", "v", "C", "F", "fid", "ph", "grain_id", "step", "z_lid_box",
                                                          "p_top_last_frame_gpa", "dt", "v_wall"]))
                self.assertEqual((z["C"].shape, z["F"].dtype), ((len(z["x"]), 3, 3), np.float32))
                i = int(np.flatnonzero(a["step"] == step)[-1])
                self.assertEqual(float(z["p_top_last_frame_gpa"]), float(a["p_top_se_gpa"][i] + a["p_top_am_gpa"][i]))
                self.assertEqual(float(z["z_lid_box"]), float(a["z_lid_box"][i]))
        with np.load(self.d / head["full_states"]["hold_end"]["file"]) as z, np.load(self.d / "state.npz") as s:
            n_am = len(s["am_pts_load"])
            self.assertTrue(np.array_equal(z["x"][:n_am], s["am_pts_load"]) and np.array_equal(z["x"][n_am:], s["se_pts_load"]))
            self.assertTrue(np.array_equal(z["grain_id"], np.concatenate([s["am_gids"], s["se_gids"]])))

    def test_c52_unloading_repeated_from_the_file_is_bit_identical(self):
        self.assertEqual(self.went_on("unload"), {"x": True, "v": True, "C": True, "F": True})

    def test_c53_hold_repeated_from_the_file_is_bit_identical(self):
        """The hold alone, lid servo included, from the state at the end of loading: same state, lid height and pressure."""
        self.assertEqual(self.went_on("hold"), {"x": True, "v": True, "C": True, "F": True, "z_lid": True, "p_top": True})

    def went_on(self, what):
        line, = [q for q in (self.d / "log.txt").read_text().split("\n") if q.startswith(f"CONTINUE {what} ")]
        return json.loads(line.split(" ", 2)[2])


@needs_ti
class LayerC6(unittest.TestCase):
    """Other paths of the program and of the record."""

    def test_c61_fixed_hold_and_shifted_origin(self):
        """The other hold mode of the program, and a grid origin off the bed's: same grains, same numbers as the receipt."""
        d = runs(fixed=dict(mode="on", cfg=dict(BED, lid_control="constant_v_fixed_hold")),
                 shifted=dict(mode="on", cfg=dict(BED, grid_origin_shift_dx=[0.5, -0.25, 0.0])))
        for tag in ("fixed", "shifted"):
            head, a = head_and_arrays(d[tag])
            self.assertEqual((tag, head["status"], head["checks"]["failed"]), (tag, "GRAIN_LOAD_OK", []))
            self.assertEqual(head["checks"]["centres"]["states_compared"], 2)
            self.assertGreater(head["rows"]["hold"], 1)

    def test_c62_a_broken_record_does_not_stop_the_physics(self):
        d = runs(locked=dict(mode="locked", cfg=BED), m_host=dict(mode="on", cfg=BED, mutant="host_error"))
        head = json.loads((d["m_host"] / "receipt.grain_load.json").read_text())
        self.assertEqual((head["status"], head["record_error"]), ("GRAIN_LOAD_RECORD_ERROR", "frame_end:ZeroDivisionError"))
        self.assertGreater(head["rows"]["load"], 20)                    # what was there before is kept
        self.assertEqual(stable_receipt(d["m_host"]), stable_receipt(d["locked"]))

    def test_c63_a_run_ended_in_the_unloading_leaves_the_hold(self):
        d = workdir() / "stopped"
        d.mkdir(exist_ok=True)
        code = ("import sys, json; sys.path.insert(0, sys.argv[1]); import suyoung_3d_grain_load as gl, test_suyoung_3d_grain_load as t; "
                "t.apply_mutant(gl, 'stopped_in_unload'); gl.main(json.loads(sys.argv[2]))")
        args = ["RUN", "--", "RUN_3WAY", "--name", "s", "--am-model", "full_mpm", "--lx", "2.5", "--ly", "2.5", "--lz", "3.0", "--d-am", "1.2",
                "--n-am", "4", "--dens-gen", "lab20261014", "--mu-am-se", "0.25", "--platen-mach", "0.015", "--arch", "cpu", "--target-gpa",
                "0.05", "--cells", "4", "--hold-steps", "60", "--max-load-steps", "200", "--floor-bc", "k_floor", "--lid-bc", "linear",
                "--lid-control", "two_stage_servo", "--out", "s.json"]
        p = subprocess.run([sys.executable, "-c", code, str(HERE), json.dumps(args)], cwd=d, env=env1(), capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(sorted(q.name for q in d.iterdir()), ["s.grain_load.json", "s.grain_load.npz", "s.grain_load.partial.json",
                                                               "s.grain_load.partial.npz"])
        import suyoung_3d_grain_load as gl
        for name, status in (("s.grain_load.json", "GRAIN_LOAD_PROGRAM_EXCEPTION"), ("s.grain_load.partial.json", "GRAIN_LOAD_PARTIAL_HOLD_DONE")):
            head, a = gl.read_record(d / name)
            self.assertEqual((head["status"], head["rows"], head["checks"]["ok"]), (status, {"load": 10, "hold": 3, "unload": 0}, True))


# ---------------------------------------------------------------------------
# Layer D - compiled code
# ---------------------------------------------------------------------------

def ir_tasks(folder: Path) -> list[tuple[str, str]]:
    """(name, text) of every compiled task Taichi dumped, kernel and task numbers taken out of the text."""
    out = []
    for f in sorted(glob.glob(str(folder / "taichi_kernel_generic_llvm_ir_*.ll"))):
        s = Path(f).read_text()
        m = re.search(r"@([a-z_A-Z0-9]+?)_c\d+_\d+_kernel_(\d+)_([a-z_]+)\(", s)
        if m:
            out.append((f"{m.group(1)}#{int(m.group(2)):02d}", re.sub(r"_c\d+_\d+_kernel_\d+", "_K", s)))
    return out


def writes_into_program_fields(s: str) -> int:
    """Stores / atomics whose target pointer comes from field tree 0 (all fields the program makes)."""
    taint, n = set(), 0
    for line in s.splitlines():
        t = line.strip()
        m = re.match(r"(%[\w.]+) = (.*)", t)
        if m:
            name, rhs = m.groups()
            r = re.search(r"@LLVMRuntime_get_roots\(.*?, i32 (\d+)\)", rhs)
            used = [u for u in re.findall(r"%[\w.]+", rhs) if u in taint]
            if r:
                taint |= {name} if r.group(1) == "0" else set()
            elif rhs.startswith(("atomicrmw", "cmpxchg")):
                n += bool(used)
            elif used and rhs.startswith("call") and re.search(r"@\w*(atomic|store|set_)\w*\(", rhs):
                n += 1
            elif used and not rhs.startswith("load"):
                taint.add(name)
        elif t.startswith("store"):
            n += re.findall(r"%[\w.]+", t.split(", align")[0])[-1] in taint
    return n


@needs_ti
class LayerD(unittest.TestCase):
    """Two fresh compilations (about a minute each)."""

    @classmethod
    def setUpClass(cls):
        cfg = dict(BED, max_load_steps=1, hold_steps=1, max_unload_steps=1)
        procs = []
        for tag, mode in (("ir_locked", "locked"), ("ir_on", "on")):
            d = workdir() / tag
            d.mkdir()
            (d / "spec.json").write_text(json.dumps(dict(mode=mode, cfg=cfg, out=str(d))))
            procs.append((d, subprocess.Popen([sys.executable, str(HERE / Path(__file__).name), "--drive", str(d / "spec.json")], cwd=d,
                                              env=env1(TI_OFFLINE_CACHE="0", TI_PRINT_KERNEL_LLVM_IR="1"), stdout=subprocess.DEVNULL,
                                              stderr=subprocess.DEVNULL)))
        cls.rc = [p.wait() for _, p in procs]
        cls.locked, cls.on = (ir_tasks(d) for d, _ in procs)

    def test_d1_every_task_of_the_program_is_the_same_code(self):
        self.assertEqual(self.rc, [0, 0])
        want = [s for n, s in sorted(self.locked) if n.startswith("substep_kernel#")]
        have = [s for n, s in sorted(self.on) if n.startswith("substep_kernel#")]
        self.assertEqual(len(want), 9)
        self.assertGreater(len(have), len(want))
        left = iter(have)
        self.assertTrue(all(any(s == h for h in left) for s in want))      # same code, same order, record tasks in between
        self.assertFalse(any("get_temporary_pointer(" in ln and "call" in ln for s in have for ln in s.splitlines()))

    def test_d2_record_tasks_never_write_a_program_field(self):
        want = {s for n, s in self.locked if n.startswith("substep_kernel#")}
        mine = [(n, s) for n, s in self.on if (n.startswith("substep_kernel#") and s not in want) or n.startswith(("record_", "census_"))]
        self.assertGreater(len(mine), 20)
        self.assertEqual({n: writes_into_program_fields(s) for n, s in mine if writes_into_program_fields(s)}, {})
        self.assertTrue(all(writes_into_program_fields(s) > 0 for s in want))      # the search does find writes


@needs_ti
class LayerE(unittest.TestCase):
    """A replaced contact function (field pairs in the opposite order) with the record on."""

    @classmethod
    def setUpClass(cls):
        cls.d = runs(locked=dict(mode="locked", cfg=BED), replaced=dict(mode="on", cfg=BED, replace="reversed_contact"))

    def test_e1_record_holds_and_the_head_says_the_physics_changed(self):
        head, a = head_and_arrays(self.d["replaced"])
        self.assertEqual((head["status"], head["record_only"]), ("GRAIN_LOAD_OK", False))
        self.assertEqual([r["name"] for r in head["source_changes"]["replacements"]], ["contact"])
        self.assertNotEqual(sha((self.d["replaced"] / "state.npz").read_bytes()), sha((self.d["locked"] / "state.npz").read_bytes()))


@needs_ti
class LayerF(unittest.TestCase):
    """The rules copied from the program hold in its other wall modes, and with float32 sums in changing order (4 threads)."""

    @classmethod
    def setUpClass(cls):
        cls.d = runs(old_walls=dict(mode="on", cfg=dict(BED, floor_bc="legacy", lid_bc="legacy", lid_control="constant_v_fixed_hold")),
                     smooth_ramp=dict(mode="on", cfg=dict(BED, lid_ramp_cells=2.0, lid_ramp_shape="smoothstep")),
                     threads4=dict(mode="on", cfg=BED, threads=4, options=dict(bin_points=100)))

    def test_f1_sum_rule_in_every_wall_mode(self):
        for tag in ("old_walls", "smooth_ramp", "threads4"):
            head, a = head_and_arrays(self.d[tag])
            self.assertEqual((tag, head["status"], head["checks"]["failed"]), (tag, "GRAIN_LOAD_OK", []))
            self.assertGreater(float(a["p_top_am_gpa"].max()), 1.0e-3)
            print(tag, {k: float("%.1e" % head["checks"][k]["worst_diff_over_load"]) for k in ("program_top", "program_bot", "split_top")})


def main() -> int:
    argv = sys.argv[1:]
    if argv[:1] == ["--drive"]:
        return drive(argv[1])
    argv = [a for a in argv if a != "--selftest"]
    try:
        return 0 if unittest.main(argv=[sys.argv[0], "-v", *argv], exit=False).result.wasSuccessful() else 1
    finally:
        if _TMP is not None:
            shutil.rmtree(_TMP, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
