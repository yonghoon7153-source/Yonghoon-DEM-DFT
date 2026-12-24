# 계획용 장난감: S11 (a) (NU160·1e-10 자료를 NU80·1e-9 대리로 맞출 때 chi2_min <= 1 · σ 0.1 mV · Δt 0.1 ms) 이 닿을 만한 조건인가.
# 단일 입자 · C1 의 반경 격자 꼴 (표면 쪽 지수 · stretch 4) · 표면값 = 마지막 두 칸 직선 외삽 (PyBaMM 기본).
import os
os.environ['OMP_NUM_THREADS']=os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np, time
from scipy.sparse import lil_matrix
from multiprocessing import Pool
from scipy.integrate import solve_ivp
F=96485.33212; VT=8.314462618*298.15/F
eps=0.665; L=7.56e-5; R=5.22e-6; Cm=63104.0; D=4e-15; aL=3*eps/R*L; cdl0=0.1; j0t=VT/(aL*66e-4)
soc={0.8:0.4071878164441787,0.5:0.6258441079026611,0.2:0.8445003993611435}; xmid=0.6258441079069478
def U(x): return -0.8090*x+4.4875-0.0428*np.tanh(18.5138*(x-0.5542))-17.7326*np.tanh(15.7890*(x-0.3117))+17.5842*np.tanh(15.9308*(x-0.3120))+1e-4*(1/x+1/(x-1))
PW={'G05':0.5,'G2':2.0}
def g(s,x): return (x*(1-x))**PW[s]
def mesh(N):
    i=np.arange(N+1); d=R*(np.exp(4*i/N)-1)/(np.exp(4)-1); re=(R-d)[::-1]; re[0]=0; rc=(re[1:]+re[:-1])/2; vol=(re[1:]**3-re[:-1]**3)/3
    return re,rc,vol,D*re[1:-1]**2/(rc[1:]-rc[:-1]),(R-rc[-1])/(rc[-1]-rc[-2])
def grid(T): return np.concatenate([np.arange(1,5000)*1e-4,0.5+np.arange(int(round((T-0.5)*100))+1)*1e-2])
G1,G2=grid(10.0),grid(60.0)
def solve(a):
    N,tol,sh,sc,r,u,w=a; re,rc,vol,Dg,ex=mesh(N); k=j0t/g(sh,xmid)*2.0**w; c=cdl0*2.0**u; x0=soc[sc]
    def rhs(t,y,Jr):
        x=y[:-1]; xs=x[-1]+ex*(x[-1]-x[-2]); jin=-2*k*g(sh,xs)*np.sinh((y[-1]-U(xs))/(2*VT))
        fl=np.zeros(N+1); fl[1:-1]=Dg*(x[1:]-x[:-1]); fl[-1]=R*R*jin/(F*Cm); d=np.empty_like(y); d[:-1]=(fl[1:]-fl[:-1])/vol; d[-1]=(jin-Jr)/c; return d
    y0=np.r_[np.full(N,x0),U(x0)]
    J=lil_matrix((N+1,N+1),dtype=int)
    for i in range(N):
        for j in (i-1,i,i+1):
            if 0<=j<N: J[i,j]=1
    J[N-1,N-2]=J[N-1,N]=J[N,N]=J[N,N-1]=J[N,N-2]=1
    J=J.tocsr()
    s1=solve_ivp(rhs,(0,10),y0,method='Radau',t_eval=G1,rtol=tol,atol=tol*1e-2,args=(r*j0t,),jac_sparsity=J); s2=solve_ivp(rhs,(0,60),s1.y[:,-1],method='Radau',t_eval=G2,rtol=tol,atol=tol*1e-2,args=(0.0,),jac_sparsity=J)
    return a,np.concatenate([s1.y[-1],s2.y[-1]])
if __name__=='__main__':
    t0=time.time(); cs=[('G05',0.8,5.0),('G05',0.2,5.0),('G05',0.5,0.2)]
    T=1e-9; h=0.02; jobs=[]
    for c in cs: jobs+=[(160,1e-10,*c,-0.5,-1.0),(80,T,*c,-0.5,-1.0),(80,T,*c,-0.5+h,-1.0),(80,T,*c,-0.5-h,-1.0),(80,T,*c,-0.5,-1.0+h),(80,T,*c,-0.5,-1.0-h),(320,1e-10,*c,-0.5,-1.0)]
    with Pool(2) as p: S=dict(p.imap_unordered(solve,jobs))
    for c in cs:
        y=S[(160,1e-10,*c,-0.5,-1.0)]; m=S[(80,T,*c,-0.5,-1.0)]; f=S[(320,1e-10,*c,-0.5,-1.0)]
        Ju=(S[(80,T,*c,-0.5+h,-1.0)]-S[(80,T,*c,-0.5-h,-1.0)])/(2*h); Jw=(S[(80,T,*c,-0.5,-1.0+h)]-S[(80,T,*c,-0.5,-1.0-h)])/(2*h)
        X=np.c_[Ju,Jw]; e=(y-m); b=np.linalg.lstsq(X,e,rcond=None)[0]; r=e-X@b; s=1e-4
        du,dw=b; print(c,'max|dV| %.3g V'%abs(e).max(),'맞추기 전 chi2 %.3g'%(e@e/s**2),'→ chi2_min %.3g'%(r@r/s**2),'· ds %.2g'%((-0.5+du)/(-1+dw)-0.5),'| 160↔320 chi2 %.3g'%((f-y)@(f-y)/s**2),'%.0fs'%(time.time()-t0))
