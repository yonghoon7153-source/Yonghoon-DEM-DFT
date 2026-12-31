#!/usr/bin/env python3
"""zn_rank.py — Zn 배터리 3 단계의 나머지: PVDF · PAA 사슬 3 (산 · –COO⁻ · 배열 rr · mm) · 이웃한 –COO⁻ 둘의 종 · 세트, 그리고 바인더끼리의 순서 판정 (카드 2 절 ① · 4 절).

  python3 tools/zn/zn_rank.py list
  python3 tools/zn/zn_rank.py search --xtb /절대/xtb --out D [--species 이름…] [--jobs 4] [--double]             시작 구조 훑기 (클라우드에서 · --double = 폭이 넓은 종의 시작을 두 배로)
  python3 tools/zn/zn_rank.py build  <zn_step3d_날짜> --search D --species 이름…                       두 배로 늘린 종의 둘째 세트 (읽을 때는 본 세트에 --again)
  python3 tools/zn/zn_rank.py build  <세트> --search D… --kept <db/structures/zn_step2_relaxed_…> --chain <사슬 길이의 확정 기록>
  python3 tools/zn/zn_rank.py build  <세트> --search D… --kept <구조 폴더> --early --step2 <2 단계 판독 JSON…>      사슬 길이의 판정 전에 짓는다 — 개정 8 이 승인돼 있고 받을 네 종의 답이 굳었을 때만 (zn_chain.py keep --only 로 모은 구조 · 값은 안 찍는다)
  python3 tools/zn/zn_rank.py check  <세트> [--approved]
  python3 tools/zn/zn_rank.py run    <세트> --work W --orca /절대/orca [--species 이름…] [--np_cap 12] [--min_np 4] [--retry]
  python3 tools/zn/zn_rank.py status <세트> --work W [--width 150]
  python3 tools/zn/zn_rank.py read   <세트> --work W… --step3a F --step4 F --chain F --shortlist F [--json F] [--records D]        교환의 표 · 바인더 짝마다의 말 (개정 10 의 규칙 · 받는 것은 확정 기록뿐이다 · --records = 기록을 두는 곳이 --json 의 폴더가 아닐 때)
      [--again <zn_step3d_날짜> --again_work W…]   폭이 0.05 eV 를 넘어 시작을 두 배로 늘린 종의 둘째 세트를 합친다 (규칙 6: 값은 둘 가운데 낮은 G · 폭은 둘째 세트의 것 · 한 번만)
  python3 tools/zn/zn_rank.py build  <zn_step3c_날짜> --search D… --after <위의 판독 JSON>                여섯째 확인의 세트 — 종은 그 판독이 남긴 짝에서 정해진다
  python3 tools/zn/zn_rank.py read   <zn_step3c_날짜> --work W… --step3a F --step4 F --chain F --shortlist F --after <같은 판독 JSON> [--json F]     앞 판독의 값에 더해 짝마다의 말을 다시 낸다
  python3 tools/zn/zn_rank.py --selftest

앞부분의 도구 zn_bind.py (놓는 법 · 꼴 · 러너) 를 그대로 부르고, 여기서 더하는 것은 셋이다: PAA 사슬 3 의 토막 · 앞 단계에서 받은 구조에 확인 단일점만 붙이는 종 · 순서 판정.
이름: 2 단계와 같다 (paa3mm_h = 사슬 3 · 배열 mm · 산 · zn_paa3mm_m = 그 –COO⁻ 토막에 [Zn(H₂O)₅]). 다섯 + 둘째 껍질 하나는 paa3rr_m_w4_out1. 나머지 (pvdf_w5 · paa3rr_d_w4 …) 는 zn_bind.py 의 것이다.
놓는 자리 · 시작의 씨앗은 2 단계의 것과 똑같다 (가운데 단위의 C=O 또는 –O⁻).
사슬 3 의 rr 는 2 단계의 답을 받아 (구조 · E · G · 훑기 폭) 확인 단일점 (Zn 반지름 1.39 Å · 혼성 범함수) 만 낸다. 2 단계의 판정이 '사슬 3 으로 굳힌다' 가 아니면 세트를 짓지 않는다.

순서의 규칙 (카드 4 절 · 개정 1 ⑤ ⑥ · 개정 10 의 규칙 7 · 11 · 12 · 14 – 16): 토막 둘의 ΔΔG 가 ① 문턱 (0.05 eV · 전하가 다르면 0.10 · 지워지지 않는 네 종의 폭 W 가 더 넓으면 그것) 을 넘고 ② ΔΔE 와 부호가 같고 ③ 혼성 단일점에서도 부호가 같고
④⑤ Zn 반지름 둘 × –COO⁻ 를 옮기는 셋 (2.10 Å 에서 −0.38 · 0 · +0.38, 1.39 Å 에서 −0.30 · 0 · +0.30 eV · –COO⁻ 가 안 끼면 옮기지 않는다) 의 모든 경우에서 부호가 같고 문턱을 넘고, 황산 이온의 확인이 '맞는다' 가 아니면 그 두 끝을 걸어도 그대로이고
⑥ 다섯 + 둘째 껍질 하나의 셈에서도 부호가 같고 그 차가 제 폭보다 클 때만 순서를 말한다. ⑥ 은 앞의 다섯을 넘은 짝에 든 토막만 뒤에 낸다 (zn_step3c). 그 꼴이 이완에서 하나도 안 남으면 ⑥ 을 넘지 못한 것이다.
PAA 의 두 배열 (rr · mm) 은 저마다의 교환 에너지에 폭을 붙인 두 범위가 겹치면 (차 ≤ 두 폭의 합) 둘 다 견주고, 두 배열에서 같은 말일 때만 'PAA 는' 이라고 쓴다. 갈리면 배열마다 따로 적는다. 겹치지 않으면 ΔG 가 낮은 배열만 쓴다 (규칙 15).
한 배열이라도 여섯째가 남았으면 그 짝의 말은 '남았다' 이고, 어느 쪽이 낫다는 말은 어디에도 내지 않는다. 배열 하나가 떨어졌으면 '바인더의 말' 이 아니라 남은 배열의 말이다.
'떨어진다' 는 정상으로 끝난 구조가 하나도 빠짐없이 토막을 놓았을 때만 쓰고, 본 것 · 남은 것 · 떨어진 것 · 다른 꼴 · 실패의 수를 함께 적는다 (규칙 5 · 23). 하나라도 덜 끝났으면 까닭만 낸다 (규칙 1).
표준 상태 (카드 2 절): 분자 수가 느는 만큼 +0.082 eV (1 기압 → 1 M) · 나온 물마다 +0.103 eV (55.34 M).

⛔ 이 도구가 못 하는 것
  · 고분자 사슬 · 막의 값이 아니다 (토막 하나 · 연속 용매).  · 전역 최저를 찾지 않는다.  · –COO⁻ 의 비율 (pH) 을 모른다 — 산과 –COO⁻ 를 따로 적을 뿐이다.
  · 물이 하나 나오는 식과 둘 나오는 식을 견주지 않는다 (이웃한 –COO⁻ 둘은 따로 싣는다).
"""
import argparse
import copy
import hashlib
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zn_bind as B  # noqa: E402
import zn_chain as C  # noqa: E402
import zn_rules as Q  # noqa: E402  (개정 10)
from zn_bind import P, S, T  # noqa: E402

PAA = {f"paa3{t}_{s}": (-(s == "m"), 32 - (s == "m"), "O") for t in ("rr", "mm") for s in "hm"}      # 전하 · 원자 수 · 붙는 원소
B.LIG.update(PAA)
NAME = re.compile(rf"(zn_)?({'|'.join(PAA)})(_w4_out1)?")
GIVEN = {"paa3rr_m": -1, "zn_paa3rr_m": 1, "paa3rr_h": 0, "zn_paa3rr_h": 2}                          # 2 단계에서 받는 종 → 전하
SETS = {"zn_step3b": ["pvdf_w5", "pvdf", "zn_paa3mm_m", "paa3mm_m", "zn_paa3mm_h", "paa3mm_h", "paa3rr_d_w4", "paa3rr_d", "paa3mm_d_w4", "paa3mm_d"]}      # 세트 이름의 앞 (뒤는 _날짜) → 훑은 종의 차례. 받은 종이 늘 맨 앞이다
FIXED = "사슬 3 으로 굳힌다"                                              # zn_chain.py 의 말 — 이것이 아니면 짓지 않는다
SETS["zn_step3c"] = []                                                  # 여섯째 확인 — 종은 앞 판독이 남긴 짝에서 정해진다 (left)
SETS["zn_step3d"] = []                                                  # 시작을 두 배로 늘린 종의 둘째 세트 — 종은 세트에 적힌 것이다
FIVE, LEFT = "_w4_out1", "아직 — 다섯 + 하나의 셈이 남았다"              # 첫 껍질에 물 넷과 바인더 · 둘째 껍질에 물 하나인 꼴 · 앞의 다섯을 넘고 그 셈이 남은 짝의 말 (어느 쪽이 낫다는 말을 싣지 않는다)
WIN = ("앞이 낫다", "뒤가 낫다")                                         # 순서를 말하는 두 말 — 여섯 조건을 다 넘었을 때만
EARLY = "D-2026-12-30-zn-binder-cluster-amend8"                                # 사슬 길이의 판정 전에 지어도 된다는 결정
BINDERS = (("PAA –COO⁻", ("paa3rr_m", "paa3mm_m")), ("PAA –COOH", ("paa3rr_h", "paa3mm_h")), ("PVDF", ("pvdf",)), ("셀룰로스", ("cell",)))
SAME, MIXED, DELTA = 0.05, 0.10, 0.38                                    # eV — 순서의 문턱 (전하가 같은 짝 · 다른 짝: 개정 1 ⑤) · 아세트산 이온에서 잰 치우침 δ (zn_rules.py 의 수와 같다 — 시험이 맞대 본다)
KIND, SCHEMA = "3 단계 — 바인더의 교환 에너지", "zn_rank_read/v3"
K = B.K                                                                  # E · G · 반지름E · 혼성E


# ── 종 ──────────────────────────────────────────────────────────────────────
_parse, _place = B.parse, B.place


def parse(name):
    """zn_bind.parse 에 PAA 사슬 3 의 이름을 더한 것."""
    m = NAME.fullmatch(name)
    if not m or (m[1] and m[3]):
        return _parse(name)
    zn = bool(m[1] or m[3]); i, o = (4, 1) if m[3] else (5, 0) if zn else (0, 0)
    return {"name": name, "kind": "ZnL" if zn else "L", "lig": m[2], "q": PAA[m[2]][0] + 2 * zn, "in": i, "out": o, "off": False, "main": f"w{i}o{o}_O1" + "h" * (m[2][-1] == "h") if zn else "free"}


def place(sp, seed):
    """PAA 사슬 3 은 zn_search.py 의 토막 · 자리 (가운데 단위의 C=O 또는 –O⁻) 를 쓴다. 둘째 껍질 물이 있는 꼴만 같은 산소에 물 넷 + 밖의 하나로 놓는다."""
    if sp["lig"] not in PAA:
        return _place(sp, seed)
    rng = random.Random(seed + 1)
    if not sp["out"]:
        at = S.rd_ligand(B.S0(sp["lig"]), seed)
        return at if sp["kind"] == "L" else S.put_zn(at, rng)
    for t in range(60):
        at = S.rd_ligand(B.S0(sp["lig"]), seed if t == 0 else rng.randrange(1, 2 ** 30))
        for _ in range(30):
            z = B.seat(at, 1, rng); a = z and B.fill([("Zn", [0.0, 0.0, 0.0])] + [(e, T.sub(p, z)) for e, p in at], sp["in"], 2.08, 0.03, 1.75, rng); a = a and B.fill(a, sp["out"], 3.9, 0.3, 1.65, rng)
            if a and not S.squeezed(a):
                return a
    raise RuntimeError(f"{sp['name']}: Zn 이나 물을 놓을 자리가 없다")


B.parse, B.place = parse, place                                          # zn_bind 의 훑기 · 러너가 이 이름과 자리를 쓰게 한다


# ── 세트 ────────────────────────────────────────────────────────────────────
def left(j):
    """3 단계의 판독 → 여섯째 확인을 낼 종. 앞의 다섯 조건을 넘은 짝에 든 토막 가운데 아직 안 낸 것마다 하나 — PAA 는 두 배열의 범위가 겹치면 둘 다다 (규칙 15)."""
    have = {n for x in j.get("바인더", {}).values() for n, y in x.get("배열", {}).items() if y["다섯_더하기_하나"] is not None}
    ko = {n for p in j["순서"] for e in p.get("배열마다") or [p] if e["말"] == LEFT for n in e["토막"]} - have
    return [n + FIVE for _, ns in BINDERS for n in ns if n in ko]


def of(root, after=None, species=()):
    """세트 이름 → 훑은 종의 차례. 이름은 <앞>_<날짜> 꼴만 받는다. 여섯째 확인의 세트는 지을 때 앞 판독 (after) 에서, 두 배로 늘린 세트는 지을 때 species 에서, 그 뒤에는 세트에 적힌 것에서 읽는다."""
    m = re.fullmatch(r"(\w+?)_(\d{4}_\d\d_\d\d)", os.path.basename(os.path.abspath(root)))
    if not m or m[1] not in SETS:
        raise P.Refuse(f"모르는 세트 이름 {os.path.basename(os.path.abspath(root))!r} — {' · '.join(SETS)} 뒤에 날짜를 붙인 것만 짓고 돌린다")
    if m[1] not in ("zn_step3c", "zn_step3d"):
        return SETS[m[1]]
    if after is None and not species and not os.path.exists(os.path.join(root, "FUNNEL.json")):
        raise P.Refuse(f"세트가 없다: {root}")
    if m[1] == "zn_step3d":
        todo = list(species) or [s["name"] for s in P.load(os.path.join(root, "FUNNEL.json"))["species"]]
        if not todo or todo != [n for n in SETS["zn_step3b"] if n in todo]:
            raise P.Refuse(f"두 배로 늘릴 종이 아니거나 차례가 다르다: {' · '.join(todo)}")
        return todo
    todo = left(after) if after is not None else [s["name"] for s in P.load(os.path.join(root, "FUNNEL.json"))["species"]]
    if not todo:
        raise P.Refuse("앞 판독에 여섯째 확인이 남은 짝이 없다 — 이 세트는 필요 없다")
    if todo != [n + FIVE for _, ns in BINDERS for n in ns if n + FIVE in todo]:
        raise P.Refuse(f"여섯째 확인의 종이 아니거나 차례가 다르다: {' · '.join(todo)}")
    return todo


START0 = dict(P.F.RULE["starts"])                                       # 묶음마다의 시작 수 (개정 1)
double_of = lambda root: os.path.basename(os.path.abspath(root)).startswith("zn_step3d_")      # 시작을 두 배로 늘린 세트인가 — 폭을 묻지 않는 것이 아니라, 한 번 늘린 뒤의 것이다


def adopt(todo, given=None, double=False):
    """러너 (zn_strip.py) 가 이 단계의 종으로 짓고 · 돌리고 · 읽게 한다. given = 받은 종의 구조와 값을 내는 함수 (짓는 때만) · double = 시작을 두 배로 늘린 세트 (받는 종이 없다)."""
    B.adopt(todo); P.F.RULE["starts"] = {k: v * (1 + double) for k, v in START0.items()}
    if double:
        P.TOOL, P.TITLE = "tools/zn/zn_rank.py", "3 단계 나머지의 둘째 훑기 (시작을 두 배로)"; return
    P.TOOL, P.TITLE = "tools/zn/zn_rank.py", "3 단계 나머지 (물 하나를 PVDF · PAA 로 바꾸기)"
    P.LATER = "교환 에너지와 바인더끼리의 순서를 셈한다 (말하는 규칙은 계산 전에 적었다)"
    if todo and all(n.endswith(FIVE) for n in todo):                      # 여섯째 확인 — 받는 종도 확인 단일점도 없다
        P.TITLE, P.extra_of = "3 단계의 여섯째 확인 (첫 껍질의 물을 하나 줄여 세기)", lambda n: []
        return
    P.GIVEN = {n: {"q": q, "extra": ["rz"] * n.startswith("zn_") + ["hy"]} for n, q in GIVEN.items()}; P.ORDER = list(GIVEN) + list(todo)
    P.given_start = given or P.given_start


def early():
    """사슬 길이의 판정 전에 지어도 되나 — 개정 8 이 비준돼 있고 그 machine 이 이 도구의 종과 똑같을 때만."""
    d = next((x for x in P.load(P.Z.LEDGER)["decisions"] if x["id"] == EARLY), {})
    if d.get("decision_state") != "active" or (d.get("ratification") or {}).get("state") != "ratified":
        raise P.Refuse(f"{EARLY} 이 아직 승인되지 않았다 — 사슬 길이의 판정 전에는 짓지 않는다")
    if d.get("machine") != {"set": "zn_step3b", "given": list(GIVEN), "species": SETS["zn_step3b"], "read_after": FIXED}:
        raise P.Refuse(f"{EARLY} 의 종이 이 도구의 것과 다르다")


def received(kept, docs=(), soon=False, chain=None):
    """2 단계의 답 → 받은 종의 (구조, 값) 을 내는 함수. chain = 사슬 길이의 확정 기록 (받는 문을 지난 것) — 그 기록이 고른 구조 · 값 · 폭만 받는다. soon = 판정 전 (개정 8): docs (판독들) 에서 받을 네 종의 답이 굳었는지만 본다. 구조의 지문이 다르면 거부한다."""
    if soon:
        early(); (v, todo), idx = C.merge(docs, C.sets()), P.load(os.path.join(kept, "INDEX.json"))["종"]
        if late := C.settled(v, todo, list(GIVEN)):
            raise P.Refuse(f"받을 종의 답이 아직 굳지 않았다: {' · '.join(late)}")
        v = {n: {**v[n], "이름": f"{v[n]['세트']} · {idx[n]['잡']}"} for n in GIVEN}
    else:
        if not chain or not (chain.get("말") or "").startswith(FIXED):
            raise P.Refuse(f"사슬 길이의 판정이 '{FIXED}' 가 아니다 ({(chain or {}).get('말') or '확정 기록을 안 줬다'}) — 이 세트는 사슬 3 의 것이다")
        idx, w = C.bound(kept, chain, list(GIVEN)), widths(chain); v = {n: {**chain["고른_구조"][n], "폭": w[n], "이름": f"{chain['고른_구조'][n]['고른_세트']} · {idx[n]['잡']}"} for n in GIVEN}

    def start(n):
        f, x, i = os.path.join(kept, n + ".xyz"), v[n], idx[n]; b = open(f, "rb").read()
        if hashlib.sha256(b).hexdigest() != i["파일_sha256"] or not i["잡"].startswith(f"{n}__{x['이름표']}_"):
            raise P.Refuse(f"{n}: 남겨 둔 구조가 목록의 지문이나 판독의 답과 다르다")
        at = P.read_xyz(f)
        if len(at) != B.n_atoms(parse(n)) or B.shape(at) != parse(n)["main"]:
            raise P.Refuse(f"{n}: 받은 구조의 원자 수나 꼴이 다르다 ({len(at)} · {B.shape(at)})")
        return at, {"E": x["E"], "G": x["G"], "폭": x["폭"], "값": x["이름"], "구조": os.path.relpath(f, P.REPO).replace(os.sep, "/")}
    return start


# ── 셈 ──────────────────────────────────────────────────────────────────────
has_zn = B.has_zn
cplx = lambda n: ("zn_" + n) if n in PAA else n + "_w5"
EX = lambda n: ((cplx(n),), ("w6", n), 1)                                # 물 하나를 바꾸는 식 (여섯 ↔ 여섯)
FV = lambda n: ((n + FIVE,), ("w5_out1", n), 1)                          # 다섯 + 둘째 껍질 하나로 센 식
AWAY, SHAPE = "떨어짐", "다른 꼴이 됨"
away = lambda why: bool(re.fullmatch(r"꼴이 바뀜 \(w\d+o\d+_-\)", why))      # 버린 까닭이 '토막이 Zn 의 첫 껍질을 떠났다' 인가
MOVED = {("2.10", 1): "–COO⁻ +0.38", ("2.10", -1): "–COO⁻ −0.38", ("1.39", 1): "Zn 반지름 · –COO⁻ +0.30", ("1.39", -1): "Zn 반지름 · –COO⁻ −0.30"}      # (반지름, 옮긴 쪽) → 확인의 이름. + = –COO⁻ 가 덜 유리해지는 쪽
CHECKS = ("자유 에너지", "에너지", "다른 방법", "Zn 반지름", *MOVED.values(), "황산 이온 ①", "황산 이온 ②", "다섯 + 하나")      # 확인의 차례


def lost(r):
    """답이 없는 착물은 왜 없나. 떨어짐 = 이완한 것이 하나도 빠짐없이 토막이 Zn 의 첫 껍질을 떠났고 다른 실패가 없다 (zn_rules.fell) · 다른 꼴이 됨 = 이완한 것이 다 꼴이 바뀌었다 (떠난 것이 섞여도 된다) · 그 밖은 까닭을 그대로 적는다 (양성자 이동 · 허수 모드 · 계산 실패 — '떨어졌다' 고 말하기 전에 실패부터 가른다)."""
    n = Q.census(r, away); other = sorted({x for x in (r.get("버린_것") or {}).values() if not x.startswith("꼴이 바뀜 (")})
    if Q.fell(r, away):
        return AWAY
    return SHAPE if n["본_것"] and n["떨어진_것"] + n["다른_꼴"] == n["본_것"] and not other else "손으로 본다: " + ("; ".join(other[:2]) or "까닭이 안 적혔다")


def empty(r):
    """답이 없어도 다 끝난 종인가 — 착물의 토막이 다 떨어졌거나, 다섯 + 하나의 꼴이 하나도 안 남았다."""
    return lost(r) == AWAY and r["종"] in {cplx(n) for _, ns in BINDERS for n in ns} or r["종"].endswith(FIVE) and lost(r) in (AWAY, SHAPE)


def widths(chain):
    """사슬 길이의 확정 기록 → 2 단계에서 받은 네 종의 훑기 폭 (eV · 규칙 6). 세트에 적힌 폭은 옛 뜻이라 여기 것을 쓴다."""
    T_ = chain["표_eV"]; return {f"{p}paa3rr_{s}": T_[f"사슬 3 {C.STATE[s]}"]["폭"][k] for s in "hm" for p, k in (("", "토막"), ("zn_", "Zn"))}


def given_files(root):
    """세트 root 가 받은 종 → (구조 폴더의 INDEX.json 에 적힌 것, 그 구조, 세트의 시작 구조) 를 내는 함수."""
    spec = {s["name"]: s for s in P.load(os.path.join(root, "FUNNEL.json"))["species"]}

    def look(n):
        f = os.path.join(P.REPO, spec[n]["받은_값"]["구조"]); i = P.load(os.path.join(os.path.dirname(f), "INDEX.json"))["종"][n]
        if hashlib.sha256(open(f, "rb").read()).hexdigest() != i["파일_sha256"]:
            raise Q.Hold(f"{n}: 받은 구조 파일이 INDEX.json 의 지문과 다르다")
        return i, P.read_xyz(f), P.read_xyz(os.path.join(root, "starts", f"{n}__R1.xyz"))
    return look


def received_ok(spec, chain, look):
    """세트가 받은 네 종이 사슬 길이의 확정 기록이 고른 바로 그것인가 — 세트 · 이름표 · 잡 · 값 · 구조 (규칙 4)."""
    for n in GIVEN:
        s, c = next((x for x in spec if x["name"] == n), {}).get("받은_값") or {}, chain["고른_구조"][n]; job = f"{n}__{c['이름표']}_{'po' if c['잡'] == 'pf' else 'opt'}"; no = lambda what: Q.Hold(f"{n}: 세트가 받은 {what} 사슬 길이의 확정 기록이 고른 것과 다르다 — 손으로 본다")
        sets, _, jb = s.get("값", "").rpartition(" · ")
        if not all(Q.real(y) for y in (s.get("E"), s.get("G"), c["E"], c["G"])) or any(abs(s[k] - c[k]) > 1e-9 for k in "EG") or jb != job or c["고른_세트"] not in sets.split(" + "):
            raise no("값이")
        i, at, st = look(n)
        if (i.get("세트"), i.get("잡")) != (c["고른_세트"], job) or [e for e, _ in at] != [e for e, _ in st] or any(abs(a - b) > 1e-6 for (_, p), (_, q_) in zip(at, st) for a, b in zip(p, q_)):
            raise no("구조가")


def twice(recs, again):
    """시작을 두 배로 늘린 둘째 세트를 합친다 (규칙 6 · 한 번만) → (판독들, 늘린 종). 값은 두 세트 가운데 낮은 (G, E, 이름표) 의 것, 폭은 둘째 세트의 것이다. 늘릴 까닭이 없던 종이나 답이 없는 종은 받지 않는다."""
    old = {r["종"]: r for r in recs}; done = {}
    for r in again:
        n = r["종"]; o = old.get(n)
        if o is None or n in GIVEN or n in done:
            raise Q.Hold(f"{n}: 둘째 세트에 있을 종이 아니다")
        if r["남은_잡"] or not r["답"] or not o["답"]:
            raise Q.Hold(f"{n}: 두 세트 가운데 하나에 답이 없다 (안 끝났거나 남은 구조가 없다) — 손으로 본다")
        if (w := Q.spread(o)) is not None and w <= Q.LIMIT:
            raise Q.Hold(f"{n}: 첫 세트의 폭이 {w:.3f} eV 라 늘릴 까닭이 없었다")
        a, b = ((x["답"]["G"], x["답"]["E"], x["답"]["이름표"]) for x in (o, r)); win = o if a[:2] < b[:2] else r
        done[n] = {**win, "두배": {"폭_eV": Q.spread(r), "첫_세트의_폭_eV": w, "답을_낸_세트": "첫" if win is o else "둘째"}}
        for x in (o, r):                                                  # G 가 똑같은 다른 구조는 두 세트를 합쳐서 본다 (규칙 8)
            done[n].setdefault("다른_세트의_값", {}).update({f"{'첫' if x is o else '둘째'} {k}": y for k, y in x["값"].items()} if x is not win else {})
    return [done.get(r["종"], r) for r in recs], list(done)


def values(base, recs, chain=None, step4=None):
    """종마다의 값 (Eh). base = 앞 기록의 '값_Eh' (3 단계 앞부분의 것 · 여섯째 확인이면 앞 판독의 것) · recs = 이 세트의 판독들. 받은 네 종의 폭은 사슬 길이의 기록에서, [Zn(H₂O)₅]·H₂O 는 4 단계에서 온다. 같은 종이 두 곳에 있으면 거부한다."""
    v, new = dict(base), B.taken(recs)
    if step4 is not None:
        x = P.values(step4["종"])["w5_out1"]; new["w5_out1"] = {"E": x["물속E"], "G": x["물속G"], "반지름E": x["반지름E"], "혼성E": x["혼성E"], "폭": Q.spread(next(r for r in step4["종"] if r["종"] == "w5_out1"))}
    if two := sorted(set(v) & set(new)):
        raise Q.Hold(f"{' · '.join(two)}: 두 기록에 다 있다")
    why = {r["종"]: r for r in recs if not r["답"]}; w = {**(widths(chain) if chain else {}), **{r["종"]: r["두배"]["폭_eV"] for r in recs if r.get("두배")}}
    for n, x in new.items():
        x.update({"폭": w[n]} if n in w else {}, **({"까닭": lost(why[n]), "센_수": Q.census(why[n], away)} if n in why else {}))
    return B.sane({**v, **new})


def arrange(v, ns):
    """바인더 하나의 배열들 → {'배열': {토막: 줄}, '토막': ΔG 가 낮은 것, '쓰는_배열', '배열_차' · '배열_폭' · '겹침', '떨어진_배열', '아직'}. 고른 토막의 줄은 맨 위에도 편다.
    겹침 = 저마다의 교환 에너지에 폭을 붙인 두 범위가 겹친다 (규칙 15 의 글 그대로: 차 ≤ 두 폭의 합). 두 배열에 함께 든 종을 지운 차의 폭은 늘 이보다 좁으므로, 그것으로 재도 겹치는 것은 다 들어 있다."""
    rows, gone, late = {}, {}, []
    for n in ns:
        x, f = v.get(cplx(n)) or {}, v.get(n + FIVE) or {}
        if x and x["E"] is None and x.get("까닭") == AWAY:
            gone[n] = x.get("센_수"); continue
        r = B.gap(v, EX(n))
        if None in r.values():
            late.append(n + (f" ({x['까닭']})" if x.get("까닭") else "")); continue
        five = B.gap(v, FV(n)); rows[n] = {**r, "전하": B.LIG[n][0], "다섯_더하기_하나": five["G"], "다섯_폭": five["폭"], "다섯_떨어짐": bool(f) and f["E"] is None and f.get("까닭") in (AWAY, SHAPE)}
        if f and f["E"] is None and not rows[n]["다섯_떨어짐"]:
            rows[n]["다섯_까닭"] = f.get("까닭") or "까닭이 안 적혔다"
    if late:                                                               # 배열 하나라도 안 끝났으면 그 바인더의 값을 내지 않는다
        return {"토막": None, "아직": late}
    if not rows:
        return {"토막": None, "떨어짐": gone}
    n = min(rows, key=lambda i: (rows[i]["G"], i)); o = [x for x in rows if x != n]; d = B.gap(v, EX(o[0]), EX(n)) if o else None; w = rows[n]["폭"] + rows[o[0]]["폭"] if o else None; close = bool(o) and not abs(d["G"]) > w
    return {**rows[n], "토막": n, "배열": rows, "쓰는_배열": [n] + o * close, "배열_차": abs(d["G"]) if o else None, "배열_폭": w, "겹침": close if o else None, "떨어진_배열": gone}


def table(v):
    """바인더마다의 교환."""
    return {ko: arrange(v, ns) for ko, ns in BINDERS}


def compare(v, a, b, so, ties=None):
    """토막 둘 (a − b) 에 여섯 조건을 건다 → {'토막', '말', '까닭', '차' (eV), '폭', '문턱', '확인' [[이름, 차, 넘었나] …], '견디는_옮김'}. 말 = 아직 · 갈리지 않는다 · 앞이 낫다 · 뒤가 낫다 · 아직 — 다섯 + 하나의 셈이 남았다 (LEFT · 어느 쪽인지 적지 않는다).
    앞이 낫다 = 앞의 토막으로 바꾸는 것이 더 유리하다. ties = {종: G 가 똑같은 다른 구조들} — 확인 단일점이 고른 구조에만 있어서, 이 짝의 식에 든 종에 하나라도 있으면 말하지 않는다 (규칙 8). 그 짝에 해당 없는 확인은 '확인' 에 넣지 않는다. 아직 안 낸 다섯 + 하나는 [이름, None, None], 그 꼴이 이완에서 안 남았으면 [이름, None, False] 다."""
    d = B.gap(v, EX(a), EX(b)); qa, qb = B.LIG[a][0], B.LIG[b][0]; out = {"토막": [a, b]}
    if None in d.values():
        return {**out, "말": "아직", "까닭": ["값이 다 모이지 않았다"], "차": None, "폭": None, "문턱": None, "확인": []}
    thr = max(MIXED if qa != qb else SAME, d["폭"]); s = math.copysign(1.0, d["G"]); far, same = (lambda x: x * s > thr), (lambda x: x * s > 0); sign = (qb > qa) - (qa > qb)      # +1 = –COO⁻ 가 앞 · −1 = 뒤 · 0 = 전하가 같다
    c = [["자유 에너지", d["G"], far(d["G"])], ["에너지", d["E"], same(d["E"])], ["다른 방법", d["혼성E"], same(d["혼성E"])]]; why = [f"차 {abs(d['G']):.2f} eV 가 문턱 {thr:.2f} eV 를 넘지 않는다"] * (not c[0][2]) + ["ΔE 와 ΔG 의 부호가 다르다"] * (not c[1][2]) + ["혼성 범함수에서 부호가 다르다"] * (not c[2][2])
    why += B.tied(ties, [cplx(a), b, a, cplx(b)])                         # [Zn(H₂O)₆]²⁺ 와 나온 물은 두 식에서 지워진다
    for (r, m), x in sorted(B.shifts(d, sign).items(), key=lambda q: (q[0][0] != "1.39" or q[0][1] != 0, q[0][0] != "2.10", -q[0][1])):
        if (r, m) == ("2.10", 0.0):
            continue                                                      # 첫째 확인이 그것이다
        c.append(["Zn 반지름" if not m else MOVED[r, 1 if m > 0 else -1], x, far(x)])
        why += [(f"Zn 반지름을 {r} Å 로 바꾸" if not m else f"–COO⁻ 를 {m:+.2f} eV 옮기" if r == "2.10" else f"Zn 반지름을 {r} Å 로 바꾸고 –COO⁻ 를 {m:+.2f} eV 옮기") + f"면 차가 {x:+.2f} eV 가 된다"] * (not c[-1][2])
    for k, e in zip(("황산 이온 ①", "황산 이온 ②"), so["옮길_두_끝_eV"] if sign else []):
        x = d["G"] + sign * e; c.append([k, x, far(x)]); why += [f"황산 이온에서 잰 어긋남의 끝 {e:+.2f} eV 를 –COO⁻ 에 걸면 차가 {x:+.2f} eV 가 된다"] * (not c[-1][2])
    win = "앞이 낫다" if s < 0 else "뒤가 낫다"; hold = min(abs(x) - thr for (r, m), x in B.shifts(d, sign).items() if m == 0) if sign * s < 0 and not why else None      # –COO⁻ 가 낫다는 말이 몇 eV 를 덜어 낼 때까지 남나 (두 반지름 가운데 작은 것)
    out.update({"차": d, "폭": d["폭"], "문턱": thr, "확인": c, "견디는_옮김": hold}); f5 = B.gap(v, FV(a), FV(b)); gone = [n for n in (a, b) if (v.get(n + FIVE) or {}).get("까닭") in (AWAY, SHAPE)]; c.append(["다섯 + 하나", f5["G"], None if f5["G"] is None else bool(same(f5["G"]) and f5["폭"] is not None and abs(f5["G"]) > f5["폭"])])
    if gone:
        c[-1][1:] = [None, False]
    if why:
        return {**out, "말": "갈리지 않는다", "까닭": why}
    if gone:
        return {**out, "말": "갈리지 않는다", "까닭": [f"다섯 + 둘째 껍질 하나의 꼴이 이완하면 남지 않는다 ({' · '.join(gone)})"]}
    if f5["G"] is None:
        return {**out, "말": LEFT, "견디는_옮김": None, "까닭": [f"{n} 의 다섯 + 하나를 못 냈다 ({y})" for n in (a, b) if (y := (v.get(n + FIVE) or {}).get("까닭"))]}
    if f5["폭"] is None:
        return {**out, "말": "아직", "까닭": ["다섯 + 하나의 훑기 폭을 못 쟀다 — 손으로 본다"]}
    if six := B.tied(ties, [a + FIVE, b + FIVE]):
        return {**out, "말": "갈리지 않는다", "까닭": six}
    if not c[-1][2]:
        return {**out, "말": "갈리지 않는다", "까닭": [f"다섯 + 둘째 껍질 하나로 세면 차가 {f5['G']:+.2f} eV 가 된다" if not same(f5["G"]) else f"다섯 + 둘째 껍질 하나로 세면 차 {f5['G']:+.2f} eV 가 폭 {f5['폭']:.2f} eV 를 넘지 않는다"]}
    return {**out, "말": win, "까닭": []}


APART = "배열에 따라 다르다"


def order(v, t, x, y, so, ties=None):
    """바인더 둘 → 말 하나. 쓰는 배열의 짝을 다 견줘서 모두 같은 말일 때만 그 말을 바인더의 말로 쓴다 (규칙 15). 한 짝이라도 '아직' 이거나 여섯째가 남았으면 전체도 그렇다 — 다른 짝의 말로 가려지지 않는다.
    수 (차 · 확인) 는 ΔG 가 낮은 배열끼리의 것이고, 배열이 둘이면 짝마다의 것을 '배열마다' 에 둔다. '배열_하나뿐' = 떨어져서 못 견준 배열이 있는 바인더 (그때의 말은 바인더의 말이 아니라 남은 배열의 말이다)."""
    a, b = t[x], t[y]; none = lambda say, why: {"말": say, "까닭": why, "차": None, "문턱": None, "확인": []}
    if a.get("떨어짐") or b.get("떨어짐"):
        return none("셈하지 않는다", [f"{' · '.join([*a.get('떨어짐', {}), *b.get('떨어짐', {})])}: 첫 배위권에 붙은 안정한 구조를 찾지 못했다"])
    if not a["토막"] or not b["토막"]:
        return none("아직", ["값이 다 모이지 않았다"])
    every = [compare(v, p, q, so, ties) for p in a["쓰는_배열"] for q in b["쓰는_배열"]]; main = every[0]; one = [ko for ko, d in ((x, a), (y, b)) if d["떨어진_배열"]]; tail = {"배열_하나뿐": one} if one else {}
    if len(every) == 1:
        return {**main, **tail}
    said = [e["말"] for e in every]; each = lambda q: [f"{e['토막'][0]} ↔ {e['토막'][1]}: {e['말']}" + (f" ({' · '.join(e['까닭'])})" if e["까닭"] else "") for e in every if q(e)]
    for late in ("아직", LEFT):                                           # 덜 끝난 것이 먼저다
        if late in said:
            return {**main, **tail, "말": late, "견디는_옮김": None, "까닭": each(lambda e: e["말"] == late), "배열마다": every}
    if len(set(said)) > 1:
        return {**main, **tail, "말": APART, "견디는_옮김": None, "까닭": each(lambda e: True), "배열마다": every}
    return {**main, **tail, "까닭": [*dict.fromkeys(w for e in every for w in e["까닭"])], "배열마다": every}


def rows(v):
    """순서와 상관없는 줄 — 3 단계 앞부분의 식과 이웃한 –COO⁻ 둘 (물이 둘 나온다)."""
    L = []
    for g, ko in (("so4", "황산 이온"), ("coo", "–COO⁻ (사슬 1)")):
        L += [(f"{ko}: 물 낀 쌍 → 맞닿은 쌍 (나온 물은 둘째 껍질에)", [g + "_w5_out1"], [g + "_w6x"], 0), (f"{ko}: 물 낀 쌍 → 맞닿은 쌍 + 물", [g + "_w5"], [g + "_w6x"], 1), (f"{ko}: 교환 (떨어진 이온에서)", [g + "_w5"], ["w6", g], 1)]
    L += [("–COO⁻ (사슬 1): 교환 (물 둘을 단 이온에서)", ["coo_w5"], ["w6", "coo_aq2"], 3)] + [(f"이웃한 –COO⁻ 둘 ({t}): 물 둘을 바꾸기", [f"paa3{t}_d_w4"], ["w6", f"paa3{t}_d"], 2) for t in ("rr", "mm")]
    return [{"식": n, **B.gap(v, (r, le, w)), "종": [*r, *le]} for n, r, le, w in L]


def judge(v, so, low=None, ties=None):
    """값 → 바인더의 표 · 짝마다의 말 · 그 밖의 식. so = 황산 이온의 확인 (zn_bind.sulfate) · low = 표지가 붙은 종 · ties = {종: G 가 똑같은 다른 구조들}."""
    t = table(B.sane(v)); names = [ko for ko, _ in BINDERS]
    return {"바인더": t, "황산_이온": so, "순서": [{"앞": x, "뒤": y, **order(v, t, x, y, so, ties)} for i, x in enumerate(names) for y in names[i + 1:]], "그_밖의_식": rows(v), "표지": {Q.LOWER: low or {}}}


def marked(j, ns):
    """토막 (들) 의 값에 든 종 가운데 '더 낮은 꼴이 남아 있을 수 있다' 가 붙은 것."""
    return [k for n in ns for k in (n, cplx(n), n + FIVE) if k in j["표지"][Q.LOWER]]


NONE = "이 모델과 탐색 조건에서 {} 가 물 한 분자를 대신한 안정한 첫 배위권 구조를 찾지 못했다"      # 규칙 23 의 문장 — '떨어진다 · 붙지 않는다' 로 넓혀 쓰지 않는다
WHAT = {"pvdf": "PVDF 의 F", "cell": "셀룰로스의 O"}


def gone_text(n, c):
    """떨어진 토막의 말과 센 수 다섯 (규칙 5 · 23)."""
    return NONE.format(WHAT.get(n, f"PAA ({n}) 의 O")) + (f" — {Q.told(c)}" if c else "")


def toy(gone=(), hole=(), bias=0.0, five=None, low=(), **k):
    """만든 판독 (시험용) — 바인더마다 e (ΔE eV) · g (ΔG 의 전자 몫 · 없으면 e) · hy (혼성) · rz (Zn 반지름을 바꾼 값) · w (착물의 폭) · other (다른 배열이 더 높은 만큼) 를 coo= · acid= · pvdf= · cell= 로 준다. bias = 황산 이온에서 우리 방법이 음이온을 더 좋아하는 양. gone = 이완에서 떨어진 토막 · hole = 아직 없는 토막 · low = 표지를 붙일 종 · five = {바인더: 다섯 + 하나의 ΔG (None 이면 그 꼴이 이완에서 안 남은 것)}. 말과 까닭은 judge 가 쓴 그대로다."""
    v = {n: dict.fromkeys(K, 0.0) | {"폭": 0.0} for n in ("w6", "h2o", "w5_out1", "so4_w6x")}
    v["so4_w5_out1"] = {**dict.fromkeys(K, (B.EXP - bias) / P.EV), "폭": 0.01}
    for (ko, ns), kw, e0 in zip(BINDERS, ("coo", "acid", "pvdf", "cell"), (-0.45, 0.05, 0.35, 0.12)):
        x = {"e": e0, **k.get(kw, {})}
        for i, n in enumerate(ns):
            up, c = (0.0 if i == 0 else x.get("other", 0.06)), cplx(n); v[n] = {**dict.fromkeys(K, 0.0), "폭": 0.01}
            e = {"E": x["e"], "G": x.get("g", x["e"]) - P.STD_W, "반지름E": x.get("rz", x["e"]), "혼성E": x.get("hy", x["e"])}
            v[c] = {**dict.fromkeys(K), "폭": None, "까닭": AWAY, "센_수": {"본_것": 12, "남은_것": 0, "떨어진_것": 12, "다른_꼴": 0, "실패": 0}} if n in gone else {**{q: (y + up) / P.EV for q, y in e.items()}, "폭": x.get("w", 0.02)}
            if n in hole:
                del v[c]
            if five and ko in five:
                v[n + FIVE] = {**dict.fromkeys(K), "폭": None, "까닭": SHAPE} if five[ko] is None else {**dict.fromkeys(K, 0.0), "G": (five[ko] - P.STD_W + up) / P.EV, "폭": 0.02}
    return {"schema": SCHEMA, "세트": TOY, "봉인": Q.seal_of(TOY, P.REPO), "종": [], **judge(v, B.sulfate(B.gap(v, B.PAIR["so4"])), {n: "앞선 절반만 봤으면 0.070 eV 를 놓쳤을 것이다" for n in low}), "G 가 똑같은 다른 구조": {}, "두_배로_늘린_종": {},
            "물을_사이에_둔_쌍": {"so4_w6x": {"본_것": 20, "수소_결합이_있는_것": 18, "답이_바뀌었나": False, "더_곧은_각에서도_같은_답": True, "더_곧은_각의_남은_것": 15}},
            "고른_구조": {n: {"고른_세트": TOY, "이름표": "A1", "잡": "fq", "E": 0.0, "G": 0.0} for n in TOYS if n not in {cplx(g) for g in gone}}, "값_Eh": v}


TOY = "zn_step3b_2026_12_30"                                             # 만든 판독이 읽었다고 적는 세트 (봉인이 저장소에 있어야 받는 문을 지난다)
TOYS = [*GIVEN, *SETS["zn_step3b"], "cell_w5", "cell", "so4_w5_out1", "so4_w6x"]


def toy_closed(change=None, **k):
    """만든 판독을 확정 기록의 꼴로 (시험용) — 페이지 · 그림 · 자료가 받는 문을 지난다. change = 확정하기 전에 손댈 것."""
    d = toy(**k)
    if change:
        change(d)
    return Q.close(d, KIND, {TOY: Q.seal_of(TOY, P.REPO)})


def toy_kept(d, gone=()):
    """만든 구조 폴더 (시험용) — 3 단계의 종마다 시작 구조 하나와 INDEX.json. 이완한 구조가 아니다 — 원자 수 · 전하 · 붙은 꼴만 제 것이다. gone = 이완에서 떨어져 구조가 없는 종."""
    import io, json, tarfile  # noqa: E401
    os.makedirs(d); raw = os.path.join(P.REPO, "db/raw/zn_step3b_starts_2026_12_29/structures.tar.xz"); st = os.path.join(P.REPO, "db/inputs/zn_step3a_2026_12_28/starts"); two = os.path.join(P.REPO, "db/structures/zn_step2_interim_2026_12_29"); got = {}
    with tarfile.open(raw) as z:
        for m in z:
            if m.isfile() and m.name.split("/")[0] not in got:
                got[m.name.split("/")[0]] = z.extractfile(m).read()
    for f in sorted(os.listdir(st)):
        got.setdefault(f.split("__")[0], open(os.path.join(st, f), "rb").read())
    got.update({n: open(os.path.join(two, n + ".xyz"), "rb").read() for n in ("paa3rr_h", "paa3rr_m", "zn_paa3rr_m")}); got["zn_paa3rr_h"] = got["zn_paa3mm_h"]; ix = {}
    for n in TOYS:
        if n in gone:
            ix[n] = {"없음": "이완하면 떨어진다"}; continue
        open(os.path.join(d, n + ".xyz"), "wb").write(got[n]); ix[n] = {"파일": n + ".xyz", "세트": TOY, "이름표": "A1", "잡": n + "__A1_opt", "파일_sha256": hashlib.sha256(got[n]).hexdigest()}
    json.dump({"종": ix}, io.open(os.path.join(d, "INDEX.json"), "w", encoding="utf-8"), ensure_ascii=False)


def show(r):
    if "바인더" not in r:
        return ["→ " + r["말"]] + ["  " + x for x in r["까닭"]] + ["  (값은 다 모인 뒤에 한꺼번에 낸다)"]
    f = lambda x: "     —" if x is None else f"{x:+7.3f}"; w = lambda x: "   —" if x is None else f"{x:.3f}"; L = ["물 하나를 바인더로 바꾸기 (eV · 음수 = 바인더가 좋다)       ΔE      ΔG    ΔE[Zn 1.39 Å]  혼성 ΔE   폭"]
    for k, x in r["바인더"].items():
        if "떨어짐" in x:
            L += [f"  {k:<14s} {gone_text(n, c)}" for n, c in x["떨어짐"].items()]; continue
        if "아직" in x:
            L.append(f"  {k:<14s} 아직 — " + " · ".join(x["아직"])); continue
        L += [f"  {k if n == x['토막'] else '':<14s} {n:<28s} " + "  ".join(f(y[c]) for c in K) + f"   {w(y['폭'])}" + ("  ⚑" if marked(r, [n]) else "") for n, y in sorted(x["배열"].items(), key=lambda q: q[0] != x["토막"])]
        L += ([f"                 두 배열의 차 {x['배열_차']:.3f} eV · 두 폭의 합 {x['배열_폭']:.3f} → " + ("겹친다 — 둘 다 견준다" if x["겹침"] else "겹치지 않는다 — 낮은 쪽만 쓴다")] if x["겹침"] is not None else []) + [f"                 {gone_text(n, c)}" for n, c in x["떨어진_배열"].items()]
    L += ["", "그 밖의 식 (바인더 순서와 상관없다 · 물이 나오는 수가 다르면 서로 견주지 않는다)"] + [f"  {x['식']:<48s} " + "  ".join(f(x[c]) for c in K) + f"   {w(x['폭'])}" + "  ⚑" * any(n in r["표지"][Q.LOWER] for n in x["종"]) for x in r["그_밖의_식"]]
    L += ["", "황산 이온: " + r["황산_이온"]["글"] + "  ⚑" * any(n in r["표지"][Q.LOWER] for n in ("so4_w5_out1", "so4_w6x")), "바인더 짝 (앞 − 뒤)"]
    for x in r["순서"]:
        d = x["차"]; L.append(f"  {x['앞']} ↔ {x['뒤']}: " + (f"ΔΔG {d['G']:+.3f} eV (문턱 {x['문턱']:.2f}) → " if d else "") + x["말"] + (" (" + " · ".join(x["까닭"]) + ")" if x["까닭"] else "") + (f" · –COO⁻ 를 {x['견디는_옮김']:.2f} eV 까지 덜어 내도 차가 문턱을 넘는다" if x.get("견디는_옮김") and x["말"] in WIN else "") + (f" · {' · '.join(x['배열_하나뿐'])} 는 배열 하나만 남아 그 배열의 말이다" if x.get("배열_하나뿐") else "") + "  ⚑" * bool(marked(r, [n for e in x.get("배열마다") or [x] for n in e.get("토막") or []])))
    return L + [f"  ⚑ {Q.LOWER} — {n}: {x}" for n, x in r["표지"][Q.LOWER].items()] + ["  ⛔ 절대값으로 쓰지 않는다 · '붙잡는다' 가 아니라 '물 하나를 바꾸는 것이 … 만큼 유리하다' 로만 쓴다 · 이웃한 –COO⁻ 둘은 물이 둘 나와 이 순서에 넣지 않는다"]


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

    def refuses(f, exc=P.Refuse, word=""):
        try:
            f()
        except exc as x:
            return word in str(x)
        return False
    IN = os.path.join(P.REPO, "db/inputs"); near = lambda x, y: x is not None and abs(x - y) < 1e-9
    first = lambda st, n: P.read_xyz(os.path.join(IN, st, "starts", sorted(f for f in os.listdir(os.path.join(IN, st, "starts")) if f.startswith(n + "__"))[0]))
    # ① 이름
    want = {"paa3rr_h": ("L", 0, 32, "free"), "paa3mm_m": ("L", -1, 31, "free"), "zn_paa3rr_m": ("ZnL", 1, 47, "w5o0_O1"), "zn_paa3mm_h": ("ZnL", 2, 48, "w5o0_O1h"), "paa3rr_m_w4_out1": ("ZnL", 1, 47, "w4o1_O1"),
            "paa3mm_h_w4_out1": ("ZnL", 2, 48, "w4o1_O1h"), "pvdf_w5": ("ZnL", 2, 39, "w5o0_F1"), "paa3rr_d_w4": ("ZnL", 0, 43, "w4o0_O1+1"), "paa3mm_d": ("L", -2, 30, "free")}
    chk(all((x["kind"], x["q"], B.n_atoms(x), x["main"]) == w for n, w in want.items() for x in [B.parse(n)]), "이름: 갈래 · 전하 · 원자 수 · 주 꼴 (2 단계의 이름과 앞부분의 이름을 다 읽는다)")
    chk(all(refuses(lambda n=n: parse(n), ValueError) for n in ("zn_paa3rr_m_w4_out1", "zn_pvdf", "paa3rr_m_w5", "paa4rrr_m", "paa3rr", "")), "⛔음성: 모르는 이름을 거부")
    chk(all(B.n_atoms(parse(n)) == S.n_atoms(S.parse_name(n)) and parse(n)["q"] == S.parse_name(n)["q"] for t in ("rr", "mm") for s in "hm" for n in (f"paa3{t}_{s}", f"zn_paa3{t}_{s}")), "이름: 원자 수 · 전하가 2 단계 도구의 것과 같다")
    chk(of("x/zn_step3b_2026_12_30") == SETS["zn_step3b"] and all(refuses(lambda n=n: of(n)) for n in ("zn_step3b", "zn_step3a_2026_12_28", "zn_step3b_2026_12_3")), "⛔음성: 세트 이름은 앞 이름 + 날짜일 때만")
    # ② 놓기 — rdkit 없이 (0 단계 폴더의 rr 토막을 돌린 것)
    real, base = S.rd_ligand, T.read_xyz(os.path.join(IN, "zn_binder_cluster_2026_12_23", "starts", "paa3_coo_rr.xyz"))

    def fake(sp, seed):
        r = random.Random(seed); ax, an = T.rand_unit(r), r.uniform(0, 6); at = [(e, T.rot(ax, an, p)) for e, p in base]
        ion = next(i for i, (e, p) in enumerate(at) if e == "C" and len([1 for f, q in at if f == "O" and T.bonded("C", p, "O", q)]) == 2 and not any(f == "H" and T.bonded("O", o, "H", q) for g, o in at if g == "O" and T.bonded("C", p, "O", o) for f, q in at))
        o = [i for i, (e, p) in enumerate(at) if e == "O" and T.bonded("C", at[ion][1], "O", p)]; fr = [ion] + o
        if sp["state"] == "h":                                            # –COO⁻ 의 둘째 산소에 H 를 달아 산으로
            at = at + [("H", T.add(at[o[1]][1], T.mul(T.unit(T.sub(at[o[1]][1], at[ion][1])), 0.97)))]
        return [at[i] for i in fr] + [at[i] for i in range(len(at)) if i not in fr]
    S.rd_ligand = fake
    try:
        for n in ("zn_paa3mm_m", "zn_paa3mm_h", "paa3rr_m_w4_out1", "paa3rr_h_w4_out1"):
            sp = parse(n); at = [B.place(sp, 100 + i) for i in range(12)]
            chk(all(len(x) == B.n_atoms(sp) for x in at) and sum(B.shape(x) == sp["main"] for x in at) >= 10 and at[0] == B.place(sp, 100) != at[1], f"놓기 {n}: 원자 수 · 주 꼴 · 같은 씨앗은 같다")
        a, sd = S.parse_name("zn_paa3mm_h"), S.seed_of("zn_paa3mm_h", "A", 3)
        chk(B.place(parse("zn_paa3mm_h"), sd) == S.put_zn(fake(a, sd), random.Random(sd + 1)) and B.place(parse("paa3mm_h"), sd) == fake(a, sd), "놓기: 2 단계 도구와 같은 씨앗이면 같은 시작이다")
        x = [B.place(parse("paa3rr_m_w4_out1"), i) for i in range(25)]
        chk(all(abs(T.dist(y[0][1], y[2][1]) - 2.10) < 1e-9 for y in x), "놓기: 다섯 + 하나도 가운데 단위의 산소 (토막의 둘째 원자) 를 2.10 Å 에 둔다")
        chk(B.shape(first("zn_step2a_2026_12_24", "zn_paa3rr_m")) == "w5o0_O1" and B.shape(first("zn_step2d_2026_12_28", "zn_paa3rr_h")) == "w5o0_O1h", "꼴: 2 단계에서 고른 착물이 여기 주 꼴과 같은 이름을 얻는다")
        # ③ 식 하나 · 표준 상태
        ev = P.EV; nan = float("nan"); E = lambda e, w=0.01, **k: {"E": e / ev, "G": (e + 0.5) / ev, "반지름E": (e - 1.0) / ev, "혼성E": (e - 5.0) / ev, "폭": w, **k}; chk((SAME, MIXED, DELTA) == (Q.LIMIT, Q.CHARGED, Q.SHIFT["2.10"]), "수: 문턱 둘과 옮기는 크기가 개정 10 의 수와 같다")
        v = {"w6": E(-60.0), "h2o": E(-10.0), "so4": E(-20.0), "so4_w5": E(-71.0), "so4_w6x": E(-80.5), "so4_w5_out1": E(-80.4), "coo": E(-30.0), "coo_w5": E(-80.7), "coo_w6x": E(-90.0), "coo_w5_out1": E(-90.2), "coo_aq2": E(-50.6), "cell": E(-40.0), "cell_w5": E(-89.9)}
        r = B.gap(v, (["coo_w5"], ["w6", "coo_aq2"], 3)); chk(near(r["E"], -80.7 - 30.0 + 60.0 + 50.6) and near(r["G"], r["E"] + 0.5 * (4 - 2) + 2 * P.STD_1M + 3 * P.STD_W) and near(r["반지름E"], r["E"] - 1.0 + 1.0), "식: 물 셋이 나오면 분자가 둘 는다 → 1 M 몫 둘 + 물의 농도 몫 셋 · 물과 맨 이온은 반지름을 바꿔도 같은 값")
        R_ = {x["식"]: x for x in rows(v)}; one, two = (next(x for k, x in R_.items() if k.startswith("황산 이온: 물 낀 쌍 → 맞닿은 쌍 " + q)) for q in "+("); T3 = {x["식"].replace("–COO⁻:", "–COO⁻ (사슬 1):").replace(" · 카드의 식", ""): x for x in B.table(v)}
        chk(near(one["G"], one["E"] + 0.5 + 0.0820 + 0.1031) and near(two["G"], two["E"]) and near(B.gap(v, EX("cell"))["G"], 0.1 + 0.1031), "식: 물 하나가 더 나오면 +0.185 eV · 조성이 같으면 0 · 카드의 교환식은 +0.103 eV (카드 2 절)")
        chk(len([k for k in R_ if k in T3]) == 7 and all(near(R_[k][q], T3[k][q]) for k in R_ if k in T3 for q in (*K, "폭")) and [x["식"] for x in rows(v)][-1].startswith("이웃한") and rows(v)[-1]["G"] is None, "식: 앞부분 도구의 표와 같은 값 · 같은 폭 · 이웃한 –COO⁻ 둘은 아직이면 빈칸")
        # ④ 배열 둘 · 떨어진 것 (규칙 5 · 15)
        b0 = {**v, "w5_out1": E(-60.2), "pvdf": E(-40.0), "pvdf_w5": E(-89.7), "paa3rr_h": E(-40.0), "zn_paa3rr_h": E(-90.05), "paa3mm_h": E(-40.0), "zn_paa3mm_h": E(-90.04), "paa3rr_m": E(-40.0), "zn_paa3rr_m": E(-90.6), "paa3mm_m": E(-40.0), "zn_paa3mm_m": E(-90.7)}; t = table(b0); m, h, f_ = t["PAA –COO⁻"], t["PAA –COOH"], t["PVDF"]
        chk(m["토막"] == "paa3mm_m" and near(m["배열_차"], 0.1) and near(m["배열_폭"], 0.04) and m["겹침"] is False and m["쓰는_배열"] == ["paa3mm_m"] and near(m["E"], -0.7) and m["전하"] == -1 and near(m["배열"]["paa3rr_m"]["E"], -0.6), "배열: 두 배열의 차가 두 폭의 합보다 크면 ΔG 가 낮은 쪽만 쓴다")
        chk(h["토막"] == "paa3rr_h" and near(h["배열_차"], 0.01) and h["겹침"] is True and h["쓰는_배열"] == ["paa3rr_h", "paa3mm_h"] and f_["겹침"] is None and f_["쓰는_배열"] == ["pvdf"] and near(f_["폭"], 0.02), "배열: 폭을 붙인 두 범위가 겹치면 둘 다 쓴다 · 배열이 하나인 바인더")
        ov = lambda d_, a_=0.0, b_=0.0: (lambda x_: (x_["겹침"], round(x_["배열_폭"], 9), B.gap({**v0, "zn_paa3mm_h": {**v0["zn_paa3mm_h"], "폭": b_}}, EX("paa3mm_h"), EX("paa3rr_h"))["폭"]))(table({**v0, "zn_paa3rr_h": E(-90.05, a_), "zn_paa3mm_h": E(-90.05 + d_, b_)})["PAA –COOH"]); v0 = {n_: {**y_, "폭": 0.0} for n_, y_ in b0.items()}
        chk(ov(0.040, 0.02236, 0.02236)[:2] == (True, 0.04472) and ov(0.0448, 0.02236, 0.02236)[0] is False and ov(0.04, 0.02, 0.0)[0] is False, "배열: 겹침은 승인된 글대로 두 범위로 잰다 — 차 0.040 이 차의 폭 (0.0316) 은 넘어도 두 폭의 합 (0.0447) 안이면 겹친다")
        x = table({k: y for k, y in b0.items() if k != "zn_paa3mm_h"})["PAA –COOH"]; chk(x == {"토막": None, "아직": ["paa3mm_h"]}, "⛔음성: 배열 하나가 안 끝났으면 그 바인더의 값을 내지 않는다")
        N_ = {"본_것": 9, "남은_것": 0, "떨어진_것": 9, "다른_꼴": 0, "실패": 0}; off = lambda why, *n: {**b0, **{q: {**dict.fromkeys(K), "폭": None, "까닭": why, "센_수": N_} for q in n}}; p1 = "손으로 본다: ✗ 양성자 이동"
        x, y = table(off(AWAY, "zn_paa3rr_h"))["PAA –COOH"], table(off(AWAY, "zn_paa3rr_h", "zn_paa3mm_h"))["PAA –COOH"]; chk(x["토막"] == "paa3mm_h" and x["떨어진_배열"] == {"paa3rr_h": N_} and x["배열_차"] is None and y == {"토막": None, "떨어짐": {"paa3rr_h": N_, "paa3mm_h": N_}}, "떨어짐: 배열 하나만 떨어졌으면 남은 배열을 쓰고 센 수를 적는다 · 다 떨어졌으면 값이 없다")
        chk(all(table(off(why, "pvdf_w5"))["PVDF"] == {"토막": None, "아직": [f"pvdf ({why})"]} for why in (p1, SHAPE)), "⛔음성: 하나도 안 남은 까닭에 양성자 이동이나 다른 꼴이 섞이면 '떨어진다' 가 아니라 '아직' 이다")
        R5_ = lambda *w_, n_="pvdf_w5", **k_: {"종": n_, "답": None, "값": {}, "남은_구조": {}, "고른_것": {"카드": {"이완": {"A": [f"A{i}" for i in range(len(w_))], "B": []}, "진동": {"A": [], "B": []}}}, "버린_것": {**{f"opt A{i}": x_ for i, x_ in enumerate(w_)}, **k_}}; L_ = lambda *w_, **k_: lost(R5_(*w_, **k_)); g_ = "꼴이 바뀜 (w5o0_-)"      # 이완한 것마다의 까닭 → 답이 없는 판독
        chk(L_(g_, "꼴이 바뀜 (w4o1_-)") == AWAY and L_(g_, "꼴이 바뀜 (w5o0_F2)") == L_("꼴이 바뀜 (w5o0_O1h)") == SHAPE and L_(g_, "✗ 양성자 이동") == p1 and "허수" in L_(g_, "허수 모드가 남는다") and L_().endswith("안 적혔다") and L_(g_, **{"sp A9": "단일점 실패"}).endswith("단일점 실패"), "답이 없는 까닭: 다 떠났을 때만 '떨어짐' · 꼴만 바뀐 것 · 실패가 섞인 것 (단일점이라도) · 이완한 것이 하나도 없는 것을 가른다")
        chk(all(empty(R5_(w_, n_=n_)) is y_ for n_, w_, y_ in (("pvdf_w5", g_, True), ("pvdf_w5", "꼴이 바뀜 (w5o0_F2)", False), ("pvdf_w5", "✗ 양성자 이동", False), ("pvdf", g_, False), ("pvdf_w4_out1", "꼴이 바뀜 (w4o1_F2)", True), ("pvdf_w4_out1", "허수 모드", False))), "답이 없어도 되는 종: 토막이 다 떨어진 착물과 꼴이 하나도 안 남은 다섯 + 하나뿐이다")
        x = table({**b0, "pvdf_w4_out1": E(-90.0)}); chk(near(x["PVDF"]["다섯_더하기_하나"], -90.0 - 10.0 + 60.2 + 40.0 + P.STD_W) and near(x["PVDF"]["다섯_폭"], 0.02) and x["셀룰로스"]["다섯_더하기_하나"] is None, "표: 다섯 + 하나의 셈은 양쪽 다 그 꼴에서 — [Zn(H₂O)₅]·H₂O 를 기준으로")
        x = [table({**b0, "pvdf_w4_out1": {**dict.fromkeys(K), "폭": None, "까닭": w_}})["PVDF"] for w_ in (SHAPE, p1)]; chk(x[0]["다섯_떨어짐"] is True and "다섯_까닭" not in x[0] and x[1]["다섯_떨어짐"] is False and x[1]["다섯_까닭"] == p1 and f_["다섯_떨어짐"] is False, "표: 다섯 + 하나의 꼴이 안 남은 것 · 계산이 안 된 것 · 아직 안 돌린 것을 가른다")

        # ⑤ 짝 하나의 여섯 조건 (규칙 7 · 11 · 12 · 14 · 16)
        def W_(x, y=0.0, a="paa3rr_h", b="pvdf", w=(0.0, 0.0, 0.0, 0.0), five=None, w5=(0.0, 0.0), **k):
            """토막 a · b 로 물 하나를 바꾸는 ΔG 가 x · y eV 인 값들. w = 폭 (착물 a · 맨 a · 착물 b · 맨 b) · five = (a · b 의 다섯 + 하나 ΔG) · k = ea · ra · ha (a 의 ΔE · 반지름 · 혼성)."""
            z = dict.fromkeys(K, 0.0); q = {n: {**z, "폭": 0.0} for n in ("w6", "h2o", "w5_out1")}; q[a], q[b] = {**z, "폭": w[1]}, {**z, "폭": w[3]}
            q[cplx(a)] = {"G": (x - P.STD_W) / ev, "E": k.get("ea", x) / ev, "반지름E": k.get("ra", k.get("ea", x)) / ev, "혼성E": k.get("ha", x) / ev, "폭": w[0]}; q[cplx(b)] = {"G": (y - P.STD_W) / ev, "E": y / ev, "반지름E": y / ev, "혼성E": y / ev, "폭": w[2]}
            if five:
                q[a + FIVE], q[b + FIVE] = ({**z, "G": (g - P.STD_W) / ev, "폭": s} if g is not None else {**dict.fromkeys(K), "폭": None, "까닭": SHAPE} for g, s in zip(five, w5))
            return q
        OK_ = {"옮길_두_끝_eV": []}; C_ = lambda *z, so=OK_, ties=None, **k: compare(W_(*z, **k), k.get("a", "paa3rr_h"), k.get("b", "pvdf"), so, ties); say = lambda *z, **k: C_(*z, **k)["말"]; why = lambda *z, **k: " ".join(C_(*z, **k)["까닭"]); M_ = {"a": "paa3rr_m"}
        chk(say(-0.2) == say(0.2) == LEFT and not any(w_ in LEFT for w_ in ("낫다", "유리", "앞", "뒤")) and C_(-0.6, **M_)["말"] == LEFT and C_(-0.6, **M_)["견디는_옮김"] is None and say(-0.2, five=(-0.1, 0.1)) == "앞이 낫다" and [q[0] for q in C_(-0.2)["확인"]] == ["자유 에너지", "에너지", "다른 방법", "Zn 반지름", "다섯 + 하나"] and [q[0] for q in C_(-0.9, so={"옮길_두_끝_eV": [0.2, 0.1]}, **M_)["확인"]] == list(CHECKS) and len(C_(-0.2, so={"옮길_두_끝_eV": [0.2, 0.1]})["확인"]) == 5, "짝: 음수 쪽이 낫다 · 다섯 + 하나가 없으면 남았다고만 적는다 (어느 쪽인지 싣지 않는다) · 해당 없는 확인은 넣지 않는다")
        chk("문턱 0.05" in why(-0.0499) and why(-0.0501) == "" and "문턱 0.10" in why(-0.0999, **M_), "짝 ①: 문턱 0.05 eV · 전하가 다르면 0.10")
        chk("문턱 0.06" in why(-0.056, w=(0.04, 0, 0.04, 0)) and why(-0.058, w=(0.04, 0, 0.04, 0)) == "" and "문턱 0.08" in why(-0.079, w=(0.04, 0, 0, 0.04)) and why(-0.081, w=(0.04, 0, 0, 0.04)) == "" and "문턱 0.08" in why(-0.079, w=(0, 0.04, 0.04, 0)), "짝 ①: 폭은 네 종의 제곱합의 제곱근과 한쪽으로 미는 합 가운데 큰 것 — 문턱보다 넓으면 그것이 문턱이다")
        chk("ΔE 와" in why(-0.2, ea=0.01, ra=0.01) and "혼성" in why(-0.2, ha=0.01), "짝 ② ③: ΔE · 혼성의 부호가 다르면 갈리지 않는다")
        chk("1.39 Å 로 바꾸면 차가 -0.04" in why(-0.2, ra=-0.04) and why(-0.2, ra=-0.06) == "" and "1.39" in why(-0.2, ra=0.2) and "+0.04" not in why(-0.2, ea=-0.3, ra=-0.14) and "-0.04" in why(-0.2, ea=-0.3, ra=-0.14), "짝 ④: 반지름을 바꾼 ΔE 의 차만큼 ΔG 를 옮긴다")
        chk("+0.38 eV 옮기면 차가 -0.09" in why(-0.47, **M_) and why(-0.49, **M_) == "" and "-0.38 eV 옮기면 차가 +0.09" in why(0.47, **M_) and why(0.49, **M_) == "", "짝 ⑤: –COO⁻ 를 두 방향으로 0.38 eV 옮긴다 — 유리하다는 말도 불리하다는 말도 견뎌야 한다")
        chk("1.39 Å 로 바꾸고 –COO⁻ 를 +0.30 eV 옮기면 차가 -0.09" in why(-0.49, ra=-0.39, **M_) and why(-0.49, ra=-0.41, **M_) == "" and why(0.0, -0.49, a="pvdf", b="paa3rr_m") == "" and "-0.09" in why(-0.47, 0.0, **M_) and "+0.09" in why(0.0, -0.47, a="pvdf", b="paa3rr_m"), "짝 ④ ⑤: 두 보정을 함께 건다 (1.39 Å 에서는 0.30 eV) · –COO⁻ 가 뒤에 와도 같은 말이다")
        e_ = lambda *q: {"옮길_두_끝_eV": list(q)}; chk("+0.75 eV 를 –COO⁻ 에 걸면 차가 -0.05" in why(-0.8, so=e_(0.75, 0.65), **M_) and why(-0.8, so=e_(0.35, 0.25), **M_) == "" and why(-0.2, so=e_(9.0, 8.0)) == "" and "-0.60" in why(0.65, so=e_(-0.60, -0.70), **M_), "짝: 황산 이온의 두 끝을 따로 건다 (0.38 과 더하지 않는다) · 전하가 같은 짝에는 걸지 않는다")
        h_ = lambda *z, **k: C_(*z, **k)["견디는_옮김"]; f6 = dict(five=(-0.3, 0.3)); f7 = dict(five=(0.3, -0.3)); chk(near(h_(-0.6, **M_, **f6), 0.5) and near(h_(-0.6, ra=-0.5, **M_, **f6), 0.4) and near(h_(0.0, -0.6, a="pvdf", b="paa3rr_m", **f7), 0.5) and h_(0.6, **M_, **f7) is h_(-0.6, **f6) is h_(-0.05, **M_) is None, "짝: –COO⁻ 가 낫다는 말이 몇 eV 를 덜어 낼 때까지 남는지 (두 반지름 가운데 작은 것 · –COO⁻ 가 나은 짝에서만)")
        chk("세면 차가 +0.10" in why(-0.2, five=(0.1, 0.0)) and "폭 0.06 eV 를 넘지 않는다" in why(-0.2, five=(-0.05, 0.0), w5=(0.04, 0.04)) and why(-0.2, five=(-0.07, 0.0), w5=(0.04, 0.04)) == "" and C_(-0.2, five=(-0.1, 0.0), w5=(None, 0.0))["말"] == "아직", "짝 ⑥: 다섯 + 하나는 부호가 같고 제 폭보다 커야 한다 · 폭을 못 쟀으면 아직이다")
        x = C_(-0.2, five=(None, 0.1)); chk(x["말"] == "갈리지 않는다" and x["까닭"] == ["다섯 + 둘째 껍질 하나의 꼴이 이완하면 남지 않는다 (paa3rr_h)"] and x["확인"][-1] == ["다섯 + 하나", None, False] and "0.05" in why(-0.01, five=(None, 0.1)) and "남지 않는다" not in why(-0.01, five=(None, 0.1)), "짝 ⑥: 그 꼴이 안 남으면 넘지 못한 것이다 · 앞의 다섯에서 막힌 짝에는 적지 않는다")
        x = compare({**W_(-0.2), "pvdf_w4_out1": {**dict.fromkeys(K), "폭": None, "까닭": p1}}, "paa3rr_h", "pvdf", OK_); chk(x["말"] == LEFT and "양성자" in x["까닭"][0] and x["확인"][-1] == ["다섯 + 하나", None, None], "⛔음성: 다섯 + 하나가 계산이 안 돼 없으면 '꼴이 안 남는다' 로 적지 않는다")
        tw_ = [(-1.0, -0.19 / ev, "B3")]; t_ = lambda n_, **k_: C_(-0.2, ties={n_: tw_, "없는_종": tw_}, five=(-0.1, 0.1), **k_); chk(all(t_(n_)["말"] == "갈리지 않는다" and n_ in t_(n_)["까닭"][0] for n_ in ("zn_paa3rr_h", "paa3rr_h", "pvdf_w5", "pvdf", "paa3rr_h_w4_out1", "pvdf_w4_out1")) and t_("w6")["말"] == t_("cell_w5")["말"] == "앞이 낫다" and C_(-0.2, ties={"zn_paa3rr_h": []}, five=(-0.1, 0.1))["말"] == "앞이 낫다", "짝: 식에 든 종에 G 가 똑같은 다른 구조가 있으면, ΔE 의 부호가 그대로여도 (반지름 · 혼성의 값이 없으므로) 말하지 않는다 (규칙 8) · 지워지는 종과 이 짝에 없는 종은 묻지 않는다")
        chk(all(compare({n: (dict(y, **{k: None}) if n == "zn_paa3rr_h" else y) for n, y in W_(-0.2).items()}, "paa3rr_h", "pvdf", OK_)["말"] == "아직" for k in (*K, "폭")), "⛔음성: 값이나 폭이 하나라도 없으면 '아직'")

        def agree(n=3000):
            """만든 짝마다 — 확인을 다 넘은 것과 '갈리지 않는다' 가 아닌 것이 같은가. 넘지 못한 확인의 수가 까닭의 수와 같은가 (다섯 + 하나는 앞의 다섯을 넘은 뒤에만 센다)."""
            r_, seen = random.Random(7), set()
            for _ in range(n):
                g = lambda: round(r_.uniform(-0.9, 0.9) * r_.choice((0.15, 1.0)), 3); w = [r_.choice((0.01, 0.12)) for _ in range(4)]; f5 = None if r_.random() < 0.3 else (r_.choice((None, g(), g(), g())), g()); a, b = r_.choice((("paa3rr_m", "pvdf"), ("pvdf", "paa3rr_m"), ("paa3rr_h", "pvdf"))); x = g(); q = compare(W_(x, 0.0, a, b, w, f5, (0.02, 0.05), ea=x + r_.choice((0, 0, g())), ha=x + r_.choice((0, 0, g())), ra=x + r_.choice((0, g()))), a, b, r_.choice((OK_, e_(0.3, 0.1), e_(-0.1, -0.3))))
                no = [k for k, _, y in q["확인"] if y is False]; core = [k for k in no if k != "다섯 + 하나"]
                if (q["말"] == "갈리지 않는다") != bool(no) or len(q["까닭"]) != (len(core) if core else len(no)):
                    return False
                seen |= {*no, q["말"]}
            return len(seen) == len(CHECKS) + 4
        chk(agree(), "짝: 확인마다의 답이 말과 늘 맞는다 — 만든 짝 3,000 개 (열한 확인이 다 한 번은 막았고 말 넷이 다 나왔다)")
        # 바인더의 말 — 배열이 둘일 때 (규칙 15)
        ALL = {"PAA –COO⁻": -0.4, "PAA –COOH": 0.0, "PVDF": 0.4, "셀룰로스": 0.2}; pr = lambda j, x, y: next(p for p in j["순서"] if (p["앞"], p["뒤"]) == (x, y)); near2 = dict(acid=dict(e=0.05, other=0.02)); j1, j2 = toy(five=ALL, **near2), toy(five=ALL, acid=dict(e=0.284, other=0.025))
        a1, a2 = pr(j1, "PAA –COOH", "PVDF"), pr(j2, "PAA –COOH", "PVDF"); chk(a1["말"] == "앞이 낫다" and a1["토막"] == ["paa3rr_h", "pvdf"] and [e["토막"][0] for e in a1["배열마다"]] == ["paa3rr_h", "paa3mm_h"] and near(a1["차"]["G"], -0.3) and "배열마다" not in pr(j1, "PAA –COO⁻", "PVDF"), "바인더: 겹치는 두 배열에서 같은 말이면 바인더의 말이다 · 수는 ΔG 가 낮은 배열의 것")
        chk(a2["말"] == APART and len(a2["까닭"]) == 2 and "paa3rr_h ↔ pvdf: 앞이 낫다" in a2["까닭"][0] and "paa3mm_h ↔ pvdf: 갈리지 않는다 (" in a2["까닭"][1], "바인더: 두 배열의 말이 갈리면 배열마다 따로 적는다")
        a3 = pr(toy(five=ALL, acid=dict(e=0.32, other=0.02)), "PAA –COOH", "PVDF"); chk(a3["말"] == "갈리지 않는다" and len(a3["배열마다"]) == 2 and a3["까닭"] == [w_ for e_ in a3["배열마다"] for w_ in e_["까닭"]] and a3["배열마다"][0]["까닭"] != a3["배열마다"][1]["까닭"], "바인더: 두 배열이 다 갈리지 않으면 까닭을 둘 다 적는다")
        with tempfile.TemporaryDirectory() as g_:
            os.makedirs(os.path.join(g_, "kept")); os.makedirs(os.path.join(g_, "set", "starts")); x_ = "1\ny\nZn 1 0 0\n"; kf = os.path.join(g_, "kept", "n.xyz"); open(kf, "w").write(x_); open(os.path.join(g_, "set", "starts", "n__R1.xyz"), "w").write(x_)
            P.dump(os.path.join(g_, "kept", "INDEX.json"), {"종": {"n": {"파일": "n.xyz", "세트": "s", "잡": "j", "파일_sha256": hashlib.sha256(x_.encode()).hexdigest()}}}); P.dump(os.path.join(g_, "set", "FUNNEL.json"), {"species": [{"name": "n", "받은_값": {"구조": os.path.relpath(kf, P.REPO)}}]}); y_ = given_files(os.path.join(g_, "set"))("n"); open(kf, "a").write(" ")
            chk(y_[0]["잡"] == "j" and y_[1] == y_[2] and refuses(lambda: given_files(os.path.join(g_, "set"))("n"), Q.Hold, "INDEX.json 의 지문과 다르다"), "받은 종의 구조: 구조 폴더의 것과 세트의 시작 구조를 함께 낸다 · ⛔음성: 구조 파일이 목록의 지문과 다르면 보류")
        chk(left(toy(**near2)) == [n + FIVE for n in ("paa3rr_m", "paa3rr_h", "paa3mm_h", "pvdf", "cell")] and left(toy()) == [n + FIVE for n in ("paa3rr_m", "paa3rr_h", "pvdf", "cell")] and left(j1) == [] and left(toy(acid=dict(e=0.284, other=0.025), gone=("cell",))) == [n + FIVE for n in ("paa3rr_m", "paa3rr_h", "paa3mm_h", "pvdf")], "여섯째 확인의 종: 남은 짝에 든 토막마다 하나 · 겹치는 배열은 둘 다")
        half = copy.deepcopy(toy(five=ALL, **near2)["값_Eh"]); del half["paa3mm_h_w4_out1"]; x = pr(judge(half, OK_), "PAA –COOH", "PVDF"); chk(x["말"] == LEFT and left(judge(half, OK_)) == ["paa3mm_h_w4_out1"], "바인더: 한 배열의 다섯 + 하나만 남았으면 바인더의 말도 남은 것이다")
        # 두 반박이 든 반례: rr 는 다섯을 넘고 여섯째가 남았는데 mm 은 갈리지 않는다 · 한 배열이 '아직' 이다
        jp = toy(acid=dict(e=0.284, other=0.025)); xp = pr(jp, "PAA –COOH", "PVDF"); sp_ = "\n".join(l_ for l_ in show(jp) if "PAA –COOH ↔ PVDF" in l_); chk([e["말"] for e in xp["배열마다"]] == [LEFT, "갈리지 않는다"] and xp["말"] == LEFT and "낫다" not in sp_ and "여섯째" not in sp_ and [n_ for n_ in left(jp) if "_h_" in n_] == ["paa3rr_h_w4_out1", "paa3mm_h_w4_out1"][:1 + any(e["토막"][0] == "paa3mm_h" and e["말"] == LEFT for p in jp["순서"] for e in p.get("배열마다") or [p])], "⛔음성: 한 배열의 여섯째가 남았으면 전체가 '남았다' 다 — '배열에 따라 다르다' 로 가려지지 않고, 어디에도 '낫다' 가 안 나온다")
        blindw = copy.deepcopy(toy(five=ALL, **near2)["값_Eh"]); blindw["paa3mm_h_w4_out1"]["폭"] = None; xb = pr(judge(blindw, OK_), "PAA –COOH", "PVDF"); chk(xb["말"] == "아직" and "폭을 못 쟀다" in xb["까닭"][0] and len(xb["배열마다"]) == 2, "⛔음성: 한 배열의 여섯째에서 폭을 못 쟀으면 전체가 '아직' 이다")
        g9 = toy(five=ALL, gone=("paa3mm_h",)); x9 = pr(g9, "PAA –COOH", "PVDF"); chk(x9["말"] == "앞이 낫다" and x9["배열_하나뿐"] == ["PAA –COOH"] and "배열_하나뿐" not in pr(j1, "PAA –COOH", "PVDF") and "배열 하나만 남아" in "\n".join(show(g9)) and "PAA (paa3mm_h) 의 O 가 물 한 분자를 대신한 안정한 첫 배위권 구조를 찾지 못했다" in "\n".join(show(g9)), "바인더: 한 배열이 떨어졌으면 남은 배열의 말이라고 표시한다 (바인더의 말로 쓰지 않게)")
        g1 = toy(five=ALL, gone=("pvdf",)); x = pr(g1, "PAA –COOH", "PVDF"); g2 = toy(hole=("pvdf",)); chk(x["말"] == "셈하지 않는다" and "찾지 못했다" in x["까닭"][0] and pr(g2, "PAA –COOH", "PVDF")["말"] == "아직" and "이 모델과 탐색 조건에서 PVDF 의 F 가 물 한 분자를 대신한 안정한 첫 배위권 구조를 찾지 못했다 — 이완한 구조 12 개: 남은 것 0 · 떨어진 것 12 · 다른 꼴 0 · 실패 0" in "\n".join(show(g1)) and "떨어진다" not in "\n".join(show(g1)), "바인더: 떨어진 것은 셈하지 않고 규칙 23 의 문장과 센 수 다섯을 적는다 · 안 끝난 것은 아직이다")
        lo = toy(five=ALL, low=("zn_paa3rr_m", "pvdf")); chk(marked(lo, ["paa3rr_m"]) == ["zn_paa3rr_m"] and marked(lo, ["paa3rr_m", "pvdf"]) == ["zn_paa3rr_m", "pvdf"] and marked(lo, ["cell"]) == [] and sum("⚑" in x for x in show(lo)) == 2 + 5 + 2 and sum("⚑" in x for x in show(toy(low=("coo_w5", "so4_w6x")))) == 2 + 3 + 1 + 2, "표지: 더 낮은 꼴이 남아 있을 수 있는 종이 든 줄마다 따라간다 — 바인더의 줄 · 짝의 줄 · 그 밖의 식 · 황산 이온의 확인")
        chk(all(refuses(lambda n=n, k=k, y=y: judge({**toy()["값_Eh"], n: {**toy()["값_Eh"][n], k: y}}, OK_), Q.Hold, "수가 아니다") for n in ("zn_paa3rr_m", "pvdf") for k in ("E", "G", "반지름E", "혼성E", "폭") for y in (nan, float("inf"), True)), "⛔음성: 에너지나 폭이 수가 아니면 (NaN · 무한대 · 참/거짓) 거부한다")
        # ⑥ 받은 구조
        W = tempfile.mkdtemp(prefix="zn_rank_t_"); keep = (C.read, C.merge)
        try:
            at = {"paa3rr_m": first("zn_step2a_2026_12_24", "paa3rr_m"), "zn_paa3rr_m": first("zn_step2a_2026_12_24", "zn_paa3rr_m"), "paa3rr_h": first("zn_step2d_2026_12_28", "paa3rr_h"), "zn_paa3rr_h": first("zn_step2d_2026_12_28", "zn_paa3rr_h")}
            idx = {}
            for n, x in at.items():
                b = (f"{len(x)}\n{n}\n" + "\n".join(f"{e} {p[0]:.6f} {p[1]:.6f} {p[2]:.6f}" for e, p in x) + "\n").encode(); open(os.path.join(W, n + ".xyz"), "wb").write(b)
                idx[n] = {"파일": n + ".xyz", "세트": "s", "잡": f"{n}__A2_opt", "파일_sha256": hashlib.sha256(b).hexdigest()}
            for n in idx: idx[n]["이름표"] = "A2"
            P.dump(os.path.join(W, "INDEX.json"), {"종": idx}); val = {n: {"E": -1.0, "G": -0.9, "폭": 0.02, "세트": "s", "이름표": "A2", "잡": "fq"} for n in at}
            chn = {"말": FIXED + " — …", "고른_구조": {n: {"고른_세트": "s", "이름표": "A2", "잡": "fq", "E": -1.0, "G": -0.9} for n in at}, "표_eV": {f"사슬 3 {s}": {"폭": {"토막": 0.03, "Zn": 0.04}} for s in C.STATE.values()}}
            C.merge = lambda d, k: (val, []); g = received(W, chain=chn); a_, u = g("zn_paa3rr_m")
            chk(len(a_) == 47 and u["E"] == -1.0 and u["폭"] == 0.04 and u["값"] == "s · zn_paa3rr_m__A2_opt", "받은 종: 사슬 길이의 확정 기록이 고른 구조 · 값 · 폭을 옮긴다")
            chk(all(refuses(lambda x=x: received(W, chain=x), word=FIXED) for x in (None, {**chn, "말": "사슬 4 를 더한다 — …"}, {**chn, "말": "아직 — …"})), "⛔음성: 확정 기록을 안 주거나 판정이 '사슬 4 를 더한다' · '아직' 이면 세트를 짓지 않는다")
            alt = lambda **k: {**chn, "고른_구조": {**chn["고른_구조"], "paa3rr_h": {**chn["고른_구조"]["paa3rr_h"], **k}}}; chk(all(refuses(lambda x=x: received(W, chain=alt(**x)), C.Refuse, "고른 것이 아니다") for x in ({"이름표": "B1"}, {"고른_세트": "딴 세트"}, {"잡": "pf"})), "⛔음성: 남겨 둔 구조가 기록이 고른 세트 · 이름표 · 잡의 것이 아니면 거부")
            f0 = os.path.join(W, "paa3rr_m.xyz"); b0_ = open(f0, "rb").read(); open(f0, "ab").write(b"\n"); chk(refuses(lambda: received(W, chain=chn), C.Refuse, "지문"), "⛔음성: 구조 파일이 바뀌었으면 거부"); open(f0, "wb").write(b0_)
            # 판정 전에 짓기 (개정 8)
            led1 = P.Z.LEDGER; P.Z.LEDGER = os.path.join(W, "led8.json"); M8 = {"set": "zn_step3b", "given": list(GIVEN), "species": list(SETS["zn_step3b"]), "read_after": FIXED}
            led = lambda st="active", rt="ratified", m=M8: P.dump(os.path.join(W, "led8.json"), {"decisions": [{"id": EARLY, "decision_state": st, "ratification": {"state": rt}, "machine": m}]})
            hold = [["i3_paa3rr_m (s)"]]; C.merge = lambda d, k: (val, hold[0]); led()
            chk(received(W, [], True)("zn_paa3rr_m")[1]["G"] == -0.9 and refuses(lambda: received(W, [1]), word=FIXED), "판정 전에 짓기: 받을 네 종이 끝났으면 다른 종이 안 끝났어도 받는다 (--early 가 없으면 여전히 거부)")
            k = [refuses(lambda: (led(*x), received(W, [], True)), word=w_) for x, w_ in ((("proposed",), "승인되지"), (("active", "pending"), "승인되지"), (("active", "ratified", {**M8, "species": M8["species"][:-1]}), "다르다"))]; led()
            hold[0] = ["paa3rr_h (s)"]; k.append(refuses(lambda: received(W, [], True), word="paa3rr_h (s)")); hold[0] = []
            val["zn_paa3rr_m"]["폭"] = 0.068; k.append(refuses(lambda: received(W, [], True), word="두 배 세트가 없다")); val["zn_paa3rr_m"]["두배"] = True; k.append(bool(received(W, [], True))); val["zn_paa3rr_m"].update(폭=0.02, 두배=False)
            P.dump(os.path.join(W, "led8.json"), {"decisions": []}); k.append(refuses(lambda: received(W, [], True), word="승인되지")); P.Z.LEDGER = led1
            chk(all(k), f"⛔음성: 개정 8 이 제안이거나 · 비준 전이거나 · 종이 다르거나 · 원장에 없거나, 받을 종이 안 끝났거나 훑기 폭이 넓은데 두 배가 없으면 거부 {k}")
            f_ = os.path.join(W, "chain.json"); g_ = lambda x: refuses(lambda: fixed(x), word="읽지 않는다")
            chk(g_({"말": "사슬 4 를 더한다 — …"}) and g_({"말": "아직 — …"}) and g_({}) and g_(None) and not g_({"말": FIXED + " — …"}), "⛔음성: 사슬 길이가 3 으로 굳기 전에는 교환 에너지를 읽지 않는다")
            def cmd(*x):
                """명령줄 그대로 → (끝난 코드, 화면). 세트를 짓는 일과 판독은 흉내만 낸다."""
                av, b0, r0, buf, seen = sys.argv, P.build, P.F.read, io.StringIO(), []; sys.argv = ["zn_rank.py", *x]
                P.build = lambda root, s: (seen.append("지음"), ([], "x"))[1]; P.F.read = lambda root, w: (_ for _ in ()).throw(P.Refuse("판독까지 갔다"))
                try:
                    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                        rc = main()
                except SystemExit as e_:
                    rc = e_.code
                finally:
                    sys.argv, P.build, P.F.read = av, b0, r0
                return rc, buf.getvalue(), seen
            P.Z.LEDGER = os.path.join(W, "led8.json"); hold[0] = ["i3_paa3rr_m (s)"]; led(); P.dump(f_, {"말": "아직 — …"}); st = os.path.join(W, "zn_step3b_2026_12_30"); B_ = ("build", st, "--search", W, "--kept", W); R_ = ("read", st, "--work", W, "--step3a", f_, "--step4", f_, "--shortlist", f_)
            x1, x2, x3, x4 = cmd(*B_, "--step2", f_), cmd(*B_, "--step2", f_, "--early"), cmd(*R_), cmd(*R_, "--chain", f_); y1, y2 = cmd(*B_, "--chain", f_), cmd("build", os.path.join(W, "zn_step3d_2099_01_01"), "--search", W); P.Z.LEDGER = led1
            chk(x1[0] == 2 and "--chain" in x1[1] and not x1[2] and x2[0] == 0 and x2[2] == ["지음"] and y1[0] == 2 and "확정 기록이 아니다" in y1[1] and not y1[2] and y2[0] == 2 and "--species" in y2[1], "명령줄: --early 를 적었을 때만 판정 전에 짓는다 · 그 밖에는 사슬 길이의 확정 기록이 있어야 한다 · 두 배 세트는 종을 적어야 한다")
            chk(x3[0] == 2 and "--chain" in x3[1] and x4[0] == 2 and "확정 기록이 아니다" in x4[1] and "판독까지" not in x4[1], "⛔음성 명령줄: 사슬 길이의 판독을 안 주거나 확정 기록이 아니면 읽기 전에 멈춘다")
            C.merge = lambda d, k: (val, [])
            idx["zn_paa3rr_h"]["파일_sha256"] = hashlib.sha256(open(os.path.join(W, "zn_paa3rr_m.xyz"), "rb").read()).hexdigest(); shutil.copy(os.path.join(W, "zn_paa3rr_m.xyz"), os.path.join(W, "zn_paa3rr_h.xyz")); P.dump(os.path.join(W, "INDEX.json"), {"종": idx}); g = received(W, chain=chn)
            chk(refuses(lambda: g("zn_paa3rr_h"), word="원자 수"), "⛔음성: 다른 종의 구조면 거부")
        finally:
            C.read, C.merge = keep
        # ⑦ 세트를 짓고 가짜 ORCA 로 끝까지
        led0, env0 = P.Z.LEDGER, {k: os.environ.get(k) for k in ("PATH", "FAKE_ORCA_PLAN", "FAKE_ORCA_E", "FAKE_ORCA_LOG", "FAKE_ORCA_CYCLES", "ZN_ORCA_TEST_HOST")}; rd = B.rd_piece
        try:
            todo = SETS["zn_step3b"]; root, D2 = os.path.join(W, "zn_step3b_2026_12_30"), os.path.join(W, "s"); keep = (S.n_atoms, S.MAIN)
            B.rd_piece = lambda lig, seed: [(e, p) for e, p in T.read_xyz(os.path.join(IN, "zn_binder_cluster_2026_12_23", "starts", "pvdf3.xyz"))] if lig == "pvdf" else [x for i, x in enumerate(fake({"state": "m"}, seed)) if i != next(j for j, (e, p) in enumerate(fake({"state": "m"}, seed)) if e == "H" and any(f == "O" and T.bonded("H", p, "O", q) for f, q in fake({"state": "m"}, seed)))]
            for n in todo:
                sp = parse(n)
                if n.endswith("_d_w4"):                                   # 두 –COO⁻ 사이에 놓는 것은 zn_bind 의 시험이 본다 — 여기서는 꼴만 맞춘 것을 준다
                    got = [None]
                else:
                    got = [next(q for q in (B.place(sp, S.seed_of(n, c, 10 * i + j)) for j in range(9)) if B.shape(q) == sp["main"]) for c in "AB" for i in (1, 2)]
                if got[0] is None:
                    continue
                pk = [{"tag": f"{c}{i}", "batch": c, "rank": i, "k": i, "state": sp["main"], "atoms": got[k], "same_as": None} for k, (c, i) in enumerate((c, i) for c in "AB" for i in (1, 2))]
                S.n_atoms, S.MAIN = B.n_atoms, {**S.MAIN, sp["kind"]: sp["main"]}; S.write(D2, sp, [], pk, B.RULE[sp["kind"]], B.RULE["pass"], {})
            S.n_atoms, S.MAIN = keep; short = [n for n in todo if not n.endswith("_d_w4")]; SETS["zn_step3b"] = short
            adopt(of(root), lambda n: (at[n], {"E": -5.0, "G": -4.9, "폭": 0.02, "값": "s", "구조": "x"}))
            sp, seal = P.build(root, [D2]); by = {s["name"]: s for s in sp}
            chk([s["name"] for s in sp] == list(GIVEN) + short and by["zn_paa3rr_m"]["extra"] == ["rz", "hy"] and by["paa3rr_h"]["extra"] == ["hy"] and by["zn_paa3rr_m"]["mode"] == "given" and by["zn_paa3mm_h"]["K"] == 480 and by["paa3mm_m"]["K"] == 120 and (by["zn_paa3rr_m"]["q"], by["paa3mm_m"]["q"]) == (1, -1), "세트: 받은 종 넷이 맨 앞 · 전하 · 시작 수 · 덧잡 (맨 토막에는 반지름 잡이 없다)")
            Z = P.Z; Z.LEDGER = os.path.join(W, "ledger.json"); log = os.path.join(W, "log")
            P.dump(Z.LEDGER, {"decisions": [{"id": Z.DECISION, "decision_state": "active", "ratification": {"state": "ratified"}, "card_sha256": Z.sha(Z.CARD)}, {"id": "D-2026-12-24-zn-binder-cluster-amend1", "decision_state": "active", "ratification": {"state": "ratified"}, "machine": {"rule": dict(P.F.RULE)}}]})
            orca = Z.fake_install(os.path.join(W, "fake")); os.environ.update(PATH=os.path.join(W, "fake", "bin") + os.pathsep + os.environ["PATH"], ZN_ORCA_TEST_HOST="cores=10,load=1.0,mem=40000,disk=100", FAKE_ORCA_CYCLES="1", FAKE_ORCA_LOG=log, FAKE_ORCA_E="", FAKE_ORCA_PLAN="")
            w, buf = os.path.join(W, "w"), io.StringIO(); av = sys.argv
            with contextlib.redirect_stdout(buf):
                try:
                    sys.argv = ["zn_rank.py", "run", root, "--work", w, "--orca", orca, "--species", "paa3rr_m", "zn_paa3rr_m", "pvdf"]; rc = main()
                    sys.argv = ["zn_rank.py", "check", root, "--approved"]; r2 = main()
                finally:
                    sys.argv = av
            c = [x.split()[0] for x in open(log).read().split("\n")[:-1]] if os.path.exists(log) else []
            if rc or not c:
                print(buf.getvalue()[-900:])
            chk(rc == 0 and r2 == 0 and [x for x in c if x.startswith("paa3rr_m__")] == ["paa3rr_m__R1_hy"] and [x for x in c if x.startswith("zn_paa3rr_m__")] == ["zn_paa3rr_m__R1_rz", "zn_paa3rr_m__R1_hy"] and {"sp", "opt", "fq", "hy"} <= {x.rsplit("_", 1)[1] for x in c if x.startswith("pvdf__")}, "끝까지: 받은 종은 확인 단일점만 · 훑은 종은 물속 차례를 다 돌고 확인 단일점")
            i0 = open(os.path.join(w, "zn_paa3rr_m__R1_rz", "zn_paa3rr_m__R1_rz.inp")).read(); chk("%cpcm radius[30] 1.39 end" in i0 and "* xyz 1 1\n" in i0 and "SMD(WATER)" in i0, "입력: 전하 +1 · 물속 · Zn 반지름 1.39 Å")
            recs, sl = P.F.read(root, [w]); V = {r["종"]: r for r in recs}; s_ = P.status(root, w); CH = {"표_eV": {f"사슬 3 {s}": {"폭": {"토막": 0.03, "Zn": 0.04}} for s in C.STATE.values()}}; done_ = [r_ for r_ in recs if not r_["남은_잡"]]; vv = values({"w6": {**dict.fromkeys(K, 0.0), "폭": 0.0}}, done_, CH)
            chk(sl == seal and V["paa3rr_m"]["답"]["G"] == -4.9 and V["pvdf"]["답"]["G"] is not None and "3 단계 나머지" in s_ and set(vv) >= {"paa3rr_m", "zn_paa3rr_m", "pvdf", "w6"} and vv["zn_paa3rr_m"]["반지름E"] is not None and (vv["paa3rr_m"]["폭"], vv["zn_paa3rr_m"]["폭"]) == (0.03, 0.04) and len(recs) > len(done_), "판독: 받은 값과 덧잡을 한 줄로 모은다 · 받은 종의 폭은 사슬 길이의 기록에서")
            chk(refuses(lambda: values(vv, done_, CH), Q.Hold, "두 기록"), "⛔음성: 같은 종이 두 기록에 있으면 거부")
            # ⑧ 판독 전체 — 만든 기록으로 (규칙 1 · 2 · 4) 와 여섯째 확인의 세트
            SETS["zn_step3b"] = todo; H2, W6 = -76.0, -2200.0; swap = lambda d_, at_=W6: at_ - 500.0 - H2 + (d_ - P.STD_W) / ev      # 토막이 −500 Eh 일 때 물 하나를 바꾸는 데 d_ eV 가 드는 것

            def rec_(n_, g_, w_=0.01, why=None, bad=(), **k_):
                """만든 판독 하나 (E = G)."""
                lo = {"A": g_, "B": None if g_ is None else g_ + w_ / ev}; d_ = {"이완": {"A": ["A1"], "B": ["B1"]}, "진동": {b_: [b_ + "1"] * (g_ is not None) for b_ in "AB"}, "묶음의_최저_G": lo, "최저_G": g_, "훑기_폭_eV": None if g_ is None else w_}; q = (["rz"] if B.has_zn(n_) else []) + ["hy"]
                return {"종": n_, "남은_잡": [], "민_것": {}, "남은_구조": {} if g_ is None else {"A1": "A1", "B1": "B1"}, "버린_것": {} if g_ is not None else {"opt A1": why, "opt B1": why}, "고른_것": {"줄임": d_, "카드": d_}, "값": {} if g_ is None else {"A1": {"잡": "fq", "E": g_, "G": g_}, "B1": {"잡": "fq", "E": lo["B"], "G": lo["B"]}},
                        "답": None if g_ is None else {"이름표": "A1", "잡": "fq", "E": g_, "G": g_}, "덧잡": {} if g_ is None or n_.endswith(FIVE) else {x_: {"됨": x_ not in bad, "E": g_, "까닭": "안 됨" if x_ in bad else ""} for x_ in q}, **k_}
            Z0 = lambda e_, w_=0.0: {**dict.fromkeys(K, e_), "폭": w_}; SO = lambda d_=0.0: {**B.sulfate({"G": B.EXP + d_, "폭": 0.01})}; bs = {"schema": B.SCHEMA, "G 가 똑같은 다른 구조": {}, "물을_사이에_둔_쌍": {"so4_w6x": {"본_것": 3}}, "고른_구조": {"cell": {"고른_세트": "zn_step3a_2026_12_28", "이름표": "A5", "잡": "pf", "E": -500.0, "G": -500.0}}, "값_Eh": {"w6": Z0(W6), "h2o": Z0(H2), "cell": Z0(-500.0, 0.01), "cell_w5": Z0(swap(0.2), 0.01), "coo": Z0(-300.0)}, "황산_이온": SO(), "표지": {Q.LOWER: {"cell": "앞의 표지"}}}
            S4_ = {"종": [rec_("w5_out1", W6)]}; CH.update({"말": FIXED + " — …", "표지": {Q.LOWER: {}}, "고른_구조": {n_: {"고른_세트": "s", "이름표": "A2", "잡": "fq", "E": e_, "G": e_} for n_, e_ in (("paa3rr_m", -500.0), ("zn_paa3rr_m", swap(-0.6)), ("paa3rr_h", -500.0), ("zn_paa3rr_h", swap(-0.1)))}})
            spec = [{"name": n_, "받은_값": {**{k_: CH["고른_구조"][n_][k_] for k_ in "EG"}, "폭": 9.9, "값": f"s + s2 · {n_}__A2_opt"}} for n_ in GIVEN] + [{"name": n_} for n_ in todo]; D3 = {"pvdf": 0.3, "paa3mm_m": -0.45, "paa3mm_h": -0.09}

            def world(**k_):
                """세트의 판독 열넷 — 받은 넷은 확인 단일점만."""
                r_ = [{**rec_(n_, CH["고른_구조"][n_]["G"]), "고른_것": {}, "남은_구조": {}, "답": {"이름표": "R1", "잡": None, "E": CH["고른_구조"][n_]["E"], "G": CH["고른_구조"][n_]["G"], "폭": 9.9}, "값": {}} for n_ in GIVEN]
                for n_ in todo:
                    b_ = n_.replace("zn_", "").replace("_w5", ""); r_.append(rec_(n_, swap(D3[b_]) if n_ == cplx(b_) and b_ in D3 else W6 - 400.0 if n_.endswith("_w4") else -500.0))
                return [k_.get(x_["종"], x_) for x_ in r_]
            SH = lambda names, **k_: {"schema": "zn_shortlist/v1", "앞선_절반": Q.HALF, "문턱_eV": Q.LIMIT, "세트": {names[0]: [{"종": n_, "합쳐서": k_.get(n_, 0.0), "표시": Q.LOWER if n_ in k_ else ""} for n_ in names[1]]}}; b_n, c_n = "zn_step3b_2099_01_01", "zn_step3c_2099_01_02"
            LK = lambda n_, set_="s", job_=None, shift=0.0: ({"세트": set_, "잡": job_ or f"{n_}__A2_opt"}, at[n_], [(e_, [p_[0] + shift, *p_[1:]]) for e_, p_ in at[n_]]); RD = lambda recs_=None, sp_=spec, sh_=None, ch_=CH, ba_=bs, lk_=LK, ag_=None: reading(recs_ or world(), sp_, ba_, S4_, ch_, sh_ or SH((b_n, todo)), b_n, None, lk_, ag_)
            j3 = RD(); q3 = {(p["앞"], p["뒤"]): p for p in j3.get("순서", [])}; chk("바인더" in j3 and near(q3["PAA –COO⁻", "PVDF"]["차"]["G"], -0.9) and near(j3["바인더"]["PAA –COO⁻"]["배열"]["paa3rr_m"]["폭"], 0.05) and j3["바인더"]["PAA –COO⁻"]["겹침"] is False and j3["바인더"]["PAA –COOH"]["겹침"] is True and j3["표지"][Q.LOWER] == {"cell": "앞의 표지"} and left(j3) == [n_ + FIVE for n_ in ("paa3rr_m", "paa3rr_h", "paa3mm_h", "pvdf", "cell")], f"판독: 다 모이면 바인더의 표와 짝마다의 말 · 받은 종의 폭은 사슬 길이의 기록의 것 {left(j3) if '순서' in j3 else j3}")
            hold = lambda say_, *a_, **k_: (lambda r_: set(r_) == {"말", "까닭"} and say_ in r_["말"] + " ".join(r_["까닭"]) and "값은 다 모인 뒤" in "\n".join(show(r_)))(RD(*a_, **k_)); g_ = "꼴이 바뀜 (w5o0_-)"
            chk(hold("안 끝난 종", world(pvdf={**rec_("pvdf", -500.0), "남은_잡": ["A3 진동"]})) and hold("안 끝난 종", world()[:-1]) and hold("남은 구조가 없는", world(pvdf_w5=rec_("pvdf_w5", None, why="✗ 양성자 이동"))) and hold("남은 구조가 없는", world(pvdf=rec_("pvdf", None, why=g_))) and hold("두 배로", world(pvdf=rec_("pvdf", -500.0, 0.06))) and hold("확인 단일점이 안 된", world(pvdf_w5=rec_("pvdf_w5", swap(0.3), bad=("rz",)))) and hold("pvdf_w5 (rz)", world(pvdf_w5={**rec_("pvdf_w5", swap(0.3)), "덧잡": {"hy": {"됨": True, "E": -1.0, "까닭": ""}}})) and hold("--shortlist", sh_=SH((b_n, todo[:-1]))) and hold("안 맞는다", sh_={**SH((b_n, todo)), "세트": {b_n: [{**x_, "합쳐서": 0.09} for x_ in SH((b_n, todo))["세트"][b_n]]}}) and hold("지금 판의 도구", ba_={**bs, "schema": "zn_bind_read/v2"}) and hold("수가 아니다", world(pvdf=rec_("pvdf", float("nan")))) and hold("어긋난다", world(pvdf={**rec_("pvdf", -500.0), "남은_구조": {"A1": "A1"}})), "⛔음성: 안 끝난 종 · 빠진 종 · 남은 구조가 없는 종 · 폭이 0.05 eV 를 넘는 종 · 안 됐거나 아예 없는 단일점 · 모자라거나 수와 안 맞는 표지의 근거 · 옛 판의 앞부분 · 수가 아닌 값 · 끝을 모르는 구조 가운데 하나라도 있으면 까닭만 낸다")
            fell = RD(world(pvdf_w5=rec_("pvdf_w5", None, why=g_))); chk(fell["바인더"]["PVDF"]["떨어짐"]["pvdf"] == {"본_것": 2, "남은_것": 0, "떨어진_것": 2, "다른_꼴": 0, "실패": 0} and left(fell) == [n_ + FIVE for n_ in ("paa3rr_m", "paa3rr_h", "paa3mm_h", "cell")], "판독: PVDF 가 하나도 빠짐없이 떨어졌으면 센 수를 적고 나머지로 견준다")
            wrong = lambda **k_: [{**s_, "받은_값": {**s_["받은_값"], **k_}} if s_["name"] == "zn_paa3rr_m" else s_ for s_ in spec]; chk(hold("사슬 길이의 확정 기록이 고른 것과 다르다", sp_=wrong(G=-1.0)) and hold("사슬 길이의 확정 기록이 고른 것과 다르다", sp_=wrong(값="s · zn_paa3rr_m__B1_opt")) and hold("사슬 길이의 확정 기록이 고른 것과 다르다", sp_=wrong(값="딴 세트 · zn_paa3rr_m__A2_opt")) and hold("받은 값이", sp_=wrong(G=float("nan"))) and hold("받은 구조가", lk_=lambda n_: LK(n_, "딴 세트")) and hold("받은 구조가", lk_=lambda n_: LK(n_, job_=f"{n_}__B1_opt")) and hold("받은 구조가", lk_=lambda n_: LK(n_, shift=1e-3)) and hold("사슬 길이의 확정 기록이 고른 것과 다르다", sp_=[s_ for s_ in spec if s_["name"] != "paa3rr_h"], recs_=world()), "⛔음성: 세트가 받은 값 · 세트 · 잡 · 구조 (좌표까지) 가운데 하나라도 사슬 길이의 확정 기록이 고른 것과 다르면 멈춘다 (규칙 4)")
            tw = world(pvdf={**rec_("pvdf", -500.0, 0.0), "값": {"A1": {"잡": "fq", "E": -500.0, "G": -500.0}, "B1": {"잡": "fq", "E": -499.9, "G": -500.0}}}); jt = RD(tw); chk(jt["G 가 똑같은 다른 구조"] == {"pvdf": [[-500.0, -499.9, "B1"]]} and {p_["말"] for p_ in jt["순서"] if "PVDF" in (p_["앞"], p_["뒤"])} == {"갈리지 않는다"} and RD(world(pvdf=rec_("pvdf", -500.0, 0.0)))["G 가 똑같은 다른 구조"] == {} and "pvdf" in RD(sh_=SH((b_n, todo), pvdf=0.07))["표지"][Q.LOWER], "판독: G 가 똑같은 다른 구조와 새 표지를 함께 적는다 · 그 종이 든 짝은 말하지 않는다")
            c8 = {**CH, "표지": {Q.LOWER: {"zn_paa3rr_m": "까닭", "i3_paa3rr_m": "x"}}, "고른_구조": {**CH["고른_구조"], "paa3rr_h": {**CH["고른_구조"]["paa3rr_h"], "G_가_똑같은_것": [{"이름표": "A2", "E": -500.0, "G": -500.0}, {"이름표": "B4", "E": -499.9, "G": -500.0}]}}}; j8 = RD(ch_=c8)
            chk(j8["표지"][Q.LOWER] == {"cell": "앞의 표지", "zn_paa3rr_m": "앞 단계에서 — 까닭"} and list(j8["G 가 똑같은 다른 구조"]) == ["paa3rr_h"] and any("⚑" in l_ and "paa3rr_m" in l_ for l_ in show(j8)), "판독: 사슬 길이의 기록에 붙은 표지와 G 가 똑같은 다른 구조가 받은 종을 따라온다 (규칙 8)")
            # 시작을 두 배로 늘린 종 (규칙 6)
            d_n = "zn_step3d_2099_01_01"; big = world(pvdf=rec_("pvdf", -500.0, 0.06)); sh2 = lambda **k_: {**SH((b_n, todo)), "세트": {**SH((b_n, todo), pvdf=0.2)["세트"], **SH((d_n, ["pvdf"]), **k_)["세트"]}}; AG = lambda *r_, **k_: RD(k_.pop("w_", big), sh_=k_.pop("s_", sh2()), ag_=(list(r_), d_n), **k_)
            y1, y2, y3 = AG(rec_("pvdf", -500.0 - 0.02 / ev, 0.03)), AG(rec_("pvdf", -500.0 + 0.02 / ev, 0.07)), AG(rec_("pvdf", -500.0, 0.03), s_=sh2(pvdf=0.08))
            chk(near(y1["값_Eh"]["pvdf"]["G"], -500.0 - 0.02 / ev) and near(y1["값_Eh"]["pvdf"]["폭"], 0.03) and y1["두_배로_늘린_종"]["pvdf"]["답을_낸_세트"] == "둘째" and near(y1["두_배로_늘린_종"]["pvdf"]["첫_세트의_폭_eV"], 0.06) and "pvdf" not in y1["표지"][Q.LOWER] and near(y2["값_Eh"]["pvdf"]["G"], -500.0) and near(y2["값_Eh"]["pvdf"]["폭"], 0.07) and y2["두_배로_늘린_종"]["pvdf"]["답을_낸_세트"] == "첫" and "pvdf" in y3["표지"][Q.LOWER], "두 배: 값은 두 세트 가운데 낮은 것 · 폭은 둘째 세트의 것 (문턱을 넘어도 한 번만 늘린다) · 표지는 둘째 세트에서 본다")
            hold2 = lambda say_, *a_, **k_: (lambda r_: set(r_) == {"말", "까닭"} and say_ in r_["말"] + " ".join(r_["까닭"]))(AG(*a_, **k_)); twb = rec_("pvdf", -500.0, 0.03); twb["값"]["A1"] = {"잡": "fq", "E": -499.5, "G": -500.0}; twb["답"]["E"] = -499.5
            chk(hold2("두 배로", w_=world(pvdf=rec_("pvdf", -500.0, 0.06), pvdf_w5=rec_("pvdf_w5", swap(0.3), 0.06)), *[rec_("pvdf", -500.0, 0.03)]) and hold2("까닭이 없었다", rec_("paa3mm_m", -500.0, 0.03)) and hold2("있을 종이 아니다", rec_("so4", -500.0)) and hold2("있을 종이 아니다", rec_("paa3rr_m", -500.0)) and hold2("답이 없다", rec_("pvdf", None, why="✗ 양성자 이동")) and hold2("답이 없다", {**rec_("pvdf", -500.0), "남은_잡": ["A3 이완"]}) and hold2("다 있지 않다", rec_("pvdf", -500.0, 0.03), s_=SH((b_n, todo))) and hold2("폭을 못 잰", {**(lambda r_: {**r_, "고른_것": {k_: {**x_, "훑기_폭_eV": None, "묶음의_최저_G": {"A": -500.0, "B": None}, "이완": {"A": ["A1"], "B": []}, "진동": {"A": ["A1"], "B": []}} for k_, x_ in r_["고른_것"].items()}, "값": {"A1": r_["값"]["A1"]}, "남은_구조": {"A1": "A1"}})(rec_("pvdf", -500.0))}) and list(AG(twb)["G 가 똑같은 다른 구조"]) == ["pvdf"], "⛔음성 두 배: 다른 종도 넓거나 · 늘릴 까닭이 없었거나 · 모르는 종이거나 · 답이 없거나 · 표지의 근거가 없거나 · 폭을 못 쟀으면 까닭만 낸다 · 두 세트에 걸친 G 동률도 본다")
            pk = lambda j_, n_: tuple((j_["고른_구조"].get(n_) or {}).get(k_) for k_ in ("고른_세트", "이름표")); w_ = {n_: pk(j3, n_) for n_ in ("cell", "paa3rr_m", "pvdf", "pvdf_w5")}
            chk(w_ == {"cell": ("zn_step3a_2026_12_28", "A5"), "paa3rr_m": ("s", "A2"), "pvdf": (b_n, "A1"), "pvdf_w5": (b_n, "A1")} and "pvdf_w5" not in fell["고른_구조"] and [pk(y_, "pvdf")[0] for y_ in (y1, y2)] == [d_n, b_n] and j3["고른_구조"]["paa3rr_m"]["G"] == -500.0 and j3["물을_사이에_둔_쌍"] == bs["물을_사이에_둔_쌍"], f"판독: 종마다 고른 구조의 세트 · 이름표를 적는다 (앞부분 · 받은 것 · 제 것 · 두 배로 늘린 것) · 답이 없는 종은 안 적는다 {w_}")
            # 여섯째 확인
            F5 = left(j3); r3 = os.path.join(W, c_n); two = RD(world(pvdf_w5={**rec_("pvdf_w5", swap(0.3)), "덧잡": {"hy": {"됨": True, "E": swap(-0.95), "까닭": ""}, "rz": {"됨": True, "E": swap(0.3), "까닭": ""}}})); nil = {**j3, "순서": [{**p, "말": "갈리지 않는다", "배열마다": []} for p in j3["순서"]]}
            chk(of(r3, j3) == F5 and left(two) == [n_ + FIVE for n_ in ("paa3rr_m", "paa3rr_h", "paa3mm_h", "cell")] and refuses(lambda: of(r3, nil), word="필요 없다") and refuses(lambda: of(r3), word="세트가 없다"), "여섯째 확인: 앞의 다섯에서 다 막힌 바인더는 뺀다 · 남은 짝이 없거나 세트가 없으면 거부")
            r4 = os.path.join(W, "zn_step3d_2099_01_09"); chk(of(r4, species=["pvdf", "paa3mm_h"]) == ["pvdf", "paa3mm_h"] and all(refuses(lambda x_=x_: of(r4, species=x_), word="차례가 다르다") for x_ in (["paa3mm_h", "pvdf"], ["so4"], ["paa3rr_m"], ["pvdf", "pvdf"])) and refuses(lambda: of(r4), word="세트가 없다"), "두 배로 늘린 세트: 3 단계 나머지에서 훑은 종만 정한 차례로 · ⛔음성: 받은 종이나 모르는 종 · 뒤바뀐 차례 · 두 번 적은 종이면 거부")
            os.makedirs(r3 + "z"); rz = os.path.join(r3 + "z", c_n); os.makedirs(rz); set_ = lambda *n_: (P.dump(os.path.join(rz, "FUNNEL.json"), {"species": [{"name": x_} for x_ in n_]}), rz)[1]; chk(left({"순서": [{"말": LEFT, "토막": ["so4", "pvdf"]}]}) == ["pvdf_w4_out1"] and of(set_(*F5)) == F5 and refuses(lambda: of(set_(*F5[::-1])), word="차례") and refuses(lambda: of(set_("so4_w4_out1")), word="차례"), "여섯째 확인: 바인더의 토막만 · 세트에 적힌 종은 정한 차례대로여야 한다")
            keep = (S.n_atoms, S.MAIN); S5 = os.path.join(W, "s5"); r5, c0 = B.rd_piece, first("zn_step3a_2026_12_28", "cell"); B.rd_piece = lambda lig, seed: r5(lig, seed) if lig != "cell" else (lambda q: [(e, T.rot(T.rand_unit(q), 0.0, p)) for e, p in c0])(random.Random(seed))
            for n in F5:
                sp = parse(n); got = [next(q for q in (B.place(sp, S.seed_of(n, c_, 10 * i + j)) for j in range(9)) if B.shape(q) == sp["main"]) for c_ in "AB" for i in (1, 2)]
                S.n_atoms, S.MAIN = B.n_atoms, {**S.MAIN, sp["kind"]: sp["main"]}; S.write(S5, sp, [], [{"tag": f"{c_}{i}", "batch": c_, "rank": i, "k": i, "state": sp["main"], "atoms": got[k], "same_as": None} for k, (c_, i) in enumerate((c_, i) for c_ in "AB" for i in (1, 2))], B.RULE[sp["kind"]], B.RULE["pass"], {})
            S.n_atoms, S.MAIN = keep; f4, fc, fa, fb, fs, fs5, fj, f5j, w3 = (os.path.join(W, x) for x in ("s4.json", "ch.json", "zn_step3a.json", "zn_step3_reading_2099_01_01.json", "sh.json", "sh5.json", "out.json", "zn_step3_reading_2099_01_02.json", "w3")); rb = os.path.join(W, b_n); os.makedirs(rb); P.dump(os.path.join(rb, "FUNNEL.json"), {"species": spec}); one_ = {"zn_step2a_2026_12_24": Q.seal_of("zn_step2a_2026_12_24")}; RP = os.path.join(W, "repo")      # 만든 저장소 — 세트의 봉인만 있다
            for n in (b_n, c_n, *one_):
                os.makedirs(os.path.join(RP, "db/inputs", n)); open(os.path.join(RP, "db/inputs", n, "SHA256SUMS"), "wb").write(open(os.path.join(IN, n, "SHA256SUMS"), "rb").read() if n in one_ else n.encode())
            P.dump(f4, S4_); P.dump(fc, Q.close(dict(CH), C.KIND, one_)); P.dump(fa, Q.close(dict(bs), B.KIND, one_, [f4, fc])); P.dump(fs, SH((b_n, todo))); P.dump(fs5, SH((c_n, F5))); st4, rd4, B.STEP4 = B.STEP4, P.F.read, Q.sha(f4); give = [world()]

            def go(*x, real_=False):
                """명령줄 그대로 → (끝난 코드, 화면). real_ = 세트를 진짜로 읽는다."""
                av_, b_ = sys.argv, io.StringIO(); sys.argv = ["zn_rank.py", *x]; P.F.read = rd4 if real_ else lambda root, w: (give[0], Q.seal_of(os.path.basename(root), RP)); ac_ = Q.accept; Q.accept = lambda f_, k_, *r_: ac_(f_, k_, RP); gf_ = given_files; globals()["given_files"] = lambda root: LK
                try:
                    with contextlib.redirect_stdout(b_), contextlib.redirect_stderr(b_):
                        rc_ = main()
                except SystemExit as e_:
                    rc_ = e_.code
                finally:
                    sys.argv, P.F.read, Q.accept = av_, rd4, ac_; globals()["given_files"] = gf_
                return rc_, b_.getvalue()
            ends = lambda w_, names: [(os.makedirs(os.path.join(w_, f"{n_}__A1_opt"), exist_ok=True), open(os.path.join(w_, f"{n_}__A1_opt", f"{n_}__A1_opt_final.xyz"), "w").write(n_)) for n_ in names]; ends(W, todo)
            try:
                A_ = ["read", rb, "--work", W, "--step3a", fa, "--step4", f4, "--chain", fc, "--shortlist", fs, "--json", fb]; x1 = go(*A_); d1 = P.load(fb) if x1[0] == 0 else {"확정": {}}
                chk(x1[0] == 0 and d1["확정"]["무엇"] == KIND and set(d1["확정"]["받은_판독"]) == {os.path.basename(x) for x in (fa, f4, fc, fs)} and set(d1["확정"]["세트"]) == {b_n, *one_} and d1["순서"][1]["말"] == LEFT and "값은 다 모인 뒤" not in x1[1] and "가장 낮은 것" not in x1[1] and [d1["고른_구조"][n_].get("구조_sha256") for n_ in ("pvdf", "paa3rr_m")] == [hashlib.sha256(b"pvdf").hexdigest(), None], "명령줄: 확정 기록 — 받은 판독 넷의 지문과 세트의 봉인 · 고른 구조의 지문")
                alt = lambda f_, name_, ed_: (P.dump(os.path.join(W, name_), ed_), os.path.join(W, name_))[1]; use = lambda old_, new_: [new_ if x == old_ else x for x in A_[:-1]] + [os.path.join(W, "x", "none.json")]; os.makedirs(os.path.join(W, "x")); ch4 = Q.close({**CH, "말": "사슬 4 를 더한다 — …"}, C.KIND, one_)
                no = [go(*use(fc, alt(fc, "c4.json", ch4))), go(*use(fa, alt(fa, "a2.json", Q.close(dict(bs), B.KIND, one_, [f4])))), go(*use(fa, alt(fa, "a3.json", dict(bs)))), go(*use(f4, alt(f4, "s5.json", {"종": []}))), go(*[x for x in A_[:-2] if x not in ("--shortlist", fs)])]
                chk([x[0] for x in no] == [2] * 5 and "읽지 않는다" in no[0][1] and "나온 것이 아니다" in no[1][1] and "확정 기록이 아니다" in no[2][1] and "지문" in no[3][1] and "--shortlist" in no[4][1] and not os.listdir(os.path.join(W, "x")), f"⛔음성 명령줄: 사슬 길이가 안 굳었거나 · 앞부분이 다른 자료에서 나왔거나 · 확정 기록이 아니거나 · 4 단계의 지문이 다르거나 · 덜 주면 읽기 전에 멈춘다 {[x[0] for x in no]}")
                # 여섯째 확인: 세트를 짓고 · 돌리고 · 앞 판독에 더한다
                open(log, "w").close(); g1 = go("build", r3, "--search", S5, "--after", fb, real_=True); doc = P.load(os.path.join(r3, "FUNNEL.json"))["species"] if g1[0] == 0 else []
                chk(g1[0] == 0 and [(s_["name"], s_["mode"], s_["extra"], s_["K"], s_["q"]) for s_ in doc] == [(n, "both", [], 480, q_) for n, q_ in zip(F5, (1, 2, 2, 2, 2))] and of(r3) == F5, "여섯째 확인의 세트: 훑은 종만 · 받는 종과 확인 단일점이 없다 · 다시 읽어도 같은 종" + ("" if g1[0] == 0 else g1[1][-300:]))
                g2, g3 = go("check", r3, "--approved", real_=True), go("run", r3, "--work", w3, "--orca", orca, "--species", "pvdf_w4_out1", real_=True); c = {x.split()[0].rsplit("_", 1)[1] for x in open(log).read().split("\n")[:-1]}
                chk(g2[0] == g3[0] == 0 and {"sp", "opt", "fq"} <= c and not c & {"hy", "rz"} and "여섯째 확인" in go("status", r3, "--work", w3, real_=True)[1], f"끝까지: 이완 · 진동까지만 돌고 확인 단일점은 없다 {sorted(c)}")
                Q_ = ["read", r3, "--work", w3, "--step3a", fa, "--step4", f4, "--chain", fc, "--shortlist", fs5, "--after", fb, "--json", f5j]; v5 = lambda **k_: [rec_(n_, swap(k_.get(n_[:-len(FIVE)], 0.0)), k_.get("w", 0.01)) if k_.get(n_[:-len(FIVE)], 0.0) is not None else rec_(n_, None, why="꼴이 바뀜 (w5o0_O1)") for n_ in F5]
                ends(w3, F5); P.dump(os.path.join(r3, "FUNNEL.json"), {"species": [{"name": n_} for n_ in F5]}); give[0] = v5(paa3rr_m=-0.4, paa3rr_h=-0.1, paa3mm_h=-0.08, pvdf=0.4, cell=0.2); g4 = go(*Q_); d2 = P.load(f5j) if g4[0] == 0 else {"순서": [], "종": [], "확정": {"세트": {}}}
                chk(g4[0] == 0 and (d2["앞_세트"], d2["앞_봉인"]) == (b_n, Q.seal_of(b_n, RP)) and set(d2["확정"]["세트"]) == {b_n, c_n, *one_} and not left(d2) and [p["차"] for p in d2["순서"]] == [p["차"] for p in d1["순서"]] and d2["순서"][1]["말"] == "앞이 낫다" and [r_["종"] for r_ in d2["종"]] == F5 and {n_: x_["고른_세트"] for n_, x_ in d2["고른_구조"].items()} == {**{n_: x_["고른_세트"] for n_, x_ in d1["고른_구조"].items()}, **{n_: c_n for n_ in F5}}, "여섯째 확인의 판독: 앞 판독의 값은 그대로 두고 남은 말이 다 정해진다" + ("" if g4[0] == 0 else g4[1][-400:]))
                say5 = lambda **k_: (give.__setitem__(0, v5(**k_)), {(p["앞"], p["뒤"]): p["말"] for p in reading(give[0], [{"name": n_} for n_ in F5], bs, S4_, CH, P.load(fs5), c_n, d1)["순서"]})[1]; z5 = say5(paa3rr_m=-0.4, paa3rr_h=0.5, paa3mm_h=0.52, pvdf=0.4, cell=0.2); l5 = say5(paa3rr_m=-0.4, paa3rr_h=-0.1, paa3mm_h=-0.08, pvdf=None, cell=0.2)
                chk(z5["PAA –COOH", "PVDF"] == "갈리지 않는다" and z5["PAA –COO⁻", "PVDF"] == "앞이 낫다" and l5["PAA –COO⁻", "PVDF"] == "갈리지 않는다" and l5["PAA –COO⁻", "PAA –COOH"] == "앞이 낫다", "여섯째 확인: 부호가 바뀌거나 그 꼴이 안 남으면 갈리지 않는다 · 다른 짝은 그대로")
                P.dump(os.path.join(W, "b9.json"), Q.close({k_: x for k_, x in d1.items() if k_ != "확정"}, KIND, one_, [f4, fc])); no = [go(*Q_[:-4]), go("build", r3 + "x", "--search", S5), go(*A_, "--after", fb), go(*[f5j if x == fb else x for x in Q_[:-2]]), go(*[os.path.join(W, "b9.json") if x == fb else x for x in Q_[:-2]]), go(*[(P.dump(os.path.join(W, "b8.json"), {**d1, "확정": {**d1["확정"], "무엇": "딴 것"}}), os.path.join(W, "b8.json"))[1] if x == fb else x for x in Q_[:-2]])]
                chk([x[0] for x in no] == [2] * 6 and all("--after" in x[1] for x in no[:3]) and "앞 판독이 남긴 종" in no[3][1] and "나온 것이 아니다" in no[4][1] and "다른 판독" in no[5][1], f"⛔음성: 앞 판독을 안 주거나 · 다른 세트에 주거나 · 이미 합친 판독이거나 · 다른 앞부분에서 나왔거나 · 확정 기록이 아니면 읽지 않는다 {[x[0] for x in no]}")
                rk = os.path.join(W, "records"); os.makedirs(rk); shutil.copy(fb, os.path.join(rk, "zn_step3b_reading_2099_01_01.json")); give[0] = world(pvdf=rec_("pvdf", -500.0, 0.06)); x9 = go(*A_[:-1], os.path.join(W, "x", "none.json"), "--records", rk); chk(x9[0] == 3 and "zn_step3b_reading_2099_01_01.json" in x9[1] and "무효" in P.load(os.path.join(rk, "zn_step3b_reading_2099_01_01.json")) and "무효" not in P.load(fb), "덜 끝난 자료로 읽으면 --records 로 적은 곳의 기록도 못 쓰게 바꾼다 (여섯째 확인 앞의 판독은 zn_step3b_reading_… 이다) · 안 적은 폴더는 그대로")
                x2 = go(*A_); chk(x2[0] == 3 and "못 쓰게 바꿨다" in x2[1] and refuses(lambda: Q.accept(fb, KIND, RP), Q.Refuse, "못 쓰게 된") and "ΔΔG" not in x2[1], "덜 끝난 자료로 다시 읽으면 값을 안 내고, 앞의 확정 기록을 못 쓰게 바꾼다 (규칙 2)")
            finally:
                B.STEP4, P.F.read = st4, rd4
        finally:
            SETS["zn_step3b"] = todo; B.rd_piece = rd; P.Z.LEDGER = led0; shutil.rmtree(W, ignore_errors=True)
            for k, x in env0.items():
                os.environ.pop(k, None) if x is None else os.environ.__setitem__(k, x)
        j = judge(b0, OK_ | {"글": "…"}); s_ = "\n".join(show(j)); chk(len(j["순서"]) == 6 and "PAA –COO⁻ ↔ PVDF: ΔΔG -1.000" in s_ and "eV 까지" not in s_ and "낫다" not in s_ and "–COO⁻ 를 0.70 eV 까지" in "\n".join(show(toy(five=ALL))) and "이웃한 –COO⁻ 둘" in s_ and "—" in s_ and "겹친다 — 둘 다" in s_ and json.dumps(j, ensure_ascii=False), "화면: 바인더 넷의 짝 여섯 · 빠진 값은 — · JSON 으로 쓸 수 있다")
    finally:
        S.rd_ligand = real
    print(f"  zn_rank selftest: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


def fixed(chain):
    """교환 에너지를 읽어도 되나 — 사슬 길이가 3 으로 굳은 판독이 있어야 한다. 값을 먼저 보고 길이의 규칙을 손대지 않으려는 것이다."""
    if not (said := (chain or {}).get("말") or "").startswith(FIXED):
        raise P.Refuse(f"사슬 길이의 판정이 '{FIXED}' 가 아니다 ({said or '말이 없다'}) — 그 전에는 교환 에너지를 읽지 않는다")


def reading(recs, spec, base, step4, chain, short, name, before=None, look=None, again=None):
    """→ 판독. 말할 수 없으면 {'말': '아직 — …', '까닭': [...]} 뿐이다 (값이 없다 · 규칙 1). before = 앞 판독 (여섯째 확인일 때) · look = 받은 종의 구조를 내는 함수 (given_files) · again = (판독들, 세트 이름) — 시작을 두 배로 늘린 둘째 세트."""
    names = [s["name"] for s in spec]; given = () if before else tuple(GIVEN); double = []
    try:
        if again:
            recs, double = twice(recs, again[0])
        if no := B.unready(recs, names, short, name, empty, given, double):
            return no
        if again and (less := [n for n in double if n not in {r["종"] for r in (short.get("세트") or {}).get(again[1], [])}]):
            return {"말": "아직 — 손으로 본다", "까닭": [f"--shortlist 에 {again[1]} 의 종이 다 있지 않다: " + " · ".join(less)]}
        if base.get("schema") != B.SCHEMA:
            raise Q.Hold("3 단계 앞부분의 판독이 지금 판의 도구로 읽은 것이 아니다 — 앞부분부터 다시 읽는다")
        if not before:
            received_ok(spec, chain, look)
        v = values(before["값_Eh"], recs) if before else values(base["값_Eh"], recs, chain, step4)
        if blind := [n for n, x in v.items() if x["폭"] is None and x["E"] is not None]:
            return {"말": "아직 — 앞 단계의 훑기 폭이 없는 종이 있다", "까닭": blind}
        old = before or base; (up, eq) = ({}, {}) if before else B.carried(chain, {n: n for n in GIVEN})
        low = {**old["표지"][Q.LOWER], **up, **B.lower(short, name, [n for n in names if n not in given and n not in double]), **(B.lower(short, again[1], double) if again else {})}
        ties = {**old["G 가 똑같은 다른 구조"], **eq, **{n: [list(x) for x in q] for n, q in B.equal(recs).items()}}
        j = judge(v, base["황산_이온"], low, ties); late = [f"{p['앞']} ↔ {p['뒤']}: {' · '.join(p['까닭'])}" for p in j["순서"] if p["말"] == "아직"]
        return {"말": "아직 — 손으로 본다", "까닭": late} if late else {"schema": SCHEMA, **j, "G 가 똑같은 다른 구조": ties, "두_배로_늘린_종": {r["종"]: r["두배"] for r in recs if r.get("두배")} if again else (before or {}).get("두_배로_늘린_종", {}),
                "물을_사이에_둔_쌍": base["물을_사이에_둔_쌍"], "고른_구조": {**old["고른_구조"], **({} if before else {n: {k: chain["고른_구조"][n][k] for k in ("고른_세트", "이름표", "잡", "E", "G")} for n in GIVEN}), **B.picked([x for x in recs if x["종"] not in given], name, again and again[1])}, "종": recs, "값_Eh": v}
    except Q.Hold as x:
        return {"말": "아직 — 손으로 본다", "까닭": [str(x)]}


def main():
    if "--selftest" in sys.argv:
        return selftest()
    if len(sys.argv) > 2 and sys.argv[1] in ("check", "run", "status"):
        try:
            adopt(of(sys.argv[2]), double=double_of(sys.argv[2]))
        except P.Refuse as x:
            print(f"⛔ {x}"); return 2
        return P.main()
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["list", "search", "build", "check", "run", "status", "read"]); ap.add_argument("set", nargs="?"); ap.add_argument("--xtb"); ap.add_argument("--out"); ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--double", action="store_true")
    ap.add_argument("--species", nargs="+", default=[]); ap.add_argument("--search", nargs="+", default=[]); ap.add_argument("--kept"); ap.add_argument("--step2", nargs="+", default=[]); ap.add_argument("--work", nargs="+", default=[]); ap.add_argument("--step3a"); ap.add_argument("--step4"); ap.add_argument("--chain"); ap.add_argument("--shortlist"); ap.add_argument("--early", action="store_true"); ap.add_argument("--after"); ap.add_argument("--json"); ap.add_argument("--records"); ap.add_argument("--again"); ap.add_argument("--again_work", nargs="+", default=[])
    a = ap.parse_args(); todo = a.species or [n for v in SETS.values() for n in v]
    if a.cmd == "list":
        for n in list(GIVEN) * (not a.species) + todo:
            sp = parse(n); print(f"  {n:<17s} 전하 {sp['q']:+d} · 원자 {B.n_atoms(sp)} · 주 꼴 {sp['main']} · " + ("2 단계에서 받는다" if n in GIVEN else f"묶음마다 {B.RULE[sp['kind']]}"))
        return 0
    if a.cmd == "search":
        if not a.xtb or not a.xtb.startswith("/") or not a.out:
            ap.error("search 는 --xtb (절대경로) 와 --out 이 있어야 한다")
        return max([B.search(a.xtb, os.path.abspath(a.out), [n], a.jobs, 2 * B.RULE[parse(n)["kind"]]) for n in todo]) if a.double else B.search(a.xtb, os.path.abspath(a.out), todo, a.jobs)      # --double = 카드 3 절의 '시작을 두 배로' (한 번만)
    if not a.set:
        ap.error("세트 폴더가 있어야 한다")
    root = os.path.abspath(a.set); sixth, wider = os.path.basename(root).startswith("zn_step3c_"), double_of(root); before = None
    if sixth != bool(a.after):
        ap.error("--after 는 여섯째 확인의 세트 (zn_step3c_…) 에만, 그 세트에는 늘 있어야 한다")
    if bool(a.again) != bool(a.again_work) or a.again and (sixth or wider or not double_of(a.again)):
        ap.error("--again 은 zn_step3d_… 이고 --again_work 와 함께, 본 세트를 읽을 때만 준다")
    try:
        before = Q.accept(a.after, KIND) if a.after else None
        if a.cmd == "build":
            if not a.search or not sixth and not wider and not (a.kept and (a.step2 if a.early else a.chain)) or wider and not a.species:
                ap.error("build 는 --search · --kept · --chain 이 있어야 한다 (판정 전에 지으면 --early · --step2 · 여섯째 확인의 세트는 --search · --after · 두 배로 늘린 세트는 --search · --species)")
            if wider:
                adopt(of(root, None, a.species), double=True)
            else:
                adopt(*((of(root, before),) if sixth else (of(root), received(os.path.abspath(a.kept), [P.load(f) for f in a.step2], a.early, None if a.early else Q.accept(a.chain, C.KIND)))))
            sp, h = P.build(root, a.search)
            print(f"세트를 지었다 · 종 {len(sp)} · 시작 구조 {sum(not t['same_as'] for s in sp for t in s['tags'])} · 봉인 {h}"); return 0
        if wider:
            ap.error("두 배로 늘린 세트는 따로 읽지 않는다 — 본 세트를 읽을 때 --again 으로 준다")
        if not (a.work and a.step3a and a.step4 and a.chain and a.shortlist):
            ap.error("read 는 --work · --step3a · --step4 · --chain · --shortlist 가 다 있어야 한다")
        Q.ledger(); chain, base = Q.accept(a.chain, C.KIND), Q.accept(a.step3a, B.KIND); fixed(chain); used = {os.path.basename(f): Q.sha(f) for f in (a.step4, a.chain)}
        if used[os.path.basename(a.step4)] != B.STEP4:
            raise P.Refuse("4 단계의 판독이 정해 둔 것과 다르다 (지문)")
        for what, d in [("3 단계 앞부분의 판독", base)] + [("앞 판독", before)] * bool(before):      # 다른 4 단계 · 사슬 · 앞부분의 값에서 나온 기록을 섞지 않으려는 것이다
            if off := [k for k, h_ in {**used, **({os.path.basename(a.step3a): Q.sha(a.step3a)} if d is before else {})}.items() if d["확정"]["받은_판독"].get(k) != h_]:
                raise P.Refuse(f"{what}이 지금 준 {' · '.join(off)} 에서 나온 것이 아니다 — 같은 파일을 준다")
        if before and left(before) != of(root):
            raise P.Refuse(f"앞 판독이 남긴 종 ({' · '.join(left(before)) or '없음'}) 과 세트의 종 ({' · '.join(of(root))}) 이 다르다")
        name = os.path.basename(root); more, seals = None, {}
        if a.again:
            r2 = os.path.abspath(a.again); adopt(of(r2), double=True); got, h2 = P.F.read(r2, [os.path.abspath(w) for w in a.again_work]); more, seals = (got, os.path.basename(r2)), {os.path.basename(r2): h2}
        adopt(of(root)); recs, h = P.F.read(root, [os.path.abspath(w) for w in a.work])
        r = B.located(reading(recs, P.load(os.path.join(root, "FUNNEL.json"))["species"], base, P.load(a.step4), chain, P.load(a.shortlist), name, before, None if before else given_files(root), more), name, a.work); r = B.located(r, more[1], a.again_work) if more else r; print("\n".join(show(r)))
        if "바인더" not in r:                                              # 표가 안 나왔으면 종마다의 이름표 · 폭도 찍지 않는다 (규칙 1)
            for f in B.withdraw(a.json, "zn_step3", KIND, [name], r["말"], a.records):      # 덜 끝난 자료로 다시 읽었다 (규칙 2)
                print(f"  ⚠ 앞의 확정 기록을 못 쓰게 바꿨다: {f}")
            return 3
        if a.json:
            Q.dump(a.json, Q.close({"세트": name, "봉인": h, **({"앞_세트": before["세트"], "앞_봉인": before["봉인"]} if before else {}), **r}, KIND, {name: h, **seals, **base["확정"]["세트"], **(before["확정"]["세트"] if before else {})}, [a.step3a, a.step4, a.chain, a.shortlist] + [a.after] * bool(before)))
        return 0
    except (P.Refuse, Q.Refuse) as x:
        print(f"⛔ {x}"); return 2


if __name__ == "__main__":
    sys.exit(main())
