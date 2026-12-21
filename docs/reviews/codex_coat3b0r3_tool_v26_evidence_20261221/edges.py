"""Mock runner status, exception and retry boundary checks. No queue or arm run."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys, json, contextlib, io
from scripts import test_coating_mpm_stage3b0_r3 as t
d = t._drv()
print(sys.version.split()[0])
with TemporaryDirectory() as td:
    root = Path(td)
    fake=t._FakeSlurm(root)
    run=root/'run'
    run.mkdir()
    (run/'.s3r3_stage_marker').write_text(t.REGISTRATION+'\n')
    env=t._renv(root,fake,run)
    jid='999123'
    (run/'jobid.txt').write_text(jid+'\n')
    fake.set('jrc','1')
    spec=d.spec_by_tag()['R1']
    rr=t.run_record(d,'R1',cause='STARTED',job_id=jid)
    out=run/'out'
    arm=out/spec['arm_id']/'attempt_1'
    arm.mkdir(parents=True)
    (arm/d.RUN_RECORD_NAME).write_text(json.dumps(rr))
    for token,rc in [('TIMEOUT2|',0),('TIMEOUT|',0),('TIMEOUT2|',0),('TIMEOUT|',1),('RUNNING',0)]:
        if token=='RUNNING':
            fake.set('jrc','0')
            fake.set('state','RUNNING')
        t._mkexe(fake.bin/'sacct',f'echo "{token}"\nexit {rc}\n')
        p=t._rsh(env,'status')
        mark=next((w for w in p.stdout.split() if w.startswith('state=')),None)
        acc=d.load_accounting(out)
        cls=d.classify_attempt(None,rr,spec,accounting=acc)
        allow=d.rerun_allowed(d.load_out(out),spec['arm_id'],accounting=acc)
        buf=io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc2=d.main(['--rerun-check','--out',str(out),'--arm',spec['arm_id']])
        print('rerun check',rc2,buf.getvalue().split()[0])
        print('status', token,rc,mark,acc.get(jid),cls['class'],allow['allowed'],'mock calls',fake.calls())

def stop(*a,**kw):
    raise d.TerminationSignal('SIGTERM')
test=t.TestR3V04PostLoop()
_, r=test._run(stop)
o=r['observer']
def direct():
    rr=d.build_run_record(r['arm_id'],attempt=1,cause=d.cause_from_status(r['status']),
                          env_key=d.env_key(r['env']),exception=r['exception'],input_pin=d.code_pin())
    s=d.classify_attempt(r,rr,None,check_identity=False)
    return (s['class'],s.get('tech_reasons_tool'))
print('actual mocked PRE_STEP',r['exception']['timing'],o['real_projection_calls'],
      o['extra_observation_calls'],o['calls_by_phase'],direct())
o.pop('real_projection_calls')
print('omit real counter',direct())
for ex in ('missing','empty','valid'):
    a=t._v25_kx()
    if ex=='missing':
        del a['message']
    elif ex=='empty':
        a['message']=''
    b=t._v25_r7(d,[t._v26_exc_att(d,a,i,calls=t._R7_R5) for i in (1,2)])
    print(ex,'message',b['att'][0]['class'],b['verdict'],b['verify_rc'])
for kw in ({'python_version':'\uff13.10.20'}, {'python_version':'.'}, {}):
    env=t._v26_env(t._V2_OLD_ENV,**kw)
    b=t._v21_suite(d,{tag:[t._v2_att(d,tag,1,env=env)] for tag in t.TAGS})
    print(ascii(kw), 'uniform first suite', b['verdict'], b['verify_rc'])
    b=t._v21_suite(d,{tag:([t._v2_nan_load(d,tag,i,env=env) for i in (1,2)]
                           if tag=='R7' else [t._v2_att(d,tag,1,env=env)]) for tag in t.TAGS})
    print(ascii(kw),'same NaN twice',b['per_arm']['R7']['class'],b['verdict'],b['verify_rc'])
