"""From the isolated review target root. Check nine complete display rows and all time receipts."""
import json,re
from decimal import Decimal as D
from pathlib import Path
from itertools import combinations
d=Path('docs/data/suyoung_3d_wave1f_20261211'); o=d/'return_402802'/'out'
def j(p): return json.loads(p.read_bytes(),parse_float=D)
r=j(o/'wave1f_run_status.json'); g=j(d/'tau2_geom16_all8.json')['derived']
md=(d/'README.md').read_text(encoding='utf8')
lines=[l for l in md.splitlines() if re.match(r'^\| [⓪①②③④⑤⑥⑦⑧] \|',l)]
assert len(lines)==9
results={}; vals={}; wall=[]
order=['w1f_gpu_bitcheck_legacy_8c_s101']+[x['arm'] for x in j(d/'tau2_geom16_all8.json')['results']]
for i,l in enumerate(lines):
    t=[v.replace('*','').replace('`','').strip() for v in l.split('|')[1:-1]]
    name=order[i]; a=j(o/(name+'.json')); s=r['arms'][name]
    assert t[0]=='⓪①②③④⑤⑥⑦⑧'[i] and t[1]==name==a['name']==s['name_in_receipt']
    assert t[2]==a['status']==s['status']=='AM_3WAY_PASS'
    assert s['rc']==a['nonfinite_count']==a['recontact_event_count']==0 and not a['recontact_after_detach']
    assert s['wall_s']==int(t[3].replace(',','')); wall.append(s['wall_s'])
    n=lambda k,p:format(a[k],f'.{p}f')
    pair=lambda x,y:n(x,5)+' / '+n(y,5)
    hold=pair('p_top_hold_last25_gpa','p_bot_hold_last25_gpa') if i else '— (legacy)'
    geom=f"{g[name]['tau2_geom16']:.4f} ({g[name]['cv_pct']:.2f}%)" if i else '— (legacy)'
    expect=[pair('p_top_at_target_gpa','p_bot_at_target_gpa'),hold,
        n('phi_deformed_j_load',5)+' ('+n('phi_at_target',5)+')',n('f_am_top_hold_end',4),
        f"{a['voxel_load']['tau2_bulk_fv']:.4f}",geom,n('springback_pct',3)]
    assert t[4:]==expect, (name,t[4:],expect)
    assert a['label'].startswith('DEVELOPMENT_DATA_ONLY') and all(a[k] is False for k in ('physics_result','stage3_go','three_dimensional_go'))
    results[name]=dict(columns_matched=len(t),wall_s=wall[-1])
    if i:vals[str(i)]=a
h,m,ss=map(int,(d/'return_402802/sacct_402802.txt').read_text().split('|')[3].split(':'))
elapsed=(h*60+m)*60+ss
assert r['runner_status']=='ALL_RECEIPTS' and r['n_receipts']==r['n_rc0']==9
scope=['DEVELOPMENT_DATA_ONLY','physics_result: false','stage3_go: false','three_dimensional_go: false','z_alignment_tested: false','contact_area_role: diagnostic_only','contact_area_gated: false','2D SEM','직접 비교하지 않는다','SCIENTIFIC_HOLD']
assert all(x in md for x in scope)
keys=['p_top_at_target_gpa','p_bot_at_target_gpa','p_top_hold_last25_gpa','p_bot_hold_last25_gpa']
press={k:[min(v),max(v)] for k in keys for v in [[abs(a[k]-a['target_gpa'])/a['target_gpa']*100 for a in vals.values()]]}
all_pairs=sorted((abs(a[k]-b[k])/a['target_gpa']*100,i,l,k) for ((i,a),(l,b)) in combinations(vals.items(),2) for k in keys)
peaks={i:[a['ke_am_over_wext_target'],a['ke_se_over_wext_target']] for i,a in vals.items()}
w=[]
for a in vals.values():
    rows=[v for v in a['trace'] if v['phase']=='hold_servo']
    z=[v['z_lid_um'] for v in a['trace'] if v['phase']=='load_target'][-1]
    total=0
    for v in rows:
        total+=v['p_top_gpa']*(z-v['z_lid_um']);z=v['z_lid_um']
    lx,ly,lz=a['box_um'];w.append(total*ly/lx**2/a['w_ext_load']*100)
assert sum(wall)==109663 and elapsed==57327 and f'{sum(wall)/3600:.2f}'=='30.46' and f'{sum(wall)/elapsed:.2f}'=='1.91'
print(json.dumps(dict(table=results,rows=9,cells=99,scope=scope,wall_total=sum(wall),elapsed=elapsed,gpu_hours=sum(wall)/3600,parallel_ratio=sum(wall)/elapsed,
    pressure_rel_error_pct=press,physical_wall_work_pct_range=[min(w),max(w)],largest_unregistered_pair_if_all_pairs=all_pairs[-1],ke_by_arm=peaks),
    default=str,ensure_ascii=True,indent=2))