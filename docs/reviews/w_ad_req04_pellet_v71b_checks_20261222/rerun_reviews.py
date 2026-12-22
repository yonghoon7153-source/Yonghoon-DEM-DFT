"""The evidence scripts of the two reviews of v7, run against v7.1 after PA71: first as they are, then with the few lines that keep them going.

Same as ../w_ad_req04_pellet_v71_checks_20261222/rerun_reviews.py with one more kind of change, 'unread': the Antigravity script holds a 2.5 cell by leaving the row
of a living bond out of the dump.  That holds the whole bed now (PA71-07); with the row there and its normal force unread the old rule applies and the script goes on.

    python3 rerun_reviews.py           # prints, per script: where it stops as it is, and every line that differs from the output the reviewer recorded

The scripts themselves are not changed.  The second run is a copy in memory; each substitution is listed below and printed.  Four kinds are needed:
  mark    v7.1 wants the number and fingerprint of the face list that the area tool wrote down.  A script that puts in faces of its own has none, so the
          run is held.  'mark' says: the list the script puts in is the one the area tool made.
  inside  the counts per reason are not in verdicts.csv any more; the script reads them from the list that stays inside.  Its section C (what an outsider can
          infer) then prints the same lines as on v7, because it is given the inside list: that the leak is closed is shown by the run without this change.
  refuse  a call that v7 answered is refused now; the script prints the refusal instead of stopping there.
"""
import difflib, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CODEX, AGY = [ROOT / "docs/reviews" / f"{who}_req04p_v7_evidence_20261222" for who in ("codex", "agy")]
MARK = ("mark", "", '''
import req04_weak_boundary as _w
_plain = _w.RunInput._replace
def _marked(self, **k):
    if "faces" in k and "face_list" not in k:
        k["faces"] = tuple(k["faces"]); k["face_list"] = (len(k["faces"]), _w.face_list_sha256(k["faces"]))
    return _plain(self, **k)
_w.RunInput._replace = _marked
''')
REFUSE = '''
class _No(list):
    pass
def _try(f, *a, **k):
    try:
        return f(*a, **k)
    except _w.WeakBoundaryError as e:
        r = _No(); r.value = "REFUSED:" + e.reason; print("    [refused: " + str(e).split(":")[0] + "]"); return r
'''
JOBS = (
    ("probe.py", CODEX / "probe.py", CODEX / "probe-3.13.17.txt", "from collections import Counter\n", [MARK]),          # has to stop in section C: the counts it needs are not outside any more
    ("probe.py", CODEX / "probe.py", CODEX / "probe-3.13.17.txt", "from collections import Counter\n", [MARK, (
        "inside", 'return next(r for r in rows(pack.files["verdicts.csv"])\n', 'return next(r for r in rows(pack.inside_verdicts)\n')]),
    ("readback.py", CODEX / "readback.py", CODEX / "readback-3.13.17.txt", "from collections import Counter\n", [("17 columns are 16 now", "len(vs[0])==17", "len(vs[0])==16")]),
    ("readback.py", CODEX / "readback.py", CODEX / "readback-3.13.17.txt", "from collections import Counter\n", [MARK, ("17 columns are 16 now", "len(vs[0])==17", "len(vs[0])==16")]),
    ("verify_req04p_v7.py", AGY / "verify_req04p_v7.py", AGY / "verify_req04p_v7_output.txt", "import test_req04_weak_boundary as t\n", [("mark, refuse", "", MARK[2] + REFUSE),
        ("unread", 'forces={k: v for k, v in r_b.holds["hold_2p5"].forces.items() if k != 32}', 'forces={k: (v if k != 32 else (None,) + v[1:]) for k, v in r_b.holds["hold_2p5"].forces.items()}'),
        ("unread", 'forces={k: v for k, v in r_c.holds["hold_2p5"].forces.items() if k != 32}', 'forces={k: (v if k != 32 else (None,) + v[1:]) for k, v in r_c.holds["hold_2p5"].forces.items()}'),
        ("refuse", "recs_neg = wb.read_face_copy(tamper_neg, sha256_bytes(tamper_neg))", "recs_neg = _try(wb.read_face_copy, tamper_neg, sha256_bytes(tamper_neg))"),
        ("refuse", "recs_n = wb.read_face_copy(tamper_n, sha256_bytes(tamper_n))", "recs_n = _try(wb.read_face_copy, tamper_n, sha256_bytes(tamper_n))"),
        ("refuse", "q_sub = wb.area_quantiles([1e-305, 1.0], [1, 99], (90,))[90].value", "q_sub = _try(lambda: wb.area_quantiles([1e-305, 1.0], [1, 99], (90,))[90]).value")]),
)


def go(source, where):
    """Run this text as if it were the script at `where` → (output, last line of the error)."""
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "script.py"
        f.write_text(source.replace("Path(__file__)", f"Path({str(where)!r})"), encoding="utf-8")
        r = subprocess.run([sys.executable, "-B", "-c", "import sys, runpy; sys.stdout.reconfigure(encoding='utf-8'); sys.path[:0] = sys.argv[1:4]; runpy.run_path(sys.argv[4], run_name='__main__')",
                            str(where.parent), str(ROOT / "scripts"), td, str(f)], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    err = r.stderr.decode("utf-8").strip().split("\n")
    return r.stdout.decode("utf-8").split("\n"), "" if r.returncode == 0 else err[-1]


def differ(old, new):
    for x in difflib.unified_diff([x for x in old if not x.startswith("Python ")], [x for x in new if not x.startswith("Python ")], n=0, lineterm=""):
        if not x.startswith(("---", "+++", "@@")):
            print("   ", x)


done = set()
for name, path, recorded, anchor, changes in JOBS:
    text, was = path.read_text(encoding="utf-8"), recorded.read_text(encoding="utf-8").split("\n")
    if name not in done:
        out, err = go(text, path)
        done.add(name)
        print(f"== {name} as it is: {len(out) - 1} lines, {'stops with ' + err if err else 'runs to the end'} ({len(was) - 1} lines recorded)")
    for note, a, b in changes:
        if a:
            assert text.count(a) == 1, (name, a)
            text = text.replace(a, b)
        else:
            assert text.count(anchor) == 1, (name, anchor)
            text = text.replace(anchor, anchor + b)
    out, err = go(text, path)
    print(f"== {name} with [{' | '.join(n for n, _a, _b in changes)}]: {len(out) - 1} lines, {'stops with ' + err if err else 'runs to the end'}; lines that differ from the recorded output (- v7, + v7.1):")
    differ(was[:len(out) - 1] + [""] if err else was, out)     # a run that stops is compared as far as it came
