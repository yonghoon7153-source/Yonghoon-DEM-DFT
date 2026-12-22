#!/usr/bin/env python3
"""Zero-GPU check for two open rows of CHECKLIST.md, from arm receipts that already exist (read only).

 (1) Do AM grains that share one velocity field ("same colour") end up next to each other after pressing?
     Same-colour grains on a shared grid node move as one body: the contact law is not applied between them.
 (2) Is the AM load share at the lid the same as at the floor?

usage: python3 -B check_same_colour_am.py <repo> <receipt.json> [...]
Uses only receipt fields written by scripts/suyoung_3d_am_benchmark.py (am_centers_init_um / _load_um / _unload_um, f_am_*).
NOT run on real receipts by the author of the checklist (the return folders were closed to that task); tested on a synthetic receipt only.
"""
import json, sys
sys.dont_write_bytecode = True
repo, files = sys.argv[1], sys.argv[2:]
sys.path.insert(0, repo + "/scripts")
import numpy as np
import suyoung_3d_stage4_dev as s3d

LX = LY = 20.0   # um, all current 3D arms
R_AM = 3.0       # um

def gaps(c):
    c = np.asarray(c, float); d = c[:, None] - c[None]
    d[..., 0] -= np.round(d[..., 0] / LX) * LX; d[..., 1] -= np.round(d[..., 1] / LY) * LY
    return np.sqrt((d * d).sum(-1)) - 2 * R_AM

for f in files:
    r = json.load(open(f, encoding="utf-8"))
    c0 = np.asarray(r["am_centers_init_um"], float); n = len(c0)
    col, used, _ = s3d.color_spheres_k(c0, np.full(n, R_AM), LX, LY, cutoff_extra=0.5, periodic_xy=True)
    dx = 1.0 / float(r["cells_per_d_se"])
    print(f"== {r.get('name')}  cells {r['cells_per_d_se']}  AM fields used {used} of {r.get('k_am')}")
    iu = np.triu_indices(n, 1); same = col[iu[0]] == col[iu[1]]
    for lab in ("load", "unload"):
        g = gaps(r[f"am_centers_{lab}_um"])[iu]
        near = g < 2 * dx
        print(f"   {lab:6s} AM-AM pairs closer than 2 cells: {int(near.sum())}, same colour: {int((near & same).sum())}",
              [(int(a), int(b), round(float(x), 3)) for a, b, x in zip(iu[0][near & same], iu[1][near & same], g[near & same])])
    print("   AM load share: lid at target", r.get("f_am_top_at_target"), "| floor at target", r.get("f_am_bot_at_target"),
          "| lid at hold end", r.get("f_am_top_hold_end"))
