"""코팅층을 셈에서 뺐을 때 남는 것 — 멈춘 뒤 끝 다섯 장.
지닌 SE = 껍질 (모든 NCM 이 같다고 둔 값) + 닿은 섞는 SE.  껍질이 상수라서 생기는 고르기를 갈라 본다."""
import glob,sys,numpy as np
from scipy.spatial import cKDTree
import os; S=os.environ.get('PILOT','pilot'); CG=151.4e-6; CORE={1:4.5*CG,2:2.0*CG}
def one(f,sh):
    z=np.load(f); t=z['type']; P=z['pos']; r=z['radius']; se=np.flatnonzero(t==3); tr=cKDTree(P[se]); rs=r[se][0]; o={}
    touched=np.zeros(len(se),bool); shell_tot=0
    for k in (1,2):
        am=np.flatnonzero(t==k); R=r[am][0]; L=tr.query_ball_point(P[am],(R+rs)*(1-1e-12)); n=np.array([len(l) for l in L],float)
        for l in L: touched[l]=True
        s=(R**3-CORE[k]**3) if sh else 0.; shell_tot+=s*len(am)
        free=n*rs**3; tot=free+s
        o[k]=(tot.std()/tot.mean(), free.std()/free.mean(), s/tot.mean(), (n==0).mean(), n.mean(), len(am))
    free_tot=len(se)*rs**3; allse=free_tot+shell_tot
    o['x']=shell_tot/allse; o['touch_free_of_free']=touched.mean(); o['touch_free_of_all']=touched.sum()*rs**3/allse
    return o
base={}
print('%-11s %5s | 9um 전체CV 섞는것만CV 껍질몫 SE없음 닿은수 | 4um 전체CV 섞는것만CV 껍질몫 | 닿은 섞는SE: 섞는것 중 / 전체 중'%('런','껍질'))
for r,sh in (('M83stop_U',0),('M83stop_C',0),('X25stop_C',1),('X50stop_C',1),('M30stop_U',0),('M30stop_C',0),('X25fstop_C',1),('X50fstop_C',1)):
    fs=sorted(glob.glob(f'{S}/{r}/npz/*.npz'))[-5:]
    if not fs: print(r,'없음'); continue
    a=[one(f,sh) for f in fs]; g=lambda k,i:np.mean([x[k][i] for x in a]); h=lambda k:np.mean([x[k] for x in a])
    base[r]=(g(1,0),g(2,0))
    print('%-11s %4.0f%% |  %.2f      %.2f      %3.0f%%   %4.1f%%  %5.1f |  %.2f      %.2f      %3.0f%%  | %.1f%% / %.1f%%'%(r,100*h('x'),g(1,0),g(1,1),100*g(1,2),100*g(1,3),g(1,4),g(2,0),g(2,1),100*g(2,2),100*h('touch_free_of_free'),100*h('touch_free_of_all')))
    if sh:
        b=base['M30stop_U' if 'f' in r else 'M83stop_U']; 
        print('            → 섞는 SE 의 흩어짐이 비코팅과 같고 껍질만 똑같이 나눠 가졌다면: 9um %.2f · 4um %.2f'%(b[0]*(1-g(1,2)),b[1]*(1-g(2,2))))
