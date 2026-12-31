"""Tightened v1/v2 geometry comparison; species-wise assignment after periodic image matching.
Submits no jobs, evaluates no energies. Diagnostics do not reselect references."""
from pathlib import Path
import sys,math,json,itertools,gzip
from collections import Counter
import numpy as np
from scipy.optimize import linear_sum_assignment
BASE=Path(__file__).resolve().parents[1]
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else BASE/'snapshot'
raw=root/'db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901'
U={x['task']:x for x in map(json.loads,gzip.decompress((raw/'uma.jsonl.gz').read_bytes()).decode().splitlines())}
D={x['job']:x for x in map(json.loads,gzip.decompress((raw/'dft.jsonl.gz').read_bytes()).decode().splitlines())}
C=json.loads((root/'db/inputs/cascade_metal_site_2026_12_29/cells.json').read_text(encoding='utf8'))
side=C['cell'][0][0]
assert np.allclose(C['cell'],np.eye(3)*side)
def mic(x):return x-side*np.rint(x/side)
def compare(left,right):
    a,b=(U[x] for x in (left,right))
    s,t=np.array(a['sym']),np.array(b['sym'])
    assert Counter(s)==Counter(t)
    X,Y=np.array(a['pos']),np.array(b['pos'])
    X=X-X[s=='P'][0]
    diff=s[:,None]!=t[None,:]
    vals=[]
    for pe in itertools.permutations(range(3)):
        for sg in [(1,1,1),(-1,-1,1),(-1,1,-1),(1,-1,-1)]:
            for p in Y[t=='P']:
                y=X[:,pe]*sg+p
                for it in range(4):
                    z=mic(y[:,None]-Y[None,:])
                    i,j=linear_sum_assignment(np.sum(z*z,axis=2)+diff*1e6)
                    assert np.all(s[i]==t[j])
                    delta=z[i,j]
                    y-=delta.mean(axis=0)
                dr=np.linalg.norm(delta,axis=1)
                vals.append((float(np.sqrt((dr**2).mean())),float(dr.max())))
    return dict(zip(('rms_A','max_A'),min(vals)))
res={}
for c in ['Li7','host']:
    res[c]=y={}
    y['alignment']={f'v{i}_v{j}':compare(f'{c}/v{i}',f'{c}/v{j}') for i,j in itertools.combinations(range(3),2)}
    bestsrc={}
    for i in range(3):
        u=U[c+'/v'+str(i)]
        t,_,j=u['src'].partition('#')
        bestsrc[i]=U[t]['q'][int(j)]['E'] if j else U[t]['E']
    y['v2_v1_deltas_eV_cell']=dict(source=bestsrc[2]-bestsrc[1],tight=U[c+'/v2']['E']-U[c+'/v1']['E'],DFT_SP=D[c+'/s2']['E']-D[c+'/s1']['E'])
    y['mode_span_THz']={}
    for i in range(3):
        freqs=U[c+'/v'+str(i)]['freq_THz']
        y['mode_span_THz']['v'+str(i)]=[min(map(min,freqs)),max(map(max,freqs))]
    y['v2_v0_823_shift_with_floors_eV_cell']={}
    for f in (.5,1.):
        def vib(i):
            e0=8.617333262e-5*823
            rows=U[c+'/v'+str(i)]['freq_THz']
            a=[e0*np.log(2*np.sinh(.004135667696*np.maximum(v,f)/(2*e0))) for v in rows]
            return (sum(np.sum(v) for v in a)+np.mean([np.sum(v[:3]) for v in a[1:]]))/len(a)
        def corrected(i):
            r=D[f'{c}/x{i}']
            return r['E']-r['P']**2*r['V']*(1/21.7+1/32.5)/(4*160.21766)
        y['v2_v0_823_shift_with_floors_eV_cell'][f]=corrected(1)-corrected(0)+vib(2)-vib(0)
print(json.dumps(res,indent=2))
