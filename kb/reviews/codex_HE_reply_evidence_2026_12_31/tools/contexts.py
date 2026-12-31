"""Targeted interpretation checks. All variations in this script are post hoc.
Use only the local phase table, local LP and existing samples. No external service.
"""
from he_common import *
from dual import Chem,unit,counts,atoms,np,vec,opt
import perturbed as per
from corrections import norm,subset
from collections import Counter
def edgecheck():
    # Re-run the original primal LP to find endpoints; then use the dual to verify
    # that the best electrode-only or electrolyte-only energy really attains the optimum.
    sys.path.insert(0,str(ROOT/'tools/cascade'))
    import neutral_recalc as code
    h=code.snapshot(str(DB),'GGA_GGA+U')
    n=Counter();none=Counter();sets=Counter();declared=0
    examples=[];grid=[]
    for j in range(200):
        h.shake(j)
        for s in NEW:
            x,m,*_=case(s)
            for lane in NI:
                b,v=ALL_LANES[lane]; fractions=[]
                for role,f in [('X',x),('M',m)]:
                    e,w,_=h.react(parse(f),parse(b),v)
                    assert abs(e-V['bands'][f][lane][j])<=5.001e-7
                    if w<=1e-6 or w>=1.-1e-6:
                        end='electrolyte_alone' if w>=1-1e-6 else 'electrode_alone'
                        key=' '.join((s,role,lane,end))
                        n[key]+=1;fractions.append(role)
                        examples.append([j,s,role,lane,end,round(w,9)])
                    declared+=1
                if fractions:
                    none[s+' '+lane]+=1
                    grid.append([j,s,lane])
        h.shake(None)
    # For every exact endpoint returned, independently find whether another mixture can tie it.
    # At the known minimum g, impose the energy equality using the original un-normalized phases.
    # The objective maximizes electrode fraction at this energy (all observed endpoints have no electrode).
    per.setup()
    maxele=0.; singles=0; check=0
    for j,s,role,lane,kind,w in examples:
        a=case(s)[0 if role=='X' else 1];b,v=ALL_LANES[lane]
        z=np.random.default_rng([20261228,j]).normal(0,.024,len(per.choices))
        c=object.__new__(Chem)
        c.db=[(set(p[2]),p[2],(p[5]+z[i])*p[3]) for i,p in enumerate(per.choices) if p[6] is not None and p[6]<=.12]
        c.li=per.choices[per.muindex][5]+z[per.muindex]
        g=c.rx(a,b,v)
        assert abs(g-min(per.endpoint(c,a,v),per.endpoint(c,b,v)))<1e-8
        atomsset=tuple(sorted((set(parse(a))|set(parse(b)))-{'Li'}))
        el=('Li',)+atomsset;mat,cost=c.mat(el)
        mu=c.li-v
        x,y=vec(a,el),vec(b,el);nx=x[1:].sum();ny=y[1:].sum()
        refx=(c.F(a)-mu*x[0])/nx;refy=(c.F(b)-mu*y[0])/ny
        Q=np.column_stack((mat[:,1:].T,x[1:]/nx-y[1:]/ny))
        equality=np.vstack([Q,np.r_[cost-mat[:,0]*mu,refx-refy]])
        rhs=np.r_[x[1:]/nx,g+refx]
        mx=opt([0.]*len(cost)+[1.],None,None,[(0,None)]*len(cost)+[(0,1)],eq=(equality,rhs))
        maxele=max(maxele,mx)
        singles+=int(mx<1e-6)
        for k in [Chem.mat,Chem.rx,Chem.F]:k.cache_clear()
        check+=1
    return dict(n_draw_energy_replays=declared,noninterior_per_formula_and_lane=dict(n),noninterior_either_by_pair=dict(none),any_endpoint_pair_draws=len(grid),n_cases=check,n_forced_no_electrode=singles,max_possible_electrode_fraction_at_endpoint=maxele,sample_list=examples)
def main(path):
    src=Chem()
    without=subset(src,[(f,c,e) for f,c,e in src.db if norm(c)!=norm(parse('Li3PO4'))])
    result={}
    for l in SIDES:
        b=CLOSED[l]
        def rx(f):return src.rx(f,b)
        def bare(f,elem,n,q):
            p=parse(f);p.pop(elem);p['S']-=n*q/2
            return unit(p)
        by={}
        for s,r in OX.items():
            x,m,a,p,u,po,lo=case(s)
            def dilute(f,t):
                c=parse(f);h=parse(HOST)
                return unit({i:h.get(i,0)*(1-t)+c.get(i,0)*t for i in set(h)|set(c)})
            xs={}
            for t in [.5,.25]:
                xs['O_'+str(t)]=rx(dilute(x,t))-rx(dilute(m,t))
                xs['site_'+str(t)]=rx(dilute(p,t))-rx(dilute(u,t))
            ex=lambda f:src.rx(f,b,excess=True)
            xs['site_excess']=ex(p)-ex(u);xs['O_excess']=ex(x)-ex(m)
            xs['O_full']=rx(x)-rx(m)
            xs['O_without_phosphate']=without.rx(x,b)-without.rx(m,b)
            xs['O_first']=rx(a)-rx(HOST)
            xs['site_noO']=rx(p)-rx(u)
            for label,f in [('P',p),('Li',u)]:
                xs['M_given_'+label]=rx(f)-rx(bare(f,r['metal'],r['n'],r['q']))
            xs['charge_only_P_to_Li']=xs['site_noO']-xs['M_given_P']+xs['M_given_Li']
            by[s]=xs
        result[l]={'new':{k:counts({s:by[s][k] for s in NEW}) for k in xs},'all':{k:counts({s:by[s][k] for s in OX}) for k in xs}}
        result[l]['where_adverse_without_phosphate']=[s for s in NEW if by[s]['O_without_phosphate']<=0]
        result[l]['all_metal_remainders_meV']=triple(1000*by[s]['M_given_'+j] for j in ['Li','P'] for s in OX)
        for k in ['site_excess','site_0.25','site_0.5']:assert result[l]['all'][k]['plus']==36
        print(l, result[l]['new']['O_without_phosphate'],result[l]['where_adverse_without_phosphate'],result[l]['all_metal_remainders_meV'],flush=True)
    result['conditions']='Only nominal adopted compositions. Withdrawing all Li3PO4 structures on BOTH sides is a sensitivity experiment. It does not isolate Li3PO4 causally or represent an alternate functional.'
    result['edgecheck']=edgecheck()
    print({k:v for k,v in result['edgecheck'].items() if k!='sample_list'},flush=True)
    save(result,path)
if __name__=='__main__':main(sys.argv[1])
