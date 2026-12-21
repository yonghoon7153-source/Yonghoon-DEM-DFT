"""D1 synthetic rational checks. Numbers in rows are units of 1e-4."""
from fractions import Fraction as F
from hashlib import sha256
import json

small, large = F(1,40), F(1,20)
T = (300,600,900)


def interp(y, duration, t=T):
    out = []
    for u in (F(1,3), F(2,3)):
        step = u*duration
        i = next(i for i in range(len(t)-1) if t[i] <= step <= t[i+1])
        x = (step-t[i])/(t[i+1]-t[i])
        out.append(((1-x)*y[i]+x*y[i+1])/10000)
    return out


def avg(y):
    return sum(y, F(0))/len(y)


def cls(d, ctrl=0):
    if abs(ctrl) >= small:
        return 'uncertain:control'
    return 'met' if abs(d)<small else 'not_met' if abs(d)>=large else 'uncertain'


def pair(a, b, t=T):
    d = [x-y for x,y in zip(interp(b,1155,t),interp(a,990))]
    m = avg(d)
    r = (avg(b)-avg(a))/10000
    print('differences', list(map(float,d)), 'mean', m, float(m), cls(m), 'row', float(r), cls(r))
    return m


for n in [825,990,1155]:
    f = (n+19)//20
    print(n,'trace',[min(20*i,n) for i in range(1,f+1) if i==1 or i%15==0 or i==f], 'tail', n-20*(f-1))
    if n > 825:
        print('mid weights', [str(avg(interp(row,n))) for row in [[10000,0,0],[0,10000,0],[0,0,10000]]])
print('first weight u=.30', (300-F(3,10)*990)/280)
print('boundary',[(str(q),cls(q)) for q in [small-F(1,10000),small,large,-small,-large]])
print('cx04b')
for shift in range(400):
    a = [5300,5312,5291]
    b = [5550+shift,5562-shift,5541]
    assert (avg(b)-avg(a))/10000 == small
    assert avg(interp(b,1155))-avg(interp(a,990)) == F(24725,1000000)
pair(a,b)
print('cx04c stored vs ideal')
for change,slope in [(200,-700),(300,700),(450,-700),(250,-700),(500,-700)]:
    x,y = [[5300+off+F(slope*t,n) for t in T] for n,off in [(990,0),(1155,change)]]
    exact = avg(interp(y,1155))-avg(interp(x,990))
    assert exact == F(change,10000)
    xx,yy = list(map(round,x)),list(map(round,y))
    print('ideal', float(exact), cls(exact), 'ticks',xx,yy)
    pair(xx,yy)
print('cx04d')
ctrl = pair([7888,7908,7898],[8168,8188,8178])
print('control', cls(F(1,100),ctrl))
print('cancellation: control .8100 in both interiors, 12c and 14c end .5300/.5881')
a,b = [5300]*3,[4190,5390,6590]
assert pair(a,b)==0
print('irregular but increasing t14, nominal count and tail unchanged')
pair(a,b,(300,750,900))
print('frame ratio example', (1+0)/(1+3), 'mean of ratios', (1/1+0/3)/2)
print('binding model: two internally consistent copies, one canonical')
def digest(data):
    return sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()
state = digest(['same synthetic state'])
def fixture(k):
    return dict(arm='H2',state_npz_sha256=state,t=[20,300,600,900,1155],
                f4=[5300,k,k,k,5881],end=5881)
canonical = digest(fixture(5300))
for k in (5300,5900):
    receipt = fixture(k)
    local_line = digest(receipt)
    print('k',k,'state',state==receipt['state_npz_sha256'],'local',local_line==digest(receipt),
          'registered',canonical==digest(receipt),'absent -> pending -> bind',canonical==local_line)
    pair(a,receipt['f4'][1:4])
