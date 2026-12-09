#!/usr/bin/env python3
"""REQ03B rerun — runner fix tests (W_ad request 3 track B · fix plan docs/reviews/req03b_xchk_fix_plan_20261208.md).

    python3 scripts/test_req03b_rerun_runner.py            # all tests
    python3 scripts/test_req03b_rerun_runner.py --selftest # same (inventory entry point)

No LAMMPS, no server, no measured values.  A small fake LAMMPS (written into a temp folder) reads the deck the
runner writes and produces a synthetic trace.txt / bond dumps / pos dumps from a scenario JSON.  The scenarios are
made up so that the registered rules and the executed (d94c55861) rules give different answers:

  A  legacy regression — default mode (no rerun keys) must stay byte-identical to the d94c55861 runner
     (deck · pellet.data · JSON without elapsed_s), and the legacy lateral fields keep their old (defective) meaning.
  B  registered definitions (fix plan §2 · agy REQ03B-XCHK-P1-01 · P2-01..03 · P3-01..02) — read from
     <out>/registered/<run_id>.json; if the runner writes no registered record the tests fall back to the legacy
     fields and fail with the legacy verdict in the message (that is the defect, not a missing import).
  C  helpers for the rerun (geometry ZIP · dt pin · determinism pair · legacy CSV comparison · preflight).

Synthetic lattice bed: 4 x 4 x 4 spheres (R 0.5 um, spacing 0.9 um, x/y periodic) -> Lz_bed 3.7 um,
H_eff 2.7, H_free 1.7, H_c2c 2.7.  Tick = 20 steps = 2.6667e-5 strain (0.10 over 75,000 steps) like the real runs.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import importlib.util
import io
import json
import math
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
ROOT = _THIS_DIR.parent
sys.path.insert(0, str(_THIS_DIR))

import req03_trackb_pellet_runner as R  # noqa: E402

BANG = chr(33)
OLD_COMMIT = "d94c55861"
TICK_EPS = 0.10 / 3750.0
E_MPA = 12600.0
DT_US = 1.0e-5

# ---------------------------------------------------------------------------
# fake LAMMPS
# ---------------------------------------------------------------------------
FAKE_LMP_SRC = r'''
import json, os, re, sys
from pathlib import Path

def f15(v):
    return "%.15g" % v

def args(argv):
    log, deck, helpflag = None, None, False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "-log" and i + 1 < len(argv):
            log = argv[i + 1]; i += 2; continue
        if a == "-in" and i + 1 < len(argv):
            deck = argv[i + 1]; i += 2; continue
        if a == "-h":
            helpflag = True
        i += 1
    return log, deck, helpflag

def read_data(path):
    atoms, bonds, box, sec = {}, [], {}, None
    for ln in Path(path).read_text().splitlines():
        s = ln.strip()
        if not s:
            continue
        for ax in ("x", "y", "z"):
            if s.endswith(ax + "lo " + ax + "hi"):
                p = s.split(); box[ax] = (float(p[0]), float(p[1]))
        if s.startswith("Atoms"):
            sec = "a"; continue
        if s.startswith("Bonds"):
            sec = "b"; continue
        p = s.split()
        if sec == "a" and len(p) >= 8:
            atoms[int(p[0])] = (float(p[5]), float(p[6]), float(p[7]))
        elif sec == "b" and len(p) >= 4:
            bonds.append((int(p[2]), int(p[3])))
    return atoms, bonds, box

def dt_precheck(text, scen, cwd):
    name = re.search(r"file (echeck_(\d+)\.txt)", text)
    div = name.group(2)
    fl = float(scen.get("fluct", {}).get(div, {"100": 2e-3, "200": 5e-4, "400": 1e-4}.get(div, 1e-4)))
    out = ["step ke_plus_er pe etot"]
    for k in range(0, 10001, 100):
        et = 1.0 + (fl if k == 5000 else 0.0)
        out.append(" ".join((str(k), f15(0.5), f15(0.5), f15(et))))
    Path(cwd, name.group(1)).write_text("\n".join(out) + "\n")
    return 0

def pellet(text, scen, cwd):
    dt = float(re.search(r"^timestep (\S+)", text, re.M).group(1))
    vzs = re.findall(r"^velocity gtop set NULL NULL (\S+)", text, re.M)
    vz = float(vzs[0])
    unload = len(vzs) > 1
    run = re.search(r"^run (\d+) post no every (\d+)", text, re.M)
    n, M = int(run.group(1)), int(run.group(2))
    D = int(re.search(r"^dump dpos all custom (\d+) pos\.dump", text, re.M).group(1))
    B = int(re.search(r"^dump dbon all local (\d+) bond\.dump", text, re.M).group(1))
    m = re.search(r"^dump dbon100 all local (\d+) bond100\.dump(.*)$", text, re.M)
    B2 = int(m.group(1)) if m else 0
    B2_with_e = bool(m) and "c_bl2[2]" in m.group(2)
    m = re.search(r"^dump dposf all custom (\d+) posfine\.dump", text, re.M)
    P2 = int(m.group(1)) if m else 0
    atoms, bonds, box = read_data(Path(cwd) / re.search(r"^read_data (\S+)", text, re.M).group(1))
    Lx = box["x"][1] - box["x"][0]; Ly = box["y"][1] - box["y"][0]
    zhi = box["z"][1]
    Lz_bed = zhi - 4.0
    H_eff = Lz_bed - 1.0
    Lz_box = Lz_bed + 6.0
    A0 = Lx * Ly
    K = n // M
    last_tick = 2 * K if unload else K
    E = float(scen.get("E_MPa", 12600.0))
    peak = int(scen.get("peak_tick", 60)); zero = int(scen.get("zero_tick", 100))

    def dz(step):
        return step * dt * vz if step <= n else (2 * n - step) * dt * vz

    def eps(step):
        return dz(step) / H_eff

    def sig(k):
        if k > K or k <= peak:
            return E * eps(k * M)
        if k >= zero:
            return 0.0
        return E * eps(peak * M) * (zero - k) / (zero - peak)

    lat_ticks = {int(a): float(b) for a, b in scen.get("lat_ticks", {}).items()}
    inv = scen.get("lat_inv_k")

    def lat(k, phase):
        if phase == "pre" and "lat_pre" in scen:
            return float(scen["lat_pre"])
        if phase == "post" and "lat_post" in scen:
            return float(scen["lat_post"])
        if k in lat_ticks:
            return lat_ticks[k]
        if inv and k >= 1:
            return float(inv[0]) * float(inv[1]) / k
        return float(scen.get("lat_bed", 0.003))

    def lx_post(k):
        return Lx * (1.0 - float(scen.get("box_shrink", 0.02)) * eps(k * M))

    def ly_post(k):
        return Ly * (1.0 - 1.5 * float(scen.get("box_shrink", 0.02)) * eps(k * M))

    brk = {}
    for t, bi in scen.get("breaks", []):
        brk[int(bi)] = int(t) * M

    def nbroken(step):
        return sum(1 for s in brk.values() if s <= step)

    rows = []
    for k in range(0, last_tick + 1):
        step = k * M
        s_k = sig(k)
        phases = ["single"] if k == 0 else (["pre", "post"] if k < last_tick else ["pre"])
        for ph in phases:
            if ph == "pre":
                lx, ly = lx_post(k - 1), ly_post(k - 1)
            else:
                lx, ly = lx_post(k), ly_post(k)
            fz = s_k * A0 * 1e3
            hb = Lz_bed + dz(step)
            r = lat(k, ph)
            sxx = r * s_k * 1e3 * hb / Lz_box
            syy = 0.5 * sxx
            ke = float(scen.get("ke0", 0.0)) + float(scen.get("ke1", 0.0)) * k
            pe = float(scen.get("pe1", 0.0)) * s_k
            rows.append((step, lx, ly, fz, fz, sxx, syy, 0.9 * s_k * 1e3, len(bonds) - nbroken(step), ke, pe))
    if not scen.get("no_trace"):
        out = ["step lx ly fz_top fz_bot sxx syy szz_v nb ke pe"]
        for rr in rows:
            out.append(" ".join([str(rr[0])] + [f15(v) for v in rr[1:]]))
        Path(cwd, "trace.txt").write_text("\n".join(out) + "\n")

    r0 = []
    for (i, j) in bonds:
        xi, yi, zi = atoms[i]; xj, yj, zj = atoms[j]
        dx = xj - xi; dx -= Lx * round(dx / Lx)
        dy = yj - yi; dy -= Ly * round(dy / Ly)
        d = (dx * dx + dy * dy + (zj - zi) ** 2) ** 0.5
        r0.append((d, ((zj - zi) / d) ** 2))
    comp = {int(b): int(w) for b, w in scen.get("comp", [])}
    epot = float(scen.get("engpot_fJ", 0.5))

    def dist(bi, step):
        d0, nz2 = r0[bi]
        if bi in comp and bi in brk and brk[bi] - comp[bi] <= step < brk[bi]:
            return d0 * (1.0 - 1e-3)
        return d0 * (1.0 + eps(step) * nz2)

    last_step = last_tick * M

    def local_dump(fname, every, with_e):
        out = []
        for step in range(0, last_step + 1, every):
            act = [bi for bi in range(len(bonds)) if not (bi in brk and brk[bi] <= step)]
            hdr = "c_bprop[1] c_bprop[2] c_bl2[1] c_bl2[2]" if with_e else "c_bprop[1] c_bprop[2] c_bl"
            out += ["ITEM: TIMESTEP", str(step), "ITEM: NUMBER OF ENTRIES", str(len(act)), "ITEM: BOX BOUNDS pp pp fm",
                    "0 " + f15(Lx), "0 " + f15(Ly), "-2 " + f15(zhi), "ITEM: ENTRIES " + hdr]
            for bi in act:
                i, j = bonds[bi]
                cols = [str(i), str(j), f15(dist(bi, step))]
                if with_e:
                    if step == 0 and scen.get("pbc_engpot_bug") and bi == 0:
                        cols.append(f15(6.76439224e8))
                    else:
                        cols.append(f15(0.0 if (step == 0 or scen.get("engpot_zero")) else epot))
                out.append(" ".join(cols))
        Path(cwd, fname).write_text("\n".join(out) + "\n")

    def pos_dump(fname, every):
        out = []
        for step in range(0, last_step + 1, every):
            out += ["ITEM: TIMESTEP", str(step), "ITEM: NUMBER OF ATOMS", str(len(atoms)), "ITEM: BOX BOUNDS pp pp fm",
                    "0 " + f15(Lx), "0 " + f15(Ly), "-2 " + f15(zhi), "ITEM: ATOMS id x y z"]
            for aid in sorted(atoms):
                x, y, z = atoms[aid]
                w = min(1.0, max(0.0, (z - 1.0) / H_eff))
                out.append(" ".join((str(aid), f15(x), f15(y), f15(z + dz(step) * w))))
        Path(cwd, fname).write_text("\n".join(out) + "\n")

    local_dump("bond.dump", B, False)
    pos_dump("pos.dump", D)
    if B2:
        local_dump("bond100.dump", B2, B2_with_e)
    if P2:
        pos_dump("posfine.dump", P2)
    return int(scen.get("rc", 0))

def main():
    log, deck, helpflag = args(sys.argv[1:])
    if helpflag:
        print("Large-scale Atomic/Molecular Massively Parallel Simulator (fake)")
        print("Installed packages:")
        print("BPM GRANULAR MOLECULE RIGID")
        return 0
    cwd = os.getcwd()
    text = Path(deck).read_text()
    sp = os.environ.get("FAKE_LMP_SCENARIO")
    scen = json.loads(Path(sp).read_text()) if sp else {}
    cap = os.environ.get("FAKE_LMP_CAPTURE")
    if cap:
        tag = "%d_%d" % (os.getpid(), len(os.listdir(cap)))
        Path(cap, tag + "_deck.txt").write_text(text)
        m = re.search(r"^read_data (\S+)", text, re.M)
        if m and Path(cwd, m.group(1)).is_file():
            Path(cap, tag + "_data.txt").write_text(Path(cwd, m.group(1)).read_text())
    if log and log != "none":
        Path(cwd, log).write_text("LAMMPS (fake)\n" + text)
    print("LAMMPS (fake) ok")
    if scen.get("fail_if_engpot") and "bond/local dist engpot" in text:
        print("ERROR: fake LAMMPS rejects engpot")
        return 1
    if "file echeck_" in text:
        return dt_precheck(text, scen, cwd)
    if "fix out all print" in text:
        return pellet(text, scen, cwd)
    return 0

sys.exit(main())
'''


def write_fake_lmp(folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    p = folder / "fake_lmp"
    p.write_text("#" + BANG + "/usr/bin/env python3\n" + FAKE_LMP_SRC, encoding="utf-8")
    p.chmod(p.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return p


def make_lattice_geom(nx: int = 4, ny: int = 4, nz: int = 4, s: float = 0.9, R: float = 0.5,
                      geom_seed: int = 101, L0_um: float = 12.0) -> dict:
    """Simple cubic lattice with nearest-neighbour bonds (r0 = s < 2R), x/y periodic — same dict keys as a G-O cache."""
    L = nx * s
    pos, idx = [], {}
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                idx[(i, j, k)] = len(pos) + 1
                pos.append([i * s + 0.25, j * s + 0.25, R + k * s])
    a = math.sqrt(R * R - 0.25 * s * s)
    pairs = []
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                me = idx[(i, j, k)]
                for (di, dj, dk) in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
                    if dk and k + 1 >= nz:
                        continue
                    other = idx[((i + di) % nx, (j + dj) % ny, k + dk)]
                    i1, j1 = min(me, other), max(me, other)
                    nzc = (1.0 if dk else 0.0) * (1.0 if other > me else -1.0)
                    pairs.append([i1, j1, s, a, nzc])
    lz_bed = R + (nz - 1) * s + R
    return {
        "geom_seed": geom_seed, "L0_um": L0_um, "lambda_expand": 1.2, "radius_rescale_factor": 1.0 / 1.2,
        "box_final_um": L, "lz_bed_um": lz_bed, "porosity_pct": 47.6, "porosity_definition": "synthetic_lattice_test",
        "n_particles": len(pos), "n_bonds": len(pairs), "coord_Z_mean": 2.0 * len(pairs) / len(pos),
        "a_mean_um": a, "a_max_um": a, "a_min_um": a, "gen_elapsed_s": 0.0, "positions": pos, "pairs": pairs,
    }


def z_bond_indices(geom: dict, layer_lo: int, s: float = 0.9, R: float = 0.5) -> list[int]:
    """0-based bond indices (data order = pairs order) of z bonds between layer layer_lo and layer_lo + 1."""
    pos = geom["positions"]
    out = []
    for bi, (i1, j1, _r0, _a, nzc) in enumerate(geom["pairs"]):
        if nzc == 0.0:
            continue
        zlo = min(pos[i1 - 1][2], pos[j1 - 1][2])
        if abs(zlo - (R + layer_lo * s)) < 1e-9:
            out.append(bi)
    return out


def default_scenario(geom: dict, **kw) -> dict:
    """First break at tick 40 (sigma ~ 13.4 MPa > 12.47 MPa), the 16 middle z bonds break at ticks 41..56 ->
    no z-spanning path after tick 56; sigma peaks at tick 60 and is 0 from tick 100 -> complete separation."""
    mid = z_bond_indices(geom, 1)
    breaks = [[40, 0]] + [[41 + n, bi] for n, bi in enumerate(mid)]
    sc = {"E_MPa": E_MPA, "peak_tick": 60, "zero_tick": 100, "breaks": breaks, "lat_bed": 0.007,
          "engpot_fJ": 0.5, "ke0": 0.0, "ke1": 0.0, "pe1": 0.0}
    sc.update(kw)
    return sc


class FakeEnv:
    """Temp folder with a fake LAMMPS, a scenario file and an output folder."""

    def __init__(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="req03b_rr_"))
        self.lmp = write_fake_lmp(self.tmp / "bin")
        self.cap = self.tmp / "capture"
        self.cap.mkdir()
        self.scen_path = self.tmp / "scenario.json"
        self._old = {k: os.environ.get(k) for k in ("FAKE_LMP_SCENARIO", "FAKE_LMP_CAPTURE")}
        os.environ["FAKE_LMP_SCENARIO"] = str(self.scen_path)
        os.environ["FAKE_LMP_CAPTURE"] = str(self.cap)

    def scenario(self, sc: dict) -> None:
        self.scen_path.write_text(json.dumps(sc), encoding="utf-8")

    def out(self, name: str) -> Path:
        p = self.tmp / name
        p.mkdir(parents=True, exist_ok=True)
        return p

    def close(self) -> None:
        for k, v in self._old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(self.tmp, ignore_errors=True)


def rerun_spec(run_id: str, **kw) -> dict:
    sp = {"run_id": run_id, "geom_seed": 101, "arm": "C-mean_A1", "assign_seed": 1, "rerun": {"mode": "record_v1"}}
    sp.update(kw)
    return sp


def legacy_spec(run_id: str, **kw) -> dict:
    sp = {"run_id": run_id, "geom_seed": 101, "arm": "C-mean_A1", "assign_seed": 1}
    sp.update(kw)
    return sp


def run_arm(mod, env: FakeEnv, spec: dict, geom: dict, out: Path) -> dict:
    buf = io.StringIO()
    with redirect_stdout(buf):
        return mod.run_single_pellet_arm(str(env.lmp), spec, geom, DT_US, "test_dt", out)


def reg_or_legacy(out: Path, run_id: str):
    main = json.loads((out / f"{run_id}.json").read_text(encoding="utf-8"))
    rp = out / "registered" / f"{run_id}.json"
    if rp.is_file():
        return "registered", json.loads(rp.read_text(encoding="utf-8")), main
    return "legacy", None, main


def lateral_verdict(out: Path, run_id: str):
    src, reg, main = reg_or_legacy(out, run_id)
    if reg is not None:
        lr = reg.get("lateral_reg", {})
        return src, lr.get("lateral_control_unmet_reg"), lr.get("max_ratio"), lr.get("status")
    return src, main["lateral_control_unmet"], main["sigma_lat_max_frac"], "legacy"


def load_old_runner(tmp: Path):
    """Import the d94c55861 runner (and its mapping) from git into a private module name."""
    d = tmp / "old_runner"
    d.mkdir(parents=True, exist_ok=True)
    for name in ("req03_trackb_pellet_runner.py", "req03_trackb_bpm_mapping.py"):
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"{OLD_COMMIT}:scripts/{name}"], capture_output=True)
        if r.returncode != 0:
            return None
        (d / name).write_bytes(r.stdout)
    spec = importlib.util.spec_from_file_location("req03_old_runner_d94c55861", d / "req03_trackb_pellet_runner.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def strip_elapsed(rec: dict) -> dict:
    return {k: v for k, v in rec.items() if k != "elapsed_s"}


def captured(env: FakeEnv, kind: str) -> list[str]:
    files = sorted(env.cap.glob(f"*_{kind}.txt"), key=lambda p: p.stat().st_mtime_ns)
    return [p.read_text(encoding="utf-8") for p in files]


# ---------------------------------------------------------------------------
# A  legacy regression
# ---------------------------------------------------------------------------
class TestLegacyUnchanged(unittest.TestCase):
    def setUp(self):
        self.env = FakeEnv()
        self.geom = make_lattice_geom()

    def tearDown(self):
        self.env.close()

    def test_default_mode_equals_d94c55861(self):
        old = load_old_runner(self.env.tmp)
        if old is None:
            self.skipTest(f"git show {OLD_COMMIT} not available")
        self.env.scenario(default_scenario(self.geom))
        cases = [legacy_spec("L_cmean"), legacy_spec("L_a1", arm="A1"),
                 legacy_spec("L_unload", unload_eps=0.004), legacy_spec("L_rate", rate_scale=0.5)]
        for sp in cases:
            n0 = len(captured(self.env, "deck"))
            rec_old = run_arm(old, self.env, dict(sp), self.geom, self.env.out("old_" + sp["run_id"]))
            rec_new = run_arm(R, self.env, dict(sp), self.geom, self.env.out("new_" + sp["run_id"]))
            decks = captured(self.env, "deck")[n0:]
            datas = captured(self.env, "data")[n0:]
            self.assertEqual(len(decks), 2, sp["run_id"])
            self.assertEqual(decks[0], decks[1], f"{sp['run_id']}: default deck differs from {OLD_COMMIT}")
            self.assertEqual(datas[0], datas[1], f"{sp['run_id']}: default pellet.data differs from {OLD_COMMIT}")
            self.assertEqual(json.dumps(strip_elapsed(rec_old), sort_keys=True),
                             json.dumps(strip_elapsed(rec_new), sort_keys=True), sp["run_id"])
            j_old = json.loads((self.env.tmp / ("old_" + sp["run_id"]) / f"{sp['run_id']}.json").read_text())
            j_new = json.loads((self.env.tmp / ("new_" + sp["run_id"]) / f"{sp['run_id']}.json").read_text())
            self.assertEqual(list(j_old.keys()), list(j_new.keys()))
            self.assertEqual(strip_elapsed(j_old), strip_elapsed(j_new))
            self.assertFalse((self.env.tmp / ("new_" + sp["run_id"]) / "registered").exists(),
                             "default mode must not write registered records")
            self.assertFalse((self.env.tmp / ("new_" + sp["run_id"]) / "raw").exists(),
                             "default mode must not keep raw outputs")

    def test_legacy_lateral_window_semantics_pinned(self):
        # agy REQ03B-XCHK-P1-01 counterexample: the legacy window (ticks 12..39, box volume) misses tick 7.
        self.env.scenario(default_scenario(self.geom, lat_ticks={"7": 0.0127}))
        out = self.env.out("pin")
        rec = run_arm(R, self.env, legacy_spec("PIN"), self.geom, out)
        self.assertFalse(rec["lateral_control_unmet"])
        self.assertLess(rec["sigma_lat_max_frac"], 0.0127 / 1.5)

    def test_rerun_mode_keeps_legacy_json(self):
        # The main JSON in rerun mode = the default-mode JSON for the same LAMMPS outputs (legacy code paths).
        self.env.scenario(default_scenario(self.geom, lat_ticks={"7": 0.0127}))
        a = run_arm(R, self.env, legacy_spec("K1"), self.geom, self.env.out("k_def"))
        b = run_arm(R, self.env, rerun_spec("K1"), self.geom, self.env.out("k_rr"))
        self.assertEqual(strip_elapsed(a), strip_elapsed(b))


# ---------------------------------------------------------------------------
# B  registered definitions
# ---------------------------------------------------------------------------
class TestRegisteredLateralQC(unittest.TestCase):
    def setUp(self):
        self.env = FakeEnv()
        self.geom = make_lattice_geom()

    def tearDown(self):
        self.env.close()

    def test_window_locked_to_eeff_window_agy_counterexample(self):
        # sigma_zz(first break - 1) = 13.1 MPa > 12.47 MPa -> legacy window has 0 E_eff-window points.
        self.env.scenario(default_scenario(self.geom, lat_ticks={"7": 0.0127}))
        out = self.env.out("b1")
        run_arm(R, self.env, rerun_spec("B1"), self.geom, out)
        src, unmet, mx, status = lateral_verdict(out, "B1")
        self.assertTrue(unmet is True,
                        f"[{src}] bed-volume ratio 1.27 % at tick 7 lies inside the E_eff fit window (ticks 0-11) -> "
                        f"registered verdict must be unmet; runner reported unmet={unmet} max={mx} ({status})")
        self.assertAlmostEqual(mx, 0.0127, places=9)

    def test_same_trajectory_same_verdict(self):
        # Same pre-break trajectory, first break at tick 20 vs 40 (1/k lateral profile like the agy staircase).
        verdicts = {}
        for rid, t1 in (("ST_early", 20), ("ST_late", 40)):
            sc = default_scenario(self.geom, lat_inv_k=[0.016, 6])
            sc["breaks"] = [[t1, 0]] + sc["breaks"][1:]
            self.env.scenario(sc)
            out = self.env.out(rid)
            run_arm(R, self.env, rerun_spec(rid), self.geom, out)
            verdicts[rid] = lateral_verdict(out, rid)
        (s1, u1, m1, _), (s2, u2, m2, _) = verdicts["ST_early"], verdicts["ST_late"]
        self.assertEqual((u1, m1), (u2, m2),
                         f"[{s1}/{s2}] two runs on the same pre-break trajectory must get the same lateral verdict: "
                         f"early unmet={u1} max={m1} · late unmet={u2} max={m2}")
        self.assertTrue(u1 is True)
        self.assertAlmostEqual(m1, 0.016, places=9)

    def test_bed_volume_denominator(self):
        self.env.scenario(default_scenario(self.geom, lat_bed=0.012))
        out = self.env.out("b3")
        run_arm(R, self.env, rerun_spec("B3"), self.geom, out)
        src, unmet, mx, _ = lateral_verdict(out, "B3")
        self.assertTrue(unmet is True, f"[{src}] bed-volume ratio 1.2 % everywhere -> unmet; runner said {unmet} ({mx})")
        self.assertAlmostEqual(mx, 0.012, places=9)

    def test_pre_and_post_rows_both_evaluated(self):
        self.env.scenario(default_scenario(self.geom, lat_pre=0.015, lat_post=0.003))
        out = self.env.out("b4")
        run_arm(R, self.env, rerun_spec("B4"), self.geom, out)
        src, unmet, mx, _ = lateral_verdict(out, "B4")
        self.assertTrue(unmet is True, f"[{src}] pre-change_box rows reach 1.5 % -> unmet; runner said {unmet} ({mx})")
        _src, reg, _m = reg_or_legacy(out, "B4")
        self.assertEqual(reg["lateral_reg"]["max_at_phase"], "pre")

    def test_per_row_ratios_kept_and_floor_fixed(self):
        self.env.scenario(default_scenario(self.geom, lat_ticks={"7": 0.0127}))
        out = self.env.out("b5")
        run_arm(R, self.env, rerun_spec("B5"), self.geom, out)
        src, reg, _m = reg_or_legacy(out, "B5")
        self.assertEqual(src, "registered", "no registered record (per-row lateral ratios not kept)")
        rows_csv = out / "raw" / "B5" / "lateral_rows.csv"
        self.assertTrue(rows_csv.is_file())
        with rows_csv.open(encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        steps = sorted({int(r["step"]) for r in rows})
        self.assertEqual(steps, [20 * k for k in range(0, 12)])   # E_eff window = ticks 0..11
        checked = [r for r in rows if r["checked"] == "1"]
        self.assertEqual(sorted({int(r["step"]) for r in checked}), [20 * k for k in range(6, 12)])
        self.assertTrue(all(float(r["sigma_zz_MPa"]) >= 2.0 for r in checked))
        self.assertEqual({r["phase"] for r in checked}, {"pre", "post"})
        lr = reg["lateral_reg"]
        self.assertEqual(lr["sig_floor_MPa"], 2.0)
        self.assertEqual(lr["tol"], 0.01)
        self.assertEqual(lr["steps_checked"], 6)
        self.assertEqual(lr["rows_checked"], 12)
        self.assertEqual(lr["max_at_step"], 140)
        sens = reg["lateral_sensitivity"]
        for k in ("floor_1MPa", "floor_3MPa", "post_rows_only", "pre_rows_only", "box_basis"):
            self.assertIn(k, sens)

    def test_early_break_gives_na_not_clamped_fit(self):
        sc = default_scenario(self.geom)
        sc["breaks"] = [[2, 0]] + sc["breaks"][1:]
        self.env.scenario(sc)
        out = self.env.out("b6")
        run_arm(R, self.env, rerun_spec("B6"), self.geom, out)
        src, reg, main = reg_or_legacy(out, "B6")
        self.assertEqual(src, "registered",
                         f"first break at tick 2 -> registered E_eff window has 2 points < 4 -> N/A; the legacy fit "
                         f"clamps to 4 points incl. post-break rows (E_eff_GPa={main['E_eff_GPa']})")
        self.assertEqual(reg["eeff_window"]["status"], "N/A")
        self.assertIsNone(reg["E_eff_GPa_H_free"])
        self.assertEqual(reg["lateral_reg"]["status"], "N/A")
        self.assertIsNone(reg["lateral_reg"]["lateral_control_unmet_reg"])

    def test_too_few_checked_steps_is_na(self):
        # E_eff 1.26 GPa -> sigma_zz < 2 MPa in the whole window -> no checked row -> N/A (not pass)
        self.env.scenario(default_scenario(self.geom, E_MPa=1260.0, lat_bed=0.0))
        out = self.env.out("b6b")
        run_arm(R, self.env, rerun_spec("B6b"), self.geom, out)
        src, unmet, mx, status = lateral_verdict(out, "B6b")
        self.assertEqual(src, "registered", f"legacy verdict = {unmet} ({mx})")
        self.assertEqual(status, "N/A")
        self.assertIsNone(unmet)

    def test_na_lateral_still_populates_sensitivity(self):
        # REQ03B-RR-P2-04: E_eff = 5 GPa -> sigma_zz reaches ~1.47 MPa (< 2 MPa -> N/A),
        # but floor_1MPa sensitivity must still be populated (not empty {}).
        self.env.scenario(default_scenario(self.geom, E_MPa=5000.0, lat_bed=0.004))
        out = self.env.out("b6c")
        run_arm(R, self.env, rerun_spec("B6c"), self.geom, out)
        _src, reg, _m = reg_or_legacy(out, "B6c")
        self.assertEqual(reg["lateral_reg"]["status"], "N/A")
        sens = reg["lateral_sensitivity"]
        self.assertIn("floor_1MPa", sens)
        self.assertIsNotNone(sens["floor_1MPa"])
        self.assertAlmostEqual(sens["floor_1MPa"], 0.004, places=6)


class TestRegisteredOther(unittest.TestCase):
    def setUp(self):
        self.env = FakeEnv()
        self.geom = make_lattice_geom()

    def tearDown(self):
        self.env.close()

    def _reg(self, rid, spec=None, **sc):
        self.env.scenario(default_scenario(self.geom, **sc))
        out = self.env.out(rid)
        run_arm(R, self.env, spec or rerun_spec(rid), self.geom, out)
        src, reg, main = reg_or_legacy(out, rid)
        self.assertEqual(src, "registered", f"{rid}: runner wrote no registered record")
        return out, reg, main

    def test_eeff_three_gauge_heights(self):
        _out, reg, main = self._reg("E3")
        self.assertEqual(reg["eeff_window"]["status"], "ok")
        self.assertEqual(reg["eeff_window"]["n_points"], 12)
        self.assertAlmostEqual(reg["H_eff_um"], 2.7, places=9)
        self.assertAlmostEqual(reg["H_free_um"], 1.7, places=9)
        self.assertAlmostEqual(reg["H_c2c_um"], 2.7, places=9)
        e_eff = reg["E_eff_GPa_H_eff"]
        self.assertAlmostEqual(e_eff, E_MPA * 1e-3, places=6)
        self.assertAlmostEqual(reg["E_eff_GPa_H_free"] / e_eff, 1.7 / 2.7, places=12)
        self.assertAlmostEqual(reg["E_eff_GPa_H_c2c"] / e_eff, 2.7 / 2.7, places=12)
        self.assertEqual(reg["E_eff_gauge_primary"], "H_free")
        self.assertAlmostEqual(round(e_eff, 5), main["E_eff_GPa"], places=5)

    def test_lateral_work_uses_pre_post_pairs(self):
        out, reg, main = self._reg("W1", lat_pre=0.006, lat_post=0.002, box_shrink=0.5)
        tr = (out / "raw" / "W1" / "trace.txt").read_text().splitlines()[1:]
        rows = [list(map(float, ln.split())) for ln in tr if ln.strip()]
        lzb = self.geom["lz_bed_um"] + 6.0
        w = 0.0
        for a, b in zip(rows, rows[1:]):
            va, vb = a[1] * a[2] * lzb, b[1] * b[2] * lzb
            w += 0.5 * (a[5] * va + b[5] * vb) * (b[1] - a[1]) / a[1] + 0.5 * (a[6] * va + b[6] * vb) * (b[2] - a[2]) / a[2]
        self.assertTrue(math.isclose(reg["work_reg"]["W_lat_fJ_end"], w, rel_tol=1e-12, abs_tol=1e-15),
                        (reg["work_reg"]["W_lat_fJ_end"], w))
        self.assertNotEqual(round(w / (self.geom["box_final_um"] ** 2) * 1e-3, 6), main["W_lateral_Jm2"])

    def test_raw_outputs_kept_with_sha256sums(self):
        out, reg, _main = self._reg("RAW")
        raw = out / "raw" / "RAW"
        names = {p.name for p in raw.iterdir()}
        for need in ("in.pellet", "pellet.data", "trace.txt", "log.lammps", "stdout.txt", "stderr.txt",
                     "bond.dump.gz", "bond100.dump.gz", "pos.dump.gz", "posfine.dump.gz", "lateral_rows.csv",
                     "SHA256SUMS"):
            self.assertIn(need, names)
        for ln in (raw / "SHA256SUMS").read_text().splitlines():
            h, name = ln.split("  ", 1)
            self.assertEqual(hashlib.sha256((raw / name).read_bytes()).hexdigest(), h, name)
        listed = {ln.split("  ", 1)[1] for ln in (raw / "SHA256SUMS").read_text().splitlines()}
        self.assertEqual(listed, names - {"SHA256SUMS"})
        content = reg["raw_content_sha256"]
        with gzip.open(raw / "bond100.dump.gz", "rb") as fh:
            self.assertEqual(hashlib.sha256(fh.read()).hexdigest(), content["bond100.dump"])
        for gz in raw.glob("*.gz"):
            self.assertEqual(gz.read_bytes()[4:8], b"\x00\x00\x00\x00", f"{gz.name}: gzip mtime must be 0")

    def test_record_deck_keeps_dynamics_lines(self):
        self.env.scenario(default_scenario(self.geom))
        n0 = len(captured(self.env, "deck"))
        run_arm(R, self.env, legacy_spec("D0"), self.geom, self.env.out("d0"))
        run_arm(R, self.env, rerun_spec("D1"), self.geom, self.env.out("d1"))
        d_def, d_rr = captured(self.env, "deck")[n0:]
        rr_lines = d_rr.splitlines()
        it = iter(rr_lines)
        self.assertTrue(all(any(x == y for y in it) for x in d_def.splitlines()),
                        "record deck must contain every default deck line in the same order")
        extra = list(rr_lines)
        for ln in d_def.splitlines():
            extra.remove(ln)
        self.assertTrue(extra, "record mode added no recording lines")
        allowed = ("compute bl2 all bond/local dist engpot", "dump dbon100 ", "dump_modify dbon100 ",
                   "dump dposf ", "dump_modify dposf ")
        for ln in extra:
            self.assertTrue(ln.startswith(allowed), f"record mode changed a non-recording line: {ln!r}")
        self.assertIn("dump dbon100 all local 100 bond100.dump", d_rr)
        self.assertIn("dump dposf all custom 200 posfine.dump", d_rr)

    def test_bond100_engpot_gb_and_compression(self):
        # Bond 1 (a y bond) breaks at tick 59 = step 1180 and is compressed only in [1030, 1180): the last
        # 400-step record before the break (step 800) sees tension, the last 100-step record (step 1100)
        # sees compression -> the registered count is one higher than the executed (400-step) count.
        sc = default_scenario(self.geom, comp=[[1, 150]], engpot_fJ=0.25)
        sc["breaks"] = sc["breaks"] + [[59, 1]]
        self.env.scenario(sc)
        out = self.env.out("GB")
        run_arm(R, self.env, rerun_spec("GB"), self.geom, out)
        src, reg, main = reg_or_legacy(out, "GB")
        self.assertEqual(src, "registered",
                         f"no registered record — executed compression count = {main['n_broken_compression']} "
                         f"({main['compression_basis']}), registered 100-step count must be one higher")
        cr = reg["compression_reg"]
        self.assertEqual(cr["basis"], "last_record_every_100_steps")
        self.assertEqual(cr["n_broken_compression"], main["n_broken_compression"] + 1)
        self.assertEqual(cr["n_broken"], 18)
        self.assertEqual(reg["engpot_status"], "ok")
        A0 = self.geom["box_final_um"] ** 2
        self.assertAlmostEqual(reg["G_GB_reg_Jm2"], 18 * 0.25 / A0 * 1e-3, places=12)
        self.assertEqual(reg["separation_reg"]["status"], "ok")
        self.assertEqual(reg["separation_reg"]["step"], 2000)

    def test_engpot_all_zero_gives_na(self):
        _out, reg, _main = self._reg("GB0", engpot_zero=True)
        self.assertEqual(reg["engpot_status"], "all_zero")
        self.assertIsNone(reg["G_GB_reg_Jm2"])
        self.assertEqual(reg["ledger_reg"]["status"], "pe_release_only")
        self.assertIn("E_release_from_pe_fJ", reg["ledger_reg"])

    def test_p1_pbc_engpot_corrupt_detected_in_post(self):
        # REQ03B-RR-P1-01: step-0 periodic-bond engpot explosion vs trace_pe=0 must fail closed
        _out, reg, _main = self._reg("GBPBC", pbc_engpot_bug=True)
        self.assertEqual(reg["engpot_status"], "pbc_corrupt")
        self.assertGreater(reg["engpot_step0_max_fJ"], 1e6)
        self.assertIsNone(reg["G_GB_reg_Jm2"])
        self.assertEqual(reg["G_GB_reg_reason"], "engpot_pbc_corrupt")
        self.assertEqual(reg["ledger_reg"]["status"], "pe_release_only")
        led = reg["ledger_reg"]
        self.assertAlmostEqual(led["E_release_from_pe_fJ"], led["W_ext_fJ"] - led["dKE_fJ"] - led["dPE_fJ"], places=9)

    def test_separation_reg_restricted_to_load_phase(self):
        # REQ03B-RR-P3-02: unload run breaking during unload (step > n_steps) must NOT set separation_reg
        sc = default_scenario(self.geom, peak_tick=40, zero_tick=250)
        # break all bonds only at unload tick 1800 (step 36000 > n_steps=35000)
        sc["breaks"] = [[1800, bi] for bi in range(len(self.geom["pairs"]))]
        _out, reg, _main = self._reg("UNLSEP", spec=rerun_spec("UNLSEP", unload_eps=0.004), **sc)
        self.assertEqual(reg["separation_reg"]["status"], "N/A")
        self.assertIsNone(reg["separation_reg"]["step"])

    def test_energy_ledger_uses_delta_ke(self):
        _out, reg, _main = self._reg("LED", ke0=5.0, ke1=0.0)
        led = reg["ledger_reg"]
        self.assertEqual(led["dKE_fJ"], 0.0)       # KE(t) - KE(0) with constant KE = 5
        self.assertEqual(led["status"], "ok")
        self.assertAlmostEqual(led["residual_fJ"], led["W_ext_fJ"] - led["E_gb_fJ"] - led["dKE_fJ"] - led["dPE_fJ"], places=9)

    def test_rate_columns(self):
        _out, reg, _main = self._reg("RT")
        n_steps = 75000
        H_eff = 2.7
        vz = 0.10 * H_eff / (n_steps * DT_US)
        self.assertEqual(reg["n_steps_load"], n_steps)
        self.assertEqual(reg["eps_max_load"], 0.10)
        self.assertAlmostEqual(reg["plate_speed_m_per_s"], vz, places=12)
        self.assertAlmostEqual(reg["strain_rate_per_s_H_free"], vz / 1.7 * 1e6, places=3)
        self.assertAlmostEqual(reg["strain_rate_per_s_H_eff"], vz / H_eff * 1e6, places=3)
        _o2, reg2, _m2 = self._reg("RTU", spec=rerun_spec("RTU", unload_eps=0.004))
        self.assertEqual(reg2["n_steps_load"], 35000)
        self.assertEqual(reg2["eps_max_load"], 0.004)
        self.assertEqual(reg2["readouts_reg"]["unload_end"]["status"], "ok")

    def test_four_readouts(self):
        _out, reg, _main = self._reg("RD")
        ro = reg["readouts_reg"]
        for k in ("sigma_init", "sigma_peak", "separation"):
            self.assertEqual(ro[k]["status"], "ok", k)
            self.assertEqual(ro[k]["dump_step"] % 200, 0)
            self.assertLessEqual(abs(ro[k]["offset_steps"]), 100)
            self.assertIn(ro[k]["omitted_repulsion_class"], ("none", "qualified", "pure_bond_network"))
        self.assertEqual(ro["unload_end"]["status"], "N/A")


class TestDynamicsOptions(unittest.TestCase):
    def setUp(self):
        self.env = FakeEnv()
        self.geom = make_lattice_geom()
        self.env.scenario(default_scenario(self.geom))

    def tearDown(self):
        self.env.close()

    def _deck(self, spec):
        n0 = len(captured(self.env, "deck"))
        run_arm(R, self.env, spec, self.geom, self.env.out(spec["run_id"]))
        return captured(self.env, "deck")[n0]

    def test_vz_lin_height_option_changes_one_line(self):
        base = self._deck(legacy_spec("V0")).splitlines()
        opt = self._deck(legacy_spec("V1", vz_lin_height="H_free")).splitlines()
        self.assertEqual(len(base), len(opt))
        diff = [(a, b) for a, b in zip(base, opt) if a != b]
        self.assertEqual(len(diff), 1, f"vz_lin_height=H_free must change exactly the vz_lin line, got {diff}")
        self.assertTrue(diff[0][1].startswith("variable vz_lin atom "))
        self.assertTrue(diff[0][1].endswith("/1.70000000"), diff[0][1])

    def test_ctrl_volume_option_changes_controller_only(self):
        base = self._deck(legacy_spec("C0")).splitlines()
        opt = self._deck(legacy_spec("C1", ctrl_volume="bed")).splitlines()
        added = [ln for ln in opt if ln not in base]
        removed = [ln for ln in base if ln not in opt]
        self.assertEqual(sorted(x.split()[1] for x in removed), ["sx_raw", "sy_raw"], removed)
        self.assertEqual(sorted(x.split()[1] for x in added), ["sx_raw", "sy_raw", "vratio"], added)
        vr = next(x for x in added if x.split()[1] == "vratio")
        self.assertIn("xcm(gtop,z)", vr)

    def test_zeta_damp_spec(self):
        d0 = self._deck(legacy_spec("Z0"))
        dz = self._deck(legacy_spec("Z1", zeta_damp=0.0))
        c0 = [ln for ln in d0.splitlines() if ln.startswith("bond_coeff")]
        cz = [ln for ln in dz.splitlines() if ln.startswith("bond_coeff")]
        self.assertTrue(c0 and len(c0) == len(cz))
        self.assertTrue(all(ln.split()[-4:] == ["0.00000000e+00"] * 4 for ln in cz))
        self.assertTrue(all(ln.split()[-4:] != ["0.00000000e+00"] * 4 for ln in c0))


# ---------------------------------------------------------------------------
# C  rerun helpers
# ---------------------------------------------------------------------------
def _need(name):
    fn = getattr(R, name, None)
    if fn is None:
        raise AssertionError(f"runner has no {name} (REQ03B rerun fix missing)")
    return fn


class TestRerunHelpers(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="req03b_rrh_"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _zip(self, members: dict, bad: str | None = None) -> Path:
        zp = self.tmp / "traces.zip"
        sums = []
        for name, data in members.items():
            h = hashlib.sha256(data).hexdigest()
            if name == bad:
                h = "0" * 64
            sums.append(f"{h}  {name}")
        with zipfile.ZipFile(zp, "w") as z:
            z.writestr("SHA256SUMS.txt", "\n".join(sums) + "\n")
            for name, data in members.items():
                z.writestr(name, data)
        return zp

    def _geoms(self):
        out = {}
        for gs, L in ((101, 12), (202, 12), (303, 12), (101, 24)):
            g = make_lattice_geom(geom_seed=gs, L0_um=float(L))
            out[f"pellet_54/geometries/go_s{gs}_L{L}.json"] = json.dumps(g).encode()
        return out

    def test_extract_geometry_from_zip(self):
        fn = _need("extract_geometry_from_zip")
        members = self._geoms()
        members["pellet_54/per_run_json/S101_Cmean_A1.json"] = b'{"x": 1}'
        zp = self._zip(members)
        sha = hashlib.sha256(zp.read_bytes()).hexdigest()
        gdir = self.tmp / "geoms"
        got = fn(zp, sha, gdir)
        self.assertEqual(sorted(p.name for p in gdir.iterdir()),
                         ["go_s101_L12.json", "go_s101_L24.json", "go_s202_L12.json", "go_s303_L12.json"])
        self.assertEqual(len(got), 4)
        with self.assertRaises(SystemExit):
            fn(zp, "f" * 64, self.tmp / "g2")
        zb = self._zip(self._geoms(), bad="pellet_54/geometries/go_s202_L12.json")
        with self.assertRaises(SystemExit):
            fn(zb, hashlib.sha256(zb.read_bytes()).hexdigest(), self.tmp / "g3")

    def test_dt_pin(self):
        fn = _need("load_dt_pin")
        pin = {"flat_punch": {"Kn_law": "flat_punch", "T_b_min_ns": 1.5, "trials": [],
                              "chosen": {"div": 200, "dt_us": 7.5e-6, "dt_ps": 7.5, "fluct": 4e-4, "dt_basis": "x"}},
               "bpm_E_over_d": {"Kn_law": "bpm_E_over_d", "T_b_min_ns": 1.4, "trials": [],
                                "chosen": {"div": 200, "dt_us": 7.0e-6, "dt_ps": 7.0, "fluct": 4e-4, "dt_basis": "y"}}}
        p = self.tmp / "dt.json"
        p.write_text(json.dumps(pin, indent=2) + "\n")
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        got = fn(p, sha)
        self.assertEqual(got["flat_punch"]["dt_us"], 7.5e-6)
        self.assertEqual(got["bpm_E_over_d"]["div"], 200)
        with self.assertRaises(SystemExit):
            fn(p, "0" * 64)
        bad = dict(pin)
        bad.pop("flat_punch")
        p2 = self.tmp / "dt2.json"
        p2.write_text(json.dumps(bad))
        with self.assertRaises(SystemExit):
            fn(p2, hashlib.sha256(p2.read_bytes()).hexdigest())

    def test_determinism_pairs_and_check(self):
        pairs = _need("DETERMINISM_PAIRS")
        self.assertEqual(sorted(pairs), [("SENS_LEFM_A1", "SENS_W2p0_A1"), ("SENS_LEFM_Cmean", "SENS_W2p0_Cmean")])
        fn = _need("determinism_check")
        reg = self.tmp / "registered"
        reg.mkdir()
        base = {n: hashlib.sha256(n.encode()).hexdigest() for n in
                ("in.pellet", "pellet.data", "trace.txt", "bond.dump", "bond100.dump", "pos.dump", "posfine.dump",
                 "log.lammps", "stdout.txt", "stderr.txt")}
        for rid in ("SENS_LEFM_A1", "SENS_W2p0_A1", "SENS_LEFM_Cmean", "SENS_W2p0_Cmean"):
            d = dict(base)
            d["log.lammps"] = hashlib.sha256(rid.encode()).hexdigest()   # timing differs: must be ignored
            if rid == "SENS_W2p0_Cmean":
                d["bond100.dump"] = "1" * 64
            (reg / f"{rid}.json").write_text(json.dumps({"run_id": rid, "raw_content_sha256": d}))
        res = fn(reg)
        st = {(r["a"], r["b"]): r for r in res["pairs"]}
        self.assertEqual(st[("SENS_LEFM_A1", "SENS_W2p0_A1")]["status"], "identical")
        self.assertEqual(st[("SENS_LEFM_Cmean", "SENS_W2p0_Cmean")]["status"], "outputs_differ")
        self.assertEqual(st[("SENS_LEFM_Cmean", "SENS_W2p0_Cmean")]["differing"], ["bond100.dump"])
        self.assertFalse(res["all_identical"])

    def test_compare_legacy_csv_counts_only(self):
        fn = _need("compare_legacy_csv")
        out = self.tmp / "out"
        out.mkdir()
        cols = ["run_id", "E_eff_GPa", "complete_separation", "G_eff_Jm2", "elapsed_s"]
        old_rows = [{"run_id": "A", "E_eff_GPa": 12.34567, "complete_separation": True, "G_eff_Jm2": "N/A", "elapsed_s": 5.0},
                    {"run_id": "B", "E_eff_GPa": 11.11111, "complete_separation": False, "G_eff_Jm2": 0.98765, "elapsed_s": 6.0}]
        with (self.tmp / "old.csv").open("w", encoding="utf-8", newline="\n") as f:
            w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
            w.writeheader()
            for r in old_rows:
                w.writerow(r)
        new_a = dict(old_rows[0], elapsed_s=99.0)
        new_b = dict(old_rows[1], G_eff_Jm2=0.98766, elapsed_s=1.0)
        for r in (new_a, new_b):
            (out / f"{r['run_id']}.json").write_text(json.dumps(r, indent=2) + "\n")
        buf = io.StringIO()
        with redirect_stdout(buf):
            res = fn(out, self.tmp / "old.csv")
        self.assertEqual(res["n_runs"], 2)
        self.assertEqual(res["fields"]["E_eff_GPa"], {"same": 2, "diff": 0, "missing": 0})
        self.assertEqual(res["fields"]["G_eff_Jm2"], {"same": 1, "diff": 1, "missing": 0})
        self.assertNotIn("elapsed_s", res["fields"])
        self.assertEqual(res["runs_with_diff"], 1)
        text = buf.getvalue() + json.dumps(res)
        for v in ("12.34567", "11.11111", "0.98765", "0.98766"):
            self.assertNotIn(v, text, "comparison output must carry counts only, no values")

    def test_aux_specs(self):
        fn = _need("build_aux_specs")
        aux = fn()
        self.assertEqual([a["run_id"] for a in aux], ["AUX_zeta0_S101_Cmean_A1", "AUX_zeta0_S101_A1_a1"])
        self.assertTrue(all(a["zeta_damp"] == 0.0 for a in aux))
        ids54 = {s["run_id"] for s in R.build_54_matrix()}
        self.assertFalse(ids54 & {a["run_id"] for a in aux})


# ---------------------------------------------------------------------------
# D  rerun driver end to end (fake LAMMPS · subprocess · synthetic ZIP and dt pin)
# ---------------------------------------------------------------------------
def make_rerun_inputs(folder: Path, *, nx: int = 4) -> dict:
    """Synthetic agy-like ZIP (four lattice geometry caches + SHA256SUMS + an unrelated member) and a dt pin JSON
    whose chosen dt matches what the runner recomputes for the synthetic bed (div 200)."""
    folder.mkdir(parents=True, exist_ok=True)
    members = {}
    for gs, L in ((101, 12), (202, 12), (303, 12), (101, 24)):
        members[f"pellet_54/geometries/go_s{gs}_L{L}.json"] = json.dumps(
            make_lattice_geom(nx=nx, ny=nx, geom_seed=gs, L0_um=float(L))).encode()
    members["pellet_54/per_run_json/S101_Cmean_A1.json"] = b'{"not": "read"}'
    zp = folder / "traces.zip"
    with zipfile.ZipFile(zp, "w") as z:
        z.writestr("SHA256SUMS.txt", "".join(f"{hashlib.sha256(v).hexdigest()}  {k}\n" for k, v in members.items()))
        for k, v in members.items():
            z.writestr(k, v)
    geom = make_lattice_geom(nx=nx, ny=nx)
    pin = {}
    for kn in ("flat_punch", "bpm_E_over_d"):
        fids, ws = R._assign_bond_formats(geom["pairs"], "C-mean_A1", 1)
        with tempfile.TemporaryDirectory() as td:
            _d, _c, meta = R._write_pellet_data_and_coeffs(Path(td), geom, fids, ws, E_GPa=22.06, nu=0.356, r_s=1.0,
                                                           law_form="linear_brittle_energy_equivalent", Kn_law=kn,
                                                           zeta_damp=0.0)
        tb = meta["T_b_min_ns"]
        dt = tb * 1e-3 / 200.0
        pin[kn] = {"Kn_law": kn, "T_b_min_ns": tb, "trials": [],
                   "chosen": {"div": 200, "dt_us": dt, "dt_ps": dt * 1e6, "fluct": 5e-4,
                              "dt_basis": "energy_check_Tbmin_over_200" + ("_own_kr" if kn == "bpm_E_over_d" else "")}}
    dp = folder / "dt_energy_precheck.json"
    dp.write_text(json.dumps(pin, indent=2) + "\n", encoding="utf-8")
    return {"zip": zp, "zip_sha": hashlib.sha256(zp.read_bytes()).hexdigest(), "dt": dp,
            "dt_sha": hashlib.sha256(dp.read_bytes()).hexdigest()}


class TestRerunDriver(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.env = FakeEnv()
        cls.inp = make_rerun_inputs(cls.env.tmp / "inputs")
        cls.lmp_sha = hashlib.sha256(cls.env.lmp.read_bytes()).hexdigest()
        cls.env.scenario(default_scenario(make_lattice_geom()))

    @classmethod
    def tearDownClass(cls):
        cls.env.close()

    def _argv(self, out: Path, *extra, lmp_sha=None, zip_sha=None, dt_sha=None) -> list:
        return [sys.executable, "-B", str(_THIS_DIR / "req03_trackb_pellet_runner.py"), "--lmp", str(self.env.lmp),
                "--out-dir", str(out), "--workers", "4", "--lmp-sha256", lmp_sha or self.lmp_sha,
                "--geom-zip", str(self.inp["zip"]), "--geom-zip-sha256", zip_sha or self.inp["zip_sha"],
                "--dt-pin", str(self.inp["dt"]), "--dt-pin-sha256", dt_sha or self.inp["dt_sha"], *extra]

    def _run(self, argv, scen=None):
        env = dict(os.environ)
        if scen is not None:
            sp = self.env.tmp / f"scen_{len(list(self.env.tmp.glob('scen_*')))}.json"
            sp.write_text(json.dumps(scen))
            env["FAKE_LMP_SCENARIO"] = str(sp)
        return subprocess.run(argv, capture_output=True, text=True, env=env, timeout=900)

    def test_preflight_ok_writes_nothing(self):
        out = self.env.tmp / "pf_out"
        r = self._run(self._argv(out, "--preflight", "--min-free-gb", "0.001"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("PREFLIGHT OK", r.stdout)
        self.assertFalse(out.exists(), "preflight must not create the output folder")

    def test_preflight_stops(self):
        out = self.env.tmp / "pf_bad"
        for kw, code in ((dict(lmp_sha="0" * 64), "lmp_sha256_mismatch"), (dict(zip_sha="1" * 64), "geom_zip_sha256_mismatch"),
                         (dict(dt_sha="2" * 64), "dt_pin_sha256_mismatch")):
            r = self._run(self._argv(out, "--preflight", **kw))
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn(f"PREFLIGHT STOP code={code}", r.stdout)
        r = self._run(self._argv(out, "--preflight", "--min-free-gb", "1e9"))
        self.assertIn("PREFLIGHT STOP code=disk_free_below", r.stdout)
        r = self._run(self._argv(out, "--rerun-record", lmp_sha="0" * 64))
        self.assertEqual(r.returncode, 2)
        self.assertIn("RERUN STOP code=lmp_sha256_mismatch", r.stdout)

    def test_full_rerun_end_to_end(self):
        out = self.env.tmp / "full"
        r = self._run(self._argv(out, "--rerun-record", "--aux-zeta0", "--grammar-fixture", "--min-free-gb", "0.001"))
        self.assertEqual(r.returncode, 0, r.stdout[-3000:] + r.stderr[-3000:])
        done = json.loads((out / "registered" / "RERUN_DONE.json").read_text())
        self.assertEqual((done["n_main_done"], done["n_aux_done"], done["failed"]), (54, 2, []))
        self.assertTrue(done["determinism_all_identical"])
        self.assertTrue(done["engpot_recorded"])
        self.assertEqual(sum(done["lateral_reg_counts"].values()), 54)
        det = json.loads((out / "registered" / "determinism_check.json").read_text())
        self.assertEqual([p["status"] for p in det["pairs"]], ["identical", "identical"])
        with (out / "req03_trackB_pellet.csv").open(encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        self.assertEqual(len(rows), 54)
        self.assertNotIn("AUX_zeta0_S101_A1_a1", {x["run_id"] for x in rows})
        self.assertTrue((out / "registered" / "req03b_aux_zeta0.csv").is_file())
        dtc = json.loads((out / "registered" / "dt_pin_check.json").read_text())
        self.assertTrue(dtc["flat_punch"]["ok"] and dtc["bpm_E_over_d"]["ok"])
        fx = json.loads((out / "fixture" / "grammar_fixture_result.json").read_text())
        self.assertEqual(fx["status"], "ok")
        for rid in ("S101_Cmean_A1", "SENS_unload_Cmean", "SENS_Box2x_A1", "AUX_zeta0_S101_Cmean_A1"):
            reg = json.loads((out / "registered" / f"{rid}.json").read_text())
            self.assertTrue((out / "raw" / rid / "SHA256SUMS").is_file(), rid)
            self.assertEqual(reg["lateral_reg"]["basis"], "bed_volume")
        aux = json.loads((out / "registered" / "AUX_zeta0_S101_Cmean_A1.json").read_text())
        self.assertEqual(aux["dynamics"]["zeta_damp"], 0.0)
        self.assertEqual(aux["role"], "aux_zeta0")
        self.assertNotIn(" E=", r.stdout, "rerun mode must not print measured values")
        self.assertIn("=== RERUN COMPLETE main 54/54 aux 2/2 failed 0 determinism 2/2", r.stdout)
        cmp_run = subprocess.run([sys.executable, "-B", str(_THIS_DIR / "req03_trackb_pellet_runner.py"), "--out-dir",
                                  str(out), "--compare-legacy-csv", str(out / "req03_trackB_pellet.csv")],
                                 capture_output=True, text=True, timeout=300)
        self.assertEqual(cmp_run.returncode, 0, cmp_run.stderr)
        cnt = json.loads((out / "registered" / "legacy_compare_counts.json").read_text())
        self.assertTrue(cnt["all_same"])
        r2 = self._run(self._argv(out, "--rerun-record", "--aux-zeta0"))
        self.assertEqual(r2.returncode, 2)
        self.assertIn("RERUN STOP code=rerun_already_done", r2.stdout)

    def test_missing_geometry_member_and_no_regeneration(self):
        out = self.env.tmp / "nogeo"
        zp = self.env.tmp / "nogeo.zip"
        with zipfile.ZipFile(self.inp["zip"]) as zi, zipfile.ZipFile(zp, "w") as zo:
            for n in zi.namelist():
                if n.endswith("go_s303_L12.json"):
                    continue
                data = zi.read(n)
                if n == "SHA256SUMS.txt":
                    data = b"".join(ln + b"\n" for ln in data.splitlines() if b"go_s303_L12" not in ln)
                zo.writestr(n, data)
        sha = hashlib.sha256(zp.read_bytes()).hexdigest()
        argv = self._argv(out, "--rerun-record")
        argv[argv.index(str(self.inp["zip"]))] = str(zp)
        argv[argv.index(self.inp["zip_sha"])] = sha
        r = self._run(argv)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("geom_member_not_listed", r.stdout)

    def test_fixture_fallback_without_engpot(self):
        out = self.env.tmp / "noeng"
        sc = default_scenario(make_lattice_geom(), fail_if_engpot=True)
        r = self._run(self._argv(out, "--rerun-record", "--smoke-test", "--grammar-fixture"), scen=sc)
        self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-2000:])
        self.assertIn("RERUN fixture technical_failure", r.stdout)
        self.assertIn("RERUN fixture without engpot ok", r.stdout)
        done = json.loads((out / "registered" / "RERUN_DONE.json").read_text())
        self.assertFalse(done["engpot_recorded"])
        reg = json.loads((out / "registered" / "S101_Cmean_A1.json").read_text())
        self.assertEqual(reg["engpot_status"], "missing")
        self.assertIsNone(reg["G_GB_reg_Jm2"])

    def test_fixture_rejects_pbc_corrupt_and_all_zero_and_exercises_eeff(self):
        # REQ03B-RR-P1-01 + SELF-229 + REQ03B-RR-P2-01 (M6 + 1-ULP fixture window)
        out_pbc = self.env.tmp / "fx_pbc"
        sc_pbc = default_scenario(make_lattice_geom(), pbc_engpot_bug=True)
        r = self._run(self._argv(out_pbc, "--rerun-record", "--smoke-test", "--aux-zeta0", "--grammar-fixture"), scen=sc_pbc)
        self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-2000:])
        fx1 = json.loads((out_pbc / "fixture" / "grammar_fixture_result.json").read_text())
        self.assertEqual(fx1["status"], "technical_failure")
        self.assertEqual(fx1["engpot_status"], "pbc_corrupt")
        self.assertEqual(fx1["reason"], "engpot_pbc_corrupt")
        fx2 = json.loads((out_pbc / "fixture_no_engpot" / "grammar_fixture_result.json").read_text())
        self.assertEqual(fx2["status"], "ok")
        self.assertEqual(fx2["eeff_window_status"], "ok")
        self.assertEqual(fx2["lateral_reg_status"], "ok")
        done = json.loads((out_pbc / "registered" / "RERUN_DONE.json").read_text())
        self.assertFalse(done["engpot_recorded"])
        self.assertEqual(done["engpot_omitted_reason"], "upstream_single_pbc_bug")
        reg = json.loads((out_pbc / "registered" / "S101_Cmean_A1.json").read_text())
        self.assertEqual(reg["G_GB_reg_reason"], "upstream_single_pbc_bug")
        self.assertEqual(reg["ledger_reg"]["status"], "pe_release_only")
        self.assertIn("G_release_from_pe_Jm2", reg["ledger_reg"])
        # SELF-229 / M6: all_zero must also fail grammar fixture and trigger fallback
        out_z = self.env.tmp / "fx_zero"
        sc_z = default_scenario(make_lattice_geom(), engpot_zero=True)
        rz = self._run(self._argv(out_z, "--rerun-record", "--smoke-test", "--grammar-fixture"), scen=sc_z)
        self.assertEqual(rz.returncode, 0, rz.stdout[-2000:] + rz.stderr[-2000:])
        fxz = json.loads((out_z / "fixture" / "grammar_fixture_result.json").read_text())
        self.assertEqual(fxz["status"], "technical_failure")
        self.assertEqual(fxz["reason"], "engpot_all_zero")
        done_z = json.loads((out_z / "registered" / "RERUN_DONE.json").read_text())
        self.assertFalse(done_z["engpot_recorded"])

    def test_failed_fixture_and_run_sanitize_abs_paths(self):
        # REQ03B-RR-P2-02: relative -in in rerun mode + path masking in error JSON
        out = self.env.tmp / "leak_chk"
        sc = default_scenario(make_lattice_geom(), rc=1)
        r = self._run(self._argv(out, "--rerun-record", "--smoke-test", "--grammar-fixture"), scen=sc)
        self.assertNotEqual(r.returncode, 0)
        for p in (out / "fixture" / "grammar_fixture_result.json", out / "fixture_no_engpot" / "grammar_fixture_result.json"):
            self.assertTrue(p.is_file(), str(p))
            txt = p.read_text(encoding="utf-8")
            self.assertNotIn(str(self.env.tmp), txt, "must not leak absolute temp path")

    def test_mixed_engpot_resume_refused_and_truncated_json_reruns(self):
        # REQ03B-RR-P2-03: mixing engpot modes on resume must fail closed (rc=2)
        out = self.env.tmp / "mix_res"
        r1 = self._run(self._argv(out, "--rerun-record", "--smoke-test"))
        self.assertEqual(r1.returncode, 0, r1.stdout[-2000:] + r1.stderr[-2000:])
        # Simulate partial run: remove RERUN_DONE.json and one arm so resume runs with different engpot mode
        (out / "registered" / "RERUN_DONE.json").unlink()
        (out / "S101_Cbulk.json").unlink()
        r2 = self._run(self._argv(out, "--rerun-record", "--smoke-test", "--no-engpot"))
        self.assertEqual(r2.returncode, 2, r2.stdout + r2.stderr)
        self.assertIn("RERUN STOP code=resume_mode_mismatch", r2.stdout)
        # Truncated main JSON on same mode must NOT crash resume — must rerun that arm cleanly
        (out / "S101_Cmean_A1.json").write_text("{truncated", encoding="utf-8")
        r3 = self._run(self._argv(out, "--rerun-record", "--smoke-test"))
        self.assertEqual(r3.returncode, 0, r3.stdout[-2000:] + r3.stderr[-2000:])
        done = json.loads((out / "registered" / "RERUN_DONE.json").read_text())
        self.assertEqual(done["n_main_done"], 5)

    def test_dt_pin_check_records_fluct_comparison(self):
        # REQ03B-RR Q8(b): dt_pin_check records fluct_diff & fluct_bitwise_equal (report-only)
        out = self.env.tmp / "dt_fluct"
        r = self._run(self._argv(out, "--rerun-record", "--smoke-test"))
        self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-2000:])
        dtc = json.loads((out / "registered" / "dt_pin_check.json").read_text())
        self.assertIn("fluct_diff", dtc["flat_punch"])
        self.assertIn("fluct_bitwise_equal", dtc["flat_punch"])


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.argv = [a for a in sys.argv if a != "--selftest"]
    unittest.main(verbosity=1)
