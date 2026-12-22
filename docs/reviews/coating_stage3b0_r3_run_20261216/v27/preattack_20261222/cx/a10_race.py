"""A10: readers (load_out / partial bundle) race three real writer processes; a record that is only being written must never read as damage,
and a receipt that is there must never read as missing."""
from common import *
import multiprocessing as mp, collections
REC = {t: T.make_receipt(drv, t, vals=VALS[t]) for t in ("R1", "R4", "R7")}
def writer(tag, root, stop):
    k = 0
    with fake_arm(lambda sp, att: REC[sp["tag"]]):
        while not stop.is_set():
            k += 1
            drv._run_one_worker((SPEC[tag], str(root / f"set_{tag}_{k}"), 1, None))
root = Path("/dev/shm") / f"race_{os.getpid()}"; root.mkdir()
stop = mp.Event()
ps = [mp.Process(target=writer, args=(t, root, stop)) for t in ("R1", "R4", "R7")]
for p in ps: p.start()
seen, t0, n, removed = collections.Counter(), time.time(), 0, 0
while time.time() - t0 < float(sys.argv[1]):
    # only the sets being written now (the newest per writer): nothing is ever removed in this version
    newest = {}
    for s in root.glob("set_*"):
        tag, k = s.name.split("_")[1:]
        if int(k) > newest.get(tag, (0, None))[0]: newest[tag] = (int(k), s)
    for s in [x[1] for x in newest.values()] * 4:
        try:
            inp = drv.load_out(s)
        except FileNotFoundError:
            removed += 1; continue          # the writer's own clean-up between listing and reading
        for aid, atts in inp.items():
            for a in atts:
                n += 1
                f = tuple(a["binding"]["faults"])
                k = ("fault " + ",".join(f)) if f else f"receipt={a['receipt'] is not None} open_end={a['binding']['open_end']} closed={a['binding']['closed']} cause={(a['run_record'] or {}).get('cause')}"
                if f and not s.exists(): k = "removed meanwhile"
                seen[k] += 1
stop.set()
for p in ps: p.join()
shutil.rmtree(root, ignore_errors=True)
print("reads", n, "sets removed while listing", removed)
for k, v in seen.most_common(): print("   ", v, k)
