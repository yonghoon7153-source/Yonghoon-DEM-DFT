"""Unit-stress column, independent static linear bound. No engine imports.
DEVELOPMENT_DATA_ONLY, physics_result false. Height h and points in grid cells.
"""
import math
import numpy as np
from scipy.optimize import linprog
def capacity(h):
    n=round(h*2)
    z=(np.arange(n)+.5)*h/n
    nodes=np.arange(-2,math.ceil(h)+3)
    # Quadratic convolution basis via positive parts (unit box convolved three times).
    d=nodes[:,None]-z
    w=sum(c*np.maximum(0,d+1.5-i)**2 for i,c in enumerate((1,-3,3,-1)))*.5
    w[abs(d)>=1.5]=0.
    B=4*h/n*w*d
    assert np.max(abs(B.sum(axis=0)))<1e-10
    floor=nodes<=0
    lid=nodes+.5>h
    c=B[lid].sum(axis=0)
    inner=~(floor|lid)
    opt=linprog(-c,A_eq=B[inner],b_eq=np.zeros(sum(inner)),bounds=[(-1,1)]*n,method='highs')
    assert opt.success
    return -opt.fun,sum(abs(c)),sum(abs(B[floor].sum(axis=0))),nodes[lid][0]
tau=.426/math.sqrt(3.)
print('height first_lid_node LP lid_bound base_bound pure_shear_cap_MPa')
for c in (8,12,16,32):
    for shift in (-.501,-.500,-.499,-.45,-.25,0.,.499,.50):
        a,b,d,k=capacity(c+shift)
        print('%7.3f %d %.9f %.9f %.9f %.6f'%(c+shift,k,a,b,d,1000*tau*a))
for h in (7.5,7.55,7.75,8.):
    a=capacity(h)[0]
    print("h=%.3f mu*p=130 MPa: cap=%.5f MPa, lower=%s"%(h,1000*tau*a,'grid' if tau*a<.130 else 'friction'))
