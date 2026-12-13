"""Execute the seven unaltered F1 probes, in a fresh folder. Usage: python -B -W default replay_f1.py TREE."""
import json,sys,subprocess,hashlib,os
from pathlib import Path
tree=Path(sys.argv[1]).resolve()
digest=lambda b:hashlib.sha256(b).hexdigest()
report={}
for name in ('bands','bounds','bound_export','pinch_lower','sparse','dwell','window'):
    prev=3 if name in ('sparse','dwell','window') else 4
    src=tree/'docs/reviews'/f'codex_coat3b0_r2impl{prev}_evidence_20261213'/f'{name}.py'
    out=Path(name+'.json')
    r=subprocess.run([sys.executable,'-B','-W','default',str(src),str(tree)],capture_output=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1'))
    if name=='sparse' and not r.returncode: out.write_bytes(r.stdout)
    print(name,r.returncode,len(r.stderr),flush=True)
    if r.stderr:print(r.stderr.decode(errors='replace')[-1500:],flush=True)
    report[name]=dict(script_sha=digest(src.read_bytes()),rc=r.returncode,stderr_bytes=len(r.stderr),json_sha=digest(out.read_bytes()) if out.exists() else None)
assert all(v['rc']==0 and v['stderr_bytes']==0 and v['json_sha'] for v in report.values())
Path('replay_f1.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
