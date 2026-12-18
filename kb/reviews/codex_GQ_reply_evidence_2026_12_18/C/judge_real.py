"""Isolated GQ §5 shell plus genuine copied V1 judge, entirely synthetic inputs from shipped selftest.
Run alongside gq_c.py: python3 -IB C/judge_real.py PATH_TO_SOURCE
Only pass/fail and presence checks are recorded. No cluster access or live predictions."""
from pathlib import Path
import contextlib, io, sys, copy
base=Path(__file__).with_name("gq_c.py").read_text(encoding="utf-8")
exec(compile(base.split("def collection(")[0],"fixture","exec"))
sys.path.insert(0,str(root/"tools/wad"))
import gb_theta_uma as g
assert sha(Path(g.__file__).read_bytes())==pins["DRV_SHA"]
class End(Exception): pass
syn={}
def capture(f,e,v):
    if f.f_code is not g._selftest.__code__: return None
    if e!='line' or f.f_lineno!=3733: return capture
    sys.settrace(None)
    t=f.f_locals
    syn['seal']=copy.deepcopy(t['sv'])
    syn['seal']['driver_sha256']=pins['DRV_SHA']
    for k in ('a','d'):
        syn[k]=(Path(t['T'])/('pts_'+k+'.csv')).read_bytes(),json.loads((Path(t['T'])/('res_'+k+'.json')).read_text())
    raise End
try:
    with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
        sys.settrace(capture)
        g._selftest()
except End: pass
finally: sys.settrace(None)
assert 'd' in syn
def one(mode):
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        w,j,real,cli,env,git,sh=fixture(p,mode)
        branch='claude/evac-2026-12-16'
        ledger='db/properties/uma_checkpoint_provenance_2026_09_13.json'
        git('checkout','-q','-b',branch)
        put(w/ledger,json.dumps({'기준_체크포인트':{'sha256':syn['seal']['calc']['checkpoint_sha256']}})+'\n')
        put(w/docpath,doc)
        required=[row.split()[1] for row in pcl.splitlines()]
        for f in required:put(w/f,(root/f).read_text())
        refs='db/raw/dem_req03_gb_sep_010_398866'
        (w/refs).mkdir(parents=True,exist_ok=True)
        for x in (root/refs).iterdir():
            if x.name in ('manifest.json','SHA256SUMS') or x.suffix=='.in':
                if mode=='missing_ref' and x.name=='17_kp_d10p00.in':continue
                shutil.copy2(x,w/refs/x.name)
        csv,res=copy.deepcopy(syn['d' if mode=='gate_miss' else 'a'])
        res['파일']={g.DFT_CSV_DEFAULT:next(iter(res['파일'].values()))}
        (w/g.DFT_CSV_DEFAULT).write_bytes(csv)
        put(w/g.DFT_RESULT_DEFAULT,json.dumps(res))
        git('add','-f','.');git('commit','-q','-m','synthetic inputs')
        rootcommit=git('rev-parse','HEAD')
        data=json.dumps(syn['seal'])+'\n'
        d=w/dst
        h=sha(data.encode());nm='v1_uma_energies.json'
        put(d/nm,data);put(d/(nm+'.sha256'),h+'  '+nm+'\n')
        put(d/'node.txt',node(rootcommit))
        put(d/'done.txt',done+'\n')
        put(d/'RAW_SHA256SUMS',''.join(sha(f.read_bytes())+'  '+f.name+'\n' for f in sorted(d.iterdir())))
        git('add','-f',dst)
        env.update(GIT_AUTHOR_NAME='gbthv1',GIT_COMMITTER_NAME='gbthv1')
        git('commit','-q','-m','collection')
        put(p/'base',git('rev-parse','HEAD'))
        card='db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json'
        put(w/card,json.dumps({'pin':h}))
        put(w/'kb/open_items.md',h)
        git('add','kb/open_items.md',card);git('commit','-q','-m','registered')
        if mode=='dirty_all':
            for q in required+[g.DFT_CSV_DEFAULT,g.DFT_RESULT_DEFAULT]+[str(x.relative_to(w)) for x in (w/refs).iterdir()]:
                put(w/q,'uncommitted drift\n')
        if mode=='ledger_mismatch':put(w/ledger,json.dumps({'기준_체크포인트':{'sha256':'9'*64}}))
        env.update(ID='20260101_000000',SHA=h,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
        stub(cli/'python3','exec "'+sys.executable+'" "$@"')
        x=sh('cd "$CWD"\n'+judge,limit=60)
        outs=list(d.parent.glob(d.name+'_judge_*/v1_gates.json'))
        outcome=json.loads(outs[0].read_text())['V1_pass'] if len(outs)==1 else None
        body=x.stdout+x.stderr
        return {'rc':x.returncode,'judge_reached':'== ③ v1-judge' in body,'synth_gate':outcome,'table_count':len(outs),'missing_ref_stopped_by_driver':'17_kp_d10p00.in' in body,'refs_left':len(git('for-each-ref','refs/gbthv1').splitlines())}
results={n:one(n) for n in ['clean','gate_miss','dirty_all','missing_ref','ledger_mismatch']}
print(json.dumps(results,indent=2))
assert results['clean']['synth_gate'] is True and results['dirty_all']['synth_gate'] is True
assert results['gate_miss']['synth_gate'] is False
assert not results['missing_ref']['table_count'] and not results['ledger_mismatch']['table_count']
