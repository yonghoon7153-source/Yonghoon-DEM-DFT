"""Cut a small bed in two, press the parts on their own, put them together, press once more: against the same bed pressed in one piece.
DEVELOPMENT_DATA_ONLY, physics_result false, 2026-12-28.  What is asked and how it is read (written before the runs): README.md beside this file.

  python seam.py whole|low|high OUT    spheres brought together until they touch, then pressed to 300 MPa and held, every grain with its own velocity field: the whole bed, its lower
                                       three quarters, its upper three quarters (parts of the solid volume)
  python seam.py low0|high0 OUT        the same with the lower and the upper half only: no overlap
  python seam.py join MODE OUT [0]     lower half out of `low`, upper half out of `high` (0: out of `low0` and `high0`), one set on the other, to 300 MPa and the hold.  MODE:
                                       own    every grain its own field
                                       block  every active-material grain its own field, the electrolyte of each half one field
                                       one    every active-material grain its own field, all electrolyte one field
  python seam.py again MODE OUT [0]    the joined bed after its hold, pressed to 300 MPa and held once more (12-29: in `join` the lid stands at 300 MPa in the first frame, because the
                                       upper half brings its stress along, and the bed then sinks away from it to about 90 MPa: what `join` leaves is a settled bed, not a pressed one)
  python seam.py again whole OUT       the bed pressed in one piece, pressed once more in the same way: what a second press does by itself, without any seam
  python seam.py late one OUT          (12-30) `again_own` as it is at the end of its loading, every grain with its own field up to there; only now all electrolyte one field, to 300 MPa
                                       and the hold: the seam and the merging in one run, the merging where it did no harm without a seam
  python seam.py read OUT              the table and the misfit of the grains that both parts have
  python seam.py test                  known answers (a minute)

A run ends on SIGTERM with its state saved; the same command goes on from there.  Points, grain numbers and strain are carried over as they are: a part is a choice of grains,
never a cut through one.  SEAM_CELLS=8 in the environment: 8 cells per electrolyte diameter instead of 6 (the same spheres, the same cut).
SEAM_SEED=202: another packing (12-31)."""
from dataclasses import replace
import json
import math
import os
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import suyoung_3d_engine_v2 as E  # noqa: E402

BED = dict(cells_per_d_se=int(os.environ.get("SEAM_CELLS", "6")), seed=int(os.environ.get("SEAM_SEED", "101")), lx_um=4.0, ly_um=4.0, lz_um=22.0, d_am_um=2.0, d_se_um=1.0, n_am_target=16)
MU, YIELD_GPA = 0.5, 0.43                  # all pairs of grains; electrolyte (stage 3 on the screen, still preliminary)
PROGRAM = dict(target_gpa=0.30, platen_mach=0.0025, slow_at=0.75, slow_factor=0.5, hold_steps=400, stop_after="hold")
DAMP_HOLD = 0.05
RULES = dict(touch_rule="local_gap", wall_touch_rule="local_gap", list_fraction=1.5)


def apart(c, r, lx, ly, h, tol, rounds=20000):
    """Push spheres that overlap apart, between two flat walls and with periodic sides, until none overlaps by more than tol.  None: they cannot give way any more."""
    i, j = np.triu_indices(len(r), 1)
    c, side, sum_r = c.copy(), np.array([lx, ly, np.inf]), r[i] + r[j]
    for _ in range(rounds):
        d = c[j] - c[i]
        d[:, :2] -= side[:2] * np.round(d[:, :2] / side[:2])
        s = np.linalg.norm(d, axis=1)
        o = sum_r - s
        k = np.flatnonzero(o > 0.0)
        worst = max(o.max(), (r - c[:, 2]).max(), (c[:, 2] + r - h).max())
        if worst <= tol:
            return c
        move, n = np.zeros_like(c), np.zeros(len(r))
        q = (0.5 * o[k] / s[k])[:, None] * d[k]
        for ids, sign in ((i[k], -1.0), (j[k], 1.0)):
            np.add.at(move, ids, sign * q)
            np.add.at(n, ids, 1.0)
        c += 1.6 * move / np.maximum(1.0, n)[:, None]
        c[:, 2] = np.clip(c[:, 2], r, h - r)
    return None


def brought_together(c, r, lx, ly, h, tol=0.002, step=0.02, last=0.0005):
    """The height is lowered a little at a time; a step after which the spheres cannot be brought apart is taken back and halved."""
    while step >= last:
        lower = h * (1.0 - step)
        q = c.copy()
        q[:, 2] = r + (c[:, 2] - r) * (lower - 2 * r) / (h - 2 * r)
        q = apart(q, r, lx, ly, lower, tol)
        if q is None:
            step *= 0.5
        else:
            c, h = q, lower
    return c, h


def jammed(**other):
    """The bed all runs start from: the old program's loose packing, its spheres brought together until they touch (in the real use DEM does this), nothing pressed yet."""
    k = {**BED, **other}
    lx, ly = k["lx_um"], k["ly_um"]
    st = E.old.prepare_shifted_3way_initial_state(am_model="full_mpm", am_wt_frac=0.80, dens_gen="lab20261014", **k)
    c = np.vstack([st["am_c_box_init"] * lx, st["pack"]["se_centers_um"] + np.array([0.0, 0.0, st["z_floor_box"] * lx])])
    c[:, 2] -= st["z_floor_box"] * lx
    r = np.concatenate([st["am_r_box"] * lx, st["pack"]["se_radii_um"]])
    c, h = brought_together(c, r, lx, ly, max(k["lz_um"], (c[:, 2] + r).max()))
    bodies = [E.Sphere(tuple(q), float(s), 0 if i < st["n_am"] else 1) for i, (q, s) in enumerate(zip(c, r))]
    bed = E.bed_from_bodies(bodies, materials=(E.material_am(), E.material_se(22.06, 0.36, YIELD_GPA)), friction=[[MU, MU], [MU, MU]], box_um=(lx, ly, h), cells_per_um=k["cells_per_d_se"] / k["d_se_um"],
                            lid_um=h)
    bed.info.update(n_am=int(st["n_am"]), n_se=int(st["n_se"]), seed=int(k["seed"]), cells_per_d_se=int(k["cells_per_d_se"]), d_se_um=float(k["d_se_um"]), dens_gen="lab20261014",
                    height_um=float(h), porosity_start=1.0 - bed.solid_volume() / (bed.area * (bed.z_lid0 - bed.z_floor)))
    return bed


# --- choosing grains ------------------------------------------------------------------------------------------------------------------------------------------

def heights(x, body, n):
    """Mean height of the points of every grain."""
    return np.bincount(body, x[:, 2], n) / np.bincount(body, minlength=n)


def order_by_height(bed, z):
    """Part of the solid volume that lies in lower grains, to the middle of each grain (0 .. 1)."""
    vol = np.bincount(bed.body, minlength=len(z)) * bed.body_pvol
    by = np.argsort(z, kind="stable")
    at = np.empty(len(z))
    at[by] = (np.cumsum(vol[by]) - 0.5 * vol[by]) / vol.sum()
    return at


PARTS = dict(whole=(0.0, 1.0), low=(0.0, 0.75), high=(0.25, 1.0), low0=(0.0, 0.5), high0=(0.5, 1.0))


def chosen(at, part):
    lo, hi = PARTS[part]
    return np.flatnonzero((at >= lo) & (at < hi) if hi < 1.0 else at >= lo)


def part_of(bed, keep):
    """These grains as a bed of their own: the same points, moved down by whole cells so that they stand on the floor, the lid on their highest point (or where it was)."""
    p, m, new = np.isin(bed.body, keep), np.isin(bed.mbody, keep), np.full(len(bed.body_material), -1, dtype=np.int32)
    new[keep] = np.arange(len(keep))
    down = max(0, int(math.floor(min(bed.x[p][:, 2].min(), bed.mx[m][:, 2].min()) / bed.dx + 1e-9)) - bed.k_floor)
    by = np.array([0.0, 0.0, down * bed.dx])
    lid = min(bed.z_lid0, bed.mx[m][:, 2].max() + 0.25 * bed.dx) - down * bed.dx
    return replace(bed, x=(bed.x[p] - by).astype(bed.x.dtype), v=bed.v[p], C=bed.C[p], body=new[bed.body[p]], body_material=bed.body_material[keep], body_pvol=bed.body_pvol[keep],
                   body_accel=bed.body_accel[keep], body_curvature=bed.body_curvature[keep], mx=(bed.mx[m] - by).astype(bed.mx.dtype), mbody=new[bed.mbody[m]], marea=bed.marea[m],
                   z_lid0=lid, nz=bed.nz - down, info=dict(bed.info, kind="part", grains=[int(q) for q in keep]))


def picked(bed, keep, st):
    """Points and surface points of these grains out of a state of the bed (order as in part_of)."""
    p, m = np.isin(bed.body, keep), np.isin(bed.mbody, keep)
    return dict(x=st["x"][p], F=st["F"][p], mx=st["mx"][m])


# --- setting one part on the other ----------------------------------------------------------------------------------------------------------------------------

def centre(bed, x, b):
    q = x[bed.body == b].astype(np.float64)
    c = np.array([0.0, 0.0, q[:, 2].mean()])
    for a, side in ((0, 1.0), (1, bed.area)):
        t = 2.0 * math.pi * q[:, a] / side
        c[a] = side / (2.0 * math.pi) * math.atan2(np.sin(t).mean(), np.cos(t).mean())
        d = q[:, a] - c[a]
        c[a] += (d - side * np.round(d / side)).mean()
    return c


def folded(d, area):
    d = np.array(d, dtype=np.float64)
    d[..., 0] -= np.round(d[..., 0])
    d[..., 1] -= area * np.round(d[..., 1] / area)
    return d


def filled(x, dx, area, z0, nz):
    """Which half cells hold material (a point stands for a cube of half a cell)."""
    h = 0.5 * dx
    n = (int(round(1.0 / h)), int(round(area / h)), nz)
    i = np.floor(np.column_stack([x[:, 0] % 1.0, x[:, 1] % area, x[:, 2] - z0]) / h).astype(int)
    i = i[(i[:, 2] >= 0) & (i[:, 2] < nz)]
    g = np.zeros(n, dtype=bool)
    g[i[:, 0] % n[0], i[:, 1] % n[1], i[:, 2]] = True
    return g


def both(low, high, dx, area):
    """Volume in which material of both parts lies (box units)."""
    z0, z1 = high[:, 2].min() - 1.25 * dx, low[:, 2].max() + dx                    # the lowest point of the upper part in the middle of its half cell
    if z1 <= z0:
        return 0.0
    nz = int(math.ceil((z1 - z0) / (0.5 * dx)))
    return float(np.count_nonzero(filled(low, dx, area, z0, nz) & filled(high, dx, area, z0, nz)) * (0.5 * dx) ** 3)


# --- running --------------------------------------------------------------------------------------------------------------------------------------------------

def share_electrolyte(half):
    """One field per grain of active material; the electrolyte grains of one half (half: 0 or 1 per grain; None: of the whole bed) share one."""
    begin0 = E.Engine._begin

    def begin(self):
        self.own_colour = True                                                      # nothing is painted anew
        begin0(self)
        am = self.bed.body_material == 0
        field = np.where(am, np.cumsum(am) - 1, self.first_colour[1] + (0 if half is None else np.asarray(half)))
        self.b_colour.from_numpy(field.astype(np.int32))
        print(f"{len(np.unique(field))} velocity fields for {len(field)} grains", flush=True)
    E.Engine._begin = begin


def write_state(path, bed, options, st, z_lid, came_from):
    """A state at rest from which run_bed goes on with a fresh lid program.  The energy account starts at zero and does not know the strain energy brought along."""
    pr = PROGRAM
    sim = E.Engine(bed, **options)
    now = sim.state()
    now.update(x=st["x"], F=st["F"], mx=st["mx"], v=np.zeros_like(now["v"]), C=np.zeros_like(now["C"]))
    now["host"] = np.array([z_lid, 0, 0.0, 0, 0.0])
    sim.set_state(now)
    if not sim.own_colour:
        sim.recolour()
    clk = E.clock(bed, platen_mach=pr["platen_mach"], hold_steps=pr["hold_steps"])
    sch = E.LidSchedule(target_gpa=pr["target_gpa"], v_wall=clk["v_wall"], dt=sim.dt, z_lid0=bed.z_lid0, z_floor=bed.z_floor, dx=bed.dx, solid_volume=bed.solid_volume(), box_area=bed.area,
                        hold_steps=clk["hold_steps_eff"], max_unload_steps=clk["max_unload_steps_eff"], detach_confirm_steps=clk["detach_confirm_steps_target"],
                        detach_rest_steps=clk["detach_extra_steps_target"], slow_at=pr["slow_at"], slow_factor=pr["slow_factor"], stop_after=pr["stop_after"])
    program = dict(target_gpa=float(pr["target_gpa"]), platen_mach=float(pr["platen_mach"]), hold_steps=int(pr["hold_steps"]), **{k: sch.p[k] for k in E.LID_PROGRAM},
                   damp_load=0.0, damp_hold=DAMP_HOLD, damp_unload=None)
    history = [dict(part=1, run=came_from, id=f"from-{Path(path).stem}"[:40], frames="none", status="OK", exit_code=0, go_on_from=None, first_step=0, last_step=0, used_to_step=0)]
    sim.save(path, program=program, whole=True, schedule=np.array(json.dumps(sch.dump())), history=np.array(json.dumps(history)))


def last_state(out, name, phase=None):
    """The state from which the run goes on (its receipt knows); phase: only when that phase is over."""
    rec = Path(out) / f"{name}.json"
    if not rec.is_file():
        return None
    d = json.loads(rec.read_text())
    ended = (d["parts"][-1].get("schedule") or {}).get("ended")
    if phase is not None and ended != phase:
        raise SystemExit(f"{name}: not finished yet ({d['status']})")
    return None if d["go_on_from"] is None else Path(out) / d["go_on_from"]


def end_of_load(out, name):
    """The state a run left at the end of its last loading."""
    f = sorted(Path(out).glob(f"{name}.part*.state_end_load.npz"), key=lambda q: int(q.name.split(".part")[1].split(".")[0]))
    if not f:
        raise SystemExit(f"{name}: no end of loading")
    return f[-1]


def load(path):
    with np.load(path, allow_pickle=False) as q:
        return {k: q[k] for k in ("x", "F", "mx", "host")}


def press(bed, out, name, options, first_state=None, max_frames=None):
    """Go on from what this run left behind, or from first_state, or from the bed as it is."""
    old_one, pr = last_state(out, name), PROGRAM
    d = json.loads((Path(out) / f"{name}.json").read_text()) if old_one is not None else None
    if d is not None and d["status"] == "OK":
        print(f"{name}: finished")
        return 0
    r = E.run_bed(bed, out, name=name, target_gpa=pr["target_gpa"], platen_mach=pr["platen_mach"], stop_after=pr["stop_after"], hold_steps=pr["hold_steps"], damp_hold=DAMP_HOLD,
                  slow_at=pr["slow_at"], slow_factor=pr["slow_factor"], state_every_steps=5000, resume=old_one or first_state, engine_options=options, max_frames=max_frames)
    print(json.dumps({k: r["parts"][-1].get(k) for k in ("run", "part", "status", "go_on_from", "schedule", "wall_s", "s_per_step")}), flush=True)
    return r["exit_code"]


def places(bed):
    """Where every grain lies before it is pressed: part of the solid volume below its middle."""
    return order_by_height(bed, heights(bed.x, bed.body, len(bed.body_material)))


def joined(bed, out, at, part_low="low", part_high="high"):
    """Lower half as it lies in one part, upper half as it lies in the other, moved so that the grains near the cut that both parts have fit best, then up until the two halves
    share no more room than the same cut does inside a part (points of grains that touch lie in common half cells there too)."""
    dx, area = bed.dx, bed.area
    kl, kh = chosen(at, part_low), chosen(at, part_high)
    sl, sh = load(last_state(out, part_low, "hold")), load(last_state(out, part_high, "hold"))
    bl, bh = part_of(bed, kl), part_of(bed, kh)
    low, high = np.flatnonzero(at < 0.5), np.flatnonzero(at >= 0.5)
    common = np.intersect1d(kl, kh)
    cl = {b: centre(bl, sl["x"], i) for i, b in enumerate(kl)}
    ch = {b: centre(bh, sh["x"], i) for i, b in enumerate(kh)}
    note = dict(low=[int(q) for q in low], high=[int(q) for q in high], common=[int(q) for q in common])
    if len(common):
        near = common[np.abs(at[common] - 0.5) <= 0.125]
        d = folded([ch[b] - cl[b] for b in near], area)
        shift = -d.mean(0)
    else:
        shift = np.array([0.0, 0.0, sl["mx"][:, 2].max() - sh["mx"][:, 2].min()])
    pl, ph = picked(bl, np.flatnonzero(np.isin(kl, low)), sl), picked(bh, np.flatnonzero(np.isin(kh, high)), sh)
    for a in (ph["x"], ph["mx"]):
        a += shift
    inside = [both(q["x"][np.isin(b.body, np.flatnonzero(np.isin(k, low)))], q["x"][np.isin(b.body, np.flatnonzero(np.isin(k, high)))], dx, area) for k, b, q in ((kl, bl, sl), (kh, bh, sh))] if len(common) else []     # parts without overlap do not hold the cut
    limit = max(inside) if len(common) else 0.02 * area * dx                       # without common grains: 2 % of one layer of cells, the grain of the counting
    fit = both(pl["x"], ph["x"], dx, area)
    step, up, room = 0.125 * dx, 0.0, []
    while True:
        v = both(pl["x"], ph["x"] + np.array([0.0, 0.0, up]), dx, area)
        room.append([round(up / dx, 3), v / (area * dx)])
        if v <= limit:
            break
        up += step
    for a in (ph["x"], ph["mx"]):
        a[:, 2] += up
        a[:, 0] %= 1.0
        a[:, 1] %= area
    x, F, mx = np.empty((len(bed.x), 3)), np.empty((len(bed.x), 3, 3), np.float32), np.empty((len(bed.mx), 3))
    for ids, q in ((low, pl), (high, ph)):
        p, m = np.isin(bed.body, ids), np.isin(bed.mbody, ids)
        x[p], F[p], mx[m] = q["x"], q["F"], q["mx"]
    note.update(shift_cells=[float(q / dx) for q in shift], raised_cells=up / dx, shared_room_at_best_fit_cells=fit / (area * dx), shared_room_of_the_cut_inside_a_part_cells=[q / (area * dx) for q in inside], shared_room=room)
    return dict(x=x, F=F, mx=mx), float(sh["host"][0]) + shift[2] + up, note


# --- reading --------------------------------------------------------------------------------------------------------------------------------------------------

def frames(out, name):
    return [json.loads(q) for f in sorted(Path(out).glob(f"{name}.part*.frames.jsonl")) for q in open(f)]


def layers(bed, x, F, z_lid, n=12):
    """Solid part of n equal layers between floor and lid (a point counts with the volume it has now)."""
    vol = bed.body_pvol[bed.body] * np.linalg.det(F.astype(np.float64) + np.eye(3))
    h = z_lid - bed.z_floor
    i = np.clip(((x[:, 2] - bed.z_floor) / h * n).astype(int), 0, n - 1)
    return np.bincount(i, vol, n) / (bed.area * h / n)


def read(out):
    bed = jammed()
    at = places(bed)
    um = bed.lx_um
    print(f"{'run':12s} {'phase':>5s} {'lid GPa':>8s} {'porosity %':>10s} {'height um':>9s} {'AM share':>8s}")
    for name in ("whole", "low", "high", "low0", "high0", "join_own", "join_block", "join_one", "again_whole", "again_own", "again_block", "again_one", "late_one", "join0_own", "join0_block", "join0_one", "again0_one"):
        r = frames(out, name)
        if r:
            e = r[-1]
            print(f"{name:12s} {e['phase']:>5s} {e['p_lid_gpa']:8.4f} {100 * e['porosity']:10.2f} {e['lid_height_um']:9.4f} {e['am_share_inside'] if e['am_share_inside'] is None else round(e['am_share_inside'], 3)!s:>8s}")
    try:
        kl, kh = chosen(at, "low"), chosen(at, "high")
        sl, sh = load(last_state(out, "low", "hold")), load(last_state(out, "high", "hold"))
    except (SystemExit, TypeError):
        return
    common = np.intersect1d(kl, kh)
    bl, bh = part_of(bed, kl), part_of(bed, kh)
    d = folded([centre(bh, sh["x"], list(kh).index(b)) - centre(bl, sl["x"], list(kl).index(b)) for b in common], bed.area)
    near = np.abs(at[common] - 0.5) <= 0.125
    d -= d[near].mean(0)
    print("\nmisfit of the grains that both parts have, um (after the best shift of the grains near the cut)\n grain kind  volume below    dx      dy      dz")
    for b, q in sorted(zip(common, d), key=lambda w: at[w[0]]):
        print(f"{b:6d} {bed.materials[bed.body_material[b]].name:>4s} {at[b]:10.3f}   " + " ".join(f"{v * um:7.3f}" for v in q))
    for what, m in (("near the cut", near), ("all", np.ones(len(common), bool))):
        print(f"{what}: {m.sum()} grains, rms sideways {um * math.sqrt((d[m][:, :2] ** 2).sum(1).mean()):.3f} um, rms up {um * math.sqrt((d[m][:, 2] ** 2).mean()):.3f} um")
    for name in ("whole", "join_own", "join_block", "join_one", "again_whole", "again_own", "again_block", "again_one", "late_one", "join0_one", "again0_one"):
        f = Path(out) / f"{name}.json"
        if f.is_file() and json.loads(f.read_text())["status"] == "OK":
            s = load(last_state(out, name))
            print(f"{name:12s} solid part of 12 layers from the floor: " + " ".join(f"{q:.3f}" for q in layers(bed, s["x"], s["F"], float(s["host"][0]))))


# --- known answers ----------------------------------------------------------------------------------------------------------------------------------------------

def test():
    import tempfile
    E.start("cpu", 1)
    two = np.array([[0.3, 1.0, 0.5], [3.9, 1.0, 0.6], [2.0, 2.0, 1.0]])
    q = apart(two, np.array([0.5, 0.5, 1.0]), 4.0, 4.0, 2.0, 1e-6)
    s = np.linalg.norm(folded((q[1] - q[0]) / 4.0, 1.0) * 4.0)
    assert 1.0 - 1e-6 <= s < 1.5 and np.allclose(q[2], two[2]), "two spheres that overlap through the side of the box are brought apart, the third stays"
    assert apart(np.array([[0.5, 0.5, 0.5], [0.5, 0.5, 0.5001]]), np.array([0.5, 0.5]), 1.0, 1.0, 1.2, 1e-3, 500) is None, "no room for two"
    bed = jammed(lz_um=11.0, n_am_target=8)
    n = len(bed.body_material)
    c, rad = np.array([bed.mx[bed.mbody == b].mean(0) for b in range(n)]), 1.0 / bed.body_curvature
    gaps = [np.linalg.norm(folded(np.array([centre(bed, bed.x, b) for b in range(n)])[i] - centre(bed, bed.x, i0), bed.area)) - rad[i] - rad[i0] for i0 in range(n) for i in range(i0)]
    print(f"touching spheres: porosity {100 * bed.info['porosity_start']:.1f} %, height {bed.info['height_um']:.2f} um, deepest overlap {-min(gaps) * bed.lx_um:.4f} um")
    assert -min(gaps) * bed.lx_um < 0.004 and 0.30 < bed.info["porosity_start"] < 0.50
    at = places(bed)
    vol = np.bincount(bed.body, minlength=n) * bed.body_pvol
    low, high = chosen(at, "low0"), chosen(at, "high0")
    assert len(np.intersect1d(low, high)) == 0 and len(low) + len(high) == n, "every grain lies in one half"
    assert abs(vol[low].sum() / vol.sum() - 0.5) < 0.08, "halves of the solid volume"
    a, b = part_of(bed, low), part_of(bed, high)
    assert abs(a.solid_volume() + b.solid_volume() - bed.solid_volume()) < 1e-12 and len(a.x) + len(b.x) == len(bed.x)
    k = (bed.x[np.isin(bed.body, high)][:, 2] - b.x[:, 2]) / bed.dx
    assert np.ptp(k) < 1e-6 and abs(k[0] - round(k[0])) < 1e-6 and b.z_floor - 1e-9 <= b.mx[:, 2].min() < b.z_floor + bed.dx, "the upper half stands on the floor, moved by whole cells"
    assert a.mx[:, 2].max() < a.z_lid0 < bed.z_lid0 and b.mx[:, 2].max() <= b.z_lid0 + 1e-9, "the lid lies on the grains"
    dx = bed.dx
    q = (np.stack(np.meshgrid(*[np.arange(8)] * 3, indexing="ij"), -1).reshape(-1, 3) + 0.5) * 0.5 * dx
    assert abs(both(q, q + np.array([0, 0, 3.0 * dx]), dx, 1.0) - 16 * dx * dx * dx) < 1e-9 * dx, "two cubes of 4 cells, one 3 cells higher: one layer of 16 cells is shared"
    assert both(q, q + np.array([0, 0, 4.0 * dx]), dx, 1.0) == 0.0
    c = centre(replace(bed, body=np.zeros(len(q), int)), (q + np.array([1.0 - 2 * dx, 0.3, 0.5])) % np.array([1.0, 1.0, 9.0]), 0)
    assert np.allclose(folded(c - np.array([0.0, 0.3 + 2 * dx, 0.5 + 2 * dx]), 1.0), 0.0, atol=1e-9), "a grain that lies across the side of the box"
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as t:
        for part in ("low", "high"):                                                # two frames only; then their states are put back to the places before: both halves out of one bed
            sub = part_of(bed, chosen(at, part))
            assert press(sub, t, part, dict(RULES, n_colours=E.default_colours(sub)), max_frames=2) == 0
            rec = Path(t) / f"{part}.json"
            d = json.loads(rec.read_text())
            d["parts"][-1]["schedule"]["ended"], d["status"] = "hold", "OK"
            rec.write_text(json.dumps(d))
            f = Path(t) / d["go_on_from"]
            with np.load(f, allow_pickle=False) as s:
                keep = {k: s[k] for k in s.files}
            keep.update(x=sub.x.astype(np.float64), mx=sub.mx.astype(np.float64), F=np.random.default_rng(1).normal(size=keep["F"].shape).astype(np.float32), host=np.array([sub.z_lid0, 40, 0, 0, 0]))
            np.savez(f, **keep)
        j, lid, note = joined(bed, t, at)
        up = note["raised_cells"] * dx
        hi = np.isin(bed.body, note["high"])
        d = folded(j["x"] - bed.x, bed.area)
        assert np.abs(d[~hi]).max() < 1e-7 and np.abs(d[hi] - np.array([0, 0, up])).max() < 1e-6, "halves of one bed fit together again"
        assert up <= 0.25 * dx + 1e-12, note["shared_room"]
        assert abs(lid - up - bed.z_lid0) < 0.26 * dx, "the lid is where it was"
        with np.load(last_state(t, "high"), allow_pickle=False) as s:
            assert np.array_equal(j["F"][hi], s["F"][np.isin(part_of(bed, chosen(at, "high")).body, np.flatnonzero(np.isin(chosen(at, "high"), note["high"])))]), "the strain goes with the points"
        j["F"][:] = 0.0
        begin0 = E.Engine._begin
        for mode, half, k in (("one", None, 1), ("block", (at >= 0.5).astype(int), 2)):
            share_electrolyte(half)
            opt = dict(RULES, n_colours=(int((bed.body_material == 0).sum()), k))
            write_state(Path(t) / f"j_{mode}.npz", bed, opt, j, lid, "low+high")
            assert press(bed, t, f"join_{mode}", opt, Path(t) / f"j_{mode}.npz", max_frames=2) == 0
            with np.load(last_state(t, f"join_{mode}"), allow_pickle=False) as s:
                colour, x = s["colour"], s["x"]
            assert len(np.unique(colour[bed.body_material == 1])) == k and len(np.unique(colour)) == k + (bed.body_material == 0).sum()
            assert np.abs(folded(x - j["x"], bed.area)).max() < 0.5 * dx, "goes on from where it was put"
            E.Engine._begin = begin0
        for k, name in enumerate(("part2.state_end_load", "part10.state_end_load", "part10.state_end_hold", "part9.state_step_5000")):
            np.savez(Path(t) / f"again_own.{name}.npz", x=j["x"] + 1e-3 * k, F=j["F"], mx=j["mx"], host=np.array([lid, 40, 0, 0, 0]))
        assert end_of_load(t, "again_own").name == "again_own.part10.state_end_load.npz", "the last end of loading, not the hold and not the ninth part"
        try:
            end_of_load(t, "again_one")
        except SystemExit:
            pass
        else:
            raise AssertionError("no end of loading there: must stop")
        late(bed, t, "", max_frames=0)
        with np.load(Path(t) / "late_one.first_state.npz", allow_pickle=False) as s:
            colour, n_am = s["colour"], int((bed.body_material == 0).sum())
            assert np.array_equal(s["x"], j["x"] + 1e-3) and np.array_equal(s["mx"], j["mx"]) and np.array_equal(s["F"], j["F"]) and float(s["host"][0]) == lid, "points, strain and lid as they were at the end of loading"
            assert np.array_equal(colour[bed.body_material == 0], np.arange(n_am)) and np.array_equal(np.unique(colour[bed.body_material == 1]), [n_am]), "every active grain its own field, all electrolyte one"
        E.Engine._begin = begin0
    print("all known answers right")
    return 0


def late(bed, out, zero="", max_frames=None):
    """All electrolyte into one field at the end of the second press, not before it."""
    share_electrolyte(None)
    options, name = dict(RULES, n_colours=(int((bed.body_material == 0).sum()), 1)), f"late{zero}_one"
    first = Path(out) / f"{name}.first_state.npz"
    if last_state(out, name) is None:
        st = load(end_of_load(out, f"again{zero}_own"))
        write_state(first, bed, options, st, float(st["host"][0]), f"again{zero}_own")
    return 0 if max_frames == 0 else press(bed, out, name, options, first, max_frames)


def main(a):
    if a[:1] == ["test"]:
        return test()
    if len(a) < 2 or a[0] not in ("join", "again", "late", "read", *PARTS):
        sys.exit(__doc__)
    out = a[2] if a[0] in ("join", "again", "late") else a[1]
    if a[0] == "read":
        return read(out)
    E.start("cpu", 1)
    bed = jammed()
    at = places(bed)
    if a[0] in PARTS:
        sub = bed if a[0] == "whole" else part_of(bed, chosen(at, a[0]))
        return press(sub, out, a[0], dict(RULES, n_colours=E.default_colours(sub)))
    mode, zero = a[1], "0" if len(a) > 3 else ""
    if a[0] == "late":
        return late(bed, out, zero) if mode == "one" else sys.exit(__doc__)
    if mode == "whole" and (a[0] != "again" or zero):
        sys.exit(__doc__)
    if mode in ("own", "whole"):
        options = dict(RULES, n_colours=E.default_colours(bed))
    else:
        share_electrolyte((at >= 0.5).astype(int) if mode == "block" else None)
        options = dict(RULES, n_colours=(int((bed.body_material == 0).sum()), 2 if mode == "block" else 1))
    name = f"join{zero}_{mode}"
    if a[0] == "again":                                                           # the lid met 300 MPa in the first frame and the joined bed then sank away from it: press what has settled once more
        source = "whole" if mode == "whole" else name
        settled, name = last_state(out, source, "hold"), f"again{zero}_{mode}"
        first = Path(out) / f"{name}.first_state.npz"
        if last_state(out, name) is None:
            st = load(settled)
            write_state(first, bed, options, st, float(st["host"][0]), source)
        return press(bed, out, name, options, first)
    first = Path(out) / f"{name}.first_state.npz"
    if last_state(out, name) is None:
        j, lid, note = joined(bed, out, at, "low" + zero, "high" + zero)
        (Path(out) / f"{name}.note.json").write_text(json.dumps(note, indent=1))
        write_state(first, bed, options, j, lid, f"low{zero}+high{zero}")
    return press(bed, out, name, options, first)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
