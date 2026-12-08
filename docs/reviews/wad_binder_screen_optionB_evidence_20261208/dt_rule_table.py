"""dt-rule table from scripts/wad_binder_screen_optB.py (pure arithmetic): one Ag sphere with N type-4 bridges
to CB neighbours (Ag is the binding atom), interface bridges absent; s3 = 1, s4 = s."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]) / "scripts"))
import wad_binder_screen_optB as wbs  # noqa: E402

print("N  s   damping-only(lever)  combined-bound   m  dt_us        dt/bound  conservative  dt/cons  est_h")
for n in (6, 8, 10, 12):
    for s in (1.0, 3.0, 10.0, 30.0):
        types = {1: 3}
        bonds = []
        for k in range(n):
            types[100 + k] = 2
            bonds.append((4, 1, 100 + k))
        r = wbs.dt_rule(types, bonds, {3: 1.0, 4: s}, exclude_ids=set(range(100, 100 + n)))
        lo, hi = wbs.estimate_hours(r["step_mult"])
        print(f"{n:2d} {s:4g}  {wbs.ag_rot_damping_bound_us(n, s):.3e}            {r['bound_us']:.4e}   "
              f"{r['step_mult']:2d} {r['dt_us']:.4e}  {r['dt_over_bound']:.3f}     {r['conservative_bound_us']:.3e}"
              f"     {r['dt_over_conservative']:.2f}    {lo:.1f}-{hi:.1f}")
