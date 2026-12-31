"""Document denominator, electrode involvement and composition-policy sensitivity.
Uses the filed dual and endpoint evidence in addition to the local energy snapshot.
The sensitivity to excluding inactive draw/voltage samples is not a pre-registered test.
"""
from he_common import *
import sys,lzma,collections
sys.path.insert(0,str(ROOT/'tools/cascade'))
import neutral_recalc as orig
def main(path):
    root=BASE/'out'
    d=read(root/'dual.json')
    ed=read(root/'contexts.json')['edgecheck']
    assert ed['n_cases']==ed['n_forced_no_electrode']
    issues=collections.defaultdict(set)
    for j,s,role,lane,kind,w in ed['sample_list']:
        assert kind=='electrolyte_alone'
        issues[(s,lane)].add(j)
    counts=collections.Counter()
    for s in NEW:
        x,m,*_=case(s)
        for lane in NI:
            valid=set(range(200))-issues[s,lane]
            yes=sum(V['bands'][x][lane][j]>V['bands'][m][lane][j] for j in valid)
            assert yes==len(valid)
            counts[s,lane]=yes
    out=dict(V3_grid_pair_draws=len(counts)*200,V3_both_components_positive=sum(counts.values()),V3_pairs_reaching_95pct_of_200_active_and_positive=sum(v>=190 for v in counts.values()),V3_n_meeting_6point_rule_using_at_least_190_active=sum(sum(counts[s,l]>=190 for l in NI)>=6 for s in NEW),V3_below_190={' '.join(k):v for k,v in counts.items() if v<190})
    assert out['V3_both_components_positive']+ed['any_endpoint_pair_draws']==46400
    assert out['V3_pairs_reaching_95pct_of_200_active_and_positive']==231
    out['onset_policies']={}
    for mode in ['base','no_LiS4']:
        z=d['onset'][mode]['onset_V'];q={r['formula']:z[r['name']] for r in ROWS if r['kind']!='old'}
        y={}
        for name,idx in [('table',0),('opposite',1),('all_P',2),('all_Li',3)]:
            records={}
            for s,row in OX.items():
                x,m,a,p,u,po,lo=case(s)
                i,j=[(x,m),(po,p) if row['site']=='Li' else (lo,u),(po,p),(lo,u)][idx]
                if abs(q[i]-q[j])>.002:records[s]=round(q[i]-q[j],7)
            y[name]={'same':36-len(records),'changed_V':records}
        y['oxygen_only_V_minus_host']={s:round(z[s]-z['HOST'],7) for s in z if re.fullmatch('O[0-9]+',s)}
        out['onset_policies'][mode]=y
    out['species_identification']={s:{k:OX[s][k] for k in ['metal','q','n','k','site']} for s in OX}
    out['references']={}
    h=orig.snapshot(str(DB),'GGA_GGA+U')
    with lzma.open(DB/'thermo_r2SCAN.jsonl.xz','rt') as t:
        rnames={b[1] for line in t if isinstance(b:=json.loads(line),list)}
    for l in SIDES:
        ss=sorted(s for s,f in h.energy(parse(CLOSED[l]))[1])
        out['references'][l]=dict(separate_electrode_GGA_phases=ss,missing_in_r2_by_name=sorted(set(ss)-rnames))
    out['normalization_check']={}
    for l in SIDES:
        q=d['closed_eV_per_atom'][l];group={}
        for k in ['O','site_gap','O_first']:
            group[k+'_meV_per_mixed_atom']=triple(q[s][k]*1000 for s in NEW)
        group['n_fraction_of_H_positive']=sum(q[s]['policy_total']>0 for s in OX)
        group['noO_equals_host_within_1e-8']=[s for s in OX if abs(q[s]['rx_noO']-q[s]['rx_host'])<1.e-8]
        group['O_diff_div_k']=triple(q[s]['O']*1000/OX[s]['k'] for s in NEW)
        group['x_X_minus_x_M']=triple(V['values'][case(s)[0]][l][1]-V['values'][case(s)[1]][l][1] for s in NEW)
        group['n_amounts_of_O_only']=len({case(s)[2] for s in NEW})
        group['formal_3b_background_diffs']={}
        for s,r in OX.items():
            key=str(r['n'])+' M, charge '+str(r['q'])
            val=round(q[s]['site_no_M']*1000,5)
            if key in group['formal_3b_background_diffs']: assert abs(group['formal_3b_background_diffs'][key]-val)<=.001
            group['formal_3b_background_diffs'][key]=val
        out['normalization_check'][l]=group
    save(out,path)
    print({k:out[k] for k in ['references','V3_both_components_positive','V3_below_190','onset_policies']})
    print(out['normalization_check'])
if __name__=='__main__':main(sys.argv[1])
