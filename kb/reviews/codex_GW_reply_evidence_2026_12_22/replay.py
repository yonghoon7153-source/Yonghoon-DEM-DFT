"""Offline replay for GW. Uses only pinned input blobs. Never modifies input trees."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,hashlib,subprocess,json,os,sys
here=Path(__file__).resolve().parent
cli=argparse.ArgumentParser()
grp=cli.add_mutually_exclusive_group()
grp.add_argument('--git',type=Path,help='Local repo containing full pinned objects (no checkout)')
grp.add_argument('--source',type=Path,help='Full extracted source, byte-exact LF required')
a=cli.parse_args()
pins=json.loads((here/'pins_git.json').read_text())
sha=json.loads((here/'pins_sha256.json').read_text())
env=dict(os.environ,GIT_NO_LAZY_FETCH='1',GIT_TERMINAL_PROMPT='0',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',HF_HUB_OFFLINE='1',CUDA_VISIBLE_DEVICES='',PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
small=['db/properties/space_htcs_estimand_2026_12_22.json','db/properties/space_htcs_designs.json','db/structures/comp1_V0_k444.cif']
full=bool(a.git or a.source)
def norm(b):
    return b.decode('utf8').replace('\r\n','\n').rstrip()
def test(expected,*args):
    cmd=[sys.executable,'-IB',*map(str,args)]
    x=subprocess.run(cmd,capture_output=True,env=env,cwd=here)
    if x.returncode: raise RuntimeError(expected+'\n'+norm(x.stdout+x.stderr))
    old,new=norm((here/expected).read_bytes()),norm(x.stdout)
    if expected.endswith('.json'):old,new=json.loads(old),json.loads(new)
    if old!=new: raise RuntimeError('Output differs: '+expected+'\n'+str(new)[:1000])
    print('PASS',expected)
with TemporaryDirectory() as tmp:
    root=Path(tmp)
    for f in (sorted(sha) if full else small):
        if a.git:
            b=subprocess.check_output(['git','-C',str(a.git.resolve()),'cat-file','blob',pins['commit']+':'+f],env=env)
        else:
            b=((a.source or here/'source')/f).read_bytes()
        if hashlib.sha256(b).hexdigest()!=sha[f] or hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=pins['blobs'][f]:
            raise ValueError('Pin mismatch at '+f)
        q=root/f
        q.parent.mkdir(parents=True,exist_ok=True)
        q.write_bytes(b)
    print('Source pins OK:', len(sha) if full else len(small))
    test('G/geometry.txt','G/geometry.py',root)
    test('G/synthetic.txt','G/synthetic.py',root)
    test('P/gates.json','P/gates.py',root)
    test('P/alt.txt','P/alt.py')
    if full:
        h=root/'tools/space/htcs_designs.py'
        for t in ['--selftest','check','shape','geometry']:test('J/'+t.strip('-')+'.log',h,t)
        for t in ['edge','mutations','route']:test('J/'+t+'.txt','J/'+t+'.py',root)
    else:print('Core only. For 7 additional checks supply --git or --source at the pinned revision.')
