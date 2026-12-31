"""Post hoc: identify equilibrium assemblage changes on the two sides of the first Li loss.
Check the full net reaction vector per Li released, not just the name of a disappearing phase.
No atomistic interface, kinetics, or alternative onset criterion is implied.
"""
from he_common import *
from dual import Chem,vec,np,opt
import lzma,collections
from scipy.optimize import linprog
def obtain(out):
    chem=Chem(); records=[]
    with lzma.open(DB/'thermo_GGA_GGA+U.jsonl.xz','rt') as h:
        for line in h:
            q=json.loads(line)
            if isinstance(q,list):records.append(q)
    def decomp(f,v):
        elements=tuple(sorted(set(parse(f))-{'Li'}))
        sup=set(elements)|{'Li'};target=vec(f,elements)
        qs=[q for q in records if set(q[2])<=sup and set(q[2])!={'Li'}]
        A=np.asarray([[q[2].get(z,0.) for z in elements] for q in qs]).T
        ns=np.array([q[3] for q in qs]);li=np.array([q[2].get('Li',0.) for q in qs])
        u=np.array([q[5] for q in qs])*ns
        r=linprog(u-(chem.li-v)*li,A_eq=A,b_eq=target,bounds=(0,None),method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
        assert r.success and np.max(abs(A@r.x-target))<1e-7
        # Group by phase formula, with weights in total atoms. This avoids cell-size dependence.
        weights=collections.defaultdict(float)
        for q,x,n in zip(qs,r.x,ns):
            if x>1e-10:weights[q[1]]+=x*n
        return dict(weights),float(r.x@li),float(r.x@u)
    def at(f,p,delta):
        l,nl,ul=decomp(f,p-delta)
        r,nr,ur=decomp(f,p+delta)
        dl=nl-nr;assert dl>1e-7,(f,nl,nr)
        assert nl>=parse(f)['Li']-1e-5 and nr<=parse(f)['Li']+1e-5,(f,nl,nr)
        pp=chem.li-(ul-ur)/dl
        assert abs(p-pp)<1.e-6,(f,p,pp)
        def record(a,b):return {k:round((b.get(k,0.0)-a.get(k,0.0))/dl,7) for k in sorted(a.keys()|b.keys()) if abs(b.get(k,0)-a.get(k,0))>1e-7}
        z=record(l,r)
        return dict(first_V=round(p,8),recovered_V=round(pp,8),Li_before=round(nl,8),Li_nominal=parse(f)["Li"],Li_after=round(nr,8),Li_step_total=round(dl,8),net_atoms_per_Li=z)
    def freeze(f):
        p=chem.onset(f)
        n=at(f,p,2.e-4);q=at(f,p,5.e-5)
        assert n['net_atoms_per_Li']==q['net_atoms_per_Li'],f
        el=tuple(sorted(parse(f)))
        A,U=chem.mat(el)
        low=chem.li-opt([1.0 if e=='Li' else 0.0 for e in el],A,U,eq=([vec(f,el)],[chem.F(f)]))
        n['nominal_Li_retention_lower_V']=round(low,8)
        n['nominal_Li_retention_width_V']=round(p-low,9)
        assert p-low>-1.e-7
        n['no_finite_nominal_plateau']=p-low<1.e-7
        assert n['no_finite_nominal_plateau']==(n['Li_before']>n['Li_nominal']+1e-6)
        assert math.isclose(n['Li_before'],q['Li_before'],abs_tol=1.e-6) and math.isclose(n['Li_after'],q['Li_after'],abs_tol=1.e-6)
        return n
    tab={};control=freeze(HOST)
    for s in OX:
        a,m,*_=case(s)
        x,y=freeze(a),freeze(m)
        equal=abs(x['first_V']-y['first_V'])<=.002
        same=x['net_atoms_per_Li']==y['net_atoms_per_Li']
        tab[s]=dict(X=x,M=y,same_onset=equal,same_net_vector=same,same_Li_step=abs(x['Li_step_total']-y['Li_step_total'])<1.e-6)
    ok={s:q for s,q in tab.items() if q['same_onset']}
    summary=dict(n_same_boundary=len(ok),n_same_vector_of_same=sum(q['same_net_vector'] for q in ok.values()),n_different_amount_at_same_boundary=sum(not q['same_Li_step'] for q in ok.values()),n_matching_host_among_same=sum(abs(q['X']['first_V']-control['first_V'])<=.002 for q in ok.values()),n_distinct_when_same_at_4_decimals=len({round(q['X']['first_V'],4) for q in ok.values()}),vector_mismatches=[s for s,q in tab.items() if not q['same_net_vector']],amount_changes_among_same=[s for s,q in ok.items() if not q['same_Li_step']])
    summary['both_zero_width']=[s for s,q in tab.items() if all(q[k]['no_finite_nominal_plateau'] for k in ['X','M'])]
    summary['only_one_zero_width']=[s for s,q in tab.items() if q['X']['no_finite_nominal_plateau']!=q['M']['no_finite_nominal_plateau']]
    summary['n_finite_plateau_pairs']=sum(not q['X']['no_finite_nominal_plateau'] and not q['M']['no_finite_nominal_plateau'] for q in tab.values())
    summary['n_same_when_finite']=sum(not q['X']['no_finite_nominal_plateau'] and not q['M']['no_finite_nominal_plateau'] for q in ok.values())
    print(summary)
    print('Nb2O5',tab['Nb2O5'])
    print('first amount example',next(((s,q) for s,q in ok.items() if not q['same_Li_step']),None))
    save(dict(summary=summary,pairs=tab,host=control,description='Post hoc. Assemblage at the calculated first Li-loss boundary +/-0.2 and +/-0.05 mV. Net amounts in total phase atoms per released Li, grouped by reduced phase name. Li_step_total is the discrete thermodynamic step per four-formula starting composition. The closed hull support range uses constrained chemical potentials (zero-width tolerance 1e-7 V). One optimizer solution. It is not a measured amount, or a proof of a unique microscopic mechanism.'),out)
if __name__=='__main__':obtain(sys.argv[1])
