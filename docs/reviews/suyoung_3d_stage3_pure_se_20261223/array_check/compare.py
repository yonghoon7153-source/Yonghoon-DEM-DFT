#!/usr/bin/env python3
"""Engine v2 (grid) against finite elements: touching SE balls on a cubic lattice pressed flat with closed sides, and one free ball.  DEVELOPMENT_DATA_ONLY, physics_result false.

Reads engine_frames.csv (collect.py), die_*.json and free_10.json (fe_ball.py) and the engine's own V4 table.  Pressure = mean of floor and lid; a straight line fitted over +- 0.015 of
solid fraction.  Solid fraction = volume of the balls before pressing / volume between floor and lid, in both programs."""
import csv, json
from pathlib import Path
import numpy as np
here = Path(__file__).resolve().parent
sy, AT = 0.30, (0.58, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.87, 0.90, 0.92, 0.94)
def fit(D, p, a, w=0.015):
    m = np.abs(D - a) <= w
    return float("nan") if m.sum() < 3 or D.max() < a or D.min() > a else np.polyfit(D[m] - a, p[m], 1)[1]
def load(n):
    r = json.loads((here / n).read_text())["rows"]
    return {k: np.array([q[k] for q in r]) for k in ("D", "flat", "p_lid")}
fe = {n: load("die_%d.json" % n) for n in (8, 12)}
en = {}
for r in csv.DictReader(open(here / "engine_frames.csv", encoding="utf-8")):
    en.setdefault(r["run"], []).append((float(r["solid_fraction_before_pressing"]), (float(r["p_lid_gpa"]) + float(r["p_floor_gpa"])) / 2 / sy, float(r["se_past_floor_and_lid_pct"])))
en = {k: np.array(v).T for k, v in en.items()}
W, line = 26, lambda name, v, f="%7.3f": print(name.ljust(W) + "".join(f % x for x in v))
print("cubic array, closed sides: pressure / yield stress   (E 22.06 GPa, nu 0.36, yield 0.30 GPa, no hardening, no friction)")
line("solid fraction", AT, "%7.2f")
for n, r in fe.items(): line("elements, %d per edge" % n, [fit(r["D"], r["p_lid"] / sy, a) for a in AT])
for c, (D, p, o) in en.items(): line(c, [fit(D, p, a) for a in AT])
print("\nengine minus elements (12 per edge), %")
for c, (D, p, o) in en.items(): line(c, [100 * (fit(D, p, a) / fit(fe[12]["D"], fe[12]["p_lid"] / sy, a) - 1) for a in AT], "%7.1f")
print("\nthe same after taking the SE past floor and lid out of the solid fraction, %")
for c, (D, p, o) in en.items(): line(c, [100 * (fit(D * (1 - o / 100), p, a) / fit(fe[12]["D"], fe[12]["p_lid"] / sy, a) - 1) for a in AT], "%7.1f")
print("\nSE past floor and lid, % of the balls")
for c, (D, p, o) in en.items(): line(c, [np.interp(a, D, o) for a in AT], "%7.2f")
v4 = json.loads((here.parents[1] / "suyoung_3d_engine_v2_20261222/known_solutions/out/v4_soft_sphere.json").read_text())["result"]
g = v4["load_over_yield_times_d2"]; g = g["local_gap 24"] if "local_gap 24" in g else g["local_gap"]["24"] if isinstance(g["local_gap"], dict) else g["local_gap"]
r = load("free_10.json"); mine = [fit(r["flat"], r["p_lid"] / sy, a, 0.01) for a in v4["flattening"]]
print("\none free ball between two plates: load / (yield stress x diameter^2)   (the element program against a problem already answered)")
line("flattening", v4["flattening"], "%7.2f"); line("elements, 10 per edge", mine); line("engine V4, 24 cells", g); line("engine - elements, %", [100 * (a / b - 1) for a, b in zip(g, mine)], "%7.1f")
