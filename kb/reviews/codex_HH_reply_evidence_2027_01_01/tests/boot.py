"""HH synthetic checks. No job execution. All input data and geometry here are invented.
Usage: python -B tests/probes.py --repo <local_git> --out checks.json
Optionally use --overlay <am10_shadow> instead, or --source <export_of_baseline>.
All files used for tests are in a new temporary directory; only Python sources are copied.
"""
from pathlib import Path
import tempfile,argparse,os,json,sys,shutil,hashlib,re,subprocess as sp,math,copy
from copy import deepcopy as cp
sys.dont_write_bytecode=True
ap=argparse.ArgumentParser()
grp=ap.add_mutually_exclusive_group(required=True)
for n in ['repo','source','overlay']:grp.add_argument('--'+n,type=Path)
ap.add_argument('--out',type=Path,required=True)
p=ap.parse_args()
HERE=Path(__file__).resolve().parent
B=Path(tempfile.mkdtemp(prefix="HH_"))
import atexit
atexit.register(shutil.rmtree,B)
v='ab581c92c4cbfdcee0af699906777f5953cd2679'
g='tools/zn/'
Z=B/g
def write(p,s):
    t=Path(p);t.parent.mkdir(parents=True,exist_ok=True)
    if not isinstance(s,(str,bytes)): s=json.dumps(s,ensure_ascii=False,indent=1,allow_nan=False)+'\n'
    if isinstance(s,str):s=s.encode()
    t.write_bytes(s)
    return t
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def j(p):return json.loads(Path(p).read_bytes())
def zread(k):
    if p.repo:
        return sp.check_output(['git','-C',str(p.repo),'show',v+':'+g+k],env=dict(os.environ,GIT_NO_LAZY_FETCH='1',GIT_OPTIONAL_LOCKS='0'))
    return ((p.overlay or p.source)/g/k).read_bytes()
pins=j(HERE/'am10_pins.json')
for n,h in pins['files'].items():
    k=n+'.py'; path=('lines/am10/'+Path(k).name if not p.overlay and k in pins['am10'] else k)
    text=zread(path).decode().replace('\r\n','\n')
    if n in ('zn_strip','zn_strip2x') and not p.overlay:
        sys.path.insert(0,str(Z/'lines'))
        import reading_fixes
        text=reading_fixes.fixed(k,text)
    if sha(write(Z/k,text))!=h:raise ValueError('source mismatch: '+n)
import importlib
importlib.invalidate_caches()
sys.path[:0]=[str(Z),str(Z/'lines')]
write(B/'db/governance/decisions.json',{'decisions':[pins['ratified']]})
import zn_rules as Q
Q.ledger()
def seal(n):
    return sha(write(B/'db/inputs'/n/'SHA256SUMS','synthetic only '+n+'\n'))
ev=Q.EV
def cli(n,*args):
    c=sp.run([sys.executable,'-B',str(Z/(n+'.py')),*map(str,args)],capture_output=True,text=True,cwd=B,timeout=30)
    return c.returncode,c.stdout.replace(str(B),'<tmp>'),c.stderr.replace(str(B),'<tmp>')
out={'baseline':v,'data':'ALL SYNTHETIC, except source hashes and ratification parameters','tests':{}}
def record(n,kind,observed,success):
    assert n not in out['tests']
    out['tests'][n]={'type':kind,'observed':observed}
    if not success:raise AssertionError((n,observed))
def hole(n,observed,test):record(n,'counterexample',observed,test)
def ctl(n,observed,test):record(n,'control',observed,test)
def limit(n,observed,test):record(n,'boundary',observed,test)
def end():
    write(p.out,out)
    from collections import Counter
    print(dict(Counter(t['type'] for t in out['tests'].values())))
