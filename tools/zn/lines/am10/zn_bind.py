#!/usr/bin/env python3
"""zn_bind.py — Zn 배터리 3 단계 (물 하나를 바인더로 바꾸는 에너지 · 카드 2 절 ①) 의 종 · 시작 구조 훑기 · 세트 · 돌리기 · 감시 · 교환의 셈. 표준 라이브러리만 쓴다 (search 만 xtb 와 rdkit 이 있어야 한다).

  python3 tools/zn/zn_bind.py list
  python3 tools/zn/zn_bind.py search --xtb /절대/xtb --out D [--species 이름…] [--jobs 4]             시작 구조 훑기 (클라우드에서 · 입력이 되기 전)
  python3 tools/zn/zn_bind.py build  <세트> --search D…                                              세트를 짓고 봉인한다 (세트 폴더의 이름은 SETS 에 있는 것만)
  python3 tools/zn/zn_bind.py check  <세트> [--approved]                                              봉인 · 규칙 · 구조 대조 (--approved: 카드 · 개정 1 · 개정 5 의 비준까지)
  python3 tools/zn/zn_bind.py run    <세트> --work W --orca /절대/orca [--species 이름…] [--np_cap 12] [--min_np 4] [--retry]
  python3 tools/zn/zn_bind.py status <세트> --work W [--width 150]
  python3 tools/zn/zn_bind.py read   <세트> --work W… --step4 F --chain F --shortlist F [--json F]      개정 10 의 규칙으로 읽는다: 교환의 표 + 황산 이온으로 우리 방법을 재는 말
      --step4 = 4 단계의 판독 (지문으로 정해 둔 것만) · --chain = 사슬 길이의 확정 기록 (zn_chain.py) · --shortlist = 이 세트의 표지의 근거 (shortlist_check.py)
  python3 tools/zn/zn_bind.py --selftest

짓기 · 돌리기 · 감시 · 종마다의 판독은 4 단계의 러너 zn_strip.py 에 이 단계의 종을 물려서 한다 (adopt). 고른 구조 하나에 붙는 덧잡은 단일점 둘 (Zn 반지름 1.39 Å · 혼성 범함수) 이다.

종 이름 = 토막[_w<Zn 에 붙은 물>[x][_out<밖의 물>]] · Zn 이 없으면 토막[_aq<곁의 물>]
  토막: cell = 셀룰로스 (메틸 4-O-메틸-β-셀로비오사이드) · pvdf = C₇H₁₀F₆ · so4 = 황산 이온 · coo = 사슬 1 의 –COO⁻ (아이소부티르산 이온) · paa3rr_d · paa3mm_d = 이웃한 –COO⁻ 둘 (사슬 3 · 하나씩 Zn 을 잡는다)
  예: cell_w5 = [Zn(H₂O)₅(셀룰로스)]²⁺ · so4_w5_out1 = 황산 이온이 Zn 에 바로 붙고 물 하나는 밖 · so4_w6x = 같은 원자인데 황산 이온이 물 여섯 밖에 있는 것 (x = 토막이 안 붙었다) · coo_aq2 = 맨 이온에 물 둘
훑는 법 · 점수 · 겹침 지우기 · 묶음은 zn_search.py 의 것 그대로다 (개정 1: Zn 이 붙은 종은 묶음마다 480 · 맨 토막은 120 · 넘기는 것 24). 여기서 더하는 것은 토막 · 놓는 법 · 꼴의 이름뿐이다.
꼴 = 끝난 구조에서 센다: w<붙은 물>o<밖의 물>_<토막의 무엇이 몇 개 붙었나>. 예: w5o0_O1 (토막의 산소 하나) · w5o0_F1 · w5o0_- (토막이 떨어졌다) · w4o0_O1+1 (–COO⁻ 둘이 하나씩).
  붙었다 = Zn–O · Zn–F < 2.60 Å (카드 2 절 ①).
읽는 법 (개정 10 · 값을 보기 전에 정했다 · 폭과 확정 기록의 셈은 zn_rules.py)
  · 종 아홉이 다 끝나고, 폭을 다 쟀고, 폭이 0.05 eV 를 넘는 종이 없고 (있으면 시작을 두 배로 늘릴 차례다 · 카드 3 절), 앞 단계의 기록 셋이 맞을 때만 표를 낸다. 아니면 까닭만 내고, 앞의 확정 기록이 있으면 못 쓰게 바꾼다 (규칙 1 · 2).
  · 물을 사이에 둔 쌍 (w6x) 은 첫 껍질의 물이 음이온의 산소에 수소 결합한 것만 센다: H···O 2.5 Å 안 · O–H···O 130° 넘게. 150° 로 바꿔도 같은 구조가 가장 낮은지 적는다 (규칙 13).
  · 황산 이온의 확인은 셋으로 가른다: 눈금과의 차 d 와 폭 W 로 |d| + W ≤ 0.10 eV 면 '맞는다' · |d| − W > 0.10 이면 '어긋난다' · 그 사이는 '보류'. 뒤의 둘이면 전하가 다른 짝에 걸 두 끝 (d − W · d + W) 을 함께 적는다 (규칙 14).
  · –COO⁻ 와 황산 이온을 견주는 말은 차가 문턱 (0.10 eV · 폭이 더 넓으면 그 폭) 을 넘고 ΔE · 혼성에서 부호가 같고, Zn 반지름 둘 × –COO⁻ 를 옮기는 셋의 여섯 경우 모두에서 남을 때만 쓴다 (3a 의 등록 · 규칙 11 · 12 · 14).
셀룰로스는 두 고리가 다 의자 (4C1 · 곁가지가 수평) 인 배좌만 시작으로 쓴다 — 결정 셀룰로스의 꼴이고, 짧은 이완으로는 고리가 뒤집히지 않는다. RDKit 은 스무 개에 하나꼴로만 그렇게 만든다.

⛔ 이 도구가 못 하는 것
  · 바인더끼리의 순서를 말하지 않는다 (PAA 사슬 길이 · 배열 둘 · 확인 단일점이 다 모인 뒤).  · 전역 최저를 찾지 않는다 (zn_search.py 와 같다).
  · 황산 이온에서 벗어난 만큼을 다른 값에 옮기지 않는다 — 얼마나 벗어났는지만 적는다.
  · 셀룰로스는 토막 하나다 — 사슬 여럿이 나란한 결정 면이나 산화된 셀룰로스를 대신하지 않는다.
"""
import argparse
import copy
import math
import os
import random
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zn_chain as C  # noqa: E402
import zn_rules as Q  # noqa: E402  (개정 10)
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
NEAR = Q.SULFATE                                                         # eV — '맞는다' 고 볼 폭 (0.10 · 물속 교환 에너지가 프로그램에 따라 0.1 eV 쯤 다르다)
KIND = "3 단계 앞부분 — 황산 이온 · –COO⁻ (사슬 1) · 셀룰로스"
SCHEMA = "zn_bind_read/v3"                                               # 판독의 판 — v3 = 반박 HH 뒤 (앞 단계의 표지 · G 가 똑같은 다른 구조 · 폭)
HEXA, LOWER_ONE = "D-2026-12-31-zn-binder-cluster-amend11", "더 낮은 쪽"      # [Zn(H₂O)₆]²⁺ 의 두 값이 0.01 eV 넘게 갈렸을 때 사용자가 정한 것 (3b 의 등록 4 절 '멈추고 묻는 때' · 등록의 '⏩_물만_두른_아연의_기준')
STEP4 = "1c65eb98cc572b54e8e275977e04322176b252492fcc62b25e4b90f7a8da795c"      # db/properties/zn_step4_reading_2026_12_31.json — 개정 10 보다 먼저 읽은 기록이라 확정 표지가 없다. 이 지문의 것만 받는다


def hexa():
    """[Zn(H₂O)₆]²⁺ 의 기준을 정한 결정 (개정 11) 이 비준돼 있나 → 그 답 | None. 등록의 글이 아니라 결정 원장에서 읽는다."""
    d = next((x for x in P.load(P.Z.LEDGER)["decisions"] if x.get("id") == HEXA), {})
    return (d.get("machine") or {}).get("hexaaqua_reference") if d.get("decision_state") == "active" and (d.get("ratification") or {}).get("state") == "ratified" else None


# ── 물을 사이에 둔 쌍 (개정 10 의 규칙 13) ───────────────────────────────────
def bridges(atoms):
    """첫 껍질의 물이 음이온 (또는 토막) 의 산소에 건 수소마다 (H···O Å, O–H···O °) — 2.5 Å 안의 것만."""
    z = next(p for e, p in atoms if e == "Zn"); O = [i for i, (e, _) in enumerate(atoms) if e == "O"]; far = [i for i in O if held(atoms, i)]; out = []
    for i in O:
        if i in far or dist(atoms[i][1], z) >= CUT_FIRST:
            continue
        for e, h in atoms:
            if e == "H" and bonded("O", atoms[i][1], "H", h):
                for k in far:
                    d = dist(h, atoms[k][1])
                    if d <= Q.HBOND["H_to_O_max_A"]:
                        out.append((d, math.degrees(math.acos(max(-1.0, min(1.0, dot(unit(sub(atoms[i][1], h)), unit(sub(atoms[k][1], h)))))))))
    return out


def shared(atoms, deg=Q.HBOND["O_H_O_min_deg"]):
    """물을 사이에 둔 쌍인가 — 위의 수소 결합 가운데 각이 deg° 넘는 것이 하나 이상."""
    return any(a > deg for _, a in bridges(atoms))


def sift(rec, ok):
    """판독 하나에서 ok 에 든 구조만 남긴다 → 새 판독. 답 · 묶음의 최저 · 폭을 남은 것에서 다시 내고, 답이 바뀌면 확인 단일점은 비운다 (다른 구조의 것이다)."""
    r = copy.deepcopy(rec); v = r["값"] = {x: y for x, y in rec["값"].items() if x in ok}; r.setdefault("버린_것", {}).update({f"{y['잡']} {x}": "물을 사이에 두지 않았다 (규칙 13)" for x, y in rec["값"].items() if x not in ok})
    for d in r["고른_것"].values():
        low = {b: min((v[x]["G"] for x in d["진동"][b] if x in v), default=None) for b in "AB"}; ab = [g for g in low.values() if g is not None]
        d.update({"묶음의_최저_G": low, "최저_G": min(ab, default=None), "훑기_폭_eV": (max(ab) - min(ab)) * P.EV if len(ab) == 2 else None})
    x = Q.lowest([(y["G"], y["E"], n) for n, y in v.items()])[0][2] if v else None
    if x is None:
        r["답"] = None
    elif x != rec["답"]["이름표"]:
        r["답"] = {"이름표": x, "잡": v[x]["잡"], "E": v[x]["E"], "G": v[x]["G"]}; r["덧잡"] = {}
    return r


def sort_pairs(recs, geom):
    """물을 사이에 둔 쌍의 종마다 규칙 13 을 건다. geom(종, 이름표, 잡) = 그 값을 낸 구조. → (고친 판독들, {종: 센 것})"""
    out, seen = [], {}
    for r in recs:
        if not parse(r["종"])["off"] or not r.get("값"):
            out.append(r); continue
        at = {x: geom(r["종"], x, y["잡"]) for x, y in r["값"].items()}; ok, tight = ({x for x, a in at.items() if shared(a, q)} for q in (Q.HBOND["O_H_O_min_deg"], Q.HBOND["also_report_deg"]))
        s, u = sift(r, ok), sift(r, tight); a, b = s["답"], u["답"]
        out.append(s); seen[r["종"]] = {"본_것": len(at), "수소_결합이_있는_것": len(ok), "뺀_것": sorted(set(at) - ok), "답이_바뀌었나": (a or {}).get("이름표") != r["답"]["이름표"], "더_곧은_각에서도_같은_답": bool(a and b and a["이름표"] == b["이름표"]), "더_곧은_각의_남은_것": len(tight)}
    return out, seen


# ── 값 ──────────────────────────────────────────────────────────────────────
def known(step4, chain, pick=None):
    """앞 단계의 값 (Eh): 물 · [Zn(H₂O)₆]²⁺ · 사슬 1 의 –COO⁻ 착물 = 4 단계의 한 구조에서 (E · G · 확인 단일점 둘) · 사슬 1 의 맨 –COO⁻ = 사슬 길이의 확정 기록. 두 기록이 서로 안 맞으면 거부한다.
    0 단계의 [Zn(H₂O)₆]²⁺ 가 4 단계의 것보다 G 가 0.01 eV 넘게 낮으면 멈춘다. 사용자가 '더 낮은 쪽' 으로 정했으면 (pick) E · G 를 0 단계의 것으로 바꾼다 — 확인 단일점 둘은 4 단계의 구조에만 있어서, 두 구조의 E 가 0.01 eV 안에서 같을 때만."""
    v, rec = P.values(step4["종"]), {r["종"]: r for r in step4["종"]}; f = lambda j: P.load(os.path.join(P.REPO, P.RAW0, j, "receipt.json"))["summary"]; c = chain["고른_구조"]; w = chain["표_eV"][f"사슬 1 {C.STATE['m']}"]["폭"]
    out = {n: {"E": v[n]["물속E"], "G": v[n]["물속G"], "반지름E": v[n]["물속E"] if n == "h2o" else v[n]["반지름E"], "혼성E": v[n]["혼성E"], "폭": p} for n, p in (("h2o", 0.0), ("w6", Q.spread(rec["w6"])), ("coo_w5", w["Zn"]))}
    out["coo"] = {"E": c["paa1_m"]["E"], "G": c["paa1_m"]["G"], "반지름E": c["paa1_m"]["E"], "혼성E": None, "폭": w["토막"]}
    a, b, h = f("zn_w6_r2_smd"), out["w6"], f("h2o_r2_smd")
    if not all(Q.real(y) for x in (out["h2o"], out["w6"], out["coo_w5"], out["coo"], c["zn_paa1_m"], a, h) for y in (x["E"], x["G"])):      # 수가 아니면 아래의 견줌이 다 거짓이 되어 지나간다
        raise Q.Hold("앞 단계의 물 · [Zn(H₂O)₆]²⁺ · –COO⁻ (사슬 1) 의 값이 수가 아니다 — 손으로 본다")
    if any(abs(out["coo_w5"][k] - c["zn_paa1_m"][k]) > 1e-9 for k in "EG") or any(abs(out["h2o"][k] - h[k]) > 1e-9 for k in "EG"):
        raise Q.Hold("4 단계가 받은 물이나 –COO⁻ 착물의 값이 앞 단계의 답과 다르다 — 손으로 본다")
    if a["G"] < b["G"] - 0.01 / P.EV:
        if pick != LOWER_ONE:
            raise Q.Hold("0 단계의 [Zn(H₂O)₆]²⁺ 가 4 단계의 답보다 0.01 eV 넘게 낮다 — 어느 쪽을 기준으로 할지 정한 뒤에 읽는다 (3b 의 등록 4 절)")
        if abs(a["E"] - b["E"]) > 0.01 / P.EV:
            raise Q.Hold("[Zn(H₂O)₆]²⁺ 의 두 구조가 에너지도 0.01 eV 넘게 다르다 — 확인 단일점이 다른 구조의 것이다 · 손으로 본다")
        b.update(E=a["E"], G=a["G"])
    return out


def taken(recs):
    """판독들 → {종: 값}. 훑기 폭은 두 고르기를 모은 것 (규칙 6)."""
    wide = {r["종"]: Q.spread(r) for r in recs}
    return {n: {"E": x["물속E"], "G": x["물속G"], "반지름E": x["반지름E"], "혼성E": x["혼성E"], "폭": wide[n]} for n, x in P.values(recs).items()}


def sane(v):
    """수가 아닌 값이 있으면 멈춘다."""
    for n, x in v.items():
        if any(y is not None and not Q.real(y) for k, y in x.items() if k in (*K, "폭")) or (x.get("폭") or 0.0) < 0:
            raise Q.Hold(f"{n}: 에너지나 훑기 폭이 수가 아니다 — 손으로 본다")
    return v


def gap(v, a, b=((), (), 0)):
    """식 둘의 차 (a − b) · 식 하나 = (오른쪽 종들, 왼쪽 종들, 나온 물의 수) → {'E' · 'G' · '반지름E' · '혼성E' (eV), '폭'}. b 를 안 주면 식 a 하나의 값이다.
    양쪽에 똑같이 든 종은 지운다: 값에서도 폭에서도 (규칙 7). 한 종이 식에 k 번 들면 그 폭도 k 배다 (같은 답을 k 번 쓰니 함께 움직인다). ΔG 에는 분자 수가 느는 만큼 +0.082 eV (1 기압 → 1 M) 와 나온 물마다 +0.103 eV (55.34 M). 빠진 값이 있으면 그 칸은 None."""
    up, down = (Counter(p) + Counter(q) for p, q in ((a[0], b[1]), (a[1], b[0]))); w = a[2] - b[2]; up["h2o"] += max(w, 0); down["h2o"] += max(-w, 0); both = up & down; U, D_ = up - both, down - both; up, down = list(U.elements()), list(D_.elements())
    e = lambda n, k: (v.get(n) or {}).get("E" if k == "반지름E" and not has_zn(n) else k); out = {}
    for k in K:
        x, y = [e(n, k) for n in up], [e(n, k) for n in down]
        out[k] = None if None in x + y else (sum(x) - sum(y)) * P.EV + ((len(up) - len(down)) * P.STD_1M + w * P.STD_W) * (k == "G")
    wide = lambda q: [None if (x := Q.width((v.get(n) or {}).get("폭"), n)) is None else k * x for n, k in q.items() if k]
    out["폭"] = Q.joint(wide(U), wide(D_))
    return out


has_zn = lambda n: n.startswith("zn_") or bool(re.search(r"(?:^|_)w\d", n))
PAIR = {g: ((f"{g}_w5_out1",), (f"{g}_w6x",), 0) for g in ("so4", "coo")}      # 물을 사이에 둔 쌍 → 맞닿은 쌍 (조성이 같다)


def table(v):
    """→ 줄 목록 {'식', 'E' · 'G' · '반지름E' · '혼성E' (eV), '폭', '종'}. 셈은 gap."""
    L = []
    for g, ko in (("so4", "황산 이온"), ("coo", "–COO⁻")):
        L += [(f"{ko}: 물 낀 쌍 → 맞닿은 쌍 (나온 물은 둘째 껍질에)", PAIR[g]), (f"{ko}: 물 낀 쌍 → 맞닿은 쌍 + 물", ((f"{g}_w5",), (f"{g}_w6x",), 1)), (f"{ko}: 교환 (떨어진 이온에서 · 카드의 식)", ((f"{g}_w5",), ("w6", g), 1))]
    L += [("–COO⁻: 교환 (물 둘을 단 이온에서)", (("coo_w5",), ("w6", "coo_aq2"), 3)), ("셀룰로스: 교환 (카드의 식)", (("cell_w5",), ("w6", "cell"), 1))]; sane(v)
    return [{"식": n, **gap(v, r), "종": [*r[0], *r[1]] + ["h2o"] * bool(r[2])} for n, r in L]


def sulfate(row):
    """황산 이온의 짝으로 우리 방법을 재는 말 (규칙 14) → {'말' (맞는다 · 어긋난다 · 보류), 'd_eV', 'W_eV', '옮길_두_끝_eV', '글'}.
    d = 계산 − 잰 눈금. 두 끝 = 음이온 쪽의 값에 더해 볼 양 = −(d − W) 와 −(d + W) = −d ± W (어긋난 만큼을 되돌린다 · + 는 음이온이 덜 좋아지는 쪽)."""
    if row["G"] is None or row["폭"] is None:
        raise Q.Hold("황산 이온 짝의 값이나 폭이 없다")
    if not Q.real(row["G"]) or not Q.real(row["폭"]) or row["폭"] < 0:
        raise Q.Hold("황산 이온 짝의 값이 수가 아니다 — 손으로 본다")
    d, w = row["G"] - EXP, row["폭"]; say = "맞는다" if abs(d) + w <= NEAR else "어긋난다" if abs(d) - w > NEAR else "보류"
    side = "" if say == "맞는다" else (f" 우리 방법은 황산 이온이 바로 붙은 쌍을 잰 것보다 {'덜' if d > 0 else '더'} 좋아한다." if abs(d) > w else " 어느 쪽으로 치우쳤는지는 모른다.") + " 값을 옮겨 맞추지 않고, 전하가 다른 짝은 두 끝을 다 걸어도 남을 때만 순서를 말한다."
    return {"말": say, "d_eV": d, "W_eV": w, "옮길_두_끝_eV": [] if say == "맞는다" else [w - d, -w - d], "글": f"잰 눈금 (0 근처) 과의 차 {d:+.2f} eV · 폭 {w:.2f} eV · 여유 {NEAR:.2f} eV → {say}.{side}"}


def shifts(d, sign=1.0):
    """규칙 12 — ΔΔG 하나를 Zn 반지름 둘 × –COO⁻ 를 옮기는 셋으로 다시 낸 여섯 → {(반지름, 옮긴 양): 차}. sign = –COO⁻ 가 앞이면 +1 · 뒤면 −1 · 안 끼었으면 0 (두 경우)."""
    base = {"2.10": d["G"], "1.39": d["G"] + d["반지름E"] - d["E"]}
    return {(r, m * s): g + sign * m * s for r, g in base.items() for s in ([Q.SHIFT[r]] if sign else [0.0]) for m in ((-1, 0, 1) if sign else (1,))}


def versus(v, so, ties=None):
    """–COO⁻ (사슬 1) 와 황산 이온을 조성이 같은 식에서 견준 말 (3a 의 등록 3 절 · 규칙 11 · 12 · 14). 차 = –COO⁻ − 황산 이온 (음수 = –COO⁻ 가 바로 붙기 쉽다).
    황산 이온의 어긋남은 두 이온 가운데 어느 쪽에 거느냐로 부호가 갈리므로 두 부호를 다 건다. ties = {종: G 가 똑같은 다른 구조들} (zn_rules.rivals) — 확인 단일점이 고른 구조에만 있어서, 식에 든 종에 하나라도 있으면 말하지 않는다 (규칙 8)."""
    d = gap(sane(v), PAIR["coo"], PAIR["so4"])
    if None in d.values():
        raise Q.Hold("–COO⁻ 나 황산 이온 짝의 확인 단일점이 없다 (수소 결합으로 걸러 답이 바뀌었으면 새로 내야 한다)")
    thr = max(Q.CHARGED, d["폭"]); s = math.copysign(1.0, d["G"]); why = [f"차 {d['G']:+.2f} eV 가 문턱 {thr:.2f} eV 를 넘지 않는다"] * (not abs(d["G"]) > thr) + ["ΔE 와 ΔG 의 부호가 다르다"] * (not d["E"] * s > 0) + ["혼성 범함수에서 부호가 다르다"] * (not d["혼성E"] * s > 0)
    c = shifts(d); why += [f"Zn 반지름 {r} Å 에서 –COO⁻ 를 {m:+.2f} eV 옮기면 {x:+.2f} eV 가 된다" for (r, m), x in c.items() if not x * s > thr and (r, m) != ("2.10", 0.0)]
    why += [f"황산 이온의 어긋남 {o:+.2f} eV 를 걸면 {d['G'] + o:+.2f} eV 가 된다" for e in so["옮길_두_끝_eV"] for o in (e, -e) if not (d["G"] + o) * s > thr]
    why += tied(ties, [n for g in PAIR.values() for side in g[:2] for n in side])
    return {"말": "가르지 못한다" if why else "–COO⁻ 가 황산 이온보다 바로 붙기 쉽다" if s < 0 else "–COO⁻ 가 황산 이온보다 바로 붙기 어렵다", "차_eV": d, "문턱_eV": thr, "까닭": why}


def tied(ties, ns):
    """식에 든 종 ns 가운데 G 가 똑같은 다른 구조가 있는 것 → 말하지 않는 까닭의 목록 (규칙 8)."""
    ko = [n for n in dict.fromkeys(ns) if (ties or {}).get(n)]
    return [f"G 가 똑같은 다른 구조가 있다 ({' · '.join(ko)}) — 확인 단일점이 고른 구조에만 있어 어느 것을 골라도 같은 말인지 볼 수 없다"] * bool(ko)


def unready(recs, names, short, name, away=lambda r: False, given=(), double=()):
    """다 모였나 (규칙 1) → 말할 수 없는 까닭 {'말', '까닭'} 이나 None. names = 있어야 할 종 · away(판독) = 답이 없어도 되는 종인가 (토막이 떨어진 것) · given = 앞 단계에서 받아 여기서 폭을 따지지 않는 종 · double = 시작을 이미 두 배로 늘린 종 (폭이 넓어도 다시 늘리지 않고 값 옆에 적는다)."""
    hold = lambda say, why: {"말": "아직 — " + say, "까닭": why}
    if todo := [f"{r['종']} (다음 {r['남은_잡'][0]})" for r in recs if r["남은_잡"]] + [n for n in names if n not in {r["종"] for r in recs}]:
        return hold(f"안 끝난 종 {len(todo)} 개", todo)
    for r in recs:                                                       # 이완한 구조마다 끝이 적혀 있나 (남았거나 · 버린 까닭) — 모르는 것이 하나라도 있으면 여기서 멈춘다 (Hold)
        if r["종"] not in given:
            Q.fates(r)
    if none := [r["종"] + " (" + ("; ".join(list((r.get("버린_것") or {}).values())[:2]) or "까닭 없음") + ")" for r in recs if not r["답"] and not away(r)]:
        return hold("남은 구조가 없는 종이 있다 — 손으로 본다", none)
    if bad := [f"{r['종']} {k}: {x['까닭']}" for r in recs for k, x in (r.get("덧잡") or {}).items() if not x["됨"]]:
        return hold("확인 단일점이 안 된 것이 있다 — 손으로 본다", bad)
    wide = {r["종"]: r["두배"]["폭_eV"] if r.get("두배") else Q.spread(r) for r in recs if r["답"] and r["종"] not in given}
    if blind := [n for n, w in wide.items() if w is None]:
        return hold("훑기 폭을 못 잰 종이 있다 (한 묶음에 남은 구조가 없다)", blind)
    if far := [f"{n} ({w:.3f} eV)" for n, w in wide.items() if w > Q.LIMIT and n not in double]:
        return hold("시작을 두 배로 늘릴 종이 있다 (카드 3 절 · 한 번만)", far)
    if less := [f"{r['종']} ({' · '.join(k)})" for r in recs if r["답"] and (k := [x for x in P.extra_of(r["종"]) if x not in (r.get("덧잡") or {})])]:      # 있어야 할 확인이 목록에 아예 없는 것도 '안 됐다' 다
        return hold("고른 구조에 확인 단일점이 없다 — 그 구조의 것을 낸 뒤에 읽는다", less)
    if short.get("schema") != "zn_shortlist/v1" or (short.get("앞선_절반"), short.get("문턱_eV")) != (Q.HALF, Q.LIMIT):
        return hold("손으로 본다", ["--shortlist 가 shortlist_check.py 의 JSON 이 아니거나 다른 기준으로 센 것이다"])
    half = {r["종"]: r for r in (short.get("세트") or {}).get(name, [])}
    if less := [n for n in names if n not in given and (n not in half or half[n]["표시"] == "아직")]:
        return hold("손으로 본다", ["--shortlist 에 이 세트의 종이 다 있지 않다: " + " · ".join(less)])
    return None


def lower(short, name, names):
    """{종: 까닭} — '더 낮은 꼴이 남아 있을 수 있다' 를 붙일 종 (규칙 8 · 22)."""
    half = {r["종"]: r for r in short["세트"][name]}
    return {n: "앞선 절반만 봤으면 " + ("값이 없었을 것이다" if half[n]["합쳐서"] is None else f"{half[n]['합쳐서']:.3f} eV 를 놓쳤을 것이다") for n in names if n in half and Q.lower(half[n], f"{n} (--shortlist)")}


def equal(recs):
    """{종: [(G, E, 이름표) …]} — 고른 것과 G 가 똑같은데 다른 구조가 있는 종 (규칙 8)."""
    return {r["종"]: q for r in recs if r.get("값") and (q := Q.rivals([(y["G"], y["E"], x) for x, y in [*r["값"].items(), *(r.get("다른_세트의_값") or {}).items()]]))}


SAME1 = {"coo": "paa1_m", "coo_w5": "zn_paa1_m"}                          # 여기의 이름 → 사슬 길이의 기록에서의 이름 (사슬 1 의 –COO⁻)


def carried(chain, names):
    """사슬 길이의 확정 기록에서 받은 종의 표지와 G 가 똑같은 다른 구조 → ({종: 까닭}, {종: [(G, E, 이름표)]}). names = {여기의 이름: 그 기록에서의 이름} (규칙 8: 표지는 그 종이 든 모든 표에 따라간다)."""
    low, c = chain["표지"][Q.LOWER], chain["고른_구조"]
    return {n: f"앞 단계에서 — {low[m]}" for n, m in names.items() if m in low}, {n: q for n, m in names.items() if (q := Q.rivals([(x["G"], x["E"], x["이름표"]) for x in (c.get(m) or {}).get("G_가_똑같은_것") or []]))}


def picked(recs, name, again=None):
    """종마다 답으로 고른 구조 → {종: {'고른_세트', '이름표', '잡', 'E', 'G'}} (zn_chain.py 의 것과 같은 꼴) — 남긴 구조의 폴더 (INDEX.json) · 그림 · 자료가 이것과 견준다 (zn_chain.bound). 답이 없는 종은 싣지 않는다. again = 시작을 두 배로 늘린 둘째 세트의 이름 (답이 거기서 나온 종)."""
    return {r["종"]: {"고른_세트": again if (r.get("두배") or {}).get("답을_낸_세트") == "둘째" else name, **{k: r["답"][k] for k in ("이름표", "잡", "E", "G")}} for r in recs if r["답"]}


def located(rec, name, works):
    """판독 rec 의 고른 구조 가운데 세트 name 에서 나온 것마다 끝 구조 파일의 지문 ('구조_sha256') 을 적는다 — 다음 단계와 구조 폴더가 받은 파일을 이것과 맞대 본다. 파일이 없거나 폴더마다 다르면 까닭만 남긴다 (규칙 1)."""
    for n, x in (rec.get("고른_구조") or {}).items():
        if x["고른_세트"] == name:
            job = f"{n}__{x['이름표']}_{'po' if x['잡'] == 'pf' else 'opt'}"; h = {Q.sha(f) for w in works for f in [os.path.join(w, job, job + "_final.xyz")] if os.path.exists(f)}
            if len(h) != 1:
                return {"말": "아직 — 손으로 본다", "까닭": [f"{job}: 고른 구조의 파일이 {'없다' if not h else '폴더마다 다르다'}"]}
            x["구조_sha256"] = h.pop()
    return rec


def judge(recs, step4, chain, short, geom, name, pick=None):
    """→ 판독. 말할 수 없으면 {'말': '아직 — …', '까닭': [...]} 뿐이다 (값이 없다 · 규칙 1)."""
    hold = lambda say, why: {"말": "아직 — " + say, "까닭": why}; todo = [r for r in recs if r["남은_잡"]]
    try:
        rows, seen = ([], {}) if todo else sort_pairs(recs, geom)
        if none := [r["종"] + " (수소 결합한 것이 없다)" for r in rows if r["종"] in seen and not r["답"]]:
            return hold("남은 구조가 없는 종이 있다 — 손으로 본다", none)
        if no := unready(rows or recs, SETS[name], short, name):
            return no
        v = sane({**known(step4, chain, pick), **taken(rows)})
        if blind := [n for n, x in v.items() if x["폭"] is None]:
            return hold("앞 단계의 훑기 폭이 없는 종이 있다", blind)
        T_, (up, old) = table(v), carried(chain, SAME1); tie = {**old, **equal(rows)}; so = sulfate(T_[0])
        return {"schema": SCHEMA, "말": so["글"], "황산_이온": so, "–COO⁻ 와 황산 이온": versus(v, so, tie), "표": T_, "물을_사이에_둔_쌍": seen, "표지": {Q.LOWER: {**up, **lower(short, name, SETS[name])}},
                "G 가 똑같은 다른 구조": {n: [list(x) for x in q] for n, q in tie.items()}, "고른_구조": picked(rows, name), "종": rows, "값_Eh": v}
    except Q.Hold as x:
        return hold("손으로 본다", [str(x)])


def show(r):
    if "표" not in r:
        return ["→ " + r["말"]] + ["  " + x for x in r["까닭"]] + ["  (값은 다 모인 뒤에 한꺼번에 낸다)"]
    f = lambda x: "     —" if x is None else f"{x:+7.3f}"; low = r["표지"][Q.LOWER]; c = r["–COO⁻ 와 황산 이온"]
    return ["식 (eV · 음수 = 오른쪽이 좋다)                              ΔE      ΔG    ΔE[Zn 1.39 Å]  혼성 ΔE   폭"] + [f"  {x['식']:<48s} " + "  ".join(f(x[k]) for k in K) + f"   {x['폭']:.3f}" + (f"  ⚑ {' · '.join(n for n in x['종'] if n in low)}" if any(n in low for n in x["종"]) else "") for x in r["표"]] + \
        [f"  {n}: 본 구조 {x['본_것']} 가운데 첫 껍질의 물이 이온과 수소 결합한 것 {x['수소_결합이_있는_것']}" + (" · 그래서 가장 낮은 구조가 바뀌었다" if x["답이_바뀌었나"] else "") + (" · 각을 150° 로 조여도 같은 구조" if x["더_곧은_각에서도_같은_답"] else f" · ⚠ 각을 150° 로 조이면 가장 낮은 구조가 다르다 (남는 것 {x['더_곧은_각의_남은_것']})") for n, x in r["물을_사이에_둔_쌍"].items()] + \
        [f"  ⚑ {Q.LOWER} — {n}: {x}" for n, x in low.items()] + [f"  G 가 똑같은 다른 구조 — {n}: {' · '.join(q for *_, q in x)}" for n, x in r["G 가 똑같은 다른 구조"].items()] + \
        ["→ 황산 이온: " + r["말"], f"→ –COO⁻ 와 황산 이온: 차 {c['차_eV']['G']:+.3f} eV (문턱 {c['문턱_eV']:.2f}) — {c['말']}" + (" (" + " · ".join(c["까닭"]) + ")" if c["까닭"] else ""), "  ⛔ 셀룰로스와 PAA 의 순서는 여기서 말하지 않는다 (사슬 길이 · 배열 둘 · 확인이 다 모인 뒤)"]


# ── selftest ────────────────────────────────────────────────────────────────
def selftest():
    import contextlib
    import hashlib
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
        # ⑦ 표 · 말 (개정 10)
        ev = P.EV; nan = float("nan"); v = {n: dict(E=e / ev, G=(e + 0.5) / ev, 반지름E=(e - 1.0) / ev if "w" in n else None, 혼성E=(e - 5.0) / ev, 폭=0.04 if n == "so4_w6x" else 0.01) for n, e in (("w6", -60.0), ("h2o", -10.0), ("so4", -20.0), ("so4_w5", -71.0), ("so4_w6x", -80.5), ("so4_w5_out1", -80.4), ("coo", -30.0), ("coo_w5", -80.7), ("coo_w6x", -90.0), ("coo_w5_out1", -90.2), ("coo_aq2", -50.6), ("cell", -40.0), ("cell_w5", -89.9))}
        R_ = {r["식"]: r for r in table(v)}; G_ = lambda s: next(r for k, r in R_.items() if k.startswith(s)); eq = lambda x, y: x is not None and abs(x - y) < 1e-9
        a_, b_, c_, d_, e_ = G_("황산 이온: 물 낀 쌍 → 맞닿은 쌍 ("), G_("황산 이온: 물 낀 쌍 → 맞닿은 쌍 +"), G_("황산 이온: 교환"), G_("–COO⁻: 교환 (물 둘"), G_("셀룰로스")
        chk(eq(a_["E"], 0.1) and eq(a_["G"], 0.1) and eq(b_["E"], -0.5) and eq(b_["G"], 0.0 + P.STD_W + P.STD_1M) and eq(c_["E"], -1.0) and eq(c_["G"], -1.0 + P.STD_W) and eq(d_["E"], -0.1) and eq(d_["G"], 0.9 + 3 * P.STD_W + 2 * P.STD_1M) and eq(e_["E"], 0.1), "표: 다섯 꼴의 식 · 나온 물마다 농도 몫 하나 · 분자 수가 느는 만큼 1 M 몫")
        chk(eq(c_["반지름E"], -1.0) and eq(a_["반지름E"], 0.1) and eq(e_["혼성E"], 0.1) and a_["종"] == ["so4_w5_out1", "so4_w6x"] and "h2o" in b_["종"], "표: 물 · 맨 이온에는 반지름을 바꾼 값이 따로 없다 (같은 값을 쓴다)")
        chk(eq(a_["폭"], (0.01 ** 2 + 0.04 ** 2) ** 0.5) and eq(b_["폭"], (2 * 0.01 ** 2 + 0.04 ** 2) ** 0.5) and eq(c_["폭"], 0.02) and eq(d_["폭"], 0.04), "표: 폭은 제곱합의 제곱근과 한쪽 합 가운데 큰 것 (규칙 7)")
        one, two = ((("cell_w5",), ("w6", "cell"), 1), (("so4_w5",), ("w6", "so4"), 1)); g_ = gap(v, one, two); chk(all(eq(g_[k], gap(v, one)[k] - gap(v, two)[k]) for k in K) and eq(g_["폭"], 0.02) and eq(gap(v, one, one)["폭"], 0.0), "식 둘의 차: 값은 두 식의 차 그대로고, 두 식에 다 든 물과 [Zn(H₂O)₆]²⁺ 는 폭에서 지워진다")
        chk(all(refuses(lambda n_=n_, k_=k_, x_=x_: table({**v, n_: {**v[n_], k_: x_}}), Q.Hold) for n_ in ("so4_w5", "w6", "cell") for k_ in ("E", "G", "폭") for x_ in (nan, float("inf"), True)) and refuses(lambda: table({**v, "cell": {**v["cell"], "폭": -0.01}}), Q.Hold), "⛔음성: 에너지나 폭이 수가 아니거나 폭이 음수면 표를 내지 않는다")
        x_ = {n: dict(y, 혼성E=None) if n == "coo" else y for n, y in v.items() if n != "so4_w5"}; N_ = {r["식"][:12]: r for r in table(x_)}; chk(N_["황산 이온: 교환 (떨"]["E"] is N_["황산 이온: 교환 (떨"]["폭"] is None and eq(N_["셀룰로스: 교환 (카드"]["E"], 0.1), "⛔음성: 빠진 값은 빈칸으로 둔다")
        so_ = lambda d, w: sulfate({"G": EXP + d, "폭": w}); word = lambda d, w: so_(d, w)["말"]
        chk([word(*x) for x in ((0.05, 0.04), (-0.05, 0.04), (0.05, 0.06), (-0.15, 0.04), (0.15, 0.04), (0.15, 0.06), (0.0, 0.10), (0.0, 0.101))] == ["맞는다", "맞는다", "보류", "어긋난다", "어긋난다", "보류", "맞는다", "보류"] and abs(EXP + 0.025693 * math.log(44 / 56)) < 1e-4, "황산 이온: 차와 폭으로 셋으로 가른다 — 폭이 넓다고 지나가지 않는다 (규칙 14)")
        o_ = so_(-0.30, 0.05); chk(all(eq(x, y) for x, y in zip(o_["옮길_두_끝_eV"], (0.35, 0.25))) and "더 좋아한다" in o_["글"] and "덜 좋아한다" in so_(0.30, 0.05)["글"] and "모른다" in so_(0.05, 0.13)["글"] and so_(0.02, 0.03)["옮길_두_끝_eV"] == [], "황산 이온: 맞지 않으면 걸어 볼 두 끝 (− d ± W) 과 어느 쪽인지 · 맞으면 걸 것이 없다")
        chk(all(refuses(lambda x_=x_: sulfate({"G": x_, "폭": 0.01}), Q.Hold) and refuses(lambda x_=x_: sulfate({"G": 0.0, "폭": x_}), Q.Hold) for x_ in (nan, float("-inf"))) and refuses(lambda: sulfate({"G": 0.0, "폭": -0.1}), Q.Hold) and refuses(lambda: sulfate({"G": None, "폭": 0.1}), Q.Hold) and refuses(lambda: sulfate({"G": 0.1, "폭": None}), Q.Hold), "⛔음성: 황산 이온의 값이나 폭이 없거나 수가 아니면 말하지 않는다")
        c6 = shifts({"G": -0.6, "E": -0.6, "반지름E": -0.5}); chk(sorted(round(x, 6) for x in c6.values()) == [-0.98, -0.8, -0.6, -0.5, -0.22, -0.2] and [round(x, 6) for x in shifts({"G": -0.6, "E": -0.6, "반지름E": -0.5}, 0).values()] == [-0.6, -0.5] and eq(shifts({"G": -0.6, "E": -0.6, "반지름E": -0.5}, -1)["2.10", 0.38], -0.98), "여섯 경우: Zn 반지름 둘 × –COO⁻ 를 옮기는 셋 (2.10 Å 은 0.38 · 1.39 Å 은 0.30 eV) · –COO⁻ 가 안 끼면 둘")
        pair = lambda x, so=0.0, w=0.01, e=None, hy=None, rz=None: {**v, "so4_w6x": {k: 0.0 for k in (*K, "폭")}, "coo_w6x": {k: 0.0 for k in (*K, "폭")}, "so4_w5_out1": {**{k: so / ev for k in K}, "폭": w}, "coo_w5_out1": {"G": x / ev, "E": (x if e is None else e) / ev, "반지름E": (x if rz is None else rz) / ev, "혼성E": (x if hy is None else hy) / ev, "폭": w}}
        OK_ = {"옮길_두_끝_eV": []}; say = lambda *a, so_=OK_, **k: versus(pair(*a, **k), so_)["말"]; why = lambda *a, so_=OK_, **k: " ".join(versus(pair(*a, **k), so_)["까닭"])
        chk(say(-0.8) == "–COO⁻ 가 황산 이온보다 바로 붙기 쉽다" and say(0.8).endswith("어렵다") and say(-0.47) == say(0.47) == say(0.0) == "가르지 못한다" and say(-0.49).endswith("쉽다") and "문턱 0.10" in why(-0.05) and "문턱 0.57" in why(-0.5, w=0.4), "–COO⁻ 와 황산 이온: 옮겨도 남을 때만 순서를 말한다 · 폭이 넓으면 그것이 문턱이다")
        chk("부호가 다르다" in why(-0.8, e=0.01, rz=0.01) and "혼성" in why(-0.8, hy=0.01) and "1.39" in why(-0.8, rz=-0.3) and "어긋남" in why(-0.8, so_={"옮길_두_끝_eV": [0.75, 0.65]}) and "어긋남" in why(-0.8, so_={"옮길_두_끝_eV": [-0.75, -0.65]}) and why(-0.8, so_={"옮길_두_끝_eV": [0.35, 0.25]}) == "", "–COO⁻ 와 황산 이온: ΔE · 혼성 · Zn 반지름 · 황산 이온의 어긋남 (두 부호) 가운데 하나라도 막으면 가르지 못한다")
        t_ = lambda ties: versus(pair(-0.8), OK_, ties); twin_ = [(-1.0, -0.7 / ev, "B7")]; chk(t_({"coo_w5_out1": []})["말"].endswith("쉽다") and t_({"cell": twin_})["말"].endswith("쉽다") and t_({"so4_w6x": twin_})["말"] == "가르지 못한다" and "so4_w6x" in t_({"so4_w6x": twin_, "coo_w5_out1": twin_})["까닭"][0] and all(refuses(lambda k_=k_: versus({**pair(-0.8), "coo_w5_out1": {**pair(-0.8)["coo_w5_out1"], k_: float("nan")}}, OK_), Q.Hold) for k_ in K) and refuses(lambda: versus({**pair(-0.8), "coo_w6x": {**pair(0)["coo_w6x"], "혼성E": None}}, OK_), Q.Hold), "–COO⁻ 와 황산 이온: 식에 든 종에 G 가 똑같은 다른 구조가 있으면 (확인 단일점이 없어 볼 수 없으므로) 말하지 않는다 (규칙 8) · ⛔음성: 확인 단일점이 없거나 값이 수가 아니면 말하지 않는다")

        # 물을 사이에 둔 쌍 (규칙 13) — 손으로 놓은 것
        def linked(d, ang, r=2.08, water=False):
            """Zn · 물 하나 (r Å) · 그 수소에서 d Å 떨어진 산소 (O–H···O 각 ang°). water = 그 산소가 황산이 아니라 물의 것."""
            o = [r, 0.0, 0.0]; h = [r + 0.59, 0.77, 0.0]; u = unit(sub(o, h)); x = add(h, mul(rot([0.0, 0.0, 1.0], math.radians(ang), u), d)); y = unit(sub(x, h)); far = [("H", add(x, mul(y, 0.97))), ("H", add(x, mul(rot([0.0, 0.0, 1.0], 1.8, y), 0.97)))] if water else [("S", add(x, mul(y, 1.49)))]
            return [("Zn", [0.0, 0.0, 0.0]), ("O", o), ("H", h), ("H", [r + 0.59, -0.77, 0.0]), ("O", x)] + far
        chk(shared(linked(1.8, 170)) and shared(linked(1.8, 170), 150) and shared(linked(1.8, 140)) and not shared(linked(1.8, 140), 150) and shared(linked(2.49, 131)) and abs(bridges(linked(1.8, 140))[0][1] - 140) < 1e-6, "수소 결합: 첫 껍질의 물이 이온의 산소를 2.5 Å 안 · 130° 넘게 향하면 물을 사이에 둔 쌍이다")
        chk(not shared(linked(2.51, 170)) and not shared(linked(1.8, 129)) and not shared(linked(1.8, 170, r=3.9)) and not shared(linked(1.8, 170, water=True)), "⛔음성: 멀거나 · 꺾였거나 · 둘째 껍질의 물이거나 · 이온이 아니라 다른 물에 건 것은 세지 않는다")
        got = [shared(place(parse("so4_w6x"), i)) for i in range(40)]; chk(any(got) and not all(got), "수소 결합: 난수로 놓은 시작에는 있는 것도 없는 것도 있다")

        def rec(n, g, bad=(), note=True, todo=(), **k):
            """만든 판독 하나 — g = {이름표: G (Eh)} · E = G − 0.1. 폭은 이름표의 첫 글자 (묶음) 로 낸다."""
            low = {b: min((x for q, x in g.items() if q[0] == b), default=None) for b in "AB"}; ab = [x for x in low.values() if x is not None]; one_ = {"이완": {b: [q for q in g if q[0] == b] for b in "AB"}, "진동": {b: [q for q in g if q[0] == b] for b in "AB"}, "묶음의_최저_G": low, "최저_G": min(ab, default=None), "훑기_폭_eV": abs(ab[0] - ab[1]) * ev if len(ab) == 2 else None}
            x = min(g, key=g.get) if g else None; two_ = (["rz"] if "_w" in n else []) + ["hy"]
            return {"종": n, "고른_것": {"줄임": copy.deepcopy(one_), "카드": one_}, "민_것": {}, "버린_것": {"opt A9": "꼴이 바뀜 (w5o0_-)"} if not g else {}, "값": {q: {"잡": "fq", "E": y - 0.1, "G": y} for q, y in g.items()}, "답": {"이름표": x, "잡": "fq", "E": g[x] - 0.1, "G": g[x]} if g else None, "남은_잡": list(todo),
                    "덧잡": {q: {"됨": q not in bad, "E": g[x] - 0.1, "까닭": "안 됨" if q in bad else ""} for q in two_} if g and note else {}, "남은_구조": {q: q for q in g}, **k}
        r0 = rec("so4_w6x", {"A1": -5.0, "A2": -4.99, "B1": -4.995}); s1, s2, s3, s4 = (sift(r0, x) for x in ({"A1", "A2", "B1"}, {"A2", "B1"}, {"A1", "A2"}, set()))
        chk(s1 == r0 and s2["답"]["이름표"] == "B1" and s2["덧잡"] == {} and eq(s2["고른_것"]["카드"]["훑기_폭_eV"], 0.005 * ev) and eq(Q.spread(s2), 0.005 * ev) and s3["답"] == r0["답"] and s3["덧잡"] == r0["덧잡"] and Q.spread(s3) is None and s4["답"] is None and s1["버린_것"] == {} and s2["버린_것"] == {"fq A1": "물을 사이에 두지 않았다 (규칙 13)"} and Q.census(s2, lambda x: False) == {"본_것": 3, "남은_것": 2, "떨어진_것": 0, "다른_꼴": 0, "실패": 1} and r0["값"].keys() == {"A1", "A2", "B1"} and eq(taken([rec("cell", {"A1": -5.0, "B1": -4.999})])["cell"]["폭"], 0.001 * ev), "거르기: 남은 구조에서 답과 폭을 다시 낸다 · 답이 바뀌면 확인 단일점을 비운다 · 한 묶음이 비면 폭이 없다 · 받은 판독은 안 바꾼다")
        near_, bent, none_ = linked(1.8, 170), linked(1.8, 140), linked(1.8, 100); q_ = lambda m: sort_pairs([r0, rec("so4_w5_out1", {"A1": -5.0})], lambda n, x, job: m[x]); (u1, w1), seen = q_({"A1": none_, "A2": near_, "B1": bent}); z1 = seen["so4_w6x"]
        chk(u1["답"]["이름표"] == "B1" and w1["답"]["이름표"] == "A1" and set(seen) == {"so4_w6x"} and z1 == {"본_것": 3, "수소_결합이_있는_것": 2, "뺀_것": ["A1"], "답이_바뀌었나": True, "더_곧은_각에서도_같은_답": False, "더_곧은_각의_남은_것": 1} and q_({"A1": near_, "A2": none_, "B1": bent})[1]["so4_w6x"]["더_곧은_각에서도_같은_답"] is True, "거르기: 물을 사이에 둔 쌍의 종에만 건다 · 150° 로 조인 답이 같은지도 적는다")
        # 앞 단계의 값
        led_ = P.load(P.Z.LEDGER)["decisions"]; keep_ = P.Z.LEDGER; h_ = lambda **k: (P.dump(fl, {"decisions": [{**next(x for x in led_ if x["id"] == HEXA), **k}]}), hexa())[1]; fl = tempfile.mktemp(prefix="zn_bind_led_"); a0 = hexa()
        try:
            P.Z.LEDGER = fl; a1 = [h_(), h_(decision_state="proposed"), h_(ratification={"state": "pending"}), h_(id="x"), h_(machine={})]
        finally:
            P.Z.LEDGER = keep_; os.remove(fl)
        chk(a0 == a1[0] == LOWER_ONE and a1[1:] == [None] * 4, "물만 두른 아연의 기준은 결정 원장의 개정 11 에서 읽는다 · ⛔음성: 비준 전이거나 없으면 없다")
        F4, FC = (os.path.join(P.REPO, "db/properties", x) for x in ("zn_step4_reading_2026_12_31.json", "zn_step2_chain_reading_2026_12_31.json")); s4_, ch_ = P.load(F4), P.load(FC); k_ = known(s4_, ch_, LOWER_ONE); w0 = next(r for r in s4_["종"] if r["종"] == "w6")
        chk(Q.sha(F4) == STEP4 and set(k_) == {"h2o", "w6", "coo", "coo_w5"} and all(k_[n][k] is not None for n in ("h2o", "w6", "coo_w5") for k in (*K, "폭")) and k_["w6"]["혼성E"] == w0["덧잡"]["hy"]["E"] and k_["coo"]["혼성E"] is None and k_["h2o"]["반지름E"] == k_["h2o"]["E"] and k_["coo"]["G"] > k_["coo"]["E"], "앞 단계: 물 · [Zn(H₂O)₆]²⁺ · –COO⁻ 착물은 4 단계의 한 구조에서, 맨 –COO⁻ 와 두 폭은 사슬 길이의 확정 기록에서")
        off = lambda n, d_: {**s4_, "종": [{**r, "답": {**r["답"], "G": r["답"]["G"] + d_, "E": r["답"]["E"] + d_}} if r["종"] == n else r for r in s4_["종"]]}
        chk(refuses(lambda: known(off("coo_w5", 1e-6), ch_, LOWER_ONE), Q.Hold) and refuses(lambda: known(off("h2o", 1e-6), ch_, LOWER_ONE), Q.Hold), "⛔음성: 4 단계가 받은 물 · –COO⁻ 착물이 앞 단계의 답과 다르면 멈춘다")
        nan_ = float("nan"); ch2 = json.loads(json.dumps(ch_)); ch2["고른_구조"]["zn_paa1_m"]["G"] = nan_; chk(all(refuses(lambda n_=n_: known(off(n_, nan_), ch_, LOWER_ONE), Q.Hold) for n_ in ("h2o", "w6", "coo_w5")) and refuses(lambda: known(s4_, ch2, LOWER_ONE), Q.Hold), "⛔음성: 앞 단계의 기준값 하나라도 수가 아니면 멈춘다 (견줌이 거짓이 되어 지나가지 않는다)")
        v_ = {"a": {**dict.fromkeys(K, 0.0), "폭": 0.03}, "b": {**dict.fromkeys(K, 0.0), "폭": 0.0}, "h2o": {**dict.fromkeys(K, 0.0), "폭": 0.04}}; chk(eq(gap(v_, (("a",), ("b",), 0))["폭"], 0.03) and eq(gap(v_, (("a",), ("b",), 1))["폭"], 0.07) and eq(gap(v_, (("a",), ("b",), 2))["폭"], 0.11) and eq(gap(v_, (("b",), ("a",), 2))["폭"], (0.03 ** 2 + 0.08 ** 2) ** 0.5) and eq(gap(v_, (("a",), ("b",), 2), (("b",), ("a",), 2))["폭"], 0.06) and gap({**v_, "h2o": {**v_["h2o"], "폭": None}}, (("a",), ("b",), 2))["폭"] is None, "폭: 한 종이 식에 두 번 들면 그 폭도 두 배로 (따로 움직이는 둘로 치지 않는다) · 양쪽에 같은 수면 지운다")
        c5 = {**ch_, "표지": {Q.LOWER: {"paa1_m": "까닭", "i3_paa1_m": "x"}}, "고른_구조": {**ch_["고른_구조"], "zn_paa1_m": {**ch_["고른_구조"]["zn_paa1_m"], "G_가_똑같은_것": [{"이름표": "A1", "E": -2.0, "G": -1.0}, {"이름표": "B2", "E": -1.9, "G": -1.0}]}}}; g5 = carried(c5, SAME1); chk(g5 == ({"coo": "앞 단계에서 — 까닭"}, {"coo_w5": [(-1.0, -1.9, "B2")]}) and carried(ch_, SAME1) == ({}, {}), "앞 단계의 표지와 G 가 똑같은 다른 구조를 받은 종에 옮긴다")
        z6 = P.load(os.path.join(P.REPO, P.RAW0, "zn_w6_r2_smd", "receipt.json"))["summary"]; mv = lambda dE, dG: {**s4_, "종": [{**r, "답": {**r["답"], "E": z6["E"] + dE / ev, "G": z6["G"] + dG / ev}} if r["종"] == "w6" else r for r in s4_["종"]]}; h6 = lambda *a: refuses(lambda: known(mv(*a[:2]), ch_, *a[2:]), Q.Hold); w6_ = lambda *a: known(mv(*a[:2]), ch_, *a[2:])["w6"]
        chk(h6(0.0, 0.011) and h6(0.0, 0.011, "딴 말") and h6(-0.011, 0.02, LOWER_ONE) and eq(w6_(0.0, 0.009)["G"], z6["G"] + 0.009 / ev) and w6_(0.002, 0.03, LOWER_ONE)["G"] == z6["G"] and w6_(0.002, 0.03, LOWER_ONE)["E"] == z6["E"] and eq(w6_(0.0, -0.02)["G"], z6["G"] - 0.02 / ev), "물만 두른 아연: 0 단계의 것이 0.01 eV 넘게 낮으면 멈추고, 사용자가 정한 뒤에만 더 낮은 쪽을 쓴다 (에너지가 0.01 eV 안에서 같을 때만)")
        # 판독 전체 (규칙 1)
        nm = next(iter(SETS)); adopt(SETS[nm]); e3 = {"so4_w5": -3.0, "so4": -1.0, "so4_w6x": -4.0, "so4_w5_out1": -4.0 + (EXP + 0.02) / ev, "coo_aq2": -2.5, "coo_w6x": -5.0, "coo_w5_out1": -5.0 - 0.9 / ev, "cell_w5": k_["w6"]["G"] - k_["h2o"]["G"] - 7.0, "cell": -7.0}
        world = lambda **k: [k[n] if n in k else rec(n, {"A1": e3[n], "B1": e3[n] + 0.01 / ev}) for n in SETS[nm]]; SH = lambda **k: {"schema": "zn_shortlist/v1", "앞선_절반": Q.HALF, "문턱_eV": Q.LIMIT, "세트": {nm: [{"종": n, "합쳐서": k.get(n, 0.0), "표시": "" if (k.get(n, 0.0) or 9) <= 0.05 or n not in k else Q.LOWER} for n in SETS[nm]]}}
        good = lambda n, x, job: near_; J_ = lambda recs, short=None, geom=good, chain=ch_, s=s4_, pick=LOWER_ONE: judge(recs, s, chain, SH() if short is None else short, geom, nm, pick); j0 = J_(world())
        chk("표" in j0 and j0["황산_이온"]["말"] == "맞는다" and j0["–COO⁻ 와 황산 이온"]["말"].endswith("쉽다") and len(j0["표"]) == 8 and j0["표지"][Q.LOWER] == {} and all(x["폭"] is not None for x in j0["표"]) and "→ 황산 이온" in "\n".join(show(j0)), "판독: 다 모이면 표와 두 말을 낸다")
        hold = lambda say, *a, **k: (lambda r: set(r) == {"말", "까닭"} and say in r["말"] + " ".join(r["까닭"]) and "값은 다 모인 뒤" in "\n".join(show(r)))(J_(*a, **k)); wide_ = rec("cell", {"A1": -7.0, "B1": -7.0 + 0.06 / ev})
        chk(hold("안 끝난 종", world(cell=rec("cell", {"A1": -7.0, "B1": -7.0}, todo=["A3 진동"]))) and hold("안 끝난 종", world()[:-1]) and hold("기준으로 할지", world(), s=mv(0.0, 0.02), pick=None) and hold("남은 구조가 없는", world(cell_w5=rec("cell_w5", {}))) and hold("폭을 못 잰", world(cell=rec("cell", {"A1": -7.0}))) and hold("두 배로", world(cell=wide_)) and hold("확인 단일점이 안 된", world(so4=rec("so4", {"A1": -1.0, "B1": -1.0}, bad=("hy",)))), "⛔음성: 안 끝난 종 · 빠진 종 · 남은 구조가 없는 종 · 폭을 못 잰 종 · 폭이 0.05 eV 를 넘는 종 · 안 된 단일점이 하나라도 있으면 까닭만 낸다 (값이 없다)")
        chk(hold("so4 (hy)", world(so4=rec("so4", {"A1": -1.0, "B1": -1.0}, note=False))) and hold("so4_w5 (rz)", world(so4_w5=(lambda r_: {**r_, "덧잡": {"hy": r_["덧잡"]["hy"]}})(rec("so4_w5", {"A1": -3.0, "B1": -3.0})))) and hold("다른 기준", world(), {**SH(), "문턱_eV": 0.2}) and hold("다른 기준", world(), {**SH(), "schema": "zn_shortlist/v9"}) and hold("안 맞는다", world(), {**SH(), "세트": {nm: [{**x, "합쳐서": 0.09} for x in SH()["세트"][nm]]}}), "⛔음성: 확인 단일점이 목록에 아예 없거나 하나만 있어도 · 표지의 근거가 다른 기준이거나 수와 표시가 안 맞아도 까닭만 낸다")
        jc = J_(world(), chain=c5); chk("coo" in jc["표지"][Q.LOWER] and sum("⚑" in x and "coo" in x for x in show(jc)) >= 2 and "coo_w5" in jc["G 가 똑같은 다른 구조"] and any("G 가 똑같은 다른 구조 — coo_w5: B2" in x for x in show(jc)), "표지: 앞 단계의 표지가 이 표의 줄에도 붙는다 (규칙 8)")
        chk(hold("--shortlist", world(), {"schema": "x"}) and hold("--shortlist", world(), {**SH(), "세트": {nm: SH()["세트"][nm][:-1]}}) and hold("수소 결합한 것이 없다", world(), geom=lambda *a: none_) and hold("확인 단일점이 없다", world(), geom=lambda n, x, job: none_ if x == "A1" and n == "so4_w6x" else near_) is False and hold("폭을 못 잰", world(), geom=lambda n, x, job: none_ if x == "A1" and n == "so4_w6x" else near_), "⛔음성: 표지의 근거가 모자라거나 · 수소 결합한 쌍이 한 묶음에라도 없으면 까닭만 낸다")
        three = rec("so4_w6x", {"A1": -4.0 - 0.01 / ev, "A2": -4.0, "B1": -4.0}); chk(hold("확인 단일점이 없다", world(so4_w6x=three), geom=lambda n, x, job: none_ if x == "A1" and n == "so4_w6x" else near_) and "표" in J_(world(so4_w6x=three)), "⛔음성: 거른 뒤에 답이 바뀌어 확인 단일점이 그 구조의 것이 아니면, 새로 낼 때까지 까닭만 낸다")
        jf = J_(world(), SH(cell=0.07, so4=None)); chk(set(jf["표지"][Q.LOWER]) == {"cell", "so4"} and "0.070" in jf["표지"][Q.LOWER]["cell"] and "값이 없었을" in jf["표지"][Q.LOWER]["so4"] and sum("⚑" in x for x in show(jf)) == 2 + 2, "표지: 더 낮은 꼴이 남아 있을 수 있는 종은 그 종이 든 줄마다 따라간다")
        # 명령줄 — 확정 기록을 쓰고, 덜 끝난 자료로 다시 읽으면 못 쓰게 바꾼다
        W = tempfile.mkdtemp(prefix="zn_bind_j_"); r0_, f0_, g0_, fj, fs = P.F.read, globals()["finder"], hexa, os.path.join(W, "zn_step3a_reading_2099_01_01.json"), os.path.join(W, "short.json"); P.dump(fs, SH()); pick_ = [LOWER_ONE]; recs_ = [world()]; rt = os.path.join(P.REPO, "db/inputs", nm)

        def cmd(*x):
            av, bf = sys.argv, io.StringIO(); sys.argv = ["zn_bind.py", *x]; P.F.read = lambda root, w: (recs_[0], Q.seal_of(nm)); globals()["finder"] = lambda root, w: good; globals()["hexa"] = lambda: pick_[0]
            try:
                with contextlib.redirect_stdout(bf), contextlib.redirect_stderr(bf):
                    rc = main()
            except SystemExit as e:
                rc = e.code
            finally:
                sys.argv, P.F.read = av, r0_; globals()["finder"], globals()["hexa"] = f0_, g0_
            return rc, bf.getvalue()
        def ends(w, names, txt="x"):
            """고른 구조의 끝 파일을 만든다."""
            for n in names:
                os.makedirs(os.path.join(w, f"{n}__A1_opt"), exist_ok=True); open(os.path.join(w, f"{n}__A1_opt", f"{n}__A1_opt_final.xyz"), "w").write(n + txt)
        try:
            ends(W, SETS[nm]); A_ = ["read", rt, "--work", W, "--step4", F4, "--chain", FC, "--shortlist", fs, "--json", fj]; x1 = cmd(*A_); d1 = Q.accept(fj, KIND) if x1[0] == 0 else {}
            g1 = d1["고른_구조"]; chk(set(g1) == set(SETS[nm]) and g1["cell"] == {"고른_세트": nm, "이름표": "A1", "잡": "fq", "E": g1["cell"]["E"], "G": g1["cell"]["G"], "구조_sha256": hashlib.sha256(b"cellx").hexdigest()}, "확정 기록: 종마다 고른 구조의 세트 · 이름표 · 잡 · 끝 구조 파일의 지문을 적는다")
            W2 = os.path.join(W, "two"); ends(W2, ["cell"]); same_ = located(copy.deepcopy(d1), nm, [W, W2]); ends(W2, ["cell"], "y"); l1, l2, l3 = (located(copy.deepcopy(x), nm_, w_) for x, nm_, w_ in ((d1, nm, [W, W2]), (d1, nm, [W2]), (d1, "다른 세트", [W2]))); shutil.rmtree(W2)
            chk(same_["고른_구조"] == g1 and "폴더마다 다르다" in l1["까닭"][0] and "고른_구조" not in l1 and "파일이 없다" in l2["까닭"][0] and l3["고른_구조"] == g1, "⛔음성: 고른 구조의 파일이 없거나 폴더마다 다르면 까닭만 낸다 · 다른 세트에서 온 것은 건드리지 않는다")
            A9 = {"이름표": "B2", "잡": "fq", "E": -1.0, "G": -1.0}; p9 = picked([{"종": "a", "답": A9, "두배": {"답을_낸_세트": "둘째"}}, {"종": "b", "답": A9, "두배": {"답을_낸_세트": "첫째"}}, {"종": "c", "답": A9}, {"종": "d", "답": None}], "본", "둘")
            chk({n_: x_["고른_세트"] for n_, x_ in p9.items()} == {"a": "둘", "b": "본", "c": "본"} and p9["a"] == {"고른_세트": "둘", **A9}, "시작을 두 배로 늘린 종: 답이 나온 세트의 이름을 적는다")
            chk(x1[0] == 0 and d1["봉인"] == Q.seal_of(nm) and set(d1["확정"]["세트"]) == {nm, *ch_["확정"]["세트"]} and set(d1["확정"]["받은_판독"]) == {os.path.basename(x) for x in (F4, FC, fs)} and d1["황산_이온"]["말"] == "맞는다", "명령줄: 확정 기록 — 읽은 세트의 봉인 · 받은 판독의 지문 · 규칙의 판")
            open(os.path.join(W, "s4.json"), "w").write(open(F4, encoding="utf-8").read() + "\n"); bad_ = [cmd(*[os.path.join(W, "s4.json") if x == F4 else x for x in A_]), cmd(*[fs if x == FC else x for x in A_]), cmd(*A_[:6]), cmd(*[x for x in A_ if x not in ("--shortlist", fs)])]
            chk([x[0] for x in bad_] == [2] * 4 and "지문" in bad_[0][1] and "확정 기록이 아니다" in bad_[1][1] and Q.accept(fj, KIND) == d1, "⛔음성 명령줄: 정해 둔 4 단계 판독이 아니거나 · 사슬 길이의 확정 기록이 아니거나 · 받을 것을 덜 주면 읽기 전에 멈춘다")
            pick_[0] = None; os.makedirs(os.path.join(W, "sub")); fk = os.path.join(W, "sub", "none.json"); x3 = cmd(*A_[:-1], fk); pick_[0] = LOWER_ONE; chk(x3[0] == 3 and "기준으로 할지" in x3[1] and not os.path.exists(fk) and Q.accept(fj, KIND) == d1, "⛔음성 명령줄: 물만 두른 아연의 기준을 정한 결정이 비준돼 있지 않으면 값을 내지 않는다")
            recs_[0] = world(cell=wide_); x2 = cmd(*A_); chk(x2[0] == 3 and "못 쓰게 바꿨다" in x2[1] and refuses(lambda: Q.accept(fj, KIND), Q.Refuse) and P.load(fj)["황산_이온"] == d1["황산_이온"] and not any(k in x2[1] for k in ("ΔG ", "eV) —", "가장 낮은 것", "훑기 폭 0")), "덜 끝난 자료로 다시 읽으면 값을 안 내고, 앞의 확정 기록을 못 쓰게 바꾼다 (규칙 2)")
            # 규칙 2: 기록을 두는 곳을 따로 적었으면 거기서도 못 쓰게 바꾼다 · 안 적은 폴더와 화면으로만 본 것은 그대로 둔다
            rp, ou = os.path.join(W, "keep"), os.path.join(W, "out"); os.makedirs(rp); os.makedirs(ou); fz = os.path.join(rp, "zn_step3a_reading_2099_01_02.json"); P.dump(fz, d1); bf = io.StringIO(); go_ = lambda *x: withdraw(*x[:1], "zn_step3a_reading_", KIND, [nm], "덜 끝났다", *x[1:])
            with contextlib.redirect_stdout(bf):
                n0 = go_(None, rp), go_(os.path.join(ou, "new.json")); still = "확정" in P.load(fz); n1 = go_(os.path.join(ou, "new.json"), rp)
            chk(n0 == ([], []) and still and "그대로 두었다" in bf.getvalue() and n1 == ["zn_step3a_reading_2099_01_02.json"] and "무효" in P.load(fz), "못 쓰게 바꾸기: 나갈 곳이 작업 폴더면 --records 로 적은 곳의 앞 기록까지 본다 · ⛔음성: 안 적은 폴더는 손대지 않고 · --json 없이 읽었으면 바꾸지 않는다")
        finally:
            shutil.rmtree(W, ignore_errors=True)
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
            a_, g_ = V["so4_w5"]["답"], finder(root, [w]); f_ = lambda k: P.read_xyz(os.path.join(w, f"so4_w5__{a_['이름표']}_{k}", f"so4_w5__{a_['이름표']}_{k}_final.xyz")); w2 = os.path.join(W, "w2"); shutil.copytree(os.path.join(w, f"so4_w5__{a_['이름표']}_opt"), os.path.join(w2, f"so4_w5__{a_['이름표']}_po")); os.rename(os.path.join(w2, f"so4_w5__{a_['이름표']}_po", f"so4_w5__{a_['이름표']}_opt_final.xyz"), os.path.join(w2, f"so4_w5__{a_['이름표']}_po", f"so4_w5__{a_['이름표']}_po_final.xyz"))
            chk(g_("so4_w5", a_["이름표"], "fq") == f_("opt") and finder(root, [w2])("so4_w5", a_["이름표"], "pf") == f_("opt") and refuses(lambda: finder(root, [w, w2])("so4_w5", a_["이름표"], "fq"), P.Refuse) and refuses(lambda: g_("cell", "A1", "fq"), P.Refuse), "구조 찾기: 진동은 이완한 구조 · 밀어서 다시 낸 것은 민 뒤의 구조에서 · ⛔음성: 그 종의 폴더가 없거나 둘이면 거부")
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


def withdraw(path, start, kind, names, why, also=None):
    """덜 끝난 자료로 다시 읽었을 때 못 쓰게 바꿀 기록 (규칙 2) — 나갈 곳 (--json) 의 폴더에서, 그리고 기록을 두는 곳을 따로 적었으면 (also = --records · 나갈 곳이 작업 폴더일 때) 거기서도. --json 을 안 주고 읽었으면 (화면으로만 봤으면) 바꾸지 않고 그렇게 말한다.
    ⚠ 적어 주지 않은 폴더의 기록에는 손대지 않는다 — 시험 삼아 읽은 것이 저장소의 기록을 바꾸면 안 된다."""
    if not path:
        print("  (--json 없이 읽었다 — 앞의 확정 기록은 그대로 두었다)"); return []
    return [f for d in dict.fromkeys(os.path.abspath(x) for x in (os.path.dirname(os.path.abspath(path)), also) if x) for f in Q.void(d, start, kind, names, why)]


def finder(root, works):
    """(종, 이름표, 잡) → 그 값을 낸 구조 (진동은 이완한 구조에서, 밀어서 다시 낸 것은 민 뒤의 구조에서). 판독이 이미 출력의 지문과 결합을 확인한 뒤에만 부른다."""
    F = [P.F.Funnel(root, os.path.abspath(w), look="fast") for w in works]; by = {s["name"]: s for s in F[0].species}

    def geom(n, tag, job):
        own = [f for f in F if any(x.startswith(n + "__") for x in os.listdir(f.work))]
        if len(own) != 1:
            raise P.Refuse(f"{n}: 이 종의 폴더가 {len(own)} 곳이다")
        return own[0].geom(by[n], {"fq": "opt", "pf": "po"}[job], tag)
    return geom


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
    ap.add_argument("--species", nargs="+", default=[]); ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--work", nargs="+", default=[]); ap.add_argument("--step4"); ap.add_argument("--chain"); ap.add_argument("--shortlist"); ap.add_argument("--json"); ap.add_argument("--records")
    a = ap.parse_args(); todo = a.species or [n for v in SETS.values() for n in v]
    if a.cmd == "list":
        for n in todo:
            sp = parse(n); print(f"  {n:<13s} 전하 {sp['q']:+d} · 원자 {n_atoms(sp)} · 주 꼴 {sp['main']} · 묶음마다 {RULE[sp['kind']]}")
        return 0
    if a.cmd == "read":
        if not (a.set and a.work and a.step4 and a.chain and a.shortlist):
            ap.error("read 는 세트 폴더와 --work · --step4 · --chain · --shortlist 가 다 있어야 한다")
        root = os.path.abspath(a.set); name = os.path.basename(root)
        try:
            Q.ledger(); adopt(of(root)); chain = Q.accept(a.chain, C.KIND)
            if Q.sha(a.step4) != STEP4:
                raise P.Refuse("4 단계의 판독이 정해 둔 것과 다르다 (지문) — 다른 판을 쓰려면 이 도구의 STEP4 부터 고친다")
            recs, h = P.F.read(root, [os.path.abspath(w) for w in a.work]); out = located(judge(recs, P.load(a.step4), chain, P.load(a.shortlist), finder(root, a.work), name, hexa()), name, a.work)
        except (P.Refuse, Q.Refuse) as x:
            print(f"⛔ {x}"); return 2
        print("\n".join(show(out)))
        if "표" not in out:                                                # 표가 안 나왔으면 종마다의 이름표 · 폭도 찍지 않는다 (규칙 1)
            for f in withdraw(a.json, "zn_step3a_reading_", KIND, [name], out["말"], a.records):      # 덜 끝난 자료로 다시 읽었다 (규칙 2) — 값의 파일은 쓰지 않는다
                print(f"  ⚠ 앞의 확정 기록을 못 쓰게 바꿨다: {f}")
            return 3
        if a.json:
            Q.dump(a.json, Q.close({"세트": name, "봉인": h, **out}, KIND, {name: h, **chain["확정"]["세트"]}, [a.step4, a.chain, a.shortlist]))
        return 0
    if a.cmd != "search" or not a.xtb or not a.xtb.startswith("/") or not a.out:
        ap.error("search 는 --xtb (절대경로) 와 --out 이, build · check · run · status 는 세트 폴더가 있어야 한다")
    return search(a.xtb, os.path.abspath(a.out), todo, a.jobs)


if __name__ == "__main__":
    sys.exit(main())
