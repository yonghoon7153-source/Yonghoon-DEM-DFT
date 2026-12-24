#!/usr/bin/env python3
"""The small measurements behind trial.md 2 and 3 of stage 4.  DEVELOPMENT_DATA_ONLY, physics_result false: no value is chosen here, and no registered packing is pressed.

    python measure.py pilot FOLDER [KP MEAN [STATE]]    a small bed with AM (seed 404, not a registered one) under the lid program of stage 3, one processor thread, about an hour.
                                       KP, MEAN: servo of the hold and the frames it looks at (4 20 = sealed in stage 3); STATE: the end of a pressing done before (it is the same for
                                       every servo): only the hold is done
    python measure.py hold FRAMES      when the stop rule was met in it, and how many steps of the registered beds that is (by height and by cell); FRAMES: its *.frames.jsonl, or
                                       pilot_c6.csv beside this file (every fifth frame: right to about 3,000 steps of a registered bed)
    python measure.py poured           velocity fields that the registered packings need as they are poured (NumPy, 5 GB, some minutes)
    python measure.py pressed STATE    the same for the pilot at the end of its hold, its points looked at with finer cells; STATE: its *.state_end_hold.npz
    python measure.py bigfield         a field of 5.1 GB, larger than any the old program had on the card: every place written once and read back

Python with Taichi as on the cluster (3.10, NumPy 1.26.4, Taichi 1.7.3).
"""
import json
import math
import os
from pathlib import Path
import sys

os.environ.setdefault("TI_SKIP_VERSION_CHECK", "ON")
os.environ.setdefault("TI_FAST_MATH", "0")
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts"))
import numpy as np  # noqa: E402

SMALL = dict(seed=404, lx_um=4.0, ly_um=4.0, lz_um=5.5, d_am_um=2.0, n_am_target=4)
HEIGHT_UM = 7.868 / (1 - 0.20)                      # of a registered bed at the end [guess: 20 % porosity]


def pilot(folder, kp="4", frames="20", state=None):
    import suyoung_3d_engine_v2 as eng
    import suyoung_3d_stage3_run as s3
    s3.arithmetic(eng)
    s3.count_lost(eng, 0.03)
    eng.start("cpu", 1)
    bed = eng.bed_from_packing(cells_per_d_se=6, mu_se_se=0.5, materials=(eng.material_am(), eng.material_se(sigma_y_gpa=0.39)), **SMALL)
    dt = eng.clock(bed, platen_mach=0.01)["dt"] * bed.lx_um
    window = 20 * round(10000 * 0.2 / 12 / eng.wave_speeds(eng.material_se())[0] / dt / 20)                    # as long as 10,000 steps of the main bed of stage 3
    s3.hold_until_still(eng, dict(steps=window, pressure_mpa=[297, 303], apart_mpa=3, porosity_pct=0.1), int(frames))
    print(f"{len(bed.x)} points, {len(bed.mx)} surface points, the lid stands still when it has done so for {window} steps", flush=True)
    got = eng.run_bed(bed, folder, name=f"k{kp}m{frames}", target_gpa=0.30, platen_mach=0.01, slow_at=0.10, slow_factor=0.5, servo_kp=float(kp), stop_after="hold", hold_steps=20 * window, damp_hold=0.05, state_every_steps=8000,
                      resume=state, allow_change=None if state is None else "the same pressing, held by another servo",
                      engine_options=dict(contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap", transfer="double", n_colours=(4, 24), list_fraction=2.0))
    print(got["status"], json.dumps(got["parts"][-1]["schedule"]))


def holds_of(path):
    """{name: [(step since the lid stopped, height um, lid MPa, floor MPa, porosity %, AM share inside), ...]}"""
    out = {}
    with open(path, encoding="utf-8") as fh:
        lines = [q for q in fh.read().splitlines() if not q.startswith("#")]
    if str(path).endswith(".csv"):
        for q in lines[1:]:
            v = dict(zip(lines[0].split(","), q.split(",")))
            if v["part"].startswith("hold"):
                out.setdefault(v["part"], []).append(tuple(float(v[k]) for k in ("step", "lid_height_um", "p_lid_mpa", "p_floor_mpa", "porosity_pct", "am_share_inside")))
        return out
    held = [q for q in map(json.loads, lines) if q["phase"] == "hold"]
    return {Path(path).name: [(q["steps"] - held[0]["steps"] + 20, q["lid_height_um"], 1e3 * q["p_lid_gpa"], 1e3 * q["p_floor_gpa"], 100 * q["porosity"], q["am_share_inside"]) for q in held]}


def hold(path):
    for name, rows in holds_of(path).items():
        print(f"{name}: lowest {min(q[2] for q in rows):.0f} MPa, for good over 297 MPa after {max(q[0] for q in rows if q[2] < 297):.0f} steps, ended after {rows[-1][0]:.0f}")
        for cells in (12, 14):
            ratio = HEIGHT_UM / rows[-1][1] * cells / 6                                                        # the lid makes up for what is missing in steps that go with height and cells
            window = {12: 12380, 14: 14440}[cells] / ratio
            for i, q in enumerate(rows):
                part = [r for r in rows[:i + 1] if r[0] > q[0] - window]
                lid, floor = (sum(r[k] for r in part) / len(part) for k in (2, 3))
                if q[0] >= window and 297 <= min(lid, floor) and max(lid, floor) <= 303 and abs(lid - floor) <= 3 and max(r[4] for r in part) - min(r[4] for r in part) <= 0.1:
                    print(f"  {cells} cells: rule met after {q[0]:.0f} steps = {q[0] * ratio:.0f} of a registered bed; then lid {lid:.1f} MPa, share {sum(r[5] for r in part) / len(part):.4f} (at the end of the pilot {rows[-1][5]:.4f}), "
                          f"porosity {q[4]:.2f} ({rows[-1][4]:.2f}) %")
                    break


def widen(m, h=4):
    for ax in range(3):
        c = np.cumsum(m, axis=ax, dtype=np.int32)
        c, n = np.concatenate([np.zeros_like(np.take(c, [0], ax)), c], axis=ax), m.shape[ax]
        m = np.take(c, np.minimum(np.arange(n) + h + 1, n), ax) > np.take(c, np.maximum(np.arange(n) - h, 0), ax)
    return m


def near_of(cell_of, body, n, shape):
    """Which bodies have occupied cells within four cells of each other in every axis: the rule of the engine, on NumPy arrays."""
    nx, ny, nz = shape
    pair = np.unique(((cell_of[:, 0].astype(np.int64) * ny + cell_of[:, 1]) * nz + cell_of[:, 2]) * n + body)
    cells, who = pair // n, (pair % n).astype(np.int64)
    first = np.r_[True, cells[1:] != cells[:-1]]
    rank = np.arange(len(cells)) - np.maximum.accumulate(np.where(first, np.arange(len(cells)), 0))
    if rank.max() > 5:
        raise SystemExit(f"{rank.max() + 1} bodies in one cell")
    there = np.full((6, nx * ny * nz), -1, np.int32)
    there[rank, cells] = who
    there = there.reshape(6, nx, ny, nz)
    order = np.argsort(who, kind="stable")
    start = np.searchsorted(who[order], np.arange(n + 1))
    near = np.zeros((n, n + 1), bool)                                                                         # the last column: nobody
    for b in range(n):
        c = cells[order[start[b]:start[b + 1]]]
        i, j, k = c // (ny * nz), (c // nz) % ny, c % nz
        i0, j0 = i[0], j[0]
        i, j = (i - i0 + nx // 2) % nx, (j - j0 + ny // 2) % ny
        lo = np.array([i.min(), j.min(), k.min()]) - 4
        mask = np.zeros(np.array([i.max(), j.max(), k.max()]) + 5 - lo, bool)
        mask[i - lo[0], j - lo[1], k - lo[2]] = True
        x, y, z = np.nonzero(widen(mask))
        z = z + lo[2]
        ok = (z >= 0) & (z < nz)
        near[b, np.unique(there[:, (x[ok] + lo[0] + i0 - nx // 2) % nx, (y[ok] + lo[1] + j0 - ny // 2) % ny, z[ok]])] = True
    near = near[:, :n]
    np.fill_diagonal(near, False)
    return near | near.T


def fields_needed(eng, near, kind):
    return [int(eng.paint(near[np.ix_(ids, ids)]).max()) + 1 for ids in (np.flatnonzero(kind == m) for m in (0, 1))]


def poured():
    import suyoung_3d_engine_v2 as eng
    for cells, seed in ((8, 101), (12, 101), (12, 202), (14, 101), (14, 202)):
        bed = eng.bed_from_packing(cells_per_d_se=cells, seed=seed)
        c = np.vstack([np.floor(q / bed.dx).astype(np.int32) for q in (bed.x, bed.mx)])
        c[:, 0] %= bed.nx
        c[:, 1] %= bed.ny
        print(f"s{seed}, {cells} cells: AM, SE", fields_needed(eng, near_of(c, np.concatenate([bed.body, bed.mbody]), len(bed.body_material), (bed.nx, bed.ny, bed.nz)), bed.body_material), flush=True)


def pressed(path):
    import suyoung_3d_engine_v2 as eng
    bed = eng.bed_from_packing(cells_per_d_se=6, **SMALL)
    with np.load(path) as st:
        places = np.vstack([st["x"], st["mx"]]) * bed.lx_um
    for cells in (6, 8, 12, 14):
        n = int(bed.lx_um * cells)
        c = np.floor(places * cells).astype(np.int32)
        c[:, :2] %= n
        print(f"{cells} cells: AM, SE", fields_needed(eng, near_of(c, np.concatenate([bed.body, bed.mbody]), len(bed.body_material), (n, n, int(c[:, 2].max()) + 8)), bed.body_material))


def bigfield():
    import taichi as ti
    ti.init(arch=ti.cpu, cpu_max_num_threads=1, log_level=ti.ERROR)
    k, nx, ny, nz = 10, 280, 280, 269
    p = ti.Vector.field(3, ti.f64, (k, nx, ny, nz))

    @ti.func
    def number(f, i, j, m):
        return ti.cast(((ti.cast(f, ti.i64) * nx + i) * ny + j) * nz + m, ti.f64)

    @ti.kernel
    def write():
        for f, i, j, m in ti.ndrange(k, nx, ny, nz):
            q = number(f, i, j, m)
            p[f, i, j, m] = ti.Vector([q, q + 0.25, -q])

    @ti.kernel
    def wrong() -> ti.i64:
        c = ti.cast(0, ti.i64)
        for f, i, j, m in ti.ndrange(k, nx, ny, nz):
            q, v = number(f, i, j, m), p[f, i, j, m]
            if v[0] != q or v[1] != q + 0.25 or v[2] != -q:
                c += 1
        return c
    write()
    print(f"{k * nx * ny * nz:,} places, {k * nx * ny * nz * 24 / 1e9:.1f} GB, wrong: {wrong()}")


if __name__ == "__main__":
    does = dict(pilot=pilot, hold=hold, poured=poured, pressed=pressed, bigfield=bigfield)
    if len(sys.argv) < 2 or sys.argv[1] not in does:
        sys.exit(__doc__)
    does[sys.argv[1]](*sys.argv[2:])
