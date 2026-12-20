"""Isolated GS §4 → §5 through genuine copied V1 judge with shipped synthetic fixtures.
Run alongside gs_c.py: python3 -IB C/judge_real.py PATH_TO_SOURCE
Only pass/fail and presence checks are recorded. No cluster access or live predictions."""
from pathlib import Path
import contextlib, io, sys, copy
sys.path.insert(0,str(Path(__file__).parent))
from gs_c import (root, sha, pins, fixture, put, docpath, doc, pcl, json, shutil,
                  node, done, dst, stub, judge, tempfile, strict, collect, voidid, voidsha, inputs)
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
# Only test fixtures. Bring the synthetic checkpoint provenance identifiers into
# agreement with the production *pins* without loading any model or checkpoint.
calc=syn['seal']['calc']
calc['loaded_checkpoint_sha256']=calc['checkpoint_sha256']=calc['checkpoint']['sha256']=pins['CK']
calc['loaded_checkpoint_evidence']['verified_read_sha256']=pins['CK']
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
        put(j/'out'/nm,data);put(j/'out'/(nm+'.sha256'),h+'  '+nm+'\n')
        put(j/'out/progress.txt',f'sealed_sha256={h}\nverdict=봉인 끝\n')
        put(j/'node.txt',node(rootcommit))
        put(j/'done.txt',done+'\n')
        for f in ['gates.txt','chain.log','run.log','preflight.log']:put(j/f,'synthetic\n')
        put(j/'run.pid','2147483646\n')
        shutil.copytree(root/inputs,j/'in')
        put(p/'base',rootcommit)
        dummy='synthetic void\n'
        put(j.parent/('gbthv1_'+voidid)/'out'/nm,dummy)
        pre=strict if mode=='strictifs' else ''
        cc=sh(pre+collect.replace(voidsha,sha(dummy.encode())),limit=60)
        assert cc.returncode==0 and (p/'push').exists() and sha((d/nm).read_bytes())==h
        put(p/'base',git('rev-parse','HEAD'))
        git('checkout','-q',branch)
        git('merge','--ff-only',(p/'base').read_text())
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
        x=sh('cd "$CWD"\n'+pre+judge,limit=60)
        outs=list(d.parent.glob(d.name+'_judge_*/v1_gates.json'))
        outcome=json.loads(outs[0].read_text())['V1_pass'] if len(outs)==1 else None
        body=x.stdout+x.stderr
        return {'mock_collection_pushed':True,'collected_digest_matched':True,'rc':x.returncode,'judge_reached':'== ③ v1-judge' in body,'synth_gate':outcome,'table_count':len(outs),'missing_ref_stopped_by_driver':'17_kp_d10p00.in' in body,'refs_left':len(git('for-each-ref','refs/gbthv1').splitlines())}
results={n:one(n) for n in ['clean','strictifs','gate_miss','dirty_all','missing_ref','ledger_mismatch']}
print(json.dumps(results,indent=2))
assert results['clean']['synth_gate'] is True and results['dirty_all']['synth_gate'] is True
assert results['strictifs']['synth_gate'] is True
assert results['gate_miss']['synth_gate'] is False
assert not results['missing_ref']['table_count'] and not results['ledger_mismatch']['table_count']
