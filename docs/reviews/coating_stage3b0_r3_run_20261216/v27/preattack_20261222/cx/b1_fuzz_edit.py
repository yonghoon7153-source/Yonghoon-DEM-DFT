"""B1: a finished set (a first run, a rerun of R9, one arm with an older pin) written by the tool's own --run path; then ONE edit on
disk to a record or to a hash note, at random.  Every path must stop.  Edits: byte flip, deletion, insertion, truncation, JSON value
change, file swapped with another arm's / attempt's, file removed."""
from common import *
import random, copy
rnd = random.Random(20261222)
base = W / "out" / "b1_base"
shutil.rmtree(base, ignore_errors=True)
def make(sp, att):
    v = VALS[sp["tag"]]
    if sp["tag"] == "R9" and att == 1:
        return T.make_receipt(drv, "R9", vals=v, core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))
    return T.make_receipt(drv, sp["tag"], vals=v, attempt=att)
with fake_arm(make):
    assert drv.main(["--run", "--out", str(base), "--workers", "1", "--arms", "all"]) == 0
with fake_arm(make, job="900002"):
    assert drv.main(["--run", "--out", str(base), "--workers", "1", "--attempt", "2", "--arms", AID["R9"]]) == 0
print("base", verdict(base), cli("--verify-out", "--out", str(base))[0])
recs = sorted(p.relative_to(base) for p in base.glob("*/attempt_*/*.json"))
notes = sorted(p.relative_to(base) for p in base.glob("*/*.record_hashes.json"))
def mutate(p, how, out):
    b = p.read_bytes()
    if how == "flip":
        i = rnd.randrange(len(b)); c = bytes([b[i] ^ (1 << rnd.randrange(7))]); p.write_bytes(b[:i] + c + b[i+1:])
    elif how == "delete":
        i = rnd.randrange(len(b)); p.write_bytes(b[:i] + b[i+1:])
    elif how == "insert":
        i = rnd.randrange(len(b)); p.write_bytes(b[:i] + b" " + b[i:])
    elif how == "cut":
        p.write_bytes(b[: rnd.randrange(len(b))])
    elif how == "remove":
        p.unlink()
    elif how == "swap":
        q = out / rnd.choice([r for r in recs if r.name == p.name and out / r != p]); p.write_bytes(q.read_bytes())
    elif how == "number":
        o = json.loads(b)
        leaves = []
        def walk(x, path):
            if isinstance(x, dict):
                for k, v in x.items(): walk(v, path + [k])
            elif isinstance(x, list):
                for i, v in enumerate(x): walk(v, path + [i])
            elif isinstance(x, (int, float, bool)): leaves.append(path)
        walk(o, [])
        if not leaves: return False
        path = rnd.choice(leaves); y = o
        for k in path[:-1]: y = y[k]
        y[path[-1]] = (not y[path[-1]]) if isinstance(y[path[-1]], bool) else y[path[-1]] + 1
        p.write_text(json.dumps(o, indent=2, ensure_ascii=False) + "\n")
    return p.read_bytes() != b if p.exists() else True
res, leaks = {}, []
N = int(sys.argv[1])
for i in range(N):
    kind = "record" if rnd.random() < 0.7 else "note"
    rel = rnd.choice(recs if kind == "record" else notes)
    how = rnd.choice(["flip", "delete", "insert", "cut", "remove", "swap", "number"] if kind == "record" else ["flip", "delete", "insert", "cut", "remove"])
    out = Path("/dev/shm") / f"b1_{os.getpid()}"
    shutil.rmtree(out, ignore_errors=True); shutil.copytree(base, out)
    if not mutate(out / rel, how, out):
        continue
    v, cls = verdict(out)
    ok = v == drv.VERDICT_TECH
    vr = cli("--verify-out", "--out", str(out))[0]
    if ok and i % 6 == 0:
        kw = dict(out_dir=out, run_dir=out.parent, extra_paths=[], deny_tokens=[])
        f = drv.make_bundle(dest=out.parent / f"b1f_{os.getpid()}.tgz", partial=False, **kw)
        p = drv.make_bundle(dest=out.parent / f"b1p_{os.getpid()}.tgz", partial=True, **kw)
        arm = rel.parts[0]
        rc = cli("--rerun-check", "--arm", arm, "--out", str(out))[0]
        with fake_arm(make):
            pass
        ok = f[0] == 2 and p[0] == 0 and "record_faults=0" not in p[1] and rc == 2
        for x in out.parent.glob(f"b1?_{os.getpid()}.tgz"): x.unlink()
    k = (kind, how)
    a = res.setdefault(k, [0, 0]); a[0] += 1; a[1] += bool(ok and vr == 2)
    if not (ok and vr == 2):
        same = False
        if kind == "note" and (out / rel).exists():
            try: same = json.loads((out / rel).read_bytes()) == json.loads((base / rel).read_bytes())
            except Exception: pass
        leaks.append((kind, how, str(rel)[-45:], v, vr, "note JSON equal" if same else "NOTE/RECORD DIFFERS"))
    shutil.rmtree(out, ignore_errors=True)
for k, (n, c) in sorted(res.items()):
    print(f"   {k[0]:6s} {k[1]:7s} edits {n:4d} stopped {c:4d}")
print("not stopped:", len(leaks)); 
for x in leaks[:10]: print("   ", x)
