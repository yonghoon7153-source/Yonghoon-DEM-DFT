import sys, json
sys.path.insert(0, sys.argv[3])
import recheck as R
from pathlib import Path
NEW, OLD = Path(sys.argv[1]), Path(sys.argv[2])
r71 = R.load(NEW / "curve_run71_7x7_m20_load_unload.csv")
r55 = R.load(OLD / "curve_run55_2x2_m26_v001.csv")
r72 = R.load(NEW / "curve_run72_7x7_m26_c1e6.csv")
r73 = R.load(NEW / "curve_run73_7x7_m26_c1e5_nl35.csv")
for r in r55:
    r["phase"] = "load"
s71p = R.series(r71, "phi_m"); s55p = R.series(r55, "phi_m")
a = [x for x,_ in s71p]; b = [x for x,_ in s55p]
for lo, hi in ((0.78, 0.95), (0.80, 0.95), (0.84, 0.95), (0.78, 0.84)):
    knots = sorted(set(x for x in a if lo <= x <= hi) | set(x for x in b if lo <= x <= hi))
    rels = []
    for x in knots:
        p55 = R.interpolate(x, b, s55p); p71 = R.interpolate(x, a, s71p)
        if p55 > 0:
            rels.append((abs(p71/p55 - 1)*100, x, p71, p55))
    rels.sort(reverse=True)
    print(lo, hi, 'max pointwise |rel| %', rels[0][:4] if rels else None, 'n', len(rels))
    # also with P55 >= 0.05 MPa
    rr = [t for t in rels if t[3] >= 0.05]
    print('   with P55>=0.05 MPa:', rr[0] if rr else None)
# 72 vs 73 order swap
s72 = R.series(r72, "u_m"); s73 = R.series(r73, "u_m")
print('73v72 0-22', R.compare(s73, s72, end=0.022)['ratio_pct'])
print('72v73 0-22', R.compare(s72, s73, end=0.022)['ratio_pct'])
