"""Wrong implementations of the guards that v7.1 added: does a test written for v7.1 (class TestV71) see each of them?

    python3 mutants_v71.py [first [last]]        # numbers from the list, both ends included; nothing = all

Same pattern as docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/after_fix/a18_after_fix.py: every edit has to fit the module exactly once.
Only TestV71 is run on a wrong module, so a hit means that a new test sees it (the older tests may see it as well).
"""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = (ROOT / "scripts/req04_weak_boundary.py").read_text(encoding="utf-8")
M = [
    ("identity (control)", []),
    # R4V7C-P101
    ("C101 one missing bond makes the component na (as in v7)", [('        D = 0 if any(b in inside and b not in read for b in x) else', '        D = 0 if len(read) < len(x) else')]),
    ("C101 the scale is taken from the inner bonds that could be read", [('D = 0 if any(b in inside and b not in read for b in x) else max(', 'D = max(')]),
    ("C101 exactly the allowance counts as an excess", [('for p, q in read.values()) * 200 > D', 'for p, q in read.values()) * 200 >= D')]),
    ("C101 nothing beyond the allowance, a bond missing: pass", [('"pass" if D and len(read) == len(x) else "na"', '"pass" if D else "na"')]),
    ("C101 only inner bonds are looked at for the difference", [('max(abs(p - q) for p, q in read.values()) * 200', 'max(abs(p - q) for b, (p, q) in read.items() if b in inside) * 200')]),
    ("C101 a run without one normal force is not looked at", [('and not c.dead(s) and "force_source_unqualified" not in c.why[s]}', 'and not c.dead(s) and not {"force_source_unqualified", "exclusion_source"} & set(c.why[s])}')]),
    ("C101 a dump with an unknown bond is not looked at", [('and not c.dead(s) and "force_source_unqualified" not in c.why[s]}', 'and not c.dead(s) and not {"force_source_unqualified", "survivor_mismatch"} & set(c.why[s])}')]),
    ("C101 a run without one normal force counts as a partner", [('        whole = {W for W, c in clean.items() if not {"exclusion_source", "survivor_mismatch"} & set(c.why[s])}', '        whole = set(clean)')]),
    # R4V7C-P303
    ("C303 a failure keeps the words of a pass", [('        return "fail", _failed_parts(pairs)', '        return "fail", part')]),
    ("C303 the cells of a failing bed keep their own words", [('s4_wcheck_components=_failed_parts(seen_pairs) if fail else part)', 's4_wcheck_components=part)')]),
    ("C303 only what exceeded is named", [('for word in ("exceed", "na") for c in COMPONENTS', 'for word in ("exceed",) for c in COMPONENTS')]),
    # R4V7C-P102
    ("C102 one decimal (as in v7)", [('    x = part * 100 / whole\n    if x in (0, 100):', '    return "%d.%d %%" % divmod(round(part * 1000 / whole), 10)\n    x = part * 100 / whole\n    if x in (0, 100):')]),
    ("C102 rounded twice", [('d = ctx.divide(Decimal(x.numerator), Decimal(x.denominator))', 'd = ctx.plus(Context(prec=digits + 1, rounding=ROUND_HALF_EVEN).divide(Decimal(x.numerator), Decimal(x.denominator)))')]),
    ("C102 through a double", [('d = ctx.divide(Decimal(x.numerator), Decimal(x.denominator))', 'd = ctx.plus(Decimal(float(x)))')]),
    ("C102 ties away from zero", [('ctx = Context(prec=digits, rounding=ROUND_HALF_EVEN)\n', 'ctx = Context(prec=digits, rounding="ROUND_HALF_UP")\n')]),
    ("C102 nearly all is written as 100 %", [('        if d != 100:\n', '        if True:\n')]),
    ("C102 two digits", [('for digits in itertools.count(3):', 'for digits in itertools.count(2):')]),
    ("C102 trailing zeros dropped", [('format(ctx.quantize(d, Decimal((0, (1,), d.adjusted() - digits + 1))), "f")', 'format(d.normalize(), "f")')]),
    ("C102 the area share uses the number of faces", [('_percent(_sum(r.area for r in bare), _sum(r.area for r in sel))]', '_percent(Fraction(len(bare)), Fraction(len(sel)))]')]),
    # R4V7C-P103
    ("C103 the counts leave with the verdict list (as in v7)", [('"verdict", "reasons", "n_bed_GO") + FILE_COLUMNS', '"verdict", "reasons", "reason_counts", "n_bed_GO") + FILE_COLUMNS')]),
    ("C103 the counts stand in the reasons", [('reasons=";".join(why), reason_counts', 'reasons=";".join(counts), reason_counts')]),
    ("C103 the number of bonds of the list leaves", [('"verdict", "reasons", "n_bed_GO") + FILE_COLUMNS', '"verdict", "reasons", "n_bed_GO", "n_bond_S3_list") + FILE_COLUMNS')]),
    ("C103 the counts are lost inside as well", [('reason_counts=";".join(counts), n_bed_GO', 'reason_counts="", n_bed_GO')]),
    # R4V7C-P201
    ("C201 empty = no bond on a face", [('        c.n_bonds = (c.n_bonds[0], str(sum(1 for b in order if c.faces.get((b.i, b.j)))))\n', '        c.n_bonds = (c.n_bonds[0], str(sum(1 for b in order if c.faces.get((b.i, b.j)))))\n        if c.n_bonds[1] == "0":\n            c.add("no_S3_bond")\n')]),
    ("C201 bonds on a face = all bonds", [('str(sum(1 for b in order if c.faces.get((b.i, b.j)))))', 'str(len(order)))')]),
    ("C201 a pair without area counts as a face", [('str(sum(1 for b in order if c.faces.get((b.i, b.j)))))', 'str(sum(1 for b in order if (b.i, b.j) in c.faces)))')]),
    # R4V7C-P202
    ("C202 the start is not looked at (as in v7)", [('            or start is not None and rows[0][0] - start > RECORD_EVERY\n', '')]),
    ("C202 one missing record is let through", [('rows[0][0] - start > RECORD_EVERY', 'rows[0][0] - start > 2 * RECORD_EVERY')]),
    ("C202 the record 100 steps after the start is refused", [('rows[0][0] - start > RECORD_EVERY', 'rows[0][0] - start >= RECORD_EVERY')]),
    ("C202 only the 2.5 hold has a start", [('        start = c.end[s]                                       #', '        start = None                                           #')]),
    ("C202 the 3.0 stage is counted from the end of S3", [('        start = c.end[s]                                       #', '        start = c.ri.S3_step                                   #')]),
    # R4V7C-P203
    ("C203 closed cells are enough (as in v7)", [('    try:\n        count, digest = c.ri.face_list\n', '    return\n    try:\n        count, digest = c.ri.face_list\n')]),
    ("C203 a list without a record of the original is let through", [('        c.add("face_list_open", "original_missing")\n        return\n', '        return\n')]),
    ("C203 the module fills the record in from the list it was given", [('        count, digest = c.ri.face_list\n', '        count, digest = c.ri.face_list\n        count, digest = len(c.ri.faces), face_list_sha256(c.ri.faces)\n')]),
    ("C203 only the number of faces is compared", [(' and digest != face_list_sha256(c.ri.faces):', ' and False:')]),
    ("C203 only the fingerprint is compared", [('    if count != len(c.ri.faces):\n', '    if False:\n')]),
    ("C203 the fingerprint is of the numbers of the faces only", [('+ [_text(x) for x in (f.A_GB_um2, f.d_um, *f.n, *f.c)]', '+ []')]),
    ("C203 the fingerprint depends on the order of the list", [('    rows = sorted((f.face_id, ",".join(', '    rows = list((f.face_id, ",".join(')]),
    ("C203 the reader does not compare the number of faces", [('    if n_face is not None and len(out) != n_face:\n', '    if False:\n')]),
    # R4V7C-P204
    ("C204 a sum of doubles over a double (as in v7)", [('canon(whole), canon(cut)', 'canon(whole), canon(math.fsum(min(math.pi * float(d), float(a)) for d, a in zip(disks, areas)) / float(A))')]),
    ("C204 the two columns differ where nothing was cut", [('        if any(r.phi > 1 for r in use):\n            cut = min(', '        if True:\n            cut = min(')]),
    ("C204 the uncut share is cut too", [('= canon(whole), canon(cut)', '= canon(min(1.0, whole)), canon(cut)')]),
    ("C204 phi itself is cut", [('                      math.pi * float(key), float(cap),', '                      min(1.0, math.pi * float(key)), float(cap),')]),
    # R4V7A-P201
    ("A201 the same bond id twice builds a table (as in v7)", [('            c.defect("bond_pair")\n            sound = False\n', '            c.defect("bond_pair")\n')]),
    ("A201 a bond id of -1 or 0 is an id", [('not isinstance(x, bool) and x > 0', 'not isinstance(x, bool)')]),
    ("A201 True is an id", [('    return isinstance(x, Integral) and not isinstance(x, bool) and x > 0\n', '    return isinstance(x, Integral) and x > 0\n')]),
    ("A201 the id of a face is not looked at", [('            if not (_is_id(f.face_id) and _is_id(f.i) and _is_id(f.j)):\n', '            if not (_is_id(f.i) and _is_id(f.j)):\n')]),
    ("A201 the id of a particle is not looked at", [('        if not _is_id(p.pid) or p.pid in c.cells', '        if p.pid in c.cells')]),
    ("A201 a name that is no text stops everything", [('(found[k] if all(isinstance(x, str) for x in k) and k in found else extra)', '(found[k] if k in found else extra)')]),
    # R4V7A-P202
    ("A202 the setup of the comparison arm is not looked at (as in v7)", [('    if comp:\n        for m, (name, mine)', '    if False:\n        for m, (name, mine)')]),
    ("A202 only its form is looked at", [('            if mine is None or name not in ("dt", *tech) and any(x[m] != mine for x in setups):\n', '            if mine is None:\n')]),
    ("A202 the comparison arm needs the dt of the main arm", [('name not in ("dt", *tech) and any(', 'name not in (*tech,) and any(')]),
    ("A202 its setup holds the main arm too", [('        held = {**tech, **own} if c is comp else tech\n', '        held = {**tech, **own}\n')]),
    ("A202 True processes", [('mpi if _is_id(mpi) else None', 'mpi if isinstance(mpi, int) and mpi > 0 else None')]),
    ("A202 whole numbers of numpy are refused", [('mpi if _is_id(mpi) else None', 'mpi if type(mpi) is int and mpi > 0 else None')]),
    # R4V7A-P203
    ("A203 a negative number of broken bonds is read", [('r"[0-9]{1,18}\\Z"', 'r"-?[0-9]{1,18}\\Z"'), (' or int(text) < least:', ':')]),
    ("A203 signs, blanks and other digits are read", [('    if not re.match(r"[0-9]{1,18}\\Z", text) or int(text) < least:\n', '    if int(text) < least:\n')]),
    ("A203 a normal of any length is read", [('        if abs(sum(exact(c[k]) ** 2 for k in ("n_x", "n_y", "n_z")) - 1) > UNIT_TOL:\n', '        if False:\n')]),
    ("A203 lines of two cells are read", [('        if same != one:\n', '        if False:\n')]),
    ("A203 one bond on two faces is read", [('    if len(set(bond_ids)) != len(bond_ids):\n', '    if False:\n')]),
    ("A203 a header without lines is read", [('    if not out or open_cells(cells_,', '    if open_cells(cells_,')]),
    ("A203 i > j is read", [('        if not i < j:\n            raise WeakBoundaryError("face_row_range"', '        if i == j:\n            raise WeakBoundaryError("face_row_range"')]),
    # R4V7A-P204
    ("A204 no word about the repulsion", [('no_repulsion="" if rho == RHO_CLASSES[0] else rho', 'no_repulsion=""')]),
    ("A204 only pure_bond_network gets the word", [('no_repulsion="" if rho == RHO_CLASSES[0] else rho', 'no_repulsion=rho if rho == RHO_CLASSES[2] else ""')]),
    ("A204 the word also where nothing was left out", [('no_repulsion="" if rho == RHO_CLASSES[0] else rho', 'no_repulsion=rho')]),
    ("A204 no word about wide faces", [('phi_gt1=sum(r.phi > 1 for r in recs)', 'phi_gt1=0')]),
    ("A204 wide faces are counted among the inner faces only", [('phi_gt1=sum(r.phi > 1 for r in recs)', 'phi_gt1=sum(r.phi > 1 for r in recs if r.face.population == "inner")')]),
    # R4V7A-P301
    ("A301 minus zero stays", [('    return x + 0.0 if type(x) is float', '    return x if type(x) is float')]),
    ("A301 a tiny double passes where its text does not", [('and (x == 0 or 1e-300 <= abs(x) < 1e301)', 'and math.isfinite(x)')]),
    ("A301 N/A is followed by %", [('결합 없는 면 = 수 {ub_count} · 넓이 {ub_area} · "', '결합 없는 면 = 수 {ub_count} % · 넓이 {ub_area} % · "')]),
    ("A301 the label does not say that it speaks of the run", [('생존 결합 한정 (런 전체 S3 뒤 파단', '생존 결합 한정 (S3 뒤 파단')]),
    # the same bytes on every version
    ("a sum of doubles with the built-in sum", [('math.pi * float(_sum(disks) / A)', 'math.pi * (sum(float(d) for d in disks) / float(A))')]),
]


def hits(code, name="TestV71"):
    """The module text put in the place of the module → (return code, the first test that fails).  name = a test class, None = the whole file."""
    with tempfile.TemporaryDirectory() as td:
        os.makedirs(f"{td}/scripts"); os.makedirs(f"{td}/docs")
        Path(f"{td}/scripts/req04_weak_boundary.py").write_text(code, encoding="utf-8")
        for f in ("test_req04_weak_boundary.py", "req03_trackb_bpm_mapping.py", "req03_trackb_pellet_runner.py"):
            shutil.copy(ROOT / "scripts" / f, f"{td}/scripts/{f}")
        os.symlink(ROOT / "docs/reviews", f"{td}/docs/reviews")
        r = subprocess.run([sys.executable, "-B", f"{td}/scripts/test_req04_weak_boundary.py", "-f"] + ([name] if name else []), capture_output=True, text=True)
    return r.returncode, [x.split()[1] for x in r.stderr.split("\n") if x.startswith(("FAIL:", "ERROR:"))]                       # -f: stops at the first one


if __name__ == "__main__":
    first = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    last = int(sys.argv[2]) if len(sys.argv) > 2 else len(M) - 1
    caught = 0
    for k in range(first, min(last, len(M) - 1) + 1):
        name, edits = M[k]
        code = SRC
        for a, b in edits:
            assert code.count(a) == 1, (name, code.count(a), a)
            code = code.replace(a, b)
        rc, bad = hits(code)
        caught += bool(bad) and bool(edits)
        print(f"{k:2d}", "passes all" if rc == 0 else "caught    ", "|", name, "|", " ".join(bad), flush=True)
    print(f"caught {caught} of {sum(1 for _n, e in M[first:last + 1] if e)} ({first}-{min(last, len(M) - 1)} of {len(M) - 1})")
