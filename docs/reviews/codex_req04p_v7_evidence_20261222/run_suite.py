"""Run at the review pin from the repository root. Capture UTF-8 / LF directly."""
import hashlib
import os
import platform
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
TEST = 'scripts/test_req04_weak_boundary.py'
MUT = 'docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/after_fix/a18_after_fix.py'
version = platform.python_version()
if sys.platform == 'win32':
    import msvcrt
    msvcrt.setmode(sys.stdout.fileno(), os.O_BINARY)
    msvcrt.setmode(sys.stderr.fileno(), os.O_BINARY)
    sys.stdout.reconfigure(encoding='utf-8', newline='\n')
    sys.stderr.reconfigure(encoding='utf-8', newline='\n')
if len(sys.argv) > 1 and sys.argv[1] == 'mutants':
    assert sys.platform == 'linux'
    jobs = [('mutants', [MUT, '.'])]
else:
    jobs = [('official', [TEST, '-v']), ('examples', [TEST, '--examples'])]
for label, args in jobs:
    path = HERE / (label + '-' + version + '.txt')
    # use runpy to allow LF on Windows even when the streams are pipes
    code = ("import sys,runpy;sys.stdout.reconfigure(encoding='utf-8',newline='\\n');"
            "sys.stderr.reconfigure(encoding='utf-8',newline='\\n');"
            "sys.argv.pop(0);runpy.run_path(sys.argv[0],run_name='__main__')")
    p = subprocess.run([sys.executable, '-B', '-c',code] + args, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONUTF8='1'))
    print(version, label, p.returncode, len(p.stdout.splitlines()), hashlib.sha256(p.stdout).hexdigest())
    if p.returncode:
        print(p.stdout.decode('utf-8')[-1500:])
        sys.exit(p.returncode)
    path.write_bytes(p.stdout)
    print(p.stdout.decode('utf-8').splitlines()[-3:])
