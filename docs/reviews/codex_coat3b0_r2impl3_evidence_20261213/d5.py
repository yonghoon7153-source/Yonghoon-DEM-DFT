"""Run from scratch, passing the isolated target repository root as argv[1]."""
from pathlib import Path
import sys, json, runpy, hashlib, contextlib, io, math, os, subprocess
repo=Path(sys.argv[1]).resolve()
ev=repo/'docs'/'reviews'
suites={x:ev/('codex_coat3b0_r2impl'+('2' if x=='c4extra' else '')+'_evidence_20261213')/(x+'.py') for x in ['r2','r4','c4extra']}
os.environ.update(PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
report={}
for name,path in suites.items():
    args=[sys.executable,'-B','-W','default',str(path),str(repo)]
    if name=='r2':
        # Keep the evidence executable intact. Read profile results only after its assertions.
        code="""import sys,runpy,json,math
sys.argv=sys.argv[1:]
ns=runpy.run_path(sys.argv[0],run_name='__main__')
dw=ns['traces']['DWELL']
diag=ns['obs']['dwell_second_half_diag']
d={'all_steps':len(dw),'start_index':len(dw)//2,'tail_steps':len(dw)-len(dw)//2,'tail_sum_fsum':math.fsum(dw[len(dw)//2:]),'diag':diag,'first_excluded':dw[len(dw)//2-1],'all_sum':math.fsum(dw)}
assert d['tail_steps']==diag['steps'] and math.isclose(d['tail_sum_fsum'],diag['jbn_sum'],rel_tol=2e-15)
assert d['tail_sum_fsum']>0 and d['first_excluded']>0
print(json.dumps(d,allow_nan=False))
"""
        args[4:4]=['-c',code]
    p=subprocess.run(args,text=True,capture_output=True,encoding='utf8')
    assert p.returncode==0 and not p.stderr, p.stderr
    if name=='c4extra':
        Path('c4extra.json').write_bytes(p.stdout.encode())
    row=report[name]=dict(script_sha=hashlib.sha256(path.read_bytes()).hexdigest(),rc=p.returncode,warnings=0)
    d=json.loads(Path(name+'.json').read_bytes())
    if name=='r2':
        row['direct']=json.loads(p.stdout.splitlines()[-1])
        row['raw_fields']=d['diagnostic']['raw_fields']
        assert row['raw_fields']==74
    if name=='r4':
        row['negative_controls']=len(d['injected_errors'])
        assert row['negative_controls']==38
    if name=='c4extra':
        assert len(d['types'])==13 and all(v==['ValueError',0] for v in d['types'].values())
        row['compares']=sum(a.get('exact_comparisons',0) for a in d['gc'])
        assert row['compares']==18804
        assert [(r['rc'],r['fits']) for r in d['clock']]==[(0,True),(0,False),(2,False),(0,False),(2,False)]
    print(name,row,flush=True)
Path('d5.json').write_bytes((json.dumps(report,indent=2,allow_nan=False)+'\n').encode())
