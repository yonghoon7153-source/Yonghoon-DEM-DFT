"""Optional pinned-tree checks on original functions. Run from unpacked evidence folder.
Reads only the supplied checkout, writes temporary files outside it. No job or model.
Usage: python -B tools/verify_live.py /path/to/clean-LF-tree
"""
from common import *
import argparse,collections,copy,hashlib,os,platform,re,subprocess,sys,tempfile
import importlib.metadata as meta
root=Path(sys.argv[1]).resolve(); here=Path.cwd().resolve()
assert root not in here.parents and root!=here
pins=jsonf('data/source_pins.json')
for path,digest in pins.items():
    if '/' in path:assert sha(root/path)==digest,path
s1='db/raw/li2s_cathode_doping_stage1_2026_12_28'
raw=s1+'/kgy_END_0'
m=jsonf(root/'db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json')
seal=m['seal']['sha256']
assert seal=='0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe'
st='tools/doping/'
def norm(path):return Path(path).read_bytes().replace(b'\r\n',b'\n')
dig=lambda b:hashlib.sha256(b).hexdigest()
sys.path.insert(0,str(root/st))
import li2s_stage2 as L
state,why=L.ledger_ok(str(root))
assert state is False and '비준' in why
receipt=dict(baseline=pins['commit'],system=platform.system(),python=platform.python_version(),
    packages={k:meta.version(k) for k in ('numpy','scipy','ase','spglib')},
    prereg_state=[state,why],seal=seal,ledger_file_hash=sha(root/'db/governance/decisions.json'))
with tempfile.TemporaryDirectory(prefix='hc_',dir=here) as tmp:
    wd=Path(tmp)
    def run(rel,*args):
        env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',TMPDIR=tmp,TEMP=tmp,TMP=tmp)
        c=subprocess.run([sys.executable,'-B',rel,*map(str,args)],cwd=root,env=env,capture_output=True)
        if c.returncode:raise RuntimeError((rel,c.returncode,c.stderr.decode('utf8')[-360:]))
        return c.stdout.decode('utf8')
    ref=root/s1/'read/rank.json'
    runs=[]
    for i in range(2):
        dest=wd/('rank'+str(i)+'.json')
        run(st+'li2s_stage1.py','read','--expect-seal',seal,'--raw',raw,'--out',dest)
        assert norm(dest)==ref.read_bytes() and jsonf(ref)==jsonf(dest)
        runs.append(dict(bytes_sha256=sha(dest),lf_only_sha256=dig(norm(dest))))
    assert runs[0]==runs[1]
    receipt['reader']=dict(two_runs=runs,pin_byte_sha=sha(ref),equal_after_LF=True)
    fol='kb/reviews/claude_HC_repro_2026_12_30/'
    ck=run(fol+'checks.py')
    assert ck.splitlines()==(root/fol/'checks.out').read_text('utf8').splitlines()
    receipt['HC_checks']=dict(lines=len(ck.splitlines()),same_lines=True,pin=sha(root/fol/'checks.out'))
    dest=wd/'target.json'
    log=run(st+'li2s_stage2.py','targets','--expect-seal',seal,'--src1',raw,
            '--src1-sums',sha(root/raw/'SHA256SUMS'),'--out',dest)
    ctx=L.D.load_context(seal)
    T=L.load_targets(ctx,str(dest))
    plan=L.make_plan(ctx,T);H=L.F.canon_sha(plan)
    assert 'PLAN_SHA='+H in log and H=='8014be362ad846f1fd6272007f7b6a2569a84960b40701ed26466f6595e66725'
    assert T['stage1_plan_sha256']==jsonf(ref)['plan_sha256']==jsonf(root/'db/properties/li2s_cathode_doping_stage1_prereg_2026_12_28.json')['5_계획']['계획_지문']
    receipt['targets']=dict(bytes_sha256=sha(dest),lf_only_sha256=dig(norm(dest)),canonical=L.F.canon_sha(T),
        plan=H,stage1_plan=T['stage1_plan_sha256'],n=len(plan['jobs']),
        jobs=collections.Counter(j['kind'] for j in plan['jobs']),controls=[x['key'] for x in T['controls']],
        candidates=[x['key'] for x in T['targets']],hops=[(x['key'],x['n_escape'],len(x['escape'])) for x in T['targets']])
    # These tests stop at plan calculation, never calling init/next or altering the governance state.
    bad={}
    for mode in ['original','empty_calibration','one_calibration','omit_tail_target','other_seal']:
        v=copy.deepcopy(T)
        if mode=='empty_calibration':v['calib']=[]
        if mode=='one_calibration':v['calib']=v['calib'][:1]
        if mode=='omit_tail_target':v['targets'].pop()
        if mode=='other_seal':v['manifest_sha256']='0'*64
        name=wd/(mode+'.json');save(name,v)
        try:vv=L.load_targets(ctx,str(name))
        except L.Stop:
            assert mode=='other_seal'
            bad[mode]=dict(load=False);continue
        j=L.make_plan(ctx,vv)
        L.F.check_expect(j,None)
        try:L.F.check_expect(j,H);correct_hash_pass=True
        except L.Stop:correct_hash_pass=False
        assert correct_hash_pass==(mode=='original')
        bad[mode]=dict(load=True,plan=L.F.canon_sha(j),expected_pin_pass=correct_hash_pass,
            no_expected_pin_pass=True,njobs=len(j['jobs']),R1_empty_log=L.rule1(vv,{}),first=j['jobs'][0]['job'])
    assert bad['empty_calibration']['R1_empty_log']==[] and bad['original']['R1_empty_log'] is None
    receipt['offline_plan_calls']=bad
    rec=here/'tools/probe.py'
    r=subprocess.run([sys.executable,'-B',str(rec),'--live',str(root),str(dest)],cwd=here,text=True,
                     encoding='utf8',env=dict(os.environ,PYTHONUTF8='1'),capture_output=True)
    assert r.returncode==0,r.stderr
    print(r.stdout)
save('out/reader_pins.json',receipt)
print('Matched both S1 reads, supplied check lines, target ledger, proposed status. Job kinds:',receipt['targets']['jobs'])
print('Synthetic pre-pin cases:', {k:v.get('expected_pin_pass') for k,v in bad.items()})
