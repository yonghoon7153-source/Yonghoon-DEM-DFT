"""Public comparisons vs independently aggregated measurements. No solver, no external I/O.
All contrast signs below are to minus from. Population CV per frame, then frame mean.
"""
import sys, json
import numpy as np
from scene_check import source, RUN, STOP, RDIR, table, frames, strict, cv, CG

def contact_alloc(scene):
    t,r,x=scene
    e=t==3
    a=t[~e]==1
    b=~a
    re=r[e]
    p=r[~e]
    core=np.where(a,4.5,2.)
    h=np.maximum(0.,(p/CG)**3-core**3)
    assert np.max(abs(re/CG-1))<1.e-12
    i,j,rat=strict(x[e],re,x[~e],p)
    n=np.bincount(j,minlength=len(a))
    touched=np.bincount(i,minlength=len(re))
    # Different deterministic attributions. Not estimates of force or ownership.
    split=np.bincount(j,weights=1./touched[i],minlength=len(a))
    rank=np.lexsort((j,rat,i))
    keep=rank[np.r_[True,np.diff(i[rank])>0]]
    closest=np.bincount(j[keep],minlength=len(a))
    assert sum(closest)==np.count_nonzero(touched)
    assert abs(sum(closest)-sum(split))<1e-7
    return [cv(n[a]+h[a]),cv(split[a]+h[a]),cv(closest[a]+h[a]),
            cv(n[b]),cv(n[b]+h[b]),cv(n[a]),np.mean(n[a]==0),np.mean(n[b]==0),
            cv((n+h)/(core**2)),cv(n+h),100.*np.count_nonzero(touched)/(4.*np.sum((p/CG)**2))]

def fmt(*vs):
    return ' '.join('%.6f'%v for v in vs)

def main(z):
    q=json.loads((RDIR/'result_partial.json').read_text(encoding='utf8'))
    d=q['size']
    m=q['small']
    u=q['uniformity']
    print('DEVELOPMENT_DATA_ONLY. Public source contrasts in percent / percentage points unless CV or stated.')
    print('C1-C3: d, onU, projected U/onU, U projected, C-U projected, U cl, N0 cl, C-U cl, U-N0 cl')
    for i in range(3,-1,-1):
        print(d['d'][i],fmt(d['onU'][i],d['U'][i]/d['onU'][i],d['U'][i],d['C'][i]-d['U'][i],
                          d['clU'][i],d['clN'][i],d['clC'][i]-d['clU'][i],d['clU'][i]-d['clN'][i]))
    print('4->1 contrasts U,N0,U-N0',fmt(*[d[k][0]-d[k][-1] for k in ['clU','clN','gU']]))
    # Historical published means, not an assumed new 1 um simulation:
    # docs/reviews/mixer_b2_pair_return_20261124/b2_u_c_contacts.json L53 and L59;
    # particle counts checked against the factor and mixer_fr030_readback_20261201/README.md L19.
    factor=99158/(4*(134*81+708*16))
    print('1 um projected U,C from rounded on, original on, and 146 rpm rounded on (readback L60)')
    for p,q0,fast in zip((.1099,.1500),(.10993384295770386,.14997045119909638),(.05724,.08758)):
        print(fmt(100*factor*p,100*factor*q0,100*factor*fast))
    observed={k:table(z,k) for k in RUN}
    print('100-row CSV aggregated vs public means')
    for arm,arr in observed.items():
        if arm=='N':
            assert abs(arr['cl'].mean()*100-d['clN'][1])<1.e-10
            assert abs(arr['contact_area_pct'].mean()-d['N'][1])<1.e-10
            print('N cl and projected verified')
            continue
        r=m[RUN[arm]]
        errs=[]
        for key,target,scale,tol in [('cl','cl',100,.0005),('on','on',100,.0005),
            ('contact_area_pct','proj',1,.0005),('bare_P','bare_P',100,.005),
            ('bare_S','bare_S',100,.005),('big','big',100,.005),('cov','cov',100,.0005),
            ('mean_size','mean_size',1,1e-12),('n_se','n_se',1,1e-12)]:
            errs.append(abs(arr[key].mean()*scale-r[target]))
            assert errs[-1]<=tol+1e-12,(arm,target,errs[-1])
        print(arm,'matches within printed precision',len(errs),'max gap',fmt(max(errs)))
    print('C4: 100 rows. x, U, accounting only, observed all-SE cl, net beyond accounting, all-SE on, CV20 and CV20/random from public summary')
    for arm,x in [('U',0.),('C',0.),('X25',.25),('X50',.5)]:
        base=observed['U']['cl'].mean()*100
        whole=(1-x)*observed[arm]['cl'].mean()*100
        info=u[RUN[arm]]['20']
        print(arm,fmt(x,base,(1-x)*base,whole,whole-(1-x)*base,
                  (x+(1-x)*observed[arm]['on'].mean())*100,info['cv'],info['cv']/info['rnd']))
    print('C5: 77,146,146 followed by 77. projected, cl, bare 9, largest share')
    for arm in ['U','C']:
        for typ in ['M83','M30','HL']:
            a=m[typ+'_'+arm]
            print(typ+'_'+arm,fmt(*(a[x] for x in ['proj','cl','bare_P','big'])))
    # Fast zero adhesion is reported in README section 2-5 only, rounded to one decimal.
    slow0=observed['N']['cl'].mean()*100
    fast0=26.0
    for arm in ['U','C']:
        slow=m['M83_'+arm]['cl']
        fast=m['M30_'+arm]['cl']
        print('speed',arm,'delta, N0 delta, excess slow, fast, change',fmt(fast-slow,fast0-slow0,
               slow-slow0,fast-fast0,(fast-fast0)-(slow-slow0)))
    print('C6: available quarter-mean cross-check on public summaries. Not a frame-level validation.')
    for arm,row in q['filling_order_last_turn_in_quarters'].items():
        if arm=='columns': continue
        print(arm,'projected, CV20, bare9, last quarter bare9',fmt(
              m[arm]['proj'],u[arm]['20']['cv'],m[arm]['bare_P'],row['bare_9um'][-1]))
        avg=np.mean(row['cv20'])
        gap=avg-u[arm]['20']['cv']
        print('quarter-CV average, minus full, exceeds 0.0005 print tolerance:',fmt(avg,gap),abs(gap)>.0005000000001)
        if arm in [RUN['C'],RUN['U']]:
            csv=observed[arm[-1]]
            for col,alias,scale,tol in [('cl','cl',100,.05),('contact_area_pct','contact',1,.005),
                                         ('bare_P','bare_9um',100,.05)]:
                assert max(abs(csv[col].reshape(4,25).mean(1)*scale-row[alias]))<=tol+1.e-10
            print('cl, projected and bare9 match CSV in each of four quarters')
        assert abs(np.mean(row['contact'])-m[arm]['proj'])<=.00551
    print('C8 and stop sensitivity. CV9 total: per neighbor, equal split, closest normalized distance.')
    print('Then CV4 free and total, CV9 free, bare9 and bare4 (fractions), all AM per core area and absolute CV, external projected percent')
    for stop,arms in [(False,['U','C','X25','X50']),(True,STOP)]:
        vals={}
        for arm in arms:
            vv=np.array([contact_alloc(f) for f in frames(z,arm,stop)])
            vals[arm]=vv
            print('stop' if stop else 'moving',arm,fmt(*vv.mean(0)))
        if stop:
            print('Stopped change in external projected %p, C-U slow, C-U fast, fast-slow U, fast-slow C:',
                  fmt(*[(vals[a][:,-1]-vals[b][:,-1]).mean() for a,b in [('C','U'),('FC','FU'),('FU','U'),('FC','C')]]))
        else:
            print('X50 - U aggregate and free CV9',fmt(*(vals['X50']-vals['U']).mean(0)[[0,5]]))
            print('X50 - U leave-one-paired-time-out range (sensitivity only)')
            for col in [0,5]:
                v=(vals['X50']-vals['U'])[:,col]
                loo=(v.sum()-v)/(len(v)-1)
                print(col,fmt(loo.min(),loo.max()))
            print('9 um below U, of 10 samples, X25 then X50 (total, free)')
            for arm in ['X25','X50']:
                print(arm,*np.sum(vals[arm][:,[0,5]]<vals['U'][:,[0,5]],axis=0))
if __name__=='__main__':
    with source(sys.argv[1]) as z: main(z)
