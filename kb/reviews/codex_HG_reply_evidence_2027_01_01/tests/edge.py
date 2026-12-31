"""Boundary, criterion and geometry probes. Numbers generated analytically or by fake_table."""
from hg_common import *
from itertools import product
def near(x,y,t=1.e-10):return abs(x-y)<t
def mode():
    with tempfile.TemporaryDirectory(prefix='edges-') as d:
        p=M.Pool(input_only(d));s=p.sp['na_ec'];a=p.start(p.starts['na_ec'][0]);ref=p.gref['na_ec']
        # Real EC ring, no energy calculation. Build infinitesimal Cartesian vectors.
        def stretch(key):
            i,j,_=s['bonds'][key];u=[a[i][1][k]-a[j][1][k] for k in range(3)];u=[x/math.hypot(*u) for x in u]
            return [[x*((z==i)-(z==j)) for x in u] for z in range(len(a))]
        def proj(vec,i,j):
            # Direct central difference of the length after displacement, normalized.
            points=lambda u:[[x+u*z for x,z in zip(atom[1],ds)] for atom,ds in zip(a,vec)]
            r=lambda x:math.dist(x[i],x[j])
            return abs(r(points(1e-5))-r(points(-1e-5)))/(2.e-5*math.sqrt(2*sum(c*c for v in vec for c in v)))
        v=stretch('c1');w=stretch('e1')
        vec=[[c+.9*d for c,d in zip(row,col)] for row,col in zip(v,w)]
        maxerr=max(abs(M.share(a,q,i,j)-proj(q,i,j)) for q in [v,w,vec] for i,j,_ in s['bonds'].values())
        sh=R.shape(s,a,[0.,0.,1.]+[0.]*(len(a)-3))
        xx={'kind':'t','bond':'e1','mult':2}
        state,msg=R.state_of(s,xx,sh,[-420.,60.],vec,a)
        bad,note=M.fit(s,state,a,[0.,0.,1.]+[0.]*(len(a)-3),vec,ref)
        emit('G01_real_EC_virtual_displacements',max_abs_vs_central_difference=maxerr,c1_pure_share=M.share(a,v,2,3),requested='e1',elected=state,reason=msg,fit_errors=bad,reported=note)
        assert maxerr<1.e-8 and near(M.share(a,v,2,3),1.) and note.get('함께') and not bad
        f=lambda z:R.state_of(s,xx,sh,z,v,a)[0]
        emit('G02_imaginary_convention',at_minus_100=f([-100.]),below_noise=f([-110.,-20.]),extra=f([-110.,-31.]),minus_99=f([-99.]))
        # A controlled equal maximum. Bond-name order is the sole changed variable.
        toy=[('C',[0,0,0]),('O',[1,0,0]),('O',[0,1,0])]
        mot=[[0.,0.,0.],[1.,0.,0.],[0.,1.,0.]]
        def tie(keys):
            h={k:[0,{'c1':1,'c2':2}[k],1.] for k in keys}
            return R.state_of({'bonds':h},xx,{},[-300.],mot,toy)[0]
        emit('G03_two_equal_largest_stretches_unsymmetrized',first=tie(('c1','c2')),reversed=tie(('c2','c1')))
        # All atoms of a two-P cluster must be bound. Displace only its last metal.
        s=p.sp['na3_pf6_2'];a=p.start(next(x for x in p.starts['na3_pf6_2'] if x['kind']=='p'))
        bad0,note=M.fit(s,'p',a,None,None,p.gref['na3_pf6_2']);a[s['metal'][-1]]=('Na',[60.,60.,60.])
        bad,note=M.fit(s,'p',a,None,None,p.gref['na3_pf6_2'])
        emit('G04_multi_Na',intact=bad0,after_last_Na_moved=bad)
        assert any('Na2' in t for t in bad)
        T=M.fake_table(B={'f1':.2});T['t:f1'][0]['끝']=None
        y=M.salts({'na3_pf6_2':s},{'na3_pf6_2':T})['na3_pf6_2']
        emit('G05_unverified_salt_and_b',t_displayed_when_unlinked=y['ωB97X-V'].get('t:f1') is not None,b_displayed=y['ωB97X-V'].get('b') is not None,note=y.get('살펴볼_것'))
def numeric():
    s={'name':'synthetic','bonds':{'c1':[1,2,1.3]},'same':{},'cation':'Na'}
    N=lambda e:M.numbers(s,M.fake_table(E1=e,B={'c1':.18}))
    for base in (0,.05,-.45,.25,-.4,.57,.15,.75,1.1,-1.):
        j=pair(N(base+.15),N(base))[E]
        if ordered(j[OK]):
            emit('G06_0p15_full_arithmetic',base=base,other=base+.15,decision=j)
            break
    # Left edge of bisection. The reciprocal time is strictly convex.
    lam=.5;kc=1+1.e-9;bar=M.KT*math.log(M.KTH/kc);k=M.KTH*math.exp(-bar/M.KT)
    lo=M.rate(-lam,0.,lam,k);left=M.rate(-lam-.08,0.,lam,k)
    assert lo<1<left and M.onset(0.,lam,[bar],1.) is None
    emit('G07_near_critical_rate',lambda_total=lam,kc=k,target=1.,left_limit=lo,earlier=left,returned=M.onset(0.,lam,[bar],1.))
    # k_c sum underflow, pathological records only.
    try: v=M.onset(0.,1.,[25.],1.);res=repr(v)
    except Exception as e:res=type(e).__name__
    emit('G08_extreme_barrier_only',result=res)
    # Sufficiently different geometries: choosing on core instead of final full.
    t=M.fake_table(B={'c1':.23})
    d=t['b'][0];u=deepcopy(d);u['id']='b_second'
    for f in ('v','m'):
        for l in ('','10','65'):u[f+l]+=.02/EV
        d[f+'f']+=.10/EV;u[f+'f']-=.09/EV
    t['b'].append(u)
    n=M.numbers(s,t)
    emit('G09_rerank_within_b',full_selected=n['온전한_기저'],reported_id=n['구조']['v']['b'],full_min=min(t['b'],key=lambda r:r['vf']+r['dG'])['id'],miss=n['모자람'])
    # Deliberately absent denominator: actual missing jobs should not be inferred from a count alone.
    for D1,tag in [(.049,'below'),(.051,'above')]:
        a=['na_ec','na_fec','na_emc']
        T={m:M.fake_table() for m in a}
        T[a[0]]['b'][0]['c3t']+=D1/EV
        r=M.reference(T,a)
        emit('G10_T1_'+tag,method=r['쓴_기준'],counts=[len(w['짝']) for w in r['방법'].values()])
    # Reference selection common-mode energy: near HF agreement is not orbital proof.
    a=['na_ec','na_fec','na_emc'];t={m:M.fake_table() for m in a}
    for n in a:
        t[n]['b'][0].update(x4_hf=.001)
    r=M.reference(t,a)
    emit('G11_QZ_shift_common',per_method=[w['ok'] for w in r['방법'].values()],note='Different basis. No same-basis HF check exists for x4.')
    # Verify that no score is fabricated when a grid value is None.
    x=N(0);x['λ_안']=-.5;u=pair(x,N(-.7))[U]
    emit('G12_nonpositive_total_lambda',label=u[OK],why=u.get('까닭'))
    assert u[OK]==H
if __name__=='__main__':
    mode();numeric()
