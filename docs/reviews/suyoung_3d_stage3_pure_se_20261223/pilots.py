"""Pilot beds for the servo of the hold (DEVELOPMENT_DATA_ONLY, physics_result false; seed 101, never a registered bed).  Each step is a process of its own; stopped by SIGTERM it goes on when asked again.
   pilots.py load BED                     press once, by the registered lid program, to the end of the pressing (the same for every servo)
   pilots.py still BED KP MEAN            hold from there until the stop rule (its window scaled with the height in cells) is met
   pilots.py twice BED KP MEAN            the same hold gone on to twice its length
   pilots.py run BED KP MEAN STEPS        hold for so many steps, whatever the rule says
   pilots.py refine BED                   the pressed state of a coarser twin on this finer grid: every point carried along by the deformation of its neighbours there
   pilots.py lose BED                     the pressed state of bed B with a share of its surface points put where their grain is out of reach: lost from the start
   pilots.py stack BED                    a tall column: copies of a bed at rest (its stop rule met at 299 MPa) one on the other, with the velocities of one tall bed pressed at Mach 0.005: the lid
                                      then stops, as at the change from pressing to holding
KP 2 = as registered (1 % short: Mach 1e-4), 4 = twice as firm; MEAN = frames of 20 steps the servo looks at."""
import json, math, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import numpy as np
import suyoung_3d_engine_v2 as eng, suyoung_3d_stage3_run as rn, make_suyoung_3d_stage3_block as mk
W = Path(os.environ.get("PILOTS", "pilots"))                                                  # where the states and frames go; the points really lost: strays6.json there
BEDS = dict(A=dict(n=211, side=5.0, cells=4, mu=0.5, sy=0.40, colours=44, lists=3.0, solid=0.30, window=1600, cut=1.0),
            B=dict(n=24, side=2.5, cells=6, mu=0.5, sy=0.40, colours=26, lists=1.2, solid=0.30, window=1140, cut=0.5),
            C=dict(n=24, side=2.5, cells=8, mu=0.5, sy=0.40, colours=22, lists=1.0, solid=0.30, window=1500, cut=0.5),
            T=dict(n=203, side=2.0, cells=4, mu=0.5, sy=0.40, colours=44, lists=3.0, solid=0.52, window=10000, cut=2.0, load=dict(slow_factor=1.0)),
            S=dict(n=135, side=2.0, cells=6, mu=0.5, sy=0.40, colours=30, lists=1.5, solid=0.52, window=10000, cut=2.0, load=dict(slow_factor=1.0)))
BEDS.update(D=dict(n=24, side=2.5, cells=4, mu=0.5, sy=0.40, colours=30, lists=2.0, solid=0.30, window=760, cut=0.5))
for name, of, copies, colours, lists in (("TD", "D", 13, 48, 3.0), ("TB", "B", 9, 36, 1.5), ("TC", "C", 7, 28, 1.0)):
    BEDS[name] = dict(BEDS[of], of=of, copies=copies, colours=colours, lists=lists, window=10000)
BEDS["BS"] = dict(BEDS["B"], window=10000)              # bed B on the clock of the main bed: KP times 13.2 / 120 cells (0.22 for x 1, 0.44 for x 2), the rule of the registration unscaled; its load is that of B
BEDS["R"] = dict(BEDS["B"], cells=12, colours=26, lists=0.7, window=2200, of="B")                                  # bed B at 12 cells, refined at the end of its pressing
BEDS["RS"] = dict(BEDS["R"], window=10000)
BEDS["L1"], BEDS["L3"] = dict(BEDS["B"], of="B", lose=0.01), dict(BEDS["B"], of="B", lose=0.03)
BEDS["F1"], BEDS["F3"], BEDS["H1"] = dict(BEDS["B"], of="B", lose=0.01, where="faces"), dict(BEDS["B"], of="B", lose=0.03, where="faces"), dict(BEDS["B"], of="B", lose=0.01, where="hole")
BEDS["W1"], BEDS["W3"] = dict(BEDS["B"], of="B", lose=0.01, where="real"), dict(BEDS["B"], of="B", lose=0.03, where="real")
what, which = sys.argv[1], sys.argv[2]
q = BEDS[which]


def dense(n, side, solid, seed, gap=1.02):
    """A denser random start for a tall narrow bed: random places, then every two grains nearer than 'gap' are pushed apart until none is left."""
    h = n * math.pi / 6 / (solid * side ** 2)
    rng = np.random.default_rng(seed); P = rng.uniform(0, 1, (n, 3)) * [side, side, h - 1.04] + [0, 0, 0.52]
    for i in range(200000):
        d = P[:, None] - P[None]; d[..., :2] -= side * np.round(d[..., :2] / side); r = np.sqrt((d ** 2).sum(-1)); np.fill_diagonal(r, 9.0)
        near = r < gap
        if not near.any():
            return P, h
        push = np.where(near, (gap + 1e-3 - r) / np.maximum(r, 1e-6), 0.0)[..., None] * d * 0.5
        P += push.sum(1); P[:, :2] %= side; P[:, 2] = np.clip(P[:, 2], 0.52, h - 0.52)
    raise SystemExit(f"no packing without overlap, {near.sum() // 2} pairs left")


frame0 = eng.Engine.frame


def frame(self):
    """Pilot only: a coarse bed may lose up to 5 % of its surface points (the engine stops at 0.1 %); the true number is recorded."""
    lost, most = int(self.n_lost[None]), int(1e-3 * self.n_mark)
    if most < lost <= 5e-2 * self.n_mark:
        self.n_lost[None] = most
    out = frame0(self)
    out["surface_points_lost"] = lost
    return out


eng.Engine.frame = frame
rule = dict(mk.plan()["still"], steps=q["window"])
kp, mean = (float(sys.argv[3]), int(sys.argv[4])) if what not in ("load", "stack", "refine", "lose") else (2.0, 10)
place = W / which; name = "load" if what in ("load", "stack", "refine", "lose") else f"k{kp:g}m{mean}" + dict(still="", twice="t", run="r")[what]
last = lambda n: json.loads((place / f"{n}.json").read_text()) if (place / f"{n}.json").exists() else None
asked, most = None, 20 * q["window"]
if what == "twice":
    asked = 2 * last(name[:-1])["parts"][-1]["schedule"]["steps_hold"]; most = asked
if what == "run":
    asked = most = int(sys.argv[5])
rn.hold_until_still(eng, rule, mean, asked)
c, h = rn.grains(q["n"], q["side"], 101, q["solid"]) if q["solid"] <= 0.33 else dense(q["n"], q["side"], q["solid"], 101)
eng.start("cpu", threads=1)
one, loose = len(c), h
if q.get("copies"):                                                          # the grains of the copies stand one on the other from the start: same order of the points as in the state
    c, h = np.concatenate([c + [0, 0, k * loose] for k in range(q["copies"])]), loose * q["copies"]
bed = eng.bed_from_bodies([eng.Sphere(tuple(p), 0.5, 0) for p in c], materials=(eng.material_se(sigma_y_gpa=q["sy"]),), friction=[[q["mu"]]], box_um=(q["side"], q["side"], math.ceil(h) + 1), cells_per_um=q["cells"],
                          lid_um=float(c[:, 2].max()) + 0.5 + 0.5 / q["cells"])
bed.info.update(d_se_um=1.0, place="random", seed=101, n_se=len(c), n_am=0, cells_per_d_se=q["cells"])
if what == "lose":
    src = W / q["of"] / json.loads((W / q["of"] / "load.json").read_text())["go_on_from"]
    with np.load(src, allow_pickle=False) as st:
        a = {k: st[k] for k in st.files}
    n = round(q["lose"] * len(a["mx"]))
    if q.get("where"):                                                       # only points on a contact face: another grain (a point of it, inside or on its surface) nearer than one cell
        x, m = a["x"].astype(float), a["mx"].astype(float); body, own = np.concatenate([bed.body, bed.mbody]), bed.mbody
        every, near, who = np.vstack([x, m]), np.empty(len(m)), np.empty(len(m), int)
        for i in range(0, len(m), 100):
            d = m[i:i + 100, None] - every[None]; d[..., :2] -= np.round(d[..., :2]); r = np.sqrt((d ** 2).sum(-1)); r[own[i:i + 100, None] == body[None]] = 9.0
            j = r.argmin(1); near[i:i + 100], who[i:i + 100] = r[np.arange(len(j)), j] * bed.nx, body[j]
        face = np.where(near < 1.0)[0]
        pairs = {}
        for s in face: pairs.setdefault(tuple(sorted((int(own[s]), int(who[s])))), []).append(int(s))
        if q["where"] == "faces":
            k = np.random.default_rng(1).choice(face, n, replace=False)
        elif q["where"] == "real":                                           # the points that were really lost in the long hold of this bed (main bed's clock), each with its nearest neighbours on the same grain
            seeds, k, ring = json.loads((W / "strays6.json").read_text()), [], []
            for s in seeds:
                same = np.where(own == own[s])[0]; d = m[same] - m[s]; d[:, :2] -= np.round(d[:, :2]); ring.append([int(t) for t in same[np.argsort((d ** 2).sum(1))]])
            for turn in range(200):
                for r in ring:
                    if len(k) < n and r[turn] not in k: k.append(r[turn])
                if len(k) == n: break
            k = np.array(k); print("really lost:", len(seeds), "-> each with", len(k) / len(seeds) - 1, "neighbours")
        else:                                                                # both sides of the largest contacts, whole, until the number is reached; of the last one those nearest to its middle
            k = []
            for p in sorted(pairs, key=lambda p: -len(pairs[p])):
                s = np.array(pairs[p]); mid = m[s[0]] + (lambda d: d - np.round(d) * [1, 1, 0])(m[s] - m[s[0]]).mean(0)
                d = m[s] - mid; d[:, :2] -= np.round(d[:, :2]); k += list(s[np.argsort((d ** 2).sum(1))][: n - len(k)])
                if len(k) == n: break
            k = np.array(k)
        taken = {}
        for s in k: taken.setdefault("%d-%d" % tuple(sorted((int(own[s]), int(who[s])))), []).append(int(s))
        place.mkdir(parents=True, exist_ok=True)
        (place / "taken.json").write_text(json.dumps(dict(where=q["where"], face_points=len(face), of=len(m), contacts=len(pairs), taken=taken, sizes={"%d-%d" % p: len(v) for p, v in pairs.items()})))
        print("face points", len(face), "of", len(m), "| contacts", len(pairs), "| faces touched", len(taken), "| taken per contact, largest:", sorted(((len(v), len(pairs[tuple(map(int, p.split('-')))]), p) for p, v in taken.items()), reverse=True)[:4])
    else:
        k = np.random.default_rng(1).choice(len(a["mx"]), n, replace=False)
    m, mid = a["mx"].copy(), 0.5 * (float(a["host"][0]) + bed.z_floor)
    m[k, 0] = (m[k, 0] + 0.5) % 1.0
    m[k, 2] += np.where(m[k, 2] > mid, -1.1, 1.1) / q["side"]
    a["mx"] = m
    place.mkdir(parents=True, exist_ok=True)
    np.savez(place / "lose.npz", **a)
    (place / "load.json").write_text(json.dumps(dict(status="OK", go_on_from="lose.npz")))
    print("RESULT " + json.dumps(dict(bed=which, step="lose", taken=len(k), of=len(m))), flush=True)
    sys.exit(0)
if what == "refine":
    p6 = BEDS[q["of"]]; src = W / q["of"] / json.loads((W / q["of"] / "load.json").read_text())["go_on_from"]
    coarse = eng.bed_from_bodies([eng.Sphere(tuple(p), 0.5, 0) for p in c], materials=(eng.material_se(sigma_y_gpa=q["sy"]),), friction=[[q["mu"]]], box_um=(q["side"], q["side"], math.ceil(h) + 1), cells_per_um=p6["cells"],
                                 lid_um=float(c[:, 2].max()) + 0.5 + 0.5 / p6["cells"])
    with np.load(src, allow_pickle=False) as st:
        a = {k: st[k] for k in st.files}
    near = lambda d: d - np.round(d) * [1.0, 1.0, 0.0]                                              # periodic in x and y
    out = dict(x=np.empty_like(bed.x), mx=np.empty_like(bed.mx), v=np.empty((len(bed.x), 3), np.float32), C=np.empty((len(bed.x), 3, 3), np.float32), F=np.empty((len(bed.x), 3, 3), np.float32))
    cell = 1.0 / coarse.nx; worst = 0.0
    for i in range(len(c)):
        was = c[i] / q["side"]
        o6, o12 = was + [0, 0, coarse.z_floor], was + [0, 0, bed.z_floor]
        kp6, ks6, kp12, ks12 = coarse.body == i, coarse.mbody == i, bed.body == i, bed.mbody == i
        R, S, Q, T = near(coarse.x[kp6] - o6), near(coarse.mx[ks6] - o6), near(bed.x[kp12] - o12), near(bed.mx[ks12] - o12)
        x, mx = a["x"][kp6].astype(float), a["mx"][ks6].astype(float)
        mid = x[0] + near(x - x[0]).mean(0)
        y, my = mid + near(x - mid), mid + near(mx - mid)
        good = np.array([np.sqrt(((m - y) ** 2).sum(1).min()) for m in my]) < 0.75 * cell          # surface points that stand by their grain
        ref, now = np.vstack([R, S[good]]), np.vstack([y, my[good]])

        def carried(P):
            k = np.argpartition(((P[:, None] - ref[None]) ** 2).sum(-1), 14, axis=1)[:, :14]
            r0, y0 = ref[k].mean(1), now[k].mean(1); dr, dy = ref[k] - r0[:, None], now[k] - y0[:, None]
            A = np.einsum("nki,nkj->nij", dy, dr) @ np.linalg.inv(np.einsum("nki,nkj->nij", dr, dr) + (1e-3 * cell) ** 2 * np.eye(3))
            return y0 + np.einsum("nij,nj->ni", A, P - r0)
        new, surf = carried(Q), carried(T); worst = max(worst, float(np.abs(carried(ref) - now).max() / cell))
        up = np.array([0.0, 0.0, bed.z_floor - coarse.z_floor])
        out["x"][kp12], out["mx"][ks12] = (new + up) * 1.0, surf + up
        k4 = np.argpartition(((Q[:, None] - R[None]) ** 2).sum(-1), 4, axis=1)[:, :4]
        for f in ("v", "C", "F"):
            out[f][kp12] = a[f][kp6][k4].mean(1)
    for f in ("x", "mx"):
        out[f][:, :2] %= 1.0
    top = bed.z_floor + (float(a["host"][0]) - coarse.z_floor)
    out["x"][:, 2] = np.clip(out["x"][:, 2], bed.z_floor * 1.0 - 0.3 * bed.dx, top + 0.3 * bed.dx)
    a.update(out, colour=a["colour"] * 0, bed=np.array(bed.fingerprint(materials=False)), host=np.array([top, float(a["host"][1]), 9.0, 0.0, 0.0]), sums=a["sums"] * 0, frame_loads=np.zeros((2, len(c))))
    place.mkdir(parents=True, exist_ok=True)
    np.savez(place / "refined.npz", **a)
    (place / "load.json").write_text(json.dumps(dict(status="OK", go_on_from="refined.npz")))
    print("RESULT " + json.dumps(dict(bed=which, step="refine", points=len(bed.x), surface=len(bed.mx), worst_misfit_cells=worst, height_um=(top - bed.z_floor) * q["side"])), flush=True)
    sys.exit(0)
if what == "stack":
    m, src = q["copies"], W / q["of"] / json.loads((W / q["of"] / "k4m20.json").read_text())["go_on_from"]
    lid = [json.loads(l) for l in open(sorted((W / q["of"]).glob("load.part*.frames.jsonl"))[-1])][-1]["lid_v"]       # Mach 0.005, downward
    with np.load(src, allow_pickle=False) as st:
        a = {k: st[k] for k in st.files}
    floor = bed.z_floor; high = float(a["host"][0]) - floor
    up = np.repeat(np.arange(m), len(a["x"])); ups = np.repeat(np.arange(m), len(a["mx"]))
    x, mx, v = np.tile(a["x"], (m, 1)), np.tile(a["mx"], (m, 1)), np.tile(a["v"], (m, 1)).astype(float)
    x[:, 2] += up * high; mx[:, 2] += ups * high; v[:, 2] += lid * (x[:, 2] - floor) / (m * high)
    assert len(x) == len(bed.x) and len(mx) == len(bed.mx), (len(x), len(bed.x))
    sch = json.loads(str(a["schedule"])); sch.update(phase="hold", ended="load", hold=0, rows=[[0, None, None, sch["rows"][-1][3]]], still=None, p_last=0.300, mean=0.300)
    a.update(schedule=np.array(json.dumps(sch)), x=x, mx=mx, v=v.astype(np.float32), C=np.tile(a["C"], (m, 1, 1)), F=np.tile(a["F"], (m, 1, 1)), colour=np.tile(a["colour"], m) * 0, bed=np.array(bed.fingerprint(materials=False)),
             host=np.array([floor + m * high, float(a["host"][1]), 9.0, 0.0, 0.0]), sums=a["sums"] * 0, frame_loads=np.zeros((2, len(c))))
    place.mkdir(parents=True, exist_ok=True)
    np.savez(place / "stack.npz", **a)
    (place / "load.json").write_text(json.dumps(dict(status="OK", go_on_from="stack.npz")))
    print("RESULT " + json.dumps(dict(bed=which, step="stack", copies=m, cells_high=m * high * bed.nx, points=len(x), lid_v=lid)), flush=True)
    sys.exit(0)
before, state, why = last(name), None, None
done = before is not None and str(before["status"]).startswith("OK") and not (what == "run" and before["parts"][-1]["schedule"]["steps_hold"] < asked)     # a 'run' may be asked to go on for longer
if before is not None and before.get("go_on_from") and not done:
    state, why = place / before["go_on_from"], "pilot goes on"
elif what in ("still", "run"):
    state, why = place / last("load")["go_on_from"], "servo pilot"
elif what == "twice":
    state, why = place / last(name[:-1])["go_on_from"], "the same hold twice as long"
lid = dict(slow_at=0.10, slow_factor=0.5, servo_kp=kp); lid.update(q.get("load", {}) if what == "load" else {})
t = time.time()
if done:                                                                      # only read
    r = before
else:
  r = eng.run_bed(bed, place, name=name, target_gpa=0.30, platen_mach=0.01, **lid, stop_after="load" if what == "load" else "hold", hold_steps=most * 6 // q["cells"], damp_hold=0.05, state_every_steps=0 if what != "load" else 10000,
                engine_options=dict(contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap", n_colours=(q["colours"],), list_fraction=q["lists"], transfer="double"), resume=None if state is None else str(state), allow_change=why)
rec = last(name)
out = dict(bed=which, step=what, kp=kp, mean=mean, status=r["status"], seconds=round(time.time() - t))
if r["status"] == "OK":
    s = rec["parts"][-1]["schedule"]
    with np.load(place / rec["go_on_from"], allow_pickle=False) as st:
        z, height = (st["x"][:, 2].astype(float) - bed.z_floor) * bed.lx_um, (float(st["host"][0]) - bed.z_floor) * bed.lx_um
    got = rn.porosities(z, bed.body_pvol[bed.body] * bed.lx_um ** 3, height, bed.lx_um, q["cut"])
    frames = [f for part in rec["parts"] if (place / part["frames"]).exists() for f in map(json.loads, (place / part["frames"]).read_text().splitlines()) if part["used_to_step"] is None or f["steps"] <= part["used_to_step"]]
    hold = [f for f in frames if f["phase"] == "hold"]
    out.update(steps_load=s["steps_load"], steps_hold=s["steps_hold"], still=s["still"], inner_pct=got["inner_pct"], whole_pct=got["whole_pct"], height_um=height, highest_mpa=1e3 * max(f["p_lid_max_gpa"] for f in (hold or frames)),
               highest_after_30_frames_mpa=1e3 * max([f["p_lid_max_gpa"] for f in hold[30:]] or [0]), lost=frames[-1]["surface_points_lost"], list_use=max(f["list_use"] for f in frames), painted=frames[-1]["recolourings"])
print("RESULT " + json.dumps(out), flush=True)
with open(W / "results.jsonl", "a") as fh:
    fh.write(json.dumps(out) + "\n")
