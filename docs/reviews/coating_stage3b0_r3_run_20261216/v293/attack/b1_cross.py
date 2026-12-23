"""B1, crosswise: A runs to its k-th simple command, B runs to its j-th, A goes on to its end, B goes on to its end - or both take
turns at several places (--turns).  k and j are places at which the queries, their answers and the files made of them are handled.
Same process number in both ($$ = 2, each in a PID namespace of its own).

    python3 b1_cross.py --tree old --pair p101 --runs 120 --seed 1        the finding must be seen here (else this search is blind)
    python3 b1_cross.py --tree new --pair p101 --runs 400 --seed 1
"""
from __future__ import annotations

import argparse
import collections
import os
import random
import re
import subprocess
import time

import common
from b1_pairs import kind, p101

HOT = re.compile(r"sacct|squeue|SACCT_OUT|ACC_ROUND|SUBMIT_ACC|acc_line|acc_n=|acc=|copy|\bcur\b|job_accounting|own_folder|CALL|\bmv\b|\brm\b|rerun-check|env-change-check|mkdir|SQ_ERR|write_sbatch|tail -c|record_submission|sbatch")


class Held:
    """One command that stops at given places."""

    def __init__(self, s, cmd, places) -> None:
        self.s, self.places = s, list(places)
        self.g = s._gate()
        gate = (self.g / "gate.sh").read_text().replace('if [ "$n" = "${GATE_AT:-0}" ]; then', 'if [ -e "$GATE/at_$n" ]; then')
        gate = gate.replace('while [ ! -e "$GATE/go" ]', 'while [ ! -e "$GATE/go_$n" ]')
        (self.g / "gate.sh").write_text(gate)
        for k in self.places:
            (self.g / f"at_{k}").touch()
        self.said = self.g / "said"
        env = dict(s.env, BASH_ENV=str(self.g / "gate.sh"), GATE=str(self.g))
        self.fh = open(self.said, "wb")
        self.p = subprocess.Popen(s.argv(cmd), env=env, stdout=self.fh, stderr=subprocess.STDOUT)
        self.where = None

    def on(self) -> bool:
        """Goes on to its next place or its end; True = it has ended."""
        if self.where is not None:
            (self.g / "reached").unlink(missing_ok=True)
            (self.g / f"go_{self.where}").touch()
        t0 = time.time()
        while self.p.poll() is None and time.time() - t0 < 300:
            if (self.g / "reached").exists():
                n = int((self.g / "reached").read_text(errors="replace").split("\t")[0])
                if n != self.where:
                    self.where = n
                    return False
            time.sleep(0.004)
        self.p.wait(timeout=10)
        self.fh.close()
        return True

    def end(self) -> tuple[int, str]:
        while not self.on():
            pass
        return self.p.returncode, self.said.read_text(encoding="utf-8", errors="replace")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="new")
    ap.add_argument("--pair", default="p101")
    ap.add_argument("--runs", type=int, default=50)
    ap.add_argument("--seconds", type=float, default=1e9)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--turns", type=int, default=2, help="places at which each of the two stops, at most")
    ap.add_argument("--show", type=int, default=2)
    a = ap.parse_args()
    t, drv = common.load(a.tree)
    r1 = drv.spec_by_tag()["R1"]["arm_id"]
    again = ("rerun", "--arm", r1, *t._V28_GO)
    kinds = {n: t._v29_kinds(drv)[n][2] for n in range(3)}
    where, cmds, want = {
        "p101": (lambda: p101(t, drv), [("status",), again], ["700001"]),
        "one": (lambda: kind(t, drv, 1), [("status",), kinds[1], kinds[1]], ["700001"]),
        "nine": (lambda: kind(t, drv, 2), [("status",), kinds[2], kinds[2]], ["700001"]),
        "launch": (lambda: kind(t, drv, 0), [("status",), kinds[0], kinds[0]], ["700001"]),
    }[a.pair]
    s = where()
    tally: collections.Counter = collections.Counter()
    shown: collections.Counter = collections.Counter()
    t0 = time.time()
    try:
        s.keep()
        hot = {}
        for c in set(cmds):
            s.back()
            hot[c] = [(n, line, cmd) for n, line, _d, cmd in s.steps(*c) if HOT.search(cmd)]
        print(f"tree={a.tree} pair={a.pair}: hot places", {c[0]: len(v) for c, v in hot.items()}, flush=True)
        n = 0
        for i in range(a.runs):
            if time.time() - t0 > a.seconds:
                break
            rnd = random.Random(f"{a.seed}:{i}")
            s.back()
            two = [cmds[0], cmds[1]] if a.pair == "p101" else rnd.sample(cmds, 2)
            rnd.shuffle(two)
            stops = [sorted(rnd.sample([x[0] for x in hot[c]], min(len(hot[c]), rnd.randint(1, a.turns)))) for c in two]
            held = [Held(s, c, st) for c, st in zip(two, stops)]
            live = [0, 1]
            order = []
            while live:
                j = rnd.choice(live)
                order.append(j)
                if held[j].on():
                    live.remove(j)
            got = [(h.p.returncode, h.said.read_text(encoding="utf-8", errors="replace")) for h in held]
            n += 1
            bad = []
            if s.false_lines():
                bad.append(("FALSE_STATE", s.false_lines()))
            sub = s.slurm.submitted()
            only_status = all(c[0] == "status" for c in two)
            if sub != ([] if only_status and a.pair != "p101" else want):
                bad.append(("SUBMISSIONS", (sub, "wanted", want)))
            if s.left():
                bad.append(("LEFT", s.left()))
            tally[" ".join(f"{c[0]}:{g[0]}" for c, g in sorted(zip(two, got)))] += 1
            for b, why in bad:
                tally[b] += 1
                if shown[b] < a.show:
                    shown[b] += 1
                    print(f"-- {b} in run {a.seed}:{i}: {why}")
                    for c, st, g in zip(two, stops, got):
                        txt = {x[0]: x for x in hot[c]}
                        print(f"     {c[0]} (rc={g[0]}) stopped at", [(txt[k][1], txt[k][2][:70]) for k in st])
                        print("        said:", g[1].strip().splitlines()[-2:])
                    print("     order of turns:", order, flush=True)
        print(f"tree={a.tree} pair={a.pair} runs={n} seconds={time.time() - t0:.0f} {dict(sorted(tally.items()))}", flush=True)
    finally:
        s.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
