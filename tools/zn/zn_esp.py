#!/usr/bin/env python3
"""zn_esp.py — Zn 배터리 5 단계: 바인더 토막 겉면의 정전 퍼텐셜 V_s (카드 2 절 ③ · 자리마다의 극값 표와 한 눈금의 지도).

  <pyscf 가 있는 파이썬> tools/zn/zn_esp.py calc  <구조.xyz …> --q 0 --out <새 폴더>      # 구조마다 밀도 → 등치면 → 자리마다의 극값
  python3 tools/zn/zn_esp.py table <결과 폴더 …> [--json F]                               # 종마다의 표 (배좌가 여럿이면 가장 낮은 것과 폭)
  python3 tools/zn/zn_esp.py draw  <결과 폴더> --names a b c --out F.png [--lim 50]         # 한 눈금의 지도 (--no-values = 극값을 안 적는다 · --mark 이름 원자 글 x y = 원자에 이름표)
  python3 tools/zn/zn_esp.py --selftest

정의: 물속 (SMD) 에서 이완이 끝난 구조를 그대로 두고, 용매를 뺀 r2SCAN/def2-mTZVPP 밀도를 구한다 (r2SCAN-3c 의 밀도 — 분산 · 기저 보정은 밀도를 안 바꾼다).
밀도 0.001 e/bohr³ 의 등치면 위에서 V(r) = Σ Z/|r−R| − ∫ρ/|r−r'| 를 셈한다. 음수 = 전자가 몰린 쪽 (양이온이 다가가기 좋은 쪽).
ORCA 가 아니라 PySCF 로 구한다: 같은 구조 · 같은 범함수 · 같은 기저라 밀도가 같다. 물 한 분자의 쌍극자를 ORCA 출력과 맞대 본다 (selftest).

자리: 겉면의 점마다 (거리 − 반데르발스 반지름) 이 가장 작은 원자의 것으로 치고, 원자는 결합으로 이름을 붙인다 (C=O 의 O · O–H 의 O · O–H 의 H · F · C–H 의 H …).
극값: 겉면에서 반지름 NEAR 안의 어느 점보다 낮은 (높은) 점.

⛔ 이 도구가 못 하는 것
  · V_s 의 차를 결합 에너지로 옮기지 못한다 — 다가오는 이온이 전자를 끌어당기는 몫과 물을 밀어내는 값이 없다.
  · 물속의 퍼텐셜이 아니다 (용매를 뺀 밀도). 전하가 다른 토막 (–COO⁻) 은 알짜 전하가 겉면 전체를 옮기므로 중성 토막과 한 줄에 세우지 않는다.
  · 배좌를 찾지 않는다. 준 구조만 본다.
"""
import argparse
import json
import math
import os
import re
import sys

import numpy as np

BOHR, KCAL, ISO = 0.529177210903, 627.509474, 1e-3
VDW = {"H": 1.10, "C": 1.70, "O": 1.52, "F": 1.47, "S": 1.80, "Zn": 1.39, "I": 1.98}      # Å (Bondi · Mantina)
ZNUM = {"H": 1, "C": 6, "O": 8, "F": 9, "S": 16, "I": 53}
COV = {"H": 0.31, "C": 0.76, "O": 0.66, "F": 0.57, "S": 1.05, "I": 1.39}
NEAR = 1.0                                                                                # Å — 이 안의 어느 점보다도 낮으면 (높으면) 극값
TET = np.array([[0, 5, 1, 6], [0, 1, 2, 6], [0, 2, 3, 6], [0, 3, 7, 6], [0, 7, 4, 6], [0, 4, 5, 6]])
CUBE = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]])


class Refuse(Exception):
    pass


def read_xyz(f):
    L = open(f, encoding="utf-8").read().split("\n")
    n = int(L[0])
    A = [(w[0], [float(x) for x in w[1:4]]) for w in map(str.split, L[2:2 + n]) if len(w) >= 4]
    if len(A) != n:
        raise Refuse(f"{f}: 원자 수가 모자란다")
    bad = sorted({e for e, _ in A} - set(COV))
    if bad:
        raise Refuse(f"{f}: 이 도구가 모르는 원소 {bad}")
    return [e for e, _ in A], np.array([p for _, p in A])


def sites(E, X):
    """원자마다 자리 이름 — 결합 (공유 반지름의 합 + 0.3 Å) 으로."""
    D = np.linalg.norm(X[:, None] - X[None], axis=-1)
    nb = [[j for j in range(len(E)) if j != i and D[i, j] < COV[E[i]] + COV[E[j]] + 0.3] for i in range(len(E))]
    acid = {}
    for c in range(len(E)):
        o = [j for j in nb[c] if E[j] == "O"]
        if E[c] == "C" and len(o) == 2 and len(nb[c]) == 3:
            h = [any(E[k] == "H" for k in nb[j]) for j in o]
            for j, w in zip(o, h):
                acid[j] = "COOH, O–H" if w else "COOH, C=O" if any(h) else "COO⁻" if all(len(nb[k]) == 1 for k in o) else "ester"
    out = []
    for i, e in enumerate(E):
        n = [E[j] for j in nb[i]]
        if e == "O":
            out.append("O: " + acid[i] if i in acid else "O: C–OH" if "H" in n and "C" in n else "O: H₂O" if n == ["H", "H"] else "O: C–O–C")
        elif e == "H":
            j = nb[i][0] if nb[i] else None
            out.append("H: 떨어짐" if j is None else "H: C–H" if E[j] == "C" else "H: " + (acid[j] if j in acid else "C–OH" if "C" in [E[k] for k in nb[j]] else "H₂O"))
        else:
            out.append(f"{e}: " + (f"C–{e}" if e in ("F", "I") else e))
    return out


def backbone(E, X):
    """플루오로 토막의 등뼈 (C–C 로 이어진 줄) 를 한쪽 끝에서부터 T (트랜스) · G · G′ (고슈, 도는 쪽이 반대) 로 — PVDF 의 α 는 TGTG′, β 는 TTTT 다. 플루오로가 없으면 None."""
    if "F" not in E:
        return None
    C = [i for i, e in enumerate(E) if e == "C"]
    nb = {i: [j for j in C if j != i and np.linalg.norm(X[i] - X[j]) < 2 * COV["C"] + 0.3] for i in C}
    end = [i for i in C if len(nb[i]) == 1]
    if len(end) != 2 or any(len(v) > 2 for v in nb.values()):
        raise Refuse("등뼈가 가지 없는 한 줄이 아니다")
    p = [end[0]]
    while len(p) < len(C):
        p.append(next(j for j in nb[p[-1]] if j not in p))
    ts = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        u, v, w = X[b] - X[a], X[c] - X[b], X[d] - X[c]
        n, m = np.cross(u, v), np.cross(v, w)
        ts.append(math.degrees(math.atan2(np.dot(np.cross(n, m), v / np.linalg.norm(v)), np.dot(n, m))))

    def read(ts):
        one = next((math.copysign(1, t) for t in ts if abs(t) <= 120), 1)      # 처음 나온 고슈의 도는 쪽을 G 로
        return "".join("T" if abs(t) > 120 else "G" if t * one > 0 else "G′" for t in ts)
    return max(read(ts), read(ts[::-1]))                                    # 어느 끝에서 읽어도 같은 이름


def surface(F, org, h, iso=ISO):
    """F (nx, ny, nz) = 격자의 밀도 → (꼭짓점, 삼각형). 정육면체를 사면체 여섯으로 쪼개고 밀도의 로그로 자리를 잡는다. 꼭짓점은 격자 모서리마다 하나다."""
    n = np.array(F.shape)
    f = (np.log(np.maximum(F, 1e-30)) - math.log(iso))
    s0 = f > 0
    if s0[[0, -1]].any() or s0[:, [0, -1]].any() or s0[:, :, [0, -1]].any():
        raise Refuse("등치면이 격자 밖으로 나간다")
    c = np.zeros(n - 1, int)
    for d in CUBE:
        c += s0[d[0]:n[0] - 1 + d[0], d[1]:n[1] - 1 + d[1], d[2]:n[2] - 1 + d[2]]
    p = np.argwhere((c > 0) & (c < 8))[:, None, :] + CUBE[None]
    V = ((p[..., 0] * n[1] + p[..., 1]) * n[2] + p[..., 2])[:, TET].reshape(-1, 4)
    f, s = f.ravel(), s0.ravel()[V]
    k, T = s.sum(1), []

    def edge(a, b):
        return np.stack([np.minimum(a, b), np.maximum(a, b)], -1)
    for inn in (1, 3):
        q, m = V[k == inn], s[k == inn]
        one = m if inn == 1 else ~m
        a, o = q[one], q[~one].reshape(-1, 3)
        T.append(np.stack([edge(a, o[:, j]) for j in range(3)], 1))
    q, m = V[k == 2], s[k == 2]
    a, b = q[m].reshape(-1, 2), q[~m].reshape(-1, 2)
    e = [edge(a[:, 0], b[:, 0]), edge(a[:, 0], b[:, 1]), edge(a[:, 1], b[:, 1]), edge(a[:, 1], b[:, 0])]
    T = np.concatenate(T + [np.stack([e[0], e[1], e[2]], 1), np.stack([e[0], e[2], e[3]], 1)])
    N = int(n.prod())
    u, inv = np.unique(T[..., 0].astype(np.int64) * N + T[..., 1], return_inverse=True)
    a, b = u // N, u % N
    at = lambda x: np.stack(np.unravel_index(x, F.shape), -1).astype(float)      # noqa: E731
    return org + h * (at(a) + (at(b) - at(a)) * (f[a] / (f[a] - f[b]))[:, None]), inv.reshape(-1, 3)


def extremes(P, V, own, near=NEAR):
    """겉면의 극값 → {'min' | 'max': [(V, 점 번호)]} — near (Å) 안의 모든 점보다 낮은 (높은) 점. 같은 값이 둘이면 앞의 것 하나."""
    from scipy.spatial import cKDTree
    t, out = cKDTree(P), {}
    for k, W in (("min", V), ("max", -V)):
        order, dead, hit = np.argsort(W, kind="stable"), np.zeros(len(W), bool), []
        rank = np.empty(len(W), int)
        rank[order] = np.arange(len(W))
        for i in order:
            if not dead[i]:
                q = t.query_ball_point(P[i], near)
                if rank[q].min() == rank[i]:
                    hit.append(int(i))
                dead[q] = True
        out[k] = hit
    return out


def owner(P, E, X):
    """겉면의 점마다 (거리 − 반데르발스 반지름) 이 가장 작은 원자."""
    r = np.array([VDW[e] for e in E])
    return np.concatenate([(np.linalg.norm(P[i:i + 4000, None] - X[None], axis=-1) - r).argmin(1) for i in range(0, len(P), 4000)])


def density(E, X, q, xc="r2scan", basis="def2-mtzvpp", grid=4):
    from pyscf import dft, gto
    if (sum(ZNUM[e] for e in E) - q) % 2:
        raise Refuse("전자 수가 홀수다 — 닫힌 껍질만 다룬다")
    m = gto.M(atom=[(e, tuple(p)) for e, p in zip(E, X)], charge=q, basis=basis, unit="Angstrom", verbose=0)
    f = dft.RKS(m).density_fit()
    f.xc, f.grids.level, f.conv_tol, f.nlc = xc, grid, 1e-9, 0      # nlc 0: ωB97X-D4 = ωB97X-V 에서 비국소 상관을 빼고 D4 를 붙인 것이라, 밀도는 그것 없이 구한다
    f.kernel()
    if not f.converged:
        raise Refuse("SCF 가 수렴하지 않았다")
    return m, f.make_rdm1(), float(np.linalg.norm(f.dip_moment(verbose=0)))


def rho_at(m, D, P):
    """P (bohr) 의 밀도."""
    from pyscf import dft
    return np.concatenate([dft.numint.eval_rho(m, m.eval_gto("GTOval_sph", P[i:i + 20000]), D) for i in range(0, len(P), 20000)])


def pot_at(m, D, P, k=300):
    """P (bohr) 의 정전 퍼텐셜 (a.u.)."""
    nuc = (m.atom_charges() / np.linalg.norm(P[:, None] - m.atom_coords()[None], axis=-1)).sum(1)
    return nuc - np.concatenate([np.einsum("gij,ij->g", m.intor("int1e_grids", grids=P[i:i + k]), D) for i in range(0, len(P), k)])


def fitted(m, D):
    """V 를 빨리 셈하는 식 — 밀도를 보조 기저로 맞춘다 (겉면 전체의 색칠에만 쓴다 · 정확한 식과 0.7 kcal/mol 안 · 극값은 pot_at 으로 다시 셈한다)."""
    from pyscf import df, gto
    from pyscf.df import incore
    aux = df.addons.make_auxmol(m, df.addons.make_auxbasis(m))
    loc, g, i = aux.ao_loc_nr(), np.empty(aux.nao_nr()), 0
    while i < aux.nbas:
        j = i + 1
        while j < aux.nbas and loc[j + 1] - loc[i] <= 120:
            j += 1
        g[loc[i]:loc[j]] = np.einsum("ijp,ij->p", incore.aux_e2(m, aux, "int3c2e", aosym="s1", shls_slice=(0, m.nbas, 0, m.nbas, i, j)), D)
        i = j
    c = np.linalg.solve(aux.intor("int2c2e"), g)

    def pot(P):
        nuc = (m.atom_charges() / np.linalg.norm(P[:, None] - m.atom_coords()[None], axis=-1)).sum(1)
        return nuc - np.concatenate([c @ gto.mole.intor_cross("int2c2e", aux, gto.fakemol_for_charges(P[k:k + 2000])) for k in range(0, len(P), 2000)])
    return pot


def skin(m, D, h=0.35, iso=ISO):
    """등치면 (bohr) — 격자 h bohr."""
    R = m.atom_coords()
    lo = R.min(0) - 7.0
    n = np.ceil((R.max(0) + 7.0 - lo) / h).astype(int) + 1
    G = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing="ij"), -1).reshape(-1, 3)
    return surface(rho_at(m, D, lo + h * G).reshape(n), lo, h, iso)


def calc(E, X, q, h=0.35, iso=ISO, **kw):
    """→ 기록 (dict) 과 겉면 (점 Å · 삼각형 · V kcal/mol · 주인 원자)."""
    m, D, mu = density(E, X, q, **kw)
    P, T = skin(m, D, h, iso)
    B, V = P, np.concatenate([fitted(m, D)(P[i:i + 20000]) for i in range(0, len(P), 20000)]) * KCAL
    P = P * BOHR
    own, name = owner(P, E, X), sites(E, X)
    ex = extremes(P, V, own)
    k = np.array(sorted(set(ex["min"] + ex["max"])))
    W = pot_at(m, D, B[k]) * KCAL                        # 극값은 정확한 식으로
    off = float(np.abs(W - V[k]).max())
    if off > 1.5:
        raise Refuse(f"맞춘 밀도의 퍼텐셜이 정확한 식과 {off:.1f} kcal/mol 다르다")
    V[k] = W
    by = {}
    for k in ("min", "max"):
        for i in ex[k]:
            by.setdefault(name[own[i]], {}).setdefault(k, []).append([round(float(V[i]), 2), int(own[i])])
    rec = {"전하": q, "원자": len(E), "등뼈": backbone(E, X), "쌍극자_D": round(mu, 4), "격자_bohr": h, "점": len(P), "맞춤의_어긋남_최대": round(off, 2), "V_s,min": round(float(V[ex["min"]].min()), 2), "V_s,max": round(float(V[ex["max"]].max()), 2), "자리": by}
    return rec, dict(P=P, T=T, V=V, own=own, E=np.array(E), X=X)


# ── 표 ───────────────────────────────────────────────────────────────────────
def low_high(rec, site):
    """자리 하나의 (가장 낮은 극값, 가장 높은 극값) — 없으면 None."""
    s = rec["자리"].get(site) or {}
    return min((v for v, _ in s.get("min", [])), default=None), max((v for v, _ in s.get("max", [])), default=None)


def table(recs):
    """{이름: 기록} → 종마다의 표. 이름 '종' = 자유 에너지가 가장 낮은 배좌 · '종__꼬리' = 그 곁의 배좌. 값은 가장 낮은 배좌의 것, 폭은 배좌 전체의 (낮은 값, 높은 값)."""
    out = {}
    for n in sorted(recs):
        sp = n.split("__")[0]
        out.setdefault(sp, []).append(n)
    T = {}
    for sp, ns in out.items():
        if sp not in recs:
            raise Refuse(f"{sp}: 가장 낮은 배좌의 기록 ({sp}.json) 이 없다")
        if len({recs[n]["전하"] for n in ns}) != 1:
            raise Refuse(f"{sp}: 배좌마다 전하가 다르다")
        names = sorted({s for n in ns for s in recs[n]["자리"]})
        row = {"전하": recs[sp]["전하"], "배좌": len(ns), "자리": {}}
        for s in names:
            for k, w in enumerate(("낮은", "높은")):
                v = [low_high(recs[n], s)[k] for n in ns]
                v = [x for x in v if x is not None]
                if v:
                    row["자리"].setdefault(s, {})[w] = {"값": low_high(recs[sp], s)[k], "배좌_사이": [min(v), max(v)], "보인_배좌": len(v)}
        for k in ("V_s,min", "V_s,max"):
            v = [recs[n][k] for n in ns]
            row[k] = {"값": recs[sp][k], "배좌_사이": [min(v), max(v)]}
        T[sp] = row
    return T


def show(T):
    L = []
    for sp, r in T.items():
        L.append(f"── {sp} · 전하 {r['전하']:+d} · 배좌 {r['배좌']} · 겉면 전체 {r['V_s,min']['값']:+.1f} … {r['V_s,max']['값']:+.1f} kcal/mol")
        for s, d in r["자리"].items():
            L.append(f"   {s:<14s} " + " · ".join(f"{w} 쪽 " + ("—" if x["값"] is None else f"{x['값']:+.1f}") + (f" (배좌 {x['배좌_사이'][0]:+.1f} … {x['배좌_사이'][1]:+.1f})" if r["배좌"] > 1 else "") for w, x in d.items()))
    return L


GAP = 5.0                                                                                 # kcal/mol — 두 토막의 차가 이보다 커야 순서를 말한다
WIDE = 20.0                                                                               # 한 종의 배좌 사이가 이보다 벌어지면 멈추고 묻는다


def order(tables, one, two):
    """'one 이 two 보다 더 음이다' 를 말해도 되나 → (말, 까닭 목록). tables = {'main': 표, 'iso': 0.002 의 표, 'hybrid': 혼성 밀도의 표} · one · two = (종, 자리)."""
    why, cell = [], {k: [t[sp]["자리"].get(si, {}).get("낮은") for sp, si in (one, two)] for k, t in tables.items()}
    if set(tables) != {"main", "iso", "hybrid"} or any(c is None or c["값"] is None for x in cell.values() for c in x):
        return "값이 다 있지 않다", ["세 표 (0.001 · 0.002 · 혼성) 에 두 자리의 값이 다 있어야 한다"]
    if len({tables["main"][sp]["전하"] for sp, _ in (one, two)}) != 1:
        return "순서를 말하지 않는다", ["전하가 다르다"]
    a, b = cell["main"]
    if not (a["배좌_사이"][1] < b["배좌_사이"][0] or b["배좌_사이"][1] < a["배좌_사이"][0]):
        why.append("배좌의 범위가 겹친다")
    if abs(a["값"] - b["값"]) <= GAP:
        why.append(f"차가 {GAP:g} kcal/mol 을 넘지 않는다")
    side = a["값"] < b["값"]
    for k, w in (("iso", "등치면 0.002 에서 순서가 다르다"), ("hybrid", "혼성 범함수의 밀도에서 순서가 다르다")):
        if (cell[k][0]["값"] < cell[k][1]["값"]) != side:
            why.append(w)
    return ("순서를 말하지 않는다" if why else f"{(one if side else two)[0]} 쪽이 더 음이다"), why


def wide(T):
    """배좌 사이가 WIDE 보다 벌어진 (종, 자리, 폭) — 있으면 멈추고 묻는다."""
    return [(sp, s, round(x["배좌_사이"][1] - x["배좌_사이"][0], 1)) for sp, r in T.items() for s, d in r["자리"].items() for w, x in d.items() if (w == "낮은") == (s[0] in "OF") and x["배좌_사이"][1] - x["배좌_사이"][0] > WIDE]


# ── 지도 ─────────────────────────────────────────────────────────────────────
def picture(ax, S_, turn, lim, cmap, alpha=0.78, light=(0.35, 0.45, 0.82)):
    """한 토막 — 겉면 (앞쪽 삼각형만) 을 V 로 칠하고 뼈대를 비춘다. turn(점 배열) → 화면 좌표 (x 오른쪽 · y 위 · z 보는 쪽)."""
    from matplotlib.collections import PolyCollection
    P, X, E = turn(S_["P"]), turn(S_["X"]), S_["E"]
    q = P[S_["T"]]
    n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    c = S_["X"].mean(0)
    out = np.einsum("ij,ij->i", S_["P"][S_["T"]].mean(1) - S_["X"][S_["own"][S_["T"][:, 0]]], np.cross(S_["P"][S_["T"][:, 1]] - S_["P"][S_["T"][:, 0]], S_["P"][S_["T"][:, 2]] - S_["P"][S_["T"][:, 0]]))
    n[out < 0] *= -1                                    # 바깥을 보게 (주인 원자에서 멀어지는 쪽)
    ln = np.linalg.norm(n, axis=1)
    ok = ln > 0
    n[ok] /= ln[ok, None]
    front = ok & (n[:, 2] > 0)
    o = np.argsort(q[front][:, :, 2].mean(1))
    col = cmap(np.clip((S_["V"][S_["T"]].mean(1)[front][o] + lim) / (2 * lim), 0, 1))[:, :3]
    sh = 0.72 + 0.28 * np.clip(n[front][o] @ (np.array(light) / np.linalg.norm(light)), 0, 1)
    ax.add_collection(PolyCollection(q[front][o][:, :, :2], facecolors=np.clip(col * sh[:, None], 0, 1), edgecolors="face", linewidths=0.25, antialiaseds=False, zorder=1, rasterized=True))
    D = np.linalg.norm(X[:, None] - X[None], axis=-1)
    b = [(i, j) for i in range(len(E)) for j in range(i) if D[i, j] < COV[E[i]] + COV[E[j]] + 0.3]
    for i, j in b:
        ax.plot(*zip(X[i, :2], X[j, :2]), color="#1f2937", lw=1.5, alpha=1 - alpha + 0.12, solid_capstyle="round", zorder=2)
    size = {"H": 9, "C": 26, "O": 30, "F": 28}
    for i in np.argsort(X[:, 2]):
        ax.scatter(*X[i, :2], s=size.get(E[i], 30), color={"H": "#f3f4f6", "C": "#4b5563", "O": "#be123c", "F": "#65a30d"}.get(E[i], "#64748b"), edgecolors="#1f2937", linewidths=0.4, alpha=0.62, zorder=3)
    return c


def under(rec):
    """그림 밑의 글 — 표와 같은 값 (정확한 식으로 셈한 극값) 을 쓴다."""
    return f"{rec['V_s,min']:+.0f} to {rec['V_s,max']:+.0f} kcal/mol".replace("-", "−")


def side(V):
    """겉면이 다 음이면 −1 · 다 양이면 1 · 섞였으면 0 — 색 막대를 그쪽 절반만 그릴지 정한다."""
    return -1 if all(v.max() < 0 for v in V) else 1 if all(v.min() > 0 for v in V) else 0


def draw(folder, names, titles, f, lim=50.0, dpi=300, values=True, marks=()):
    """한 눈금의 지도 — 토막마다 칸 하나 · 색 막대 하나. 글자는 영어만. values=False 면 극값을 적지 않는다 (표를 내기 전의 미리 보기). 겉면이 온통 음 (양) 이면 색 막대도 그쪽 절반만 그린다.
    marks = [(이름, 원자 번호, 글, x, y)] — 그 원자에서 (x, y) 의 글까지 가는 줄을 긋는다 (화면 좌표 Å)."""
    S_ = {n: dict(np.load(os.path.join(folder, n + ".npz"))) for n in names}
    J = {n: json.load(open(os.path.join(folder, n + ".json"), encoding="utf-8")) for n in names}
    q, iso = {n: j["전하"] for n, j in J.items()}, {j.get("등치면", ISO) for j in J.values()}
    if len(set(q.values())) != 1:
        raise Refuse(f"전하가 다른 토막을 한 눈금에 놓지 않는다: {q}")
    if len(iso) != 1:
        raise Refuse(f"등치면이 다른 토막을 한 그림에 놓지 않는다: {sorted(iso)}")
    if {m[0] for m in marks} - set(names):
        raise Refuse(f"줄을 그을 토막이 그림에 없다: {sorted({m[0] for m in marks} - set(names))}")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import zn_draw as W
    big = {n: max(abs(S_[n]["V"].min()), abs(S_[n]["V"].max())) for n in names}
    fig, axs = plt.subplots(1, len(names), figsize=(2.7 * len(names), 3.0), squeeze=False)
    cm = plt.get_cmap("RdBu")                           # 빨강 = 음 · 파랑 = 양
    half = 0.0
    turned = {}
    for n in names:
        at = [(e, list(p)) for e, p in zip(S_[n]["E"].tolist(), S_[n]["X"])]
        base = W.stand(at)
        A = np.linalg.lstsq(np.c_[S_[n]["X"], np.ones(len(at))], np.array([p for _, p in base]), rcond=None)[0]     # 세우는 돌리기를 겉면에도 똑같이
        view = W.VIEW.get(n) or W.best_view(at)
        R = np.array([W.turn(list(v), view) for v in np.eye(3)])
        turned[n] = lambda Q, A=A, R=R: (np.c_[Q, np.ones(len(Q))] @ A) @ R
        half = max(half, np.abs(turned[n](S_[n]["P"])[:, :2]).max())
    for ax, n, t in zip(axs[0], names, titles):
        picture(ax, S_[n], turned[n], lim, cm)
        for m, i, word, x, y in marks:
            if m == n:
                p = turned[n](S_[n]["X"][int(i)][None])[0]
                ax.annotate(word, p[:2], (x, y), fontsize=9, color="#1f2937", ha="center", va="center", zorder=5, arrowprops=dict(arrowstyle="-", color="#1f2937", lw=0.9, shrinkA=1, shrinkB=2.5))
        ax.set_xlim(-half * 1.03, half * 1.03)
        ax.set_ylim(-half * 1.03, half * 1.03)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(t, fontsize=10, color="#1f2937", fontweight="bold", pad=2)
        if values:
            ax.text(0.5, -0.02, under(J[n]), transform=ax.transAxes, ha="center", va="top", fontsize=8.5, color="#4b5563")
    sm = plt.cm.ScalarMappable(cmap=cm, norm=plt.Normalize(-lim, lim))
    one = side([S_[n]["V"] for n in names])
    cb = fig.colorbar(sm, ax=axs[0].tolist(), orientation="horizontal", fraction=0.05, pad=0.10 if values else 0.04, aspect=38 if len(names) > 1 else 24,
                      extend="neither" if max(big.values()) <= lim else "both" if not one else "min" if one < 0 else "max")
    if one:
        cb.ax.set_xlim(*((-lim, 0) if one < 0 else (0, lim)))
    cb.set_label(f"Electrostatic potential on the {iso.pop():g} e/bohr³ surface (kcal/mol)", fontsize=9, color="#1f2937")
    cb.ax.tick_params(labelsize=8, color="#6b7280", labelcolor="#4b5563")
    cb.outline.set_visible(False)
    fig.savefig(f, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return big


# ── 확인 ─────────────────────────────────────────────────────────────────────
AA = """8
acetic acid
C -1.40 0.10 0.00
C  0.08 0.00 0.00
O  0.80 0.98 0.00
O  0.55 -1.27 0.00
H -1.75 0.65 0.89
H -1.75 0.65 -0.89
H -1.85 -0.90 0.00
H  1.52 -1.22 0.00
"""


def selftest():
    import tempfile
    ok = bad = skip = 0

    def chk(c, m):
        nonlocal ok, bad
        print(("  ⭕ " if c else "  ⛔ ") + m)
        ok, bad = ok + bool(c), bad + (not c)

    def refuses(f, word):
        try:
            f()
        except Refuse as x:
            return word in str(x)
        return False
    # 겉면 — 답을 아는 공 하나와 겹친 공 둘
    h, n = 0.25, 61
    g = (np.arange(n) - (n - 1) / 2) * h
    R = np.sqrt(sum(a ** 2 for a in np.meshgrid(g, g, g, indexing="ij")))
    P, T = surface(np.exp(-2 * R), np.full(3, g[0]), h, math.exp(-2 * 5.0))
    q = P[T]
    area = np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1).sum() / 2
    edge = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1)
    _, twice = np.unique(edge, axis=0, return_counts=True)
    chk(np.abs(np.linalg.norm(P, axis=1) - 5).max() < 0.01 and abs(area / (4 * math.pi * 25) - 1) < 0.01, f"겉면: 반지름 5 인 공의 점이 모두 0.01 안 · 넓이 {area / (4 * math.pi * 25):.4f} 배")
    chk((twice == 2).all() and len(P) - len(twice) + len(T) == 2, "겉면: 닫혀 있다 (모서리마다 삼각형 둘 · 오일러 수 2)")
    chk(refuses(lambda: surface(np.exp(-2 * R), np.full(3, g[0]), h, math.exp(-2 * 8.0)), "밖으로"), "⛔음성: 등치면이 격자 밖으로 나가면 거부")
    # 극값
    z = P[:, 2] / 5
    e = extremes(P * 0.5, z, None)
    chk(len(e["min"]) == len(e["max"]) == 1 and z[e["min"][0]] < -0.99 and z[e["max"][0]] > 0.99, "극값: 한쪽이 높고 한쪽이 낮은 공은 극값이 하나씩")
    f = extremes(P * 0.5, z ** 2, None)
    chk(len(f["max"]) == 2 and all(abs(z[i]) > 0.99 for i in f["max"]), "극값: 양쪽이 높으면 둘")
    chk(len(extremes(P * 0.08, z ** 2, None)["max"]) == 1, "극값: 1 Å 안에 든 것은 하나로 친다")
    chk(set(owner(np.array([[0.0, 0, 3], [0, 0, -3.0], [0, 0, 1.0]]), ["O", "H"], np.array([[0, 0, 1.0], [0, 0, 0.0]]))) == {0, 1} and owner(np.array([[0.0, 0, 0.9]]), ["O", "H"], np.array([[0, 0, 2.0], [0, 0, 0.0]]))[0] == 0, "주인: 반데르발스 반지름을 뺀 거리로 정한다")
    # 자리 이름 — 손으로 아는 것과 봉인한 토막
    here = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "db", "inputs", "zn_binder_cluster_2026_12_23", "starts")
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, "aa.xyz")
        open(p, "w").write(AA)
        s = sites(*read_xyz(p))
        chk(s[2:4] == ["O: COOH, C=O", "O: COOH, O–H"] and s[7] == "H: COOH, O–H" and s[4] == "H: C–H", "자리: 아세트산의 산소 둘과 수소를 가른다")
        open(p, "w").write("\n".join(["7", "acetate"] + AA.split("\n")[2:9]) + "\n")
        chk(sites(*read_xyz(p))[2:4] == ["O: COO⁻"] * 2, "자리: 수소가 없으면 –COO⁻ 의 산소 둘")
        open(p, "w").write("3\nx\nO 0 0 0\nH 0.76 0.59 0\nH -0.76 0.59 0\n")
        chk(sites(*read_xyz(p)) == ["O: H₂O", "H: H₂O", "H: H₂O"], "자리: 물")
        open(p, "w").write("1\nx\nU 0 0 0\n")
        chk(refuses(lambda: read_xyz(p), "모르는 원소"), "⛔음성: 모르는 원소면 거부")
        open(p, "w").write("5\nx\nO 0 0 0\n")
        chk(refuses(lambda: read_xyz(p), "모자란다"), "⛔음성: 잘린 구조면 거부")
    n_ = lambda f: {k: v for k, v in zip(*np.unique(sites(*read_xyz(os.path.join(here, f))), return_counts=True))}      # noqa: E731
    a, b, c = n_("paa3_rr.xyz"), n_("pvdf3.xyz"), n_("cellobiose_me2.xyz")
    chk(a["O: COOH, C=O"] == a["O: COOH, O–H"] == a["H: COOH, O–H"] == 3 and b["F: C–F"] == 6 and "O: COOH, C=O" not in b, "자리: 봉인한 토막 — PAA 세 단위의 카복실기 셋 · PVDF 의 F 여섯")
    chk(c["O: C–OH"] == c["H: C–OH"] == 6 and c["O: C–O–C"] == 5, "자리: 셀룰로스 토막 — –OH 여섯과 에테르 산소 다섯")
    # 표
    r = lambda lo, hi, q=0, s="F: C–F": {"전하": q, "V_s,min": lo, "V_s,max": hi, "자리": {s: {"min": [[lo, 0], [lo + 3, 1]]}, "H: C–H": {"max": [[hi, 2]]}}}      # noqa: E731
    t = table({"pvdf": r(-20.0, 30.0), "pvdf__A2": r(-26.0, 33.0), "pvdf__B1": r(-18.0, 28.0)})
    chk(t["pvdf"]["배좌"] == 3 and t["pvdf"]["자리"]["F: C–F"]["낮은"] == {"값": -20.0, "배좌_사이": [-26.0, -18.0], "보인_배좌": 3} and t["pvdf"]["V_s,max"] == {"값": 30.0, "배좌_사이": [28.0, 33.0]}, "표: 값은 가장 낮은 배좌의 것 · 폭은 배좌 전체의 것")
    chk(table({"x": r(-20.0, 30.0), "x__A2": r(-9.0, 30.0, s="O: C–OH")})["x"]["자리"]["O: C–OH"]["낮은"] == {"값": None, "배좌_사이": [-9.0, -9.0], "보인_배좌": 1}, "표: 가장 낮은 배좌에 없는 자리는 빈칸이다 (0 이 아니다)")
    chk(refuses(lambda: table({"pvdf__A2": r(-20.0, 30.0)}), "없다"), "⛔음성: 가장 낮은 배좌의 기록이 없으면 거부")
    chk(refuses(lambda: table({"x": r(-20.0, 30.0), "x__A2": r(-20.0, 30.0, q=-1)}), "전하"), "⛔음성: 한 종의 배좌인데 전하가 다르면 거부")
    # 등뼈
    def chain(ts):
        x = [np.array([0.0, 0, 0]), np.array([1.52, 0, 0]), np.array([2.03, 1.43, 0])]
        for t in ts:
            a, b, c = x[-3:]
            v = (c - b) / np.linalg.norm(c - b)
            n = np.cross(b - a, v)
            n /= np.linalg.norm(n)
            g_, w = math.radians(180 - 110), math.radians(t)
            x.append(c + 1.52 * (math.cos(g_) * v + math.sin(g_) * (math.cos(w) * np.cross(n, v) + math.sin(w) * n)))
        c = np.array(x)
        return ["C"] * len(x) + ["F"], np.vstack([c, c[1] + [0.0, 0.0, 1.36]])
    chk([backbone(*chain(t)) for t in ([180] * 4, [180, 60, 180, -60], [180, -60, 180, 60], [60, 180, -60, 180], [180, 60, 180, 60])] == ["TTTT", "TGTG′", "TGTG′", "TGTG′", "TGTG"], "등뼈: β (TTTT) · α (TGTG′) — 거울상이나 거꾸로 읽어도 같은 이름")
    chk(len(backbone(*read_xyz(os.path.join(here, "pvdf3.xyz"))).replace("′", "")) == 4 and backbone(*read_xyz(os.path.join(here, "paa3_rr.xyz"))) is None, "등뼈: 봉인한 PVDF 토막은 넷 · PAA 는 없음")
    e4, x4 = chain([180] * 4)
    ring = ["C"] * 5 + ["F"], np.array([[-0.75, -1.3, 0], [0, 0, 0], [1.5, 0, 0], [0.75, 1.3, 0], [2.25, -1.3, 0], [0.75, 1.3, 1.36]])      # 끝은 둘인데 세모 고리가 있다
    chk(refuses(lambda: backbone(e4 + ["C"], np.vstack([x4, x4[3] + [0.0, 0.0, -1.5]])), "가지") and refuses(lambda: backbone(*ring), "가지"), "⛔음성: 가지나 고리가 있으면 거부")
    # 순서를 말하는 규칙
    r = lambda sp, si, lo, a, b, q=0: {sp: {"전하": q, "자리": {si: {"낮은": {"값": lo, "배좌_사이": [a, b], "보인_배좌": 3}}}}}      # noqa: E731
    A, F_ = ("paa3rr_h", "O: COOH, C=O"), ("pvdf", "F: C–F")
    g3 = lambda **k: {n: {**r(*A, *k.get(n, (-35.0, -36.0, -33.0))), **r(*F_, *k.get(n + "_f", (-21.0, -28.0, -17.0)))} for n in ("main", "iso", "hybrid")}      # noqa: E731
    chk(order(g3(), A, F_) == ("paa3rr_h 쪽이 더 음이다", []) and order(g3(), F_, A) == ("paa3rr_h 쪽이 더 음이다", []), "순서: 넷이 다 맞으면 더 음인 쪽의 이름을 말한다 (묻는 차례와 상관없다)")
    no = lambda t, w: (lambda x: x[0] == "순서를 말하지 않는다" and len(x[1]) == 1 and w in x[1][0])(order(t, A, F_))      # noqa: E731
    chk(no(g3(main_f=(-21.0, -33.5, -17.0)), "겹친다") and no(g3(main=(-26.0, -36.0, -25.0), main_f=(-21.0, -24.0, -17.0)), "넘지 않는다") and no(g3(iso=(-20.0, -21.0, -19.0)), "0.002") and no(g3(hybrid=(-20.0, -21.0, -19.0)), "혼성"), "⛔음성: 배좌가 겹치거나 · 차가 5 이하거나 · 등치면이나 범함수를 바꿔 뒤집히면 말하지 않는다")
    two = g3()
    two.pop("hybrid")
    chk(order(two, A, F_)[0] == "값이 다 있지 않다" and order({k: {**t, **r(*F_, -21.0, -28.0, -17.0, q=-1)} for k, t in g3().items()}, A, F_) == ("순서를 말하지 않는다", ["전하가 다르다"]), "⛔음성: 표가 셋이 아니거나 전하가 다르면 말하지 않는다")
    chk(wide({**r(*F_, -21.0, -38.0, -17.0), **r(*A, -35.0, -40.0, -21.0)}) == [("pvdf", "F: C–F", 21.0)], "멈춤: 배좌 사이가 20 을 넘는 자리만 짚는다")
    # 지도
    with tempfile.TemporaryDirectory() as tmp:
        k = P * 0.5
        for nm, q_, i_ in (("a", 0, 0.001), ("b", -1, 0.001), ("c", 0, 0.002)):
            np.savez(os.path.join(tmp, nm + ".npz"), P=k, T=T, V=z * 40, own=np.zeros(len(P), int), E=np.array(["O"]), X=np.zeros((1, 3)))
            json.dump({"전하": q_, "등치면": i_}, open(os.path.join(tmp, nm + ".json"), "w"))
        chk(refuses(lambda: draw(tmp, ["a", "c"], ["A", "C"], os.path.join(tmp, "x.png")), "등치면이 다른"), "⛔음성: 등치면이 다른 토막을 한 그림에 놓지 않는다")
        chk(under({"V_s,min": -21.44, "V_s,max": 18.35}) == "−21 to +18 kcal/mol" and under({"V_s,min": -160.2, "V_s,max": -71.0}) == "−160 to −71 kcal/mol", "그림 밑의 글: 표와 같은 값 · 부호를 늘 적는다")
        chk(refuses(lambda: draw(tmp, ["a", "b"], ["A", "B"], os.path.join(tmp, "x.png")), "전하가 다른"), "⛔음성: 전하가 다른 토막을 한 눈금에 놓지 않는다")
        chk(refuses(lambda: draw(tmp, ["a"], ["A"], os.path.join(tmp, "x.png"), marks=[("b", 0, "here", 0.0, 1.0)]), "그림에 없다"), "⛔음성: 그림에 없는 토막에 이름표를 달지 않는다")
        U = lambda *a_: [np.array(v, float) for v in a_]      # noqa: E731
        chk((side(U([-9, -1], [-5, -2])), side(U([1, 9])), side(U([-9, 1])), side(U([-9, -1], [-5, 2])), side(U([-9, 0]))) == (-1, 1, 0, 0, 0), "색 막대: 토막이 다 음이면 음의 절반만 · 하나라도 섞이면 둘 다")
        try:
            import matplotlib
        except ImportError:
            print("  — 그림: 이 파이썬에 matplotlib 이 없어 건너뛰었다")
        else:
            matplotlib.use("Agg")
            with matplotlib.rc_context({"svg.fonttype": "none"}):                      # 글자를 글자로 남겨 읽어 본다
                json.dump({"전하": -1, "등치면": 0.001, "V_s,min": -160.2, "V_s,max": -71.0}, open(os.path.join(tmp, "b.json"), "w"))
                np.savez(os.path.join(tmp, "b.npz"), P=P * 0.5, T=T, V=z * 40 - 90, own=np.zeros(len(P), int), E=np.array(["C", "O"]), X=np.array([[-0.6, 0.0, 0.0], [0.6, 0.0, 0.0]]))
                said = {}
                for v_ in (True, False):
                    f_ = os.path.join(tmp, f"{v_}.svg")
                    draw(tmp, ["b"], ["B"], f_, 150, dpi=60, values=v_, marks=[("b", 0, "here", 0.0, 1.0)])
                    said[v_] = re.findall(r"<text[^>]*>([^<]*)</text>", open(f_, encoding="utf-8").read())
            chk("−160 to −71 kcal/mol" in said[True] and not any("to −71" in w or "160" in w for w in said[False]) and all("here" in w for w in said.values()), "그림: --no-values 면 극값을 적지 않는다 · 이름표는 적는다")
            chk("0" in said[False] and any(w.startswith("−") for w in said[False]) and not any(w in said[False] for w in ("50", "100", "150")), "그림: 온통 음인 토막의 색 막대에는 음의 눈금만 있다")
    # 밀도 — pyscf 가 있을 때만
    try:
        import pyscf  # noqa: F401
    except ImportError:
        skip = 1
        print("  — 밀도: 이 파이썬에 pyscf 가 없어 건너뛰었다 (겉면 · 자리 · 표만 확인했다)")
    else:
        E, X = ["O", "H", "H"], np.array([[0.0, 0.0, 0.1172], [0.0, 0.7570, -0.4688], [0.0, -0.7570, -0.4688]])
        w, sf = calc(E, X, 0)
        chk(abs(w["쌍극자_D"] - 1.86) < 0.03 and abs(w["V_s,min"] + 34.0) < 0.7 and abs(w["V_s,max"] - 42.6) < 0.7 and set(w["자리"]) == {"O: H₂O", "H: H₂O"} and len(w["자리"]["H: H₂O"]["max"]) == 2, "밀도: 물의 쌍극자 1.86 D · 산소 쪽 −34 · 수소 쪽 +43 kcal/mol · 수소마다 극대 하나")
        chk(refuses(lambda: calc(["O", "H"], np.array([[0.0, 0, 0], [0, 0, 0.97]]), 0), "홀수"), "⛔음성: 전자 수가 홀수면 거부")
        m, D, _ = density(E, X, 0)
        i_ = int(sf["V"].argmin())
        chk(abs(pot_at(m, D, sf["P"][i_:i_ + 1] / BOHR)[0] * KCAL - sf["V"][i_]) < 0.02 and abs(sf["V"][i_] - w["V_s,min"]) < 0.01, "밀도: 표에 적는 극값은 정확한 식의 값이다")
        Q = skin(m, D, 0.5)[0][::40]
        chk(np.abs(fitted(m, D)(Q) - pot_at(m, D, Q)).max() * KCAL < 0.7, "밀도: 빨리 셈하는 식이 정확한 식과 0.7 kcal/mol 안")
        far = np.array([[0.0, 0.0, 60.0]])
        y, _ = calc(E, X, 0, xc="wb97x_v", basis="def2-tzvpp")
        chk(abs(y["V_s,min"] - w["V_s,min"]) < 1.5 and density(E, X, 0, xc="hf")[2] > 1.93, "밀도: 준 범함수를 쓴다 (하트리–폭의 쌍극자는 더 크다) · 혼성 범함수로도 물의 최저가 1.5 kcal/mol 안이다")
        i, Di, _ = density(["O", "H"], np.array([[0.0, 0, 0], [0, 0, 0.97]]), -1)
        chk(abs(pot_at(i, Di, far)[0] * 60.0 + 1) < 0.02 and abs(pot_at(m, D, far)[0] * 60.0) < 0.02, "밀도: 멀리서는 알짜 전하의 퍼텐셜이다 (OH⁻ −1/r · 물 0)")
    print(f"  zn_esp selftest: ⭕ {ok} · ⛔ {bad}" + (" · 건너뜀 1 (pyscf)" if skip else ""))
    return 1 if bad else 0


def main():
    if "--selftest" in sys.argv:
        return selftest()
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("calc")
    c.add_argument("xyz", nargs="+")
    c.add_argument("--q", type=int, required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--xc", default="r2scan")
    c.add_argument("--basis", default="def2-mtzvpp")
    c.add_argument("--iso", type=float, default=ISO)
    c.add_argument("--h", type=float, default=0.3)
    t = sub.add_parser("table")
    t.add_argument("dirs", nargs="+")
    t.add_argument("--json")
    d = sub.add_parser("draw")
    d.add_argument("dir")
    d.add_argument("--names", nargs="+", required=True)
    d.add_argument("--titles", nargs="+")
    d.add_argument("--out", required=True)
    d.add_argument("--lim", type=float, default=50.0)
    d.add_argument("--mark", nargs=5, action="append", default=[], metavar=("이름", "원자", "글", "x", "y"))
    d.add_argument("--no-values", action="store_true", help="극값을 적지 않는다 (표를 내기 전의 미리 보기)")
    a = ap.parse_args()
    try:
        if a.cmd == "calc":
            os.makedirs(a.out, exist_ok=True)
            for f in a.xyz:
                n = os.path.splitext(os.path.basename(f))[0]
                if os.path.exists(os.path.join(a.out, n + ".json")):
                    print(f"  {n}: 이미 있다 — 건너뛴다")
                    continue
                E, X = read_xyz(f)
                r, s = calc(E, X, a.q, a.h, iso=a.iso, xc=a.xc, basis=a.basis)
                np.savez_compressed(os.path.join(a.out, n + ".npz"), **s)
                r = {"이름": n, "범함수": a.xc, "기저": a.basis, "등치면": a.iso, **r}
                open(os.path.join(a.out, n + ".json"), "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1) + "\n")
                print(f"  {n}: 원자 {r['원자']} · 겉면 점 {r['점']} · 끝", flush=True)       # 값은 table 이 낸다
        elif a.cmd == "table":
            recs = {}
            for q in a.dirs:
                for f in sorted(os.listdir(q)):
                    if f.endswith(".json"):
                        r = json.load(open(os.path.join(q, f), encoding="utf-8"))
                        if r["이름"] in recs:
                            raise Refuse(f"{r['이름']} 이 폴더 둘에 있다")
                        recs[r["이름"]] = r
            if len({(r["범함수"], r["기저"], r["등치면"]) for r in recs.values()}) != 1:
                raise Refuse("범함수 · 기저 · 등치면이 다른 기록을 한 표에 섞지 않는다")
            T = table(recs)
            print("\n".join(show(T)))
            if a.json:
                open(a.json, "w", encoding="utf-8").write(json.dumps({"schema": "zn_esp_table/v1", "표 (kcal/mol)": T}, ensure_ascii=False, indent=1) + "\n")
        else:
            draw(a.dir, a.names, a.titles or a.names, a.out, a.lim, values=not a.no_values, marks=[(m, int(i), w, float(x), float(y)) for m, i, w, x, y in a.mark])
            print(f"그렸다: {a.out}")
    except Refuse as x:
        print(f"⛔ {x}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
