"""Do all files that leave have the same bytes on every Python version, from the same input text?

    python3   same_bytes.py write INPUT.json            # one interpreter writes the input of the whole synthetic plan (36 runs, twice: clean and mixed) as text
    python3.8 same_bytes.py run   INPUT.json [OUT_DIR]  # any interpreter reads that text, makes every file, prints the digests (and writes the files)

The input is written once and read by all: a difference in the output is then a difference of the module, not of the generator.
"""
import hashlib, json, platform, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
sys.dont_write_bytecode = True
import req04_weak_boundary as wb


def write(path):
    import test_req04_weak_boundary as t

    def plain(run):
        d = run._asdict()
        d["holds"] = {s: dict(h._asdict(), forces=sorted(h.forces.items())) for s, h in run.holds.items()}
        return d
    data = dict(seeds=t.SEEDS, n_particles=t.PLAN.n_particles, force=t.FORCE_PAIRS, laguerre=t.TESTS.laguerre,
                clean=[plain(r) for r in t.campaign().values()], mixed=[plain(r) for r in t.mixed_campaign().values()])
    blob = json.dumps(data, ensure_ascii=False, sort_keys=True).encode("utf-8")
    Path(path).write_bytes(blob)
    print(f"Python {platform.python_version()} wrote the input: {len(blob)} bytes, sha256 {hashlib.sha256(blob).hexdigest()}")


def deep(x):
    return tuple(map(deep, x)) if isinstance(x, list) else x


def read_run(d):
    holds = {s: wb.Hold(deep(h["records"]), h["dump_step"], h["dump_sha256"], {b: deep(v) for b, v in h["forces"]}, h["rho_class"]) for s, h in d["holds"].items()}
    return wb.RunInput(**dict(d, holds=holds, particles=tuple(wb.Particle(*x) for x in deep(d["particles"])), faces=tuple(wb.RawFace(*x) for x in deep(d["faces"])),
                              bonds=tuple(wb.RawBond(*x) for x in deep(d["bonds"])), breaks=deep(d["breaks"]), setup=deep(d["setup"]), face_list=deep(d["face_list"])))


def run(path, out=None):
    blob = Path(path).read_bytes()
    D = json.loads(blob.decode("utf-8"))
    plan = wb.Plan({p: tuple(v) for p, v in D["seeds"].items()}, D["n_particles"])
    tests = wb.Tests({k: deep(v) for k, v in D["force"].items()}, deep(D["laguerre"]))
    digest = lambda files: hashlib.sha256(b"".join(k.encode("utf-8") + b"\0" + files[k] for k in sorted(files))).hexdigest()
    line = [f"Python {platform.python_version():7s} input {hashlib.sha256(blob).hexdigest()[:12]}"]
    for name in ("clean", "mixed"):
        pack = wb.package(plan, [read_run(d) for d in D[name]], tests)
        line.append(f"{name}: {len(pack.files)} files, {sum(map(len, pack.files.values()))} bytes, {digest(pack.files)} (inside {digest(dict(table=pack.inside, verdicts=pack.inside_verdicts))[:16]})")
        if out:
            for k, v in pack.files.items():
                p = Path(out) / name / k
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(v)
    print(" | ".join(line))


if __name__ == "__main__":
    {"write": write, "run": run}[sys.argv[1]](*sys.argv[2:])
