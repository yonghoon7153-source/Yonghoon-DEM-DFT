#!/usr/bin/env python3
"""F7 (choice b of the notes): an excess found in a run whose normal force 'could not be read' holds the whole bed.  A bond that is ABSENT from the dump is more likely broken than unread:
then the run is not free of breaks, there is no pair (L485: "두 런 모두 파단 0 건인 W 짝"), and the difference of the forces is load that moved over, not W."""
from atk import *
A,B=HOLDS; X=KM["0.28"]
def broken36(event):
    """Bond 36 of W 0.28 breaks at 15300; the bonds next to it (31, 32, 33, 38 at particle 1) carry 3 % more afterwards.  event = the store/local line is there or lost."""
    r=bed()[X]; r=r._replace(breaks=((36,15300),) if event else ())
    for s in HOLDS:
        f={b:tuple(repr(float(x)*(1.03 if b in (31,32,33,38) else 1.0)) for x in v) for b,v in r.holds[s].forces.items() if b!=36}
        r=hold(r,s,forces=f)
    return r
for name,r in (("the break is in the event list",broken36(True)),("the event line is lost (bond 36 is not in the dump)",broken36(False))):
    runs=bed(); runs[X]=r; got=look(runs)
    print(f"{name:56s} GO {sum(v[0]=='GO' for v in got.values())} of 8 ·",{short(k):sorted(v[1]) for k,v in got.items() if v[1]})
# a value that is there but cannot be read (row present, F_n missing): the rule of the last review, unchanged
runs=bed(); r=runs[X]; r=fset(fset(r,A,37,0,None),A,36,1,"1.9"); runs[X]=r; got=look(runs); print(f"{'row of 37 there, its F_n unread, excess on 36':56s} GO {sum(v[0]=='GO' for v in got.values())} of 8")
