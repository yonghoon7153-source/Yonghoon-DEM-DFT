import random, time, math
from fractions import Fraction as F
from recalc import pct, sig3
from atk import *
rng=random.Random(1); t0=time.time(); n=bad=0
def cases():
    for N in range(1,140):
        for k in range(N+1): yield F(k),F(N)
    for k in (1,2,3,2109,2110,2111,2112): yield F(k),F(2112)
    while True:
        w=F(rng.randint(1,10**rng.randint(1,18))); c=rng.random()
        if c<0.4: yield w*F(rng.randint(0,10**6),10**6),w
        elif c<0.6: yield w*(1-F(1,rng.randint(1,10**rng.randint(1,30)))),w
        elif c<0.8: yield w*F(1,rng.randint(1,10**rng.randint(1,30))),w
        else: yield w*(F(rng.randint(1000,9999)*10+5,10**rng.choice((6,7,8)))),w          # exact ties at the 4th digit
for a,b in cases():
    n+=1; x,y=wb._percent(a,b),pct(a,b)
    if x!=y or (a and x.split()[0] in ("0","0.0")) or (a!=b and F(x.split()[0])==100):
        bad+=1
        if bad<5: print("DIFF",a,b,x,y)
    if time.time()-t0>25: break
print("percent texts",n,"different",bad)
n=bad=0; t0=time.time()
while time.time()-t0<15:
    x=rng.choice((rng.uniform(0,2),10**rng.uniform(-30,30),float(f"{rng.randint(100,999)}5e{rng.randint(-9,9)}"),0.0,rng.randint(0,2000)*1.0)); s=wb.canon(x); n+=1
    a,b=wb._three(s),sig3(s)
    if a!=b:
        bad+=1
        if bad<5: print("DIFF3",s,a,b)
print("three-digit texts",n,"different",bad)
