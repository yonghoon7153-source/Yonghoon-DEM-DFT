#!/usr/bin/env python3
"""Section 7-4 (with 4-1, 5, 6-3-1, 6-3-2, 6-3-6) once more, from the text alone.  No function of the module is used.

verdicts(runs, seeds, tests, n_particles, whole_run=True) -> {(key, hold): (verdict, set of reasons)} for the planned cells.
Two readings the text leaves open are switches:
  whole_run  True = the literal sentence "모두 `input_defect` = 그 런의 기술 HOLD" (both holds) · False = a word / record order / non-finite force of one hold holds that cell only
  dup_in_bed True = a main run given twice still belongs to its bed (its excess and its setup count) · False = it is taken out of the bed check
"""
import hashlib
import math
import re
from decimal import Decimal, localcontext, Context, ROUND_HALF_EVEN
from fractions import Fraction as F

HOLDS = ("hold_2p5", "hold_3p0")
P_OP = {"hold_2p5": F(5, 2), "hold_3p0": F(3)}
HEX = re.compile(r"[0-9a-f]{64}\Z")
NUMBER = re.compile(r"[+-]?([0-9]+(\.[0-9]*)?|\.[0-9]+)([eE][+-]?[0-9]+)?\Z")


class Odd(Exception):
    """not a number: .kind = none · nonfinite · text"""

    def __init__(self, kind):
        self.kind = kind


def num(x):
    if x is None:
        raise Odd("none")
    if isinstance(x, bool):
        raise Odd("text")
    if isinstance(x, int):
        return F(x)
    if isinstance(x, float):
        if not math.isfinite(x):
            raise Odd("nonfinite")
        return F(Decimal(repr(x)))
    if isinstance(x, str):
        if x.lower().lstrip("+-") in ("nan", "inf", "infinity"):
            raise Odd("nonfinite")
        if NUMBER.match(x):
            return F(Decimal(x))
    raise Odd("text")


def ok(x):
    try:
        return num(x)
    except Odd:
        return None


def is_id(x):
    return isinstance(x, int) and not isinstance(x, bool) and x > 0


def is_step(x):
    return isinstance(x, int) and not isinstance(x, bool) and x >= 0


def hexed(x):
    return isinstance(x, str) and bool(HEX.match(x))


# ── sec 4-1 + G-S4-1 ──
def settled(records, P, start):
    """(end step or None, settled?)"""
    rows = [(m, ok(p), ok(v)) for m, p, v in records]
    lo, hi = P * F(99, 100), P * F(101, 100)
    first = next((i for i, r in enumerate(rows) if r[1] is not None and lo <= r[1] <= hi), None)
    if first is None:
        return None, False
    end = rows[first][0] + 10000
    win = rows[first:]
    good = len(win) == 101 and [r[0] for r in rows] == [rows[0][0] + 100 * k for k in range(len(rows))]      # every record in its place, none more
    good = good and all(r[1] is not None and r[2] is not None for r in rows) and all(r[1] > 0 and r[2] > 0 for r in win)
    good = good and (start is None or rows[0][0] <= start + 100)
    if not good:
        return end, False
    avg = lambda c, a, b: sum((win[k][c] for k in range(a, b + 1)), F(0)) / (b - a + 1)      # noqa: E731
    if not lo <= avg(1, 0, 100) <= hi or not lo <= win[100][1] <= hi:
        return end, False
    return end, all(abs(avg(c, 50, 100) - avg(c, 0, 50)) / avg(c, 0, 100) < F(1, 1000) for c in (1, 2))


# ── G-S4-2 + O5 ──
def source_test(source, pairs):
    need = {"bond_local_force": {"Fn", "Fn_moving", "engpot0"}, "dump_rebuild": {"Fn", "Fs", "taub", "taut"}}.get(source)
    if need is None:
        return "na"
    seen, bad = set(), False
    for comp, known, read in pairs:
        k, r = ok(known), ok(read)
        if k is None or r is None:
            bad = True
        elif comp == "engpot0":
            seen.add(comp)
            bad = bad or r != 0
        elif k != 0:
            seen |= {comp, comp + ("+" if k > 0 else "-")}
            bad = bad or (r > 0) != (k > 0) or r == 0 or abs(r - k) / abs(k) > F(1, 10 ** 6)
    return "fail" if bad else "pass" if need | {"Fn+", "Fn-"} <= seen else "na"


# ── sec 5 ──
def bins(a_req):
    a = [Decimal(x.numerator) / Decimal(x.denominator) for x in a_req]
    lo, hi = min(a), max(a)
    if lo == hi:
        return list(a_req)
    with localcontext(Context(prec=60)):
        n = max(1, int((hi / lo).ln() / (2 * Decimal("1.02").ln())))
        while True:
            u = [Decimal("%.11E" % ((lo.ln() + (hi / lo).ln() * (2 * k + 1) / (2 * n)).exp())) for k in range(n)]
            used = [u[sum(1 for k in range(n - 1) if x * x >= u[k] * u[k + 1])] for x in a]
            if all(abs(w - x) <= Decimal("0.02") * x for w, x in zip(used, a)):
                return [F(w) for w in used]
            n += 1


def F_rc_nN(a, W):
    """sqrt(2 k_r W A_b) with k_r = 2 E* a, E* = E / (2 (1 - nu^2)), A_b = pi a^2 -> nN (a in um, W in J/m2, E 22.06 GPa, nu 0.356)."""
    a, W = float(a) * 1e-6, float(W)
    k = 2 * (22.06e9 / (2 * (1 - 0.356 ** 2))) * a
    return math.sqrt(2 * k * W * math.pi * a * a) * 1e9


def text_of(x):
    """shortest round-trip decimal text of a number (for the fingerprint)"""
    f = float(num(x))
    return repr(f) if f else "0.0"


def fingerprint(faces):
    rows = sorted((f.face_id, ",".join([str(f.face_id), str(f.i), str(f.j)] + [text_of(x) for x in (f.A_GB_um2, f.d_um, *f.n, *f.c)])) for f in faces)
    return hashlib.sha256("\n".join(r for _, r in rows).encode()).hexdigest()


class Run:
    """What one run says by itself."""

    def __init__(self, r, tests, n_particles, whole_run):
        self.r = r
        self.why = {s: set() for s in HOLDS}
        self.end = dict.fromkeys(HOLDS)
        self.dead = {s: set() for s in HOLDS}
        self.F = {}                                            # hold -> {bond: [4 numbers or None]}  (whatever can be read, row by row)
        self.odd_force = {s: False for s in HOLDS}
        self.whole = {s: False for s in HOLDS}
        both = lambda reason: [self.why[s].add(reason) for s in HOLDS]                                       # noqa: E731
        one = lambda reason, s: both(reason) if whole_run else self.why[s].add(reason)                         # noqa: E731
        # G-S4-2
        self.src = source_test(r.force_source, tests.force.get(r.force_source, ()) if isinstance(r.force_source, str) else ())
        if self.src != "pass":
            both("force_source_unqualified")
        if r.force_source not in ("bond_local_force", "dump_rebuild") or r.pressure_history not in ("MDR", "G-O 대리"):
            both("input_defect")
        if not hexed(r.S3_dump_sha256):
            both("no_S3_reference_dump" if r.S3_dump_sha256 is None or isinstance(r.S3_dump_sha256, str) else "input_defect")
        c, p = (ok(x) for x in tests.laguerre)
        if c is None or p is None or not 0 <= c <= F(1, 10 ** 12) or not abs(p - 1) < F(1, 20000):
            both("area_source_invalid")
        # G-S4-1
        holds = r.holds if isinstance(r.holds, dict) else {}
        if not isinstance(r.holds, dict):
            both("input_defect")
        s3 = r.S3_step if is_step(r.S3_step) else None
        if s3 is None:
            both("input_defect")
        start, prior, last = s3, False, s3
        for s in HOLDS:
            h = holds.get(s)
            recs = h.records if h is not None else ()
            fine = False
            if not isinstance(recs, (list, tuple)) or any(not isinstance(x, (list, tuple)) or len(x) != 3 or not is_step(x[0]) for x in recs):
                both("input_defect")
            else:
                self.end[s], fine = settled(recs, P_OP[s], start)
                if not fine:
                    self.why[s].add("S4_not_settled")
                if recs:
                    if last is not None and recs[0][0] < last:
                        one("input_defect", s)
                    last = recs[-1][0]
            if prior:
                self.why[s].add("prior_hold_unsettled")
            prior = not fine
            start = self.end[s]
            if h is None or self.end[s] is None or h.dump_step != self.end[s] or not hexed(h.dump_sha256):
                self.why[s].add("no_hold_end_dump")
            if h is not None and h.rho_class not in ("none", "qualified", "pure_bond_network"):
                one("input_defect", s)
        # particles
        self.edge, self.R = {}, {}
        parts = r.particles if isinstance(r.particles, (list, tuple)) else ()
        if len(parts) != n_particles:
            both("input_defect")
        for q in parts:
            if not is_id(q.pid) or q.pid in self.edge or not isinstance(q.boundary, bool) or ok(q.R_um) is None or ok(q.R_um) <= 0:
                both("input_defect")
            if is_id(q.pid) and isinstance(q.boundary, bool):
                self.edge.setdefault(q.pid, q.boundary)        # the flag can be read even if the radius cannot
            if is_id(q.pid) and ok(q.R_um) is not None and ok(q.R_um) > 0:
                self.R.setdefault(q.pid, ok(q.R_um))
        # faces
        self.area = {}
        faces, seen_id, good_faces = r.faces if isinstance(r.faces, (list, tuple)) else None, set(), True
        if faces is None:
            both("input_defect")
            good_faces, faces = False, ()
        cell = {q: [[], [], [], []] for q in self.edge}
        for f in faces:
            try:
                A, d = num(f.A_GB_um2), num(f.d_um)
                n, ctr = [num(x) for x in f.n], [num(x) for x in f.c]
                if not (is_id(f.face_id) and is_id(f.i) and is_id(f.j)) or f.i >= f.j or f.i not in self.edge or f.j not in self.edge or f.i not in self.R or f.j not in self.R:
                    raise Odd("text")
                if f.face_id in seen_id or (f.i, f.j) in self.area or A < 0 or d <= 0 or len(n) != 3 or len(ctr) != 3 or abs(sum(x * x for x in n) - 1) > F(1, 10 ** 12):
                    raise Odd("text")
            except (Odd, TypeError):
                both("input_defect")
                good_faces = False
                continue
            seen_id.add(f.face_id)
            self.area[f.i, f.j] = A
            if A:
                for q, sign in ((f.i, 1), (f.j, -1)):
                    for k in range(3):
                        cell[q][k].append(sign * A * n[k])
                    cell[q][3].append(A)
        if good_faces:
            for q, (x, y, z, A) in cell.items():
                tot = sum(A)
                if not tot or any(abs(sum(v)) > tot * F(1, 10 ** 12) for v in ((x, y) if self.edge[q] else (x, y, z))):
                    both("face_list_open")
        try:
            n0, sha0 = r.face_list
            if not is_id(n0) or not hexed(sha0) or n0 != len(faces) or sha0 != fingerprint(faces):
                both("face_list_open")
        except (TypeError, ValueError, Odd):
            both("face_list_open")
        # bonds
        self.bonds, self.list = None, None
        if not isinstance(r.bonds, (list, tuple)):
            both("input_defect")
        elif not r.bonds:
            both("no_S3_bond")
            self.list = ()
        else:
            ids = [b.bond_id for b in r.bonds]
            if all(is_id(b.bond_id) and is_id(b.i) and is_id(b.j) for b in r.bonds):
                self.list = tuple(sorted((b.bond_id, b.i, b.j, str(ok(b.a_req_um)), str(ok(b.a_used_um))) for b in r.bonds))
            if self.list is None or len(set(ids)) != len(ids) or any(b.i >= b.j or b.i not in self.edge or b.j not in self.edge or b.i not in self.R or b.j not in self.R for b in r.bonds):
                both("input_defect")
            if self.list is not None and len(set(ids)) == len(ids):
                self.bonds = {b.bond_id: (b.i, b.j) for b in r.bonds}
            main = r.arm == "main"
            req = [ok(b.a_req_um) for b in r.bonds]
            lim = [min(self.R[b.i], self.R[b.j]) if b.i in self.R and b.j in self.R else None for b in r.bonds]
            if not main and any(x != F(1, 4) for x in req):
                both("area_source_invalid")
            if any(x is None or x <= 0 for x in req) or any(l is not None and x is not None and x >= l for x, l in zip(req, lim)):
                both("ac_source_invalid")
            else:
                used = bins(req)
                if any(l is not None and u >= l for u, l in zip(used, lim)):
                    both("ac_source_invalid")
                else:
                    if any(ok(b.a_used_um) != u for b, u in zip(r.bonds, used)):
                        both("area_source_invalid")
                    if any(ok(b.F_rc_nN) is None or abs(float(ok(b.F_rc_nN)) / F_rc_nN(u, r.W_Jm2) - 1) > 1e-9 for b, u in zip(r.bonds, used)):
                        both("coefficient_mismatch")
        # breaks
        self.events = None
        if not isinstance(r.breaks, (list, tuple)):
            both("input_defect")
        else:
            seen = set()
            self.events = []
            for e in r.breaks:
                if not isinstance(e, (list, tuple)) or len(e) != 2 or self.bonds is None or e[0] not in self.bonds or e[0] in seen or not is_step(e[1]) or s3 is not None and not e[1] > s3:
                    both("input_defect")
                    if not isinstance(e, (list, tuple)) or len(e) != 2 or not is_step(e[1]):
                        self.events = None                     # when did it break?  not known → no statement about "no break so far"
                        break
                    continue
                seen.add(e[0])
                self.events.append(e)
        # end of each hold
        for s in HOLDS:
            h = holds.get(s)
            if "no_hold_end_dump" in self.why[s] or h is None or self.bonds is None:
                continue
            if self.events is None:
                continue
            self.dead[s] = {b for b, m in self.events if m <= self.end[s]}
            live = set(self.bonds) - self.dead[s]
            got = h.forces
            if not isinstance(got, dict):
                both("input_defect")
                continue
            if set(got) - live:
                self.why[s].add("survivor_mismatch")
            vals, whole = {}, not set(got) - live
            for b in live:
                row = got.get(b)
                v = [None] * 4
                if row is None:
                    self.why[s].add("exclusion_source")
                    whole = False
                elif not isinstance(row, (list, tuple)) or len(row) < 4:
                    both("input_defect")
                    whole = False
                    row = tuple(row) + (None,) * 4 if isinstance(row, (list, tuple)) else (None,) * 4
                    v = [ok(x) for x in row[:4]]
                else:
                    if row[0] is None:
                        self.why[s].add("exclusion_source")
                        whole = False
                    for k in range(4):
                        try:
                            v[k] = num(row[k])
                        except Odd as exc:
                            if exc.kind == "nonfinite":
                                self.odd_force[s] = True
                                one("input_defect", s)
                            elif exc.kind == "text":
                                one("input_defect", s)
                                whole = False
                vals[b] = v
            self.F[s] = vals
            self.whole[s] = whole and not self.odd_force[s]
        su = r.setup if isinstance(r.setup, (list, tuple)) and len(r.setup) == 3 else (None,) * 3
        self.setup = (su[0] if hexed(su[0]) else None, su[1] if is_id(su[1]) else None, ok(su[2]) if ok(su[2]) is not None and ok(su[2]) > 0 else None)


def compare(x, y, s, inner):
    out = {}
    for k in range(4):
        a, b = x.F[s], y.F[s]
        both = [q for q in a if q in b and a[q][k] is not None and b[q][k] is not None]
        full = len(both) == len(a) == len(b)
        D = max([max(abs(a[q][k]), abs(b[q][k])) for q in both if q in inner], default=F(0)) if all(q in both for q in inner) else None
        top = max([abs(a[q][k] - b[q][k]) for q in both], default=F(0))
        out[k] = "exceed" if D and top > D / 200 else "pass" if D and full else "na"
    return out


def verdicts(runs, seeds, tests, n_particles, whole_run=True, dup_in_bed=True):
    plan = [(arm, P, s, W) for P in ("10", "100", "400") for s in seeds[P] for arm, Ws in (("main", ("0.11", "0.28", "0.56")), ("comp_fixed025", ("0.11",))) for W in Ws]
    given = {k: [] for k in plan}
    for r in runs:
        k = (r.arm, r.P_fab_MPa, r.seed, r.W_Jm2)
        if k in given:
            given[k].append(r)
    out = {}
    for P in ("10", "100", "400"):
        for seed in seeds[P]:
            keys = [k for k in plan if k[1:3] == (P, seed)]
            ev = {k: [Run(r, tests, n_particles, whole_run) for r in given[k]] for k in keys}
            main = [(k, e) for k in keys if k[0] == "main" for e in ev[k] if dup_in_bed or len(ev[k]) == 1]
            tech = any(e.setup[m] is None for _k, e in main for m in range(3)) or any(len({e.setup[m] for _k, e in main}) > 1 for m in range(3))
            tech = tech or len({e.list for _k, e in main}) > 1 or any(e.list is None for _k, e in main) or any(e.odd_force[s] for _k, e in main for s in HOLDS)
            fail, word = False, {}
            for s in HOLDS:
                can = [(k, e) for k, e in main if s in e.F and not e.dead[s] and e.src == "pass" and not e.odd_force[s]]
                res = {}
                for x in range(len(can)):
                    for y in range(x + 1, len(can)):
                        (k1, a), (k2, b) = can[x], can[y]
                        if k1 == k2 or set(a.bonds) != set(b.bonds):
                            continue
                        inner = {q for q, (i, j) in a.bonds.items() if a.edge.get(i) is False and a.edge.get(j) is False}
                        if any(a.edge.get(p) is None for ij in a.bonds.values() for p in ij):
                            continue                           # inner or boundary?  not known → the denominator is not fixed
                        r = compare(a, b, s, inner)
                        fail = fail or "exceed" in r.values()
                        if a.whole[s] and b.whole[s]:
                            res.setdefault(k1, []).append(r)
                            res.setdefault(k2, []).append(r)
                for k, _e in main:
                    word[k, s] = "wcheck_normal_na" if any(r[0] == "na" for r in res.get(k, [])) else ""
            for k in keys:
                for s in HOLDS:
                    if not ev[k]:
                        out[k, s] = ("N/A", {"run_missing"})
                        continue
                    if len(ev[k]) > 1:
                        out[k, s] = ("HOLD", {"duplicate_run"})
                        continue
                    e = ev[k][0]
                    why = set(e.why[s])
                    if tech:
                        why.add("wcheck_tech_hold")
                    elif fail:
                        why.add("wcheck_fail")
                    if k[0] == "main":
                        if word.get((k, s)) and not tech and not fail:
                            why.add(word[k, s])
                    else:
                        if None in e.setup or any(e.setup[m] != x.setup[m] for _k, x in main for m in (0, 1)):
                            why.add("wcheck_tech_hold")
                    hold = why & {"ac_source_invalid", "coefficient_mismatch", "face_list_open", "wcheck_fail", "wcheck_tech_hold", "exclusion_source", "survivor_mismatch", "input_defect"}
                    out[k, s] = ("HOLD" if hold else "N/A" if why else "GO", why)
    return out
