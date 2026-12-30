"""MIXPILOT-1230. Private input stays in memory. Only derived audit aggregates are printed.
DEVELOPMENT_DATA_ONLY. Run this script from the review tree root, passing the local ZIP.
"""
import sys, csv, hashlib, io, math, zipfile, itertools, collections
from pathlib import Path
import numpy as np
import scipy
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ID='a3713d189dc92a9f16c512e2131a7c2affc401a540172c2b3670a83effb2b408'
RDIR=Path('docs/data/mixer_size_pilot_20261229')
CG=151.4e-6
RUN={'U':'M83_U','C':'M83_C','X25':'X25_C','X50':'X50_C','N':'SE2_N0'}
STOP={'U':'M83stop_U','C':'M83stop_C','X25':'X25stop_C','X50':'X50stop_C','FU':'M30stop_U','FC':'M30stop_C'}
def source(file):
    f=Path(file)
    assert hashlib.sha256(f.read_bytes()).hexdigest()==ID
    z=zipfile.ZipFile(f)
    assert len(set(z.namelist()))==len(z.namelist()) and z.testzip() is None
    return z

def table(z,code):
    rows=list(csv.DictReader(io.StringIO(z.read(RUN[code]+'_last100.csv').decode('utf-8-sig'))))
    assert len(rows)==len(set(x['step'] for x in rows))==100
    data={k:np.array([float(row[k]) for row in rows]) for k in rows[0]}
    assert (np.diff(data['step'])>0).all()
    return data

def frames(z,code,stop=False):
    names=STOP if stop else RUN
    pref=('stop/' if stop else 'frames/')+names[code]+'_'
    files=sorted(n for n in z.namelist() if n.startswith(pref) and n.endswith('.npz'))
    assert len(files)==(3 if stop else 10)
    steps=None if stop else table(z,code)['step'][::10]
    for i,name in enumerate(files):
        with np.load(io.BytesIO(z.read(name)),allow_pickle=False) as f:
            step=int(f['step'])
            assert step==int(name.split('_')[-1][:-4])
            assert stop or step==steps[i]
            t=f['type'].astype(int)
            r=f['radius']
            x=f['pos']
            assert x.shape==(len(t),3) and r.shape==t.shape
            assert np.all(np.isfinite(x)) and np.all(r>0) and np.all(np.isfinite(r))
            assert set(t)=={1,2,3}
            yield t,r,x

def strict(x,r,y,s,same=False):
    # Candidate search only. No contact test by proximity to a voxel, no periodic images.
    a=cKDTree(x)
    cap=(max(r)+max(s))*(1.+1.e-12)
    if same:
        i,j=a.query_pairs(cap,output_type='ndarray').T
    else:
        cand=a.sparse_distance_matrix(cKDTree(y),cap,output_type='coo_matrix')
        i,j=cand.row,cand.col
    dx=x[i]-y[j]
    rs=r[i]+s[j]
    h2=np.einsum('ij,ij->i',dx,dx)
    mask=h2<rs*rs
    # Re-evaluate near-boundary pairs with extra mantissa bits.
    near=abs(h2-rs*rs)<1.e-12*rs*rs
    if near.any():
        ii,jj=i[near],j[near]
        wide=x[ii].astype(np.longdouble)-y[jj].astype(np.longdouble)
        w=r[ii].astype(np.longdouble)+s[jj].astype(np.longdouble)
        mask[near]=(wide*wide).sum(axis=1)<w*w
    return i[mask],j[mask],np.sqrt(h2[mask])/rs[mask]

def cv(v):
    return np.std(v)/np.mean(v) if np.mean(v)>0 else np.nan

def thin(deg,m):
    """Exact expected hit fraction after uniformly selecting m of n vertices, no replacement."""
    n=len(deg)
    k=np.arange(deg.max(),dtype=float)
    # Condition on retaining the vertex. All its d neighbors must be missed to make it isolated.
    avoid=np.r_[1.,np.cumprod(np.maximum(0.,n-m-k)/(n-1-k))]
    return np.mean(1-avoid[deg])

def check_toy():
    x=np.array([[0.,0,0],[1.,0,0],[2.,0,0],[3.1,0,0]])
    r=np.full(4,.5)
    assert len(strict(x,r,x,r,True)[0])==0
    r[:3]=.5001
    i,j,_=strict(x,r,x,r,True)
    assert len(i)==2
    deg=np.bincount(np.r_[i,j],minlength=4)
    for m in range(1,5):
        brute=[]
        for sub in itertools.combinations(range(4),m):
            use=set(sub)
            hit={a for p,q in zip(i,j) if p in use and q in use for a in [p,q]}
            brute.append(len(hit)/m)
        assert abs(np.mean(brute)-thin(deg,m))<1e-14

def rec(t,r,x):
    a=t!=3
    p=t[a]==1
    ra=r[a]
    re=r[~a]
    n=len(re)
    assert len(np.unique(re))==1
    i,j,rel=strict(x[~a],re,x[~a],re,True)
    s,b,ratio=strict(x[~a],re,x[a],ra)
    deg=np.bincount(np.r_[i,j],minlength=n)
    touch=np.bincount(s,minlength=n)
    nct=np.bincount(b,minlength=len(ra))
    hit=touch>0
    # Check the SE isolates and SE-to-active flags by independent nearest-neighbor distances.
    nearest=cKDTree(x[~a]).query(x[~a],2)[0][:,1]
    assert np.array_equal(nearest<2*re,deg>0)
    on=np.zeros(n,bool)
    for g in (p,~p):
        assert len(np.unique(ra[g]))==1
        on|=cKDTree(x[a][g]).query(x[~a])[0] < (re+ra[g][0])
    assert np.array_equal(on,hit)
    graph=coo_matrix((np.ones(len(i)),(i,j)),shape=(n,n))
    nc,lab=connected_components(graph,directed=False)
    mass=np.bincount(lab)
    sz=mass[lab]
    assert np.array_equal(sz>1,deg>0) and len(mass)==nc
    cl=np.mean(deg>0)
    proj=100.*np.dot(re[hit],re[hit])/(4*np.dot(ra,ra))
    total_ra=np.dot(ra,ra)
    whole=1-(np.where(p,4.5,2.)*CG/ra)**3
    whole[np.abs(whole)<1e-10]=0
    shell_units=whole*(ra/re[0])**3
    free=n/(n+sum(shell_units))
    split=np.bincount(b,weights=1./touch[s],minlength=len(ra))
    assert abs(sum(split)-sum(hit))<1.e-7
    # Three different notions of coverage. All refer to external, mobile SE contacts.
    half_angle=np.arcsin(re[0]/(ra+re[0]))/2.
    cov=np.dot(nct*ra**2,np.sin(half_angle)**2)/total_ra
    metrics=dict(cl=cl,on=hit.mean(),contact_area_pct=proj,cov=cov,
      bare_P=np.mean(nct[p]==0),bare_S=np.mean(nct[~p]==0),
      big=mass.max()/n,mean_size=n/nc,cn_ss=deg.mean(),n_per_P=nct[p].mean(),
      n_per_S=nct[~p].mean(),n_se=n)
    rest=mass[mass.argsort()[:-1]]
    metrics.update(single=(sz==1).mean(),two=(sz==2).mean(),s3_9=((sz>=3)&(sz<=9)).mean(),
      s10_99=((sz>=10)&(sz<=99)).mean(),s100=(sz>=100).mean(),
      wtmean=sz.mean(),exc_big=(rest@rest)/max(1,rest.sum()),
      cn2=(deg>=2).mean(),bare=np.mean(nct==0),bareA=(ra[nct==0]**2).sum()/total_ra,
      ncv=cv(nct[p]),splitcv=cv(split[p]),pluscv=cv(nct[p]+shell_units[p]),
      weightedcv=cv(split[p]+shell_units[p]),fraction=free,totalcl=cl*free,
      totalon=(1-free)+free*hit.mean(),mass_check=(n+sum(shell_units))/12395.-1,
      multi=np.mean(touch>1),pairs_pct=100.*np.sum(re[s]**2)/(4*total_ra),
      weak_cl=np.mean(np.bincount(np.r_[i[rel<.999999],j[rel<.999999]],minlength=n)>0),
      weak_on=np.mean(np.bincount(s[ratio<.999999],minlength=n)>0),
      plus=cl-np.mean((deg>0)&hit),both=np.mean((deg>0)&hit),
      any_am_in_group=np.mean(np.bincount(lab,weights=hit)[lab]>0),
      mean_P=nct[p].mean(),avg_split=split[p].mean(),one_shell=shell_units[p].mean(),
      free_std=np.std(nct[p]),split_std=np.std(split[p]))
    if n==12395:
        metrics['thin25']=thin(deg,9296)
        metrics['thin50']=thin(deg,6198)
    return metrics

def many(z,stop=False):
    all_data={}
    for code in (STOP if stop else RUN):
        values=[rec(*f) for f in frames(z,code,stop)]
        all_data[code]={k:np.array([q[k] for q in values]) for k in values[0]}
    return all_data

def show(rows,cols,scale=1):
    print('arm',*cols)
    for key,rec in rows.items():
        print(key,*('%.6f'%(np.mean(rec[c])*scale) for c in cols))

def main(z):
    print('MIXPILOT-1230 independent audit. DEVELOPMENT_DATA_ONLY. No raw scene or row output.')
    print('zip digest and CRC verified',ID,'python',sys.version.split()[0],'numpy',np.__version__,'scipy',scipy.__version__)
    check_toy()
    print('PASS exact tangent, chain and combinatorial thinning controls.')
    m=many(z)
    h=many(z,True)
    print('Verified step crosswalk; 5 x 10 matched rotating scenes; 6 x 3 stopped, no stopped CSV.')
    cols=['cl','on','contact_area_pct','bare_P','bare_S','big','mean_size','cn_ss','n_per_P','n_per_S','n_se']
    cols.append('cov')
    errors=collections.defaultdict(list)
    print('CV20 column present?',any('cv' in k.lower() for k in table(z,'U')))
    for k,values in m.items():
        y=table(z,k)
        for col in cols: errors[col].extend(abs(y[col][::10]-values[col]))
    print('Max absolute differences vs CSV (fractions, projected area in %, or counts)')
    for key,v in errors.items():
        print(key,'%.12g'%max(v),'matched',sum(np.array(v)<1e-10),'of',len(v))
    assert set(table(z,'U'))==set(cols)|{'step'}
    assert all(max(v)<1.e-10 for v in errors.values())
    print('Mean of 100 rows, then 10 independently read frames. cl,on,bare,big in fractions; projected in percent.')
    show({k:table(z,k) for k in m},cols[:8])
    show(m,cols[:8])
    print('Motion. Fraction of mobile SE particles by component size, weighted statistics.')
    show(m,['single','two','s3_9','s10_99','s100','big','wtmean','exc_big','cn2','cn_ss'])
    print('Stopped. Same mobile definition.')
    show(h,['cl','on','contact_area_pct','bare_P','bare_S','big','s100','cn_ss','pluscv','weightedcv'])
    for stage,obs in [('moving',m),('stopped',h)]:
        print(stage,'Mobile contacts, duplicate and unique sections, active particles without external SE')
        show(obs,['bare','bareA','multi','pairs_pct','contact_area_pct','both','any_am_in_group'])
        print(stage,'9 um contact counts; equal allocation across adjacent AM, shell volume in mobile-SE units')
        show(obs,['mean_P','avg_split','one_shell','ncv','pluscv','splitcv','weightedcv','free_std','split_std'])
        print(stage,'Geometric shell correction from actual radii. Means in fractions.')
        show(obs,['fraction','totalcl','totalon','mass_check'])
        print(stage,'largest fraction losing hits at relative overlap margin 1e-6:',
            *[max(np.max(row[k]-row['weak_'+k]) for row in obs.values()) for k in ['cl','on']])
    print('C4: percentage POINT contrasts; 10 frames, no fitting to 100-frame means.')
    u=m['U']['cl']
    c=m['C']['cl']
    for pct in (25,50):
        label='X'+str(pct)
        f=1-pct/100
        x=m[label]['cl']
        gu=m['U']['thin'+str(pct)]
        gc=m['C']['thin'+str(pct)]
        print('shell',pct,'conditional thinning U,C; observed mobile (%)',
           *[round(np.mean(v)*100,6) for v in (gu,gc,x)])
        for order,components in [('remove first',[(f-1)*u,f*(gu-u),f*(gc-gu),f*(x-gc)]),
                                  ('surface first',[(f-1)*u,f*(gc-c),f*(c-u),f*(x-gc)])]:
            assert np.allclose(sum(components),f*x-u,atol=1e-14,rtol=0)
            print(order,'accounting, number, surface contrast, unexplained, net',
                  *['%+.5f'%(np.mean(v)*100) for v in [*components,f*x-u]])
        print('observed above C thinning residual: positive snapshots',int(sum(x>gc)),'of 10; no monotonicity guaranteed')
    print('Sparse sampling: all ten offsets of the available 100 rows; extrema of 10-frame means in %')
    for k in m:
        vals=table(z,k)['cl'].reshape(10,10).mean(0)*100
        print(k,'%.4f %.4f'%(min(vals),max(vals)))
    for denominator in ('mean_P','avg_split'):
        cvcol='ncv' if denominator=='mean_P' else 'splitcv'
        for k in ('X25','X50'):
            kept=m['U'][cvcol]*m['U'][denominator]/(m['U'][denominator]+m[k]['one_shell'])
            print('unchanged U + equal shell, diagnostic only, not mass balanced',k,denominator,'CV %.6f'%np.mean(kept))
if __name__=='__main__':
    with source(sys.argv[1]) as z:
        main(z)
