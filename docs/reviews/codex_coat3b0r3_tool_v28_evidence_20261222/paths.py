"""Read routes on a valid TIMEOUT, then a single unbound byte. No real engine."""
import sys, json, tempfile, tarfile, shutil
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,'scripts')
import test_coating_mpm_stage3b0_r3 as T
D=T._drv()
assert not shutil.which('sbatch') and not shutil.which('squeue')
j=T._V28_LAUNCH
aid=D.spec_by_tag()['R7']['arm_id']
assert D.spec_by_tag()['R7']['seed']!=404
def pack(out, partial):
    dest=out.parent/('partial.tgz' if partial else 'formal.tgz')
    rc,line=D.make_bundle(out_dir=out,run_dir=out.parent,dest=dest,partial=partial,extra_paths=[],deny_tokens=[])
    if rc==0 and partial:
        with tarfile.open(dest) as tf:
            for file in [rr,note]:
                assert tf.extractfile(file.relative_to(out).as_posix()).read()==file.read_bytes()
    return rc
def cmd(out,*args): return T._v28_cli(D,*args,'--out',str(out))
for env in [D.env_record(), T._V2_OLD_ENV]:
    for edit in [False,True]:
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/'out'
            T._v2_write(D,out,{**T._v28_done(D,[t for t in T.TAGS if t!='R7'],env=env),**T._v28_cut(D,['R7'],env=env)})
            (out/D.ACCOUNTING_NAME).write_text(j+' TIMEOUT\n')
            d=out/aid/'attempt_1'
            rr=d/D.RUN_RECORD_NAME
            note=D.record_hashes_path(d)
            old=note.read_bytes()
            if edit:
                rr.write_bytes(rr.read_bytes()+b' ')
            assert old==note.read_bytes()
            D.make_summary(out,wall_s=0)
            e=cmd(out,'--evaluate-only')
            print('old',env==T._V2_OLD_ENV,'edited',edit,'eval',e[0],json.loads(e[1])['verdict'],D.resolve_suite(D.load_out(out),accounting=D.load_accounting(out))['per_arm'][aid]['class'],
                  'verify',cmd(out,'--verify-out')[0],'rerun',cmd(out,'--rerun-check','--arm',aid)[0],
                  'envcheck',cmd(out,'--env-change-check')[0],'formal',pack(out,False),'partial+bytes',pack(out,True))
            with T._v27_arm(D,job='701234'):
                rc=cmd(out,'--run','--workers','1','--arms',aid,'--attempt','2')[0]
            print('guard',rc,'new receipt',(out/aid/'attempt_2'/D.RECEIPT_NAME).exists())
            if not edit and env!=T._V2_OLD_ENV:
                print('complete',T._v28_verdict(D,out),cmd(out,'--verify-out')[0],pack(out,False))
                rr.write_bytes(rr.read_bytes()+b' ')
                print('edited older',T._v28_verdict(D,out),cmd(out,'--verify-out')[0],pack(out,False))
print('writer raw-key boundary: synthetic metadata before writing, no disk edits')
for x in ('OpenBLAS','Open BLAS','Open\nBLAS'):
    data={'Build Dependencies':{'blas':{'name':x,'version':'0.3.25'}}}
    with patch.object(D.np,'show_config',return_value=data):
        env=D.env_record()
    key=D.env_key(env)
    older=T._V2_OLD_ENV
    old=D.software_key(D.env_key(older))
    new=D.software_key(key)
    with tempfile.TemporaryDirectory() as td:
        out=Path(td)/'out'
        T._v2_write(D,out,T._v28_cut(D,T.TAGS,env=env))
        inp=D.load_out(out)
        print(repr(x),'as written',repr(inp[aid][0]['run_record']['env_key']['blas_name']),
              'hash faults',D._record_faults(inp[aid][0]),'change problems',D.software_key_change_problems(new,old),
              'eligible',D.env_change_allowed_now(inp,accounting={j:'TIMEOUT'},current_key=D.env_key(older))['allowed'])
print('changed reason only after an environment change; notes untouched')
with tempfile.TemporaryDirectory() as td:
    out=Path(td)/'out'
    suite=T._v28_cut(D,T.TAGS,env=T._V2_OLD_ENV)
    for tag in suite:
        suite[tag].append(T._v24_new(D,tag,env=D.env_record()))
    T._v2_write(D,out,suite)
    (out/D.ACCOUNTING_NAME).write_text(j+' TIMEOUT\n')
    d=out/aid/'attempt_2'
    p=d/D.RUN_RECORD_NAME
    data=json.loads(p.read_bytes())
    print('original',T._v28_verdict(D,out))
    for token in ['[]','1e400']:
        data['env_change_reason']='fault_token'
        p.write_text(json.dumps(data).replace('"fault_token"',token)+'\n')
        print(token,D._record_faults(D.load_out(out)[aid][-1]))
        for op in ['--evaluate-only','--verify-out','--rerun-check','--env-change-check']:
            try:
                rc,txt=cmd(out,op,*(['--arm',aid] if op=='--rerun-check' else []))
                print(op,rc,json.loads(txt)['verdict'] if op=='--evaluate-only' else '-')
            except Exception as exc:
                print(op,type(exc).__name__)
print('earlier STARTED record, no receipt, accounting COMPLETED')
with tempfile.TemporaryDirectory() as td:
    out=Path(td)/'out'
    T._v2_write(D,out,T._v28_cut(D,['R7'],env=D.env_record()))
    inp=D.load_out(out)
    acc={j:'COMPLETED'}
    result=D.resolve_suite(inp,accounting=acc)['per_arm'][aid]
    decision=D.rerun_allowed(inp,aid,accounting=acc,pin='0'*64)
    print(result['class'],result.get('next_action'),result.get('pin_verified'),decision.get('allowed'),decision.get('reason'))
