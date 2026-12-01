"""Plausibility check (NOT a recount) of the P1-S8-0 errata table using Stage 1 summary fields only.

Single-overlap model: every interlayer contact of a run has overlap = recorded mean overlap
(residual_overlap_at_zero_nm), CB/Ag split from n_contacts_interlayer_{cb,ag}_start.
Old (buggy) = jkr(R*,E*,g, delta); new = jkr(R*,E*,g, delta*R*).
Usage: python3 -I -B check_errata_model.py <scripts_dir> <stage1_summary.json>
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
import carbon_peel_stage1_run as s1  # noqa: E402

summ = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
A = 4.0
errata_old = {"S1_pouch1_B_s101": 4.217, "S1_pouch1_B_s202": 2.817, "S1_pouch1_B_s303": 3.198,
              "S1_mold20_B_s101": 71.243, "S1_mold20_B_s202": 63.403, "S1_mold20_B_s303": 77.636}
errata_new = {"S1_pouch1_B_s101": 0.474, "S1_pouch1_B_s202": 0.321, "S1_pouch1_B_s303": 0.356,
              "S1_mold20_B_s101": 7.031, "S1_mold20_B_s202": 6.040, "S1_mold20_B_s303": 7.411}
seen = set()
print("case  n_cb n_ag dmean_nm | rec_old%  model_old%  model/rec | errata_new%  model_new%  model/errata | old/new rec->errata  model")
for r in summ["runs"]:
    cid = r["case_id"]
    if cid in seen or cid not in errata_old:
        continue
    seen.add(cid)
    ncb, nag = r["n_contacts_interlayer_cb_start"], r["n_contacts_interlayer_ag_start"]
    d = r["residual_overlap_at_zero_nm"] * 1e-3
    tot_old = tot_new = 0.0
    for t2, n in ((2, ncb), (3, nag)):
        r1, r2 = s1.RADII_BY_TYPE[1], s1.RADII_BY_TYPE[t2]
        R = r1 * r2 / (r1 + r2)
        _, _, _, g, E = s1.PAIR_TABLE[(1, t2)]
        a_old = s1.jkr_contact_radius_lammps(R, E, g, d)
        a_new = s1.jkr_contact_radius_lammps(R, E, g, d * R)
        tot_old += n * math.pi * a_old ** 2
        tot_new += n * math.pi * a_new ** 2
    mo, mn = 100 * tot_old / A, 100 * tot_new / A
    rec = 100 * r["contact_area_ratio_start"]
    print(f"{cid:18s} {ncb:4d} {nag:4d} {d*1e3:6.3f} | {rec:8.3f} {mo:9.3f} {mo/rec:8.3f} | "
          f"{errata_new[cid]:8.3f} {mn:9.3f} {mn/errata_new[cid]:8.3f} | {errata_old[cid]/errata_new[cid]:7.2f} {mo/mn:7.2f}")
