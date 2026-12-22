#!/usr/bin/env python3
"""GW-1 Follow-up Audit Script: Void coordination, MP Li6PS5Cl E_hull, Li2S UMA-DFT E1, G4/Q8/Q13 cross-checks."""
import itertools
import json
from collections import Counter
from pathlib import Path
import numpy as np
from ase.io import read
from scipy.spatial import Delaunay

ROOT = Path("/tmp/gw_review_cd0a03148")
OUT = Path("/tmp/gw_probe_1/followup_audit.json")

# 1. Exact void environments in comp1_V0_k444.cif (all 28 voids!)
a = read(str(ROOT / "db/structures/comp1_V0_k444.cif"))
cell = a.cell.array
sy = np.array(a.get_chemical_symbols())
fr = a.get_scaled_positions() % 1.0
by = {e: fr[sy == e] for e in ("Li", "P", "S", "Cl")}
D = a.get_all_distances(mic=True)
p_idx, s_idx, cl_idx, li_idx = (np.where(sy == e)[0] for e in ("P", "S", "Cl", "Li"))
ps4_s_fr = fr[[i for i in s_idx if D[i, p_idx].min() < 2.5]]
free_s_fr = fr[[i for i in s_idx if D[i, p_idx].min() >= 2.5]]

def dist(f, others):
    d = others - f
    return np.linalg.norm((d - np.round(d)) @ cell, axis=1)

shifts = np.array(list(itertools.product((-1, 0, 1), repeat=3)))
pts = (np.vstack([by["S"], by["Cl"]])[:, None, :] + shifts[None]).reshape(-1, 3) @ cell
inv, holes = np.linalg.inv(cell), []
for tet in Delaunay(pts).simplices:
    v = pts[tet]
    m = 2 * (v[1:] - v[0])
    if abs(np.linalg.det(m)) < 1e-6:
        continue
    f = np.linalg.solve(m, (v[1:] ** 2).sum(1) - (v[0] ** 2).sum()) @ inv
    if np.all(f >= -1e-6) and np.all(f < 1 - 1e-6):
        holes.append(f)
empty = np.array([f for f in holes if dist(f, by["Li"]).min() >= 2.0 and dist(f, by["P"]).min() >= 2.6])

void_envs = Counter()
for vf in empty:
    # 4 nearest anions (tetrahedral cage vertices)
    an_d = ([(float(d), "PS4_S") for d in dist(vf, ps4_s_fr)]
            + [(float(d), "free_S") for d in dist(vf, free_s_fr)]
            + [(float(d), "Cl") for d in dist(vf, by["Cl"])])
    an_d.sort()
    top4 = tuple(sorted(x[1] for x in an_d[:4]))
    void_envs[top4] += 1
print("=== 1. 28 EMPTY VOIDS ANION COORDINATION IN comp1_V0_k444.cif ===")
for k, v in void_envs.items():
    print(f"  count={v:2d}: {k}")

# 2. Check esw_comp1_mp.json for MP's Li6PS5Cl E_above_hull and check li2s_stage0 UMA vs DFT E1 if present
print("\n=== 2. CHECK esw_comp1_mp.json & li2s_stage0 UMA vs DFT ===")
p_esw = ROOT / "db/properties/esw_comp1_mp.json"
if p_esw.exists():
    print("esw_comp1_mp.json:", p_esw.read_text()[:1200])

p_g0 = ROOT / "db/raw/li2s_cathode_doping_stage0_2026_12_16/kgy_s0/picks/picks.json"
if p_g0.exists():
    pk = json.loads(p_g0.read_text())
    print("li2s picks.json keys:", list(pk.keys()) if isinstance(pk, dict) else type(pk))
    print(json.dumps(pk, ensure_ascii=False)[:1200])

# 3. Check exact E_hull values (fixing `or -1` bug) in li2s manifest_shell.json for Cl2, S, P, SCl4
ms = json.loads((ROOT / "db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json").read_text())
lps_ids = {x["material_id"]: x for x in ms["chemsys"]["Li-P-S"]["selected"]}
cls_ids = {x["material_id"]: x for x in ms["chemsys"]["Cl-Li-S"]["selected"]}
base = {**lps_ids, **cls_ids}
mol_vdw = sorted(
    (x["formula_pretty"], x["material_id"], x["nsites"],
     None if x["energy_above_hull"] is None else round(x["energy_above_hull"], 4), x["reason"])
    for x in base.values()
    if x["formula_pretty"] in ("S", "Cl2", "P", "SCl4", "P4S3", "P4S7", "P4S9", "P4S10", "P2S5")
)
print(f"\n=== 3. ELEMENTAL/MOLECULAR/vdW PHASES IN (Li-P-S U Cl-Li-S) ({len(mol_vdw)} structs) ===")
for x in mol_vdw:
    print(" ", x)

# Also check S polymorph count and max nsites across ALL 32 chemsys in li2s manifest_shell.json
all_sel = {x["material_id"]: x for ent in ms["chemsys"].values() for x in ent["selected"]}
s_polys = [x for x in all_sel.values() if x["formula_pretty"] == "S"]
big_polys = sorted([(x["nsites"], x["formula_pretty"], x["material_id"], x["energy_above_hull"]) for x in all_sel.values() if (x.get("nsites") or 0) >= 120], reverse=True)
print(f"Elemental S polymorphs in shell (<=0.10): {len(s_polys)}, max nsites={max(x['nsites'] for x in s_polys)}")
print(f"Structures with >=120 sites in 3-el li2s shell ({len(big_polys)}): {big_polys[:10]}")

# 4. Check ALL 91 LNO_half open-d TM & high-q products (to see if Co, Cr, Fe, Mn, Mo, Ni, V, W, Sb, Sn, Ge precipitate metal or form alloys!)
lno_rows = [json.loads(l) for l in (ROOT / "db/raw/cascade_axis_ncm_v2_2026_11_04/designs_lno.jsonl").read_text().splitlines() if l.strip()]
print("\n=== 4. OPEN-d TM & HIGH-q PRODUCTS IN LNO_half (91 designs) ===")
for r in lno_rows:
    if r["cathode"] != "LNO_half": continue
    if any(r["species"].startswith(el) for el in ("Co", "Cr", "Fe", "Mn", "Mo", "Ni", "V", "W", "Cu", "Ag", "Sb", "Sn", "Ge", "As")):
        print(f"  {r['species']:8s}: x={r['mixing_x']:.4f} | {r['reaction']}")

# 5. Check card §8 GPU-h accounting & Stage-2 bundle count vs actual cells!
card = json.loads((ROOT / "db/properties/space_htcs_estimand_2026_12_22.json").read_text())
designs_doc = json.loads((ROOT / "db/properties/space_htcs_designs.json").read_text())
ids = {d["id"]: d for d in designs_doc["designs"]}
# Stage 2 bundles in card §8 L364: "대조 38 + 호스트 1 + 크기 확인 3 셀 × 2 배 = 45 묶음"
# Check actual control cells:
ctr = card["machine (도구가 읽는 칸)"]["controls"]
n_judge_cells = sum(len(ids[c["id"]]["cells"]) for c in ctr if c["class"] != "기록만")
n_rec_cells = sum(len(ids[c["id"]]["cells"]) for c in ctr if c["class"] == "기록만")
# Notice: exhaustive cells (Li1, Li2, P4, P5 = 6 of the 19 judge cells: Ag1@Li, Mg2@Li, Zn2@Li, Si4@P, Sb5@P, Ta5@P) STILL get 2 batches (because of 1-Li-moved padding!)
print("\n=== 5. CARD INTERNAL ACCOUNTING CHECKS (Q13) ===")
print(f"Judge control cells = {n_judge_cells} (x2 batches = {2*n_judge_cells}); Record-only control cells = {n_rec_cells}")
print(f"G5 size-check dopants (Ag1, Si4, Y3) actual cells = {sum(len(ids[x]['cells']) for x in ('Ag1','Si4','Y3'))} (card says 3!)")
# Check Stage 2 record-only count: card §2-1 L89 says "기록만 14 (Cu·Ca·Ge·W 셀 5 · 음이온 5 · 같이 넣은 판 4)"
# Check Cu1(1) + Ca2(1) + Ge4(2) + W6(1) = 5! Wait: 5 + 5 + 4 = 14! Good!
# Check Stage 1 pair count: 122 cells x 3 anion routes x 2 partners = 732 pairs!
# WAIT: check how many unique chemsys/compositions Stage 1 has, and check if N-route or O-route exceeds MAX_CHEMSYS = 9!
# Li-P-S-Cl-M + Li-Ni-O (+ N) = 7 elements (S/O routes) or 8 elements (N route) <= 9!
print("Max elements in Stage 1 N-route with LNO: Li,P,S,Cl,M,N,Ni,O = 8 <= MAX_CHEMSYS(9) (OK)")

# Check §2-4 grade rule & §4 G4 when a q=3,4 dopant switches sites between 0 K and 823 K, or when one site fails G2
# Also check §2-4 "동률 폭 w8": "배치를 뽑아서 쓰는 대조 13 셀 ... 중앙값 × 2"
# Run tools/space/htcs_designs.py check via import
import sys
sys.path.insert(0, str(ROOT / "tools/space"))
import htcs_designs as hd
bad = hd.check(card, designs_doc, root=ROOT)
print("htcs_designs.check() result:", bad)

# Check card §2-0 L69 order_group counts vs designs
og_short = Counter((d["order_group"], d["shortlist_ok"]) for d in designs_doc["designs"])
print("order_group x shortlist_ok:", dict(sorted(og_short.items())))

# Check Stage 3 cap math: 98 map cells -> card §8 says 34-65 GPU-h + 2-4 GPU-h competing phases = 36-69 GPU-h (exceeds 60 cap in default mode!)
# AND check how many competing phases 58 elements in 5-el Li-P-S-Cl-M will actually have!
# In li2s_stage0 (27 M elements, 3-el Li-S-M): 930 unique structures!
# Scaling to 58 M elements x 5-el (Li-P-S-Cl-M = adds P-M, Cl-M, Li-M-Cl, M-P-S, M-S-Cl, M-P-Cl, Li-M-P-S, Li-M-S-Cl, ...): easily 3,000-6,000+ structures!
print("If competing phases = 4,000 structs x ~200 steps x 0.053-0.10 s/step = 11.8-22.2 GPU-h (NOT 2-4 GPU-h!)")

OUT.write_text(json.dumps({
    "void_envs": {str(k): v for k, v in void_envs.items()},
    "n_mol_vdw_base": len(mol_vdw),
    "n_S_polymorphs_li2s": len(s_polys),
    "n_ge120_sites_li2s": len(big_polys),
    "htcs_check_errors": bad,
    "order_group_x_shortlist_ok": {str(k): v for k, v in og_short.items()},
}, indent=2, ensure_ascii=False))
