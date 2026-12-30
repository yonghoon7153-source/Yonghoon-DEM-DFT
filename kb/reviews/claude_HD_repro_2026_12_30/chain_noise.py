#!/usr/bin/env python3
"""chain_noise.py — how often does the chain-length rule say "add chain 4" from search noise alone?

Input = the search widths already on record (|lowest G of group A - lowest G of group B|, eV). No energies are read.
Model = each group's lowest G lies above the true lowest by an exponentially distributed error. Then |A - B| has the same mean as one
group's error, and the lower of the two groups (the value we use) has half of it. This is a guess about the shape of the error: two groups that
miss the same basin have width 0 and an error we cannot see, so the numbers below are a lower limit on the noise.
What it cannot do: it knows nothing about errors shared by both groups, about DFT, or about the continuum model."""
import random
# widths on record, eV (two selections combined where both were run); I3- species of chain 2 and 3 are being run again, so 0.00-0.05 is a placeholder range
W = {"paa2_m": 0.000, "paa2_h": 0.000, "paa3_m": 0.0225, "paa3_h": 0.017, "zn_paa2_m": 0.027, "zn_paa2_h": 0.008, "zn_paa3_m": 0.0354, "zn_paa3_h": 0.030,
     "i3_paa2_m": 0.012, "i3_paa2_h": 0.002, "i3_paa3_m": 0.005, "i3_paa3_h": 0.052}
kind = lambda n: ("zn" if n.startswith("zn") else "i3" if n.startswith("i3") else "bare") + ("2" if "paa2" in n else "3")
LIMIT, N = 0.05, 200000


def run(scale, true=0.0, seed=1):
    """share of runs in which at least one of the five changes (2 -> 3) exceeds 0.05 eV; `true` = the real change of the -COO- exchange."""
    rng, hit, exch = random.Random(seed), 0, 0
    for _ in range(N):
        e = {n: rng.expovariate(2 / scale[n]) if scale[n] > 0 else 0.0 for n in W}
        m = true + (e["zn_paa3_m"] - e["paa3_m"]) - (e["zn_paa2_m"] - e["paa2_m"]); h = (e["zn_paa3_h"] - e["paa3_h"]) - (e["zn_paa2_h"] - e["paa2_h"])
        i = [(e[f"i3_paa3_{s}"] - e[f"paa3_{s}"]) - (e[f"i3_paa2_{s}"] - e[f"paa2_{s}"]) for s in "mh"]
        a = any(abs(x) > LIMIT for x in (m, h, m - h)); exch += a; hit += a or any(abs(x) > LIMIT for x in i)
    return hit / N, exch / N


if __name__ == "__main__":
    mean = {k: sum(W[n] for n in W if kind(n) == k) / sum(kind(n) == k for n in W) for k in {kind(n) for n in W}}
    one, avg = dict(W), {n: mean[kind(n)] for n in W}
    print("search error of the value we use = half the width; limit 0.05 eV; chance that the rule says 'add chain 4'")
    print("                                             any of the five   the three exchange lines")
    for name, s in (("each species' own width", one), ("mean width of its kind", avg), ("twice the mean width", {n: 2 * x for n, x in avg.items()})):
        for t in (0.0, 0.03):
            a, b = run(s, t); print(f"{name:26s} real change {t:.2f} eV   {100 * a:5.1f} %          {100 * b:5.1f} %")
