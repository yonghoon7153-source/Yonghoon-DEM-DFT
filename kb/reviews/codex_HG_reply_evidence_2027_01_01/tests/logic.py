"""Independent Cartesian grid / numerical controls / missingness / table probes."""
from hg_common import *
from itertools import product
def audit_inputs(d):
    parts=input_only(d)
    pool=M.Pool(parts)
    rev=M.Pool(parts[::-1])
    runs=pool.P
    a,b=runs
    rows=[]
    for y in runs:
        rows.append(dict(species=len(y.sp),starts=len(y.doc['starts']),seal=y.seal))
    assert [v['starts'] for v in rows]==[171,33] and [v['species'] for v in rows]==[20,10]
    cc=lambda p:sorted(n for n,s in p.sp.items() if s['cc'])
    assert cc(pool)!=cc(rev)
    meta={n:sorted(k for k in set(a.sp[n])|set(b.sp[n]) if a.sp[n].get(k)!=b.sp[n].get(k)) for n in a.sp.keys()&b.sp.keys()}
    emit('A01_sets',sets=rows,retained_starts=sum(map(len,pool.starts.values())),dropped=sorted((a.sp.keys()|b.sp.keys())-pool.sp.keys()),shared_differences=meta,forward_ref=cc(pool),reversed_ref=cc(rev),supplement_start_ids=sorted(x['id'] for x in b.doc['starts']))
    fg={}
    for n,(sn,expected) in M.G0.items():
        s=pool.sp[sn]; at=s['atoms']
        def tips(x):
            coords=[p for e,p in pool.start(x)]
            # Enumerate C-O-C tips independently, with separate fixed distance tests.
            nb=lambda i,el,r:[j for j,t in enumerate(at) if t==el and i!=j and math.dist(coords[i],coords[j])<r]
            core,=[i for i,e in enumerate(at) if e=='C' and len(nb(i,'O',1.72))==3]
            ends=[j for i in nb(core,'O',1.72) for j in nb(i,'C',1.72) if j!=core]
            return tuple(sorted(len(nb(j,'F',1.70)) for j in ends))
        fg[sn]=[tips(x) for x in pool.starts[sn]]
        assert all(v==expected for v in fg[sn])
    emit('A02_G0_independent_terminal_counts',counts=fg)
    for n in ['na_ec','na_fec','na_emc','na_pc','na_dmc','na_vc','li_ec','li_fec']:
        src=pool.sp[n]['bonds']
        assert all(x.get("bond") in src for x in pool.starts[n] if x['kind']=='t')
    return pool.sp

def pure(sp):
    ns=[n for n,s in sp.items() if s.get('cation') and s.get('carbonyl') and s.get('core',True)]
    assert len(ns)==8
    tabs={n:M.fake_table(E1=.21*i,cat=sp[n]['cation'],name=n,B={k:.2+.04*j for j,k in enumerate(sp[n]['bonds'])}) for i,n in enumerate(ns)}
    for i,n in enumerate(('li_ec','li_fec')):
        tabs[n]=M.fake_table(E1=.4*i,cat='Li',name=n,B={k:.20+.04*j for j,k in enumerate(sp[n]['bonds'])})
    def report(k,T,z=None,extra=None):
        A=M.verdicts(sp,T,synthZ() if z is None else z)
        emit(k,gates=gates(A),na=na_counts(A),global_stop=A['막는_까닭'],extra=extra)
        return A
    A=report('A03_8_carbonates_synthetic_control',tabs)
    assert gates(A)==[True]*4 and sum(na_counts(A)[E].values())==15
    def mute(n,k,lv,tag):
        t=deepcopy(tabs); t[n][k][0].pop(lv)
        return report(tag,t)
    for a in [mute('na_fec','b','x4','A04_CC_missing'),mute('li_fec','p','m65','A05_Li_unused_eps_missing'),report('A06_G0_missing',tabs,{k:v for k,v in synthZ().items() if k!='fec'})]:
        assert na_counts(a)[E]=={H:15}
    a=mute('na_vc','b','m','A07_single_method_missing_only_for_VC')
    assert na_counts(a)[E][H]==5
    T=deepcopy(tabs);T.pop('na_pc'); a=report('A08_PC_missing',T); assert na_counts(a)[E][H]==5
    T=deepcopy(tabs); T['na_fec']['b'][0]['mg']+=.12/EV
    a=report('A09_only_one_functional_clears_G2',T);assert gates(a)==[True,True,False,True] and na_counts(a)[E]=={H:15}
    T=deepcopy(tabs);T['na_emc']['t:c1'][0]['끝']=None
    a=report('A10_G2_without_EMC_push',T)
    assert gates(a)==[True]*4 and na_counts(a)[E][H]==5
    T=deepcopy(tabs);T['li_fec']['b'][0]['m65']+=.04
    a=report('A11_Li_out_of_setting_sign_change',T);assert gates(a)==[True]*4
    T=deepcopy(tabs);T['na_fec']['t:c1'][0]['c3t']+=.07/EV
    A=M.verdicts(sp,T,synthZ());ref=A['대조']['기준 계산']
    assert ref['쓴_기준']=='(T1)' and all(len(y['짝'])==6 for y in ref['방법'].values())
    emit('A12_T1_cascade',method=ref['쓴_기준'],gates=gates(A))
    T=deepcopy(tabs);T['na_fec']['t:c1'][0]['x3_hf']+=.00021
    assert gates(report('A13_HF_TRIPLE_changed',T))[1:3]==[None,None]
    T=deepcopy(tabs);T['na_fec']['t:c1'][0]['c3t']+=.08/EV;T['na_fec']['p'][0]['c3t']+=.08/EV;T['na_fec']['b'][0]['c3t']+=.08/EV
    ref=M.verdicts(sp,T,synthZ())['대조']['기준 계산']
    emit('A14_common_absolute_T1_shift',chosen=ref['쓴_기준'],max_shift_on_reaction=ref['(T1)_로_달라지는_양'])
    T=deepcopy(tabs);T['li_fec']=M.fake_table(-.4,cat='Li')
    assert na_counts(report('A15_Li_reversed',T))[E]=={H:15}

def independent(u,b,L,z):
    # Invert the two-state first passage expression by bisection in g, independent of M.rate.
    kc=math.fsum(M.KTH*math.exp(-max(0,x)/M.KT) for x in b)
    if kc<=z: return None
    def fast(g):
        kp=M.KTH*math.exp(-(L+g)**2/(4*L*M.KT))
        km=M.KTH*math.exp(-(L-g)**2/(4*L*M.KT))
        return kp*kc >= z*(kp+km+kc)
    left,right=-L,3.2
    if not fast(left):return None
    for _ in range(120):
        mid=.5*(left+right)
        if fast(mid): left=mid
        else:right=mid
    return u+left

def scores(sp):
    def N(e=.20,Bs=None,L=1.):
        return M.numbers(sp['na_ec'],M.fake_table(E1=e,B=Bs or {'c1':.05,'e1':.56},lam=L))
    a,b=N(),N(0.)
    expected=set(product(('v','m'),('30','10','65'),(.5,1.),(.5,1.),(1.,.01)))
    assert set(M.CASES)==expected and len(M.CASES)==48
    j=pair(a,b)[U]
    means={};eps30={};d=[];er=[]; keysA=[];keysB=[]
    for f,e,x,y,r in sorted(expected):
        c=f+' '+e
        u=M.score(a,c,x,r); v=M.score(b,c,y,r);d.append(u-v)
        keysA.append((c,x,r));keysB.append((c,y,r))
        for k,calc,l in [(a,u,x),(b,v,y)]:
            ref=independent(k['E1'][c],k['B'][c].values(),k['λ_안']+l,r)
            er.append(abs(calc-ref))
        means.setdefault(f'{x}/{y}',[]).append(u-v)
        if e=='30':eps30.setdefault(f'{x}/{y}@{r}',[]).append(u-v)
    avg=lambda a:{str(k):sum(v)/len(v) for k,v in a.items()}
    emit('B01_mixed_outer',synthetic={'A_E1':.2,'B_E1':0,'both_inner':1.,'both_barriers':[.05,.56]},unique_joint=len(expected),unique_A=len(set(keysA)),unique_B=len(set(keysB)),max_abs_vs_independent=max(er),all_positive=min(d)>0,reader=j,mean_over_all_f_e_r=avg(means),mean_at_30_by_rate=avg(eps30))
    assert ordered(j[OK]) and min(d)>0 and min(avg(means).values())<.15 and max(er)<1.e-10
    D={(f,e):.2-.05 for f in M.FUN for e in M.EPS}
    emit('B02_strict_equality',exact=M.judge(dict.fromkeys(D,.15),[],'up','down','E'),subtraction=M.judge(D,[],'up','down','E'),full_numbers=pair(N(.15),N(0))[E])
    x,y=N(.5,{'c1':.1,'e1':.4}),N(0,{'c1':.45})
    emit('B03_missing_high_side',decision=current(pair(x,y)))
    assert pair(x,y)[B][OK]==H
    x,y=N(.5,{'c1':.10}),N(0,{'c1':.45,'e1':.5})
    emit('B04_missing_low_side',decision=current(pair(x,y)))
    assert ordered(pair(x,y)[B][OK])
    x=N(.5,{'c1':.80});j=pair(x,b)
    emit('B05_unreachable',decision=current(j),why=j[U].get('까닭'))
    assert j[U][OK]==H and M.score(x,'v 30',.5,1.)=='닿지 않는다' and isinstance(M.score(x,'v 30',.5,.01),float)
    x=N(.5,{'c1':-.1});assert x['B']['v 30']['c1']<0 and M.score(x,'v 30',.5,1.)==M.score(N(.5,{'c1':0.}),'v 30',.5,1.)
    emit('B06_negative_clipping',stored_negative=True,clamps_in_rate_only=True)
    L=M.KT*math.log(M.KTH/.75)
    x=N(.5,{'c1':L,'c2':L})
    emit('B07_repeat_bonds',found=list(x['B']['v 30']),one_path_reached=M.score(x,'v 30',.5,1.)!='닿지 않는다',two_paths_reached=M.onset(.5,1.5,[L,L],1.) is not None)
    p=M.fake_table(push=True);d=p['b'][0];d['mf']+=.08/EV
    x=M.numbers(sp['na_ec'],p)
    emit('B08_M_only_basis',full=x['온전한_기저'],missing=x['모자람'],M_change_ignored_eV=.08)
    p=M.fake_table();d=p['b'][0];p['b'].append({**d,'id':'x__b2','v':d['v']-.01/EV,'lam':.3/EV})
    x=M.numbers(sp['na_ec'],p)
    emit('B09_split_minima',picked_b={f:x['구조'][f]['b'] for f in M.FUN},lambda_shared=x['λ_안'],lambda_on_m_selected_geometry_using_configured_v_probe=d['lam']*EV,missing=x['모자람'])
    p=M.fake_table(wide=.08);d=p['b'][0];d['m10']+=.06/EV; d['mf10']=d['mf']+.25/EV
    x=M.numbers(sp['na_ec'],p)
    emit('B10_transfer_of_core_delta',full=x['온전한_기저'],actual_m10_shift=x['E1']['m 10']-x['E1']['m 30'],counterfactual_direct_shift=-.25,missing=x['모자람'])
    p=M.fake_table();del p['o:c1'][0]['m']
    x=M.numbers(sp['na_ec'],p);emit('B11_o_missing',miss=x['모자람'],decision=current(pair(x,b)))
    p=M.fake_table();d=p['t:e1'][0]; d['끝']=None;d['v10']-=.3/EV
    x=M.numbers(sp['na_ec'],p);emit('B12_non30_minimum',unverified_e1_is_lower=x['B']['v 10']['e1']<x['B']['v 10']['c1'],miss=x['모자람'])
    # sign sensitivity across functionals and epsilon
    x=N();x['E1']['m 65']=-.01
    emit('B13_sign_flip',E=pair(x,b)[E][OK],score=pair(x,b)[U][OK])
    assert not ordered(pair(x,b)[E][OK])
def main():
    with tempfile.TemporaryDirectory(prefix='logic-') as d:
        sp=audit_inputs(d)
        pure(sp);scores(sp)
if __name__=='__main__': main()
