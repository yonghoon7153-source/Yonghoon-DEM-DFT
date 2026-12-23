"""My own second reading of section 7-4 (v7.2), written from the registration text (L389 · L479 · L483 · L484 · L489 · L501) before looking at the module.

New against the v7.1 reader: a force component is there for every living bond of a hold or for none (else a damaged dump), every incoming step passes one
check (a whole number >= 0, narrow integer types included), a failed force source with an empty force table has nothing to compare, only requested radii that
read as positive numbers prove two bonds, and three reasons leave the house as one word.

Random beds: 1-4 defects on the four runs of one synthetic bed.  For every cell of the bed the text's verdict (GO / HOLD / N/A) is worked out here
from the raw input and compared with `decide`.  usage: second_reading.py <tree> <seed> <number of beds> [package: every k-th bed]
"""
import csv
import io
import math
import random
import re
import sys
from collections import Counter
from fractions import Fraction as F

import numpy as np

root = sys.argv[1]
sys.dont_write_bytecode = True
sys.path.insert(0, root + "/scripts")
import req04_weak_boundary as wb  # noqa: E402
import test_req04_weak_boundary as t  # noqa: E402

H = ("hold_2p5", "hold_3p0")
POP = {"hold_2p5": F(5, 2), "hold_3p0": F(3)}
BIG = F(sys.float_info.max)
NUM = re.compile(r"[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?\Z")
SHA = re.compile(r"[0-9a-f]{64}\Z")


def rd(x):
    """(value or None, kind)  kind: ok · none · nonfinite · word"""
    if x is None:
        return None, "none"
    if isinstance(x, bool):
        return None, "word"
    if isinstance(x, float) and not math.isfinite(x):
        return None, "nonfinite"
    s = str(x)
    if s.lower().lstrip("+-") in ("nan", "inf", "infinity"):
        return None, "nonfinite"
    if not NUM.match(s):
        return None, "word"
    v = F(s)
    return (None, "nonfinite") if abs(v) > BIG else (v, "ok")


def isint(x):
    return isinstance(x, int) and not isinstance(x, bool)


def step(x):
    """an incoming step: a whole number >= 0 that is not a truth value, as a Python integer; else None"""
    if isinstance(x, (bool, np.bool_)) or not isinstance(x, (int, np.integer)):
        return None
    return int(x) if int(x) >= 0 else None


def settled(records, P, start):
    """section 4-1: (end step or None, settled?)"""
    rows = [(step(a), rd(p)[0], rd(v)[0]) for a, p, v in records]
    first = next((k for k, r in enumerate(rows) if r[1] is not None and abs(r[1] - P) <= P / 100), None)
    if first is None:
        return None, False
    s0 = rows[first][0]
    end = s0 + 10000
    ok = not any(r[1] is None for r in rows[:first])
    if start is not None:
        ok = ok and rows[0][0] <= start + 100
    ok = ok and [r[0] for r in rows] == list(range(rows[0][0], rows[0][0] + 100 * len(rows), 100))
    win = rows[first:]
    if not ok or [r[0] for r in win] != [s0 + 100 * k for k in range(101)] or any(x is None or x <= 0 for r in win for x in r[1:]):
        return end, False
    mean = lambda col, a, b: sum((r[col] for r in win[a:b + 1]), F(0)) / (b - a + 1)  # noqa: E731
    good = abs(mean(1, 0, 100) - P) <= P / 100 and abs(win[100][1] - P) <= P / 100
    for col in (1, 2):
        good = good and abs(mean(col, 50, 100) - mean(col, 0, 50)) / mean(col, 0, 100) < F(1, 1000)
    return end, good


SOURCES = {"dump_rebuild": True, "bond_local_force": False}


class R:
    """one input, read by the text"""

    def __init__(self, ri, tags):
        self.ri = ri
        self.why = {s: set() for s in H}                       # own reasons: ("HOLD" | "N/A", name)
        self.bed = set()
        self.cmp = {}                                          # state -> {bond: (4 values)} when the dump can be compared and nothing is broken
        for kind, name, states in tags:
            for s in states:
                self.why[s].add((kind, name))
        both = lambda kind, name: [self.why[s].add((kind, name)) for s in H]  # noqa: E731
        if ri.force_source not in SOURCES:
            both("HOLD", "source word")
            both("N/A", "source test")
        elif not SOURCES[ri.force_source]:
            both("N/A", "source test")
        if ri.pressure_history not in ("MDR", "G-O 대리"):
            both("HOLD", "history word")
        S3 = step(ri.S3_step)
        s3 = S3 is not None
        if not s3:
            both("HOLD", "S3 step")
        if not (isinstance(ri.S3_dump_sha256, str) and SHA.match(ri.S3_dump_sha256)):
            both("N/A", "S3 dump")
        # forces as given
        rows = {}
        for s in H:
            h = ri.holds.get(s)
            if h is None or h.forces is None:
                continue
            if not isinstance(h.forces, dict):
                both("HOLD", "forces no table")
                continue
            rows[s] = {b: [(None, "none")] * 4 if r is None else [rd(x) for x in r] if isinstance(r, (tuple, list)) else [] for b, r in h.forces.items()}
            kinds = Counter(k for r in rows[s].values() for _v, k in r)
            if any(len(r) != 4 for r in rows[s].values()) or kinds["word"]:
                both("HOLD", "row")
            if kinds["nonfinite"]:
                both("HOLD", "nonfinite")
                self.bed.add("nonfinite")
        # settling
        end, dump, broken_records = {}, {}, False
        start, prior = S3, False
        for s in H:
            h = ri.holds.get(s)
            recs = h.records if h else ()
            if not isinstance(recs, tuple) or any(not isinstance(q, tuple) or len(q) != 3 or step(q[0]) is None for q in recs) or broken_records:  # not of the registered form
                broken_records = True
                both("HOLD", "records")
                end[s], dump[s] = None, "unknown"
                continue
            end[s], good = settled(recs, POP[s], start)
            if not good:
                self.why[s].add(("N/A", "unsettled"))
            if prior:
                self.why[s].add(("N/A", "prior"))
            prior = not good
            start = end[s]
            at = step(h.dump_step) if h else None
            if h and h.dump_step is not None and at is None:   # a step that is not a step: we do not know whether this is the dump of the end
                both("HOLD", "dump step")
                dump[s] = "none" if end[s] is None else "unknown"   # a hold that never reached its band has no end and so no dump of it (L484, second exception)
                continue
            dump[s] = "there" if h and end[s] is not None and at == end[s] and isinstance(h.dump_sha256, str) and SHA.match(h.dump_sha256) else "none"
            if dump[s] == "none":
                self.why[s].add(("N/A", "no dump"))
            if h and h.rho_class not in wb.RHO_CLASSES:
                both("HOLD", "rho word")
        self.end = end
        # breaks
        ids = {b.bond_id for b in ri.bonds}
        steps, bad = {}, False
        for e in ri.breaks:
            if isinstance(e, (tuple, list)) and len(e) == 2 and isint(e[0]) and e[0] in ids and step(e[1]) is not None and step(e[1]) > (S3 if s3 else -1):
                steps.setdefault(e[0], []).append(step(e[1]))
            else:
                bad = True
        broken = {}
        for b, at in steps.items():
            bad = bad or len(at) > 1
            if len(set(at)) == 1:
                broken[b] = at[0]
        if bad and ids:
            both("HOLD", "event")
        if not ids:
            both("N/A", "no bond")
            return
        # the dump against the events
        for s in H:
            dead = {b for b, a in broken.items() if end[s] is not None and a <= end[s]}
            live = ids - dead
            if dump[s] == "none":
                continue
            if dump[s] == "unknown" or not s3 or ri.force_source not in SOURCES or "sound" in self.__dict__:
                self.bed.add("not seen")
                continue
            given = ri.holds[s].forces
            if not SOURCES[ri.force_source] and (given is None or isinstance(given, dict) and all(k == "none" for r in rows.get(s, {}).values() for _v, k in r)):
                continue                                       # a failed source with nothing in it: nothing to compare with the dump
            if s not in rows:
                both("HOLD", "forces no table")
                self.bed.add("not seen")
                continue
            torn = {b for b, r in rows[s].items() if len(r) != 4}
            lost = live - set(rows[s])
            still = {b for b in dead & set(rows[s]) if b in torn or any(k != "none" for _v, k in rows[s][b])}
            unknown = set(rows[s]) - ids
            unread = {b for b in live & set(rows[s]) - torn if rows[s][b][0][0] is None and rows[s][b][0][1] != "nonfinite"}
            for name, x in (("lost", lost), ("still", still), ("unknown", unknown), ("unread", unread)):
                if x:
                    self.why[s].add(("HOLD", name))
            sound = live & set(rows[s]) - torn
            half = any(0 < sum(rows[s][b][c][1] in ("ok", "nonfinite") for b in sound) < len(sound) for c in range(4))
            if half:                                           # there for some living bonds only: a damaged dump
                both("HOLD", "half a component")
            if torn or lost or still or half:
                self.bed.add("not seen")
                continue
            if not dead and SOURCES[ri.force_source]:
                self.cmp[s] = {b: [v for v, _k in rows[s][b]] for b in live}


def pair(a, b, inner):
    out = []
    for c in range(4):
        have = {k for k in a if a[k][c] is not None and b[k][c] is not None}
        D = None if set(a) - have else max((max(abs(a[k][c]), abs(b[k][c])) for k in inner), default=F(0))
        if D and any(abs(a[k][c] - b[k][c]) > D / 200 for k in have):
            out.append("exceed")
        elif D and have == set(a):
            out.append("pass")
        else:
            out.append("na")
    return out


def expected(bed, tags):
    """bed = {key: [inputs]} -> {(key, state): verdict}"""
    runs = {k: [R(r, tags.get((k, m), ())) for m, r in enumerate(v)] for k, v in bed.items()}
    # one file read twice (inside this bed)
    seats = {}
    for k, v in runs.items():
        for r in v:
            for where, sha in [("S3", r.ri.S3_dump_sha256)] + [(s, r.ri.holds[s].dump_sha256 if r.ri.holds.get(s) else None) for s in H]:
                if isinstance(sha, str) and SHA.match(sha):
                    seats.setdefault(sha, {}).setdefault((k, where), []).append(r)
    twice = set()
    for at in seats.values():
        if len(at) > 1 and any(r.ri.bonds for v in at.values() for r in v):
            for (_k, where), v in at.items():
                for r in v:
                    for s in (H if where == "S3" else (where,)):
                        r.why[s].add(("N/A", "one file twice"))
                        if where != "S3":
                            r.cmp.pop(s, None)
                    r.bed.add("one file twice")
                    twice.add(id(r))
    main = [r for k, v in runs.items() if k[0] == "main" for r in v]
    comp = [r for k, v in runs.items() if k[0] != "main" for r in v]
    stop = set()
    if any(len(v) > 1 for k, v in runs.items() if k[0] == "main"):
        stop.add("two inputs")
    for r in main:
        stop |= r.bed

    def setup(r):
        x = r.ri.setup
        exe, mpi, dt = x
        return exe if isinstance(exe, str) and SHA.match(exe) else None, mpi if isint(mpi) and mpi > 0 else None, rd(dt)[0] or None          # a step of 0 is not a step
    text = lambda x: rd(x)[0] if rd(x)[0] is not None else repr(x)  # noqa: E731
    lists = lambda r: tuple(sorted((b.bond_id, b.i, b.j, str(text(b.a_req_um)), str(text(b.a_used_um))) for b in r.ri.bonds))  # noqa: E731
    parts = lambda r: tuple(sorted((p.pid, rd(p.R_um)[0], bool(p.boundary)) for p in r.ri.particles))  # noqa: E731
    faces = lambda r: tuple(sorted((f.face_id, f.i, f.j, rd(f.A_GB_um2)[0], rd(f.d_um)[0], tuple(map(str, map(text, f.n))), tuple(map(str, map(text, f.c)))) for f in r.ri.faces))  # noqa: E731
    if main:
        for m in range(3):
            seen = {setup(r)[m] for r in main}
            if len(seen) > 1 or None in seen:
                stop.add(("setup", m))
        if len({lists(r) for r in main}) > 1:
            stop.add("bond list")
        if len({parts(r) for r in main + comp}) > 1:
            stop.add("particle table")
        if len({faces(r) for r in main + comp}) > 1 or len({r.ri.face_list for r in main + comp if r.ri.face_list}) > 1:
            stop.add("face list")
    # one bond written twice (same pair, same requested radius)
    def pairs_of(r):
        at = {}
        for b in r.ri.bonds:
            at.setdefault(tuple(sorted((b.i, b.j))), []).append(b)
        return [v for v in at.values() if len(v) > 1]
    req = lambda b: rd(b.a_req_um)[0]  # noqa: E731
    for r in main + comp:
        for v in pairs_of(r):
            for m, x in enumerate(v):
                for y in v[m + 1:]:
                    if req(x) != req(y) or req(x) is None:
                        continue
                    if r in main:
                        for s in H:
                            r.why[s].add(("HOLD", "bond twice"))
                        continue
                    proof = False
                    for q in main:
                        own = {b.bond_id: b for b in q.ri.bonds}
                        if x.bond_id in own and y.bond_id in own:
                            a, b = req(own[x.bond_id]), req(own[y.bond_id])
                            proof = proof or (a is not None and b is not None and a > 0 and b > 0 and a != b)
                    if not proof:
                        for s in H:
                            r.why[s].add(("HOLD", "bond twice"))
    over, normal = False, {}
    for s in H:
        can = [r for r in main if s in r.cmp]
        for m, a in enumerate(can):
            for b in can[m + 1:]:
                if a.ri.W_Jm2 == b.ri.W_Jm2 or lists(a) != lists(b) or parts(a) != parts(b) or setup(a) != setup(b) or None in setup(a):
                    continue
                edge = {p.pid for p in a.ri.particles if p.boundary}
                inner = {x.bond_id for x in a.ri.bonds if x.i not in edge and x.j not in edge}
                got = pair(a.cmp[s], b.cmp[s], inner)
                over = over or "exceed" in got
                if not a.why[s] and not b.why[s] and got[0] == "na":
                    normal[id(a), s] = normal[id(b), s] = True
    out = {}
    for k, v in runs.items():
        for s in H:
            if not v:
                out[k, s] = "N/A"
                continue
            if len(v) > 1:
                out[k, s] = "HOLD"
                continue
            r = v[0]
            why = {kind for kind, _n in r.why[s]}
            if stop or over:
                why.add("HOLD")
            if k[0] != "main":
                exe, mpi, dt = setup(r)
                if exe is None or mpi is None or dt is None or any(setup(x)[0] != exe or setup(x)[1] != mpi for x in main):
                    why.add("HOLD")
                if any(lists(x) and [y[:3] for y in lists(x)] != [y[:3] for y in lists(r)] or not lists(x) and lists(r) for x in main):
                    why.add("HOLD")
            if normal.get((id(r), s)):
                why.add("N/A")
            out[k, s] = "HOLD" if "HOLD" in why else "N/A" if why else "GO"
    return out, stop, over


# ───────── defects: (name, function(rng, run, state) -> (new run, own tags)) ─────────
def setf(r, s, b, k, x):
    f = dict(r.holds[s].forces)
    if not isinstance(f.get(b), tuple) or len(f[b]) != 4:
        return None
    f[b] = f[b][:k] + (x,) + f[b][k + 1:]
    return t.with_hold(r, s, forces=f)


def bonds_of(r, s):
    f = r.holds[s].forces
    return sorted(b for b in f if isinstance(b, int) and b < 90) if isinstance(f, dict) else []


def d_value(values, bonds=None):
    def go(rng, r, s):
        have = [b for b in bonds_of(r, s) if bonds is None or b in bonds]
        if not have:
            return None
        return setf(r, s, rng.choice(have), rng.randrange(4), rng.choice(values)), ()
    return go


def d_shift(size):
    def go(rng, r, s):
        have = bonds_of(r, s)
        if not have:
            return None
        b, k = rng.choice(have), rng.randrange(4)
        row = r.holds[s].forces[b]
        if not isinstance(row, tuple) or len(row) != 4 or rd(row[k])[0] is None:
            return None
        inner = [q for q in bonds_of(r, s) if q in (31, 32, 33, 34, 35)]
        top = max((abs(rd(r.holds[s].forces[q][k])[0] or 0) for q in inner if isinstance(r.holds[s].forces[q], tuple) and len(r.holds[s].forces[q]) == 4), default=F(1))
        return setf(r, s, b, k, wb.canon(float(rd(row[k])[0]) + float(top) * size)), ()
    return go


def d_forces(change):
    def go(rng, r, s):
        f = r.holds[s].forces
        if not isinstance(f, dict) or not f:
            return None
        f = dict(f)
        b = rng.choice(sorted(f))
        new = change(f, b)
        return t.with_hold(r, s, forces=new), ()
    return go


def drop(f, b):
    del f[b]
    return f


def put(x):
    def go(f, b):
        f[b] = x(f[b]) if callable(x) else x
        return f
    return go


def d_break(adapt, events):
    """events(rng, bond, S3 step, end 2.5) -> list of events; adapt = remove the rows of the holds that end after it"""
    def go(rng, r, s):
        alive = [b.bond_id for b in r.bonds if b.bond_id not in {e[0] for e in r.breaks if isinstance(e, tuple)}]
        if not alive:
            return None
        b = rng.choice(alive)
        new = events(rng, b)
        r = r._replace(breaks=tuple(r.breaks) + tuple(new))
        if adapt:
            step = new[0][1]
            for q in H:
                if step <= t.END[q] and isinstance(r.holds[q].forces, dict):
                    f = dict(r.holds[q].forces)
                    f.pop(b, None)
                    r = t.with_hold(r, q, forces=f)
        return r, ()
    return go


def d_run(change, tags=()):
    def go(rng, r, s):
        new = change(rng, r, s)
        return None if new is None else (new, tags)
    return go


def change_records(fn):
    def go(rng, r, s):
        rec = r.holds[s].records
        if not isinstance(rec, tuple) or not rec:
            return None
        return t.with_hold(r, s, records=fn(rec)), ()
    return go


def radius(rng, r, s):
    """one requested radius of this run is another one (used radius, F_rc as the rule says)"""
    if r.arm != "main" or not r.bonds:
        return None
    m = rng.randrange(len(r.bonds))
    q = [b.a_req_um for b in r.bonds]
    q[m] = wb.canon(float(q[m]) * 1.01)
    bonds = tuple(b._replace(a_req_um=x, a_used_um=u, F_rc_nN=t.Text.F_rc(u, r.W_Jm2)) for b, x, u in zip(r.bonds, q, t.Text.bins(q)))
    return r._replace(bonds=bonds), ()


def used(rng, r, s):
    if not r.bonds:
        return None
    b = list(r.bonds)
    m = rng.randrange(len(b))
    b[m] = b[m]._replace(a_used_um=wb.canon(float(b[m].a_used_um) * 1.0001))
    return r._replace(bonds=tuple(b)), (("N/A", "a_used", H),)          # F_rc is still the one of the rule's radius


def frc(rng, r, s):
    if not r.bonds:
        return None
    b = list(r.bonds)
    m = rng.randrange(len(b))
    b[m] = b[m]._replace(F_rc_nN=wb.canon(float(b[m].F_rc_nN) * 1.001))
    return r._replace(bonds=tuple(b)), (("HOLD", "F_rc", H),)


def main_radius(rng, bed):
    """the same change of one requested radius in the three runs of the main arm"""
    keys = [k for k in sorted(bed) if k[0] == "main"]
    if any(len(bed[k]) != 1 or not bed[k][0].bonds for k in keys):
        return None
    b, x = rng.choice((31, 32, 32, 33)), rng.choice((None, "x", "nan", "0", "-0.2", "other", "same"))
    out, tags = {}, {}
    for k in keys:
        r = bed[k][0]
        q = {y.bond_id: y.a_req_um for y in r.bonds}
        if b not in q or 31 not in q or 32 not in q or any(rd(v)[0] is None or rd(v)[0] <= 0 for v in q.values()):
            return None
        new = q[31 if b != 31 else 32] if x == "same" else wb.canon(float(q[b]) * 1.01) if x == "other" else x
        q[b] = new
        if x in ("same", "other"):
            ids = [y.bond_id for y in r.bonds]
            use = t.Text.bins([q[i] for i in ids])
            out[k] = r._replace(bonds=tuple(y._replace(a_req_um=q[y.bond_id], a_used_um=u, F_rc_nN=t.Text.F_rc(u, r.W_Jm2)) for y, u in zip(r.bonds, use)))
        else:
            out[k] = r._replace(bonds=tuple(y._replace(a_req_um=q[y.bond_id]) for y in r.bonds))
            tags[k] = (("HOLD", "a_req", H),)
    return out, tags, f"main a_req {b} {x}"


def particle(rng, r, s):
    p = list(r.particles)
    m = rng.randrange(len(p))
    p[m] = p[m]._replace(boundary=not p[m].boundary)
    return r._replace(particles=tuple(p)), (("HOLD", "closure or none", ()),)


def face_center(rng, r, s):
    f = list(r.faces)
    m = rng.randrange(len(f))
    f[m] = f[m]._replace(c=(wb.canon(float(f[m].c[0]) + 0.01),) + f[m].c[1:])
    return r._replace(faces=tuple(f)), (("HOLD", "original", H),)


def face_all(rng, r, s):
    f = list(r.faces)
    m = rng.randrange(len(f))
    f[m] = f[m]._replace(c=(wb.canon(float(f[m].c[0]) + 0.01),) + f[m].c[1:])
    return t.from_the_area_tool(r, f), ()


def other_bond(rng, r, s):
    """the comparison arm (or a main run) has another pair under one bond number"""
    if not r.bonds or r.bonds[-1].bond_id != 38:
        return None
    return r._replace(bonds=r.bonds[:-1] + (r.bonds[-1]._replace(j=7),)), ()


def no_bonds(rng, r, s):
    return r._replace(bonds=()), ()


def every(value):
    def go(rng, r, s):
        have = bonds_of(r, s)
        k = rng.randrange(4)
        f = dict(r.holds[s].forces) if have else {}
        if not have or any(not isinstance(f[b], tuple) or len(f[b]) != 4 for b in have):
            return None
        for b in have:
            f[b] = f[b][:k] + (value,) + f[b][k + 1:]
        return t.with_hold(r, s, forces=f), ()
    return go


def narrow(rng, r, s):
    """right steps written in a narrow integer type"""
    where = rng.choice(("S3", "records", "dump", "breaks"))
    kind = rng.choice((np.int16, np.uint16, np.int32, np.int64))
    def fit(x):
        return kind(x) if step(x) is not None and step(x) <= np.iinfo(kind).max else x
    if where == "S3":
        return r._replace(S3_step=fit(r.S3_step)), ()
    if where == "breaks":
        return r._replace(breaks=tuple((e[0], fit(e[1])) if isinstance(e, tuple) and len(e) == 2 else e for e in r.breaks)), ()
    h = r.holds[s]
    if where == "dump":
        return t.with_hold(r, s, dump_step=fit(h.dump_step)), ()
    if not isinstance(h.records, tuple):
        return None
    return t.with_hold(r, s, records=tuple((fit(q[0]),) + tuple(q[1:]) for q in h.records)), ()


NOT_A_STEP = lambda g, x: g.choice((float(x), float("nan"), str(x), True, -1, np.float64(x), np.bool_(True), None))  # noqa: E731


def bad_record_step(rng, r, s):
    rec = r.holds[s].records
    if not isinstance(rec, tuple) or not rec:
        return None
    m = rng.randrange(len(rec))
    return t.with_hold(r, s, records=rec[:m] + ((NOT_A_STEP(rng, 5100),) + tuple(rec[m][1:]),) + rec[m + 1:]), ()


def blank(rng, r, s):
    f = r.holds[s].forces
    ids = sorted(f) if isinstance(f, dict) else []
    return t.with_hold(r, s, forces=rng.choice((None, {}, {b: None for b in ids}, {b: (None,) * 4 for b in ids}))), ()


UNSET = object()
STRUCT = {"radius": radius, "a_used": used, "F_rc": frc, "particle": particle, "face centre": face_center, "face centre + original": face_all,
          "other pair": other_bond, "no bonds": no_bonds}
SMALL = {
    "component none": every(None), "component word": every("x"), "narrow steps": narrow, "record step": bad_record_step, "blank forces": blank,
    "failed source, blank forces": d_run(lambda g, r, s: blank(g, r._replace(force_source="bond_local_force"), s)[0]),
    "dump step no step": d_run(lambda g, r, s: t.with_hold(r, s, dump_step=NOT_A_STEP(g, 15400))),
    "exceed": d_shift(0.02), "exceed tiny": d_shift(0.00501), "below": d_shift(0.0049),
    "none": d_value((None,)), "nonfinite": d_value(("nan", "inf", "-inf", "1e400", float("nan"))), "word": d_value(("", "-", "x")),
    "row gone": d_forces(drop), "row None": d_forces(put(None)), "row of three": d_forces(put(lambda x: tuple(x or ())[:3])), "row word": d_forces(put("abcd")),
    "unknown bond": d_forces(lambda f, b: {**f, 99: ("1", "1", "1", "1")}), "unknown bond None": d_forces(lambda f, b: {**f, 99: None}),
    "forces list": d_run(lambda g, r, s: t.with_hold(r, s, forces=[1, 2])), "forces None": d_run(lambda g, r, s: t.with_hold(r, s, forces=None)),
    "short": change_records(lambda x: x[:-7]), "no lead": change_records(lambda x: x[3:]), "one lead gone": change_records(lambda x: x[1:]),
    "nan in the window": change_records(lambda x: x[:50] + ((x[50][0], "nan", x[50][2]),) + x[51:]),
    "nan before": change_records(lambda x: ((x[0][0], "nan", x[0][2]),) + x[1:]), "p_vir before": change_records(lambda x: ((x[0][0], x[0][1], None),) + x[1:]),
    "no records": change_records(lambda x: ()), "records None": change_records(lambda x: None),
    "end out": change_records(lambda x: x[:-1] + ((x[-1][0], wb.canon(float(x[-1][1]) * 1.02), x[-1][2]),)),
    "dump step": d_run(lambda g, r, s: t.with_hold(r, s, dump_step=g.choice((None, 15300, 1)))), "dump sha": d_run(lambda g, r, s: t.with_hold(r, s, dump_sha256=g.choice((None, "", "ABC")))),
    "S3 sha": d_run(lambda g, r, s: r._replace(S3_dump_sha256=None)), "S3 step": d_run(lambda g, r, s: r._replace(S3_step=g.choice((None, float("nan"), "5000", 5000.0, -1, True, np.float64(5000))))),
    "S3 = hold": d_run(lambda g, r, s: r._replace(S3_dump_sha256=r.holds[s].dump_sha256)),
    "holds one file": d_run(lambda g, r, s: t.with_hold(r, H[1], dump_sha256=r.holds[H[0]].dump_sha256)),
    "break": d_break(True, lambda g, b: [(b, g.choice((9000, 15400, 15401, 20000, 25700, 25701)))]), "break, row stays": d_break(False, lambda g, b: [(b, g.choice((9000, 20000)))]),
    "event before S3": d_break(False, lambda g, b: [(b, g.choice((4000, 5000)))]), "event unknown": d_break(False, lambda g, b: [(77, 9000)]),
    "event float": d_break(False, lambda g, b: [(b, g.choice((9000.0, "9000", None)))]), "event twice": d_break(True, lambda g, b: [(b, 9000), (b, 9000)]),
    "event twice, other step": d_break(False, lambda g, b: [(b, 9000), (b, 9100)]), "event of three": d_break(False, lambda g, b: [(b, 9000, 1)]),
    "exe": d_run(lambda g, r, s: r._replace(setup=(g.choice((t.sha("other"), None, "x")),) + r.setup[1:])),
    "mpi": d_run(lambda g, r, s: r._replace(setup=(r.setup[0], g.choice((16, True, None, "8")), r.setup[2]))),
    "dt": d_run(lambda g, r, s: r._replace(setup=r.setup[:2] + (g.choice(("1.25e-05", None, "0")),))),
    "dt same, other letters": d_run(lambda g, r, s: r._replace(setup=r.setup[:2] + ("0.0000250",))),
    "source fails": d_run(lambda g, r, s: r._replace(force_source="bond_local_force")), "source word": d_run(lambda g, r, s: r._replace(force_source="something")),
    "history word": d_run(lambda g, r, s: r._replace(pressure_history="something")), "rho word": d_run(lambda g, r, s: t.with_hold(r, s, rho_class="something")),
    "no original": d_run(lambda g, r, s: r._replace(face_list=None), (("HOLD", "original", H),)),
    "original count": d_run(lambda g, r, s: r._replace(face_list=(r.face_list[0] + 1, r.face_list[1])) if r.face_list else None, (("HOLD", "original", H),)),
}


def bed_of(P, seed, breaks):
    bed = {k: r for k, r in t.campaign().items() if k[1:3] == (P, seed)}
    if not breaks:                                             # nothing breaks: every pair of the main arm can be compared
        full = bed["main", P, seed, "0.56"]
        for k in bed:
            r = bed[k]._replace(breaks=())
            for s in H:
                r = t.with_hold(r, s, forces=dict(full.holds[s].forces))
            bed[k] = r
    return bed


def main():
    seed, count = int(sys.argv[2]), int(sys.argv[3])
    rng = random.Random(seed)
    beds = [bed_of("10", "211", True), bed_of("10", "211", False), bed_of("400", "419", False)]
    every_k = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    wrong, tally, used_names = [], Counter(), Counter()
    for n in range(count):
        base = rng.choice(beds)
        bed = {k: [r] for k, r in base.items()}
        keys, tags, names, struct = sorted(bed), {}, [], set()
        if rng.random() < 0.08:
            got = main_radius(rng, bed)
            if got:
                for k, r in got[0].items():
                    bed[k] = [r]
                    tags[k, 0] = tuple(got[1].get(k, ()))
                names.append(got[2])
                used_names["main a_req"] += 1
        for _ in range(rng.choice((1, 2, 2, 3, 3, 4))):
            k = rng.choice(keys)
            if not bed[k]:
                continue
            m, s = rng.randrange(len(bed[k])), rng.choice(H)
            x = rng.random()
            if x < 0.03:
                bed[k] = []
                names.append(f"{k[0][:4]} {k[3]} absent")
                continue
            if x < 0.06 and len(bed[k]) == 1:
                bed[k] = bed[k] * 2
                if (k, 0) in tags:
                    tags[k, 1] = tags[k, 0]
                names.append(f"{k[0][:4]} {k[3]} twice")
                continue
            if x < 0.16 and (k, m) not in struct:
                name = rng.choice(sorted(STRUCT))
                try:
                    got = STRUCT[name](rng, bed[k][m], s)
                except (TypeError, ValueError, ArithmeticError):  # a radius an earlier change made unreadable
                    got = None
                if got:
                    struct.add((k, m))
            else:
                name = rng.choice(sorted(SMALL))
                try:
                    got = SMALL[name](rng, bed[k][m], s)
                except (TypeError, IndexError, KeyError, ValueError, AttributeError):       # this change needs something an earlier one took away
                    got = None
            if not got or got[0] is None:
                continue
            new, tag = got
            bed[k] = bed[k][:m] + [new] + bed[k][m + 1:]
            tags[k, m] = tuple(tags.get((k, m), ())) + tuple(tag)
            names.append(f"{k[0][:4]} {k[3]} {s[-3:]} {name}")
            used_names[name] += 1
        want, stop, over = expected(bed, tags)
        got = {(c.key, c.state): c for c in wb.decide(t.PLAN, [r for v in bed.values() for r in v], t.TESTS) if c.key in bed}
        diff = {(k, s): (v, got[k, s].verdict) for (k, s), v in want.items() if v != got[k, s].verdict}
        tally["beds"] += 1
        tally["cells"] += len(want)
        tally["bed held"] += bool(stop or over)
        for v in want.values():
            tally[v] += 1
        # the reason names that hold a whole bed must agree too (where an input exists)
        reasons = {r for c in got.values() for r in c.why}
        if any(bed.values()) and any(v for k, v in bed.items() if k[0] == "main"):
            if over != ("wcheck_fail" in reasons):
                diff["wcheck_fail"] = (over, "wcheck_fail" in reasons)
            tech = any("wcheck_tech_hold" in c.why for (k, s), c in got.items() if k[0] == "main")
            if bool(stop) != tech:
                diff["wcheck_tech_hold"] = (sorted(map(str, stop)), tech)
        # the words outside: names only, the three of the survivors as one
        if every_k and n % every_k == 0:
            pack = wb.package(t.PLAN, [r for v in bed.values() for r in v], t.TESTS)
            three = {"exclusion_source", "bond_missing_in_dump", "survivor_mismatch"}
            for row in csv.DictReader(io.StringIO(pack.files["verdicts.csv"].decode("utf-8-sig"))):
                k = (row["arm"], row["P_fab_MPa"], row["seed"], row["W_Jm2"])
                if k not in bed:
                    continue
                inside, out = set(got[k, row["state"]].why), [x for x in row["reasons"].split(";") if x and x != "N/A"]
                need = {"survivor_dump_fault" if x in three else x for x in inside}
                tally["rows outside"] += 1
                tally["one word"] += "survivor_dump_fault" in out
                if set(out) != need or len(out) != len(set(out)) or row["verdict"] != got[k, row["state"]].verdict:
                    diff["outside", k, row["state"]] = (sorted(need), out)
        if diff:
            wrong.append((n, names, diff))
            if len(wrong) <= 12:
                print("DIFF", n, names)
                for k, v in diff.items():
                    print("    ", k, "text -> module", v)
    print(dict(tally), "| different:", len(wrong), "| kinds of defects:", len(used_names), "least used", min(used_names.values()))
    sys.exit(bool(wrong))


main()
