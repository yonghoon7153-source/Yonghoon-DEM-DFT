"""Independent dual LP. Read local MP tables directly and use all listed structures.
Min reaction = max t subject to A mu <= e and N_i t <= c_i.mu - F_i for i = a,b.
All chemical potentials and t are free except mu_Li fixed at metal energy minus V for open lanes.
c_i is in atoms per cell, F_i the closed hull energy per cell, N_i the atom (open: non-Li) count.
Alternative open reference and equal-height tests are exploratory only. No MLP or DFT.
"""
from he_common import *
import os,lzma,functools
for z in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[z]='1'
import numpy as np,scipy
from scipy.optimize import linprog
cache=functools.lru_cache(maxsize=None)
def unit(s):return tuple(sorted((k,float(v)) for k,v in s.items() if v))
@cache
def comp(s):return unit(parse(s)) if type(s)==str else s
def atoms(t):return sum(v for k,v in comp(t))
def vec(t,els):return np.array([dict(comp(t)).get(k,0.) for k in els])
def opt(obj,A,b,bounds=(None,None),eq=None):
    eq0,eq1=(None,None) if eq is None else eq
    sol=linprog(-np.array(obj),A_ub=A,b_ub=b,bounds=bounds,A_eq=eq0,b_eq=eq1,method='highs',options={'dual_feasibility_tolerance':1.e-9,'primal_feasibility_tolerance':1.e-9})
    assert sol.success,sol.message
    return -float(sol.fun)
class Chem:
    def __init__(self,key='GGA_GGA+U',omit=False):
        self.db=[]
        with lzma.open(DB/f'thermo_{key}.jsonl.xz','rt') as h:
            for line in h:
                p=json.loads(line)
                if not isinstance(p,list) or (omit and p[1]=='LiS4'):continue
                c=p[2];n=sum(c.values());assert math.isfinite(p[5]) and abs(n-p[3])<1e-7
                self.db.append((set(c),c,n*p[5]))
        self.li=min(e/c['Li'] for a,c,e in self.db if a=={'Li'})
    @cache
    def mat(self,els):
        q=[(c,e) for f,c,e in self.db if f<=set(els)]
        return np.array([[c.get(k,0) for k in els] for c,e in q]),np.array([e for c,e in q])
    def bounds(self,els,volt):
        if volt is None:return (None,None)
        return [(self.li-volt,)*2 if a=='Li' else (None,None) for a in els]
    @cache
    def F(self,f,volt=None):
        el=tuple(sorted(set(dict(comp(f)))|{'Li'}))
        A,e=self.mat(el)
        return opt(vec(f,el),A,e,self.bounds(el,volt))
    @cache
    def onset(self,f):
        el=tuple(sorted(dict(comp(f))));A,e=self.mat(el)
        minimize=np.array([-1. if a=='Li' else 0. for a in el])
        return self.li + opt(minimize,A,e,eq=([vec(f,el)],[self.F(f)]))
    @cache
    def rx(self,a,b,volt=None,height=0.,rebase_open=False,excess=False):
        el=tuple(sorted(set(dict(comp(a)))|set(dict(comp(b)))|{'Li'}))
        A,e=self.mat(el)
        na,nb=atoms(a),atoms(b)
        ha,hb=self.F(a,volt if rebase_open else None)+height*na,self.F(b,volt if rebase_open else None)
        if volt is not None:
            na-=dict(comp(a))['Li'];nb-=dict(comp(b))['Li']
        assert na>0 and nb>0
        x,y=vec(a,el),vec(b,el)
        if excess:
            assert volt is None
            return (opt(x,np.vstack([A,-y]),np.r_[e,-hb])-ha)/na
        lhs=np.vstack([np.c_[A,np.zeros(len(e))],np.r_[-x,na],np.r_[-y,nb]])
        rhs=np.r_[e,-ha,-hb]
        return opt([0.]*len(el)+[1.],lhs,rhs,self.bounds(el+('t',),volt))
    def flip(self,a,m,b,k,h=0.):
        # At fixed reference z=E(m | b), the electrode must permit z. Maximize a.mu under that restriction.
        z=self.rx(m,b,None,h)
        el=tuple(sorted(set(dict(comp(a)))|set(dict(comp(b)))|{'Li'}));A,e=self.mat(el)
        assert atoms(a)==atoms(m)
        mx=opt(vec(a,el),np.vstack([A,-vec(b,el)]),np.r_[e,-self.F(b)-atoms(b)*z])
        change=(mx-self.F(a)-atoms(a)*(z+h))/k
        assert abs(self.rx(a,b,None,h+change*k/atoms(a))-z)<1.e-7
        return change
def counts(d):
    vs=list(d.values())
    return dict(n=len(vs),plus=sum(x>1e-8 for x in vs),minus=sum(x< -1e-8 for x in vs),null=sum(abs(x)<=1e-8 for x in vs),range=triple(vs,8))
def main(path):
    chem=Chem();trim=Chem(omit=True);r2=Chem('r2SCAN')
    allc={}
    for key,md in [('values',chem),('r2scan',r2)]:
        discrepancies=[];actual={}
        for f,item in V[key].items():
            actual[f]={}
            for lane in (ALL_LANES if key=='values' else SIDES):
                b,volt=ALL_LANES[lane]
                val=md.rx(f,b,volt)
                actual[f][lane]=round(val,10)
                discrepancies.append((abs(val-item[lane][0]),f,lane))
        t=dict(N=len(discrepancies),max_abs_error_eV=max(discrepancies),over_2e_5=sum(d>2e-5 for d,_,_ in discrepancies))
        print(key,t,flush=True);allc[key]=dict(summary=t,calculated=actual)
        assert not t['over_2e_5']
    o=csvrows(PROP/'cascade_neutral_recalc_2026_12_28_onset.csv')
    on={}
    for ix,(label,c,field) in enumerate([('base',chem,'oxidation_onset_V_vs_Li'),('no_LiS4',trim,'oxidation_onset_without_LiS4_V_vs_Li')]):
        vals={r['composition']:c.onset(r['formula']) for r in o}
        diffs={s:vals[s]-vals[s+'/metal'] for s in OX}
        mshift={s:vals[s+'/metal']-vals['HOST'] for s in OX}
        tabdiff={s:round(float(next(r[field] for r in o if r['composition']==s))-float(next(r[field] for r in o if r['composition']==s+'/metal')),3) for s in OX}
        mx=max((abs(vals[r['composition']]-float(r[field])),r['composition']) for r in o)
        assert mx[0]<7.1e-5 and all((abs(tabdiff[s])>.002)==(abs(diffs[s])>.002) for s in OX)
        on[label]=dict(rows=len(vals),host=vals['HOST'],max_error=mx,oxygen_changes_over_2mV={s:round(g,6) for s,g in diffs.items() if abs(g)>.002},metal_policy_counts=[sum(test(x) for x in mshift.values()) for test in [lambda x:x<-.002,lambda x:x>.002,lambda x:abs(x)<=.002]],n_abs_delta_below_1uV=sum(abs(x)<1e-6 for x in diffs.values()))
        print(label,on[label],flush=True)
        on[label]['onset_V']={s:round(x,8) for s,x in vals.items()}
    allc['onset']=on
    high={};side_results={}
    for side in SIDES:
        b=CLOSED[side]
        pvals={};heights={};controls={};sen={}
        for s,row in OX.items():
            x,m,a,pp,ll,po,lo=case(s)
            n=row['n'];q=row['q'];k=row['k']
            def plain(f):
                p=parse(f);p.pop(row['metal']);p['S']-=q*n/2
                return unit(p)
            li0,p0=plain(ll),plain(pp)
            bare=unit(dict(Li=24+5*n,P=4-n,S=20,Cl=4))
            E=lambda t:chem.rx(t,b)
            T=E(x)-E(HOST);O=E(x)-E(m);site=E(pp)-E(ll)
            F0=E(plain(m))-E(HOST);M=E(m)-E(plain(m))
            assert abs(T-O-F0-M)<1e-8
            s0=E(p0)-E(li0);ms0=(E(pp)-E(p0))-(E(ll)-E(li0))
            assert abs(site-s0-ms0)<1e-8
            pvals[s]=dict(oxide=x,no_oxygen=m,on_P=pp,on_Li=ll,site=row['site'],rx_ox=E(x),rx_noO=E(m),rx_host=E(HOST),rx_Oonly=E(a),O=O,policy_total=T,M_sulfide=M,rest=F0,site_gap=site,site_no_M=s0,site_M_residual=ms0,site_no_M_fraction=s0/site,host_swap_fraction=(E(bare)-E(HOST))/site,total_on_P=E(po)-E(HOST),total_on_Li=E(lo)-E(HOST),O_on_P=E(po)-E(pp),O_on_Li=E(lo)-E(ll),O_first=E(a)-E(HOST),add_M_after_O=E(x)-E(a))
            if s in NEW:
                heights[s]={str(h):round(chem.flip(x,m,b,k,h),8) for h in [0.,.025,.05,.0761,.1,.2,.4]}
                ex=lambda t:chem.rx(t,b,excess=True)
                controls[s]={'O_excess':ex(x)-ex(m),'gap_excess':ex(pp)-ex(ll)}
                for frac in [.5,.25]:
                    def mix(t):
                        hh=parse(HOST);p=parse(t)
                        return unit({a:hh.get(a,0)*(1-frac)+p.get(a,0)*frac for a in set(hh)|set(p)})
                    controls[s]['O_'+str(frac)]=E(mix(x))-E(mix(m))
                    controls[s]['gap_'+str(frac)]=E(mix(pp))-E(mix(ll))
        high[side]=heights;side_results[side]=pvals
        allc['positive_control_counts_'+side]={k:counts({s:r[k] for s,r in controls.items()}) for k in controls[NEW[0]]}
        print(side,'site no M',triple(v['site_no_M_fraction'] for v in pvals.values()),'thresholds',[(h,min((v[h],s) for s,v in heights.items())) for h in heights[NEW[0]]],flush=True)
    allc['closed_eV_per_atom']=side_results;allc['threshold_eV_per_O_conditional_on_noO_height_eV_per_atom']=high
    alt={}
    for s in NEW:
        x,m,*_=case(s);alt[s]={}
        for lane in NI:
            b,v=ALL_LANES[lane]
            z=chem.rx(x,b,v,rebase_open=True)-chem.rx(m,b,v,rebase_open=True)
            alt[s][lane]=round(z,10)
    allc['counterfactual_open_mixing_only_eV_per_nonLi']=alt
    allc['counterfactual_open_mixing_summary']={v:counts({s:m[v] for s,m in alt.items()}) for v in NI}
    allc['db_row_counts']=[len(chem.db),len(r2.db)]
    allc['method']='dual chemical potentials. Per mixed atom or per non-Li mixed atom in the open lanes. Alternate diagnostics are post hoc.'
    print(allc['counterfactual_open_mixing_summary'])
    save(allc,path)
if __name__=='__main__':main(sys.argv[1])
