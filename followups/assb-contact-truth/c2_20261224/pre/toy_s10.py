# 계획용 장난감 계산 (진짜 truth 모형 아님): 한 덩어리 이중층 + BV 의 펄스를 (u,w) 마디에서 풀고 스플라인 보간 오차를 S10 꼴로 잰다
import os
os.environ['OMP_NUM_THREADS']=os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np, time
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
VT = 8.314462618*298.15/96485.33212
j0, cdl = 0.13473, 0.1
def tgrid():
    a = np.concatenate([np.arange(5000)*1e-4, 0.5+np.arange(951)*1e-2]); return a
T1 = tgrid(); T2 = np.concatenate([np.arange(5000)*1e-4, 0.5+np.arange(5951)*1e-2])
def pulse(u, w, r):
    j = r*j0; k = j0*2.0**w; c = cdl*2.0**u
    f = lambda t, y: [(j - 2*k*np.sinh(y[0]/(2*VT)))/c]
    jac = lambda t, y: [[-k/VT*np.cosh(y[0]/(2*VT))/c]]
    s1 = solve_ivp(f, (0, 10), [0.0], method='Radau', t_eval=T1, rtol=1e-11, atol=1e-13, jac=jac)
    g = lambda t, y: [(-2*k*np.sinh(y[0]/(2*VT)))/c]
    s2 = solve_ivp(g, (0, 60), [s1.y[0, -1]], method='Radau', t_eval=T2, rtol=1e-11, atol=1e-13, jac=jac)
    return np.concatenate([s1.y[0], s2.y[0][1:]])
W = np.arange(-1.5, -0.49, 0.25)
CP = [(-0.125, -1), (-0.375, -1), (-0.625, -1), (-0.875, -1), (-0.5, -0.875), (-0.5, -1.125)]
t0 = time.time()
for r in (0.2, 5.0):
    ex = {p: pulse(p[0], p[1], r) for p in CP}
    for du in (0.25, 0.125):
        U = np.arange(-2, 0.51, du)
        V = np.array([[pulse(u, w, r) for w in W] for u in U])
        out = []
        for p in CP:
            Su = CubicSpline(U, V, axis=0)(p[0]); v = CubicSpline(W, Su, axis=0)(p[1])
            d = v - ex[p]; out.append(float(d @ d)/1e-8)
        print(f'r {r} · u 간격 {du}: ', ' '.join(f'{x:.3g}' for x in out), f'· {time.time()-t0:.0f}s', flush=True)
