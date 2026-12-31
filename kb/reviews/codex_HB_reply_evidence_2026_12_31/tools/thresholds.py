"""HB arithmetic only. No metal values are calculated. Stage A comparisons are symbolic thresholds."""
from pathlib import Path
import json,sys,math
BASE=Path(__file__).resolve().parents[1]
o=Path(sys.argv[1]) if len(sys.argv)>1 else BASE/'out'
rec,ab=[json.loads((o/n).read_text(encoding='utf8')) for n in ['recalc.json','arrangements.json']]
H=ab['host']
r=rec['base']
W={'frozen':r['W'],'A_merged':H['A_W']['merged'],'A_literal':H['A_W']['literal_minus_012'],'AB_merged':H['A_W']['merged']}
cols={'Zn':'2','3+':'3','Ge':'4'}
cfg={'frozen':{'Zn':[[-.21,.46],[-.33,.43]],'3+':[[-.09,.46],[-.16,.46]],'Ge':[[.02,.47],[-.01,.50]]},
     'AB_merged':{'Zn':[[.14,.23],[.20,.28]],'3+':[[.04,.12],[.04,.15]],'Ge':[[-.01,.07],[.01,.08]]}}
out={'units':'eV per dopant for cuts. Dprime is a different variable at each temperature. AB uses rounded lattice output only; no proposal is adopted. No additional swap penalty.'}
for key,w in W.items():
    y=out[key]={'W':w}
    b=(key=='AB_merged')
    for n in cols:
        y[n]={}
        for i,T in enumerate([723,823]):
            low,high=cfg['AB_merged' if b else 'frozen'][n][i]
            if b:low-=.15;high+=.15
            L=w-low; P=-w-[.12,.22][i]-high
            y[n][T]=dict(Li_gt=L,P_lt=P,gap=L-P)
            if key=='frozen':
                assert abs(rec['cuts_assuming_no_extra_swap'][cols[n]][str(T)]['width']-(L-P))<1e-9
        a=max(v['Li_gt'] for v in y[n].values())
        c=min(v['P_lt'] for v in y[n].values())
        y[n]['envelope_if_Dprime_constant']=dict(Li_gt=a,P_lt=c,gap=a-c)
out['pair_difference']={T:dict(coupled_min_Dprime_difference=.30-x,independent_corners_if_different_rule=.30-rec['counts_uncoupled_adverse_delta'][str(T)]) for T,x in ((723,-.46),(823,-.58))}
out['gauge_residual_assignment_thought_experiment']={}
for T,b in r['T'].items():
    if T=='0':continue
    # D contains beta -4 Li2S, X contains Li7 - beta -2 Li2S, eps contains beta + Li2S.
    gap=.5*b['shift']
    out['gauge_residual_assignment_thought_experiment'][T]={
        'delta_X_Kam_minus_ours':gap,
        'all_Li2S':{'delta_D':2*gap,'delta_eps':-gap/2},
        'all_Li7':{'delta_D':0.,'delta_eps':0.},
        'all_beta':{'delta_D':-gap,'delta_eps':-gap}}
out['max_preexisting_dvib_shift_difference_vs_Kam']=abs(r['dvib']+.062)
out['vib_only_shift_vs_zero']=2*(-.062-r['dvib'])
out['map_joint_0K_residual_twice']=2*(.199-r['T']['0']['X'])
out['823k_stationary_branch_test_only']={'orig':r['dvib'],'other_Li7':rec['sensitivity']['Li7_second']['dvib'],'stop_if_other':abs(rec['sensitivity']['Li7_second']['dvib']+.062)>.10}
print(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False))
