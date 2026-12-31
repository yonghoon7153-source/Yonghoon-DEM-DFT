"""두 바인더의 차에 거는 폭 셋을 견준다 (지어낸 오차 · 우리 값 없음): 가장 넓은 것 하나 · 제곱합의 제곱근 · 새 것 (제곱합과 '한쪽으로 몰아 더한 것' 가운데 큰 것).
모형: 종마다 묶음 둘의 최저 = 참값 + 지수분포 오차 (평균 m). 쓰는 값 = 둘의 최저 · 폭 = 둘의 차. 차의 참값 D 일 때 '순서를 말한다' 의 비율과 거꾸로 말한 비율."""
import numpy as np
g=np.random.default_rng(7); N=400000
def run(m,D,base=0.05):
    e=g.exponential(m,(N,4,2)); v=e.min(2); w=np.abs(e[...,0]-e[...,1])            # 종: 착물a 토막a 착물b 토막b
    d=D+(v[:,0]-v[:,1])-(v[:,2]-v[:,3]); s=np.abs(d)
    one=w.max(1); rss=np.sqrt((w**2).sum(1)); side=np.maximum(w[:,0]+w[:,3],w[:,1]+w[:,2]); new=np.maximum(rss,side)
    out=[]
    for W in (one,rss,new):
        ok=s>np.maximum(base,W); out.append((ok.mean()*100,(ok&(np.sign(d)!=np.sign(D if D else 1))).mean()*100))
    return out,np.median(w)
for m in (0.02,0.035,0.05):
    for D in (0.0,0.05,0.10,0.20):
        o,md=run(m,D); print(f'오차 평균 {m:.3f} (폭의 가운데 {md:.3f}) · 참 차 {D:.2f}: 말한 비율 % (거꾸로 %)  하나 {o[0][0]:5.1f} ({o[0][1]:.1f}) · 제곱합 {o[1][0]:5.1f} ({o[1][1]:.1f}) · 새 것 {o[2][0]:5.1f} ({o[2][1]:.1f})')
