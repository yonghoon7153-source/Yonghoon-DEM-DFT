"""Tiny analytic counterexamples. No input decks, observations or simulator."""
from math import radians,sin,cos,pi
def check(label, observed, valid):
    assert valid
    print(label,observed)
a,b=100,105.1
rel0=(b-a)/a*100
relsym=2*(b-a)/(a+b)*100
check('T2 first vs symmetric denominator (%)',(rel0,relsym),rel0>5>relsym)
first,end,stride=2135000,4270000,10675
check('snapshots closed, left-open',(len(range(first,end+1,stride)),len(range(first+stride,end+1,stride))),(end-first)//stride==200)
burst=[2348500,2775500,3202500,3629500,4056500]
check('dry through step 1000; planned burst starts in dry',sum(x<=1000 for x in burst),min(burst)>1000)
check('early I frames by 0.6 s',sum(s*4.684e-7<=.6 for s in range(first,end+1,stride)),first*4.684e-7>.6)
fn,ft=cos(radians(60)),sin(radians(60))
check('curved wall: projected Fn/Ft with zero local friction',fn/ft,fn/ft<1)
check('single 2000 rpm ON arm: OFF partners, other rpm',(0,0),len({2000})==1)
# Two finite contact sequences with the same set on the first sampled frame.
previous=[set(),{(1,2)}]; sample={(1,2)}
check('number of new contacts for the same first burst frame',[len(sample-old) for old in previous],[len(sample-old) for old in previous]==[1,0])
check('burst intervals, samples with both endpoints',(12810//5,12810//5+1),12810%5==0)
check('full length modulo a full burst window',4270000%12810,4270000%12810==4270)
