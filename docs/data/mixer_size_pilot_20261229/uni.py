"""전체 SE (껍질 + 섞는 것) 의 균일도 — 12-29 22:15 에 결과를 보기 전에 정한 지표.
창 = 실제 크기 15 · 20 · 30 µm 공 (모형에서는 ×151.4) · 창 안 고체 분율 > 0.3 인 자리만 · 둘째 바퀴 100 장.
값 = 창마다의 SE 부피 ÷ 고체 부피 (공과 공이 겹친 부피 = 정확한 식) 의 변동계수 (장마다 구해 평균) · 무작위 = 같은 창의 고체 부피에 알갱이를 아무렇게나 담았을 때 (Buslik 식 · 껍질 있는 알은 SE 몫 s 로).
쓰는 법: PILOT=<런 폴더들이 든 곳> python3 uni.py M83_U X50_C · 겹친 부피 식의 시험 = python3 uni.py test"""
import numpy as np,glob,sys,json,os
from scipy.spatial import cKDTree
S=os.environ.get('PILOT','pilot')+'/'; CG=151.4e-6; CORE={1:4.5*CG,2:2.0*CG}
def lens(R,r,d):
    v=np.zeros_like(d); ins=d<=np.abs(R-r); v[ins]=4/3*np.pi*np.minimum(R,r)[ins]**3 if np.ndim(R) else 4/3*np.pi*np.minimum(R,r[ins])**3
    m=(~ins)&(d<R+r); a=d[m]; rr=r[m]; v[m]=np.pi*(R+rr-a)**2*(a*a+2*a*(R+rr)-3*(rr-R)**2)/(12*a); return v
def frame(f,shell,wins=(15,20,30),RD=12.58e-3,LH=2.517e-3):
    z=np.load(f); t=z['type']; P=z['pos']; r=z['radius']; rc=np.where(t==1,CORE[1],np.where(t==2,CORE[2],0.0))
    V=4/3*np.pi*r**3; s=np.where(t==3,1.0,1-(rc/r)**3 if shell else 0.0); Vt=V.sum(); phi=float((V*s).sum()/Vt); g=float((V*V*(s-phi)**2).sum()/Vt)
    tr=cKDTree(P); out={'phi':phi}
    for w in wins:
        R=w*CG/2*1e0; h=R; ax=np.arange(-RD,RD+h/2,h); zz=np.arange(-(np.floor((LH-R)/h))*h,LH-R+1e-12,h) if LH>R else np.array([0.])
        X,Y,Z=np.meshgrid(ax,ax,zz,indexing='ij'); C=np.c_[Z.ravel(),X.ravel(),Y.ravel()]; C=C[np.hypot(C[:,1],C[:,2])+R<=RD]      # 드럼 축 = x
        ph=[];vs=[]
        for c,l in zip(C,tr.query_ball_point(C,R+r.max())):
            if not l: continue
            l=np.asarray(l); d=np.sqrt(((P[l]-c)**2).sum(1)); a=lens(R,r[l],d); tot=a.sum()
            if tot<=0.3*4/3*np.pi*R**3: continue
            se=a*(t[l]==3)
            if shell: k=t[l]<3; se=np.where(k,a-lens(R,np.where(k,rc[l],1e-9),d),se)
            ph.append(se.sum()/tot); vs.append(tot)
        ph=np.array(ph); vs=np.array(vs); out[w]=dict(n=len(ph),cv=float(ph.std()/ph.mean()),mean=float(ph.mean()),rnd=float(np.sqrt((g/vs).mean())/phi))
    return out
def run(r,last=100,step=1):
    fs=sorted(glob.glob(S+r+'/npz/*.npz'))[-last::step]; rows=[frame(f,r.startswith('X')) for f in fs]
    return {w:{k:float(np.mean([x[w][k] for x in rows])) for k in ('n','cv','mean','rnd')}|{'sd':float(np.std([x[w]['cv'] for x in rows]))} for w in (15,20,30)}|{'phi':rows[0]['phi'],'frames':len(rows)}
if __name__=='__main__':
    if sys.argv[1]=='test':
        g=np.random.default_rng(1); R=1.0; p=g.uniform(-1,1,(400000,3)); p=p[(p**2).sum(1)<1]
        for rr,d in ((.3,.5),(.3,.9),(.3,1.2),(.6,.7),(1.5,.8)):
            a=float(lens(R,np.array([rr]),np.array([d]))[0]); b=4/3*np.pi*(((p-[d,0,0])**2).sum(1)<rr*rr).mean(); print(rr,d,round(a,4),round(b,4))
    else:
        for r in sys.argv[1:]:
            c=S+r+'/uni.json'
            if not os.path.exists(c): json.dump(run(r),open(c,'w'))
            print(r,open(c).read())
