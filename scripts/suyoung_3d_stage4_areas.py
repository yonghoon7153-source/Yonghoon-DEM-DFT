"""Contact area, coverage and direction of contact of the beds of stage 4, and how well ions and electrons get through them, from the states that lie on the server (end of the hold).
DEVELOPMENT_DATA_ONLY: no line of the registration is read with it.  What for: how far these values depend on the grid (8, 12 and 14 cells of the same beds) before stage 5 compares them
between its arms.

    python suyoung_3d_stage4_areas.py RUN_FOLDER OUT.json [K/N]   # one process, no graphics card, nothing in RUN_FOLDER is written; what is already in OUT.json is not read again
                                                                   # K/N: only every N-th bed from the K-th on (0/4 1/4 2/4 3/4: four processes side by side, each with its own OUT.json)

RUN_FOLDER/plan.json (runs, box, packs), out/beds/<run>.part<n>.state_end_hold.npz (mx, host), out/marks/<pack>_c<cells>_<shift>.npy (the surface points as made: the grains one after
another, active material first).  First the contacts of all beds (a minute each), then the flow of ions and electrons (long): what is there after each bed stays.
Readers beside this file: suyoung_3d_contact_area.py, suyoung_3d_transport.py."""
import json
import math
from pathlib import Path
import re
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import suyoung_3d_contact_area as A  # noqa: E402
import suyoung_3d_transport as T  # noqa: E402

LIMITS = (0.0, 0.05, 0.1, 0.25)                                                     # cells
BANDS_UM = (0.05, 0.1)                                                               # surfaces nearer than this look closed in a picture of that sharpness; not a contact
VOXEL_UM, BOUNDARIES_UM = 0.0625, (0.0, 1.5)                                          # the same voxels for every grid; a boundary of 0.05 Ohm cm2 at 3 mS/cm (docs/design_basis.md T2c)
WALLS = (0.4, 1.5)                                                                   # cells the lowest and the highest point may stand short of floor and lid, and beyond them (seen: 0.6 to 0.9 beyond, where AM presses)
FLOOR_UM = 0.5                                                                       # what lies under the floor (suyoung_3d_am_benchmark.compute_z_floor_base_cells)


def grains_of(marks, lx_um, cells, sizes):
    """(grain of every surface point, radii in um) of the points as made.  sizes: [(how many grains, their radius in um), ..] in the order of the bed; the engine gives a ball
    4 pi r^2 / (0.7 cells)^2 points, the first at its top, the last at its bottom."""
    many = np.concatenate([np.full(n, max(12, math.ceil(4.0 * math.pi * r * r / (0.7 / cells) ** 2 - 1e-6))) for n, r in sizes])
    radius = np.concatenate([np.full(n, float(r)) for n, r in sizes])
    if not many.sum() == len(marks):
        raise SystemExit(f"ANOTHER_BED: {len(marks)} surface points, {many.sum()} expected")
    z, last = marks[:, 2] * lx_um, np.cumsum(many) - 1
    if not np.allclose(z[last - many + 1] - z[last], 2.0 * radius * (1.0 - 1.0 / many), atol=1e-5):
        raise SystemExit("ANOTHER_BED: its grains do not follow one another as they should")
    return np.repeat(np.arange(len(many)), many), radius


def states(run):
    """{run: file} of the plan's runs that have a state at the end of the hold (the last attempt, its last part)."""
    out = {}
    for spec in json.loads((run / "plan.json").read_text())["walk"]["runs"]:
        found = []
        for f in (run / "out" / "beds").glob(f"{spec['run']}*.state_end_hold.npz"):
            m = re.fullmatch(re.escape(spec["run"]) + r"(?:_(\d+))?\.part(\d+)\.state_end_hold\.npz", f.name)
            found += [((int(m.group(1) or 1), int(m.group(2))), f)] if m else []
        if found:
            out[spec["run"]] = (spec, max(found)[1])
    return out


def opened(run, spec, file, plan):
    """(What the two readers ask for, of one state; what is told beside it: surface points left behind by their grain, how far the bed reaches above floor and lid)."""
    box, pack = plan["box"], plan["packs"][spec["pack"]]
    cells, lx = float(spec["cells"]), float(box["lx_um"])
    marks = np.load(run / "out" / "marks" / ("_".join([spec["pack"], f"c{spec['cells']}", *(f"{q:g}" for q in spec["shift"])]) + ".npy"))
    body, radius = grains_of(marks, lx, cells, ((pack["n_am"], 0.5 * box["d_am_um"]), (pack["n_se"], 0.5 * box["d_se_um"])))
    with np.load(file, allow_pickle=False) as st:
        mx, z_lid = st["mx"].astype(float), float(st["host"][0])
    if not mx.shape == marks.shape:
        raise SystemExit(f"ANOTHER_BED: {file.name}")
    is_am, dx = np.arange(len(radius)) < pack["n_am"], 1.0 / (cells * lx)
    floor = round(FLOOR_UM * cells) * dx
    lid, made, sides = (z_lid - floor) * lx, np.vstack([A.directions(k) for k in np.bincount(body)]), (lx, float(box["ly_um"]))
    try:                                                                                 # what lies above the lid or under the floor may be a point that its grain has left behind: those first
        skins, left_behind = A.surfaces((mx - [0.0, 0.0, floor]) * lx, body, made, sides, 1.0 / cells)
        points = np.vstack([q.place for q in skins])
        z = points[:, 2] * cells
        low, high, *ends = (float(q) for q in (*np.quantile(z, [1e-4, 1.0 - 1e-4]) - [0.0, lid * cells], z.min(), z.max() - lid * cells))     # not the ends: a single point on its way out stands a cell farther
    except ValueError as why:
        low, high, left_behind = math.nan, math.nan, str(why)
    if not (-WALLS[1] < low < WALLS[0] and -WALLS[0] < high < WALLS[1]):
        raise SystemExit(f"FLOOR_OR_LID_ELSEWHERE: the bed reaches {low:.2f} cells above the floor and {high:.2f} above the lid; left behind: {left_behind}")
    return (dict(points_um=points, body=body, is_am=is_am, made=made, radius_um=radius, sides_um=sides, cell_um=1.0 / cells, floor_um=0.0, lid_um=lid, stray=math.inf),            # mended here, once
            dict(left_behind=left_behind, walls_cells=[low, high], ends_cells=ends))


def one(run, spec, file, plan):
    """The contacts of one state."""
    t, (given, told), cells = time.time(), opened(run, spec, file, plan), float(spec["cells"])
    g, lid = A.read(**given, also=LIMITS + tuple(q * cells for q in BANDS_UM)), given["lid_um"]
    am, off = [q for q in g["grains"] if q["kind"] == "AM"], lambda n: None if n is None else [n[0][0], n[1][1], n[2][2], n[0][2], n[1][2], n[0][1]]
    return dict(label=A.LABEL, physics_result=False, run=spec["run"], cells=spec["cells"], state=file.name, height_um=lid, **told, touch_cells=g["touch_cells"], deep_points=g["deep_points"], coverage=g["coverage"], coverage_of_grains=[q["coverage"] for q in am],
                free_am_um2=sum(A.free(q) for q in am), area_um2=g["area_um2"], area_at_um2={f"{q:g}": g["area_at_um2"][f"{q:g}"] for q in LIMITS}, area_nearer_than_um2={f"{q:g} um": g["area_at_um2"][f"{q * cells:g}"] for q in BANDS_UM}, contacts=g["contacts"], surface_um2=g["surface_um2"],
                normals_xx_yy_zz_xz_yz_xy={k: off(v) for k, v in g["normals"].items()}, centres_xx_yy_zz_xz_yz_xy={k: off(v) for k, v in g["centres"].items()},
                at_walls_um2={k: sum(q[f"touches_{k}_um2"] for q in g["grains"]) for k in ("floor", "lid")}, points=len(given["body"]), seconds=round(time.time() - t, 1))


def flow(run, spec, file, plan):
    """How well ions (SE) and electrons (AM) get through one state."""
    t, (given, _) = time.time(), opened(run, spec, file, plan)
    q = T.read(**given, voxel=VOXEL_UM / given["cell_um"], boundaries_um=BOUNDARIES_UM, axes="xyz", contacts=A.read(**given))
    return dict(q, state=file.name, seconds=round(time.time() - t, 1))


def unread(flow):
    """What of a flow gave no answer."""
    return [f"{kind} · 경계 {a['boundary_um']:g} um · {axis}: {why}" for kind, q in flow["carriers"].items() for a in q["answers"] for axis, why in a.get("not_read", {}).items()]


def main(run, target, part="0/1"):
    run, target, (k, n) = Path(run), Path(target), (int(q) for q in part.split("/"))
    plan, done = json.loads((run / "plan.json").read_text()), json.loads(target.read_text()) if target.is_file() else {}

    def kept():
        beside = target.with_name(target.name + ".tmp")
        beside.write_text(json.dumps(done, indent=1))
        beside.replace(target)
    there = dict(list(states(run).items())[k::n])
    for name, (spec, file) in there.items():
        if name in done and done[name]["state"] == file.name and "not_read" not in done[name]:
            continue
        try:
            q = one(run, spec, file, plan)
        except (Exception, SystemExit) as why:                                       # the others are read all the same; this one is tried again the next time
            q = dict(run=name, state=file.name, not_read=f"{type(why).__name__}: {why}")
        done[name] = q
        kept()
        if "not_read" in q:
            print(f"{name}: ⛔ 읽지 못함 — {q['not_read']}", flush=True)
            continue
        k = q["area_um2"]
        print(f"{name}: 떨어져 남은 겉면 점 {q['left_behind']} · 바닥 · 뚜껑 너머 {-q['walls_cells'][0]:.2f} · {q['walls_cells'][1]:.2f} 칸 · 피복 {100 * q['coverage']:.2f} % · 넓이 AM-SE {k['AM-SE']:.1f} · SE-SE {k['SE-SE']:.1f} · AM-AM {k['AM-AM']:.2f} um2 · {q['seconds']:.0f} s", flush=True)
    print(f"READ {sum('not_read' not in q for q in done.values())} of {len(done)} · {target}", flush=True)
    for name, (spec, file) in there.items():
        if "not_read" in done[name] or done[name].get("flow", {}).get("state") == file.name and not unread(done[name]["flow"]):
            continue
        try:
            q = flow(run, spec, file, plan)
        except (Exception, SystemExit) as why:
            print(f"{name}: ⛔ 전도도를 읽지 못함 — {type(why).__name__}: {why}", flush=True)
            continue
        done[name]["flow"] = q
        kept()
        ion, electron = (q["carriers"][k]["answers"][0] if q["carriers"][k]["answers"] else {} for k in ("SE", "AM"))
        print(f"{name}: 이온 {ion.get('f_z') or 0:.4f} 배 (수송 tortuosity {ion.get('tortuosity_z') or 0:.2f}) · 전자 {electron.get('f_z') or 0:.4f} 배 · {q['seconds']:.0f} s" + "".join(f"\n    ⛔ {q}" for q in unread(q)), flush=True)
    print(f"FLOW {sum('flow' in q for q in done.values())} of {len(done)} · {target}", flush=True)


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
