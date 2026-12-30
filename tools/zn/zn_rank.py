#!/usr/bin/env python3
"""zn_rank.py — Zn 배터리 3 단계의 나머지: PVDF · PAA 사슬 3 (산 · –COO⁻ · 배열 rr · mm) · 이웃한 –COO⁻ 둘의 종 · 세트, 그리고 바인더끼리의 순서 판정 (카드 2 절 ① · 4 절).

  python3 tools/zn/zn_rank.py list
  python3 tools/zn/zn_rank.py search --xtb /절대/xtb --out D [--species 이름…] [--jobs 4]             시작 구조 훑기 (클라우드에서)
  python3 tools/zn/zn_rank.py build  <세트> --search D… --kept <db/structures/zn_step2_relaxed_…> --step2 <2 단계 판독 JSON…>
      [--early]   사슬 길이의 판정 전에 짓는다 — 개정 8 이 승인돼 있고 받을 네 종의 답이 굳었을 때만 (zn_chain.py keep --only 로 모은 구조 · 값은 안 찍는다)
  python3 tools/zn/zn_rank.py check  <세트> [--approved]
  python3 tools/zn/zn_rank.py run    <세트> --work W --orca /절대/orca [--species 이름…] [--np_cap 12] [--min_np 4] [--retry]
  python3 tools/zn/zn_rank.py status <세트> --work W [--width 150]
  python3 tools/zn/zn_rank.py read   <세트> --work W… --step3a F --step4 F --chain F [--json F]        교환의 표 · 황산 이온의 점검 · 바인더 짝마다의 말
  python3 tools/zn/zn_rank.py build  <zn_step3c_날짜> --search D… --after <위의 판독 JSON>                여섯째 확인의 세트 — 종은 그 판독이 남긴 짝에서 정해진다
  python3 tools/zn/zn_rank.py read   <zn_step3c_날짜> --work W… --step3a F --step4 F --chain F --after <같은 판독 JSON> [--json F]     앞 판독의 값에 더해 짝마다의 말을 다시 낸다
  python3 tools/zn/zn_rank.py --selftest

앞부분의 도구 zn_bind.py (놓는 법 · 꼴 · 러너) 를 그대로 부르고, 여기서 더하는 것은 셋이다: PAA 사슬 3 의 토막 · 앞 단계에서 받은 구조에 확인 단일점만 붙이는 종 · 순서 판정.
이름: 2 단계와 같다 (paa3mm_h = 사슬 3 · 배열 mm · 산 · zn_paa3mm_m = 그 –COO⁻ 토막에 [Zn(H₂O)₅]). 다섯 + 둘째 껍질 하나는 paa3rr_m_w4_out1. 나머지 (pvdf_w5 · paa3rr_d_w4 …) 는 zn_bind.py 의 것이다.
놓는 자리 · 시작의 씨앗은 2 단계의 것과 똑같다 (가운데 단위의 C=O 또는 –O⁻).
사슬 3 의 rr 는 2 단계의 답을 받아 (구조 · E · G · 훑기 폭) 확인 단일점 (Zn 반지름 1.39 Å · 혼성 범함수) 만 낸다. 2 단계의 판정이 '사슬 3 으로 굳힌다' 가 아니면 세트를 짓지 않는다.

순서의 규칙 (카드 4 절 · 개정 1 ⑤ ⑥ · 3 단계 앞부분의 등록): 두 바인더의 ΔΔG 가 ① 문턱 (0.05 eV · 전하가 다르면 0.10 · 훑기 폭이 더 넓으면 그 폭) 을 넘고 ② ΔΔE 와 부호가 같고 ③ 혼성 단일점에서도 부호가 같고
④ Zn 반지름을 1.39 Å 로 바꾼 만큼 옮겨도 부호 · 문턱이 그대로이고 ⑤ –COO⁻ 가 끼면 그 값을 δ (물 쪽으로 0.38 eV) 만큼, 또 황산 이온에서 잰 치우침이 있으면 그만큼 옮겨도 그대로이고 ⑥ 다섯 + 둘째 껍질 하나의 셈에서도 부호가 같을 때만 순서를 말한다.
⑥ 은 ① – ⑤ 를 넘은 짝에 든 바인더만 뒤에 낸다 (zn_step3c · 바인더의 답을 낸 토막 하나씩 · 자유 에너지의 부호만 보므로 확인 단일점은 없다). 그 꼴이 이완에서 하나도 안 남으면 ⑥ 을 넘지 못한 것이다.
표준 상태 (카드 2 절): 분자 수가 느는 만큼 +0.082 eV (1 기압 → 1 M) · 나온 물마다 +0.103 eV (55.34 M).

⛔ 이 도구가 못 하는 것
  · 고분자 사슬 · 막의 값이 아니다 (토막 하나 · 연속 용매).  · 전역 최저를 찾지 않는다.  · –COO⁻ 의 비율 (pH) 을 모른다 — 산과 –COO⁻ 를 따로 적을 뿐이다.
  · 물이 하나 나오는 식과 둘 나오는 식을 견주지 않는다 (이웃한 –COO⁻ 둘은 따로 싣는다).
"""
import argparse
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
from zn_bind import P, S, T  # noqa: E402

PAA = {f"paa3{t}_{s}": (-(s == "m"), 32 - (s == "m"), "O") for t in ("rr", "mm") for s in "hm"}      # 전하 · 원자 수 · 붙는 원소
B.LIG.update(PAA)
NAME = re.compile(rf"(zn_)?({'|'.join(PAA)})(_w4_out1)?")
GIVEN = {"paa3rr_m": -1, "zn_paa3rr_m": 1, "paa3rr_h": 0, "zn_paa3rr_h": 2}                          # 2 단계에서 받는 종 → 전하
SETS = {"zn_step3b": ["pvdf_w5", "pvdf", "zn_paa3mm_m", "paa3mm_m", "zn_paa3mm_h", "paa3mm_h", "paa3rr_d_w4", "paa3rr_d", "paa3mm_d_w4", "paa3mm_d"]}      # 세트 이름의 앞 (뒤는 _날짜) → 훑은 종의 차례. 받은 종이 늘 맨 앞이다
FIXED = "사슬 3 으로 굳힌다"                                              # zn_chain.py 의 말 — 이것이 아니면 짓지 않는다
SETS["zn_step3c"] = []                                                  # 여섯째 확인 — 종은 앞 판독이 남긴 짝에서 정해진다 (left)
FIVE, LEFT = "_w4_out1", " — 다섯 + 하나의 셈이 남았다"                  # 첫 껍질에 물 넷과 바인더 · 둘째 껍질에 물 하나인 꼴 · 그 셈이 남은 짝의 말끝
EARLY = "D-2026-12-30-zn-binder-cluster-amend8"                                # 사슬 길이의 판정 전에 지어도 된다는 결정
BINDERS = (("PAA –COO⁻", ("paa3rr_m", "paa3mm_m")), ("PAA –COOH", ("paa3rr_h", "paa3mm_h")), ("PVDF", ("pvdf",)), ("셀룰로스", ("cell",)))
SAME, MIXED, DELTA = 0.05, 0.10, 0.38                                    # eV — 순서의 문턱 (전하가 같은 짝 · 다른 짝: 개정 1 ⑤) · 아세트산 이온에서 잰 치우침 δ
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
    """3 단계의 판독 → 여섯째 확인을 낼 종. 앞의 다섯 조건을 넘은 짝에 든 바인더마다 하나 — 그 바인더의 답을 낸 토막의 것이다."""
    ko = {k for p in j["순서"] if p["말"].endswith(LEFT) for k in (p["앞"], p["뒤"])}
    return [j["바인더"][k]["토막"] + FIVE for k, _ in BINDERS if k in ko]


def of(root, after=None):
    """세트 이름 → 훑은 종의 차례. 이름은 <앞>_<날짜> 꼴만 받는다. 여섯째 확인의 세트는 지을 때 앞 판독 (after) 에서, 그 뒤에는 세트에 적힌 것에서 읽는다."""
    m = re.fullmatch(r"(\w+?)_(\d{4}_\d\d_\d\d)", os.path.basename(os.path.abspath(root)))
    if not m or m[1] not in SETS:
        raise P.Refuse(f"모르는 세트 이름 {os.path.basename(os.path.abspath(root))!r} — {' · '.join(SETS)} 뒤에 날짜를 붙인 것만 짓고 돌린다")
    if m[1] != "zn_step3c":
        return SETS[m[1]]
    if after is None and not os.path.exists(os.path.join(root, "FUNNEL.json")):
        raise P.Refuse(f"세트가 없다: {root}")
    todo = left(after) if after is not None else [s["name"] for s in P.load(os.path.join(root, "FUNNEL.json"))["species"]]
    if not todo:
        raise P.Refuse("앞 판독에 여섯째 확인이 남은 짝이 없다 — 이 세트는 필요 없다")
    who = [next((i for i, (_, ns) in enumerate(BINDERS) if n.endswith(FIVE) and n[:-len(FIVE)] in ns), -1) for n in todo]
    if -1 in who or who != sorted(set(who)):
        raise P.Refuse(f"여섯째 확인의 종이 아니거나 바인더 하나에 둘이 있다: {' · '.join(todo)}")
    return todo


def adopt(todo, given=None):
    """러너 (zn_strip.py) 가 이 단계의 종으로 짓고 · 돌리고 · 읽게 한다. given = 받은 종의 구조와 값을 내는 함수 (짓는 때만)."""
    B.adopt(todo)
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


def received(kept, docs, soon=False):
    """2 단계의 답 → 받은 종의 (구조, 값) 을 내는 함수. 사슬 길이가 3 으로 굳지 않았거나 구조의 지문이 다르면 거부한다. soon = 판정 전 (개정 8): 받을 네 종의 답이 굳었는지만 본다."""
    (v, todo), idx = C.merge(docs, C.sets()), P.load(os.path.join(kept, "INDEX.json"))["종"]
    if soon:
        early(); late = C.settled(v, todo, list(GIVEN))
        if late:
            raise P.Refuse(f"받을 종의 답이 아직 굳지 않았다: {' · '.join(late)}")
    elif not (said := C.read(docs)["말"]).startswith(FIXED):
        raise P.Refuse(f"2 단계의 판정이 '{FIXED}' 가 아니다 ({said}) — 이 세트는 사슬 3 의 것이다")

    def start(n):
        f, x, i = os.path.join(kept, n + ".xyz"), v[n], idx[n]; b = open(f, "rb").read()
        if hashlib.sha256(b).hexdigest() != i["파일_sha256"] or not i["잡"].startswith(f"{n}__{x['이름표']}_"):
            raise P.Refuse(f"{n}: 남겨 둔 구조가 목록의 지문이나 판독의 답과 다르다")
        at = P.read_xyz(f)
        if len(at) != B.n_atoms(parse(n)) or B.shape(at) != parse(n)["main"]:
            raise P.Refuse(f"{n}: 받은 구조의 원자 수나 꼴이 다르다 ({len(at)} · {B.shape(at)})")
        return at, {"E": x["E"], "G": x["G"], "폭": x["폭"], "값": f"{x['세트']} · {i['잡']}", "구조": os.path.relpath(f, P.REPO).replace(os.sep, "/")}
    return start


# ── 셈 ──────────────────────────────────────────────────────────────────────
has_zn = lambda n: n.startswith("zn_") or bool(re.search(r"(?:^|_)w\d", n))
cplx = lambda n: ("zn_" + n) if n in PAA else n + "_w5"


def react(v, right, left, water=0):
    """식 하나 (왼쪽 → 오른쪽 + 물 water 개) 의 {'E' · 'G' · '반지름E' · '혼성E' (eV), '폭'}. ΔG 에는 분자 수가 느는 만큼 1 M 몫과 나온 물의 농도 몫. 빠진 값이 있으면 그 칸은 None."""
    def e(n, k):
        x = v.get(n) or {}
        return x.get("E") if k == "반지름E" and not has_zn(n) else x.get(k)
    out, dn = {}, len(right) + water - len(left)
    for k in K:
        a, b = [e(n, k) for n in right] + [e("h2o", k)] * water, [e(n, k) for n in left]
        out[k] = None if None in a + b else (sum(a) - sum(b)) * P.EV + (dn * P.STD_1M + water * P.STD_W) * (k == "G")
    w = [(v.get(n) or {}).get("폭") for n in right + left]; out["폭"] = None if None in w else max(w)
    return out


def sane(v):
    """수가 아닌 값 (NaN · 무한대) 이 있으면 거부한다 — 견줄 때 '문턱을 넘지 않는다' 도 '부호가 다르다' 도 거짓이 되어 확인이 조용히 지나간다 (12-30 · 결과 전에 더했다)."""
    for n, x in v.items():
        for k, y in x.items():
            if y is not None and not (isinstance(y, (int, float)) and math.isfinite(y)):
                raise P.Refuse(f"{n}: {k} 가 수가 아니다 ({y!r}) — 손으로 본다")
    return v


def values(step4, *docs):
    """판독 JSON 들 → 종마다의 값 (Eh). 물 · [Zn(H₂O)₆]²⁺ · 다섯 + 하나는 4 단계의 것 (받은 물은 0 단계의 값이다), 나머지는 저마다의 세트. 같은 종이 두 곳에 있으면 거부한다."""
    v = {}
    for d, only in [(step4, ("h2o", "w6", "w5_out1", "coo_w5"))] + [(d, None) for d in docs]:
        for n, x in P.values([r for r in d["종"] if not r["남은_잡"]]).items():
            if only and n not in only:
                continue
            if n in v:
                raise P.Refuse(f"{n}: 두 세트에 다 있다")
            v[n] = {"E": x["물속E"], "G": x["물속G"], "반지름E": x["반지름E"], "혼성E": x["혼성E"], "폭": x["폭"] if x["폭"] is not None else 0.0 if n == "h2o" else None}
    old = B.known()["w6"]; new = v.get("w6")
    if new and new["G"] is not None and old["G"] < new["G"] - 0.01 / P.EV:
        raise P.Refuse("0 단계의 [Zn(H₂O)₆]²⁺ 가 4 단계의 답보다 0.01 eV 넘게 낮다 — 확인 단일점이 다른 구조의 것이다 · 손으로 본다")
    if "coo" not in v:
        v["coo"] = dict(B.known()["coo"])                                 # 사슬 1 의 맨 –COO⁻ (2 단계 첫 묶음)
    return sane(v)


def table(v):
    """바인더마다의 교환 — 배열이 둘이면 ΔG 가 낮은 쪽을 쓰고 둘의 차를 적는다 (카드 1b). 하나라도 안 끝났으면 그 바인더는 '아직'. 다 돌았는데 주 꼴이 하나도 안 남은 배열은 '떨어짐' 이고, 배열이 다 떨어졌으면 값이 없다."""
    out = {}
    for ko, ns in BINDERS:
        gone = [n for n in ns if cplx(n) in v and v[cplx(n)]["E"] is None]
        if len(gone) == len(ns):
            out[ko] = {"토막": None, "떨어짐": gone}; continue
        x = {n: react(v, [cplx(n)], ["w6", n], 1) for n in ns if n not in gone}
        if any(r["G"] is None or r["폭"] is None for r in x.values()):
            out[ko] = {"토막": None, "아직": [n for n, r in x.items() if r["G"] is None or r["폭"] is None]}; continue
        n = min(x, key=lambda i: x[i]["G"]); q = B.LIG[n][0]; o = [r["G"] for r in x.values()]
        out[ko] = {**x[n], "토막": n, "전하": q, "배열_차": max(o) - min(o) if len(o) > 1 else None, "떨어진_배열": gone, "다섯_더하기_하나": react(v, [n + FIVE], ["w5_out1", n], 1)["G"],
                   "다섯_떨어짐": n + FIVE in v and v[n + FIVE]["E"] is None}
    return out


def lean(v):
    """황산 이온에서 잰 치우침 (eV · + = 우리 방법이 음이온의 산소를 물보다 더 좋아하는 만큼 · − = 덜) — 잰 눈금에서 0.10 eV (훑기 폭이 더 넓으면 그 폭) 안이면 0. 값이 없으면 None."""
    a = react(v, ["so4_w5_out1"], ["so4_w6x"])
    if a["G"] is None or a["폭"] is None:
        return None
    d = a["G"] - B.EXP
    return -d if abs(d) > max(B.NEAR, a["폭"]) else 0.0


def order(a, b, bias):
    """바인더 둘 (table 의 줄) → {'차', '문턱', '말', '까닭'}. 말 = 아직 · 갈리지 않는다 · 앞이 낫다 · 뒤가 낫다 · 앞 (뒤) 이 낫다 — 다섯 + 하나의 셈이 남았다. 앞이 낫다 = 앞의 바인더로 바꾸는 것이 더 유리하다."""
    if a.get("떨어짐") or b.get("떨어짐"):
        return {"차": None, "문턱": None, "말": "셈하지 않는다", "까닭": [f"{' · '.join(a.get('떨어짐', []) + b.get('떨어짐', []))} 은 이완하면 첫 껍질에서 떨어진다"]}
    mixed = a["토막"] and b["토막"] and a["전하"] != b["전하"]
    if a["토막"] is None or b["토막"] is None or mixed and bias is None or any(x[k] is None for x in (a, b) for k in K):
        return {"차": None, "문턱": None, "말": "아직", "까닭": ["값이 다 모이지 않았다"]}
    d = {k: a[k] - b[k] for k in K}; thr = max(MIXED if mixed else SAME, a["폭"], b["폭"]); s = math.copysign(1.0, d["G"])
    why = [] if abs(d["G"]) > thr else [f"차 {abs(d['G']):.2f} eV 가 문턱 {thr:.2f} eV 를 넘지 않는다"]
    why += ["ΔE 와 ΔG 의 부호가 다르다"] * (d["E"] * s <= 0) + ["혼성 범함수에서 부호가 다르다"] * (d["혼성E"] * s <= 0)
    moved = d["G"] + d["반지름E"] - d["E"]
    why += [f"Zn 반지름을 1.39 Å 로 바꾸면 차가 {moved:+.2f} eV 가 된다"] * (moved * s <= thr)
    if mixed:
        for off in [DELTA] + [bias] * (bias != 0):                          # 전하가 더 음인 쪽의 교환 에너지를 off 만큼 올린다 (−면 내린다) — 둘 다 견뎌야 한다
            t = d["G"] + off * (b["전하"] - a["전하"]); why += [f"–COO⁻ 를 {off:+.2f} eV 옮기면 차가 {t:+.2f} eV 가 된다"] * (t * s <= thr)
    win = "앞이 낫다" if s < 0 else "뒤가 낫다"; hold = abs(d["G"]) - thr if (b["전하"] - a["전하"]) * s < 0 else 0.0; r = {"차": d, "문턱": thr, "견디는_옮김": hold if hold > 0 else None}      # –COO⁻ 가 낫다는 말이 몇 eV 를 옮길 때까지 남나
    if not why and (gone := [x["토막"] for x in (a, b) if x.get("다섯_떨어짐")]):
        why = [f"다섯 + 둘째 껍질 하나의 꼴이 이완하면 남지 않는다 ({' · '.join(gone)})"]
    if not why:
        five = None if None in (a["다섯_더하기_하나"], b["다섯_더하기_하나"]) else a["다섯_더하기_하나"] - b["다섯_더하기_하나"]
        if five is None:
            return {**r, "말": win + LEFT, "까닭": []}
        why = [f"다섯 + 둘째 껍질 하나로 세면 차가 {five:+.2f} eV 가 된다"] * (five * s <= 0)
    return {**r, "말": "갈리지 않는다" if why else win, "까닭": why}


def checks(p, t, bias):
    """짝 하나 (judge 의 '순서' 줄) 의 확인마다 → [(이름, 차 eV, 넘었나)]. 그 짝에 해당 없는 확인 (–COO⁻ 가 안 낀 짝의 보정) 과 아직 안 낸 다섯 + 하나는 차와 답이 None 이다. 다섯 + 하나의 꼴이 이완에서 안 남았으면 차는 None 이고 답은 False 다.
    order 가 말로 적은 것을 수로 다시 낸다 — 페이지 · 그림 · 자료 묶음이 같은 수를 쓰게 하려고 둔다. 하나라도 False 면 order 의 말은 '갈리지 않는다' 다 (시험이 둘을 맞댄다)."""
    a, b, d, thr = t[p["앞"]], t[p["뒤"]], p["차"], p["문턱"]; s, dq = math.copysign(1.0, d["G"]), b["전하"] - a["전하"]
    far, same = (lambda x: x * s > thr), (lambda x: x * s > 0); o, gone = [a["다섯_더하기_하나"], b["다섯_더하기_하나"]], a.get("다섯_떨어짐") or b.get("다섯_떨어짐")
    out = [("자유 에너지", d["G"], far), ("에너지", d["E"], same), ("다른 방법", d["혼성E"], same), ("Zn 반지름", d["G"] + d["반지름E"] - d["E"], far), ("–COO⁻ 보정", d["G"] + DELTA * dq if dq else None, far),
           ("황산 이온 보정", d["G"] + bias * dq if dq and bias else None, far), ("다섯 + 하나", None if None in o else o[0] - o[1], same)]
    return [(k, x, (False if k == "다섯 + 하나" and gone else None) if x is None else bool(g(x))) for k, x, g in out]


def rows(v):
    """순서와 상관없는 줄 — 3 단계 앞부분의 식과 이웃한 –COO⁻ 둘 (물이 둘 나온다)."""
    L = []
    for g, ko in (("so4", "황산 이온"), ("coo", "–COO⁻ (사슬 1)")):
        L += [(f"{ko}: 물 낀 쌍 → 맞닿은 쌍 (나온 물은 둘째 껍질에)", [g + "_w5_out1"], [g + "_w6x"], 0), (f"{ko}: 물 낀 쌍 → 맞닿은 쌍 + 물", [g + "_w5"], [g + "_w6x"], 1), (f"{ko}: 교환 (떨어진 이온에서)", [g + "_w5"], ["w6", g], 1)]
    L += [("–COO⁻ (사슬 1): 교환 (물 둘을 단 이온에서)", ["coo_w5"], ["w6", "coo_aq2"], 3)] + [(f"이웃한 –COO⁻ 둘 ({t}): 물 둘을 바꾸기", [f"paa3{t}_d_w4"], ["w6", f"paa3{t}_d"], 2) for t in ("rr", "mm")]
    return [{"식": n, **react(v, r, le, w)} for n, r, le, w in L]


def judge(v):
    t, b = table(sane(v)), lean(v); names = [ko for ko, _ in BINDERS]
    return {"바인더": t, "치우침_황산": b, "순서": [{"앞": x, "뒤": y, **order(t[x], t[y], b)} for i, x in enumerate(names) for y in names[i + 1:]], "그_밖의_식": rows(v)}


def toy(gone=(), hole=(), bias=0.0, five=None, **k):
    """만든 판독 (시험용) — 바인더마다 e (ΔE eV) · g (ΔG 의 전자 몫 · 없으면 e) · hy (혼성) · rz (Zn 반지름을 바꾼 값) · w (폭) 를 coo= · acid= · pvdf= · cell= 로 준다. gone = 이완에서 떨어진 토막 · hole = 아직 없는 토막 · five = {바인더: 다섯 + 하나의 ΔG (None 이면 그 꼴이 이완에서 안 남은 것)}. 말과 까닭은 judge 가 쓴 그대로다."""
    v = {n: dict.fromkeys(K, 0.0) | {"폭": 0.0} for n in ("w6", "h2o", "w5_out1", "so4_w6x")}
    v["so4_w5_out1"] = {**dict.fromkeys(K, (B.EXP - bias) / P.EV), "폭": 0.01}
    for (ko, ns), kw, e0 in zip(BINDERS, ("coo", "acid", "pvdf", "cell"), (-0.45, 0.05, 0.35, 0.12)):
        x = {"e": e0, **k.get(kw, {})}
        for i, n in enumerate(ns):
            up, c = (0.0 if i == 0 else x.get("other", 0.04)), cplx(n); v[n] = {**dict.fromkeys(K, 0.0), "폭": 0.01}
            e = {"E": x["e"], "G": x.get("g", x["e"]) - P.STD_W, "반지름E": x.get("rz", x["e"]), "혼성E": x.get("hy", x["e"])}
            v[c] = {**dict.fromkeys(K), "폭": None} if n in gone else {**{q: (y + up) / P.EV for q, y in e.items()}, "폭": x.get("w", 0.02)}
            if n in hole:
                del v[c]
            if five and ko in five:
                v[n + FIVE] = {**dict.fromkeys(K), "폭": None} if five[ko] is None else {**dict.fromkeys(K, 0.0), "G": (five[ko] - P.STD_W + up) / P.EV, "폭": 0.02}
    return {"세트": "s", "봉인": "0" * 64, "종": [], **judge(v)}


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
    for n in [*GIVEN, *SETS["zn_step3b"], "cell_w5", "cell", "so4_w5_out1", "so4_w6x"]:
        if n in gone:
            ix[n] = {"없음": "이완하면 떨어진다"}; continue
        open(os.path.join(d, n + ".xyz"), "wb").write(got[n]); ix[n] = {"파일": n + ".xyz", "파일_sha256": hashlib.sha256(got[n]).hexdigest()}
    json.dump({"종": ix}, io.open(os.path.join(d, "INDEX.json"), "w", encoding="utf-8"), ensure_ascii=False)


def show(r):
    f = lambda x: "     —" if x is None else f"{x:+7.3f}"; w = lambda x: "   —" if x is None else f"{x:.3f}"
    L = ["물 하나를 바인더로 바꾸기 (eV · 음수 = 바인더가 좋다)       ΔE      ΔG    ΔE[Zn 1.39 Å]  혼성 ΔE   훑기 폭   배열의 차"]
    L += [f"  {k:<14s} " + (f"{x['토막']:<28s} " + "  ".join(f(x[c]) for c in K) + f"   {w(x['폭'])}   {w(x['배열_차'])}" + (f"   ({' · '.join(x['떨어진_배열'])} 은 떨어진다)" if x["떨어진_배열"] else "") if x["토막"] else "이완하면 첫 껍질에서 떨어진다 — " + " · ".join(x["떨어짐"]) if "떨어짐" in x else "아직 — " + " · ".join(x["아직"])) for k, x in r["바인더"].items()]
    L += ["", "그 밖의 식 (바인더 순서와 상관없다 · 물이 나오는 수가 다르면 서로 견주지 않는다)"] + [f"  {x['식']:<48s} " + "  ".join(f(x[c]) for c in K) + f"   {w(x['폭'])}" for x in r["그_밖의_식"]]
    L += ["", "황산 이온에서 잰 치우침: " + ("아직" if r["치우침_황산"] is None else f"{r['치우침_황산']:+.2f} eV"), "바인더 짝 (앞 − 뒤)"]
    for x in r["순서"]:
        d = x["차"]; L.append(f"  {x['앞']} ↔ {x['뒤']}: " + (f"ΔΔG {d['G']:+.3f} eV (문턱 {x['문턱']:.2f}) → " if d else "") + x["말"] + (" (" + " · ".join(x["까닭"]) + ")" if x["까닭"] else "") + (f" · –COO⁻ 를 {x['견디는_옮김']:.2f} eV 까지 옮겨도 차가 문턱을 넘는다" if x.get("견디는_옮김") else ""))
    return L + ["  ⛔ 절대값으로 쓰지 않는다 · '붙잡는다' 가 아니라 '물 하나를 바꾸는 것이 … 만큼 유리하다' 로만 쓴다 · 이웃한 –COO⁻ 둘은 물이 둘 나와 이 순서에 넣지 않는다"]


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
        ev = P.EV; E = lambda e, w=0.01, **k: {"E": e / ev, "G": (e + 0.5) / ev, "반지름E": (e - 1.0) / ev, "혼성E": (e - 5.0) / ev, "폭": w, **k}
        v = {"w6": E(-60.0), "h2o": E(-10.0), "so4": E(-20.0), "so4_w5": E(-71.0), "so4_w6x": E(-80.5), "so4_w5_out1": E(-80.4), "coo": E(-30.0), "coo_w5": E(-80.7), "coo_w6x": E(-90.0), "coo_w5_out1": E(-90.2), "coo_aq2": E(-50.6), "cell": E(-40.0), "cell_w5": E(-89.9)}
        r = react(v, ["coo_w5"], ["w6", "coo_aq2"], 3)
        chk(near(r["E"], -80.7 - 30.0 + 60.0 + 50.6) and near(r["G"], r["E"] + 0.5 * (4 - 2) + 2 * P.STD_1M + 3 * P.STD_W) and near(r["반지름E"], r["E"] - 1.0 + 1.0), "식: 물 셋이 나오면 분자가 둘 는다 → 1 M 몫 둘 + 물의 농도 몫 셋 · 물과 맨 이온은 반지름을 바꿔도 같은 값")
        R = {x["식"].split(" (")[0] if "맞닿은 쌍 +" in x["식"] else x["식"]: x for x in rows(v)}; one = next(x for k, x in R.items() if k.startswith("황산 이온: 물 낀 쌍 → 맞닿은 쌍 +")); two = next(x for k, x in R.items() if k.startswith("황산 이온: 물 낀 쌍 → 맞닿은 쌍 ("))
        chk(near(one["G"], one["E"] + 0.5 + 0.0820 + 0.1031) and near(two["G"], two["E"]) and near(react(v, ["cell_w5"], ["w6", "cell"], 1)["G"], 0.1 + 0.1031), "식: 물 하나가 더 나오면 +0.185 eV · 조성이 같으면 0 · 카드의 교환식은 +0.103 eV (카드 2 절)")
        old = {x["식"]: x["G"] for x in B.table(v)}; d = {k: next(x["G"] for x in rows(v) if x["식"] == k.replace("–COO⁻:", "–COO⁻ (사슬 1):").replace(" · 카드의 식", "")) - g for k, g in old.items() if not k.startswith("셀룰로스")}
        chk(sorted(round(x, 4) for x in d.values()) == [0.0, 0.0, 0.0, 0.0, 0.082, 0.082, 0.164] and max(d, key=d.get).startswith("–COO⁻: 교환 (물 둘"), "식: 앞부분 도구의 표와 다른 것은 분자 수가 느는 세 줄뿐이다 (거기서 1 M 몫이 빠졌다)")
        chk(react({k: x for k, x in v.items() if k != "cell"}, ["cell_w5"], ["w6", "cell"], 1) == {**{k: None for k in K}, "폭": None}, "⛔음성: 값이 하나라도 없으면 빈칸")
        # ④ 표 · 순서
        base_ = {**v, "w5_out1": E(-60.2), "pvdf": E(-40.0), "pvdf_w5": E(-89.7), "paa3rr_h": E(-40.0), "zn_paa3rr_h": E(-90.05), "paa3mm_h": E(-40.0), "zn_paa3mm_h": E(-89.95), "paa3rr_m": E(-40.0), "zn_paa3rr_m": E(-90.6), "paa3mm_m": E(-40.0), "zn_paa3mm_m": E(-90.7)}
        t = table(base_)
        chk(t["PAA –COO⁻"]["토막"] == "paa3mm_m" and near(t["PAA –COO⁻"]["E"], -0.7) and near(t["PAA –COO⁻"]["배열_차"], 0.1) and t["PAA –COOH"]["토막"] == "paa3rr_h" and near(t["PVDF"]["E"], 0.3) and t["PVDF"]["배열_차"] is None and t["PAA –COO⁻"]["전하"] == -1, "표: 배열 둘 가운데 ΔG 가 낮은 쪽 · 둘의 차")
        t2 = table({k: x for k, x in base_.items() if k != "zn_paa3mm_h"}); chk(t2["PAA –COOH"]["토막"] is None and t2["PAA –COOH"]["아직"] == ["paa3mm_h"] and t2["PVDF"]["토막"] == "pvdf", "⛔음성: 배열 하나가 안 끝났으면 그 바인더의 값을 내지 않는다")
        off_ = lambda *n: {**base_, **{x: {**base_[x], "E": None, "G": None} for x in n}}; t3 = table(off_("zn_paa3rr_h")); t5 = table(off_("zn_paa3rr_h", "zn_paa3mm_h")); s5 = "\n".join(show(judge(off_("pvdf_w5", "zn_paa3rr_m"))))
        chk(t3["PAA –COOH"]["토막"] == "paa3mm_h" and t3["PAA –COOH"]["떨어진_배열"] == ["paa3rr_h"] and t3["PAA –COOH"]["배열_차"] is None and t["PAA –COOH"]["떨어진_배열"] == [], "표: 배열 하나만 떨어졌으면 남은 배열을 쓰고 그 말을 적는다")
        chk(t5["PAA –COOH"] == {"토막": None, "떨어짐": ["paa3rr_h", "paa3mm_h"]} and order(t5["PAA –COOH"], t5["PVDF"], 0.0)["말"] == order(t5["PVDF"], t5["PAA –COOH"], 0.0)["말"] == "셈하지 않는다" and "첫 껍질에서 떨어진다 — pvdf" in s5 and "(paa3rr_m 은 떨어진다)" in s5, "⛔음성: 배열이 다 떨어졌으면 '아직' 이 아니라 떨어졌다고 적고 순서를 셈하지 않는다")
        t4 = table({**base_, "pvdf_w4_out1": E(-90.0)}); chk(near(t4["PVDF"]["다섯_더하기_하나"], -90.0 - 10.0 + 60.2 + 40.0 + P.STD_W) and t4["셀룰로스"]["다섯_더하기_하나"] is None, "표: 다섯 + 하나의 셈은 양쪽 다 그 꼴에서 — [Zn(H₂O)₅]·H₂O 를 기준으로")
        X = lambda g, q=0, w=0.01, e=None, rz=None, hy=None, five=None: {"토막": "x", "전하": q, "폭": w, "G": g, "E": g if e is None else e, "반지름E": (g if e is None else e) + (rz or 0.0), "혼성E": g if hy is None else hy, "배열_차": None, "다섯_더하기_하나": five}
        say = lambda a, b, bias=0.0: order(a, b, bias)["말"]; why = lambda a, b, bias=0.0: " ".join(order(a, b, bias)["까닭"])
        chk(say(X(-0.2), X(0.0)) == "앞이 낫다 — 다섯 + 하나의 셈이 남았다" and say(X(0.0), X(-0.2)).startswith("뒤가 낫다") and say(X(-0.2, five=-0.1), X(0.0, five=0.1)) == "앞이 낫다", "순서: 음수 쪽이 낫다 · 다섯 + 하나의 셈이 없으면 남았다고 적는다")
        chk("문턱 0.05" in why(X(-0.05), X(0.0)) and why(X(-0.051), X(0.0)) == "" and "문턱 0.12" in why(X(-0.1, w=0.12), X(0.0)), "순서 ①: 문턱 0.05 eV · 훑기 폭이 더 넓으면 그 폭")
        chk("부호가 다르다" in why(X(-0.2, e=0.01), X(0.0)) and "혼성" in why(X(-0.2, hy=0.01), X(0.0)), "순서 ② ③: ΔE · 혼성의 부호가 다르면 갈리지 않는다")
        chk("1.39" in why(X(-0.2, rz=0.16), X(0.0)) and why(X(-0.2, rz=0.14), X(0.0)) == "" and "1.39" in why(X(-0.2, rz=0.4), X(0.0)), "순서 ④: 반지름을 바꾼 만큼 옮겼을 때 문턱 안으로 들거나 부호가 바뀌면 갈리지 않는다")
        chk("-0.04 eV" in why(X(-0.2, e=-0.3, rz=0.16), X(0.0)) and why(X(-0.2, e=-0.1, rz=0.14), X(0.0)) == "", "순서 ④: 옮기는 것은 ΔG 다 — 반지름을 바꾼 ΔE 의 차만큼")
        chk("0.38" in why(X(-0.47, -1), X(0.0)) and why(X(-0.49, -1), X(0.0)) == "" and "0.60" in why(X(-0.6, -1), X(0.0), 0.6), "순서 ⑤: –COO⁻ 가 앞이면 받은 차가 0.48 eV 를 넘어야 하고, 황산에서 잰 치우침이 δ 보다 크면 그것도 견뎌야 한다")
        chk("-0.20" in why(X(0.25, -1), X(0.0), -0.2) and why(X(0.35, -1), X(0.0), -0.2) == "" and why(X(-0.6, -1), X(0.0), -0.2) == "" and why(X(-0.2), X(0.0), -9.0) == "", "순서 ⑤: 황산이 거꾸로 (음이온을 덜 좋아하는 쪽) 치우쳤으면 –COO⁻ 가 못하다는 말이 그만큼 내려도 남아야 한다 · 중성 짝은 옮기지 않는다")
        chk("0.38" in why(X(0.0), X(-0.47, -1)) and why(X(0.0), X(-0.49, -1)) == "" and why(X(0.12, -1), X(0.0)) == "" and "문턱 0.10" in why(X(0.09, -1), X(0.0)), "순서 ⑤: 뒤에 와도 같은 말이고, –COO⁻ 가 더 나쁘다는 말은 옮겨도 그대로다 (문턱은 0.10)")
        h_ = lambda a, b: order(a, b, 0.0)["견디는_옮김"]; chk(near(h_(X(-0.6, -1), X(0.0)), 0.5) and near(h_(X(0.0), X(-0.6, -1)), 0.5) and h_(X(0.6, -1), X(0.0)) is h_(X(-0.6), X(0.0)) is h_(X(-0.05, -1), X(0.0)) is None, "순서: –COO⁻ 가 낫다는 차가 몇 eV 옮길 때까지 문턱을 넘는지 적는다 (–COO⁻ 가 낀 짝에서만)")
        def agree(n=4000):
            """만든 짝마다 — 확인을 다 넘은 것과 '갈리지 않는다' 가 아닌 것이 같은가. 까닭의 수도 넘지 못한 확인의 수와 같아야 한다 (다섯 + 하나는 앞의 다섯을 넘은 뒤에만 센다)."""
            r_, seen = random.Random(7), set()
            for _ in range(n):
                g = lambda: round(r_.uniform(-0.7, 0.7) * r_.choice((0.15, 1.0)), 3); mk = lambda q: {**X(g(), q), "E": g(), "혼성E": g(), "반지름E": g(), "폭": r_.choice((0.01, 0.12)), "다섯_더하기_하나": r_.choice((None, g())), "다섯_떨어짐": False}
                t_ = {"앞": mk(r_.choice((0, -1))), "뒤": mk(0)}; x_ = t_[r_.choice("앞뒤")]; x_.update({"다섯_더하기_하나": None, "다섯_떨어짐": True} if r_.random() < 0.2 else {}); b_ = r_.choice((0.0, 0.0, 0.2, -0.2)); o_ = order(t_["앞"], t_["뒤"], b_); c_ = checks({"앞": "앞", "뒤": "뒤", **o_}, t_, b_)
                no = [k for k, x, y in c_ if y is False]; five = "다섯 + 하나" in no; core = [k for k in no if k != "다섯 + 하나"]
                if (o_["말"] == "갈리지 않는다") != bool(no) or (len(o_["까닭"]) != len(core) if core else len(o_["까닭"]) != five) or not near(c_[0][1], o_["차"]["G"]):
                    return False
                seen |= {*no, o_["말"]}
            return len(seen) == 7 + 5                                        # 일곱 확인이 다 한 번은 막았고 말 다섯 (앞 · 뒤 · 다섯 + 하나가 남은 것 둘 · 갈리지 않는다) 이 다 나왔나
        chk(agree(), "순서: 확인마다의 차 (checks) 가 말 (order) 과 늘 맞는다 — 만든 짝 4,000 개")
        no5 = {**X(-0.2), "다섯_떨어짐": True, "토막": "pvdf"}; c5 = checks({"앞": "a", "뒤": "b", **order(no5, X(0.0, five=0.1), 0.0)}, {"a": no5, "b": X(0.0, five=0.1)}, 0.0)[-1]
        chk(say(no5, X(0.0, five=0.1)) == say(X(0.0, five=0.1), no5) == "갈리지 않는다" and why(no5, X(0.0)) == "다섯 + 둘째 껍질 하나의 꼴이 이완하면 남지 않는다 (pvdf)" and c5 == ("다섯 + 하나", None, False) and "0.05" in why({**no5, "G": -0.01, "E": -0.01, "반지름E": -0.01, "혼성E": -0.01}, X(0.0)), "순서 ⑥: 다섯 + 하나의 꼴이 이완에서 안 남으면 넘지 못한 것이다 · 앞의 다섯에서 막힌 짝에는 적지 않는다")
        t6 = table({**base_, "pvdf_w4_out1": {**dict.fromkeys(K), "폭": None}}); chk(t6["PVDF"]["다섯_떨어짐"] is True and t4["PVDF"]["다섯_떨어짐"] is False and t["PVDF"]["다섯_떨어짐"] is False, "표: 다섯 + 하나를 돌렸는데 꼴이 안 남은 것과 아직 안 돌린 것을 가른다")
        chk("다섯" in why(X(-0.2, five=0.1), X(0.0, five=0.0)) and say(X(-0.2, five=0.1), X(0.0, five=0.0)) == "갈리지 않는다", "순서 ⑥: 다섯 + 하나의 셈에서 부호가 다르면 갈리지 않는다")
        chk(say(X(-0.6, -1), X(0.0), None) == "아직" and say(X(-0.2), X(0.0), None).startswith("앞이 낫다") and all(say({**X(-0.2), k: None}, X(0.0)) == "아직" for k in K), "⛔음성: 값이나 황산의 점검이 없으면 '아직' — 황산은 –COO⁻ 가 낀 짝에만 필요하다")
        # ⑤ 황산의 치우침
        so = lambda g, w=0.01: {"so4_w5_out1": {"G": g / ev, "E": 0.0, "폭": w}, "so4_w6x": {"G": 0.0, "E": 0.0, "폭": 0.0}}
        chk(lean(so(-0.05)) == 0.0 and near(lean(so(-0.3)), 0.3 + B.EXP) and near(lean(so(0.3)), B.EXP - 0.3) and lean(so(-0.3, 0.4)) == 0.0 and lean({}) is None, "황산의 치우침: 눈금 안이면 0 · 음이온을 더 좋아하면 + · 덜 좋아하면 − · 값이 없으면 None")
        # ⑥ 받은 구조
        W = tempfile.mkdtemp(prefix="zn_rank_t_"); keep = (C.read, C.merge)
        try:
            at = {"paa3rr_m": first("zn_step2a_2026_12_24", "paa3rr_m"), "zn_paa3rr_m": first("zn_step2a_2026_12_24", "zn_paa3rr_m"), "paa3rr_h": first("zn_step2d_2026_12_28", "paa3rr_h"), "zn_paa3rr_h": first("zn_step2d_2026_12_28", "zn_paa3rr_h")}
            idx = {}
            for n, x in at.items():
                b = (f"{len(x)}\n{n}\n" + "\n".join(f"{e} {p[0]:.6f} {p[1]:.6f} {p[2]:.6f}" for e, p in x) + "\n").encode(); open(os.path.join(W, n + ".xyz"), "wb").write(b)
                idx[n] = {"파일": n + ".xyz", "세트": "s", "잡": f"{n}__A2_opt", "파일_sha256": hashlib.sha256(b).hexdigest()}
            P.dump(os.path.join(W, "INDEX.json"), {"종": idx}); val = {n: {"E": -1.0, "G": -0.9, "폭": 0.02, "세트": "s", "이름표": "A2", "잡": "fq"} for n in at}
            said = [FIXED + " — …"]; C.read, C.merge = lambda d: {"말": said[0]}, lambda d, k: (val, [])
            g = received(W, []); a_, u = g("zn_paa3rr_m")
            chk(len(a_) == 47 and u["E"] == -1.0 and u["폭"] == 0.02 and "A2_opt" in u["값"], "받은 종: 2 단계가 고른 구조와 값을 옮긴다")
            for lab, f in (("사슬 4 를 더한다", lambda: said.__setitem__(0, "사슬 4 를 더한다 — …")), ("아직", lambda: said.__setitem__(0, "아직 — …"))):
                f(); chk(refuses(lambda: received(W, []), word=FIXED), f"⛔음성: 판정이 '{lab}' 면 세트를 짓지 않는다")
            said[0] = FIXED; val["paa3rr_h"]["이름표"] = "B1"; g = received(W, []); chk(refuses(lambda: g("paa3rr_h"), word="다르다") and g("zn_paa3rr_h"), "⛔음성: 남겨 둔 구조가 판독의 답과 다른 잡이면 거부")
            val["paa3rr_h"]["이름표"] = "A2"; open(os.path.join(W, "paa3rr_m.xyz"), "ab").write(b"\n"); chk(refuses(lambda: g("paa3rr_m"), word="지문"), "⛔음성: 구조 파일이 바뀌었으면 거부")
            # 판정 전에 짓기 (개정 8)
            led1 = P.Z.LEDGER; P.Z.LEDGER = os.path.join(W, "led8.json"); M8 = {"set": "zn_step3b", "given": list(GIVEN), "species": list(SETS["zn_step3b"]), "read_after": FIXED}
            led = lambda st="active", rt="ratified", m=M8: P.dump(os.path.join(W, "led8.json"), {"decisions": [{"id": EARLY, "decision_state": st, "ratification": {"state": rt}, "machine": m}]})
            said[0] = "아직 — …"; hold = [["i3_paa3rr_m (s)"]]; C.merge = lambda d, k: (val, hold[0]); led()
            chk(received(W, [], True)("zn_paa3rr_m")[1]["G"] == -0.9 and refuses(lambda: received(W, []), word=FIXED), "판정 전에 짓기: 받을 네 종이 끝났으면 다른 종이 안 끝났어도 받는다 (--early 가 없으면 여전히 거부)")
            k = [refuses(lambda: (led(*x), received(W, [], True)), word=w_) for x, w_ in ((("proposed",), "승인되지"), (("active", "pending"), "승인되지"), (("active", "ratified", {**M8, "species": M8["species"][:-1]}), "다르다"))]; led()
            hold[0] = ["paa3rr_h (s)"]; k.append(refuses(lambda: received(W, [], True), word="paa3rr_h (s)")); hold[0] = []
            val["zn_paa3rr_m"]["폭"] = 0.068; k.append(refuses(lambda: received(W, [], True), word="두 배 세트가 없다")); val["zn_paa3rr_m"]["두배"] = True; k.append(bool(received(W, [], True))); val["zn_paa3rr_m"].update(폭=0.02, 두배=False)
            P.dump(os.path.join(W, "led8.json"), {"decisions": []}); k.append(refuses(lambda: received(W, [], True), word="승인되지")); P.Z.LEDGER = led1
            chk(all(k), f"⛔음성: 개정 8 이 제안이거나 · 비준 전이거나 · 종이 다르거나 · 원장에 없거나, 받을 종이 안 끝났거나 훑기 폭이 넓은데 두 배가 없으면 거부 {k}")
            f_ = os.path.join(W, "chain.json"); g_ = lambda x: (P.dump(f_, x), refuses(lambda: fixed(f_), word="읽지 않는다"))[1]
            chk(g_({"말": "사슬 4 를 더한다 — …"}) and g_({"말": "아직 — …"}) and g_({}) and not g_({"말": FIXED + " — …"}), "⛔음성: 사슬 길이가 3 으로 굳기 전에는 교환 에너지를 읽지 않는다")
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
            P.Z.LEDGER = os.path.join(W, "led8.json"); hold[0] = ["i3_paa3rr_m (s)"]; led(); P.dump(f_, {"말": "아직 — …"}); st = os.path.join(W, "zn_step3b_2026_12_30"); B_ = ("build", st, "--search", W, "--kept", W, "--step2", f_); R_ = ("read", st, "--work", W, "--step3a", f_, "--step4", f_)
            x1, x2, x3, x4 = cmd(*B_), cmd(*B_, "--early"), cmd(*R_), cmd(*R_, "--chain", f_); P.dump(f_, {"말": FIXED + " — …"}); x5 = cmd(*R_, "--chain", f_); P.Z.LEDGER = led1
            chk(x1[0] == 2 and FIXED in x1[1] and not x1[2] and x2[0] == 0 and x2[2] == ["지음"], "명령줄: --early 를 적었을 때만 판정 전에 짓는다")
            chk(x3[0] == 2 and "--chain" in x3[1] and x4[0] == 2 and "읽지 않는다" in x4[1] and "판독까지" not in x4[1] and "판독까지 갔다" in x5[1], "⛔음성 명령줄: 사슬 길이의 판독을 안 주거나 굳지 않았으면 읽기 전에 멈춘다")
            said[0] = FIXED; C.merge = lambda d, k: (val, [])
            idx["zn_paa3rr_h"]["파일_sha256"] = hashlib.sha256(open(os.path.join(W, "zn_paa3rr_m.xyz"), "rb").read()).hexdigest(); shutil.copy(os.path.join(W, "zn_paa3rr_m.xyz"), os.path.join(W, "zn_paa3rr_h.xyz")); P.dump(os.path.join(W, "INDEX.json"), {"종": idx}); g = received(W, [])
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
            recs, sl = P.F.read(root, [w]); V = {r["종"]: r for r in recs}; s_ = P.status(root, w); vv = values({"종": []}, {"종": recs})
            chk(sl == seal and V["paa3rr_m"]["답"]["G"] == -4.9 and V["pvdf"]["답"]["G"] is not None and "3 단계 나머지" in s_ and set(vv) >= {"paa3rr_m", "zn_paa3rr_m", "pvdf", "coo"} and vv["zn_paa3rr_m"]["반지름E"] is not None and vv["paa3rr_m"]["폭"] == 0.02 and "zn_paa3mm_m" not in vv, "판독: 받은 값과 덧잡을 한 줄로 모은다 · 안 끝난 종은 빠진다")
            chk(refuses(lambda: values({"종": []}, {"종": recs}, {"종": recs}), word="두 세트"), "⛔음성: 같은 종이 두 세트에 있으면 거부")
            low = {"종": [{"종": "w6", "남은_잡": [], "답": {"E": 0.0, "G": 0.0}, "고른_것": {}, "덧잡": {}}]}; chk(refuses(lambda: values(low), word="0 단계"), "⛔음성: 4 단계의 [Zn(H₂O)₆]²⁺ 가 0 단계의 것보다 높으면 멈춘다")
            # ⑧ 여섯째 확인의 세트 — 종은 앞 판독이 남긴 짝에서 정해진다
            H2, W6, F5 = -76.0, B.known()["w6"]["G"], ["paa3mm_m_w4_out1", "paa3rr_h_w4_out1", "pvdf_w4_out1"]
            one = lambda n_, e_, hy=None: {"종": n_, "남은_잡": [], "답": {"E": e_, "G": e_, "폭": 0.01, "이름표": "A1", "잡": "fq"}, "고른_것": {}, "덧잡": {"hy": {"E": e_ if hy is None else hy}, "rz": {"E": e_}}}
            none = lambda n_: {"종": n_, "남은_잡": [], "답": None, "고른_것": {}, "덧잡": {}, "버린_것": {"A1": "나갔다"}}; swap = lambda d_, at_=W6: at_ - 500.0 - H2 + d_ / ev      # 토막이 −500 Eh 일 때 물 하나를 바꾸는 데 d_ eV 가 드는 것
            s4 = {"종": [one("w6", W6), one("h2o", H2), one("w5_out1", W6)]}; s3 = {"종": [one("so4_w6x", -9.0), one("so4_w5_out1", -9.0 + B.EXP / ev), one("cell", -500.0), none("cell_w5")]}
            mk3 = lambda hy={}, **d_: (lambda r_: {"세트": "zn_step3b_2026_12_30", "봉인": "b" * 64, "종": r_, **judge(values(s4, s3, {"종": r_}))})([one(n_, -500.0) for n_ in d_] + [one(cplx(n_), swap(e_), swap(hy[n_]) if n_ in hy else None) for n_, e_ in d_.items()])
            def odd(y, *way):                                             # 끝난 종 하나의 값 하나만 수가 아닌 것으로 바꾼 판독
                r_ = one("zn_paa3mm_m", -1.0); z_ = r_
                for k_ in way[:-1]:
                    z_ = z_[k_]
                z_[way[-1]] = y; return lambda: values(s4, s3, {"종": [r_]})
            chk(all(refuses(odd(y_, *w_), word="수가 아니다") for y_ in (float("nan"), float("inf")) for w_ in (("답", "E"), ("답", "G"), ("답", "폭"), ("덧잡", "rz", "E"), ("덧잡", "hy", "E"))) and odd(-1.0, "답", "E")()["zn_paa3mm_m"]["E"] == -1.0 and
                refuses(lambda: judge({**values(s4, s3), "so4_w5_out1": {"E": 0.0, "G": 0.0, "반지름E": 0.0, "혼성E": 0.0, "폭": float("nan")}}), word="수가 아니다"),
                "⛔음성: 에너지나 훑기 폭이 수가 아니면 (NaN · 무한대) 거부 — 견주는 자리에서 조용히 지나가지 않는다")
            D3 = dict(paa3rr_m=-0.6, paa3mm_m=-0.7, paa3rr_h=-0.1, paa3mm_h=0.0, pvdf=0.3); b3 = json.loads(json.dumps(mk3(**D3))); r3 = os.path.join(W, "zn_step3c_2026_12_31")
            chk(left(b3) == of(r3, b3) == F5, f"여섯째 확인: 남은 짝에 든 바인더마다 답을 낸 배열 하나 · 떨어진 바인더 (셀룰로스) 는 없다 {left(b3)}")
            two = mk3(hy={"pvdf": -0.9}, **{**D3, "paa3rr_h": 0.31, "paa3mm_h": 0.4}); nil = mk3(**{**D3, "paa3rr_m": -0.1, "paa3mm_m": 0.0, "paa3rr_h": 0.32, "paa3mm_h": 0.4})
            chk(left(two) == ["paa3mm_m_w4_out1", "paa3rr_h_w4_out1"] and left(nil) == [] and refuses(lambda: of(r3, nil), word="필요 없다") and refuses(lambda: of(r3), word="세트가 없다"), "여섯째 확인: 앞의 다섯에서 다 막힌 바인더는 뺀다 · 남은 짝이 없거나 세트가 없으면 거부")
            chk(refuses(lambda: of(r3, {**b3, "바인더": {**b3["바인더"], "PVDF": {"토막": "paa3rr_m"}}}), word="둘이 있다") and refuses(lambda: of(r3, {**b3, "바인더": {**b3["바인더"], "PAA –COO⁻": {"토막": "so4"}}}), word="종이 아니거나"), "⛔음성: 한 바인더에서 둘이 나오거나 모르는 토막이면 거부")
            S5 = os.path.join(W, "s5"); keep = (S.n_atoms, S.MAIN)
            for n in F5:
                sp = parse(n); got = [next(q for q in (B.place(sp, S.seed_of(n, c_, 10 * i + j)) for j in range(9)) if B.shape(q) == sp["main"]) for c_ in "AB" for i in (1, 2)]
                S.n_atoms, S.MAIN = B.n_atoms, {**S.MAIN, sp["kind"]: sp["main"]}; S.write(S5, sp, [], [{"tag": f"{c_}{i}", "batch": c_, "rank": i, "k": i, "state": sp["main"], "atoms": got[k], "same_as": None} for k, (c_, i) in enumerate((c_, i) for c_ in "AB" for i in (1, 2))], B.RULE[sp["kind"]], B.RULE["pass"], {})
            S.n_atoms, S.MAIN = keep; fb, f4, f3, fc, fj, w3 = (os.path.join(W, x) for x in ("b3.json", "s4.json", "s3.json", "ch.json", "out.json", "w3")); P.dump(fb, b3); P.dump(f4, s4); P.dump(f3, s3); P.dump(fc, {"말": FIXED}); open(log, "w").close()

            def go(*x):
                """명령줄 그대로 → (끝난 코드, 화면)."""
                av_, b_ = sys.argv, io.StringIO(); sys.argv = ["zn_rank.py", *x]
                try:
                    with contextlib.redirect_stdout(b_), contextlib.redirect_stderr(b_):
                        rc_ = main()
                except SystemExit as e_:
                    rc_ = e_.code
                finally:
                    sys.argv = av_
                return rc_, b_.getvalue()
            g1 = go("build", r3, "--search", S5, "--after", fb); doc = P.load(os.path.join(r3, "FUNNEL.json"))["species"] if g1[0] == 0 else []
            chk(g1[0] == 0 and [(s_["name"], s_["mode"], s_["extra"], s_["K"], s_["q"]) for s_ in doc] == [(n, "both", [], 480, q_) for n, q_ in zip(F5, (1, 2, 2))] and of(r3) == F5, "여섯째 확인의 세트: 훑은 종만 · 받는 종과 확인 단일점이 없다 · 다시 읽어도 같은 종")
            g2, g3 = go("check", r3, "--approved"), go("run", r3, "--work", w3, "--orca", orca); c = {x.split()[0].rsplit("_", 1)[1] for x in open(log).read().split("\n")[:-1]}
            Q = ("read", r3, "--work", w3, "--step3a", f3, "--step4", f4, "--chain", fc); g4 = go(*Q, "--after", fb, "--json", fj); J = P.load(fj) if g4[0] == 0 else {"순서": [], "종": []}
            chk(g2[0] == g3[0] == 0 and {"sp", "opt", "fq"} <= c and not c & {"hy", "rz"} and "여섯째 확인" in go("status", r3, "--work", w3)[1], f"끝까지: 이완 · 진동까지만 돌고 확인 단일점은 없다 {sorted(c)}")
            chk(g4[0] == 0 and [r_["종"] for r_ in J["종"]] == F5 and (J["앞_세트"], J["앞_봉인"]) == ("zn_step3b_2026_12_30", "b" * 64) and J["바인더"]["PVDF"]["다섯_더하기_하나"] is not None and not any(p["말"].endswith(LEFT) for p in J["순서"]) and [p["차"] for p in J["순서"]] == [p["차"] for p in b3["순서"]], "여섯째 확인의 판독: 앞 판독의 값은 그대로 두고 남은 말이 다 정해진다")
            f5 = lambda **d_: {p["앞"] + p["뒤"]: p for p in judge(values(s4, s3, {"종": b3["종"]}, {"종": [one(n_ + FIVE, swap(e_)) if e_ is not None else none(n_ + FIVE) for n_, e_ in d_.items()]}))["순서"]}
            a5, z5 = f5(paa3mm_m=-0.2, paa3rr_h=0.1, pvdf=0.4), f5(paa3mm_m=-0.2, paa3rr_h=0.5, pvdf=0.4); l5 = f5(paa3mm_m=-0.2, paa3rr_h=0.1, pvdf=None)
            chk(a5["PAA –COO⁻PVDF"]["말"] == a5["PAA –COOHPVDF"]["말"] == "앞이 낫다" and z5["PAA –COOHPVDF"]["말"] == "갈리지 않는다" and "+0.10 eV" in z5["PAA –COOHPVDF"]["까닭"][0] and l5["PAA –COO⁻PVDF"]["말"] == "갈리지 않는다" and l5["PAA –COO⁻PAA –COOH"]["말"] == "앞이 낫다", "여섯째 확인: 같은 쪽이면 말이 굳고 · 부호가 바뀌거나 그 꼴이 안 남으면 갈리지 않는다 · 다른 짝은 그대로")
            P.dump(os.path.join(W, "b4.json"), {**b3, "순서": J["순서"]}); P.dump(os.path.join(W, "s4b.json"), {"종": [one("w6", W6 - 0.001), *s4["종"][1:]]}); q4 = [x if x != f4 else os.path.join(W, "s4b.json") for x in Q]
            P.dump(os.path.join(W, "s3b.json"), {"종": [s3["종"][0], one("so4_w5_out1", -9.0 + (B.EXP - 0.55) / ev), *s3["종"][2:]]}); q3 = [x if x != f3 else os.path.join(W, "s3b.json") for x in Q]
            no = [go(*Q), go("build", r3 + "x", "--search", S5), go("read", root, "--work", w, "--step3a", f3, "--step4", f4, "--chain", fc, "--after", fb), go(*Q, "--after", os.path.join(W, "b4.json")), go(*q4, "--after", fb), go(*q3, "--after", fb)]
            chk([x[0] for x in no] == [2] * 6 and all("--after" in x[1] for x in no[:3]) and "앞 판독이 남긴 종" in no[3][1] and all("값이 다르다" in x[1] for x in no[4:]), f"⛔음성: 앞 판독을 안 주거나 · 다른 세트에 주거나 · 이미 합친 판독이거나 · 4 단계나 앞부분 (황산 이온) 의 판독이 다르면 읽지 않는다 {[x[0] for x in no]}")
        finally:
            SETS["zn_step3b"] = todo; B.rd_piece = rd; P.Z.LEDGER = led0; shutil.rmtree(W, ignore_errors=True)
            for k, x in env0.items():
                os.environ.pop(k, None) if x is None else os.environ.__setitem__(k, x)
        j = judge(base_); s_ = "\n".join(show(j)); chk(len(j["순서"]) == 6 and "PAA –COO⁻ ↔ PVDF: ΔΔG -1.000" in s_ and "–COO⁻ 를 0.90 eV 까지" in s_ and "이웃한 –COO⁻ 둘" in s_ and "—" in s_ and json.dumps(j, ensure_ascii=False), "화면: 바인더 넷의 짝 여섯 · 빠진 값은 — · JSON 으로 쓸 수 있다")
    finally:
        S.rd_ligand = real
    print(f"  zn_rank selftest: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


def fixed(f):
    """교환 에너지를 읽어도 되나 — 사슬 길이가 3 으로 굳은 판독이 있어야 한다. 값을 먼저 보고 길이의 규칙을 손대지 않으려는 것이다."""
    said = P.load(f).get("말", "")
    if not said.startswith(FIXED):
        raise P.Refuse(f"사슬 길이의 판정이 '{FIXED}' 가 아니다 ({said or '말이 없다'}) — 그 전에는 교환 에너지를 읽지 않는다")


def same(before, root, step4, step3a):
    """앞 판독이 이 세트의 것이고, 지금 준 두 판독 (4 단계 · 3 단계 앞부분) 으로 낸 것인가 — 아니면 거부. 다른 값에서 정해진 짝에 여섯째 확인을 붙이지 않으려는 것이다."""
    if left(before) != of(root):
        raise P.Refuse(f"앞 판독이 남긴 종 ({' · '.join(left(before)) or '없음'}) 과 세트의 종 ({' · '.join(of(root))}) 이 다르다")
    now = judge(values(step4, step3a, {"종": before["종"]})); old = before["바인더"]
    if [p["말"] for p in now["순서"]] != [p["말"] for p in before["순서"]] or any((x["토막"], [k in x for k in ("떨어짐", "아직")]) != (old[ko]["토막"], [k in old[ko] for k in ("떨어짐", "아직")]) or x["토막"] and any(abs(x[k] - old[ko][k]) > 1e-6 for k in K) for ko, x in now["바인더"].items()):
        raise P.Refuse("앞 판독을 지금 준 4 단계 · 3 단계 앞부분의 판독으로 다시 내면 값이 다르다 — 같은 파일을 준다")


def main():
    if "--selftest" in sys.argv:
        return selftest()
    if len(sys.argv) > 2 and sys.argv[1] in ("check", "run", "status"):
        try:
            adopt(of(sys.argv[2]))
        except P.Refuse as x:
            print(f"⛔ {x}"); return 2
        return P.main()
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["list", "search", "build", "check", "run", "status", "read"]); ap.add_argument("set", nargs="?"); ap.add_argument("--xtb"); ap.add_argument("--out"); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--species", nargs="+", default=[]); ap.add_argument("--search", nargs="+", default=[]); ap.add_argument("--kept"); ap.add_argument("--step2", nargs="+", default=[]); ap.add_argument("--work", nargs="+", default=[]); ap.add_argument("--step3a"); ap.add_argument("--step4"); ap.add_argument("--chain"); ap.add_argument("--early", action="store_true"); ap.add_argument("--after"); ap.add_argument("--json")
    a = ap.parse_args(); todo = a.species or [n for v in SETS.values() for n in v]
    if a.cmd == "list":
        for n in list(GIVEN) * (not a.species) + todo:
            sp = parse(n); print(f"  {n:<17s} 전하 {sp['q']:+d} · 원자 {B.n_atoms(sp)} · 주 꼴 {sp['main']} · " + ("2 단계에서 받는다" if n in GIVEN else f"묶음마다 {B.RULE[sp['kind']]}"))
        return 0
    if a.cmd == "search":
        if not a.xtb or not a.xtb.startswith("/") or not a.out:
            ap.error("search 는 --xtb (절대경로) 와 --out 이 있어야 한다")
        return B.search(a.xtb, os.path.abspath(a.out), todo, a.jobs)
    if not a.set:
        ap.error("세트 폴더가 있어야 한다")
    root = os.path.abspath(a.set); sixth = os.path.basename(root).startswith("zn_step3c_"); before = P.load(a.after) if a.after else None
    if sixth != bool(a.after):
        ap.error("--after 는 여섯째 확인의 세트 (zn_step3c_…) 에만, 그 세트에는 늘 있어야 한다")
    try:
        if a.cmd == "build":
            if not a.search or not sixth and not (a.kept and a.step2):
                ap.error("build 는 --search · --kept · --step2 가 있어야 한다 (여섯째 확인의 세트는 --search · --after)")
            adopt(*((of(root, before),) if sixth else (of(root), received(os.path.abspath(a.kept), [P.load(f) for f in a.step2], a.early)))); sp, h = P.build(root, a.search)
            print(f"세트를 지었다 · 종 {len(sp)} · 시작 구조 {sum(not t['same_as'] for s in sp for t in s['tags'])} · 봉인 {h}"); return 0
        if not a.work or not a.step3a or not a.step4 or not a.chain:
            ap.error("read 는 --work · --step3a · --step4 · --chain 이 있어야 한다")
        fixed(a.chain); before and same(before, root, P.load(a.step4), P.load(a.step3a))
        adopt(of(root)); recs, h = P.F.read(root, [os.path.abspath(w) for w in a.work])
        print("\n".join(x for r in recs for x in (P.lines(r) if not r["남은_잡"] else [f"── {r['종']} · 아직 (다음 {r['남은_잡'][0]})"])))
        r = judge(values(P.load(a.step4), P.load(a.step3a), *[{"종": x["종"]} for x in (before,) if x], {"종": recs})); print("\n".join(show(r)))
        if a.json:
            P.dump(a.json, {"세트": os.path.basename(root), "봉인": h, **({"앞_세트": before["세트"], "앞_봉인": before["봉인"]} if before else {}), "종": recs, **r})
        return 0
    except P.Refuse as x:
        print(f"⛔ {x}"); return 2


if __name__ == "__main__":
    sys.exit(main())
