"""The scripts of the two verdicts as they are, not one byte changed, on the tool of the tree this file is in.

    python3 -B originals.py overlap | undo | agy
overlap, undo   with the last word --line-end added to every line that has --mark: the only thing they lack to be let in.  Their story hooks the mkdir
                of the attempt folder, a step that v2.9.3 does not have any more, so it never begins: codex_overlap.py and codex_undo.py tell it again.
agy             with the third argument of _undo_start translated (None and True were 'made or not'; it is the worker's own folder now), nothing else.
                Python 3.12 or newer."""
import os, runpy, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
os.chdir(ROOT)
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
which = sys.argv[1]
if which == "agy":
    import coating_mpm_stage3b0_r3 as d
    real = d._undo_start
    d._undo_start = lambda at, reserve, made: real(at, reserve, made if isinstance(made, Path) else at.with_name(f".{at.name}.own.none"))
    script = ROOT / "docs/reviews/agy_coat3b0r3_tool_v291_evidence_20261222/verify_coat3b0r3_v291.py"
else:
    from scripts import test_coating_mpm_stage3b0_r3 as t
    d = t._drv()
    real_main = d.main
    d.main = lambda argv: real_main([*argv, "--line-end"] if "--mark" in argv and argv[-1] != "--line-end" else argv)
    script = ROOT / f"docs/reviews/codex_coat3b0r3_tool_v291_evidence_20261222/{which}.py"
sys.argv = [str(script)]
runpy.run_path(str(script), run_name="__main__")
