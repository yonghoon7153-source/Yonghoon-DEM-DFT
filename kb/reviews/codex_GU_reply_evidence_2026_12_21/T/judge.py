"""Isolated GU §4 → §4-1 → §5 through genuine copied V1 judge with shipped synthetic fixtures.
Run python3 -IB T/judge.py GU_SOURCE GS_SOURCE
Only pass/fail and presence checks are recorded. No cluster access or live predictions."""
from pathlib import Path
import subprocess
import contextlib, io, sys, copy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from gu_mock import (root, sha, pins, push, fixture, put, docpath, doc, pcl, json, shutil,
                  node, done, dst, stub, judge, tempfile, strict, collect, voidid, voidsha, inputs)
sys.path.insert(0,str(root/"tools/wad"))
import gb_theta_uma as g
assert sha(Path(g.__file__).read_bytes())==pins["DRV_SHA"]
import re
olddoc=(Path(sys.argv[2])/docpath).read_text()
assert sha(re.findall("^"+chr(96)*3+"bash\\n(.*?)^"+chr(96)*3,olddoc,re.S|re.M)[0].encode()).startswith("c382d2de11c1db4e")
card='db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json'
realcard=json.loads((root/card).read_text())
key,=[x for x in realcard if x.startswith("V1_기록_봉인")]
prereg=realcard[key]
assert prereg["런"]=="gbthv1_20261221_063048" and prereg["봉인_sha256"].startswith("c59dcf82")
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
        j=j.parent/prereg['런']
        env['JDLOCAL']=str(j)
        dst_real=dst.replace('20260101_000000',j.name.removeprefix('gbthv1_'))
        branch='claude/evac-2026-12-16'
        ledger='db/properties/uma_checkpoint_provenance_2026_09_13.json'
        git('checkout','-q','-b',branch)
        put(w/ledger,json.dumps({'기준_체크포인트':{'sha256':syn['seal']['calc']['checkpoint_sha256']}})+'\n')
        put(w/docpath,olddoc)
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
        put(w/docpath,doc)
        data=json.dumps(syn['seal'])+'\n'
        h=sha(data.encode());nm='v1_uma_energies.json'
        registered=copy.deepcopy(realcard)
        registered[key]['봉인_sha256']=h
        def drift(kind):
            co=copy.deepcopy(registered)
            if kind in ('wrong_sha','moved_sha','stale_head','registered_elsewhere'):
                co[key]['봉인_sha256']=prereg['봉인_sha256']
                if kind=='registered_elsewhere': co['unrelated']=h
            if kind=='wrong_id': co[key]['런']='gbthv1_20260101_123456'
            if kind=='two_records': co[key+'_alt']=co[key]
            if kind=='no_record': del co[key]
            if kind=='list_type': co[key]['봉인_sha256']=[h]
            if kind=='prefix': co[key]['봉인_sha256']=h[:16]
            out=json.dumps(co,ensure_ascii=False)
            if kind=='duplicate':
                out=out[:-1]+', '+json.dumps(key,ensure_ascii=False)+': '+json.dumps(co[key],ensure_ascii=False)+'}'
            return out
        def change(to,label):
            put(w/card,drift(to))
            put(w/'kb/open_items.md',h)
            put(w/'kb/fixture.txt',label)
            git('add','-f',docpath,card,'kb/open_items.md','kb/fixture.txt')
            git('commit','-q','-m',label)
        change(mode.removeprefix('collect_') if mode.startswith('collect_') else 'good','new collection logic, recorded identity')
        current=git('rev-parse','HEAD')
        d=w/dst_real
        put(j/'out'/nm,data);put(j/'out'/(nm+'.sha256'),h+'  '+nm+'\n')
        put(j/'out/progress.txt',f'sealed_sha256={h}\nverdict=봉인 끝\n')
        put(j/'node.txt',node(rootcommit))
        put(j/'done.txt',done+'\n')
        for f in ['gates.txt','chain.log','run.log','preflight.log']:put(j/f,'synthetic\n')
        put(j/'run.pid','2147483646\n')
        shutil.copytree(root/inputs,j/'in')
        dummy='synthetic void\n'
        put(j.parent/('gbthv1_'+voidid)/'out'/nm,dummy)
        pre=strict if mode=='strictifs' else ''
        origin=p/'local.git'
        git('init','--bare','-q',str(origin))
        git('remote','add','origin',str(origin))
        git('push','-q','origin',branch)
        def tip():
            return git('ls-remote','origin','refs/heads/'+branch).split()[0]
        if mode.startswith('link_'):
            item={'link_top':j,'link_out':j/'out','link_in':j/'in'}[mode]
            item.rename(p/'actual_dir')
            item.symlink_to(p/'actual_dir')
        if mode=='unset_user':
            del env['USER']
            stub(cli/'id','echo synthetic_acct')
        if mode=='partial_raw':
            stub(cli/'find',r'''if [[ "$*" == ". -maxdepth 1 -type f ! -name RAW_SHA256SUMS "* ]]; then
    printf '%s\n' v1_uma_energies.json; exit 1
fi
exec /usr/bin/find "$@"''')
        stub(cli/'python3','exec "'+sys.executable+'" "$@"')
        env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
        cc=sh(pre+collect.replace(voidsha,sha(dummy.encode())),limit=60)
        rid=j.name.removeprefix('gbthv1_')
        local_refs=git('for-each-ref','--format=%(refname)','refs/gbthv1/collect').splitlines()
        status={'collect_rc':cc.returncode,'collect_origin_unchanged':tip()==current,'ref_count':len(local_refs),'pair_blocked_at_collect':'⛔ 카드 V1_기록_봉인' in cc.stdout,'link_blocked':'링크가 있다' in cc.stdout}
        if mode.startswith(('collect_','link_')):
            assert cc.returncode and not local_refs and (status['pair_blocked_at_collect'] or status['link_blocked']), (mode,status)
            return status
        assert not cc.returncode and len(local_refs)==1 and sha((d/nm).read_bytes())==h, (mode,status,[a[:70] for a in cc.stdout.splitlines() if '⛔' in a])
        commit=git('rev-parse','HEAD')
        dg=re.search(' ID='+rid+' DG=([a-f0-9]{64})',cc.stdout)[1]
        if mode in ('moved_sha','stale_head','moved_doc'):
            git('checkout','-q',branch)
            change(mode,'branch moved while waiting for local review')
            git('push','-q','origin',branch)
        base=tip()
        env.update(ID=rid,DG=dg,SHA=h)
        pp=sh(pre+push,limit=60)
        assert pp.returncode==0,(mode,pp.stdout[-140:],pp.stderr[-140:])
        top=tip()
        assert top!=base and git('rev-parse',top+'^')==base
        status.update(push_rc=pp.returncode,commit_recreated=top!=commit,content_match=git('rev-parse',top+':'+dst_real)==git('rev-parse',commit+':'+dst_real))
        git('checkout','-q',branch)
        git('merge','--ff-only',top)
        def reg(at):
            return json.loads(git('show',at+':'+card))[key]['봉인_sha256']==h
        status.update(tip_pair_match=reg(top),n_raw_rows=len((d/'RAW_SHA256SUMS').read_text().splitlines()),n_raw_files=len(list(d.iterdir()))-1)
        if mode.startswith('judge_'):
            change(mode.removeprefix('judge_'),'new HEAD')
        if mode=='stale_head':
            change('good','local card differs from origin')
        if mode=='dirty_all':
            for q in required+[g.DFT_CSV_DEFAULT,g.DFT_RESULT_DEFAULT]+[str(x.relative_to(w)) for x in (w/refs).iterdir()]:
                put(w/q,'uncommitted drift\n')
        if mode=='ledger_mismatch':put(w/ledger,json.dumps({'기준_체크포인트':{'sha256':'9'*64}}))
        x=sh('cd "$CWD"\n'+pre+judge,limit=60)
        outs=list(d.parent.glob(d.name+'_judge_*/v1_gates.json'))
        outcome=json.loads(outs[0].read_text())['V1_pass'] if len(outs)==1 else None
        body=x.stdout+x.stderr
        status.update(judge_rc=x.returncode,judge_reached='== ③ v1-judge' in body,pair_blocked_at_judge='⛔ HEAD 의 카드 V1_기록_봉인' in body,synth_gate=outcome,table_count=len(outs))
        return status
modes=['matching_card','strictifs','gate_miss','dirty_all','missing_ref','ledger_mismatch','unset_user','link_top','link_out','link_in','moved_sha','moved_doc','stale_head','partial_raw']
for head in ('collect_','judge_'):
    modes.extend(head+suffix for suffix in ['wrong_sha','wrong_id','registered_elsewhere','two_records','no_record','list_type','prefix','duplicate'])
results={n:one(n) for n in modes}
print(json.dumps(results,indent=2))
for n,r in results.items():
    assert r['collect_origin_unchanged']
    if n.startswith('judge_') or n=='moved_sha':assert not r['judge_reached'] and r['pair_blocked_at_judge']
    if n.startswith('collect_'):assert r['pair_blocked_at_collect']
    if n in ('matching_card','moved_doc','unset_user','strictifs','dirty_all'):assert r['synth_gate'] is True
assert results['gate_miss']['synth_gate'] is False
assert not results['missing_ref']['table_count'] and not results['ledger_mismatch']['table_count']
