# 개발 중 확인에 쓴 그대로 (구 200 · 365 개 · 등록하지 않은 숫자) — 다시 돌리려면 리포 맨 위에서, "작업폴더" 를 자기 폴더로 바꾸고, 가압 끝을 결합하는 스위치가 필요한 것은 s1end_runner.patch 를 먼저 댄다
# contact circle (p13) against (1) the circle in which the two spheres intersect, (2) the Laguerre face between them. counts only.
import sys, math
import numpy as np
sys.path.insert(0,'scripts')
import req04_area_ratio as AR
from pathlib import Path
L=5.0
def clip(poly,a,b):                                             # keep a.x <= b
    out=[]; n=len(poly)
    for i in range(n):
        p,q=poly[i],poly[(i+1)%n]; fp,fq=a@p-b,a@q-b
        if fp<=0: out.append(p)
        if fp*fq<0: out.append(p+(q-p)*fp/(fp-fq))
    return out
for folder in sys.argv[1:]:
    f=Path(folder); A=np.loadtxt(f/'S1_end_atoms.tsv',skiprows=1); C=np.loadtxt(f/'S1_end_contacts.tsv',skiprows=1)
    rec=(f/'records.tsv'); X,R=A[:,1:4],A[:,4]; ids={int(i):k for k,i in enumerate(A[:,0])}; H=(X[:,2]+R).max()
    img=[(k,np.array([sx*L,sy*L,0.0])) for sx in (-1,0,1) for sy in (-1,0,1) for k in range(len(X))]; P=np.array([X[k]+s for k,s in img]); RR=np.array([R[k] for k,_ in img])
    push=[(ids[int(r[0])],ids[int(r[1])],r[4]) for r in C if r[3]>0]
    ratioR=[];ratioC=[];noface=0;bigger=0;sticks=0;tot=0.0;outside=0.0;side=[]
    for i,j,Ac in push:
        d=X[j]-X[i]; d[:2]-=L*np.round(d[:2]/L); D=np.linalg.norm(d); h=(D*D+R[i]**2-R[j]**2)/(2*D); rho2=R[i]**2-h*h; a=math.sqrt(max(Ac,0)/math.pi)
        side.append(max((R[i]-h)/R[i],(R[j]-(D-h))/R[j])); ratioR.append(a/min(R[i],R[j])); ratioC.append(a/math.sqrt(rho2) if rho2>0 else np.inf)
        n=d/D; c=X[i]+h*n; _,u,v=AR._plane_basis(n); poly=[np.array(p,float) for p in ((-4,-4),(4,-4),(4,4),(-4,4))]
        near=np.where(np.linalg.norm(P-c,axis=1)<2.6)[0]
        for k in near:
            y=P[k]
            if np.linalg.norm(y-X[i])<1e-9 or np.linalg.norm(y-(X[i]+d))<1e-9: continue
            g=2*(y-X[i]); b=y@y-RR[k]**2-X[i]@X[i]+R[i]**2-g@c; poly=clip(poly,np.array([g@u,g@v]),b)
            if len(poly)<3: break
        for g,b in ((np.array([0,0,-1.0]),0.0),(np.array([0,0,1.0]),H)):
            if len(poly)>=3: poly=clip(poly,np.array([g@u,g@v]),b-g@c)
        tot+=Ac
        if len(poly)<3 or AR.polygon_area_2d(np.array(poly))<1e-12: noface+=1; outside+=Ac; continue
        q=np.array(poly); F=abs(AR.polygon_area_2d(q)); inside=abs(AR.circle_polygon_area(a,q)) if a>0 else 0.0
        bigger+=Ac>F; sticks+=inside<Ac*(1-1e-6); outside+=Ac-inside
    rr=np.array(ratioR); rc=np.array(ratioC)
    print('%s: pushing pairs %d | a/min(R): largest %.3f, >=1: %d | a / radius of the intersection circle: largest %.4f, median %.4f | largest side overlap/R now %.3f'%(f.parts[-2],len(push),rr.max(),(rr>=1).sum(),rc.max(),np.median(rc),max(side)))
    print('     against the Laguerre face: no face at all %d, circle area larger than the whole face %d (%.0f %%), circle sticks out somewhere %d (%.0f %%), contact area lying outside its face %.1f %% of all contact area'%(noface,bigger,100*bigger/len(push),sticks,100*sticks/len(push),100*outside/tot))
