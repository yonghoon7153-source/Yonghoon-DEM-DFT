#!/usr/bin/env python3
"""Table of attack 1: engine force / finite-element force at the same flattening of one contact side.  Reads out/a1_*.json and out/fe_*.json."""
import glob
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
AT = (0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35)


def fe(name):
    r = np.array(json.loads((OUT / name).read_text())["rows"])
    return np.array([np.interp(q, r[:, 0], r[:, 1]) if q <= r[-1, 0] else np.nan for q in AT])


ref = {"wall": fe("fe_flat_m26.json"), "sese": fe("fe_flat_m26.json"), "amse": fe("fe_r6_mu25_m26.json")}
coarse = {"flat plate": fe("fe_flat_m16.json") / ref["wall"] - 1, "sphere 6 R": fe("fe_r6_mu25_m16.json") / ref["amse"] - 1}
rows = ["| case | cells per SE | " + " | ".join(f"{q:g}" for q in AT) + " |", "|---|---|" + "---|" * len(AT)]
names = dict(wall="SE sphere on a wall (`mirror`)", sese="SE on SE", amse="SE between two AM (6 um)")
got = {}
for f in glob.glob(str(OUT / "a1_*c_*.json")):
    d = json.loads(Path(f).read_text())
    if "force_over_Y_D2" in d:
        got[d["inputs"]["kind"], d["inputs"]["cells"], d["inputs"]["wall"], d["inputs"]["tag"]] = np.array([np.nan if q is None else q for q in d["force_over_Y_D2"]])
author = HERE.parent / "suyoung_3d_engine_v2_20261222/known_solutions/out/v4_soft_sphere.json"
if author.is_file():
    v4 = json.loads(author.read_text())["result"]["load_over_yield_times_d2"]
    got["wall", 24, "mirror", " (author's V4)"] = np.array(v4["mirror 24"] + [np.nan])
for k in sorted(got):
    rel = got[k] / ref[k[0]] - 1
    rows.append(f"| {names[k[0]]}{k[3]} | {k[1]} | " + " | ".join("–" if np.isnan(q) else f"{100 * q:+.0f} %" for q in rel) + " |")
text = "\n".join(rows)
print(text)
print("finite elements, mesh 16 against mesh 26:", {k: [round(float(100 * p), 1) for p in q] for k, q in coarse.items()}, "%")
(OUT / "a1_table.md").write_text(text + "\n")
