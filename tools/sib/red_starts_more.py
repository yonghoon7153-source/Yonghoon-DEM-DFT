#!/usr/bin/env python3
"""red_starts_more.py — SIB 환원 차례 · 보충 세트의 시작 구조 (개정 1 ㄹ · HF 의 두 회신이 짚은 빈 곳). 1 단계의 도구 red_starts.py 의 함수를 그대로 쓰고, 1 단계에 이미 있는 꼴은 뺀다.
rdkit · numpy 와 g-xTB 가 든 xtb 가 있어야 한다 (만들 때만 · 돌리는 기계에는 필요 없다).

  python tools/sib/red_starts_more.py make <새 세트 폴더> --base <1 단계 세트> --xtb /절대/xtb --work <빈 임시 폴더> [--jobs 3] [--only 종 …]

만드는 것
  g0r_dfdmc · g0r_tfdmc  기준 분자 둘을 논문 (Zhang 2022 의 그림 S1) 의 구조로 — 1 단계의 g0_dfdmc · g0_tfdmc 는 다른 이성질체라 판독에서 뺀다. C–F 는 하나하나 이름을 준다 (f · f2 · f3)
  na_fec · li_fec        고리가 닫힌 채 C–F 만 끊기는 고비 — 고리의 네 결합을 b 의 길이에 묶고 양쪽에서 훑어 만나는 자리
  na_vc · li_ec          1 단계가 하나로 본 두 결합 (c1 과 c2 · e1 과 e2) 은 이온이 붙으면 다르다 — 이온이 끊기는 산소 곁에 있는 것과 반대쪽에 있는 것 가운데 1 단계에 없는 쪽
  na3_pf6_2              둘째 P 의 P–F (이온 하나에 붙은 것 · 어느 이온에도 안 붙은 것)
  na_emc · na_dmc        두 알킬의 방향 (카보닐 산소 쪽 c · 반대쪽 t) × 에틸의 비틀림 × 이온의 자리 가운데 1 단계에 없는 것 (p · b · t). DMC 는 다 훑어도 새 꼴이 없었다
  na_ec_a · na_fec_a     전자가 Na 에 앉은 꼴 — 온전한 기저로 하나씩 (Kumar 2016 의 반론을 보려고 곁에 싣는 값)
⛔ 못 하는 것: g-xTB 의 에너지로 상태의 높낮이를 말하지 않는다. 여기서는 모양만 쓴다. 전역 최저를 찾지 않는다.
"""
import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import red_orca as R  # noqa: E402
import red_starts as B  # noqa: E402

RIGHT = {"dfdmc": "FCOC(=O)OCF", "tfdmc": "FC(F)OC(=O)OCF"}      # 논문의 그림 S1
ENDS = {"fec": (0, 1), "mfdmc": (0, 1), "dfdmc": (1, 1), "tfdmc": (1, 2)}      # 두 끝 탄소에 붙은 F 의 수 (그림에서 직접 셌다 — SMILES 에서 다시 만들지 않는다)
NEW = 0.10                                                        # 이보다 가까운 꼴 (수소를 뺀 원자들의 거리 · 제곱평균 차 Å) 이 1 단계에 있으면 뺀다


def ends(at, bonds_of):
    """카보닐에 이은 산소의 반대쪽 탄소 둘에 붙은 F 의 수 (작은 것 먼저). bonds_of(i) = 이웃 원자들."""
    cab = next(i for i, e in enumerate(at) if e == "C" and sum(at[j] == "O" for j in bonds_of(i)) == 3)
    tip = [next(k for k in bonds_of(o) if at[k] == "C" and k != cab) for o in bonds_of(cab) if at[o] == "O" and len(bonds_of(o)) == 2]
    return tuple(sorted(sum(at[j] == "F" for j in bonds_of(t)) for t in tip))


TWIN = {"na_ec", "li_ec", "na_vc", "na_dmc"}                    # 카보닐의 두 쪽이 똑같은 분자
RAD = {"H": 0.31, "C": 0.76, "O": 0.66, "F": 0.57, "P": 1.07}


def around(at, P):
    """거리로 이은 이웃 표 (금속은 안 잇는다)."""
    n = len(at); N = {i: [j for j in range(n) if j != i and at[i] in RAD and at[j] in RAD and np.linalg.norm(P[i] - P[j]) < 1.25 * (RAD[at[i]] + RAD[at[j]])] for i in range(n)}
    return lambda i: N[i]


class Old:
    """1 단계의 세트 — 종의 표를 그대로 이어 쓰고, 이미 있는 꼴인지 본다."""
    def __init__(self, root):
        self.doc, self.seal = R.check(root); self.sp = {s["name"]: s for s in self.doc["species"]}
        self.X = {x["id"]: (x, np.array([p for _, p in R.read_xyz(os.path.join(root, "starts", x["id"] + ".xyz"))])) for x in self.doc["starts"]}

    def get(self, name, kind, bond=None):
        """1 단계의 시작 — bond 를 주면 그 결합과, 두 쪽을 맞바꾸면 같아지는 결합의 것."""
        return [P for x, P in self.X.values() if x["species"] == name and x["kind"] == kind and (bond is None or x["bond"] == bond or (name in TWIN and x["bond"][:1] == bond[:1]))]

    def fresh(self, name, kind, P, extra=(), bond=None):
        """이 종 · 이 상태 (고비면 같은 결합) 의 1 단계 시작 (과 방금 고른 것) 어느 것과도 다른 꼴인가. 원자의 이름을 지킨 채 견준다 — 원소로만 묶으면 이온이 어느 쪽 산소에 붙었는지가 지워진다 (12-31 에 그렇게 놓쳤다). 수소는 뺀다 (메틸이 돈 것은 새것이 아니다)."""
        s = self.sp[name]; k = [i for i, e in enumerate(s["atoms"]) if e != "H"]; f = lambda X, w: np.array([np.linalg.norm(X[w[i]] - X[w[j]]) for u, i in enumerate(k) for j in k[:u]]); one = {i: i for i in k}; W = [one]
        if name in TWIN:                                           # 두 쪽이 같은 분자 (EC · VC · DMC) 는 두 쪽을 맞바꾼 것도 같은 꼴이다
            _, _, a, b = s["carbonyl"]; u, v = (next(i for i in s["bonds"][q][:2] if i != w) for q, w in (("e1", a), ("e2", b))); W.append({**one, a: b, b: a, u: v, v: u})
        return all(np.sqrt(np.mean((f(P, w) - f(Q, one)) ** 2)) > NEW for Q in [*self.get(name, kind, bond), *extra] for w in W)


def meet(x, at, X, k, i, j, r0, hold=(), top=1.0, m=21, q=0):
    """결합 i–j 를 늘린 길과, 늘린 끝을 (묶은 채) 푼 꼴에서 줄인 길 → 만나는 자리의 앞뒤 구조. hold = 묶어 둘 결합들 [(i, j)]. 없으면 None."""
    s = float(np.linalg.norm(X[i] - X[j])); fix = "".join(f" distance: {a + 1}, {b + 1}, {float(np.linalg.norm(X[a] - X[b])):.3f}\n" for a, b in hold)

    def scan(Y, lo, hi):
        d, _ = x.run(at, Y, q, 1, inp=f"$constrain\n force constant=2.0\n distance: {i + 1}, {j + 1}, {lo:.3f}\n{fix}$scan\n 1: {lo:.3f}, {hi:.3f}, {m}\n$end\n"); f = os.path.join(d, "xtbscan.log")
        if not os.path.exists(f):
            return None
        L, n, E, P = open(f).read().split("\n"), 0, [], []
        while n < len(L) and L[n].strip():
            c = int(L[n]); E.append(float(L[n + 1].replace("energy:", "").split()[0])); P.append(np.array([[float(v) for v in w.split()[1:4]] for w in L[n + 2:n + 2 + c]])); n += 2 + c
        return (np.array(E), P) if len(E) == m else None
    a = scan(X, s, s + top); z = a and scan(a[1][-1], s + top, s)
    if not z:
        return None
    Eb, Pb = z[0][::-1], z[1][::-1]; lo = np.minimum(a[0], Eb); h = int(np.argmax(lo))
    return {"k": k, "h": float(lo[h] - a[0][0]) * R.KCAL, "r": s + top / (m - 1) * h, "P": [a[1][h], Pb[h]]} if 0 < h < m - 1 else {"k": k, "h": None, "r": None, "P": [a[1][int(round(0.35 / top * (m - 1)))]]}


def carbonate(x, old, name, todo, say, keep=2):
    """종 하나의 모자란 고비 — todo = [(결합 c · e · f, 이온의 자리 '곁' · '반대' · None, 고리를 묶나)]. 두 쪽이 같은 고리라 c = c1 · c2, e = e1 · e2 를 다 본다. b 의 시작 (1 단계의 것) 을 자리마다 골라 훑는다."""
    s = old.sp[name]; at = s["atoms"]; o, c, a, b = s["carbonyl"]; bond = {k: v[:2] for k, v in s["bonds"].items()}; pool = ThreadPoolExecutor(x.jobs); J = []
    ring = [k for k in ("c1", "e1", "c2", "e2")]
    for w, side, shut in todo:
        for k in (w,) if w == "f" else (w + "1", w + "2"):
            for X in old.get(name, "b"):
                near = min((a, b), key=lambda t: np.linalg.norm(X[0] - X[t])); there = np.linalg.norm(X[0] - X[near]) < 3.0
                if side is None or (there and (near == (a if k.endswith("1") else b)) == (side == "곁")):
                    J.append((w, side, shut, k, X))
    W = list(pool.map(lambda t: meet(x, at, t[4], t[3], *bond[t[3]], s["bonds"][t[3]][2], hold=[bond[v] for v in ring if v != t[3]] if t[2] else ()), J)); S = []
    for k, side, shut in todo:
        w = sorted((r for r, j in zip(W, J) if r and j[:3] == (k, side, shut)), key=lambda r: (r["h"] is None, r["h"] or 0)); mine = []
        for r in w:
            for P in r["P"]:
                open_ = [m for m, (i, j, r0) in s["bonds"].items() if m != r["k"] and np.linalg.norm(P[i] - P[j]) > R.RULE["broken"] * r0]
                if len(mine) < keep and not open_ and old.fresh(name, "t", P, [q for _, q in mine], r["k"]):
                    mine.append((r["k"], P))
        say(f"  {name} {k} {side or ''}{' 고리를 묶고' if shut else ''}: 훑은 길 {len(w)} · 만나는 자리 {sum(r['h'] is not None for r in w)} · 새 시작 {len(mine)}" + (f" · 자리 {w[0]['r']:.2f} Å" if w and w[0]["r"] else "")); S += [("t", q, 0, 2, P) for q, P in mine]
    return S


def chain(x, old, name, say, np_=3, nb=3, nt=2):
    """사슬 하나 — 두 알킬의 방향 × 에틸의 비틀림 × 이온의 자리를 다 놓고, 1 단계에 없는 낮은 꼴을 고른다 (p · b · t)."""
    from rdkit import Chem
    from rdkit.Chem import AllChem, rdMolTransforms as T
    s = old.sp[name]; at = s["atoms"]; Zm = at[1:]; mol = Chem.AddHs(Chem.MolFromSmiles(B.SMI[s["mol_name"]])); AllChem.EmbedMultipleConfs(mol, 1, randomSeed=11); AllChem.MMFFOptimizeMoleculeConfs(mol); assert [q.GetSymbol() for q in mol.GetAtoms()] == Zm
    o, c, a, b = (i - 1 for i in s["carbonyl"]); lab = {k: (v[0] - 1, v[1] - 1) for k, v in s["bonds"].items()}; e1, e2 = (next(i for i in lab[k] if i != w) for k, w in (("e1", a), ("e2", b))); pool = ThreadPoolExecutor(x.jobs); cab = (o, c, a, b)
    tail = [(c, O, C, n.GetIdx()) for O, C in ((a, e1), (b, e2)) for n in mol.GetAtomWithIdx(C).GetNeighbors() if n.GetSymbol() == "C"]; G = []
    for u, v in ((0, 180), (180, 0), (0, 0)):
        for w in ((180, 80, -80) if tail else (None,)):
            k = Chem.Conformer(mol.GetConformer(0)); T.SetDihedralDeg(k, o, c, a, e1, float(u)); T.SetDihedralDeg(k, o, c, b, e2, float(v)); [T.SetDihedralDeg(k, *t, float(w)) for t in tail]; G.append(np.array(k.GetPositions()))
    N = [r[1] for r in pool.map(lambda P: x.opt(Zm, P, 0, 0), G) if r]; ref = {k: v[2] for k, v in s["bonds"].items()}
    put = lambda P: [np.vstack([w, P]) for n, w in B.sites(P, cab, None, B.DM[at[0]]).items() if np.linalg.norm(P - w, axis=1).min() > 1.7]
    look = {"bonds": s["bonds"], "carbonyl": s["carbonyl"]}; tied = lambda P: min(np.linalg.norm(P[0] - P[i]) for i in range(1, len(at)) if at[i] == "O") <= B.TOUCH[at[0]]

    def pick(kind, L, n, win=0.013):
        out = []
        for e, P in sorted(L, key=lambda t: t[0]):
            if e - min(t[0] for t in L) <= win and len(out) < n and old.fresh(name, kind, P, out):
                out.append(P)
        return out
    p = [r[:2] for r in pool.map(lambda X: x.opt(at, X, 1, 0), [X for P in N for X in put(P)]) if r and tied(r[1]) and not R.shape(look, list(zip(at, r[1])))["끊김"]]; pp = pick("p", p, np_)
    bb = []
    for r in pool.map(lambda X: x.opt(at, X, 0, 1), [X for P in N for g in (1, -1) for X in put(B.bent(P, cab, g))]):
        if r and r[2] and r[2][0] > 0.6 and tied(r[1]):
            k = R.shape(look, list(zip(at, r[1])))
            if not k["끊김"] and k["각"] < 350:
                bb.append(r[:2])
    pb = pick("b", bb, nb); say(f"  {name}: p 를 푼 것 {len(p)} → 새것 {len(pp)} · b 를 푼 것 {len(bb)} → 새것 {len(pb)}")
    U = B.uniq(at, [(e, P, "") for e, P in bb], 5, 0.010); bond = {k: v[:2] for k, v in s["bonds"].items()}; J = [(k, P) for k in ("c1", "e1", "c2", "e2") for _, P, _ in U]; W = list(pool.map(lambda t: meet(x, at, t[1], t[0], *bond[t[0]], ref[t[0]]), J)); S = [("p", None, 1, 1, P) for P in pp] + [("b", None, 0, 2, P) for P in pb]
    for k in ("c1", "e1", "c2", "e2"):
        w = sorted((r for r in W if r and r["k"] == k), key=lambda r: (r["h"] is None, r["h"] or 0)); mine = []
        for r in w:
            for P in r["P"]:
                open_ = [m for m, (i, j, r0) in s["bonds"].items() if m != k and np.linalg.norm(P[i] - P[j]) > R.RULE["broken"] * r0]
                if len(mine) < nt and not open_ and tied(P) and old.fresh(name, "t", P, mine, k):
                    mine.append(P)
        say(f"  {name} {k}: 훑은 길 {len(w)} · 만나는 자리 {sum(r['h'] is not None for r in w)} · 새 시작 {len(mine)}"); S += [("t", k, 0, 2, P) for P in mine]
    return S


def salt2(x, old, say):
    """짝을 이룬 염의 둘째 P — 이온 하나에만 붙은 F 와 어느 이온에도 안 붙은 F."""
    s = old.sp["na3_pf6_2"]; at = s["atoms"]; metal = s["metal"]; second = [k for k in s["bonds"] if s["bonds"][k][0] == max(v[0] for v in s["bonds"].values())]; J, S = [], []
    for X in old.get("na3_pf6_2", "p"):
        n = {k: sum(np.linalg.norm(X[s["bonds"][k][1]] - X[m]) < R.RULE["touch"]["Na"] for m in metal) for k in second}
        for want in (1, 0):
            c = sorted((k for k in second if n[k] == want), key=lambda k: min(np.linalg.norm(X[s["bonds"][k][1]] - X[m]) for m in metal))[:1]; J += [(k, want, X) for k in c]
    W = list(ThreadPoolExecutor(x.jobs).map(lambda t: meet(x, at, t[2], t[0], *s["bonds"][t[0]], top=1.4, m=29), J))
    for want in (1, 0):
        w = sorted((r for r, j in zip(W, J) if r and j[1] == want), key=lambda r: (r["h"] is None, r["h"] or 0)); mine = []
        for r in w:
            for P in r["P"]:
                if len(mine) < 2 and old.fresh("na3_pf6_2", "t", P, [q for *_, q in S] + mine, r["k"]):
                    mine.append(P); S.append(("t", r["k"], 0, 2, P))
        say(f"  na3_pf6_2 둘째 P · 이온 {want} 개에 붙은 F: 훑은 길 {len(w)} · 새 시작 {len(mine)}")
    return S


TODO = {"li_ec": [("e", "곁", True)], "na_vc": [("c", "곁", False)],      # 1 단계에 없던 자리. na_ec 는 네 조합 (c · e × 곁 · 반대) 을 다 훑어 보니 1 단계의 고비와 같은 자리로 모여 더하지 않는다 (12-31) · li_ec 와 na_vc 의 나머지 조합도 그렇다
        "na_fec": [("f", None, True)], "li_fec": [("f", None, True)]}


def make(a):
    os.makedirs(os.path.join(a.set, "starts")); os.makedirs(a.work); say = lambda t: print(t, flush=True); x = B.XTB(a.xtb, a.work, a.jobs); old = Old(a.base); sps, st, B.SMI = [], [], {**B.SMI, **RIGHT}

    def add(sp, S):
        if not S:                                                  # 새 꼴이 없으면 종도 안 넣는다
            return
        cnt = {}; sps.append({**sp, "cc": False})                   # 기준 계산은 여기서 안 돈다 — 1 단계와 모은 뒤 가장 낮은 것에만 (red_read.py need)
        for k, bond, q, m, P in S:
            c = cnt[(k, bond, m)] = cnt.get((k, bond, m), 0) + 1; i = f"{sp['name']}__{'' if sp['name'].startswith('g0r') or not sp['metal'] or sp['name'].endswith('_a') else 'n'}{k}{'e' if k == 'z' and m == 2 else ''}{c}" + (f"_{bond}" if bond else "")
            lone = [w for e, w in zip(sp["atoms"], P) if e in B.DM and min(np.linalg.norm(w - v) for f, v in zip(sp["atoms"], P) if f in "OF") > B.TOUCH[e]]
            if lone:
                raise SystemExit(f"⛔ {i}: 금속 이온이 산소나 F 에 붙어 있지 않다")
            P = P - P.mean(0); open(os.path.join(a.set, "starts", i + ".xyz"), "w", encoding="ascii", newline="\n").write(R.xyz_text(list(zip(sp["atoms"], P)), i)); st.append({"id": i, "species": sp["name"], "kind": k, "bond": bond, "q": q, "mult": m})
    want = lambda n: not a.only or n in a.only
    for n in ("dfdmc", "tfdmc"):
        if want("g0r_" + n):
            sp, S = B.bare(x, n, say, True); sp["name"] = "g0r_" + n; sp["cc"] = False; P = S[0][4]; nb = around(sp["atoms"], P); cf = [(min(i, j), max(i, j)) for i in range(len(P)) for j in nb(i) if sp["atoms"][i] == "C" and sp["atoms"][j] == "F"]
            sp["bonds"].pop("f"); sp["bonds"].update({("f", "f2", "f3")[k]: [i, j, round(float(np.linalg.norm(P[i] - P[j])), 4)] for k, (i, j) in enumerate(sorted(cf))})
            for *_, Q in S:
                if ends(sp["atoms"], around(sp["atoms"], Q)) != ENDS[n]:
                    raise SystemExit(f"⛔ g0r_{n}: 두 끝의 F 수가 논문과 다르다")
            add(sp, S)
    for n, todo in TODO.items():
        if want(n):
            add(old.sp[n], carbonate(x, old, n, todo, say))
    if want("na3_pf6_2"):
        add(old.sp["na3_pf6_2"], salt2(x, old, say))
    for n in ("na_emc", "na_dmc"):
        if want(n):
            add(old.sp[n], chain(x, old, n, say))
    for n in ("na_ec", "na_fec"):
        if want(n + "_a"):
            add({**old.sp[n], "name": n + "_a", "말": old.sp[n]["말"] + " · 전자가 Na 에 앉은 꼴 (온전한 기저)", "core": False, "cc": False}, [("a", None, 0, 2, old.get(n, "p")[0])])
    d = {"schema": "sib_red_set/v1", "단계": 1, "_설명": "SIB 환원 차례 · 보충 세트 (개정 1 ㄹ) 의 시작 구조 — 결과가 아니다. 1 단계의 결과를 열기 전에 지었다. 상태는 끝난 구조에서 다시 가른다. g0r_ = 논문의 구조로 다시 만든 기준 분자 · _a = 전자가 Na 에 앉은 꼴 (온전한 기저).",
         "만든_법": {"도구": "tools/sib/red_starts_more.py", "g-xTB": {"덩어리": B.XARGS, "맨 분자": B.XARGS + B.WET}}, "카드": old.doc["카드"], "앞_세트": {"폴더": "db/inputs/sib_reduction_2026_12_30", "봉인": old.seal}, "rule": R.RULE, "species": sps, "starts": st}
    open(os.path.join(a.set, "SET.json"), "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n"); h = R.seal(a.set); R.check(a.set); say(f"세트: 종 {len(sps)} · 시작 {len(st)} · 봉인 {h[:16]} · xtb {x.n} 번")


if __name__ == "__main__":
    A = argparse.ArgumentParser(); A.add_argument("cmd", choices=["make"]); A.add_argument("set"); A.add_argument("--base", required=True); A.add_argument("--xtb", required=True); A.add_argument("--work", required=True); A.add_argument("--jobs", type=int, default=3); A.add_argument("--only", nargs="*"); make(A.parse_args())
