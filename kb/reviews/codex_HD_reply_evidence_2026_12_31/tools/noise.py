"""Cross-check the supplied hypothetical width model. No energy records are read."""
from pathlib import Path
import json,runpy,numpy as np
D=Path(__file__).resolve().parents[1]
W=runpy.run_path(str(D/'snapshot/kb/reviews/claude_HD_repro_2026_12_30/chain_noise.py'))['W']
K=sorted(W)
def group(k):return k.split('_')[:-1]
vec=lambda f:np.array([f(k) for k in K])
s=vec(W.get)
avg=vec(lambda k: np.mean([v for j,v in W.items() if group(k)==group(j)]))
def c(prefix,q):
    def coeff(k):
        return sum(sign*((k==f'{prefix}_paa{n}_{q}')-(k==f'paa{n}_{q}')) for n,sign in [(3,1),(2,-1)])
    return vec(coeff)
m,h=c('zn','m'),c('zn','h')
A=np.stack([m,h,m-h,c('i3','m'),c('i3','h')])
# Same species gets exactly the same error wherever it occurs.
N=200000;seed=20261230
z=np.random.default_rng(seed).standard_exponential((len(K),N))
out=[]
for lab,scale in [('per-species',s),('pair mean',avg),('2x pair mean',avg*2)]:
    # minimum of 2 independent exponential errors with same mean.
    x=A@(z*(scale/2)[:,None])
    for alt in (0,.03):
        events=abs(x+np.array([alt,0,alt,0,0])[:,None])>.05
        out.append({'width':lab,'assumed_true_toy_offset_eV':alt,'P_any5':float(events.any(0).mean()),'P_first3':float(events[:3].any(0).mean())})
for row,expected in zip(out,[(.232,.132),(.297,.195),(.137,.108),(.293,.268),(.559,.444),(.621,.514)]):
    assert max(abs(a-b) for a,b in zip((row['P_any5'],row['P_first3']),expected))<.007
u=abs(A)@(s/2)
assert np.allclose(u[:3],[.04245,.0275,.06995])
# Width remains unchanged when both groups miss the same basin.
common=np.full(len(K),.08)
one=vec(lambda k:.08 if k=='zn_paa3_m' else 0.)
assert np.allclose(A@common,0.) and np.allclose(A@one,[.08,0,.08,0,0])
stats={'scope':'Simulations under the supplied assumptions only. I3 widths are placeholders. G spread does not identify E uncertainty. No lower or upper probability bound.',
'N':N,'seed':seed,'order':['M','H','M-H','I3_M','I3_H'],
'toy_runs':out,'symmetric_half_width_envelope_eV':np.round(u,7).tolist(),
'zero_width_examples':{'common_errors_cancel':True,'one_shared_blind_spot_crosses_threshold':True},
'illustrative_only_other_model':'For independent exponentials, minimum is independent of absolute within-pair difference conditional on fixed rate. One observed width does not identify that rate.'}
(D/'out/noise_sensitivity.json').write_bytes((json.dumps(stats,indent=2)+'\n').encode())
print('width-model diagnostic OK:',[(round(x['P_any5'],4),round(x['P_first3'],4)) for x in out])
