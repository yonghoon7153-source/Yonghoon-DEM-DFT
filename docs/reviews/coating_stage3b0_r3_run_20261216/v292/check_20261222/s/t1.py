from c291 import *
# the harness itself: a plain submission of each kind to its end, and the number of steps
for kind in (0, 1, 2):
    with tmp() as td:
        t0 = time.time(); f = F(td, kind)
        p = f.sh(*f.cmd); t1 = time.time()
        end = f.close(); print(f.label, "| rc", p.returncode, last(p)[:80], "| end:", end or "PASS, bundled", "| faults", f.faults(), "| computed", len(f.computed()), f"| {t1-t0:.1f} s, {time.time()-t1:.1f} s")
    with tmp() as td:
        f = F(td, kind); k = 1; steps = []
        lo, hi = 1, 200
        while lo < hi:
            mid = (lo + hi + 1) // 2
            f2 = tmp(); g = F(f2.name, kind); _p, where = g.paused(mid, lambda w: None); f2.cleanup()
            if where: lo = mid
            else: hi = mid - 1
        print("   steps:", lo)
