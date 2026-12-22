"""Wrong versions of the new rule: does a test see each of them?"""
import subprocess, sys, shutil, pathlib, tempfile
root = pathlib.Path(sys.argv[1])
src = (root / "scripts/req04_weak_boundary.py").read_text(encoding="utf-8")
M = {
 "rule gone": ('    if names > 1:   ', '    if names > 99:   '),
 "a bed with itself": ('    if names > 1:   ', '    if names > 0:   '),
 "beds that disagree count too": ('for own in marks.values() if len(own) == 1 for mark in own if mark and mark[0])', 'for own in marks.values() for mark in own if mark and mark[0])'),
 "empty lists are a bed": ('for mark in own if mark and mark[0])', 'for mark in own if mark)'),
 "lists nobody can read are a bed": ('for mark in own if mark and mark[0])', 'for mark in own)'),
 "only inside one pressure": ('names = Counter(mark for own in marks.values()', 'names = Counter(mark for own in list(marks.values())[:3]'),
 "a disagreeing bed asks for its first list": ('same = names[next(iter(marks[bed]))] if len(marks[bed]) == 1 else 0', 'same = max((names[m] for m in marks[bed]), default=0)'),
 "neutral": ('    if names > 1:   ', '    if names >= 2:  '),
}
for name, (a, b) in M.items():
    assert src.count(a) == 1, (name, src.count(a))
    with tempfile.TemporaryDirectory(dir=sys.argv[2]) as d:
        d = pathlib.Path(d)
        (d / "scripts").mkdir(); (d / "docs/reviews").mkdir(parents=True)
        for f in ("test_req04_weak_boundary.py", "req03_trackb_bpm_mapping.py", "req03_trackb_pellet_runner.py"):
            shutil.copy(root / "scripts" / f, d / "scripts" / f)
        for f in ("w_ad_req04_pellet_prereg_draft_v7_20261222.md", "w_ad_req04_pellet_v7_changes_20261222.md", "w_ad_req04_pellet_prereg_draft_v6_20261221.md"):
            shutil.copy(root / "docs/reviews" / f, d / "docs/reviews" / f)
        (d / "scripts/req04_weak_boundary.py").write_text(src.replace(a, b), encoding="utf-8")
        r = subprocess.run([sys.executable, "-B", "-m", "unittest", "-k", "S267", "-k", "PA71_09", "scripts.test_req04_weak_boundary"], cwd=d, capture_output=True, text=True)
        bad = [x.split()[1] for x in r.stderr.splitlines() if x.startswith(("FAIL:", "ERROR:"))]
        print(f"{name:45s}", "CAUGHT by " + ", ".join(sorted(set(bad))) if bad else "alive")
