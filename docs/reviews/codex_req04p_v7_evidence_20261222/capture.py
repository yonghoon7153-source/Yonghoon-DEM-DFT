"""Run each independent check twice and write the original standard output."""
import sys
import subprocess as sp
import platform
import hashlib
from pathlib import Path

E = Path(__file__).resolve().parent
for name in ('probe', 'readback'):
    script = E / (name + '.py')
    code = ("import sys,runpy;sys.stdout.reconfigure(encoding='utf-8',newline='\\n');"
            "sys.path.insert(0,sys.argv[1]);runpy.run_path(sys.argv[2],run_name='__main__')")
    def run():
        return sp.check_output([sys.executable, '-B', '-c', code, str(E), str(script)])
    raw = run()
    assert raw == run()
    (E / (name + '-' + platform.python_version() + '.txt')).write_bytes(raw)
    print(name, platform.python_version(), hashlib.sha256(raw).hexdigest(),
          hashlib.sha256(raw.split(b'\n', 1)[1]).hexdigest())
