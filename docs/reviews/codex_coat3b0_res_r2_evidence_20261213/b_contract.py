"""R5 / R6 arithmetic and static contract checks. No time integration or production calls.
Usage: python -B b_contract.py iso
"""
import ast, hashlib, json, math, sys
from pathlib import Path
import numpy as np
repo=Path(sys.argv[1])
p3a=repo/"scripts/coating_mpm_stage3a.py"
p3b=repo/"scripts/coating_mpm_stage3b.py"
draft=(repo/"docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md").read_text(encoding="utf8")
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(p3a)=="4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2"
assert digest(p3b)=="b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31"
s=p3a.read_text(encoding='utf8')
src3b=p3b.read_text(encoding='utf8')
# Extract only the two signed, pinned arithmetic helpers, without importing any engine.
cut={k:ast.get_source_segment(s, next(n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name==k))
     for k in ("compute_lc_jn","evaluate_gc_ladder_posthoc")}
ns={"np":np, "math":math, "Any":object, "GC_SAT_INTEGRAL_POSTHOC":.02, "GC_R_GRID":(.843,1.947)}
for definition in cut.values():exec(definition,ns)
assert 'GC_SAT_INTEGRAL_POSTHOC = 0.020' in s and 'GC_R_GRID = (0.843, 1.947)' in s
assert all(tok in src3b for tok in (
    'dwell_end_lc_jn_per_disk[d_orig] = float(cm.compute_lc_jn(xy[fm_d], jn_d, am.x, cm.R_AM))',
    'lc_jn_total = float(sum(lc_jn_per_disk))', 'abs(sim_t - T_TOTAL_STAGE3B) > TIME_STEP_FP_TOL',
    'for pname_b, n_ph_b, dt_ph_b, _, _ in build_stage3b_phases(float(sp["dt_eff"])):',
    'p_dwell = float(np.mean(dwell_ps)) if dwell_ps else None'))
assert all(c in draft for c in ('posthoc_amendment: true','G3B0-R2-C1','I_pinch_collapse_diag','L_c_jn_per_disk[d] > 0.0','L_c_jn_total > 0.0','n_pinched_dwell_end ≥ 1'))
out={"scope":"scalar_and_single_node_fixtures_only","numpy":np.__version__}
lc=ns['compute_lc_jn']
am=np.array([.5,.22])
radius=.18
j=1.e-8
def raw(g,mask):
    xy=np.array(mask,dtype=float)/g
    return lc(xy,np.full(len(mask),j),am,radius)
def contact(lengths,elastic,wad,theta):
    assert len(lengths)==len(elastic)==7 and all(math.isfinite(n) and n>=0 for n in lengths+elastic)
    ids=[i for i,a in enumerate(lengths) if a>0]
    den=sum(elastic[i] for i in ids); tot=sum(lengths)
    return dict(ids=ids,denominator=den,total=tot, W_Lambda_jn=wad*tot/den if den>0 else None,
                W_Lambda_theta=wad*theta/den if den>0 else None,positive_contact_gate=tot>0 and len(ids)>=1)
cases={}
for g,u,v in ((300,151,119),(400,203,159),(600,307,239)):
    pts=[(u,v)]
    val=raw(g,pts)
    xy=np.array(pts,dtype=float)/g
    diff=xy[0]-am
    gap=math.hypot(*diff)-radius
    assert -1.0/g < gap < 0
    arc=float(radius*np.arctan2(diff[0:1],diff[1:2])[0])
    weighted=(j*arc)/j
    # One angular support has exactly zero population variance for any positive weight.
    # Compare this identity with the nonzero floating-point residue going into the r2 gate.
    cases[g]=dict(node=[u,v],grid=g,jn=j,s=arc,s_weighted_mean=weighted,node_gap=gap,
                  exact_continuous_length=0,observed_length=val,nonzero=val>0)
out['single_node']=cases
# One positive point can flip membership and can contaminate a mixed-contact denominator.
assert any(c["nonzero"] for c in cases.values())
g=next(g for g,c in cases.items() if c['nonzero'])
eps=cases[g]["observed_length"]
u,v=cases[g]["node"]
real=raw(g,[(u,v),(u+1,v)])
el=[3.e-6,1.e-6]+[0.0]*5
assert real>0
tests={
   "single_point_exact":contact([0.0]*7,el,0.,0.),
   "single_point_pinned":contact([eps]+[0.]*6,el,0.,0.),
   "zero_energy":contact([real]+[0.]*6,[0.]*7,1.e-5,.01),
   "multi_node_w0":contact([real]+[0.]*6,el,0.,.01),
   "mixed_exact":contact([0.,real]+[0.]*5,el,7.2e-6,real),
   "mixed_pinned":contact([eps,real]+[0.]*5,el,7.2e-6,real),
}
assert not tests['single_point_exact']['positive_contact_gate'] and tests['single_point_pinned']['positive_contact_gate']
assert tests['zero_energy']['W_Lambda_theta'] is None and tests['multi_node_w0']['W_Lambda_jn']==0.
out["subset_boundary"]={"grid":g,"cases":tests,"mixed_exact_over_pinned_theta":tests["mixed_exact"]["W_Lambda_theta"]/tests["mixed_pinned"]["W_Lambda_theta"]}
# Seven equal, strictly positive pressure fixtures. Isolate only the C gate, not an actual arm or result.
def positive(x):
    return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) and x>0
def pass_pair(base,half):
    return bool(positive(half) and positive(base) and abs(half-base)/half<=.05+1e-12)
def sweep(p):
    return pass_pair(p[2],p[5]) and pass_pair(p[3],p[4]) and ns["evaluate_gc_ladder_posthoc"](*p[:3])["pass"]
def cgate(pb,pd,imp,lcvals):
    # Synthetic W/2 and 2W windows are identical to W; n_pinched is one iff length is positive.
    return bool(all(positive(q) for q in pb+pd+lcvals) and all(math.isfinite(v) and v>=0 for v in imp)
        and sweep(pb) and sweep(pd))
one=[1.]*7
imp=[1.,1.,1.,1.,1.,1.,1.]
imp[2]=1.3
p=[1.,1.,1.,1.,1.,1.,1.]
fixture_eps=one.copy();fixture_eps[0]=eps
fixture_correct=fixture_eps.copy();fixture_correct[0]=0.
rows=[json.loads(f.read_bytes()) for f in sorted((repo/'docs/data/coating_stage3b0_20261213').glob('S3B*/arm_receipt.json'))]
assert len(rows)==7
dv=[r["P_dwell"] for r in rows]
assert dv==[0.]*7
gate={
    'old_gc_zero_only':ns['evaluate_gc_ladder_posthoc'](0,0,0)['pass'],
    'v3_pressure_rejects_actual_dwell':not all(map(positive,dv)),
    'all_constant_except_impulse_30pct':cgate(p,p,imp,one),
    'one_arm_single_node_floating':cgate(p,p,imp,fixture_eps),
    'one_arm_single_node_exact':cgate(p,p,imp,fixture_correct),
    'negative_impulse':cgate(p,p,[-1.]+imp[1:],one),
    'pair_0p05':pass_pair(1.05,1.),
    'pair_0p050001':pass_pair(1.050001,1.),
    'zero_P_bar_W':cgate([0.]+p[1:],p,imp,one),
    'zero_P_dwell':cgate(p,dv,imp,one),
    'zero_L':cgate(p,p,imp,[0.]*7),
}
assert [k for k,v in gate.items() if v]==['old_gc_zero_only','v3_pressure_rejects_actual_dwell','all_constant_except_impulse_30pct','one_arm_single_node_floating','pair_0p05']
out["synthetic_C_only"]=gate
# Terminal checks on two pressure proxies. A positive mean is not a statement of sustained force.
out["dwell_mean_example"]={"last_half_p":[2.,0.],"mean":1.,"last":0.}
# Cross-check the corrections independently from preserved work terms.
source=json.loads((repo/'docs/reviews/codex_coat3b_impl4_evidence_20261211/opening4.json').read_bytes())
proof={}
for k in ("1","2","4"):
    r=source[k]
    terms=r['decomp_pct_E_minus_left']
    left=100*(r['opening_ref']-r['work_v22_left'])/r['opening_ref']
    total=math.fsum([terms[x]['secant'] for x in ('rising_without_damage','softening_or_rupture','unloading')]+[terms['geometry'],terms['kink']])
    scalar_vector=-terms['kink']-r['signed_pct_trap']
    assert abs(total-left)<1.e-10 and abs(scalar_vector-r['pct_scalar_minus_vector_traps_direct'])<1.e-10
    tag1=f'{scalar_vector:+.9f}%'.replace('-','−')
    tag2=f'{total:+.6f}%'
    assert tag1 in draft and tag2 in draft and tag2.replace('+','−') in draft
    proof[r['steps']]=dict(scalar_minus_vector_pct=tag1,ref_minus_left_pct=tag2)
out['old_I4_D01_D02']=proof
print(json.dumps(out,ensure_ascii=True,allow_nan=False,sort_keys=True,indent=2))
