# Written for the module as it was at commit 83ff3aa95: V7_TREE = a checkout of that commit (the paths of the reviewer's machine are taken out).
import sys,random,math
from decimal import Decimal as D
HERE=__import__('os').path.dirname(__import__('os').path.abspath(__file__))
import importlib.util
src=open(HERE+'/a2_radius.py',encoding='utf-8').read().split('def show(')[0]
g={}; exec(compile(src,'a2','exec'),g)
wb,text_rule=g['wb'],g['text_rule']
rng=random.Random(5); dn=du=0; mx=0
for t in range(600):
    lo=10**rng.uniform(-5,-0.6); hi=min(0.499,lo*10**rng.uniform(0,3)); m=rng.choice((2,3,10,30))
    a=[repr(lo),repr(hi)]+[repr(math.exp(rng.uniform(math.log(lo),math.log(hi)))) for _ in range(m)]
    b=wb.log_radius_bins(a,"0.5"); n,u=text_rule(a)
    mx=max(mx,float(b.rel_err_max))
    if n!=b.n_bins: dn+=1
    elif any(D(x)!=y for x,y in zip(b.a_used,u)): du+=1; print([(x,str(y)) for x,y in zip(b.a_used,u) if D(x)!=y][:2])
print('n differs',dn,'a_used differs',du,'largest rel err',mx)
# same machine-independent? digits printed as %f with small numbers
print(wb.log_radius_bins(["1e-9","0.35"],"0.5").a_used, wb.log_radius_bins(["0.000001","0.35"],"0.5").a_used)
# canonical text of a_used vs repr(float): does the 12-digit text equal the shortest round-trip text?
b=wb.log_radius_bins(["0.05","0.0621","0.25"],"0.5"); print(b.a_used,[wb.canon(float(x)) for x in b.a_used])
b=wb.log_radius_bins(["0.000005","0.35"],"0.5"); print(b.a_used,[wb.canon(float(x)) for x in b.a_used])
