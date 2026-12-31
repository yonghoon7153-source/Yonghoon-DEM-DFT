"""코팅에 쓴 양이 활물질마다 다르면 — 멈춘 뒤의 장면에서 껍질의 양만 흔들어 다시 센다 (섞는 SE 의 자리는 그대로).  껍질 = 평균은 그대로, 활물질마다 감마 분포 (변동계수 s).
쓰는 법: PILOT=<런 폴더들이 든 곳> python3 uneven.py X50Lstop_C M83Lstop_U ..  (앞 = 코팅한 것 · 뒤 = 견줄 비코팅)"""
import glob,os,sys,numpy as np
from scipy.spatial import cKDTree
S=os.environ.get('PILOT','pilot'); CG=151.4e-6; CORE={1:4.5*CG,2:2.0*CG}
def held(f,k):
    z=np.load(f); t=z['type']; P=z['pos']; r=z['radius']; se=np.flatnonzero(t==3); rs=r[se][0]; am=np.flatnonzero(t==k); R=r[am][0]
    n=np.array([len(l) for l in cKDTree(P[se]).query_ball_point(P[am],(R+rs)*(1-1e-12))],float); return n*rs**3, R**3-CORE[k]**3
last=lambda r: sorted(glob.glob(f'{S}/{r}/npz/*.npz'))[-5:]
def two(v): v=v/v.mean(); return v.std(), np.percentile(v,10)
rng=np.random.default_rng(20261230)
co,un=sys.argv[1:3]
for k,name in ((1,'9 um'),(2,'4 um')):
    u=np.mean([two(held(f,k)[0]) for f in last(un)],0); print(f'{name} · 비코팅 {un}: 변동계수 {u[0]:.3f} · 하위 10 % {u[1]:.2f}')
    data=[held(f,k) for f in last(co)]; cross=None; prev=None
    for s in (0,0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1.0,1.2):
        o=[]
        for free,shell in data:
            for _ in range(40):
                q=np.ones(len(free)) if s==0 else rng.gamma(1/s**2,s**2,len(free)); q=q/q.mean(); o.append(two(free+shell*q))
        m=np.mean(o,0); print(f'   껍질의 변동계수 {s:.1f} → 지닌 SE 의 변동계수 {m[0]:.3f} · 하위 10 % ÷ 평균 {m[1]:.2f}')
        if prev and prev[1]<u[0]<=m[0]: cross=prev[0]+(u[0]-prev[1])/(m[0]-prev[1])*(s-prev[0])
        prev=(s,m[0])
    print(f'   → 비코팅과 같아지는 껍질의 변동계수 = {cross if cross is None else round(cross,2)}')
    # 같은 물음을 사진에서 세기 쉬운 꼴로: 알의 몫 b 는 코팅이 하나도 없고 나머지가 똑같이 나눠 가졌다 (평균은 그대로) → 껍질의 변동계수 = 루트(b / (1 - b))
    prev=None; at=None
    for b in (0,0.05,0.1,0.15,0.2,0.25,0.3,0.35,0.4,0.5):
        o=[]
        for free,shell in data:
            for _ in range(40):
                q=np.ones(len(free)); q[rng.permutation(len(free))[:round(b*len(free))]]=0; o.append(two(free+shell*q/q.mean()))
        m=np.mean(o,0); print(f'   코팅 안 된 알 {100*b:.0f} % → 지닌 SE 의 변동계수 {m[0]:.3f} · 하위 10 % ÷ 평균 {m[1]:.2f}')
        if prev and prev[1]<u[0]<=m[0]: at=prev[0]+(u[0]-prev[1])/(m[0]-prev[1])*(b-prev[0])
        prev=(b,m[0])
    print(f'   → 비코팅과 같아지는 코팅 안 된 알의 몫 = {at if at is None else round(100*at)} %')
