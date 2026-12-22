"""Offline GX evidence replay. Writes to a new temporary folder, never runs calculations."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,hashlib,subprocess,json,os,sys
here=Path(__file__).resolve().parent
cli=argparse.ArgumentParser()
grp=cli.add_mutually_exclusive_group()
grp.add_argument('--git',type=Path,help='Existing local Git with the pinned commit. No pull or checkout.')
grp.add_argument('--source',type=Path,help='Directory of byte-identical extracted files, including notes and decision ledger.')
a=cli.parse_args()
pins=json.loads((here/'pins_git.json').read_text())
sha=json.loads((here/'pins_sha256.json').read_text())
env=dict(os.environ,GIT_NO_LAZY_FETCH='1',GIT_TERMINAL_PROMPT='0',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',HF_HUB_OFFLINE='1',CUDA_VISIBLE_DEVICES='',PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
full=bool(a.git or a.source)
if (here/'SHA256SUMS').exists():
    for line in (here/'SHA256SUMS').read_text().splitlines():
        want,name=line.split('  ',1)
        if hashlib.sha256((here/name).read_bytes()).hexdigest()!=want:raise ValueError(name)
    print('Evidence SHA256SUMS OK')
def norm(b):return b.decode('utf8').replace('\r\n','\n').rstrip()
def test(expected,*args,cut=None):
    x=subprocess.run([sys.executable,'-IB',*map(str,args)],capture_output=True,env=env,cwd=here)
    if x.returncode:raise RuntimeError(expected+'\n'+norm(x.stdout+x.stderr))
    old,new=norm((here/expected).read_bytes()),norm(x.stdout)
    if cut:old='\n'.join(old.splitlines()[:cut])
    if expected.endswith('.json'):old,new=json.loads(old),json.loads(new)
    if old!=new:raise RuntimeError('Mismatch: '+expected+'\n'+str(new)[:500])
    print('PASS',expected,('first '+str(cut)+' cases' if cut else ''))
with TemporaryDirectory() as tmp:
    root=Path(tmp)
    cnt=0
    for f in sorted(sha):
        if f.startswith('litdb/figures/') or f.startswith('litdb/papers/hartel2024'):continue
        if not full and (f.startswith('litdb/') or f.startswith('db/governance/')):continue
        if a.git:b=subprocess.check_output(['git','-C',str(a.git.resolve()),'cat-file','blob',pins['commit']+':'+f],env=env)
        else:b=((a.source or here/'source')/f).read_bytes()
        if hashlib.sha256(b).hexdigest()!=sha[f] or hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=pins['blobs'][f]:
            raise ValueError('Pin mismatch at '+f)
        q=root/f
        q.parent.mkdir(parents=True,exist_ok=True)
        q.write_bytes(b)
        cnt+=1
    print('Source pins OK:',cnt)
    test('P/panels.tsv','P/panels.py',root)
    test('P/cost.txt','P/cost.py',root)
    test('P/judge_missing.json','P/judge_missing.py',root)
    test('T/selftest.log',root/'tools/space/htcs_designs.py','--selftest')
    if full:
        test('T/check.log',root/'tools/space/htcs_designs.py','check')
        test('T/gx_audit.jsonl','T/gx_audit.py',root,'--full')
    else:
        test('T/gx_audit.jsonl','T/gx_audit.py',root,cut=16)
        print("For the paper-note and full ledger checks, use --git or --source.")
