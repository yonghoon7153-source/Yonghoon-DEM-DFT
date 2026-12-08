"""Orbit counts for a 4a (S-site) dopant + k V_Li in 3x3x3 (reuses the FE evidence helpers)."""
import sys, math
sys.path.insert(0, sys.argv[1])
import fe_geometry_repro as g
L, S, Li, B4 = g.build(3)
red, key, Linv = g.reducer(L)
d4a = S[0]
st = g.stabiliser(L, S, Li, d4a)
pl = g.perms(L, Li, d4a, st)
dLi = g.mic(L, Linv, Li - d4a)
sh = sorted({round(x, 3) for x in dLi})
print(f"4a stabiliser ops {len(st)} · Li shells {sh[:4]} A")
allLi = list(range(len(Li)))
for k in (1, 2):
    a = g.burnside(pl, allLi, k)
    b, n = g.brute_subsets(pl, allLi, k)
    print(f"  4a + {k}V: orbits {a:,} (brute {b:,} · raw {math.comb(len(allLi), k):,})")
