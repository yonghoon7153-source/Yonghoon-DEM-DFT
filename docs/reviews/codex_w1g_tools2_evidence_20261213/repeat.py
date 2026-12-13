"""Re-run the local probes, requiring byte-identical outputs for each."""
from pathlib import Path
import sys,subprocess,os,json,hashlib
env={**os.environ,"OPENBLAS_NUM_THREADS":"1","PYTHONDONTWRITEBYTECODE":"1","OMP_NUM_THREADS":"1"}
for key in sys.argv[1:]:
    def once():
        return subprocess.check_output([sys.executable,"-B","-X","utf8",key+".py","iso"],env=env)
    a=once()
    assert json.loads(a)
    b=once()
    assert a==b,key
    Path(key+".json").write_bytes(a)
    print(key,"twice",hashlib.sha256(a).hexdigest(),flush=True)
