"""The 27 hand-made wrong implementations of a18_manual.py, put into the module as it is after the fix.

    python3 a18_after_fix.py [repository root]      # default: the repository this file lies in

Same names, same mistakes.  Where the old line no longer exists (GO was a typed word then, it is computed now) the same wrong
behaviour is put where the module decides it today; those lines carry a note.  Each wrong module has to fail the test file.
"""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[4]
SRC = (ROOT / "scripts/req04_weak_boundary.py").read_text(encoding="utf-8")
RUN_ROW = 'row = {c: run.keys[c] for c in RUN_KEYS}'
COPY_ROW = 'row = {c: run.keys[c] for c in COPY_COLUMNS[:6]}'
SWAP = '; row["seed"], row["P_fab_MPa"] = row["P_fab_MPa"], row["seed"]'
M = [
    ("identity (control)", "", []),
    ("P_op of the two holds swapped (2.5 <-> 3.0)", "", [('"hold_2p5": "2.5", "hold_3p0": "3.0"', '"hold_2p5": "3.0", "hold_3p0": "2.5"')]),
    ("face copy: seed and P_fab swapped", "", [(COPY_ROW, COPY_ROW + SWAP)]),
    ("table: seed and P_fab swapped", "", [(RUN_ROW, RUN_ROW + SWAP)]),
    ("table: W_Jm2 always 0.56", "", [(RUN_ROW, RUN_ROW + '; row["W_Jm2"] = "0.56"')]),
    ("n_face_phi_gt1 counts phi <= 1", "", [('if r.phi > 1.0)', 'if r.phi <= 1.0)')]),
    ("n_face_multi_bond counts <= 1 bond", "", [('n_face_multi_bond=str(sum(1 for r in use if len(r.bonds) > 1))', 'n_face_multi_bond=str(sum(1 for r in use if len(r.bonds) <= 1))')]),
    ("n_face_bonded always 0", "", [('n_face_bonded=str(sum(1 for r in sel if r.bonds))', 'n_face_bonded="0"')]),
    ("q_flags always empty", "", [('out["q_flags"], out["qa_flags"] = ";".join(qf), ";".join(qaf)', 'out["q_flags"], out["qa_flags"] = "", ";".join(qaf)')]),
    ("comparison arm is never handed over", "files are made in package()", [('        if cell.verdict == "GO":\n', '        if cell.verdict == "GO" and cell.key[0] == "main":\n')]),
    ("a clean run with nothing excluded is refused", "exclusions are counted in _end_state()", [('        c.qual[s].update(n_excluded_source=', '        if not count:\n            c.defect("exclusion_unreported", states=(s,))\n        c.qual[s].update(n_excluded_source=')]),
    ("bond list digest depends on bond order", "", [('    lines = sorted((b.bond_id, "%d', '    lines = list((b.bond_id, "%d')]),
    ("orientation edge 0.8652 instead of 0.866", "", [('Fraction(866, 1000)', 'Fraction(8652, 10000)')]),
    ("orientation edge 0.4995 instead of 0.5", "", [('z >= Fraction(1, 2)', 'z >= Fraction(4995, 10000)')]),
    ("same bond id on two faces accepted", "", [(' or len({b.bond_id for b in run.bonds}) != len(run.bonds)', '')]),
    ("tie at a bin edge goes down", "", [('from bisect import bisect_right', 'from bisect import bisect_right, bisect_left'), ('bisect_right(edges2, a * a)', 'bisect_left(edges2, a * a)')]),
    ("2 % limit strict (<)", "", [('if all(abs(x - a) <= eps * a', 'if all(abs(x - a) < eps * a')]),
    ("na_reason dropped from the table", "", [('na_reason=";".join(why)', 'na_reason=""')]),
    ("reader does not check the header", "", [('if lines[0] != ",".join(COPY_COLUMNS) or lines[-1] != "":', 'if False:')]),
    ("boundary faces counted as inner in ub (row says boundary_row)", "", [('elif population == "boundary":', 'elif population == "XX":')]),
    ("phi_area_total from req radius", "", [('disks = [r.key * r.area for r in use]', 'disks = [sum((exact(b.a_req_um) ** 2 for b in r.bonds), Fraction(0)) for r in use]')]),
    ("sigma quantiles named wrongly (phi values under sigma)", "", [('("sigma_face", "_MPa", [r.sigma for r in use])', '("sigma_face", "_MPa", [r.phi for r in use])')]),
    ("P_fab blank allowed", "", [('if not row.get(c) and c not in _MAY_BE_BLANK]', 'if not row.get(c) and c not in _MAY_BE_BLANK + ("P_fab_MPa",)]')]),
    ("GO accepted when settled = prior_hold_unsettled", "the 3.0 cell no longer follows an unsettled 2.5 hold", [('        if prior:  ', '        if False:  ')]),
    ("GO accepted when force sign test = fail", "", [('    if word != "pass":\n', '    if word == "na":\n')]),
    ("GO accepted for D2 and aux_zeta0", "runs outside the plan get their line in decide()", [('        why = {"internal_only" if ri.arm in INTERNAL_ARMS else "not_in_plan": {"": 1}}\n', '        why = {} if ri.arm in ("D2", "aux_zeta0") else {"internal_only" if ri.arm in INTERNAL_ARMS else "not_in_plan": {"": 1}}\n')]),
    ("unknown W-check word accepted", "words are results now: an unknown component word is taken for a pass", [('    if any(set(p) != set(COMPONENTS) or set(p.values()) - {"pass", "exceed", "na"} for p in pairs):\n', '    if False:\n')]),
    ("n_excluded_source blank/other accepted", "two bonds without a force pass, one does not", [('        if missing:\n', '        if len(missing) == 1:\n')]),
]
if __name__ == "__main__":
    caught = 0
    for name, note, edits in M:
        code = SRC
        for a, b in edits:
            assert code.count(a) == 1, (name, a, code.count(a))
            code = code.replace(a, b)
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(f"{td}/scripts"); os.makedirs(f"{td}/docs")
            Path(f"{td}/scripts/req04_weak_boundary.py").write_text(code, encoding="utf-8")
            for f in ("test_req04_weak_boundary.py", "req03_trackb_bpm_mapping.py", "req03_trackb_pellet_runner.py"):
                shutil.copy(ROOT / "scripts" / f, f"{td}/scripts/{f}")
            os.symlink(ROOT / "docs/reviews", f"{td}/docs/reviews")
            r = subprocess.run([sys.executable, "-B", f"{td}/scripts/test_req04_weak_boundary.py"], capture_output=True, text=True)
        hits = [x.split()[1] for x in r.stderr.split("\n") if x.startswith(("FAIL:", "ERROR:"))]
        caught += bool(hits) and bool(edits)
        print("passes all " if r.returncode == 0 else "caught     ", "|", name, f"[{note}]" if note else "", "|", len(hits), "tests:", " ".join(hits)[:120], flush=True)
    print(f"caught {caught} of {len(M) - 1}")
