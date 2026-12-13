"""V2. Frozen helper on seven copied ledgers and five standalone schedule fixtures only."""
import hashlib,sys,inspect,json,math,re
from pathlib import Path
p=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(p/'scripts'))
for name,h in [('a','4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2'),
               ('b','b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31')]:
    assert hashlib.sha256((p/f'scripts/coating_mpm_stage3{name}.py').read_bytes()).hexdigest()==h
import coating_mpm_stage3b as b
doc=(p/'docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md').read_text(encoding='utf8')
assert not re.search(r'1(?:\.0)?e[-−]15',doc,re.I)
for t in ['|a − m| ≤ 1e-12 · max(|a|, |m|)','m ± 8e-16','m · (1 + 1e-13)','m · (1 + 2e-12)',
          '_verify_arm_spec_and_ledger_r2','build_stage3b_r2_phases(dt_eff)','T_TOTAL_STAGE3B_R2',
          'TIME_STEP_FP_TOL = 1e-9','y_b_end_snap = Y_B_END_R2 = 0.4400','상호 오입력','_verify_finite_gl']:
    assert t in doc
assert set(['phases','y_blade0','y_b_end_snap']).issubset(inspect.signature(b._run_multifield_7disk_core).parameters)
out={}
sealed=p/'docs/data/coating_stage3b0_20261213'
for path in sorted(sealed.glob('S3B0_*/arm_receipt.json')):
    ls=json.loads(path.read_bytes())['ledger_summary']
    m=max(ls['max_registered_step_identity_rel_residual'],ls['max_registered_cum_identity_rel_residual'])
    f='max_registered_identity_rel_residual'
    assert ls[f]==m
    changes=[('baseline',m),('plus',m+8e-16),('minus',m-8e-16),('small',m*(1+1e-13)),('large',m*(1+2e-12))]
    rows={}
    for name,a in changes:
        bound=1e-12*max(abs(a),abs(m))
        assert 0<=a<=1e-12
        result=b._verify_finite_gl({**ls,f:a})
        assert result['pass']==(abs(a-m)<=bound)==(name in ('baseline','small'))
        if not result['pass']:
            assert result['errors']==['max_registered_identity_rel_residual_inconsistent_with_step_cum']
        rows[name]=dict(a=a,bound=bound,difference=abs(a-m),ok=result['pass'])
    out[path.parent.name]=rows
assert len(out)==7
r4=json.loads((p/'docs/reviews/codex_coat3b0_res_r2_evidence_20261213/b_numbers.json').read_bytes())
T=[(.585-.44)/b.cm.V_B,1.,(.52-.44)/b.cm.V_B,2.]
T_old=b.T_TOTAL_STAGE3B
tol=b.TIME_STEP_FP_TOL
assert tol==1.e-9 and abs(sum(T)-15.772039774)<tol
fixtures={}
def valid(cnt,t,goal,sec):return cnt==goal and abs(t-sec)<=tol
for name,item in r4['schedules'].items():
    dt=item['dt']
    old=b.build_stage3b_phases(dt)
    n0=sum(x[1] for x in old)
    nt=[math.ceil(t/dt) for t in T]
    n=sum(nt)
    assert nt==item['steps'] and n0==item['v23_steps']
    bounds=[]; total=0.; steps=0; tcalc=0.; err=0.
    for times,count,(phase,*_) in zip(T,nt,old):
        q=times/count
        for j in range(1,count+1):
            tcalc+=q
            err=max(err,abs(tcalc-(total+j*q)))
        assert abs(tcalc-(total+count*q))<tol
        assert abs(tcalc-.20*q-(total+count*q))>tol
        bounds.append([phase,steps+1,steps+count,total+q,total+count*q])
        total+=count*q
        steps+=count
    assert math.isclose(err,item['max_fp_error'],abs_tol=1e-15)
    ok=[valid(n,tcalc,n,sum(T)),valid(n0,T_old,n0,T_old),valid(n0,T_old,n,sum(T)),valid(n,tcalc,n0,T_old)]
    assert ok==[True,True,False,False]
    fixtures[name]=dict(legacy_steps=n0,r2_steps=n,bounds=bounds,fp_error=err,own_and_cross=ok)
assert len(fixtures)==5
data=dict(ledger_checks=out,registered_entries=7,mutations=28,valid_legacy_time=T_old,valid_r2_time=sum(T),
          phase_scope="Draft formula only. No r2 executable or production run.",r2_table=fixtures)
Path('v2.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
print('ledgers',len(out),'schedules',len(fixtures),'T',T_old,sum(T))
