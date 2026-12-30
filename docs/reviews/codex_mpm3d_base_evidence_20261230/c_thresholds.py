"""Follow-up. The exact threshold and the final recommendation, not just the intermediate number.
DEVELOPMENT_DATA_ONLY, physics_result false. All data are synthetic.
"""
import tempfile,sys,subprocess,json
from pathlib import Path
from c_cli import fixture,r,comp,make,grade,p
print('Only artificial frames. Repeated decimal strings known before averaging.')
for val in ('.916', '.919999999999', '.92', '.920000000001', '.93'):
    d=make((val,)*3,spread='.016')
    text=grade(d)
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'fixture.tgz'
        fixture(d,path)
        run=subprocess.run([sys.executable,'-B','scripts/suyoung_3d_stage4_judge.py',str(path),'--save',tmp],
                           capture_output=True)
        assert run.returncode in (0,1),run.stderr
        result=json.loads((Path(tmp)/'judge_stage4.json').read_bytes())
        assert len(result['readings'])==14
        print(val,'RMS text',text['rms'],'expected',text['result'],'judge RMS',repr(result['scatter']['share']),
              'actual',result['ending'],'rc',run.returncode,'next',result['next'][0])
print('Discreteness controls around exactly .016, no averages.')
for val in ('.01599999','.016','.01600001'):
    d=make(('.92',)*3,spread=val)
    print(val,'text',grade(d)['result'],'direct',comp.grade(d)[1]['ending'])
print('SE condition only')
x=comp.other['rule_yes_se']
w=comp.grade(x)[1]
print(x['base'],grade(x)['se'],'vs',w['se_told'],w['se'])
print("Tied worst pairs, share=.90,.94,.94, supported by one or sixteen grains.")
for a,b in [(1,16),(16,1)]:
    seen=comp.translate(make(('.90','.94','.94')))
    for seed in ('s101','s202'):
        for n,m in [(12,a),(14,b)]:
            q=seen[seed+'_c'+str(n)]
            q['grains']=[.90/16+(.04/m if i<m else 0) for i in range(16)]
            assert abs(sum(q['grains'])-q['share'])<1.e-12
    w=r.walk(p,seen)
    print('supports',a,b,'actual',w['ending'],'N_eff 8-12/8-14',
          [w['pairs']['s101'][key]['grains'] for key in ('8-12','8-14')],w['next'])
print('N_eff=5 exactly for five equal nonzero changes even after any normalization')
for i in range(15000,40001):
    delta=i/1.e6/5.
    x=[.90/16]*16
    y=[v+(delta if j<5 else 0.) for j,v in enumerate(x)]
    n=r.few_or_many(x,y)[0]
    if n>5:
        print('equal differences',delta,'actual',repr(n),'many?',n>5)
        break
