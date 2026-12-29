"""The four beds of block 2c: readings at eight lid pressures, repainting, lost points (own count, frames only).
    python3 -I look4.py <folder the bundle was unpacked in>"""
import json,sys
import numpy as np
D=sys.argv[1]+'/out/beds/'
N=('base','again','renumber','shake')
F={n:[json.loads(l) for l in open(D+f'num_{n}.part1.frames.jsonl')] for n in N}
print('lid MPa | porosity % (base again renumber shake) | spread | AM share inside')
for t in (0.01,0.03,0.05,0.1,0.15,0.2,0.25,0.3):
    a=[];b=[]
    for n in N:
        f=[r for r in F[n] if r['phase']=='load'] or F[n]
        i=next((k for k,r in enumerate(f) if r['p_lid_gpa']>=t),len(f)-1); a.append(100*f[i]['porosity']); b.append(f[i]['am_share_inside'])
    print('%4.0f'%(1e3*t),' '.join('%.2f'%q for q in a),'| %.2f |'%(max(a)-min(a)),' '.join('%.3f'%q for q in b),'| %.3f'%(max(b)-min(b)))
for n in N:
    f=F[n]; print(n,'frames',len(f),'phases',sorted({r['phase'] for r in f}),'same colour nodes max',max(r['same_colour_nodes'] for r in f),'repaintings',f[-1]['recolourings'],
      'nodes with 3 or more max',max(r['nodes_three_or_more'] for r in f),'unsolved max',max(r['unsolved'] for r in f),'surface points lost',max(r['surface_points_lost'] for r in f),'pairs without surface points max',max(r['pairs_without_surface_points'] for r in f))
    e=f[-1]; print('   end: height %.3f um porosity %.2f %% share inside %.3f remainder/w_lid %.3g'%(e['lid_height_um'],100*e['porosity'],e['am_share_inside'],e['remainder']/e['w_lid']))
# where the pressure swings: rms of the difference to the base in windows of the base pressure
hb=np.array([r['lid_height_um'] for r in F['base'] if r['phase']=='load'])[::-1]; sb=np.array([r['p_lid_gpa'] for r in F['base'] if r['phase']=='load'])[::-1]
for n in N[1:]:
    h=np.array([r['lid_height_um'] for r in F[n] if r['phase']=='load'])[::-1]; s=np.array([r['p_lid_gpa'] for r in F[n] if r['phase']=='load'])[::-1]
    d=np.interp(hb,h,s)-sb; print(n,' '.join('%g-%g MPa: rms %.1f mean %+.1f'%(1e3*lo,1e3*hi,1e3*np.sqrt((d[(sb>=lo)&(sb<hi)]**2).mean()),1e3*d[(sb>=lo)&(sb<hi)].mean()) for lo,hi in ((0,.03),(.03,.1),(.1,.2),(.2,.31))))
