"""Check the aspect filter on pre-run geometries only. No writes to inputs."""
import sys, math, json
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]).resolve()/"db/inputs/agc_li_diffusion_2026_12_23"))
import cells_check as c
def ratio(M):
    lens=np.linalg.norm(M,axis=0)
    return round(float(lens.max()/lens.min()),5)
c._m.hnf2=c.sublattices
allc=c._m.reduced_supercells(c.hexl(4.3),20,2.6)
bad=[(n,H.tolist(),ratio(V)) for n,H,V in allc if ratio(V)>2.6]
print("hex input / aspect > 2.6, first 3",len(bad),bad[:3])
for alloy,lat in [('Li3Ag',3.202),('LiAg',3.17),('Li',3.43)]:
    for h in ['110','111']:
        lat2,m,dz=c.plane(alloy,lat,h)
        npl=max(5,round(9/dz)+1)
        candidates=[r for r in c.match(c.hexl(4.30),lat2,NP=20,NL=60,max_eps=.03,max_area=.09,max_aspect=2.6) if r['area_A2']<=330]
        best=min(candidates,key=lambda r:(20*r['nP']+m*npl*r['nLi_per_layer'],round(r['max_eps_pct'],2)))
        print(alloy,h,"candidate_count",len(candidates),"primary",best['HNF_P'],best['HNF_Li'],best['nP'],best['nLi_per_layer'],npl,ratio(best['_Vr']),ratio(best['_U']),"all exceeding on either final basis",sum(max(ratio(r['_Vr']),ratio(r['_U']))>2.6 for r in candidates))
