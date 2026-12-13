"""R5/R6 cross-checks against printed values and the one reduced diagnostic. No production runs."""
import sys,json,math,re,subprocess,hashlib
from pathlib import Path as P
repo=P(sys.argv[1])
def load(x):return json.loads(P(x+'.json').read_bytes())
diag=load('diag12')
data=load('a_arithmetic')
numbers=load('b_numbers')
report=(repo/'docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md').read_text(encoding='utf8')
def floatrow(name):
    r=next(s for s in report.splitlines() if s.startswith('|') and name in s)
    return [z.strip(' *'+chr(96)) for z in r.strip('|').split('|')]
def four(name):return [float(k) for k in floatrow(name)[2:6]]
assert diag["scope"]=="R6_DIAGNOSTIC_ONLY" and diag["steps_done"]==17554
assert diag['pinched_ids']==diag['elastic_gt_1e_6_ids']==[3,6]
assert [diag["disk_support"][k]["n_nodes"] for k in ("3","6")]==[11,14]
assert diag["blade_projection"]["HOLD_FREE"]["n_jbn_positive"]==0
assert diag["max_abs_y_blade_err_dwell"]==0
assert diag["max_registered_cum_res"]<=1e-12
assert diag["bar_theta_react_total_deg"]["eps"]==0
assert [diag[k] for k in ("n_separated","n_attached","n_domain_exit")]==[7,0,0]
r=floatrow("FULL_Y044_R052_s202")
for i,key in enumerate(("I_pinch","P_bar_W","P_dwell","L_c_jn_total"),2):
    assert f"{diag[key]:.5f}"==r[i]
assert f"{diag['theta_react_dwell_end_deg']['eps']:.2f}°"==r[6]
assert f"{100*diag['ke_over_e_tot_release_start']:.2f}%"==r[7]
assert f"{diag['max_registered_cum_res']:.2e}"==r[9]
a,b,c,d=[four(k) for k in ('Y044_12c_DT18','Y044_18c_DT18','Y044_12c_DT12H','Y044_12c_DT36')]
pct=lambda x,y: 100*abs(x-y)/abs(y)
def span(x,y):
    q=.000005
    return [min(pct(i,j) for i in (x-q,x+q) for j in (y-q,y+q)),
            max(pct(i,j) for i in (x-q,x+q) for j in (y-q,y+q))]
extra={'same_dt18_P_dwell':span(a[2],b[2]), 'same_dt18_P_bar_W':span(a[1],b[1]),
       'mixed_dt36_vs_dt18_P_dwell':span(d[2],b[2]),'dt12_half_to_dt36_P_dwell':span(c[2],d[2]),
       'dt12_to_dt12_half_P_dwell':span(four('FULL_Y044_R052_s202')[2],c[2]),
       'dt12_to_dt12_half_P_bar_W':span(four('FULL_Y044_R052_s202')[1],c[1])}
assert extra['same_dt18_P_dwell'][0]>5
assert data['table_cells']==98 and not data['mismatches'] and data['verdict']=='3B0_HOLD'
assert len(numbers['arm_table'])==17
print(json.dumps(dict(rounded_inputs_rel_pct_range=extra,reference='later value, input uncertainty +/-0.000005',
   source_diagnostic_row=r[0],non_production=True,scope='R6 and rounded draft values only',contact_spread_ratio=diag['dwell_second_half']['cv'],
   ke_fraction_selected=diag['ke_over_ke_plus_el_pinched'],ke_fraction_all=diag['ke_over_e_tot_release_start']),indent=2))
