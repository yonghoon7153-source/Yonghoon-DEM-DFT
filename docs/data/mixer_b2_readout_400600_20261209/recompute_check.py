"""Independent recheck of the mixer B2 n = 3 readout (ibb job 400600).

Reads the integer per-frame counts in out/arms/*.json, recomputes each seed's
C - U for the two registered metrics as exact fractions, the seed mean, SD
(denominator n - 1) and the two-sided 95 % paired t interval, and compares them
with out/readout.json.  Optional second argument = the 11-24 development-seed
pair record (b2_u_c_contacts.json) for the registered auxiliary n = 4 analysis.
Usage: python3 -I recompute_check.py <out_dir> [<b2_u_c_contacts.json>]
"""
import json, sys, math
from fractions import Fraction as F
from pathlib import Path

T2, T3 = 4.30265, 3.18245          # registered t_{0.975,2} and t_{0.975,3}
STRIDE = 32976
STEPS = [k * STRIDE for k in range(134, 234)]
SEEDS = ("B2S2", "B2S3", "B2S4")
METRICS = (("se_frac_in_clusters", 1, "SE cluster", "upper <= -2.0"),
           ("se_attached_any_frac", 2, "AM contact", "lower >= +2.0"))

out = Path(sys.argv[1])
arms = {p.stem: json.load(open(p)) for p in sorted((out / "arms").glob("*.json"))}
ro = json.load(open(out / "readout.json"))
problems = []

def ci(vals, t):
    n = len(vals)
    m = sum(vals, F(0)) / n
    sd = math.sqrt(float(sum(((v - m) ** 2 for v in vals), F(0)) / (n - 1)))
    h = t * sd / math.sqrt(n)
    return m, sd, float(m) - h, float(m) + h

deltas = {name: [] for name, _, _, _ in METRICS}
for s in SEEDS:
    U, C = arms[s + "U"], arms[s + "C"]
    if not (U["seed"] == C["seed"] and U["ratio"] == 0.1 and C["ratio"] == 1.0 and U["role"] == "U" and C["role"] == "C"):
        problems.append(s + ": seed/ratio/role")
    if U["id_type_radius_sha256"] != C["id_type_radius_sha256"]:
        problems.append(s + ": id/type/radius hash differs")
    for arm in (U, C):
        fc = arm["frame_counts"]
        if [r[0] for r in fc["rows"]] != STEPS:
            problems.append(arm["arm"] + ": steps")
        if fc["denominator_se"] != 99158:
            problems.append(arm["arm"] + ": denominator")
    den = 100 * C["frame_counts"]["denominator_se"]
    for name, col, label, _ in METRICS:
        d = F(sum(r[col] for r in C["frame_counts"]["rows"]), den) - F(sum(r[col] for r in U["frame_counts"]["rows"]), den)
        deltas[name].append(d)
        tool = F(ro["pairs"][s]["metrics"][name]["exact_fraction_delta"])
        if tool != d:
            problems.append("%s %s: exact delta %s != tool %s" % (s, name, d, tool))
        print("%s seed %d (U %s, C %s)  %s  C-U %+.6f %%p  exact %s" % (
            s, U["seed"], U["kind"], C["kind"], label, 100 * float(d), d))

print()
for name, _, label, rule in METRICS:
    m, sd, lo, hi = ci(deltas[name], T2)
    agg = ro["aggregate"]["metrics"][name]
    diff = max(abs(100 * float(m) - agg["seed_mean_pp"]), abs(100 * sd - agg["seed_sd_pp"]),
               abs(100 * lo - agg["ci95_pp"][0]), abs(100 * hi - agg["ci95_pp"][1]))
    if diff > 1e-9:
        problems.append(name + ": aggregate differs by %.3g" % diff)
    ok = (100 * hi <= -2.0) if name == "se_frac_in_clusters" else (100 * lo >= 2.0)
    print("n=3 %s: mean %+.6f sd %.6f CI95 [%+.6f, %+.6f] %%p  rule %s -> %s  (tool category %s, max |diff| %.2g)" % (
        label, 100 * float(m), 100 * sd, 100 * lo, 100 * hi, rule, ok, agg["category"], diff))
print("both directions (registered rule):", ro["aggregate"]["both_practical_directions"])

if len(sys.argv) > 2:
    dev = json.load(open(sys.argv[2]))
    print()
    print("auxiliary n = 4 (development seed %s + three seeds, t %.5f):" % (dev["generator_seed"], T3))
    for name, _, label, _ in METRICS:
        v = [F(dev["metrics"][name]["exact_fraction_delta"])] + deltas[name]
        m, sd, lo, hi = ci(v, T3)
        print("  %s: seeds %s  mean %+.4f sd %.4f CI95 [%+.4f, %+.4f] %%p" % (
            label, ", ".join("%+.4f" % (100 * float(x)) for x in v), 100 * float(m), 100 * sd, 100 * lo, 100 * hi))

print()
print("PROBLEMS:", problems if problems else "none")
sys.exit(1 if problems else 0)
