"""Independent 1D integral, standard library only. Flat layers, exact affine kinematics.
The row thickness test does not propose a voxelization of general grain beds.
DEVELOPMENT_DATA_ONLY / physics_result=false.
"""
from math import exp, fsum

def stretch(E,nu):
    M=E*(1-nu)/(1+nu)/(1-2*nu)
    j=1.
    for _ in range(12): j=exp(-.3*j/M)
    return j
ja,js=stretch(140.,.25),stretch(22.06,.36)
def slab(L,plate,clip):
    a=9/4+plate*(1-ja)/2
    b=9-a
    def overlap(u,v):return max(0.,min(b,v)-max(a,u))
    def inside(z0,z1,n):
        delta=(z1-z0)/n
        if clip:
            return fsum(overlap(z0+i*delta,z0+(i+1)*delta) for i in range(n))
        return delta*sum(a<=z0+(i+.5)*delta<=b for i in range(n))
    x=inside(0.,L,round(2*L/ja))
    y=inside(L,9.,round(2*(9.-L)/js))
    return 300*(x+y)/(b-a),x/(x+y)
print("J_AM J_SE gap of first centre threshold",ja,js,(3*(1-ja)/2)/.75)
for plate in [0,3]:
    for clip in [False,True]:
        cases=[(n/10000,slab(n/10000,plate,clip)) for n in range(29800,30201)]
        errors=[abs(p/3-100) for _,(p,x) in cases]
        diffs=[abs(x-(L-2.25)/4.5)*100 for L,(_,x) in cases]
        print("nominal thickness subtracted per plate (cells)",plate,"weight",("overlap" if clip else "centre"),
              "p_MPa, AM_share for L=3.002",slab(3.002,plate,clip),
              "L=2.9800..3.0200 by .0001 N",len(cases),"over_5pct",sum(d>5 for d in errors),
              "max_abs_p_error_pct",max(errors),"max_abs_share_error_pp",max(diffs))
        if clip: assert max(errors)<1.e-9
        if clip and not plate: assert max(diffs)<1.e-9
print("Only for a planar, fully occupied column: use actual faces and fraction of each row inside the band.")
print("B3 illustration in MPa: mean tolerance 5%, pair gap 3%, final 10% mean 2%")
for P in (100,300):
    print("target",P,"mean",(P*.95,P*1.05),"pair gap",P*.03,"tail",(P*.98,P*1.02),"80-120% band",(P*.8,P*1.2))
print("Input from the request only: 100 MPa, control deficit 1%, shear deficits 20,9,4")
for deficit in (20,9,4):
    print("mean MPa",100-deficit,"paired shortfall MPa",deficit-1,
          "passes these two tests only",deficit<=5 and deficit-1<=3)
