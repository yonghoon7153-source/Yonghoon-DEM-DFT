"""Independent arithmetic from the archived C-0 and r2 receipts. No arm is run or rescored."""
from pathlib import Path
import sys, math, json, hashlib
sys.path.insert(0,'scripts')
import coating_mpm_stage3b0_c0_diag as c0
import coating_mpm_stage3b_r2 as r
import coating_mpm_stage3a as a

here = Path(__file__).parent
d = Path('docs/data/coating_stage3b0_c0_diag_20261215/return_412184')
old = Path('docs/data/coating_stage3b0_r2_20261214/return_406840')
get = lambda f: json.loads(f.read_bytes())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
s = get(d/'c0_diag_summary.json')
db = get(d/'c0d_dry_bench.json')
raw = (here/'replay.txt').read_text(encoding='utf8')
first = raw[raw.index('{'):]
result, n = json.JSONDecoder().raw_decode(first)
check, _ = json.JSONDecoder().raw_decode(first[n:].lstrip())
dump = lambda o: json.dumps(o,sort_keys=True,allow_nan=False)
assert len(result)==29 and set(s)-set(result)=={'wall_s','env','code_sha256'}
assert all(dump(s[q])==dump(result[q]) for q in result)
assert check == {'pass':True,'errors':[],'n_expected':8}
assert not s['physics_result'] and s['verdict'] is None
pins = s['code_sha256']['files']
assert len(pins)==16 and all(sha(Path(p))==h for p,h in pins.items())
print('code pins 16/16, fields 29/29, verify',check,'verdict',s['verdict'])
for seed,day in [(303,15),(404,16)]:
    gm=c0.geom_report(seeds=(seed,),cells=(18,24,36,48))
    f=Path('docs/reviews/coating_stage3b0_c0_diag_20261215')/f'geom_s{seed}_202612{day}.json'
    assert (json.dumps(gm,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()==f.read_bytes()
    for z in gm['entries']:
        assert z['registered_grid_rule_pass'] and z['am_center_on_lattice']
    print('geom',seed,sha(f),[(z['grid'],z['min_am_gap_h'],z['min_blade_gap_h'],z['y_top0']) for z in gm['entries']])
files=sorted(d.glob('C0D_D*/diag_receipt.json'))
D=[get(f) for f in files]
A={f.parent.name:get(f) for f in old.glob('S3B0R2_*/arm_receipt.json')}
assert len(D)==8 and len(A)==7
B=A['S3B0R2_C36_MU50_DT36H_S202']
for name in [s['d0_replay']['r2_arm'],B['arm_id']]:
    print('reference',name,sha(old/name/'arm_receipt.json'))
print('reference D7',sha(files[7]))
for key in ['P_bar_W','P_dwell','P_bar_W_half','P_bar_W_double','I_pinch','L_c_jn_corrected_total']:
    assert D[0][key].hex()==A[s['d0_replay']['r2_arm']][key].hex()
assert all(s['d0_replay']['secondary'].values())
print('D0: 6 raw doubles bit equal, secondary fields',len(s['d0_replay']['secondary']))
print('R7 counts, tail, eps',*[B[q] for q in ('n_attached','n_separated','n_domain_exit','per_disk_tail_am_jn_max','bar_theta_react_total_deg')])
print('R8 known prefix',D[7]['pinched_disk_ids_dwell_end'],D[7]['P_bar_W'],D[7]['P_dwell'])
print('R7 h',B['elapsed_s']/3600, 'BLAS metadata fields in D7', list(D[7]['env']['blas_lapack']['blas']))
print('R7 env included', 'env' in B, 'D7 env keys',list(D[7]['env']))
# Arithmetic in original, unrounded units
v=0.017616606585441105
times=[.145/v,1.,.08/v,2.]
assert v==a.V_B
count=lambda dt: [math.ceil(t/dt) for t in times]
print('durations',times,sum(times),'locked total',r.T_TOTAL_STAGE3B_R2)
hours=[]; planned=[]
for j,(i,c,nu,tgt,lo,hi) in enumerate([
    (5,18,.5,52660,.9,1.9),(6,24,.5,70213,3.4,4.),(7,36,.5,105319,7.5,11.7),
    (1,18,.25,105319,1.7,3.7),(2,24,.25,140425,6.9,7.9),(3,36,.25,210635,15.,23.4),
    (7,36,.5,105319,7.5,11.7),(7,36,.5,105319,7.5,11.7),(4,48,.5,140425,12.7,27.8)],1):
    dt=a.dt_cfl(c)*nu
    assert dt.hex()==D[i]['arm']['dt_hex']==D[i]['arm']['dt'].hex()
    if j==1: assert dt.hex()==D[0]['arm']['dt_hex']
    phases=r.build_stage3b_r2_phases(dt)
    assert count(dt)==[ph[1] for ph in phases] and sum(count(dt))==tgt
    speed=max(x['ms_per_step'] for x in D if x['arm']['cells']==c and x['arm']['nu']==nu)
    assert speed==D[i]['ms_per_step']
    h=tgt*speed/3.6e6; hours.append(h); planned.append((lo,hi))
    cost_range={18:(.059,.127),24:(.176,.202),36:(.257,.401),48:(.33,.71)}[c]
    p0=db['probe48' if c==48 else 'probe36']['ms_per_step']
    cap=p0*35.75/(1.5*h)
    print('R',j,'dt',dt.hex(),'via rounded multiplier',(a.dt_cfl(36)*(36/c*nu)).hex(),
          'counts',count(dt),tgt,'actual nu', [round(ph[2]/a.dt_cfl(c),9) for ph in phases])
    print('h from plan rounded rates', [round(x*tgt/3600,4) for x in cost_range],
          'printed plan', (lo,hi),'from C0',h,'max ms',cap,'factor',cap/p0,'rounded ms cost h',1.5*h*round(cap,1)/p0)
print('plan sum',list(map(sum,zip(*planned))),'estimate sum',sum(hours))
print('48q',sum(count(a.dt_cfl(48)/4)),[sum(count(a.dt_cfl(48)/4))*D[4]['ms_per_step']*m/3.6e6 for m in [.85,1]])
print('old R9 x1.5',db['ratio_48_over_36']*db['anchor_ms_per_step_36c']*140425/3.6e6*1.5)
print('9 workers RSS',db['probe48']['peak_rss_gb']+8*db['probe36']['peak_rss_gb'])
for c,ms,i in [(48,532.,8),(36,356.6,5),(36,644.,2)]:
    p0=db['probe'+str(c)]
    p=dict(p0,ms_per_step=ms,elapsed_s=ms*.2)
    errs=[]
    val=c0._probe_ok(p,c,200,errs,'probe')
    assert not errs and p['observer_consistent'] is True
    print('probe',c,ms,'valid, adjusted h',1.5*hours[i]*val[1]/p0['ms_per_step'],'within?',1.5*hours[i]*val[1]/p0['ms_per_step']<=35.75)
print('blade positive maxima')
tot=0
for i,x in enumerate(D):
    obs=x['observer']; checks=obs['consistency']
    assert len(checks)==10 and all(v is True for v in checks.values())
    assert x['status']=='COMPLETE' and x['steps_done']==obs['calls']
    assert abs(x['ms_per_step']-1000*x['elapsed_s']/x['steps_done'])<1e-9
    h=obs['blade_positive_work_by_phase']['PINCH']
    assert obs['blade_positive_work_by_phase']['DWELL']['n_w_blade_positive']==0
    assert obs['sum_pos_blade_observed'].hex()==x['ledger_pinch_dwell']['sum_pos_blade'].hex()
    if h['n_w_blade_positive']:
        calc=math.ulp(h['k_ga_at_max'])-h['w_b_at_max']
        assert calc.hex()==h['max_w_blade_positive'].hex()
        print(i,h['n_w_blade_positive'],h['k_ga_at_max'],h['w_b_at_max'],calc.hex(),calc,
              'factor_b',1e-12*x['ledger_pinch_dwell']['e_scale']/calc)
        tot+=1
assert tot==4
print('8x10 flags, 4/4 maxima; KE range',min(x['observer']['ke_over_e_tot_dwell_last_step_start'] for x in D),
      max(x['observer']['ke_over_e_tot_dwell_last_step_start'] for x in D))
for group,receipts,key in [('C0',D,'ledger_pinch_dwell'),('r2',list(A.values()),'ledger_summary')]:
    scales=[]; ratios=[]
    for x in receipts:
        L=x[key]
        z=((L['sum_pos_se_se']+L['sum_pos_st1'])+L['sum_pos_blade'])+L['sum_pos_st2']
        assert z.hex()==L['sum_pos_subproj'].hex() and L['e_scale']==7*a.U_REF
        budget=1e-12*max(L['max_w_b'],7*a.U_REF)
        scales.append(budget)
        if z>0: ratios.append((budget/z,x['arm_id'],z))
    print(group, 'a range',min(scales),max(scales),'nonzero factors',sorted(ratios))
    print(group, 'largest registered cumulative and step',*[max(x[key]['max_registered_'+t+'_identity_rel_residual'] for x in receipts) for t in ['cum','step']])
# Individual cells, not a new score for any archive
q='P_bar_W'; p='P_dwell'
rows={x['arm_id']:x for x in D};rows.update(A)
for row in s['table_s202']+s['table_s101']:
    for key in (q,p,q+'_half',q+'_double','I_pinch'):
        assert rows[row['id']][key].hex()==row[key].hex()
print('raw table cells',len(s['table_s202']+s['table_s101']),'x5')
base=[D[0],A['S3B0R2_C24_MU50_DT24H_S202'],B,D[4]]
fine=[D[1],D[2],D[3]]
for k in (q,p,q+'_half',q+'_double'):
    b=[x[k] for x in base]
    f=[x[k] for x in fine]
    print(k,b,f,'time %',[100*abs(v-w)/w for v,w in zip(b,f)])
    for name,vals in [('low',b[:3]),('high',b[1:]),('quarter',f)]:
        x,y,z=vals
        u=abs(y-x)/z; v2=abs(z-y)/z
        print(name,'d1,d2,R,same sign',u,v2,u/v2,(y-x)*(z-y)>0)
    print('s101 values',[x[k] for x in D[5:]],'36c seed diff',abs(D[7][k]-B[k])/B[k],'minimax',abs(D[7][k]-B[k])/(D[7][k]+B[k]))
print('C2 diff',abs(D[4][q]-B[q])/D[4][q],s['q4_rule']['outcome'])
assert abs(D[4][q]-B[q])/D[4][q]==s['q4_rule']['rel_diff_P_bar_W_36_to_48']<.05
