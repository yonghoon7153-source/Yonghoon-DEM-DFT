"""Own recount of the numbering line from the raw frames, without the judge's functions.
    python3 -I recount.py <folder the bundle was unpacked in>"""
import json,itertools,math,sys
import numpy as np
D=sys.argv[1]+'/out/beds/'
def load(n):
    return [json.loads(l) for l in open(D+n+'.part1.frames.jsonl')]
F={n:load('num_'+n) for n in ('base','again','renumber','shake')}
def press(f):
    out=[f[0]]
    for r in f[1:]:
        if r['lid_height_um']<out[-1]['lid_height_um']-1e-12: out.append(r)
    return out
P={n:press(f) for n,f in F.items()}
for n,p in P.items(): print(n,len(F[n]),len(p),'h0 %.4f h1 %.4f pmax %.4f GPa'%(p[0]['lid_height_um'],p[-1]['lid_height_um'],max(r['p_lid_gpa'] for r in p)))
def cur(p):
    h=np.array([r['lid_height_um'] for r in p])[::-1]; s=np.array([r['p_lid_gpa'] for r in p])[::-1]; return h,s
for a,b in itertools.combinations(P,2):
    ha,sa=cur(P[a]); hb,sb=cur(P[b]); lo,hi=max(ha[0],hb[0]),min(ha[-1],hb[-1])
    g=ha[(ha>=lo)&(ha<=hi)]; d=np.interp(g,ha,sa)-np.interp(g,hb,sb)
    print('%-9s %-9s rms %.2f MPa  largest %.1f MPa'%(a,b,1e3*math.sqrt((d**2).mean()),1e3*abs(d).max()))
