"""Only the neighbourhood of a seam is pressed grain by grain once more; then the bed is put together out of three pieces and pressed shortly with all electrolyte in one velocity field.
DEVELOPMENT_DATA_ONLY, physics_result false, 2026-12-31.  What is asked and how it is read (written before the runs): README.md beside this file.

  python seam_piece.py mid OUT      OUT holds the finished `low` and `high` of seam.py.  Their halves put together, of that only the grains between 1/8 and 7/8 of the solid volume, every
                                    grain its own velocity field, from a lid that just touches to 300 MPa and the hold
  python seam_piece.py stack OUT    `low` below 3/8, `mid` from 3/8 to 5/8, `high` above 5/8; every active-material grain its own field, all electrolyte one: `stack_one` (it settles),
                                    then `stack_again_one` (to 300 MPa and the hold once more, like `again` of seam.py)
  python seam_piece.py read OUT     the table
  python seam_piece.py test         known answers (two minutes)

The same command goes on from a saved state.  SEAM_CELLS as in seam.py."""
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "scripts")]
import seam  # noqa: E402
E = seam.E

MID, KEEP, FIT = (0.125, 0.875), (0.375, 0.625), 0.125          # grains of the piece, what is kept of it (parts of the solid volume); grains this near a cut decide how two pieces are set


def grains_of(at, name):
    return np.flatnonzero((at >= MID[0]) & (at < MID[1])) if name == "mid" else seam.chosen(at, name)


def piece(bed, out, at, name):
    """A pressed part with the grain numbers of the whole bed: points, strain, surface points and lid as they are after its hold."""
    keep = grains_of(at, name)
    b, st = seam.part_of(bed, keep), seam.load(seam.last_state(out, name, "hold"))
    return dict(grains=keep, body=keep[b.body], mbody=keep[b.mbody], x=st["x"], F=st["F"], mx=st["mx"], lid=float(st["host"][0]))


def put(bed, at, a, b, cut):
    """Of `a` the grains below the cut, of `b` those above it, `b` set as seam.joined sets the upper half: the common grains near the cut fit best, then up until the two share no more
    room than the same cut does inside a piece.  Returns a piece in the place of `a`, and a note."""
    dx, area = bed.dx, bed.area
    low, high = a["grains"][at[a["grains"]] < cut], b["grains"][at[b["grains"]] >= cut]
    common = np.intersect1d(a["grains"], b["grains"])
    near = common[np.abs(at[common] - cut) <= FIT]
    if not len(near):
        raise SystemExit("the two pieces have no grain in common near the cut")
    where = [{g: seam.centre(SimpleNamespace(body=p["body"], area=area), p["x"], g) for g in near} for p in (a, b)]
    shift = -seam.folded([where[1][g] - where[0][g] for g in near], area).mean(0)
    room = [seam.both(p["x"][at[p["body"]] < cut], p["x"][at[p["body"]] >= cut], dx, area) for p in (a, b)]
    pl, ph = [{k: p[k][np.isin(p["mbody" if k in ("mx", "mbody") else "body"], g)] for k in ("body", "mbody", "x", "F", "mx")} for p, g in ((a, low), (b, high))]
    for k in ("x", "mx"):
        ph[k] = ph[k] + shift
    limit, step, up, shared = max(room), 0.125 * dx, 0.0, []
    while True:
        v = seam.both(pl["x"], ph["x"] + np.array([0.0, 0.0, up]), dx, area)
        shared.append([round(up / dx, 3), v / (area * dx)])
        if v <= limit:
            break
        up += step
    for k in ("x", "mx"):
        ph[k][:, 2] += up
        ph[k][:, 0] %= 1.0
        ph[k][:, 1] %= area
    new, order, morder = dict(grains=np.sort(np.concatenate([low, high]))), [], []
    for ids, whole, o in (("body", bed.body, order), ("mbody", bed.mbody, morder)):                         # back into the order of the whole bed's points
        for q, g in ((pl, low), (ph, high)):
            place = np.flatnonzero(np.isin(whole, g))
            assert np.array_equal(whole[place], q[ids]), "a piece keeps the order of the bed's points"
            o.append(place)
    s, m = np.argsort(np.concatenate(order)), np.argsort(np.concatenate(morder))
    for k in ("body", "x", "F"):
        new[k] = np.concatenate([pl[k], ph[k]])[s]
    for k in ("mbody", "mx"):
        new[k] = np.concatenate([pl[k], ph[k]])[m]
    new["lid"] = b["lid"] + shift[2] + up
    return new, dict(cut=cut, grains_from_a=len(low), grains_from_b=len(high), common_near=len(near), misfit_sideways_cells=float(np.sqrt((_misfit(where, near, area)[:, :2] ** 2).sum(1).mean()) / dx),
                     misfit_up_cells=float(np.sqrt((_misfit(where, near, area)[:, 2] ** 2).mean()) / dx), shift_cells=[float(q / dx) for q in shift], raised_cells=up / dx,
                     shared_room_inside_the_pieces_cells=[q / (area * dx) for q in room], shared_room=shared)


def _misfit(where, near, area):
    d = seam.folded([where[1][g] - where[0][g] for g in near], area)
    return d - d.mean(0)


def cut_out(bed, at, whole):
    """The grains of MID out of a bed that was put together, set on the floor with their lowest surface point, under a lid that touches their highest one."""
    keep = grains_of(at, "mid")
    sub = seam.part_of(bed, keep)
    p, m = np.isin(whole["body"], keep), np.isin(whole["mbody"], keep)
    st = dict(x=whole["x"][p].astype(np.float64), F=whole["F"][p], mx=whole["mx"][m].astype(np.float64))
    down = np.array([0.0, 0.0, st["mx"][:, 2].min() - sub.z_floor])
    st["x"] -= down
    st["mx"] -= down
    return sub, st, float(st["mx"][:, 2].max())


def run_mid(bed, out, at, max_frames=None):
    sub = seam.part_of(bed, grains_of(at, "mid"))
    options, first = dict(seam.RULES, n_colours=E.default_colours(sub)), Path(out) / "mid.first_state.npz"
    if seam.last_state(out, "mid") is None:
        whole, note = put(bed, at, piece(bed, out, at, "low"), piece(bed, out, at, "high"), 0.5)
        sub, st, lid = cut_out(bed, at, whole)
        (Path(out) / "mid.note.json").write_text(json.dumps(note, indent=1))
        seam.write_state(first, sub, options, st, lid, "low+high")
    return seam.press(sub, out, "mid", options, first, max_frames)


def stacked(bed, out, at):
    p = {n: piece(bed, out, at, n) for n in ("low", "mid", "high")}
    lower, one = put(bed, at, p["low"], p["mid"], KEEP[0])
    whole, two = put(bed, at, lower, p["high"], KEEP[1])
    assert np.array_equal(whole["body"], bed.body) and np.array_equal(whole["mbody"], bed.mbody), "every grain once"
    return whole, [one, two]


def run_stack(bed, out, at, max_frames=None):
    seam.share_electrolyte(None)
    options = dict(seam.RULES, n_colours=(int((bed.body_material == 0).sum()), 1))
    first = Path(out) / "stack_one.first_state.npz"
    if seam.last_state(out, "stack_one") is None:
        whole, note = stacked(bed, out, at)
        (Path(out) / "stack_one.note.json").write_text(json.dumps(note, indent=1))
        seam.write_state(first, bed, options, whole, whole["lid"], "low+mid+high")
    code = seam.press(bed, out, "stack_one", options, first, max_frames)
    if code or max_frames is not None:
        return code
    again = Path(out) / "stack_again_one.first_state.npz"
    if seam.last_state(out, "stack_again_one") is None:
        st = seam.load(seam.last_state(out, "stack_one", "hold"))
        seam.write_state(again, bed, options, st, float(st["host"][0]), "stack_one")
    return seam.press(bed, out, "stack_again_one", options, again)


def read(out):
    print(f"{'run':16s} {'phase':>5s} {'lid GPa':>8s} {'porosity %':>10s} {'height um':>9s} {'AM share':>8s}")
    for name in ("whole", "again_opened", "again_own", "late_one", "low", "high", "mid", "stack_one", "stack_again_one"):
        r = seam.frames(out, name)
        if r:
            e = r[-1]
            print(f"{name:16s} {e['phase']:>5s} {e['p_lid_gpa']:8.4f} {100 * e['porosity']:10.2f} {e['lid_height_um']:9.4f} {round(e['am_share_inside'] or 0.0, 3)!s:>8s}")
    for f in ("mid.note.json", "stack_one.note.json"):
        if (Path(out) / f).is_file():
            d = json.loads((Path(out) / f).read_text())
            for q in d if isinstance(d, list) else [d]:
                print(f, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in q.items() if k not in ("shared_room", "shift_cells")})


# --- known answers ----------------------------------------------------------------------------------------------------------------------------------------------

def test():
    import os
    import tempfile
    E.start("cpu", 1)
    bed = seam.jammed(lz_um=11.0, n_am_target=8)
    at, dx, rng = seam.places(bed), bed.dx, np.random.default_rng(3)
    strain = rng.normal(size=(len(bed.x), 3, 3)).astype(np.float32)
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as t:
        moved = dict(low=np.array([0.0, 0.0, 0.0]), high=np.array([0.31, -0.27, 0.0]) * dx, mid=np.array([-0.2, 0.15, 0.4]) * dx)
        for name in ("low", "high", "mid"):                              # two frames only; then every part is put back to where its grains lie in the one bed, set aside by a known way
            sub = seam.part_of(bed, grains_of(at, name))
            assert seam.press(sub, t, name, dict(seam.RULES, n_colours=E.default_colours(sub)), max_frames=2) == 0
            rec = Path(t) / f"{name}.json"
            d = json.loads(rec.read_text())
            d["parts"][-1]["schedule"]["ended"], d["status"] = "hold", "OK"
            rec.write_text(json.dumps(d))
            f = Path(t) / d["go_on_from"]
            with np.load(f, allow_pickle=False) as s:
                keep = {k: s[k] for k in s.files}
            keep.update(x=(sub.x + moved[name]).astype(np.float64), mx=(sub.mx + moved[name]).astype(np.float64), F=strain[np.isin(bed.body, grains_of(at, name))], host=np.array([sub.z_lid0, 40, 0, 0, 0]))
            np.savez(f, **keep)
        # two parts: the same as seam.joined, bit by bit
        old, lid, note0 = seam.joined(bed, t, at)
        new, note = put(bed, at, piece(bed, t, at, "low"), piece(bed, t, at, "high"), 0.5)
        assert all(np.array_equal(old[k], new[k]) for k in ("x", "F", "mx")) and lid == new["lid"] and note["raised_cells"] == note0["raised_cells"] and note["shift_cells"] == note0["shift_cells"], "seam.joined"
        assert np.array_equal(new["body"], bed.body) and np.array_equal(new["mbody"], bed.mbody)
        assert note["misfit_sideways_cells"] < 1e-6 and note["misfit_up_cells"] < 1e-6, "parts of one bed fit"
        # the piece around the cut
        sub, st, top = cut_out(bed, at, new)
        ids = grains_of(at, "mid")
        back = np.isin(bed.body, ids)
        assert len(sub.x) == back.sum() == len(st["x"]) and np.array_equal(ids[sub.body], bed.body[back]), "the grains of the piece, in the bed's order"
        assert np.array_equal(st["F"], strain[back]), "the strain goes with the points"
        assert abs(st["mx"][:, 2].min() - sub.z_floor) < 1e-12 and st["mx"][:, 2].max() == top < sub.z_floor + (sub.nz - 4) * dx, "it stands on the floor, the lid touches, room above"
        far = seam.folded(st["x"] - bed.x[back], bed.area)
        up = note["raised_cells"] * dx
        hi = at[bed.body[back]] >= 0.5
        assert np.ptp(far[~hi], axis=0).max() < 1e-6 and np.ptp(far[hi], axis=0).max() < 1e-6 and abs((far[hi] - far[~hi].mean(0)).mean(0)[2] - up) < 1e-6, "each side moves as one"
        # three pieces of one bed fit together again
        whole, notes = stacked(bed, t, at)
        d = seam.folded(whole["x"] - bed.x, bed.area)
        q = at[bed.body]
        raised = [n["raised_cells"] * dx for n in notes]
        for part, height in ((q < KEEP[0], 0.0), ((q >= KEEP[0]) & (q < KEEP[1]), raised[0]), (q >= KEEP[1], raised[0] + raised[1])):
            assert part.any() and np.abs(d[part] - np.array([0.0, 0.0, height])).max() < 1e-6, "every piece lies where its grains lay"
        assert max(raised) <= 0.375 * dx + 1e-12 and np.array_equal(whole["F"], strain), [n["shared_room"] for n in notes]
        assert abs(whole["lid"] - sum(raised) - bed.z_lid0) < 0.26 * dx, "the lid is where it was"
        assert [n["grains_from_a"] + n["grains_from_b"] for n in notes] == [int((at < MID[1]).sum()), len(at)]
        # a grain that lies elsewhere in one piece is seen as misfit
        bad = piece(bed, t, at, "high")
        g = np.intersect1d(np.flatnonzero(np.abs(at - 0.5) <= FIT), bad["grains"])[0]
        bad["x"] = bad["x"].copy()
        bad["x"][bad["body"] == g, 0] += 2.0 * dx
        n = int((np.abs(at - 0.5) <= FIT).sum())
        want = 2.0 * np.sqrt((1.0 / n) * (1.0 - 1.0 / n))
        assert abs(put(bed, at, piece(bed, t, at, "low"), bad, 0.5)[1]["misfit_sideways_cells"] - want) < 1e-6, "misfit of one grain by 2 cells"
        # both runs start: the piece with a field per grain, the stack with all electrolyte in one (the made-up strain is taken out first, no bed could carry it)
        for name in ("low", "high", "mid"):
            f = seam.last_state(t, name)
            with np.load(f, allow_pickle=False) as s:
                keep = {k: s[k] for k in s.files}
            np.savez(f, **{**keep, "F": np.zeros_like(keep["F"])})
        for f in Path(t).glob("mid*"):
            f.rename(f.with_name("old_" + f.name))
        assert run_mid(bed, t, at, max_frames=2) == 0
        with np.load(seam.last_state(t, "mid"), allow_pickle=False) as s:
            assert np.abs(seam.folded(s["x"] - st["x"], bed.area)).max() < 0.5 * dx, "goes on from where it was put"
        for f in list(Path(t).glob("mid*")):
            f.unlink()
        for f in Path(t).glob("old_mid*"):
            f.rename(f.with_name(f.name[4:]))
        begin0 = E.Engine._begin
        assert run_stack(bed, t, at, max_frames=2) == 0
        with np.load(seam.last_state(t, "stack_one"), allow_pickle=False) as s:
            colour = s["colour"]
        am = bed.body_material == 0
        assert len(np.unique(colour[am])) == am.sum() and len(np.unique(colour[~am])) == 1 and len(np.unique(colour)) == am.sum() + 1, "one field for all electrolyte"
        E.Engine._begin = begin0
        assert not (Path(t) / "stack_again_one.json").exists(), "the second press waits for the first"
    try:
        put(bed, at, dict(grains=np.array([0]), body=bed.body[bed.body == 0], mbody=bed.mbody[bed.mbody == 0], x=bed.x[bed.body == 0]), dict(grains=np.array([1]), body=bed.body[bed.body == 1], x=bed.x[bed.body == 1]), 0.5)
    except SystemExit:
        pass
    else:
        raise AssertionError("pieces without a common grain must stop")
    print("all known answers right")
    return 0


def main(a):
    if a[:1] == ["test"]:
        return test()
    if len(a) != 2 or a[0] not in ("mid", "stack", "read"):
        sys.exit(__doc__)
    if a[0] == "read":
        return read(a[1])
    E.start("cpu", 1)
    bed = seam.jammed()
    return (run_mid if a[0] == "mid" else run_stack)(bed, a[1], seam.places(bed))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
