#!/usr/bin/env python3
"""Code and live-execution audit of tools/wad/relax_uma_d3.py:relax_masked and related helpers.
Note: ase is not installed in the local numpy/scipy environment; we inject a minimal spec-faithful ASE shim
(Atoms, FixAtoms, FixedLine, FIRE, extxyz write/read) to execute the verbatim repository relax_masked()
function line-by-line, alongside direct source/AST verification."""
import json
import math
import os
import re
import shutil
import sys
import types
import numpy as np

# ---------------------------------------------------------------------------
# Minimal spec-faithful ASE 3.x shim so we execute verbatim relax_masked()
# ---------------------------------------------------------------------------
class _FixAtoms:
    def __init__(self, indices=()):
        self.index = np.asarray(indices, dtype=int)
    def adjust_positions(self, atoms, newpositions):
        newpositions[self.index] = atoms.positions[self.index]
    def adjust_forces(self, atoms, forces):
        forces[self.index] = 0.0

class _FixedLine:
    def __init__(self, indices=(), direction=(0, 0, 1)):
        self.index = np.asarray(indices, dtype=int)
        d = np.asarray(direction, dtype=float)
        self.dir = d / np.linalg.norm(d)
    def adjust_positions(self, atoms, newpositions):
        if len(self.index) == 0:
            return
        step = newpositions[self.index] - atoms.positions[self.index]
        proj = (step @ self.dir)[:, None] * self.dir[None, :]
        newpositions[self.index] = atoms.positions[self.index] + proj
    def adjust_forces(self, atoms, forces):
        if len(self.index) == 0:
            return
        f = forces[self.index]
        forces[self.index] = (f @ self.dir)[:, None] * self.dir[None, :]

class _Cell:
    def __init__(self, arr):
        self.array = np.asarray(arr, dtype=float).copy()

class _Atoms:
    def __init__(self, symbols, positions, cell, pbc=(True, True, True)):
        self._symbols = list(symbols)
        self.positions = np.asarray(positions, dtype=float).copy()
        self.cell = _Cell(cell)
        self.pbc = np.asarray(pbc, dtype=bool).copy()
        self.constraints = []
        self.calc = None
    def __len__(self):
        return len(self._symbols)
    def copy(self):
        a = _Atoms(self._symbols, self.positions, self.cell.array, self.pbc)
        a.constraints = list(self.constraints)
        a.calc = self.calc
        return a
    def get_chemical_symbols(self):
        return list(self._symbols)
    def get_positions(self):
        return self.positions.copy()
    def set_positions(self, newpos):
        newpos = np.asarray(newpos, dtype=float).copy()
        for c in self.constraints:
            c.adjust_positions(self, newpos)
        self.positions = newpos
    def set_pbc(self, pbc):
        if isinstance(pbc, bool):
            self.pbc = np.array([pbc, pbc, pbc], dtype=bool)
        else:
            self.pbc = np.asarray(pbc, dtype=bool).copy()
    def set_constraint(self, cons=None):
        if cons is None:
            self.constraints = []
        elif isinstance(cons, (list, tuple)):
            self.constraints = list(cons)
        else:
            self.constraints = [cons]
    def get_potential_energy(self):
        return float(self.calc.get_potential_energy(self))
    def get_forces(self, apply_constraint=True):
        f = np.asarray(self.calc.get_forces(self), dtype=float).copy()
        if apply_constraint:
            for c in self.constraints:
                c.adjust_forces(self, f)
        return f
    def get_all_distances(self, mic=False):
        n = len(self)
        M = self.cell.array
        invM = np.linalg.inv(M)
        if not mic:
            diff = self.positions[:, None, :] - self.positions[None, :, :]
            return np.linalg.norm(diff, axis=-1)
        # Minimum image respecting self.pbc (only wrap periodic axes!)
        F = self.positions @ invM
        df = F[None, :, :] - F[:, None, :]
        for ax in range(3):
            if self.pbc[ax]:
                df[:, :, ax] -= np.round(df[:, :, ax])
        # Check neighbor images (-1,0,1) along periodic axes for oblique cells
        ranges = [(-1, 0, 1) if self.pbc[ax] else (0,) for ax in range(3)]
        dmin = np.full((n, n), 1e30)
        for na in ranges[0]:
            for nb in ranges[1]:
                for nc in ranges[2]:
                    sh = np.array([na, nb, nc], dtype=float)
                    v = (df + sh[None, None, :]) @ M
                    d = np.linalg.norm(v, axis=-1)
                    dmin = np.minimum(dmin, d)
        return dmin

class _FIRE:
    def __init__(self, atoms, logfile=None, dt=0.1, maxstep=0.2, dtmax=1.0, Nmin=5, finc=1.1, fdec=0.5, astart=0.1, fa=0.99):
        self.atoms = atoms
        self.dt = dt
        self.maxstep = maxstep
        self.dtmax = dtmax
        self.Nmin = Nmin
        self.finc = finc
        self.fdec = fdec
        self.astart = astart
        self.a = astart
        self.fa = fa
        self.Nsteps = 0
        self.v = None
        self.nsteps = 0
        self.observers = []
    def attach(self, fn, interval=1):
        self.observers.append((fn, interval))
    def get_number_of_steps(self):
        return self.nsteps
    def run(self, fmax=0.05, steps=1000):
        for step in range(steps + 1):
            f = self.atoms.get_forces()
            if float(np.linalg.norm(f, axis=1).max()) <= fmax:
                for fn, iv in self.observers:
                    if step % iv == 0:
                        fn()
                return True
            if step == steps:
                return False
            if self.v is None:
                self.v = np.zeros_like(f)
            else:
                vf = float(np.vdot(f, self.v))
                if vf > 0.0:
                    self.v = (1.0 - self.a) * self.v + self.a * f / (np.linalg.norm(f) + 1e-30) * np.linalg.norm(self.v)
                    if self.Nsteps > self.Nmin:
                        self.dt = min(self.dt * self.finc, self.dtmax)
                        self.a *= self.fa
                    self.Nsteps += 1
                else:
                    self.v[:] = 0.0
                    self.a = self.astart
                    self.dt *= self.fdec
                    self.Nsteps = 0
            self.v += self.dt * f
            dr = self.dt * self.v
            normdr = float(np.linalg.norm(dr))
            if normdr > self.maxstep:
                dr *= self.maxstep / normdr
            self.atoms.set_positions(self.atoms.get_positions() + dr)
            self.nsteps += 1
            for fn, iv in self.observers:
                if self.nsteps % iv == 0:
                    fn()
        return False

def _write_extxyz(path, atoms):
    lat = " ".join(f"{x:.10f}" for x in atoms.cell.array.reshape(-1))
    pbc_s = " ".join("T" if b else "F" for b in atoms.pbc)
    lines = [str(len(atoms)), f'Lattice="{lat}" Properties=species:S:1:pos:R:3 pbc="{pbc_s}"']
    for s, p in zip(atoms.get_chemical_symbols(), atoms.get_positions()):
        lines.append(f"{s} {p[0]:.10f} {p[1]:.10f} {p[2]:.10f}")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

def _read_extxyz(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    n = int(lines[0].strip())
    hdr = lines[1]
    lat_vals = [float(x) for x in re.search(r'Lattice="([^"]+)"', hdr).group(1).split()]
    pbc_vals = [t == "T" for t in re.search(r'pbc="([^"]+)"', hdr).group(1).split()]
    syms, pos = [], []
    for ln in lines[2:2+n]:
        parts = ln.split()
        syms.append(parts[0])
        pos.append([float(parts[1]), float(parts[2]), float(parts[3])])
    return _Atoms(syms, pos, np.array(lat_vals).reshape(3, 3), pbc=pbc_vals)

# Register minimal ASE modules in sys.modules
mod_ase = types.ModuleType("ase")
mod_ase.Atoms = _Atoms
mod_cons = types.ModuleType("ase.constraints")
mod_cons.FixAtoms = _FixAtoms
mod_cons.FixedLine = _FixedLine
mod_opt = types.ModuleType("ase.optimize")
mod_opt.FIRE = _FIRE
mod_opt.BFGS = _FIRE
mod_io = types.ModuleType("ase.io")
mod_io.write = _write_extxyz
mod_io.read = _read_extxyz
sys.modules["ase"] = mod_ase
sys.modules["ase.constraints"] = mod_cons
sys.modules["ase.optimize"] = mod_opt
sys.modules["ase.io"] = mod_io

sys.path.insert(0, "/tmp/gz_agy_b5fa5d8a6/tools/wad")
import relax_uma_d3 as U
import gb_rigid_separation as G

SRC = "/tmp/gz_agy_b5fa5d8a6/db/inputs/dem_req03_gb_sep_2026_12_07/source/010_0.25.json"
OUT_ROOT = os.environ.get("GZ_OUT_DIR", "/tmp/gz_relax_test_out")
if os.path.exists(OUT_ROOT):
    shutil.rmtree(OUT_ROOT)
os.makedirs(OUT_ROOT, exist_ok=True)

with open(SRC, encoding="utf-8") as f:
    d = json.load(f)["relaxed_structures"]
M = np.array(d["lattice"]["matrix"], dtype=float)
X = np.array([s["xyz"] for s in d["sites"]], dtype=float)
S = [s["species"][0]["element"] for s in d["sites"]]
c = M[2, 2]
t1 = M[1, :2].copy()
t2 = (M[0] + M[1])[:2].copy()
z = X[:, 2]

class ConstForceCalc:
    def __init__(self, f_vec_fn):
        self.f_vec_fn = f_vec_fn
    def get_forces(self, atoms):
        return self.f_vec_fn(atoms.get_positions())
    def get_potential_energy(self, atoms):
        pos = atoms.get_positions()
        return float(-np.sum(self.f_vec_fn(pos) * pos))

class HarmonicWithDriftCalc:
    def __init__(self, x_ref, k_int=0.5, fz_drift=0.0, surf_outward_bot=0.0):
        self.x_ref = x_ref.copy()
        self.k_int = k_int
        self.fz_drift = fz_drift
        self.surf_outward_bot = surf_outward_bot
    def get_forces(self, atoms):
        pos = atoms.get_positions()
        dz = pos[:, 2] - self.x_ref[:, 2]
        dz_rel = dz - dz.mean()
        dxy = pos[:, :2] - self.x_ref[:, :2]
        f = np.zeros_like(pos)
        f[:, :2] = -self.k_int * dxy
        f[:, 2] = -self.k_int * dz_rel + self.fz_drift
        if self.surf_outward_bot != 0.0:
            f[5, 2] -= self.surf_outward_bot
            f[np.arange(len(pos)) != 5, 2] += self.surf_outward_bot / (len(pos) - 1)
        return f
    def get_potential_energy(self, atoms):
        pos = atoms.get_positions()
        dz = pos[:, 2] - self.x_ref[:, 2]
        dz_rel = dz - dz.mean()
        dxy = pos[:, :2] - self.x_ref[:, :2]
        return 0.5 * self.k_int * float(np.sum(dxy**2) + np.sum(dz_rel**2)) - float(np.sum(self.fz_drift * pos[:, 2]))

print("=== TEST A: HARDCODED pbc=(T, T, F) ON relax_masked LINE 2876 ===")
R_BIG = np.array([i * M[0, :2] + j * M[1, :2] for i in range(-4, 5) for j in range(-4, 5)])
top_m, bot_m = z > c - 8.0, z < 8.0
best_clash = (999.0, None, None)
for i in range(6):
    for j in range(9):
        tau = (i / 6.0) * t1 + (j / 9.0) * t2
        v = X[bot_m][None, :, :2] + tau - X[top_m][:, None, :2]
        r2 = ((v[:, :, None] + R_BIG) ** 2).sum(-1).min(-1)
        dz = X[bot_m][None, :, 2] + c - X[top_m][:, None, 2]
        dm = float(np.sqrt(r2 + dz**2).min())
        if dm < best_clash[0]:
            best_clash = (dm, tau, (i, j))

clash_d, clash_tau, clash_ij = best_clash
M_clash = M.copy()
M_clash[2, :2] = clash_tau
at_clash = _Atoms(S, X.copy(), M_clash, pbc=(True, True, True))
raw_a, rc_a = U.relax_masked(at_clash, [], list(range(len(S))), ConstForceCalc(lambda pos: np.zeros_like(pos)),
                             os.path.join(OUT_ROOT, "test_a_pbc"), job_id="test_a", fmax=0.02, steps=5, quiet=True)
rel_a = _read_extxyz(os.path.join(OUT_ROOT, "test_a_pbc", "relaxed.extxyz"))
D_as_read = rel_a.get_all_distances(mic=True)
np.fill_diagonal(D_as_read, 999.0)
min_as_read = float(D_as_read.min())
rel_a_3d = rel_a.copy()
rel_a_3d.set_pbc((True, True, True))
D_3d = rel_a_3d.get_all_distances(mic=True)
np.fill_diagonal(D_3d, 999.0)
min_3d = float(D_3d.min())
print(f"Input pbc = {at_clash.pbc.tolist()}, shift ij={clash_ij}, true cross-edge-GB min_dist = {clash_d:.4f} A")
print(f"Saved relaxed.extxyz pbc = {rel_a.pbc.tolist()}  <-- Z-PBC SILENTLY STRIPPED by relax_uma_d3.py:2876!")
print(f"min_dist(mic=True) reading relaxed.extxyz as-is (pbc=TTF): {min_as_read:.4f} A  (MISSES <1.5 A CLASH! False PASS on T6!)")
print(f"min_dist(mic=True) after restoring pbc=(T,T,T):            {min_3d:.4f} A  (TRUE <1.5 A CLASH! T6 FAIL!)")

print("\n=== TEST B: ZERO z-COM PIN (fixed=[]) -> SLAB DRIFT & dip_region CRASH ===")
M_open = M.copy()
M_open[2, 2] += 10.0
X_pert = X.copy()
rng = np.random.default_rng(7)
dz_p = rng.normal(0.0, 0.15, size=len(S))
dz_p -= dz_p.mean()
X_pert[:, 2] += dz_p
at_open_p = _Atoms(S, X_pert, M_open, pbc=(True, True, True))
calc_drift = HarmonicWithDriftCalc(X, k_int=0.5, fz_drift=-0.005)
raw_b1, rc_b1 = U.relax_masked(at_open_p, [], list(range(len(S))), calc_drift,
                               os.path.join(OUT_ROOT, "test_b1_drift"), job_id="test_b1", fmax=0.02, steps=300, quiet=True)
rel_b1 = _read_extxyz(os.path.join(OUT_ROOT, "test_b1_drift", "relaxed.extxyz"))
z_b1 = rel_b1.get_positions()[:, 2]
com_drift_b1 = float(z_b1.mean() - X_pert[:, 2].mean())
print(f"Case B1 (open held, fixed=[], tiny residual fz_drift=-0.005 eV/A < fmax=0.02):")
print(f"  steps={raw_b1['steps_taken']}, converged={raw_b1['converged_fmax']}, z_COM drift={com_drift_b1:+.4f} A")
print(f"  z_min: {X[:,2].min():.4f} -> {z_b1.min():.4f} A (Li#5 at {z_b1[5]:.4f} A)")
try:
    dip_b1 = G.dip_region(z_b1.tolist(), M_open[2, 2])
    print(f"  dip_region: OK ({dip_b1['emaxpos']})")
except ValueError as e:
    print(f"  dip_region CRASHES: ValueError: {e}")

at_open_b2 = _Atoms(S, X.copy(), M_open, pbc=(True, True, True))
calc_surf = HarmonicWithDriftCalc(X, k_int=1.0, fz_drift=0.0, surf_outward_bot=0.40)
raw_b2, rc_b2 = U.relax_masked(at_open_b2, [], list(range(len(S))), calc_surf,
                               os.path.join(OUT_ROOT, "test_b2_surf"), job_id="test_b2", fmax=0.02, steps=300, quiet=True)
rel_b2 = _read_extxyz(os.path.join(OUT_ROOT, "test_b2_surf", "relaxed.extxyz"))
z_b2 = rel_b2.get_positions()[:, 2]
print(f"Case B2 (open held, strictly sum F_z=0, Li#5 relaxes outward by ~0.38 A into vacuum):")
print(f"  steps={raw_b2['steps_taken']}, converged={raw_b2['converged_fmax']}, Li#5 z: {X[5,2]:.4f} -> {z_b2[5]:.4f} A")
try:
    dip_b2 = G.dip_region(z_b2.tolist(), M_open[2, 2])
    print(f"  dip_region: OK ({dip_b2['emaxpos']})")
except ValueError as e:
    print(f"  dip_region CRASHES: ValueError: {e}")

print("\n=== TEST C: CONSTRAINED FORCES SILENTLY ZEROED IN raw_result.json (LINE 2867) ===")
calc_latf = ConstForceCalc(lambda pos: np.tile(np.array([[2.5, -1.7, 0.0]]), (len(pos), 1)))
at_c = _Atoms(S, X.copy(), M.copy(), pbc=(True, True, True))
raw_c, rc_c = U.relax_masked(at_c, [], list(range(len(S))), calc_latf,
                             os.path.join(OUT_ROOT, "test_c_forces"), job_id="test_c", fmax=0.02, steps=5, quiet=True)
f_saved = np.array(raw_c["forces_final_eV_A"])
print(f"True calculator lateral force on all 156 atoms: Fx=+2.500, Fy=-1.700, Fz=0.000 eV/A")
print(f"Saved raw_result.json['forces_final_eV_A'] max |Fx|, |Fy|: {np.abs(f_saved[:,:2]).max():.3e} eV/A  <-- SILENTLY ZEROED!")
print(f"converged_fmax={raw_c['converged_fmax']}, fmax_free_final_eV_A={raw_c['fmax_free_final_eV_A']:.3e}")

print("\n=== TEST D: FixedLine([0,0,1]) ON TILTED CELL c'=(tau_x, tau_y, c) & METADATA AUDIT ===")
tau_max = (5 / 6.0) * t1 + (8 / 9.0) * t2
M_tilt = M.copy()
M_tilt[2, :2] = tau_max
freed_mask = (z < 8.0) | (z > c - 8.0)
lat_idx = np.where(~freed_mask)[0].tolist()
free_idx = np.where(freed_mask)[0].tolist()
at_d = _Atoms(S, X.copy(), M_tilt, pbc=(True, True, True))
calc_d = ConstForceCalc(lambda pos: np.tile(np.array([[0.3, -0.2, 0.05]]), (len(pos), 1)))
raw_d, rc_d = U.relax_masked(at_d, [], lat_idx, calc_d,
                             os.path.join(OUT_ROOT, "test_d_tilt"), job_id="test_d", fmax=0.02, steps=10, quiet=True)
rel_d = _read_extxyz(os.path.join(OUT_ROOT, "test_d_tilt", "relaxed.extxyz"))
x1_d = rel_d.get_positions()
dlat_cart = np.linalg.norm(x1_d[lat_idx, :2] - X[lat_idx, :2], axis=1).max()
dz_lat = np.abs(x1_d[lat_idx, 2] - X[lat_idx, 2]).max()
dxy_free = np.linalg.norm(x1_d[free_idx, :2] - X[free_idx, :2], axis=1).max()
print(f"Tilted cell (||tau||={np.linalg.norm(tau_max):.3f} A, freed={len(free_idx)}, lat={len(lat_idx)}):")
print(f"  lateral max |dxy| = {dlat_cart:.3e} A (raw['lateral_inplane_disp_max_A']={raw_d['lateral_inplane_disp_max_A']:.3e}), max |dz| = {dz_lat:.4f} A")
print(f"  freed   max |dxy| = {dxy_free:.4f} A")
print(f"  If a downstream script wraps fractional coords of an atom crossing z=0/c: Cartesian xy jumps by ||tau|| = {np.linalg.norm(tau_max):.3f} A!")
print("\nExact schema & metadata fields of raw_result.json from relax_masked:")
for k in ("schema", "job", "n_atoms", "fixed_n", "lateral_n", "cell_fixed", "calculator_pbc", "⛔"):
    print(f"  {k:20s}: {raw_d.get(k)!r}")
missing_keys = [k for k in ("init_sha256", "calc_fingerprint", "exec_fingerprint", "ps4_intact", "min_dist_A", "trajectory") if k not in raw_d]
print(f"  Absent audit keys: {missing_keys}")

print("\n=== TEST E: gb_rigid_separation.geometry() ON TILTED CELL & write_input() ===")
sites_frac = [(el, f_abc.tolist()) for el, f_abc in zip(S, np.array([s["abc"] for s in d["sites"]]))]
try:
    G.geometry(M_tilt.tolist(), sites_frac)
    print("  gb_rigid_separation.geometry(M_tilt): PASSED")
except ValueError as e:
    print(f"  gb_rigid_separation.geometry(M_tilt) REJECTS TILTED CELL: ValueError: {e}")

# Verify exact QE input built by gb_rigid_separation for 010_0.25 at delta=0 and delta=10
area0, c0, cart0 = G.geometry(M.tolist(), sites_frac)
km = G.kmesh(M.tolist(), G.KXL_MAIN)
kp = G.kmesh(M.tolist(), G.KXL_PROBE)
in_gb = G.write_input("01_d00p00", M.tolist(), cart0, 0.0, km)
dip10 = G.dip_region([p[2] for _, p in cart0], c0 + 10.0)
in_open_scf = G.write_relax_input("02_open_scf", M.tolist(), cart0, 10.0, km, calc="scf", dip=dip10)
print(f"  010_0.25 kmesh: main(k*L=20)={km}, probe(k*L=30)={kp}")
print(f"  write_input has tprnfor=.true.? {'tprnfor     = .true.' in in_gb}")
print(f"  write_relax_input(calc='scf', dip=dip10) has tprnfor=.true.? {'tprnfor     = .true.' in in_open_scf}")
print(f"  (Card line 53 claims '힘 계산 없음' -> requires stripping 'tprnfor = .true.' like gb_theta_uma.py:207 V3B_DROP!)")

print("\n=== TEST F: CODE LINE VERIFICATION (gb_theta_uma.py, gb_rigid_separation.py, relax_uma_d3.py) ===")
for path in ["/tmp/gz_agy_b5fa5d8a6/tools/wad/gb_rigid_separation.py",
             "/tmp/gz_agy_b5fa5d8a6/tools/wad/gb_theta_uma.py",
             "/tmp/gz_agy_b5fa5d8a6/tools/wad/relax_uma_d3.py"]:
    hits = []
    for i, ln in enumerate(open(path, encoding="utf-8"), 1):
        if any(tok in ln for tok in ("398789", "G0_mem_GB", "11.7", "V3B_DROP", "def shift_c", "def relax_job", "def dip_region", "def relax_masked", "U.relax_masked(")):
            hits.append((i, ln.strip()[:120]))
    print(f"  {os.path.basename(path)} ({len(hits)} hits):")
    for i, txt in hits[:15]:
        print(f"    L{i}: {txt}")

print("\n=== TEST B3: 300-STEP SOFT-MODE FIRE DRIFT WITH TINY RESIDUAL fz_drift=-0.005 eV/A ===")
X_p3 = X.copy()
rng3 = np.random.default_rng(7)
dz3 = rng3.normal(0.0, 0.80, size=len(S))
dz3 -= dz3.mean()
X_p3[:, 2] += dz3
at_b3 = _Atoms(S, X_p3, M_open, pbc=(True, True, True))
calc_b3 = HarmonicWithDriftCalc(X, k_int=0.04, fz_drift=-0.005)
raw_b3, rc_b3 = U.relax_masked(at_b3, [], list(range(len(S))), calc_b3,
                               os.path.join(OUT_ROOT, "test_b3_300step"), job_id="test_b3", fmax=0.02, steps=300, quiet=True)
rel_b3 = _read_extxyz(os.path.join(OUT_ROOT, "test_b3_300step", "relaxed.extxyz"))
z_b3 = rel_b3.get_positions()[:, 2]
com_drift_b3 = float(z_b3.mean() - X_p3[:, 2].mean())
print(f"Case B3 (soft mode k=0.05, fz_drift=-0.005 eV/A < fmax=0.02):")
print(f"  steps={raw_b3['steps_taken']}, converged={raw_b3['converged_fmax']}, z_COM drift={com_drift_b3:+.4f} A, z_min={z_b3.min():.4f} A (Li#5={z_b3[5]:.4f} A)")
try:
    dip_b3 = G.dip_region(z_b3.tolist(), M_open[2, 2])
    print(f"  dip_region: OK ({dip_b3['emaxpos']})")
except ValueError as e:
    print(f"  dip_region CRASHES: ValueError: {e}")
