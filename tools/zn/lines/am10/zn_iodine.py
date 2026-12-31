#!/usr/bin/env python3
"""zn_iodine.py — Zn 배터리 6 단계 (카드 2 절 ④): 물속에서 바인더 토막과 I₂ · I₃⁻ 의 접촉이 유리한가 · 불리한가 — 종 · 시작 구조 훑기 · 세트 · 돌리기 · 판정 (읽는 규칙은 개정 10 · zn_rules.py).

  python3 tools/zn/zn_iodine.py list
  python3 tools/zn/zn_iodine.py search --xtb /절대/xtb --out D [--species 이름…] [--jobs 4]             시작 구조 훑기 (클라우드에서)
  python3 tools/zn/zn_iodine.py second --xtb /절대/xtb --old D --frag <맨 토막을 이완한 작업 폴더…> --out D2 [--species 이름…] [--jobs 4]      둘째 훑기 — 세트는 이것으로 짓는다
  python3 tools/zn/zn_iodine.py build  <zn_step6a_날짜> --search D… --kept <db/structures/zn_step2_relaxed_…> --chain <사슬 길이의 확정 기록>
  python3 tools/zn/zn_iodine.py build  <zn_step6b_날짜> --search D… --cell <3a 의 확정 기록> <작업 폴더…> --pvdf <3b 의 확정 기록> <작업 폴더…>
  python3 tools/zn/zn_iodine.py check  <세트> [--approved]
  python3 tools/zn/zn_iodine.py run    <세트> --work W --orca /절대/orca [--species 이름…] [--np_cap 12] [--min_np 4] [--retry]
  python3 tools/zn/zn_iodine.py status <세트> --work W [--width 150]
  python3 tools/zn/zn_iodine.py read   <zn_step6a_날짜>=<작업 폴더[,…]> <zn_step6b_날짜>=<작업 폴더[,…]> --chain F --step3 F --shortlist F [--json F] [--records D]      접촉의 표 · 토막마다의 말 · 토막 짝마다의 말
      --chain · --step3 = 사슬 길이와 3 단계의 확정 기록 · --shortlist = 두 세트의 표지의 근거 (lines/shortlist_check.py). 하나라도 덜 끝났으면 까닭만 내고, 값의 표도 파일도 내지 않는다
  python3 tools/zn/zn_iodine.py --selftest

이름: i3_ · i2_ + 토막. 토막 = pvdf (시작의 반은 F 에 · 반은 CH₂ 의 H 에 닿게 놓는다 — 카드의 두 자세) · paa3rr_h (산) · paa3rr_m (맨 –COO⁻) · zn_paa3rr_m (그 –COO⁻ 에 [Zn(H₂O)₅]²⁺) · cell (셀룰로스) · i3_2paa3rr_h = 산 사슬 둘이 I₃⁻ 를 감싸는 시작 구조 하나.
  i2 · i3 · iodide 는 저마다 홀로 (iodide 는 I₂ + I⁻ → I₃⁻ 의 잰 값과 견주는 데만 쓴다). 세트 6a = PAA 쪽과 홀로인 요오드 · 6b = PVDF · 셀룰로스.
결합 에너지 = 복합체 − 토막 − X (저마다 이완 · 물속 · SMD18). ΔG 에는 둘이 하나가 되는 몫 −0.082 eV (1 기압 → 1 M) 를 더한다.
꼴은 끝난 구조에서 센다: 요오드에서 가장 가까운 토막 원자가 5.0 Å 밖이면 떨어진 것 · I–I 가 3.40 Å 보다 길면 갈라진 것 · 요오드가 토막의 C · O · H · F 와 공유 결합 거리에 있으면 (REACT) 반응한 것. 갈라지거나 반응한 것은 접촉의 값으로 쓰지 않고 수만 적는다. 이완하면 요오드가 F 와 H 에 함께 닿으므로 PVDF 의 두 자세를 따로 세지 않고, 갈래마다 가장 가까운 거리를 표에 적는다.
둘째 훑기 (개정 7 의 규칙 8): 앞 훑기에서 이완해 둔 것은 그대로 두고 점수만 다시 매긴다 (물의 몫을 GFN2 의 ALPB 물로). I₃⁻ 가 든 종에는 묶음마다 '씨앗 시작' 120 개를 더한다 — 맨 토막을 DFT 로 이완한 구조 가운데
  꼴이 제 것이고 최저에서 0.15 eV 안인 서로 다른 것 (낮은 것부터 많아야 여섯) 에 요오드를 난수 방향에서 막 닿게 놓는다. 사슬이 둘이면 둘째 사슬도 그 목록에서 뽑는다. 까닭은 zn_again.py 의 머리글.
점수의 확인 (개정 7 의 규칙 6 과 같은 줄): 훑은 종에서 DFT 단일점의 최저가 두 묶음 다 점수로 12 등 안인가. 아니면 표의 그 줄 아래에 '더 낮은 꼴이 남아 있을 수 있다' 를 적는다 (말은 바꾸지 않는다). 2 단계에서 받은 I₃⁻ 두 종은 그 판독이 적은 것을 옮긴다.
앞 단계의 도구 (zn_search · zn_funnel · zn_strip · zn_bind · zn_again) 를 그대로 부르고 놓는 법 · 꼴 · 세트 · 판정만 여기 것이다.

말의 규칙 (결과 전 · db/properties 의 6 단계 등록과 그 추가 기록 '개정 10'): 문턱 w = 0.05 eV (토막이나 X 가 전하를 띠면 0.10) 와 폭 W 가운데 큰 것. W = 복합체와 토막의 훑기 폭으로 낸 것 (규칙 7).
  접촉이 유리하다 = 결합 E 와 G 가 다 −w 아래이고 혼성 범함수에서도 음수 · Zn 이 있으면 반지름을 1.39 Å 로 바꿔도 그대로 · 맨 –COO⁻ 면 0.38 eV 를 덜어 내도 그대로 (가정한 흔들림 · 규칙 18).
  접촉이 불리하다 = 닿은 채 남은 구조에서 E 와 G 가 다 +w 위이고 혼성에서도 양수 (Zn 이 있으면 반지름을 바꿔도 그대로). 밀어내는 힘을 잰 것이 아니라서 '밀려난다' 고 쓰지 않는다 (규칙 17).
  이어지는 접촉을 찾지 못했다 = 정상으로 끝난 구조가 하나도 빠짐없이 떨어졌다. 센 수를 함께 적는다 (규칙 5).
  가르지 못했다 = 그 밖. 까닭을 적는다. 식에 든 종 (복합체 · 토막) 에 G 가 똑같은 다른 구조가 있으면 유리하다 · 불리하다를 말하지 않는다 — 확인 단일점이 고른 구조에만 있어서 어느 것을 골라도 같은 말인지 볼 수 없다 (규칙 8).
  보류 = SMD18 로 다시 낸 값 · 확인 단일점 · 접촉 기록 · 훑기 폭이 없거나, 떨어진 것과 실패가 섞였다 (규칙 5 · 19). 그 줄과 그 줄이 든 짝은 말하지 않는다.
  멈춤 = 홀로인 I₂ · I₃⁻ 가 앞 단계와 0.001 eV 넘게 다르거나 (등록 4 절: 멈추고 사용자에게 묻는다), 열 줄이 다 보류다. 이때는 확정 기록을 남기지 않는다.
  토막 둘 (같은 요오드종) 은 등록의 다섯 조건이 다 맞을 때만 '더 유리하다'. –COO⁻ 쪽이 더 유리하다는 말은 0.38 eV 를 덜어 내도, Zn 반지름을 1.39 Å 로 바꾸고 0.30 eV 를 덜어 내도 남아야 한다. 반지름을 바꾸거나 –COO⁻ 를 옮길 때마다 ΔE 의 문턱과 ΔG 의 부호를 함께 본다.

⛔ 이 도구가 못 하는 것
  · –COO⁻ 와 I₃⁻ 처럼 음이온 둘이 맞닿은 모양에서 물 모형이 얼마나 틀리는지 모른다 (그쪽이 불리하다 · 덜 유리하다는 말에는 그렇다고 함께 적는다).  · 접촉이 불리하다는 말에서 밀어내는 힘을 끌어내지 못한다 · 막을 지나는 장벽 · 셔틀을 막는지를 말하지 않는다 (2 M 의 이온 세기와 막이 모형에 없다).  · 전역 최저를 찾지 않는다.
  · 문헌의 흡착 에너지 (기체 · 용매 없음) 와 한 축에 놓지 않는다 — 기체 칸은 물속 구조에서 낸 단일점이라 눈금으로만 본다.  · I₅⁻ 는 없다.
  · 두 배로 늘린 종을 앞의 것과 합쳐 읽는 길은 아직 없다 (폭이 0.05 eV 를 넘는 종이 나오면 멈추고 알린다).  · 2 단계에서 받은 I₃⁻ 둘에서 요오드가 갈라지거나 반응한 진 후보가 몇이었는지는 모른다 (그 기록이 따로 세지 않아서 '미측정' 이다).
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
import zn_rules as Q  # noqa: E402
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
SAME, MIXED, DELTA = Q.LIMIT, Q.CHARGED, Q.SHIFT["2.10"]                  # eV — 문턱 (중성끼리 · 전하가 끼면: 개정 1 ⑤) · –COO⁻ 를 덜어 내 보는 양 (아세트산 이온에서 잰 어긋남 · 여기서는 가정한 흔들림)
SEEDS = {"i3": F.RULE["starts"]["I3L"], "i2": 0}                         # 둘째 훑기에서 묶음마다 더하는 씨앗 시작 (개정 7 의 규칙 2 · 8) — 점수는 둘 다 zn_again.py 의 것 (ALPB 물)
RANKED = "3 단계 — 바인더의 교환 에너지"                                  # zn_rank.py 의 확정 기록에 적힌 이름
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
#: Å — 요오드가 토막과 반응한 (공유 결합한) 것으로 보는 거리. 공유 결합은 C–I 2.1 – 2.2 · O–I (차아요오드산) 2.0 – 2.1 · H–I 1.6 · F–I 1.9, 값싼 방법으로 이완한 시작 구조에서 본 접촉은 C 3.0 · O 2.19 (–COO⁻ 의 할로젠 결합) · H 2.4 · F 3.1 보다 길었다 — 그 사이에 둔다.
REACT = {"C": 2.60, "O": 2.15, "H": 2.00, "F": 2.30}
SPLIT, JOINED = "✗ 요오드가 갈라짐", "✗ 요오드가 토막과 결합함"


def shape(atoms):
    """끝난 구조의 꼴 — 'i3' · 'w5o0_O1_i2' · 'i3_x2' (사슬 둘에 다 닿음). 떨어지면 _away · I 가 Zn 에 바로 붙으면 _zn · 갈라지거나 토막과 공유 결합하면 '✗ …'."""
    ion, rest = split(atoms)
    if not ion:
        return _shape(rest)
    x = {2: "i2", 3: "i3"}.get(len(ion))
    if x is None or stretch(ion)[-1] > S.I_I_MAX:
        return SPLIT
    if not rest:
        return x
    if any(dist(p, r) < REACT.get(e, 0.0) for _, p in ion for e, r in rest):
        return JOINED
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


def kept(d, chain):
    """사슬 길이의 확정 기록 + 그 판독이 남긴 구조 폴더 → 받은 종의 (구조, 값) 을 내는 함수. 사슬 3 으로 굳지 않았거나 세트 · 이름표 · 잡 · 지문이 다르면 거부 (규칙 4) · I₃⁻ 가 떨어진 종은 까닭 (글) 을 낸다."""
    got = received(chain)

    def take(n):
        c, i = got[n], C.bound(d, chain, [n])[n]
        if "없음" in c:
            return i["없음"]
        f = os.path.join(d, n + ".xyz"); return read_xyz(f), {"E": c["E"], "G": c["G"], "폭": c["폭"], "값": f"{c['세트']} · {c['잡']}", "구조": os.path.relpath(f, P.REPO).replace(os.sep, "/")}
    return take


def picked(src):
    """{종: (3 단계의 확정 기록, 작업 폴더들)} → 그 기록이 고른 (구조, 값) 을 내는 함수. 기록이 고른 세트 · 이름표 · 잡의 것만, 출력과 구조가 영수증 · 기록의 지문과 같을 때만 받는다."""
    def take(n):
        doc, works = src[n]; c, v = doc["고른_구조"].get(n), doc["값_Eh"].get(n) or {}
        if not c or not all(Q.real(v.get(k)) and abs(v[k] - c[k]) <= 1e-9 for k in "EG"):
            raise Refuse(f"{n}: 판독에 끝난 답이 없거나 고른 구조와 값이 다르다")
        j = f"{n}__{c['이름표']}_{'po' if c['잡'] == 'pf' else 'opt'}"; hit = [os.path.join(w, j) for w in works if os.path.exists(os.path.join(w, j, "receipt.json")) and C.run_seal(w) == doc["확정"]["세트"].get(c["고른_세트"], 0)]
        if len(hit) != 1:
            raise Refuse(f"{j}: {c['고른_세트']} 을 돌린 폴더 가운데 이 잡이 있는 것이 {len(hit)} 개다 (하나여야 한다)")
        rec, f = P.load(os.path.join(hit[0], "receipt.json")), os.path.join(hit[0], j)
        if rec.get("state") != "done" or not C.whole(f, rec) or c.get("구조_sha256") != Q.sha(f + "_final.xyz"):
            raise Refuse(f"{j}: 끝난 잡이 아니거나 출력 · 구조가 영수증 · 올린 지문 · 판독이 적은 지문과 다르다")
        return read_xyz(f + "_final.xyz"), {"E": c["E"], "G": c["G"], "폭": v["폭"], "값": f"{c['고른_세트']} · {j}", "구조": f"{c['고른_세트']} · {j}_final.xyz", "구조_sha256": c["구조_sha256"]}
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


# ── 셈 (개정 10 의 규칙 · zn_rules.py) ───────────────────────────────────────
K = ("E", "G", "반지름E", "혼성E", "기체E", "D4")
KIND = "6 단계 — 요오드종과 토막의 접촉"
GOOD, BAD, NONE, EVEN, HOLD = "접촉이 유리하다", "접촉이 불리하다", "이어지는 접촉을 찾지 못했다", "가르지 못했다", "보류"      # 말 넷 (규칙 17) 과 보류 (규칙 5 · 19)
STARTS, SCHEMA = "zn_step6_reading_", "zn_iodine_read/v4"                 # 확정 기록의 파일 이름 앞 · 판독의 판 (v3 = 반박 HH 뒤 · v4 = 함께 적는 말)
CHAINED = {"paa3rr_h": ("h", "토막"), "paa3rr_m": ("m", "토막"), "zn_paa3rr_m": ("m", "Zn"), "i3_paa3rr_h": ("h", "I3"), "i3_paa3rr_m": ("m", "I3")}      # 사슬 길이의 기록에서 받는 종 → (상태, 폭의 칸)
THIRD = ("pvdf", "cell")                                                 # 3 단계의 기록에서 받는 종


def twice(n):
    """이 종의 시작은 벌써 '한 번 두 배' 인가 (난수만큼 씨앗을 더한 것) — 폭이 넓어도 더 늘리지 않는다."""
    return spec(n)["K"] >= 2 * F.RULE["starts"][parse(n)["kind"]]


def received(chain, step3=None):
    """앞 단계의 확정 기록 → {종: {'E', 'G', '폭', '세트', '잡'}} · 2 단계의 I₃⁻ 둘은 본 구조의 '수' 까지 · I₃⁻ 가 다 떨어졌던 종은 {'없음', '말', '수'}. 사슬 길이가 3 으로 굳은 기록이 아니면 거부한다."""
    if not chain["말"].startswith(FIXED):
        raise Refuse(f"2 단계의 판정이 '{FIXED}' 가 아니다 ({chain['말']}) — 이 단계는 사슬 3 의 것이다")
    out, job = {}, lambda n, c: {"세트": c["고른_세트"], "잡": f"{n}__{c['이름표']}_{'po' if c['잡'] == 'pf' else 'opt'}"}
    for n, (s, k) in CHAINED.items():
        c = chain["고른_구조"].get(n)
        out[n] = {"E": c["E"], "G": c["G"], "폭": chain["표_eV"][f"사슬 3 {C.STATE[s]}"]["폭"][k], **job(n, c), **({"수": chain["센_수"][n]} if n in STEP2 else {})} if c else none(chain["센_수"][n])
    for n in THIRD * bool(step3):
        c = step3["고른_구조"].get(n)
        if not c:
            raise Q.Hold(f"{n}: 3 단계의 기록에 고른 구조가 없다")
        out[n] = {**{k: step3["값_Eh"][n][k] for k in ("E", "G", "폭")}, **job(n, c), "구조_sha256": c.get("구조_sha256")}
    return out


def given_files(roots):
    """세트들이 받은 종 → (사슬 길이의 판독이 남긴 구조, 세트의 시작 구조, 구조 폴더의 INDEX.json 에 적힌 것) 을 내는 함수. 앞의 둘은 좌표로 맞대 본다."""
    spec_ = {s["name"]: (root, s) for root in roots for s in P.load(os.path.join(root, "FUNNEL.json"))["species"]}

    def look(n):
        root, s = spec_[n]; f = os.path.join(P.REPO, s["받은_값"]["구조"]); i = P.load(os.path.join(os.path.dirname(f), "INDEX.json"))["종"][n]
        if Q.sha(f) != i["파일_sha256"]:
            raise Q.Hold(f"{n}: 받은 구조 파일이 INDEX.json 의 지문과 다르다")
        return read_xyz(f), read_xyz(os.path.join(root, "starts", f"{n}__R1.xyz")), i
    return look


def agreed(species, given, look):
    """세트가 받은 구조와 값이 앞 단계의 확정 기록이 고른 바로 그것인가 — 값 · 세트 · 잡, 그리고 구조 (사슬 길이의 것은 좌표로 · 3 단계의 것은 짓는 때 맞댄 지문으로) (규칙 4)."""
    for s in species:
        n, g = s["name"], s.get("받은_값") or {}
        if s["mode"] != "given" or n == "iodide":
            continue
        c = given.get(n) or {}; no = lambda what: Q.Hold(f"{n}: 세트가 받은 {what} 앞 단계의 확정 기록이 고른 것과 다르다")
        if "E" not in c or not all(Q.real(x.get(k)) for x in (g, c) for k in "EG") or any(abs(g[k] - c[k]) > 1e-9 for k in "EG") or tuple(g.get("값", "").split(" · ")) != (c["세트"], c["잡"]):
            raise no("값이")
        if n in THIRD:
            if not c["구조_sha256"] or g.get("구조_sha256") != c["구조_sha256"]:
                raise no("구조가")
            continue
        at, st, i = look(n)
        if (i.get("세트"), i.get("잡")) != (c["세트"], c["잡"]) or [e for e, _ in at] != [e for e, _ in st] or any(abs(a - b) > 1e-6 for (_, p), (_, q) in zip(at, st) for a, b in zip(p, q)):
            raise no("구조가")


def none(n, bad=(0, 0)):
    return {"없음": NONE, "말": Q.told(n), "수": n, "갈라진_것": bad[0], "반응한_것": bad[1]}


def hold(say, n=None, bad=(None, None)):
    return {"없음": HOLD, "말": say, "수": n, "갈라진_것": bad[0], "반응한_것": bad[1]}


def away(n):
    """→ 버린 까닭이 '요오드만 5 Å 밖으로 갔다' 인가를 보는 함수. Zn 의 물 껍질까지 바뀐 것은 아니다."""
    clean = "(" + re.sub(r"_x\d$", "", parse(n)["main"]) + "_away)"
    return lambda why: why == "꼴이 바뀜 " + clean


def broken(r):
    """이 종의 시작 가운데 요오드가 갈라진 것 · 토막과 결합한 것의 수 (규칙 19: 진 후보에서도 센다). 같은 구조로 모인 것은 하나로 센다."""
    return tuple(sum(y[2:] in x for x in (r.get("버린_것") or {}).values()) for y in (SPLIT, JOINED))


def lost(r):
    """답이 없는 복합체 (규칙 5): 정상으로 끝난 구조가 하나도 빠짐없이 떨어졌고 버린 것 가운데 다른 까닭이 없을 때만 NONE · 단일점 · 이완 · 진동의 실패, 허수 모드, 다른 꼴 (갈라짐 · 결합 · 양성자 이동 · 물 껍질이 바뀜) 이 하나라도 섞이면 보류."""
    gone, w = away(r["종"]), list((r.get("버린_것") or {}).values())
    if spec(r["종"])["mode"] == "ref":                                     # 시작이 하나인 종 (사슬 둘) — 이완한 구조의 목록이 없다
        n = {"본_것": len(w), "남은_것": 0, "떨어진_것": sum(map(gone, w)), "다른_꼴": 0, "실패": 0}; n["다른_꼴"] = sum(x.startswith(Q.OTHER) and not x.startswith("✗ 이완 실패") and not gone(x) for x in w); n["실패"] = n["본_것"] - n["떨어진_것"] - n["다른_꼴"]; all_ = bool(w) and n["떨어진_것"] == len(w)
    else:
        n, all_ = Q.census(r, gone), Q.fell(r, gone)
    return none(n, broken(r)) if all_ else hold("남은 구조가 없는데 다 떨어진 것도 아니다 (" + "; ".join(sorted({x for x in w if not gone(x)})[:3]) + ")", n, broken(r))


def one(r, given=None):
    """판독 한 줄 → 값 (Eh) · 또는 {'없음': NONE | HOLD, '말', '수'}. given = 앞 단계에서 받은 종이면 그 기록 (폭과 본 구조의 수를 거기서 가져온다). 요오드가 없는 토막은 SMD18 로 다시 낸 값을 쓴다 (카드: SMD18 을 그 표의 모든 항에).
    셈하기 전에 받은 수부터 본다: 답의 E · G, 구조마다의 E · G, 된 확인 단일점의 E 가 유한한 수가 아니면 판독 전체를 멈춘다 (참 · 거짓도 수가 아니다). '됨' 이 아닌 단일점에 수가 남아 있어도 쓰지 않는다."""
    n, a, x = r["종"], r.get("답") or {}, r.get("덧잡") or {}; cx, mode = bool(NAME.fullmatch(n)), spec(n)["mode"]; good = {k for k, y in x.items() if y.get("됨") is True}
    if odd := [f"{w}" for w, y in [(f"답의 {k}", a.get(k)) for k in "EG" if a and n != "iodide" and (k == "E" or mode != "ref")] + [(f"구조 {t} 의 {k}", y[k]) for t, y in (r.get("값") or {}).items() for k in "EG" if k == "E" or mode != "ref"] + [(f"{k} 의 E", x[k].get("E")) for k in sorted(good)] if not Q.real(y)]:
        raise Q.Hold(f"{n}: {odd[0]} 가 수가 아니다")
    e = lambda k: x[k]["E"] if k in good else None; E, G = a.get("E"), a.get("G"); bad = broken(r) if cx and mode != "given" else (None, None)
    if n == "iodide":
        E = e("ws"); G = P.atom_G(E, 126.90447) if E is not None else None
    if E is None:
        return lost(r) if cx else hold("물속 값을 못 냈다 (" + "; ".join((list((r.get("버린_것") or {}).values()) + [y["까닭"] for y in x.values() if y.get("됨") is not True])[:2]) + ")")
    seen = Q.census(r, away(n)) if cx and mode == "both" else (given or {}).get("수") if cx else None
    if miss := [f"{P.EXTRA[k][1]} ({(x.get(k) or {}).get('까닭') or '기록이 없다'})" for k in spec(n)["extra"] if k in ("s8", "rz", "hy") and e(k) is None and n != "iodide"]:
        return hold("다시 셈한 값이 없다: " + " · ".join(miss), seen, bad)
    near = (a.get("요오드") or {}).get("닿은_원자_Å") or {}
    if cx and not (near and all(Q.real(d) and d > 0 for d in near.values()) and min(near.values()) <= NEAR):
        return hold("어디에 닿았는지의 기록이 없거나 거리가 수가 아니다", seen, bad)
    off = e("s8") - E if "s8" in spec(n)["extra"] else 0.0
    return {"E": E + off, "G": G if G is None else G + off, "반지름E": e("rz") if "rz" in spec(n)["extra"] else E + off, "혼성E": e("hy"), "기체E": e("gs"), "D4": (x.get("gs") or {}).get("D4"), "SMD18_차": off if "s8" in spec(n)["extra"] else None,
            "폭": 0.0 if n in X or n == "iodide" else given["폭"] if given else Q.spread(r) if mode == "both" else None, "요오드": a.get("요오드"), "수": seen, "갈라진_것": bad[0], "반응한_것": bad[1]}


def sane(v):
    """수가 아닌 값이나 음수인 폭이 있으면 멈춘다 (규칙 3)."""
    for n, x in v.items():
        if any(x.get(k) is not None and not Q.real(x[k]) for k in K):
            raise Q.Hold(f"{n}: 에너지가 수가 아니다")
        Q.width(x.get("폭"), n)
    return v


def again(v):
    """홀로인 I₂ · I₃⁻ 가 앞 단계 (0 · 2 단계) 의 전자 에너지와 같은가 (eV)."""
    old = lambda f: P.load(os.path.join(P.REPO, os.path.dirname(f), "receipt.json"))["summary"]["E"]
    return {n: (v[n]["E"] - old(f)) * EV for n, f in (("i2", RAW_I2), ("i3", RAW_I3)) if "E" in (v.get(n) or {})}


def values(recs, given, gone=()):
    """판독들 → {종: 값}. gone = 앞 단계에서 I₃⁻ 가 다 떨어져 세트에 없는 종."""
    v = {r["종"]: one(r, given.get(r["종"])) for r in recs}
    if two := [n for n in gone if n in v] + sorted({r["종"] for r in recs if [q["종"] for q in recs].count(r["종"]) > 1}):
        raise Refuse(f"{' · '.join(two)}: 두 판독에 다 있다")
    for n in gone:
        if (given.get(n) or {}).get("없음") != NONE:
            raise Q.Hold(f"{n}: 세트에는 없는 종인데 앞 단계의 기록에는 구조가 있다")
        v[n] = given[n]
    return sane(v)


def react(v, right, left):
    """왼쪽 → 오른쪽 하나로 모이는 식 (eV). ΔG 에는 분자 수가 주는 만큼 1 M 몫을 뺀다. 폭 = 두 값의 차에 거는 것 (규칙 7). 값이 없으면 그 칸은 None."""
    out, dn = {}, 1 - len(left)
    for k in K:
        a = [(v.get(n) or {}).get(k) for n in [right] + left]
        out[k] = None if None in a else (a[0] - sum(a[1:])) * EV + dn * P.STD_1M * (k == "G")
    out["폭"] = Q.joint([(v.get(right) or {}).get("폭")], [(v.get(n) or {}).get("폭") for n in left])
    return out


def bind(v, x, p):
    """요오드종 x 와 토막 p 의 접촉 → react 의 칸 + '폭들' [복합체, 토막] · '요오드' (모양과 닿은 원자) · '수' · '갈라진_것' · '반응한_것'. 값을 말할 수 없으면 {'없음': NONE | HOLD, '말', '수', …}."""
    n = f"{x}_{p}"; c = v[n]; told = {k: c.get(k) for k in ("수", "갈라진_것", "반응한_것")}
    if late := [i for i in (p, x) if v[i].get("없음") == HOLD]:
        return {"없음": HOLD, "말": " · ".join((f"{i}: " if i == p else "") + v[i]["말"] for i in late), **told}
    if "없음" in c:
        return {"없음": c["없음"], "말": c["말"], **told}
    r = react(v, n, [p, x])
    if r["폭"] is None:
        return {"없음": HOLD, "말": f"훑기 폭을 못 쟀다 ({'한 묶음에만 남았다' if c['폭'] is None else p + ' 의 폭이 없다'})", **told}
    return {**r, "폭들": [c["폭"], v[p]["폭"]], "요오드": c["요오드"], **told}


def limit(b, p, x):
    """이 줄의 문턱 (규칙 7 · 11): 0.05 eV · 토막이나 X 가 전하를 띠면 0.10 · 폭 W 가 더 넓으면 W."""
    return max(Q.CHARGED if PIECE[p][0] or X[x]["q"] else Q.LIMIT, b["폭"])


def checks(b, p, x):
    """접촉 하나 (bind 의 줄) 의 확인마다 → [(이름, 그때의 값 eV, 넘었나)]. 어느 쪽인지는 ΔE 의 부호로 본다 (음수면 유리한 쪽). 그 줄에 해당 없는 확인은 값과 답이 None 이다. 판정 (word) 과 페이지가 이 하나를 같이 쓴다.
    다 넘으면 word 의 말이 GOOD (양수 쪽이면 BAD) 이고, 하나라도 못 넘으면 EVEN 이다. Zn 반지름과 –COO⁻ 보정의 값은 ΔE · ΔG 가운데 문턱에 가까운 쪽을 옮긴 것이다. –COO⁻ 보정은 유리하다는 말에만 건다 (규칙 18)."""
    w, E, G, R = limit(b, p, x), b["E"], b["G"], b["반지름E"] - b["E"]; s = -1 if E < 0 else 1; zn = PIECE[p][2]
    far, hard, ion = (lambda e: e * s > w), (max if s < 0 else min)(E, G), p == ION and s < 0
    return [("에너지", E, far(E)), ("자유 에너지", G, far(G)), ("다른 방법", b["혼성E"], b["혼성E"] * s > 0), ("Zn 반지름", hard + R if zn else None, far(hard + R) if zn else None), ("–COO⁻ 보정", hard + DELTA if ion else None, far(hard + DELTA) if ion else None)]


def word(b, p, x, ties=None):
    """토막 p 와 X 의 접촉 (bind 의 줄) → {'말', '문턱', '까닭'}. 말 = GOOD · BAD · NONE · EVEN · HOLD. ties = {종: G 가 똑같은 다른 구조들} — 복합체나 토막에 하나라도 있으면 유리하다 · 불리하다를 말하지 않는다 (규칙 8)."""
    if "없음" in b:
        return {"말": b["없음"], "문턱": None, "까닭": [b["말"]]}
    w, E, G = limit(b, p, x), b["E"], b["G"]; c = {n: (y, ok) for n, y, ok in checks(b, p, x)}
    if not (c["에너지"][1] and c["자유 에너지"][1]):
        return {"말": EVEN, "문턱": w, "까닭": [f"닿으면 전자 에너지는 {E:+.2f} eV 인데 자유 에너지는 {G:+.2f} eV 다 — 1 M 에서 붙어 있다고 할 만큼 내려가지 않는다" if E < -w else f"전자 에너지의 차 {E:+.2f} eV 가 문턱 {w:.2f} eV 안이다" if abs(E) <= w else f"전자 에너지는 {E:+.2f} eV 인데 자유 에너지는 {G:+.2f} eV 다"]}
    why = [say(c[n][0]) for n, say in (("다른 방법", lambda y: f"혼성 범함수에서는 {'양수' if E < 0 else '음수'}다"), ("Zn 반지름", lambda y: f"Zn 반지름을 1.39 Å 로 바꾸면 {y:+.2f} eV 가 된다"), ("–COO⁻ 보정", lambda y: f"–COO⁻ 를 {DELTA} eV 옮기면 {y:+.2f} eV 가 된다")) if c[n][1] is False]
    why += B.tied(ties, [f"{x}_{p}", p])
    return {"말": EVEN if why else GOOD if E < 0 else BAD, "문턱": w, "까닭": why}


FRONT, BACK, TIE, SKIP = "앞의 접촉이 더 유리하다", "뒤의 접촉이 더 유리하다", "갈리지 않는다", "셈하지 않는다"
TOUCH = "음이온 둘이 맞닿은 쪽의 오차는 따로 재지 않았다"


def beside(x, said, p, q=None):
    """줄 (p) 이나 짝 (p ↔ q) 의 말 옆에 함께 적을 말 — –COO⁻ 와 I₃⁻ 가 맞닿은 쪽이 불리하다 · 덜 유리하다고 할 때만 [TOUCH]. 0.38 eV 는 홀로인 –COO⁻ 의 오차라 그 말을 약하게 하지 않아서 걸지 않고 (규칙 18), 맞닿은 둘의 오차는 재지 않았으므로 그렇다고 적는다 (사용자 2027-01-01)."""
    return [TOUCH] if x == "i3" and (p if q is None and said == BAD else q if said == FRONT else p if said == BACK else None) == ION else []


def pair(a, b, p, q, x="i3", ties=None):
    """같은 X 에서 토막 둘 p · q 의 접촉 a · b → {'차', '폭', '문턱', '말', '까닭'}. 말 = FRONT · BACK · TIE · SKIP (접촉을 못 찾은 쪽이 있다) · HOLD. 홀로인 X 는 차에서 지워진다.
    다섯 조건을 처음 값에도, Zn 반지름을 바꾼 값에도, –COO⁻ 를 옮긴 값에도 똑같이 건다: ΔE 의 차는 문턱을 넘고 ΔG 의 차는 부호가 같아야 한다. –COO⁻ 보정은 그쪽이 더 유리하다는 말에만 건다 (규칙 18: 0.38 eV · Zn 반지름을 1.39 Å 로 바꾸면 0.30 eV)."""
    if off := [(k, y) for k, y in ((p, a), (q, b)) if "없음" in y]:
        return {"차": None, "폭": None, "문턱": None, "말": HOLD if any(y["없음"] == HOLD for _, y in off) else SKIP, "까닭": [f"{PIECE[k][3]}: {y['없음']}" for k, y in off]}
    d = {k: a[k] - b[k] for k in ("E", "G", "반지름E", "혼성E")}; W = Q.joint([a["폭들"][0], b["폭들"][1]], [a["폭들"][1], b["폭들"][0]]); thr = max(Q.CHARGED if PIECE[p][0] != PIECE[q][0] else Q.LIMIT, W); s = math.copysign(1.0, d["E"]); far, same, R = (lambda e: e * s > thr), (lambda g: g * s > 0), d["반지름E"] - d["E"]
    why = [f"차 {abs(d['E']):.2f} eV 가 문턱 {thr:.2f} eV 를 넘지 않는다"] * (not far(d["E"])) + ["ΔE 와 ΔG 의 부호가 다르다"] * (not same(d["G"])) + ["혼성 범함수에서 부호가 다르다"] * (not same(d["혼성E"]))
    alt = [("Zn 반지름을 1.39 Å 로 바꾸면", R, None)] + ([(f"–COO⁻ 를 {DELTA} eV 옮기면", -s * Q.SHIFT["2.10"], None), (f"Zn 반지름을 1.39 Å 로 바꾸고 –COO⁻ 를 {Q.SHIFT['1.39']:.2f} eV 옮기면", R - s * Q.SHIFT["1.39"], R)] if p == ION and s < 0 or q == ION and s > 0 else [])
    for i, (say, m, first) in enumerate(alt):                             # 처음 값 · 반지름만 바꾼 값 · –COO⁻ 만 옮긴 값에서 이미 막힌 것을 두 번 적지 않는다
        if i == 2 and any(w.startswith(alt[1][0]) for w in why):
            continue
        if far(d["E"]) and (first is None or far(d["E"] + first)) and not far(d["E"] + m):
            why.append(f"{say} 차가 {d['E'] + m:+.2f} eV 가 된다")
        elif same(d["G"]) and (first is None or same(d["G"] + first)) and not same(d["G"] + m):
            why.append(f"{say} 자유 에너지의 차가 {d['G'] + m:+.2f} eV 가 되어 부호가 바뀐다")
    why += B.tied(ties, [f"{x}_{p}", p, f"{x}_{q}", q])
    return {"차": d, "폭": W, "문턱": thr, "말": TIE if why else FRONT if s < 0 else BACK, "까닭": why}


def tri(v):
    """I₂ + I⁻ → I₃⁻ 의 ΔG 를 잰 값과 — 0.10 eV 안이면 같은 토막에서 I₂ 와 I₃⁻ 를 견줘도 된다. 값이 모자라면 None."""
    if any("G" not in (v.get(n) or {}) for n in ("i2", "i3", "iodide")):
        return None
    g = react(v, "i3", ["i2", "iodide"])["G"]
    return None if g is None else {"ΔG": g, "잰_값": TRI, "차": g - TRI, "된다": abs(g - TRI) <= MIXED}


def judge(v, low=None, ties=None):
    """값 → 토막마다의 줄 (말 · 까닭) · 토막 짝 · I₂ + I⁻ → I₃⁻ · 사슬 둘. low = {종: 까닭} — '더 낮은 꼴이 남아 있을 수 있다' 가 붙은 종 (규칙 8 · 22). 말은 바꾸지 않고 그 종이 든 줄과 짝에 따라간다. ties = {종: G 가 똑같은 다른 구조들}."""
    out, low = {"기준": tri(sane(v)), "토막": [], "짝": []}, low or {}; mark = lambda x, *ps: [n for p in ps for n in (f"{x}_{p}", p) if n in low]
    for x in X:
        got = {p: bind(v, x, p) for p in PIECE}; ps = list(PIECE)
        out["토막"] += [{"X": x, "토막": p, "전하": parse(f"{x}_{p}")["q"], "결합": got[p], **(y := word(got[p], p, x, ties)), "함께_적는_말": beside(x, y["말"], p), "표지": mark(x, p)} for p in ps]
        out["짝"] += [{"X": x, "앞": p, "뒤": q, **(y := pair(got[p], got[q], p, q, x, ties)), "함께_적는_말": beside(x, y["말"], p, q), "표지": mark(x, p, q)} for i, p in enumerate(ps) for q in ps[i + 1:]]
    two, L = "i3_2paa3rr_h", "paa3rr_h"; ok = lambda *n: all("E" in (v.get(i) or {}) for i in n)
    out["사슬_둘"] = {"둘이_감쌀_때 (2 L + I₃⁻)": react(v, two, [L, L, "i3"])["E"] if ok(two, L, "i3") else None, "둘째_사슬을_더할_때": react(v, two, [f"i3_{L}", L])["E"] if ok(two, L, f"i3_{L}") else None,
                   "까닭": next((v[n]["없음"] for n in (two, L, "i3") if "없음" in (v.get(n) or {})), None)}
    out["SMD18_차_eV"] = {n: v[n]["SMD18_차"] * EV for n in PIECE if v[n].get("SMD18_차") is not None}
    count = lambda x: " · ".join(f"{w} {n}" for w in (GOOD, BAD, NONE, EVEN, HOLD) if (n := sum(t["X"] == x and t["말"] == w for t in out["토막"])))
    return {"말": " / ".join(f"{X[x]['ko']}: {count(x)}" for x in X), **out, "표지": {Q.LOWER: low}}


def unready(parts, short):
    """다 모였나 (규칙 1) → 말할 수 없는 까닭 {'말', '까닭'} 이나 None. parts = [(세트 이름, 판독들, 없는 종)] — 세트 둘이 다 있고, 종이 다 있고, 다 끝났고, 두 배로 늘릴 종이 없고, 시작의 확인 (shortlist) 에 훑은 종이 다 있어야 한다."""
    out = lambda say, why: {"말": "아직 — " + say, "까닭": why}; pre = [of(n)[0] for n, _, _ in parts]
    if sorted(pre) != sorted(SETS):
        return out("세트 둘이 다 있어야 한다", [f"{k}_… {'가 둘이다' if pre.count(k) > 1 else '이 없다'}" for k in SETS if pre.count(k) != 1])
    if todo := [f"{r['종']} (다음 {r['남은_잡'][0]})" for _, recs, _ in parts for r in recs if r["남은_잡"]] + [n for k, recs, gone in parts for n in of(k)[1] if n not in {r["종"] for r in recs} | set(gone)]:
        return out(f"안 끝난 종 {len(todo)} 개", todo)
    run = {r["종"]: r for _, recs, _ in parts for r in recs if NAME.fullmatch(r["종"]) and spec(r["종"])["mode"] == "both"}; wide = {n: Q.spread(r) for n, r in run.items() if r["답"]}
    if far := [f"{n} ({w:.3f} eV)" for n, w in wide.items() if w is not None and w > Q.LIMIT and not twice(n)]:
        return out("시작을 두 배로 늘릴 종이 있다 (카드 3 절 · 한 번만)", far)
    half = {r["종"]: r for k, _, _ in parts for r in (short.get("세트") or {}).get(k, [])}
    if short.get("schema") != "zn_shortlist/v1" or (short.get("앞선_절반"), short.get("문턱_eV")) != (Q.HALF, Q.LIMIT):
        return out("손으로 본다", ["--shortlist 가 shortlist_check.py 의 JSON 이 아니거나 다른 기준으로 센 것이다"])
    if less := [n for n in run if n not in half or half[n]["표시"] == "아직"]:
        return out("손으로 본다", ["--shortlist 에 이 세트의 종이 다 있지 않다: " + " · ".join(less)])
    return None


def lower(parts, short, chain, step3):
    """{종: 까닭} — '더 낮은 꼴이 남아 있을 수 있다' (규칙 8 · 22): 앞 단계의 기록에서 따라온 것 · 앞선 절반만 봤으면 놓쳤을 것 · 값싼 점수가 DFT 의 최저를 열둘 안에 못 넣은 것 · 점수를 고를 때 놓친 종."""
    out = {n: [x] for d, ns in ((chain, CHAINED), (step3, THIRD)) for n, x in d["표지"][Q.LOWER].items() if n in ns}
    for k, recs, _ in parts:
        run = [r for r in recs if NAME.fullmatch(r["종"]) and spec(r["종"])["mode"] == "both" and r["답"]]
        for n, x in B.lower(short, k, [r["종"] for r in run]).items():
            out.setdefault(n, []).append(x)
        for r in run:
            t = A.told(r); q = [f"값싼 점수가 DFT 단일점의 최저를 {A.LIMIT} 등 안에 못 넣었다 (" + " · ".join(f"{b} {'—' if i is None else i} 등" for b, i in sorted((t["등수"] or {}).items())) + ")"] * (t["말"] == Q.LOWER) + [f"점수를 고를 때 그 점수로 낮은 넷이 DFT 의 최저를 {x:.3f} eV 놓쳤다" for n, x in MISSED.items() if n == r["종"]]
            if q:
                out.setdefault(r["종"], []).extend(q)
    return {n: " · ".join(x) for n, x in out.items()}


def reading(parts, species, chain, step3, short, look=None):
    """→ 판독. 말할 수 없으면 {'말': '아직 — …', '까닭': [...]} 뿐이다 (값이 없다 · 규칙 1). parts = [(세트 이름, 판독들, 없는 종)] · species = 두 세트에 적힌 종들 · look = 받은 종의 구조를 내는 함수 (given_files)."""
    out = lambda say, why: {"말": "아직 — " + say, "까닭": why}
    try:
        if no := unready(parts, short):
            return no
        given = received(chain, step3); agreed(species, given, look); recs = [r for _, q, _ in parts for r in q]
        v = values(recs, given, [n for _, _, gone in parts for n in gone]); off = again(v)
        if far := [f"홀로인 {X[n]['ko']} 가 앞 단계와 {d:+.4f} eV 다르다" for n, d in off.items() if not abs(d) <= Q.IODINE]:      # 규칙 19 의 '그 줄은 보류' 이자 등록 4 절의 '멈추고 사용자에게 묻는다' — 확정 기록을 남기지 않는다
            return out("멈추고 사용자에게 묻는다 (등록 4 절)", far)
        ties = {**B.carried(chain, {n: n for n in CHAINED})[1], **{n: q for n, q in step3["G 가 똑같은 다른 구조"].items() if n in THIRD}, **B.equal([r for r in recs if spec(r["종"])["mode"] == "both"])}; j = judge(v, lower(parts, short, chain, step3), ties)
        if all(t["말"] == HOLD for t in j["토막"]):
            return out("말할 수 있는 줄이 하나도 없다", list(dict.fromkeys(y for t in j["토막"] for y in t["까닭"])))
        own = {}
        for name, q, _ in parts:
            for n, c in B.picked([r for r in q if spec(r["종"])["mode"] != "given"], name).items():
                own[n] = c
        for n, c in given.items():
            if "E" in c:
                own[n] = {"고른_세트": c["세트"], "이름표": (m := re.fullmatch(re.escape(n) + r"__(\w+?)_(po|opt)", c["잡"]))[1], "잡": "pf" if m[2] == "po" else "fq", "E": c["E"], "G": c["G"]}
        return {"schema": SCHEMA, "앞_단계와의_차_eV": {n: off.get(n) for n in X}, **j, "G 가 똑같은 다른 구조": {n: [list(y) for y in q] for n, q in ties.items()}, "고른_구조": own, "종": recs, "값_Eh": v}
    except Q.Hold as x:
        return out("손으로 본다", [str(x)])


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


TOY_SETS = {"zn_step2a_2026_12_24": "zn_step6a", "zn_step2d_2026_12_28": "zn_step6b"}      # 만든 판독이 읽었다고 적는 세트 (6 단계의 세트가 아직 없어서 봉인이 있는 것을 빌린다)


def toy(gone=(), mixed=(), blind=(), broken=(), mark=(), split=None, joined=None, same=(), tri=-0.15, two=-0.35, **k):
    """만든 판독 (시험용) — 종마다 e (ΔE eV) · g (ΔG) · hy (혼성) · rz (Zn 반지름을 바꾼 값) · w (복합체의 폭) 를 i3_pvdf=dict(…) 꼴로 준다 (안 준 것은 TOY). gone = 이완하면 다 떨어지는 종 · mixed = 떨어진 것과 갈라진 것이 섞여 남은 것이 없는 종 ·
    blind = 훑기 폭을 못 잰 종 · broken = SMD18 로 다시 낸 값이 없는 토막 · mark = '더 낮은 꼴이 남아 있을 수 있다' 가 붙은 종 · split · joined = {종: 요오드가 갈라진 · 토막과 결합한 진 후보의 수} · same = G 가 똑같은 다른 구조가 있는 종 · tri = I₂ + I⁻ → I₃⁻ 의 ΔG · two = 사슬 둘의 ΔE (None 이면 떨어진 것). 말과 까닭은 judge 가 쓴 그대로다."""
    one_ = lambda E, G, **q: {**dict.fromkeys(K, E / EV), "G": G / EV, "D4": -0.2 / EV, "폭": 0.0, "SMD18_차": None, "요오드": None, "수": None, "갈라진_것": None, "반응한_것": None, **q}; cnt = lambda a, b, c, d: {"본_것": a + b + c + d, "남은_것": a, "떨어진_것": b, "다른_꼴": c, "실패": d}
    v = {n: one_(0.0, 0.0, D4=0.0) for n in (*X, "iodide", *PIECE)}; v["i3"]["G"] = (tri + P.STD_1M) / EV
    for n in PIECE:
        v[n].update({"폭": 0.01, "SMD18_차": 0.0})
    for n, (e0, g0) in TOY.items():
        q = {"e": e0, "g": g0, **k.get(n, {})}; x = parse(n)["x"]; c, d = ((s or {}).get(n, 0) for s in (split, joined))
        v[n] = one_(q["e"], q["g"] + P.STD_1M + v[x]["G"] * EV, 반지름E=q.get("rz", q["e"]) / EV, 혼성E=q.get("hy", q["e"]) / EV, 기체E=2 * q["e"] / EV, 폭=None if n in blind else q.get("w", 0.02), 요오드=facts(toy_at(n)), 수=cnt(8, 1, c + d, 0), **({} if n in STEP2 else {"갈라진_것": c, "반응한_것": d}))
    v["i3_2paa3rr_h"] = none(cnt(0, 1, 0, 0)) if two is None else one_(two, 0.0, 요오드=facts(toy_at("i3_2paa3rr_h")), 폭=None, 갈라진_것=0, 반응한_것=0)
    v.update({n: none(cnt(0, 12, 0, 0)) for n in gone}); v.update({n: hold(f"남은 구조가 없는데 다 떨어진 것도 아니다 ({SPLIT})", cnt(0, 10, 2, 0), (2, 0)) for n in mixed}); v.update({n: hold(f"다시 셈한 값이 없다: {P.EXTRA['s8'][1]} (SCF 미수렴)") for n in broken})
    home = {n: s for s, pre in TOY_SETS.items() for ns in SETS[pre].values() for n in ns}
    return {"세트": " + ".join(TOY_SETS), "봉인": {s: Q.seal_of(s, P.REPO) for s in TOY_SETS}, "schema": SCHEMA, "앞_단계와의_차_eV": dict.fromkeys(X, 0.0), **judge(v, {n: "앞선 절반만 봤으면 0.070 eV 를 놓쳤을 것이다" for n in mark}, {n: [(-1.0, -0.99, "B7")] for n in same}), "G 가 똑같은 다른 구조": {n: [[-1.0, -0.99, "B7"]] for n in same},
            "고른_구조": {n: {"고른_세트": s, "이름표": "A1", "잡": "fq", "E": 0.0, "G": 0.0} for n, s in home.items() if n not in (*gone, *mixed, "iodide") and (n != "i3_2paa3rr_h" or two is not None)}, "종": [], "값_Eh": v}


def toy_closed(change=None, **k):
    """만든 판독을 확정 기록의 꼴로 (시험용) — 페이지 · 그림 · 자료가 받는 문을 지난다. change = 확정하기 전에 손댈 것."""
    d = toy(**k)
    if change:
        change(d)
    return Q.close(d, KIND, d["봉인"])


def toy_kept(d, gone=()):
    """만든 구조 폴더 (시험용) — 6 단계의 종마다 toy_at 의 모양과 INDEX.json."""
    import hashlib
    import json
    os.makedirs(d); ix = {}
    for n in dict.fromkeys(n for v in SETS.values() for ns in v.values() for n in ns):
        if n in gone:
            ix[n] = {"없음": "_away"}; continue
        t = xyz_text(toy_at(n), f"{n} toy"); open(os.path.join(d, n + ".xyz"), "w", encoding="ascii").write(t); ix[n] = {"파일": n + ".xyz", "세트": next(s for s, pre in TOY_SETS.items() if any(n in ns for ns in SETS[pre].values())), "이름표": "A1", "잡": n + "__A1_opt", "파일_sha256": hashlib.sha256(t.encode()).hexdigest()}
    json.dump({"종": ix}, open(os.path.join(d, "INDEX.json"), "w", encoding="utf-8"), ensure_ascii=False)


def show(r):
    if "토막" not in r:
        return ["→ " + r["말"]] + ["  " + x for x in r["까닭"]] + ["  (값은 다 모인 뒤에 한꺼번에 낸다)"]
    f = lambda x: "     —" if x is None else f"{x:+6.2f}"; low = r["표지"][Q.LOWER]; L = ["접촉의 에너지 (eV · 음수 = 닿은 쪽이 낮다 · 괄호 = 복합체의 전하)  ΔE     ΔG   ΔE[Zn 1.39 Å] 혼성 ΔE  기체 ΔE*  D4 몫  폭 W (복합체 · 토막)   I–I (Å) · 각 · 닿은 원자 (Å)"]
    for x in r["토막"]:
        b, i = x["결합"], x["결합"].get("요오드") or {}; lab = f"{X[x['X']]['ko']} · {PIECE[x['토막']][3]} ({x['전하']:+d})"
        L.append(f"  {lab:<28s} " + ("" if "없음" in b else "  ".join(f(b[k]) for k in K) + f"   {b['폭']:.3f} ({' · '.join(format(w, '.3f') for w in b['폭들'])})   " + "/".join(f"{d:.2f}" for d in i.get("I–I_Å", [])) + (f" · {i['I–I–I_°']:.0f}°" if "I–I–I_°" in i else "") + " · " + " · ".join(f"{k} {d:.2f}" for k, d in i["닿은_원자_Å"].items())))
        L.append(f"      → {x['말']}" + (f" (문턱 {x['문턱']:.2f} eV)" if x["문턱"] else "") + (" — " + " · ".join(x["까닭"]) if x["까닭"] else "") + (f" · {Q.told(b['수'])}" if b.get("수") and x["말"] != NONE else "") + (f" · 요오드가 갈라진 것 {b['갈라진_것']} · 토막과 결합한 것 {b['반응한_것']}" if b.get("갈라진_것") or b.get("반응한_것") else " · 요오드가 갈라진 것 미측정" if b.get("수") and b.get("갈라진_것") is None else ""))
        L += [f"      · {y}" for y in x["함께_적는_말"]] + [f"      ⚑ {n} — {Q.LOWER}" for n in x["표지"]]
    L += ["  * 기체 칸은 물속에서 이완한 구조의 단일점이다 — 문헌의 용매 없는 값과 눈금을 볼 때만 쓴다", "", "토막 짝 (같은 요오드종 · 앞 − 뒤)"]
    L += [f"  {X[x['X']]['ko']}: {PIECE[x['앞']][3]} ↔ {PIECE[x['뒤']][3]}: " + (f"ΔΔE {x['차']['E']:+.3f} eV (문턱 {x['문턱']:.2f}) → " if x["차"] else "") + x["말"] + (" (" + " · ".join(x["까닭"]) + ")" if x["까닭"] else "") + "".join(" · " + y for y in x["함께_적는_말"]) + "  ⚑" * bool(x["표지"]) for x in r["짝"]]
    t, d = r["기준"], r["사슬_둘"]
    L += ["", "I₂ + I⁻ → I₃⁻: " + ("값이 없다 — 견주지 않는다" if t is None else f"{t['ΔG']:+.2f} eV · 잰 값 {t['잰_값']:+.2f} eV → 같은 토막에서 I₂ 와 I₃⁻ 를 견줘도 {'된다' if t['된다'] else '안 된다'}")]
    L += [f"⚠ {PIECE[n][3]}: SMD18 로 다시 낸 값이 SMD 와 {x:+.4f} eV 다르다 — SMD18 의 값을 썼다" for n, x in r["SMD18_차_eV"].items() if abs(x) > 0.001]
    L += [f"  G 가 똑같은 다른 구조 — {n}: {' · '.join(q for *_, q in x)}" for n, x in r["G 가 똑같은 다른 구조"].items()]
    L += ["산 사슬 둘이 I₃⁻ 를 감싸는 시작 구조 하나 (판정하지 않는다 · 사슬끼리의 수소 결합이 섞인다): " + (d["까닭"] or " · ".join(f"{k} {f(x).strip()}" for k, x in d.items() if k != "까닭"))]
    return L + [f"  ⚑ {Q.LOWER} — {n}: {x}" for n, x in low.items()] + ["→ " + r["말"]] + ["  ⛔ '밀려난다 · 밀어낸다' · 막을 지나는 양 · '셔틀을 막는다' 로 쓰지 않는다 · 문헌의 흡착 에너지와 한 축에 놓지 않는다"]


# ── selftest ────────────────────────────────────────────────────────────────
def selftest():
    import contextlib
    import copy
    import io
    import json
    import shutil
    import tempfile
    ok = bad = 0

    def chk(c, m):
        nonlocal ok, bad
        print(("  ⭕ " if c else "  ⛔ ") + m)
        ok, bad = ok + bool(c), bad + (not c)

    def refuses(f, word="", exc=(Refuse, Q.Refuse)):
        try:
            f()
        except exc as x:
            return word in str(x)
        return False
    near, IN = lambda x, y, t=1e-9: x is not None and abs(x - y) < t, os.path.join(P.REPO, "db/inputs"); mix = lambda a, b, c, d: {"본_것": a + b + c + d, "남은_것": a, "떨어진_것": b, "다른_꼴": c, "실패": d}

    def rec(n, E=-1.0, G=-0.9, w=0.02, why=(), same=None, rank=(1, 2), fail=(), lack=(), **x):
        """만든 판독 한 줄 — 훑은 종이면 두 고르기 · 묶음마다 하나 (A1 · B1). w = 훑기 폭 (None 이면 묶음 B 가 비었다) · why = 구조마다의 버린 까닭 (E 가 None 일 때) · same = G 가 똑같은 다른 구조의 E · fail = 못 낸 덧잡 · lack = 기록조차 없는 덧잡 · x = 덧잡의 값."""
        s = spec(n); a = None if E is None else {"이름표": "A1" if s["mode"] == "both" and n not in X else "R1", "잡": "fq" if s["mode"] == "both" else None, "E": E, "G": G}
        if a and n not in PIECE and n != "iodide":
            a["요오드"] = {"I–I_Å": [2.9, 2.9], **({"닿은_원자_Å": {"O": 3.6}} if n not in X else {})}
        r = {"종": n, "남은_잡": [], "답": a, "고른_것": {}, "민_것": {}, "버린_것": {f"opt A{i + 1}": y for i, y in enumerate(why)}, "값": {}, "덧잡": {k: {"됨": k not in fail, "E": None if k in fail else x.get(k, -299.0 if n == "iodide" else E), "까닭": "SCF 미수렴" if k in fail else ""} for k in s["extra"] if k not in lack} if a else {}}
        if s["mode"] == "both" and n not in X:
            see = [f"A{i + 1}" for i in range(len(why))] if E is None else ["A1"]; more = ["A2"] * (same is not None); low = {"A": None if E is None else G, "B": None if E is None or w is None else G + w / EV}
            r["값"] = {} if E is None else {"A1": {"잡": "fq", "E": E, "G": G}, **{k: {"잡": "fq", "E": same, "G": G} for k in more}, **({"B1": {"잡": "fq", "E": E, "G": low["B"]}} if w is not None else {})}
            r["고른_것"] = {k: {"이완": {"A": see + more, "B": ["B1"] * (E is not None and w is not None)}, "진동": {"A": (["A1"] + more) * (E is not None), "B": ["B1"] * (E is not None and w is not None)}, "묶음의_최저_G": dict(low), "최저_G": low["A"], "훑기_폭_eV": w if E is not None else None} for k in ("줄임", "카드")}
            r["단일점_최저의_xTB_순위"] = dict(zip("AB", rank)); r["남은_구조"] = {k: k for k in r["값"]}
        return r
    # ① 이름 · 고정 칸
    want = {"i3_pvdf": ("I3L", -1, 26, "i3"), "i2_pvdf": ("I3L", 0, 25, "i2"), "i2_paa3rr_m": ("I3L", -1, 33, "i2"), "i3_paa3rr_m": ("I3L", -2, 34, "i3"), "i3_zn_paa3rr_m": ("ZnL", 0, 50, "w5o0_O1_i3"), "i2_zn_paa3rr_m": ("ZnL", 1, 49, "w5o0_O1_i2"), "i2_cell": ("I3L", 0, 53, "i2"), "i3_2paa3rr_h": ("I3L", -1, 67, "i3_x2")}
    chk(all((x["kind"], x["q"], x["n"], x["main"]) == w for n, w in want.items() for x in [parse(n)]), "이름: 갈래 · 전하 · 원자 수 · 주 꼴")
    chk(all(refuses(lambda n=n: parse(n), exc=ValueError) for n in ("i3_pvdf_f", "i3_paa3rr_h_f", "i2_2paa3rr_h", "i3_2cell", "i5_cell", "paa3rr_h", "i3_paa3mm_h", "i3", "")), "⛔음성: 모르는 이름을 거부")
    every = [n for v in SETS.values() for ns in v.values() for n in ns]; card = {f"{x}_{p}" for x in X for p in PIECE}
    chk(len(every) == len(set(every)) and card | {"i3_2paa3rr_h"} == {n for n in every if NAME.fullmatch(n)} and set(PIECE) | set(X) | {"iodide"} == {n for n in every if not NAME.fullmatch(n)}, "종 목록: 카드의 토막 × 두 요오드종이 다 있고 겹치지 않는다 · 사슬 둘 하나")
    chk(all(count(n) == S.n_atoms(S.parse_name(n)) and spec(n)["q"] == S.parse_name(n)["q"] for n in ("paa3rr_h", "paa3rr_m", "zn_paa3rr_m", *STEP2)) and all(B.LIG[n][:2] == PIECE[n][:2] for n in ("pvdf", "cell")), "이름: 원자 수 · 전하가 앞 단계 도구의 것과 같다")
    chk(spec("i3_zn_paa3rr_m")["extra"] == ["rz", "hy", "gs"] and spec("i3_zn_paa3rr_m")["K"] == 600 and spec("i2_zn_paa3rr_m")["K"] == 480 and spec("i3_cell")["K"] == 240 and spec("i2_cell")["K"] == 120 and spec("zn_paa3rr_m")["extra"] == ["s8", "rz", "hy", "gs"] and spec("cell")["env"] == "smd" and spec("i3_paa3rr_m")["mode"] == "given" and spec("i3_2paa3rr_h")["mode"] == "ref" and spec("i3")["mode"] == "both", "고정 칸: 시작 수는 개정 1 · Zn 이 있으면 반지름 잡 · 요오드가 없는 토막은 SMD18 로 다시")
    chk(of("x/zn_step6a_2027_01_01") == ("zn_step6a", [n for v in SETS["zn_step6a"].values() for n in v]) and all(refuses(lambda n=n: of(n)) for n in ("zn_step6a", "zn_step6_2027_01_01", "zn_step3b_2026_12_30", "zn_step6b_2027_1_1")), "⛔음성: 세트 이름은 앞 이름 + 날짜일 때만")
    chk(all(GAP[k] == S.CONTACT[k] for k in S.CONTACT) and (SAME, MIXED, DELTA) == tuple(float(x) for x in re.search(r"SAME, MIXED, DELTA = ([\d.]+), ([\d.]+), ([\d.]+)", open(os.path.join(HERE, "zn_rank.py"), encoding="utf-8").read()).groups()) and re.search(rf'\nKIND(?:, SCHEMA)? = "{re.escape(RANKED)}"', open(os.path.join(HERE, "zn_rank.py"), encoding="utf-8").read()) and near(TRI, -8.617333262e-5 * 298.15 * math.log(698), 1e-4), "수: 닿는 거리는 2 단계의 것 · 문턱 셋과 받는 기록의 이름은 3 단계의 것 · 잰 값은 −RT ln 698")
    # ② 꼴
    raw = lambda n: T.read_xyz(os.path.join(IN, "zn_binder_cluster_2026_12_23", "starts", n + ".xyz")); hept, pv, cell = raw("paa3_coo_rr"), raw("pvdf3"), raw("cellobiose_me2")
    bar = lambda n, c, u, d=2.9: [("I", add(c, mul(u, (i - (n - 1) / 2) * d))) for i in range(n)]
    f1 = next(p for e, p in pv if e == "F"); cen = [sum(p[c] for _, p in pv) / len(pv) for c in range(3)]; out_ = unit(sub(f1, cen)); side = T.perp(out_, [0.3, 1.0, 0.2])
    a, h1 = pv + bar(3, add(f1, mul(out_, 3.4)), side), max((p for e, p in pv if e == "H"), key=lambda p: dist(p, cen)); b_ = pv + bar(2, add(h1, mul(unit(sub(h1, cen)), 3.0)), T.perp(unit(sub(h1, cen)), [0.3, 1.0, 0.2]), 2.7)
    ta, tb = facts(a)["닿은_원자_Å"], facts(b_)["닿은_원자_Å"]; chk(shape(a) == "i3" and shape(b_) == "i2" and list(ta)[0] == "F" and near(ta["F"], min(dist(p, q) for e, p in pv if e == "F" for f, q in a if f == "I"), 0.006) and list(tb)[0] == "H (C–H)" and shape(pv) == "free" and shape(bar(3, [0, 0, 0], [1.0, 0, 0])) == "i3" and shape(bar(2, [0, 0, 0], [1.0, 0, 0], 2.7)) == "i2", "꼴 · 닿은 원자: PVDF 의 F 쪽과 CH₂ 쪽은 닿은 원자로 갈린다 · 홀로인 요오드종")
    o2 = unit(sub(h1, cen)); at_ = lambda d: pv + bar(3, add(h1, mul(o2, d)), T.perp(o2, [0.3, 1.0, 0.2])); chk(shape(at_(5.01)) == "i3_away" and shape(at_(4.99)) == "i3", "⛔음성: 5.0 Å 밖이면 떨어진 것")
    chk(shape(pv + bar(3, add(f1, mul(out_, 3.6)), side, 3.41)).startswith("✗") and not shape(pv + bar(3, add(f1, mul(out_, 3.6)), side, 3.39)).startswith("✗") and shape(pv + bar(2, add(f1, mul(out_, 3.6)), side, 3.5)).startswith("✗") and shape(pv + bar(3, add(f1, mul(out_, 3.6)), side)[:1]).startswith("✗") and shape(pv + [("I", add(at_(3.6)[-1][1], mul(o2, d))) for d in (0.0, 2.8, 6.4)]).startswith("✗"), "⛔음성: I–I 가 3.40 Å 보다 길거나 요오드가 하나뿐이면 갈라진 것")
    g_ = facts(pv + [("I", [30.0, 0, 0]), ("I", [32.9, 0, 0]), ("I", [35.4, 1.5, 0])]); chk(g_["I–I_Å"] == [2.9, 2.915] and near(g_["I–I–I_°"], 149.0, 0.1) and "I–I–I_°" not in facts(b_) and "닿은_원자_Å" not in facts(bar(2, [0, 0, 0], [1.0, 0, 0], 2.7)), "표의 칸: I–I 길이 · 가운데 원자에서 잰 각")
    o_ = [0.0, 0.0, 0.0]; chk(touch([("I", o_)], [("F", [3.5, 0, 0]), ("H", [0, 3.4, 0]), ("C", [0, 0, 4.3]), ("H", [0, -2.7, 0]), ("O", [0, -3.66, 0])]) == [("F", 3.5), ("OH", 2.7), ("O", 3.66), ("H", 3.4)], "닿은 원자: 갈래마다 하나 · 막 닿는 거리에서 잰 빡빡함의 차례 · O 에 붙은 H 는 따로 · 0.5 Å 넘게 뜬 것은 뺀다")
    by_ = lambda e, d: shape([(e, [0.0, 0.0, 0.0]), ("F", [0.0, 0.0, -9.0])] + bar(2, [d + 1.35, 0.0, 0.0], [1.0, 0, 0], 2.7)); chk([[by_(e, r + s) for s in (-0.01, 0.01)] for e, r in REACT.items()] == [[JOINED, "i2"]] * 4 and REACT == {"C": 2.60, "O": 2.15, "H": 2.00, "F": 2.30} and B.state_of("I3L", a, a) == "i3", "⛔음성: 요오드가 토막의 C · O · H · F 와 공유 결합 거리에 있으면 접촉이 아니라 반응한 것이다")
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
        W = tempfile.mkdtemp(prefix="zn_iod_t_"); led0, env0 = Z.LEDGER, {k: os.environ.get(k) for k in ("PATH", "FAKE_ORCA_PLAN", "FAKE_ORCA_E", "FAKE_ORCA_LOG", "FAKE_ORCA_CYCLES", "ZN_ORCA_TEST_HOST")}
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
            # ⑦ 앞 단계에서 받기 — 사슬 길이의 확정 기록 (만든 것) 과 그 판독이 남긴 구조
            CH = {"말": FIXED + " — …", "고른_구조": {n: {"고른_세트": "s", "봉인": "x", "이름표": "A2", "잡": "fq", "E": -5.0, "G": -4.9} for n in CHAINED}, "표_eV": {f"사슬 3 {C.STATE[s]}": {"폭": {"토막": 0.02, "Zn": 0.03, "I3": 0.04}} for s in "hm"}, "센_수": {n: mix(7, 2, 0, 0) for n in STEP2}, "표지": {Q.LOWER: {"i3_paa3rr_m": "앞의 표지", "zn_paa1_h": "딴 종"}}}; TH = {n: {"고른_세트": "zn_step3", "이름표": "B1", "잡": "fq", "E": -7.0, "G": -6.9, "구조_sha256": n * 3} for n in THIRD}
            stay = {n: turn(hept, 1) if n == "paa3rr_m" else piece(n, 7, random.Random(2)) if n in PIECE else place(parse(n), 11) for n in CHAINED}
            K_, idx = os.path.join(W, "kept"), {}; os.makedirs(K_)
            for n, at in stay.items():
                b = xyz_text(at, n).encode(); open(os.path.join(K_, n + ".xyz"), "wb").write(b); idx[n] = {"파일": n + ".xyz", "세트": "s", "이름표": "A2", "잡": f"{n}__A2_opt", "파일_sha256": hashlib.sha256(b).hexdigest()}
            P.dump(os.path.join(K_, "INDEX.json"), {"종": idx}); take = kept(K_, CH); a_, u_ = take("i3_paa3rr_m")
            chk(len(a_) == 34 and shape(a_) == "i3" and {k: u_[k] for k in ("E", "G", "폭", "값")} == {"E": -5.0, "G": -4.9, "폭": 0.04, "값": "s · i3_paa3rr_m__A2_opt"} and take("paa3rr_h")[1]["폭"] == 0.02 and take("zn_paa3rr_m")[1]["폭"] == 0.03, "받기: 사슬 길이의 기록이 고른 구조와 값 · 폭은 그 기록이 종마다 적은 것")
            for w_ in ("사슬 4 를 더한다 — …", "아직 — …"):
                chk(refuses(lambda: kept(K_, {**CH, "말": w_}), FIXED), f"⛔음성: 2 단계의 말이 '{w_[:6]}…' 이면 짓지 않는다")
            other = lambda **k_: {**CH, "고른_구조": {**CH["고른_구조"], "paa3rr_h": {**CH["고른_구조"]["paa3rr_h"], **k_}}}
            chk(all(refuses(lambda: kept(K_, other(**k_))("paa3rr_h"), "고른 것이 아니다") for k_ in ({"이름표": "B1"}, {"잡": "pf"}, {"고른_세트": "t"})), "⛔음성: 남겨 둔 구조가 판독이 고른 것과 이름표 · 잡 · 세트 가운데 하나라도 다르면 거부 (규칙 4)")
            fell = {**CH, "고른_구조": {n: x for n, x in CH["고른_구조"].items() if n != "i3_paa3rr_m"}, "센_수": {**CH["센_수"], "i3_paa3rr_m": mix(0, 9, 0, 0)}}; chk(refuses(lambda: kept(K_, fell)("i3_paa3rr_m"), "고른 것이 아니다") and received(fell)["i3_paa3rr_m"] == none(mix(0, 9, 0, 0)), "⛔음성: 판독에서는 떨어진 종인데 구조가 남아 있으면 거부")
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
            r_ = os.path.join(W, "zn_step6a_2027_01_02"); idx["i3_paa3rr_m"] = {"없음": "I₃⁻ 가 붙어 있지 않았다"}; P.dump(os.path.join(K_, "INDEX.json"), {"종": idx}); s2 = build(r_, [D2], kept(K_, fell))[0]
            chk("i3_paa3rr_m" not in {s["name"] for s in s2} and P.load(os.path.join(r_, "FUNNEL.json"))["없는_종"] == {"i3_paa3rr_m": "I₃⁻ 가 붙어 있지 않았다"}, "세트: 2 단계에서 I₃⁻ 가 떨어진 종은 없는 종으로 적고 나머지로 짓는다"); idx["i3_paa3rr_m"] = {"파일": "i3_paa3rr_m.xyz", "세트": "s", "이름표": "A2", "잡": "i3_paa3rr_m__A2_opt", "파일_sha256": Q.sha(os.path.join(K_, "i3_paa3rr_m.xyz"))}; P.dump(os.path.join(K_, "INDEX.json"), {"종": idx})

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
            caught = {k: twist(f) for k, f in no.items()}; caught["묶음 하나를 통째로"] = twist(lambda d, s, t: (s["i2_paa3rr_h"].update(tags=[x for x in s["i2_paa3rr_h"]["tags"] if x["batch"] == "A"]), [os.remove(os.path.join(t, "starts", f"i2_paa3rr_h__B{i}.xyz")) for i in (1, 2)])); chk(all(caught.values()) and not twist(lambda d, s, t: None), "⛔음성: 세트의 기록이나 구조를 하나라도 바꾸면 봉인을 다시 해도 거부한다" + "".join(f" · 안 걸림 {k}" for k, x in caught.items() if not x))
            P.dump(os.path.join(W, "m.json"), 1); t_ = os.path.join(W, "x", os.path.basename(root)); open(os.path.join(t_, "starts", "i2__R1.xyz"), "a").write("\n"); chk(refuses(lambda: check(t_), "바뀌었다") and refuses(lambda: build(root, [D2], take), "이미"), "⛔음성: 봉인된 파일이 바뀌었으면 거부 · 봉인된 세트를 다시 짓지 않는다")
            found("i2_paa3rr_h", 2, K=60); chk(refuses(lambda: build(os.path.join(W, "zn_step6a_2027_01_03"), [D2], take), "시작 수"), "⛔음성: 훑기의 시작 수가 규칙과 다르면 짓지 않는다")
            found("i2_paa3rr_h", 2, mean="xTB 순위 — g-xTB 기체 + GFN2-xTB 의 CPCM-X 물"); chk(refuses(lambda: build(os.path.join(W, "zn_step6a_2027_01_05"), [D2], take), "점수"), "⛔음성: 앞 훑기의 점수로 고른 것이면 짓지 않는다")
            found("i2_paa3rr_h", 2); f_ = os.path.join(D2, "i2_paa3rr_h", P.load(os.path.join(D2, "i2_paa3rr_h", "SEARCH.json"))["고른_것"][0]["file"]); open(f_, "a").write("\n"); chk(refuses(lambda: build(os.path.join(W, "zn_step6a_2027_01_04"), [D2], take), "지문"), "⛔음성: 훑기의 구조가 기록의 지문과 다르면 짓지 않는다")
            orca = Z.fake_install(os.path.join(W, "fake")); os.environ.update(PATH=os.path.join(W, "fake", "bin") + os.pathsep + os.environ["PATH"], ZN_ORCA_TEST_HOST="cores=10,load=1.0,mem=40000,disk=100", FAKE_ORCA_CYCLES="1", FAKE_ORCA_LOG=log, FAKE_ORCA_E="", FAKE_ORCA_PLAN="")
            w = os.path.join(W, "w")

            def cli(*a, plan=""):
                av, b = sys.argv, io.StringIO(); sys.argv = ["zn_iodine.py", *a]; os.environ["FAKE_ORCA_PLAN"] = plan
                try:
                    with contextlib.redirect_stdout(b), contextlib.redirect_stderr(b):
                        return main(), b.getvalue()
                except SystemExit as x:
                    return x.code, b.getvalue()
                finally:
                    sys.argv = av
            ran = lambda: [x.split()[0] for x in open(log).read().split("\n")[:-1]] if os.path.exists(log) else []; gone4 = [f"i2_paa3rr_m__{c}{i}" for c in "AB" for i in (1, 2)]
            os.environ["FAKE_ORCA_E"] = ",".join(f"{n}__R1_fq={P.load(os.path.join(P.REPO, os.path.dirname(f), 'receipt.json'))['summary']['E']:.12f}" for n, f in (("i2", RAW_I2), ("i3", RAW_I3)))      # 홀로인 요오드종은 앞 단계와 같은 값으로
            rc = cli("run", root, "--work", w, "--orca", orca, plan=",".join([f"i3_zn_paa3rr_m__{c}{i}_rz=noradius" for c in "AB" for i in (1, 2)] + [f"{n}_opt=iaway" for n in gone4])); c = ran(); of_ = lambda n: [x.split("__")[1] for x in c if x.startswith(n + "__")]
            if rc[0] or not c:
                print(rc[1][-1500:])
            chk(rc[0] == 0 and of_("i3") == ["R1_sp", "R1_opt", "R1_fq", "R1_hy", "R1_gs"] and of_("iodide") == ["R1_ws", "R1_hy", "R1_gs"] and of_("paa3rr_h") == ["R1_s8", "R1_hy", "R1_gs"] and of_("zn_paa3rr_m") == ["R1_s8", "R1_rz", "R1_hy", "R1_gs"] and of_("i3_paa3rr_h") == ["R1_hy", "R1_gs"] and of_("i3_2paa3rr_h") == ["R1_opt", "R1_gs"] and [x.split("_")[1] for x in of_("i3_zn_paa3rr_m")][-3:] == ["rz", "hy", "gs"], "끝까지: 홀로인 요오드는 이완 · 진동까지 · 받은 종은 덧잡만 · 사슬 둘은 이완 하나 · 훑은 종은 다 돈 뒤 덧잡")
            inp = lambda n: open(os.path.join(w, n, n + ".inp")).read(); rz = next(x for x in c if x.startswith("i3_zn_paa3rr_m__") and x.endswith("_rz"))
            chk("SMD(WATER) SMD18" in inp("i3_paa3rr_h__R1_hy") and "* xyz -1 1\n" in inp("i3_paa3rr_h__R1_hy") and "SMD18" in inp("paa3rr_h__R1_s8") and "SMD18" not in inp("paa3rr_h__R1_hy") and "SMD" not in inp("i3_paa3rr_h__R1_gs") and " SMD18\n" in inp(rz) and "%cpcm radius[30] 1.39 end\n* xyz 0 1\n" in inp(rz) and "radius" not in inp(rz.replace("_rz", "_hy")) and "%cpcm radius[30] 1.39 end" in inp("zn_paa3rr_m__R1_rz") and "SMD18" not in inp("zn_paa3rr_m__R1_rz"), "입력: 요오드가 든 종은 SMD18 · 토막은 SMD 와 SMD18 둘 다 · 기체 칸에는 용매가 없다 · 반지름 잡에만 1.39")
            n0 = len(c); rc = cli("run", root, "--work", w, "--orca", orca); chk(rc[0] == 0 and len(ran()) == n0, "다시 부르면 끝난 잡을 또 하지 않는다")
            s_ = cli("status", root, "--work", w)[1]; chk("6 단계" in s_ and "13/13 끝" in s_ and "SMD18 로 다시 3" in s_ and "Zn 반지름 1.39 Å 3 (안 됨 1)" in s_ and "접촉이 유리한지" in s_ and "밀려" not in s_, "감시: 이 단계의 말 · 덧잡의 수 · 못 낸 잡")
            # 두 세트를 읽는다 — 6a 는 가짜 ORCA 의 출력 그대로, 6b 는 만든 판독으로
            rb = os.path.join(W, "zn_step6b_2027_01_01"); six = of(rb)[1]; os.makedirs(rb); val3 = {n: {"E": -7.0, "G": -6.9, "폭": 0.01} for n in THIRD}; P.dump(os.path.join(rb, "FUNNEL.json"), {"없는_종": {}, "species": [{"name": n, **spec(n), "받은_값": {**val3[n], "값": f"zn_step3 · {n}__B1_opt", "구조_sha256": n * 3} if n in THIRD else None} for n in six]})
            RP = os.path.join(W, "repo"); mine, base2 = [os.path.basename(x) for x in (root, rb)], "zn_step2a_2026_12_24"      # 만든 저장소 — 세트의 봉인만 있다
            for n in (*mine, base2):
                os.makedirs(os.path.join(RP, "db/inputs", n)); open(os.path.join(RP, "db/inputs", n, "SHA256SUMS"), "wb").write(open(os.path.join(root if n == mine[0] else os.path.join(IN, n), "SHA256SUMS"), "rb").read() if n != mine[1] else b"6b")
            fc, f3, fs, fj = (os.path.join(W, x) for x in ("ch.json", "st3.json", "sh.json", STARTS + "2099_01_01.json")); one2 = {base2: Q.seal_of(base2, RP)}; ST = {"값_Eh": val3, "고른_구조": TH, "G 가 똑같은 다른 구조": {}, "표지": {Q.LOWER: {"pvdf": "3 단계의 표지", "cell_w5": "딴 종"}}}; P.dump(fc, Q.close(CH, C.KIND, one2)); P.dump(f3, Q.close(ST, RANKED, one2, [fc]))
            SH = lambda miss=(), **k_: {"schema": "zn_shortlist/v1", "앞선_절반": Q.HALF, "문턱_eV": Q.LIMIT, "세트": {s: [{"종": n, "합쳐서": k_.get(n, 0.0), "표시": Q.LOWER if n in k_ else ""} for n in of(s)[1] if NAME.fullmatch(n) and spec(n)["mode"] == "both" and n not in miss] for s in mine}}; P.dump(fs, SH(i2_cell=0.07))
            world = lambda **k_: [k_.get(n) or rec(n, val3[n]["E"] if n in THIRD else -7.3 + (-10.0 if n[1] == "3" else -9.0), val3[n]["G"] if n in THIRD else -7.0 + (-9.9 if n[1] == "3" else -8.9)) for n in six]; give = [world()]; frd = F.read
            for n in six:                                                  # 6b 가 고른 구조의 끝 파일
                if spec(n)["mode"] == "both":
                    os.makedirs(os.path.join(W, n + "__A1_opt")); open(os.path.join(W, n + "__A1_opt", n + "__A1_opt_final.xyz"), "w").write(n)

            def go(*x, real=True):
                """명령줄 그대로 → (끝난 코드, 화면). 6b 는 give 의 만든 판독이다. real = False 면 6a 도 읽지 않고 give 의 앞 것을 쓴다."""
                keep_f, keep_a = F.read, Q.accept; F.read = lambda r_, w_: (give[0], Q.seal_of(mine[1], RP)) if "6b" in os.path.basename(r_) else frd(r_, w_) if real else (give[1], Q.seal_of(mine[0], RP)); Q.accept = lambda f_, k_, *r_: keep_a(f_, k_, RP)
                try:
                    return cli(*x)
                finally:
                    F.read, Q.accept = keep_f, keep_a
            CMD = ["read", f"{root}={w}", f"{rb}={W}", "--chain", fc, "--step3", f3, "--shortlist", fs, "--json", fj]; rd = go(*CMD); J = P.load(fj) if rd[0] == 0 else {"종": [], "토막": [], "확정": {"세트": {}}}; V = {r["종"]: r for r in J["종"]}; L_ = {(x["X"], x["토막"]): x for x in J["토막"]}
            chk(rd[0] == 0 and Q.accept(fj, KIND, RP) == J and set(J["확정"]["세트"]) == {*mine, base2} and set(J["확정"]["받은_판독"]) == {os.path.basename(x) for x in (fc, f3, fs)} and J["봉인"] == {n: Q.seal_of(n, RP) for n in mine} and len(V) == 19 and "→ I₃⁻: " in rd[1], "판독: 두 세트를 한꺼번에 읽어 확정 기록 하나를 남긴다 — 세트의 봉인과 받은 판독 셋의 지문" + ("" if rd[0] == 0 else rd[1][-700:]))
            chk(V["i3_2paa3rr_h"]["답"]["G"] is None and V["i3_2paa3rr_h"]["답"]["요오드"]["I–I_Å"] == [2.93, 2.93] and near(V["i3"]["덧잡"]["gs"]["D4"], -9e-5) and near(V["i2_paa3rr_h"]["덧잡"]["gs"]["D4"], -1e-5 * 34 ** 2) and not V["i3_zn_paa3rr_m"]["덧잡"]["rz"]["됨"] and J["사슬_둘"]["까닭"] is None and J["사슬_둘"]["둘이_감쌀_때 (2 L + I₃⁻)"] is not None and all(abs(x) < 1e-6 for x in J["앞_단계와의_차_eV"].values()), "판독: 고른 구조의 요오드 모양 · 분산 에너지 · 못 낸 까닭")
            g6 = J["고른_구조"]; tag_ = V["i2_paa3rr_h"]["답"]["이름표"]; chk(J["schema"] == SCHEMA and g6["i2_paa3rr_h"]["고른_세트"] == mine[0] and g6["i2_paa3rr_h"]["구조_sha256"] == Q.sha(os.path.join(w, f"i2_paa3rr_h__{tag_}_opt", f"i2_paa3rr_h__{tag_}_opt_final.xyz")) and {k: g6["paa3rr_h"][k] for k in ("고른_세트", "이름표", "잡", "E")} == {"고른_세트": "s", "이름표": "A2", "잡": "fq", "E": -5.0} and g6["pvdf"]["고른_세트"] == "zn_step3" and g6["i3_cell"]["고른_세트"] == mine[1] and g6["i3_2paa3rr_h"]["이름표"] == "R1" and "i2_paa3rr_m" not in g6 and "iodide" not in g6, "판독: 종마다 고른 구조의 세트 · 이름표 · 끝 파일의 지문을 적는다 (제 것 · 받은 것) · 떨어진 종은 안 적는다")
            chk(L_["i3", "paa3rr_h"]["결합"]["수"] == mix(7, 2, 0, 0) and L_["i3", "paa3rr_h"]["결합"]["갈라진_것"] is None and L_["i2", "paa3rr_h"]["결합"]["갈라진_것"] == 0 and "미측정" in rd[1], "판독: 2 단계에서 받은 I₃⁻ 둘은 거기서 센 수를 쓰고, 갈라진 것의 수는 모르므로 '미측정' 이다 (0 이 아니다)")
            no_ = L_["i2", "paa3rr_m"], L_["i3", "zn_paa3rr_m"]; chk(no_[0]["말"] == NONE and no_[0]["결합"]["수"] == mix(0, 4, 0, 0) and "떨어진 것 4" in no_[0]["까닭"][0] and no_[1]["말"] == HOLD and "Zn 반지름 1.39 Å" in no_[1]["까닭"][0] and {x["말"] for k, x in L_.items() if k not in (("i2", "paa3rr_m"), ("i3", "zn_paa3rr_m"))} <= {GOOD, BAD, EVEN} and [p["말"] for p in J["짝"] if p["X"] == "i2" and "paa3rr_m" in (p["앞"], p["뒤"])] == [SKIP] * 4 and [p["말"] for p in J["짝"] if p["X"] == "i3" and "zn_paa3rr_m" in (p["앞"], p["뒤"])] == [HOLD] * 4, "판독: 다 떨어진 종은 센 수와 함께 '찾지 못했다' · 확인 단일점을 못 낸 종은 그 줄과 짝만 보류다")
            chk(J["표지"][Q.LOWER].keys() == {"i3_paa3rr_m", "pvdf", "i2_paa3rr_h", "i2_cell"} and L_["i3", "paa3rr_m"]["표지"] == ["i3_paa3rr_m"] and L_["i2", "pvdf"]["표지"] == ["pvdf"] and "0.070 eV 를 놓쳤을" in J["표지"][Q.LOWER]["i2_cell"] and "0.077 eV" in J["표지"][Q.LOWER]["i2_paa3rr_h"] and near(L_["i3", "paa3rr_h"]["결합"]["폭"], math.hypot(0.04, 0.02)) and near(L_["i3", "cell"]["결합"]["폭"], math.hypot(0.02, 0.01)), "판독: 표지는 앞 단계 · 시작의 확인 · 점수를 고를 때의 것을 다 모으고, 다른 종의 것은 안 옮긴다 · 받은 종의 폭은 앞 단계의 기록의 것")
            j_ = {"job": "i3_paa3rr_h__R1_hy", "env": "smd18", "start": "i3_paa3rr_h__R1_hy.xyz", "role": "note"}; keep_r = globals()["_read"]
            try:                                                           # 요오드의 용매 반지름 — 출력 글만 바꾼 폴더에서
                fr = os.path.join(W, "f"); os.makedirs(os.path.join(fr, "starts")); os.makedirs(os.path.join(fr, j_["job"])); shutil.copy(os.path.join(w, "_jobs", "starts", j_["start"]), os.path.join(fr, "starts")); o_ = open(os.path.join(w, j_["job"], j_["job"] + ".out"), encoding="utf-8").read()
                globals()["_read"] = lambda *a: {"ok": True, "why": [], "code": None}; put = lambda s: open(os.path.join(fr, j_["job"], j_["job"] + ".out"), "w", encoding="utf-8").write(s); res = []
                for s in (o_, o_.replace("2.7400 Ang", "1.9800 Ang"), re.sub(r" Radius for I  used.*\n", "", o_)):
                    put(s); res.append(read_job(fr, fr, j_))
                gate = read_job(fr, fr, {**j_, "role": "gate"}); chk(res[0]["ok"] and [r["code"] for r in res[1:]] == ["skip", "skip"] and gate["code"] == "solvent" and read_job(fr, fr, {**j_, "env": "gas"})["ok"], "⛔음성: 요오드 반지름이 SMD18 의 것이 아니거나 안 찍혔으면 그 잡을 쓰지 않는다")
            finally:
                globals()["_read"] = keep_r
            # 명령줄의 문
            n1 = os.path.join(W, "x"); shutil.rmtree(n1, ignore_errors=True); os.makedirs(n1); alt = lambda nm, d: (P.dump(os.path.join(W, nm), d), os.path.join(W, nm))[1]; use = lambda a_, b_: [b_ if x == a_ else x for x in CMD[:-1]] + [os.path.join(n1, STARTS + "z.json")]
            no = [go(*use(fc, alt("c4.json", Q.close({**CH, "말": "사슬 4 를 더한다 — …"}, C.KIND, one2)))), go(*use(fc, alt("c5.json", CH))), go(*use(f3, alt("s5.json", Q.close(ST, RANKED, one2, [])))), go(*use(f3, alt("s6.json", Q.close(ST, B.KIND, one2, [fc])))), go(*use(CMD[2], CMD[1])), go(*[x for x in CMD[:-2] if x not in ("--shortlist", fs)]), go(*use(CMD[1], root))]
            chk([x[0] for x in no] == [2] * 7 and "나온 것이 아니다" in no[0][1] and "확정 기록이 아니다" in no[1][1] and "나온 것이 아니다" in no[2][1] and "다른 판독" in no[3][1] and "두 번 줬다" in no[4][1] and "--shortlist" in no[5][1] + no[6][1] and not os.listdir(n1), f"⛔음성 명령줄: 다른 사슬 기록에서 나온 3 단계 · 확정 기록이 아닌 것 · 다른 판독 · 같은 세트 두 번 · 덜 준 것은 읽지 않는다 {[x[0] for x in no]}")
            P.dump(os.path.join(W, "ch6.json"), Q.close({**CH, "말": "사슬 4 를 더한다 — …"}, C.KIND, one2)); P.dump(os.path.join(W, "s7.json"), Q.close(ST, RANKED, one2, [os.path.join(W, "ch6.json")])); q7 = [{fc: os.path.join(W, "ch6.json"), f3: os.path.join(W, "s7.json")}.get(x, x) for x in CMD[:-2]]; r7 = go(*q7); chk(r7[0] == 2 and FIXED in r7[1], "⛔음성: 사슬 길이가 3 으로 굳은 기록이 아니면 읽지 않는다")
            kl = Q.ledger; Q.ledger = lambda *a_: (_ for _ in ()).throw(Q.Refuse("비준되지 않았다"))
            try:
                r8 = go(*CMD[:-2]); chk(r8[0] == 2 and "비준되지" in r8[1], "⛔음성: 읽는 규칙 (개정 10) 이 비준돼 있지 않으면 읽지 않는다")
            finally:
                Q.ledger = kl
            r9 = go(*use(fs, alt("sh9.json", SH(miss=("i3_cell",))))); chk(r9[0] == 3 and "훑기 폭" not in r9[1] and "가장 낮은 것" not in r9[1] and "══" not in r9[1], "⛔음성: 말할 수 없으면 종마다의 이름표 · 폭도 화면에 찍지 않는다 (규칙 1)")
            give.append([r for r in J["종"] if r["종"] not in six]); one6 = go(*(CMD[:2] + CMD[3:-1]), os.path.join(n1, STARTS + "z.json"), real=False); chk(one6[0] == 3 and "세트 둘이 다" in one6[1] and "zn_step6b_… 이 없다" in one6[1] and "eV" not in one6[1].split("→ 아직")[1] and not os.listdir(n1) and Q.accept(fj, KIND, RP), "⛔음성: 세트 하나만으로는 까닭만 낸다 — 값의 표도 파일도 없다 (다른 폴더의 확정 기록은 건드리지 않는다)")
            give[0] = world(i2_cell={**rec("i2_cell"), "남은_잡": ["A3 진동"]}); x2 = go(*CMD, real=False); chk(x2[0] == 3 and "안 끝난 종 1 개" in x2[1] and "못 쓰게 바꿨다" in x2[1] and refuses(lambda: Q.accept(fj, KIND, RP), "못 쓰게 된", Q.Refuse) and "ΔΔE" not in x2[1], "덜 끝난 자료로 다시 읽으면 값을 안 내고, 앞의 확정 기록을 못 쓰게 바꾼다 (규칙 2)")
            # 판독의 문 — 파일 없이
            A6 = give[1]; sp6 = P.load(os.path.join(root, "FUNNEL.json"))["species"]; spb = P.load(os.path.join(rb, "FUNNEL.json"))["species"]; swap = lambda recs, *new: [next((y for y in new if y["종"] == r["종"]), r) for r in recs]
            LOOK = given_files([root, rb]); RD = lambda a=None, b=None, short=None, sp=None, ch=CH, st=ST, gone=None: reading([(mine[0], a if a is not None else A6, gone or {}), (mine[1], b if b is not None else world(), {})], sp or sp6 + spb, ch, st, short or SH(), LOOK); hold_ = lambda w_, *a_, **k_: (lambda r_: set(r_) == {"말", "까닭"} and w_ in r_["말"] + " ".join(r_["까닭"]) and "값은 다 모인 뒤" in "\n".join(show(r_)))(RD(*a_, **k_)); got_ = lambda r_: {(x["X"], x["토막"]): x for x in r_["토막"]}
            chk(hold_("안 끝난 종", [r for r in A6 if r["종"] != "i2"]) and hold_("안 끝난 종", b=world()[:-1]) and hold_("두 배로", b=world(i2_pvdf=rec("i2_pvdf", w=0.06))) and hold_("--shortlist", short=SH(miss=("i3_cell",))) and hold_("--shortlist", short={**SH(), "schema": "x"}) and hold_("다른 기준", short={**SH(), "문턱_eV": 0.2}) and hold_("안 맞는다", short={**SH(), "세트": {s_: [{**x_, "합쳐서": 0.09} for x_ in y_] for s_, y_ in SH()["세트"].items()}}) and all(hold_("수가 아니다", b=world(i3_cell=rec("i3_cell", *q_))) for q_ in ((float("nan"),), (True,), (-1.0, float("inf")))), "⛔음성: 빠진 종 · 두 배로 늘릴 종 · 모자란 표지의 근거 · 수가 아닌 값이 하나라도 있으면 까닭만 낸다")
            wide_ = got_(RD(b=world(i3_pvdf=rec("i3_pvdf", -17.3, -16.9, w=0.09)))); chk("E" in wide_["i3", "pvdf"]["결합"] and near(wide_["i3", "pvdf"]["문턱"], max(0.10, math.hypot(0.09, 0.01))) and twice("i3_cell") and not twice("i3_zn_paa3rr_m") and not twice("i2_zn_paa3rr_m") and hold_("두 배로", swap(A6, rec("i3_zn_paa3rr_m", w=0.06))), "두 배로 늘리는 규칙: 씨앗까지 더해 벌써 두 배인 종은 넓은 폭을 그대로 쓰고, Zn 이 든 종은 한 번 늘린다")
            bad6 = lambda **k_: [{**s_, "받은_값": {**s_["받은_값"], **k_}} if s_["name"] == "paa3rr_h" else s_ for s_ in sp6 + spb]; chk(hold_("고른 것과 다르다", sp=bad6(G=-4.8)) and hold_("고른 것과 다르다", sp=bad6(값="s · paa3rr_h__B1_opt")) and hold_("고른 것과 다르다", sp=bad6(값="t · paa3rr_h__A2_opt")) and hold_("고른 것과 다르다", st={**ST, "값_Eh": {**val3, "cell": {**val3["cell"], "E": -7.1}}}) and hold_("받은 값이", sp=bad6(G=float("nan"))), "⛔음성: 세트가 받은 구조나 값이 앞 단계의 확정 기록이 고른 것과 다르면 멈춘다 (규칙 4)")
            bad7 = lambda **k_: [{**s_, "받은_값": {**s_["받은_값"], **k_}} if s_["name"] == "pvdf" else s_ for s_ in sp6 + spb]; th_ = lambda **k_: {**ST, "고른_구조": {**TH, "pvdf": {**TH["pvdf"], **k_}}}
            chk(hold_("받은 값이", sp=bad7(값="WRONG_SET · pvdf__B1_opt")) and hold_("받은 값이", sp=bad7(값="zn_step3 · pvdf__Z9_opt")) and hold_("받은 구조가", sp=bad7(구조_sha256="0")) and hold_("받은 구조가", st=th_(구조_sha256=None)) and hold_("받은 값이", st=th_(이름표="B2")) and hold_("고른 구조가 없다", st={**ST, "고른_구조": {"cell": TH["cell"]}}), "⛔음성: PVDF · 셀룰로스도 3 단계의 기록이 고른 세트 · 잡 · 구조의 지문과 하나라도 다르면 멈춘다 (규칙 4)")
            fk_ = os.path.join(K_, "zn_paa3rr_m.xyz"); b0_ = open(fk_, "rb").read(); open(fk_, "ab").write(b"\n"); c1_ = hold_("지문과 다르다"); open(fk_, "wb").write(b0_); fr_ = os.path.join(root, "starts", "zn_paa3rr_m__R1.xyz"); b1_, at_ = open(fr_).read(), read_xyz(fr_); open(fr_, "w").write(xyz_text([(e, add(p, [0.01 * (i == 3), 0, 0])) for i, (e, p) in enumerate(at_)], "x")); c2_ = hold_("받은 구조가"); open(fr_, "w").write(b1_)
            chk(c1_ and c2_ and "토막" in RD(), "⛔음성: 사슬 길이의 판독이 남긴 구조 파일이 바뀌었거나, 세트의 시작 구조가 그것과 좌표까지 같지 않으면 멈춘다")
            lost5 = [r for r in A6 if r["종"] != "i3_paa3rr_m"]; g5 = RD(lost5, sp=[s_ for s_ in sp6 + spb if s_["name"] != "i3_paa3rr_m"], ch=fell, gone={"i3_paa3rr_m": "x"}); chk(got_(g5)["i3", "paa3rr_m"]["말"] == NONE and got_(g5)["i3", "paa3rr_m"]["결합"]["수"] == mix(0, 9, 0, 0) and hold_("구조가 있다", lost5, sp=[s_ for s_ in sp6 + spb if s_["name"] != "i3_paa3rr_m"], gone={"i3_paa3rr_m": "x"}) and refuses(lambda: RD(gone={"i3_paa3rr_m": "x"}), "두 판독"), "판독: 앞 단계에서 다 떨어진 종은 그 기록의 센 수로 적는다 · ⛔음성: 앞 단계의 기록에 구조가 있거나 두 곳에 있으면 멈춘다")
            i3_ = next(r for r in A6 if r["종"] == "i3"); mv3 = lambda d_: swap(A6, {**i3_, "답": {**i3_["답"], "E": i3_["답"]["E"] + d_ / EV}}); chk(hold_("멈추고 사용자에게 묻는다", mv3(0.0012)) and hold_("+0.0012 eV 다르다", mv3(0.0012)) and got_(RD(mv3(-0.0009)))["i3", "pvdf"]["말"] != HOLD, "홀로인 요오드종이 앞 단계와 0.001 eV 넘게 다르면 멈추고 묻는다 — 확정 기록을 남기지 않는다 (등록 4 절)")
            tie_ = RD(b=world(i3_cell=rec("i3_cell", -17.3, -16.9, same=-17.2)), st={**ST, "G 가 똑같은 다른 구조": {"pvdf": [[-6.9, -6.8, "B7"]], "cell_w5": [[0, 1, "x"]]}}, ch={**CH, "고른_구조": {**CH["고른_구조"], "paa3rr_h": {**CH["고른_구조"]["paa3rr_h"], "G_가_똑같은_것": [{"이름표": "A2", "E": -5.0, "G": -4.9}, {"이름표": "B4", "E": -4.8, "G": -4.9}]}}}); chk(set(tie_["G 가 똑같은 다른 구조"]) == {"i3_cell", "pvdf", "paa3rr_h"} and tie_["G 가 똑같은 다른 구조"]["i3_cell"] == [[-16.9, -17.2, "A2"]] and all(x["말"] not in (GOOD, BAD) for k_, x in got_(tie_).items() if k_ == ("i3", "cell") or k_[1] in ("pvdf", "paa3rr_h")), "판독: G 가 똑같은 다른 구조는 제 것 · 사슬 길이의 것 · 3 단계의 것을 다 모으고, 그 종이 든 줄은 유리하다 · 불리하다를 말하지 않는다 (규칙 8)")
            no8 = lambda n: rec(n, fail=("hy",)) if n not in THIRD else rec(n, val3[n]["E"], val3[n]["G"], fail=("s8",)); chk(hold_("말할 수 있는 줄이 하나도 없다", swap(A6, *[{**r, "덧잡": {**r["덧잡"], "s8": {"됨": False, "E": None, "까닭": "x"}}} for r in A6 if r["종"] in PIECE]), world(**{n: no8(n) for n in THIRD})), "열 줄이 다 보류면 확정 기록을 남기지 않는다")
            # ⑨ 3 단계 세트가 고른 것 받기
            JD = P.load(fj); JD["확정"] = JD.get("확정") or JD["무효"]["앞의_확정"]; one9 = lambda doc=JD, ws=(w,), n="i2_paa3rr_h": picked({n: (doc, list(ws))})(n); at, u = one9(); j_ = f"i2_paa3rr_h__{tag_}_opt"; chk(len(at) == 34 and u["E"] == V["i2_paa3rr_h"]["답"]["E"] and u["폭"] == Q.spread(V["i2_paa3rr_h"]) and u["값"] == f"{mine[0]} · {j_}" and u["구조_sha256"] == Q.sha(os.path.join(w, j_, j_ + "_final.xyz")), "받기: 판독이 고른 세트 · 잡의 이완된 구조와 값 · 끝 파일의 지문")
            ed9 = lambda **k_: {**copy.deepcopy(JD), "고른_구조": {**JD["고른_구조"], "i2_paa3rr_h": {**JD["고른_구조"]["i2_paa3rr_h"], **k_}}}
            chk(refuses(lambda: one9(n="i2_paa3rr_m"), "끝난 답") and refuses(lambda: one9(ws=(w, w)), "2 개") and refuses(lambda: one9(ed9(고른_세트=mine[1])), "0 개") and refuses(lambda: one9(ed9(이름표="Z9")), "0 개") and refuses(lambda: one9(ed9(구조_sha256="0" * 64)), "적은 지문과 다르다") and refuses(lambda: one9(ed9(E=-1.0)), "값이 다르다"), "⛔음성: 답이 없는 종 · 폴더가 둘 · 다른 세트를 돌린 폴더 · 다른 이름표 · 기록과 다른 지문이나 값이면 거부")
            for e_ in (".out", "_final.xyz"):
                f_ = os.path.join(w, j_, j_ + e_); b_ = open(f_, "rb").read(); open(f_, "ab").write(b"x"); r_ = refuses(one9, "지문"); open(f_, "wb").write(b_); chk(r_, f"⛔음성: {e_} 가 영수증의 것과 다르면 거부 (올린 지문의 목록이 없어도)")
        finally:
            Z.LEDGER = led0; shutil.rmtree(W, ignore_errors=True)
            for k, x in env0.items():
                os.environ.pop(k, None) if x is None else os.environ.__setitem__(k, x)
    finally:
        S.rd_ligand, B.rd_piece = real
    # ⑩ 값 · 식
    G_ = {"폭": 0.03}; p_ = one(rec("paa3rr_h", s8=-1.001, hy=-3.0, gs=-0.5), G_); z_ = one(rec("i3_zn_paa3rr_m", rz=-1.2, hy=-3.0)); q_ = one(rec("i3_pvdf", hy=-3.0))
    chk(near(p_["E"], -1.001) and near(p_["G"], -0.901) and near(p_["SMD18_차"], -0.001) and p_["반지름E"] == p_["E"] and z_["반지름E"] == -1.2 and q_["반지름E"] == q_["E"] == -1.0 and q_["SMD18_차"] is None and p_["폭"] == 0.03 and near(q_["폭"], 0.02) and one(rec("i3"))["폭"] == 0.0, "값: 토막은 SMD18 로 다시 낸 값으로 (G 도 그만큼) · Zn 이 없으면 반지름을 바꿔도 같은 값 · 받은 종의 폭은 앞 단계의 기록에서 · 홀로인 요오드의 폭은 0")
    i_ = one(rec("iodide", None)) ; j_ = one({"종": "iodide", "남은_잡": [], "답": {"E": None}, "덧잡": {"ws": {"됨": True, "E": -298.0, "까닭": ""}, "hy": {"됨": False, "E": None, "까닭": "x"}}}); chk(near((j_["G"] - j_["E"]) * EV, 0.0642 - 0.5230, 0.001) and i_["없음"] == HOLD, "값: I⁻ 의 자유 에너지는 병진만 (원자량 126.9) · 물속 값이 없으면 보류")
    say = lambda n, *why, **k_: one(rec(n, None, why=why, **k_)); aw, aw2, az = "꼴이 바뀜 (i3_away)", "꼴이 바뀜 (i2_away)", "꼴이 바뀜 (w5o0_O1_i3_away)"
    chk(say("i3_pvdf", aw, aw) == none(mix(0, 2, 0, 0)) and say("i2_cell", aw2)["없음"] == say("i3_zn_paa3rr_m", az)["없음"] == say("i3_2paa3rr_h", aw)["없음"] == NONE and all(say(*x)["없음"] == HOLD for x in (("i3_cell", aw, "✗ 요오드가 갈라짐"), ("i3_cell", aw, "허수 모드 −45"), ("i3_cell", aw, "이완이 덜 끝남"), ("i3_cell",), ("i3_zn_paa3rr_m", az, "꼴이 바뀜 (w4o1_O1_i3)"), ("i3_zn_paa3rr_m", az, "꼴이 바뀜 (w3o0_O2_i3_away)"), ("i3_2paa3rr_h", "꼴이 바뀜 (i3_x1)"), ("i3", "SCF 미수렴"))) and one({**rec("i2_cell", None, why=(aw2, aw2)), "버린_것": {"opt A1": aw2, "opt A2": aw2, "sp B7": "SCF 미수렴"}})["없음"] == HOLD, "답이 없는 종: 정상으로 끝난 것이 하나도 빠짐없이 떨어졌을 때만 '찾지 못했다' · 갈라짐 · 허수 모드 · 실패 · 물 껍질이 바뀐 것이 하나라도 섞이면 보류 (규칙 5)")
    chk(say("i3_cell", aw, "✗ 요오드가 갈라짐", "허수 모드 −45")["수"] == mix(0, 1, 1, 1) and "갈라짐" in say("i3_cell", aw, "✗ 요오드가 갈라짐")["말"] and [say("i3_cell", aw, SPLIT, JOINED, JOINED)[k_] for k_ in ("갈라진_것", "반응한_것")] == [1, 2] and [one({**rec("i3_cell"), "버린_것": {"opt A3": SPLIT, "opt B3": aw, "opt B4": JOINED}, "남은_구조": {"A1": "A1", "B1": "B1"}})[k_] for k_ in ("갈라진_것", "반응한_것")] == [1, 1] and one(rec("i3_paa3rr_h"), {"폭": 0.01, "수": 7})["갈라진_것"] is None, "답이 없는 종: 센 수와 까닭을 함께 적는다 · 답이 있어도 갈라진 진 후보의 수를 적는다")
    miss = [one(rec("paa3rr_h", fail=("s8",)), G_), one(rec("paa3rr_h", lack=("s8",)), G_), one(rec("cell", fail=("hy",)), G_), one(rec("i3_zn_paa3rr_m", fail=("rz",))), one(rec("i3", fail=("hy",))), one({**rec("i3_cell"), "답": {"E": -1.0, "G": -0.9, "이름표": "A1", "잡": "fq"}})]
    chk([x["없음"] for x in miss] == [HOLD] * 6 and "SMD18" in miss[0]["말"] and "기록이 없다" in miss[1]["말"] and "혼성" in miss[2]["말"] and "반지름" in miss[3]["말"] and "닿았는지" in miss[5]["말"] and "E" in one(rec("cell", fail=("gs",)), G_), "⛔음성: SMD18 로 다시 낸 값 · 확인 단일점 · 접촉 기록이 없으면 보류다 (규칙 19) · 기체 칸은 비어도 된다")
    bad_ = lambda **k_: one({**rec("i3_cell"), "답": {**rec("i3_cell")["답"], "요오드": {"닿은_원자_Å": k_}}})["없음"]; nx = lambda r, w_="": refuses(lambda: one(r, G_), w_, Q.Hold); r0_ = rec("cell"); chk(bad_(O=None) == bad_(O=float("nan")) == bad_(O=0.0) == bad_(O=5.2) == bad_() == HOLD and one(rec("i3_cell", w=None))["폭"] is None, "⛔음성: 접촉 거리가 비었거나 · 수가 아니거나 · 0 이거나 · 5 Å 밖이면 보류다 · 한 묶음이 비면 폭이 없다")
    chk(nx({**rec("i3_cell"), "답": {**rec("i3_cell")["답"], "E": True}}, "답의 E") and nx({**rec("i3_cell"), "답": {**rec("i3_cell")["답"], "G": None}}, "답의 G") and nx({**rec("i3_cell"), "값": {**rec("i3_cell")["값"], "B1": {"잡": "fq", "E": float("nan"), "G": -0.8}}}, "구조 B1") and nx({**r0_, "덧잡": {**r0_["덧잡"], "s8": {"됨": True, "E": False, "까닭": ""}}}, "s8") and one({**r0_, "덧잡": {**r0_["덧잡"], "hy": {"됨": False, "E": -1.0, "까닭": "x"}}}, G_)["없음"] == HOLD and one({**r0_, "덧잡": {**r0_["덧잡"], "hy": {"됨": 1, "E": -1.0, "까닭": "x"}}}, G_)["없음"] == HOLD and "E" in one({**rec("i3_2paa3rr_h"), "답": {**rec("i3_2paa3rr_h")["답"], "G": None}}), "⛔음성: 참 · 거짓이나 NaN 은 셈하기 전에 멈춘다 (진 후보의 값까지) · '됨' 이 아닌 단일점에 수가 남아 있어도 쓰지 않는다")
    chk(all(refuses(lambda x_=x_: sane({"x": x_}), w_, Q.Hold) for x_, w_ in (({"E": True}, "수가 아니다"), ({"혼성E": float("nan")}, "수가 아니다"), ({"폭": -0.01}, "음수"), ({"폭": float("nan")}, "음수"))) and sane({"x": {"E": -1.0, "폭": None}}), "⛔음성: 참/거짓 · NaN · 음수인 폭은 거부한다 (규칙 3)")
    e_ = lambda E, G=None, rz=None, hy=None, w=0.01: {"E": E / EV, "G": (E if G is None else G) / EV, "반지름E": (E if rz is None else rz) / EV, "혼성E": (E if hy is None else hy) / EV, "기체E": E / EV, "D4": E / 10 / EV, "폭": w, "요오드": {"I–I_Å": [2.9], "닿은_원자_Å": {"O": 3.6}}, "수": mix(3, 1, 0, 0), "갈라진_것": 0, "반응한_것": 0, "SMD18_차": None}
    v = {"i3": e_(-100.0, w=0.0), "i2": e_(-70.0, w=0.0), "iodide": e_(-29.9, w=0.0), "cell": e_(-50.0, w=0.04), "i3_cell": e_(-150.3, -150.05, w=0.03)}; b = bind(v, "i3", "cell")
    chk(near(b["E"], -0.3) and near(b["G"], -0.05 - P.STD_1M) and near(b["D4"], -0.03) and near(b["폭"], 0.05) and b["폭들"] == [0.03, 0.04] and near(tri(v)["ΔG"], -0.1 - P.STD_1M), "식: 복합체 − 토막 − X · 둘이 하나가 되는 1 M 몫 · 폭은 복합체와 토막의 제곱합 (규칙 7)")
    H_ = {"없음": HOLD, "말": "까닭", "수": None}; N_ = none(mix(0, 5, 0, 0)); chk(bind({**v, "cell": H_}, "i3", "cell")["말"] == "cell: 까닭" and bind({**v, "i3": H_}, "i3", "cell") == {"없음": HOLD, "말": "까닭", "수": mix(3, 1, 0, 0), "갈라진_것": 0, "반응한_것": 0} and bind({**v, "i3_cell": N_}, "i3", "cell") == N_ and bind({**v, "i3_cell": N_, "cell": H_}, "i3", "cell")["없음"] == HOLD and "한 묶음" in bind({**v, "i3_cell": {**v["i3_cell"], "폭": None}}, "i3", "cell")["말"], "접촉: 복합체 · 토막 · 홀로인 X 가운데 하나라도 보류면 그 줄이 보류 · 폭을 못 쟀어도 보류 (규칙 19) · 다 떨어진 것은 그대로")
    chk(tri(v)["된다"] and not tri({**v, "i3": e_(-100.1)})["된다"] and tri({k: x for k, x in v.items() if k != "iodide"}) is None and tri({**v, "i2": H_}) is None, "잰 값과 0.10 eV 안일 때만 I₂ 와 I₃⁻ 를 견준다 · 값이 없으면 견주지 않는다")
    # ⑪ 토막마다의 말
    Y = lambda E, G=None, R=0.0, H=None, w=0.01, w2=0.0: {"E": E, "G": E if G is None else G, "반지름E": E + R, "혼성E": E if H is None else H, "폭": math.hypot(w, w2), "폭들": [w, w2]}; s_ = lambda b, p="cell", x="i3": word(b, p, x)["말"]; y_ = lambda b, p="cell", x="i3": " ".join(word(b, p, x)["까닭"])
    chk(s_(Y(-0.11)) == GOOD and s_(Y(-0.10)) == EVEN and s_(Y(-0.06), "cell", "i2") == GOOD and s_(Y(-0.05), "cell", "i2") == EVEN and s_(Y(-0.06), "zn_paa3rr_m", "i2") == EVEN and s_(Y(-0.11, w=0.12)) == EVEN and s_(Y(-0.11, w=0.09, w2=0.08)) == EVEN, "말 ①: 문턱은 전하가 끼면 0.10 · 중성끼리 0.05 · 폭 W 가 넓으면 W")
    chk(s_(Y(-0.3, -0.05)) == EVEN and "1 M 에서" in y_(Y(-0.3, -0.05)) and s_(Y(-0.3, 0.2)) == EVEN and s_(Y(-0.05, -0.3)) == EVEN and "혼성" in y_(Y(-0.3, H=0.01)) and s_(Y(-0.3, H=0.01)) == EVEN and "문턱 0.10" in y_(Y(0.02, 0.3)), "말 ②: 전자 에너지나 자유 에너지 하나만 내려가면 유리하다고 하지 않는다 · 혼성 범함수에서 부호가 바뀌어도")
    chk("1.39" in y_(Y(-0.3, R=0.21), "zn_paa3rr_m") and s_(Y(-0.3, R=0.19), "zn_paa3rr_m") == GOOD and s_(Y(-0.3, R=0.21), "cell") == GOOD and s_(Y(0.3, R=-0.21), "zn_paa3rr_m") == EVEN and s_(Y(0.3, R=-0.19), "zn_paa3rr_m") == BAD, "말 ③: Zn 이 있으면 반지름을 바꿔도 문턱을 넘어야 한다 — 유리한 쪽도 불리한 쪽도")
    chk("0.38" in y_(Y(-0.47), ION) and s_(Y(-0.47), ION) == EVEN and s_(Y(-0.49), ION) == GOOD and s_(Y(0.11), ION) == BAD and s_(Y(0.10), ION) == EVEN and s_(Y(0.3, 0.05), ION) == EVEN and "혼성" in y_(Y(0.3, H=-0.01), ION), "말 ④: 맨 –COO⁻ 와의 접촉이 유리하다는 말만 0.38 eV 를 견뎌야 한다 · 불리하다는 말에는 걸지 않는다 (규칙 18)")
    tw = lambda E, ns, p="cell": word(Y(E), p, "i3", {n: [(0, 1, "B7")] for n in ns}); chk([tw(-0.5, x)["말"] for x in ((), ("i3_pvdf", "i2_cell"), ("i3_cell",), ("cell",))] == [GOOD, GOOD, EVEN, EVEN] and "G 가 똑같은 다른 구조가 있다 (i3_cell · cell)" in tw(-0.5, ("cell", "i3_cell"))["까닭"][0] and tw(0.5, ("cell",))["말"] == EVEN and tw(-0.5, (ION,), ION)["말"] == EVEN, "말 ⑤: 복합체나 토막에 G 가 똑같은 다른 구조가 있으면 유리하다 · 불리하다를 말하지 않는다 (규칙 8) · 다른 종의 것은 상관없다")
    chk(s_(N_) == NONE and "떨어진 것 5" in y_(N_) and s_(H_) == HOLD and not any("밀려" in x for x in (GOOD, BAD, NONE, EVEN, HOLD)), "⛔음성: 닿은 구조가 없으면 불리하다고 하지 않는다 · '밀려난다' 는 말이 없다 (규칙 17)")
    no_ = [[]]; chk([beside("i3", w, p) for w, p in ((BAD, ION), (GOOD, ION), (EVEN, ION), (NONE, ION), (HOLD, ION), (BAD, "cell"), (BAD, "zn_paa3rr_m"))] == [[TOUCH]] + no_ * 6 and beside("i2", BAD, ION) == [], "함께 적는 말 ①: 불리하다는 말에는 –COO⁻ 와 I₃⁻ 가 맞닿은 줄에만 '재지 않았다' 를 붙인다 (사용자 2027-01-01)")
    chk([beside("i3", w, *k) for w, k in ((FRONT, ("pvdf", ION)), (BACK, (ION, "zn_paa3rr_m")), (BACK, ("pvdf", ION)), (FRONT, (ION, "zn_paa3rr_m")), (TIE, ("pvdf", ION)), (SKIP, ("pvdf", ION)), (HOLD, (ION, "cell")), (FRONT, ("pvdf", "cell")), (BACK, ("pvdf", "cell")))] == [[TOUCH]] * 2 + no_ * 7 and beside("i2", FRONT, "pvdf", ION) == beside("i2", BACK, ION, "cell") == [], "함께 적는 말 ②: 짝에서는 –COO⁻ 쪽이 덜 유리하다는 말에만 — 앞에 있든 뒤에 있든")
    # ⑫ 토막 짝
    t_ = lambda a, b, p="pvdf", q="paa3rr_h": pair(a, b, p, q); m_ = lambda *a: t_(*a)["말"]; w_ = lambda *a: " ".join(t_(*a)["까닭"])
    chk(m_(Y(-0.3), Y(-0.24)) == FRONT and m_(Y(-0.24), Y(-0.3)) == BACK and "문턱 0.05" in w_(Y(-0.29), Y(-0.24)) and "문턱 0.10" in w_(Y(-0.33), Y(-0.24), "pvdf", "zn_paa3rr_m"), "짝 ①: 결합 에너지의 차 · 전하가 같으면 0.05 · 다르면 0.10")
    two_ = t_(Y(-0.5, w=0.06, w2=0.01), Y(-0.2, w=0.01, w2=0.05)); chk(near(two_["폭"], 0.11) and near(two_["문턱"], 0.11) and near(t_(Y(-0.5, w=0.06), Y(-0.2, w=0.06))["폭"], math.hypot(0.06, 0.06)), "짝 ①: 폭 W 는 네 종의 것 — 차를 같은 쪽으로 미는 둘 (한쪽의 복합체와 다른 쪽의 토막) 은 그냥 더한 것과 견줘 큰 쪽 (규칙 7)")
    chk("ΔG" in w_(Y(-0.4, 0.1), Y(-0.2, 0.0)) and "혼성" in w_(Y(-0.4, H=0.1), Y(-0.2, H=0.0)) and "1.39" in w_(Y(-0.4, R=0.15), Y(-0.2), "zn_paa3rr_m", "pvdf") and m_(Y(-0.4, R=0.05), Y(-0.2), "zn_paa3rr_m", "pvdf") == FRONT, "짝 ②: ΔG · 혼성의 부호와 Zn 반지름을 바꾼 차가 같은 말을 해야 한다")
    chk("0.38" in w_(Y(-0.6), Y(-0.2), ION, "pvdf") and m_(Y(-0.7), Y(-0.2), ION, "pvdf") == FRONT and m_(Y(0.0), Y(-0.2), ION, "pvdf") == BACK and m_(Y(-0.2), Y(0.0), "pvdf", ION) == FRONT and "0.38" in w_(Y(-0.2), Y(-0.6), "pvdf", ION) and m_(Y(-0.2), Y(-0.7), "pvdf", ION) == BACK, "짝 ③: –COO⁻ 쪽이 더 유리하다는 말만 0.38 eV 를 견뎌야 한다 — 앞에 있든 뒤에 있든 (규칙 18)")
    zz = t_(Y(-0.9), Y(-0.3, R=-0.25), ION, "zn_paa3rr_m"); chk(zz["말"] == TIE and len(zz["까닭"]) == 1 and "바꾸고 –COO⁻ 를 0.30 eV" in zz["까닭"][0] and "+0.05" in zz["까닭"][0].replace("-0.05", "+0.05") and m_(Y(-0.9), Y(-0.3, R=-0.15), ION, "zn_paa3rr_m") == FRONT, "짝 ③: 상대가 Zn 을 달았으면 Zn 반지름 1.39 Å 과 –COO⁻ 0.30 eV 를 함께 걸어도 남아야 한다")
    chk("자유 에너지의 차가 +0.28" in w_(Y(-0.9, -0.3), Y(-0.2), ION, "pvdf") and m_(Y(-0.9, -0.7), Y(-0.2), ION, "pvdf") == FRONT and "자유 에너지의 차가 +0.05" in w_(Y(-0.5, -0.3, R=0.15), Y(-0.2), "zn_paa3rr_m", "pvdf") and m_(Y(-0.2), Y(-0.9, -0.3), "pvdf", ION) == TIE and "바꾸고 –COO⁻ 를 0.30 eV 옮기면 자유 에너지의 차가 +0.05" in w_(Y(-1.4, -0.75), Y(-0.3, R=-0.2), ION, "zn_paa3rr_m") and t_(Y(-0.3), Y(-0.3))["말"] == TIE and len(t_(Y(-0.9, -0.3), Y(-0.2), ION, "pvdf")["까닭"]) == 1, "짝 ④: Zn 반지름을 바꾸거나 –COO⁻ 를 옮긴 뒤에도 ΔG 의 부호가 같아야 한다 · 차가 0 이면 갈리지 않는다")
    tp = lambda *ns: pair(Y(-0.6), Y(-0.2), "pvdf", "cell", "i3", {n: [(0, 1, "B7")] for n in ns})["말"]; chk([tp(), tp("i2_pvdf", "paa3rr_h")] == [FRONT] * 2 and [tp(n) for n in ("i3_pvdf", "pvdf", "i3_cell", "cell")] == [TIE] * 4 and m_(N_, Y(-0.2)) == SKIP and m_(Y(-0.2), H_) == m_(N_, H_) == HOLD and t_(N_, Y(-0.2))["차"] is None, "짝 ⑤: 네 종 가운데 하나라도 G 가 똑같은 다른 구조가 있으면 말하지 않는다 · ⛔음성: 접촉을 못 찾았으면 셈하지 않고, 보류가 끼면 보류다")
    # ⑬ 모으기 · 화면
    full = {"i3": e_(-100.0, w=0.0), "i2": e_(-70.0, w=0.0), "iodide": e_(-29.9, w=0.0), **{p: e_(-50.0) for p in PIECE}, **{f"i3_{p}": e_(-150.0 - x, -150.0 - x + 0.3) for p, x in (("paa3rr_h", 0.3), ("paa3rr_m", 0.0), ("zn_paa3rr_m", 0.5), ("cell", 0.3))}, **{f"i2_{p}": e_(-120.3) for p in list(PIECE)[1:]}, "i3_pvdf": none(mix(0, 3, 0, 0)), "i2_pvdf": e_(-120.2), "i3_2paa3rr_h": {**e_(-200.9), "G": None, "폭": None}}
    j = judge(full, {"paa3rr_h": "x"}); s_ = "\n".join(show({"G 가 똑같은 다른 구조": {"cell": [[0, 1, "B7"]]}, **j})); g = {(x["X"], x["토막"]): x for x in j["토막"]}
    chk(len(j["토막"]) == 10 and len(j["짝"]) == 20 and near(g["i3", "zn_paa3rr_m"]["결합"]["E"], -0.5) and near(g["i2", "pvdf"]["결합"]["E"], -0.2) and near(j["사슬_둘"]["둘이_감쌀_때 (2 L + I₃⁻)"], -0.9) and near(j["사슬_둘"]["둘째_사슬을_더할_때"], -0.6) and json.dumps(j, ensure_ascii=False) and j["말"].count("접촉이") == 2 and NONE + " 1" in j["말"], "모으기: 토막 다섯 × 요오드종 둘 · 짝 스물 · 사슬 둘의 두 식 · 한 줄 요약")
    chk("PAA –COO⁻ (-2)" in s_ and "PAA –COO⁻·Zn²⁺ (+1)" in s_ and "이완한 구조 3 개: 남은 것 0 · 떨어진 것 3" in s_ and NONE in s_ and SKIP in s_ and "G 가 똑같은 다른 구조 — cell: B7" in s_ and "견줘도 된다" in s_ and "I₃⁻: PVDF ↔ PAA –COOH" in s_ and "판정하지 않는다" in s_ and "문헌의 흡착 에너지와 한 축에 놓지 않는다" in s_, "화면: 떨어진 종은 센 수로 적고 · G 가 똑같은 다른 구조를 알리고 · 못 쓰는 말을 적는다")
    chk(g["i3", "paa3rr_h"]["표지"] == g["i2", "paa3rr_h"]["표지"] == ["paa3rr_h"] and sum(bool(x["표지"]) for x in j["토막"]) == 2 and sum(bool(x["표지"]) for x in j["짝"]) == 8 and s_.count("⚑ paa3rr_h") == 2 and [x["말"] for x in judge(full)["토막"]] == [x["말"] for x in j["토막"]], "표지: '더 낮은 꼴이 남아 있을 수 있다' 가 그 종이 든 줄과 짝에 다 따라가고, 말은 바꾸지 않는다 (규칙 8)")
    kb_ = lambda q: {(t["X"], t.get("토막") or (t["앞"], t["뒤"])) for t in q["토막"] + q["짝"] if t["함께_적는_말"] == [TOUCH]}; bad_ = toy(i3_paa3rr_m={"e": 0.33, "g": 0.57}); chk(kb_(j) == {("i3", ("paa3rr_h", ION)), ("i3", (ION, "zn_paa3rr_m")), ("i3", (ION, "cell"))} and s_.count(TOUCH) == 3 and kb_(bad_) == {("i3", ION), ("i3", ("pvdf", ION)), ("i3", ("paa3rr_h", ION)), ("i3", (ION, "zn_paa3rr_m")), ("i3", (ION, "cell"))} and "\n".join(show(bad_)).count(TOUCH) == 5 and kb_(toy(gone=("i3_paa3rr_m",))) == kb_(toy(i3_paa3rr_m={"e": -1.2, "g": -0.9})) == set() and all(t["함께_적는_말"] in ([], [TOUCH]) for t in bad_["토막"] + bad_["짝"]), "함께 적는 말 ③: 판독의 줄과 화면에 그대로 나온다 · 떨어졌거나 그쪽이 더 유리하면 붙지 않는다")
    rk = lambda n, a, b, **k: lower([("zn_step6b_2027_01_01", [rec(n, rank=(a, b), **k)], {})], {"schema": "zn_shortlist/v1", "세트": {"zn_step6b_2027_01_01": [{"종": n, "합쳐서": 0.0, "표시": ""}]}}, {"표지": {Q.LOWER: {}}}, {"표지": {Q.LOWER: {}}}).get(n, "")
    said = P.load(os.path.join(P.REPO, "db", "properties", "zn_step6_iodine_prereg_2026_12_28.json"))["추가_기록_2026_12_30_I2_종의_점수를_고른_결과"]
    chk(rk("i3_cell", 1, 12) == "" and "A 13 등 · B 2 등" in rk("i3_cell", 13, 2) and "B — 등" in rk("i2_pvdf", 3, None) and "0.077 eV" in rk("i2_paa3rr_h", 1, 2) and "등 안에" not in rk("i2_paa3rr_h", 1, 2), "점수의 확인: 두 묶음 다 12 등 안일 때만 제 일을 한 것 · 점수를 고를 때 놓친 종은 등수가 좋아도 적는다")
    chk(said["고른_점수"] == "나" and A.SCORE[1][1] == ["--gfn", "2", "--alpb", "water"] and set(said["값_옆에_적을_종"]) == set(MISSED) and all(near(said["놓치는_폭_eV"][n][said["고른_점수"]], x) for n, x in MISSED.items()) and all(x[said["고른_점수"]] <= 0.05 for n, x in said["놓치는_폭_eV"].items() if n not in MISSED), "점수의 확인: 늘 적는 종과 폭 · 고른 점수가 등록에 적은 것과 같다")
    ref = {n: {"E": P.load(os.path.join(P.REPO, os.path.dirname(f), "receipt.json"))["summary"]["E"]} for n, f in (("i2", RAW_I2), ("i3", RAW_I3))}; chk(all(near(x, 0.0) for x in again(ref).values()) and len(again(ref)) == 2 and near(again({"i2": {"E": ref["i2"]["E"] + 0.001 / EV}})["i2"], 0.001), "홀로인 I₂ · I₃⁻ 를 앞 단계의 값과 견준다")
    # ⑧ 확인마다의 값 (checks) 은 word 와 같은 규칙인가 · 만든 판독과 구조 (toy — 페이지 도구의 시험이 쓴다)
    rng, miss, seen = random.Random(7), 0, {}
    for _ in range(4000):
        x, p = rng.choice(list(X)), rng.choice(list(PIECE)); g = lambda: rng.uniform(-0.9, 0.9) * rng.choice((0.15, 1.0)); E = g()
        b = {"E": E, "G": rng.choice((g(), E + rng.uniform(0, 0.4))), "반지름E": g() if PIECE[p][2] else E, "혼성E": rng.choice((g(), E)), "폭": rng.choice((0.01, 0.2))}
        c, w = checks(b, p, x), word(b, p, x)["말"]; seen[w] = seen.get(w, 0) + 1; miss += w != ((GOOD if E < 0 else BAD) if all(y is not False for _, _, y in c) else EVEN)
    chk(miss == 0 and len(seen) == 3 and min(seen.values()) > 100, f"확인마다의 값: 난수 4000 줄에서 word 의 말과 같다 {seen}")
    v_ = lambda b, p, x="i3": [None if v is None else (round(v, 2), y) for _, v, y in checks({"폭": 0.01, "반지름E": b["E"], "혼성E": b["E"], **b}, p, x)]
    chk(v_({"E": -0.42, "G": -0.17, "반지름E": -0.20}, "zn_paa3rr_m") == [(-0.42, True), (-0.17, True), (-0.42, True), (0.05, False), None] and v_({"E": -0.62, "G": -0.30, "혼성E": 0.1}, ION, "i2") == [(-0.62, True), (-0.30, True), (0.1, False), None, (0.08, False)] and v_({"E": 0.3, "G": 0.5}, ION) == [(0.3, True), (0.5, True), (0.3, True), None, None]
        and v_({"E": 0.5, "G": 0.3, "반지름E": 0.25}, "zn_paa3rr_m")[3] == (0.05, False) and v_({"E": -0.07, "G": -0.06}, "cell", "i2")[:2] == [(-0.07, True), (-0.06, True)] and v_({"E": -0.07, "G": -0.06}, "cell")[:2] == [(-0.07, False), (-0.06, False)], "확인마다의 값: 문턱에 가까운 쪽을 옮긴다 · 해당 없는 칸은 비운다 · 전하가 끼면 문턱 0.10")
    nan_ = float("nan"); chk(all(refuses(lambda q_=q_: toy(i3_paa3rr_h=q_), exc=Q.Hold) for q_ in ({"e": nan_}, {"g": nan_}, {"hy": nan_}, {"rz": nan_}, {"w": nan_}, {"hy": -math.inf}, {"w": -0.01})) and refuses(lambda: toy(tri=nan_), "수가 아니다", Q.Hold), "⛔음성: 에너지나 폭이 수가 아니면 (NaN · 무한대 · 음수인 폭) 거부 — 견주는 자리에서 조용히 지나가지 않는다")
    r_ = toy(); W5 = lambda **k: [x["말"] for x in toy(**k)["토막"]]; chk([x["말"] for x in r_["토막"]].count(GOOD) == 1 and r_["토막"][3]["말"] == GOOD and len(r_["짝"]) == 20 and r_["기준"]["된다"] and near(r_["기준"]["ΔG"], -0.15, 1e-6) and near(r_["사슬_둘"]["둘이_감쌀_때 (2 L + I₃⁻)"], -0.35, 1e-6) and not toy(tri=-0.5)["기준"]["된다"] and W5(gone=("i3_cell",))[4] == NONE and W5(mixed=("i3_cell",))[4] == W5(blind=("i3_cell",))[4] == HOLD
        and W5(broken=("cell",)).count(HOLD) == 2 and toy(two=None)["사슬_둘"]["까닭"] == NONE and near(toy(i2_pvdf={"g": 0.33})["토막"][5]["결합"]["G"], 0.33, 1e-6) and toy(split={"i3_cell": 3})["토막"][4]["결합"]["갈라진_것"] == 3 and toy(joined={"i3_cell": 2})["토막"][4]["결합"]["반응한_것"] == 2 and r_["토막"][1]["결합"]["갈라진_것"] is None and W5(same=("zn_paa3rr_m",))[3] == EVEN and Q.accept("x.json", KIND, doc=toy_closed())["말"] == r_["말"] and refuses(lambda: Q.accept("x.json", KIND, doc=toy_closed(lambda x: x.update(말="z")) | {"말": "y"}), "지문", Q.Refuse) and toy(mark=("cell",))["토막"][4]["표지"] == ["cell"] and all(show(toy(**k)) for k in ({}, {"gone": ("i3_cell",)}, {"broken": ("cell",)}, {"same": ("cell",)})), "만든 판독: 준 값이 그대로 나온다 · 떨어짐 · 섞임 · 폭 없음 · 못 낸 토막 · 같은 G · 표지가 갈린다 · 확정 기록의 꼴")
    chk(all(shape(toy_at(n)) == parse(n)["main"] and len(toy_at(n)) == count(n) for n in [*TOY, "i3_2paa3rr_h"]) and toy_at("i3_cell") == toy_at("i3_cell"), "만든 구조: 종마다 주 꼴이고 원자 수가 맞는다 · 늘 같은 구조")
    with tempfile.TemporaryDirectory() as W:
        toy_kept(os.path.join(W, "k"), ("i2_cell",)); ix = P.load(os.path.join(W, "k", "INDEX.json"))["종"]; got = {x[:-4] for x in os.listdir(os.path.join(W, "k")) if x.endswith(".xyz")}
        chk(set(ix) == {n for v in SETS.values() for ns in v.values() for n in ns} and got == set(ix) - {"i2_cell"} and "없음" in ix["i2_cell"] and len(read_xyz(os.path.join(W, "k", "i3_zn_paa3rr_m.xyz"))) == 50 and len(C.bound(os.path.join(W, "k"), toy(gone=("i2_cell",)), [n for n in ix if n != "iodide"])) == len(ix), "만든 구조 폴더: 두 세트의 종이 다 있고, 떨어진 종은 파일이 없다")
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
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["list", "search", "second", "build", "check", "run", "status", "read"]); ap.add_argument("set", nargs="*"); ap.add_argument("--xtb"); ap.add_argument("--out"); ap.add_argument("--old"); ap.add_argument("--frag", nargs="+", default=[]); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--species", nargs="+", default=[]); ap.add_argument("--search", nargs="+", default=[]); ap.add_argument("--kept"); ap.add_argument("--chain"); ap.add_argument("--step3"); ap.add_argument("--shortlist"); ap.add_argument("--cell", nargs="+", default=[]); ap.add_argument("--pvdf", nargs="+", default=[])
    ap.add_argument("--json"); ap.add_argument("--records")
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
    if not a.set or a.cmd == "build" and len(a.set) > 1:
        ap.error("세트 폴더가 있어야 한다 (build 는 하나)")
    try:
        if a.cmd == "build":
            root = os.path.abspath(a.set[0]); pre, order = of(root); adopt(order)
            if not a.search or (not a.kept or not a.chain if pre == "zn_step6a" else min(len(a.cell), len(a.pvdf)) < 2):
                ap.error("build 는 --search 와 (6a 면 --kept · --chain, 6b 면 --cell · --pvdf 에 확정 기록과 작업 폴더) 가 있어야 한다")
            take = kept(os.path.abspath(a.kept), Q.accept(a.chain, C.KIND)) if pre == "zn_step6a" else picked({n: (Q.accept(x[0], k), [os.path.abspath(w) for w in x[1:]]) for n, x, k in (("cell", a.cell, B.KIND), ("pvdf", a.pvdf, RANKED))})
            sp, h = build(root, a.search, take); print(f"세트를 지었다 · 종 {len(sp)} · 시작 구조 {sum(not t['same_as'] for s in sp for t in s['tags'])} · 봉인 {h}"); return 0
        if not (a.chain and a.step3 and a.shortlist) or not all("=" in x for x in a.set):
            ap.error("read 는 <세트>=<작업 폴더[,…]> 둘과 --chain · --step3 · --shortlist 가 다 있어야 한다")
        Q.ledger(); chain, step3, short = Q.accept(a.chain, C.KIND), Q.accept(a.step3, RANKED), P.load(a.shortlist)
        if step3["확정"]["받은_판독"].get(os.path.basename(a.chain)) != Q.sha(a.chain):      # 다른 사슬 판독에서 나온 바인더 값을 섞지 않으려는 것이다
            raise Refuse("3 단계의 기록이 지금 준 사슬 길이의 기록에서 나온 것이 아니다 — 같은 파일을 준다")
        parts, species, seals, where = [], [], {}, {}
        for x in a.set:
            root, _, works = x.partition("="); root = os.path.abspath(root); name = os.path.basename(root)
            if name in seals:
                raise Refuse(f"{name}: 같은 세트를 두 번 줬다")
            adopt(of(root)[1]); recs, seals[name] = F.read(root, [os.path.abspath(w) for w in works.split(",")]); where[name] = (root, works.split(",")); doc = P.load(os.path.join(root, "FUNNEL.json")); parts.append((name, recs, doc["없는_종"])); species += doc["species"]
        r = reading(parts, species, chain, step3, short, given_files([root for root, _ in where.values()]))
        for name, (_, works) in where.items():
            r = B.located(r, name, works)
        if "토막" not in r:                                                # 표가 안 나왔으면 종마다의 이름표 · 폭도 찍지 않는다 (규칙 1)
            print("\n".join(show(r)))
            for f in B.withdraw(a.json, STARTS, KIND, list(seals), r["말"], a.records):      # 덜 끝난 자료로 다시 읽었다 (규칙 2) — 값의 파일은 쓰지 않는다
                print(f"  ⚠ 앞의 확정 기록을 못 쓰게 바꿨다: {f}")
            return 3
        print("\n".join([y for name, recs, _ in parts for y in [f"══ {name} ══"] + [z for x in recs for z in P.lines(x)]] + show(r)))
        if a.json:
            Q.dump(a.json, Q.close({"세트": " + ".join(seals), "봉인": seals, **r}, KIND, {**chain["확정"]["세트"], **step3["확정"]["세트"], **seals}, [a.chain, a.step3, a.shortlist]))
        return 0
    except Refuse as x:
        print(f"⛔ {x}"); return 2
    except Q.Refuse as x:
        print(f"⛔ {x}"); return 2


if __name__ == "__main__":
    sys.exit(main())
