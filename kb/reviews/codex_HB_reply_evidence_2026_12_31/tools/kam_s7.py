"""Optional primary-source check. Reads user-supplied original PDF, no network or writes."""
import hashlib, json, sys
from pathlib import Path
import numpy as np
import pymupdf
p=Path(sys.argv[1])
assert hashlib.sha256(p.read_bytes()).hexdigest()=='34639b49ff148a8ee32726f5e2b66816c8e12dfe2ae0ef18fe6e61ab2284d70c'
doc=pymupdf.open(p)
d=doc[9].get_drawings()
# p.10 Fig S7. Vector paths identified visually using legend, color, and dashing.
x0=d[2]['rect'].x0
x1=d[12]['rect'].x0
ym180=d[13]['rect'].y0
ym60=d[25]['rect'].y0
def read(i,T):
    w=d[i]['items']
    a=[w[0][1]]+[pt[2] for pt in w]
    t=np.array([(p.x-x0)*1000/(x1-x0) for p in a])
    assert np.allclose(t,[0]+list(range(200,1001,100)),atol=.002)
    v=[-60-120*(p.y-ym60)/(ym180-ym60) for p in a]
    return float(np.interp(T,t,v))/1000
out={}
for T in (0,723,823):
    # S7 elemental endpoints are Li2S and P2S5. Per atom -> per formula.
    X=14*read(83,T)-8*read(48,T)
    row={'X':X, 'delta_X_vs_pin': X-{0:.199,723:.1465,823:.1370}[T]}
    if T:
        C7=14*(read(72,T)-read(83,T))
        h=8*(read(49,T)-read(48,T))
        row.update(C7=C7,h=h,g=-X-C7+h)
    out[T]=row
print(json.dumps(out,indent=2,ensure_ascii=False))
