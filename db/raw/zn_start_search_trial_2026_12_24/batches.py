#!/usr/bin/env python3
"""batches.py — width_energies.csv (종마다 난수 시작 240 개 (zn_paa3rr_m 은 960 개) 를 GFN2-xTB 물속에서 이완한 상대 에너지) 에서 K 개짜리 묶음 둘을 2000 번 뽑아,
두 묶음의 최저가 얼마나 어긋나는지 (카드의 훑기 폭) 와 둘의 최저가 전체 최저에서 얼마나 높은지를 적는다.
  python3 batches.py > batches.txt"""
import csv, os, random
H = os.path.dirname(os.path.abspath(__file__)); E = {}
for r in csv.DictReader(open(os.path.join(H, "width_energies.csv"), encoding="utf-8")):
    E.setdefault(r["species"], []).append((r["state"], float(r["dE_eV"]) if r["dE_eV"] else None))
for name, rows in E.items():
    e = [v for s, v in rows if s in ("free", "cn6_l1")]; rng = random.Random(1)
    print(f"{name}: 시작 {len(rows)} · 쓸 구조 {len(e)}")
    for K in dict.fromkeys((12, 24, 48, 96) + (120, 240) * (len(e) > 480) + (len(e) // 2,)):
        if 2 * K > len(e):
            continue
        w, f = [], []
        for _ in range(2000):
            s = rng.sample(e, 2 * K); a, b = min(s[:K]), min(s[K:]); w.append(abs(a - b)); f.append(min(a, b))
        w.sort(); f.sort(); q = lambda v, p: v[int(p * (len(v) - 1))]
        print(f"  묶음 {K:3d} 개 둘: 최저의 차 가운데 {q(w, .5):.3f} · 90 % {q(w, .9):.3f} eV · 0.05 eV 넘게 어긋남 {100 * sum(x > .05 for x in w) / len(w):3.0f} % · 둘의 최저 − 전체 최저 90 % {q(f, .9):.3f} eV")
