"""The opened beds of stage 5 (scripts/suyoung_3d_stage5_release_run.py) read once more: contacts, coverage and the ways of ions and electrons, with the readers that lie beside this file.
DEVELOPMENT_DATA_ONLY, physics_result false.  Nothing is computed anew: no card, no step of the engine.

    python suyoung_3d_stage5_reread.py RELEASE_FOLDER HERE [K/N]      # K/N: only every N-th run from the K-th on, so that several processes share them

Why: the readers that went to the server on 31 December 2026 leave surface points that a grain has left behind where they are (suyoung_3d_contact_area.py, 'left behind').  In the beds of SE alone
these are half a per cent: contact areas come out wrong, and where many of them belong to one grain the reading stops ('NOT_READ'), although the bed has been opened to the end.
A run that was read     its surface points lie in RELEASE_FOLDER/out/marks: contacts and flow of every stop once more, everything else (stretch, porosity, loads) as it was read.
A run that broke down   while it was being read, the opening over (its receipt says OK): the whole reading, by the function of the runner, from the states that are still there.
Written: HERE/out/readings/RUN.json (what is there already is not read again) and, for the second kind, HERE/out/marks.  RELEASE_FOLDER is only read.

There is no exclamation mark in this file.
"""
import hashlib
import json
import os
from pathlib import Path
import sys
import time

MINE = Path(__file__).resolve().parent


def on_the_way(folder):
    """The readers of this folder first, then the code that the runs were made with."""
    for q in (Path(folder) / "code/scripts", MINE):
        sys.path.insert(0, str(q))
    import suyoung_3d_contact_area as A
    import suyoung_3d_transport as T
    import suyoung_3d_stage5_release_run as rn
    if not {Path(q.__file__).resolve().parent for q in (A, T)} == {MINE}:
        raise SystemExit("OTHER_READERS: not those beside this file")
    return A, T, rn, rn.s3


def state_of_contacts(A, given):
    """What the runner keeps of one state, and how many points had been left behind."""
    q = A.read(**given)
    return dict({k: q[k] for k in ("contacts", "area_um2", "surface_um2", "coverage", "normals", "centres", "deep_points", "left_behind", "left_behind_touching")}, floor_um=given["floor_um"], lid_um=given["lid_um"])


def flow_of(T, p, given):
    out = {}
    for kind, voxel in p["flow"]["voxel_um"].items():
        r = T.read(**given, voxel=voxel / given["cell_um"], axes="xyz", carriers=(kind,))["carriers"][kind]
        if r["answers"]:
            out[kind] = dict({k: r["answers"][0][k] for k in ("f_z_inside", "f_z", "f_z_inner", "f_x", "f_y")}, part=r["part"], part_inside=r["part_inside"], connected=r["connected"], **{k: r["answers"][0][k] for k in ("not_read",) if k in r["answers"][0]})
    return out


def main(argv):
    import numpy as np
    folder, here, part = Path(argv[0]).resolve(), Path(argv[1]).resolve(), argv[2] if len(argv) > 2 else "0/1"
    A, T, rn, s3 = on_the_way(folder)
    rn.take_over(folder)
    k, n = (int(q) for q in part.split("/"))
    p, tool = s3.plan(), {q.name: hashlib.sha256(q.read_bytes()).hexdigest() for q in (MINE / "suyoung_3d_contact_area.py", MINE / "suyoung_3d_transport.py")}
    eng, R = rn.tools()
    done = 0
    for spec in p["walk"]["runs"][k::n]:
        run, target, t = spec["run"], here / "out/readings" / f"{spec['run']}.json", time.time()
        rec, got = s3.ledger(run), s3.reading_of(run)
        if target.is_file():
            done += 1
            continue
        if got is None and not (s3.receipt_of(rec["engine_name"]) or {}).get("status") == "OK":
            print(f"{run}: 아직 다 놓지 않음 ({rec['status']})", flush=True)
            continue
        try:
            old, name = rn.source(p, spec, whole=False), rec["engine_name"]
            bed = rn.of_the_state(eng, rn.poured(eng, old), old)
            if got is None:                                                              # the reading of the runner with these readers, written here
                with np.load(old["state"], allow_pickle=False) as st:
                    start = dict(x=st["x"], mx=st["mx"], z_lid=float(st["host"][0]))
                out, rn.contacts_of, rn.flows = s3.OUT, lambda bed, mx, z_lid, file: (lambda given: (np.savez(file, **given), state_of_contacts(A, given))[1])(A.balls_of(bed, mx, z_lid)[1]), lambda p, files: {
                    q: flow_of(T, p, {i: v[i] if v[i].ndim else float(v[i]) for i in v.files}) for q, v in ((q, np.load(f, allow_pickle=False)) for q, f in files.items())}
                receipt = s3.receipt_of
                s3.OUT = here / "out"                                                    # marks and passing files go here; the frames and states are found by their own folder (BEDS)
                try:
                    got = rn.reading(R, p, spec, name, bed, start)
                finally:
                    s3.OUT, s3.receipt_of = out, receipt
                got["plan_sha256"] = s3.sha256(folder / "plan.json")
            else:
                for q in [got["start"], *got["stops"]]:
                    what = "start" if q is got["start"] else "end_unload" if q["stop"] == rn.FREE else f"end_stop_{q['stop']:g}MPa"
                    with np.load(folder / "out/marks" / f"{name}.{what}.npz", allow_pickle=False) as v:
                        given = A.balls_of(bed, v["mx"], float(v["z_lid"]))[1]
                    q.update(state_of_contacts(A, given), flow=flow_of(T, p, given))
        except (Exception, SystemExit) as why:
            print(f"{run}: ⛔ 읽지 못함 — {type(why).__name__}: {why}", flush=True)
            continue
        got.update(read_again=s3.now(), readers=tool)
        for q in [got["start"], *got["stops"]]:
            for kind, f in q.get("flow", {}).items():
                for axis, why in f.get("not_read", {}).items():
                    print(f"{run}: ⛔ {q.get('stop', 'start')} · {kind} · {axis}: {why}", flush=True)
        s3.write(target, got)
        done += 1
        left = [q.get("left_behind") for q in [got["start"], *got["stops"]]]
        print(f"{run}: 두고 간 겉면 점 {left[0]} → {left[-1]} · 안쪽 늘어남 {got['stops'][-1]['stretch_pct']['inside']:.2f} % · 전해질끼리 닿은 넓이 {got['start']['area_um2']['SE-SE']:.1f} → {got['stops'][-1]['area_um2']['SE-SE']:.1f} um2 · {time.time() - t:.0f} s", flush=True)
    print(f"READ {done} of {len(p['walk']['runs'][k::n])} · {here / 'out/readings'}", flush=True)
    return 0


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        raise SystemExit(__doc__)
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
    sys.exit(main(sys.argv[1:]))
