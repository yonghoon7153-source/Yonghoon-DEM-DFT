#!/usr/bin/env python3
"""compare.py — 같은 시작을 ALPB 물 (a) 과 COSMO 물 (c) 에서 xTB 로 이완한 짝을 DFT 단일점으로 견준다. numpy 만 쓴다 · 계산은 안 돌린다 (dft_pairs.csv · shapes_pairs_*.xyz 만 읽는다)."""
import csv
import os

import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); EV = 27.211386


def frames(p):
    L = open(p).read().splitlines(); i, out = 0, {}
    while i < len(L) and L[i].strip():
        n = int(L[i]); q = [x.split() for x in L[i + 2:i + 2 + n]]; out[L[i + 1].split()[0]] = [x[0] for x in q], np.array([[float(v) for v in x[1:4]] for x in q]); i += n + 2
    return out


def rmsd(a, b):
    """무거운 원자만 겹쳐서 (원자 차례가 같다)."""
    k = [i for i, e in enumerate(a[0]) if e != "H"]; assert a[0] == b[0]; p, q = (x[1][k] - x[1][k].mean(0) for x in (a, b))
    u, s, v = np.linalg.svd(p.T @ q); s[2] *= np.sign(np.linalg.det(u @ v)); return float(np.sqrt(max(0, ((p ** 2).sum() + (q ** 2).sum() - 2 * s.sum()) / len(k))))


for sp, name in (("zn3", "[Zn(H2O)5 · PAA 3]+"), ("zn1", "[Zn(H2O)5 · PAA 1]+")):
    R = {r["tag"]: r for r in csv.DictReader(open(os.path.join(H, "dft_pairs.csv"))) if r["species"] == sp}; F = frames(os.path.join(H, f"shapes_pairs_{sp}.xyz")); n = len(R) // 2; E, C, D = {}, {}, []
    print(f"{name} · 짝 {n} 개 · COSMO − ALPB (eV)\n  짝   DFT      점수     무거운 원자 RMSD (Å)")
    for i in range(n):
        e, s = ((float(R[f"c{i}"][k]) - float(R[f"a{i}"][k])) * EV for k in ("dft_Eh", "score_Eh")); d = rmsd(F[f"a{i}"], F[f"c{i}"]); D.append((e, s, d)); print(f"  {i}   {e:+.3f}   {s:+.3f}   {d:.2f}{'  (다른 모양)' if d > 0.5 else ''}")
    same = [x for x in D if x[2] <= 0.5]; low = {w: min(float(R[f"{w}{i}"]["dft_Eh"]) for i in range(n)) for w in "ac"}
    print(f"  같은 모양인 짝 {len(same)} 개의 평균 {np.mean([x[0] for x in same]):+.3f} · 가장 낮은 것끼리 {(low['c'] - low['a']) * EV:+.3f} · 점수가 COSMO 를 더 좋게 보는 폭 {np.mean([x[0] - x[1] for x in D]):+.3f}\n")


# 큰 비교 — 처음 보는 시작 96 개 (rule_2_larger_comparison.txt · rule_two_steps.txt)
def read(p): return list(csv.DictReader(open(os.path.join(H, p))))


N = read("dft_nine.csv"); base = min(float(r["dft_Eh"]) for r in N); best = {p: min(float(r["dft_Eh"]) for r in N if r["path"] == p) for p in ("S", "T1", "T2")}
print("큰 비교 · [Zn(H2O)5 · PAA 3]+ · 새 시작 96 개 · S = 전부 COSMO · T1 = 전부 ALPB · T2 = ALPB 뒤 낮은 열 개만 COSMO\n  모양   DFT (eV · 아홉 가운데 최저가 0)")
for r in N: print(f"  {r['tag']:5s}  {(float(r['dft_Eh']) - base) * EV:.3f}")
T = {p: [float(r["score_Eh"]) * EV for r in read("lowest_ten.csv") if r["path"] == p] for p in ("S", "T2")}; m = np.mean(T["T2"][:5]) - np.mean(T["S"][:5]); q = T["T2"][0] - T["S"][0]; d1, d2 = ((best[a] - best[b]) * EV for a, b in (("S", "T1"), ("T2", "S")))
print(f"  규칙 1: DFT 최저 COSMO - ALPB {d1:+.3f} eV (0.05 이하) -> {'COSMO 를 그대로 쓴다' if d1 <= .05 else 'COSMO 만으로는 모자란다 - 사용자에게 묻는다'}")
print(f"  규칙 2: 점수 (다섯 평균 {m:+.3f} <= 0.03 · 최저 {q:+.3f} <= 0.05) 와 DFT 최저 두 걸음 - 한 걸음 {d2:+.3f} (0.05 이하) -> Zn 종은 {'두 걸음' if d1 <= .05 and m <= .03 and q <= .05 and d2 <= .05 else '한 걸음 (전부 COSMO)'}")
