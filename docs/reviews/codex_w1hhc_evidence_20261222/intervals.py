"""Independent integer-grid oracle. Uses only synthetic 4-place rows and public endpoints."""
from fractions import Fraction as Q
from itertools import product
from collections import Counter
from random import Random
from pathlib import Path
import sys
sys.stdout.reconfigure(newline="\n")
sys.path.insert(0, str(Path("scripts").resolve()))
import suyoung_3d_w1h_hold_check as m

print("python", sys.version.split()[0], "synthetic only. Unit for d: 1/10000")
# LCM grid: 6930 slots, respectively 7 and 6 slots per step.
N = 6930
start = 2079
def frame_ends(total):
    return tuple(i for i in range(20, total, 20) if i == 20 or i % 300 == 0) + (total,)
A = tuple(i * 7 for i in frame_ends(990))
B = tuple(i * 6 for i in frame_ends(1155))
X = sorted({x for x in A+B if x >= start})
print("12c", A, "14c", B, "bounds", start, N, "knots+end", X)
assert tuple(Q(x, N) for x in X) == m.TIMES
assert (Q(start,N), Q(X[0]-start,N)) == (Q(3,10),Q(1,330))

def weights(knots, x):
    w = [Q(0)]*5
    j = next(i for i,z in enumerate(knots) if z>=x)
    w[j] = Q(x-knots[j-1], knots[j]-knots[j-1])
    w[j-1] = 1-w[j]
    return w
def form(x):
    return [-q for q in weights(A,x)]+weights(B,x)
def dot(f, vals):
    return sum(a*b for a,b in zip(f,vals))
M = [form(x) for x in [start]+X]
def oracle(ticks):
    if all(z >= 500 for z in ticks):
        return "THROUGHOUT"
    return "MOVES" if any(u-v >= 500 for u in ticks for v in ticks) else "UNDECIDED"
def result(a,b,c=None):
    return m.evaluate({(12,202): a, (14,202): b, (12,101): [8098]*5,
                       (14,101): c if c else [8078]*5})
def example(name,a,b,c=None):
    assert a[-1]==5300 and b[-1]==5881
    ref=[dot(f, a+b) for f in M]
    d=ref[1:]
    r=result(a,b,c)
    assert [u*10000 for u in r["d_s202"]]==d and r['answer']==oracle(d)
    assert (m.at(b,14,Q(3,10))-m.at(a,12,Q(3,10)))*10000==ref[0]
    print(name, "12c",a,"14c",b)
    print(" left",ref[0],"six",','.join(map(str,d)),"tool",r["answer"],r['tags'],
          "incl.left",oracle(ref),"six.range",max(d)-min(d),"minabs6",min(map(abs,d)))
    return d

a=[5300]*5
b=[5820]*4+[5881]
example("control",a,b)
example("left1",[8100]+a[1:],b)
example("left2",[8100]+a[1:],[5391]*4+[5881])
for v in [5800,5799,5381,5382,5801]:
    example("gate"+str(v),a,[v]*4+[5881])
example("interior.max",a,[5600,5600,6200,5600,5881])
example("signed.mov",a,[3000,3000,3100,3200,5881])
example("both",a,[6900]*4+[5881])
example("control.flag",a,[5881]*5,[8078,8078,7590,8078,8078])
ad=[5500,5500,5500,5757,5300]
bd=[5781,5781,5781,5781,5881]
d=example("shared",ad,bd)
# Independent per-row perturbation in [-1/2,1/2]. Max of an affine
# pairwise difference on the box = nominal + half the L1 norm.
def bound(i,j):
    return d[i]-d[j]+sum(abs(p-q) for p,q in zip(M[i+1],M[j+1]))/2
best=max((bound(i,j),i+1,j+1) for i,j in product(range(6), repeat=2))
print("shared: exact max feasible spread, where",*best,"min cannot exceed",min(d)+1)
assert best==(Q(8493,17),6,5) and best[0]<500 and min(d)+1<500
# Explicitly check all corners as a second check, not using the producer interpolation.
extremes=Counter()
for err in product([Q(-1,2),Q(1,2)],repeat=10):
    perturbed=[v+dot(f,err) for v,f in zip(d,M[1:])]
    extremes[oracle(perturbed)]+=1
print('shared vertices',dict(extremes))
# All six decision positions: include exactly five free coordinates rather than four.
g=[-500,0,79,80,81,82,499,500,501,581,1081]
seen=Counter()
for v in product(g,repeat=5):
    d=v+(581,)
    got=m.answer([Q(q,10000) for q in d])
    assert got==oracle(d)
    seen[got]+=1
print("6-value order", sum(seen.values()),dict(seen))
rng=Random(1222)
seen=Counter()
for _ in range(3000):
    x=[rng.randrange(4800,5701) for _ in range(4)]+[5300]
    y=[rng.randrange(5200,6101) for _ in range(4)]+[5881]
    z=[dot(f,x+y) for f in M]
    r=result(x,y)
    assert z[1:]==[q*10000 for q in r['d_s202']]
    assert r['answer']==oracle(z[1:])
    seen[r['answer']+'->'+oracle(z)]+=1
print("synthetic rows only: six vs closed interval",sum(seen.values()),dict(seen))
