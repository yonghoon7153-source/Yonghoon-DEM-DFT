"""Analytical counterexamples only. No solver, deck generation, or material data access."""
from itertools import product
from math import sqrt
from collections import Counter
from pathlib import Path
import sys
results=[]
def example(name,value):
    results.append(name+' = '+str(value))
# Same toothless normal-only force, with a bounded tangent in the assisting direction.
q=1.117; tangent=.35
ratio=(q+tangent)/(1-tangent*q)
assert tangent<=.5 and ratio>2
example('fixed normal-only Fy/(-Fx), with admissible assisting Ft/Fn=.35', (q,ratio))
from math import pi
example('2000 and 5000 rpm smooth circular wall speeds (m/s), radial wall velocity at either rpm',
        (2000*2*pi/60*.0125, 5000*2*pi/60*.0125, 0.0))
example('unit directions at y-gating interface: centre separation vs surface clearance mm',(.405+.045,.405+.045-(.405+.045)))
dt=1.411e-7; cadence=35400*dt
for m in (2,4,7):
    example(f'm{m}: phase-only endpoints / within-half endpoints / span ms',(51-m,26-m,(m-1)*cadence*1000))
example('one chain of 4, phase-only m4 vs padding initial times as zero', (1/47,1/50))
example('sampled contact over four instants with and without a brief gap between samples',('T T T T','T T T T'))
example('two persistent hosts share one guest: unique attached SE vs edges',(1,2))
example('all Z=0: variance / mean','0 / 0 undefined')
example('10 intervals sampled below speed threshold (s), 11 intervals (s)',(10*cadence,11*cadence))
example('single SE, 20 consecutive frames touching 2 AM and 1 wall: occupancy / distinct host triples / one continuing pinch episode',(20,2,1))
example('3-body SE with opposite partners: per-SE wall-and-fast-host pair energies at vwall=0, vAS=1 m/s in J/kg-SE',(0.,.5*(4850*9**3)/(4850*9**3+1640)))
# Definitions directly from prereg lines 174-177; sample D1 technical gates true.
cases=[
 ('only P3 missing', (True,True,True,False,True,False,False,False)),
 ('P2 absent and signal called buried',(True,True,False,True,True,False,False,True)),
 ('jamming with parser failure',(False,True,True,True,True,True,True,False)),
 ('only T4 unresolved',(False,True,True,True,True,False,False,False)),
 ('all data available',(True,True,True,True,True,False,False,False))]
for name,(tech,p1,p2,p3,p4,jam,bad,buried) in cases:
    dispositions=[]
    if tech and p1 and p2 and p3 and p4: dispositions.append('PASS')
    if tech and p1 and p4 and not p2: dispositions.append('TUNING')
    if jam or buried: dispositions.append('PIVOT')
    if bad: dispositions.append('HOLD')
    example(name,dispositions)
# P2 rpm pairing. C>U and declustering at low rpm only; C<n0 at high rpm.
Ulo,Clo,Uhi,Chi,N0=.1,.2,.16,.15,.17
example('P2 mixed rpm witness: pooling N0_high with C_low vs requiring C_high>N0_high',
         (Clo>Ulo and Clo>N0, Clo>Ulo and Chi>N0))
out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
(out/'logic_examples.txt').write_bytes(('\n'.join(results)+'\n').encode('utf8'))
print('synthetic demonstrations',len(results))
