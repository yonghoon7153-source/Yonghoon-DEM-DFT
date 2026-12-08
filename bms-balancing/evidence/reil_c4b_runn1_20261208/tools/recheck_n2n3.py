"""C4BS-N2 · N3 다시 셈 — 커밋된 INDEX.json · ROWS_A.json · END_RECORD 만 읽는다 (저장소 코드 import 0)."""
import json
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
B = Path("/home/user/Yonghoon-DEM-DFT/bms-balancing")
ents = json.loads((B / "reil_c4_arrays_0b1_20261013/INDEX.json").read_bytes())["entries"]
end = json.loads((B / "evidence/reil_c4a_20261208/run/END_RECORD.json").read_bytes())
hu = set(u if isinstance(u, str) else u.get("unit") for u in end["handoff"]["units"])
P, S = Counter(), Counter()
low = defaultdict(int)
for e in ents:
    if e["unit"] not in hu:
        continue
    obj, reg, cell = e["unit"].split("|")
    if e["stage"] == "profile":
        P[cell] += 1
        k, t = e.get("k"), e.get("t")
        if reg in ("A1", "A2") and obj == "J_V" and k in ("m_P", "m_N") and t is not None and float(Fraction(str(t))) < 0.6:
            low[(cell, reg, k)] += 1
    elif e["stage"] == "simultaneous":
        S[cell] += 1
cells = sorted(P, key=int)
print("cell profile_pts sim_calls 4P+16S")
for c in cells:
    print(c, P[c], S[c], 4 * P[c] + 16 * S[c])
print("sum", sum(P.values()), sum(S.values()), sum(4 * P[c] + 16 * S[c] for c in cells))
print("J_V A1/A2 profile t<0.6 points by (k): values per cell")
for k in ("m_P", "m_N"):
    for reg in ("A1", "A2"):
        print(k, reg, {c: low[(c, reg, k)] for c in cells})
rows = json.loads((B / "evidence/reil_c4a_20261208/run/STORE_A.json").read_bytes())["phase_a"]
reg_cnt = Counter()
mn = defaultdict(lambda: [9.0, 9.0])
for unit, rs in rows.items():
    obj, reg, cell = unit.split("|")
    if obj == "J_V" and reg in ("A1", "A2"):
        continue
    for r in rs:
        x0 = r.get("x0")
        if not x0:
            continue
        mP, mN = float(x0[0]), float(x0[1])
        key = (obj, reg)
        mn[key][0] = min(mn[key][0], mP)
        mn[key][1] = min(mn[key][1], mN)
        if mP < 0.6 or mN < 0.6:
            reg_cnt[(obj, reg, "mP<0.6" if mP < 0.6 else ("mN<0.5" if mN < 0.5 else "mN in [0.5,0.6)"))] += 1
print("other units with m<0.6 starts:", dict(reg_cnt), "total", sum(reg_cnt.values()))
print("min x0[0], x0[1] by (objective, region):", {f"{k[0]}|{k[1]}": [round(v[0], 4), round(v[1], 4)] for k, v in sorted(mn.items())})
