import sys
sys.path.insert(0, sys.argv[2])
import recheck as R
from pathlib import Path
NEW = Path(sys.argv[1])
r71 = R.load(NEW / "curve_run71_7x7_m20_load_unload.csv")
r72 = R.load(NEW / "curve_run72_7x7_m26_c1e6.csv")
s71 = R.series(r71, "u_m"); s72 = R.series(r72, "u_m")
for e in (0.0218794243, 0.021879, 0.0271316690, 0.027132):
    c = R.compare(s71, s72, end=e)
    print(e, c['n_knots'], '%.5f' % c['ratio_pct'], c['end_native'])
