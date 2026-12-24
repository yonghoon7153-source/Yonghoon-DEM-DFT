# 계획용 장난감 (진짜 truth 모형 아님): 단일 입자 확산 + BV + 이중층. 물음 = 중단 규칙 ⑤ (2차원 95 % 집합이 w 마디 끝에 닿는 실현 > 5 %)
# 가 ΔR0 를 자유로 둔 판의 성긴 Δt 에서 처음부터 걸릴 수밖에 없는가. 비중심 거리 d2 (w 끝 ↔ w = −1 · u 와 선형 군더더기를 다시 맞춘 뒤) 가 5.99 보다 작으면
# 잡음과 무관하게 닿는다.
import os
os.environ['OMP_NUM_THREADS']=os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np, sys, time
from multiprocessing import Pool
from scipy.integrate import solve_ivp
F=96485.33212; VT=8.314462618*298.15/F
eps=0.665; L=7.56e-5; R=5.22e-6; Cm=63104.0; A=0.1027; D=4e-15; aL=3*eps/R*L; cdl0=0.1; j0t=VT/(aL*66e-4)
soc={0.8:0.4071878164441787,0.5:0.6258441079026611,0.2:0.8445003993611435}; xmid=0.6258441079069478
def U(x): return -0.8090*x+4.4875-0.0428*np.tanh(18.5138*(x-0.5542))-17.7326*np.tanh(15.7890*(x-0.3117))+17.5842*np.tanh(15.9308*(x-0.3120))
P={'G05':0.5,'G2':2.0}
def g(s,x): return (x*(1-x))**P[s]
N=50
q=1.12; w_=q**np.arange(N)[::-1]; w_=w_/w_.sum()*R; re=np.concatenate([[0],np.cumsum(w_)]); rc=(re[1:]+re[:-1])/2; vol=(re[1:]**3-re[:-1]**3)/3
Dg=D*re[1:-1]**2/(rc[1:]-rc[:-1])
def rhs(t,y,sh,k,c,Jr):
    x=y[:-1]; E=y[-1]; xs_=x[-1]
    # 표면 농도: 마지막 칸 중심 → 표면, 유속으로 외삽 (한 번 고정점)
    h=(re[-1]-rc[-1])/(D*F*Cm); xs=xs_
    for _ in range(3):
        jin=-2*k*g(sh,xs)*np.sinh((E-U(xs))/(2*VT)); xs=min(max(xs_+h*jin,1e-6),1-1e-6)
    jin=-2*k*g(sh,xs)*np.sinh((E-U(xs))/(2*VT))
    fl=np.zeros(N+1); fl[1:-1]=Dg*(x[1:]-x[:-1]); fl[-1]=R*R*jin/(F*Cm)
    d=np.empty_like(y); d[:-1]=(fl[1:]-fl[:-1])/vol; d[-1]=(jin-Jr)/c; return d
def grid(T): return np.concatenate([np.arange(1,5000)*1e-4,0.5+np.arange(int(round((T-0.5)*100))+1)*1e-2])
G1,G2=grid(10.0),grid(60.0)
def one(a):
    sh,sc,r,u,w=a; k=j0t/g(sh,xmid)*2.0**w; c=cdl0*2.0**u; x0=soc[sc]; Jr=r*j0t
    y0=np.r_[np.full(N,x0),U(x0)]
    s1=solve_ivp(rhs,(0,10),y0,method='BDF',t_eval=G1,rtol=1e-7,atol=1e-9,args=(sh,k,c,Jr))
    s2=solve_ivp(rhs,(0,60),s1.y[:,-1],method='BDF',t_eval=G2,rtol=1e-7,atol=1e-9,args=(sh,k,c,0.0))
    return a,np.concatenate([s1.y[-1],s2.y[-1]])
def pick(dt):
    t=np.concatenate([G1,10+G2]); n=np.rint(t/dt); return np.where(np.abs(t-n*dt)<1e-7)[0], len(G1)
if __name__=='__main__':
    t0=time.time(); us=[-2,-1.5,-1,-0.75,-0.5,-0.25,0,0.5]
    cases=[(sh,sc,r) for sh in ('G05','G2') for sc in soc for r in (0.2,5.0)]
    jobs=[(*c,-0.5,-1.0) for c in cases]+[(*c,u,w) for c in cases for u in us for w in (-0.5,-1.5)]
    with Pool(2) as p: res=dict(p.imap_unordered(one,jobs,chunksize=4))
    print('풀이',len(jobs),'%.0fs'%(time.time()-t0), '| U(x_top)=%.4f'%U(0.2614169554718571))
    for dt in (1e-4,1e-3,1e-2,0.1,1.0):
        idx,n1=pick(dt); on=(idx<n1).astype(float); one_=np.ones(len(idx))
        for lab,X in (('N0',None),('N1',np.c_[on]),('N2',np.c_[on,one_])):
            row=[]
            for c in cases:
                y=res[(*c,-0.5,-1.0)][idx]; d=np.inf
                for u in us:
                    for w in (-0.5,-1.5):
                        e=res[(*c,u,w)][idx]-y
                        if X is not None: e=e-X@np.linalg.lstsq(X,e,rcond=None)[0]
                        d=min(d,float(e@e))
                row.append(d)
            row=np.array(row)
            print(f'dt {dt:<6} {lab}  N={len(idx):<5}', ' '.join(f'{s}mV: d2<5.99 인 펄스 {int((row/(s*1e-3)**2<5.99).sum())}/12 · 최소 {row.min()/(s*1e-3)**2:.3g} · 중앙 {np.median(row)/(s*1e-3)**2:.3g} · 최대 {row.max()/(s*1e-3)**2:.3g}' + ' |' for s in (0.1,1.0)))
