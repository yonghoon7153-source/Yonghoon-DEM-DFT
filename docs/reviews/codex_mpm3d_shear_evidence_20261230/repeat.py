"""Repeat the three decisive small probes. Standard output and error compared as bytes.
DEVELOPMENT_DATA_ONLY / physics_result=false. Same CPU software stack as facts.txt.
"""
import hashlib
import subprocess
import sys
from pathlib import Path
here=Path(__file__).parent
for name in ('faces','fork','edge'):
    data=(here/(name+'.txt')).read_bytes()
    r=subprocess.run([sys.executable,'-B','-u',str(here/(name+'.py'))],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    print(name,'exit',r.returncode,'bytes',len(r.stdout),'sha256',hashlib.sha256(r.stdout).hexdigest(),
          'equal_to_original',r.stdout==data,flush=True)
    assert r.returncode==0 and r.stdout==data
