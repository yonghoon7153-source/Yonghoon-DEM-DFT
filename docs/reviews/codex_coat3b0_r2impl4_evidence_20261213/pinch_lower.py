"""Usage: python -B pinch_lower.py TREE. Synthetic fixtures only, engine calls blocked."""
from pathlib import Path
import sys
# Use the exact previous fixture, CLI drive, and denied engine and child stubs.
src=Path(sys.argv[1])/'docs/reviews/codex_coat3b0_r2impl3_evidence_20261213/sparse.py'
exec(src.read_text(encoding='utf8').split('ps=[0.]*steps')[0])
out=[]
for k,peak,other in [(1,.5,.8*.5*dt/W),(625,1.,.4)]:
    for key,rec in suite.items():
        p0=r.build_stage3b_r2_phases(spec[key]['dt_eff'])[0]
        rec.update(I_pinch=p0[1]*p0[2]*other,P_bar_W=other,P_bar_W_half=other,P_bar_W_double=other)
        rec['blade_projection_diag']['PINCH'].update(n_jbn_positive=p0[1],max_jbn=p0[2]*scale*other)
    ps=[0.]*steps
    ps[steps//2:steps//2+k]=[peak]*k
    a=fresh()
    a['blade_projection_diag']['PINCH'].update(n_jbn_positive=k,max_jbn=peak*dt*scale)
    a['I_pinch']=math.fsum(p*dt for p in ps)
    widths={'P_bar_W':W,'P_bar_W_half':W*.5,'P_bar_W_double':W*2}
    for name,width in widths.items():
        a[name]=r.s3b.s2c._exact_pinch_window_stats(dts,ps,width)['max_p_blade_window_mean_over_sy']
        assert math.isclose(a[name]*width,a['I_pinch'],rel_tol=1e-11)
    row=dict(k=k,peak=peak,dt=dt,W=W,steps=steps,scale=scale,arm=arm,other_arms_constant=other,I_pinch=a['I_pinch'],true_windows={name:a[name] for name in widths},modified_only={'P_bar_W':other},lower_bound=a['P_bar_W_half']/2,lower_bound_from_2W=a['P_bar_W_double'])
    with tempfile.TemporaryDirectory() as tmp,contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()),patch.object(r,'run_stage3b_r2_cluster_arm',side_effect=AssertionError) as solver:
        base=Path(tmp)
        for key,rec in suite.items():write(base/key/'arm_receipt.json',rec)
        row['baseline']=run(a,'true_windows')
        a['P_bar_W']=other
        row['altered']=run(a,'impossible_smaller_W')
        assert solver.call_count==0
        row['production_calls']=solver.call_count
    out.append(row)
Path('pinch_lower.json').write_bytes((json.dumps(out,indent=2,allow_nan=False)+'\n').encode())
print(json.dumps(out,indent=2))
