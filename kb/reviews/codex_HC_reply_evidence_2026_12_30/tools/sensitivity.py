"""Post-hoc diagnostics only. No fitted ranking or production data for Stage 2."""
from common import *
import math,sys,itertools as it
out=Path(sys.argv[1] if len(sys.argv)>1 else 'out')
K=jsonf(out/'key_terms.json')
L=jsonf(out/'geometry.json')['lattice']
J=jsonf('data/judge_inputs.json')
R=jsonf(out/'rank_check.json')
P=jsonf(out/'e1_states.json')
t=J['constants']['TIE_EV']
assert t==K['thresholds']['rank_tie']
um=K['cells']
Z=[x['element'] for x in J['targets']]
for x in J['targets']:
    for axis in ['E_eff','E2','E3_escape_min','E3_far_KRA']:
        a=x['uma'][axis];b=um['3'][x['element']][axis]
        assert (a is None and b is None) or abs(a-b)<1e-8
assert all(v['E_eff']==v['far_term'] for cell in um.values() for v in cell.values())
# Six-to-five cut and comparison coverage, independent of original sort implementation.
seps={}
for k in ['3','4']:
    seps[k]=[p for p in K['pairs'] if K['pairs'][p]['separated'+k] and set(p.split('-'))<=set(Z)]
transfer=dict(small=seps['3'],large=seps['4'],
              lost=sorted(set(seps['4'])-set(seps['3'])),
              common=sorted(set(seps['4'])&set(seps['3'])),
              small_only=sorted(set(seps['3'])-set(seps['4'])))
assert len(transfer['common'])==4 and len(transfer['lost'])==3
def leaders(u):
    rem=set(u);gr=[]
    while rem:
        z=min(u[q] for q in rem)
        g=sorted([q for q in rem if u[q]-z<t],key=u.get);gr.append(g);rem-=set(g)
    return gr
binding_only={}
for n,v in um.items():
    b={e:-p['E2'] for e,p in v.items()}
    binding_only[n]={'raw':sorted(v,key=b.get),'leader_groups':leaders(b),
           'identity_with_original_groups':[sorted(a) for a in leaders(b)]==[sorted(a) for a in K['order'][n]['leader_groups']],
           'max_abs_missing_endpoint_offset':max(abs(p['far_saddle_from_C']-p['far_term']) for p in v.values())}
    for e,p in v.items():
        assert abs(p['far_saddle_from_C']-p['far_term']-p['d_end']/2-p['CI_initial_minus_R'])<1e-8
# The difference in concentration/endpoint geometry and the paired double differences.
def size(n,s):return -um[n][s]['E2']
d={e:size('4',e)-size('3',e) for e in ['Mg','Zn']}
contrast=d['Mg']-d['Zn']
assert abs(contrast-K['MgZn']['delta_binding_Mg_minus_Zn'])<1e-10
assert all(L['Mg_'+n]['destination']==L['Zn_'+n]['destination'] for n in ['3','4'])
B=K['thresholds']['G0_4_E2_abs']
err={'Mg':-.9*B,'Zn':.9*B}
dp={e:d[e]+err[e] for e in d}
xp=dp['Mg']-dp['Zn']
# Same E2 in n3 and same KRA and escape throughout, so these are feasible sign-preserving synthetic errors.
new4={e:max(a for a in (um['4'][e]['E3_escape_min'],um['4'][e]['E3_far_KRA']+size('3',e)+dp[e]) if a is not None) for e in d}
base4=um['4']['Mg']['E_eff']-um['4']['Zn']['E_eff']
alt4=new4['Mg']-new4['Zn']
assert all(abs(err[e])<B and size('3',e)+dp[e]>0 for e in d)
assert contrast>t and xp< -t and base4>t and alt4< -t
test_B=dict(note='synthetic, not DFT. B per-element change criterion only. Use binding cost = -E2; E2 signs invert the double difference.',
            actual_UMA_shift=d, paired_shift=contrast,permitted_shift_error=B,
            synthetic_residual=err,synthetic_shifts=dp,synthetic_pair=xp,
            all_B_individual_pass=True,sign_flipped=True,large_key_diff_Mg_Zn=base4,synthetic_diff=alt4,
            reversed_even_beyond_tie=True)
# Predicted ranks of challenger minima are not measured. Only costs and geometry are assessed here.
budget=len(J['inventory'])
stage2=dict(base=budget,add_A=R['A_total']-len(Z),add_B_gamma_4_only=4,add_Al_Ga_release_checks=2,
        possible_removed_if_E4_formally_deferred=sum(j['kind'] in ('scf','nscf') or (j['job'].endswith('_CSTAR') and not j['job'].startswith('T')) for j in J['inventory']))
assert stage2['possible_removed_if_E4_formally_deferred']==16 and stage2['add_A']==4
assert all(um['3'][e]['release_gap']<B for e in ['Al','Ga'])
layer_crosscheck={}
for i,j in it.product(['Mg','Al'],['Ca','Y']):
    a,b=(P['used'][P['chosen'][q]]['E1corr'] for q in (i,j))
    layer_crosscheck[i+'-'+j]=dict(i=a,j=b,lower=a<b)
    assert a<b
# Literature arithmetic only. The low-x sigma is an approximate plot read, never a raw measurement.
slope=lambda a,b:math.log(b[1]/a[1])/math.log(b[0]/a[0])
v=[[.017,4e-7],[.040,6.8e-5],[.044,8.5e-5]]
ratios=jsonf('data/literature.json')['sjolin_raw_ratio_from_rounded_table2']
assert len(ratios)==14
lit=dict(Pan={'values_v_sigma':v,'source':'Table S1 / Fig.1d lower-x plot read / p.4 printed upper pair',
        'two_point_log_slope_2p5_to_6p25':slope(v[0],v[1]),'two_point_log_slope_6p25_to_7p5':slope(v[1],v[2])},
        Miura={'Cu_4b_fraction_from_Table_1':4*.054/(4*.054+8*.053)},
        Sjolin={'inverse_scale_from_eq5':1/.470,'mean_14_in_table2':sum(ratios)/len(ratios),'spread_ratio_14':max(ratios)/min(ratios),'different_denominators':True})
save(out/'sensitivity.json',dict(verdict_scope='Arithmetic and synthetic stress tests only. No Stage 2 results.',
    coverage=transfer,binding_only_diagnostic=binding_only,B=test_B,
    inventory_counts_no_time_estimate=stage2,Mg_Al_vs_Ca_Y=layer_crosscheck,source_arithmetic=lit))
print('coverage',transfer,'binding-only groups',[g['leader_groups'] for g in binding_only.values()])
print('B adverse errors: both pass, sign reverses beyond the tie. Inventory:',stage2)
print('Literature arithmetic',lit)
