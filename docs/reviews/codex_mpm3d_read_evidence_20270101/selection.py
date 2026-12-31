"""Independent v0.4 thought experiment. Synthetic ratios only. Units 0.001.
Inclusive bounds. The decision is relative to the GLOBAL minimum distance.
"""
from fractions import Fraction as F
from itertools import product
from collections import Counter
def d(x):
    return max(580-x,0,x-860)
names=("none","se","all_except_am_am")
def pick(fifty,three,width=100):
    ix=[j for j,x in enumerate(fifty) if x is not None and 900<=x<=1150 and three[j] is not None]
    if not ix: return "no_arm"
    best=min(d(three[i]) for i in ix)
    return names[next(i for i in ix if d(three[i])<=best+width)]
base=[970,1010,1000]
print("synthetic decision examples. ratios x1000. 50MPa x3 | 3MPa x3 | distances | choices for tolerance 0,.05,.10")
for a,x in [(base,[700,980,1000]),(base,[330,750,1000]),(base,[340,410,800]),
            (base,[480,700,730]),(base,[479,700,730]),(base,[960,800,1050]),(base,[961,800,1050]),
            (base,[359,980,1000]),(base,[360,980,1000]),(base,[410,500,780]),
            ([900,910,1150],[700,780,1000]),([899,900,1150],[700,780,1000]),
            ([None,1151,1150],[600,690,1030]),([899,None,1151],[760,780,1010])]:
    print(a,x,list(map(d,x)),*[pick(a,x,w) for w in (0,50,100)])
for width in (0,100):
    z=Counter(pick(base,abc,width) for abc in product(range(600,901,10),range(950,1101,10),range(950,1051,10)))
    print("registered forecast box at .01 intervals; all pass 50; tolerance",width,dict(z))
    assert len(z)==1 and z['none']==31*16*11
    z=Counter(pick(base,abc,width) for abc in product(range(300,1101,10),repeat=3))
    print("illustration only, equally spaced .30-1.10 grid (not probabilities)",width,dict(z))
assert [pick(base,x) for x in [[700,980,1000],[330,750,1000],[340,410,800]]]==list(names)
# A mean of ratios can give a different decision from a ratio of pooled values.
H=[2,8]; Y=[F(14,5),F(24,5)]
mean=sum((v/u for v,u in zip(Y,H)),F(0))/2
pool=sum(Y)/sum(H)
print("50x, seed ratios 1.4 and .6; avg(r)",float(mean),"pool",float(pool),
      "choices",*[pick([v*1000,1010,1000],[750,970,1000]) for v in (mean,pool)])
# 0.98 vs 2 MPa references: normalized high-pressure total resistance 1.
for r in (F(58,100),F(86,100)):
    print("low ratio",float(r),"extra series R (in high R) hiding an unchanged .98 bulk ratio",float(1/r-1/F(98,100)))
# Fixed connection does not require fixed conductance. One bulk segment + one
# nonzero ideal constriction in series (normalized Rbulk=Rneck=1 initially).
for scale in (1.,.5,.25):
    print("same connected topology: aperture radius ratio",scale,"conductivity ratio",2/(1+1/scale))
