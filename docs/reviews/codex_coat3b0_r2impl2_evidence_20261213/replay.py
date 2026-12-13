"""Replay precisely the delivered scripts. Source directories stay untouched."""
import sys,hashlib,subprocess,json,os
from pathlib import Path
tree=Path(sys.argv[1]).resolve()
src=tree/'docs/reviews/codex_coat3b0_r2impl_evidence_20261213'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for name in ['r3','cross']:
    result=subprocess.run([sys.executable,'-B','-X','utf8',str(src/(name+'.py')),str(tree)],capture_output=True,check=True,env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
    assert not result.stderr
    data=json.loads(result.stdout)
    Path(name+'.json').write_bytes(result.stdout.replace(b'\r\n',b'\n'))
    print(name,sha(src/(name+'.py')),data.get('matched'),data.get('unexpected'),data.get('results'))
