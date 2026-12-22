"""Wrong implementations against the tests, after the fixes of the attack on v7.1 (PA71).

    python3 mutants_v71b.py new [first [last]]      # one or more per new guard; only class TestPA71 runs, so a hit means that a new test sees it
    python3 mutants_v71b.py v71 [first [last]]      # the 72 of ../w_ad_req04_pellet_v71_checks_20261222/mutants_v71.py (class TestV71 and the decision tests); eight edits fit the rewritten lines
    python3 mutants_v71b.py old [first [last]]      # the 27 of ../w_ad_req04_pellet_v7_preattack_20261222/after_fix/a18_after_fix.py, unchanged (the whole test file)

Numbers from the list, both ends included; 0 = the module itself (control).  Every edit has to fit the module exactly once.
A file mutants_hints.txt beside this script ("name | test") is only a short cut: that test runs first, and if it does not see the mistake all of them run.
"""
import importlib.util, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.dont_write_bytecode = True
SRC = (ROOT / "scripts/req04_weak_boundary.py").read_text(encoding="utf-8")
CLEAN = '        clean = [c for c in main if s in c.forces and not c.dead(s) and not {"force_source_unqualified", "no_hold_end_dump"} & set(c.why[s])]'
WHOLE = 'whole = {id(c) for c in clean if not c.why[s]}'
SEATS = '        for (_k, where), cs in at.items() if len(at) > 1 and any(c.ri.bonds for cs in at.values() for c in cs) else ():\n'
STILL = 'still = {b for b in dead & set(rows) if b in torn or any(x is not None or kind for x, kind in rows[b])}'
NEW = [
    ("control", []),
    # 01 — a fault of the bed is not lost by a second defect
    ("01 a dump that could not be compared holds nothing", [(' + [("forces_not_compared", len(c.unseen))]:', ':')]),
    ("01 only the hold of 2.5 can be 'not compared'", [('("forces_not_compared", len(c.unseen))', '("forces_not_compared", len(c.unseen & {HOLDS[0]}))')]),
    ("01 a run given twice is taken out of the bed (as in v7.1)", [('if k[1:3] == (P, seed) for c in cs]', 'if k[1:3] == (P, seed) and len(cs) == 1 for c in cs]')]),
    ("01 a run given twice does not hold the bed", [('    if len({c.ri.W_Jm2 for c in main}) < len(main):\n', '    if False:\n')]),
    ("01 the reasons of the bed are not listed for a run given twice", [('            for x in got[k] if not c else ():', '            for x in ():')]),
    ("01 the own reasons of one of the two are taken over", [('for name, box in x.why[s].items() if name in ("wcheck_fail", "wcheck_tech_hold")})', 'for name, box in x.why[s].items()})')]),
    ("01 numbers that are not finite count only in a dump with a fingerprint", [('for row in c.rows[s].values() for _x, kind in row)', 'for row in (c.rows[s].values() if h.dump_sha256 else ()) for _x, kind in row)')]),
    ("01 no pair is looked at once the bed has a technical fault (as in v7.1)", [(CLEAN, CLEAN.replace("if s in c.forces", "if not tech and s in c.forces"))]),
    ("01 two inputs of one run are a pair", [('            if a.ri.W_Jm2 == b.ri.W_Jm2 or ident', '            if ident')]),
    ("01 a list with a wrong pair is compared", [('        elif c.paired:\n', '        else:\n')]),
    ("01 an event before S3 is a break (as in v7.1)", [('and _is_step(e[1]) and e[1] > after:', 'and _is_step(e[1]):')]),
    ("01 half a step is a step", [('and _is_step(e[1]) and e[1] > after:', 'and isinstance(e[1], Real) and e[1] > after:')]),
    ("01 an event of another form is no defect", [('        else:\n            c.defect("break_event")\n    broken', '    broken')]),
    ("01 the first of two breaks of one bond counts (as in v7.1)", [('        if same_step:\n            broken[b]', '        if True:\n            broken[b]')]),
    ("01 a break reported twice is no break", [('        same_step = len(set(at)) == 1 ', '        same_step = len(at) == 1 ')]),
    ("01 a break reported twice is no defect", [('            c.defect("break_event", len(at) - same_step)', '            c.defect("break_event", len(at) - same_step) if not same_step else None')]),
    ("01 malformed rows count only in a usable dump", [('        if torn:\n            c.defect("force_row", torn)\n', ''), ('        if torn:                                               # 견줄 수 없다 (`unseen` 에 남는다)\n            pass\n', '        if torn:\n            c.defect("force_row", len(torn))\n')]),
    ("01 a hold that was not read is a defect", [('        if h is None or h.forces is None: ', '        if h is None: ')]),
    ("01 where the hold ends is not known, and the dump is judged all the same", [('        if "no_hold_end_dump" in c.why[s] or c.end[s] is None: ', '        if "no_hold_end_dump" in c.why[s]: ')]),
    ("01 a source nobody knows was compared", [(' or c.ri.force_source not in FORCE_SOURCES:\n        return', ':\n        return')]),
    # 02 — one file in two places
    ("02 nobody looks (as in v7.1)", [('    _same_dumps(got)\n', '')]),
    ("02 only inside a bed", [('seats.setdefault(sha, {}).setdefault((k, where), [])', 'seats.setdefault((sha, k[1:3]), {}).setdefault((k, where), [])')]),
    ("02 the S3 dumps are not looked at", [('[("S3", c.ri.S3_dump_sha256)] + [', '[')]),
    ("02 the bed of the main arm is not held", [('                c.bed_fault("same_dump_twice")\n', '')]),
    ("02 a second S3 dump holds nothing by itself", [('c.add("no_S3_reference_dump" if where == "S3" else "no_hold_end_dump", "same_dump_twice", states=HOLDS if where == "S3" else (where,))', 'where == "S3" or c.add("no_hold_end_dump", "same_dump_twice", states=(where,))')]),
    ("02 internal runs count as well", [('    _same_dumps(got)\n', '    _same_dumps({**got, **{(n,): [Checked(ri)] for n, ri in enumerate(extra)}})\n')]),
    ("02 runs without any bond count as well", [(SEATS, SEATS.replace(" and any(c.ri.bonds for cs in at.values() for c in cs)", ""))]),
    ("02 two missing fingerprints are the same", [('                if _is_sha(sha):\n', '                if True:\n')]),
    # 03 — the S3 step
    ("03 it is not looked at", [('    if not _is_step(ri.S3_step):\n        c.defect("S3_step")\n', '')]),
    ("03 any number is a step", [('    return isinstance(x, Integral) and not isinstance(x, bool) and x >= 0', '    return isinstance(x, Real) and not isinstance(x, bool) and not x < 0')]),
    ("03 True is a step", [('    return isinstance(x, Integral) and not isinstance(x, bool) and x >= 0', '    return isinstance(x, Integral) and x >= 0')]),
    ("03 0 is no step", [('    return isinstance(x, Integral) and not isinstance(x, bool) and x >= 0', '    return isinstance(x, Integral) and not isinstance(x, bool) and x > 0')]),
    # 04 — both holds
    ("04 an unknown word holds one cell (as in v7.1)", [('            self.defect(f"unknown_{column}")', '            self.add("input_defect", f"unknown_{column}", 1, states)')]),
    ("04 the order of the records holds one cell (as in v7.1)", [('                c.defect("record_order")', '                c.add("input_defect", "record_order", 1, (s,))')]),
    ("04 a number that is not finite holds one cell of the comparison arm", [('            c.defect("nonfinite_force", kinds["nonfinite"])', '            c.add("input_defect", "nonfinite_force", kinds["nonfinite"], (s,))')]),
    ("04 a text holds one cell", [('            c.defect("force_not_a_number", kinds["unreadable"])', '            c.add("input_defect", "force_not_a_number", kinds["unreadable"], (s,))')]),
    ("04 a short row holds one cell", [('            c.defect("force_row", torn)', '            c.add("input_defect", "force_row", torn, (s,))')]),
    # 05 — the neighbours say nothing
    ("05 a held run is a partner (as in v7.1)", [(WHOLE, 'whole = {id(c) for c in clean if not {"exclusion_source", "survivor_mismatch"} & set(c.why[s])}')]),
    ("05 one of the two without a reason is enough", [('            if {id(a), id(b)} <= whole:\n', '            if {id(a), id(b)} & whole:\n')]),
    ("05 a reason at the other hold counts as well", [(WHOLE, 'whole = {id(c) for c in clean if not any(c.why.values())}')]),
    # 06 — sizes
    ("06 a number of any size (as in v7.1)", [('0 < x < 10 ** 18\n', '0 < x\n')]),
    ("06 17 digits", [('0 < x < 10 ** 18\n', '0 < x < 10 ** 17\n')]),
    ("06 an area of any size (as in v7.1)", [(' or exact(A) and not 1e-280 < float(A) < 1e280:', ':')]),
    ("06 an area has to be of a real size", [('not 1e-280 < float(A) < 1e280:', 'not 1e-200 < float(A) < 1e200:')]),
    # 07 — not in the dump
    ("07 not in the dump = not read (as in v7.1)", [('            c.add("bond_missing_in_dump", n=len(lost), states=(s,))', '            c.add("exclusion_source", "force_source", len(lost), (s,))')]),
    ("07 it does not hold the bed", [('            c.bed_fault("events_against_dump", len(lost) + len(still))\n', '')]),
    ("07 a dead bond in the dump does not hold the bed", [('        elif lost or still: ', '        elif lost: ')]),
    ("07 the bond is not among the counted reasons", [('        no_force = lost | missing | torn & live\n', '        no_force = missing | torn & live\n')]),
    # 08 — text and numbers
    ("08 a text is a number that is not finite (as in v7.1)", [('            c.defect("force_not_a_number", kinds["unreadable"])', '            c.defect("nonfinite_force", kinds["unreadable"]); c.bed_fault("nonfinite_force", kinds["unreadable"])')]),
    ("08 a text is simply not read", [('        if kinds["unreadable"]: ', '        if False: ')]),
    ("08 1e400 is a text", [(' or exc.reason == "out_of_range" and abs(float(x)) > 1', '')]),
    ("08 1e-400 is not finite", [('exc.reason == "out_of_range" and abs(float(x)) > 1', 'exc.reason == "out_of_range"')]),
    ("08 rows of bonds nobody made are not read", [('for row in c.rows[s].values() for _x, kind in row)', 'for b, row in c.rows[s].items() if b in {x.bond_id for x in c.ri.bonds} for _x, kind in row)')]),
    # 09 — one bed
    ("09 the particle tables are not compared (as in v7.1)", [('("particle_table", [c.table for c in main + comp]), ', '')]),
    ("09 the face lists are not compared (as in v7.1)", [(', ("face_list", [c.face_mark for c in main + comp])]', ']')]),
    ("09 the records of the area tool are not compared", [('    if main and len(originals) > 1:\n', '    if False:\n')]),
    ("09 the comparison arm is left out: particles", [('[c.table for c in main + comp]', '[c.table for c in main]')]),
    ("09 the comparison arm is left out: faces", [('[c.face_mark for c in main + comp]', '[c.face_mark for c in main]')]),
    ("09 the comparison arm is left out: records", [('originals = {c.original for c in main + comp}', 'originals = {c.original for c in main}')]),
    ("09 the plate flag is not in the fingerprint", [('{p.pid},{_text(p.R_um)},{int(bool(p.boundary))}', '{p.pid},{_text(p.R_um)}')]),
    ("09 the radius is not in the fingerprint", [('{p.pid},{_text(p.R_um)},{int(bool(p.boundary))}', '{p.pid},{int(bool(p.boundary))}')]),
    ("09 the order of the particles is in the fingerprint", [('    rows = sorted((p.pid, f"', '    rows = list((p.pid, f"')]),
    ("09 a missing record is another record", [('main + comp} - {None} ', 'main + comp} ')]),
    ("09 the bonds of the comparison arm are not compared", [('                held["comparison_bond_list"] = 1\n', '                pass\n')]),
    ("09 only their numbers are compared", [('any({b: x[0] for b, x in m.items()} != mine for m in lists)', 'any(set(m) != set(mine) for m in lists)')]),
    # 10 — written twice
    ("10 a bond may be written twice (as in v7.1)", [('    if c.twins and ARMS[ri.arm][0] != "fixed_0.25": ', '    if False: ')]),
    ("10 a pair has one bond", [('(b.i, b.j, exact(b.a_req_um))', '(b.i, b.j)')]),
    ("10 another spelling is another bond", [('(b.i, b.j, exact(b.a_req_um))', '(b.i, b.j, b.a_req_um)')]),
    ("10 the literal rule for the comparison arm too", [(' and ARMS[ri.arm][0] != "fixed_0.25": ', ': ')]),
    ("10 the comparison arm is not looked at", [('        if double and lists: ', '        if False: ')]),
    ("10 alone it is let through", [('            if c.twins and not lists: ', '            if False: ')]),
    ("10 the main arm need not have two radii", [('len({m[b][1] for b in ids if m.get(b, ("",))[0] == ij}) == len(ids)', 'all(b in m for b in ids)')]),
    # 11 · 12 · 13
    ("11 no word about bonds without a face", [('             no_face=sum(1 for why in c.geo.values() if {"no_face", "zero_area"} & set(why)))', '             no_face=0)')]),
    ("11 those on a face without area are left out", [('{"no_face", "zero_area"} & set(why)))', '"no_face" in why))')]),
    ("12 the order in which the runs came", [('sorted(extra, key=lambda ri: [str(x) for x in (ri.arm, ri.P_fab_MPa, ri.seed, ri.W_Jm2)])', 'extra')]),
    ("13 an empty row of a dead bond is in the dump (as in v7.1)", [(STILL, 'still = dead & set(rows)')]),
    ("13 a dead bond with one number left is empty", [(STILL, STILL.replace("any(x is not None", "all(x is not None"))]),
    ("13 an empty row of a bond nobody made is not there", [('len(set(rows) - set(c.broken))', 'sum(1 for b in set(rows) - set(c.broken) if any(x is not None for x, _k in rows[b]))')]),
    ("13 the inside table does not say what left (as in v7.1)", [('dict(gone, handover=cell.verdict', 'dict(handover=cell.verdict')]),
    ("13 p_vir has to be there before the band as well (as in v7.1)", [('            or any(r[1] is None for r in rows) or', '            or any(r[1] is None or r[2] is None for r in rows) or')]),
    ("13 an unread p_vir inside the window breaks off", [('any(r[2] is None or r[1] <= 0 or r[2] <= 0 for r in win)', 'any(r[1] <= 0 or r[2] <= 0 for r in win)')]),
    ("13 only Python's own true and false (as in v7.1)", [('    return isinstance(x, bool) or getattr(getattr(x, "dtype", None), "kind", "") == "b" and getattr(x, "ndim", 1) == 0', '    return isinstance(x, bool)')]),
    ("13 an array of flags is a flag", [(' == "b" and getattr(x, "ndim", 1) == 0', ' == "b"')]),
]
REWRITTEN = {                                                  # the eight of v7.1 whose lines were rewritten: the same mistake in the new words
    "C101 a run without one normal force is not looked at": [(CLEAN, CLEAN.replace('{"force_source_unqualified", ', '{"force_source_unqualified", "exclusion_source", '))],
    "C101 a dump with an unknown bond is not looked at": [(CLEAN, CLEAN.replace('{"force_source_unqualified", ', '{"force_source_unqualified", "survivor_mismatch", '))],
    "C101 a run without one normal force counts as a partner": [(WHOLE, 'whole = {id(c) for c in clean}')],
    "C203 only the number of faces is compared": [('    if c.face_mark and digest != c.face_mark[1]:\n', '    if False:\n')],
    "A201 a bond id of -1 or 0 is an id": [('not isinstance(x, bool) and 0 < x < 10 ** 18', 'not isinstance(x, bool)')],
    "A201 True is an id": [('    return isinstance(x, Integral) and not isinstance(x, bool) and 0 < x < 10 ** 18\n', '    return isinstance(x, Integral) and 0 < x < 10 ** 18\n')],
    "A202 the setup of the comparison arm is not looked at (as in v7)": [('        if c in comp:                                          #', '        if False:                                              #')],
    "A202 its setup holds the main arm too": [('    for c in main + comp:\n        held = dict(tech)\n', '    for c in comp + main:\n        held = tech\n')],
}


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def hints():
    """{name of a mutant: Class.test that saw it last time}"""
    f, tests = HERE / "mutants_hints.txt", (ROOT / "scripts/test_req04_weak_boundary.py").read_text(encoding="utf-8")
    where = {t: c for c, body in re.findall(r"^class (\w+)\(\w+(?:\.\w+)?\):\n(.*?)(?=^class |\Z)", tests, re.M | re.S) for t in re.findall(r"^    def (test_\w+)", body, re.M)}
    rows = [x.split(" | ") for x in f.read_text(encoding="utf-8").split("\n") if " | " in x] if f.exists() else []
    return {name: f"{where[t]}.{t}" for name, t in rows if t in where}


def hits(code, names):
    """The module text put in the place of the module → (return code, the first test that fails)."""
    with tempfile.TemporaryDirectory() as td:
        os.makedirs(f"{td}/scripts"); os.makedirs(f"{td}/docs")
        Path(f"{td}/scripts/req04_weak_boundary.py").write_text(code, encoding="utf-8")
        for f in ("test_req04_weak_boundary.py", "req03_trackb_bpm_mapping.py", "req03_trackb_pellet_runner.py"):
            shutil.copy(ROOT / "scripts" / f, f"{td}/scripts/{f}")
        os.symlink(ROOT / "docs/reviews", f"{td}/docs/reviews")
        r = subprocess.run([sys.executable, "-B", f"{td}/scripts/test_req04_weak_boundary.py", "-f"] + names, capture_output=True, text=True)
    return r.returncode, [x.split()[1] for x in r.stderr.split("\n") if x.startswith(("FAIL:", "ERROR:"))]


if __name__ == "__main__":
    kind, args, sys.argv = sys.argv[1], sys.argv[2:], sys.argv[:1]
    if kind == "new":
        M, names = NEW, ["TestPA71"]
    elif kind == "v71":
        M, names = [(n, REWRITTEN.get(n, e)) for n, e in load("mutants_v71", HERE.parent / "w_ad_req04_pellet_v71_checks_20261222/mutants_v71.py").M], ["TestV71", "TestDecision"]
        assert set(REWRITTEN) <= {n for n, _e in M}
    else:
        M, names = [(n, e) for n, _note, e in load("a18_after_fix", HERE.parent / "w_ad_req04_pellet_v7_preattack_20261222/after_fix/a18_after_fix.py").M], []
    first, last = int(args[0]) if args else 0, min(int(args[1]) if len(args) > 1 else len(M) - 1, len(M) - 1)
    caught, known = 0, hints()
    for k in range(first, last + 1):
        name, edits = M[k]
        code = SRC
        for a, b in edits:
            assert code.count(a) == 1, (name, code.count(a), a)
            code = code.replace(a, b)
        rc, bad = hits(code, [known[name]]) if name in known and edits else (0, [])
        if not bad:
            rc, bad = hits(code, names)
        caught += bool(bad) and bool(edits)
        print(f"{k:2d}", "passes all" if rc == 0 else "caught    ", "|", name, "|", " ".join(bad), flush=True)
    print(f"{kind}: caught {caught} of {sum(1 for _n, e in M[first:last + 1] if e)} ({first}-{last} of {len(M) - 1})")
