#!/usr/bin/env python3
"""Writes three campaigns as plain JSON text (all numbers as strings / ints), so that every Python reads the same input."""
import json, random, sys
from atk import *
from gen import make_bed
def dump(r):
    return dict(arm=r.arm,P=r.P_fab_MPa,seed=r.seed,W=r.W_Jm2,particles=[list(p) for p in r.particles],faces=[[*f[:5],list(f.n),list(f.c)] for f in r.faces],bonds=[list(b) for b in r.bonds],
                breaks=[list(b) for b in r.breaks],S3=r.S3_step,sha=r.S3_dump_sha256,holds={s:[[list(x) for x in h.records],h.dump_step,h.dump_sha256,[[b,list(v)] for b,v in h.forces.items()],h.rho_class] for s,h in r.holds.items()},
                setup=list(r.setup),src=r.force_source,hist=r.pressure_history,fl=list(r.face_list))
rng=random.Random(42)
own,n=make_bed(rng,area=lambda g:10**g.uniform(-9,2),p_multi=0.5,radius=lambda g:10**g.uniform(-2.5,-0.5))
json.dump({"mixed":[8,[dump(r) for r in t.mixed_campaign().values()]],"own":[n,[dump(r) for r in own.values()]],"seeds":t.SEEDS,"force":t.FORCE_PAIRS,"lag":list(TESTS.laguerre)},open("out/q6_input.json","w"))
