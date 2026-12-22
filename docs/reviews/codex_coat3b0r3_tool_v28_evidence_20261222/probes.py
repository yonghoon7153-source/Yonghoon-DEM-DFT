"""Pinned synthetic records only. No engine or scheduler."""
import sys, os, json, errno, tarfile, time, subprocess, shutil
from unittest import mock
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
import unicodedata
sys.path.insert(0, 'scripts')
import test_coating_mpm_stage3b0_r3 as T
D = T._drv()
S = D.spec_by_tag()
a, b = [S[t]['arm_id'] for t in ('R8','R7')]
j = T._V28_LAUNCH
assert not shutil.which('sbatch') and not shutil.which('squeue')
assert all(S[t]['seed'] != 404 for t in ['R7','R8'])
print('Python NumPy Unicode', sys.version.split()[0], np.__version__, unicodedata.unidata_version)
def describe(out, arm, acc):
    data = D.load_out(out)
    s = D.resolve_suite(data, accounting=acc)['per_arm'][arm]
    ask = D.rerun_allowed(data, arm, accounting=acc)
    return (s['class'], ask['allowed'], ask.get('next_attempt'), ask.get('reason'))
def cli(out, arm):
    rc, txt = T._v28_cli(D, '--rerun-check','--out',str(out),'--arm',arm)
    return rc, txt.split(' guide=')[0].strip()[:100]
def trial(root,suite):
    sl, run, out, env = T._v28_folder(D,root,suite)
    sl.over(j,'TIMEOUT')
    assert Path(shutil.which("sbatch",path=env["PATH"])).parent == sl.fake.bin
    return sl, run, out, env
print('A. only a peer run record changes, not its note')
with TemporaryDirectory() as td:
    out = Path(td)/'out'
    T._v2_write(D,out,T._v28_cut(D,['R8'],env=D.env_record(),job='901111'))
    acc = {'901111':'RUNNING','901112':'COMPLETED'}
    (out/D.ACCOUNTING_NAME).write_text('901111 RUNNING\n901112 COMPLETED\n')
    print('before',cli(out,b))
    d=out/a/'attempt_1'
    rr=d/D.RUN_RECORD_NAME
    note=D.record_hashes_path(d).read_bytes()
    assert rr.read_bytes().count(b'901111')==1
    rr.write_bytes(rr.read_bytes().replace(b'901111',b'901112'))
    print('after',cli(out,b),'peer',describe(out,a,acc),'same note',note==D.record_hashes_path(d).read_bytes())
    with T._v27_arm(D,job='901113'):
        rc=D.main(['--run','--out',str(out),'--workers','1','--attempt','1','--arms',b])
    print('run',rc,'R7 receipt', (out/b/'attempt_1'/D.RECEIPT_NAME).exists())
with TemporaryDirectory() as td:
    sl,run,out,env=trial(Path(td),T._v28_cut(D,['R8'],env=T._V2_OLD_ENV))
    cmd=('rerun','--arm',b,*T._V28_GO)
    before=T._rsh(env,*cmd)
    print('runner before',before.returncode,'env refusal','FIRST_RUN_ENV_DIFFERS' in before.stdout+before.stderr,'submitted',len(sl.submitted()))
    d=out/a/'attempt_1'
    rr=d/D.RUN_RECORD_NAME
    note=D.record_hashes_path(d).read_bytes()
    rec=json.loads(rr.read_bytes())
    assert rec['env_key'] != D.env_key(D.env_record())
    rec['env_key']=D.env_key(D.env_record())
    rr.write_text(json.dumps(rec)+'\n')
    result=T._rsh(env,*cmd)
    print('runner after',result.returncode,'submitted',len(sl.submitted()),'same note',note==D.record_hashes_path(d).read_bytes(), 'peer',describe(out,a,{j:'TIMEOUT'}))
    if sl.submitted():
        rc,msg=T._v28_job(D,sl,sl.submitted()[0])
        print('runner job rc',rc,'R7 receipt',(out/b/'attempt_1'/D.RECEIPT_NAME).exists())
print('B. abrupt stop after mkdir and before STARTED')
for empty in (False,True):
    with TemporaryDirectory() as td:
        root=Path(td)
        out=root/'out'
        suite=T._v28_done(D,[t for t in T.TAGS if t!='R8'])
        suite.update(T._v28_cut(D,['R8'],env=D.env_record()))
        T._v2_write(D,out,suite)
        (out/D.ACCOUNTING_NAME).write_text(j+' TIMEOUT\n')
        if empty:
            with T._v27_arm(D),mock.patch.object(D.AttemptWriter,'write',side_effect=SystemExit(67)):
                try:
                    D._run_one_worker((S['R8'],str(out),2,None,{j:'TIMEOUT'}))
                except SystemExit as e:
                    assert e.code==67
            assert list((out/a/'attempt_2').iterdir())==[]
        dest=root/'part.tgz'
        print('empty',empty,'source',describe(out,a,{j:'TIMEOUT'}),cli(out,a))
        rc,said=D.make_bundle(out_dir=out,run_dir=root,dest=dest,partial=True,extra_paths=[],deny_tokens=[])
        print('bundle',rc,said.split(' sha256=')[0])
        if not rc:
            back=root/'back'
            with tarfile.open(dest) as arc:
                arc.extractall(back,filter='data')
            print('restored',describe(back,a,{j:'TIMEOUT'}),cli(back,a),'attempt_2',(back/a/'attempt_2').exists())
            if empty:
                for name, folder in [('source',out),('restored',back)]:
                    with T._v27_arm(D,job='701122'):
                        rc=D.main(['--run','--out',str(folder),'--workers','1','--attempt','2','--arms',a])
                    print(name,'stand-in retry rc',rc,'verdict',T._v28_verdict(D,folder))
print('D. overlapping reruns, hold the first fake reply')
with TemporaryDirectory() as td:
    root=Path(td)
    sl, run, out, env=trial(root,{**T._v28_done(D,[t for t in T.TAGS if t!='R7']), **T._v28_cut(D,['R7'],env=D.env_record())})
    cmd=('rerun','--arm',b,*T._V28_GO)
    exe=sl.fake.bin/'sbatch'
    with exe.open('a') as f:
        f.write(f'\nif [ "$n" = 700001 ]; then touch "{root}/ready"; for i in $(seq 1 200); do [ -f "{root}/release" ] && break; sleep .1; done; fi\nexit 0\n')
    p=subprocess.Popen(['bash',str(T.RUNNER),*cmd],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        for i in range(150):
            if (root/'ready').exists() or p.poll() is not None: break
            time.sleep(.1)
        assert (root/'ready').exists()
        sl.queued('700001')
        two=T._rsh(env,*cmd)
    finally:
        (root/'release').touch()
        p.communicate(timeout=30)
    print('rc',p.returncode,two.returncode,'submitted',len(sl.submitted()),'same arm attempt', [b in sl.script(k) and '--attempt 2' in sl.script(k) for k in sl.submitted()])
    assert len(sl.submitted())==2
    print('C. use both scripts, different processes. Interrupt outer reserve fsync after inner completes.')
    for code in (None,errno.ENOSPC):
        case=root/('case'+str(code))
        trial_out=case/'out'
        shutil.copytree(out,trial_out)
        other=trial_out/b/'attempt_2'
        for k in sl.submitted():
            template=sl.d/('script_'+k)
            if code is None:
                template.with_suffix('.orig').write_bytes(template.read_bytes())
            # The same submitted argv with an independent copy of the input folder for each trial.
            template.write_text(template.with_suffix('.orig').read_text().replace(str(out),str(trial_out)))
        real, seen=os.fsync,[]
        def hook(fd):
            if not seen and 'attempt_2.reserve' in os.readlink('/proc/self/fd/'+str(fd)):
                seen.append(True)
                def inner():
                    with mock.patch.object(os,'fsync',real):
                        return T._v28_job(D,sl,'700002')[0]
                sys.stdout.flush()
                seen.append(T._v27_child(inner))
                seen.append(T._v28_verdict(D,trial_out))
                assert (other/D.RECEIPT_NAME).is_file()
                assert D.record_hashes_path(other).is_file()
                if code:
                    raise OSError(code,'injected')
            return real(fd)
        with mock.patch.object(os,'fsync',hook):
            rc,txt=T._v28_job(D,sl,'700001')
        print('errno',code,'inner rc/verdict',seen[1:],'outer rc',rc,'receipt',(other/D.RECEIPT_NAME).exists(),'note',D.record_hashes_path(other).exists(),'end',T._v28_verdict(D,trial_out),cli(trial_out,b))
print('E. malformed note only')
with TemporaryDirectory() as td:
    out=Path(td)/'out'
    T._v2_write(D,out,T._v28_done(D,['R8']))
    path=D.record_hashes_path(out/a/'attempt_1')
    x=json.loads(path.read_bytes())
    x['schema']='badvalue'
    path.write_text(json.dumps(x).replace('"badvalue"','1e400'))
    for op in ['--evaluate-only','--verify-out','--rerun-check','--bundle-partial']:
        try:
            if op=='--bundle-partial':
                rc=D.make_bundle(out_dir=out,run_dir=Path(td),dest=Path(td)/'p.tgz',partial=True,extra_paths=[],deny_tokens=[])[0]
            else:
                rc=T._v28_cli(D,op,'--out',str(out),*(['--arm',a] if op=='--rerun-check' else []))[0]
            print(op,rc)
        except Exception as exc:
            print(op,type(exc).__name__,str(exc)[:70])
