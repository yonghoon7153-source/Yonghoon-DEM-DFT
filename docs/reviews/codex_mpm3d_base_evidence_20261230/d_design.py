"""Independent design arithmetic and identifiability examples. No stage 4/5 results.
DEVELOPMENT_DATA_ONLY, physics_result false. The roll scenarios are estimates.
"""
import math
import numpy as np
from scipy.integrate import quad
print('D1. 10.1016/j.powtec.2024.119891 Fig.4d, digitized solid curve, sampling every 100 us')
# Four values around the three times needed, plus the early pair for t1.
t=[0.,200.,300.,800.,900.,1500.]
f=[.02766,.02766,.02713,.01280,.01306,.01070]
for t1,t2 in ((0,800),(0,805.9),(252.9,805.9)):
    v1,v2=np.interp([t1,t2],t,f)
    print('  interval',t1,t2,'Fzz_prime',v1,v2,'percent of full net drop',100*(v1-v2)/(f[0]-f[-1]))
print('D1. Initially isotropic lines vs normals to advected surface patches')
def Fzz(k):
    return quad(lambda u:(k*u)**2/(1+(k*k-1)*u*u),0.,1.,epsabs=1.e-13)[0]
for k in (.8,.6):
    print('  h/h0',k,'delta (centre line)',Fzz(k)-1/3,'delta (normal, same patches)',Fzz(1/k)-1/3)
print('D2. Equal-speed rolls, strain and length assumptions in um. Midpoint neutral, linear speed profile.')
for eps,L,h in ((.00655,1550,75),(.007,1600,75),(.02066,2720,50),(.021,2700,50)):
    peak=eps*L/8
    print(' ',eps,L,h,'peak_offset_um',peak,'peak/h',peak/h,'absolute_path/h',2*peak/h,'net/h',0.)
print('D2. Different speeds. Peak zone length L, thickness h, web speed equal to mean wall speed. No interface slip.')
for ratio,L,h in ((1.6,1600,80),(1.6,1600,150),(1.6,1600,250),(10/3,1600,195),(5,1600,265),(10,2700,80)):
    nominal=2*(ratio-1)/(ratio+1)*L/h
    print('  r L h',ratio,L,h,'nominal_gamma',nominal,'L/h needed for 6',3*(ratio+1)/(ratio-1))
for length in (1.55,1.6,2.7,2.72,4.6):
    print('  230 N/mm /',length,'mm mean MPa',230/length)
print('  simultaneous compression x5 no slip',5*math.log(1.8/1.5))
print('  shear strength scale only. Cauchy correction and confinement not included.')
for pressure,sf in ((100,.8),(300,.9)):
    fr=math.tan(math.radians(35.7))*pressure
    cap=426/math.sqrt(3)*sf
    print('  P(MPa)',pressure,'estimates',fr,cap,'wall mu=.3',pressure*.3,'required mu',min(fr,cap)/pressure)
print('D3. Four-arms example: columns baseline, rough, dwell100, shear100, dwell300, shear300')
X=np.array([[1,0,0,0,0,0],[1,1,1,1,0,0],[1,1,0,0,0,0],[1,1,0,0,1,1]])
for coefs in ([20,1,0,2,0,-1],[20,1,3,-1,-2,1]):
    print('  coefficients',coefs,'observables',X@coefs)
Y=np.vstack([X,[1,1,1,0,0,0],[1,1,0,0,1,0]])
print('  ranks before/after matched holds',np.linalg.matrix_rank(X),np.linalg.matrix_rank(Y))
print('D4. Direction reversals. Contacts in vertical/horizontal planes classified by their normal.')
for vertical,horizontal in (([1],[1]),([1,1],[5])):
    print('  normal Fzz by pairs',len(vertical)/(len(vertical)+len(horizontal)),
          'by area',sum(vertical)/(sum(vertical)+sum(horizontal)))
for v in ([1.,0.,1.],[-1.,0.,1.]):
    n=np.array(v)/np.linalg.norm(v)
    F=np.outer(n,n)
    print('  one patch, F_xz and F_xx-F_yy',F[0,2],F[0,0]-F[1,1])
