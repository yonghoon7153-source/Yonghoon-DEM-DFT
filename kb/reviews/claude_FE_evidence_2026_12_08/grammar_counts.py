"""Count symmetry-distinct vacancy placements: all orbits vs vacancies restricted to dopant Li shells 1-2 (3x3x3)."""
import sys, math
import numpy as np
sys.path.insert(0, sys.argv[1])
import fe_geometry_repro as g

L, S, Li, B4 = g.build(3)
red, key, Linv = g.reducer(L)
d8, d4b = Li[0], B4[0]
st8, st4 = g.stabiliser(L, S, Li, d8), g.stabiliser(L, S, Li, d4b)
pl8, pl4 = g.perms(L, Li, d8, st8), g.perms(L, Li, d4b, st4)
dLi8 = g.mic(L, Linv, Li - d8); dLi4 = g.mic(L, Linv, Li - d4b)
sh8 = sorted({round(x, 3) for x in dLi8 if x > 1e-6}); sh4 = sorted({round(x, 3) for x in dLi4})
s12_8 = [i for i in range(len(Li)) if i != 0 and round(dLi8[i], 3) in sh8[:2]]
s12_4 = [i for i in range(len(Li)) if round(dLi4[i], 3) in sh4[:2]]
print(f"8c shells 1-2: {sh8[:2]} A -> {len(s12_8)} sites · 4b shells 1-2: {sh4[:2]} A -> {len(s12_4)} sites")
others = [i for i in range(len(Li)) if i != 0]
for lab, pl, full, s12, ks in (("8c", pl8, others, s12_8, (1, 2, 3, 4)), ("4b", pl4, list(range(len(Li))), s12_4, (2, 3, 4, 5))):
    for k in ks:
        a = g.burnside(pl, full, k); b = g.burnside(pl, s12, k)
        print(f"  {lab} + {k}V: all orbits {a:,} (raw {math.comb(len(full), k):,}) · shells 1-2 only {b:,} (raw {math.comb(len(s12), k):,})")
