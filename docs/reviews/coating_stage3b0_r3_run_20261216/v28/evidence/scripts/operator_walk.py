#!/usr/bin/env python3
"""Random walks of an operator through the real runner (coating r3 v2.8; DEVELOPMENT_DATA_ONLY, tests only): fake Slurm, a
stand-in arm function, no MPM step.  The launch was cut by the wall time: R1 and R2 hold a start record only, R4 never
started, the other six are done.  Steps, drawn at random: a status round, the accounting going away or coming back, rerun of
one of the three arms, a waiting job cancelled, a waiting job started - its arm runs clean, one storage operation of it
fails (the start, or the summary after it), or its process is cut after the start record.

Checked:
  one      at most one live job per arm; no arm computes more than twice in this pin
  starts   a submitted job is not refused by its own guard
  live     with the accounting answering and no live job, an arm that is neither done nor used up is submitted by the same
           command; from wherever the walk ends every such arm can still be finished
  verdict  PASS exactly when the three arms ended clean

    python3 -B docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/scripts/operator_walk.py <walks> <steps> <seed>
From the root of a tree with the v2.8 tests (the tool may be older: v2.7 breaks 'live' and 'starts')."""
from __future__ import annotations

import collections
import errno
import os
import random
import sys
import tempfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, "scripts")
import test_coating_mpm_stage3b0_r3 as T  # noqa: E402

DRV = T._drv()
IDS = {t: DRV.spec_by_tag()[t]["arm_id"] for t in T.TAGS}
ARMS = ("R1", "R2", "R4")


class Walk:
    def __init__(self, td: str, rng: random.Random, tally: collections.Counter, broken: list) -> None:
        rest = [t for t in T.TAGS if t not in ARMS]
        suite = {**T._v28_done(DRV, rest), **T._v28_cut(DRV, ["R1", "R2"], env=DRV.env_record())}
        self.slurm, _run, self.out, self.env = T._v28_folder(DRV, Path(td), suite)
        self.slurm.over(T._V28_LAUNCH, "TIMEOUT")
        self.rng, self.tally, self.broken = rng, tally, broken
        self.live: dict[str, str] = {}
        self.computed = collections.Counter({"R1": 1, "R2": 1})
        self.down = False
        self.trace: list[str] = []

    def check(self, kind: str, ok: bool, what: object) -> None:
        self.tally[kind] += 1
        if not ok:
            self.broken.append((kind, what, list(self.trace)))

    def cls(self, tag: str) -> str:
        fin = DRV.resolve_suite(DRV.load_out(self.out), accounting=DRV.load_accounting(self.out))["per_arm"][IDS[tag]]
        return fin["class"]

    def attempts(self, tag: str) -> set[str]:
        return {p.name for p in (self.out / IDS[tag]).glob("attempt_*") if p.is_dir()}

    def rerun(self, tag: str) -> str | None:
        before = self.slurm.submitted()
        p = T._rsh(self.env, "rerun", "--arm", IDS[tag], *T._V28_GO)
        new = [j for j in self.slurm.submitted() if j not in before]
        self.trace.append(f"rerun {tag}: rc {p.returncode}, {len(new)} submitted")
        if new:
            self.check("one", tag not in self.live.values(), p.stdout[-200:])
            self.live[new[0]] = tag
            self.slurm.queued(new[0])
            return new[0]
        used_up = self.cls(tag) in ("OK", "FAIL") or self.computed[tag] >= 2
        if self.down or used_up or tag in self.live.values():
            self.tally["refused with a cause"] += 1
        else:
            self.check("live", False, (tag, self.cls(tag), p.stdout.strip().splitlines()[-1][:200]))
        return None

    def cancel(self, jid: str) -> None:
        self.trace.append(f"cancel {self.live.pop(jid)}")
        self.slurm.over(jid, "CANCELLED by 1000")

    def start(self, jid: str, how: str) -> int:
        tag = self.live.pop(jid)
        self.slurm.queued(jid, "RUNNING")
        k, n = self.rng.choice((1, 2, 3, 4)), [0]   # reserve, hash note, start record; 4 = the summary after an undone start
        real_replace, real_write = os.replace, DRV.AttemptWriter.write

        def replace(a, b, *x, **y):
            n[0] += 1
            if how == "storage" and n[0] == k:
                raise OSError(errno.EIO, "synthetic")
            return real_replace(a, b, *x, **y)

        def write(writer, name, obj):
            if how == "cut" and not (name == DRV.RUN_RECORD_NAME and obj.get("cause") == "STARTED"):
                raise SystemExit(9)   # the process is gone before any ending
            return real_write(writer, name, obj)
        was = self.attempts(tag)
        with mock.patch.object(os, "replace", replace), mock.patch.object(DRV.AttemptWriter, "write", write):
            try:
                rc, said = T._v28_job(DRV, self.slurm, jid)
            except SystemExit:
                rc, said = 9, "cut"
            except OSError:
                rc, said = 1, "the driver ended on a storage error"
        got = self.attempts(tag) - was
        self.trace.append(f"job {tag} ({how}): rc {rc}, {len(got)} recorded")
        self.check("starts", "refused before any work" not in said, said[-200:])
        self.computed[tag] += len(got)
        self.check("one", self.computed[tag] <= 2, dict(self.computed))
        self.slurm.over(jid, "TIMEOUT" if how == "cut" and got else "COMPLETED" if rc == 0 else "FAILED")
        return rc

    def step(self) -> None:
        act = self.rng.choices(("status", "accounting", "rerun", "start", "cancel"), (2, 2, 6, 5, 2))[0]
        if act == "status":
            T._rsh(self.env, "status")
            self.trace.append("status")
        elif act == "accounting":
            self.down = not self.down
            self.slurm.down(self.down)
            self.trace.append(f"accounting {'away' if self.down else 'back'}")
        elif act == "rerun":
            self.rerun(self.rng.choice(ARMS))
        elif self.live:
            jid = self.rng.choice(sorted(self.live))
            self.cancel(jid) if act == "cancel" else self.start(jid, self.rng.choice(("clean", "clean", "storage", "cut")))

    def finish(self) -> None:
        self.down = False
        self.slurm.down(False)
        for jid in sorted(self.live):
            self.cancel(jid)
        T._rsh(self.env, "status")
        for tag in ARMS:
            if self.cls(tag) in ("OK", "FAIL") or self.computed[tag] >= 2:
                self.tally["done or used up at the end"] += 1
                continue
            jid = self.rerun(tag)
            self.check("live", jid is not None and self.start(jid, "clean") == 0 and self.cls(tag) == "OK", (tag, "at the end"))
        want = DRV.VERDICT_PASS if all(self.cls(t) == "OK" for t in ARMS) else DRV.VERDICT_TECH
        self.check("verdict", T._v28_verdict(DRV, self.out) == want, want)


def main() -> int:
    walks, steps, seed = (int(x) for x in sys.argv[1:4])
    tally: collections.Counter = collections.Counter()
    broken: list = []
    for w in range(walks):
        with tempfile.TemporaryDirectory() as td:
            walk = Walk(td, random.Random(seed * 1000 + w), tally, broken)
            for _ in range(steps):
                walk.step()
            walk.finish()
    kinds = collections.Counter(b[0] for b in broken)
    print(f"{walks} walks x {steps} steps, seed {seed}: checks {dict(sorted(tally.items()))} | broken {dict(sorted(kinds.items())) or 0}")
    for kind, what, trace in broken[:2]:
        print(f"  {kind}: {what}\n    after: {' · '.join(trace[-8:])}")
    return 1 if broken else 0


if __name__ == "__main__":
    raise SystemExit(main())
