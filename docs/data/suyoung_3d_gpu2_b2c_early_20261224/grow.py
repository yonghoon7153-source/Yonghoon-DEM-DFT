import sys
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[3]/'scripts'))
import numpy as np, suyoung_3d_engine_gpu2_judge as J
r=J.Return(sys.argv[1],only_diagnosis=True); r.not_started=['gate_v0_shake','num_shake']
F={q:{f['steps']:f for f in r.frames(q) if f['phase']=='load'} for q in ('num_base','num_again','num_renumber')}
keys=[k for k,v in next(iter(F['num_base'].values())).items() if isinstance(v,float)]
def rel(q,k,s): a,b=F['num_base'][s][k],F[q][s][k]; return abs(a-b)
S=sorted(set(F['num_base'])&set(F['num_again'])&set(F['num_renumber']))
print('steps | height base | p_lid base MPa | |d p_lid| again, renumber (Pa) | |d e_elastic|/e again, renumber | |d d_plastic|/d')
for s in (20,200,1000,2000,4000,6000,8000,10000,15000,20000,30000,40000,60000,80000,100000,130000,160000,174000):
    s=min(S,key=lambda x:abs(x-s)); b=F['num_base'][s]
    e=lambda q,k: rel(q,k,s)/max(abs(b[k]),1e-300)
    print('%7d | %.4f | %9.4g | %9.3g %9.3g | %8.2g %8.2g | %8.2g %8.2g'%(s,b['lid_height_um'],1e3*b['p_lid_gpa'],1e9*rel('num_again','p_lid_gpa',s),1e9*rel('num_renumber','p_lid_gpa',s),e('num_again','e_elastic'),e('num_renumber','e_elastic'),e('num_again','d_plastic'),e('num_renumber','d_plastic')))

# every frame: the largest difference inside windows of 2,000 steps, and the largest jump from one window to the next
for q in ('num_again','num_renumber'):
    x=np.array(S); d=np.array([1e9*abs(F['num_base'][s]['p_lid_gpa']-F[q][s]['p_lid_gpa']) for s in S]); w=x//2000
    m=np.array([d[w==k].max() for k in np.unique(w)]); k=np.unique(w)*2000; on=m>0; top=np.maximum.accumulate(m)
    j=top[1:]/np.maximum(top[:-1],1e-300); first=np.flatnonzero(top>1)[0]; big=first+1+np.argsort(-j[first:])[:4]
    print(q,'first frame that differs: step',x[np.flatnonzero(d>0)[0]],'| highest so far (Pa) at steps',{int(k[i]):float('%.3g'%top[i]) for i in range(0,len(k),8)},'| largest jumps between windows',[(int(k[i]),float('%.3g'%top[i-1]),float('%.3g'%top[i])) for i in big if i<len(k)])
