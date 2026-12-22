"""EXP 3.  The tool's own claim_submission (unchanged code) in 2-3 threads that are let on one file operation at a time in a random order, beside a
runner (record_submission and set_marker_aside line by line, in Python).  Any operation may fail (before or after it was done), any actor may be killed at any operation
(nothing of it runs any more, not even its clean-up).  Asked: does more than one job go on, does a job go on whose number is not in the marker, now or
at the end.   argv: seed, rounds, fault rate, kill rate, links (1/0/2 = every second fails)"""
from c291 import *
import random, threading, errno, itertools
seed, rounds, pf, pk, links = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
rng = random.Random(seed)
class Killed(BaseException): pass
loc = threading.local()
real = dict(listdir=os.listdir, link=os.link, replace=os.replace, read_bytes=Path.read_bytes, mkdir=Path.mkdir, touch=Path.touch, stat=Path.stat, unlink=Path.unlink, rmdir=Path.rmdir)
class Actor(threading.Thread):
    def __init__(self, name, fn): super().__init__(daemon=True); self.nm, self.fn = name, fn; self.go = threading.Semaphore(0); self.at = threading.Semaphore(0); self.done = False; self.dead = False; self.res = None; self.ops = 0
    def run(self):
        loc.a = self; self.go.acquire()
        try: self.res = self.fn()
        except Killed: self.res = "KILLED"
        except BaseException as exc: self.res = f"RAISED {type(exc).__name__}: {exc}"
        self.done = True; self.at.release()
def point(op):
    a = getattr(loc, "a", None)
    if a is None: return None
    if a.dead: raise Killed()
    a.op = op; a.ops += 1; a.at.release(); a.go.acquire()
    if a.dead: raise Killed()
    r = a.rng.random()
    return "before" if r < pf / 2 else "after" if r < pf else None
def wrap(name, fault=True):
    fn = real[name]
    def w(*x, **k):
        if getattr(loc, "a", None) is None: return fn(*x, **k)
        how = point(name)
        if name == "link" and (links == 0 or (links == 2 and loc.a.rng.random() < .5)): raise OSError(errno.EPERM, "no link")
        if fault and how == "before": raise OSError(errno.EIO, "synthetic")
        r = fn(*x, **k)
        if fault and how == "after": raise OSError(errno.EIO, "synthetic, done all the same")
        return r
    return w
os.listdir = wrap("listdir", False); os.link = wrap("link"); os.replace = wrap("replace")
Path.read_bytes = wrap("read_bytes", False); Path.mkdir = wrap("mkdir"); Path.touch = wrap("touch"); Path.stat = wrap("stat", False); Path.unlink = wrap("unlink", False); Path.rmdir = wrap("rmdir")
def plain_write(path, data):
    point("write"); 
    with open(path, "wb") as fh: fh.write(data)
drv._atomic_write_bytes = plain_write
def num(m):
    try: return drv.marker_number(m)
    except OSError: return None
def record(mark, jid):
    """record_submission of r3_run.sh"""
    new = mark.with_name(mark.name + ".new_1"); now = num(mark)
    if now is None:
        plain_write(new, f"{jid}\n".encode())
        try: os.link(new, mark)
        except OSError:
            turn = mark.with_name(f".{mark.name}.turn")
            try: turn.mkdir()
            except OSError: pass
            else:
                try: mark.touch(exist_ok=False)
                except OSError: pass
                try: ex = mark.exists()
                except OSError: ex = False
                if ex and num(mark) is None:
                    try: os.replace(new, mark)
                    except OSError: pass
                try:
                    if mark.stat().st_size == 0: mark.unlink()
                except OSError: pass
                try: turn.rmdir()
                except OSError: pass
        try: new.unlink()
        except OSError: pass
        now = num(mark)
    return 0 if now == jid else 3 if now else 1
if os.environ.get("MUT") == "no_turn": drv._number_in_turn = lambda new, mark: os.replace(new, mark)        # the plan to the letter: look, then rename
if os.environ.get("MUT") == "not_first": Path.touch = lambda self, *a, **k: None                              # in the turn, but the marker is not made first
tally = collections.Counter(); bad = []; most = 0; root = Path(tempfile.mkdtemp(dir="/dev/shm", prefix="c291_")); t0 = time.time()
try:
    for n in range(rounds):
        if time.time() - t0 > float(os.environ.get("BUDGET", "80")): break
        d = root / f"r{n}"; d.mkdir(); mark = d / "jobid.txt"
        first = rng.choice((None, "", " \n", "500\n", "abc\n")); 
        if first is not None: mark.write_text(first)
        if rng.random() < .1: (d / ".jobid.txt.turn").mkdir()     # left by a killed process, young
        born = threading.Event(); acts = []; njob = rng.choice((2, 2, 3))
        aside = first == "500\n" or rng.random() < .3
        def runner(mark=mark, aside=aside, first=first):
            had = num(mark)
            if had == "500":
                try: os.replace(mark, mark.with_name("jobid.txt.over_500"))
                except OSError: pass
                if num(mark) == "500": return "STOP not renamed"
            born.set(); return record(mark, "700001")
        for j in range(njob):
            def job(j=j, mark=mark):
                if j == 0:
                    while not born.is_set(): point("not submitted yet")
                return drv.claim_submission(mark, str(700001 + j)) or "GO"
            acts.append(Actor(f"job{700001 + j}", job))
        acts.append(Actor("runner", runner))
        for a in acts: a.rng = random.Random(rng.random()); a.start(); a.go.release(); a.at.acquire()
        order = []; weight = {a: rng.random() ** 2 + .02 for a in acts}      # some are much slower than the others
        steps = 0
        while True:
            live = [a for a in acts if not a.done]
            if not live or steps > 4000: break
            if all(getattr(a, "op", "") == "not submitted yet" for a in live): 
                for a in live: a.dead = True
            a = rng.choices(live, [weight[x] for x in live])[0]
            if rng.random() < pk: a.dead = True
            order.append((a.nm, a.op)); a.go.release(); a.at.acquire(); steps += 1
        most = max(most, steps); go = [a.nm[3:] for a in acts if a.res == "GO"]; got = drv.marker_number(mark)
        why = []
        if len(go) > 1: why.append("TWO GO ON")
        if go and go != [got]: why.append(f"{go} goes on, the marker holds {got}")
        rr = [a.res for a in acts if a.nm == "runner"][0]
        if rr == 0 and got != "700001": why.append(f"the runner recorded 700001, the marker holds {got}")
        if any(str(a.res).startswith("RAISED") for a in acts): why.append(str([a.res for a in acts]))
        tally[("GO" if go else "nobody") + f", runner {rr}"] += 1; tally["rounds"] += 1
        if why: bad.append((n, first, why, [(a.nm, a.res) for a in acts], order))
        shutil.rmtree(d)
finally: shutil.rmtree(root, ignore_errors=True)
print(f"seed {seed}, faults {pf}, kills {pk}, links {links}: {dict(sorted(tally.items()))} | longest {most} operations | WRONG {len(bad)} | {time.time()-t0:.0f} s", flush=True)
for b in bad[:2]: print("   ", b[:4]); print("      ", " ".join(f"{a}:{o}" for a, o in b[4])[:1500])
