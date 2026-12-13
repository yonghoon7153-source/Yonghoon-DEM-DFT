"""Alternate NumPy replay of support.py. The first positive residue may depend on platform."""
import subprocess,sys,json
import numpy as np
from pathlib import Path
f=subprocess.check_output([sys.executable,'-B','support.py',sys.argv[1]])
examples=json.loads(f)
assert all(t['n_positive']==1 and t['exact_width']==0. and t['raw_width']>0. for t in examples)
Path('support_alt.json').write_bytes((json.dumps(dict(numpy=np.__version__,examples=examples),indent=2)+'\n').encode())
