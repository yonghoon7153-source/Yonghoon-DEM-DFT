#!/usr/bin/env python3
"""red_starts.py — SIB 환원 차례 (1 단계 · 작은 덩어리) 의 시작 구조를 만든다: rdkit 의 꼴 → g-xTB 로 거칠게 푼 구조. rdkit · numpy 와 g-xTB 가 든 xtb 가 있어야 한다 (만들 때만 · 돌리는 기계에는 필요 없다).

  python tools/sib/red_starts.py make <새 세트 폴더> --xtb /절대/xtb --work <임시 폴더> [--jobs 3] [--only na_ec …]
  python tools/sib/red_starts.py show <세트 폴더>

종마다 하는 일
  p  전자를 받기 전 (+1): 분자의 꼴 × 금속 이온의 자리를 풀어 겹치지 않는 낮은 것 셋까지
  b  전자가 카보닐에 앉은 닫힌 꼴 (0): 꺾인 쪽 둘 × 금속 이온이 두 산소 사이에 든 것 (고리 산소마다) 을 풀어 자리마다 낮은 것. 여기에 금속 이온을 카보닐 산소 끝에 · F 곁에 놓기만 하고 풀지 않은 것을 더한다 (싼 방법으로 풀면 딴 상태로 간다)
  t  결합마다 b 에서 늘린 길과 끊긴 꼴에서 줄인 길을 따로 훑어, 만나는 자리의 앞뒤 구조 (한 방향으로만 훑으면 전자 상태가 안 갈아타 고비를 놓친다) · 만나는 자리가 없으면 0.35 Å 늘린 꼴 하나
  o  끊긴 꼴을 묶지 않고 푼 것 가운데 가장 낮은 것
  염  [Na₂PF₆]⁺ 와 짝을 이룬 [Na₃(PF₆)₂]⁺ — 전자를 받기 전의 꼴과, P–F 하나를 늘린 길
  맨 분자 (이온 없음) 와 G0 의 네 분자 (FEC · 플루오린을 단 DMC 셋)
용매: 금속 이온이 든 덩어리는 기체로 푼다. 연속 용매 (COSMO) 를 켠 g-xTB 는 Na⁺ 를 산소에서 떼어 탄소 곁이나 껍질 밖에 두었고, DFT 로는 산소 곁이 12 kcal/mol 낮았다 (2026-12-30). 맨 음이온만 COSMO 를 켠다.
      그래서 만든 뒤에 금속 이온이 산소나 F 에 붙어 있는지 (Na 2.6 · Li 2.3 Å 안) 를 모든 구조에서 보고, 아니면 멈춘다.
⛔ 못 하는 것: g-xTB 의 에너지로 상태의 높낮이를 말하지 않는다 (작은 덩어리에서 DFT 와 반대로 나왔다 · 2026-12-30). 여기서는 모양만 쓴다.
"""
import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import red_orca as R  # noqa: E402

SMI = {"ec": "O=C1OCCO1", "pc": "O=C1OC[C@@H](C)O1", "fec": "O=C1OC[C@@H](F)O1", "vc": "O=C1OC=CO1", "dmc": "COC(=O)OC", "emc": "COC(=O)OCC", "mfdmc": "FCOC(=O)OC", "dfdmc": "FC(F)OC(=O)OC", "tfdmc": "FC(F)(F)OC(=O)OC"}
NAME = {"ec": "에틸렌 카보네이트", "pc": "프로필렌 카보네이트", "fec": "플루오로에틸렌 카보네이트", "vc": "바이닐렌 카보네이트", "dmc": "다이메틸 카보네이트", "emc": "에틸 메틸 카보네이트"}
DM = {"Na": 2.20, "Li": 1.85}                       # 금속 이온과 산소의 시작 거리 (Å)
TOUCH = {"Na": 2.6, "Li": 2.3}                      # 이보다 멀면 붙어 있지 않은 것
XARGS, WET = ["--gxtb"], ["--cosmo", "acetonitrile"]


# ── 분자 ────────────────────────────────────────────────────────────────────
def molecule(name, n=40, seed=11):
    from rdkit import Chem
    from rdkit.Chem import AllChem, rdMolTransforms
    m = Chem.AddHs(Chem.MolFromSmiles(SMI[name])); ids = AllChem.EmbedMultipleConfs(m, n, randomSeed=seed, pruneRmsThresh=0.3); AllChem.MMFFOptimizeMoleculeConfs(m)
    Z = [a.GetSymbol() for a in m.GetAtoms()]; cab = m.GetSubstructMatch(Chem.MolFromSmarts("[OX1]=[CX3]([OX2])[OX2]"))
    B = [(b.GetBeginAtomIdx(), b.GetEndAtomIdx()) for b in m.GetBonds()]; C = [np.array(m.GetConformer(i).GetPositions()) for i in ids]
    if not m.GetRingInfo().NumRings():                        # 사슬: 알킬이 카보닐 산소의 반대쪽을 보는 꼴 (한쪽씩) 을 더한다 — 임의로 뽑으면 안 나온다
        lab = label(Z, B, cab)
        for x, y in (lab["e1"], lab["e2"]):
            for i in list(ids)[:3]:
                k = Chem.Conformer(m.GetConformer(i)); rdMolTransforms.SetDihedralDeg(k, cab[0], cab[1], x, y, 180.0); C.append(np.array(k.GetPositions()))
    return Z, C, B, cab


def label(Z, B, cab):
    """끊을 결합의 이름 → (i, j): c1 · c2 = 카보닐 탄소와 산소 사이 · e1 · e2 = 그 산소와 알킬 (알켄) 탄소 사이 · f = C–F. 1 과 2 는 카보닐에 붙은 산소의 차례다."""
    o, c, a, b = cab; out = {}
    for k, x in ((1, a), (2, b)):
        out[f"c{k}"] = (c, x)
        y = [q for p in B if x in p for q in p if q not in (x, c)]
        out[f"e{k}"] = (x, y[0])
    for i, j in B:
        if {Z[i], Z[j]} == {"C", "F"}:
            out["f"] = (i, j)
    return out


SAME = {"ec": {"c2": "c1", "e2": "e1"}, "vc": {"c2": "c1", "e2": "e1"}}      # 대칭으로 같은 결합은 하나만 끊어 본다 (고리만 — 사슬은 두 알킬이 다른 쪽을 볼 수 있어 둘 다 본다)


# ── xtb ─────────────────────────────────────────────────────────────────────
class XTB:
    def __init__(self, exe, work, jobs):
        self.exe, self.work, self.n, self.jobs = exe, work, 0, jobs

    def run(self, Z, X, q, uhf, inp=None, opt=True):
        self.n += 1; d = os.path.join(self.work, f"x{self.n:05d}"); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "in.xyz"), "w").write(R.xyz_text(list(zip(Z, X))))
        cmd = [self.exe, "in.xyz", *XARGS, *([] if set(Z) & set(DM) else WET), "--chrg", str(q), "--uhf", str(uhf)] + (["--opt", "loose" if inp else "normal"] if opt else [])
        if inp:
            open(os.path.join(d, "x.inp"), "w").write(inp); cmd += ["--input", "x.inp"]
        r = subprocess.run(cmd, cwd=d, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=dict(os.environ, OMP_NUM_THREADS="1", OMP_STACKSIZE="1G"))
        E = [float(ln.split()[3]) for ln in r.stdout.split("\n") if "TOTAL ENERGY" in ln]
        return d, (E[-1] if E and r.returncode == 0 else None)

    def opt(self, Z, X, q, uhf):
        d, E = self.run(Z, X, q, uhf); f = os.path.join(d, "xtbopt.xyz")
        if E is None or not os.path.exists(f):
            return None
        a = open(f).read().split("\n"); P = np.array([[float(v) for v in ln.split()[1:4]] for ln in a[2:2 + len(Z)]])
        c = open(os.path.join(d, "charges")).read().split() if os.path.exists(os.path.join(d, "charges")) else []
        return E, P, [float(v) for v in c]

    def scan(self, Z, X, q, uhf, i, j, lo, hi, n):
        d, _ = self.run(Z, X, q, uhf, inp=f"$constrain\n force constant=2.0\n distance: {i + 1}, {j + 1}, {lo:.3f}\n$scan\n 1: {lo:.3f}, {hi:.3f}, {n}\n$end\n"); f = os.path.join(d, "xtbscan.log")
        if not os.path.exists(f):
            return None
        L, k, E, P = open(f).read().split("\n"), 0, [], []
        while k < len(L) and L[k].strip():
            m = int(L[k]); w = L[k + 1].replace("energy:", "").split(); E.append(float(w[0])); P.append(np.array([[float(v) for v in ln.split()[1:4]] for ln in L[k + 2:k + 2 + m]])); k += 2 + m
        return (np.array(E), P) if len(E) == n else None


def unit(v):
    return v / np.linalg.norm(v)


def sites(P, cab, F, d):
    """금속 이온이 갈 자리들: 끝 = C=O 의 연장선 · 사이 = 카보닐 산소와 고리 산소의 가운데 바깥 · F곁 = F 와 이웃 산소의 가운데 바깥 (두 원자에서 같은 거리)."""
    o, c, a, b = cab; com = P.mean(0)

    def mid(i, j, away):
        m = 0.5 * (P[i] + P[j]); h = 0.5 * np.linalg.norm(P[i] - P[j]); w = m - away; w -= unit(P[i] - P[j]) * float(w @ unit(P[i] - P[j])); return m + unit(w) * np.sqrt(max(0.5, (d + 0.1) ** 2 - h * h))
    out = {"끝": P[o] + d * unit(P[o] - P[c]), "사이1": mid(o, a, P[c]), "사이2": mid(o, b, P[c])}
    if F is not None:
        x = min((a, b), key=lambda k: np.linalg.norm(P[k] - P[F])); out["F곁"] = mid(F, x, com)
    return out


def sig(Z, P):
    """원소 짝마다 크기 차례로 세운 거리 — 거울상과 똑같은 원자의 자리바꿈을 하나로 본다."""
    D = np.linalg.norm(P[:, None] - P[None], axis=2); n = len(Z); K = {}
    for i in range(n):
        for j in range(i):
            K.setdefault(tuple(sorted((Z[i], Z[j]))), []).append(D[i, j])
    return np.concatenate([np.sort(K[k]) for k in sorted(K)])


def uniq(Z, L, keep, win=0.013):
    """에너지 차례로 — 같은 꼴 (거리 표의 차 0.06 Å 안) 은 하나로. win = Eh (0.013 = 8 kcal/mol)."""
    out = []
    for e, P, tag in sorted(L, key=lambda t: t[0]):
        s = sig(Z, P)
        if e - (out[0][0] if out else e) > win or any(np.sqrt(np.mean((s - g) ** 2)) < 0.06 for *_, g in out):
            continue
        out.append((e, P, tag, s))
        if len(out) == keep:
            break
    return [t[:3] for t in out]


def bent(P, cab, g):
    """카보닐을 한쪽으로 꺾는다 — 산소와 탄소를 고리면에서 서로 반대로 민다."""
    o, c, a, b = cab; n = unit(np.cross(P[a] - P[c], P[b] - P[c])); Q = P.copy(); Q[o] += g * 0.6 * n; Q[c] -= g * 0.12 * n; return Q


def meet(x, Z, X, q, k, i, j, r0):
    """결합 i–j 를 늘린 길과 끊긴 꼴에서 줄인 길 → {끊긴 꼴, 만나는 자리의 앞뒤 구조, 0.35 Å 늘린 꼴}."""
    s = float(np.linalg.norm(X[i] - X[j])); m = 21; a = x.scan(Z, X, q, 1, i, j, s, s + 1.0, m)
    if a is None:
        return None
    op = x.opt(Z, a[1][-1], q, 1); Y = op[1] if op else a[1][-1]; z = x.scan(Z, a[1][-1], q, 1, i, j, s + 1.0, s, m)
    out = {"k": k, "o": [(op[0], op[1], k)] if op and float(np.linalg.norm(Y[i] - Y[j])) > R.RULE["broken"] * r0 else [], "늘린": a[1][7], "t": None}
    if z is not None:
        Eb, Pb = z[0][::-1], z[1][::-1]; lo = np.minimum(a[0], Eb); h = int(np.argmax(lo))
        if 0 < h < m - 1:
            out["t"] = (float(lo[h] - a[0][0]) * R.KCAL, s + 0.05 * h, a[1][h], Pb[h])
    return out


def species(x, name, M, say):
    """카보네이트 하나 + 금속 이온 하나 → 종 하나의 표와 시작 구조들. 원자 차례 = 금속 이온 · 분자."""
    Z, C, B, cab = molecule(name); lab = label(Z, B, cab); d = DM[M]; q = [M] + Z; F = Z.index("F") if "F" in Z else None; sh = lambda t: tuple(i + 1 for i in t); pool = ThreadPoolExecutor(x.jobs)
    N = uniq(Z, [(r[0], r[1], i) for i, r in enumerate(pool.map(lambda P: x.opt(Z, P, 0, 0), C)) if r], 6, 0.009)
    ref = {k: [i + 1, j + 1, round(float(np.linalg.norm(N[0][1][i] - N[0][1][j])), 4)] for k, (i, j) in lab.items()}; look = {"bonds": ref, "carbonyl": sh(cab)}

    def put(P, names):
        """분자 P 에 금속 이온을 놓은 것들 — 다른 원자와 부딪치는 자리 (1.7 Å 안) 는 뺀다."""
        return [(np.vstack([w, P]), s) for s, w in sites(P, cab, F, d).items() if s in names and np.linalg.norm(P - w, axis=1).min() > 1.7]
    # p
    J = [(*y, i) for i, (_, P, _) in enumerate(N) for y in put(P, ("끝", "사이1", "사이2"))]; K = {}
    for (X, s, i), r in zip(J, pool.map(lambda t: x.opt(q, t[0], 1, 0), J)):
        if r:
            K.setdefault(i, []).append((r[0], r[1], s))
    p = uniq(q, [min(v, key=lambda t: t[0]) for i, v in sorted(K.items())[:4]], 4, 0.03)      # 분자의 꼴마다 가장 낮은 자리 (연속 용매 안의 차례는 기체와 다를 수 있다)
    # b — 금속 이온까지 푼 것 (자리마다 따로 고른다)
    J = [y for _, P, _ in N for g in (1, -1) for y in put(bent(P, cab, g), ("사이1", "사이2"))]; L = {}
    for (X, s), r in zip(J, pool.map(lambda t: x.opt(q, t[0], 0, 1), J)):
        if r and r[2] and r[2][0] > 0.6:                           # 전자가 이온에 앉은 것 (전하 0 근처) 은 뺀다
            k = R.shape(look, list(zip(q, r[1])))
            if not k["끊김"] and k["각"] < 350:
                near = min(("사이1", "사이2"), key=lambda s: np.linalg.norm(r[1][0] - r[1][sh(cab)[2 if s == "사이1" else 3]])); L.setdefault(near, []).append((r[0], r[1], near))
    G = {s: uniq(q, v, 2, 0.005) for s, v in L.items()}; b = uniq(q, [y for v in G.values() for y in v], 4); first = [v[0][1] for _, v in sorted(G.items(), key=lambda t: t[1][0][0])]
    # b — 금속 이온을 놓기만 한 것. 분자의 꼴은 위의 가장 낮은 것이나, 그런 것이 없으면 (사슬) 맨 음이온에서 온다
    ring = name in ("ec", "pc", "fec", "vc"); A = [] if ring and first else uniq(Z, [(r[0], r[1], g) for g, r in ((g, x.opt(Z, bent(P, cab, g), -1, 1)) for _, P, _ in N[:4] for g in (1, -1)) if r and R.shape({"bonds": {k: [i, j, v[2]] for (k, v), (i, j) in zip(ref.items(), lab.values())}, "carbonyl": cab}, list(zip(Z, r[1])))["각"] < 350], 3, 0.009)
    if not first and not A:
        raise SystemExit(f"{name}: 닫힌 꼴 (b) 을 못 찾았다")
    fix = [X for X, _ in put(first[0][1:], ("끝", "F곁"))] if first else []; fix += [X for v in A[:3 - len(fix)] for X, _ in put(v[1], ("끝",) if first else ("끝", "사이1", "사이2"))][:4]
    say(f"{M}·{name}: 꼴 {len(N)} · p {len(p)} · b {len(b)} + 놓기만 한 것 {len(fix)}")
    # t · o
    cut = [k for k in lab if k not in SAME.get(name, {})]
    if first:
        W = [meet(x, q, X, 0, k, *ref[k]) for k in cut for X in first] if x.jobs == 1 else list(pool.map(lambda t: meet(x, q, t[1], 0, t[0], *ref[t[0]]), [(k, X) for k in cut for X in first]))
    else:                                                          # 사슬: 맨 음이온으로 훑고, 그 꼴마다 금속 이온을 놓는다
        W = list(pool.map(lambda t: meet(x, Z, t[1], -1, t[0], *lab[t[0]], ref[t[0]][2]), [(k, v[1]) for k in cut for v in A[:2]])); on = lambda P: (put(P, ("사이1", "사이2")) + put(P, ("끝",)))[0][0]
        for r in filter(None, W):
            r["늘린"] = on(r["늘린"]); r["t"] = r["t"] and (*r["t"][:2], on(r["t"][2]), on(r["t"][3])); r["o"] = [(e, on(P), k) for e, P, k in r["o"]]
    S = [("p", None, 1, 1, P) for _, P, _ in p] + [("b", None, 0, 2, P) for _, P, _ in b] + [("b", None, 0, 2, P) for P in fix]; at = []
    far = lambda k, X: any(np.linalg.norm(X[i] - X[j]) > 2.6 for m, (i, j, _) in ref.items() if m != k)      # 다른 결합까지 떨어져 나간 꼴은 고비의 시작으로 안 쓴다
    for k in cut:
        w = [r for r in W if r and r["k"] == k]; T = sorted((r["t"] for r in w if r["t"] and not far(k, r["t"][2]) and not far(k, r["t"][3])), key=lambda v: v[0]); at.append(f"{k} {T[0][1]:.2f} Å" if T else f"{k} 없음")
        C = [X for m, v in enumerate(T[:2]) for X in (v[2], v[3])[:2 - m]] or [r["늘린"] for r in w if not far(k, r["늘린"])][:1]
        S += [("t", k, 0, 2, C[i]) for i in range(len(C)) if all(np.sqrt(np.mean((sig(q, C[i]) - sig(q, C[j])) ** 2)) > 0.05 for j in range(i))]
        S += [("o", k, 0, 2, P) for _, P, _ in uniq(q, [y for r in w for y in r["o"]], 1)]
    say("   고비의 자리 (g-xTB · 모양만): " + " · ".join(at) + f" · 끊긴 꼴 {sum(s[0] == 'o' for s in S)}")
    sp = {"name": f"{M.lower()}_{name}", "말": f"{NAME[name]} + {M}⁺", "mol_name": name, "cation": M, "atoms": q, "metal": [0], "mol": list(range(1, len(q))), "env": [], "carbonyl": sh(cab), "bonds": ref, "same": SAME.get(name, {}), "core": True}
    return sp, S


def bare(x, name, say, ref=False):
    """이온 없는 분자 — 전자를 받기 전과 받은 뒤 (꺾인 꼴 둘). ref = G0 의 네 분자."""
    Z, C, B, cab = molecule(name); lab = label(Z, B, cab); pool = ThreadPoolExecutor(x.jobs)
    N = uniq(Z, [(r[0], r[1], i) for i, r in enumerate(pool.map(lambda P: x.opt(Z, P, 0, 0), C)) if r], 3, 0.0064); J = []
    for _, P, k in N:
        J += [bent(P, cab, g) for g in (1, -1)]
    cl = lambda P: all(np.linalg.norm(P[i] - P[j]) < 1.25 * np.linalg.norm(N[0][1][i] - N[0][1][j]) for i, j in lab.values())
    L = [(r[0], r[1], i) for i, r in enumerate(pool.map(lambda P: x.opt(Z, P, -1, 1), J)) if r and cl(r[1])]; b = uniq(Z, L, 2) or [(0.0, P, "꺾기만") for P in J[:2]]      # 싼 방법에서 끊어지면 꺾기만 한 꼴에서 시작한다
    k = ("z", "z") if ref else ("p", "b"); say(f"맨 {name}: 꼴 {len(N)} · 전자를 받은 꼴 {len(b)}")
    sp = {"name": ("g0_" if ref else "bare_") + name, "말": f"맨 {name.upper()}" + (" (G0)" if ref else ""), "mol_name": name, "cation": None, "atoms": Z, "metal": [], "mol": list(range(len(Z))), "env": [], "carbonyl": list(cab),
          "bonds": {q: [i, j, round(float(np.linalg.norm(N[0][1][i] - N[0][1][j])), 4)] for q, (i, j) in lab.items()}, "same": SAME.get(name, {}), "core": False}
    return sp, [(k[0], None, 0, 1, P) for _, P, _ in N[:2]] + [(k[1], None, -1, 2, P) for _, P, _ in b]


OCT = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float) * 1.62


def salt(x, say, m=1):
    """[Na₂PF₆]⁺ (m = 1) 과 [Na₃(PF₆)₂]⁺ (m = 2) — 염 하나와 짝을 이룬 염. 둘 다 +1 이라 카보네이트의 덩어리와 전하가 같다. 전자 하나를 받아 P–F 가 끊기는 길."""
    if m == 1:
        q = ["Na", "Na", "P"] + ["F"] * 6; PF = np.vstack([[0, 0, 0], OCT]); A = [((1, 1, 0), (-1, -1, 0)), ((1, 1, 1), (-1, -1, -1)), ((1, 1, 0), (-1, 0, 1))]      # 모서리와 면
        X0 = [np.vstack([3.1 * unit(np.array(a, float)), 3.1 * unit(np.array(b, float)), PF]) for a, b in A]
    else:
        q = ["Na"] * 3 + (["P"] + ["F"] * 6) * 2; X0 = []
        up = np.stack([unit(np.array([1, -1, 0.0])), unit(np.array([1, 1, -2.0])), unit(np.array([1, 1, 1.0]))]); face = OCT @ up.T      # 면이 z 를 보게 돌린 팔면체
        for turn in (0.0, 60.0):
            c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn)); two = face @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]).T; na = [[1.95 * np.cos(np.radians(a)), 1.95 * np.sin(np.radians(a)), 0.0] for a in (30, 150, 270)]
            X0.append(np.vstack([na, [[0, 0, 2.45]], face + [0, 0, 2.45], [[0, 0, -2.45]], two + [0, 0, -2.45]]))
    ps = [i for i, e in enumerate(q) if e == "P"]; p = uniq(q, [(o[0], o[1], "") for o in map(lambda X: x.opt(q, X, 1, 0), X0) if o], 2); P0 = p[0][1]
    ref = {f"f{6 * a + b + 1}": [k, k + 1 + b, round(float(np.linalg.norm(P0[k] - P0[k + 1 + b])), 4)] for a, k in enumerate(ps) for b in range(6)}; S = [("p", None, 1, 1, P) for _, P, _ in p]; T, O = [], []; metal = [i for i, e in enumerate(q) if e == "Na"]
    for _, X, _ in p:
        near = sorted((k for k in ref if ref[k][0] == ps[0]), key=lambda k: min(np.linalg.norm(X[ref[k][1]] - X[w]) for w in metal))
        for k in (near[0], near[-1]):                              # 나트륨에 가장 가까운 F 와 가장 먼 F
            i, j, _ = ref[k]; r0 = float(np.linalg.norm(X[i] - X[j])); a = x.scan(q, X, 0, 1, i, j, r0, r0 + 1.4, 29)
            if a is None:
                continue
            z = x.scan(q, a[1][-1], 0, 1, i, j, r0 + 1.4, r0, 29); op = x.opt(q, a[1][-1], 0, 1)
            if op and float(np.linalg.norm(op[1][i] - op[1][j])) > R.RULE["broken"] * r0:
                O.append((op[0], op[1], k))
            if z is not None:
                Eb, Pb = z[0][::-1], z[1][::-1]; lo = np.minimum(a[0], Eb); h = int(np.argmax(lo))
                T += [(float(lo[h]), a[1][h], k), (float(lo[h]), Pb[h], k)] if 0 < h < 28 else []
    S += [("t", k, 0, 2, P) for _, P, k in sorted(T, key=lambda t: t[0])[:4]] + [("o", k, 0, 2, P) for _, P, k in uniq(q, O, 2)]; say(f"염 {m}: p {len(p)} · t {min(4, len(T))} · o {len(uniq(q, O, 2))}")
    return {"name": ("na2_pf6", "na3_pf6_2")[m - 1], "말": ("육플루오로인산 이온 + Na⁺ 둘", "육플루오로인산 이온 둘 + Na⁺ 셋 (짝을 이룬 염)")[m - 1], "mol_name": "pf6", "cation": "Na", "atoms": q, "metal": metal, "mol": [i for i in range(len(q)) if i not in metal], "env": [], "carbonyl": None, "bonds": ref, "same": {}, "core": True}, S


ORDER = [("na", "ec"), ("na", "fec"), ("na", "pc"), ("na", "emc"), ("na", "dmc"), ("na", "vc"), ("salt", "1"), ("salt", "2"), ("li", "ec"), ("li", "fec")]
CC = {"na_ec", "na_fec", "na_emc"}                   # 기준 계산 (CCSD(T) 급) 과 맞대는 셋: 고리 · 플루오린을 단 고리 · 사슬


def make(a):
    os.makedirs(os.path.join(a.set, "starts")); os.makedirs(a.work, exist_ok=True); x = XTB(a.xtb, a.work, a.jobs); say = lambda t: print(t, flush=True)
    todo = [("g0", n) for n in ("fec", "mfdmc", "dfdmc", "tfdmc")] + ORDER + [("bare", n) for n in ("ec", "fec", "pc", "emc", "dmc", "vc")]
    sps, st = [], []
    for kind, n in todo:
        nm = {"g0": "g0_" + n, "bare": "bare_" + n, "salt": {"1": "na2_pf6", "2": "na3_pf6_2"}.get(n)}.get(kind, f"{kind}_{n}")
        if a.only and nm not in a.only:
            continue
        sp, S = salt(x, say, int(n)) if kind == "salt" else bare(x, n, say, kind == "g0") if kind in ("g0", "bare") else species(x, n, {"na": "Na", "li": "Li"}[kind], say)
        sp["cc"] = sp["name"] in CC; sps.append(sp); cnt = {}
        for k, bond, q, m, P in S:
            c = cnt[(k, bond, m)] = cnt.get((k, bond, m), 0) + 1; i = f"{sp['name']}__{k}{'' if m == 1 or k != 'z' else 'e'}{c}" + (f"_{bond}" if bond else "")
            lone = [M for e, M in zip(sp["atoms"], P) if e in DM and min(np.linalg.norm(M - w) for f, w in zip(sp["atoms"], P) if f in "OF") > TOUCH[e]]
            if lone:
                raise SystemExit(f"⛔ {i}: 금속 이온이 산소나 F 에 붙어 있지 않다")
            P = P - P.mean(0); open(os.path.join(a.set, "starts", i + ".xyz"), "w", encoding="ascii", newline="\n").write(R.xyz_text(list(zip(sp["atoms"], P)), i)); st.append({"id": i, "species": sp["name"], "kind": k, "bond": bond, "q": q, "mult": m})
    d = {"schema": "sib_red_set/v1", "단계": 1, "_설명": "SIB 환원 차례 1 단계 (작은 덩어리) 의 시작 구조 — 결과가 아니다. 상태는 끝난 구조에서 다시 가른다. 결합 이름: c = 카보닐 탄소와 산소 사이 · e = 그 산소와 알킬 (알켄) 탄소 사이 · f = C–F 나 P–F.",
         "만든_법": {"도구": "tools/sib/red_starts.py", "g-xTB": {"덩어리": XARGS, "맨 분자": XARGS + WET}}, "카드": "db/properties/sib_reduction_order_estimand_2026_12_30.json", "rule": R.RULE, "species": sps, "starts": st}
    open(os.path.join(a.set, "SET.json"), "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n"); h = R.seal(a.set); R.check(a.set); say(f"세트 {a.set}: 종 {len(sps)} · 시작 {len(st)} · 봉인 {h[:16]} · xtb {x.n} 번")


def show(root):
    d, h = R.check(root); print(f"봉인 {h[:16]} · 종 {len(d['species'])} · 시작 {len(d['starts'])}")
    for s in d["species"]:
        X = [x for x in d["starts"] if x["species"] == s["name"]]; print(f"  {s['name']:10s} 원자 {len(s['atoms']):2d} · " + " · ".join(f"{k} {sum(x['kind'] == k for x in X)}" for k in "zpbto" if any(x["kind"] == k for x in X)))


if __name__ == "__main__":
    A = argparse.ArgumentParser(); A.add_argument("cmd", choices=["make", "show"]); A.add_argument("set"); A.add_argument("--xtb"); A.add_argument("--work"); A.add_argument("--jobs", type=int, default=3); A.add_argument("--only", nargs="*"); a = A.parse_args()
    make(a) if a.cmd == "make" else show(a.set)
