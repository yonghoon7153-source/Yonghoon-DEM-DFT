"""Decompositions and controls used in HE. Every extra sensitivity analysis is post hoc."""
from he_common import *
import dual
def main(outdir):
    t=Path(outdir)
    duals=read(t/'dual.json')
    raw=read(t/'audit.json')
    post=duals['closed_eV_per_atom']
    own={a['species']:a for a in read(t/'own.json')}
    part={(r['species'],r['site']):r for r in read(t/'part.json')}
    h=duals['threshold_eV_per_O_conditional_on_noO_height_eV_per_atom']
    checks={}
    for l,r in post.items():
        for s,q in r.items():
            a=own[s][l]
            assert abs(a['V1']-q['O'])<2e-6 and abs(a['V2']-q['site_gap'])<2e-6
            assert abs(a['no_metal_P']/a['V2']-q['host_swap_fraction'])<2e-5
            if s in NEW:assert abs(a['flip_per_O']-h[l][s]['0.0'])<5.e-5
            p=part[s,OX[s]['site']][l]
            assert max(abs(q[k]*1000-p[col]) for k,col in [('policy_total','oxide'),('rest','without_the_metal')])<.001
            assert abs(q['M_sulfide']*1000-p['metal_only']+p['without_the_metal'])<.002
            assert abs(q['site_no_M']*1000-part[s,'P'][l]['without_the_metal']+part[s,'Li'][l]['without_the_metal'])<.002
            assert abs(q['policy_total']-q['O']-q['M_sulfide']-q['rest'])<1e-7
            assert abs(q['policy_total']-q['O_first']-q['add_M_after_O'])<1e-7
        checks[l]={'same_exchange_from_host':triple(q['host_swap_fraction'] for q in r.values()),'site_specific_matched_background':triple(q['site_no_M_fraction'] for q in r.values()),'matched_fraction_over_1':sum(q['site_no_M_fraction']>1 for q in r.values()),'sulfide_difference_P_minus_Li_meV_atom':triple(q['site_M_residual']*1000 for q in r.values()),'oxygen_signs_positive_by_site':{z:sum(q['O_on_'+z]>0 for q in r.values()) for z in ['P','Li']},'n_distinct_undoped_exchanges':len({round(q['host_swap_fraction']*q['site_gap'],8) for q in r.values()}),'V5_absolute_interaction_over_k':triple(abs(r[s]['O']-r[s]['O_first'])*1000/OX[s]['k'] for s in NEW),'V5_effect_modification_negative':sum(r[s]['O']<r[s]['O_first'] for s in NEW),'min_flip_height_by_assumed_common_height':{z:min((v[z],s) for s,v in h[l].items()) for z in h[l][NEW[0]]},'V2_strict_same_direction_oxide_pairs':sum(r[s]['total_on_P']>r[s]['total_on_Li'] for s in OX)}
    checks['total_count_by_policy']={}
    for k in ['policy_total','total_on_P','total_on_Li']:
        signs={l:{s for s,q in post[l].items() if q[k]>0} for l in SIDES}
        checks['total_count_by_policy'][k]={'cathode':len(signs['half']),'Li':len(signs['li']),'both':len(signs['half']&signs['li'])}
    adverse={s:q for s,q in post['li'].items() if q['policy_total']<0}
    checks['D_Li_adverse']=dict(n=len(adverse),site_counts={z:sum(q['site']==z for q in adverse.values()) for z in ['Li','P']},M_contribution_negative_and_larger_than_O=[s for s,q in adverse.items() if q['M_sulfide'] < -q['O']],M_contribution_itself_positive=[s for s,q in adverse.items() if q['M_sulfide']>0],n_policy_contrast_larger_than_O=sum(q['rx_noO']-q['rx_host'] < -q['O'] for q in adverse.values()),n_O_plus_M_not_adverse=sum(q['M_sulfide']+q['O']>=0 for q in adverse.values()),n_rest_negative_larger_than_O=sum(q['rest'] < -q['O'] for q in adverse.values()))
    checks['O_by_policy_all']= {k:sum(all(post[l][s][k]>0 for l in SIDES) for s in OX) for k in ['O_on_P','O_on_Li']}
    checks['D_positive_but_below_95']={s:{l:[raw['data'][s][l]['total'],raw['data'][s][l]['total_pos']] for l in SIDES} for s in raw['D']['both_positive'] if s not in raw['D']['both_positive95']}
    checks['G2_shared_prior_swap']=[s for s in OX if FORM[f"{s}/{'Li' if OX[s]['site']=='P' else 'P'}-site/metal"] in {r['formula'] for r in ROWS if r['kind'] in {'host','design','metal_only','anion_only'}}]
    checks['three_term_example_meV_atom']={s:{k:round(1000*post['li'][s][k],6) for k in ['O','rest','M_sulfide','policy_total']} for s in ['Al2O3','MgO','Ag2O']}
    old={e['old_formula'] for e in DGN.values()}
    assert SEEN=={s for s in OX if FORM[s] in old and FORM[s+'/metal'] in old}
    cm=dual.Chem()
    x,m,*_=case('Al2O3');b=CLOSED['half'];k=OX['Al2O3']['k'];n=dual.atoms(x)
    delta=1.55
    def effect(h0):
        return (cm.rx(x,b,None,h0+k*delta/n)-cm.rx(m,b,None,h0))*1000
    assert effect(0)>0>effect(.1)
    checks['3d_counterexample']={'status':'Al2O3, half-charged cathode. Hypothetical sensitivity only, not a calculated crystal. Both inputs have the same atom count.','assumed_crystal_height_difference_eV_per_O':delta,'N':n,'k':k,'O_meV_per_atom_at_noO_zero':effect(0.),'O_meV_per_atom_at_noO_0.1_eV_per_atom':effect(.1),'h0_thresholds':h['half']['Al2O3']}
    # Preserve a small independently checked per-design table of signed differences only.
    with (t/'decomposition.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        fields=['O','M_sulfide','rest','policy_total','O_first','add_M_after_O','total_on_P','total_on_Li','site_gap','site_no_M','site_M_residual']
        w.writerow(['oxide','previously_seen','policy','side']+[s+'_meV_per_mixed_atom' for s in fields]+['simple_ratio','matched_ratio','n_positive_total_per_200','n_positive_O_per_200'])
        for s in OX:
            for l in SIDES:
                q=post[l][s];u=raw['data'][s][l]
                w.writerow([s,int(s in SEEN),q['site'],l]+[round(1000*q[k],6) for k in fields]+[round(q['host_swap_fraction'],7),round(q['site_no_M_fraction'],7),u['total_pos'],u['O_n']])
    save(checks,t/'synthesis.json')
    print(json.dumps(checks))
if __name__=='__main__':main(sys.argv[1])
