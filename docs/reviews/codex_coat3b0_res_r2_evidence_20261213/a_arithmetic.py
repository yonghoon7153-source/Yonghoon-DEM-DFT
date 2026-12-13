"""R2 and R3: read only sealed receipts. Python standard library, no model imports."""
import sys, json, math, re
from pathlib import Path
from decimal import Decimal as D
from collections import Counter

base=Path(sys.argv[1])/"docs/data"
p=base/"coating_stage3b0_20261213"
def read(q):
    return json.loads(q.read_bytes())
def finite(x):
    return type(x) in (float,int) and math.isfinite(x)
def arm(c,dt,seed=202):
    return f"S3B0_C{c}_MU50_DT{dt}_S{seed}"
arms={q.parent.name:read(q) for q in sorted(p.glob("S3B0_*/arm_receipt.json"))}
ladder=[arm(c,36) for c in (18,24,36)]
pairs={f"dt{c}_pair":[arm(c,c),arm(c,str(c)+"H")] for c in (24,36)}
neg=[arm(36,36,s) for s in (202,101)]
assert set(arms)==set(ladder+neg+sum(pairs.values(),[])) and len(arms)==7
study={
    "label":"DEVELOPMENT_DATA_ONLY","physics_result":False,"stage3_go":False,
    "three_dimensional_go":False,"study_scope":"STAGE3B0_7DISK_CLUSTER_BASELINE_WAD0_V2_3",
    "registration":"coating_stage3b0_7disk_baseline_20261210_v2_3",
    "design_decision_note":"S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정"}
def scope(r):
    for k,v in study.items():
        assert type(r[k]) is type(v) and r[k]==v
v=0.017616606585441105
times=[(.585-.530)/v,1.,(.605-.530)/v,2.]
W=.4161899064319647
L={}; N={}; Wcheck={}; stats={}; counts=Counter()
for key,r in arms.items():
    scope(r)
    assert key==r["arm_id"] and r["w_star"]==r["w_ad"]==0 and r["adhesion"]["enabled"] is False
    assert key.startswith(f"S3B0_C{r['cells']}_MU50_") and key.endswith(f"_S{r['seed']}") and r["mu"]==.5
    t=r["dt_eff"]
    n=[math.ceil(d/t) for d in times]
    assert sum(n)==r["steps_done"] and abs(r["sim_time"]-sum(times))<=1e-9
    assert r["tail_window_steps"]==math.ceil(.5*W*n[3]/times[3])
    assert r["C309_window_W"]==W and r["max_abs_y_blade_err_dwell"]==0
    assert r['status']=='COMPLETE' and r["pinch_dwell_completed"] is True
    assert r['exited_disks']=={} and r['domain_exit_info'] is None
    assert r["min_j_bn"]==r["min_am_jn_node"]==r["min_am_jn_node_raw"]==0
    ls=r['ledger_summary']
    assert ls["sum_pos_subproj"]==ls['cum_E_exit']==0 and ls['max_w_b']>0 and ls['max_Pi']<=.01*ls['max_w_b']
    for k in ('xfer','pl','coh'):
        assert ls[f'd_{k}_sign_ok'] is True and ls[f'cum_D_{k}']>=0
    residual={k:ls['max_'+k+'identity_rel_residual'] for k in ('','registered_','registered_step_','registered_cum_')}
    assert all(finite(x) and 0<=x<=1e-12 for x in residual.values())
    assert residual["registered_"]==max(residual["registered_step_"],residual["registered_cum_"])
    events=r["per_disk_separation"]
    assert [event['disk_id'] for event in events]==list(range(7))
    cats=[event['outcome_category'] for event in events]
    assert cats==r['per_disk_categories']==['SEPARATED']*7
    counts.update(cats)
    assert [r['n_'+s] for s in ['separated','attached','domain_exit','unobserved']]==[7,0,0,0]
    for event in events:
        assert event['separation_phase']=='RELEASE'
        j=event['separation_step']-sum(n[:2])
        assert 1<=j<=n[2] and abs(sum(times[:2])+j*times[2]/n[2]-event['separation_time'])<=1e-9
        assert len(event['separation_com_v'])==2 and all(map(finite,event['separation_com_v']))
    assert len(r['per_disk_tail_am_jn_max'])==7
    tail_zero=all(x==0. for x in r['per_disk_tail_am_jn_max'])
    theta=r['bar_theta_react_total_deg']['eps']
    assert theta==0 and tail_zero
    if key in neg:
        N[key]={"pass":not cats.count('ATTACHED') and tail_zero and theta==0,
                "n_attached":cats.count("ATTACHED"),"n_separated":cats.count("SEPARATED"),
                "n_domain_exit":cats.count("DOMAIN_EXIT"),"bar_theta_react_total_eps_deg":theta,
                "all_disk_tail_am_jn_zero":tail_zero}
    gl={k:ls[k] for k in ('max_w_b','sum_pos_subproj','max_identity_rel_residual',
           'max_registered_identity_rel_residual','max_registered_step_identity_rel_residual',
           'max_registered_cum_identity_rel_residual','cum_E_exit')}
    gl.update({'pass':True,'errors':[],'max_Pi_over_max_w_b':ls['max_Pi']/ls['max_w_b']})
    L[key]={"pass":True,"errors":[],"gate_GL":gl,"min_j_bn_ok":True,"min_am_jn_node_ok":True,"cats_ok":True}
    lc=sum(r['L_c_jn_per_disk'])
    lt=.18*math.radians(r['theta_react_dwell_end_deg']['eps'])
    assert lc==r['L_c_jn_total'] and lt==r['L_c_theta_total']
    windows={k:r[k] for k in ("P_bar_W_half","P_bar_W","P_bar_W_double")}
    Wcheck[key]=dict(**windows,windows_complete=all(map(finite,windows.values())),L_c_jn_total=lc,
                     L_c_theta_total=lt,L_c_theta_over_L_c_jn=lt/lc if lc else None)
    ratio=r['ke_release_start_cluster']/r['e_tot_release_start_cluster']
    assert ratio==r['ke_over_e_tot_release_start']
    assert math.isclose(r['ke_release_start_cluster']+sum(r['u_el_release_start_per_disk']),
                        r['e_tot_release_start_cluster'],rel_tol=1e-14)
    elapsed=r['elapsed_s']
    step_ms=elapsed*1e3/sum(n)
    assert r['ms_per_step']==step_ms
    stats[key]=dict(steps=sum(n),dwell_end=sum(n[:2]),separation_steps=[x['separation_step'] for x in events],
                    KE_pct=ratio*100,wall_s=elapsed,ms_per_step=step_ms,
                    dwell_react_deg=r['theta_react_dwell_end_deg']['eps'],jn_length=lc,
                    resid_cum=residual["registered_cum_"],resid_step=residual["registered_step_"])

metrics=['I_pinch','P_bar_W','P_dwell']
C=dict(c309_sensitivity_and_lc=Wcheck,c309_windows_complete=all(w["windows_complete"] for w in Wcheck.values()))
for k,(i,j) in pairs.items():
    C[k]={}
    for field in metrics:
        a,b=arms[i][field],arms[j][field]
        assert finite(a) and finite(b)
        d=abs(b-a)/abs(b) if b else None
        C[k][field]={'pass':d is not None and d<=.05+1e-12,'base':a,'fine':b,'rel_diff':d}
grid={}
for field in metrics:
    a,b,c=[arms[k][field] for k in ladder]
    d1=b-a; d2=c-b
    x,y,z=abs(d1),abs(d2),abs(c)
    R=x/y if y else 0. if not x else None
    sat=max(x,y)<=.02*z
    order=d1*d2>0 and R>=.843 and x<=.15*z
    ga=y<=.05*z
    good=ga and (sat or order)
    grid[field]={"pass":good,"posthoc_amendment":True,"amendment_id":"GC-1","x":[a,b,c],
       "d1":d1,"d2":d2,"d1_rel":x/z if z else None,"d2_rel":y/z if z else None,"R":R,
       "ga_ok":ga,"sat_ok":sat,"ord_ok":order,"sat_only_no_order_proof":good and not order,
       "r_below_one_diag":R is not None and R<1,"sat":.02,"ladder":"grid"}
C['grid_18_24_36']=grid
gates={"G3B0-L":all(x["pass"] for x in L.values()),"G3B0-NEG":all(x["pass"] for x in N.values()),
       "G3B0-C":C['c309_windows_complete'] and all(row['pass'] for k in [*pairs,'grid_18_24_36'] for row in C[k].values())}
verdict="3B0_PASS" if all(gates.values()) else "3B0_HOLD"
s=read(p/"stage3b0_summary.json")
scope(s)
assert s['gates']==gates and s['verdict']==verdict and s['arm_statuses']=={k:r["status"] for k,r in arms.items()}
cmp_data={"G3B0-L":L,"G3B0-NEG":N,"G3B0-C":C}
def exact(a,b):
    return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)
for k in cmp_data:
    assert exact(cmp_data[k],s['details'][k]),k
assert exact(cmp_data,s['details'])
md=(p/'README.md').read_text(encoding='utf8')
lines=md.splitlines()
rows={}; table=[]
for line in lines:
    if line.startswith('| '):
        cells=[part.strip().replace(chr(96),'') for part in line.strip('|').split('|')]
        if cells[0] in arms:rows[cells[0]]=cells
        if cells[0].startswith('**G3B0'):table.append(cells)
assert len(rows)==7 and len(table)==3
mismatches=[]; n_cells=0
for k,r in arms.items():
    f=stats[k]
    expected=[k,str(r['cells']),str(r['seed']),f"{r['steps_done']:,}",f"{r['dt_eff']:.6e}",f"{r['I_pinch']:.6f}",
              f"{r['P_bar_W']:.6f} ({r['P_bar_W_half']:.4f} / {r['P_bar_W_double']:.4f})",
              f"{r['P_dwell']:.6f}",f"{r['L_c_jn_total']:.6f}",f"{f['KE_pct']:.2f}%",
              f"{r['theta_gap_dwell_end_deg']['eps']:.2f}° / {f['dwell_react_deg']:.2f}°",
              f"{f['resid_cum']:.2e} / {f['resid_step']:.2e}",
              "/".join(str(r['n_'+a]) for a in ("separated","attached","domain_exit")),
              f"{r['elapsed_s']:.1f} ({f['ms_per_step']:.1f})"]
    assert len(rows[k])==len(expected)
    n_cells+=len(expected)
    for j,(a,b) in enumerate(zip(expected,rows[k]),1):
        if a!=b:mismatches.append([k,j,a,b])
def limits(k):
    x=[f[k] for f in stats.values()]
    return [min(x),max(x)]
for t in table:
    g=t[0].strip('*')
    assert t[3].strip('*')==("PASS" if gates[g] else "FAIL")
for k in ("resid_cum","resid_step"):
    assert " – ".join(f"{x:.2e}" for x in limits(k)) in table[0][2]
assert sum(counts.values())==counts['SEPARATED']==49 and '49 / 49' in table[1][2]
assert all(o['P_dwell']==0 for o in arms.values())
assert sum(f['jn_length']==0 and f['dwell_react_deg']==0 for f in stats.values())==6
assert " – ".join(f"{x:.2f}%" for x in limits('KE_pct')) in md
a1=[read(x) for x in (base/'coating_stage3a1_20261210').glob('S3A1_*/arm_receipt.json')]
assert len(a1)==11
previous=[100*r['ke_release_start']/r['e_tot_release_start'] for r in a1]
prev_range=[min(previous),max(previous)]
assert " – ".join(f"{x:.4f}%" for x in prev_range) in md
for k in pairs:
    line=next(ln for ln in lines if ln.startswith("   - "+chr(96)+k))
    for field in metrics[:2]:
        obj=C[k][field]
        pct=f"{obj['rel_diff']*100:.2f}%"
        assert pct in table[2][2] and pct in line
        assert all(f"{obj[r]:.6f}" in line for r in ['base','fine'])
    assert C[k]['P_dwell']['rel_diff'] is None and 'rel_diff = null' in line
for field in metrics[:2]:
    line=next(ln for ln in lines if ln.startswith('   - '+chr(96)+field+chr(96)+':'))
    obj=grid[field]
    assert ' → '.join(f"{v:.6f}" for v in obj['x']) in line
    for d in ('d1','d2'):
        assert f"{obj[d]:+.6f}".replace('-','−') in line
        assert f"{obj[d+'_rel']*100:.2f}%" in line
    assert f"{100*obj['d2_rel']:.2f}%" in table[2][2] and obj['d1']*obj['d2']<0 and '부호 반전' in line
env=read(p/'env_host.json')
assert env['recomputed_verdict']==verdict and env['workers']==len(arms)
assert all(env[k] in md for k in ('bundle_class','host_role','run_mode','python_version','numpy_version'))
assert all(env[k]==s['provenance'][k] for k in ('python_version','numpy_version'))
thread=s['provenance']['thread_env']
assert len(thread)==6 and set(thread.values())=={'1'}
wall=s['wall_s']
total=sum(D(str(v["wall_s"])) for v in stats.values())
sum_disp=sum(D(r[-1].split()[0]) for r in rows.values())
eff=float(total)/wall
for token in [f"{total:,.2f} s",f"{sum_disp:,.1f} s",f"{wall:,.2f} s",f"{wall/3600:.2f} h",f"{eff:.2f}×",
              verdict,study["label"],study["design_decision_note"],study["study_scope"],
              'physics_result: false','stage3_go: false','three_dimensional_go: false','2 / 3','G3B0-PREREQ']:
    assert token in md, token
print(json.dumps(dict(verdict=verdict,gates=gates,details_exact=True,counts=dict(counts),stats=stats,
      dt36=C['dt36_pair'],dt24=C['dt24_pair'],grid=grid,c309_windows_complete=C['c309_windows_complete'],
      n_gate_rows=len(table),table_cells=n_cells,mismatches=mismatches,KE_pct_3A1=prev_range,
      KE_pct_3B0=limits('KE_pct'),sum_elapsed_s=str(total),sum_display_s=str(sum_disp),wall_s=wall,
      effective_factor=eff,wall_h=wall/3600,external_archive_verified=False),indent=2,sort_keys=True))
