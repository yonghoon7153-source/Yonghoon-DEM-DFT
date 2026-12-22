from atk import *
runs=bed()
for W in ("0.28","0.56"):
    for s in HOLDS: runs[KM[W]]=all_forces(runs[KM[W]],s,lambda b,v:(("0.0",) if b<36 else v[:1])+v[1:])
runs[KM["0.28"]]=runs[KM["0.28"]]._replace(S3_dump_sha256=None)          # the partner is itself held (N/A)
g=look(runs); print("inner normals all 0 in both, partner W 0.28 held for another reason -> W 0.56:",{s[-3:]:(g[KM['0.56'],s][0],sorted(g[KM['0.56'],s][1])) for s in HOLDS})
