"""A synthetic bed of the registered size: do the cells close, how long do the verdicts and files take, how big are they?  No DEM, no result.

    python3 full_size_bed_v71.py make BED.json    # numpy + scipy: three random point sets, Laguerre faces from scripts/req04_area_ratio.py
    python3 full_size_bed_v71.py run  BED.json    # standard library: one bed, four runs (W 0.11, 0.28, 0.56 and the comparison arm), eight cells

The script of docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/after_fix/full_size_bed.py with one thing added for v7.1: the run carries the number of
faces and the fingerprint of the face list.  Points are uniform random numbers and every size is the same, so this says nothing about a real bed.
"""
import gzip, hashlib, json, math, resource, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))


def make(out):
    import numpy as np
    import req04_area_ratio as ar
    L, zhi, n = 12.0, 13.0, 2112
    total, worst = 0, [0.0, 0.0, 0.0]
    for seed in range(3):
        rng = np.random.default_rng(seed)
        pos = np.column_stack([rng.uniform(0, L, n), rng.uniform(0, L, n), rng.uniform(.2, zhi - .2, n)])
        t = ar.tessellate(pos, L, L, 0.0, zhi, margin=2.5)
        faces, S, A = [], np.zeros((n, 3)), np.zeros(n)
        for (i, j), f in sorted(t["faces"].items()):
            images = [pos[j] - pos[i] + np.array([a * L, b * L, 0]) for a in (-1, 0, 1) for b in (-1, 0, 1)]
            v = next(x for x in images if abs(np.linalg.norm(x) - f["dist"]) < 1e-9)
            u = v / np.linalg.norm(v)
            S[i] += f["area"] * u; S[j] -= f["area"] * u; A[i] += f["area"]; A[j] += f["area"]
            worst[2] = max(worst[2], abs(float(u @ u) - 1.0))
            faces.append((int(i) + 1, int(j) + 1, float(f["area"]), float(f["dist"]), [float(x) for x in u], [float(x) for x in pos[i] + 0.5 * v]))
        edge, rel = t["boundary_cell"], np.abs(S) / A[:, None]
        share = min(min(a / A[i - 1], a / A[j - 1]) for i, j, a, _d, _u, _c in faces)
        worst[0], worst[1] = max(worst[0], rel[~edge].max()), max(worst[1], rel[edge][:, :2].max())
        total += len(faces)
        print(f"bed {seed}: {len(faces)} faces, {int(edge.sum())} edge cells | open part of a cell / its area: inner x y z {rel[~edge].max():.1e}, edge x y {rel[edge][:, :2].max():.1e} "
              f"(edge z {rel[edge][:, 2].max():.2f}) | smallest face / its cell {share:.1e}")
        if seed == 1:
            order = sorted(sorted(range(len(faces)), key=lambda k: faces[k][3])[:10432])      # the nearest pairs are bonded
            a = np.exp(rng.uniform(math.log(.02), math.log(.35), len(order)))
            bed = dict(faces=faces, boundary=[bool(b) for b in edge], bonds=[[faces[k][0], faces[k][1], float(x)] for k, x in zip(order, a)],
                       force=rng.normal(0, 40, (len(order), 4)).tolist())
    Path(out).write_text(json.dumps(bed), encoding="utf-8")
    print(f"{total} faces in three beds | largest open part: inner {worst[0]:.1e}, edge x y {worst[1]:.1e} | largest | |n|^2 - 1 | {worst[2]:.1e}")


def run(source):
    import req04_weak_boundary as wb
    import test_req04_weak_boundary as T
    D = json.loads(Path(source).read_text(encoding="utf-8"))
    text = lambda v: tuple(map(wb.canon, v))
    parts = tuple(wb.Particle(p + 1, "0.51", b) for p, b in enumerate(D["boundary"]))
    faces = tuple(wb.RawFace(k + 1, i, j, wb.canon(A), wb.canon(d), text(v), text(c)) for k, (i, j, A, d, v, c) in enumerate(D["faces"]))

    def one(arm, W, dead):
        a = [x for _i, _j, x in D["bonds"]] if arm == "main" else [0.25] * len(D["bonds"])
        b = wb.log_radius_bins(a, "0.51")
        F = {u: wb.critical_force_nN(u, W) for u in set(b.a_used)}
        bonds = tuple(wb.RawBond(k + 1, i, j, q, u, F[u]) for k, ((i, j, _x), q, u) in enumerate(zip(D["bonds"], b.a_req, b.a_used)))
        force = {k + 1: text(v) for k, v in enumerate(D["force"]) if k + 1 not in dead}
        holds = {s: wb.Hold(T.records(s), T.END[s], T.sha(arm + W + s), force, "qualified") for s in wb.HOLDS}
        return wb.RunInput(arm, "10", "211", W, parts, faces, bonds, tuple((d, 9000) for d in dead), 5000, T.sha(arm + W), holds, (T.sha("x"), 8, "1e-5"), "dump_rebuild", "MDR", (len(faces), wb.face_list_sha256(faces)))

    runs = [one("main", "0.11", range(1, 300)), one("main", "0.28", ()), one("main", "0.56", ()), one("comp_fixed025", "0.11", range(1, 40))]
    t = time.time()
    pack = wb.package(wb.Plan(T.SEEDS, len(parts)), runs, T.TESTS)
    t = time.time() - t
    kinds = ("faces.csv", "table.csv", "sentences.txt")
    go = [x for x in T.read_csv(pack.files["verdicts.csv"])[1] if x["verdict"] == "GO"]
    size = [sum(len(v) for k, v in pack.files.items() if k.endswith(x)) / len(go) / 1e6 for x in kinds]
    gz = [sum(len(gzip.compress(v, 9)) for k, v in pack.files.items() if k.endswith(x)) / len(go) / 1e6 for x in kinds]
    print(f"Python {sys.version.split()[0]}: {len(faces)} faces, {len(D['bonds'])} bonds | {len(go)} cells GO in {t:.1f} s, peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MB")
    print("MB per cell: " + ", ".join(f"{k} {a:.3f} (gz {b:.3f})" for k, a, b in zip(kinds, size, gz)) + f" | 72 cells {72 * sum(size) / 1e3:.2f} GB (gz {72 * sum(gz) / 1e3:.2f})")
    print("sha256 of all files together " + hashlib.sha256(b"".join(pack.files[k] for k in sorted(pack.files))).hexdigest())


if __name__ == "__main__":
    {"make": make, "run": run}[sys.argv[1]](sys.argv[2])
