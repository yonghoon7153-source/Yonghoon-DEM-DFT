"""A fresh independent unittest subprocess. Keep the literal summary and counts
only, because some diagnostics include local paths. No warning filter."""
from pathlib import Path
import sys, subprocess, re, os
root=Path(__file__).resolve().parents[3]
x=subprocess.run([sys.executable,'-B','-u','scripts/test_suyoung_3d_contact_area.py'],
                 cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
print("rc",x.returncode,"ResourceWarning(unclosed file)",x.stderr.count(b'ResourceWarning: unclosed file'))
print("other warnings",len(re.findall(b'(?<!Resource)Warning:',x.stderr)))
print("cut file case in diagnostics",b's1_c8.part1.state_end_hold.npz' in x.stderr)
summary=x.stderr[x.stderr.rindex(b"----------------------------------------------------------------------"):]
assert b"Ran 33 tests" in summary and b"OK" in summary and x.returncode==0
sys.stdout.flush()
sys.stdout.buffer.write(summary)
