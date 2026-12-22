"""Attack 2: log radius rule - formula in the text (L231) against the module; own code, decimals with 60 digits."""
# Written for the module as it was at commit 83ff3aa95: V7_TREE = a checkout of that commit (the paths of the reviewer's machine are taken out).
TREE=__import__('os').environ['V7_TREE']
import sys, math, random
from decimal import Decimal as D, getcontext, Context, ROUND_HALF_EVEN, ROUND_CEILING
from fractions import Fraction as F
sys.path.insert(0,TREE+'/scripts')
import req04_weak_boundary as wb
getcontext().prec = 80

def text_rule(a, eps=D("0.02")):
    """L231 word for word: n = ceil(ln(max/min) / (2 ln 1.02)); u_k = a_min (a_max/a_min)^((2k+1)/(2n)), 12 significant digits;
    neighbour boundary = geometric mean; if any |a_used - a| > 0.02 a: n += 1."""
    v = [D(x) for x in a]; lo, hi = min(v), max(v)
    n = int((( (hi/lo).ln() ) / (2*(1+eps).ln())).to_integral_value(rounding=ROUND_CEILING))
    n = max(n, 1)
    while True:
        u = [ (lo * ((hi/lo).ln()*(2*k+1)/(2*n)).exp()) for k in range(n)]
        u = [D(f"{x:.11E}") for x in u]
        out = []
        for x in v:
            k = 0
            while k < n-1 and x*x >= u[k]*u[k+1]: k += 1
            out.append(u[k])
        if all(abs(p-q) <= eps*q for p,q in zip(out, v)): return n, out
        n += 1

def show(label, a, R="10"):
    try:
        b = wb.log_radius_bins(a, R); m = (b.n_bins, [str(x) for x in b.a_used])
    except wb.WeakBoundaryError as e:
        m = 'REFUSED ' + str(e)
    try: t = text_rule(a)
    except Exception as e: t = ('ERR', repr(e))
    same = isinstance(m, tuple) and m[0]==t[0] and all(D(x)==y for x,y in zip(m[1],t[1]))
    print(f"{label:<46} module {m}\n{'':<46} text   n={t[0]} {[str(x.normalize()) if hasattr(x,'normalize') else x for x in t[1]][:4]}  {'same' if same else '*** DIFFERENT'}")

show("exact 1.0404 (= 1.02^2)", ["1", "1.0404"])
show("1.0404 + 1e-14", ["1", "1.04040000000001"])
show("1.0404 + 1e-12", ["1", "1.040400000001"])
show("1.02^4", ["1", "1.08243216"])
show("1.02^4 + 1e-13", ["1", "1.0824321600001"])
show("single value", ["0.25"]*3)
show("single value two spellings", ["0.25","0.250"])
show("zero range + 1 ulp", ["0.25","0.25000000000000006"])
show("very small", ["1e-9","0.35"], "0.5")
print()
# a tie: a^2 = u_k u_{k+1} exactly
hits = []
rng = random.Random(3)
for t in range(200000):
    pass
    break
# construct: n=2 bins, centres c0,c1 (12 digits) with c0*c1 a perfect decimal square
found = 0
for p in range(1000, 1300):
    lo = D(1); hi = (D(p)/1000)**2
    if hi <= lo: continue
    a = ["1", str(hi)]
    b = wb.log_radius_bins(a, "10")
    if b.n_bins != 2: continue
    c0, c1 = D(b.a_used[0]), D(b.a_used[1])
    prod = c0*c1
    s = prod.sqrt()
    mid = D(p)/1000
    if prod == mid*mid:
        found += 1
        r = wb.log_radius_bins(["1", str(mid), str(hi)], "10")
        print("tie: ", a, "mid", mid, "centres", c0, c1, "->", r.a_used[1], "(upper bin)" if D(r.a_used[1])==c1 else "(lower bin)")
        if found >= 3: break
print("ties found", found)

print("\n--- a_c just below R (text: four refusal reasons only)")
for a, R in ((["0.4999","0.51"],["0.5","0.6"]), (["0.45","0.4995"],["0.5","0.5"]), (["0.2","0.4951","0.4999"],"0.5")):
    try:
        b = wb.log_radius_bins(a, R); print(a, R, 'ok', b.a_used)
    except wb.WeakBoundaryError as e: print(a, R, 'REFUSED', e.reason, '| text reasons: ac_missing ac_nonfinite ac_nonpositive ac_ge_R')
print("\n--- how close to R must a_c be?")
bad = 0; tot = 0; ex = None
for t in range(4000):
    lo = rng.uniform(0.02, 0.3); hi = rng.uniform(0.4800, 0.4999999)
    a = [repr(lo), repr(hi)]
    tot += 1
    try: wb.log_radius_bins(a, "0.5")
    except wb.WeakBoundaryError as e:
        bad += 1; ex = (a, e.reason)
print("top bond uniform in 0.4800-0.5 (R 0.5):", bad, "of", tot, "refused with", ex)
