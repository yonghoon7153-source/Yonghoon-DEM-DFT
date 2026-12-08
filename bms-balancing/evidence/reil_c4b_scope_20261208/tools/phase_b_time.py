"""stdlib only — rough Phase B wall-time projection from C4-A run walls (ROWS_A.json) — an ESTIMATE, not a bound.
Model: each profile grid point = one runner call with <= 4 tasks on 4 workers (reil_c4_hb.profile_point -> runner(tasks) ·
sequential over grid points because s2 depends on the inner neighbour) -> wall ~ max of 4 run walls + fixed overhead.
Simultaneous = one call with 16 tasks on 4 workers -> ~ makespan of 16 runs (greedy by task order: worker = i % 4).
Nominal = grid task (201 evaluations, 1 worker) + refine task (1 run).
Run walls are bootstrapped from the same (objective, region) group of C4-A (4-variable Phase A runs) — a proxy only.
Usage: /usr/bin/python3.11 -I phase_b_time.py <ROWS_A.json>"""
import json
import random
import statistics
import sys
from collections import defaultdict

rows = json.load(open(sys.argv[1], encoding="utf-8"))["rows"]
walls = defaultdict(list)
for r in rows:
    walls[(r["objective"], r["region"])].append(float(r["wall"]))

# counts from the sealed H-array INDEX (55 fit units) — see sizes.py output
profile_points = {("J_V", "A0"): 1478, ("J_D", "A0"): 1478, ("rho", "A0"): 1478, ("J_V", "A1"): 1474, ("J_V", "A2"): 1472}
sim_searches = {("J_V", "A0"): 18, ("J_D", "A0"): 18, ("rho", "A0"): 18, ("J_V", "A1"): 20, ("J_V", "A2"): 22}
nominal_units = {("J_V", "A0"): 5, ("J_D", "A0"): 5, ("rho", "A0"): 5, ("J_V", "A1"): 7, ("J_V", "A2"): 11}

rng = random.Random(20261208)
N = 20000


def e_max(group, k):
    w = walls[group]
    return statistics.mean(max(rng.choice(w) for _ in range(k)) for _ in range(N))


def e_makespan16(group):
    w = walls[group]
    out = []
    for _ in range(N // 10):
        loads = [0.0] * 4
        for i in range(16):
            loads[i % 4] += rng.choice(w)
        out.append(max(loads))
    return statistics.mean(out)


tot = {"profile": 0.0, "sim": 0.0, "nominal_refine": 0.0, "sum_run_walls": 0.0}
print("group · mean wall · E[max of 4] · profile points · profile wall (no overhead) · E[makespan 16] · sim searches")
for g in sorted(profile_points):
    m4 = e_max(g, 4)
    ms = e_makespan16(g)
    mw = statistics.mean(walls[g])
    pw = profile_points[g] * m4
    sw = sim_searches[g] * ms
    tot["profile"] += pw
    tot["sim"] += sw
    tot["nominal_refine"] += nominal_units[g] * mw
    tot["sum_run_walls"] += mw * (4 * profile_points[g] + 16 * sim_searches[g] + nominal_units[g])
    print("  ", g, round(mw, 3), round(m4, 3), profile_points[g], round(pw), round(ms, 2), sim_searches[g])
calls = sum(profile_points.values()) + sum(sim_searches.values()) + 2 * sum(nominal_units.values())
print("runner calls (profile + sim + nominal grid + refine)", calls)
print("profile wall", round(tot["profile"]), "s · sim", round(tot["sim"]), "s · nominal refine", round(tot["nominal_refine"]), "s")
base = tot["profile"] + tot["sim"] + tot["nominal_refine"]
for ov in (0.1, 0.3, 0.5, 1.0):
    print("  overhead %.1f s/call -> total %.0f s (%.2f h)" % (ov, base + ov * calls, (base + ov * calls) / 3600))
print("ideal (sum of run walls / 4)", round(tot["sum_run_walls"] / 4), "s =", round(tot["sum_run_walls"] / 4 / 3600, 2), "h")
print("C4-A measurement phase (12 calls)", 1024.96, "s · C4-A sum of run walls / 4 =", round(sum(sum(v) for v in walls.values()) / 4, 1))
