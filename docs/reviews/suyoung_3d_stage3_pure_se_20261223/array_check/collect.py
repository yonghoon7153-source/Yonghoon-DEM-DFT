#!/usr/bin/env python3
"""Frames of the engine runs of the cubic array -> engine_frames.csv (the runs themselves stay outside the repository).  usage: collect.py FOLDER_WITH_RUNS"""
import csv, glob, json, sys
from pathlib import Path
with open(Path(__file__).resolve().parent / "engine_frames.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["run", "step", "solid_fraction_before_pressing", "p_lid_gpa", "p_floor_gpa", "se_past_floor_and_lid_pct"])
    for p in sorted(glob.glob(sys.argv[1] + "/one_*/*.frames.jsonl")) + sorted(glob.glob(sys.argv[1] + "/sc_*_m0.01_*/*.frames.jsonl")):
        q = [json.loads(l) for l in open(p)]
        if 1 - q[-1]["porosity"] < 0.95: continue
        for k in q: w.writerow([Path(p).parent.name, k["steps"], "%.6f" % (1 - k["porosity"]), "%.6f" % k["p_lid_gpa"], "%.6f" % k["p_floor_gpa"], "%.4f" % (k["beyond_floor_pct"][0] + k["beyond_lid_pct"][0])])
