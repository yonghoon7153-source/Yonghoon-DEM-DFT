"""Run only the listed local synthetic checks. Keep stdout and stderr together in UTF-8 LF."""
import os
from pathlib import Path
import subprocess
import sys

here = Path(__file__).resolve().parent
root = here.parents[2]
cases = {
    "official": ["scripts/test_req04_weak_boundary.py"],
    "previous": ["docs/reviews/codex_req04p_v71_evidence_20261223/check.py"],
    "reading": ["docs/reviews/w_ad_req04_pellet_v72_recheck_20261223/second_reading.py", ".", "61", "1300", "9"],
    "probe": [str(here / "probe.py")],
}
start = """
import runpy, sys
from pathlib import Path
for io in [sys.stdout, sys.stderr]:
    io.reconfigure(encoding='utf-8', newline='\\n')
sys.argv.pop(0)
sys.path.insert(0, str(Path(sys.argv[0]).resolve().parent))
runpy.run_path(sys.argv[0], run_name='__main__')
"""
env = dict(os.environ, OPENBLAS_NUM_THREADS="1", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
procs = []
for name in sys.argv[1:]:
    dst = here / (name + ".txt")
    with dst.open("wb") as out:
        p = subprocess.Popen([sys.executable,"-B","-W","default","-c",start,*cases[name]],
                             cwd=root, env=env, stdout=out, stderr=subprocess.STDOUT)
        procs.append((name,p))
codes = [(name,p.wait()) for name,p in procs]
print(codes)
sys.exit(int(any(x for _,x in codes)))
