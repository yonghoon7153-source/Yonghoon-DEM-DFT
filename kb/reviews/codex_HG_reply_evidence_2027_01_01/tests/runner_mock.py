"""POSIX only. The source tests' dummy executables generate actual runner receipts, including hashes.
Temporary World and fake MPI, no ORCA installation and no scheduler.
"""
from hg_common import *
import signal
def read(z,parts,ex):
    stream=io.StringIO();out=z/'snapshot.json'
    with patch.object(sys,'argv',['red_read.py','read',*(s+'='+w for s,w in parts),'--extra',ex,'--json',str(out)]),redirect_stdout(stream):
        rc=M.main()
    assert rc==0
    return readj(out),stream.getvalue()
def run(tmp):
    w=W.World(str(tmp))
    assert Path(w.orca).resolve().is_relative_to(tmp.resolve()) and 'fake_red.py' in Path(w.orca).read_text('utf8')
    shape=W.shape('b','Na')
    shape[0][1][0]+=10.
    safe_write(tmp/'open_metal.xyz',R.xyz_text(shape))
    cases={'na_ec__t2_c1.fm':{'꼴':str(tmp/'open_metal.xyz')},'na_ec__t2_c1.fp':{'스핀':[1.]+[0.]*10},'na_ec__t2_c1.m':{'스핀':[.4,0.,.6]+[0.]*8},'na_emc__t2_c1.fm':{'모드':'scf'}}
    w.save(**cases)
    parts=[(w.S1,str(tmp/'one')),(w.S2,str(tmp/'two'))];extra=str(tmp/'extra')
    # The runner entry points and serialization are unchanged.
    buf=io.StringIO()
    with redirect_stdout(buf):
        rc=[w.run(s,d) for s,d in parts]
        d=str(tmp/'make');lst=M.build(M.Pool(parts),d)
        r=w.list(d,extra)
    p=M.Pool(parts,[extra])
    rec={}
    for key in sorted(cases):
        folder=Path(parts[0][1]) if key.endswith('.m') else Path(extra)
        job=folder/key
        data=readj(job/'receipt.json')
        assert data['job']==key and data['out_sha256']==sha(job/(key+'.out'))
        rec[key]=dict(state=data['state'],code=data.get('code'),rc=data['rc'],output_digest_match=True,seal_match=(data['seal_sha256']==(R.check(w.S1)[1] if key.endswith('.m') else L.check(d)[1])))
    emit('H01_actual_mock_runners',primary_rc=rc,supplement_list_rc=r,list_count=len(lst),receipts=rec)
    a,txt=read(tmp,parts,extra)
    emit('H02_through_official_mock',gates=gates(a),active_pair=labels(a),status=[l for l in txt.splitlines() if l.startswith('EC ↔ FEC (Na⁺)')],EMC_missing=a['종']['na_emc']['모자람'],EMC_asked=a['남은_잡']['na_emc'],EC_linked=a['표']['na_ec']['t:c1'][0]['끝'],pending_jobs=len(M.build(p,None)),bad=a['못_읽은_잡'])
    assert gates(a)==[True]*4 and a['종']['na_emc']['모자람'] and ordered(labels(a)[0])
    # With the reference restored on a clean, re-sealed extra list, isolate EC failure.
    w.save(**{k:v for k,v in cases.items() if not k.startswith('na_emc')})
    repair=tmp/'repair_list'
    # Only a requested missing file is needed. Copy no original output into the evidence.
    q=tmp/'repair_empty';q.mkdir()
    name='na_emc__t2_c1.fm'
    job=Path(extra)/name
    # omit the failed synthetic job from the input by temporarily moving its one receipt.
    (job/'receipt.json').rename(job/'saved')
    jobs=M.build(M.Pool(parts,[extra]),str(repair))
    assert [x['id']+'.'+lv for _,x,lv in jobs]==[name]
    with redirect_stdout(buf):
        rc=w.list(str(repair),str(q))
    p=M.Pool(parts,[extra,str(q)])
    a=M.analyse(p)
    emit('H03_after_isolated_EMC_repair',rc=rc,gates=gates(a),Na_orders=na_counts(a),EC_linked=a['표']['na_ec']['t:c1'][0]['끝'],barrier_pair=labels(a,'na_ec','na_emc'),pending=len(M.build(p,None)),Na_O_min_A=min(math.dist(shape[0][1],p) for e,p in shape if e=='O'))
    assert a['표']['na_ec']['t:c1'][0]['끝'] is True and ordered(labels(a,'na_ec','na_emc')[1])
if __name__=='__main__':
    if os.name!='posix':raise SystemExit('POSIX is required for the optional fake runner check')
    with tempfile.TemporaryDirectory(prefix='official-') as d:run(Path(d))
