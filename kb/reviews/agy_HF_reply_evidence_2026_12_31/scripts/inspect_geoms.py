#!/usr/bin/env python3
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
_WORK_DIR = _os.environ.get("WORK_DIR", _OUT_DIR)
import json, math, os, sys
sys.path.insert(0, f'{_REPO_ROOT}/tools/sib')
import red_orca as R

root = f'{_REPO_ROOT}/db/inputs/sib_reduction_2026_12_30'
doc = json.load(open(os.path.join(root, 'SET.json')))
sp = {s['name']: s for s in doc['species']}

print("=== Inspecting all 171 start geometries ===")
b_flat = []
t_broken = []
p_broken = []
cf_missing = []

for s in doc['species']:
    # Check if C-F bonds are missing from s["bonds"]
    atoms = s['atoms']
    x0 = next(x for x in doc['starts'] if x['species'] == s['name'])
    a0 = R.read_xyz(os.path.join(root, 'starts', x0['id'] + '.xyz'))
    P0 = [p for _, p in a0]
    bond_pairs = {tuple(sorted((i, j))) for i, j, _ in s['bonds'].values()}
    for i in range(len(atoms)):
        for j in range(i + 1, len(atoms)):
            if {atoms[i], atoms[j]} == {'C', 'F'} and R.dist(P0[i], P0[j]) < 1.8:
                if (i, j) not in bond_pairs:
                    cf_missing.append((s['name'], i, j, round(R.dist(P0[i], P0[j]), 3)))

print("Missing C-F bonds in SET.json species['bonds']:", cf_missing)

for x in doc['starts']:
    s = sp[x['species']]
    a = R.read_xyz(os.path.join(root, 'starts', x['id'] + '.xyz'))
    sh = R.shape(s, a)
    if x['kind'] == 'b' and sh['각'] is not None and sh['각'] >= 345.0:
        b_flat.append((x['id'], round(sh['각'], 2), round(sh['CO'], 3), sh['끊김']))
    if x['kind'] == 'z' and x['q'] == -1 and sh['각'] is not None:
        print(f"  G0 anion {x['id']:20s}: ang={sh['각']:.2f} CO={sh['CO']:.3f} broken={sh['끊김']}")
    if x['kind'] == 't':
        b = x['bond']
        i, j, r0 = s['bonds'][b]
        r = R.dist(a[i][1], a[j][1])
        if sh['끊김'] or r / r0 > 1.30 or r / r0 < 1.05:
            t_broken.append((x['id'], b, round(r, 3), round(r0, 3), round(r/r0, 3), sh['끊김']))
    if x['kind'] == 'p' and sh['끊김']:
        p_broken.append((x['id'], sh['끊김']))
    # Check ALL metal atoms distances for multi-metal species
    if len(s['metal']) > 1:
        P = [p for _, p in a]
        dists = []
        for m in s['metal']:
            dmin = min(R.dist(P[m], P[i]) for i in range(len(P)) if a[i][0] in ('O', 'F'))
            dists.append((m, round(dmin, 3)))
        print(f"  Multi-metal {x['id']:22s}: metal min dists = {dists}")

print("\nFlat/near-flat 'b' starts (ang >= 345):", b_flat)
print("All na_vc and bare_vc 'b' starts:")
for x in doc['starts']:
    if x['species'] in ('na_vc', 'bare_vc', 'na_ec', 'na_fec') and x['kind'] == 'b':
        s = sp[x['species']]
        a = R.read_xyz(os.path.join(root, 'starts', x['id'] + '.xyz'))
        sh = R.shape(s, a)
        print(f"  {x['id']:16s}: ang={sh['각']:.2f} CO={sh['CO']:.3f} broken={sh['끊김']} metal_nb={sh.get('금속_이웃')}")

print("\nBroken/unusual 't' starts:", len(t_broken))
for row in t_broken[:20]:
    print(" ", row)
print("Broken 'p' starts:", p_broken)
