"""Replay only synthetic HG tests in this offline bundle. Does not need the original repository."""
from pathlib import Path
import argparse, subprocess, sys, os, json, tempfile, math
from verify import check,base
def diff(x,y,loc=''):
    if type(x)!=type(y) and not (type(x) in [float,int] and type(y) in [float,int]):return loc+' type'
    if isinstance(x,dict):
        if set(x)!=set(y):return loc+' keys'
        for k in x:
            z=diff(x[k],y[k],loc+'/'+k)
            if z:return z
    elif isinstance(x,list):
        if len(x)!=len(y):return loc+' length'
        for i,(a,b) in enumerate(zip(x,y)):
            z=diff(a,b,loc+'/'+str(i))
            if z:return z
    elif isinstance(x,float) and math.isclose(x,y,rel_tol=1.e-10,abs_tol=1.e-10):return None
    elif x!=y:return loc+' value'
    return None
def main():
    if sys.version_info<(3,11) or not __debug__:raise SystemExit('Use Python 3.11+ without -O')
    ap=argparse.ArgumentParser()
    ap.add_argument('tests',nargs='*',help='default = logic edge push basis recovery sealed selection single. Supply a subset or all; runner_mock and stock_e2e require POSIX.')
    ap.add_argument('--work',help='parent of disposable temporary directories (default current directory)')
    args=ap.parse_args()
    names=['logic','edge','push','basis','recovery','sealed','selection','single']
    posix=['runner_mock','stock_e2e']
    known=names+['stock_unit']+posix
    choices=known if args.tests==['all'] else (args.tests or names)
    if set(choices)-set(known):raise SystemExit('Possible choices: '+', '.join(known+['all']))
    if os.name!='posix' and set(choices)&set(posix):raise SystemExit('Use POSIX with bash for runner_mock, stock_e2e and all')
    if set(choices)&set(posix) and any(' ' in v for v in [sys.executable,str(base),str(Path(args.work or '.').resolve())]):raise SystemExit('Use an unpacked directory and interpreter with no spaces for the upstream mock shell wrapper')
    check()
    snap=base/'pinned'
    dest=Path(args.work or '.').resolve()
    if not dest.is_dir():raise SystemExit('Provide an existing directory for --work')
    for name in choices:
        print('Replaying',name,flush=True)
        script=[str(base/'tests'/(name+'.py')),str(snap)]
        if name=='stock_unit':script=[str(snap/'tools/sib/red_read.py'),'--selftest']
        if name=='stock_e2e':script=[str(snap/'tools/sib/test_red_read.py')]
        env={k:v for k,v in os.environ.items() if not k.startswith(('FAKE_', 'SLURM_', 'SIB_', 'ZN_', 'PYTHONPATH', 'PYTHONHOME','PYTHONOPTIMIZE'))}
        env.update(PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',PYTHONHASHSEED='0', OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
        with tempfile.TemporaryDirectory(prefix='HG-replay-',dir=dest) as tmp:
            env.update(TMPDIR=tmp,TMP=tmp,TEMP=tmp)
            r=subprocess.run([sys.executable,'-B',*script],env=env,cwd=tmp,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        if r.returncode:
            print(r.stderr.decode('utf8','replace')[-1200:],file=sys.stderr)
            raise SystemExit(name+' failed')
        a=r.stdout.decode('utf8').splitlines()
        if name.startswith('stock_'):
            exp=(base/'out'/(name[6:]+'.txt')).read_text('utf8').splitlines()
            if not a or a[-1]!=exp[-1]:raise SystemExit(name+' test summary mismatch')
            print(name,'OK',a[-1],flush=True)
        else:
            expected=[json.loads(l) for l in (base/'out'/(name+'.jsonl')).read_text('utf8').splitlines()]
            got=[json.loads(l) for l in a]
            mismatch=diff(got,expected,name)
            if mismatch:raise SystemExit('Mismatch: '+mismatch)
            print(name,'OK',len(got),'records',flush=True)
    print('All requested synthetic outcomes reproduced. This includes known reader failures.')
if __name__=='__main__':main()
