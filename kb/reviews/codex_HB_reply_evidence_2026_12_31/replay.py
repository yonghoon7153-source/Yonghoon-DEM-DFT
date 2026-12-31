"""Read-only offline replay of the HB review. Never runs a potential, pw.x or a submission script."""
import sys,os,json,hashlib,subprocess as sp,math,platform,tempfile,importlib.metadata as meta
from pathlib import Path
if not __debug__:raise RuntimeError("Run without -O; assertions are required.")
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE/'snapshot'
OUT=HERE/'out'
REF=HERE/'references'
PY=HERE/'tools'
HB=ROOT/'kb/reviews/claude_HB_repro_2026_12_30'
inp=ROOT/'db/inputs/cascade_metal_site_2026_12_29'
raw=ROOT/'db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901'
summary=ROOT/'db/properties/cascade_metal_site_gauge_reading_2026_12_30.json'
prog=ROOT/'tools/doping/metal_site.py'
def filejson(path):return json.loads(path.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cmp(a,b,where='root'):
    if isinstance(a,dict):
        assert isinstance(b,dict) and set(a)==set(b),where
        for k in a:cmp(a[k],b[k],where+'/'+k)
    elif isinstance(a,list):
        assert isinstance(b,list) and len(a)==len(b),where
        for i,(x,y) in enumerate(zip(a,b)):cmp(x,y,where+'/'+str(i))
    elif type(a) in (int,float):
        assert type(b) in (int,float) and math.isclose(a,b,abs_tol=5e-8,rel_tol=1e-9),(where,a,b)
    else:assert a==b,(where,a,b)
def verify():
    idx=filejson(REF/'provenance.json')
    assert idx['pin']=='fc73cc0aba756de6e879b4c5315a4ab2e6ec2734'
    assert sha(REF/'HB_prompt_for_codex_and_agy.md')==idx['prompt_sha256']
    for f,x in idx['review_bytes'].items():
        p=ROOT/f
        assert p.stat().st_size==x['bytes'] and sha(p)==x['sha256'],f
    print('OK snapshot files:',len(idx['review_bytes']))
    if (HERE/'SHA256SUMS').is_file():
        lines=(HERE/'SHA256SUMS').read_text('utf8').splitlines()
        for line in lines:
            h,name=line.split('  ',1)
            assert sha(HERE/name)==h,name
        print('OK bundle digests:',len(lines))
    sys.path.insert(0,str(prog.parent))
    import metal_site as m
    dec={x['id']:x for x in filejson(REF/'two_active_decisions.json')['decisions']}
    prereg=filejson(ROOT/'db/properties/cascade_metal_site_dft_prereg_2026_12_29.json')
    assert set(dec)=={m.RULE,m.AMEND} and all(x['decision_state']==x['status']=='active' for x in dec.values())
    assert dec[m.RULE]['card_sha256']==sha(ROOT/m.CARD)==m.CARD_SHA
    assert dec[m.AMEND]['rules_text'].strip()==(REF/'HA_section4.md').read_text('utf8').split('\n',1)[1].strip()
    assert dec[m.AMEND]['machine']==prereg['2_규칙']['원장의_수']==m.machine(filejson(inp/'rules.json'))
    print('OK active decisions / section 4 / card & machine')
def main():
    assert set(sys.argv[1:])<=set(['--scale','--core'])
    print('platform:',platform.system(),sys.version.split()[0])
    print('packages:',[(p,meta.version(p)) for p in ['numpy','scipy']])
    verify()
    with tempfile.TemporaryDirectory(prefix='HB_',dir=HERE.parent) as scratch:
        env=dict(os.environ,TMPDIR=scratch,TEMP=scratch,TMP=scratch,PYTHONDONTWRITEBYTECODE='1',PYTHONHASHSEED='0',PYTHONUTF8='1',PYTHONIOENCODING='utf-8',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',MPLCONFIGDIR=scratch,NUMBA_CACHE_DIR=scratch)
        def cmd(*args):
            p=sp.run([sys.executable,'-B',*map(str,args)],cwd=ROOT,capture_output=True,env=env)
            if p.returncode:
                print(p.stderr.decode('utf-8',errors='replace'),p.stdout.decode('utf-8',errors='replace')[-600:])
                raise RuntimeError(str(args[0])+' failed')
            return p.stdout.decode('utf-8').replace('\r\n','\n')
        for name in ('recalc','arrangements','thresholds','geometry','decision_probes'):
            if name=='decision_probes' and '--core' in sys.argv:continue
            a=json.loads(cmd(PY/(name+'.py')))
            b=filejson(OUT/(name+'.json'))
            if name=='decision_probes':
                native=a.pop('native_path_validation')
                b.pop('native_path_validation')
                assert (native!='pass')==(os.name=='nt'),native
            cmp(a,b,name)
            print('OK',name,flush=True)
        hd=cmd(HB/'reread.py',raw,summary,ROOT)
        assert '모두 같다' in hd
        print('OK author reread:',hd.splitlines()[-2])
        for tag in ['arrangement_bound']+(['arrangement_scale'] if '--scale' in sys.argv else []):
            fresh=cmd(HB/(tag+'.py'))
            assert fresh.strip()==(HB/(tag+'.out')).read_text(encoding='utf8').strip(),tag
            print('OK author replay:',tag,flush=True)
        if '--core' not in sys.argv:
            if os.name=='nt':
                print('Windows native relpath mismatch expected. Portable read and recheck already exercised in decision_probes.')
            else:
                p=Path(scratch)/'direct.json'
                cmd(prog,'read','--inp',inp,'--raw',raw,'--json',p)
                assert p.read_bytes()==summary.read_bytes()==(OUT/'linux_read.json').read_bytes()
                print('OK native unmodified read, byte-identical:',sha(p))
    print('PASS HB pre-run review reproduction only. No metal calculations.')
if __name__=='__main__':main()
