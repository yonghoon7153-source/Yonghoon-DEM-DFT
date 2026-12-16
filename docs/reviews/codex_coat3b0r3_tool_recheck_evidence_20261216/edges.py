"""Independent boundary oracles. No engine is run."""
import sys, itertools, json, tempfile, math
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts'))
import test_coating_mpm_stage3b0_r3 as t
d=t._drv()

# Registration 4-1, 4-2. Read measured costs and dt bits directly.
arms=d.arm_specs()
ms={}
for a in t.C0_RETURN.glob("C0D_D*/diag_receipt.json"):
    ms[a.parent.name.split('_')[1]]=json.loads(a.read_bytes())['ms_per_step']
assert ms==d.C0_ARM_MS
db=json.loads((t.C0_RETURN/'c0d_dry_bench.json').read_bytes())
base={n:db["probe"+str(n)]["ms_per_step"] for n in (36,48)}
assert base==d.C0_PROBE_MS
def probe(grid,dt):
    return dict(cells=grid,steps_done=200,elapsed_s=0.2*dt,ms_per_step=dt,I_pinch=1e-4,peak_rss_gb=.2,
                machine={'cpu_model':'synthetic','os_cpu_count':16},status='COMPLETE',observer_consistent=True)
def forecast(p36,p48):
    return d.prelaunch_rule(probe(36,p36),probe(48,p48),workers=9,slurm_mem_gb=32,steps=200)
out=forecast(base[36],base[48])
for i,sp in enumerate(arms):
    tag=sp['tag']
    aid,c,seed,nu,n,c0=t.REG_ARMS[tag]
    assert (sp['arm_id'],sp['cells'],sp['seed'],sp['nu_exact'],sp['planned_steps'])==(aid,c,seed,str(nu),n)
    assert sp['dt'].hex()==t._c0_receipt(c0)['arm']['dt_hex']
    rate=[max(ms['D0'],ms['D5']),ms['D6'],ms['D7'],ms['D1'],ms['D2'],ms['D3'],ms['D7'],ms['D7'],ms['D4']][i]
    h=rate*n/3600000
    assert math.isclose(h,out["pred_hours"][aid],rel_tol=1e-15)
    cap=35.75/1.5/h*base[48 if i==8 else 36]
    print(tag,c,seed,n,sp['dt'].hex(),round(h,8),round(cap,9))
print("plan",sum(s['planned_steps'] for s in arms),"short test_51 schedule only; s404 arm count",sum(s['seed']==404 for s in arms))
for a,b in [(base[36],base[48]),(356.57,531.98),(356.6,base[48]),(base[36],532.)]:
    pr=forecast(a,b)
    print("forecast",a,b,pr["decision"],pr['time_ok'],pr['mem_ok'])
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"probe.json"
    for key,value in [('probe_seed',202),('probe_seed',404),('registration','different'),('decision','LAUNCH_BLOCKED')]:
        p.write_text(json.dumps({**out,key:value}))
        print("read_probe",key,value,d.read_probe(p))
# LA a, b and the old and new test_07 examples.
for x,y in [(1e-16,1e-32),(2.**-70,1.e-16*2.**-70)]:
    print("right left",(x+(y+y)).hex(),((x+y)+y).hex())
E=3.166725394818511e-5
assert E==d.SEVEN_U_REF
for m in [0.,1e-5,1e-3]:
    limit=1.e-12*max(m,E)
    for x in [math.nextafter(limit,0),limit,math.nextafter(limit,math.inf)]:
        a=d.la_a_check(dict(sum_pos_se_se=0.,sum_pos_st1=0.,sum_pos_blade=x,sum_pos_st2=0.,
                            sum_pos_subproj=x,max_w_b=m))
        assert a['class']==('FAIL' if x>limit else 'OK') and d.la_b_violation(x,-m,E)==(x>limit)
print("LA limits matched 9/9 each")
# Compare normal and tiny magnitudes, signs, exact/adjacent thresholds.
tested=0
for scale,r,a,b in itertools.product([2.**-200,1.,2.**200],[.843,1.677],
                                    [-.151,-.15,-.085,-.04,-.02,0.,.02,.04,.085,.15,.151],
                                    [-.050001,-.05,-.04999,-.02,0.,.02,.04999,.05,.050001]):
    x,y,z=(1.+b+a)*scale,(1.+b)*scale,scale
    p,q=y-x,z-y
    expected=(abs(q)<=.05*z and ((max(abs(p),abs(q))<=.02*z) or
              (p*q>0 and abs(p)/abs(q)>=r and abs(p)/z<=.15)))
    actual=d.eval_ladder(x,y,z,r_min=r)['pass']
    assert actual==expected,(x,y,z,r)
    tested+=1
print("GC grid matched",tested)
for x in [math.nextafter(1.05+1.e-12,0.),1.05+1.e-12,math.nextafter(1.05+1.e-12,2.)]:
    p=d.eval_time_pair(x,1.)
    assert p["pass"]==(abs(x-1.)<=.05+1.e-12)
    print("time",x.hex(),p['pass'])
print("nonfinite_then_zero",d.eval_time_pair(math.nan,0.))
print("finite_zero",d.eval_time_pair(1.,0.))
print("S10",d.eval_ladder(1.10332,1.03332,1.,r_min=1.677,ga_frac=.05/1.5)['pass'])
