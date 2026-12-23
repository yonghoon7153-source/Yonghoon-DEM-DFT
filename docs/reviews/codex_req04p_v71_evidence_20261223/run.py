"""From the pinned root: python -B <this script> tests|oracle|mutants|independent.
The test process writes UTF-8 LF to stdout. Its bytes are copied directly.
"""
import hashlib
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

E = Path(__file__).resolve().parent
D = Path("docs/reviews")
R = D / "w_ad_req04_pellet_v71_recheck_20261223"
M = D / "w_ad_req04_pellet_v71b_checks_20261222"
T = Path("scripts/test_req04_weak_boundary.py")
version = platform.python_version()
mode = sys.argv[1]
pre = """import sys,runpy,os
sys.stdout.reconfigure(encoding='utf-8',newline='\\n')
sys.stderr.reconfigure(encoding='utf-8',newline='\\n')
sys.argv.pop(0)
sys.path.insert(0,os.path.dirname(sys.argv[0]))
"""
if mode == 'mutants':
    # On drives without directory symlinks use just the three registration
    # files read by the tests. Never follow links to unrelated documents.
    pre += """import shutil
from pathlib import Path
def docs_only(source,target,*args,**kw):
    assert Path(source).name=='reviews'
    Path(target).mkdir()
    for name in ('w_ad_req04_pellet_prereg_draft_v6_20261221.md',
                 'w_ad_req04_pellet_prereg_draft_v7_20261222.md',
                 'w_ad_req04_pellet_v7_changes_20261222.md'):
        shutil.copyfile(Path(source)/name,Path(target)/name)
os.symlink=docs_only
"""
pre += "runpy.run_path(sys.argv[0],run_name='__main__')"
jobs = {
    "tests":[("tests",T,"-v"),("examples",T,"--examples")],
    "oracle":[("names",R/"one_bed_two_names.py","."),("second",R/"second_reading.py",".","1","1500")],
    "mutants":[("mutants",M/"mutants_v71b.py","new","1","10")],
    "independent":[("check",E/"check.py")],
}
with tempfile.TemporaryDirectory(dir=Path.cwd().parent) as tmp:
    for name,script,*args in jobs[mode]:
        def run():
            return subprocess.run([sys.executable, "-B", "-c", pre, str(script), *args],
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  env=dict(os.environ,PYTHONUTF8='1',TEMP=tmp,TMP=tmp,TMPDIR=tmp))
        result = run()
        raw = result.stdout
        if result.returncode:
            print(raw.decode('utf-8')[-2000:])
            sys.exit(result.returncode)
        if mode == "independent":
            assert raw == run().stdout
        (E / (name+"-"+version+".txt")).write_bytes(raw)
        print(name, version, hashlib.sha256(raw).hexdigest(), raw.decode('utf-8').splitlines()[-3:],flush=True)
