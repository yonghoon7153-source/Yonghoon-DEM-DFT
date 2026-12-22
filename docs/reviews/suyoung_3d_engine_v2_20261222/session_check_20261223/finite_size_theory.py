"""Is the finite element force of hertz_reference.json right?  Compared with contact theory for a sphere of finite size (small depths only).

Hertz counts the approach from points far inside a half space.  Here it is counted from the mid-plane of the sphere, which moves too:
approach of one side = a^2 / R - F f(a) / (pi E),  f(a) = 2 (1 + nu) R^2 / (a^2 + 4 R^2)^1.5 + (1 - nu^2) / (a^2 + 4 R^2)^0.5,  F = 4/3 E / (1 - nu^2) a^3 / R
(Tatara's form, written from memory; the check is that two independent roads meet at small depth)."""
import json, math
from pathlib import Path
nu = 0.25
d = json.load(open(Path(__file__).resolve().parents[1] / "known_solutions/hertz_reference.json"))


def ratio(delta):
    lo, hi = 1e-6, 1.0
    for _ in range(200):
        a = 0.5 * (lo + hi)
        F = 4 / 3 / (1 - nu * nu) * a ** 3
        f = 2 * (1 + nu) / (a * a + 4) ** 1.5 + (1 - nu * nu) / (a * a + 4) ** 0.5
        lo, hi = (lo, a) if a * a - F * f / math.pi > delta else (a, hi)
    return F / (4 / 3 / (1 - nu * nu) * delta ** 1.5)


print("flattening of one side / R   finite elements / Hertz   finite-size theory / Hertz   difference %")
for x, q in zip(d["flattening_per_side_over_R"], d["nu_0.25"]["force_over_hertz"]):
    if x <= 0.12:
        print(f"{x:7.4f}   {q:.4f}   {ratio(x):.4f}   {100 * (q / ratio(x) - 1):+.1f}")
