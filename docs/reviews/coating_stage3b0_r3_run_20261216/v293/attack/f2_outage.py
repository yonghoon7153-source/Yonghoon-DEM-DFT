"""F2: one cause, several requests.  For a while the file server is slow for everything that changes something: from the k-th changing request
of a worker's start on, m of them in a row report a time-out - and are done afterwards, in the order in which they were sent.  Looking
(lstat, listing, reading) goes on as usual (served from memory).  One worker, then - after everything has been done - a second one of the
same attempt.  Two servers: 'in order' = what was late is done before the first later request that is answered in time; 'overtaken' = it
is done after the worker has ended.

For every k and m: is the attempt's name taken afterwards although nothing was computed, and did the first worker's log say so?

    python3 f2_outage.py --tree new | old
"""
from __future__ import annotations

import argparse
import collections
import shutil
import tempfile
from pathlib import Path

import a1_steps as st


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="new")
    ap.add_argument("--show", type=int, default=1, help="examples for every request it can begin with")
    a = ap.parse_args()
    _t, drv, ctl = st.make(a.tree)
    print(f"tree={a.tree}")
    with ctl.patched():
        for fifo in (True, False):
            one_server(ctl, fifo, a.show)
    return 0


def one_server(ctl, fifo: bool, show: int) -> None:
    tally: collections.Counter = collections.Counter()
    where: dict = {}
    if True:
        for m in (1, 2, 3, 4, 6, 1000):
            for k in range(1, 60):
                td = tempfile.mkdtemp(prefix="atk_", dir=st.shm())
                ws = ctl.begin(Path(td), 2)
                w, other = ws
                n = 0
                hit = None
                while not w.ended:
                    kind, path = w.want
                    fault = None
                    if kind in st.CHANGES:
                        n += 1
                        if k <= n < k + m:
                            # a file cannot be opened, written or closed later on by a request alone: it just fails
                            fault = "before" if kind in ("open", "write", "close", "fsync", "rmtree") else "late"
                            hit = hit or f"{kind} {st.short(Path(path).name)}"
                        elif fifo and n >= k + m:
                            while ctl.pending:
                                ctl.land(0)
                    if kind == "compute":
                        break                      # the start went well: the endings are not looked at here
                    ctl.resume(w, fault)
                if hit is None or not w.ended:
                    w.gone = True
                    for x in ws:
                        while not x.ended:
                            x.gone = True
                            ctl.resume(x)
                    shutil.rmtree(td, ignore_errors=True)
                    if hit is None:
                        break
                    tally[f"m={m}: started all the same"] += 1
                    continue
                before = sorted(ctl.shown())
                while ctl.pending:
                    ctl.land(0)
                after = sorted(ctl.shown())
                st.run_to_end(ctl, other)
                said = "stays closed" in "\n".join(w.log)
                taken = bool(after)
                res = ("closed, not said" if not said else "closed, said") if taken else ("free, but called closed" if said else "free")
                tally[f"m={'all' if m == 1000 else m}: {res}"] += 1
                if res == "closed, not said":
                    where.setdefault(hit, []).append("all" if m == 1000 else m)
                    if len(where[hit]) <= show and fifo:
                        print(f"-- from '{hit}' on {m} changing request(s) late: when the worker ended {before}, later {after}; the next worker: {other.result}")
                        for i, kind, what, f in ctl.trace:
                            if i == 0 and kind not in st.LOOKS:
                                print(f"     {kind:12s} {st.short(what)}{'   <-- ' + f if f else ''}")
                        for ln in w.log:
                            print("     log:", ln[:300])
                for x in ws:
                    x.join(5)
                shutil.rmtree(td, ignore_errors=True)
    print(f"== {'in order' if fifo else 'overtaken'}")
    for key, v in sorted(tally.items()):
        print(f"  {v:4d}  {key}")
    for hit, ms in sorted(where.items()):
        print(f"   closed without a word when it begins at '{hit}': number of late requests {ms}")


if __name__ == "__main__":
    raise SystemExit(main())
