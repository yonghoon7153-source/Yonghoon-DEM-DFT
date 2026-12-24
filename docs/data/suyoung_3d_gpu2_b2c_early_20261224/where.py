import sys
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[3]/'scripts'))
import numpy as np, suyoung_3d_engine_gpu2_judge as J
r=J.Return(sys.argv[1],only_diagnosis=True); r.not_started=['gate_v0_shake','num_shake']
names=('num_base','num_again','num_renumber'); F={q:[f for f in r.frames(q) if f['phase']=='load'] for q in names}
g=lambda f,k: np.array([x[k] if x[k] is not None else np.nan for x in f],float)
# at the same lid pressure: height, porosity, AM share
print('P(MPa) | height um base/again/renumber | porosity % | AM share inside')
for P in (10,30,100,200,300):
    out=[]
    for q in names:
        f=F[q]; p=1e3*g(f,'p_lid_gpa'); k=int(np.argmax(np.maximum.accumulate(p)>=P)); out.append((g(f,'lid_height_um')[k],100*g(f,'porosity')[k],g(f,'am_share_inside')[k]))
    print(P,'| '+' '.join('%.3f'%o[0] for o in out),'| '+' '.join('%.2f'%o[1] for o in out),'| '+' '.join('%.3f'%o[2] for o in out))
h0,p0=J.pressing(r.frames('num_base'))
for q in names[1:]:
    h,p=J.pressing(r.frames(q)); lo=max(h.min(),h0.min()); x=np.linspace(h0.max(),lo,4000); d=1e3*(np.interp(-x,-h,p)-np.interp(-x,-h0,p0)); P0=1e3*np.interp(-x,-h0,p0)
    print(q,'rms by pressure band (MPa):',' '.join('%s: %.2f'%(b,np.sqrt(np.mean(d[(P0>=b[0])&(P0<b[1])]**2))) for b in((0,10),(10,30),(30,100),(100,200),(200,301)) if ((P0>=b[0])&(P0<b[1])).any()))
f=F['num_base']; h=g(f,'lid_height_um'); p=1e3*g(f,'p_lid_gpa'); k=h<h.min()+0.15; print('slope near the end: %.0f MPa per um'%(-np.polyfit(h[k],p[k],1)[0]))
print('steps at load end',{q:F[q][-1]['steps'] if 'steps' in F[q][-1] else None for q in names})
for n in ('num_base',):
    q=r._clock(n); print([{k:(round(v,4) if isinstance(v,float) else v) for k,v in c.items() if not isinstance(v,(list,dict))} for c in q][:2])
