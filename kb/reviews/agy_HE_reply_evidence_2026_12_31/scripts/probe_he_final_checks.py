#!/usr/bin/env python3
"""Final precision checks for HE-2 audit report."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
import json
from collections import defaultdict

REPO = _REPO_ROOT
BASE = _BASE_DIR

roster = json.load(open(f"{REPO}/db/properties/cascade_neutral_roster_2026_12_28.json"))
own = json.load(open(f"{BASE}/own.json"))
raw_vals = json.load(open(f"{REPO}/db/raw/cascade_neutral_recalc_2026_12_28/values.json"))

ox_rows = [r for r in roster["rows"] if r["kind"] == "design" and r["family"] == "O" and r["metal"]]
by_q_site = defaultdict(list)
for r in ox_rows:
    by_q_site[(int(r["q"]), r["site"])].append(r["species"])

print("=== 1. Legacy site assignment by oxidation state q ===")
for k in sorted(by_q_site):
    print(f"  q=+{k[0]}, site={k[1]:2s} ({len(by_q_site[k]):2d}): {sorted(by_q_site[k])}")

print("\n=== 2. Metal-only self decomposition containing LiS4 / S / persulfides ===")
by_name = {r["name"]: r["formula"] for r in roster["rows"]}
V = raw_vals["values"]
for r in sorted(ox_rows, key=lambda x: x["species"]):
    s = r["species"]
    dec = [p[0] for p in V[by_name[s + "/metal"]]["self"]]
    if any(p in dec for p in ("LiS4", "S", "TaS3", "Nb2PS10", "FeS2", "Ni3S4", "Co3S4", "P2S7")):
        print(f"  {s:7s} (q=+{int(r['q'])}, site={r['site']:2s}): metal_only self = {dec}")

print("\n=== 3. Smallest 5 flip_per_O across all 36 oxides ===")
for side, label in [("half", "Li0.5NiO2"), ("li", "Li metal")]:
    fl = sorted((g[side]["flip_per_O"], g["species"], g["seen"], g["site"], g["k"]) for g in own)
    print(f"  {label}:")
    for x in fl[:6]:
        print(f"    {x[1]:7s} (seen={str(x[2]):5s}, site={x[3]:2s}, k={x[4]}): {x[0]:.3f} eV/O")

print("\n=== 4. Check Li2O-only (O1..O5) cathode & Li metal shares ===")
host_f = "Li24P4S20Cl4"
for k in range(1, 6):
    f = by_name[f"O{k}"]
    dh = (V[f]["half"][0] - V[host_f]["half"][0]) * 1000
    dl = (V[f]["li"][0] - V[host_f]["li"][0]) * 1000
    hh = -V[host_f]["half"][0] * 1000
    hl = -V[host_f]["li"][0] * 1000
    print(f"  O{k} ({f}): cathode={dh:6.2f} meV ({100*dh/hh:5.2f}%, {dh/k:5.2f}/O) | Li={dl:6.2f} meV ({100*dl/hl:5.2f}%, {dl/k:5.2f}/O)")
