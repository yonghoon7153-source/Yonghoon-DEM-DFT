#!/usr/bin/env python3
"""zn_iodine.py — Zn 배터리 6 단계 (카드 2 절 ④): 바인더 토막이 물속에서 I₂ · I₃⁻ 를 붙잡나 · 밀어내나 · 가르지 못하나 — 종 · 시작 구조 훑기 · 세트 · 돌리기 · 판정.

  python3 tools/zn/zn_iodine.py list
  python3 tools/zn/zn_iodine.py search --xtb /절대/xtb --out D [--species 이름…] [--jobs 4]             시작 구조 훑기 (클라우드에서)
  python3 tools/zn/zn_iodine.py second --xtb /절대/xtb --old D --frag <맨 토막을 이완한 작업 폴더…> --out D2 [--species 이름…] [--jobs 4]      둘째 훑기 — 세트는 이것으로 짓는다
  python3 tools/zn/zn_iodine.py build  <zn_step6a_날짜> --search D… --kept <db/structures/zn_step2_relaxed_…> --step2 <2 단계 판독 JSON…>
  python3 tools/zn/zn_iodine.py build  <zn_step6b_날짜> --search D… --cell <3a 판독 JSON> <작업 폴더…> --pvdf <3b 판독 JSON> <작업 폴더…>
  python3 tools/zn/zn_iodine.py check  <세트> [--approved]
  python3 tools/zn/zn_iodine.py run    <세트> --work W --orca /절대/orca [--species 이름…] [--np_cap 12] [--min_np 4] [--retry]
  python3 tools/zn/zn_iodine.py status <세트> --work W [--width 150]
  python3 tools/zn/zn_iodine.py read   <세트> --work W… [--with <다른 묶음의 판독 JSON…>] [--json F]      결합의 표 · 토막마다의 말 · 토막 짝마다의 말
  python3 tools/zn/zn_iodine.py --selftest

이름: i3_ · i2_ + 토막. 토막 = pvdf (시작의 반은 F 에 · 반은 CH₂ 의 H 에 닿게 놓는다 — 카드의 두 자세) · paa3rr_h (산) · paa3rr_m (맨 –COO⁻) · zn_paa3rr_m (그 –COO⁻ 에 [Zn(H₂O)₅]²⁺) · cell (셀룰로스) · i3_2paa3rr_h = 산 사슬 둘이 I₃⁻ 를 감싸는 시작 구조 하나.
  i2 · i3 · iodide 는 저마다 홀로 (iodide 는 I₂ + I⁻ → I₃⁻ 의 잰 값과 견주는 데만 쓴다). 세트 6a = PAA 쪽과 홀로인 요오드 · 6b = PVDF · 셀룰로스.
결합 에너지 = 복합체 − 토막 − X (저마다 이완 · 물속 · SMD18). ΔG 에는 둘이 하나가 되는 몫 −0.082 eV (1 기압 → 1 M) 를 더한다.
꼴은 끝난 구조에서 센다: 요오드에서 가장 가까운 토막 원자가 5.0 Å 밖이면 떨어진 것 · I–I 가 3.40 Å 보다 길면 갈라진 것. 이완하면 요오드가 F 와 H 에 함께 닿으므로 PVDF 의 두 자세를 따로 세지 않고, 갈래마다 가장 가까운 거리를 표에 적는다.
둘째 훑기 (개정 7 의 규칙 8): 앞 훑기에서 이완해 둔 것은 그대로 두고 점수만 다시 매긴다 (물의 몫을 GFN2 의 ALPB 물로). I₃⁻ 가 든 종에는 묶음마다 '씨앗 시작' 120 개를 더한다 — 맨 토막을 DFT 로 이완한 구조 가운데
  꼴이 제 것이고 최저에서 0.15 eV 안인 서로 다른 것 (낮은 것부터 많아야 여섯) 에 요오드를 난수 방향에서 막 닿게 놓는다. 사슬이 둘이면 둘째 사슬도 그 목록에서 뽑는다. 까닭은 zn_again.py 의 머리글.
점수의 확인 (개정 7 의 규칙 6 과 같은 줄): 훑은 종에서 DFT 단일점의 최저가 두 묶음 다 점수로 12 등 안인가. 아니면 표의 그 줄 아래에 '더 낮은 꼴이 남아 있을 수 있다' 를 적는다 (말은 바꾸지 않는다). 2 단계에서 받은 I₃⁻ 두 종은 그 판독이 적은 것을 옮긴다.
앞 단계의 도구 (zn_search · zn_funnel · zn_strip · zn_bind · zn_again) 를 그대로 부르고 놓는 법 · 꼴 · 세트 · 판정만 여기 것이다.

말의 규칙 (결과 전 · db/properties 의 6 단계 등록): 문턱 w = 0.05 eV (토막이나 X 가 전하를 띠면 0.10) 와 훑기 폭 가운데 큰 것.
  붙는다 = 결합 E 와 G 가 다 −w 아래이고 혼성 범함수에서도 음수 · Zn 이 있으면 반지름을 1.39 Å 로 바꿔도 그대로 · 맨 –COO⁻ 면 0.38 eV 를 물 쪽으로 옮겨도 그대로.
  밀려난다 = E 와 G 가 다 +w 위이고 혼성에서도 양수 (Zn 이 있으면 반지름을 바꿔도 그대로) — 요오드가 닿은 채 남은 구조에서만.
  나머지는 다 가르지 못한다 — 까닭을 적는다.

⛔ 이 도구가 못 하는 것
  · I₃⁻ 를 밀어내는 힘의 크기 · 막을 지나는 장벽 · 셔틀을 막는지를 말하지 않는다 (2 M 의 이온 세기와 막이 모형에 없다).  · 전역 최저를 찾지 않는다.
  · 문헌의 흡착 에너지 (기체 · 용매 없음) 와 한 축에 놓지 않는다 — 기체 칸은 물속 구조에서 낸 단일점이라 눈금으로만 본다.  · I₅⁻ 는 없다.
"""
import argparse
import hashlib
import json
import math
import multiprocessing
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zn_again as A  # noqa: E402
import zn_bind as B  # noqa: E402
import zn_chain as C  # noqa: E402
from zn_bind import P, S, T  # noqa: E402
from zn_starts import add, bonded, dist, dot, mul, rand_unit, read_xyz, rot, sub, unit, xyz_text  # noqa: E402

Z, F, Refuse, EV = P.Z, P.F, P.Refuse, P.EV
X = {"i3": {"q": -1, "n": 3, "d": S.I_I, "ko": "I₃⁻"}, "i2": {"q": 0, "n": 2, "d": 2.68, "ko": "I₂"}}      # 전하 · 원자 수 · 놓을 때의 I–I (Å)
PIECE = {"pvdf": (0, 23, False, "PVDF"), "paa3rr_h": (0, 32, False, "PAA –COOH"), "paa3rr_m": (-1, 31, False, "PAA –COO⁻"), "zn_paa3rr_m": (1, 47, True, "PAA –COO⁻·Zn²⁺"), "cell": (0, 51, False, "셀룰로스")}      # 전하 · 원자 수 · Zn 이 있나
ION = "paa3rr_m"                                                         # 맨 –COO⁻ — δ 를 옮겨 보는 토막
STEP2 = ("i3_paa3rr_h", "i3_paa3rr_m")                                   # 2 단계에서 이미 이완한 복합체
SETS = {"zn_step6a": {"홀로": ["i2", "i3", "iodide"], "받음": ["paa3rr_h", "paa3rr_m", "zn_paa3rr_m", *STEP2], "훑음": ["i2_paa3rr_h", "i2_paa3rr_m", "i3_zn_paa3rr_m", "i2_zn_paa3rr_m", "i3_2paa3rr_h"]},
        "zn_step6b": {"홀로": [], "받음": ["pvdf", "cell"], "훑음": ["i3_pvdf", "i2_pvdf", "i3_cell", "i2_cell"]}}      # 세트 이름의 앞 (뒤는 _날짜) → 종 · 도는 차례
NAME = re.compile(r"(?P<x>i3|i2)_(?P<two>2)?(?P<piece>pvdf|paa3rr_h|paa3rr_m|zn_paa3rr_m|cell)")
GAP = {**S.CONTACT, "F": 3.45, "Zn": 4.0}                                # 요오드가 막 닿는 거리 (Å) — O–H 의 H · 다른 H · C · O 는 2 단계의 값 · F 는 반데르발스 합 · Zn 은 첫 껍질 밖
NEAR = 5.0                                                               # Å — 이보다 멀면 떨어진 것 (개정 1 ④)
SAME, MIXED, DELTA = 0.05, 0.10, 0.38                                    # eV — 문턱 (중성끼리 · 전하가 끼면: 개정 1 ⑤) · 아세트산 이온에서 잰 치우침 δ
SEEDS = {"i3": F.RULE["starts"]["I3L"], "i2": 0}                         # 둘째 훑기에서 묶음마다 더하는 씨앗 시작 (개정 7 의 규칙 2 · 8) — 점수는 둘 다 zn_again.py 의 것 (ALPB 물)
MISSED = {"i2_paa3rr_h": 0.077}                                          # 점수를 고를 때의 확인 (등록의 추가 기록 12-30) 에서 낮은 넷이 DFT 최저를 0.05 eV 넘게 놓친 종 → 그 폭 (eV). 세트의 등수가 어떻든 값 옆에 적는다
TRI = -0.1682                                                            # eV — I₂ + I⁻ → I₃⁻ (물 · 25 °C · K = 698 M⁻¹: Palmer 1984) 의 −RT ln K
RAW_I3 = "db/raw/zn_step2a_2026_12_24/gabia_1228_015150/i3__R1_opt/i3__R1_opt_final.xyz"
RAW_I2 = f"{P.RAW0}/i2_r2_smd18/i2_r2_smd18.xyz"
FIXED = "사슬 3 으로 굳힌다"                                              # zn_chain.py 의 말 — 이것이 아니면 PAA 세트를 짓지 않는다
TOOL, TITLE = "tools/zn/zn_iodine.py", "6 단계 (요오드종이 바인더에 붙나)"

Z.ENV["smd18z"], Z.ENV_NAME["smd18z"] = Z.ENV["smd18"], "물 (SMD18 · Zn 반지름 1.39 Å)"
P.R_ZN.update(smd18=2.10, smd18z=1.39)
P.EXTRA["s8"] = F.KIND["s8"] = ("r2e", "SMD18 로 다시")                  # 요오드가 없는 토막에서 SMD 와 SMD18 이 같은 값인가 — 카드: 'SMD18 을 그 표의 모든 항에'
P.NOTE.add("s8")


# ── 종 ──────────────────────────────────────────────────────────────────────
def parse(name):
    """'i3_pvdf' → {'kind', 'x', 'piece', 'two', 'q', 'n', 'main'} — 모르는 이름은 거부한다."""
    m = NAME.fullmatch(name)
    if not m or m["two"] and name != "i3_2paa3rr_h":
        raise ValueError(f"모르는 종 이름 {name!r}")
    (q, n, zn, _), x, k = PIECE[m["piece"]], X[m["x"]], 2 if m["two"] else 1
    return {"name": name, "kind": "ZnL" if zn else "I3L", "x": m["x"], "piece": m["piece"], "two": k == 2, "q": k * q + x["q"], "n": k * n + x["n"],
            "main": "w5o0_O1_" * zn + m["x"] + "_x2" * (k == 2)}


def n_atoms(sp):
    return sp["n"]


def spec(n):
    """종 이름 → 세트에 적히는 고정 칸 — 짓기와 대조가 같은 것을 본다. 고르기: both = 훑은 것을 차례대로 · ref = 이완 하나만 · given = 앞 단계의 답을 받아 덧잡만."""
    f = lambda kind, q, env, mode, main, extra, K=1, top=1: {"kind": kind, "q": q, "env": env, "mode": mode, "main": main, "K": K, "pass": top, "extra": extra}
    if n == "iodide":
        return f("given", -1, "smd18", "given", "given", ["ws", "hy", "gs"])
    if n in X:
        return f("I3L", X[n]["q"], "smd18", "both", n, ["hy", "gs"])
    if n in PIECE:
        q, _, zn, _ = PIECE[n]
        return f("given", q, "smd", "given", "w5o0_O1" if zn else "free", ["s8"] + ["rz"] * zn + ["hy", "gs"])
    sp = parse(n)
    if n in STEP2:
        return f("given", sp["q"], "smd18", "given", sp["main"], ["hy", "gs"])
    K = F.RULE["starts"][sp["kind"]] + SEEDS[sp["x"]]
    if sp["two"]:
        return f(sp["kind"], sp["q"], "smd18", "ref", sp["main"], ["gs"], K)
    return f(sp["kind"], sp["q"], "smd18", "both", sp["main"], ["rz"] * (sp["kind"] == "ZnL") + ["hy", "gs"], K, F.RULE["pass"])


def count(n):
    return 1 if n == "iodide" else X[n]["n"] if n in X else PIECE[n][1] if n in PIECE else parse(n)["n"]


# ── 꼴 ──────────────────────────────────────────────────────────────────────
def split(atoms):
    return [a for a in atoms if a[0] == "I"], [a for a in atoms if a[0] != "I"]


def kinds(rest):
    """원자마다 닿는 거리의 갈래 — O 에 붙은 H 만 OH."""
    return ["OH" if e == "H" and any(f == "O" and bonded("H", p, "O", q) for f, q in rest) else e for e, p in rest]


def touch(ion, rest):
    """요오드에 닿은 토막 원자 [(갈래, 거리 Å)] — 갈래마다 가장 가까운 하나 · 빡빡한 것부터 (빡빡함 = 거리 − 막 닿는 거리). 빡빡함이 0.5 Å 안인 갈래만 (맨 앞은 늘)."""
    g = {}
    for (_, q), k in zip(rest, kinds(rest)):
        g[k] = min(g.get(k, 1e9), min(dist(p, q) for _, p in ion))
    a = sorted(g.items(), key=lambda x: x[1] - GAP[x[0]])
    return a[:1] + [x for x in a[1:] if x[1] - GAP[x[0]] <= 0.5]


def pieces(rest):
    """탄소가 든 분자마다 원자 번호 — 공유 결합으로만 잇는다 (물 · Zn 은 안 센다)."""
    left, out = {i for i, (e, _) in enumerate(rest) if e != "Zn"}, []
    while left:
        todo = [left.pop()]; got = set(todo)
        while todo:
            i = todo.pop(); nb = {j for j in left if bonded(*rest[i], *rest[j])}
            left -= nb; got |= nb; todo += nb
        out.append(sorted(got))
    return [g for g in out if any(rest[i][0] == "C" for i in g)]


def stretch(ion):
    """I–I 결합들 (짧은 것부터 원자 수 − 1 개)."""
    return sorted(dist(p, q) for i, (_, p) in enumerate(ion) for _, q in ion[:i])[:len(ion) - 1]


_shape = B.shape


#: Å — 요오드가 토막과 공유 결합한 것으로 보는 거리. 판독 도구 (lines/am10/zn_iodine.py) 의 것과 같다 (시험이 맞대 본다): 러너가 이것을 모르면 반응해 버린 구조에 진동을 걸고, 판독이 찾는 다음 구조에는 안 건다 (반박 HH 에서 agy 가 짚었다)
REACT = {"C": 2.60, "O": 2.15, "H": 2.00, "F": 2.30}


def shape(atoms):
    """끝난 구조의 꼴 — 'i3' · 'w5o0_O1_i2' · 'i3_x2' (사슬 둘에 다 닿음). 떨어지면 _away · I 가 Zn 에 바로 붙으면 _zn · 갈라지거나 토막과 공유 결합하면 '✗ …'."""
    ion, rest = split(atoms)
    if not ion:
        return _shape(rest)
    x = {2: "i2", 3: "i3"}.get(len(ion))
    if x is None or stretch(ion)[-1] > S.I_I_MAX:
        return "✗ 요오드가 갈라짐"
    if not rest:
        return x
    if any(dist(p, r) < REACT.get(e, 0.0) for _, p in ion for e, r in rest):
        return "✗ 요오드가 토막과 결합함"
    base, at = _shape(rest), lambda some: min(dist(p, rest[i][1]) for _, p in ion for i in some)
    s, z = ("" if base == "free" else base + "_") + x, [i for i, (e, _) in enumerate(rest) if e == "Zn"]
    if at(range(len(rest))) > NEAR:
        return s + "_away"
    if z and at(z) < 3.3:
        return s + "_zn"
    many = pieces(rest)
    if len(many) > 1:
        return s + f"_x{sum(at(g) <= NEAR for g in many)}"
    return s


def facts(atoms):
    """표에 적을 것 (카드 2 절 ④ 의 표 칸): I–I 길이 · I–I–I 각 · 닿은 원자와 거리."""
    ion, rest = split(atoms); out = {"I–I_Å": [round(d, 3) for d in stretch(ion)]}
    if len(ion) == 3:
        m = min(ion, key=lambda a: max(dist(a[1], p) for _, p in ion)); a, b = (unit(sub(p, m[1])) for _, p in ion if p is not m[1])
        out["I–I–I_°"] = round(math.degrees(math.acos(max(-1.0, min(1.0, dot(a, b))))), 1)
    if rest:
        out["닿은_원자_Å"] = {{"OH": "H (O–H)", "H": "H (C–H)"}.get(k, k): round(d, 2) for k, d in touch(ion, rest)}
    return out


# ── 놓기 ────────────────────────────────────────────────────────────────────
def slide(mov, fix, way):
    """mov 를 way 의 먼 곳에서 fix 쪽으로 밀어 넣어 처음 닿는 자리에 놓는다. fix = [(좌표, mov 의 원자마다 닿는 거리)]. 길이 안 만나면 None."""
    far = None
    for i, (_, p) in enumerate(mov):
        for q, r in fix:
            d = sub(p, q); b = dot(d, way); h = b * b - dot(d, d) + r[i] ** 2
            if h >= 0 and (far is None or math.sqrt(h) - b > far):
                far = math.sqrt(h) - b
    return None if far is None else [(e, add(p, mul(way, far))) for e, p in mov]


def piece(lig, seed, rng):
    """토막 하나 — 앞 단계와 같은 배좌 (RDKit) · Zn 이 있으면 2 단계의 자리 (가운데 단위의 –O⁻ · 물 다섯)."""
    if lig in ("pvdf", "cell"):
        return B.rd_piece(lig, seed)
    a = S.rd_ligand(B.S0(lig.replace("zn_", "")), seed)
    return S.put_zn(a, rng) if lig.startswith("zn_") else a


WALL = lambda e, f: 2.3 if e == f == "H" else 2.6 if "H" in (e, f) else 3.2      # 사슬끼리 닿는 거리 (Å)


def place(sp, seed, given=None):
    """시작 하나 — 곧은 요오드종을 난수 방향에서 밀어 넣어 토막에 막 닿게 (개정 1 ④). given = 토막 구조의 목록이면 RDKit 배좌 대신 그 첫째에 놓는다 (둘째 사슬은 목록에서 뽑는다). PVDF 는 반은 F 에 · 반은 H 에 처음 닿게 (카드의 두 자세). 사슬이 둘이면 둘째 사슬을 요오드의 반대쪽에서 밀어 넣는다."""
    rng, x = random.Random(seed + 1), X[sp["x"]]
    copy = lambda a: [(e, list(p)) for e, p in a]
    for t in range(400):
        at = copy(given[0]) if given else piece(sp["piece"], seed if t == 0 else rng.randrange(1, 2 ** 30), rng)
        k = kinds(at)
        side = rng.choice("FH") if sp["piece"] == "pvdf" else None; aim = [i for i, (e, _) in enumerate(at) if side in (None, e)]
        for _ in range(30):
            c, u, way = at[rng.choice(aim)][1], rand_unit(rng), rand_unit(rng)
            ion = slide([("I", add(c, mul(u, (i - (x["n"] - 1) / 2) * x["d"]))) for i in range(x["n"])], [(q, [GAP[f]] * x["n"]) for (_, q), f in zip(at, k)], way)
            a = list(at)
            if sp["two"]:
                b = copy(rng.choice(given)) if given else piece(sp["piece"], rng.randrange(1, 2 ** 30), rng)
                kb = kinds(b); mid = lambda m: [sum(p[c_] for _, p in m) / len(m) for c_ in range(3)]
                cb, ax, an, w = mid(b), rand_unit(rng), rng.uniform(0, 2 * math.pi), unit(add(unit(sub(ion[1][1], mid(at))), mul(rand_unit(rng), 0.8)))
                b = slide([(e, add(rot(ax, an, sub(p, cb)), ion[1][1])) for e, p in b], [(q, [GAP[f] for f in kb]) for _, q in ion] + [(q, [WALL(e, f) for f, _ in b]) for e, q in at], w)
                a += b
            a += ion
            if shape(a) == sp["main"] and not S.squeezed(a) and side in (None, touch(ion, at)[0][0]):
                return a
    raise RuntimeError(f"{sp['name']}: 요오드를 놓을 자리가 없다")


B.parse, B.n_atoms, B.shape, B.place = parse, n_atoms, shape, place      # zn_bind 의 시작 만들기 (_one) 와 꼴 대조 (state_of) 가 이 이름 · 자리 · 꼴을 쓰게 한다


def search(xtb, out, todo, jobs, k=None, top=None):
    """종마다 zn_search.run 을 한 걸음 (다 COSMO 물) 으로. Zn 이 붙은 종도 두 걸음으로 하지 않는다 — 두 걸음의 첫 걸음인 ALPB 물은 I₃⁻ 를 수소에 1.96 Å 까지 잘못 붙인다 (개정 1)."""
    keep, bad = {n: getattr(S, n) for n in ("parse_name", "n_atoms", "_one", "MAIN")}, 0
    try:
        S.parse_name, S.n_atoms, S._one = parse, n_atoms, B._one
        for name in todo:
            sp = parse(name); S.MAIN = {**keep["MAIN"], sp["kind"]: sp["main"]}
            bad |= S.run(xtb, out, [name], k or F.RULE["starts"][sp["kind"]], top or (1 if sp["two"] else F.RULE["pass"]), jobs, {"_도구": f"{TOOL} (zn_search.py 를 부른다)"})
    finally:
        for n, v in keep.items():
            setattr(S, n, v)
    return bad


# ── 둘째 훑기 (개정 7 의 규칙 8) ─────────────────────────────────────────────
def bodies(sp, works):
    """씨앗 — 맨 토막을 DFT 로 이완한 구조 [(E Eh, 이름표, 원자)] 낮은 것부터. 꼴이 바뀐 이완은 버리고, 최저에서 A.WINDOW 안의 서로 다른 것만 많아야 A.MOST. 하나도 없으면 거부한다."""
    p, main = sp["piece"], "w5o0_O1" if sp["kind"] == "ZnL" else "free"; got, out = [], []
    for w in works:
        for e, t, a in A.relaxed_of(p, [w]):
            if len(a) != PIECE[p][1]:
                raise Refuse(f"{p} {t}: 원자 {len(a)} (있어야 할 {PIECE[p][1]})")
            if _shape(a) == main:
                got.append((e, f"{os.path.basename(os.path.normpath(w))}:{t}", a))
    if not got:
        raise Refuse(f"{p}: 꼴이 제 것인 이완된 구조가 하나도 없다")
    got.sort(key=lambda x: (x[0], x[1]))
    for e, t, a in got:
        if (e - got[0][0]) * EV <= A.WINDOW and not any(S.same((e, a), (o[0], o[2])) for o in out):
            out.append((e, t, a))
    return out[:A.MOST]


def _second(job):
    """시작 하나: 앞 훑기의 줄이면 (old) 이완은 그대로 두고 점수만 새로 · 씨앗이면 (given) 놓고 이완하고 점수까지."""
    xtb, sp, b, k, old, tag, given = job
    if old is None:
        out = {"batch": b, "k": k, "e": None, "s": None, "atoms": None, "ver": "", "seed": tag}
        try:
            a = place(sp, A.seed_of(sp["name"], b, k), given)
        except RuntimeError as x:
            return dict(out, state=f"✗ 시작 못 만듦 ({x})")
        r = S.relax(xtb, a, sp["q"]); out["state"] = B.state_of(sp["kind"], a, r[0] if r else None)
        if r:
            out.update(e=r[1], atoms=r[0], ver=r[2])
    else:
        out = dict(old, s=None, seed=None)
    if not out["state"].startswith("✗"):
        out["s"] = A.score(xtb, out["atoms"], sp["q"])
        if out["s"] is None:
            out["state"] = "✗ 점수를 못 냄"
    return out


def rows_in(f, cfg):
    """기록 파일 → {(묶음, 번호): 줄}. 머리 줄이 cfg 와 다르면 거부한다 (끊긴 마지막 줄은 버린다)."""
    L = open(f, encoding="utf-8").read().split("\n")[:-1]
    if not L or json.loads(L[0]) != cfg:
        raise Refuse(f"{f}: 종 · 이완 · 점수 · xtb · 씨앗이 다른 기록이다")
    return {(r["batch"], r["k"]): dict(r, atoms=[(e, p) for e, p in r["atoms"]] if r["atoms"] else None) for r in map(json.loads, L[1:])}


def second(xtb, old, works, out, todo, jobs):
    """앞 훑기 (old/<종>/ROWS.jsonl) → out/<종>/{ROWS.jsonl, SEARCH.json, 고른 구조}. 끊겼다 다시 부르면 남은 것만 한다."""
    sha, bad = hashlib.sha256(open(xtb, "rb").read()).hexdigest(), []
    for name in todo:
        sp = parse(name); K, d = F.RULE["starts"][sp["kind"]], os.path.join(out, name); f, f0 = os.path.join(d, "ROWS.jsonl"), os.path.join(old, name, "ROWS.jsonl")
        if not os.path.exists(f0):
            raise Refuse(f"{name}: 앞 훑기의 기록이 없다")
        plain = lambda x: json.loads(json.dumps(x)); cfg = {"종": name, "이완": S.RELAX, "점수": S.SCORE, "xtb": sha}; was = rows_in(f0, plain(cfg))
        if set(was) != {(b, k) for b in "AB" for k in range(K)}:
            raise Refuse(f"{name}: 앞 훑기가 덜 끝났다 (묶음마다 {K} 개 · 지금 {len(was)})")
        M = SEEDS[sp["x"]]; seeds = bodies(sp, works) if M else []; cfg = plain({**cfg, "점수": A.SCORE, "씨앗": [[t, hashlib.sha256(xyz_text(a, "seed").encode()).hexdigest()] for _, t, a in seeds]})
        os.makedirs(d, exist_ok=True); have = {i: r for i, r in rows_in(f, cfg).items() if r["state"] not in S.AGAIN} if os.path.exists(f) else {}
        jobs_ = [(xtb, sp, *i, was[i], None, None) for i in sorted(was) if i not in have]
        for i in range(M):                                                 # 두 묶음을 번갈아 — 끊겨도 고르게 남는다
            n = i % len(seeds); jobs_ += [(xtb, sp, b, K + i, None, seeds[n][1], [a for _, _, a in seeds[n:] + seeds[:n]]) for b in "AB" if (b, K + i) not in have]
        text = lambda x: json.dumps(x, ensure_ascii=False) + "\n"
        with open(f + ".new", "w", encoding="utf-8") as g:                 # 온전한 줄만 새 파일로 옮긴 뒤 바꿔 낀다 — 여기서 끊겨도 앞의 기록이 남는다
            g.writelines(map(text, [cfg] + [have[i] for i in sorted(have)]))
        os.replace(f + ".new", f)
        with open(f, "a", encoding="utf-8") as g, multiprocessing.get_context("fork").Pool(jobs) as pool:
            for r in pool.imap_unordered(_second, jobs_, chunksize=1):
                g.write(text(r)); g.flush(); have[r["batch"], r["k"]] = r
        rows = [have[i] for i in sorted(have)]; picks = S.choose(rows, 1 if sp["two"] else F.RULE["pass"]); files = {}
        for x in os.listdir(d):
            if x.endswith(".xyz"):
                os.remove(os.path.join(d, x))
        for p in picks:
            if not p["same_as"]:
                fn = f"{name}_{p['state']}_{p['tag']}.xyz"; txt = xyz_text(p["atoms"], f"{name} start, {p['state']}, batch {p['batch']} rank {p['rank']}, relaxed with GFN2-xTB COSMO water, ranked by g-xTB + GFN2-xTB ALPB water (rank only)")
                open(os.path.join(d, fn), "w", encoding="ascii").write(txt); files[p["tag"], p["state"]] = {"file": fn, "sha256": hashlib.sha256(txt.encode()).hexdigest()}
        P.dump(os.path.join(d, "SEARCH.json"), {
            "종": name, "전하": sp["q"], "스핀_다중도": 1, "원자수": sp["n"], "K_묶음마다": spec(name)["K"], "묶음마다_쓴_수": spec(name)["pass"], "주_꼴": sp["main"], "순위의_뜻": A.MEAN,
            "씨앗_구조": [{"이름표": t, "최저에서_eV": round((e - seeds[0][0]) * EV, 3)} for e, t, _ in seeds],
            "시작": [{"묶음": r["batch"], "번호": r["k"], **({"씨앗_구조": r["seed"], "씨앗": A.seed_of(name, r["batch"], r["k"])} if r["k"] >= K else {"씨앗": S.seed_of(name, r["batch"], r["k"])}), "이완_뒤": r["state"], **({"겹침": True} if r.get("겹침") else {})} for r in rows],
            "고른_것": [{"이름표": p["tag"], "꼴": p["state"], "묶음_순위": p["rank"], "번호": p["k"], "같은_구조": p["same_as"], **files.get((p["tag"], p["state"]), {})} for p in picks],
            "_설명": f"시작 구조의 출처 — 결과가 아니다. 번호 0 – {K - 1} = 앞 훑기의 난수 시작 (이완은 그대로 · 점수만 새로)" + (f", {K} – {K + M - 1} = 맨 토막의 이완한 구조에서 출발한 시작" if seeds else "") + ". xTB 는 이완 · 순위에만 썼고 에너지는 적지 않는다.",
            "_도구": f"{TOOL} second", "xtb": next((r["ver"] for r in rows if r.get("ver")), "")})
        n = {b: [p for p in picks if p["batch"] == b and p["state"] == sp["main"]] for b in "AB"}; bad += [name] * (not n["A"] or not n["B"])
        print(f"  {name:16s} 씨앗 {len(seeds)} · 주 꼴 고른 것 " + " · ".join(f"{b} {len(n[b])} (씨앗에서 {sum(p['k'] >= K for p in n[b])})" for b in "AB"), flush=True)
    if bad:
        print("⛔ 주 꼴이 한 묶음에서 하나도 안 나온 종: " + " ".join(bad))
    return 1 if bad else 0


# ── 세트 ────────────────────────────────────────────────────────────────────
def of(root):
    """세트 이름 → (앞 이름, 종의 차례). 이름은 <앞>_<날짜> 꼴만 받는다."""
    b = os.path.basename(os.path.abspath(root)); m = re.fullmatch(r"(\w+?)_(\d{4}_\d\d_\d\d)", b)
    if not m or m[1] not in SETS:
        raise Refuse(f"모르는 세트 이름 {b!r} — {' · '.join(SETS)} 뒤에 날짜를 붙인 것만 짓고 돌린다")
    return m[1], [n for v in SETS[m[1]].values() for n in v]


def alone(n):
    """홀로인 요오드종의 시작 — I₂ 는 0 단계 · I₃⁻ 는 2 단계의 이완된 구조 · I⁻ 는 원자 하나."""
    return [("I", [0.0, 0.0, 0.0])] if n == "iodide" else read_xyz(os.path.join(P.REPO, {"i2": RAW_I2, "i3": RAW_I3}[n]))


def kept(d, docs):
    """2 단계의 답 (zn_chain.py keep 이 남긴 구조 + 판독 JSON) → 받은 종의 (구조, 값) 을 내는 함수. 사슬 3 으로 굳지 않았거나 지문이 다르면 거부 · I₃⁻ 가 떨어진 종은 까닭 (글) 을 낸다."""
    said = C.read(docs)["말"]
    if not said.startswith(FIXED):
        raise Refuse(f"2 단계의 판정이 '{FIXED}' 가 아니다 ({said}) — 이 세트는 사슬 3 의 것이다")
    v, idx = C.merge(docs, C.sets())[0], P.load(os.path.join(d, "INDEX.json"))["종"]; told = {n: x for y in docs for n, x in (y.get("점수의_확인") or {}).items()}

    def take(n):
        x, i = v[n], idx[n]
        if "없음" in i:
            return i["없음"]
        f = os.path.join(d, n + ".xyz")
        if hashlib.sha256(open(f, "rb").read()).hexdigest() != i["파일_sha256"] or not i["잡"].startswith(f"{n}__{x['이름표']}_"):
            raise Refuse(f"{n}: 남겨 둔 구조가 목록의 지문이나 판독의 답과 다르다")
        return read_xyz(f), {"E": x["E"], "G": x["G"], "폭": x["폭"], "값": f"{x['세트']} · {i['잡']}", "구조": os.path.relpath(f, P.REPO).replace(os.sep, "/"), **({"점수": told[n]} if n in told else {})}
    return take


def picked(src):
    """{종: (판독 JSON, 작업 폴더들)} → 3 단계 세트가 고른 (구조, 값) 을 내는 함수. 안 끝난 종 · 지문이 다른 출력이면 거부한다."""
    def take(n):
        doc, works = src[n]; r = next((r for r in doc["종"] if r["종"] == n), None)
        if not r or r["남은_잡"] or not r.get("답"):
            raise Refuse(f"{n}: 판독에 끝난 답이 없다")
        a = r["답"]; j = f"{n}__{a['이름표']}_{'po' if a['잡'] == 'pf' else 'opt'}"; hit = [os.path.join(w, j) for w in works if os.path.exists(os.path.join(w, j, "receipt.json"))]
        if len(hit) != 1:
            raise Refuse(f"{j}: 이 잡의 폴더가 {len(hit)} 개다 (하나여야 한다)")
        rec, f = P.load(os.path.join(hit[0], "receipt.json")), os.path.join(hit[0], j)
        if rec.get("state") != "done" or not C.whole(f, rec.get("out_sha256")):
            raise Refuse(f"{j}: 끝난 잡이 아니거나 출력 · 구조가 영수증이나 올린 지문과 다르다")
        return read_xyz(f + "_final.xyz"), {"E": a["E"], "G": a["G"], "폭": P.values([r])[n]["폭"], "값": f"{doc.get('세트')} · {j}", "구조": f"{doc.get('세트')} · {j}_final.xyz"}
    return take


def build(root, dirs, take):
    """훑기 결과 + 앞 단계의 구조 → 세트. 주 꼴의 구조만 옮긴다."""
    if os.path.exists(os.path.join(root, "SHA256SUMS")):
        raise Refuse("이미 봉인된 세트다 — 새 폴더로 만든다")
    pre, order = of(root); os.makedirs(os.path.join(root, "starts"), exist_ok=True); out, none = [], {}
    put = lambda n, txt: open(os.path.join(root, "starts", n), "w", encoding="ascii", newline="\n").write(txt); one = [{"tag": "R1", "batch": "R", "rank": 1, "same_as": None}]
    for n in order:
        s = {"name": n, **spec(n)}
        if n not in SETS[pre]["훑음"]:
            got = (alone(n), None) if n in SETS[pre]["홀로"] else take(n)
            if isinstance(got, str):
                none[n] = got; continue
            put(f"{n}__R1.xyz", xyz_text(got[0], f"{n} given structure")); out.append({**s, "받은_값": got[1], "tags": one}); continue
        d = [os.path.join(x, n) for x in dirs if os.path.exists(os.path.join(x, n, "SEARCH.json"))]
        if len(d) != 1:
            raise Refuse(f"{n}: 훑기 결과가 {len(d)} 개다 (하나여야 한다)")
        doc, tags = P.load(os.path.join(d[0], "SEARCH.json")), []
        if (doc["K_묶음마다"], doc["묶음마다_쓴_수"], doc["순위의_뜻"]) != (s["K"], s["pass"], A.MEAN):
            raise Refuse(f"{n}: 훑기의 시작 수 · 넘긴 수 · 점수가 규칙과 다르다 (세트는 둘째 훑기로 짓는다)")
        for t in doc["고른_것"]:
            if t["꼴"] != s["main"] or s["mode"] == "ref" and t["이름표"] != "A1":
                continue
            tag = "R1" if s["mode"] == "ref" else t["이름표"]; tags.append({"tag": tag, "batch": tag[0], "rank": t["묶음_순위"], "same_as": t["같은_구조"]})
            if not t["같은_구조"]:
                txt = open(os.path.join(d[0], t["file"]), encoding="ascii").read()
                if hashlib.sha256(txt.encode()).hexdigest() != t["sha256"]:
                    raise Refuse(f"{n} {t['이름표']}: 훑기 기록의 지문과 다르다")
                put(f"{n}__{tag}.xyz", txt)
        out.append({**s, "tags": tags})
    P.dump(os.path.join(root, "FUNNEL.json"), {"schema": "zn_iodine/v1", "_설명": f"{TITLE} 의 시작 구조와 차례의 규칙 — 결과가 아니다. 받은_값 = 앞 단계의 원자료에서 옮긴 값.", "_도구": TOOL, "orca": Z.VERSION, "rule": F.RULE, "levels": F.levels(),
                                               "없는_종": none, "species": out})
    with open(os.path.join(root, "SHA256SUMS"), "w", encoding="ascii", newline="\n") as f:
        f.writelines(f"{Z.sha(os.path.join(root, r))}  {r}\n" for r in F.files(root))
    return check(root)


def check(root):
    """봉인 · 규칙 · 구조 대조 → (종 목록, 봉인 지문). 어긋나면 Refuse."""
    p = os.path.join(root, "SHA256SUMS")
    if not os.path.exists(p):
        raise Refuse(f"봉인 (SHA256SUMS) 이 없다: {root}")
    want, have = dict(reversed(ln.split("  ", 1)) for ln in open(p, encoding="ascii").read().splitlines()), F.files(root)
    if set(have) != set(want):
        raise Refuse(f"봉인 목록과 파일이 다르다: {sorted(set(have) ^ set(want))[:3]}")
    bad = [r for r in have if Z.sha(os.path.join(root, r)) != want[r]]
    if bad:
        raise Refuse(f"봉인된 파일이 바뀌었다: {bad[:3]}")
    doc, order, used = P.load(os.path.join(root, "FUNNEL.json")), of(root)[1], set()
    if (doc.get("schema"), doc["rule"], doc["levels"], doc["orca"]) != ("zn_iodine/v1", F.RULE, F.levels(), Z.VERSION):
        raise Refuse("세트의 규칙 · 계산 수준 · ORCA 판이 도구의 것과 다르다")
    if not set(doc["없는_종"]) <= set(STEP2) or [s["name"] for s in doc["species"]] != [n for n in order if n not in doc["없는_종"]]:
        raise Refuse("세트의 종이나 차례가 도구의 것과 다르다")
    for s in doc["species"]:
        n, w = s["name"], spec(s["name"])
        if {k: s[k] for k in w} != w:
            raise Refuse(f"{n}: 갈래 · 전하 · 용매 · 고르기 · 주 꼴 · 시작 수 · 덧잡이 종의 것과 다르다")
        if w["mode"] == "given" and n != "iodide" and None in (s["받은_값"]["E"], s["받은_값"]["G"]):
            raise Refuse(f"{n}: 받은 값이 비었다")
        if {t["batch"] for t in s["tags"]} != (set("AB") if w["mode"] == "both" and n not in X else {"R"}):
            raise Refuse(f"{n}: 묶음이 비었거나 모르는 묶음이 있다")
        for t in s["tags"]:
            if t["same_as"]:
                if not any(o["tag"] == t["same_as"] and not o["same_as"] for o in s["tags"]):
                    raise Refuse(f"{n} {t['tag']}: 같은 구조로 적힌 {t['same_as']} 이 없다")
                continue
            fn = f"starts/{n}__{t['tag']}.xyz"; used.add(fn)
            if fn not in want:
                raise Refuse(f"{n} {t['tag']}: 시작 구조가 없다")
            a = read_xyz(os.path.join(root, fn))
            if len(a) != count(n) or n != "iodide" and shape(a) != w["main"] or n == "iodide" and a[0][0] != "I":
                raise Refuse(f"{n} {t['tag']}: 원자 수나 꼴이 종의 것과 다르다 ({len(a)})")
    if used != set(want) - {"FUNNEL.json"}:
        raise Refuse(f"안 쓰는 시작 구조가 있다: {sorted(set(want) - {'FUNNEL.json'} - used)[:3]}")
    return doc["species"], Z.sha(p)


# ── 돌리기 ───────────────────────────────────────────────────────────────────
KB = 3.166811563e-6                                                      # 볼츠만 상수 (Eh/K · CODATA 2018)
_out, _read, Base = Z.parse_out, Z.read_job, P.Strip


def parse_out(text):
    """직선 분자 (I₂ · I₃⁻) 에는 ORCA 가 대칭수 표를 안 찍는다 → 대칭수 줄로 T·S(rot) 를 대칭수 1 로 옮긴다 (차는 kT ln σ). 그 줄이 없으면 지어내지 않는다."""
    r = _out(text)
    if r.get("srot1") is None and r.get("srot") is not None and r.get("T") and "The molecule is recognized as being linear" in text:
        sn = re.findall(r"Symmetry Number:\s*(\d+)", text)
        if sn:
            r["srot1"] = r["srot"] + KB * r["T"] * math.log(int(sn[-1]))
    return r


def read_job(root, work, job):
    """zn_strip.read_job 에 하나를 더한다: 요오드가 든 물속 잡은 출력에 찍힌 요오드 반지름이 SMD18 의 2.74 Å 여야 한다 (안 찍혀도 거부)."""
    r = _read(root, work, job)
    if r["ok"] and job["env"].startswith("smd18") and any(e == "I" for e, _ in read_xyz(os.path.join(root, "starts", job["start"]))):
        i = Z.parse_out(open(os.path.join(work, job["job"], job["job"] + ".out"), encoding="utf-8", errors="replace").read())["radii"].get("I")
        if i is None or abs(i - 2.74) > 0.02:
            r["why"].append(f"요오드의 용매 반지름이 {i} Å 다 (SMD18 은 2.74)"); r.update(ok=False, code="skip" if job["role"] == "note" else "solvent")
    return r


def d4(work, job):
    """그 잡 출력의 분산 (D4) 에너지 (Eh) — 없으면 None."""
    x = re.findall(r"^Dispersion correction\s+(-?\d+\.\d+)", open(os.path.join(work, job, job + ".out"), encoding="utf-8", errors="replace").read(), re.M)
    return float(x[-1]) if x else None


class Iodine(Base):
    def job(self, s, kind, tag):
        j = super().job(s, kind, tag)
        return dict(j, env="smd18" if kind == "s8" else "smd18z" if kind == "rz" and s["env"] == "smd18" else j["env"])

    def prepare(self, s, kind, tag):
        j = super().prepare(s, kind, tag)
        if j["env"] == "smd18z":
            i = os.path.join(self.root, j["input"]); t = open(i, encoding="ascii").read()
            open(i, "w", encoding="ascii", newline="\n").write(t.replace("\n* xyz ", f"\n%cpcm radius[30] {P.R_ZN['smd18z']} end\n* xyz ", 1))
        return j

    def plan(self, s):
        """zn_strip 의 차례 그대로 · 이완 하나만 하는 종 (사슬 둘) 은 그 끝 구조에 덧잡을 붙인다. 답에는 요오드의 모양과 분산 에너지를 적는다."""
        if s["mode"] == "ref":
            nxt, rec = super(Base, self).plan(s); a = rec.get("답")
            if nxt or not a:
                return nxt, rec
            self.__dict__.setdefault("src", {})[s["name"]] = "opt"; end = B.state_of(s["kind"], self.start(s, "R1"), self.geom(s, "opt", "R1"))
            if end != s["main"]:
                rec["답"], rec["버린_것"]["opt R1"] = None, end if end.startswith("✗") else f"꼴이 바뀜 ({end})"
                return [], rec
            a["잡"], more = "opt", rec.setdefault("덧잡", {})
            for k in s["extra"]:
                r = self.row(s, k, "R1")
                if r is None:
                    return [(k, "R1")], rec
                more[k] = {"됨": r["ok"], "E": r["E"] if r["ok"] else None, "까닭": " · ".join(r["why"])}
        else:
            nxt, rec = super().plan(s)
        a, g = rec.get("답"), (rec.get("덧잡") or {}).get("gs")
        if nxt or not a:
            return nxt, rec
        end = self.start(s, "R1") if s["mode"] == "given" else self.geom(s, self.src[s["name"]], a["이름표"])
        if s["name"] != "iodide" and split(end)[0]:
            a["요오드"] = facts(end)
        if g and g["됨"] and self.look == "read":
            g["D4"] = d4(self.work, f"{s['name']}__{a['이름표']}_gs")
        return [], rec


def adopt(order):
    """러너 (zn_strip.py) 가 이 단계의 종 · 꼴 · 세트로 돌리고 읽게 한다."""
    B.adopt(order); P.TOOL, P.STAGE, P.TITLE, P.LATER = TOOL, "6", TITLE, "접촉이 유리한지 · 불리한지 · 가르지 못하는지 적는다 (말하는 규칙은 계산 전에 적었다)"
    P.GIVEN = {n: {} for n in order if spec(n)["mode"] == "given"}; P.ORDER = list(order)
    P.check = F.check = check; P.Strip = F.Funnel = Iodine; Z.parse_out, Z.read_job = parse_out, read_job


# ── 셈 ──────────────────────────────────────────────────────────────────────
K = ("E", "G", "반지름E", "혼성E", "기체E", "D4")


def lost(r):
    """답이 없는 종 → (갈래, 말). '안 붙음' = 이완하면 다 5 Å 밖으로 갔고 나머지 꼴은 그대로다 · '손으로' = 갈라짐 · 양성자 이동 · 계산 실패 · Zn 껍질까지 바뀐 것이 섞였다 (카드: 밀어냄으로 읽기 전에 실패부터 가른다)."""
    w = list(r["버린_것"].values()); clean = "(" + re.sub(r"_x\d$", "", parse(r["종"])["main"]) + "_away)"; away = sum(clean in x for x in w)
    if not w or away < len(w):
        return "손으로", "쓸 구조가 하나도 안 남았다 — " + "; ".join(sorted(set(w))[:3])
    return "안 붙음", f"이완하면 {away} 개가 다 5 Å 밖으로 떨어진다"


def one(r):
    """판독 한 줄 → 값 (Eh) · 또는 {'없음': 갈래, '말'}. 요오드가 없는 토막은 SMD18 로 다시 낸 값을 쓴다 (카드: SMD18 을 그 표의 모든 항에)."""
    n, a, x = r["종"], r.get("답") or {}, r.get("덧잡") or {}; e = lambda k: (x.get(k) or {}).get("E")
    E, G, w = a.get("E"), a.get("G"), max((d["훑기_폭_eV"] for d in (r.get("고른_것") or {}).values() if d["훑기_폭_eV"] is not None), default=a.get("폭"))
    if n == "iodide":
        E = e("ws"); G = P.atom_G(E, 126.90447) if E is not None else None
    if E is None:
        k, say = lost(r) if NAME.fullmatch(n) else ("손으로", "물속 값을 못 냈다 — " + "; ".join(list((r.get("버린_것") or {}).values())[:2] + [y["까닭"] for y in x.values() if not y["됨"]][:2]))
        return {"없음": k, "말": say}
    if n in PIECE and "s8" in spec(n)["extra"] and e("s8") is None:       # 없는 채로 쓰면 SMD 의 토막과 SMD18 의 복합체를 견주게 된다
        return {"없음": "손으로", "말": "SMD18 로 다시 낸 값이 없다 — " + str((x.get("s8") or {}).get("까닭") or "그 잡의 기록이 없다")}
    off = e("s8") - E if n in PIECE and e("s8") is not None else None
    if off is not None:
        E, G = E + off, G if G is None else G + off
    rank = a.get("점수") or (A.told(r) if NAME.fullmatch(n) and "단일점_최저의_xTB_순위" in r else None)
    if n in MISSED:
        rank = {**(rank or {"등수": None}), "말": "더 낮은 꼴이 남아 있을 수 있다", "놓친_폭_eV": MISSED[n]}
    zn = n in PIECE and PIECE[n][2] or n not in PIECE and n not in X and n != "iodide" and parse(n)["kind"] == "ZnL"
    return {"E": E, "G": G, "반지름E": e("rz") if zn else E, "혼성E": e("hy"), "기체E": e("gs"), "D4": (x.get("gs") or {}).get("D4"), "폭": 0.0 if n in X or n == "iodide" else w, "SMD18_차": off, "요오드": a.get("요오드"), "점수": rank}


def sane(v):
    """수가 아닌 값 (NaN · 무한대) 이 있으면 거부한다 — 견줄 때 '혼성에서는 양수다' 도 '문턱 안이다' 도 거짓이 되어 확인이 조용히 지나간다 (12-30 · 결과 전에 더했다)."""
    for n, x in v.items():
        for k in (*K, "폭"):
            y = x.get(k)
            if y is not None and not (isinstance(y, (int, float)) and math.isfinite(y)):
                raise Refuse(f"{n}: {k} 가 수가 아니다 ({y!r}) — 손으로 본다")
    return v


def values(docs):
    """판독 JSON 들 → 종마다의 값. 안 끝난 종은 뺀다 · 같은 종이 두 곳에 있으면 거부한다."""
    v = {}
    for d in docs:
        for n, x in [(r["종"], one(r)) for r in d["종"] if not r["남은_잡"]] + [(n, {"없음": "안 붙음", "말": "2 단계에서 I₃⁻ 가 붙어 있지 않았다"}) for n in d.get("없는_종") or {}]:
            if n in v:
                raise Refuse(f"{n}: 두 판독에 다 있다")
            v[n] = x
    return v


def react(v, right, left):
    """왼쪽 → 오른쪽 하나로 모이는 식 (eV). ΔG 에는 분자 수가 주는 만큼 1 M 몫을 뺀다. 값이 없으면 그 칸은 None."""
    out, dn = {}, 1 - len(left)
    for k in K:
        a = [(v.get(n) or {}).get(k) for n in [right] + left]
        out[k] = None if None in a else (a[0] - sum(a[1:])) * EV + dn * P.STD_1M * (k == "G")
    w = [(v.get(n) or {}).get("폭") for n in [right] + left]; out["폭"] = None if None in w else max(w)
    return out


def bind(v, n):
    """복합체 하나의 결합 → react 의 칸 + '요오드'. 아직이면 {'아직': 안 끝난 종}, 남은 구조가 없으면 {'없음', '말'}."""
    sp = parse(n); need = [n, sp["piece"], sp["x"]]; miss = [i for i in need if i not in v]
    if miss:
        return {"아직": miss}
    gone = next((v[i] for i in need if "없음" in v[i]), None)
    if gone:
        return dict(gone)
    r = {**react(v, n, need[1:]), "요오드": v[n]["요오드"], "점수": v[n].get("점수"), "종": n}
    return {"아직": [n + " (확인 값)"], **r} if None in (r["E"], r["G"], r["반지름E"], r["혼성E"], r["폭"]) else r


def word(b, p, x):
    """토막 p 와 X 의 결합 (bind 의 줄) → {'말', '문턱', '까닭'}. 말 = 붙는다 · 밀려난다 · 가르지 못한다 · 아직 · 손으로 본다."""
    if "없음" in b:
        return {"말": "손으로 본다" if b["없음"] == "손으로" else "가르지 못한다", "문턱": None, "까닭": [b["말"] + (" — 이 자리에는 붙지 않는다" if b["없음"] == "안 붙음" else "")]}
    if "아직" in b:
        return {"말": "아직", "문턱": None, "까닭": ["안 끝난 것: " + " · ".join(b["아직"])]}
    q, _, zn, _ = PIECE[p]; w = max(MIXED if q or X[x]["q"] else SAME, b["폭"]); E, G, R = b["E"], b["G"], b["반지름E"] - b["E"]
    if E < -w and G < -w:
        why = ["혼성 범함수에서는 양수다"] * (b["혼성E"] >= 0) + [f"Zn 반지름을 1.39 Å 로 바꾸면 {max(E, G) + R:+.2f} eV 가 된다"] * (zn and max(E, G) + R >= -w) + [f"–COO⁻ 를 {DELTA} eV 옮기면 {max(E, G) + DELTA:+.2f} eV 가 된다"] * (p == ION and max(E, G) + DELTA >= -w)
        say = "붙는다"
    elif E > w and G > w:
        why = ["혼성 범함수에서는 음수다"] * (b["혼성E"] <= 0) + [f"Zn 반지름을 1.39 Å 로 바꾸면 {min(E, G) + R:+.2f} eV 가 된다"] * (zn and min(E, G) + R <= w)
        say = "밀려난다"
    else:
        why = [f"닿으면 전자 에너지는 {E:+.2f} eV 인데 자유 에너지는 {G:+.2f} eV 다 — 1 M 에서 붙어 있다고 할 만큼 내려가지 않는다" if E < -w else f"전자 에너지의 차 {E:+.2f} eV 가 문턱 {w:.2f} eV 안이다" if abs(E) <= w else f"전자 에너지는 {E:+.2f} eV 인데 자유 에너지는 {G:+.2f} eV 다"]
        say = ""
    return {"말": "가르지 못한다" if why else say, "문턱": w, "까닭": why}


def pair(a, b, p, q):
    """같은 X 에서 토막 둘 p · q 의 결합 a · b → {'차', '문턱', '말', '까닭'}. 말 = 앞이 더 낮다 · 뒤가 더 낮다 (결합 에너지가 더 음이다) · 갈리지 않는다 · 셈하지 않는다 · 아직."""
    none = lambda say, why: {"차": None, "문턱": None, "말": say, "까닭": why}
    if "없음" in a or "없음" in b:
        return none("셈하지 않는다", [f"{PIECE[k][3]}: {x['말']}" for k, x in ((p, a), (q, b)) if "없음" in x])
    if "아직" in a or "아직" in b:
        return none("아직", ["값이 다 모이지 않았다"])
    d = {k: a[k] - b[k] for k in ("E", "G", "반지름E", "혼성E")}; thr = max(MIXED if PIECE[p][0] != PIECE[q][0] else SAME, a["폭"], b["폭"]); s = math.copysign(1.0, d["E"])
    why = [f"차 {abs(d['E']):.2f} eV 가 문턱 {thr:.2f} eV 를 넘지 않는다"] * (abs(d["E"]) <= thr) + ["ΔE 와 ΔG 의 부호가 다르다"] * (d["G"] * s <= 0) + ["혼성 범함수에서 부호가 다르다"] * (d["혼성E"] * s <= 0)
    why += [f"Zn 반지름을 1.39 Å 로 바꾸면 차가 {d['반지름E']:+.2f} eV 가 된다"] * (d["반지름E"] * s <= thr and abs(d["E"]) > thr)
    if (p == ION and s < 0) or (q == ION and s > 0):                      # –COO⁻ 가 더 세다는 말은 우리 방법의 치우침 (δ) 만큼 물 쪽으로 옮겨도 남아야 한다
        t = d["E"] - s * DELTA; why += [f"–COO⁻ 를 {DELTA} eV 옮기면 차가 {t:+.2f} eV 가 된다"] * (t * s <= thr)
    return {"차": d, "문턱": thr, "말": "갈리지 않는다" if why else "앞이 더 낮다" if s < 0 else "뒤가 더 낮다", "까닭": why}


def tri(v):
    """I₂ + I⁻ → I₃⁻ 의 ΔG 를 잰 값과 — 0.10 eV 안이면 같은 토막에서 I₂ 와 I₃⁻ 를 견줘도 된다. 값이 모자라면 None."""
    if any("G" not in (v.get(n) or {}) for n in ("i2", "i3", "iodide")):
        return None
    g = react(v, "i3", ["i2", "iodide"])["G"]
    return None if g is None else {"ΔG": g, "잰_값": TRI, "차": g - TRI, "된다": abs(g - TRI) <= MIXED}


def again(v):
    """홀로인 I₂ · I₃⁻ 가 앞 단계 (0 · 2 단계) 의 전자 에너지와 같은가 (eV) — 0.001 을 넘으면 다른 계산이다."""
    old = lambda f: P.load(os.path.join(P.REPO, os.path.dirname(f), "receipt.json"))["summary"]["E"]
    return {n: (v[n]["E"] - old(f)) * EV for n, f in (("i2", RAW_I2), ("i3", RAW_I3)) if "E" in (v.get(n) or {})}


def judge(v):
    out = {"기준": tri(sane(v)), "앞_단계와의_차_eV": again(v), "토막": [], "짝": []}
    for x in X:
        got = {}
        for p in PIECE:
            got[p] = b = bind(v, f"{x}_{p}"); out["토막"].append({"X": x, "토막": p, "전하": parse(f"{x}_{p}")["q"], "결합": b, **word(b, p, x)})
        ps = list(PIECE); out["짝"] += [{"X": x, "앞": p, "뒤": q, **pair(got[p], got[q], p, q)} for i, p in enumerate(ps) for q in ps[i + 1:]]
    two, L = "i3_2paa3rr_h", "paa3rr_h"; ok = lambda *n: all("E" in (v.get(i) or {}) for i in n)
    out["사슬_둘"] = {"둘이_감쌀_때 (2 L + I₃⁻)": react(v, two, [L, L, "i3"])["E"] if ok(two, L, "i3") else None, "둘째_사슬을_더할_때": react(v, two, [f"i3_{L}", L])["E"] if ok(two, L, f"i3_{L}") else None,
                   "까닭": v[two].get("말") if two in v and "없음" in v[two] else None}
    out["SMD18_차_eV"] = {n: v[n]["SMD18_차"] * EV for n in PIECE if n in v and v[n].get("SMD18_차") is not None}
    return out


def checks(b, p, x):
    """결합 하나 (bind 의 줄) 의 확인마다 → [(이름, 그때의 값 eV, 넘었나)]. 어느 쪽인지는 ΔE 의 부호로 본다 (음수면 붙는 쪽). 그 줄에 해당 없는 확인은 값과 답이 None 이다.
    다 넘으면 word 의 말이 '붙는다' (양수 쪽이면 '밀려난다') 이고, 하나라도 못 넘으면 '가르지 못한다' 다. Zn 반지름과 –COO⁻ 보정의 값은 ΔE · ΔG 가운데 문턱에 가까운 쪽을 옮긴 것이다."""
    q, _, zn, _ = PIECE[p]; w = max(MIXED if q or X[x]["q"] else SAME, b["폭"]); E, G, R = b["E"], b["G"], b["반지름E"] - b["E"]; s = -1 if E < 0 else 1
    far, hard, ion = (lambda v: v * s > w), (max if s < 0 else min)(E, G), p == ION and s < 0
    return [("에너지", E, far(E)), ("자유 에너지", G, far(G)), ("다른 방법", b["혼성E"], b["혼성E"] * s > 0), ("Zn 반지름", hard + R if zn else None, far(hard + R) if zn else None), ("–COO⁻ 보정", hard + DELTA if ion else None, far(hard + DELTA) if ion else None)]


def toy_at(n, _kept={}):
    """만든 구조 (시험용) — 종 n 의 모양 하나. 이완한 답이 아니다: 토막은 앞 단계의 시작이나 중간 구조를 그대로 쓰고, 요오드종은 놓는 규칙 (place) 대로 붙인다 (rdkit 이 없어도 된다)."""
    global piece
    if n not in _kept:
        rd = lambda *q: read_xyz(os.path.join(P.REPO, "db", *q))
        if n in X or n == "iodide":
            _kept[n] = alone(n)
        elif n in PIECE:
            _kept[n] = rd("inputs/zn_binder_cluster_2026_12_23/starts/pvdf3.xyz") if n == "pvdf" else rd("inputs/zn_step3a_2026_12_28/starts/cell__A1.xyz") if n == "cell" else rd("structures/zn_step2_interim_2026_12_29", n + ".xyz")
        else:
            real, piece = piece, lambda lig, seed, rng: toy_at(lig)
            try:
                _kept[n] = place(parse(n), 3)
            finally:
                piece = real
    return [(e, list(p)) for e, p in _kept[n]]


TOY = {"i3_pvdf": (-0.18, 0.12), "i3_paa3rr_h": (-0.24, 0.06), "i3_paa3rr_m": (0.03, 0.27), "i3_zn_paa3rr_m": (-0.42, -0.17), "i3_cell": (-0.26, 0.05), "i2_pvdf": (-0.17, 0.11), "i2_paa3rr_h": (-0.22, 0.07), "i2_paa3rr_m": (-0.62, -0.30), "i2_zn_paa3rr_m": (-0.25, 0.04), "i2_cell": (-0.24, 0.06)}      # 지어낸 ΔE · ΔG (eV) — 시험의 바탕. 계산값이 아니다


def toy(gone=(), hole=(), hand=(), mark=(), tri=-0.15, two=-0.35, old=0.0, **k):
    """만든 판독 (시험용) — 종마다 e (ΔE eV) · g (ΔG) · hy (혼성) · rz (Zn 반지름을 바꾼 값) · w (폭) 를 i3_pvdf=dict(…) 꼴로 준다 (안 준 것은 TOY). gone = 이완하면 떨어지는 종 · hole = 아직 없는 종 · hand = 손으로 볼 종 ·
    mark = 점수가 덜 맞은 종 · tri = I₂ + I⁻ → I₃⁻ 의 ΔG · two = 사슬 둘의 ΔE (None 이면 떨어진 것) · old = 홀로인 요오드종이 앞 단계와 다른 폭. 말과 까닭은 judge 가 쓴 그대로다."""
    one_ = lambda E, G, **q: {**dict.fromkeys(K, E / EV), "G": G / EV, "D4": -0.2 / EV, "폭": 0.0, "SMD18_차": None, "요오드": None, "점수": None, **q}
    v = {n: one_(0.0, 0.0, D4=0.0) for n in (*X, "iodide", *PIECE)}; v["i3"]["G"] = (tri + P.STD_1M) / EV
    for n, (e0, g0) in TOY.items():
        q = {"e": e0, "g": g0, **k.get(n, {})}; x = parse(n)["x"]
        v[n] = one_(q["e"], q["g"] + P.STD_1M + v[x]["G"] * EV, 반지름E=q.get("rz", q["e"]) / EV, 혼성E=q.get("hy", q["e"]) / EV, 기체E=2 * q["e"] / EV, 폭=q.get("w", 0.02), 요오드=facts(toy_at(n)))
    v["i3_2paa3rr_h"] = {"없음": "안 붙음", "말": "이완하면 1 개가 다 5 Å 밖으로 떨어진다"} if two is None else one_(two, 0.0, 요오드=facts(toy_at("i3_2paa3rr_h")))
    for n in gone:
        v[n] = {"없음": "안 붙음", "말": "이완하면 6 개가 다 5 Å 밖으로 떨어진다"}
    for n in hand:
        v[n] = {"없음": "손으로", "말": "쓸 구조가 하나도 안 남았다 — ✗ 요오드가 갈라짐"}
    for n in hole:
        del v[n]
    r = {"세트": "zn_step6b_2099_01_01", "봉인": "0" * 64, "종": [], "없는_종": {}, **judge(v)}; r["앞_단계와의_차_eV"] = dict.fromkeys(X, old)
    for t in r["토막"]:
        if f"{t['X']}_{t['토막']}" in mark:
            t["결합"]["점수"] = {"등수": {"A": 15, "B": 3}, "말": "더 낮은 꼴이 남아 있을 수 있다"}
    return r


def toy_kept(d, gone=()):
    """만든 구조 폴더 (시험용) — 6 단계의 종마다 toy_at 의 모양과 INDEX.json."""
    import hashlib
    import json
    os.makedirs(d); ix = {}
    for n in dict.fromkeys(n for v in SETS.values() for ns in v.values() for n in ns):
        if n in gone:
            ix[n] = {"없음": "_away"}; continue
        t = xyz_text(toy_at(n), f"{n} toy"); open(os.path.join(d, n + ".xyz"), "w", encoding="ascii").write(t); ix[n] = {"파일": n + ".xyz", "파일_sha256": hashlib.sha256(t.encode()).hexdigest()}
    json.dump({"종": ix}, open(os.path.join(d, "INDEX.json"), "w", encoding="utf-8"), ensure_ascii=False)


def show(r):
    f = lambda x: "     —" if x is None else f"{x:+6.2f}"; L = ["결합 에너지 (eV · 음수 = 붙는 쪽 · 괄호 = 복합체의 전하)  ΔE     ΔG   ΔE[Zn 1.39 Å] 혼성 ΔE  기체 ΔE*  D4 몫  훑기 폭   I–I (Å) · 각 · 닿은 원자 (Å)"]

    def row(lab, b):
        if "E" not in b:
            return f"  {lab:<28s} " + (b["말"] if "없음" in b else "아직 — " + " · ".join(b["아직"]))
        i = b["요오드"] or {}
        return f"  {lab:<28s} " + "  ".join(f(b[k]) for k in K) + f"   {'—' if b['폭'] is None else format(b['폭'], '.3f')}   " + "/".join(f"{d:.2f}" for d in i.get("I–I_Å", [])) + (f" · {i['I–I–I_°']:.0f}°" if "I–I–I_°" in i else "") + (" · " + " · ".join(f"{k} {d:.2f}" for k, d in i["닿은_원자_Å"].items()) if "닿은_원자_Å" in i else "")
    for x in r["토막"]:
        lab = f"{X[x['X']]['ko']} · {PIECE[x['토막']][3]} ({x['전하']:+d})"
        L.append(row(lab, x["결합"]))
        L.append(f"      → {x['말']}" + (f" (문턱 {x['문턱']:.2f} eV)" if x["문턱"] else "") + (" — " + " · ".join(x["까닭"]) if x["까닭"] else ""))
        k = x["결합"].get("점수") or {}
        if k.get("말", "").startswith("더"):
            L.append(f"      ⚠ {k['말']} — DFT 단일점의 최저가 시작 구조를 줄 세운 점수로 " + (" · ".join(f"{b} {'—' if i is None else i} 등" for b, i in sorted((k["등수"] or {}).items())) or "—") + f" (둘 다 {A.LIMIT} 등 안이어야 한다)")
        if "놓친_폭_eV" in k:
            L.append(f"        점수를 고를 때의 확인에서 그 점수로 낮은 넷이 DFT 최저를 {k['놓친_폭_eV']:.3f} eV 놓쳤다 (등수와 상관없이 적는다)")
    L += ["  * 기체 칸은 물속에서 이완한 구조의 단일점이다 — 문헌의 용매 없는 값과 눈금을 볼 때만 쓴다", "", "토막 짝 (같은 요오드종 · 앞 − 뒤)"]
    L += [f"  {X[x['X']]['ko']}: {PIECE[x['앞']][3]} ↔ {PIECE[x['뒤']][3]}: " + (f"ΔΔE {x['차']['E']:+.3f} eV (문턱 {x['문턱']:.2f}) → " if x["차"] else "") + x["말"] + (" (" + " · ".join(x["까닭"]) + ")" if x["까닭"] else "") for x in r["짝"]]
    t, d = r["기준"], r["사슬_둘"]
    L += ["", "I₂ + I⁻ → I₃⁻: " + ("아직" if t is None else f"{t['ΔG']:+.2f} eV · 잰 값 {t['잰_값']:+.2f} eV → 같은 토막에서 I₂ 와 I₃⁻ 를 견줘도 {'된다' if t['된다'] else '안 된다'}")]
    L += [f"⚠ 홀로인 {X[n]['ko']} 가 앞 단계의 값과 {x:+.4f} eV 다르다 — 멈추고 본다" for n, x in r["앞_단계와의_차_eV"].items() if abs(x) > 0.001]
    L += [f"⚠ {PIECE[n][3]}: SMD18 로 다시 낸 값이 SMD 와 {x:+.4f} eV 다르다 — SMD18 의 값을 썼다" for n, x in r["SMD18_차_eV"].items() if abs(x) > 0.001]
    L += [f"산 사슬 둘이 I₃⁻ 를 감싸는 시작 구조 하나 (판정하지 않는다 · 사슬끼리의 수소 결합이 섞인다): " + (d["까닭"] or " · ".join(f"{k} {f(x).strip()}" for k, x in d.items() if k != "까닭"))]
    return L + ["  ⛔ 밀어내는 힘의 크기 · 막을 지나는 양 · '셔틀을 막는다' 로 쓰지 않는다 · 문헌의 흡착 에너지와 한 축에 놓지 않는다"]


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

    def refuses(f, word="", exc=Refuse):
        try:
            f()
        except exc as x:
            return word in str(x)
        return False
    near, IN = lambda x, y, t=1e-9: x is not None and abs(x - y) < t, os.path.join(P.REPO, "db/inputs")
    # ① 이름 · 고정 칸
    want = {"i3_pvdf": ("I3L", -1, 26, "i3"), "i2_pvdf": ("I3L", 0, 25, "i2"), "i2_paa3rr_m": ("I3L", -1, 33, "i2"), "i3_paa3rr_m": ("I3L", -2, 34, "i3"), "i3_zn_paa3rr_m": ("ZnL", 0, 50, "w5o0_O1_i3"), "i2_zn_paa3rr_m": ("ZnL", 1, 49, "w5o0_O1_i2"), "i2_cell": ("I3L", 0, 53, "i2"), "i3_2paa3rr_h": ("I3L", -1, 67, "i3_x2")}
    chk(all((x["kind"], x["q"], x["n"], x["main"]) == w for n, w in want.items() for x in [parse(n)]), "이름: 갈래 · 전하 · 원자 수 · 주 꼴")
    chk(all(refuses(lambda n=n: parse(n), exc=ValueError) for n in ("i3_pvdf_f", "i3_paa3rr_h_f", "i2_2paa3rr_h", "i3_2cell", "i5_cell", "paa3rr_h", "i3_paa3mm_h", "i3", "")), "⛔음성: 모르는 이름을 거부")
    every = [n for v in SETS.values() for ns in v.values() for n in ns]; card = {f"{x}_{p}" for x in X for p in PIECE}
    chk(len(every) == len(set(every)) and card | {"i3_2paa3rr_h"} == {n for n in every if NAME.fullmatch(n)} and set(PIECE) | set(X) | {"iodide"} == {n for n in every if not NAME.fullmatch(n)}, "종 목록: 카드의 토막 × 두 요오드종이 다 있고 겹치지 않는다 · 사슬 둘 하나")
    chk(all(count(n) == S.n_atoms(S.parse_name(n)) and spec(n)["q"] == S.parse_name(n)["q"] for n in ("paa3rr_h", "paa3rr_m", "zn_paa3rr_m", *STEP2)) and all(B.LIG[n][:2] == PIECE[n][:2] for n in ("pvdf", "cell")), "이름: 원자 수 · 전하가 앞 단계 도구의 것과 같다")
    chk(spec("i3_zn_paa3rr_m")["extra"] == ["rz", "hy", "gs"] and spec("i3_zn_paa3rr_m")["K"] == 600 and spec("i2_zn_paa3rr_m")["K"] == 480 and spec("i3_cell")["K"] == 240 and spec("i2_cell")["K"] == 120 and spec("zn_paa3rr_m")["extra"] == ["s8", "rz", "hy", "gs"] and spec("cell")["env"] == "smd" and spec("i3_paa3rr_m")["mode"] == "given" and spec("i3_2paa3rr_h")["mode"] == "ref" and spec("i3")["mode"] == "both", "고정 칸: 시작 수는 개정 1 · Zn 이 있으면 반지름 잡 · 요오드가 없는 토막은 SMD18 로 다시")
    chk(of("x/zn_step6a_2027_01_01") == ("zn_step6a", [n for v in SETS["zn_step6a"].values() for n in v]) and all(refuses(lambda n=n: of(n)) for n in ("zn_step6a", "zn_step6_2027_01_01", "zn_step3b_2026_12_30", "zn_step6b_2027_1_1")), "⛔음성: 세트 이름은 앞 이름 + 날짜일 때만")
    chk(all(GAP[k] == S.CONTACT[k] for k in S.CONTACT) and (SAME, MIXED, DELTA) == tuple(float(x) for x in re.search(r"SAME, MIXED, DELTA = ([\d.]+), ([\d.]+), ([\d.]+)", open(os.path.join(HERE, "zn_rank.py"), encoding="utf-8").read()).groups()) and near(TRI, -8.617333262e-5 * 298.15 * math.log(698), 1e-4), "수: 닿는 거리는 2 단계의 것 · 문턱 셋은 3 단계의 것 · 잰 값은 −RT ln 698")
    # ② 꼴
    raw = lambda n: T.read_xyz(os.path.join(IN, "zn_binder_cluster_2026_12_23", "starts", n + ".xyz")); hept, pv, cell = raw("paa3_coo_rr"), raw("pvdf3"), raw("cellobiose_me2")
    bar = lambda n, c, u, d=2.9: [("I", add(c, mul(u, (i - (n - 1) / 2) * d))) for i in range(n)]
    f1 = next(p for e, p in pv if e == "F"); cen = [sum(p[c] for _, p in pv) / len(pv) for c in range(3)]; out_ = unit(sub(f1, cen)); side = T.perp(out_, [0.3, 1.0, 0.2])
    a, h1 = pv + bar(3, add(f1, mul(out_, 3.4)), side), max((p for e, p in pv if e == "H"), key=lambda p: dist(p, cen)); b_ = pv + bar(2, add(h1, mul(unit(sub(h1, cen)), 3.0)), T.perp(unit(sub(h1, cen)), [0.3, 1.0, 0.2]), 2.7)
    ta, tb = facts(a)["닿은_원자_Å"], facts(b_)["닿은_원자_Å"]; chk(shape(a) == "i3" and shape(b_) == "i2" and list(ta)[0] == "F" and near(ta["F"], min(dist(p, q) for e, p in pv if e == "F" for f, q in a if f == "I"), 0.006) and list(tb)[0] == "H (C–H)" and shape(pv) == "free" and shape(bar(3, [0, 0, 0], [1.0, 0, 0])) == "i3" and shape(bar(2, [0, 0, 0], [1.0, 0, 0], 2.7)) == "i2", "꼴 · 닿은 원자: PVDF 의 F 쪽과 CH₂ 쪽은 닿은 원자로 갈린다 · 홀로인 요오드종")
    o2 = unit(sub(h1, cen)); at_ = lambda d: pv + bar(3, add(h1, mul(o2, d)), T.perp(o2, [0.3, 1.0, 0.2])); chk(shape(at_(5.01)) == "i3_away" and shape(at_(4.99)) == "i3", "⛔음성: 5.0 Å 밖이면 떨어진 것")
    by_ = lambda e, d: shape([(e, [0.0, 0.0, 0.0]), ("F", [0.0, 0.0, -9.0])] + bar(2, [d + 1.35, 0.0, 0.0], [1.0, 0, 0], 2.7)); am10 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lines/am10/zn_iodine.py"), encoding="utf-8").read()
    chk([[by_(e, r + s_) for s_ in (-0.01, 0.01)] for e, r in REACT.items()] == [["✗ 요오드가 토막과 결합함", "i2"]] * 4 and 'REACT = {"C": 2.60, "O": 2.15, "H": 2.00, "F": 2.30}' in am10 and REACT == {"C": 2.60, "O": 2.15, "H": 2.00, "F": 2.30}, "⛔음성: 요오드가 토막과 공유 결합 거리에 있으면 접촉이 아니다 · 그 거리는 판독 도구의 것과 같다")
    chk(shape(pv + bar(3, add(f1, mul(out_, 3.6)), side, 3.41)).startswith("✗") and not shape(pv + bar(3, add(f1, mul(out_, 3.6)), side, 3.39)).startswith("✗") and shape(pv + bar(2, add(f1, mul(out_, 3.6)), side, 3.5)).startswith("✗") and shape(pv + bar(3, add(f1, mul(out_, 3.6)), side)[:1]).startswith("✗") and shape(pv + [("I", add(at_(3.6)[-1][1], mul(o2, d))) for d in (0.0, 2.8, 6.4)]).startswith("✗"), "⛔음성: I–I 가 3.40 Å 보다 길거나 요오드가 하나뿐이면 갈라진 것")
    g_ = facts(pv + [("I", [30.0, 0, 0]), ("I", [32.9, 0, 0]), ("I", [35.4, 1.5, 0])]); chk(g_["I–I_Å"] == [2.9, 2.915] and near(g_["I–I–I_°"], 149.0, 0.1) and "I–I–I_°" not in facts(b_) and "닿은_원자_Å" not in facts(bar(2, [0, 0, 0], [1.0, 0, 0], 2.7)), "표의 칸: I–I 길이 · 가운데 원자에서 잰 각")
    o_ = [0.0, 0.0, 0.0]; chk(touch([("I", o_)], [("F", [3.5, 0, 0]), ("H", [0, 3.4, 0]), ("C", [0, 0, 4.3]), ("H", [0, -2.7, 0]), ("O", [0, -3.66, 0])]) == [("F", 3.5), ("OH", 2.7), ("O", 3.66), ("H", 3.4)], "닿은 원자: 갈래마다 하나 · 막 닿는 거리에서 잰 빡빡함의 차례 · O 에 붙은 H 는 따로 · 0.5 Å 넘게 뜬 것은 뺀다")
    # ③ 놓기 — rdkit 없이 (0 단계 폴더의 토막을 난수로 돌린 것)
    turn = lambda at, seed: [(e, rot(ax, an, p)) for r in [random.Random(seed)] for ax, an in [(rand_unit(r), r.uniform(0, 6))] for e, p in at]; real = (S.rd_ligand, B.rd_piece)

    def lig(sp, seed):
        at = turn(hept, seed); c = next(i for i, (e, p) in enumerate(at) if e == "C" and len(o := [j for j, (f, q) in enumerate(at) if f == "O" and bonded("C", p, "O", q)]) == 2 and not any(f == "H" and bonded("O", at[j][1], "H", q) for j in o for f, q in at))
        o = [j for j, (f, q) in enumerate(at) if f == "O" and bonded("C", at[c][1], "O", q)]; at += [("H", add(at[o[1]][1], mul(unit(sub(at[o[1]][1], at[c][1])), 0.97)))] * (sp["state"] == "h")
        return [at[i] for i in [c] + o] + [x for i, x in enumerate(at) if i not in [c] + o]
    S.rd_ligand, B.rd_piece = lig, lambda n, seed: turn({"pvdf": pv, "cell": cell}[n], seed)
    try:
        for n in ("i3_pvdf", "i2_pvdf", "i3_cell", "i2_paa3rr_h", "i3_zn_paa3rr_m", "i2_zn_paa3rr_m", "i3_2paa3rr_h"):
            sp = parse(n); at = [place(sp, 100 + i) for i in range(10)]; L_ = [[p[0] - GAP[p[1]] for p in [(dist(q, r), k) for (_, r), k in zip(re_, kinds(re_)) for _, q in io_]] for io_, re_ in map(split, at)]
            chk(all(len(x) == sp["n"] and shape(x) == sp["main"] and all(near(d, X[sp["x"]]["d"], 1e-6) for d in stretch(split(x)[0])) for x in at) and at[0] == place(sp, 100) != at[1] and all(near(min(g), 0.0, 1e-6) for g in L_), f"놓기 {n}: 원자 수 · 주 꼴 · 곧은 요오드가 토막에 막 닿는다 (겹치지 않는다) · 같은 씨앗은 같다")
        first = [touch(*split(place(parse("i3_pvdf"), i)))[0][0] for i in range(60)]; chk(20 <= first.count("F") <= 40 and set(first) == {"F", "H"}, f"놓기: PVDF 의 시작은 반이 F 에 · 반이 CH₂ · CH₃ 의 H 에 처음 닿는다 ({first.count('F')} : {first.count('H')})")
        n_, keep_s = [], shape; globals()["shape"] = lambda a: n_.append(1) or "x" if len(n_) < 3 else keep_s(a)
        try:
            place(parse("i2_cell"), 1); chk(len(n_) == 3, "⛔음성: 놓은 꼴이 주 꼴이 아니면 다시 놓는다")
        finally:
            globals()["shape"] = keep_s
        two = [split(place(parse("i3_2paa3rr_h"), i)) for i in range(12)]; pq = [(e, f, dist(p, q)) for ion, re_ in two for e, p in re_[:32] for f, q in re_[32:]]
        far_ = lambda h, r: min((d for e, f, d in pq if (e == "H") + (f == "H") == h), default=9.0) > r - 1e-6; chk(far_(2, 2.3) and far_(1, 2.6) and far_(0, 3.2) and all(len(pieces(re_)) == 2 for _, re_ in two) and all(max(min(dist(p, q) for _, p in ion for _, q in re_[k:k + 32]) for k in (0, 32)) <= NEAR for ion, re_ in two), "놓기: 사슬 둘은 서로 겹치지 않고 둘 다 요오드에 닿는다")
        one_c = lambda e, f: slide([(e, [0.0, 0.0, 0.0])], [([1.0, 1.0, 0.0], [WALL(e, f)])], [1.0, 0, 0]); chk(near(dist(one_c("C", "O")[0][1], [1.0, 1.0, 0.0]), 3.2) and one_c("C", "O")[0][1][0] > 1 and near(dist(one_c("H", "O")[0][1], [1.0, 1.0, 0.0]), 2.6) and near(dist(one_c("H", "H")[0][1], [1.0, 1.0, 0.0]), 2.3) and slide([("C", [0.0, 0.0, 0.0])], [([0.0, 9.0, 0.0], [3.2])], [1.0, 0, 0]) is None, "밀어 넣기: 오는 쪽에서 처음 닿는 자리 · 길이 안 만나면 없음 · 사슬끼리는 H–H 2.3 · H–무거운 원자 2.6 · 무거운 원자끼리 3.2 Å")
        one_ = two[0]; off = [(e, add(p, [40.0, 0.0, 0.0])) if i >= 32 else (e, p) for i, (e, p) in enumerate(one_[1])] + one_[0]; chk(shape(off) == "i3_x1", "⛔음성: 사슬 하나가 떨어지면 x1 — 주 꼴이 아니다")
        z = place(parse("i3_zn_paa3rr_m"), 5); zi, zr = split(z); w1 = next(i for i in range(32, 47) if zr[i][0] == "O"); u = unit(zr[w1][1]); mv = [(e, add(p, mul(u, 1.7))) if w1 <= i < w1 + 3 else (e, p) for i, (e, p) in enumerate(zr)]
        chk(shape(mv + [(e, add(p, [0.0, 0.0, 0.0])) for e, p in zi]).startswith("w4o1_O1_i3") and (lambda g_: "w5o0_O1_i3_zn" in g_ and "w5o0_O1_i3" not in g_)({shape(zr + bar(3, mul(d_, 3.2 + X["i3"]["d"]), d_)) for r_ in [random.Random(4)] for d_ in [rand_unit(r_) for _ in range(300)]}), "⛔음성: 물 하나가 나가거나 요오드가 Zn 에 바로 붙으면 주 꼴이 아니다")
        # ④ 이완 앞뒤
        s0 = place(parse("i2_paa3rr_h"), 3); h = next(i for i, (e, p) in enumerate(s0) if e == "H" and any(f == "O" and bonded("H", p, "O", q) for f, q in s0)); far = [(e, add(p, [9.0, 9.0, 9.0])) if e == "I" else (e, p) for e, p in s0]
        chk(B.state_of("I3L", s0, s0) == "i2" and B.state_of("I3L", s0, far) == "i2_away" and B.state_of("I3L", s0, [(e, add(p, [5.0, 0, 0])) if i == h else (e, p) for i, (e, p) in enumerate(s0)]) == "✗ 양성자 이동" and B.state_of("I3L", s0, None).startswith("✗") and B.state_of("I3L", s0, s0[:-1] + [("I", add(s0[-1][1], [9.0, 0, 0]))]) == "✗ 요오드가 갈라짐", "⛔음성: 양성자가 옮겨 가거나 · 요오드가 갈라지거나 · 떨어지면 주 꼴이 아니다")
        W = tempfile.mkdtemp(prefix="zn_iod_t_"); led0, env0 = Z.LEDGER, {k: os.environ.get(k) for k in ("PATH", "FAKE_ORCA_PLAN", "FAKE_ORCA_E", "FAKE_ORCA_LOG", "FAKE_ORCA_CYCLES", "ZN_ORCA_TEST_HOST")}; keep_c = (C.read, C.merge)
        try:
            # ⑤ 훑기 — 가짜 xtb
            fx = os.path.join(W, "xtb"); open(fx, "w").write(S.FAKE_XTB.replace("{py}", sys.executable).replace('"%.6f" % (float(r[1]) + 0.5)', "r[1]")); os.chmod(fx, 0o755); was = (S.parse_name, S.n_atoms, S._one, S.MAIN)
            with contextlib.redirect_stdout(io.StringIO()):
                rc = search(fx, W, ["i3_zn_paa3rr_m", "i3_2paa3rr_h", "i2_pvdf"], 2, k=6)
            d = {n: P.load(os.path.join(W, n, "SEARCH.json")) for n in ("i3_zn_paa3rr_m", "i3_2paa3rr_h", "i2_pvdf")}; log = open(fx + ".log").read()
            chk(rc == 0 and [d[n]["주_꼴"] for n in d] == ["w5o0_O1_i3", "i3_x2", "i2"] and "두_걸음" not in d["i3_zn_paa3rr_m"] and "--alpb" not in log and "--cosmo" in log and [t["이름표"] for t in d["i3_2paa3rr_h"]["고른_것"]] == ["A1", "B1"] and len(d["i2_pvdf"]["고른_것"]) > 2 and "zn_iodine" in d["i2_pvdf"]["_도구"], "훑기: 다 COSMO 물 한 걸음 (Zn 이 있어도) · 사슬 둘은 묶음마다 하나만 넘긴다")
            chk((S.parse_name, S.n_atoms, S._one, S.MAIN) == was, "훑기가 끝나면 zn_search 의 것이 제자리로 돌아온다")
            # ⑤-2 둘째 훑기 — 가짜 xtb (ALPB 는 CPCM-X 와 값이 다르고, 이완은 요오드만 0.02 Å 민다)
            fy = os.path.join(W, "xtb2"); src = S.FAKE_XTB.replace("{py}", sys.executable).replace('else -10.5 + 0.5 * x', 'else -11.0 + 2 * x if "--alpb" in a else -10.5 + 0.5 * x')
            src = src.replace('for r in rows: r[1] = "%.6f" % (float(r[1]) + 0.5)', 'for r in rows: r[3] = "%.6f" % (float(r[3]) + 0.02 * (r[0] == "I"))').replace('mode == "noscore" and "--gxtb" in a', 'mode == "noscore" and "--alpb" in a')
            open(fy, "w").write(src); os.chmod(fy, 0o755); ruler, seeds0, O1, N1 = dict(F.RULE["starts"]), dict(SEEDS), os.path.join(W, "o1"), os.path.join(W, "n1"); three = ["i3_zn_paa3rr_m", "i3_2paa3rr_h", "i3_pvdf", "i2_paa3rr_h"]
            real_r, body = A.relaxed_of, {}
            for n in ("pvdf", "paa3rr_h", "zn_paa3rr_m"):
                body[n] = [a[:-1] + [(a[-1][0], add(a[-1][1], [0.004 * s, 0.0, 0.0]))] for s in range(9) for a in [piece(n, s, random.Random(s))]]      # 저마다 조금 다르게 — 어느 것을 썼는지 가리려고
            bent = [(e, add(p, [0.0, 0.0, 4.0])) if i in (32, 33, 34) else (e, p) for i, (e, p) in enumerate(body["zn_paa3rr_m"][8])]      # 물 하나가 나간 착물
            give = {"pvdf": [(-1.0, "A1", 0), (-1.0 + 0.10 / EV, "B2", 1), (-1.0 + 0.16 / EV, "B3", 2)], "paa3rr_h": [(-2.0 + 0.01 * i / EV, f"A{i}", i) for i in range(8)], "zn_paa3rr_m": [(-3.1, "A9", -1), (-3.0, "A1", 0), (-2.999, "B1", 1)]}
            said_w = []
            A.relaxed_of = lambda p, w: said_w.append((p, tuple(w))) or [(e, t, bent if i == -1 else body[p][i]) for e, t, i in give[p]]
            F.RULE["starts"].update(ZnL=5, I3L=4); SEEDS["i3"] = 4
            q_ = lambda a: sum(abs(float(f"{p[0]:.10f}")) for _, p in a) * 1e-3; val = lambda a: (-20.0 + 3 * q_(a)) + (-11.0 + 2 * q_(a)) - (-10.5 + 0.5 * q_(a)); cpx = lambda a: (-20.0 + 3 * q_(a)) + (-11.0 - 0.5 * q_(a)) - (-10.5 + 0.5 * q_(a))
            quiet = lambda *a: [contextlib.redirect_stdout(io.StringIO()).__enter__(), None][1]
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    r1 = search(fy, O1, three, 2); r2 = second(fy, O1, ["/x/first", "/x/twice"], N1, three, 2)
                R0, R1, D1 = ({n: [json.loads(x) for x in open(os.path.join(o, n, "ROWS.jsonl")).read().split("\n")[1:-1]] for n in three} for o in (O1, N1)), None, {n: P.load(os.path.join(N1, n, "SEARCH.json")) for n in three}
                R0, R1 = R0; by = {n: {(r["batch"], r["k"]): r for r in R1[n]} for n in three}; num = {n: F.RULE["starts"][parse(n)["kind"]] for n in three}
                chk(r1 == r2 == 0 and all(set(by[n]) == {(b, k) for b in "AB" for k in range(num[n] + SEEDS[n[:2]])} for n in three) and [D1[n]["K_묶음마다"] for n in three] == [9, 8, 8, 4] == [spec(n)["K"] for n in three], "둘째 훑기: 앞의 시작 + 씨앗 시작 (I₂ 는 앞의 것만) · 시작의 수를 그대로 적는다")
                chk(all(by[n][r["batch"], r["k"]]["atoms"] == r["atoms"] and by[n][r["batch"], r["k"]]["e"] == r["e"] and abs(r["s"] - cpx(r["atoms"])) < 1e-6 for n in three for r in R0[n]) and all(abs(r["s"] - val(r["atoms"])) < 1e-6 for n in three for r in R1[n]), "둘째 훑기: 앞의 이완은 그대로 두고, 점수는 다 새 식 (g-xTB + ALPB − 기체)")
                log = [x.split() for x in open(fy + ".log").read().split("\n")[:-1]]; late = log[4 * sum(2 * num[n] for n in three):]
                chk(sum("--opt" in x for x in late) == 2 * 4 * 3 and all("--cosmo" in x for x in late if "--opt" in x) and not any("--cpcmx" in x for x in late) and sum("--alpb" in x for x in late) == sum(len(R1[n]) for n in three), "둘째 훑기: 이완은 씨앗 시작만 COSMO 물로 · CPCM-X 는 안 부른다")
                lab = lambda n: [x["이름표"] for x in D1[n]["씨앗_구조"]]; use = lambda n, b="A": [r["seed"] for r in sorted(R1[n], key=lambda r: r["k"]) if r["batch"] == b and r["k"] >= num[n]]
                chk(lab("i3_pvdf") == ["first:A1", "first:B2"] and [x["최저에서_eV"] for x in D1["i3_pvdf"]["씨앗_구조"]] == [0.0, 0.1] and use("i3_pvdf") == ["first:A1", "first:B2"] * 2 == use("i3_pvdf", "B") and lab("i3_2paa3rr_h") == [f"first:A{i}" for i in range(6)] and D1["i2_paa3rr_h"]["씨앗_구조"] == [] and ("pvdf", ("/x/first",)) in said_w and ("pvdf", ("/x/twice",)) in said_w, "씨앗: 0.15 eV 안 · 같은 구조는 한 번 · 많아야 여섯 · 차례로 돌려 쓴다 · 어느 폴더의 것이고 최저에서 얼마나 높은지 적는다")
                chk(lab("i3_zn_paa3rr_m") == ["first:A1", "first:B1"], "⛔음성: 물이 나간 착물은 아무리 낮아도 씨앗이 아니다")
                like = lambda a, b: len(a) == len(b) and all(e == f and dist(p, q) < 1e-6 for (e, p), (f, q) in zip(a, b)); own = lambda n, r: next(body[parse(n)["piece"]][i] for e, t, i in give[parse(n)["piece"]] if "first:" + t == r["seed"])
                chk(all(like(r["atoms"][:PIECE[parse(n)["piece"]][1]], own(n, r)) for n in three[:3] for r in R1[n] if r["seed"]) and all(near(min(p[0] - GAP[p[1]] for p in [(dist(q, z), k) for (_, z), k in zip(re_, kinds(re_)) for _, q in io_]), 0.0, 0.05) for r in R1["i3_pvdf"] if r["seed"] for io_, re_ in [split([(e, p) for e, p in r["atoms"]])]), "씨앗 시작: 토막은 DFT 로 이완한 그대로 · 요오드는 막 닿는 자리")
                two_ = [r for r in R1["i3_2paa3rr_h"] if r["seed"]]; second_ = [min(range(9), key=lambda i: sum(abs(a - b) for a, b in zip(sorted(dist(p, q) for _, p in x for _, q in x), sorted(dist(p, q) for _, p in body["paa3rr_h"][i] for _, q in body["paa3rr_h"][i])))) for r in two_ for x in [[(e, p) for e, p in r["atoms"][32:64]]]]
                chk(all(r["state"] == "i3_x2" for r in two_) and len(set(second_)) > 1 and max(second_) < 6 and any(int(r["seed"].rsplit("A", 1)[1]) != j for r, j in zip(two_, second_)), "씨앗 시작 (사슬 둘): 둘째 사슬도 씨앗 목록에서 뽑는다 — 첫째 사슬과 늘 같은 꼴이 아니다")
                pick = {n: [p["번호"] for p in D1[n]["고른_것"] if p["이름표"][0] == "A"] for n in three}; best = {n: [r["k"] for r in sorted((r for r in R1[n] if r["batch"] == "A" and r["state"] == parse(n)["main"]), key=lambda r: r["s"])] for n in three}
                chk(pick["i3_2paa3rr_h"] == best["i3_2paa3rr_h"][:1] and pick["i3_pvdf"] == best["i3_pvdf"] and all(D1[n]["순위의_뜻"] == A.MEAN and "second" in D1[n]["_도구"] for n in three) and "Eh" not in json.dumps(D1), "고르기: 두 가지 시작을 한 줄에 세워 새 점수가 낮은 것부터 · 기록에 에너지가 없다")
                p0 = D1["i3_pvdf"]["고른_것"][0]; txt = open(os.path.join(N1, "i3_pvdf", p0["file"])).read(); chk(hashlib.sha256(txt.encode()).hexdigest() == p0["sha256"] and "ALPB" in txt.split("\n")[1], "고른 구조의 지문이 맞고 어느 점수로 세웠는지 적혀 있다")
                go = lambda o=O1, d=N1, n=three, **k: second(fy, o, ["/x/first"], d, n, 1); n0 = len(open(fy + ".log").read().split("\n")); hush = contextlib.redirect_stdout(io.StringIO())
                with hush:
                    second(fy, O1, ["/x/first", "/x/twice"], N1, three, 2)
                same_ = len(open(fy + ".log").read().split("\n")) == n0; fr = os.path.join(N1, "i3_pvdf", "ROWS.jsonl"); L_ = open(fr).read().split("\n"); open(fr, "w").write("\n".join(L_[:5]) + "\n" + L_[5][:50]); stray = os.path.join(N1, "i3_pvdf", "i3_pvdf_i3_A99.xyz"); open(stray, "w").write("x")
                with contextlib.redirect_stdout(io.StringIO()):
                    second(fy, O1, ["/x/first", "/x/twice"], N1, ["i3_pvdf"], 2)
                again_ = {(r["batch"], r["k"]) for r in map(json.loads, open(fr).read().split("\n")[1:-1])}; chk(same_ and again_ == set(by["i3_pvdf"]) and not os.path.exists(fr + ".new") and not os.path.exists(stray), "이어 돌리기: 끝난 것은 다시 안 하고, 끊긴 줄만 새로 한다 · 지난번에 골랐던 구조 파일은 치운다")
                give["pvdf"] = give["pvdf"][:1]; c1 = refuses(lambda: go(n=["i3_pvdf"]), "다른 기록"); cut = os.path.join(W, "o2"); shutil.copytree(O1, cut); fc = os.path.join(cut, "i2_paa3rr_h", "ROWS.jsonl"); L_ = open(fc).read().split("\n"); open(fc, "w").write("\n".join(L_[:-2]) + "\n")
                c2 = refuses(lambda: go(o=cut, d=os.path.join(W, "n2"), n=["i2_paa3rr_h"]), "덜 끝났다"); c3 = refuses(lambda: go(o=os.path.join(W, "없다"), d=os.path.join(W, "n2")), "기록이 없다"); open(fc, "w").write("\n".join([L_[0].replace("cpcmx", "alpb")] + L_[1:])); c4 = refuses(lambda: go(o=cut, d=os.path.join(W, "n2"), n=["i2_paa3rr_h"]), "다른 기록")
                h0 = json.loads(L_[0]); open(fc, "w").write("\n".join([json.dumps({**h0, "xtb": "0" * 64}, ensure_ascii=False)] + L_[1:])); c8 = refuses(lambda: go(o=cut, d=os.path.join(W, "n2"), n=["i2_paa3rr_h"]), "다른 기록")
                chk(c1 and c2 and c3 and c4 and c8, "⛔음성: 씨앗이 바뀌었거나 · 앞 훑기가 덜 끝났거나 · 기록이 없거나 · 다른 점수 · 다른 xtb 의 기록이면 거부")
                keep_b, give["pvdf"] = body["pvdf"], [(-1.0, "A1", 0)]; body["pvdf"] = [body["pvdf"][0][:-1]]; c5 = refuses(lambda: bodies(parse("i3_pvdf"), ["/x"]), "원자"); body["pvdf"] = keep_b; give["zn_paa3rr_m"] = give["zn_paa3rr_m"][:1]; c6 = refuses(lambda: bodies(parse("i3_zn_paa3rr_m"), ["/x"]), "하나도")
                os.environ["FAKE_XTB"] = "noscore"
                with contextlib.redirect_stdout(io.StringIO()):
                    c7 = second(fy, O1, ["/x"], os.path.join(W, "n3"), ["i2_paa3rr_h"], 1) == 1
                r3 = [json.loads(x) for x in open(os.path.join(W, "n3", "i2_paa3rr_h", "ROWS.jsonl")).read().split("\n")[1:-1]]; os.environ["FAKE_XTB"] = "proton"
                with contextlib.redirect_stdout(io.StringIO()):
                    second(fy, O1, ["/x"], os.path.join(W, "n4"), ["i3_pvdf"], 1)
                r4 = [json.loads(x) for x in open(os.path.join(W, "n4", "i3_pvdf", "ROWS.jsonl")).read().split("\n")[1:-1]]; os.environ.pop("FAKE_XTB")
                with contextlib.redirect_stdout(io.StringIO()):
                    c9 = second(fy, O1, ["/x"], os.path.join(W, "n3"), ["i2_paa3rr_h"], 1) == 0
                r5 = [json.loads(x) for x in open(os.path.join(W, "n3", "i2_paa3rr_h", "ROWS.jsonl")).read().split("\n")[1:-1]]; chk(c9 and len(r5) == len(r3) and all(r["state"] == "i2" and r["s"] is not None for r in r5), "이어 돌리기: 점수를 못 냈던 시작은 다음에 다시 해 본다")
                chk(c5 and c6 and c7 and all(r["s"] is None and r["state"] == "✗ 점수를 못 냄" for r in r3) and all(r["state"].startswith("✗") and r["s"] is None for r in r4 if r["k"] >= 4) and all(p["번호"] < 4 for p in P.load(os.path.join(W, "n4", "i3_pvdf", "SEARCH.json"))["고른_것"]), "⛔음성: 원자 수가 다르거나 쓸 씨앗이 없으면 거부 · 점수를 못 내면 옛 점수로 남기지 않는다 · 이완하며 깨진 시작은 고르지 않는다")
            finally:
                A.relaxed_of = real_r; F.RULE["starts"].update(ruler); SEEDS.update(seeds0); os.environ.pop("FAKE_XTB", None)
            # ⑥ 직선 분자의 자유 에너지 — 진짜 ORCA 출력 (0 단계의 I₂)
            txt = open(os.path.join(P.REPO, P.RAW0, "i2_r2_smd18", "i2_r2_smd18.out"), encoding="utf-8", errors="replace").read(); r0, r1 = _out(txt), parse_out(txt)
            chk(r0["srot1"] is None and near(r1["srot1"] - r1["srot"], KB * 298.15 * math.log(2), 1e-9) and parse_out(txt.replace("The molecule is recognized as being linear", ""))["srot1"] is None and parse_out(txt.replace("Symmetry Number:", "Sym:"))["srot1"] is None, "직선 분자: 대칭수 줄로 1 로 옮긴다 · ⛔음성: 직선이라는 말이나 대칭수가 없으면 지어내지 않는다")
            wat = open(os.path.join(P.REPO, P.RAW0, "h2o_r2_smd", "h2o_r2_smd.out"), encoding="utf-8", errors="replace").read(); chk(parse_out(wat)["srot1"] == _out(wat)["srot1"] is not None, "직선이 아닌 분자의 값은 건드리지 않는다")
            # ⑦ 앞 단계에서 받기
            v2 = {n: {"E": -5.0, "G": -4.9, "폭": 0.02, "세트": "s", "이름표": "A2", "잡": "fq", "떨어짐": False} for n in ("paa3rr_h", "paa3rr_m", "zn_paa3rr_m", *STEP2)}; stay = {n: turn(hept, 1) if n == "paa3rr_m" else piece(n, 7, random.Random(2)) if n in PIECE else place(parse(n), 11) for n in v2}
            K_, idx, said = os.path.join(W, "kept"), {}, [FIXED + " — …"]; os.makedirs(K_)
            for n, at in stay.items():
                b = xyz_text(at, n).encode(); open(os.path.join(K_, n + ".xyz"), "wb").write(b); idx[n] = {"파일": n + ".xyz", "잡": f"{n}__A2_opt", "파일_sha256": hashlib.sha256(b).hexdigest()}
            P.dump(os.path.join(K_, "INDEX.json"), {"종": idx}); C.read, C.merge = lambda d: {"말": said[0]}, lambda d, k: (v2, []); take = kept(K_, []); a_, u_ = take("i3_paa3rr_m"); u3 = kept(K_, [{}, {"점수의_확인": {"i3_paa3rr_m": {"등수": {"A": 2, "B": 14}, "말": "더 낮은 꼴이 남아 있을 수 있다"}}}]); chk(u3("i3_paa3rr_m")[1]["점수"]["등수"]["B"] == 14 and "점수" not in u_ and "점수" not in u3("paa3rr_m")[1], "받은 종: 2 단계의 판독이 적은 점수의 확인을 옮긴다 (적지 않은 종은 비워 둔다)")
            chk(len(a_) == 34 and shape(a_) == "i3" and u_["G"] == -4.9 and "A2_opt" in u_["값"], "받기: 2 단계가 고른 구조와 값을 옮긴다")
            for w_ in ("사슬 4 를 더한다 — …", "아직 — …"):
                said[0] = w_; chk(refuses(lambda: kept(K_, []), FIXED), f"⛔음성: 2 단계의 말이 '{w_[:6]}…' 이면 짓지 않는다")
            said[0] = FIXED; v2["paa3rr_h"]["이름표"] = "B1"; chk(refuses(lambda: take("paa3rr_h"), "다르다"), "⛔음성: 남겨 둔 구조가 판독의 답과 다른 잡이면 거부"); v2["paa3rr_h"]["이름표"] = "A2"
            open(os.path.join(K_, "paa3rr_m.xyz"), "ab").write(b"\n"); chk(refuses(lambda: take("paa3rr_m"), "지문"), "⛔음성: 구조 파일이 바뀌었으면 거부"); open(os.path.join(K_, "paa3rr_m.xyz"), "wb").write(xyz_text(stay["paa3rr_m"], "paa3rr_m").encode())
            # ⑧ 세트를 짓고 가짜 ORCA 로 끝까지
            Z.LEDGER, log = os.path.join(W, "ledger.json"), os.path.join(W, "log")
            P.dump(Z.LEDGER, {"decisions": [{"id": Z.DECISION, "decision_state": "active", "ratification": {"state": "ratified"}, "card_sha256": Z.sha(Z.CARD)}, {"id": "D-2026-12-24-zn-binder-cluster-amend1", "decision_state": "active", "ratification": {"state": "ratified"}, "machine": {"rule": dict(F.RULE)}}]})
            D2, root = os.path.join(W, "s"), os.path.join(W, "zn_step6a_2027_01_01"); was = (S.n_atoms, S.MAIN)

            def found(n, m, K=None, mean=A.MEAN):                                       # 훑기 결과 폴더를 손으로 — 묶음마다 m 개
                sp = parse(n); pk = [{"tag": f"{c}{i}", "batch": c, "rank": i, "k": i, "state": sp["main"], "atoms": place(sp, S.seed_of(n, c, i)), "same_as": None} for c in "AB" for i in range(1, m + 1)]
                S.n_atoms, S.MAIN = n_atoms, {**S.MAIN, sp["kind"]: sp["main"]}; S.write(D2, sp, [], pk, K or spec(n)["K"], spec(n)["pass"], {"순위의_뜻": mean}); S.n_atoms, S.MAIN = was
            for n in SETS["zn_step6a"]["훑음"]:
                found(n, 1 if parse(n)["two"] else 2)
            adopt(of(root)[1]); sp_, seal = build(root, [D2], take); by = {s["name"]: s for s in sp_}
            chk([s["name"] for s in sp_] == of(root)[1] and [t["tag"] for t in by["i3_2paa3rr_h"]["tags"]] == ["R1"] and [t["tag"] for t in by["i2_paa3rr_m"]["tags"]] == ["A1", "A2", "B1", "B2"] and by["paa3rr_m"]["받은_값"]["E"] == -5.0 and by["i3"]["받은_값"] is None and sum(len(s["tags"]) for s in sp_) == len(os.listdir(os.path.join(root, "starts"))), "세트: 홀로인 요오드 · 받은 종 · 훑은 종의 차례 · 사슬 둘은 시작 하나")
            r_ = os.path.join(W, "zn_step6a_2027_01_02"); idx["i3_paa3rr_m"] = {"없음": "I₃⁻ 가 붙어 있지 않았다"}; P.dump(os.path.join(K_, "INDEX.json"), {"종": idx}); s2 = build(r_, [D2], kept(K_, []))[0]
            chk("i3_paa3rr_m" not in {s["name"] for s in s2} and P.load(os.path.join(r_, "FUNNEL.json"))["없는_종"] == {"i3_paa3rr_m": "I₃⁻ 가 붙어 있지 않았다"}, "세트: 2 단계에서 I₃⁻ 가 떨어진 종은 없는 종으로 적고 나머지로 짓는다")

            def twist(f):                                                  # 봉인까지 다시 한 세트의 기록 한 곳을 바꾼다 → 대조가 거부하나
                t = os.path.join(W, "x", os.path.basename(root)); shutil.rmtree(os.path.dirname(t), ignore_errors=True); shutil.copytree(root, t); d = P.load(os.path.join(t, "FUNNEL.json")); f(d, {s["name"]: s for s in d["species"]}, t); P.dump(os.path.join(t, "FUNNEL.json"), d)
                with open(os.path.join(t, "SHA256SUMS"), "w", encoding="ascii") as g:
                    g.writelines(f"{Z.sha(os.path.join(t, r))}  {r}\n" for r in F.files(t))
                return refuses(lambda: check(t))

            def away(t, f="i2_paa3rr_h__A1.xyz"):
                a = [(e, add(p, [30.0, 0, 0])) if e == "I" else (e, p) for e, p in read_xyz(os.path.join(t, "starts", f))]; open(os.path.join(t, "starts", f), "w").write(xyz_text(a, "x"))
            swap = lambda t, a, b: shutil.copy(os.path.join(t, "starts", a), os.path.join(t, "starts", b)); no = {"용매": lambda d, s, t: s["i3_paa3rr_h"].update(env="smd"), "전하": lambda d, s, t: s["i3_zn_paa3rr_m"].update(q=1), "덧잡": lambda d, s, t: s["paa3rr_h"].update(extra=["hy", "gs"]), "주 꼴": lambda d, s, t: s["i2_paa3rr_h"].update(main="i2_away"),
                "시작 수": lambda d, s, t: s["i2_paa3rr_h"].update(K=60), "차례": lambda d, s, t: d["species"].reverse(), "빠진 종": lambda d, s, t: d["없는_종"].update(cell="x"), "묶음": lambda d, s, t: s["i2_paa3rr_h"].update(tags=[x for x in s["i2_paa3rr_h"]["tags"] if x["batch"] == "A"]), "구조 바꿔치기": lambda d, s, t: swap(t, "i2_paa3rr_h__A1.xyz", "i2_paa3rr_m__A1.xyz"),
                "떨어진 요오드": lambda d, s, t: away(t), "안 쓰는 구조": lambda d, s, t: swap(t, "i2__R1.xyz", "i2__R2.xyz"), "빈 값": lambda d, s, t: s["paa3rr_m"]["받은_값"].update(G=None), "규칙": lambda d, s, t: d["rule"].update(opt_max=2), "꼴이 다른 기록": lambda d, s, t: d.update(schema="zn_strip/v1")}
            hold = {k: twist(f) for k, f in no.items()}; hold["묶음 하나를 통째로"] = twist(lambda d, s, t: (s["i2_paa3rr_h"].update(tags=[x for x in s["i2_paa3rr_h"]["tags"] if x["batch"] == "A"]), [os.remove(os.path.join(t, "starts", f"i2_paa3rr_h__B{i}.xyz")) for i in (1, 2)])); chk(all(hold.values()) and not twist(lambda d, s, t: None), "⛔음성: 세트의 기록이나 구조를 하나라도 바꾸면 봉인을 다시 해도 거부한다" + "".join(f" · 안 걸림 {k}" for k, x in hold.items() if not x))
            P.dump(os.path.join(W, "m.json"), 1); t_ = os.path.join(W, "x", os.path.basename(root)); open(os.path.join(t_, "starts", "i2__R1.xyz"), "a").write("\n"); chk(refuses(lambda: check(t_), "바뀌었다") and refuses(lambda: build(root, [D2], take), "이미"), "⛔음성: 봉인된 파일이 바뀌었으면 거부 · 봉인된 세트를 다시 짓지 않는다")
            found("i2_paa3rr_h", 2, K=60); chk(refuses(lambda: build(os.path.join(W, "zn_step6a_2027_01_03"), [D2], take), "시작 수"), "⛔음성: 훑기의 시작 수가 규칙과 다르면 짓지 않는다")
            found("i2_paa3rr_h", 2, mean="xTB 순위 — g-xTB 기체 + GFN2-xTB 의 CPCM-X 물"); chk(refuses(lambda: build(os.path.join(W, "zn_step6a_2027_01_05"), [D2], take), "점수"), "⛔음성: 앞 훑기의 점수로 고른 것이면 짓지 않는다")
            found("i2_paa3rr_h", 2); f_ = os.path.join(D2, "i2_paa3rr_h", P.load(os.path.join(D2, "i2_paa3rr_h", "SEARCH.json"))["고른_것"][0]["file"]); open(f_, "a").write("\n"); chk(refuses(lambda: build(os.path.join(W, "zn_step6a_2027_01_04"), [D2], take), "지문"), "⛔음성: 훑기의 구조가 기록의 지문과 다르면 짓지 않는다")
            orca = Z.fake_install(os.path.join(W, "fake")); os.environ.update(PATH=os.path.join(W, "fake", "bin") + os.pathsep + os.environ["PATH"], ZN_ORCA_TEST_HOST="cores=10,load=1.0,mem=40000,disk=100", FAKE_ORCA_CYCLES="1", FAKE_ORCA_LOG=log, FAKE_ORCA_E="", FAKE_ORCA_PLAN="")
            w = os.path.join(W, "w")

            def cli(*a, plan=""):
                av, b = sys.argv, io.StringIO(); sys.argv = ["zn_iodine.py", *a]; os.environ["FAKE_ORCA_PLAN"] = plan
                try:
                    with contextlib.redirect_stdout(b):
                        return main(), b.getvalue()
                finally:
                    sys.argv = av
            ran = lambda: [x.split()[0] for x in open(log).read().split("\n")[:-1]] if os.path.exists(log) else []; todo = ["i2", "i3", "iodide", "paa3rr_h", "zn_paa3rr_m", "i3_paa3rr_h", "i2_paa3rr_h", "i3_zn_paa3rr_m", "i3_2paa3rr_h"]
            rc = cli("run", root, "--work", w, "--orca", orca, "--species", *todo, plan="i3_zn_paa3rr_m__A1_rz=noradius,i3_zn_paa3rr_m__A2_rz=noradius,i3_zn_paa3rr_m__B1_rz=noradius,i3_zn_paa3rr_m__B2_rz=noradius"); c = ran(); of_ = lambda n: [x.split("__")[1] for x in c if x.startswith(n + "__")]
            if rc[0] or not c:
                print(rc[1][-1500:])
            chk(rc[0] == 0 and of_("i3") == ["R1_sp", "R1_opt", "R1_fq", "R1_hy", "R1_gs"] and of_("iodide") == ["R1_ws", "R1_hy", "R1_gs"] and of_("paa3rr_h") == ["R1_s8", "R1_hy", "R1_gs"] and of_("zn_paa3rr_m") == ["R1_s8", "R1_rz", "R1_hy", "R1_gs"] and of_("i3_paa3rr_h") == ["R1_hy", "R1_gs"] and of_("i3_2paa3rr_h") == ["R1_opt", "R1_gs"] and [x.split("_")[1] for x in of_("i3_zn_paa3rr_m")][-3:] == ["rz", "hy", "gs"], "끝까지: 홀로인 요오드는 이완 · 진동까지 · 받은 종은 덧잡만 · 사슬 둘은 이완 하나 · 훑은 종은 다 돈 뒤 덧잡")
            inp = lambda n: open(os.path.join(w, n, n + ".inp")).read(); rz = next(x for x in c if x.startswith("i3_zn_paa3rr_m__") and x.endswith("_rz"))
            chk("SMD(WATER) SMD18" in inp("i3_paa3rr_h__R1_hy") and "* xyz -1 1\n" in inp("i3_paa3rr_h__R1_hy") and "SMD18" in inp("paa3rr_h__R1_s8") and "SMD18" not in inp("paa3rr_h__R1_hy") and "SMD" not in inp("i3_paa3rr_h__R1_gs") and " SMD18\n" in inp(rz) and "%cpcm radius[30] 1.39 end\n* xyz 0 1\n" in inp(rz) and "radius" not in inp(rz.replace("_rz", "_hy")) and "%cpcm radius[30] 1.39 end" in inp("zn_paa3rr_m__R1_rz") and "SMD18" not in inp("zn_paa3rr_m__R1_rz"), "입력: 요오드가 든 종은 SMD18 · 토막은 SMD 와 SMD18 둘 다 · 기체 칸에는 용매가 없다 · 반지름 잡에만 1.39")
            n0 = len(c); rc = cli("run", root, "--work", w, "--orca", orca, "--species", *todo); chk(rc[0] == 0 and len(ran()) == n0, "다시 부르면 끝난 잡을 또 하지 않는다")
            s_ = cli("status", root, "--work", w)[1]; js = os.path.join(W, "r.json"); rd = cli("read", root, "--work", w, "--json", js); J = P.load(js); V = {r["종"]: r for r in J["종"]}
            chk("6 단계" in s_ and "9/9 끝" in s_ and "SMD18 로 다시 2" in s_ and "Zn 반지름 1.39 Å 2 (안 됨 1)" in s_, "감시: 이 단계의 말 · 덧잡의 수 · 못 낸 잡")
            chk(rd[0] == 0 and J["봉인"] == seal and V["i3_2paa3rr_h"]["답"]["G"] is None and V["i3_2paa3rr_h"]["답"]["요오드"]["I–I_Å"] == [2.93, 2.93] and near(V["i3"]["덧잡"]["gs"]["D4"], -9e-5) and near(V["i2_paa3rr_h"]["덧잡"]["gs"]["D4"], -1e-5 * 34 ** 2) and V["i2_paa3rr_m"]["남은_잡"] and not V["i3_zn_paa3rr_m"]["덧잡"]["rz"]["됨"] and "반지름" in V["i3_zn_paa3rr_m"]["덧잡"]["rz"]["까닭"], "판독: 고른 구조의 요오드 모양 · 분산 에너지 · 안 끝난 종 · 못 낸 까닭")
            t = {(x["X"], x["토막"]): x for x in J["토막"]}; chk(t["i3", "paa3rr_h"]["말"] != "아직" and near(t["i3", "paa3rr_h"]["결합"]["D4"], -1e-5 * (35 ** 2 - 32 ** 2 - 9) * EV) and t["i3", "zn_paa3rr_m"]["말"] == "아직" and "확인 값" in t["i3", "zn_paa3rr_m"]["까닭"][0] and t["i2", "pvdf"]["말"] == "아직" and J["사슬_둘"]["둘이_감쌀_때 (2 L + I₃⁻)"] is not None and "아직" in rd[1] and "셔틀" in rd[1], "판독: 확인 값을 못 낸 종은 아직이라고 적는다 · 다 끝난 종만 말을 낸다")
            w2, j2 = os.path.join(W, "w2"), os.path.join(W, "r2.json"); rc = cli("run", root, "--work", w2, "--orca", orca, "--species", "i2_paa3rr_m", "i3_2paa3rr_h", plan=",".join(f"{n}_opt=iaway" for n in [f"i2_paa3rr_m__{c}{i}" for c in "AB" for i in (1, 2)] + ["i3_2paa3rr_h__R1"])); cli("read", root, "--work", w2, "--json", j2); J2 = P.load(j2); V2 = {r["종"]: r for r in J2["종"]}
            chk(rc[0] == 0 and not V2["i2_paa3rr_m"]["남은_잡"] and one(V2["i2_paa3rr_m"])["없음"] == "안 붙음" and "4 개가 다" in one(V2["i2_paa3rr_m"])["말"] and V2["i3_2paa3rr_h"]["답"] is None and "안 붙음" == one(V2["i3_2paa3rr_h"])["없음"] and "떨어진다" in J2["사슬_둘"]["까닭"], "끝까지 ②: 이완한 구조에서 요오드가 다 떨어진 종은 답 없이 끝나고 '안 붙음' 으로 읽는다 — 사슬 둘도")
            j_ = {"job": "i3_paa3rr_h__R1_hy", "env": "smd18", "start": "i3_paa3rr_h__R1_hy.xyz", "role": "note"}; keep_r = globals()["_read"]
            try:                                                           # 요오드의 용매 반지름 — 출력 글만 바꾼 폴더에서
                fr = os.path.join(W, "f"); os.makedirs(os.path.join(fr, "starts")); os.makedirs(os.path.join(fr, j_["job"])); shutil.copy(os.path.join(w, "_jobs", "starts", j_["start"]), os.path.join(fr, "starts")); o_ = open(os.path.join(w, j_["job"], j_["job"] + ".out"), encoding="utf-8").read()
                globals()["_read"] = lambda *a: {"ok": True, "why": [], "code": None}; put = lambda s: open(os.path.join(fr, j_["job"], j_["job"] + ".out"), "w", encoding="utf-8").write(s); res = []
                for s in (o_, o_.replace("2.7400 Ang", "1.9800 Ang"), re.sub(r" Radius for I  used.*\n", "", o_)):
                    put(s); res.append(read_job(fr, fr, j_))
                gate = read_job(fr, fr, {**j_, "role": "gate"}); chk(res[0]["ok"] and [r["code"] for r in res[1:]] == ["skip", "skip"] and gate["code"] == "solvent" and read_job(fr, fr, {**j_, "env": "gas"})["ok"], "⛔음성: 요오드 반지름이 SMD18 의 것이 아니거나 안 찍혔으면 그 잡을 쓰지 않는다")
            finally:
                globals()["_read"] = keep_r
            # ⑨ 3 단계 세트가 고른 것 받기
            src = {"i2_paa3rr_h": (J, [w])}; at, u = picked(src)("i2_paa3rr_h"); chk(len(at) == 34 and u["E"] == V["i2_paa3rr_h"]["답"]["E"] and u["폭"] is not None and "i2_paa3rr_h__" in u["값"], "받기: 판독이 고른 잡의 이완된 구조와 값")
            chk(refuses(lambda: picked({"i2_paa3rr_m": (J, [w])})("i2_paa3rr_m"), "끝난 답") and refuses(lambda: picked({"i2_paa3rr_h": (J, [w, w])})("i2_paa3rr_h"), "2 개"), "⛔음성: 안 끝난 종이나 폴더가 둘이면 거부")
            j_ = f"i2_paa3rr_h__{V['i2_paa3rr_h']['답']['이름표']}_opt"; open(os.path.join(w, j_, j_ + ".out"), "a").write("x"); chk(refuses(lambda: picked(src)("i2_paa3rr_h"), "지문"), "⛔음성: 출력이 영수증의 것과 다르면 거부")
        finally:
            Z.LEDGER = led0; C.read, C.merge = keep_c; shutil.rmtree(W, ignore_errors=True)
            for k, x in env0.items():
                os.environ.pop(k, None) if x is None else os.environ.__setitem__(k, x)
    finally:
        S.rd_ligand, B.rd_piece = real
    # ⑩ 값 · 식
    rec = lambda n, E=-1.0, G=-0.9, w=0.02, bad=None, **x: {"종": n, "남은_잡": [], "답": None if E is None else {"E": E, "G": G, "이름표": "A1", "잡": "fq", "요오드": {"I–I_Å": [2.9, 2.9]}}, "고른_것": {"카드": {"훑기_폭_eV": w}, "줄임": {"훑기_폭_eV": w and w / 2}}, "버린_것": bad or {}, "덧잡": {k: {"됨": e is not None, "E": e, "까닭": "x"} for k, e in x.items()}}
    p_ = one(rec("paa3rr_h", s8=-1.001, hy=-3.0, gs=-0.5)); z_ = one(rec("i3_zn_paa3rr_m", rz=-1.2, hy=-3.0)); q_ = one(rec("i3_paa3rr_h", hy=-3.0))
    chk(near(p_["E"], -1.001) and near(p_["G"], -0.901) and near(p_["SMD18_차"], -0.001) and p_["반지름E"] == p_["E"] and z_["반지름E"] == -1.2 and q_["반지름E"] == q_["E"] == -1.0 and q_["SMD18_차"] is None and p_["폭"] == 0.02 and one(rec("i3", w=None))["폭"] == 0.0, "값: 토막은 SMD18 로 다시 낸 값으로 (G 도 그만큼) · Zn 이 없으면 반지름을 바꿔도 같은 값 · 홀로인 요오드의 폭은 0")
    aw_ = "꼴이 바뀜 (i2_away)"; rk = lambda n, a, b, **k: one({**rec(n, **k), "단일점_최저의_xTB_순위": {"A": a, "B": b}})["점수"]; got = one({**rec("i3_paa3rr_m"), "답": {"E": -1.0, "G": -0.9, "이름표": "R1", "잡": None, "폭": 0.01, "점수": {"등수": {"A": 2, "B": 14}, "말": "더 낮은 꼴이 남아 있을 수 있다"}}})["점수"]
    chk(rk("i3_zn_paa3rr_m", 1, 12, rz=-1.2)["말"].startswith("점수가") and all(rk(*x)["말"].startswith("더") for x in (("i3_cell", 13, 2), ("i2_pvdf", 3, None))) and one(rec("i3_2paa3rr_h"))["점수"] is None and rk("paa3rr_h", 20, 20, s8=-1.0) is None and rk("i3", 20, 20) is None and got["등수"] == {"A": 2, "B": 14}, "점수의 확인: 훑은 복합체만 · 두 묶음 다 12 등 안일 때만 제 일을 한 것 · 시작이 하나인 종과 홀로인 종은 비워 둔다 · 받은 종은 적어 온 것을 그대로")
    ms = rk("i2_paa3rr_h", 1, 2); said = P.load(os.path.join(P.REPO, "db", "properties", "zn_step6_iodine_prereg_2026_12_28.json"))["추가_기록_2026_12_30_I2_종의_점수를_고른_결과"]
    chk(ms["말"].startswith("더") and ms["등수"] == {"A": 1, "B": 2} and ms["놓친_폭_eV"] == 0.077 and "놓친_폭_eV" not in rk("i2_paa3rr_m", 1, 2) and one(rec("i2_paa3rr_h", E=None, bad={"opt A1": aw_}))["없음"] == "안 붙음", "점수의 확인: 점수를 고를 때 놓친 종은 등수가 좋아도 '남아 있을 수 있다' 를 적는다")
    chk(said["고른_점수"] == "나" and A.SCORE[1][1] == ["--gfn", "2", "--alpb", "water"] and set(said["값_옆에_적을_종"]) == set(MISSED) and all(near(said["놓치는_폭_eV"][n][said["고른_점수"]], x) for n, x in MISSED.items()) and all(x[said["고른_점수"]] <= 0.05 for n, x in said["놓치는_폭_eV"].items() if n not in MISSED), "점수의 확인: 늘 적는 종과 폭 · 고른 점수가 등록에 적은 것과 같다")
    i_ = one({"종": "iodide", "남은_잡": [], "답": {"E": None}, "덧잡": {"ws": {"됨": True, "E": -298.0, "까닭": ""}, "hy": {"됨": True, "E": -297.0, "까닭": ""}}}); chk(near((i_["G"] - i_["E"]) * EV, 0.0642 - 0.5230, 0.001) and i_["혼성E"] == -297.0, "값: I⁻ 의 자유 에너지는 병진만 (원자량 126.9)")
    say = lambda n, *why: one(rec(n, E=None, bad={f"opt A{i}": x for i, x in enumerate(why)})); aw = "꼴이 바뀜 (i3_away)"
    chk(say("i3_pvdf", aw, aw)["없음"] == "안 붙음" and "2 개가 다" in say("i3_pvdf", aw, aw)["말"] and say("i3_cell", aw, "✗ 요오드가 갈라짐")["없음"] == "손으로" and say("i3_cell")["없음"] == "손으로" and say("i3_zn_paa3rr_m", "꼴이 바뀜 (w5o0_O1_i3_away)", "꼴이 바뀜 (w4o1_O1_i3)")["없음"] == "손으로" and say("i3", "SCF 미수렴")["없음"] == "손으로", "값이 없는 까닭: 다 떨어졌을 때만 '안 붙음' · 갈라짐 · 다른 꼴 · 계산 실패가 하나라도 섞이면 손으로 본다")
    chk(say("i3_zn_paa3rr_m", "꼴이 바뀜 (w5o0_O1_i3_away)")["없음"] == say("i3_2paa3rr_h", aw)["없음"] == "안 붙음" and say("i3_zn_paa3rr_m", "꼴이 바뀜 (w5o0_O1_i3_away)", "꼴이 바뀜 (w3o0_O2_i3_away)")["없음"] == "손으로", "⛔음성: 요오드가 떨어졌어도 Zn 의 물 껍질까지 바뀌었으면 '안 붙음' 이 아니다")
    b_ = [one(rec("paa3rr_h", hy=-3.0, gs=-0.5)), one(rec("paa3rr_h", s8=None, hy=-3.0, gs=-0.5)), one({**rec("paa3rr_h", s8=-1.001), "답": {"E": -1.0, "G": None}})]; chk([x_.get("없음") for x_ in b_] == ["손으로", "손으로", None] and "SMD18" in b_[1]["말"] and b_[2]["G"] is None and near(b_[2]["E"], -1.001), "⛔음성: 토막을 SMD18 로 다시 낸 값이 없으면 그 토막의 줄은 손으로 본다 (두 물 모형을 섞지 않는다)")
    chk(refuses(lambda: values([{"종": [rec("i2")]}, {"종": [rec("i2")]}]), "두 판독") and "i2" not in values([{"종": [{**rec("i2"), "남은_잡": ["A1 이완"]}]}]) and values([{"종": [], "없는_종": {"i3_paa3rr_m": "x"}}])["i3_paa3rr_m"]["없음"] == "안 붙음", "⛔음성: 같은 종이 두 판독에 있으면 거부 · 안 끝난 종은 빠진다 · 2 단계에서 떨어진 종은 안 붙음")
    e_ = lambda E, G=None, rz=None, hy=None, w=0.01: {"E": E / EV, "G": (E if G is None else G) / EV, "반지름E": (E if rz is None else rz) / EV, "혼성E": (E if hy is None else hy) / EV, "기체E": E / EV, "D4": E / 10 / EV, "폭": w, "요오드": {"I–I_Å": [2.9]}}
    v = {"i3": e_(-100.0, w=0.0), "i2": e_(-70.0, w=0.0), "iodide": e_(-29.9, w=0.0), "cell": e_(-50.0, w=0.04), "i3_cell": e_(-150.3, -150.05)}; b = bind(v, "i3_cell")
    chk(near(b["E"], -0.3) and near(b["G"], -0.05 - P.STD_1M) and near(b["D4"], -0.03) and b["폭"] == 0.04 and near(tri(v)["ΔG"], -0.1 - P.STD_1M) and bind(v, "i2_cell") == {"아직": ["i2_cell"]} and bind({**v, "i3_cell": {**v["i3_cell"], "혼성E": None}}, "i3_cell")["아직"] == ["i3_cell (확인 값)"], "식: 복합체 − 토막 − X · 둘이 하나가 되는 1 M 몫 · 폭은 넓은 쪽 · 빠진 값이 있으면 아직")
    chk(tri(v)["된다"] and not tri({**v, "i3": e_(-100.1)})["된다"] and tri({k: x for k, x in v.items() if k != "iodide"}) is None and tri({**v, "i2": {"없음": "손으로", "말": ""}}) is None, "잰 값과 0.10 eV 안일 때만 I₂ 와 I₃⁻ 를 견준다 · 값이 없으면 아직")
    # ⑪ 토막마다의 말
    Y = lambda E, G=None, R=0.0, H=None, w=0.01: {"E": E, "G": E if G is None else G, "반지름E": E + R, "혼성E": E if H is None else H, "폭": w}; s_ = lambda b, p="cell", x="i3": word(b, p, x)["말"]; y_ = lambda b, p="cell", x="i3": " ".join(word(b, p, x)["까닭"])
    chk(s_(Y(-0.11)) == "붙는다" and s_(Y(-0.10)) == "가르지 못한다" and s_(Y(-0.06), "cell", "i2") == "붙는다" and s_(Y(-0.05), "cell", "i2") == "가르지 못한다" and s_(Y(-0.06), "zn_paa3rr_m", "i2") == "가르지 못한다" and s_(Y(-0.11, w=0.12)) == "가르지 못한다", "말 ①: 문턱은 전하가 끼면 0.10 · 중성끼리 0.05 · 훑기 폭이 넓으면 그 폭")
    chk(s_(Y(-0.3, -0.05)) == "가르지 못한다" and "1 M 에서" in y_(Y(-0.3, -0.05)) and s_(Y(-0.3, 0.2)) == "가르지 못한다" and s_(Y(-0.05, -0.3)) == "가르지 못한다" and "혼성" in y_(Y(-0.3, H=0.01)) and "문턱 0.10" in y_(Y(0.02, 0.3)), "말 ②: 전자 에너지나 자유 에너지 하나만 내려가면 붙는다고 하지 않는다 · 혼성 범함수에서 부호가 바뀌어도")
    chk("1.39" in y_(Y(-0.3, R=0.21), "zn_paa3rr_m") and s_(Y(-0.3, R=0.19), "zn_paa3rr_m") == "붙는다" and s_(Y(-0.3, R=0.21), "cell") == "붙는다" and s_(Y(0.3, R=-0.21), "zn_paa3rr_m") == "가르지 못한다" and s_(Y(0.3, R=-0.19), "zn_paa3rr_m") == "밀려난다", "말 ③: Zn 이 있으면 반지름을 바꿔도 문턱을 넘어야 한다 — 붙는 쪽도 밀리는 쪽도")
    chk("0.38" in y_(Y(-0.47), ION) and s_(Y(-0.49), ION) == "붙는다" and s_(Y(0.11), ION) == "밀려난다" and s_(Y(0.10), ION) == "가르지 못한다" and s_(Y(0.3, 0.05), ION) == "가르지 못한다" and "혼성" in y_(Y(0.3, H=-0.01), ION), "말 ④: 맨 –COO⁻ 에 붙는다는 말은 0.38 eV 를 옮겨도 남아야 한다 · 밀려난다는 E · G · 혼성이 다 양수일 때만")
    chk(s_({"없음": "안 붙음", "말": "x"}) == "가르지 못한다" and "붙지 않는다" in y_({"없음": "안 붙음", "말": "x"}) and s_({"없음": "손으로", "말": "x"}) == "손으로 본다" and s_({"아직": ["a"]}) == "아직", "⛔음성: 닿은 구조가 없으면 밀려난다고 하지 않는다 (카드: 조각이 떨어진 것부터 가른다)")
    # ⑫ 토막 짝
    t_ = lambda a, b, p="pvdf", q="paa3rr_h": pair(a, b, p, q); m_ = lambda *a: t_(*a)["말"]; w_ = lambda *a: " ".join(t_(*a)["까닭"])
    chk(m_(Y(-0.3), Y(-0.24)) == "앞이 더 낮다" and m_(Y(-0.24), Y(-0.3)) == "뒤가 더 낮다" and "문턱 0.05" in w_(Y(-0.29), Y(-0.24)) and "문턱 0.10" in w_(Y(-0.33), Y(-0.24), "pvdf", "zn_paa3rr_m") and "문턱 0.07" in w_(Y(-0.3, w=0.07), Y(-0.24)), "짝 ①: 결합 에너지의 차 · 전하가 같으면 0.05 · 다르면 0.10 · 훑기 폭")
    chk("ΔG" in w_(Y(-0.4, 0.1), Y(-0.2, 0.0)) and "혼성" in w_(Y(-0.4, H=0.1), Y(-0.2, H=0.0)) and "1.39" in w_(Y(-0.4, R=0.15), Y(-0.2), "zn_paa3rr_m", "pvdf") and m_(Y(-0.4, R=0.05), Y(-0.2), "zn_paa3rr_m", "pvdf") == "앞이 더 낮다", "짝 ②: ΔG · 혼성의 부호와 Zn 반지름을 바꾼 차가 같은 말을 해야 한다")
    chk("0.38" in w_(Y(-0.6), Y(-0.2), ION, "pvdf") and m_(Y(-0.7), Y(-0.2), ION, "pvdf") == "앞이 더 낮다" and m_(Y(0.3), Y(-0.2), ION, "pvdf") == "뒤가 더 낮다" and "0.38" in w_(Y(-0.2), Y(-0.6), "pvdf", ION) and m_(Y(-0.2), Y(-0.7), "pvdf", ION) == "뒤가 더 낮다", "짝 ③: –COO⁻ 가 더 세다는 말만 0.38 eV 를 견뎌야 한다 — 앞에 있든 뒤에 있든")
    chk(m_({"없음": "안 붙음", "말": "x"}, Y(-0.2)) == "셈하지 않는다" and m_(Y(-0.2), {"아직": ["a"]}) == "아직", "⛔음성: 남은 구조가 없거나 아직이면 셈하지 않는다")
    # ⑬ 모으기 · 화면
    full = {"i3": e_(-100.0, w=0.0), "i2": e_(-70.0, w=0.0), "iodide": e_(-29.9, w=0.0), **{p: e_(-50.0) for p in PIECE}, **{f"i3_{p}": e_(-150.0 - x, -150.0 - x + 0.3) for p, x in (("paa3rr_h", 0.3), ("paa3rr_m", 0.0), ("zn_paa3rr_m", 0.5), ("cell", 0.3))}, **{f"i2_{p}": e_(-120.3) for p in list(PIECE)[1:]}, "i3_pvdf": {"없음": "안 붙음", "말": "이완하면 3 개가 다"}, "i2_pvdf": e_(-120.2), "i3_2paa3rr_h": {**e_(-200.9), "G": None}}
    old = globals()["again"]; globals()["again"] = lambda v: {"i3": 0.002}
    try:
        j = judge(full); s_ = "\n".join(show(j)); g = {(x["X"], x["토막"]): x for x in j["토막"]}
        chk(len(j["토막"]) == 10 and len(j["짝"]) == 20 and near(g["i3", "zn_paa3rr_m"]["결합"]["E"], -0.5) and near(g["i2", "pvdf"]["결합"]["E"], -0.2) and near(j["사슬_둘"]["둘이_감쌀_때 (2 L + I₃⁻)"], -0.9) and near(j["사슬_둘"]["둘째_사슬을_더할_때"], -0.6) and json.dumps(j, ensure_ascii=False), "모으기: 토막 다섯 × 요오드종 둘 · 짝 스물 · 사슬 둘의 두 식")
        chk("PAA –COO⁻ (-2)" in s_ and "PAA –COO⁻·Zn²⁺ (+1)" in s_ and "이완하면 3 개가 다" in s_ and "붙지 않는다" in s_ and "셈하지 않는다" in s_ and "⚠ 홀로인 I₃⁻" in s_ and "견줘도 된다" in s_ and "I₃⁻: PVDF ↔ PAA –COOH" in s_ and "판정하지 않는다" in s_ and "문헌의 흡착 에너지와 한 축에 놓지 않는다" in s_, "화면: 떨어진 종은 말로 적고 · 앞 단계와 다르면 알리고 · 못 쓰는 말을 적는다")
        note = {"i3_cell": {"등수": {"A": 2, "B": 14}, "말": "더 낮은 꼴이 남아 있을 수 있다"}, "i3_paa3rr_h": {"등수": {"A": 1, "B": 2}, "말": "점수가 제 일을 했다"}, "i2_paa3rr_h": {"등수": {"A": 1, "B": 14}, "말": "더 낮은 꼴이 남아 있을 수 있다", "놓친_폭_eV": 0.077}}; j3 = judge({k: {**x, "점수": note[k]} if k in note else x for k, x in full.items()}); s3 = "\n".join(show(j3))
        chk(s3.count("더 낮은 꼴이 남아 있을 수 있다") == s3.count("등 안이어야 한다") == 2 and s3.count("0.077 eV 놓쳤다") == 1 and s3.index("I₂ · PAA –COOH") < s3.index("0.077 eV 놓쳤다") and "A 2 등 · B 14 등" in s3 and "더 낮은 꼴" not in s_ and [x["말"] for x in j3["토막"]] == [x["말"] for x in j["토막"]] and s3.index("I₃⁻ · 셀룰로스") < s3.index("A 2 등 · B 14 등"), "화면: 점수를 못 믿는 줄 아래에만 적고 말은 바꾸지 않는다")
        wait = judge({k: x for k, x in full.items() if k != "i3_cell"}); w1 = {(x["X"], x["토막"]): x["말"] for x in wait["토막"]}
        chk(w1["i3", "cell"] == "아직" and w1["i3", "paa3rr_h"] == g["i3", "paa3rr_h"]["말"] and sum(x["말"] == "아직" for x in wait["짝"]) == 3, "⛔음성: 안 끝난 종이 낀 줄과 짝만 아직이다")
    finally:
        globals()["again"] = old
    ref = {n: {"E": P.load(os.path.join(P.REPO, os.path.dirname(f), "receipt.json"))["summary"]["E"]} for n, f in (("i2", RAW_I2), ("i3", RAW_I3))}; chk(all(near(x, 0.0) for x in again(ref).values()) and len(again(ref)) == 2 and near(again({"i2": {"E": ref["i2"]["E"] + 0.001 / EV}})["i2"], 0.001), "홀로인 I₂ · I₃⁻ 를 앞 단계의 값과 견준다")
    # ⑧ 확인마다의 값 (checks) 은 word 와 같은 규칙인가 · 만든 판독과 구조 (toy — 페이지 도구의 시험이 쓴다)
    rng, miss, seen = random.Random(7), 0, {}
    for _ in range(4000):
        x, p = rng.choice(list(X)), rng.choice(list(PIECE)); g = lambda: rng.uniform(-0.9, 0.9) * rng.choice((0.15, 1.0)); E = g()
        b = {"E": E, "G": rng.choice((g(), E + rng.uniform(0, 0.4))), "반지름E": g() if PIECE[p][2] else E, "혼성E": rng.choice((g(), E)), "폭": rng.choice((0.01, 0.2))}
        c, w = checks(b, p, x), word(b, p, x)["말"]; seen[w] = seen.get(w, 0) + 1; miss += w != (("붙는다" if E < 0 else "밀려난다") if all(y is not False for _, _, y in c) else "가르지 못한다")
    chk(miss == 0 and len(seen) == 3 and min(seen.values()) > 100, f"확인마다의 값: 난수 4000 줄에서 word 의 말과 같다 {seen}")
    v_ = lambda b, p, x="i3": [None if v is None else (round(v, 2), y) for _, v, y in checks({"폭": 0.01, "반지름E": b["E"], "혼성E": b["E"], **b}, p, x)]
    chk(v_({"E": -0.42, "G": -0.17, "반지름E": -0.20}, "zn_paa3rr_m") == [(-0.42, True), (-0.17, True), (-0.42, True), (0.05, False), None] and v_({"E": -0.62, "G": -0.30, "혼성E": 0.1}, ION, "i2") == [(-0.62, True), (-0.30, True), (0.1, False), None, (0.08, False)] and v_({"E": 0.3, "G": 0.5}, ION) == [(0.3, True), (0.5, True), (0.3, True), None, None]
        and v_({"E": 0.5, "G": 0.3, "반지름E": 0.25}, "zn_paa3rr_m")[3] == (0.05, False) and v_({"E": -0.07, "G": -0.06}, "cell", "i2")[:2] == [(-0.07, True), (-0.06, True)] and v_({"E": -0.07, "G": -0.06}, "cell")[:2] == [(-0.07, False), (-0.06, False)], "확인마다의 값: 문턱에 가까운 쪽을 옮긴다 · 해당 없는 칸은 비운다 · 전하가 끼면 문턱 0.10")
    nan_ = float("nan"); chk(all(refuses(lambda q_=q_: toy(i3_paa3rr_h=q_), word="수가 아니다") for q_ in ({"e": nan_}, {"g": nan_}, {"hy": nan_}, {"rz": nan_}, {"w": nan_}, {"hy": -math.inf})) and refuses(lambda: toy(tri=nan_), word="수가 아니다"),
        "⛔음성: 에너지나 훑기 폭이 수가 아니면 (NaN · 무한대) 거부 — 견주는 자리에서 조용히 지나가지 않는다")
    r_ = toy(); chk([t["말"] for t in r_["토막"]].count("붙는다") == 1 and r_["토막"][3]["말"] == "붙는다" and len(r_["짝"]) == 20 and r_["기준"]["된다"] and near(r_["기준"]["ΔG"], -0.15, 1e-6) and near(r_["사슬_둘"]["둘이_감쌀_때 (2 L + I₃⁻)"], -0.35, 1e-6) and not toy(tri=-0.5)["기준"]["된다"] and toy(gone=("i3_cell",))["토막"][4]["결합"]["없음"] == "안 붙음"
                       and toy(hand=("i3_cell",))["토막"][4]["말"] == "손으로 본다" and toy(hole=("i3_cell",))["토막"][4]["말"] == "아직" and toy(two=None)["사슬_둘"]["까닭"] and near(toy(i2_pvdf={"g": 0.33})["토막"][5]["결합"]["G"], 0.33, 1e-6), "만든 판독: 준 값이 그대로 나온다 · 떨어짐 · 손으로 · 아직이 갈린다")
    chk(all(shape(toy_at(n)) == parse(n)["main"] and len(toy_at(n)) == count(n) for n in [*TOY, "i3_2paa3rr_h"]) and toy_at("i3_cell") == toy_at("i3_cell"), "만든 구조: 종마다 주 꼴이고 원자 수가 맞는다 · 늘 같은 구조")
    with tempfile.TemporaryDirectory() as W:
        toy_kept(os.path.join(W, "k"), ("i2_cell",)); ix = P.load(os.path.join(W, "k", "INDEX.json"))["종"]; got = {x[:-4] for x in os.listdir(os.path.join(W, "k")) if x.endswith(".xyz")}
        chk(set(ix) == {n for v in SETS.values() for ns in v.values() for n in ns} and got == set(ix) - {"i2_cell"} and "없음" in ix["i2_cell"] and len(read_xyz(os.path.join(W, "k", "i3_zn_paa3rr_m.xyz"))) == 50, "만든 구조 폴더: 두 세트의 종이 다 있고, 떨어진 종은 파일이 없다")
    print(f"  zn_iodine selftest: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


def main():
    if "--selftest" in sys.argv:
        return selftest()
    if len(sys.argv) > 2 and sys.argv[1] in ("check", "run", "status"):
        try:
            adopt(of(sys.argv[2])[1])
        except Refuse as x:
            print(f"⛔ {x}"); return 2
        return P.main()
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["list", "search", "second", "build", "check", "run", "status", "read"]); ap.add_argument("set", nargs="?"); ap.add_argument("--xtb"); ap.add_argument("--out"); ap.add_argument("--old"); ap.add_argument("--frag", nargs="+", default=[]); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--species", nargs="+", default=[]); ap.add_argument("--search", nargs="+", default=[]); ap.add_argument("--kept"); ap.add_argument("--step2", nargs="+", default=[]); ap.add_argument("--cell", nargs="+", default=[]); ap.add_argument("--pvdf", nargs="+", default=[])
    ap.add_argument("--work", nargs="+", default=[]); ap.add_argument("--with", dest="more", nargs="+", default=[]); ap.add_argument("--json")
    a = ap.parse_args(); todo = a.species or [n for v in SETS.values() for n in v["훑음"]]
    if a.cmd == "list":
        for pre, v in SETS.items():
            for how, ns in v.items():
                for n in ns:
                    s = spec(n); print(f"  {pre} {n:<16s} 전하 {s['q']:+d} · 원자 {count(n):2d} · " + (f"주 꼴 {s['main']} · 묶음마다 시작 {s['K']} → {s['pass']}" if how == "훑음" else "홀로 이완 · 진동" if s["mode"] == "both" else "원자 하나" if n == "iodide" else "앞 단계에서 받는다") + f" · 덧잡 {' '.join(s['extra'])}")
        return 0
    if a.cmd == "search":
        if not a.xtb or not a.xtb.startswith("/") or not a.out:
            ap.error("search 는 --xtb (절대경로) 와 --out 이 있어야 한다")
        return search(a.xtb, os.path.abspath(a.out), todo, a.jobs)
    if a.cmd == "second":
        if not a.xtb or not a.xtb.startswith("/") or not a.out or not a.old or os.path.abspath(a.old) == os.path.abspath(a.out):
            ap.error("second 는 --xtb (절대경로) · --old (앞 훑기) · --out (다른 폴더) 이 있어야 한다")
        try:
            return second(a.xtb, a.old, a.frag, os.path.abspath(a.out), todo, a.jobs)
        except Refuse as x:
            print(f"⛔ {x}"); return 2
    if not a.set:
        ap.error("세트 폴더가 있어야 한다")
    root = os.path.abspath(a.set)
    try:
        pre, order = of(root); adopt(order)
        if a.cmd == "build":
            if not a.search or (not a.kept or not a.step2 if pre == "zn_step6a" else min(len(a.cell), len(a.pvdf)) < 2):
                ap.error("build 는 --search 와 (6a 면 --kept · --step2, 6b 면 --cell · --pvdf 에 판독 JSON 과 작업 폴더) 가 있어야 한다")
            take = kept(os.path.abspath(a.kept), [P.load(f) for f in a.step2]) if pre == "zn_step6a" else picked({n: (P.load(x[0]), [os.path.abspath(w) for w in x[1:]]) for n, x in (("cell", a.cell), ("pvdf", a.pvdf))})
            sp, h = build(root, a.search, take); print(f"세트를 지었다 · 종 {len(sp)} · 시작 구조 {sum(not t['same_as'] for s in sp for t in s['tags'])} · 봉인 {h}"); return 0
        if not a.work:
            ap.error("read 는 --work 가 있어야 한다")
        recs, h = F.read(root, [os.path.abspath(w) for w in a.work]); none = P.load(os.path.join(root, "FUNNEL.json"))["없는_종"]
        print("\n".join(x for r in recs for x in (P.lines(r) if not r["남은_잡"] else [f"── {r['종']} · 아직 (다음 {r['남은_잡'][0]})"])))
        r = judge(values([{"종": recs, "없는_종": none}] + [P.load(f) for f in a.more])); print("\n".join(show(r)))
        if a.json:
            P.dump(a.json, {"세트": os.path.basename(root), "봉인": h, "종": recs, "없는_종": none, **r})
        return 0
    except Refuse as x:
        print(f"⛔ {x}"); return 2


if __name__ == "__main__":
    sys.exit(main())
