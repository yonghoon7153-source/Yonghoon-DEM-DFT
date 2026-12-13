"""Local POSIX unit regressions only. stages.py prepares the red imports."""
import sys,os,json,subprocess,hashlib,collections,re
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]).resolve()
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
spec='scripts/test_coating_mpm_stage3b_r2.py'
prior=[f.relative_to(root).as_posix() for pat in ('test_coating_mpm*.py','test_coating_stage3a*.py') for f in sorted((root/'scripts').glob(pat)) if f.name!=Path(spec).name]
assert len(prior)==10
def run(here,label,paths,n):
    if not n:paths=['scripts.test_coating_mpm_stage3b_r2','-k','test_11']
    r=subprocess.run([sys.executable,'-B','-W','default','-m','unittest','-v',*paths],cwd=here,env=env,capture_output=True,text=True)
    log=r.stderr+'\n'+r.stdout
    Path(label+'.local.log').write_text(log)
    if not n:
        fails=re.findall(r'^(?:FAIL|ERROR): (test_11\w+)',log,re.M)
        return dict(rc=r.returncode,failed=fails,exceptions=[s[:125] for s in log.splitlines() if s.startswith(('AssertionError','TypeError','ValueError','AttributeError'))])
    tests=re.findall(r"^(test_\w+) \(scripts\.(test_coating_\w+)\.",log,re.M)
    chunks=re.split(r'^test_\w+ \(scripts\.test_coating_\w+\.',log,flags=re.M)[1:]
    assert r.returncode==0 and len(tests)==len(set(tests))==len(chunks)==n and re.search(r'^OK$',log,re.M),log[-2000:]
    assert all(re.search(r'(?:^| )ok$',chunk,re.M) for chunk in chunks)
    assert "Warning:" not in log and "skipped=" not in log
    ident=lambda name:hashlib.sha256(name.encode()).hexdigest()
    return dict(rc=0,ran=n,warnings=0,skipped=0,modules=dict(collections.Counter(ident(t[1]) for t in tests)),
                tests=[[ident(t[1]),ident(t[0]),'ok'] for t in tests])
out=dict(python=sys.version.split()[0],numpy=np.__version__)
out['red']=run(Path('red'),'red',[spec],0)
assert out['red']['rc']!=0 and len(out['red']['failed'])==1
print(out['red'],flush=True)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=2) as pool:
    futures={label:pool.submit(run,root,label,paths,n) for label,paths,n in [('new',[spec],11),('legacy',prior,94)]}
    for label,job in futures.items():
        out[label]=job.result()
        print(label,out[label]['rc'],out[label]['ran'],flush=True)
old=json.loads((root/'docs/reviews/codex_coat3b0_res_r2_evidence_20261213/regress.json').read_bytes())
assert sorted(out['legacy']['tests'])==sorted(old['tests'])
Path('regress.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())
