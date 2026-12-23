"""Wrong implementations against the tests of v7.2.

    python3 mutants_v72.py v72  [first [last]]     # one or more per new guard; only class TestV72 runs, so a hit means that a new test sees it
    python3 mutants_v72.py v71b [first [last]]     # the 83 of ../w_ad_req04_pellet_v71b_checks_20261222/mutants_v71b.py (class TestPA71)
    python3 mutants_v72.py v71  [first [last]]     # its 72 of v7.1 (class TestV71 and the decision tests)
    python3 mutants_v72.py old  [first [last]]     # the 27 of the attack on v7 (the whole test file)

Numbers from the list, both ends included; 0 = the module itself (control).  Every edit has to fit the module exactly once.  The old lists are read from their own files, which are not changed;
eleven of their edits sat on lines that v7.2 rewrote: the same mistake in the new words is in MOVED (three of them were about a component that only some bonds have; that rule is gone, see the notes).
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V71B = HERE.parent / "w_ad_req04_pellet_v71b_checks_20261222"
b = load("mutants_v71b", V71B / "mutants_v71b.py")
PART = '        part = {comp: len(x) for comp, x in zip(COMPONENTS, unread) if 0 < len(x) < len(here)} '
STOP = '        if torn or part:                                       # 견줄 수 없다 (`unseen` 에 남는다)\n            pass\n'
DEFECT = '        for comp, n in part.items():\n            c.defect(f"partly_read_{comp}", n)\n'
HERE_ = '        here = live & set(rows) - torn\n'
UNREAD = 'if rows[b][k][0] is None and rows[b][k][1] != "nonfinite"}'
BOTH = '        both = {b: (x[b][k], y[b][k]) for b in x}\n'
EMPTY = '        if "force_source_unqualified" in c.why[s] and (given is None or rows is not None and all(row == [(None, "")] * 4 for row in rows.values())):\n'
ROWS = '    rows = [(_step(step), _number(p)[0], _number(v)[0]) for step, p, v in records] '
OUTSIDE = 'reasons=";".join(dict.fromkeys(ONE_WORD.get(x, x) for x in why)), reason_counts'
READ = 'exact(b.a_req_um) if _positive(b.a_req_um) else None)'
DOUBLES = [('        a = exact(A)\n        v = [a * exact(x) for x in n]\n', '        a = float(A)\n        v = [a * float(x) for x in n]\n'), ('        total = _sum(sums[3])\n', '        total = math.fsum(sums[3])\n'),
           ('any(abs(_sum(sums[k])) > tol * total for', 'any(abs(math.fsum(sums[k])) > float(tol) * total for')]
NEW = [
    ("control", []),
    # R471C-P101 — a component is there for every living bond or for none
    ("C101 some bonds lack it: the component is not compared (as in v7 and, for inner bonds, v7.1)", [(PART, '        part = {} ')]),
    ("C101 some bonds lack it: the others are compared", [(PART, '        part = {} '), (BOTH, '        both = {b: (x[b][k], y[b][k]) for b in x if None not in (x[b][k], y[b][k])}\n')]),
    ("C101 a defect of the run that does not hold the bed", [(STOP, STOP.replace("if torn or part:", "if torn:"))]),
    ("C101 the bed is held, the run has no defect", [(DEFECT, '')]),
    ("C101 the normal force is not looked at", [('zip(COMPONENTS, unread) if 0 <', 'list(zip(COMPONENTS, unread))[1:] if 0 <')]),
    ("C101 only the normal force is looked at", [('zip(COMPONENTS, unread) if 0 <', 'list(zip(COMPONENTS, unread))[:1] if 0 <')]),
    ("C101 a value that is not finite is not there", [(UNREAD, 'if rows[b][k][0] is None}')]),
    ("C101 the rows of bonds that broke count", [(HERE_, '        here = set(rows) - torn\n')]),
    ("C101 the rows of bonds nobody made count", [(HERE_, '        here = set(rows) - torn - dead\n')]),
    ("C101 only bonds between inner cells count", [(HERE_, '        here = {b for b in live & set(rows) - torn if "boundary_bond" not in c.geo.get(b, [])}\n')]),
    ("C101 only in a run without a break", [('if 0 < len(x) < len(here)}', 'if 0 < len(x) < len(here) and not dead}')]),
    ("C101 the last living bond without it is a damaged dump", [('if 0 < len(x) < len(here)}', 'if 0 < len(x) < max(len(here), 2)}')]),
    ("C101 one bond without it is let through", [('if 0 < len(x) < len(here)}', 'if 1 < len(x) < len(here)}')]),
    ("C101 all but one without it is 'none'", [('if 0 < len(x) < len(here)}', 'if 0 < len(x) < len(here) - 1}')]),
    ("C101 counted once per component", [('part = {comp: len(x) for', 'part = {comp: 1 for')]),
    ("C101 only the hold in which it was found", [('c.defect(f"partly_read_{comp}", n)', 'c.add("input_defect", f"partly_read_{comp}", n, (s,))')]),
    ("C101 two runs that lack it at the same bond", [(STOP, STOP.replace("if torn or part:", "if torn:")), (BOTH, '        both = {b: (x[b][k], y[b][k]) for b in x if (x[b][k], y[b][k]) != (None, None)}\n')]),
    # R471C-P102 · R471A-P201 — steps
    ("C102 a record keeps the type it came in", [(ROWS, ROWS.replace("_step(step)", "step if _is_step(step) else None"))]),
    ("C102 converted after the 10,000 steps were added", [(ROWS, ROWS.replace("_step(step)", "step if _is_step(step) else None")), ('win, end = rows[first:], rows[first][0] + HOLD_STEPS', 'win, end = rows[first:], int(rows[first][0] + HOLD_STEPS)')]),
    ("C102 the step of S3 keeps its type", [('    start = _step(c.ri.S3_step)\n', '    start = c.ri.S3_step if _is_step(c.ri.S3_step) else None\n'), ('    start = _step(start)\n', '')]),
    ("C102 the number of faces keeps its type", [('abs(c.original[0] - len(c.ri.faces))', 'abs(count - len(c.ri.faces))')]),
    ("A201 the steps of the records are not checked", [(ROWS, ROWS.replace("_step(step)", "step"))]),
    ("A201 only the first of them", [('    odd = sum(1 for r in rows if r[0] is None) +', '    odd = sum(1 for r in rows[:1] if r[0] is None) +')]),
    ("C102 the start of the hold keeps its type", [('    start = _step(start)\n', '')]),
    ("A201 the start of the hold is not checked", [(' + (start is not None and _step(start) is None)\n', '\n')]),
    ("A201 a step that is no step makes the hold unsettled", [('        raise WeakBoundaryError("record_step", counts={"not_a_step": odd})\n', '        return None, ["(ㄱ)"]\n')]),
    ("A201 one defect, however many", [('            c.defect(exc.reason, sum(exc.counts.values()) or 1)\n', '            c.defect(exc.reason)\n')]),
    ("A201 the step of the dump is compared as it came (as in v7.1)", [('        at = _step(h.dump_step)\n', '        at = h.dump_step\n'), ('or _step(c.ri.holds[s].dump_step) != c.end[s]: ', 'or c.ri.holds[s].dump_step != c.end[s]: ')]),
    ("A201 a dump step that is no step is a dump of another step", [('or not odd and at != c.end[s]:', 'or at != c.end[s]:')]),
    ("A201 … is no defect", [('            c.defect("dump_step")\n', '            pass\n')]),
    ("A201 … and the dump is judged all the same", [(' or _step(c.ri.holds[s].dump_step) != c.end[s]: ', ': ')]),
    ("A201 no dump step is a defect", [('        odd = at is None and h.dump_step is not None\n', '        odd = at is None\n')]),
    ("A201 the step of a break is not checked", [('        at = _step(e[1]) if isinstance(e,', '        at = (e[1] if isinstance(e[1], Real) else None) if isinstance(e,')]),
    # R471C-P103 — closure
    ("C103 in doubles (as in v7.1)", DOUBLES),
    ("C103 the limit itself is open", [('> tol * total for', '>= tol * total for')]),
    ("C103 the limit is the double 1e-12", [('tol: Fraction = UNIT_TOL)', 'tol: Fraction = Fraction(1e-12))')]),
    ("C103 the normal is a double", [('v = [a * exact(x) for x in n]', 'v = [a * Fraction(float(x)) for x in n]')]),
    ("C103 the area is a double", [('        a = exact(A)\n', '        a = Fraction(float(A))\n')]),
    ("C103 a cell at a plate is asked for z", [('for k in range(2 if cells[p] else 3)', 'for k in range(3)')]),
    # R471C-P104 — one word outside
    ("C104 three names outside (as in v7.1)", [(OUTSIDE, 'reasons=";".join(why), reason_counts')]),
    ("C104 survivor_mismatch keeps its name", [('(("exclusion_source", "bond_missing_in_dump", "survivor_mismatch"), "survivor_dump_fault")', '(("exclusion_source", "bond_missing_in_dump"), "survivor_dump_fault")')]),
    ("C104 the word once for each of them", [(OUTSIDE, 'reasons=";".join(ONE_WORD.get(x, x) for x in why), reason_counts')]),
    ("C104 one word inside as well", [('        kept.append(dict(line, reasons=";".join(why))) ', '        kept.append(line) ')]),
    # R471A-P202 — which radii show two bonds
    ("A202 a radius that cannot be read is another radius (as in v7.1)", [(READ, '_text(b.a_req_um))')]),
    ("A202 0 and less are radii", [(READ, '_number(b.a_req_um)[0])')]),
    ("A202 one radius is enough", [(' - {None}) == len(ids) for m in lists)', ' - {None}) >= 1 for m in lists)')]),
    ("A202 a list with one bad radius shows nothing at all", [('for m in main if m.digest] ', 'for m in main if m.digest and all(_positive(b.a_req_um) for b in m.ri.bonds)] ')]),
    # R471A-P203 — no forces from a source that failed its test
    ("A203 it owes its forces (as in v7.1)", [(EMPTY, EMPTY.replace('if "force', 'if False and "force'))]),
    ("A203 only a missing table is nothing", [(EMPTY, EMPTY.replace('(given is None or rows is not None and all(row == [(None, "")] * 4 for row in rows.values()))', 'given is None'))]),
    ("A203 a missing table is still a defect", [(EMPTY, EMPTY.replace('(given is None or rows', '(rows'))]),
    ("A203 any source may leave them out", [(EMPTY, EMPTY.replace('"force_source_unqualified" in c.why[s] and (', '('))]),
    ("A203 what it hands in is not looked at", [(EMPTY, '        if "force_source_unqualified" in c.why[s]:\n')]),
    ("A203 a short row is an empty row", [(EMPTY, EMPTY.replace('row == [(None, "")] * 4', 'not any(x is not None or kind for x, kind in row)'))]),
    ("A203 a text is an empty row", [(EMPTY, EMPTY.replace('row == [(None, "")] * 4', 'len(row) == 4 and not any(x is not None for x, _k in row)'))]),
    ("A203 the hold stays 'not compared'", [('            c.unseen.discard(s)                                # 힘 출처가', '            pass                                               # 힘 출처가')]),
    # R471A-P301 — one pair, one face
    ("A301 a pair may have two faces in a copy (as in v7.1)", [(' or len({(r.face.i, r.face.j) for r in out}) != len(out): ', ': ')]),
]
MOVED = {                                                      # old names → the same mistake in the words of v7.2
    "01 an event before S3 is a break (as in v7.1)": [('        if at is not None and (s3 is None or at > s3):\n', '        if at is not None:\n')],
    "01 half a step is a step": [('        at = _step(e[1]) if isinstance(e,', '        at = (e[1] if isinstance(e[1], Real) else None) if isinstance(e,')],
    "01 malformed rows count only in a usable dump": [('        if torn:\n            c.defect("force_row", torn)\n', ''), (STOP, STOP.replace("            pass\n", '            if torn:\n                c.defect("force_row", len(torn))\n'))],
    "01 where the hold ends is not known, and the dump is judged all the same": [(' or c.end[s] is None or _step(c.ri.holds[s].dump_step) != c.end[s]: ', ': ')],
    "10 the main arm need not have two radii": [('len({m[b][1] for b in ids if m.get(b, ("",))[0] == ij} - {None}) == len(ids)', 'all(b in m for b in ids)')],
    "C101 one missing bond makes the component na (as in v7)": [(PART, '        part = {} ')],
    "C101 the scale is taken from the inner bonds that could be read": [(PART, '        part = {} '), (BOTH, '        both = {b: (x[b][k], y[b][k]) for b in x if None not in (x[b][k], y[b][k])}\n')],
    "C101 exactly the allowance counts as an excess": [('for p, q in both.values()) * 200 > D', 'for p, q in both.values()) * 200 >= D')],
    "C101 nothing beyond the allowance, a bond missing: pass": [('        if any(None in p for p in both.values()):\n', '        if all(None in p for p in both.values()):\n')],
    "C101 only inner bonds are looked at for the difference": [('max(abs(p - q) for p, q in both.values()) * 200', 'max(abs(p - q) for b, (p, q) in both.items() if b in inside) * 200')],
    "C103 the counts stand in the reasons": [(OUTSIDE, 'reasons=";".join(counts), reason_counts')],
}

if __name__ == "__main__":
    kind, args, sys.argv = sys.argv[1], sys.argv[2:], sys.argv[:1]                                        # the oldest list reads the arguments itself
    old = {"v71b": lambda: b.NEW, "v71": lambda: [(n, b.REWRITTEN.get(n, e)) for n, e in load("mutants_v71", HERE.parent / "w_ad_req04_pellet_v71_checks_20261222/mutants_v71.py").M],
           "old": lambda: [(n, e) for n, _note, e in load("a18_after_fix", HERE.parent / "w_ad_req04_pellet_v7_preattack_20261222/after_fix/a18_after_fix.py").M]}
    M = NEW if kind == "v72" else [(n, MOVED.get(n, e)) for n, e in old[kind]()]
    names = {"v72": ["TestV72"], "v71b": ["TestPA71"], "v71": ["TestV71", "TestDecision"], "old": []}[kind]
    first, last = int(args[0]) if args else 0, min(int(args[1]) if len(args) > 1 else len(M) - 1, len(M) - 1)
    caught, known = 0, b.hints() if kind != "v72" else {}
    for k in range(first, last + 1):
        name, edits = M[k]
        code = b.SRC
        for x, y in edits:
            assert code.count(x) == 1, (name, code.count(x), x)
            code = code.replace(x, y)
        rc, bad = b.hits(code, [known[name]]) if name in known and edits else (0, [])
        if not bad:
            rc, bad = b.hits(code, names)
        caught += bool(bad) and bool(edits)
        print(f"{k:2d}", "passes all" if rc == 0 else "caught    ", "|", name, "|", " ".join(bad), flush=True)
    print(f"{kind}: caught {caught} of {sum(1 for _n, e in M[first:last + 1] if e)} ({first}-{last} of {len(M) - 1})")
