"""Verify and replay HC in a fresh output directory without a repository or network."""
from common import *
import math,sys,tempfile,os,subprocess
if not __debug__:raise SystemExit("Use Python without -O. The audit requires assertions.")
root=Path(__file__).resolve().parents[1]
os.chdir(root)
def verify():
    f=root/'SHA256SUMS'
    if not f.exists():
        raise SystemExit('Please use the complete unmodified evidence package.')
    ls=f.read_text('utf8').splitlines(); files={}
    for l in ls:
        s,name=l.split('  ',1)
        assert name not in files
        p=(root/name).resolve();assert root in p.parents and p.is_file()
        assert s==sha(p),name
        files[name]=s
    print('SHA256SUMS verified for',len(files),'files')
def match(x,y,k=''):
    if isinstance(x,(float,int)) and not isinstance(x,bool):
        assert isinstance(y,(float,int)) and not isinstance(y,bool) and math.isclose(x,y,abs_tol=1e-7,rel_tol=1e-12),k
    elif isinstance(x,dict):
        assert type(y)==dict and x.keys()==y.keys(),k
        for a in x:match(x[a],y[a],k+'/'+a)
    elif isinstance(x,list):
        assert type(y)==list and len(x)==len(y),k
        for a,(b,c) in enumerate(zip(x,y)):match(b,c,k+'/'+str(a))
    else:assert type(x)==type(y) and x==y,k
verify()
with tempfile.TemporaryDirectory(prefix='hc_check_',dir=root) as td:
    dp=Path(td)
    for cmd in [['recompute',td],['geometry',td],['r2','--out',td],['probe','--out',td],['sensitivity',td]]:
        env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',TEMP=td,TMP=td,TMPDIR=td)
        res=subprocess.run([sys.executable,'-B','tools/'+cmd[0]+'.py',*cmd[1:]],env=env,capture_output=True)
        if res.returncode:
            print(res.stderr.decode('utf8',errors='replace'));raise SystemExit(res.returncode)
        print(cmd[0],'PASS')
    expected={'key_terms','rank_check','e1_states','geometry','r2_audit','offline_probes','sensitivity'}
    files=sorted(dp.glob('*.json'))
    assert {p.stem for p in files}==expected
    for f in files:match(jsonf(f),jsonf(Path('out')/f.name),f.name)
    assert jsonf(dp/'offline_probes.json')==jsonf('out/live_probes.json')
    print('Seven result sets verified. Offline gate decisions match the stored pinned-code calls.')
verify()
print('HC offline replay PASS. No Stage 2 measurements.')
