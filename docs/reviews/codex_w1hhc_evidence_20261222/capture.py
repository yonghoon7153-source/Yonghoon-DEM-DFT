"""Collect public input hashes and native test output with LF, independently of console settings."""
import hashlib
import subprocess
import sys
from pathlib import Path

e=Path(__file__).resolve().parent
test='scripts/test_suyoung_3d_w1h_hold_check.py'
src=['docs/reviews/rebuttal_w1h_hold_check_request_20261222.md',
     'docs/reviews/suyoung_3d_w1h_hold_check_20261222/registration.md',
     'scripts/suyoung_3d_w1h_hold_check.py',test,
     'scripts/suyoung_3d_wave1h.py','scripts/suyoung_3d_am_benchmark.py']
body=''.join(hashlib.sha256(Path(p).read_bytes()).hexdigest()+'  '+p+'\n' for p in src)
version=sys.version.split()[0]
(e/'inputs.txt').write_bytes(body.encode())
cmd="import sys,runpy;sys.stderr.reconfigure(newline='\\n');runpy.run_path("+repr(test)+",run_name='__main__')"
t=subprocess.run([sys.executable,'-B','-c',cmd,'-v'],capture_output=True)
assert t.returncode==0 and not t.stdout and b'Ran 12 tests' in t.stderr
(e/('unittest-'+version+'.txt')).write_bytes(t.stderr)
print(version,'OK')
