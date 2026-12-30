"""Text-only rule from registration sections 2-4. No project imports or results.
DEVELOPMENT_DATA_ONLY, physics_result false. Numbers on input are decimal strings.
"""
from decimal import Decimal as D, getcontext
from copy import deepcopy
import json
getcontext().prec=64
cells=(8,12,14)
seeds=('s202','s101')
where=[('s202',8),('s202',8),('s202',8),('s101',8),('s202',12)]
def limits(v,s):
    a,b,c=map(D,v)
    span=max(a,b,c)-min(a,b,c)
    jump=abs(b-c)
    line=jump<D('.22')*abs(a-c)+2*s
    return [max((span+2*s)*k,D(0) if line else jump*f) for k,f in
            [(D('2.33'),D('10.5')),(D('1.56'),D(7))]],line

def grade(d):
    base=d['base']
    if any(x is None for y in base.values() for x in y):return dict(result='HOLD')
    differences=[D(z)-D(base[s][cells.index(c)]) for (s,c),z in zip(where,d['shift']) if z is not None]
    if len(differences)<3:return dict(result='HOLD')
    rms=(sum(x*x for x in differences)/len(differences)).sqrt()
    tests=[limits(base[s],rms) for s in seeds]
    e=[max(t[0][i] for t in tests) for i in (0,1)]
    z=dict(rms=str(rms),err=list(map(str,e)),line=[t[1] for t in tests])
    z['se']=[[t[0][i]<=(1-D(base[s][i]))/10 for i in (0,1)] for s,t in zip(seeds,tests)]
    z['old']=[abs(D(base[s][1])-D(base[s][2]))<=D('.05') and abs(D(d['solid'][s][1])-D(d['solid'][s][2]))<=D('.01') for s in seeds]
    def beyond(a,sa,b,sb):
        if a is None:return None
        return abs(D(a[0])-D(b))>D(sa) or abs(D(a[1])-D(sb[0]))>D(sb[1])
    z['friction']=[beyond(d[k],'.05',base['s202'][0],(d['solid']['s202'][0],'.01')) for k in ('mu0','mu25')]
    z['speed']=beyond(d['slow'],'.025',base['s202'][0],(d['solid']['s202'][0],'.005'))
    if rms>=D('.016'):return dict(z,result='scatter')
    if e[0]<=D('.05'):return dict(z,result='8',runs=8)
    if e[1]<=D('.05'):
        gap=abs(D(base['s202'][1])-D(base['s101'][1]))
        runs=3 if gap<=D('.028') else 5 if gap<=D('.056') else 8 if gap<=D('.084') else 'box'
        return dict(z,result='12',runs=runs)
    # Grain selection needs a delta vector per failing packing. Interpret uniform support
    # across all candidates below. The rule for different failing packings is unspecified.
    delta=list(map(D,d['delta']))
    denom=sum(x*x for x in delta)
    n=(sum(map(abs,delta))**2/denom if denom else None)
    return dict(z,result='grid',neff=str(n),few=(n<=5 if n is not None else None))

def make(x=('.90','.91','.91'), offset='0',spread='0',missing=0,n=4):
    row=lambda off:[str(D(v)+D(off)) if v is not None else None for v in x]
    base={'s202':row('0'),'s101':row(offset)}
    solid={s:['.85','.85','.85'] for s in seeds}
    shifts=[str(D(base[s][cells.index(c)])+D(spread)) for s,c in where]
    if missing:shifts[-missing:]=[None]*missing
    return dict(base=base,solid=solid,shift=shifts,mu0=[base['s202'][0],'.85'],mu25=[base['s202'][0],'.85'],slow=[base['s202'][0],'.85'],
                delta=['.001']*n+['0']*(16-n))
def cases():
    q={}
    for label,r in [('inside8','.02145'),('outside8','.02147'),('inside12','.03205'),('outside12','.03206')]:
        q[label]=make(('.90',str(D('.90')+D(r)),str(D('.90')+D(r))))
    for i,g in enumerate(('.028','.028001','.056','.056001','.084','.084001')):
        q['seed'+str(i)]=make(('.80','.83','.83'),offset=g)
    for i,g in enumerate(('.01599','.016','.016001')):
        q['scatter'+str(i)]=make(('.90','.90','.90'),spread=g)
    for i in (1,2,3,5):q['missing'+str(i)]=make(missing=i)
    q['no_base']=make()
    q['no_base']['base']['s101'][2]=None
    q['fallback_pass']=make(('.90','.90','.905'))
    q['fallback_fail5']=make(('.90','.90','.908'),n=5)
    q['fallback_fail6']=make(('.90','.90','.908'),n=6)
    q['line_equal']=make(('.90','.9195','.925'))
    q['line_under']=make(('.90','.91950001','.925'))
    q['line_over']=make(('.90','.91949999','.925'))
    q['one_high']=make()
    q['one_high']['shift'][0]='.911'
    for tag,amt in [('equal','0'),('over','.000001'),('near','.0000000000001')]:
        a=make(('.90','.90','.95'))
        a['mu0']=[str(D('.950')+D(amt)),'.85']
        a['mu25']=['.90',str(D('.860')+D(amt))]
        a['slow']=[str(D('.925')+D(amt)),str(D('.855')+D(amt))]
        a['solid']['s202'][2]='.86'
        q['limits_'+tag]=a
    q['fixed']=make(('.9','.9','.9'))
    q['no_aux']=make()
    for k in ('slow','mu0','mu25'): q['no_aux'][k]=None
    q['solid_only']=make()
    q['solid_only']['solid']['s101'][2]='.81'
    q['different']=make()
    q['different']['base']['s101']=['.90','.92','.96']
    return q
if __name__=='__main__':
    print('Independent predictions, decimal text; three or more repeats required.')
    for k,v in cases().items():
        print(k,json.dumps(grade(v),sort_keys=True))
