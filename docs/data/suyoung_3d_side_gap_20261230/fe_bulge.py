"""How far a yielding ball bulges sideways between two smooth plates: finite elements of fe_plastic.py (docs/reviews/suyoung_3d_engine_v2_attack_20261223), one column more.
    python fe_bulge.py OUT.json [MESH] [YIELD_GPA]"""
import json
from pathlib import Path
import sys

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "docs/reviews/suyoung_3d_engine_v2_attack_20261223"))
from fe_plastic import Body  # noqa: E402

out, n, Y = Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 24, float(sys.argv[3]) if len(sys.argv) > 3 else 0.426
E_, nu = 22.06, 0.36
mu, lam = E_ / 2 / (1 + nu), E_ * nu / (1 + nu) / (1 - 2 * nu)
s, rows, d, cut = Body(n, mu, lam, Y), [], 0.0, 1.0
np.seterr(all="ignore")
while d < 0.26 - 1e-9:
    keep, step = (s.u.copy(), s.Fpi.copy(), s.anchor.copy()), (0.005 if d > 0.01 else 0.001) * cut
    try:
        load, radius, J = s.press(float("inf"), 1.0 - d - step, 0.0, 100.0 * E_)
        if not (np.isfinite(load) and np.isfinite(s.u).all()):
            raise ArithmeticError("not finite")
    except (ArithmeticError, RuntimeError, ValueError):
        s.u, s.Fpi, s.anchor = keep
        cut *= 0.5
        if cut < 1e-3:
            break
        continue
    d, cut = d + step, min(1.0, 1.5 * cut)
    r = (s.X + s.u.reshape(-1, 2))[s.arc][:, 0]
    rows.append([d, load / (Y * 4.0), radius, float(r.max()) - 1.0])
json.dump(dict(what="ball between two smooth rigid plates, axisymmetric finite elements", mesh=n, e_gpa=E_, nu=nu, yield_gpa=Y, columns=["flattening_of_one_side_over_R", "force_over_Y_D2", "contact_radius_over_R", "bulge_over_R"], rows=[[float(f"{q:.6g}") for q in r] for r in rows]), open(out, "w"))
for g in (0.005, 0.01, 0.02, 0.03, 0.05):
    q = np.array(rows)
    print(f"mesh {n}: bulge {g:g} R at a flattening of {np.interp(g, q[:, 3], q[:, 0]):.4f}")
