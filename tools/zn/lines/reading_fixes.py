#!/usr/bin/env python3
"""reading_fixes.py — 도는 줄이 지문으로 묶어 둔 Zn 판독 도구의 고침. 원본은 그 줄이 다 올라올 때까지 못 고치므로, 고친 판을 딴 폴더에 만들어 판독에만 쓴다.

  python3 tools/zn/lines/reading_fixes.py shadow <새 폴더>      고친 도구가 든 '저장소의 그림자' 를 만든다 (tools/zn/*.py 만 고친 사본이고 나머지는 저장소를 가리킨다) → 거기의 tools/zn/… 로 읽는다
  python3 tools/zn/lines/reading_fixes.py apply --uploaded       묶어 둔 줄 (zn3a · zn3b · zn4b · ibb 의 I₃⁻ 넷) 이 다 올라온 뒤에만: 원본을 고친다. 그 뒤에는 이 파일을 지운다
  python3 tools/zn/lines/reading_fixes.py done                   원본에 고침이 이미 들어 있나 (0 = 들어 있다)
  python3 tools/zn/lines/reading_fixes.py --selftest             고친 사본의 자체 시험을 다 돌리고, 원본에서는 빨간불이 나는지도 본다

day_page.sh 는 고침이 아직 원본에 없으면 스스로 그림자를 만들어 거기서 읽는다.
개정 10 (읽는 규칙 · 사용자 승인 12-31) 의 도구는 lines/am10/ 에 통째로 있다. 그 결정이 비준돼 있을 때만 그림자에 얹고, 원본이 그 도구를 만들 때의 것과 다르면 멈춘다 (lines/am10/BASE.json 의 지문 · 새로 생긴 파일은 앞의 지문이 null).
BASE.json 에 없는 단계의 도구는 아직 개정 10 의 규칙이 아니다 — day_page.sh 가 그 단계를 읽지 않는다.

무엇을 고치나 (12-30 · 반박 HD 에서 agy 가 짚은 것 가운데 규칙과 상관없는 것 · 그 단계의 값을 읽기 전에 적었다)
  ① 고르는 법 둘 가운데 하나의 훑기 폭을 못 쟀으면 '못 쟀다' 로 둔다 (다른 쪽의 폭으로 넘어가던 것)
  ② 수가 아닌 값 (NaN · 무한대 · 참/거짓) 이 있으면 멈춘다 (견줌이 거짓이 되어 확인이 조용히 지나가던 것)
  ③ 답이 없는 착물은 버린 까닭을 보고 가른다. 하나도 빠짐없이 토막이 첫 껍질을 떠난 것만 '떨어진다' 이고, 양성자 이동 · 허수 모드 · 계산 실패가 섞이면 '아직 — 손으로 본다' 다
  ④ 3 단계 앞부분의 표에서 분자 수가 느는 세 줄에 빠져 있던 1 M 몫 (분자 하나에 +0.082 eV) 을 넣는다 (그 세 줄은 zn_rank.py 로 읽기로 이미 적어 뒀다)

⛔ 못 하는 것: 위의 네 고침은 규칙 (문턱 · 훑기 폭을 어떻게 더하나 · 확인을 함께 거나 · 사슬 길이의 판정) 을 하나도 안 바꾼다. 규칙은 개정 10 의 도구에만 있다.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
ZN = "tools/zn"

FIX = [
    # ── 훑기 폭 (①) ──
    ("zn_strip.py", r'''def values(recs):
    """종 → {'물속E',''', r'''def width(r):
    """종 하나의 훑기 폭 (eV) = 고르는 법마다의 폭 가운데 넓은 쪽. 한 법이라도 못 쟀으면 (한 묶음에 남은 구조가 없다) None 이다 — 다른 법의 폭으로 넘어가지 않는다. 받은 종은 앞 단계가 적어 준 폭."""
    w = [d["훑기_폭_eV"] for d in (r.get("고른_것") or {}).values()]
    return (r.get("답") or {}).get("폭") if not w else None if None in w else max(w)


def number(x):
    """유한한 수인가 (없음은 여기서 안 묻는다 · 참/거짓은 수가 아니다)."""
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def values(recs):
    """종 → {'물속E','''),
    ("zn_strip.py", r'''"폭": max((d["훑기_폭_eV"] for d in (r.get("고른_것") or {}).values() if d["훑기_폭_eV"] is not None), default=a.get("폭")), "토막_산소": a.get("토막_산소")}''',
     r'''"폭": width(r), "토막_산소": a.get("토막_산소")}'''),
    ("zn_strip.py", r'''    wide = max((v[n]["폭"] for n in ("w6", "w5", "coo_w5", "coo_w4") if v[n]["폭"] is not None), default=None)
''', r'''    w_ = [v[n]["폭"] for n in ("w6", "w5", "coo_w5", "coo_w4")]; wide = None if None in w_ else max(w_)
'''),
    ("zn_strip2x.py", r'''    wide = max(d["훑기_폭_eV"] for d in rec["고른_것"].values() if d["훑기_폭_eV"] is not None)
''', r'''    wide = T.width(rec)
    if wide is None or not T.number(wide):
        raise Refuse(f"{ONLY}: 훑기 폭을 못 쟀다 (한 묶음에 남은 구조가 없다) — 손으로 본다")
'''),
    ("zn_strip2x.py", r'''    a, b = old["답"]["G"], rec["답"]["G"]; use =''', r'''    if not rec["답"] or not all(T.number(x) for d in (old["답"], rec["답"]) for x in (d["E"], d["G"])):
        raise Refuse(f"{ONLY}: 답이 없거나 에너지가 수가 아니다 — 손으로 본다")
    a, b = old["답"]["G"], rec["답"]["G"]; use ='''),
    ("zn_iodine.py", r'''max((d["훑기_폭_eV"] for d in (r.get("고른_것") or {}).values() if d["훑기_폭_eV"] is not None), default=a.get("폭"))''', r'''P.width(r)'''),
    # ── 수가 아닌 값 (②) ──
    ("zn_strip.py", r'''    a, b, thr = diff["먼"], diff["곁"], max(least, wide or 0.0)
''', r'''    a, b = diff["먼"], diff["곁"]
    if any(x is not None and not number(x) for x in (*a.values(), *b.values(), wide)):
        raise Refuse("첫 단계의 차나 훑기 폭이 수가 아니다 — 손으로 본다")
    thr = max(least, wide or 0.0)
'''),
    ("zn_chain.py", r'''    """사슬 · 상태마다의 값 (eV)."""
    out = {}
''', r'''    """사슬 · 상태마다의 값 (eV)."""
    out = {}
    if not all(isinstance(y, (int, float)) and not isinstance(y, bool) and math.isfinite(y) for x in w.values() for y in x):
        raise Refuse("0 단계의 물 · [Zn(H₂O)₆]²⁺ 의 값이 수가 아니다 — 손으로 본다")
'''),
    ("zn_chain.py", r'''x is not None and not (isinstance(x, (int, float)) and math.isfinite(x)) for x in (a["E"], a["G"], w)''', r'''x is not None and not (isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)) for x in (a["E"], a["G"], w)'''),
    ("zn_bind.py", r'''    v = {n: dict(x, 반지름E=x["E"] if not re.search(r"w\d", n) else x["반지름E"]) for n, x in v.items()}
''', r'''    for n, x in v.items():
        if any(y is not None and not P.number(y) for y in x.values()):
            raise P.Refuse(f"{n}: 에너지나 훑기 폭이 수가 아니다 — 손으로 본다")
    v = {n: dict(x, 반지름E=x["E"] if not re.search(r"w\d", n) else x["반지름E"]) for n, x in v.items()}
'''),
    ("zn_bind.py", r'''    a = rows[0]
    if a["G"] is None or a["폭"] is None:
''', r'''    a = rows[0]
    if any(x is not None and not P.number(x) for x in (a["G"], a["폭"])):
        raise P.Refuse("황산 이온 짝의 값이 수가 아니다 — 손으로 본다")
    if a["G"] is None or a["폭"] is None:
'''),
    ("zn_bind.py", r'''        rows = table({**known(P.load(a.step4) if a.step4 else None), **got}); print("\n".join(show(rows)))
''', r'''        try:
            rows = table({**known(P.load(a.step4) if a.step4 else None), **got}); print("\n".join(show(rows)))
        except P.Refuse as x:
            print(f"⛔ {x}"); return 2
'''),
    ("zn_rank.py", r'''    for n, x in v.items():
        for k, y in x.items():
            if y is not None and not (isinstance(y, (int, float)) and math.isfinite(y)):
''', r'''    for n, x in v.items():
        for k, y in x.items():
            if k != "까닭" and y is not None and not P.number(y):
'''),
    ("zn_iodine.py", r'''            if y is not None and not (isinstance(y, (int, float)) and math.isfinite(y)):
                raise Refuse(f"{n}: {k} 가 수가 아니다''', r'''            if y is not None and not P.number(y):
                raise Refuse(f"{n}: {k} 가 수가 아니다'''),
    # ── 답이 없는 까닭 (③) ──
    ("zn_rank.py", r'''def values(step4, *docs):
''', r'''AWAY, SHAPE = "떨어짐", "다른 꼴이 됨"


def lost(r):
    """답이 없는 착물은 왜 없나. 떨어짐 = 버린 것이 하나도 빠짐없이 토막이 Zn 의 첫 껍질을 떠난 것 · 다른 꼴이 됨 = 버린 것이 다 꼴이 바뀐 것 (떠난 것이 섞여도 된다) · 그 밖은 까닭을 그대로 적는다 (양성자 이동 · 허수 모드 · 계산 실패 — '떨어졌다' 고 말하기 전에 실패부터 가른다)."""
    w = list((r.get("버린_것") or {}).values()); other = sorted({x for x in w if not x.startswith("꼴이 바뀜 (")})
    if w and all(re.fullmatch(r"꼴이 바뀜 \(w\d+o\d+_-\)", x) for x in w):
        return AWAY
    return SHAPE if w and not other else "손으로 본다: " + ("; ".join(other[:2]) or "까닭이 안 적혔다")


def values(step4, *docs):
'''),
    ("zn_rank.py", r'''        for n, x in P.values([r for r in d["종"] if not r["남은_잡"]]).items():
''', r'''        why = {r["종"]: lost(r) for r in d["종"] if not r["남은_잡"] and not r.get("답")}
        for n, x in P.values([r for r in d["종"] if not r["남은_잡"]]).items():
'''),
    ("zn_rank.py", r'''"폭": x["폭"] if x["폭"] is not None else 0.0 if n == "h2o" else None}
''', r'''"폭": x["폭"] if x["폭"] is not None else 0.0 if n == "h2o" else None, **({"까닭": why[n]} if n in why else {})}
'''),
    ("zn_rank.py", r'''        gone = [n for n in ns if cplx(n) in v and v[cplx(n)]["E"] is None]
''', r'''        gone = [n for n in ns if cplx(n) in v and v[cplx(n)]["E"] is None and v[cplx(n)].get("까닭") == AWAY]
'''),
    ("zn_rank.py", r'''"아직": [n for n, r in x.items() if r["G"] is None or r["폭"] is None]}; continue
''', r'''"아직": [n + (f" ({y})" if (y := (v.get(cplx(n)) or {}).get("까닭")) else "") for n, r in x.items() if r["G"] is None or r["폭"] is None]}; continue
'''),
    ("zn_rank.py", r'''                   "다섯_떨어짐": n + FIVE in v and v[n + FIVE]["E"] is None}
''', r'''                   "다섯_떨어짐": n + FIVE in v and v[n + FIVE]["E"] is None and v[n + FIVE].get("까닭") in (AWAY, SHAPE)}
        if n + FIVE in v and v[n + FIVE]["E"] is None and not out[ko]["다섯_떨어짐"]:
            out[ko]["다섯_까닭"] = v[n + FIVE].get("까닭") or "까닭이 안 적혔다"
'''),
    ("zn_rank.py", r'''            return {**r, "말": win + LEFT, "까닭": []}
''', r'''            return {**r, "말": win + LEFT, "까닭": [f"{x['토막']} 의 다섯 + 하나를 못 냈다 ({x['다섯_까닭']})" for x in (a, b) if x.get("다섯_까닭")]}
'''),
    ("zn_rank.py", r'''            v[c] = {**dict.fromkeys(K), "폭": None} if n in gone else''', r'''            v[c] = {**dict.fromkeys(K), "폭": None, "까닭": AWAY} if n in gone else'''),
    ("zn_rank.py", r'''                v[n + FIVE] = {**dict.fromkeys(K), "폭": None} if five[ko] is None else''', r'''                v[n + FIVE] = {**dict.fromkeys(K), "폭": None, "까닭": SHAPE} if five[ko] is None else'''),
    # ── 1 M 몫 (④) ──
    ("zn_bind.py", r'''(water * v["h2o"][k] if water else 0)) * P.EV + water * P.STD_W * (k == "G")
''', r'''(water * v["h2o"][k] if water else 0)) * P.EV + (water * P.STD_W + (len(right) + water - len(left)) * P.STD_1M) * (k == "G")
'''),
    ("zn_bind.py", r'''물이 나오는 식의 ΔG 에는 물 하나마다 +0.103 eV (액체 물 55.34 M) 를 더한다."""''', r'''물이 나오는 식의 ΔG 에는 물 하나마다 +0.103 eV (액체 물 55.34 M) 를, 분자 수가 느는 식에는 느는 분자마다 +0.082 eV (1 기압 → 1 M) 를 더한다."""'''),
]

# 고친 도구의 자체 시험에 더하는 것 · 고침에 맞춰 바꾸는 것
TESTS = [
    ("zn_strip.py", r'''    x = dict(v, w5=dict(v["w5"], 물속G=None)); y = steps(x, -8.0 / EV)
''', r'''    nan = float("nan"); two = lambda a_, b_: {"고른_것": {"줄임": {"훑기_폭_eV": a_}, "카드": {"훑기_폭_eV": b_}}, "답": {"폭": 0.5}}
    chk(all(refuses(lambda k_=k_: ve(**{k_: nan}), "수가 아니다") for k_ in K) and refuses(lambda: ve(nan), "수가 아니다") and refuses(lambda: ve(near=float("inf")), "수가 아니다") and refuses(lambda: ve(True), "수가 아니다"), "⛔음성: 첫 단계의 차나 폭이 수가 아니면 멈춘다")
    chk(width(two(0.01, 0.03)) == 0.03 and width(two(0.01, None)) is width(two(None, 0.01)) is None and width({"답": {"폭": 0.3}, "고른_것": {}}) == 0.3 and width({"답": None}) is None, "⛔음성: 고르는 법 하나의 폭을 못 쟀으면 다른 쪽의 폭으로 넘어가지 않는다")
    row_ = lambda a_, b_: values([{"종": "x", **two(a_, b_), "답": {"E": -1.0, "G": -0.9}}])["x"]["폭"]; chk(row_(0.01, None) is None and row_(0.03, 0.01) == 0.03, "⛔음성: 표에 들어가는 폭도 그 규칙을 따른다")
    chk(steps(dict(v, coo_w4=dict(v["coo_w4"], 폭=None)), -8.0 / EV)["첫_단계의_말"].startswith("아직"), "⛔음성: 첫 단계의 종 하나라도 폭을 못 쟀으면 '아직'")
    x = dict(v, w5=dict(v["w5"], 물속G=None)); y = steps(x, -8.0 / EV)
'''),
    ("zn_chain.py", r'''    chk(settled(merge(world(calm, zn_paa3rr_m=wid(None)), known)[0], [], ["zn_paa3rr_m", "paa3rr_m"])''', r'''    chk(all(refuses(lambda k_=k_, x_=x_: read(world(calm), known, {**w, k_: x_}), "수가 아니다") for k_ in w for x_ in ((nan, -76.0), (-76.0, nan), (-76.0, None), (True, -76.0))) and refuses(lambda: read(world(calm, zn_paa3rr_m=A(G=True)), known, w), "수가 아니다"), "⛔음성: 물이나 [Zn(H₂O)₆]²⁺ 의 값이 수가 아니면 거부 (모든 사슬에서 똑같이 빠져 '굳힌다' 로 나오던 것)")
    chk(settled(merge(world(calm, zn_paa3rr_m=wid(None)), known)[0], [], ["zn_paa3rr_m", "paa3rr_m"])'''),
    ("zn_bind.py", r'''eq(b_["G"], 0.0 + P.STD_W)''', r'''eq(b_["G"], 0.0 + P.STD_W + P.STD_1M)'''),
    ("zn_bind.py", r'''eq(d_["G"], 0.9 + 3 * P.STD_W)''', r'''eq(d_["G"], 0.9 + 3 * P.STD_W + 2 * P.STD_1M)'''),
    ("zn_bind.py", r'''"표: 다섯 꼴의 식 · 나온 물마다 농도 몫 하나")
''', r'''"표: 다섯 꼴의 식 · 나온 물마다 농도 몫 하나 · 분자 수가 느는 만큼 1 M 몫")
        chk(all(refuses(lambda n_=n_, k_=k_, x_=x_: table({**v, n_: {**v[n_], k_: x_}}), P.Refuse) for n_ in ("so4_w5", "w6", "cell") for k_ in ("E", "G", "폭") for x_ in (float("nan"), float("inf"), True)) and all(refuses(lambda x_=x_: verdict([{"G": x_, "폭": 0.01}]), P.Refuse) and refuses(lambda x_=x_: verdict([{"G": 0.0, "폭": x_}]), P.Refuse) for x_ in (float("nan"), float("-inf"))), "⛔음성: 에너지나 폭이 수가 아니면 표도 말도 내지 않는다")
'''),
    ("zn_rank.py", r'''        chk(sorted(round(x, 4) for x in d.values()) == [0.0, 0.0, 0.0, 0.0, 0.082, 0.082, 0.164] and max(d, key=d.get).startswith("–COO⁻: 교환 (물 둘"), "식: 앞부분 도구의 표와 다른 것은 분자 수가 느는 세 줄뿐이다 (거기서 1 M 몫이 빠졌다)")
''', r'''        chk(len(d) == 7 and max(abs(x) for x in d.values()) < 1e-9, "식: 앞부분 도구의 표와 같다 (분자 수가 느는 세 줄의 1 M 몫까지)")
'''),
    ("zn_rank.py", r'''{x: {**base_[x], "E": None, "G": None} for x in n}}''', r'''{x: {**base_[x], "E": None, "G": None, "까닭": AWAY} for x in n}}'''),
    ("zn_rank.py", r'''        t6 = table({**base_, "pvdf_w4_out1": {**dict.fromkeys(K), "폭": None}});''', r'''        bad_ = lambda n, y: {**base_, n: {**dict.fromkeys(K), "폭": None, **({"까닭": y} if y else {})}}; p1 = "손으로 본다: ✗ 양성자 이동"
        for y in (p1, SHAPE, None):
            tb = table(bad_("pvdf_w5", y)); o_ = order(tb["PAA –COO⁻"], tb["PVDF"], 0.0); chk("떨어짐" not in tb["PVDF"] and tb["PVDF"]["토막"] is None and tb["PVDF"]["아직"] == ["pvdf" + (f" ({y})" if y else "")] and o_["말"] == "아직", f"⛔음성: PVDF 착물이 하나도 안 남은 까닭이 '{y}' 면 '떨어진다' 가 아니라 '아직' 이다")
        tb = table(bad_("pvdf_w4_out1", p1)); o_ = order({**X(-0.6), **{k: tb["PVDF"][k] for k in ("다섯_더하기_하나", "다섯_떨어짐", "다섯_까닭")}, "토막": "pvdf"}, X(0.0, five=0.1), 0.0)
        chk(tb["PVDF"]["다섯_떨어짐"] is False and tb["PVDF"]["다섯_까닭"] == p1 and o_["말"].endswith(LEFT) and "양성자" in o_["까닭"][0], "⛔음성: 다섯 + 하나가 계산이 안 돼 없으면 '꼴이 안 남는다' 로 적지 않는다")
        L_ = lambda *w_: lost({"버린_것": {f"opt A{i}": x_ for i, x_ in enumerate(w_)}}); g_ = "꼴이 바뀜 (w5o0_-)"
        chk(L_(g_, "꼴이 바뀜 (w4o1_-)") == AWAY and L_(g_, "꼴이 바뀜 (w5o0_F2)") == L_("꼴이 바뀜 (w5o0_O1h)") == SHAPE and L_(g_, "✗ 양성자 이동") == "손으로 본다: ✗ 양성자 이동" and "허수" in L_(g_, "허수 모드가 남는다") and L_().endswith("안 적혔다") and lost({}).endswith("안 적혔다"), "답이 없는 까닭: 다 떠났을 때만 '떨어짐' · 꼴만 바뀐 것 · 실패가 섞인 것 · 까닭이 없는 것을 가른다")
        t6 = table({**base_, "pvdf_w4_out1": {**dict.fromkeys(K), "폭": None, "까닭": SHAPE}});'''),
    ("zn_rank.py", r'''"버린_것": {"A1": "나갔다"}}; swap''', r'''"버린_것": {"opt A1": "꼴이 바뀜 (w5o0_-)"}}; swap'''),
    ("zn_iodine.py", r'''    aw_ = "꼴이 바뀜 (i2_away)"; rk = lambda''', r'''    n_ = lambda a_, b_: one({**rec("i3_cell"), "고른_것": {"카드": {"훑기_폭_eV": a_}, "줄임": {"훑기_폭_eV": b_}}})["폭"]
    chk(n_(0.01, 0.04) == 0.04 and n_(None, 0.01) is n_(0.01, None) is None and all(refuses(lambda x_=x_: sane({"x": x_}), word="수가 아니다") for x_ in ({"E": True}, {"폭": float("nan")})) and sane({"x": {"E": -1.0, "폭": None}}), "⛔음성: 고르는 법 하나의 폭을 못 쟀으면 폭이 없다 · 참/거짓은 수가 아니다")
    aw_ = "꼴이 바뀜 (i2_away)"; rk = lambda'''),
    ("zn_strip2x.py", r'''        w = copy.deepcopy(old); [v.update({"훑기_폭_eV": 0.07}) for v in w["고른_것"].values()];''', r'''        def no(f):
            try:
                f()
            except Refuse as e:
                return "손으로 본다" in str(e)
            return False
        h = copy.deepcopy(old); next(iter(h["고른_것"].values()))["훑기_폭_eV"] = None; chk(no(lambda: merge(h, J, gas)) and all(no(lambda x=x: merge(dict(old, 답=x), J, gas)) for x in (None, dict(old["답"], G=float("nan")), dict(old["답"], E=None))), "⛔음성: 폭을 못 쟀거나 답이 수가 아니면 합치지 않는다")
        w = copy.deepcopy(old); [v.update({"훑기_폭_eV": 0.07}) for v in w["고른_것"].values()];'''),
]
AM10 = "D-2026-12-31-zn-binder-cluster-amend10"                            # 읽는 규칙을 고친 결정 — 비준돼 있을 때만 am10/ 의 도구를 얹는다
FILES = ("zn_strip.py", "zn_strip2x.py", "zn_bind.py", "zn_rank.py", "zn_chain.py", "zn_iodine.py")


def fixed(name, text, subs=None):
    """원본 글 → 고친 글. 옛 글이 꼭 한 번 나와야 한다 (원본이 바뀌었으면 멈춘다)."""
    for f, a, b in subs if subs is not None else FIX + TESTS:
        if f == name:
            if text.count(a) != 1:
                raise SystemExit(f"⛔ {name}: 고칠 글이 {text.count(a)} 번 나온다 (한 번이어야 한다) — {a.strip()[:70]!r}")
            text = text.replace(a, b)
    return text


def read(p):
    return open(p, encoding="utf-8").read()


def inside(repo=REPO):
    """원본에 네 고침이 들어 있나."""
    return "def width(r):" in read(os.path.join(repo, ZN, "zn_strip.py"))


def done(repo=REPO):
    """원본을 그대로 써도 되나 — 네 고침이 들어 있고, 따로 얹을 개정 10 의 도구도 없다."""
    return inside(repo) and not os.path.isdir(os.path.join(repo, ZN, "lines/am10"))


def newer(repo=REPO):
    """개정 10 의 도구 → {파일: 글}. 폴더가 없으면 빈 것. 결정이 비준되지 않았거나, 원본이나 그 도구의 지문이 다르면 멈춘다."""
    d = os.path.join(repo, ZN, "lines/am10")
    if not os.path.isdir(d):
        return {}
    x = next((x for x in json.loads(read(os.path.join(repo, "db/governance/decisions.json")))["decisions"] if x["id"] == AM10), {})
    if x.get("decision_state") != "active" or (x.get("ratification") or {}).get("state") != "ratified":
        raise SystemExit(f"⛔ {AM10} 이 비준되지 않았는데 그 도구가 있다 — 멈춘다")
    sha, out = (lambda t: hashlib.sha256(t.encode()).hexdigest()), {}
    for f, (old, new) in json.loads(read(os.path.join(d, "BASE.json"))).items():
        out[f] = read(os.path.join(d, os.path.basename(f))); q = os.path.join(repo, ZN, f)
        if (sha(read(q)) if os.path.exists(q) else None) != old or sha(out[f]) != new:
            raise SystemExit(f"⛔ {f}: 원본이나 개정 10 의 도구가 BASE.json 의 지문과 다르다 — 다시 만든다")
    return out


def shadow(dest, repo=REPO, subs=None):
    """고친 도구가 든 그림자를 만든다 → 그 폴더. tools/zn 의 .py 만 사본이고 (고친 것 + 그대로인 것), 나머지는 저장소를 가리키는 링크다 — 판독 · 페이지의 결과는 저장소에 바로 적힌다."""
    dest, over = os.path.abspath(dest), newer(repo) if subs is None else {}
    if os.path.exists(dest):
        raise SystemExit(f"⛔ {dest} 가 이미 있다 — 새 폴더에 만든다")
    os.makedirs(os.path.join(dest, ZN))
    for d in sorted(os.listdir(repo)):
        if d not in (".git", ".claude", "tools"):
            os.symlink(os.path.join(repo, d), os.path.join(dest, d))
    for d in sorted(os.listdir(os.path.join(repo, "tools"))):
        if d not in ("zn", "__pycache__"):
            os.symlink(os.path.join(repo, "tools", d), os.path.join(dest, "tools", d))
    for f in sorted(os.listdir(os.path.join(repo, ZN))):
        a, b = os.path.join(repo, ZN, f), os.path.join(dest, ZN, f)
        if f.endswith(".py"):
            t = read(a); open(b, "w", encoding="utf-8").write(fixed(f, t, subs) if f in FILES and not inside(repo) else t); shutil.copymode(a, b)
        elif f == "lines" and over:
            shutil.copytree(a, b, ignore=shutil.ignore_patterns("__pycache__", "am10"))
        elif f != "__pycache__":
            os.symlink(a, b)
    for f, t in over.items():
        open(os.path.join(dest, ZN, f), "w", encoding="utf-8").write(t)
    return dest


def run(root, name, extra=()):
    r = subprocess.run([sys.executable, "-B", os.path.join(root, ZN, name), "--selftest", *extra], capture_output=True, text=True, cwd=root)
    out = r.stdout + r.stderr; n = len(re.findall(r"^\s*(?:⭕|✅|✓) ", out, re.M)) or int((re.findall(r"^(\d+) 통과", out, re.M) or ["0"])[-1])      # 하나씩 안 찍는 도구는 끝줄의 수
    return name, r.returncode, n, re.findall(r"^\s*(?:⛔|❌) .*", out, re.M), out


def selftest():
    from concurrent.futures import ThreadPoolExecutor
    ok = bad = 0

    def chk(c, m):
        nonlocal ok, bad
        print(("  ⭕ " if c else "  ⛔ ") + m); ok, bad = ok + bool(c), bad + (not c)
    if done():
        chk(True, "고침이 원본에 들어 있다 — 이 파일은 지워도 된다"); return 0
    T = tempfile.mkdtemp(prefix="zn_reading_fixes_")
    try:
        W, O = shadow(os.path.join(T, "new")), shadow(os.path.join(T, "tests_only"), subs=[x for x in TESTS if x[0] in ("zn_strip.py", "zn_chain.py")])
        chk(not done() and inside(W) and os.path.realpath(os.path.join(W, "db")) == os.path.realpath(os.path.join(REPO, "db")) and read(os.path.join(W, ZN, "zn_orca.py")) == read(os.path.join(REPO, ZN, "zn_orca.py")), "그림자: 원본은 그대로 · 고칠 것만 고친 사본 · 자료는 저장소의 것")
        mine = sorted({*FILES, *newer()})                                  # 네 고침이 든 것과 개정 10 의 도구 전부
        with ThreadPoolExecutor(3) as ex:
            got = list(ex.map(lambda a: run(*a), [(W, f) for f in mine] + [(O, "zn_chain.py")]))
        for name, rc, n, no, out in got[:-1]:
            chk(rc == 0 and not no and n > 5, f"고친 {name}: 자체 시험 {n} 개가 다 지난다" + ("" if rc == 0 else " — " + (" / ".join(no)[:300] or out[-300:])))
        name, rc, n, no, _ = got[-1]
        chk(rc != 0 and len(no) == 1 and "수가 아니면 거부" in no[0], f"⛔음성: 시험만 더하고 안 고친 {name} 은 새 시험에서 걸린다 ({len(no)} 개)")
        try:
            fixed("zn_chain.py", "바뀐 글"); hit = False
        except SystemExit as e:
            hit = "번 나온다" in str(e)
        chk(hit, "⛔음성: 원본이 바뀌어 고칠 글이 안 맞으면 멈춘다")
        try:
            shadow(W); hit = False
        except SystemExit as e:
            hit = "이미 있다" in str(e)
        chk(hit, "⛔음성: 있는 폴더에 겹쳐 만들지 않는다")
        # 개정 10 의 도구를 얹는 길 — 원장과 도구가 든 가짜 저장소에서
        G = os.path.join(T, "fake"); os.makedirs(os.path.join(G, "db/governance")); shutil.copytree(os.path.join(REPO, ZN), os.path.join(G, ZN), ignore=shutil.ignore_patterns("__pycache__", "am10")); d = os.path.join(G, ZN, "lines/am10"); os.makedirs(d); H = lambda t: hashlib.sha256(t.encode()).hexdigest(); src = lambda f: read(os.path.join(G, ZN, f))
        mine = {**{f: src(f) + "\n# 새 규칙\n" for f in ("zn_chain.py", "zn_draw.py", "lines/chain_page.py")}, "zn_new_rule.py": "# 새로 생긴 파일\n"}; [open(os.path.join(d, os.path.basename(f)), "w", encoding="utf-8").write(t) for f, t in mine.items()]
        put = lambda k, x: open(os.path.join(G, k), "w", encoding="utf-8").write(json.dumps(x)); led = lambda st="active", rt="ratified": put("db/governance/decisions.json", {"decisions": [{"id": AM10, "decision_state": st, "ratification": {"state": rt}}]}); led(); base = lambda **k: put(ZN + "/lines/am10/BASE.json", {**{f: [None if f == "zn_new_rule.py" else H(src(f)), H(t)] for f, t in mine.items()}, **k}); base()

        def halts(word, n=[0]):
            n[0] += 1
            try:
                shadow(os.path.join(T, f"g{n[0]}"), G)
            except SystemExit as e:
                return word in str(e)
            return False
        g = shadow(os.path.join(T, "g"), G); new = lambda f: read(os.path.join(g, ZN, f)); chk(all(new(f) == t for f, t in mine.items()) and "def width(r):" in new("zn_strip.py") and new("zn_pack.py") == src("zn_pack.py") and not os.path.islink(os.path.join(g, ZN, "lines")) and not os.path.exists(os.path.join(g, ZN, "lines/am10")) and not done(G) and inside(g), "개정 10: 비준돼 있으면 그 도구를 그림자에 얹고, 나머지는 네 고침만 든 사본이다")
        hold = []; led("proposed"); hold.append(halts("비준되지")); led(rt="pending"); hold.append(halts("비준되지")); put("db/governance/decisions.json", {"decisions": []}); hold.append(halts("비준되지")); led()
        base(**{"zn_draw.py": ["0" * 64, H(mine["zn_draw.py"])]}); hold.append(halts("지문과 다르다")); base(**{"zn_draw.py": [H(src("zn_draw.py")), "0" * 64]}); hold.append(halts("지문과 다르다")); base(); hold.append(not halts(""))
        open(os.path.join(G, ZN, "zn_new_rule.py"), "w").write("# 이미 있다"); hold.append(halts("지문과 다르다")); os.remove(os.path.join(G, ZN, "zn_new_rule.py"))
        chk(all(hold), f"⛔음성: 개정 10 이 제안이거나 · 비준 전이거나 · 원장에 없거나 · 원본이나 새 도구가 지문과 다르면 멈춘다 {hold}")
        r = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "apply"], capture_output=True, text=True); chk(r.returncode != 0 and "--uploaded" in r.stdout + r.stderr and not done(), "⛔음성: --uploaded 없이는 원본을 안 고친다")
    finally:
        for d in [x for x in os.listdir(T) if x != "fake"]:                 # 링크는 링크로 지운다 (저장소를 따라가지 않는다)
            for r_, ds, fs in os.walk(os.path.join(T, d), topdown=False, followlinks=False):
                for x in fs + ds:
                    p = os.path.join(r_, x); os.remove(p) if os.path.islink(p) or os.path.isfile(p) else os.rmdir(p)
        shutil.rmtree(T, ignore_errors=True)
    print(f"  reading_fixes.py selftest: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


def main():
    a = sys.argv[1:]
    if a == ["--selftest"]:
        return selftest()
    if a == ["done"]:
        return 0 if done() else 1
    if len(a) == 2 and a[0] == "shadow":
        print(shadow(a[1])); return 0
    if a[:1] == ["apply"]:
        if a[1:] != ["--uploaded"]:
            print("⛔ 묶어 둔 줄이 다 올라온 뒤에만 --uploaded 를 붙여 돌린다 (먼저 고치면 그 줄이 이어 돌지도 올리지도 못한다)"); return 2
        if done():
            print("이미 들어 있다"); return 0
        new = {**({} if inside() else {f: fixed(f, read(os.path.join(REPO, ZN, f))) for f in FILES}), **newer()}
        for f, t in new.items():
            p = os.path.join(REPO, ZN, f); open(p + ".new", "w", encoding="utf-8").write(t); os.path.exists(p) and shutil.copymode(p, p + ".new"); os.replace(p + ".new", p)
        print("✅ 원본 " + str(len(new)) + " 개를 고쳤다 — 자체 시험을 다시 돌리고, 이 파일 · lines/am10 · day_page.sh 의 그림자 줄을 지운다"); return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main())
