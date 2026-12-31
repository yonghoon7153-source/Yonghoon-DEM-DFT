#!/usr/bin/env python3
"""zn_esp.py — Zn 배터리 5 단계: 바인더 토막 겉면의 정전 퍼텐셜 V_s (카드 2 절 ③ · 자리마다의 극값 표와 한 눈금의 지도).

  <pyscf 가 있는 파이썬> tools/zn/zn_esp.py calc  <구조.xyz …> --q 0 --out <새 폴더>      # 구조마다 밀도 → 등치면 → 자리마다의 극값
  python3 tools/zn/zn_esp.py table <결과 폴더 …> [--json F]                               # 종마다의 표 (배좌가 여럿이면 가장 낮은 것과 폭)
  python3 tools/zn/zn_esp.py draw  <결과 폴더> --names a b c --out F.png [--lim 50]         # 한 눈금의 지도 (--no-values = 극값을 안 적는다 · --mark 이름 원자 글 x y = 원자에 이름표)
  python3 tools/zn/zn_esp.py pick  <새 폴더> <세트>=<판독 JSON>=<푼 폴더[,…]> … --chain F [--only pvdf …]    # 앞 단계의 이완한 구조에서 토막마다 쓸 배좌를 모은다 (F = 사슬 길이의 확정 기록)
  <pyscf 가 있는 파이썬> tools/zn/zn_esp.py run   <모은 폴더> [--stop 초]                     # 모은 배좌를 차례로 셈한다 (이어서 된다 · 값은 안 찍는다)
  python3 tools/zn/zn_esp.py read  <모은 폴더 …> --json F                                  # 표 셋 (0.001 · 0.002 · 혼성) 과 순서를 말해도 되는지
  python3 tools/zn/zn_esp.py keep  <모은 폴더 …> --to <새 폴더>                              # 셈한 배좌의 구조를 저장소에 남길 꼴로
  python3 tools/zn/zn_esp.py maps  <모은 폴더 …> --out D [--marks F]                       # 페이지에 놓을 그림 조각과, 모아 그린 300 dpi 두 장
  python3 tools/zn/zn_esp.py bundle <모은 폴더 …> --maps D --date YYYY-MM-DD --out F.zip     # 따로 보내는 묶음 (300 dpi 그림 · cube)
  python3 tools/zn/zn_esp.py --selftest

정의: 물속 (SMD) 에서 이완이 끝난 구조를 그대로 두고, 용매를 뺀 r2SCAN/def2-mTZVPP 밀도를 구한다 (r2SCAN-3c 의 밀도 — 분산 · 기저 보정은 밀도를 안 바꾼다).
밀도 0.001 e/bohr³ 의 등치면 위에서 V(r) = Σ Z/|r−R| − ∫ρ/|r−r'| 를 셈한다. 음수 = 전자가 몰린 쪽 (양이온이 다가가기 좋은 쪽).
ORCA 가 아니라 PySCF 로 구한다: 같은 구조 · 같은 범함수 · 같은 기저라 밀도가 같다. 물 한 분자의 쌍극자를 ORCA 출력과 맞대 본다 (selftest).

자리: 겉면의 점마다 (거리 − 반데르발스 반지름) 이 가장 작은 원자의 것으로 치고, 원자는 결합으로 이름을 붙인다 (C=O 의 O · O–H 의 O · O–H 의 H · F · C–H 의 H …).
극값: 겉면에서 반지름 NEAR 안의 어느 점보다 낮은 (높은) 점.

개정 10 (읽는 규칙 · 사용자 승인 2026-12-31 · D-2026-12-31-zn-binder-cluster-amend10):
  · 순서는 저에너지 구조 둘 이상에서 보인 자리끼리만 말한다. 하나에서만 보인 자리는 예로만 싣는다 (규칙 20).
  · 구조는 앞 단계의 확정 기록이 고른 것과 세트 · 종 · 이름표 · 잡 · 에너지가 같아야 받는다 (규칙 4). 셈한 기록에는 구조의 지문을 적어, 구조가 바뀌면 예전 값을 읽지 않는다.
  · 판독은 확정 기록으로 남긴다. 덜 셈했거나 멈추고 물을 때면 까닭만 내고, 같은 세트로 남긴 앞의 확정 기록을 못 쓰게 바꾼다 (규칙 1 · 2).

⛔ 이 도구가 못 하는 것
  · V_s 의 차를 결합 에너지로 옮기지 못한다 — 다가오는 이온이 전자를 끌어당기는 몫과 물을 밀어내는 값이 없다.
  · 물속의 퍼텐셜이 아니다 (용매를 뺀 밀도). 전하가 다른 토막 (–COO⁻) 은 알짜 전하가 겉면 전체를 옮기므로 중성 토막과 한 줄에 세우지 않는다.
  · 배좌를 찾지 않는다. 앞 단계가 이완한 구조만 본다 (pick 은 그 가운데 등록의 2 절대로 고르기만 한다).
  · cube 를 VESTA 에서 열어 보지 못했다 (이 기계에 VESTA 가 없다). 꼴은 Gaussian cube 그대로이고, 되읽어 같은 값인지만 본다.
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys
import time
import zipfile

import numpy as np

import zn_rules as Q

BOHR, KCAL, ISO = 0.529177210903, 627.509474, 1e-3
VDW = {"H": 1.10, "C": 1.70, "O": 1.52, "F": 1.47, "S": 1.80, "Zn": 1.39, "I": 1.98}      # Å (Bondi · Mantina)
ZNUM = {"H": 1, "C": 6, "O": 8, "F": 9, "S": 16, "I": 53}
COV = {"H": 0.31, "C": 0.76, "O": 0.66, "F": 0.57, "S": 1.05, "I": 1.39}
NEAR = 1.0                                                                                # Å — 이 안의 어느 점보다도 낮으면 (높으면) 극값
TET = np.array([[0, 5, 1, 6], [0, 1, 2, 6], [0, 2, 3, 6], [0, 3, 7, 6], [0, 7, 4, 6], [0, 4, 5, 6]])
CUBE = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]])


Refuse = Q.Refuse                                                                         # 규칙이 거부한 것도 같은 말로 멈춘다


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


def calc(E, X, q, h=0.35, iso=ISO, dens=None, **kw):
    """→ 기록 (dict) 과 겉면 (점 Å · 삼각형 · V kcal/mol · 주인 원자). dens = 미리 구한 밀도 (등치면만 바꿔 한 번 더 볼 때)."""
    m, D, mu = dens or density(E, X, q, **kw)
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


def save(folder, n, E, X, q, h, iso, xc, basis, dens=None, mark=None):
    """한 구조를 셈해 folder/<이름>.npz 와 .json 으로. 끝까지 쓴 뒤에만 .json 이 생긴다 (이어 돌릴 때 그것으로 본다). mark = 구조 파일의 지문."""
    r, s = calc(E, X, q, h, iso, dens, **({} if dens else dict(xc=xc, basis=basis)))
    os.makedirs(folder, exist_ok=True)
    np.savez_compressed(os.path.join(folder, n + ".npz"), **s)
    r = {"이름": n, "구조_sha256": mark, "범함수": xc, "기저": basis, "등치면": iso, **r}
    open(os.path.join(folder, n + ".json.new"), "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1) + "\n")
    os.replace(os.path.join(folder, n + ".json.new"), os.path.join(folder, n + ".json"))
    return r


# ── 표 ───────────────────────────────────────────────────────────────────────
def number(x):
    """유한한 수인가 (참/거짓은 수가 아니다)."""
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def low_high(rec, site):
    """자리 하나의 (가장 낮은 극값, 가장 높은 극값) — 없으면 None."""
    s = rec["자리"].get(site) or {}
    return min((v for v, _ in s.get("min", [])), default=None), max((v for v, _ in s.get("max", [])), default=None)


def table(recs):
    """{이름: 기록} → 종마다의 표. 이름 '종' = 자유 에너지가 가장 낮은 배좌 · '종__꼬리' = 그 곁의 배좌. 값은 가장 낮은 배좌의 것, 폭은 배좌 전체의 (낮은 값, 높은 값)."""
    out = {}
    for n, r in recs.items():                                                             # 수가 아닌 값은 견줄 때 늘 거짓이라 조용히 지나간다 (12-30 · 값을 내기 전에 더했다)
        if not all(number(x) for x in (r["V_s,min"], r["V_s,max"], *(v for s in r["자리"].values() for w in s.values() for v, _ in w))):
            raise Refuse(f"{n}: 퍼텐셜이 수가 아닌 곳이 있다 — 손으로 본다")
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
            L.append(f"   {s:<14s} " + " · ".join(f"{w} 쪽 " + ("—" if x["값"] is None else f"{x['값']:+.1f}") + (f" (배좌 {x['보인_배좌']} · {x['배좌_사이'][0]:+.1f} … {x['배좌_사이'][1]:+.1f})" if x["보인_배좌"] >= Q.SHAPES else f" (예 — 배좌 하나에서만 {x['배좌_사이'][0]:+.1f})") for w, x in d.items()))
    return L


GAP = 5.0                                                                                 # kcal/mol — 두 토막의 차가 이보다 커야 순서를 말한다
LONE = "배좌 하나에서만 본 자리가 있다"                                                   # 규칙 20 — 순서를 말하지 않고 예로만 싣는다
KIND = "5 단계 — 바인더 겉면의 정전 퍼텐셜"
STARTS = "zn_step5_reading_"
WIDE = 20.0                                                                               # 한 종의 배좌 사이가 이보다 벌어지면 멈추고 묻는다


def order(tables, one, two):
    """'one 이 two 보다 더 음이다' 를 말해도 되나 → (말, 까닭 목록). tables = {'main': 표, 'iso': 0.002 의 표, 'hybrid': 혼성 밀도의 표} · one · two = (종, 자리).
    두 자리가 저마다 배좌 둘 이상에서 보였어야 한다 (규칙 20) — 하나뿐이면 범위의 폭이 0 이라 '겹치지 않는다' 를 거저 넘는다. 확인 두 표는 대표 배좌 하나로만 낸 것이라 세지 않는다."""
    why, cell = [], {k: [t.get(sp, {}).get("자리", {}).get(si, {}).get("낮은") for sp, si in (one, two)] for k, t in tables.items()}
    if set(tables) != {"main", "iso", "hybrid"} or any(c is None or c["값"] is None for x in cell.values() for c in x):
        return "값이 다 있지 않다", ["세 표 (0.001 · 0.002 · 혼성) 에 두 자리의 값이 다 있어야 한다"]
    if not all(number(z) for x in cell.values() for c in x for z in (c["값"], *c["배좌_사이"])):
        raise Refuse("견주는 두 자리의 값에 수가 아닌 것이 있다 — 손으로 본다")
    if len({tables["main"][sp]["전하"] for sp, _ in (one, two)}) != 1:
        return "순서를 말하지 않는다", ["전하가 다르다"]
    a, b = cell["main"]
    if any(type(x["보인_배좌"]) is not int or not 0 < x["보인_배좌"] <= tables["main"][sp]["배좌"] for x, (sp, _) in ((a, one), (b, two))):
        raise Refuse("자리가 보인 배좌의 수가 배좌의 수와 안 맞는다 — 손으로 본다")
    if min(a["보인_배좌"], b["보인_배좌"]) < Q.SHAPES:
        why.append(LONE)
    if not (a["배좌_사이"][1] < b["배좌_사이"][0] or b["배좌_사이"][1] < a["배좌_사이"][0]):
        why.append("배좌의 범위가 겹친다")
    if abs(a["값"] - b["값"]) <= GAP:
        why.append(f"차가 {GAP:g} kcal/mol 을 넘지 않는다")
    way = lambda x: (x[0]["값"] > x[1]["값"]) - (x[0]["값"] < x[1]["값"])                   # noqa: E731 — 똑같은 값이면 0 (어느 쪽 편도 아니다)
    side = a["값"] < b["값"]
    for k, w in (("iso", "등치면 0.002 에서 순서가 다르다"), ("hybrid", "혼성 범함수의 밀도에서 순서가 다르다")):
        if way(cell[k]) != way(cell["main"]):
            why.append(w)
    return ("순서를 말하지 않는다" if why else f"{(one if side else two)[0]} 쪽이 더 음이다"), why


def wide(T, asked=()):
    """배좌 사이가 WIDE 보다 벌어진 것 → (멈추고 물을 것, 적기만 할 것) — 저마다 [(종, 무엇, 폭)].
    멈추는 것은 페이지의 말이 기대는 값뿐이다 (등록의 추가 기록 12-30): 토막마다 가장 음인 곳 · 중성 토막의 가장 양인 곳 · 견주는 두 자리 (asked)."""
    far = lambda x: round(x["배좌_사이"][1] - x["배좌_사이"][0], 2)                          # 값이 소수 둘째 자리까지라 그대로다 — 한 자리로 줄이면 20.04 가 선에 안 걸린다
    cell = [((sp, w, far(r[k])), True) for sp, r in T.items() for w, k in (("가장 음인 곳", "V_s,min"), ("가장 양인 곳", "V_s,max")) if k == "V_s,min" or r["전하"] == 0]
    cell += [((sp, s, far(x)), (sp, s) in asked) for sp, r in T.items() for s, d in r["자리"].items() for w, x in d.items() if (w == "낮은") == (s[0] in "OF")]
    return tuple([c for c, stop in cell if c[2] > WIDE and stop == k] for k in (True, False))


# ── 앞 단계의 구조를 모아 돌리고 읽기 (등록 2 · 3 절) ──────────────────────
GROUPS = {"pvdf": (0, "pvdf"), "paa_h": (0, "paa3rr_h", "paa3mm_h"), "cell": (0, "cell"), "paa_m": (-1, "paa3rr_m", "paa3mm_m")}      # 토막 → (전하, 그 토막의 종). PAA 는 배열 둘을 합쳐 본다
WITHIN, HARTREE = 0.10, 27.211386245988                                                   # eV — 물속 전자 에너지가 가장 낮은 것에서 이 안의 배좌를 다 본다
HOW = {"main": ("r2scan", "def2-mtzvpp", ISO), "iso": ("r2scan", "def2-mtzvpp", 2e-3), "hybrid": ("wb97x_v", "def2-tzvpp", ISO)}      # 뒤의 둘 = 순서를 말하기 전의 확인 (대표 배좌만 · 중성만 · 혼성은 견주는 두 토막만)
ASK = (("paa_h", "O: COOH, C=O"), ("pvdf", "F: C–F"))                                     # 순서를 물을 수 있는 짝은 이것 하나다 (등록 3 · 7 절)
FIXED = "사슬 3 으로 굳힌다"                                                              # zn_chain.py 의 말 — 이것이 아니면 구조를 모으지 않는다
OPT = 1e-5                                                                                # Eh — 답의 E 는 진동 잡의 것이라 이완의 마지막 E 와 이만큼까지는 다르다 (2 단계의 스무 종에서 1.1e-7 까지)
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()                          # noqa: E731


def relaxed(n, works, rec):
    """종 하나에서 이완이 끝난 구조 → {이름표: (E, 원자, 잡, 출력 지문)}. 허수 모드가 나와 밀어서 다시 이완한 것은 다시 한 것만 쓰고, 판독이 버린 것은 뺀다."""
    import zn_chain as C
    import zn_funnel as F
    out, again = {}, {k.split()[1] for k in rec["민_것"]}
    for w in works:
        for job in sorted(x for x in os.listdir(w) if x.startswith(n + "__")):
            tag, kind = job[len(n) + 2:].rsplit("_", 1)
            if kind != ("po" if tag in again else "opt") or any(f"{k} {tag}" in rec["버린_것"] for k in ("opt", "po", "fq", "pf")):
                continue
            f, r = os.path.join(w, job, job), json.load(open(os.path.join(w, job, "receipt.json"), encoding="utf-8"))
            p = F.parse_any(open(f + ".out", encoding="utf-8", errors="replace").read())
            if r.get("state") != "done" or not C.whole(f, r.get("out_sha256")) or not (p["normal"] and p["converged"] and p["E"] is not None):
                raise Refuse(f"{job}: 끝난 이완이 아니거나, 출력 · 구조가 영수증이나 올린 지문과 다르다")
            if tag in out:
                raise Refuse(f"{job}: 폴더 둘에 있다")
            out[tag] = (p["E"], F.read_xyz(f + "_final.xyz"), job, r["out_sha256"])
    return out


def chosen(name, reading, d, chain, repo=Q.REPO):
    """판독 하나가 이 세트에서 고른 구조를 받아도 되는가 → (세트의 봉인, 기록의 지문, 받을 종). 3 단계의 것은 확정 기록이어야 하고, 2 단계의 세트마다의 판독은 사슬 길이의 확정 기록이 고른 것과 같아야 한다."""
    import zn_bind as B
    import zn_rank as K
    seal = Q.seal_of(name, repo)
    if "확정" in d or "무효" in d:
        kind = (d.get("확정") or {}).get("무엇")
        d = Q.accept(reading, kind if kind in (B.KIND, K.KIND) else K.KIND, repo, d)
        if d["세트"] != name or d["봉인"] != seal:
            raise Refuse(f"{name}: 이 판독은 다른 세트의 것이다 ({d['세트']})")
        if d["확정"]["받은_판독"].get(os.path.basename(chain[0])) != chain[2]:
            raise Refuse(f"{name}: 지금 준 사슬 길이의 기록에서 나온 판독이 아니다 — 같은 파일을 준다")
        return seal, d["확정"]["지문"], {r["종"] for r in d["종"]}
    if "species" not in d:
        raise Refuse(f"{name}: 확정 기록이 아니다 — 개정 10 의 도구로 다시 읽는다")
    of, take = {n for _, *ns in GROUPS.values() for n in ns}, set()
    for r in d["species"]:
        c = chain[1]["고른_구조"].get(r["종"])
        if r["종"] not in of or not c or c["고른_세트"] != name:                              # 다른 세트에서 고른 종은 여기서 받지 않는다
            continue
        take.add(r["종"])
        if c["봉인"] != seal or any(c[k] != r["답"][k] for k in ("이름표", "잡")) or any(not Q.real(r["답"][k]) or abs(c[k] - r["답"][k]) > Q.SAME for k in "EG"):
            raise Refuse(f"{name} · {r['종']}: 사슬 길이의 확정 기록이 고른 구조와 다르다")
    return seal, chain[1]["확정"]["지문"], take


def pick(dest, parts, only=None, chain=None, repo=Q.REPO, early=False):
    """앞 단계의 판독과 푼 폴더 → dest/<토막>.xyz (자유 에너지가 가장 낮은 배좌 = 대표) · <토막>__<배열·이름표>.xyz (그 곁의 배좌) · PICK.json. 겹친 구조는 하나로 친다. chain = 사슬 길이의 확정 기록 (파일).
    early = 사슬 길이가 굳기 전에 셈만 먼저 하려는 것 — 사슬 길이와 상관없는 토막만. 판독은 이 폴더를 받지 않는다: 굳은 뒤에 다시 모으고, 셈한 폴더 넷 (main · iso · hybrid · cube) 만 옮긴다."""
    import zn_chain as C
    import zn_search as S
    from zn_starts import xyz_text
    of, got, want = {n: g for g, (_, *ns) in GROUPS.items() for n in ns}, {}, list(only or GROUPS)
    if set(want) - set(GROUPS):
        raise Refuse(f"모르는 토막: {sorted(set(want) - set(GROUPS))}")
    if os.path.exists(dest):
        raise Refuse(f"{dest} 가 이미 있다 — 새 폴더에 모은다")
    if not chain:
        raise Refuse("사슬 길이의 확정 기록이 있어야 한다 (--chain)")
    ch, from_ = (chain, Q.accept(chain, C.KIND, repo), Q.sha(chain)), {"사슬_길이": Q.sha(chain), "세트": {}, "판독": {}}
    if early and set(want) - {"pvdf", "cell"}:
        raise Refuse("먼저 모을 수 있는 것은 사슬 길이와 상관없는 pvdf 와 cell 뿐이다")
    if not early and not ch[1]["말"].startswith(FIXED):                                   # 등록 1 절: 사슬 길이가 4 로 늘면 그 길이로 한다
        raise Refuse(f"사슬 길이가 아직 굳지 않았다 — {ch[1]['말'].split(' — ')[0]}")
    for part in parts:
        name, reading, works = part.split("=", 2)
        works, d = works.split(","), json.load(open(reading, encoding="utf-8"))
        if name in from_["세트"]:
            raise Refuse(f"{name}: 같은 세트를 두 번 줬다")
        from_["세트"][name], from_["판독"][name], mine = chosen(name, reading, d, ch, repo)
        for r in d.get("species") or d["종"]:
            n = r["종"]
            if of.get(n) not in want or n not in mine or not any(x.startswith(n + "__") and x.endswith("_opt") for w in works for x in os.listdir(w)):      # 받은 종은 그것을 이완한 세트에서 온다
                continue
            if n in got:
                raise Refuse(f"{n}: 세트 둘에서 이완했다")
            if r["남은_잡"] or not r.get("답"):
                raise Refuse(f"{n}: 아직 안 끝났거나 쓸 구조가 없다")
            got[n] = (r["답"], relaxed(n, works, r), name)
    late = [n for g in want for n in GROUPS[g][1:] if n not in got]
    if late:
        raise Refuse("덜 모였다: " + " · ".join(late))
    doc, text = {}, {}
    for g in want:
        q, *ns = GROUPS[g]
        L = sorted(((E, n, tag, a, job, h) for n in ns for tag, (E, a, job, h) in got[n][1].items()), key=lambda x: x[:3])
        if len({tuple(sorted(e for e, _ in x[3])) for x in L}) != 1:
            raise Refuse(f"{g}: 배좌마다 원소의 수가 다르다")
        n0 = min(ns, key=lambda n: got[n][0]["G"])
        first = [x for x in L if x[1:3] == (n0, got[n0][0]["이름표"])]
        if len(first) != 1:
            raise Refuse(f"{g}: 답의 구조 ({n0} {got[n0][0]['이름표']}) 가 이완 목록에 없다")
        if not Q.real(got[n0][0]["E"]) or abs(first[0][0] - got[n0][0]["E"]) > OPT:           # 이름표가 같아도 다른 이완일 수 있다
            raise Refuse(f"{g}: 답의 에너지가 그 이완의 것과 다르다 ({n0} {got[n0][0]['이름표']})")
        keep = first[:]
        for x in L:
            if (x[0] - L[0][0]) * HARTREE <= WITHIN and not any(S.same((x[0], x[3]), (y[0], y[3])) for y in keep):
                keep.append(x)
        doc[g] = {"전하": q, "이완이_끝난_구조": len(L), "배좌": {}}
        for x in keep:
            nm = g if x is first[0] else f"{g}__{x[1][4:6] + '_' if len(ns) > 1 else ''}{x[2]}"
            text[nm] = xyz_text(x[3], f"{x[1]} {x[4]} {got[x[1]][2]} ORCA 6.1.1 r2SCAN-3c smd")
            doc[g]["배좌"][nm] = {"종": x[1], "잡": x[4], "세트": got[x[1]][2], "출력_sha256": x[5], "파일_sha256": hashlib.sha256(text[nm].encode()).hexdigest(), "최저에서_eV": round((x[0] - L[0][0]) * HARTREE, 4)}
    os.makedirs(dest)
    for nm, b in text.items():
        open(os.path.join(dest, nm + ".xyz"), "w", encoding="utf-8").write(b)
    json.dump({"schema": "zn_esp_pick/v2", "규칙": Q.RULE, "받은_것": from_, **({"먼저_모음": True} if early else {}), "_설명": f"겉면의 퍼텐셜을 셈할 배좌 — 이완이 끝난 구조 가운데 물속 전자 에너지가 가장 낮은 것에서 {WITHIN:g} eV 안의 서로 다른 것 전부. 꼬리 없는 이름이 자유 에너지가 가장 낮은 대표다.", "토막": doc},
              open(os.path.join(dest, "PICK.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return doc


def needs(g, n, d):
    """배좌 하나에 셈할 것 — 중성 토막의 대표는 0.002 의 면까지, 순서를 물을 수 있는 두 토막 (ASK) 의 대표는 혼성 범함수까지. 셀룰로스의 혼성 값은 어느 말에도 안 쓰이고, 그 하나에 12 GB 의 중간 파일이 든다."""
    return ["main"] if n != g or d["전하"] else ["main", "iso"] + ["hybrid"] * (g in {x for x, _ in ASK})


def cube(f, m, lo, h, F, what):
    """Gaussian cube (ASCII · bohr · a.u.) — VESTA 와 VMD 가 읽는 꼴."""
    n = F.shape
    L = [f"{what} | zn_esp.py", "grid in bohr, values in atomic units", f"{len(m.atom_charges()):5d}" + "".join(f"{v:12.6f}" for v in lo)]
    L += [f"{n[i]:5d}" + "".join(f"{h if i == j else 0:12.6f}" for j in range(3)) for i in range(3)]
    L += [f"{int(round(z)):5d}{z:12.6f}" + "".join(f"{v:12.6f}" for v in r) for z, r in zip(m.atom_charges(), m.atom_coords())]
    with open(f, "w", encoding="ascii") as o:
        o.write("\n".join(L) + "\n")
        for row in F.reshape(-1, n[2]):
            o.write("\n".join("".join(f"{v:12.4E}" for v in row[k:k + 6]) for k in range(0, n[2], 6)) + "\n")


def cubes(folder, n, m, D, h=0.4, pad=5.0):
    """대표 배좌의 밀도와 퍼텐셜을 cube 둘로 — 등치면을 다른 프로그램에서 다시 그릴 때 쓴다."""
    R = m.atom_coords()
    lo = R.min(0) - pad
    k = np.ceil((R.max(0) + pad - lo) / h).astype(int) + 1
    G = lo + h * np.stack(np.meshgrid(*[np.arange(v) for v in k], indexing="ij"), -1).reshape(-1, 3)
    pot = fitted(m, D)
    os.makedirs(folder, exist_ok=True)
    cube(os.path.join(folder, n + "_density.cube"), m, lo, h, rho_at(m, D, G).reshape(k), f"{n} electron density, r2SCAN/def2-mTZVPP, no solvent")
    cube(os.path.join(folder, n + "_potential.cube"), m, lo, h, np.concatenate([pot(G[i:i + 20000]) for i in range(0, len(G), 20000)]).reshape(k), f"{n} electrostatic potential, r2SCAN/def2-mTZVPP, no solvent")


def run(dest, stop=None, h=0.3, say=print):
    """모은 배좌를 차례로 셈한다 — 있는 것은 건너뛴다. 등치면 둘은 밀도 하나로 낸다. 값은 찍지 않는다. 다 했으면 True."""
    t0 = time.time()
    for g, d in json.load(open(os.path.join(dest, "PICK.json"), encoding="utf-8"))["토막"].items():
        for n, s in d["배좌"].items():
            f, dens = os.path.join(dest, n + ".xyz"), {}
            if sha(f) != s["파일_sha256"]:
                raise Refuse(f"{n}: 구조 파일이 PICK.json 과 다르다")
            E, X = read_xyz(f)
            for k in needs(g, n, d):
                if os.path.exists(os.path.join(dest, k, n + ".json")):
                    continue
                if stop is not None and time.time() - t0 > stop:
                    say("정해 둔 시간이 됐다 — 다시 부르면 남은 것만 한다")
                    return False
                t1, (xc, basis, iso) = time.time(), HOW[k]
                if (xc, basis) not in dens:
                    dens = {(xc, basis): density(E, X, d["전하"], xc, basis)}
                if k == "main" and n == g:                 # 기록 (.json) 보다 먼저 — 끊기면 이 배좌를 다시 한다
                    cubes(os.path.join(dest, "cube"), n, *dens[xc, basis][:2])
                save(os.path.join(dest, k), n, E, X, d["전하"], h, iso, xc, basis, dens[xc, basis], s["파일_sha256"])
                say(f"  {n} · {k}: 끝 ({(time.time() - t1) / 60:.1f} 분)", flush=True)
    return True


def picked(dests, repo=Q.REPO):
    """모은 폴더들의 PICK.json → [(폴더, 그 기록)] — 개정 10 으로 모은 것이고, 모두 같은 사슬 길이의 기록에서 왔고, 세트의 봉인이 저장소의 것과 같아야 한다."""
    P = [(q, json.load(open(os.path.join(q, "PICK.json"), encoding="utf-8"))) for q in dests]
    if any(p.get("schema") != "zn_esp_pick/v2" or p.get("규칙") != Q.RULE for _, p in P):
        raise Refuse("개정 10 으로 모은 폴더가 아니다 — 새 폴더에 다시 모은다")
    if any("먼저_모음" in p for _, p in P):
        raise Refuse("사슬 길이가 굳기 전에 먼저 모은 폴더가 있다 — 다시 모으고, 셈한 것 (main · iso · hybrid · cube) 만 옮긴다")
    if len({p["받은_것"]["사슬_길이"] for _, p in P}) != 1:
        raise Refuse("폴더마다 다른 사슬 길이의 기록에서 모았다")
    for _, p in P:
        for n, h in p["받은_것"]["세트"].items():
            if not os.path.exists(os.path.join(repo, "db/inputs", n, "SHA256SUMS")) or Q.seal_of(n, repo) != h:
                raise Refuse(f"{n}: 모을 때의 봉인이 저장소의 것과 다르다")
    return P


def seals(P):
    return {n: h for _, p in P for n, h in p["받은_것"]["세트"].items()}


def gather(dests, repo=Q.REPO):
    """모은 폴더의 기록 → 판독 (표 셋 · 순서를 말해도 되나 · 배좌마다의 값). 덜 셈했거나 설정이나 구조가 다르면 거부한다."""
    recs, who, P = {k: {} for k in HOW}, {}, picked(dests, repo)
    for q, p in P:
        for g, d in p["토막"].items():
            if g in who:
                raise Refuse(f"{g} 이 폴더 둘에 있다")
            who[g] = d
            for n, s in d["배좌"].items():
                if sha(os.path.join(q, n + ".xyz")) != s["파일_sha256"]:
                    raise Refuse(f"{n}: 구조 파일이 PICK.json 과 다르다")
                for k in needs(g, n, d):
                    f = os.path.join(q, k, n + ".json")
                    if not os.path.exists(f):
                        raise Refuse(f"아직 안 셈한 것이 있다: {n} · {k}")
                    r = json.load(open(f, encoding="utf-8"))
                    if (r["범함수"], r["기저"], r["등치면"]) != HOW[k] or (r["이름"], r["전하"]) != (n, d["전하"]):
                        raise Refuse(f"{n} · {k}: 다른 설정이나 다른 구조의 기록이다")
                    if r.get("구조_sha256") != s["파일_sha256"]:                             # 구조와 PICK.json 을 함께 바꾸고 예전 값을 남긴 것까지 본다
                        raise Refuse(f"{n} · {k}: 지금의 구조로 셈한 값이 아니다 — 그 기록을 지우고 다시 셈한다")
                    recs[k][n] = r
    T = {k: table(v) if v else {} for k, v in recs.items()}
    word, why = order(T, *ASK)
    spread = [[list(x) for x in v] for v in wide(T["main"], ASK)]
    each = {n: {"토막": n.split("__")[0], **{k: r[k] for k in ("등뼈", "쌍극자_D", "점", "맞춤의_어긋남_최대", "V_s,min", "V_s,max")}, "자리": {s: low_high(r, s) for s in r["자리"]}} for n, r in recs["main"].items()}
    return {"schema": "zn_esp_read/v2", "단위": "kcal/mol", "토막": who, "표": T["main"], "표_0.002": T["iso"], "표_혼성": T["hybrid"], "순서": {"말": word, "까닭": why}, "벌어진_것": spread[0], "크게_달라지는_자리": spread[1], "한_배좌에서만_본_자리": lone(T["main"]), "배좌": each,
            "받은_것": {"사슬_길이": P[0][1]["받은_것"]["사슬_길이"], "판독": {n: h for _, p in P for n, h in p["받은_것"]["판독"].items()}}}


def lone(T):
    """배좌 하나에서만 본 자리 — [[토막, 자리, 낮은 | 높은], …]. 이 자리의 값은 예로만 싣는다 (규칙 20)."""
    return [[g, s, k] for g, r in T.items() for s, d in r["자리"].items() for k, x in d.items() if x["보인_배좌"] < Q.SHAPES]


def keep(dests, to, repo=Q.REPO):
    """셈한 배좌의 구조를 한 폴더에 — 판독에 적힌 이름 그대로. 에너지는 없다."""
    who = gather(dests, repo)["토막"]
    if os.path.exists(to):
        raise Refuse(f"{to} 가 이미 있다 — 새 폴더에 쓴다")
    os.makedirs(to)
    for q in dests:
        for d in json.load(open(os.path.join(q, "PICK.json"), encoding="utf-8"))["토막"].values():
            for n in d["배좌"]:
                open(os.path.join(to, n + ".xyz"), "wb").write(open(os.path.join(q, n + ".xyz"), "rb").read())
    json.dump({"schema": "zn_relaxed/v1", "_설명": "겉면의 퍼텐셜을 셈한 배좌 (5 단계). 꼬리 없는 이름이 자유 에너지가 가장 낮은 대표다. 값은 여기 없다 — 판독 JSON 이 정본이다.", "종": {n: {"파일": n + ".xyz", **{k: s[k] for k in ("종", "잡", "세트", "파일_sha256")}} for d in who.values() for n, s in d["배좌"].items()}},
              open(os.path.join(to, "INDEX.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return sum(len(d["배좌"]) for d in who.values())


def toy(a=(-35.0, -38.0, -33.0), f=(-21.0, -28.0, -17.0), iso=(-38.0, -24.0), hybrid=(-36.0, -23.0), ion_top=-71.0, alone=False, hydroxyl=(-12.0, -13.0, -14.0), acid=(52.0, 53.0, 54.0), once=()):
    """시험용 판독 — 지어낸 값이다. a · f = PAA 의 C=O 쪽 · PVDF 의 F 쪽의 (대표, 낮은 끝, 높은 끝) · iso · hybrid = 확인 둘에서 (PAA, PVDF) · alone = PVDF 의 모양이 하나뿐 · once = 대표 배좌에서만 보인 자리들 (토막, 자리)."""
    def rec(n, q, low, high, bone=None):
        z = {s: {"min": [[v, 0]]} for s, v in low.items()}
        for s, v in high.items():
            z.setdefault(s, {})["max"] = [[v, 1]]
        return {"이름": n, "전하": q, "등뼈": bone, "V_s,min": min(low.values()), "V_s,max": max(high.values()), "자리": z}
    tail = ("", "__A2", "__B1")
    R = {f"pvdf{k}": rec("pvdf", 0, {"F: C–F": v}, {"H: C–H": 31.0 + i}, "TTTT" if i else "TGTG′") for i, (k, v) in enumerate(zip(tail[:1 if alone else 3], f))}
    R.update({f"paa_h{k}": rec("paa_h", 0, {"O: COOH, C=O": v, "O: COOH, O–H": hydroxyl[i]}, {"H: COOH, O–H": acid[i], "H: C–H": 22.0, "O: COOH, O–H": 3.0}) for i, (k, v) in enumerate(zip(tail, a))})
    R.update({f"cell{k}": rec("cell", 0, {"O: C–OH": v, "O: C–O–C": -30.0}, {"H: C–OH": 46.0 - i, "H: C–H": 20.0}) for i, (k, v) in enumerate(zip(tail, (-42.0, -47.0, -38.0)))})
    R.update({f"paa_m{k}": rec("paa_m", -1, {"O: COO⁻": v, "O: COOH, C=O": -95.0}, {"H: C–H": ion_top}) for k, v in zip(tail, (-160.0, -166.0, -158.0))})
    for g, s in once:
        for n in R:
            if n.startswith(g + "__") and s in R[n]["자리"]:
                gone = R[n]["자리"].pop(s); R[n]["자리"]["C: C"] = {**R[n]["자리"].get("C: C", {}), **gone}      # 같은 값이 이름 모를 탄소 쪽에서 나온 것으로 친다 (토막의 끝값은 그대로)
    T = {"main": table(R), **{k: table({"paa_h": rec("paa_h", 0, {"O: COOH, C=O": v[0]}, {"H: COOH, O–H": 52.0}), "pvdf": rec("pvdf", 0, {"F: C–F": v[1]}, {"H: C–H": 31.0}, "TGTG′"), **({"cell": rec("cell", 0, {"O: C–OH": -45.0}, {"H: C–OH": 47.0})} if k == "iso" else {})}) for k, v in (("iso", iso), ("hybrid", hybrid))}}
    word, why = order(T, *ASK)
    who = {g: {"전하": GROUPS[g][0], "이완이_끝난_구조": 8, "배좌": {n: {"종": GROUPS[g][1], "잡": f"{GROUPS[g][1]}__{(n.split('__') + ['A1'])[1]}_opt", "세트": "zn_step9_2099_01_01", "출력_sha256": "0" * 64, "파일_sha256": "0" * 64, "최저에서_eV": 0.03 * i} for i, n in enumerate(k for k in R if k.split("__")[0] == g)}} for g in GROUPS}
    return json.loads(json.dumps({"schema": "zn_esp_read/v2", "단위": "kcal/mol", "토막": who, "표": T["main"], "표_0.002": T["iso"], "표_혼성": T["hybrid"], "순서": {"말": word, "까닭": why}, "벌어진_것": wide(T["main"], ASK)[0], "크게_달라지는_자리": wide(T["main"], ASK)[1], "한_배좌에서만_본_자리": lone(T["main"]),
                                  "배좌": {n: {"토막": n.split("__")[0], **{k: r[k] for k in ("등뼈", "V_s,min", "V_s,max")}, "자리": {s: low_high(r, s) for s in r["자리"]}} for n, r in R.items()}}))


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


def turns(S_):
    """토막마다의 돌리기 — zn_draw.py 가 세우는 대로. {이름: 점 배열 → 화면 좌표}."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import zn_draw as W
    out = {}
    for n, s in S_.items():
        at = [(e, list(p)) for e, p in zip(s["E"].tolist(), s["X"])]
        A = np.linalg.lstsq(np.c_[s["X"], np.ones(len(at))], np.array([p for _, p in W.stand(at)]), rcond=None)[0]     # 세우는 돌리기를 겉면에도 똑같이
        view = W.VIEW.get(n) or W.best_view(at)
        R = np.array([W.turn(list(v), view) for v in np.eye(3)])
        out[n] = lambda Q, A=A, R=R: (np.c_[Q, np.ones(len(Q))] @ A) @ R
    return out


EN = {"pvdf": "PVDF", "paa_h": "PAA, –COOH form", "cell": "Cellulose", "paa_m": "PAA, –COO⁻ form"}
BACK = np.diag([-1.0, 1.0, -1.0])                                                         # 세로축으로 반 바퀴 — 뒤에서 본 모습
num = lambda v: f"{v:+.0f}".replace("-", "−")                                              # noqa: E731


def spots(s, turn):
    """겉면에서 가장 음인 점과 가장 양인 점 → [(값, 앞 (0) · 뒤 (1), 화면 좌표)]. 어느 쪽에서도 다른 겉면에 가리면 None 자리."""
    out = []
    for i in (int(s["V"].argmin()), int(s["V"].argmax())):
        seen = []
        for k, M in enumerate((np.eye(3), BACK)):
            P = turn(s["P"]) @ M
            q, p = P[s["T"]], P[i]
            a, b, c = q[:, 0, :2] - p[:2], q[:, 1, :2] - p[:2], q[:, 2, :2] - p[:2]
            x = lambda u, v: u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]      # noqa: E731
            w = np.stack([x(b, c), x(c, a), x(a, b)], 1)
            on = ((w >= 0).all(1) | (w <= 0).all(1)) & (np.abs(w.sum(1)) > 1e-12)      # 화면에서 이 점을 덮는 삼각형 (변 위 · 꼭짓점 위도)
            z = (w[on] * q[on][:, :, 2]).sum(1) / w[on].sum(1)
            seen.append((max((z - p[2]).max(initial=0.0), 0.0), k, p[:2]))      # 앞을 가린 겉면까지의 거리 (0 = 안 가린다)
        d, k, p = min(seen, key=lambda v: (round(v[0], 1), v[1]))
        out.append((float(s["V"][i]), k, p) if d < 0.3 else (float(s["V"][i]), None, None))
    return out


def view(ax, s, turn, k, lim, cm, box, marks=(), dots=()):
    """토막 하나의 한쪽 면 — 겉면 · 뼈대 · 이름표 · 극값의 점."""
    M = BACK if k else np.eye(3)
    picture(ax, s, lambda Q: turn(Q) @ M, lim, cm)
    for i, word, x, y in marks:
        ax.annotate(word, (turn(s["X"][int(i)][None])[0] @ M)[:2], (x, y), fontsize=9, color="#1f2937", ha="center", va="center", zorder=5, arrowprops=dict(arrowstyle="-", color="#1f2937", lw=0.9, shrinkA=1, shrinkB=2.5))
    if dots:
        from matplotlib import patheffects as fx
        for v, side_, p in dots:
            if side_ == k:
                ax.scatter(*p, s=26, color="#7f1d1d" if v < 0 else "#1e3a8a", edgecolors="white", linewidths=1.1, zorder=6)
                left = p[0] > 0.72 * box[0]
                ax.annotate(num(v), p, (-6 if left else 6, 0), textcoords="offset points", ha="right" if left else "left", va="center", fontsize=9.5, fontweight="bold", color="#111827", zorder=7, path_effects=[fx.withStroke(linewidth=2.6, foreground="white")])
    ax.set_xlim(-box[0], box[0])
    ax.set_ylim(-box[1], box[1])
    ax.axis("off")


def colorbar(fig, lim, S_, cm, **k):
    """색 막대 — 겉면이 온통 음 (양) 이면 그쪽 절반만 · 눈금 밖의 값이 있으면 그쪽 끝을 뾰족하게."""
    import matplotlib.pyplot as plt
    one, big = side([s["V"] for s in S_]), max(np.abs(s["V"]).max() for s in S_)
    cb = fig.colorbar(plt.cm.ScalarMappable(cmap=cm, norm=plt.Normalize(-lim, lim)), orientation="horizontal", extend="neither" if big <= lim else "both" if not one else "min" if one < 0 else "max", **k)
    if one:
        cb.ax.set_xlim(*((-lim, 0) if one < 0 else (0, lim)))
    cb.set_ticks(np.linspace(-lim, 0, 5) if one < 0 else np.linspace(0, lim, 5) if one else np.linspace(-lim, lim, 5))
    cb.ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}".replace("-", "−"))
    cb.ax.tick_params(labelsize=8, color="#6b7280", labelcolor="#4b5563")
    cb.outline.set_visible(False)
    return cb


def maps(dests, out, marks=(), dpi=220):
    """페이지에 놓을 조각 — 토막마다 앞뒤 두 면을 위아래로 (<토막>.png) · 색 막대 (bar_0.png · bar_-1.png) 와, 모아 그린 300 dpi 두 장 (neutral.png · charged.png). 같은 전하끼리는 크기도 색 눈금도 같다. → {전하: 눈금}."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    at = {n: os.path.join(q, "main") for q in dests for n in json.load(open(os.path.join(q, "PICK.json"), encoding="utf-8"))["토막"]}
    if {m[0] for m in marks} - set(at):
        raise Refuse(f"줄을 그을 토막이 그림에 없다: {sorted({m[0] for m in marks} - set(at))}")
    os.makedirs(out, exist_ok=True)
    lims, cm = {}, plt.get_cmap("RdBu")
    for q, f in ((0, "neutral"), (-1, "charged")):
        names = [g for g in GROUPS if g in at and GROUPS[g][0] == q]
        if not names:
            continue
        S_ = {n: dict(np.load(os.path.join(at[n], n + ".npz"))) for n in names}
        if {(j["전하"], j["등치면"]) for j in (json.load(open(os.path.join(at[n], n + ".json"), encoding="utf-8")) for n in names)} != {(q, ISO)}:
            raise Refuse("전하나 등치면이 다른 기록이다")
        lim = 50.0 if q == 0 else math.ceil(max(np.abs(s["V"]).max() for s in S_.values()) / 20) * 20.0      # 중성은 등록한 눈금 · 전하가 있으면 그 토막의 끝까지
        turned = turns(S_)
        box = [max(np.abs(turned[n](S_[n]["P"])[:, k]).max() for n in names) * 1.03 for k in (0, 1)]
        dots = {n: spots(S_[n], turned[n]) for n in names}
        mine = {n: [m[1:] for m in marks if m[0] == n] for n in names}
        high = box[1] / box[0]
        for n in names:
            fig = plt.figure(figsize=(3.0, 6.0 * high))
            for k in (0, 1):
                view(fig.add_axes([0, 0.5 - k / 2, 1, 0.5]), S_[n], turned[n], k, lim, cm, box, () if k else mine[n], dots[n])
            fig.savefig(os.path.join(out, n + ".png"), dpi=dpi, facecolor="white")
            plt.close(fig)
        fig = plt.figure(figsize=(4.6, 0.62))
        colorbar(fig, lim, S_.values(), cm, cax=fig.add_axes([0.06, 0.72, 0.88, 0.2])).set_label(f"Electrostatic potential on the {ISO:g} e/bohr³ surface (kcal/mol)", fontsize=9, color="#1f2937")
        fig.savefig(os.path.join(out, f"bar_{q}.png"), dpi=dpi, facecolor="white")
        plt.close(fig)
        w, top, low, gap = 2.7, 0.3, 0.6 + 0.16 * (len(names) == 1) + 0.12, 0.06           # 인치 — 모아 그린 한 장
        W, H = max(w * len(names), 3.4), top + 2 * w * high + gap + low
        fig = plt.figure(figsize=(W, H))
        for i, n in enumerate(names):
            x0 = (W - w * len(names)) / 2 + i * w
            for k in (0, 1):
                view(fig.add_axes([x0 / W, (low + (1 - k) * (w * high + gap)) / H, w / W, w * high / H]), S_[n], turned[n], k, lim, cm, box, () if k else mine[n], dots[n])
            fig.text((x0 + w / 2) / W, 1 - 0.16 / H, EN[n], ha="center", va="center", fontsize=10, fontweight="bold", color="#1f2937")
        bw = min(4.2, W * 0.86)
        colorbar(fig, lim, S_.values(), cm, cax=fig.add_axes([(1 - bw / W) / 2, (low - 0.2) / H, bw / W, 0.13 / H])).set_label(f"Electrostatic potential on the{' ' if W > 5 else chr(10)}{ISO:g} e/bohr³ surface (kcal/mol)", fontsize=9, color="#1f2937")
        fig.savefig(os.path.join(out, f + ".png"), dpi=300, facecolor="white")
        plt.close(fig)
        lims[q] = lim
        for n in names:
            for v, k, _ in dots[n]:
                if k is None:
                    print(f"  ⚠ {n}: 극값 {'(가장 음인 곳)' if v < 0 else '(가장 양인 곳)'} 이 앞뒤 어느 쪽에서도 가려서 점을 못 찍었다")
    return lims


def readme(date, files):
    return f"""Electrostatic potential maps of the binder fragments ({date})

neutral.png   PVDF, PAA (-COOH form) and cellulose on one colour scale, 300 dpi. Top row: front. Bottom row: the same
              fragments turned by 180 degrees. Dots mark the most negative and the most positive point of each surface.
charged.png   PAA with one -COO- group, on its own colour scale, 300 dpi
cube/         electron density and electrostatic potential of the same four structures (Gaussian cube, atomic units)

Surface: electron density of 0.001 e/bohr^3. Red is negative (attracts cations), blue is positive (attracts anions).
Method: r2SCAN/def2-mTZVPP density without solvent (PySCF 2.15.1) at the structure relaxed in water (ORCA 6.1.1, r2SCAN-3c, SMD).
1 atomic unit of potential = 627.51 kcal/mol = 27.211 eV per unit charge.

To redraw a map in VESTA: open <name>_density.cube, then Edit > Edit Data > Volumetric Data, import <name>_potential.cube under
"Surface coloring", and set the isosurface level to 0.001. The colour range is under Properties > Isosurfaces (or Sections).
Do not put the two forms on one colour scale: the -COO- form carries a net charge of -1.
A deeper colour does not mean stronger binding.

Files: {files}
"""


def bundle(dests, pics, date, f):
    """따로 보내는 묶음 — 300 dpi 그림 두 장과 대표 배좌의 cube. 안의 시각을 고정해 다시 묶어도 같은 파일이 나온다."""
    put = [(os.path.join(pics, p), p) for p in ("neutral.png", "charged.png") if os.path.exists(os.path.join(pics, p))]
    for q in dests:
        for g in json.load(open(os.path.join(q, "PICK.json"), encoding="utf-8"))["토막"]:
            for e in ("density", "potential"):
                p = os.path.join(q, "cube", f"{g}_{e}.cube")
                if not os.path.exists(p):
                    raise Refuse(f"{g}: cube 가 없다")
                put.append((p, f"cube/{g}_{e}.cube"))
    if len(put) != 10:
        raise Refuse(f"그림 둘과 cube 여덟이 다 있어야 한다 (지금 {len(put)})")
    top = f"zn_esp_maps_{date.replace('-', '_')}/"
    with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n, b in [("README.txt", readme(date, len(put)).encode())] + [(n, open(p, "rb").read()) for p, n in put]:
            i = zipfile.ZipInfo(top + n, (*map(int, date.split("-")), 0, 0, 0))
            i.compress_type, i.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(i, b)
    return len(put)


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
    big = {n: max(abs(S_[n]["V"].min()), abs(S_[n]["V"].max())) for n in names}
    fig, axs = plt.subplots(1, len(names), figsize=(2.7 * len(names), 3.0), squeeze=False)
    cm = plt.get_cmap("RdBu")                           # 빨강 = 음 · 파랑 = 양
    turned = turns(S_)
    half = max(np.abs(turned[n](S_[n]["P"])[:, :2]).max() for n in names)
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
    r = lambda sp, si, lo, a, b, q=0, n=3: {sp: {"전하": q, "배좌": 3, "자리": {si: {"낮은": {"값": lo, "배좌_사이": [a, b], "보인_배좌": n}}}}}      # noqa: E731
    A, F_ = ("paa3rr_h", "O: COOH, C=O"), ("pvdf", "F: C–F")
    g3 = lambda **k: {n: {**r(*A, *k.get(n, (-35.0, -36.0, -33.0))), **r(*F_, *k.get(n + "_f", (-21.0, -28.0, -17.0)))} for n in ("main", "iso", "hybrid")}      # noqa: E731
    chk(order(g3(), A, F_) == ("paa3rr_h 쪽이 더 음이다", []) and order(g3(), F_, A) == ("paa3rr_h 쪽이 더 음이다", []), "순서: 넷이 다 맞으면 더 음인 쪽의 이름을 말한다 (묻는 차례와 상관없다)")
    no = lambda t, w: (lambda x: x[0] == "순서를 말하지 않는다" and len(x[1]) == 1 and w in x[1][0])(order(t, A, F_))      # noqa: E731
    chk(no(g3(main_f=(-21.0, -33.5, -17.0)), "겹친다") and no(g3(main=(-26.0, -36.0, -25.0), main_f=(-21.0, -24.0, -17.0)), "넘지 않는다") and no(g3(iso=(-20.0, -21.0, -19.0)), "0.002") and no(g3(hybrid=(-20.0, -21.0, -19.0)), "혼성"), "⛔음성: 배좌가 겹치거나 · 차가 5 이하거나 · 등치면이나 범함수를 바꿔 뒤집히면 말하지 않는다")
    few = lambda n_, m_, f_=(-21.0, -28.0, -17.0): {**g3(), "main": {**r(*A, -35.0, -36.0, -33.0, n=n_), **r(*F_, *f_, n=m_)}}      # noqa: E731
    chk(order(few(2, 2), A, F_) == ("paa3rr_h 쪽이 더 음이다", []) and all(order(few(*x_), A, F_) == order(few(*x_), F_, A) == ("순서를 말하지 않는다", [LONE]) for x_ in ((1, 3), (3, 1), (1, 1))) and order(few(3, 1, (-21.0, -34.0, -17.0)), A, F_)[1] == [LONE, "배좌의 범위가 겹친다"],
        "⛔음성: 두 자리가 저마다 배좌 둘 이상에서 보였을 때만 말한다 (규칙 20) · 다른 까닭이 있으면 함께 적는다")
    chk(all(refuses(lambda x_=x_: order(few(*x_), A, F_), "안 맞는다") for x_ in ((0, 3), (3, 4), (2.0, 3), (True, 3))) and Q.SHAPES == Q.ledger()["machine"]["esp_min_shapes"] == 2, "⛔음성: 보인 배좌의 수가 배좌의 수보다 많거나 수가 아니면 거부 · 둘이라는 문턱은 결정 원장의 것이다")
    said = show({"x": {"전하": 0, "배좌": 3, "V_s,min": {"값": -20.0}, "V_s,max": {"값": 30.0}, "자리": {"F: C–F": {"낮은": {"값": -20.0, "배좌_사이": [-26.0, -18.0], "보인_배좌": 2}}, "C: C": {"높은": {"값": None, "배좌_사이": [9.0, 9.0], "보인_배좌": 1}}}}})
    chk("(배좌 2 · -26.0 … -18.0)" in said[1] and "높은 쪽 — (예 — 배좌 하나에서만 +9.0)" in said[2], "화면: 배좌 하나에서만 본 자리는 범위가 아니라 예라고 적는다")
    two = g3()
    two.pop("hybrid")
    chk(order(two, A, F_)[0] == "값이 다 있지 않다" and order({k: {**t, **r(*F_, -21.0, -28.0, -17.0, q=-1)} for k, t in g3().items()}, A, F_) == ("순서를 말하지 않는다", ["전하가 다르다"]), "⛔음성: 표가 셋이 아니거나 전하가 다르면 말하지 않는다")
    same = (-25.0, -26.0, -24.0); nan = float("nan")
    chk(all(no(g3(**{k_: same, k_ + "_f": same}), w_) and no(g3(main=(-21.0, -28.0, -17.0), main_f=(-35.0, -36.0, -33.0), **{o_: x_ for y_, z_ in (("iso", "hybrid"), ("hybrid", "iso")) if y_ == k_ for o_, x_ in ((k_, same), (k_ + "_f", same), (z_, (-21.0, -28.0, -17.0)), (z_ + "_f", (-35.0, -36.0, -33.0)))}), w_)
            for k_, w_ in (("iso", "0.002"), ("hybrid", "혼성"))), "⛔음성: 확인 표에서 두 자리가 똑같은 값이면 어느 쪽이 이겼든 말하지 않는다 (뒤쪽이 이기면 지나가던 것)")
    chk(all(refuses(lambda k_=k_, x_=x_: order(g3(**{k_: x_}), A, F_), "수가 아닌") for k_ in ("main", "iso", "hybrid", "main_f", "iso_f", "hybrid_f") for x_ in ((nan, -36.0, -33.0), (-35.0, nan, -33.0), (-35.0, -36.0, float("inf")))), "⛔음성: 견주는 값이 수가 아니면 거부")
    r2 = lambda lo, hi: {"전하": 0, "V_s,min": lo, "V_s,max": hi, "자리": {"F: C–F": {"min": [[-20.0, 0]]}}}      # noqa: E731
    chk(all(refuses(lambda x_=x_: table({"x": x_}), "수가 아닌") for x_ in (r2(nan, 1.0), r2(-1.0, float("inf")), r2(True, 1.0), {**r2(-1.0, 1.0), "자리": {"F: C–F": {"min": [[-20.0, 0], [nan, 1]]}}})) and table({"x": r2(-20.0, 1.0)})["x"]["배좌"] == 1, "⛔음성: 표를 만들 때 수가 아닌 퍼텐셜이 있으면 거부")
    w1 = lambda sp, si, low, high, a_, b_, q_=0: {sp: {**r(sp, si, low, low, high, q=q_)[sp], "V_s,min": {"값": low, "배좌_사이": list(a_)}, "V_s,max": {"값": 30.0, "배좌_사이": list(b_)}}}      # noqa: E731
    chk(wide({**w1(*F_, -38.0, -17.0, (-38.0, -30.0), (30.0, 33.0)), **w1(*A, -40.0, -21.0, (-40.0, -35.0), (30.0, 33.0))}, (F_,)) == ([("pvdf", "F: C–F", 21.0)], []), "멈춤: 견주는 자리의 배좌 사이가 20 을 넘으면 짚는다")
    chk(wide(w1(*A, -40.0, -25.0, (-40.04, -20.0), (20.0, 40.0)))[0] == [("paa3rr_h", "가장 음인 곳", 20.04)] and wide(w1(*A, -40.0, -25.0, (-40.0, -20.0), (20.05, 40.05))) == ([], []), "멈춤: 20.04 는 넘은 것이고 20.00 은 넘은 것이 아니다 (반올림해서 견주지 않는다)")
    chk(wide({**w1(*F_, -38.0, -17.0, (-38.0, -30.0), (30.0, 33.0)), **w1(*A, -40.0, -21.0, (-41.0, -20.9), (20.0, 41.0))}) == ([("paa3rr_h", "가장 음인 곳", 20.1), ("paa3rr_h", "가장 양인 곳", 21.0)], [("pvdf", "F: C–F", 21.0)]), "멈춤: 토막의 가장 음인 곳과 가장 양인 곳은 늘 본다 · 견주지 않는 자리는 적기만 한다")
    chk(wide(w1(*A, -40.0, -25.0, (-40.0, -25.0), (-90.0, -60.0), -1)) == ([], []), "멈춤: 전하를 띤 토막의 가장 양인 곳은 페이지에 값을 안 적으므로 보지 않는다")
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
    # 모으기 · 돌리기 · 판독 (가짜 이완 잡 · 가짜 밀도)
    import zn_funnel as F
    with tempfile.TemporaryDirectory() as tmp:
        keepers = F.parse_any, globals()["density"], globals()["rho_at"], globals()["pot_at"], globals()["fitted"]
        F.parse_any = json.loads                                             # 가짜 출력은 JSON 한 줄이다
        base = {"paa": [w.split() for w in AA.strip().split("\n")[2:]], "pvdf": [["C", 0, 0, 0], ["C", 1.52, 0, 0], ["F", 2.05, 1.25, 0], ["F", 2.05, -0.62, 1.08], ["H", 1.90, -0.60, -0.92], ["H", -0.4, 1.02, 0], ["H", -0.4, -0.51, 0.88], ["H", -0.4, -0.51, -0.88]],
                "cell": [["C", 0, 0, 0], ["O", 1.42, 0, 0], ["H", 1.75, 0.91, 0], ["H", -0.4, 1.02, 0], ["H", -0.4, -0.51, 0.88], ["H", -0.4, -0.51, -0.88]]}
        base["ion"] = base["paa"][:-1]
        w1 = os.path.join(tmp, "w1")

        def job(n, tag, e, kind="opt", stretch=0.0, what=None, w=w1, **k):
            d = os.path.join(w, f"{n}__{tag}_{kind}")
            os.makedirs(d, exist_ok=True)
            f_ = os.path.join(d, os.path.basename(d))
            at = [[a_[0], *(float(v) * (1 + stretch) for v in a_[1:])] for a_ in base[what or ("ion" if n.endswith("_m") else "paa" if n.startswith("paa") else n)]]
            open(f_ + ".out", "w").write(json.dumps({"normal": True, "converged": True, "E": e, **k}))
            open(f_ + "_final.xyz", "w").write(f"{len(at)}\nx\n" + "".join("%s %.6f %.6f %.6f\n" % tuple(a_) for a_ in at))
            json.dump({"state": "done", "out_sha256": sha(f_ + ".out")}, open(os.path.join(d, "receipt.json"), "w"))
        eV = 1 / HARTREE
        job("paa3rr_h", "A1", -10.0), job("paa3rr_h", "A2", -10.0 + 0.04 * eV, stretch=0.05), job("paa3rr_h", "B1", -10.0 + 1e-6, stretch=0.001), job("paa3rr_h", "B2", -10.0 + 0.13 * eV, stretch=0.09), job("paa3rr_h", "A3", -10.4, stretch=0.2)
        job("paa3mm_h", "A1", -10.0 + 0.06 * eV, stretch=0.12), job("paa3mm_h", "A2", -10.0 - 0.02 * eV, stretch=0.15), job("paa3mm_h", "A2", -10.0 + 0.03 * eV, kind="po", stretch=0.16)
        for n_i in ("paa3rr_m", "paa3mm_m", "pvdf", "cell"):
            job(n_i, "A1", -20.0)
        E0 = {"paa3rr_h": {"A2": -10.0 + 0.04 * eV, "R1": -10.0 + 0.04 * eV}, "paa3mm_h": {"A1": -10.0 + 0.06 * eV}}
        row = lambda n, tag, g_, drop=(), push=(), left=(): {"종": n, "답": {"이름표": tag, "잡": "fq", "E": E0.get(n, {}).get(tag, -20.0), "G": g_}, "민_것": {k_: "imag" for k_ in push}, "버린_것": {k_: "x" for k_ in drop}, "남은_잡": list(left)}      # noqa: E731
        one, two = os.path.join(tmp, "r1.json"), os.path.join(tmp, "r2.json")
        R1 = [row("paa3rr_h", "A2", -9.9, drop=["opt A3"]), row("paa3rr_m", "A1", -19.8), row("zn_paa3rr_m", "A1", -1.0)]
        R2 = [row("paa3mm_h", "A1", -9.8, push=["fq A2"]), row("paa3mm_m", "A1", -19.9), row("pvdf", "A1", -19.9), row("cell", "A1", -19.9), row("paa3rr_h", "R1", -9.9)]
        import zn_bind as B_
        import zn_chain as C_
        import zn_rank as K_
        s2, s3 = "zn_step2a_2026_12_24", "zn_step3b_2026_12_30"; seal2, seal3 = Q.seal_of(s2), Q.seal_of(s3); fc = os.path.join(tmp, "chain.json")
        chose = lambda R_, name_=s2, **k: {r_["종"]: {"고른_세트": name_, "봉인": Q.seal_of(name_), **{k_: r_["답"][k_] for k_ in ("이름표", "잡", "E", "G")}, **k.get(r_["종"], {})} for r_ in R_}      # noqa: E731
        chain_ = lambda f_=fc, say="사슬 3 으로 굳힌다 — x", kind=C_.KIND, pick_=None: (Q.dump(f_, Q.close({"말": say, "고른_구조": pick_ or chose(R1)}, kind, {s2: seal2})), f_)[1]      # noqa: E731
        third = lambda R_, kind=K_.KIND, name_=s3, ch_=fc, **k: Q.dump(two, Q.close({"세트": name_, "봉인": Q.seal_of(name_), "종": R_, **k}, kind, {name_: Q.seal_of(name_), s2: seal2}, [ch_]))      # noqa: E731
        json.dump({"species": R1}, open(one, "w")), chain_(), third(R2)
        w2 = os.path.join(tmp, "w2")
        os.makedirs(w2)
        for d_ in os.listdir(w1):                                            # 둘째 세트의 것은 다른 폴더에
            if d_.startswith(("paa3mm", "pvdf", "cell")):
                os.rename(os.path.join(w1, d_), os.path.join(w2, d_))
        P_ = [f"{s2}={one}={w1}", f"{s3}={two}={w2}"]
        d1 = os.path.join(tmp, "p1")
        got = pick(d1, P_, chain=fc)
        doc1 = json.load(open(os.path.join(d1, "PICK.json"), encoding="utf-8"))
        chk(doc1["규칙"] == Q.RULE and doc1["받은_것"] == {"사슬_길이": Q.sha(fc), "세트": {s2: seal2, s3: seal3}, "판독": {s2: json.load(open(fc))["확정"]["지문"], s3: json.load(open(two))["확정"]["지문"]}}, "모으기: 어느 기록에서 받았는지 (세트의 봉인 · 기록의 지문) 를 함께 적는다")
        chk(list(got["paa_h"]["배좌"]) == ["paa_h", "paa_h__rr_A1", "paa_h__mm_A2", "paa_h__mm_A1"] and [v["잡"] for v in got["paa_h"]["배좌"].values()] == ["paa3rr_h__A2_opt", "paa3rr_h__A1_opt", "paa3mm_h__A2_po", "paa3mm_h__A1_opt"],
            "모으기: 이 토막은 배열 rr 의 A2 가 대표 · 배열 둘을 합쳐 최저에서 0.10 eV 안 · 겹친 것은 하나로 · 밀어서 다시 이완한 것은 다시 한 것만 · 판독이 버린 것은 안 쓴다")
        chk({g_: (d_["전하"], len(d_["배좌"])) for g_, d_ in got.items()} == {"pvdf": (0, 1), "paa_h": (0, 4), "cell": (0, 1), "paa_m": (-1, 1)} and all(sha(os.path.join(d1, n_i + ".xyz")) == s_["파일_sha256"] for d_ in got.values() for n_i, s_ in d_["배좌"].items()) and got["paa_m"]["배좌"]["paa_m"]["종"] == "paa3mm_m", "모으기: 토막마다의 전하와 배좌 수 · 구조의 지문 · 자유 에너지가 더 낮은 배열이 대표다")
        d2 = os.path.join(tmp, "p2")
        pk = lambda *a_, chain=fc: pick(*a_, chain=chain)      # noqa: E731
        s5 = "zn_step2d_2026_12_28"
        three = os.path.join(tmp, "r3.json"); third(R2, name_="zn_step3a_2026_12_28"); os.rename(two, three); third(R2)
        chk(refuses(lambda: pk(d1, P_), "이미 있다") and refuses(lambda: pk(d2, P_[:1]), "덜 모였다") and refuses(lambda: pk(d2, [P_[1], f"zn_step3a_2026_12_28={three}={w2}"], ["pvdf"]), "세트 둘") and refuses(lambda: pk(d2, P_[:1] * 2), "두 번 줬다") and refuses(lambda: pk(d2, P_, ["x"]), "모르는 토막"), "⛔음성: 있는 폴더 · 빠진 종 · 세트 둘에서 이완한 종 · 두 번 준 세트 · 모르는 토막이면 거부")
        third([dict(x, 남은_잡=["B1 이완"]) if x["종"] == "cell" else x for x in R2])
        chk(refuses(lambda: pk(d2, P_), "아직 안 끝났거나"), "⛔음성: 안 끝난 종이 있으면 거부")
        third([dict(x, 답={**x["답"], "이름표": "A9", "G": -30.0}) if x["종"] == "cell" else x for x in R2])
        chk(refuses(lambda: pk(d2, P_), "이완 목록에 없다"), "⛔음성: 답의 구조가 이완한 것 가운데 없으면 거부")
        third([dict(x, 답={**x["답"], "E": -20.0 + 3e-5}) if x["종"] == "cell" else x for x in R2]); r1_ = refuses(lambda: pk(d2, P_), "그 이완의 것과 다르다"); third([dict(x, 답={**x["답"], "E": -20.0 + 5e-6}) if x["종"] == "cell" else x for x in R2]); r3_ = len(pk(os.path.join(tmp, "p0"), P_)) == 4
        third([dict(x, 답={**x["답"], "E": float("nan")}) if x["종"] == "cell" else x for x in R2]); r2_ = refuses(lambda: pk(d2, P_), "그 이완의 것과 다르다")
        chk(r1_ and r2_ and r3_, "⛔음성: 이름표가 같아도 판독이 적은 에너지가 그 이완의 것과 다르면 거부 (규칙 4)")
        third(R2); other = os.path.join(tmp, "c2.json"); away = chain_(other, pick_={**chose(R1), **chose([R1[0]], s5)})
        third(R2, ch_=away); r1_ = refuses(lambda: pk(d2, P_, chain=away), "덜 모였다: paa3rr_h"); third(R2)
        chk(r1_, "⛔음성: 사슬 길이의 판독이 다른 세트에서 고른 종은, 이 세트에 이완한 것이 있어도 받지 않는다")
        no_ = [refuses(lambda: pick(d2, P_), "--chain"), refuses(lambda: pk(d2, P_, chain=chain_(other, "사슬 4 를 더한다 — x")), "굳지 않았다"), refuses(lambda: pk(d2, P_, chain=chain_(other, kind=K_.KIND)), "다른 규칙이나"), refuses(lambda: pk(d2, P_, chain=chain_(other, "사슬 3 으로 굳힌다 — y")), "같은 파일을 준다"),
               *[refuses(lambda: pk(d2, P_[:1], ["paa_m"], chain=chain_(other, pick_=chose(R1, paa3rr_h={k_: v_}))), "고른 구조와 다르다") for k_, v_ in (("이름표", "A1"), ("잡", "pf"), ("E", -10.0), ("G", -9.8), ("봉인", "0" * 64))]]
        chk(all(no_), "⛔음성: 사슬 길이의 기록이 없거나 · 사슬 3 으로 굳지 않았거나 · 다른 판독이거나 · 3 단계의 판독이 다른 사슬 기록에서 나왔거나 · 고른 구조가 이름표 · 잡 · E · G · 봉인 가운데 하나라도 다르면 받지 않는다")
        json.dump({"종": R2}, open(two, "w")); r1_ = refuses(lambda: pk(d2, P_), "확정 기록이 아니다")
        third(R2, name_="zn_step3a_2026_12_28"); r2_ = refuses(lambda: pk(d2, P_), "다른 세트의 것"); third(R2, kind="6 단계 — 다른 것"); r3_ = refuses(lambda: pk(d2, P_), "다른 규칙이나")
        third(R2); x_ = json.load(open(two, encoding="utf-8")); x_["종"][0]["답"]["G"] = -30.0; json.dump(x_, open(two, "w")); r4_ = refuses(lambda: pk(d2, P_), "지문이 다르다")
        third(R2, kind=B_.KIND); r5_ = list(pk(os.path.join(tmp, "p3"), P_)) == list(GROUPS); third(R2)
        chk(r1_ and r2_ and r3_ and r4_ and r5_, "⛔음성: 3 단계의 것은 확정 기록만 받는다 (앞부분과 나머지 둘 다) · 다른 세트 · 다른 단계 · 확정한 뒤에 바뀐 기록은 거부")
        o_ = os.path.join(w2, "cell__A1_opt", "cell__A1_opt.out")
        was = open(o_).read()
        open(o_, "w").write(was + " ")
        chk(refuses(lambda: pk(d2, P_), "지문과 다르다") and not os.path.exists(d2), "⛔음성: 출력이 영수증의 지문과 다르면 거부하고 아무것도 안 남긴다")
        open(o_, "w").write(was)
        chk(list(pk(d2, P_, ["paa_m", "pvdf"])) == ["paa_m", "pvdf"], "모으기: 준비된 토막만 먼저 모을 수 있다")
        # 가짜 밀도 — 원자마다의 구름과 점전하
        calls = []

        class Mol:
            def __init__(s_, E_, X_):
                s_.R, s_.Z = np.array(X_) / BOHR, np.array([ZNUM[e_] for e_ in E_], float)
                s_.c = np.array([{"O": -0.4, "F": -0.2, "H": 0.1}.get(e_, 0.05) for e_ in E_])
            atom_coords, atom_charges = lambda s_: s_.R, lambda s_: s_.Z

        def den(E_, X_, q_, xc="r2scan", basis="def2-mtzvpp", grid=4):
            calls.append(xc)
            return Mol(E_, X_), {"r2scan": 1.0, "wb97x_v": 1.1}[xc], 1.0
        cut = lambda P__: np.array_split(P__, len(P__) // 20000 + 1)      # noqa: E731
        pot = lambda m_, D_, P__, k=0: np.concatenate([(D_ * m_.c / np.linalg.norm(p_[:, None] - m_.R[None], axis=-1)).sum(1) for p_ in cut(P__)])      # noqa: E731
        globals().update(density=den, pot_at=pot, fitted=lambda m_, D_: lambda P__: pot(m_, D_, P__), rho_at=lambda m_, D_, P__: np.concatenate([(1e-3 * np.exp(-1.9 * (np.linalg.norm(p_[:, None] - m_.R[None], axis=-1) - 3.4))).sum(1) for p_ in cut(P__)]))
        try:
            hush = lambda *a_, **k_: None      # noqa: E731
            chk(run(d1, stop=0, h=0.6, say=hush) is False and not calls, "돌리기: 정해 둔 시간이 지났으면 새 셈을 시작하지 않는다")
            chk(refuses(lambda: gather([d1]), "아직 안 셈한"), "⛔음성: 덜 셈했으면 읽지 않는다")
            chk(run(d1, h=0.6, say=hush) is True and calls.count("r2scan") == 7 and calls.count("wb97x_v") == 2 and not os.path.exists(os.path.join(d1, "hybrid", "cell.json")) and sorted(os.listdir(os.path.join(d1, "iso"))) == sorted(f"{g_}.{e_}" for g_ in ("pvdf", "paa_h", "cell") for e_ in ("json", "npz")) and not os.path.exists(os.path.join(d1, "hybrid", "paa_m.json")),
                "돌리기: 배좌마다 밀도 하나 (등치면 둘을 같은 밀도로) · 0.002 의 면은 중성 토막의 대표만 · 혼성은 그 가운데 견주는 두 토막만")
            n0 = len(calls)
            run(d1, h=0.6, say=hush)
            os.remove(os.path.join(d1, "iso", "cell.json"))
            run(d1, h=0.6, say=hush)
            chk(len(calls) == n0 + 1, "돌리기: 있는 것은 건너뛰고 빠진 것만 다시 한다")
            g_ = gather([d1])
            chk(set(g_["표"]) == set(GROUPS) and set(g_["표_0.002"]) == {"pvdf", "paa_h", "cell"} and set(g_["표_혼성"]) == {"pvdf", "paa_h"} and g_["표"]["paa_h"]["배좌"] == 4 and abs(g_["표_혼성"]["pvdf"]["V_s,min"]["값"] / g_["표"]["pvdf"]["V_s,min"]["값"] - 1.1) < 0.01 and g_["배좌"]["paa_h__mm_A1"]["토막"] == "paa_h" and g_["배좌"]["cell"]["맞춤의_어긋남_최대"] == 0,
                "판독: 표 셋이 저마다의 설정에서 온다 (혼성은 지어낸 밀도가 1.1 배) · 배좌마다의 값도 적는다")
            globals()["WIDE"] = 1e-6
            g_ = gather([d1])
            globals()["WIDE"] = 20.0
            chk({x_[0] for x_ in g_["벌어진_것"]} == {"paa_h"} and g_["크게_달라지는_자리"], "판독: 벌어진 폭은 배좌를 다 본 표에서 잰다 (확인 둘에는 대표 하나뿐이다)")
            chk(refuses(lambda: gather([d1, d2]), "폴더 둘에"), "⛔음성: 같은 토막이 폴더 둘에 있으면 읽지 않는다")
            js = os.path.join(d1, "iso", "pvdf.json")
            old = open(js, encoding="utf-8").read()
            open(js, "w", encoding="utf-8").write(old.replace('"등치면": 0.002', '"등치면": 0.001'))
            bad1 = refuses(lambda: gather([d1]), "다른 설정")
            open(js, "w", encoding="utf-8").write(old)
            xf = os.path.join(d1, "paa_h__rr_A1.xyz")
            keep_ = open(xf, encoding="utf-8").read()
            open(xf, "w", encoding="utf-8").write(keep_.replace("0.10", "0.11", 1))
            chk(bad1 and refuses(lambda: gather([d1]), "PICK.json 과 다르다") and refuses(lambda: run(d1, say=hush), "PICK.json 과 다르다"), "⛔음성: 설정이 다른 기록이나 바뀐 구조를 섞지 않는다")
            open(xf, "w", encoding="utf-8").write(keep_)
            pj = os.path.join(d1, "PICK.json"); was_ = open(pj, encoding="utf-8").read()
            open(xf, "w", encoding="utf-8").write(keep_.replace("0.10", "0.11", 1)); open(pj, "w", encoding="utf-8").write(was_.replace(hashlib.sha256(keep_.encode()).hexdigest(), sha(xf))); r1_ = refuses(lambda: gather([d1]), "지금의 구조로 셈한 값이 아니다")
            open(xf, "w", encoding="utf-8").write(keep_); open(pj, "w", encoding="utf-8").write(was_)
            turn = lambda f_: (open(pj, "w", encoding="utf-8").write(json.dumps(f_(json.loads(was_)), ensure_ascii=False)), refuses(lambda: gather([d1]), {0: "개정 10 으로 모은", 1: "봉인이 저장소"}[f_ in late_]))[1]      # noqa: E731
            late_ = (lambda p_: (p_["받은_것"]["세트"].update({s3: "0" * 64}), p_)[1], lambda p_: (p_["받은_것"]["세트"].update({"zn_step9_2099_01_01": "0" * 64}), p_)[1])
            r2_ = [turn(f_) for f_ in (lambda p_: {k_: v_ for k_, v_ in p_.items() if k_ != "규칙"}, lambda p_: {**p_, "schema": "zn_esp_pick/v1"}, *late_)]; open(pj, "w", encoding="utf-8").write(was_)
            pj2 = os.path.join(d2, "PICK.json"); was2 = open(pj2, encoding="utf-8").read(); open(pj2, "w", encoding="utf-8").write(was2.replace(Q.sha(fc), "0" * 64)); r3_ = refuses(lambda: gather([d1, d2]), "다른 사슬 길이"); open(pj2, "w", encoding="utf-8").write(was2)
            chk(r1_ and all(r2_) and r3_, "⛔음성: 구조와 PICK.json 을 함께 바꾸고 예전 값을 남겨도 읽지 않는다 · 옛 규칙으로 모았거나 · 봉인이 다르거나 · 폴더마다 다른 사슬 기록에서 모았으면 읽지 않는다")
            # 명령줄 — 확정 기록을 남기고, 못 읽거나 멈출 때면 까닭만 내고 앞의 기록을 못 쓰게 바꾼다
            import contextlib
            import io
            import shutil

            def cli(*a_):
                b_, was_v = io.StringIO(), sys.argv
                sys.argv = ["zn_esp.py", *a_]
                try:
                    with contextlib.redirect_stdout(b_):
                        rc_ = main()
                except SystemExit as x_:
                    rc_ = x_.code
                finally:
                    sys.argv = was_v
                return rc_, b_.getvalue()
            os.makedirs(os.path.join(tmp, "rec")); fj = os.path.join(tmp, "rec", STARTS + "2099_01_01.json"); fk = os.path.join(tmp, "rec", STARTS + "2099_01_02.json")
            c1 = cli("read", d1, "--json", fj); J_ = Q.accept(fj, KIND)
            chk(c1[0] == 0 and J_["확정"]["세트"] == {s2: seal2, s3: seal3} and J_["받은_것"]["사슬_길이"] == Q.sha(fc) and {k_: v_ for k_, v_ in J_.items() if k_ != "확정"} == json.loads(json.dumps(gather([d1]))) and "순서: " in c1[1], "명령줄: 읽은 것을 확정 기록으로 남긴다 — 모을 때 받은 세트의 봉인까지")
            chk([x_ for x_ in J_["한_배좌에서만_본_자리"] if x_[0] == "pvdf"] and LONE in J_["순서"]["까닭"] and "배좌 하나에서만 본 자리 (예로만 싣는다): pvdf · F: C–F · 낮은 쪽" in c1[1], "판독: 배좌가 하나뿐인 토막의 자리는 예로만 적고, 순서를 말하지 않는다")
            globals()["WIDE"] = 1e-6; c2 = cli("read", d1, "--json", fk); globals()["WIDE"] = 20.0
            chk(c2[0] == 3 and "묻는 때다" in c2[1] and "순서:" not in c2[1] and "──" not in c2[1] and "못 쓰게 바꿨다" in c2[1] and not os.path.exists(fk) and refuses(lambda: Q.accept(fj, KIND), "못 쓰게 된"), "⛔음성: 배좌 사이가 너무 벌어졌으면 표도 순서도 찍지 않고, 파일도 안 쓰고, 앞의 확정 기록을 못 쓰게 바꾼다")
            cli("read", d1, "--json", fk); os.remove(os.path.join(d1, "hybrid", "pvdf.json")); c3 = cli("read", d1, "--json", fj); run(d1, h=0.6, say=hush)
            chk(c3[0] == 3 and "아직 안 셈한" in c3[1] and "──" not in c3[1] and refuses(lambda: Q.accept(fk, KIND), "못 쓰게 된") and cli("read", d1, "--json", fk)[0] == 0, "⛔음성: 덜 셈했으면 까닭만 내고 앞의 기록을 못 쓰게 바꾼다 · 다 셈하면 다시 읽는다")
            four = chain_(os.path.join(tmp, "c4.json"), "사슬 4 를 더한다 — x"); third(R2, ch_=four); d6, d7 = os.path.join(tmp, "p6"), os.path.join(tmp, "p7")
            r1_ = refuses(lambda: pk(d7, P_, chain=four), "굳지 않았다") and refuses(lambda: pick(d7, P_, ["cell", "paa_h"], chain=four, early=True), "pvdf 와 cell 뿐"); c7 = cli("pick", d6, P_[1], "--only", "cell", "pvdf", "--chain", four, "--early"); run(d6, h=0.6, say=hush)
            r2_ = refuses(lambda: gather([d6]), "먼저 모은 폴더"); third(R2); pk(d7, P_[1:], ["cell", "pvdf"]); [shutil.copytree(os.path.join(d6, k_), os.path.join(d7, k_)) for k_ in ("main", "iso", "hybrid", "cube")]; n0 = len(calls); run(d7, h=0.6, say=hush)
            chk(r1_ and c7[0] == 0 and r2_ and len(calls) == n0 and set(gather([d7])["표"]) == {"cell", "pvdf"}, "먼저 모으기: 사슬 길이와 상관없는 토막만 · 그 폴더로는 읽지 않는다 · 굳은 뒤 다시 모은 폴더에 셈한 것을 옮기면 다시 셈하지 않는다")
            c4 = cli("pick", os.path.join(tmp, "p4"), *P_, "--chain", fc); c5 = cli("pick", os.path.join(tmp, "p5"), *P_); c6 = cli("pick", os.path.join(tmp, "p5"), *P_, "--chain", two)
            chk(c4[0] == 0 and "쓸 배좌 4" in c4[1] and c5[0] == 2 and c6[0] == 2 and "다른 규칙이나" in c6[1] and not os.path.exists(os.path.join(tmp, "p5")), "명령줄: 모으기는 사슬 길이의 확정 기록이 있어야 한다")
            k1 = os.path.join(tmp, "kept")
            chk(keep([d1], k1) == 7 and json.load(open(os.path.join(k1, "INDEX.json"), encoding="utf-8"))["종"]["paa_h"]["잡"] == "paa3rr_h__A2_opt" and len(os.listdir(k1)) == 8 and refuses(lambda: keep([d1], k1), "이미 있다"), "구조 남기기: 배좌 전부와 어디서 왔는지 · 있는 폴더에는 안 쓴다")
            # cube 를 되읽는다
            L_ = open(os.path.join(d1, "cube", "pvdf_potential.cube"), encoding="ascii").read().split("\n")
            na, o0 = int(L_[2].split()[0]), np.array(L_[2].split()[1:], float)
            ax_ = [(int(x_.split()[0]), np.array(x_.split()[1:], float)) for x_ in L_[3:6]]
            v_ = np.array(" ".join(L_[6 + na:]).split(), float)
            at_ = np.array([x_.split() for x_ in L_[6:6 + na]], float)
            E_, X_ = read_xyz(os.path.join(d1, "pvdf.xyz"))
            i3 = (3, 5, 7)
            pt = o0 + sum(i3[k_] * ax_[k_][1] for k_ in range(3))
            chk(len(v_) == ax_[0][0] * ax_[1][0] * ax_[2][0] and np.allclose(at_[:, 2:] * BOHR, X_, atol=1e-5) and list(at_[:, 0]) == [ZNUM[e_] for e_ in E_] and abs(v_.reshape([x_[0] for x_ in ax_])[i3] / pot(Mol(E_, X_), 1.0, pt[None])[0] - 1) < 1e-3, "cube: 되읽으면 원자 자리와 격자점의 값이 같다")
            try:
                import matplotlib  # noqa: F401
            except ImportError:
                print("  — 조각 그림: 이 파이썬에 matplotlib 이 없어 건너뛰었다")
            else:
                pics = os.path.join(tmp, "maps")
                lims = maps([d1], pics, dpi=50)
                from PIL import Image
                size = {n_i: Image.open(os.path.join(pics, n_i + ".png")).size for n_i in ("pvdf", "paa_h", "cell")}
                chk(lims[0] == 50 and lims[-1] % 20 == 0 and len(set(size.values())) == 1 and {"paa_m.png", "bar_0.png", "bar_-1.png", "neutral.png", "charged.png"} <= set(os.listdir(pics)), "조각 그림: 중성 셋은 크기도 눈금도 하나 · 전하가 있는 것은 따로 · 모아 그린 두 장")
                chk(refuses(lambda: maps([d1], pics, marks=[("x", 0, "here", 0, 0)]), "그림에 없다"), "⛔음성: 그림에 없는 토막에 이름표를 달지 않는다")
                z1, z2 = (os.path.join(tmp, f"{k_}.zip") for k_ in "ab")
                n1, n2 = (bundle([d1], pics, "2026-01-02", z_) for z_ in (z1, z2))
                names_ = zipfile.ZipFile(z1).namelist()
                chk(n1 == n2 == 10 and sha(z1) == sha(z2) and names_[0] == "zn_esp_maps_2026_01_02/README.txt" and sum(x_.endswith(".cube") for x_ in names_) == 8 and zipfile.ZipFile(z1).read(names_[0]).isascii() and {i_.date_time for i_ in zipfile.ZipFile(z1).infolist()} == {(2026, 1, 2, 0, 0, 0)}, "묶음: 그림 둘 · cube 여덟 · 설명 · 다시 묶어도 같은 파일")
                chk(refuses(lambda: bundle([d2], pics, "2026-01-02", z1), "cube 가 없다"), "⛔음성: cube 가 없으면 묶지 않는다")
        finally:
            F.parse_any, globals()["density"], globals()["rho_at"], globals()["pot_at"], globals()["fitted"] = keepers
    # 극값의 점 — 공 하나 (앞이 음 · 뒤가 양)
    ball = dict(P=P, T=T, V=-P[:, 2], X=np.zeros((1, 3)), E=np.array(["O"]), own=np.zeros(len(P), int))
    s1 = spots(ball, lambda Q_: Q_)
    chk([(round(v_), k_) for v_, k_, _ in s1] == [(-5, 0), (5, 1)] and np.abs(s1[0][2]).max() < 0.3, "극값의 점: 앞을 보는 것은 앞 그림에 · 뒤를 보는 것은 뒤 그림에")
    big_ = dict(ball, P=np.vstack([P, P * 0.2]), T=np.vstack([T, T + len(P)]), V=np.r_[np.zeros(len(P)), np.where(np.arange(len(P)) == 7, -9.0, 1.0)])
    chk([k_ for _, k_, _ in spots(big_, lambda Q_: Q_)] == [None, None], "⛔음성: 앞뒤 어느 쪽에서도 다른 겉면에 가리는 점은 찍지 않는다")
    y1 = toy(once=[("pvdf", "F: C–F")])
    chk(y1["순서"] == {"말": "순서를 말하지 않는다", "까닭": [LONE]} and y1["한_배좌에서만_본_자리"] == [["pvdf", "F: C–F", "낮은"]] and y1["표"]["pvdf"]["V_s,min"] == toy()["표"]["pvdf"]["V_s,min"] and not toy()["한_배좌에서만_본_자리"], "만든 판독: 대표 배좌에서만 보인 자리")
    y = toy()
    chk(y["순서"]["말"] == "paa_h 쪽이 더 음이다" and not y["벌어진_것"] and toy(f=(-21, -40, -17))["벌어진_것"] == [["pvdf", "가장 음인 곳", 23], ["pvdf", "F: C–F", 23]] and [toy(hydroxyl=(-12, -33, -11))[k_] for k_ in ("벌어진_것", "크게_달라지는_자리")] == [[], [["paa_h", "O: COOH, O–H", 22]]] and toy(acid=(52, 53, 75))["벌어진_것"] == [["paa_h", "가장 양인 곳", 23]] and order({"main": {k_: v_ for k_, v_ in y["표"].items() if k_ != "pvdf"}, "iso": y["표_0.002"], "hybrid": y["표_혼성"]}, *ASK)[0] == "값이 다 있지 않다", "시험용 판독: 순서와 벌어진 것이 같은 규칙에서 나온다 · 토막이 없으면 '값이 다 있지 않다'")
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
        few_ = skin(m, D, 0.5)[0][::40]
        chk(np.abs(fitted(m, D)(few_) - pot_at(m, D, few_)).max() * KCAL < 0.7, "밀도: 빨리 셈하는 식이 정확한 식과 0.7 kcal/mol 안")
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
    p = sub.add_parser("pick")
    p.add_argument("dest")
    p.add_argument("parts", nargs="+", metavar="세트=판독 JSON=푼 폴더[,…]")
    p.add_argument("--only", nargs="+")
    p.add_argument("--chain", required=True, help="사슬 길이의 확정 기록 (db/properties/zn_step2_chain_reading_<날짜>.json · '사슬 3 으로 굳힌다')")
    p.add_argument("--early", action="store_true", help="사슬 길이가 굳기 전에 pvdf · cell 의 셈만 먼저 하려고 모은다 (판독은 받지 않는다)")
    r = sub.add_parser("run")
    r.add_argument("dest")
    r.add_argument("--stop", type=float, help="이 초가 지나면 새 셈을 시작하지 않는다")
    g = sub.add_parser("read")
    g.add_argument("dests", nargs="+")
    g.add_argument("--json", required=True)
    k = sub.add_parser("keep")
    k.add_argument("dests", nargs="+")
    k.add_argument("--to", required=True)
    m = sub.add_parser("maps")
    m.add_argument("dests", nargs="+")
    m.add_argument("--out", required=True)
    m.add_argument("--marks", help="[[토막, 원자 번호, 글, x, y], …] 를 담은 JSON")
    b = sub.add_parser("bundle")
    b.add_argument("dests", nargs="+")
    b.add_argument("--maps", required=True)
    b.add_argument("--date", required=True)
    b.add_argument("--out", required=True)
    a = ap.parse_args()
    try:
        if a.cmd == "pick":
            for g, d in pick(a.dest, a.parts, a.only, a.chain, early=a.early).items():
                print(f"  {g}: 이완이 끝난 구조 {d['이완이_끝난_구조']} → 쓸 배좌 {len(d['배좌'])}")
        elif a.cmd == "run":
            return 0 if run(a.dest, a.stop) else 124
        elif a.cmd == "read":
            Q.ledger()
            P = picked(a.dests)
            try:
                d = gather(a.dests)
                stop = f"배좌 사이가 {WIDE:g} kcal/mol 보다 벌어졌다 — 멈추고 사용자에게 묻는 때다: {d['벌어진_것']}" if d["벌어진_것"] else ""
            except Refuse as x:
                stop = str(x)
            if stop:                                       # 까닭만 낸다 — 표도 순서도 찍지 않고 파일도 쓰지 않는다 (규칙 1 · 2)
                print(f"⛔ {stop}")
                for f in Q.void(os.path.dirname(os.path.abspath(a.json)), STARTS, KIND, seals(P), stop):
                    print(f"  ⚠ 앞의 확정 기록을 못 쓰게 바꿨다: {f}")
                return 3
            print("\n".join(show(d["표"])))
            print("순서: " + d["순서"]["말"] + (" — " + " · ".join(d["순서"]["까닭"]) if d["순서"]["까닭"] else ""))
            for g_, s_, v_ in d["크게_달라지는_자리"]:
                print(f"  모양에 따라 크게 달라지는 자리 (페이지에 적는다): {g_} · {s_} · {v_:g} kcal/mol")
            for g_, s_, k_ in d["한_배좌에서만_본_자리"]:
                print(f"  배좌 하나에서만 본 자리 (예로만 싣는다): {g_} · {s_} · {k_} 쪽")
            Q.dump(a.json, Q.close(d, KIND, seals(P)))
        elif a.cmd == "keep":
            print(f"구조 {keep(a.dests, a.to)} 개 → {a.to}")
        elif a.cmd == "maps":
            print("그렸다 · 눈금 ±" + " · ±".join(f"{v:g}" for v in maps(a.dests, a.out, json.load(open(a.marks, encoding="utf-8")) if a.marks else ()).values()))
        elif a.cmd == "bundle":
            print(f"묶었다: 파일 {bundle(a.dests, a.maps, a.date, a.out)} · {os.path.getsize(a.out) / 1e6:.1f} MB")
        elif a.cmd == "calc":
            os.makedirs(a.out, exist_ok=True)
            for f in a.xyz:
                n = os.path.splitext(os.path.basename(f))[0]
                if os.path.exists(os.path.join(a.out, n + ".json")):
                    print(f"  {n}: 이미 있다 — 건너뛴다")
                    continue
                r = save(a.out, n, *read_xyz(f), a.q, a.h, a.iso, a.xc, a.basis, mark=sha(f))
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
    except (Refuse, OSError, KeyError) as x:
        print(f"⛔ {x if isinstance(x, Refuse) else repr(x)}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
