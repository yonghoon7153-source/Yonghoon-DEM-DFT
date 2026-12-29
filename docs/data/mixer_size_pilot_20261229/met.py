"""한 장면의 접촉 지표 — 등록 판독기 (mixer_contact_reader) 와 같은 접촉 정의: 중심 거리 < 반지름의 합."""
import numpy as np, glob, os, sys, json
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def frame(npz):
    z=np.load(npz); t=z['type']; P=z['pos']; r=z['radius']
    se=np.flatnonzero(t==3); Ps=P[se]; rs=r[se]; n=len(se)
    pr=cKDTree(Ps).query_pairs(2*rs.max()*(1+1e-12),output_type='ndarray')
    d2=((Ps[pr[:,0]]-Ps[pr[:,1]])**2).sum(1); ok=d2<(rs[pr[:,0]]+rs[pr[:,1]])**2; pr=pr[ok]
    nc,lab=connected_components(coo_matrix((np.ones(len(pr)),(pr[:,0],pr[:,1])),shape=(n,n)),directed=False)
    sz=np.bincount(lab); inc=sz[lab]>=2
    out=dict(step=int(z['step']),n_se=n,cl=float(inc.mean()),big=float(sz.max()/n),mean_size=float(n/nc),cn_ss=2*len(pr)/n)
    touch=np.zeros(n,bool); tot_om=0.; tot_area=0.
    tr=cKDTree(Ps)
    for k,name in ((1,'P'),(2,'S')):
        am=np.flatnonzero(t==k); 
        if not len(am): continue
        R=r[am].max(); hit=np.zeros(n,bool); per=np.zeros(len(am)); 
        for i,l in enumerate(tr.query_ball_point(P[am],R+rs.max()*(1+1e-12))):
            l=np.array(l,dtype=int)
            if len(l):
                dd=((Ps[l]-P[am[i]])**2).sum(1); l=l[dd<(R+rs[l])**2]; hit[l]=True; per[i]=len(l)
        touch|=hit; s=rs.max()/(R+rs.max()); om=(1-np.sqrt(1-s*s))/2      # SE 하나가 활물질 겉면에서 가리는 몫
        out['on_'+name]=float(hit.mean()); out['n_per_'+name]=float(per.mean()); out['cov_'+name]=float(per.mean()*om); tot_om+=per.sum()*om*R*R; tot_area+=len(am)*R*R
        out['n_'+name]=int(len(am)); out['bare_'+name]=float((per==0).mean())
    out['on']=float(touch.mean()); out['cov']=float(tot_om/tot_area)
    # AM-AM 접촉 (활물질 하나당)
    am=np.flatnonzero(t<3); q=cKDTree(P[am]).query_pairs(2*r[am].max(),output_type='ndarray')
    d2=((P[am[q[:,0]]]-P[am[q[:,1]]])**2).sum(1); ok=d2<(r[am[q[:,0]]]+r[am[q[:,1]]])**2; out['cn_aa']=float(2*ok.sum()/len(am))
    return out
def series(run,first=0,last=None):
    fs=sorted(glob.glob(run+'/npz/*.npz')); return [frame(f) for f in fs[first:last]]
def mean(rows,keys=None):
    keys=keys or [k for k in rows[0] if k!='step']; return {k:float(np.mean([x[k] for x in rows])) for k in keys}
if __name__=='__main__':
    for run in sys.argv[1:]:
        s=series(run); json.dump(s,open(run+'/series.json','w')); print(os.path.basename(run),len(s),{k:round(v,4) for k,v in mean(s[-100:]).items()})
