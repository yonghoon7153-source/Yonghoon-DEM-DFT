#!/usr/bin/env python3
"""zn_bind.py — Zn 배터리 3 단계 (물 하나를 바인더로 바꾸는 에너지 · 카드 2 절 ①) 의 종 · 시작 구조 훑기 · 세트 · 돌리기 · 감시 · 교환의 셈. 표준 라이브러리만 쓴다 (search 만 xtb 와 rdkit 이 있어야 한다).

  python3 tools/zn/zn_bind.py list
  python3 tools/zn/zn_bind.py search --xtb /절대/xtb --out D [--species 이름…] [--jobs 4]             시작 구조 훑기 (클라우드에서 · 입력이 되기 전)
  python3 tools/zn/zn_bind.py build  <세트> --search D…                                              세트를 짓고 봉인한다 (세트 폴더의 이름은 SETS 에 있는 것만)
  python3 tools/zn/zn_bind.py check  <세트> [--approved]                                              봉인 · 규칙 · 구조 대조 (--approved: 카드 · 개정 1 · 개정 5 의 비준까지)
  python3 tools/zn/zn_bind.py run    <세트> --work W --orca /절대/orca [--species 이름…] [--np_cap 12] [--min_np 4] [--retry]
  python3 tools/zn/zn_bind.py status <세트> --work W [--width 150]
  python3 tools/zn/zn_bind.py read   <세트> --work W… [--step4 <4 단계의 판독 JSON>] [--json F]        종마다 고른 것 · 훑기 폭 + 교환의 표 + 황산 이온으로 우리 방법을 재는 말
  python3 tools/zn/zn_bind.py --selftest

짓기 · 돌리기 · 감시 · 종마다의 판독은 4 단계의 러너 zn_strip.py 에 이 단계의 종을 물려서 한다 (adopt). 고른 구조 하나에 붙는 덧잡은 단일점 둘 (Zn 반지름 1.39 Å · 혼성 범함수) 이다.

종 이름 = 토막[_w<Zn 에 붙은 물>[x][_out<밖의 물>]] · Zn 이 없으면 토막[_aq<곁의 물>]
  토막: cell = 셀룰로스 (메틸 4-O-메틸-β-셀로비오사이드) · pvdf = C₇H₁₀F₆ · so4 = 황산 이온 · coo = 사슬 1 의 –COO⁻ (아이소부티르산 이온) · paa3rr_d · paa3mm_d = 이웃한 –COO⁻ 둘 (사슬 3 · 하나씩 Zn 을 잡는다)
  예: cell_w5 = [Zn(H₂O)₅(셀룰로스)]²⁺ · so4_w5_out1 = 황산 이온이 Zn 에 바로 붙고 물 하나는 밖 · so4_w6x = 같은 원자인데 황산 이온이 물 여섯 밖에 있는 것 (x = 토막이 안 붙었다) · coo_aq2 = 맨 이온에 물 둘
훑는 법 · 점수 · 겹침 지우기 · 묶음은 zn_search.py 의 것 그대로다 (개정 1: Zn 이 붙은 종은 묶음마다 480 · 맨 토막은 120 · 넘기는 것 24). 여기서 더하는 것은 토막 · 놓는 법 · 꼴의 이름뿐이다.
꼴 = 끝난 구조에서 센다: w<붙은 물>o<밖의 물>_<토막의 무엇이 몇 개 붙었나>. 예: w5o0_O1 (토막의 산소 하나) · w5o0_F1 · w5o0_- (토막이 떨어졌다) · w4o0_O1+1 (–COO⁻ 둘이 하나씩).
  붙었다 = Zn–O · Zn–F < 2.60 Å (카드 2 절 ①).
셀룰로스는 두 고리가 다 의자 (4C1 · 곁가지가 수평) 인 배좌만 시작으로 쓴다 — 결정 셀룰로스의 꼴이고, 짧은 이완으로는 고리가 뒤집히지 않는다. RDKit 은 스무 개에 하나꼴로만 그렇게 만든다.

⛔ 이 도구가 못 하는 것
  · 바인더끼리의 순서를 말하지 않는다 (PAA 사슬 길이 · 배열 둘 · 확인 단일점이 다 모인 뒤).  · 전역 최저를 찾지 않는다 (zn_search.py 와 같다).
  · 황산 이온에서 벗어난 만큼을 다른 값에 옮기지 않는다 — 얼마나 벗어났는지만 적는다.
  · 셀룰로스는 토막 하나다 — 사슬 여럿이 나란한 결정 면이나 산화된 셀룰로스를 대신하지 않는다.
"""
import argparse
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zn_search as S  # noqa: E402
import zn_starts as T  # noqa: E402
import zn_strip as P  # noqa: E402
from zn_starts import CUT_FIRST, SMILES, add, bonded, dist, dot, mul, norm, perp, rand_unit, rot, sub, unit, water_at  # noqa: E402

RULE = {"L": 120, "ZnL": 480, "pass": 24}                                 # 개정 1 (결정 원장 D-2026-12-24-zn-binder-cluster-amend1) — 세트를 지을 때 원장과 대조한다
S_O = 1.75                                                               # 이보다 가까운 S · O 는 결합
CHAIR = 55.0                                                             # 고리 곁가지와 고리 평면 법선의 각 (°) 이 모두 이보다 크면 4C1 의자 (수평)
LIG = {"cell": (0, 51, "O"), "pvdf": (0, 23, "F"), "so4": (-2, 5, "O"), "coo": (-1, 13, "O"), "paa3rr_d": (-2, 30, "O"), "paa3mm_d": (-2, 30, "O")}      # 전하 · 원자 수 · 붙는 원소
SETS = {"zn_step3a_2026_12_28": ["so4_w5", "so4", "so4_w6x", "so4_w5_out1", "coo_aq2", "coo_w6x", "coo_w5_out1", "cell_w5", "cell"]}      # 세트 폴더 이름 → 도는 차례
NAME = re.compile(rf"({'|'.join(LIG)})(?:_w([0-6])(x)?(?:_out([1-3]))?|_aq([1-3]))?")


def parse(name):
    """이름 → {'kind', 'lig', 'q', 'in' · 'out' (물), 'off' (토막이 밖에 있나), 'main'} — 모르는 이름은 거부한다."""
    m = NAME.fullmatch(name)
    if not m:
        raise ValueError(f"모르는 종 이름 {name!r}")
    q, _, e = LIG[m[1]]; zn = m[2] is not None; i, o = int(m[2] or 0), int(m[4] or m[5] or 0)
    return {"name": name, "kind": "ZnL" if zn else "L", "lig": m[1], "q": q + 2 * zn, "in": i, "out": o, "off": bool(m[3]),
            "main": "free" if not zn else f"w{i}o{o}_" + ("-" if m[3] else "O1+1" if m[1].endswith("_d") else f"{e}1")}


def n_atoms(sp):
    return LIG[sp["lig"]][1] + 3 * (sp["in"] + sp["out"]) + (sp["kind"] == "ZnL")


# ── 꼴 ──────────────────────────────────────────────────────────────────────
def held(atoms, i):
    """산소 i 를 물이 아닌 것으로 만드는 이웃 (C · S) 의 번호들."""
    p = atoms[i][1]
    return [j for j, (e, q) in enumerate(atoms) if (e == "C" and bonded("O", p, "C", q)) or (e == "S" and dist(p, q) < S_O)]


def shape(atoms):
    """끝난 구조의 꼴. 카복실기가 둘 넘는 토막은 카복실기마다 산소 몇이 붙었는지 적고, 산 (–COOH) 이 붙었으면 h 를 단다: O1+1 = –COO⁻ 둘이 하나씩 · O1+1h = 하나는 –COOH."""
    z = next((p for e, p in atoms if e == "Zn"), None)
    if z is None:
        return "free"
    inn = out = F = 0; group = {}                                         # {붙들고 있는 원자들: [산소마다 (붙었나, H 가 있나)]}
    for i, (e, p) in enumerate(atoms):
        near = dist(p, z) < CUT_FIRST
        if e == "F":
            F += near
        elif e == "O":
            h = tuple(held(atoms, i))
            if h:
                group.setdefault(h, []).append((near, any(f == "H" and bonded("O", p, "H", q) for f, q in atoms)))
            else:
                inn, out = inn + near, out + (not near)
    acid = [g for h, g in group.items() if len(h) == 1 and len(g) == 2 and atoms[h[0]][0] == "C"]
    n = sum(x for g in group.values() for x, _ in g); on = sorted((f"{sum(x for x, _ in g)}{'h' * any(y for _, y in g)}" for g in acid if any(x for x, _ in g)), key=lambda x: (-int(x[0]), x))
    lab = "+".join(on) if len(acid) > 1 and sum(int(x[0]) for x in on) == n else str(n)
    return f"w{inn}o{out}_" + (("O" + lab) * (n > 0) + f"F{F}" * (F > 0) or "-")


_state, _bonds, S0 = S.state_of, S.bonds, S.parse_name                   # S0 = 2 단계의 이름 읽기 (–COO⁻ 토막을 만들 때만 쓴다)


def bonds(atoms):
    """zn_search.bonds 에 S–O 를 더한 것."""
    return _bonds(atoms) | {(i, j) for j, (f, q) in enumerate(atoms) for i, (e, p) in enumerate(atoms[:j]) if {e, f} == {"S", "O"} and dist(p, q) < S_O}


def state_of(kind, before, after):
    """→ 꼴 · 또는 버리는 까닭."""
    s = _state("free", before, after)
    return s if s.startswith("✗") else "✗ 결합이 바뀜" if bonds(before) != bonds(after) else shape(after)


# ── 토막 ────────────────────────────────────────────────────────────────────
def flat(at, rings):
    """고리마다 곁가지 (수소 빼고) 와 고리 평면 법선의 각 가운데 가장 작은 것 (°) — 크면 다 수평이다."""
    low = 90.0
    for r in rings:
        c = [sum(at[i][1][k] for i in r) / len(r) for k in range(3)]; v = [sub(at[i][1], c) for i in r]
        n = unit([sum(T.cross(v[i], v[(i + 1) % len(r)])[k] for i in range(len(r))) for k in range(3)])      # 고리를 도는 차례의 넓이 벡터
        for i in r:
            if at[i][0] == "C":
                for j, (e, p) in enumerate(at):
                    if j not in r and e != "H" and bonded("C", at[i][1], e, p):
                        low = min(low, math.degrees(math.acos(min(1.0, abs(dot(unit(sub(p, at[i][1])), n))))))
    return low


def rd_piece(lig, seed):
    """RDKit 배좌 하나 → 원자 목록."""
    if lig == "so4":
        return [("S", [0.0, 0.0, 0.0])] + [("O", mul(unit(v), 1.49)) for v in ([1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1])]
    if lig == "coo":
        return S.rd_ligand(S0("paa1_m"), seed)
    from rdkit import Chem
    from rdkit.Chem import AllChem
    if lig.startswith("paa3"):
        return two_ions(lig[4:6], seed)
    m = Chem.AddHs(Chem.MolFromSmiles(SMILES["cellobiose_me2" if lig == "cell" else "pvdf3"])); rng = random.Random(seed)
    ps = AllChem.srETKDGv3() if lig == "cell" else AllChem.ETKDGv3(); rings = [list(r) for r in m.GetRingInfo().AtomRings()]
    for _ in range(3000):
        ps.randomSeed = rng.randrange(1, 2 ** 30)
        if AllChem.EmbedMolecule(m, ps) != 0:
            continue
        c = m.GetConformer(); at = [(a.GetSymbol(), list(c.GetAtomPosition(a.GetIdx()))) for a in m.GetAtoms()]
        if flat(at, rings) > CHAIR or not rings:
            return at
    raise RuntimeError(f"{lig}: 의자 배좌를 못 만들었다")


def two_ions(tact, seed):
    """사슬 3 의 이웃한 –COOH 둘 (가운데와 한쪽 끝) 에서 H 를 뗀 토막."""
    rng = random.Random(seed)
    for _ in range(200):
        at = S.rd_ligand({"name": "paa3", "kind": "L", "n": 3, "tact": tact, "state": "m", "q": -1}, rng.randrange(1, 2 ** 30))      # 맨 앞 셋이 가운데 –COO⁻
        hs = [i for i, (e, p) in enumerate(at) if e == "H" and any(f == "O" and bonded("H", p, "O", q) for f, q in at)]
        if len(hs) != 2:
            continue
        del at[rng.choice(hs)]
        return at
    raise RuntimeError("이온 둘인 토막을 못 만들었다")


# ── 놓기 ────────────────────────────────────────────────────────────────────
def fill(a, n, r, w, near, rng):
    """원점의 Zn 둘레에 물 n 개를 난수 방향으로 (첫 껍질이면 이미 붙은 것과 62° 넘게) — 못 놓으면 None."""
    for _ in range(n):
        for _t in range(400):
            u = rand_unit(rng)
            if r < 3 and any(dot(u, unit(p)) > math.cos(math.radians(62)) for e, p in a if e in "OF" and norm(p) < 2.7):
                continue
            m = water_at(mul(u, r + rng.uniform(-w, w)), u, perp(u, rand_unit(rng)))
            if all(dist(p, q) >= near for _, p in m for e, q in a if e != "Zn"):
                a = a + m
                break
        else:
            return None
    return a


def seat(at, i, rng):
    """토막의 원자 i 를 2.10 Å 에 둔 Zn 의 자리 — 결합의 반대쪽을 난수로 기울여서. 다른 원자가 가까우면 None."""
    nb = [j for j in range(len(at)) if j != i and (bonded(*at[i], *at[j]) or {at[i][0], at[j][0]} == {"S", "O"} and dist(at[i][1], at[j][1]) < S_O)]
    out = [0.0, 0.0, 0.0]
    for j in nb:
        out = add(out, unit(sub(at[i][1], at[j][1])))
    u = rot(perp(unit(out), rand_unit(rng)), math.radians(rng.uniform(0, 45) if len(nb) > 1 else rng.uniform(20, 70)), unit(out))
    z = add(at[i][1], mul(u, 2.10))
    return z if all(dist(z, p) > (2.2 if e == "H" else 2.55) for j, (e, p) in enumerate(at) if j != i) else None


def bridge(at, rng):
    """–COO⁻ 둘의 산소 하나씩에서 똑같이 2.05 Å 떨어진 Zn 자리 (두 산소 사이의 원 위에서 난수로)."""
    ion = [i for i, (e, _) in enumerate(at) if e == "O" and not any(f == "H" and bonded("O", at[i][1], "H", q) for f, q in at)]
    grp = {}
    for i in ion:
        for c in held(at, i):
            grp.setdefault(c, []).append(i)
    grp = [g for g in grp.values() if len(g) == 2]
    if len(grp) != 2:
        return None
    p, q = (at[rng.choice(g)][1] for g in grp); d = dist(p, q)
    if not 2.5 < d < 4.0:
        return None
    x = unit(sub(q, p)); z = add(mul(add(p, q), 0.5), mul(rot(x, rng.uniform(0, 2 * math.pi), perp(x, rand_unit(rng))), math.sqrt(2.05 ** 2 - d * d / 4)))
    return z if sum(dist(z, r) < (2.2 if e == "H" else 2.5) for e, r in at) == 2 else None


def beside(a, at, rng):
    """[Zn(H₂O)₆] 곁 (Zn 에서 토막의 중심까지 4.0 – 5.0 Å) 에 토막을 통째로 — 못 놓으면 None."""
    c = [sum(p[k] for _, p in at) / len(at) for k in range(3)]
    for _ in range(300):
        ax, an, u = rand_unit(rng), rng.uniform(0, 2 * math.pi), mul(rand_unit(rng), rng.uniform(4.0, 5.0))
        m = [(e, add(rot(ax, an, sub(p, c)), u)) for e, p in at]
        if all(dist(p, q) >= (1.6 if "H" in (e, f) else 2.5) for e, p in m for f, q in a):
            return a[:1] + m + a[1:]
    return None


def place(sp, seed):
    """시작 하나 — 원자 차례는 Zn · 토막 · 물."""
    rng = random.Random(seed + 1)
    for t in range(400):
        at = rd_piece(sp["lig"], seed if t == 0 else rng.randrange(1, 2 ** 30))
        if sp["kind"] == "L":
            a = list(at)                                                  # 물마다 이온의 산소 하나를 골라 2.75 Å 에 · H 하나가 그 산소를 보게
            for _w in range(sp["out"]):
                o = at[rng.choice([i for i, (e, _) in enumerate(at) if e == "O"])][1]; u = rand_unit(rng); w = add(o, mul(u, 2.75)); h1 = add(w, mul(u, -0.97)); v = perp(u, rand_unit(rng))
                h2 = add(w, rot(v, math.radians(104.5), mul(u, -0.97)))
                if any(dist(p, q) < (1.6 if q is o else 2.0) for p in (w, h1, h2) for e, q in a):
                    break
                a += [("O", w), ("H", h1), ("H", h2)]
            else:
                return a
            continue
        ds, zero = [i for i, (e, _) in enumerate(at) if e == LIG[sp["lig"]][2]], [("Zn", [0.0, 0.0, 0.0])]
        for _ in range(30):
            if sp["off"]:
                a = fill(zero, sp["in"], 2.08, 0.03, 1.75, rng); a = a and beside(a, at, rng)
            else:
                z = bridge(at, rng) if sp["lig"].endswith("_d") else seat(at, rng.choice(ds), rng)
                a = z and fill(zero + [(e, sub(p, z)) for e, p in at], sp["in"], 2.08, 0.03, 1.75, rng)
            a = a and fill(a, sp["out"], 3.9, 0.3, 1.65, rng)
            if a and not S.squeezed(a):
                return a
    raise RuntimeError(f"{sp['name']}: Zn 이나 물을 놓을 자리가 없다")


def _one(job):
    """zn_search._one 과 같고 놓는 법 · 꼴만 여기 것이다."""
    xtb, sp, how, (batch, k, a) = job
    out = {"batch": batch, "k": k, "e": None, "s": None, "atoms": None, "ver": ""}
    try:
        a = place(sp, S.seed_of(sp["name"], batch, k)) if a is None else a
        r = S.relax(xtb, a, sp["q"], how)
        st = state_of(sp["kind"], a, r[0] if r else None)
        if r:
            out.update(e=r[1], atoms=r[0], ver=r[2])
        if not st.startswith("✗"):
            out["s"] = S.score(xtb, r[0], sp["q"])
            st = "✗ 점수를 못 냄" if out["s"] is None else st
    except RuntimeError as e:
        st = f"✗ 시작 못 만듦 ({e})"
    return dict(out, state=st)


def search(xtb, out, todo, jobs, k=None, top=None):
    """종마다 zn_search.run 을 — Zn 이 붙은 종은 두 걸음으로."""
    keep, bad = {n: getattr(S, n) for n in ("parse_name", "n_atoms", "_one", "MAIN")}, 0
    try:
        S.n_atoms, S._one = n_atoms, _one
        for name in todo:
            sp = parse(name); S.parse_name = parse
            S.MAIN = {**keep["MAIN"], sp["kind"]: sp["main"]}
            bad |= S.run(xtb, out, [name], k or RULE[sp["kind"]], top or RULE["pass"], jobs, {"_도구": "tools/zn/zn_bind.py (zn_search.py 를 부른다)"}, two_step=True)
    finally:
        for n, v in keep.items():
            setattr(S, n, v)
    return bad


# ── 세트 · 러너 · 판독 (zn_strip.py 의 것을 이 단계의 종으로) ─────────────────
def adopt(order):
    """zn_strip 이 이 단계의 종 · 꼴 · 덧잡으로 짓고 · 돌리고 · 읽게 한다. 받는 종은 없고, 덧잡은 고른 구조의 단일점 둘 (Zn 반지름 1.39 Å · 혼성 범함수) 이다."""
    P.TOOL, P.STAGE, P.TITLE, P.LATER = "tools/zn/zn_bind.py", "3", "3 단계 (물 하나를 바인더로 바꾸기)", "교환 에너지를 셈한다 (말하는 규칙은 계산 전에 적었다)"
    P.parse, P.n_atoms, P.shape, P.place, P.search = parse, n_atoms, shape, place, search
    P.ORDER, P.SEARCHED, P.GIVEN, P.extra_of = list(order), list(order), {}, lambda n: ["rz"] * (parse(n)["kind"] == "ZnL") + ["hy"]
    P.F.state_of = P.state_of = state_of


def of(root):
    n = os.path.basename(os.path.abspath(root))
    if n not in SETS:
        raise P.Refuse(f"모르는 세트 이름 {n!r} — SETS 에 있는 것만 짓고 돌린다")
    return SETS[n]


EARLY = "D-2026-12-28-zn-binder-cluster-amend5"                          # 사슬 길이를 정하기 전에 이 세트를 먼저 돌린다는 사용자 결정


def allowed(name):
    """개정 5 가 비준돼 있고 거기 적힌 세트 · 종이 이것인가 — 아니면 거부 (카드와 개정 1 은 러너가 따로 본다)."""
    d = next((x for x in P.load(P.Z.LEDGER)["decisions"] if x.get("id") == EARLY), {}); m = d.get("machine") or {}
    if d.get("decision_state") != "active" or (d.get("ratification") or {}).get("state") != "ratified" or m.get("set") != f"db/inputs/{name}" or m.get("species") != SETS[name]:
        raise P.Refuse(f"결정 원장의 {EARLY} 가 비준돼 있지 않거나 세트 · 종이 다르다 — 3 단계를 사슬 길이보다 먼저 돌리려면 그 결정이 있어야 한다")
    return EARLY


K = ("E", "G", "반지름E", "혼성E")
EXP = 0.0062                                                             # eV — 포화 ZnSO₄ 의 맞닿은 쌍 44 : 물 낀 쌍 56 (yang2020 · Raman 봉우리 나누기) 을 −kT ln(44/56) 로 바꾼 것 · '0 근처' 라는 눈금으로만 쓴다
NEAR = 0.10                                                              # eV — '맞는다' 고 볼 폭 (물속 교환 에너지가 프로그램에 따라 0.1 eV 쯤 다르다 · 개정 1 ⑤ 의 문턱과 같다)


def known(step4=None):
    """앞 단계의 값 (Eh): w6 · h2o = 0 단계 · coo · coo_w5 = 2 단계 첫 묶음 (사슬 1 의 –COO⁻). 확인 단일점 둘 (Zn 반지름 · 혼성) 은 4 단계의 판독 JSON 이 있을 때만."""
    f = lambda j: P.load(os.path.join(P.REPO, P.RAW0, j, "receipt.json"))["summary"]
    v = {n: {"E": f(j)["E"], "G": f(j)["G"], "반지름E": None, "혼성E": None, "폭": 0.0} for n, j in (("w6", "zn_w6_r2_smd"), ("h2o", "h2o_r2_smd"))}
    for r in P.load(os.path.join(P.REPO, "db/properties/zn_step2_first_set_reading_2026_12_28.json"))["도구_출력 (에너지 단위 Eh)"]:
        n = {"paa1_m": "coo", "zn_paa1_m": "coo_w5"}.get(r["종"])
        if n:
            v[n] = {"E": r["답"]["E"], "G": r["답"]["G"], "반지름E": None, "혼성E": None, "폭": r["고른_것"]["카드"]["훑기_폭_eV"]}
    for n, x in P.values((step4 or {}).get("종", [])).items():
        if n in ("w6", "h2o", "coo_w5"):
            v[n].update(반지름E=x["반지름E"] if n != "h2o" else v[n]["E"], 혼성E=x["혼성E"])
    v["h2o"]["반지름E"] = v["h2o"]["E"]                                      # 물 · 맨 이온에는 Zn 이 없다 — 반지름을 바꿔도 같은 값
    return v


def table(v):
    """→ 줄 목록 {'식', 'E' · 'G' · '반지름E' · '혼성E' (eV), '폭'}. 물이 나오는 식의 ΔG 에는 물 하나마다 +0.103 eV (액체 물 55.34 M) 를 더한다."""
    v = {n: dict(x, 반지름E=x["E"] if not re.search(r"w\d", n) else x["반지름E"]) for n, x in v.items()}

    def row(name, right, left, water=0):
        out = {"식": name}
        for k in K:
            a = [v.get(n, {}).get(k) for n in right + left] + [v["h2o"][k]] * bool(water)
            out[k] = None if None in a else (sum(a[:len(right)]) - sum(a[len(right):len(right + left)]) + (water * v["h2o"][k] if water else 0)) * P.EV + water * P.STD_W * (k == "G")
        w = [v[n]["폭"] for n in right + left if n in v]; out["폭"] = None if len(w) < len(right + left) or None in w else max(w)
        return out
    L = []
    for lig, ko in (("so4", "황산 이온"), ("coo", "–COO⁻")):
        L += [row(f"{ko}: 물 낀 쌍 → 맞닿은 쌍 (나온 물은 둘째 껍질에)", [f"{lig}_w5_out1"], [f"{lig}_w6x"]), row(f"{ko}: 물 낀 쌍 → 맞닿은 쌍 + 물", [f"{lig}_w5"], [f"{lig}_w6x"], 1),
              row(f"{ko}: 교환 (떨어진 이온에서 · 카드의 식)", [f"{lig}_w5"], ["w6", lig], 1)]
    return L + [row("–COO⁻: 교환 (물 둘을 단 이온에서)", ["coo_w5"], ["w6", "coo_aq2"], 3), row("셀룰로스: 교환 (카드의 식)", ["cell_w5"], ["w6", "cell"], 1)]


def verdict(rows):
    """황산 이온의 짝으로 우리 방법을 재는 말 — 결과 전에 정한 규칙: 조성이 같은 식 (첫 줄) 의 ΔG 가 잰 눈금에서 0.10 eV 안인가."""
    a = rows[0]
    if a["G"] is None or a["폭"] is None:
        return "아직 — 황산 이온 짝의 값이 없다"
    d, thr = a["G"] - EXP, max(NEAR, a["폭"])
    if abs(d) <= thr:
        return f"잰 눈금 (0 근처) 에서 {d:+.2f} eV — 폭 {thr:.2f} eV 안이다"
    return f"잰 눈금 (0 근처) 에서 {d:+.2f} eV — 폭 {thr:.2f} eV 밖이다: 우리 방법은 음이온의 산소를 물보다 {'덜' if d > 0 else '더'} 좋아한다. 값을 옮기지 않고, –COO⁻ 가 낀 문장은 이만큼 옮겨도 그대로일 때만 쓴다"


def show(rows):
    f = lambda x: "     —" if x is None else f"{x:+7.3f}"
    return ["식 (eV · 음수 = 오른쪽이 좋다)                              ΔE      ΔG    ΔE[Zn 1.39 Å]  혼성 ΔE   훑기 폭"] + \
        [f"  {r['식']:<48s} " + "  ".join(f(r[k]) for k in K) + "   " + ("—" if r["폭"] is None else f"{r['폭']:.3f}") for r in rows] + ["  → " + verdict(rows), "  ⛔ 셀룰로스와 PAA 의 순서는 여기서 말하지 않는다 (사슬 길이 · 배열 둘 · 확인 단일점이 다 모인 뒤)"]


# ── selftest ────────────────────────────────────────────────────────────────
def selftest():
    import contextlib
    import io
    import json
    import shutil
    import tempfile
    ok = bad = 0

    def chk(c, m):
        nonlocal ok, bad
        print(("  ⭕ " if c else "  ⛔ ") + m)
        ok, bad = ok + bool(c), bad + (not c)

    def refuses(f, exc):
        try:
            f()
        except exc:
            return True
        return False
    global rd_piece
    real, D0 = rd_piece, os.path.join(os.path.dirname(os.path.dirname(HERE)), "db/inputs/zn_binder_cluster_2026_12_23/starts")
    # rdkit 없이 — 0 단계 폴더의 토막 (셀룰로스는 아래 ④ 의 까닭으로 자리 놓기 시험에만 쓴다)
    F_ = {"cell": "cellobiose_me2", "pvdf": "pvdf3", "paa3rr_d": "paa3_coo_rr", "paa3mm_d": "paa3_coo_rr"}

    def fake(lig, seed):
        if lig == "so4":
            return real(lig, seed)
        if lig == "coo":
            return S.fake_ligand(None, seed)
        at = T.read_xyz(os.path.join(D0, F_[lig] + ".xyz")); r = random.Random(seed); ax, an = rand_unit(r), r.uniform(0, 6)
        at = [(e, rot(ax, an, p)) for e, p in at]
        if lig.endswith("_d"):                                            # 산 둘 가운데 하나에서 H 를 떼고 · –COO⁻ 둘이 마주 보게 등뼈를 접을 수는 없으니 놓기는 pair 로 따로 본다
            hs = [i for i, (e, p) in enumerate(at) if e == "H" and any(f == "O" and bonded("H", p, "O", q) for f, q in at)]
            del at[r.choice(hs)]
        return at
    rd_piece = fake
    try:
        # ① 이름 · 전하 · 원자 수
        want = {"so4_w5": (0, 21, "w5o0_O1"), "so4_w6x": (0, 24, "w6o0_-"), "so4_w5_out1": (0, 24, "w5o1_O1"), "coo_w6x": (1, 32, "w6o0_-"), "cell": (0, 51, "free"), "cell_w5": (2, 67, "w5o0_O1"), "cell_w4_out1": (2, 67, "w4o1_O1"), "pvdf": (0, 23, "free"), "pvdf_w5": (2, 39, "w5o0_F1"), "paa3rr_d": (-2, 30, "free"), "paa3mm_d_w4": (0, 43, "w4o0_O1+1"), "coo_aq2": (-1, 19, "free")}
        chk(all((parse(n)["q"], n_atoms(parse(n)), parse(n)["main"]) == v for n, v in want.items()), "이름: 전하 · 원자 수 · 주 꼴")
        chk(all(refuses(lambda x=x: parse(x), ValueError) for x in ("cellulose_w5", "zn_cell", "paa3rr_m", "so4_w7", "so4_out1", "so4_w5_aq1", "")), "⛔음성: 모르는 이름을 거부")
        # ② 놓기
        for n in ("so4_w5", "so4_w6x", "so4_w5_out1", "coo_w6x", "cell_w5", "pvdf_w5", "cell", "coo_aq2"):
            sp = parse(n); at = [place(sp, 100 + i) for i in range(12)]
            chk(all(len(x) == n_atoms(sp) for x in at) and sum(shape(x) == sp["main"] for x in at) >= 10 and at[0] == place(sp, 100) != at[1], f"놓기 {n}: 원자 수 · 주 꼴 · 씨앗마다 다르고 같은 씨앗은 같다")
        y = [place(parse("coo_aq2"), i) for i in range(12)]
        chk(all(sum(min(dist(a[j][1], a[k][1]) for k in (1, 2)) < 1.85 for j in range(13, 19) if a[j][0] == "H") == 2 for a in y), "놓기: –COO⁻ 곁의 물 둘이 저마다 수소 하나로 이온의 산소를 본다")
        x = [place(parse("cell_w5"), i) for i in range(40)]
        chk(all(min(dist(a[0][1], p) for e, p in a[1:] if e == "H") > 2.2 for a in x) and all(sorted(dist(a[0][1], p) for e, p in a[1:52] if e == "O")[0] < 2.11 for a in x), "놓기: 고른 산소가 2.10 Å 에 있고 Zn 에 너무 가까운 수소가 없다")
        chk(all(2.04 < dist(a[0][1], p) < 2.12 for a in x for e, p in a[52:] if e == "O"), "놓기: 물 다섯이 다 2.05 – 2.11 Å 에 있다")
        far = [min(dist(p, q) for i, (e, p) in enumerate(a[:52]) for f, q in a[52:]) for a in x]
        chk(min(far) > 1.5, "놓기: 물이 토막과 겹치지 않는다")
        o = [place(parse("so4_w6x"), i) for i in range(30)]
        chk(all(3.95 < dist(a[0][1], a[1][1]) < 5.05 and min(dist(p, q) for _, p in a[1:6] for _, q in a[6:]) >= 1.6 for a in o), "놓기: 밖에 두는 토막은 Zn 에서 4 – 5 Å 에 있고 물과 겹치지 않는다")
        # ③ –COO⁻ 둘 — 마주 보는 이온 둘을 손으로 놓고
        ion = lambda o, s: [("C", add(o, [0.0, s * 1.25, 0.0])), ("O", o), ("O", add(o, [1.1, s * 1.9, 0.0])), ("H", add(o, [-0.9, s * 1.9, 0.0]))]      # 폼산 이온 꼴
        pair = ion([0.0, 1.55, 0.0], 1) + ion([0.0, -1.55, 0.0], -1); r_ = random.Random(3); zs = [z for z in (bridge(pair, r_) for _ in range(200)) if z]
        near = lambda z, i: abs(dist(z, pair[i][1]) - 2.05) < 1e-9
        chk(len(zs) > 10 and all((near(z, 1) or near(z, 2)) and (near(z, 5) or near(z, 6)) for z in zs) and len({round(z[0], 3) for z in zs}) > 5, "–COO⁻ 둘 사이: 산소 하나씩에서 똑같이 2.05 Å · 자리가 여럿이다")
        chk(bridge(pair[:4], r_) is None and bridge(pair[:4] + ion([0.0, -4.0, 0.0], -1), r_) is None, "⛔음성: 이온이 하나거나 둘이 너무 멀면 놓지 않는다")
        a = [("Zn", zs[0])] + pair; w = shape(a); acid = pair[:4] + pair[4:] + [("H", add(pair[6][1], [0.96, 0.0, 0.0]))]
        chk(w == "w0o0_O1+1" and shape([("Zn", [0.0, 0.0, 0.0])] + acid).endswith("O1+1h"), "꼴: 카복실기마다 하나씩이면 O1+1 · 그 하나가 산이면 h 가 붙어 주 꼴이 아니다")
        chel = [("Zn", [2.12, 1.64, 0.0])] + pair
        chk(shape(chel) == "w0o0_O2", "⛔음성: 한 카복실기의 산소 둘이 붙은 것은 O1+1 이 아니다")
        # ④ 꼴 · 버리기
        s = place(parse("so4_w5"), 1); u = unit(s[6][1]); off = [(e, add(p, mul(u, 1.7))) if 6 <= i < 9 else (e, p) for i, (e, p) in enumerate(s)]
        chk(shape(s) == "w5o0_O1" and state_of("ZnL", s, off) == "w4o1_O1" and state_of("ZnL", s, None) == "✗ 이완 실패", "꼴은 끝난 구조에서 센다 — 물 하나가 멀어지면 w4o1_O1")
        gone = [(e, add(p, [9.0, 9.0, 9.0])) if 1 <= i < 6 else (e, p) for i, (e, p) in enumerate(s)]
        chk(state_of("ZnL", s, gone) == "w5o0_-", "⛔음성: 토막이 떨어지면 - 로 적는다")
        cut = [(e, add(p, mul(unit(sub(p, s[1][1])), 0.6))) if i == 3 else (e, p) for i, (e, p) in enumerate(s)]
        chk(state_of("ZnL", s, cut) == "✗ 결합이 바뀜", "⛔음성: 황산 이온의 S–O 가 끊기면 버린다")
        h = next(i for i, (e, _) in enumerate(s) if e == "H"); mv = [(e, add(s[2][1], [0.6, 0.6, 0.4])) if i == h else (e, p) for i, (e, p) in enumerate(s)]
        chk(state_of("ZnL", s, mv).startswith("✗"), "⛔음성: 물의 양성자가 황산으로 옮겨 가면 버린다")
        f = place(parse("pvdf_w5"), 2); z = f[0][1]; k = min((i for i in range(1, 24) if f[i][0] == "F"), key=lambda i: dist(f[i][1], z))
        chk(shape(f) == "w5o0_F1" and shape([(e, add(p, mul(unit(sub(f[k][1], z)), 0.8))) if 1 <= i < 24 else (e, p) for i, (e, p) in enumerate(f)]) == "w5o0_-", "꼴: F 는 2.60 Å 안에 있을 때만 붙은 것으로 센다")
        # ⑤ 고리 — 의자 (사이클로헥세인 꼴에 곁가지 여섯) 와 배
        ring = lambda up: [("C", [1.45 * math.cos(math.pi * i / 3), 1.45 * math.sin(math.pi * i / 3), 0.25 * (-1) ** i]) for i in range(6)] + [("O", [2.75 * math.cos(math.pi * i / 3), 2.75 * math.sin(math.pi * i / 3), -0.15 * (-1) ** i]) if i not in up else ("O", [1.55 * math.cos(math.pi * i / 3), 1.55 * math.sin(math.pi * i / 3), 1.66 * (-1) ** i]) for i in range(6)]
        axial = [("H", add(p, [0.0, 0.0, 1.09 * (-1) ** i])) for i, (_, p) in enumerate(ring(())[:6])]                                          # 의자에서는 수소가 수직이다
        c0, c1 = flat(ring(()) + axial, [list(range(6))]), flat(ring((2,)), [list(range(6))])
        chk(c0 > 65 and c1 < 20, "고리: 곁가지가 다 수평이면 통과 (수직인 수소는 안 센다) · 하나만 수직이어도 걸린다")
        old = T.read_xyz(os.path.join(D0, "cellobiose_me2.xyz"))
        chk(max(flat(old, [r]) for r in six(old)) < 25 and len(six(old)) == 2, "⛔음성: 12-23 에 만든 셀룰로스 토막은 두 고리가 다 배 꼴이라 이 도구의 시작이 못 된다")
        # ⑥ 훑기 — 가짜 xtb
        W = tempfile.mkdtemp(prefix="zn_bind_t_")
        try:
            fx = os.path.join(W, "xtb"); open(fx, "w").write(S.FAKE_XTB.replace("{py}", sys.executable).replace('"%.6f" % (float(r[1]) + 0.5)', "r[1]")); os.chmod(fx, 0o755); keep = (S.parse_name, S.n_atoms, S._one, S.MAIN)
            with contextlib.redirect_stdout(io.StringIO()):
                rc = search(fx, W, ["so4_w5", "pvdf_w5", "coo_aq2"], 2, k=20, top=4)
            d = {n: json.load(open(os.path.join(W, n, "SEARCH.json"), encoding="utf-8")) for n in ("so4_w5", "pvdf_w5", "coo_aq2")}
            chk(rc == 0 and [d[n]["주_꼴"] for n in d] == ["w5o0_O1", "w5o0_F1", "free"] and all("zn_bind.py" in d[n]["_도구"] for n in d) and "두_걸음" in d["pvdf_w5"] and "두_걸음" not in d["coo_aq2"] and d["so4_w5"]["원자수"] == 21, "훑기: 종마다 제 주 꼴 · Zn 이 붙은 종만 두 걸음")
            chk((S.parse_name, S.n_atoms, S._one, S.MAIN) == keep, "훑기가 끝나면 zn_search 의 이름 읽기 · 주 꼴이 제자리로 돌아온다")
        finally:
            shutil.rmtree(W, ignore_errors=True)
        # ⑦ 표 · 말
        ev = P.EV; v = {n: dict(E=e / ev, G=(e + 0.5) / ev, 반지름E=(e - 1.0) / ev if "w" in n else None, 혼성E=(e - 5.0) / ev, 폭=0.04 if n == "so4_w6x" else 0.01) for n, e in (("w6", -60.0), ("h2o", -10.0), ("so4", -20.0), ("so4_w5", -71.0), ("so4_w6x", -80.5), ("so4_w5_out1", -80.4), ("coo", -30.0), ("coo_w5", -80.7), ("coo_w6x", -90.0), ("coo_w5_out1", -90.2), ("coo_aq2", -50.6), ("cell", -40.0), ("cell_w5", -89.9))}
        R_ = {r["식"]: r for r in table(v)}; G_ = lambda s: next(r for k, r in R_.items() if k.startswith(s)); eq = lambda x, y: x is not None and abs(x - y) < 1e-9
        a_, b_, c_, d_, e_ = G_("황산 이온: 물 낀 쌍 → 맞닿은 쌍 ("), G_("황산 이온: 물 낀 쌍 → 맞닿은 쌍 +"), G_("황산 이온: 교환"), G_("–COO⁻: 교환 (물 둘"), G_("셀룰로스")
        chk(eq(a_["E"], 0.1) and eq(a_["G"], 0.1) and eq(b_["E"], -0.5) and eq(b_["G"], 0.0 + P.STD_W) and eq(c_["E"], -1.0) and eq(c_["G"], -1.0 + P.STD_W) and eq(d_["E"], -0.1) and eq(d_["G"], 0.9 + 3 * P.STD_W) and eq(e_["E"], 0.1), "표: 다섯 꼴의 식 · 나온 물마다 농도 몫 하나")
        chk(eq(c_["반지름E"], -1.0) and a_["폭"] == b_["폭"] == 0.04 and c_["폭"] == 0.01 and eq(a_["반지름E"], 0.1) and eq(e_["혼성E"], 0.1), "표: 물 · 맨 이온에는 반지름을 바꾼 값이 따로 없다 (같은 값을 쓴다) · 폭은 그 식의 종 가운데 가장 넓은 것")
        x_ = {n: dict(y, 혼성E=None) if n == "w6" else y for n, y in v.items() if n != "so4_w5"}; N_ = {r["식"][:12]: r for r in table(x_)}
        chk(N_["황산 이온: 교환 (떨"]["E"] is None and N_["황산 이온: 교환 (떨"]["폭"] is None and N_["셀룰로스: 교환 (카드"]["혼성E"] is None and eq(N_["셀룰로스: 교환 (카드"]["E"], 0.1) and "—" in "\n".join(show(table(x_))), "⛔음성: 빠진 값은 빈칸으로 둔다")
        y_ = table({n: dict(y, 혼성E=None) if n in ("h2o", "w6") else y for n, y in v.items()}); h_ = [r["혼성E"] is not None for r in y_]      # 4 단계의 확인 값이 아직 없을 때
        chk(h_ == [True, False, False, True, False, False, False, False] and eq(y_[0]["혼성E"], 0.1), "표: 4 단계의 값이 없어도 멈추지 않는다 — 조성이 같은 짝의 혼성 값은 내고, 물 · Zn(H₂O)₆ 이 드는 식만 빈칸")
        w_ = lambda g, wide=0.01: verdict([{"G": g, "폭": wide}])
        chk("안이다" in w_(0.10) and "안이다" in w_(-0.09) and "더 좋아한다" in w_(-0.10) and "덜 좋아한다" in w_(0.12) and "안이다" in w_(0.12, 0.13) and w_(None).startswith("아직") and w_(0.0, None).startswith("아직") and abs(EXP + 0.025693 * math.log(44 / 56)) < 1e-4, "말: 잰 눈금에서 0.10 eV (훑기 폭이 더 넓으면 그 폭) 안이냐 밖이냐 · 어느 쪽으로")
        k_ = known(); chk(k_["w6"]["혼성E"] is None and k_["w6"]["E"] < k_["coo_w5"]["E"] + 400 and k_["coo"]["G"] > k_["coo"]["E"] and k_["h2o"]["반지름E"] == k_["h2o"]["E"], "앞 단계의 값을 0 단계 · 첫 묶음 기록에서 읽는다")
        # ⑧ 세트를 짓고 가짜 ORCA 로 끝까지
        W = tempfile.mkdtemp(prefix="zn_bind_r_"); led0, env0 = P.Z.LEDGER, {k: os.environ.get(k) for k in ("PATH", "FAKE_ORCA_PLAN", "FAKE_ORCA_E", "FAKE_ORCA_LOG", "FAKE_ORCA_CYCLES", "ZN_ORCA_TEST_HOST")}
        try:
            name = next(iter(SETS)); adopt(SETS[name]); D2, root = os.path.join(W, "s"), os.path.join(W, name); keep = (S.n_atoms, S.MAIN)
            for n in SETS[name]:
                sp = parse(n); pk = [{"tag": f"{c}{i}", "batch": c, "rank": i, "k": i, "state": sp["main"], "atoms": at, "same_as": None} for c in "AB" for i in (1, 2) for at in [next(q for q in (place(sp, S.seed_of(n, c, 10 * i + j)) for j in range(9)) if shape(q) == sp["main"])]]
                S.n_atoms, S.MAIN = n_atoms, {**S.MAIN, sp["kind"]: sp["main"]}; S.write(D2, sp, [], pk, RULE[sp["kind"]], RULE["pass"], {})
            S.n_atoms, S.MAIN = keep
            SP, seal = P.build(root, [D2]); by = {s["name"]: s for s in SP}
            chk([s["name"] for s in SP] == SETS[name] and by["so4"]["extra"] == ["hy"] and by["so4_w5"]["extra"] == ["rz", "hy"] and (by["so4"]["q"], by["so4"]["kind"], by["so4"]["K"]) == (-2, "L", 120) and by["cell_w5"]["K"] == 480 and "3 단계" in json.load(open(os.path.join(root, "FUNNEL.json"), encoding="utf-8"))["_설명"], "세트: 종 · 전하 · 시작 수 · 덧잡 (맨 토막에는 반지름 잡이 없다)")
            chk(refuses(lambda: of(os.path.join(W, "zn_step3x")), P.Refuse) and of(root) == SETS[name] and P.F.state_of is state_of, "⛔음성: 모르는 세트 이름은 거부 · 러너가 이 도구의 꼴 셈 (S–O 결합까지) 을 쓴다")
            Z = P.Z; Z.LEDGER = os.path.join(W, "ledger.json"); log = os.path.join(W, "log")
            P.dump(Z.LEDGER, {"decisions": [{"id": Z.DECISION, "decision_state": "active", "ratification": {"state": "ratified"}, "card_sha256": Z.sha(Z.CARD)}, {"id": "D-2026-12-24-zn-binder-cluster-amend1", "decision_state": "active", "ratification": {"state": "ratified"}, "machine": {"rule": dict(P.F.RULE)}}]})
            base = P.load(Z.LEDGER)["decisions"]; early = {"id": EARLY, "decision_state": "active", "ratification": {"state": "ratified"}, "machine": {"set": f"db/inputs/{name}", "species": list(SETS[name])}}

            def cli(d, *a):                                               # 원장을 d 로 바꾸고 명령줄로 부른다 → (돌려준 값, 화면)
                P.dump(Z.LEDGER, {"decisions": base + ([d] if d else [])}); av, b_ = sys.argv, io.StringIO(); sys.argv = ["zn_bind.py", *a]
                try:
                    with contextlib.redirect_stdout(b_):
                        return main(), b_.getvalue()
                finally:
                    sys.argv = av
            r1 = cli(early, "check", root, "--approved"); chk(r1[0] == 0 and EARLY in r1[1] and "종 9" in r1[1] and cli(None, "check", root)[0] == 0, "먼저 돌리는 결정 (개정 5) 이 있으면 통과 · 세트만 보는 check 는 결정을 묻지 않는다")
            no = [None, {**early, "decision_state": "proposed"}, {**early, "ratification": {"state": "pending"}}, {**early, "machine": {**early["machine"], "set": "db/inputs/zn_step3x"}}, {**early, "machine": {**early["machine"], "species": SETS[name][:-1]}}]
            chk(all(cli(d, "check", root, "--approved")[0] == 2 for d in no), "⛔음성: 그 결정이 없거나 · 비준 전이거나 · 세트나 종이 다르면 시작 전에 멈춘다")
            r2 = cli(None, "run", root, "--work", os.path.join(W, "w0"), "--orca", "/bin/true"); chk(r2[0] == 2 and EARLY in r2[1] and not os.path.exists(os.path.join(W, "w0")), "⛔음성: run 도 그 결정 없이는 폴더조차 만들지 않는다")
            P.dump(Z.LEDGER, {"decisions": base + [early]})
            orca = Z.fake_install(os.path.join(W, "fake")); os.environ.update(PATH=os.path.join(W, "fake", "bin") + os.pathsep + os.environ["PATH"], ZN_ORCA_TEST_HOST="cores=10,load=1.0,mem=40000,disk=100", FAKE_ORCA_CYCLES="1", FAKE_ORCA_LOG=log, FAKE_ORCA_E="", FAKE_ORCA_PLAN="")
            w = os.path.join(W, "w"); buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                f_ = P.F.Funnel(root, w, orca)
                try:
                    rc = f_.go(["so4_w5", "so4"])
                finally:
                    f_.unlock()
            c = [x.split()[0] for x in open(log).read().split("\n")[:-1]]; kinds = lambda n: [x.rsplit("_", 1)[1] for x in c if x.startswith(n + "__")]; inp = lambda s: next(open(os.path.join(w, x, x + ".inp")).read() for x in c if x.startswith(s) and x.endswith(s[-3:] if s[-3] == "_" else ""))
            a_, b_ = kinds("so4_w5"), kinds("so4")
            if rc or not c:
                print(buf.getvalue()[-900:])
            chk(rc == 0 and a_[-2:] == ["rz", "hy"] and b_[-1] == "hy" and "rz" not in b_ and {"sp", "opt", "fq"} <= set(a_) and {"go", "gf"}.isdisjoint(a_ + b_), "끝까지: 물속 차례가 끝난 답 하나에 확인 단일점만 (기체 잡은 없다)")
            i0, i1 = (open(os.path.join(w, x, x + ".inp")).read() for x in (next(x for x in c if x.startswith("so4__") and x.endswith("_opt")), next(x for x in c if x.startswith("so4_w5__") and x.endswith("_rz"))))
            chk("SMD(WATER)" in i0 and "* xyz -2 1\n" in i0 and "%cpcm radius[30] 1.39 end" in i1 and "* xyz 0 1\n" in i1, "입력: 황산 이온은 전하 −2 · 물속 · 반지름 잡에는 1.39")
            s_ = P.status(root, w); recs, sl = P.F.read(root, [w]); V = {r["종"]: r for r in recs}
            chk("3 단계 (물 하나를 바인더로 바꾸기)" in s_ and "교환 에너지를 셈한다" in s_ and sl == seal and V["so4"]["답"]["G"] is not None and V["cell"]["남은_잡"], "감시 · 판독이 이 단계의 말과 종을 쓴다")
        finally:
            P.Z.LEDGER = led0; shutil.rmtree(W, ignore_errors=True)
            for k, x in env0.items():
                os.environ.pop(k, None) if x is None else os.environ.__setitem__(k, x)
        rule = next(x for x in json.load(open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "db/governance/decisions.json"), encoding="utf-8"))["decisions"] if x["id"] == "D-2026-12-24-zn-binder-cluster-amend1")["machine"]["rule"]
        chk((RULE["L"], RULE["ZnL"], RULE["pass"]) == (rule["starts"]["L"], rule["starts"]["ZnL"], rule["pass"]), "시작 수 · 넘기는 수가 결정 원장의 개정 1 과 같다")
    finally:
        rd_piece = real
    print(f"  zn_bind selftest: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


def six(at):
    """여섯 고리의 목록 (고리를 도는 차례로) — rdkit 없이."""
    nb = {i: [j for j, (f, q) in enumerate(at) if j != i and f != "H" and bonded(*at[i], f, q)] for i, (e, _) in enumerate(at) if e != "H"}
    got = {}

    def walk(p):
        if len(p) == 6:
            if p[0] in nb[p[-1]]:
                got.setdefault(frozenset(p), p)
            return
        for j in nb[p[-1]]:
            if j not in p:
                walk(p + [j])
    for i in nb:
        walk([i])
    return list(got.values())


def main():
    if "--selftest" in sys.argv:
        return selftest()
    if len(sys.argv) > 2 and sys.argv[1] in ("build", "check", "run", "status"):
        try:
            adopt(of(sys.argv[2])); go = sys.argv[1] == "run" or "--approved" in sys.argv
            print(f"   먼저 돌리는 결정 {allowed(os.path.basename(os.path.abspath(sys.argv[2])))}" if go else "", end="\n" * go)
        except P.Refuse as x:
            print(f"⛔ {x}"); return 2
        return P.main()
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["list", "search", "build", "check", "run", "status", "read"]); ap.add_argument("set", nargs="?"); ap.add_argument("--xtb"); ap.add_argument("--out")
    ap.add_argument("--species", nargs="+", default=[]); ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--work", nargs="+", default=[]); ap.add_argument("--step4"); ap.add_argument("--json")
    a = ap.parse_args(); todo = a.species or [n for v in SETS.values() for n in v]
    if a.cmd == "list":
        for n in todo:
            sp = parse(n); print(f"  {n:<13s} 전하 {sp['q']:+d} · 원자 {n_atoms(sp)} · 주 꼴 {sp['main']} · 묶음마다 {RULE[sp['kind']]}")
        return 0
    if a.cmd == "read":
        if not a.set or not a.work:
            ap.error("read 는 세트 폴더와 --work 가 있어야 한다")
        try:
            adopt(of(a.set)); recs, h = P.F.read(os.path.abspath(a.set), [os.path.abspath(w) for w in a.work])
        except P.Refuse as x:
            print(f"⛔ {x}"); return 2
        print("\n".join(x for r in recs for x in (P.lines(r) if not r["남은_잡"] else [f"── {r['종']} · 아직 (다음 {r['남은_잡'][0]})"])))
        got = {n: {"E": x["물속E"], "G": x["물속G"], "반지름E": x["반지름E"], "혼성E": x["혼성E"], "폭": x["폭"]} for n, x in P.values(recs).items()}
        rows = table({**known(P.load(a.step4) if a.step4 else None), **got}); print("\n".join(show(rows)))
        if a.json:
            P.dump(a.json, {"세트": os.path.basename(os.path.abspath(a.set)), "봉인": h, "종": recs, "표": rows, "말": verdict(rows)})
        return 0
    if a.cmd != "search" or not a.xtb or not a.xtb.startswith("/") or not a.out:
        ap.error("search 는 --xtb (절대경로) 와 --out 이, build · check · run · status 는 세트 폴더가 있어야 한다")
    return search(a.xtb, os.path.abspath(a.out), todo, a.jobs)


if __name__ == "__main__":
    sys.exit(main())
