"""Dimensionless counterexamples + arithmetic on the published constants only."""
import sys
import math
from fractions import Fraction as F
from recheck import arithmetic
sys.stdout.reconfigure(encoding="utf-8",newline="\n")
_, M = arithmetic()

# All length/area/strength factors common to both cases are divided out.
r = (1,7,5,5)
def fields(pair):
    return sum(a*a for a in pair),len(pair),len(r)-len(pair)
def capacity(pair):
    return sum(a*math.sqrt(a) for a in pair)
A,B=r[:2],r[2:]
assert fields(A)==fields(B) and capacity(A)!=capacity(B)
print("101 normalized (area, live, broken), capacity", fields(A),capacity(A),fields(B),capacity(B))
print("101 swap on identical-area faces; same summary",sorted(map(capacity,(A,B)))==sorted(map(capacity,(B,A))))

# The two pressures share one proposed list. Deliberately no dummy value for HOLD.
states=("report_only","GO","HOLD")
print("102 GO projection", [i for i,s in enumerate(states) if s=="GO"],"unfiltered file",list(range(len(states))))
print("102 listed columns, spare basis columns",14+3*3+1,24-(14+3*3+1))
print("102 bond-free bin: areas [1,1] vs active bin [2], broken share bin/global",F(1,2),F(1,4))

def exact(v,a,k):
    weights={}
    for value,area in zip(v,a):
        weights[value]=weights.get(value,0)+F(str(area))
    cumul=0
    for i,x in enumerate(sorted(weights),1):
        cumul+=weights[x]
        if cumul*100>=k*sum(weights.values()):
            return x,i==1,i==len(weights)

q=M["q_area"]
v=[0,1]
a=[.29,2.61]
print("103 decimal p10 vs map",exact(v,a,10),q(v,a,10),"compare",100*a[0],10*sum(a))
assert exact(v,a,10)[0]==0 and q(v,a,10)[0]==1
a=[.9999999999999999,1.]
b=[format(w,".15g") for w in a]
print("103 exact p50 pre/post 15g",a,b,exact(v,a,50),exact(v,b,50))
assert exact(v,a,50)[0]!=exact(v,b,50)[0]
print("103 grouped p10 flag vs map",exact(M["v"],M["A"],10),q(M["v"],M["A"],10))
assert exact(M["v"],M["A"],10)[1]!=q(M["v"],M["A"],10)[1]

def label(valid):
    if all(valid):
        return "four"
    if valid==[True,False,False,False] or not all(valid[1:]):
        return "normal_only"
    return "unassigned"
for valid in ([False,True,True,True],[False,True,True,False],[True,True,True,False],[True]*4):
    print("104 paired components checked (n,s,b,t)",valid,label(valid))
print("104 inner normals (0,0), boundary (+1,-1) abs diff",abs(1-(-1)),"D_n",max(0,0))
print("104 main eligible pairs vs number of runs with breaks", [math.comb(3-k,2) for k in range(4)])

P,t,fn,area=3,-3,-3,1
comp=abs(fn)/(P*area)
print("105 direct, printed conversion, sign-consistent",fn/(t*area),comp*P/t,comp*P/abs(t))
assert fn/(t*area)==comp*P/abs(t)!=comp*P/t

before,first,second=3,2,0
entry=before-first
print("106 interval, cumulative, mixed", (second,entry),(first+second,before),(first+second,entry))
print("106 one of two lost: live, unbonded",1,1==0)

# First center of the cited uniform 80-bin construction. No DEM code imported.
lo,hi=F(".05"),F(".25")
coeff=lo+(hi+F("1e-9")-lo)/160
for x in (lo,coeff):
    print("107 main radius, fixed comparison at .25: area ratio and capacity ratio",float(x),float((hi/x)**2),float(hi/x)**1.5)
assert hi/lo!=hi/coeff
print("201 normal inverse vs mixed inverse at B=1",1/F(".6"),1/(F(".6")+F(".4")))
t0=M["Tmax_MPa"](.25,.11)
err=abs(t0-84.1)/t0
print("202 T, relative difference, ≤ 0.00023", t0,err,err<=.00023)
assert err>.00023

# Independent cross-check in micrometres and MPa, using F^2 directly.
E=22060/(2*(1-.356**2))
for a in (.05,.07,.14,.20,.24,.30):
    for w in (.11,.56):
        phi=math.pi*a*a/.322
        force=math.sqrt(4*math.pi*E*w*a**3)
        assert math.isclose(force,M["Frc_uN"](a,w),rel_tol=1e-13)
        print("E4/E6 a W load_ratio phi sigma G",a,w,*(format(y,".7g") for y in (3*.322/force,phi,force/.322,w*phi)))
print("PA4 final outlier: mean, relative half difference, last",
      (100+1.02)/101, (.02/51)/((100+1.02)/101), 1.02)
print("PA4 0..100 shared midpoint",len(set(range(51)) | set(range(50,101))),set(range(51)) & set(range(50,101)))
print("H3 entry {a} sample {a,b} event {b,c} observed union",sorted({"a"}|{"a","b"}|{"b","c"}))
print("H4 orientation test",[(z,"hi" if z>=.866 else "middle" if z>=.5 else "lo") for z in (.499,.5,.865,.866)])
print("PA4 two values lower median",M["q_count"]([2,102],50))
print("PA4 duplicated step numbers",len([1,1,2,2]),len({1,1,2,2}))
print("H2 force and sign reversed, energy-like squares",(1,-1),(1**2,(-1)**2))
print("O16 unbonded plus surviving, count p50 all vs bonded",M["q_count"]([0,1],50)[0],M["q_count"]([1],50)[0])
print("per arm",3*3*3,3*3,3,1,"total",3*3*3+3*3+3+1)
