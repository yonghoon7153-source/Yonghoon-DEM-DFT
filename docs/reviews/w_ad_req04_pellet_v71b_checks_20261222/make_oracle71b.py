"""oracle.py (the attacker's reader of section 7-4 as it was) -> oracle71b.py (as the text stands after PA71).  Clause by clause; nothing is taken from the module."""
from pathlib import Path
s = Path("oracle.py").read_text(encoding="utf-8")


def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:120]); s = s.replace(a, b)


sub('''"""Section 7-4 (with 4-1, 5, 6-3-1, 6-3-2, 6-3-6) once more, from the text alone.  No function of the module is used.
''', '''"""Section 7-4 (with 4-1, 5, 6-3-1, 6-3-2, 6-3-6) once more, from the text alone, AS IT STANDS AFTER PA71.  No function of the module is used.
Made from the attacker's oracle.py by make_oracle71b.py (every change with its clause); the second author is the one who fixed the module, so this is a second implementation, not an independent one.
''')
# 7-4, last row of the table: a number has at most 18 digits
sub('''    return isinstance(x, int) and not isinstance(x, bool) and x > 0
''', '''    return isinstance(x, int) and not isinstance(x, bool) and 0 < x < 10 ** 18
''')
# 7-4: too large for a double = not finite · 6-3-6: a text that a double does not give back is no number
sub('''    if isinstance(x, int):
        return F(x)
    if isinstance(x, float):
        if not math.isfinite(x):
            raise Odd("nonfinite")
        return F(Decimal(repr(x)))
''', '''    if isinstance(x, int):
        x = str(x)
    if isinstance(x, float):
        if not math.isfinite(x):
            raise Odd("nonfinite")
        x = repr(x)
''')
sub('''        if NUMBER.match(x):
            return F(Decimal(x))
''', '''        if NUMBER.match(x):
            d = Decimal(x)
            if d and d.adjusted() > 300:
                raise Odd("nonfinite")
            if d and d.adjusted() < -300 or Decimal(repr(float(d))) != d:
                raise Odd("text")
            return F(d)
''')
# G-S4-1: p_vir is looked at inside the window only
sub('''    good = good and all(r[1] is not None and r[2] is not None for r in rows) and all(r[1] > 0 and r[2] > 0 for r in win)
''', '''    good = good and all(r[1] is not None for r in rows) and all(r[2] is not None and r[1] > 0 and r[2] > 0 for r in win)
''')
# the run: what it says about the whole bed
sub('''        self.whole = {s: False for s in HOLDS}
''', '''        self.unseen = set(HOLDS)                               # the dump of the end of that hold is there and its forces were not compared (new clause of 7-4)
        self.against = False                                   # the events and a dump disagree
''')
sub('''        one = lambda reason, s: both(reason) if whole_run else self.why[s].add(reason)                         # noqa: E731
''', '''        one = lambda reason, s: both(reason)                   # noqa: E731   whatever hold it comes from, both cells
''')
sub('''            if h is None or self.end[s] is None or h.dump_step != self.end[s] or not hexed(h.dump_sha256):
                self.why[s].add("no_hold_end_dump")
''', '''            if h is None or self.end[s] is None or h.dump_step != self.end[s] or not hexed(h.dump_sha256):
                if formed:                                     # records that are not of the registered form: where the hold ends is not known, so the dump cannot be judged
                    self.why[s].add("no_hold_end_dump")
                    self.unseen.discard(s)                     # there is no dump of the end of the hold: nothing to compare
''')
sub('''            fine = False
            if not isinstance(recs, (list, tuple)) or any(not isinstance(x, (list, tuple)) or len(x) != 3 or not is_step(x[0]) for x in recs):
''', '''            fine, formed = False, isinstance(r.holds, dict) and isinstance(recs, (list, tuple)) and all(isinstance(x, (list, tuple)) and len(x) == 3 and is_step(x[0]) for x in recs)
            if not formed:
''')
# the bed: particle table · face list (5, G-S4-4)
sub('''        # faces
        self.area = {}
''', '''        try:
            self.table = tuple(sorted((q.pid, num(q.R_um), q.boundary) for q in parts)) if parts and len(self.edge) == len(self.R) == len(parts) and all(is_id(q.pid) and isinstance(q.boundary, bool) for q in parts) else None
        except (Odd, TypeError):
            self.table = None
        # faces
        self.area = {}
''')
sub('''abs(sum(x * x for x in n) - 1) > F(1, 10 ** 12):
                    raise Odd("text")
''', '''abs(sum(x * x for x in n) - 1) > F(1, 10 ** 12) or A and not F(1, 10 ** 280) < A < 10 ** 280:
                    raise Odd("text")
''')
sub('''        try:
            n0, sha0 = r.face_list
''', '''        def raw(x):
            """a fingerprint of what was given, readable or not: two lists are the same list if all their entries are"""
            return tuple(sorted((repr(f.face_id), repr(f.i), repr(f.j)) + tuple(str(ok(v)) + ("" if ok(v) is not None else repr(v)) for v in (f.A_GB_um2, f.d_um, *f.n, *f.c)) for f in x))
        try:
            self.face_list = raw(faces) if isinstance(r.faces, (list, tuple)) and all(is_id(f.face_id) and is_id(f.i) and is_id(f.j) for f in faces) else None
        except TypeError:
            self.face_list = None
        try:
            self.recorded = (r.face_list[0], r.face_list[1]) if is_id(r.face_list[0]) and hexed(r.face_list[1]) else None
        except (TypeError, IndexError):
            self.recorded = None
        try:
            n0, sha0 = r.face_list
''')
# bonds: 6-3-6 (one bond written twice) · 5 (lock of the comparison arm)
sub('''        self.bonds, self.list = None, None
''', '''        self.bonds, self.list, self.twins, self.req = None, None, [], {}
''')
sub('''            both("no_S3_bond")
            self.list = ()
''', '''            both("no_S3_bond")
            self.list = ()
            self.unseen = set()                                # no bond: nothing to compare
''')
sub('''            main = r.arm == "main"
            req = [ok(b.a_req_um) for b in r.bonds]
''', '''            main = r.arm == "main"
            req = [ok(b.a_req_um) for b in r.bonds]
            groups = {}
            for b, q in zip(r.bonds, req):
                if q is not None and is_id(b.bond_id) and is_id(b.i) and is_id(b.j):
                    groups.setdefault((b.i, b.j, q), []).append(b.bond_id)
                    self.req[b.bond_id] = (b.i, b.j, q)
            self.twins = [(k[:2], v) for k, v in groups.items() if len(v) > 1]
            if main and self.twins:
                both("input_defect")
''')
# breaks: an event that is not of the registered form is no break
a = s.index("            seen = set()\n            self.events = []\n"); b = s.index("        # end of each hold\n")
s = s[:a] + '''            fine = [e for e in r.breaks if isinstance(e, (list, tuple)) and len(e) == 2 and is_id(e[0]) and is_step(e[1]) and e[0] in ids_ and (s3 is None or e[1] > s3)]
            self.events = [e for n, e in enumerate(fine) if len({x[1] for x in fine if x[0] == e[0]}) == 1 and e[0] not in {x[0] for x in fine[:n]}]             # the same step twice is one break
            if len(self.events) != len(r.breaks):
                both("input_defect")
''' + s[b:]
sub('''        # breaks
        self.events = None
''', '''        # breaks
        self.events = None
        ids_ = {b.bond_id for b in r.bonds if is_id(b.bond_id)} if isinstance(r.bonds, (list, tuple)) else set()
''')
# the forces: 7-4 last row · new clause · G-S4-4 · G-S4-6
a = s.index("        # end of each hold\n"); b = s.index("        su = r.setup if isinstance(r.setup")
s = s[:a] + '''        # every force that was handed in, whatever the dump is good for
        rows = {}
        for s in HOLDS:
            h = holds.get(s)
            if h is None or h.forces is None:
                continue
            if not isinstance(h.forces, dict):
                both("input_defect")
                continue
            rows[s] = {}
            for b, row in h.forces.items():
                cellsv = [None] * 4 if row is None else list(row) if isinstance(row, (list, tuple)) else None
                if cellsv is None or len(cellsv) != 4:
                    both("input_defect")
                    rows[s][b] = None                          # cut short: nobody knows which number is missing
                    for x in cellsv or ():
                        try:
                            num(x) if x is not None else None
                        except Odd as exc:
                            self.odd_force[s] |= exc.kind == "nonfinite"
                    continue
                v = []
                for x in cellsv:
                    try:
                        v.append((None if x is None else num(x), ""))
                    except Odd as exc:
                        v.append((None, exc.kind))
                        both("input_defect")
                        self.odd_force[s] |= exc.kind == "nonfinite"
                rows[s][b] = v
        # end of each hold
        known = r.force_source in ("bond_local_force", "dump_rebuild") if isinstance(r.force_source, str) else False
        for s in HOLDS:
            h = holds.get(s)
            if "no_hold_end_dump" in self.why[s] or h is None or not r.bonds or self.events is None or s3 is None or not known or self.end[s] is None:
                continue
            if s not in rows:
                if h.forces is None:
                    both("input_defect")
                continue
            self.dead[s] = {b for b, m in self.events if m <= self.end[s]}
            live, got = ids_ - self.dead[s], rows[s]
            if set(got) - ids_ or any(got[b] is None or any(x is not None or k for x, k in got[b]) for b in self.dead[s] & set(got)):
                self.why[s].add("survivor_mismatch")
            if live - set(got):
                self.why[s].add("bond_missing_in_dump")
            if any(got[b] is not None and got[b][0][0] is None and got[b][0][1] != "nonfinite" for b in live & set(got)):
                self.why[s].add("exclusion_source")
            odd = bool(live - set(got)) or any(got[b] is None or any(x is not None or k for x, k in got[b]) for b in self.dead[s] & set(got))
            if any(v is None for v in got.values()):
                continue                                       # a row that is not four numbers: not compared
            if odd:
                self.against = True
                self.unseen.discard(s)
            elif self.bonds is not None and all(b.i in self.edge and b.j in self.edge and b.i in self.R and b.j in self.R and b.i < b.j for b in r.bonds):
                self.F[s] = {b: [x for x, _k in got[b]] for b in live}
                self.unseen.discard(s)
''' + s[b:]
# the bed
a = s.index("def verdicts("); s = s[:a] + '''def verdicts(runs, seeds, tests, n_particles):
    """{(key, hold): (verdict, set of reasons)} for the planned cells."""
    plan = [(arm, P, s, W) for P in ("10", "100", "400") for s in seeds[P] for arm, Ws in (("main", ("0.11", "0.28", "0.56")), ("comp_fixed025", ("0.11",))) for W in Ws]
    given = {k: [] for k in plan}
    for r in runs:
        k = (r.arm, r.P_fab_MPa, r.seed, r.W_Jm2)
        if k in given:
            given[k].append(r)
    ev = {k: [Run(r, tests, n_particles, True) for r in given[k]] for k in plan}
    # G-S4-2: one file in two places (among runs of the plan; runs without any bond among themselves are not looked at)
    seats, shared = {}, set()
    for k in plan:
        for e in ev[k]:
            holds = e.r.holds if isinstance(e.r.holds, dict) else {}
            for place, sha in [("S3", e.r.S3_dump_sha256)] + [(s, holds[s].dump_sha256) for s in HOLDS if s in holds]:
                if hexed(sha):
                    seats.setdefault(sha, set()).add((k, place))
    for sha, at in seats.items():
        if len(at) > 1 and any(e.r.bonds for k, _p in at for e in ev[k]):
            shared |= {(k, p, sha) for k, p in at}
    for k, place, sha in shared:
        for e in ev[k]:
            for s in HOLDS if place == "S3" else (place,):
                e.why[s].add("no_S3_reference_dump" if place == "S3" else "no_hold_end_dump")
    out = {}
    for P in ("10", "100", "400"):
        for seed in seeds[P]:
            keys = [k for k in plan if k[1:3] == (P, seed)]
            main = [(k, e) for k in keys if k[0] == "main" for e in ev[k]]
            every = [e for k in keys for e in ev[k]]
            differ = lambda xs: None in xs or len(set(xs)) > 1                                              # noqa: E731
            tech = bool(main) and (any(differ([e.setup[m] for _k, e in main]) for m in range(3)) or differ([e.list for _k, e in main])
                                   or differ([e.table for e in every]) or differ([e.face_list for e in every]) or len({e.recorded for e in every} - {None}) > 1
                                   or any(e.odd_force[s] for _k, e in main for s in HOLDS) or any(e.unseen or e.against for _k, e in main)
                                   or any(k == k2 for k, _p, _s in shared for k2, _e in main) or any(len(ev[k]) > 1 for k in keys if k[0] == "main"))
            fail, na = False, set()
            for s in HOLDS:
                can = [(k, e) for k, e in main if s in e.F and not e.dead[s] and e.src == "pass" and "no_hold_end_dump" not in e.why[s] and not e.odd_force[s]]
                free = {id(e): not e.why[s] for _k, e in can}  # before anything of the bed is added
                for x in range(len(can)):
                    for y in range(x + 1, len(can)):
                        (k1, a), (k2, b) = can[x], can[y]
                        if k1 == k2 or a.list != b.list or a.list is None or a.table != b.table or a.table is None or a.setup != b.setup or None in a.setup:
                            continue
                        r = compare(a, b, s, {q for q, (i, j) in a.bonds.items() if not a.edge[i] and not a.edge[j]})
                        fail = fail or "exceed" in r.values()
                        if free[id(a)] and free[id(b)] and r[0] == "na":
                            na |= {(k1, s), (k2, s)}
            lists = [e for _k, e in main if e.list is not None]                                                 # an empty list is a list
            for k in keys:
                for s in HOLDS:
                    if not ev[k]:
                        out[k, s] = ("N/A", {"run_missing"})
                        continue
                    bed = ({"wcheck_tech_hold"} if tech else set()) | ({"wcheck_fail"} if fail else set())
                    if len(ev[k]) > 1:
                        out[k, s] = ("HOLD", {"duplicate_run"} | bed)
                        continue
                    e = ev[k][0]
                    why = set(e.why[s]) | bed
                    if k[0] == "main":
                        if (k, s) in na and not tech and not fail:
                            why.add("wcheck_normal_na")
                    else:
                        if None in e.setup or any(e.setup[m] != x.setup[m] for _k, x in main for m in (0, 1)):
                            why.add("wcheck_tech_hold")
                        if e.list is not None and any({b[:3] for b in e.list} != {b[:3] for b in m.list} for m in lists):
                            why.add("wcheck_tech_hold")
                        for ij, ids in e.twins:
                            if not lists:
                                why.add("wcheck_tech_hold")    # nobody can say whether it is two bonds
                            elif not any(all(q in m.req and m.req[q][:2] == ij for q in ids) and len({m.req[q][2] for q in ids}) == len(ids) for m in lists):
                                why.add("input_defect")
                    hold = why & {"ac_source_invalid", "coefficient_mismatch", "face_list_open", "wcheck_fail", "wcheck_tech_hold", "exclusion_source", "bond_missing_in_dump", "survivor_mismatch", "input_defect"}
                    out[k, s] = ("HOLD" if hold else "N/A" if why else "GO", why)
    return out
'''
Path("oracle71b.py").write_text(s, encoding="utf-8")
print("oracle71b.py", s.count("\n"), "lines")
