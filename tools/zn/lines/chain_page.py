#!/usr/bin/env python3
"""chain_page.py <사슬 판독 JSON> <나갈 html> <날짜 YYYY-MM-DD> --day N --kept <폴더> … — 사슬 길이의 판독을 N 일차 페이지로 짓는다 (그림 표식만 두고, 그림은 zn_draw.py fill 이 채운다).
판정이 '사슬 3 으로 굳힌다' 와 '사슬 4 를 더한다' 두 갈래의 글을 다 갖고 있다. '아직' 이면 짓지 않는다. 숫자는 전부 판독 JSON 에서 온다.
--where <JSON> : 다음 단계의 형편 (S3 T3 … S6 T6). 3 단계의 나머지를 이 판정 전에 시작했으면 (개정 8) "먼저_시작": true 를 넣는다 — 글이 거기에 맞게 바뀐다.
--again <zn_again.py read 의 JSON> : I₃⁻ 네 종을 다시 찾았으면 꼭 준다 — 점수가 제 일을 못 한 종은 값 옆에 표시한다 (개정 7 의 규칙 6). --selftest 는 만든 판독으로 갈래를 다 본다."""
import argparse, html, json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../docs/collab/zn_day02_2026_12_24.html")



def selftest():
    import copy, shutil, subprocess, tempfile
    n = [0, 0]

    def ok(c, m):
        n[0 if c else 1] += 1; print(("  ✓ " if c else "  ⛔ ") + m)
    tmp = tempfile.mkdtemp(prefix="chain_page_"); W = os.path.join(tmp, "w.json"); json.dump({**{k: "—" for k in ("S3", "T3", "S4", "S5", "T5", "S6", "T6")}, "T4": "끝"}, open(W, "w"))
    KEEP, IN = os.path.join(tmp, "kept"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../db/structures/zn_step2_interim_2026_12_29"); os.makedirs(KEEP)
    for nm in ("zn_paa1_m", "zn_paa2r_m", "zn_paa3rr_m"):
        shutil.copy(os.path.join(IN, nm + ".xyz"), os.path.join(KEEP, nm + ".xyz"))
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import zn_chain as Q
    IODIDE = ("i3_paa2r_m", "i3_paa2r_h", "i3_paa3rr_m", "i3_paa3rr_h")

    def page(ex3=(0.04, -0.43), i33=(-0.16, 0.05), i32=(-0.14, 0.03), wide=None, wd=None, again=None, args=(), four=False):
        ex, i3 = {1: (0.10, -0.50), 2: (0.06, -0.44), 3: ex3, **({4: ex3} if four else {})}, {1: (-0.13, 0.04), 2: i32, 3: i33, 4: i33}
        tab = {(k, s): {"교환_ΔE": 0.0, "교환_ΔG": ex[k][j], "교환_ΔG_5+1": 0.0, "I3_결합_E": i3[k][j], "폭": {"토막": 0.0, "Zn": 0.02, "I3": 0.01}} for k in ex for j, s in enumerate("hm")}
        for (k, s, w), x in (wd or {}).items():
            tab[k, s]["폭"][w] = x
        say, d = Q.verdict(tab, []); doc = {"말": say, "변화_2→3_eV": d, "표_eV": {f"사슬 {k} {Q.STATE[s]}": x for (k, s), x in tab.items()}, "두_배로_늘린_종": copy.deepcopy(wide or {}), "두_배로_늘려야_하는_종": []}
        f, o, g = (os.path.join(tmp, x) for x in ("r.json", "p.html", "a.json")); json.dump(doc, open(f, "w", encoding="utf-8"), ensure_ascii=False)
        if again is not None:
            json.dump({"schema": "zn_funnel_read/v1", "점수의_확인": again}, open(g, "w", encoding="utf-8"), ensure_ascii=False)
        if os.path.exists(o):
            os.remove(o)
        p = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), f, o, "2026-01-01", "--day", "5", "--kept", KEEP, "--where", W, *(("--again", g) if again is not None else ()), *args], capture_output=True, text=True)
        raw = open(o, encoding="utf-8").read() if os.path.exists(o) else ""
        return p.returncode, re.sub(r"\s+", " ", re.sub("<[^>]+>", "", raw[raw.index("<body"):] if raw else "")), p.stdout + p.stderr, raw
    good = {k: {"등수": {"A": 1, "B": 2}, "말": "점수가 제 일을 했다"} for k in IODIDE}; W5 = {k: {"폭_eV": 0.02, "세트": "a + b"} for k in IODIDE}
    rc, t, e, raw = page()
    ok(rc == 0 and "다섯 값이 모두 정해 둔 문턱 0.05 eV 안에서 움직였다" in t and "반복 단위 셋으로 정했다" in t and "한 번 더 찾았다" not in t and "†" not in t and "*" not in t, "사슬 3 으로 굳는 글 · 다시 찾은 종이 없으면 그 말도 없다")
    ok("많아야 0.02 eV 어긋났다" in t and "표 다섯 장" in t and raw.count("<!-- zn_draw:") == 2 and raw.count("<!-- zn_pack -->") == 1 and "@@" not in raw and "a.get {" in raw and raw.count('class="state ready">끝<') == 4 and raw.count('class="state wait">—<') == 2, "자리: 그림 둘 · 자료 묶음 하나 · 끝난 단계는 초록")
    ok(raw.count("<dt>") == 5 and 0 < t.index("먼저 알아 둘 말") < t.index("왜 길이부터 정하나") and "dl.words {" in raw, "낱말 풀이가 본문 앞에 있다")
    w0 = json.load(open(W)); json.dump({**w0, "먼저_시작": True}, open(W, "w")); t1, t2 = page()[1], page(ex3=(0.0, -0.52))[1]; json.dump(w0, open(W, "w"))
    ok("먼저 시작해 둔 PVDF 와 PAA 의 계산이 끝나면" in t1 and "교환 에너지를 구한다. 두 바인더" not in t1 and "단위 셋의 계산도 길이를 정한 뒤에 읽는다" in t2 and "그 뒤에 계산한다" not in t2 and "먼저 시작해 둔" not in t, "3 단계의 나머지를 먼저 시작했으면 그렇게 적는다")
    rc, t, e, raw = page(ex3=(0.0, -0.52), four=True); ok(rc != 0 and not raw and "3 → 4 의 글은 따로" in e, "⛔음성: 사슬 4 의 값까지 든 판독이면 짓지 않는다 (사슬 3 으로 굳힌 까닭이 2 → 3 이 아니다)")
    rc, t, e, _ = page(ex3=(0.0, -0.52)); ok(rc == 0 and "문턱을 넘은 것은 2 개다" in t and "반복 단위 넷인 PAA 를 계산한다" in t, "사슬 4 를 더하는 글")
    rc, t, e, _ = page(wide={"zn_paa3rr_m": {"폭_eV": 0.03, "세트": "a + b"}}); ok(rc == 0 and "처음에 0.07 eV 어긋나서 시작 모양을 두 배로" in t and "차례를 잘못" not in t, "두 배로 늘린 Zn 종")
    rc, t, e, _ = page(wide=W5); ok(rc != 0 and "--again" in e, "⛔음성: I₃⁻ 네 종을 다시 찾았는데 그 판독을 안 주면 짓지 않는다")
    rc, t, e, _ = page(again=good); ok(rc != 0 and "다시 찾은 종이 없" in e, "⛔음성: 다시 찾은 종이 없는데 판독을 주면 짓지 않는다")
    rc, t, e, _ = page(wide=W5, again={**good, "i3_paa3rr_m": {"등수": None, "말": "아직"}}); ok(rc != 0 and "덜 끝났다" in e, "⛔음성: 다시 찾은 세트가 덜 끝남")
    rc, t, e, _ = page(wide={k: W5[k] for k in IODIDE[:3]}, again=good); ok(rc != 0 and "넷이 아니다" in e, "⛔음성: 네 종이 다 모이지 않음")
    rc, t, e, raw = page(wide={**W5, "zn_paa3rr_m": {"폭_eV": 0.03, "세트": "a + b"}}, again=good); ok(rc == 0 and "처음에 0.07 eV 어긋나서" in t and "I₃⁻ 를 붙인 둘과 셋 길이의 토막은" in t and "차례를 잘못 매겼기" in t and "더 안정한 모양이 남아 있을 수 있다" not in t, "Zn 종과 I₃⁻ 네 종이 함께")
    rc, t, e, raw = page(wide=W5, again={**good, "i3_paa3rr_m": {"등수": {"A": 1, "B": 14}, "말": "더 낮은 꼴이 남아 있을 수 있다"}}); ok(rc == 0 and "+0.05*" in t and t.count("*") == 2 and "* 더 안정한 모양이 남아 있을 수 있다" in t, "점수가 제 일을 못 한 종은 값 옆에 별표")
    rc, t, e, raw = page(wd={(3, "m", "Zn"): 0.061}, wide={"zn_paa3rr_m": {"폭_eV": 0.061, "세트": "x"}}); ok(rc == 0 and "−0.43†" in t and t.count("†") == 2 and t.count("그만큼의 폭이 붙는다") == 1 and "† 두 묶음의 답이 0.06 eV 어긋난다" in t and "많아야 0.06 eV 어긋났다" in t, "폭이 문턱을 넘은 값 옆에 칼표")
    rc, t, e, _ = page(wd={(2, "h", "토막"): 0.07}); ok(rc == 0 and "+0.06†" in t and "−0.14†" in t and t.count("†") == 3, "맨 토막의 폭은 두 값에 다 걸린다")
    rc, t, e, _ = page(i33=(-0.16, None)); ok(rc == 0 and "붙지 않는다" in t and t.count("I₃⁻ 는 –COO⁻ 토막에 한 길이에서만 붙어 있었다.") == 1 and "사슬 4" in e, "한쪽만 붙은 것 — 한 번만 말한다")
    rc, t, e, _ = page(i33=(-0.16, None), i32=(-0.14, None)); ok(rc == 0 and "–COO⁻ 토막에 두 길이에서 다 붙어 있지 않았다" in t and "한 길이에서만" not in t and "사슬 3" in e, "두 길이에서 다 안 붙은 것")

    def turn(nm):
        """고른 구조에서 –COOH 의 H 를 제 산소의 반대쪽으로 넘긴다 — 수소 결합이 없는 꼴."""
        p = os.path.join(KEEP, nm + ".xyz"); L = open(os.path.join(IN, nm + ".xyz"), encoding="utf-8").read().split("\n"); at = [(w[0], [float(x) for x in w[1:4]]) for w in (x.split() for x in L[2:2 + int(L[0])])]
        dd = lambda u, v: sum((x - y) ** 2 for x, y in zip(u, v)) ** 0.5; O = [v for k, v in at if k == "O"]; C = [v for k, v in at if k == "C"]
        for k, v in at:
            o = min(O, key=lambda x: dd(x, v))
            if k == "H" and dd(o, v) < 1.25 and min(dd(c, o) for c in C) < 1.6:
                v[:] = [2 * x - y for x, y in zip(o, v)]
        open(p, "w", encoding="utf-8").write("\n".join(L[:2] + [f"{k} " + " ".join(f"{x:.6f}" for x in v) for k, v in at]) + "\n")
    back = lambda: [shutil.copy(os.path.join(IN, x + ".xyz"), os.path.join(KEEP, x + ".xyz")) for x in ("zn_paa2r_m", "zn_paa3rr_m")]; both = "단위가 둘 이상이면 이웃한 –COOH 가 –COO⁻ 와 수소 결합을 한다."; got = [page()[1]]
    for who in (("zn_paa3rr_m",), ("zn_paa2r_m",), ("zn_paa2r_m", "zn_paa3rr_m")):
        [turn(x) for x in who]; got.append(page()[1]); back()
    ok([both in x for x in got] == [True, False, False, False] and "단위가 둘일 때뿐이다" in got[1] and "단위가 셋일 때뿐이다" in got[2] and "수소 결합을 하지 않고 바깥에 남는다" in got[3] and "달라지는 것은 그 바깥이다" not in got[3], "모양의 문장은 고른 구조에서 센 수소 결합을 따른다 (둘 다 · 둘일 때만 · 셋일 때만 · 없음)")
    shutil.rmtree(tmp); print(f"통과 {n[0]} · 실패 {n[1]}"); return 1 if n[1] else 0


if "--selftest" in sys.argv:
    sys.exit(selftest())
ap = argparse.ArgumentParser(); ap.add_argument("--again"); ap.add_argument("reading"); ap.add_argument("out"); ap.add_argument("date"); ap.add_argument("--where", default=""); ap.add_argument("--kept", required=True); ap.add_argument("--day", type=int, required=True)
a = ap.parse_args()
d = json.load(open(a.reading, encoding="utf-8")); T, D, say = d["표_eV"], d["변화_2→3_eV"], d["말"]
if say.startswith("아직"):
    sys.exit("판정이 아직이다: " + say)
if "변화_3→4_eV" in d or any(k.startswith("사슬 4") for k in T):      # 말이 '사슬 3 으로 굳힌다' 로 같아도 까닭이 다르다 (2 → 3 이 아니라 3 → 4)
    sys.exit("사슬 4 의 값까지 든 판독이다 — 이 글은 사슬 1 · 2 · 3 의 판정만 안다. 3 → 4 의 글은 따로 짓는다")
FIX = say.startswith("사슬 3 으로 굳힌다")
assert FIX or say.startswith("사슬 4 를 더한다"), say
LIMIT = 0.05
num = lambda x, k=2: ("+" if x > 0 else "−" if x < 0 else "") + f"{abs(x):.{k}f}" if f"{abs(x):.{k}f}" != "0." + "0" * k else "0." + "0" * k
NAME = {"교환 ΔG –COOH": "–COOH 가 물과 자리를 바꾸는 에너지", "교환 ΔG –COO⁻": "–COO⁻ 가 물과 자리를 바꾸는 에너지", "그 둘의 차 (–COO⁻ − –COOH)": "그 둘의 차",
        "I₃⁻ 결합 –COOH": "I₃⁻ 가 –COOH 토막에 붙는 에너지", "I₃⁻ 결합 –COO⁻": "I₃⁻ 가 –COO⁻ 토막에 붙는 에너지"}
assert list(D) == list(NAME), list(D)
val = {k: v for k, v in D.items() if not isinstance(v, str)}
big = max(val, key=lambda k: abs(val[k])); over = [k for k, v in D.items() if v == "하나만 붙음" or not isinstance(v, str) and abs(v) > LIMIT]
assert bool(over) != FIX, (over, say)

ENDS = "0136780"                                               # 숫자의 끝 소리에 받침이 있나 (이 · 가)


def wa(word):
    """낱말 뒤의 이/가 · 은/는 을 고르는 받침."""
    c = word[-1]
    return (ord(c) - 0xAC00) % 28 != 0 if "가" <= c <= "힣" else False


def join(ks):
    return ", ".join(NAME[k] for k in ks)


drift = [k for k, v in D.items() if isinstance(v, str)]
wide = d.get("두_배로_늘린_종") or {}
widths = [y for r in T.values() for y in r["폭"].values() if y is not None]
top = max(widths)

css = open(R, encoding="utf-8").read(); css = css[:css.index("<body")].replace("<title>Zn 분리막 바인더 계산 2일차</title>", f"<title>Zn 분리막 바인더 계산 {a.day}일차</title>")
assert f"{a.day}일차" in css
css = css.replace("table.checks th:first-child { width: 42%; }\ntable.checks th:nth-child(2), table.checks th:nth-child(3) { width: 21%; }",
                  "table.values td { width: 20%; }\ntable.values thead th[colspan] { border-bottom: none; padding-bottom: .1rem; }")
css = css.replace("table.steps th, table.steps td, table.checks th:first-child { width: 100%; }", "table.steps th, table.steps td, table.values td { width: 100%; }")
assert "table.checks" not in css and css.count("table.values") == 3, css.count("table.values")

css = css.replace("</style>", "\n".join(m for m in open(os.path.join(os.path.dirname(R), "zn_day03_2026_12_29.html"), encoding="utf-8").read().split("<body")[0].split("\n") if "a.get" in m) + "\n</style>"); assert "a.get {" in css
WCSS = """dl.words { display: grid; grid-template-columns: 8.2rem 1fr; gap: .6rem 1rem; margin: 1rem 0; }
dl.words dt { font-weight: 650; }
dl.words dd { margin: 0; min-width: 0; }
@media (max-width: 600px) { dl.words { grid-template-columns: 1fr; gap: .1rem; } dl.words dd { margin-bottom: .75rem; } }"""
css = css.replace("</style>", WCSS + "\n</style>")
STATE = json.load(open(a.where, encoding="utf-8")) if a.where else {k: "—" for k in ("S3", "T3", "S4", "T4", "S5", "T5", "S6", "T6")}
SOON = bool(STATE.pop("먼저_시작", False))              # 3 단계의 나머지를 이 판정 전에 시작했나 (개정 8)


def touch(name):
    """고른 구조에서 수소 결합 (H···O < 2.2 Å) 을 센다 → {(주는 쪽, 받는 쪽)} · 받는 쪽이 –COO⁻ 의 산소면 '이온'."""
    import math
    import os
    L = open(os.path.join(a.kept, name + ".xyz"), encoding="utf-8").read().split("\n"); at = [(w[0], tuple(map(float, w[1:4]))) for w in (x.split() for x in L[2:2 + int(L[0])])]
    ix = lambda e: [i for i, (k, _) in enumerate(at) if k == e]; dd = lambda i, j: math.dist(at[i][1], at[j][1])
    O, H, K = ix("O"), ix("H"), ix("C"); own = {o: [h for h in H if dd(o, h) < 1.25] for o in O}
    lig = {o: next((c for c in K if dd(o, c) < 1.6), None) for o in O}
    ion = {o for o, c in lig.items() if c is not None and not any(own[q] for q in O if lig[q] == c)}
    zn = ix("Zn")[0]; near = [o for o in O if dd(zn, o) < 2.6]
    assert len(near) == 6 and len([o for o in near if o in ion]) == 1, (name, len(near))
    kind = lambda o: "이온" if o in ion else "물" if lig[o] is None else "산"
    return {(kind(o), kind(q)) for o in O for h in own[o] for q in O if q != o and dd(h, q) < 2.2}


def shape_line(two, three):
    """단위가 둘 · 셋일 때 이웃한 –COOH 가 –COO⁻ 에 수소 결합을 하나 → '모양' 절의 끝 문장."""
    if not two and not three:
        return "나머지 카복실기는 –COO⁻ 와 수소 결합을 하지 않고 바깥에 남는다."
    return "달라지는 것은 그 바깥이다. " + ("단위가 둘 이상이면 이웃한 –COOH 가 –COO⁻ 와 수소 결합을 한다." if two and three else f"이웃한 –COOH 가 –COO⁻ 와 수소 결합을 하는 것은 단위가 {'둘' if two else '셋'}일 때뿐이다.")


HB = {n: touch(c) for n, c in ((1, "zn_paa1_m"), (2, "zn_paa2r_m"), (3, "zn_paa3rr_m"))}      # 셋 다 산소 여섯 가운데 하나만 –COO⁻ 의 것인지도 여기서 본다
SHAPE = shape_line(*(("산", "이온") in HB[n] for n in (2, 3)))

redo, more = ({k: v for k, v in wide.items() if k.startswith("i3_") == b} for b in (True, False))
again = json.load(open(a.again, encoding="utf-8"))["점수의_확인"] if a.again else {}
if bool(redo) != bool(again):
    sys.exit("⛔ I₃⁻ 네 종을 다시 찾았으면 그 판독을 --again 으로 준다 (점수의 확인을 값 옆에 적는다)" if redo else "⛔ 사슬 판독에 다시 찾은 종이 없는데 --again 을 줬다")
if redo and (len(redo) != 4 or set(redo) != set(again)):
    sys.exit(f"⛔ 다시 찾은 종이 넷이 아니다: {sorted(redo)} · {sorted(again)}")
if any(x["등수"] is None for x in again.values()):
    sys.exit("⛔ 다시 찾은 세트가 덜 끝났다")
assert len(more) <= 1, more
unsure = {k for k, x in again.items() if not x["말"].startswith("점수가 제 일을 했다")}
CHAIN = {1: "paa1", 2: "paa2r", 3: "paa3rr"}
marks = {"†": 0.0, "*": False}


def mark(w, name=None):
    """값 옆의 표시 — 두 묶음의 폭이 문턱을 넘으면 †, 점수가 제 일을 못 한 I₃⁻ 종이면 *."""
    w = max((x for x in w if x is not None), default=0.0); s = ""
    if w > LIMIT:
        marks["†"] = max(marks["†"], w); s += "<sup>†</sup>"
    if name in unsure:
        marks["*"] = True; s += "<sup>*</sup>"
    return s


UNIT = {1: "하나", 2: "둘", 3: "셋"}
rows = []
for n in (1, 2, 3):
    H, M = T[f"사슬 {n} –COOH"], T[f"사슬 {n} –COO⁻"]
    bind = lambda r: "붙지 않는다" if r["I3_결합_E"] is None else num(r["I3_결합_E"])
    rows.append(f'<tr><th scope="row">{UNIT[n]}</th><td data-k="자리 바꾸기 –COOH (eV)" class="num">{num(H["교환_ΔG"])}{mark((H["폭"]["토막"], H["폭"]["Zn"]))}</td><td data-k="자리 바꾸기 –COO⁻ (eV)" class="num">{num(M["교환_ΔG"])}{mark((M["폭"]["토막"], M["폭"]["Zn"]))}</td>'
                f'<td data-k="I₃⁻ 붙기 –COOH (eV)" class="num">{bind(H)}{mark((H["폭"]["토막"], H["폭"]["I3"]), f"i3_{CHAIN[n]}_h")}</td><td data-k="I₃⁻ 붙기 –COO⁻ (eV)" class="num">{bind(M)}{mark((M["폭"]["토막"], M["폭"]["I3"]), f"i3_{CHAIN[n]}_m")}</td></tr>')
VALUES = "\n".join(rows)

if FIX:
    found = f'둘에서 셋으로 늘릴 때 다섯 값이 모두 정해 둔 문턱 {LIMIT:g} eV 안에서 움직였다. 가장 많이 움직인 것은 {NAME[big]}로 {num(val[big], 3)} eV 다. 앞으로의 계산은 반복 단위 셋으로 한다.'
    read = [f'둘에서 셋으로 늘릴 때의 변화가 다섯 값 모두 {LIMIT:g} eV 안이다. 가장 많이 움직인 것도 {num(val[big], 3)} eV 다. 그래서 토막의 길이는 반복 단위 셋으로 정했다. PVDF 토막도 여기에 등뼈의 길이를 맞춘다.',
            '여기까지 말할 수 있다. 넷은 계산하지 않았으므로 ‘더 늘려도 변하지 않는다’ 고는 적지 않는다.']
    nxt = "먼저 시작해 둔 PVDF 와 PAA 의 계산이 끝나면 교환 에너지를 읽는다. 두 바인더를 처음으로 견주는 값이다." if SOON else "3 단계의 나머지인 PVDF 와 PAA 의 교환 에너지를 구한다. 두 바인더를 처음으로 견주는 계산이다."
    step2 = "반복 단위 셋으로 정했다"
    state2 = ("ready", "끝")
else:
    found = f'둘에서 셋으로 늘릴 때 다섯 값 가운데 {len(over)} 개가 정해 둔 문턱 {LIMIT:g} eV 를 넘게 움직였다. 셋으로는 모자랄 수 있어, 미리 정한 대로 넷을 더 계산한다.'
    lines = " ".join(f'{NAME[k]}{"는" if not wa(NAME[k]) else "은"} {num(D[k], 3)} eV 움직였다.' if not isinstance(D[k], str) else f'I₃⁻ 는 {k.split()[-1]} 토막에 한 길이에서만 붙어 있었다.' for k in over)
    read = [f'문턱을 넘은 것은 {len(over)} 개다. {lines}', '결과를 보고 문턱을 넓히지 않는다. 계산 전에 적어 둔 대로 반복 단위 넷을 더해, 셋에서 넷으로 늘릴 때의 변화로 다시 정한다. PVDF 토막의 길이는 PAA 에 맞추기 때문에 ' + ('먼저 시작해 둔 단위 셋의 계산도 길이를 정한 뒤에 읽는다.' if SOON else '그 뒤에 계산한다.')]
    nxt = "반복 단위 넷인 PAA 를 계산한다. 그 결과로 길이를 정한 뒤 PVDF 와 견준다."
    step2 = "넷을 더 계산해 길이를 정한다"
    state2 = ("", "계산 중")
read += [f'I₃⁻ 는 {k.split()[-1]} 토막에 두 길이에서 다 붙어 있지 않았다. 그래서 이 값의 변화는 볼 수 없다.' for k in drift if "둘 다" in D[k]]

NOTES = "".join(f"\n<p>{x}</p>" for x in ([f'† 두 묶음의 답이 {marks["†"]:.2f} eV 어긋난다. 이 값에는 그만큼의 폭이 붙는다.'] if marks["†"] else []) + (["* 더 안정한 모양이 남아 있을 수 있다. 빠른 방법이 매긴 차례와 정밀한 계산의 차례가 잘 맞지 않았다."] if marks["*"] else []))
if more:
    (nm, w), = more.items()
    twice = f' 한 곳은 처음에 0.07 eV 어긋나서 시작 모양을 두 배로 늘려 다시 했고, 어긋남이 {w["폭_eV"]:.2f} eV 가 되었다.'
else:
    twice = ""
if redo:
    twice += " I₃⁻ 를 붙인 둘과 셋 길이의 토막은 시작 모양을 고르는 방법을 고쳐 한 번 더 찾았다. 처음에 쓴 빠른 방법이 I₃⁻ 가 붙은 모양의 차례를 잘못 매겼기 때문이다. 두 번 가운데 더 안정한 답을 썼다."

WORDS = """<h2 id="words">먼저 알아 둘 말</h2>
<dl class="words">
<dt>–COOH 와 –COO⁻</dt><dd>같은 카복실기의 두 꼴이다. 수소가 달려 있으면 –COOH, 수소가 떨어져 음전하를 띠면 –COO⁻ 다. 이 전해질에서는 둘이 섞여 있을 것으로 보고 따로 계산한다.</dd>
<dt>토막, 반복 단위</dt><dd>토막은 고분자 사슬을 짧게 자른 것이고, 반복 단위는 사슬에서 되풀이되는 한 마디다. PAA 는 한 마디마다 카복실기가 하나 달려 있다.</dd>
<dt>자리 바꾸기</dt><dd>Zn²⁺ 를 둘러싼 물 하나가 나가고 바인더의 산소가 그 자리에 들어가는 것. 그때의 에너지 변화가 교환 에너지다. 음수가 클수록 잘 붙는다.</dd>
<dt>I₃⁻</dt><dd>요오드가 물에 녹아 생긴 이온. 아연 쪽으로 건너가면 전지가 저절로 방전되므로 분리막이 막아야 한다.</dd>
<dt>eV</dt><dd>에너지의 단위. 0.05 eV 가 다르면 실온에서 평형 상수가 일곱 배쯤 달라진다.</dd>
</dl>"""

body = f"""<body>
<main>

<h1>Zn 분리막 바인더 계산 {a.day}일차 — PAA 를 얼마나 길게 잡아야 하나</h1>
<p class="byline"><time datetime="{a.date}">{a.date}</time> · Zn–I₂ 전지 · MOF-808 분리막의 바인더 PVDF 와 PAA 비교</p>

<section class="summary" aria-label="요약">
<p><strong>한 것.</strong> PAA 토막을 반복 단위 하나, 둘, 셋으로 늘리면서, Zn²⁺ 에 붙는 세기와 I₃⁻ 가 붙는 세기가 얼마나 달라지는지 보았다.</p>
<p><strong>나온 것.</strong> {found}</p>
<p><strong>아직 모르는 것.</strong> PAA 와 PVDF 가운데 어느 쪽이 Zn²⁺ 에 더 세게 붙는지, I₃⁻ 를 붙잡는지 밀어내는지. 아래의 값은 길이를 정하는 데에만 쓴다.</p>
<p><strong>다음에 할 것.</strong> {nxt}</p>
<p><strong>물어볼 것.</strong> {a.day - 1}일차와 같다. PAA 를 산 그대로 쓰는지 Na⁺ 로 중화해서 쓰는지, 분자량과 전해질의 pH, H 셀 원액의 I₂ 와 I⁻ 의 비.</p>
</section>

{WORDS}

<h2 id="why">왜 길이부터 정하나</h2>
<p>실제 PAA 는 긴 사슬이다. 사슬 전체를 이 방법으로 계산할 수는 없어서 짧은 토막을 떼어 낸다. 토막이 너무 짧으면 잘린 끝이 결과를 바꾼다. 선행 연구 <a class="ref" href="#ref-1">[1]</a> 는 카복실기가 하나인 프로판산으로 PAA 를 대신했다. 우리는 카복실기를 하나씩 늘려 보고, 값이 크게 달라지지 않는 길이를 쓴다.</p>
<p>얼마나 달라지면 ‘크게’ 인지는 계산하기 전에 {LIMIT:g} eV 로 정했다. 보는 값은 다섯이다.</p>
<ul>
<li>Zn²⁺ 를 둘러싼 물 하나를 PAA 의 산소로 바꾸는 자유 에너지. 산 그대로인 –COOH 와 수소가 떨어진 –COO⁻ 를 따로 본다.</li>
<li>그 둘의 차.</li>
<li>I₃⁻ 가 토막에 붙는 에너지. 역시 –COOH 와 –COO⁻ 를 따로 본다.</li>
</ul>
<p class="eq">[Zn(H₂O)₆]²⁺ + PAA → [Zn(H₂O)₅(PAA)]²⁺ + H₂O</p>

<h2 id="length">한 단위 늘릴 때 얼마나 달라지나</h2>
<figure>
<!-- zn_draw:chain -->
<!-- /zn_draw -->
<figcaption>Figure 1. How much five energies change when the PAA chain grows by one unit. The band is the threshold fixed before the calculation.</figcaption>
</figure>

{chr(10).join('<p>' + x + '</p>' for x in read)}

<h2 id="structures">Zn²⁺ 에 붙은 모양은 길이가 달라도 같다</h2>
<figure>
<!-- zn_draw:grown -->
<!-- /zn_draw -->
<figcaption>Figure 2. PAA with one, two and three units bound to Zn²⁺ through one carboxylate oxygen, relaxed in water. All three are drawn at one scale. Five water molecules fill the remaining sites.</figcaption>
</figure>
<p>세 토막 모두 Zn²⁺ 둘레에 산소가 여섯이다. 물 다섯과 카복실산 이온의 산소 하나다. 사슬이 길어져도 Zn²⁺ 에 직접 닿는 것은 그대로다. {SHAPE}</p>

<h2 id="values">길이마다의 값</h2>
<table class="values">
<thead><tr><th scope="col" rowspan="2">반복 단위</th><th scope="colgroup" colspan="2">물과 자리를 바꾸는 자유 에너지 (eV)</th><th scope="colgroup" colspan="2">I₃⁻ 가 붙는 에너지 (eV)</th></tr>
<tr><th scope="col">–COOH</th><th scope="col">–COO⁻</th><th scope="col">–COOH</th><th scope="col">–COO⁻</th></tr></thead>
<tbody>
{VALUES}
</tbody>
</table>{NOTES}
<p>둘 다 음수일수록 붙는 쪽이 유리하다. 이 표만으로 결론을 말하지는 않는다. 까닭은 셋이다.</p>
<ul>
<li>–COO⁻ 는 우리 방법에서 실험보다 0.38 eV 세게 붙는 것으로 나온다. 2일차에 아세트산 이온으로 확인했다. 그만큼 덜어 내고 읽어야 한다.</li>
<li>견줄 PVDF 의 값이 아직 없다.</li>
<li>I₃⁻ 가 붙는지 밀려나는지는 6 단계에서 정해 둔 확인을 마친 뒤에 말한다. 여기의 값은 빠진 확인이 있다.</li>
</ul>
<p>토막은 여러 모양으로 접힌다. 시작 모양을 두 묶음으로 나눠 따로 계산했고, 두 묶음의 답은 많아야 {top:.2f} eV 어긋났다.{twice}</p>

<h2 id="status">지금 어디까지 왔나</h2>
<table class="steps">
<thead><tr><th scope="col">단계</th><th scope="col">하는 계산</th><th scope="col">나온 것과 남은 것</th><th scope="col">지금</th></tr></thead>
<tbody>
<tr><th scope="row">0 단계</th><td>물만 두른 Zn²⁺</td><td class="until">기준 넷을 다 넘었다</td><td class="state ready">끝</td></tr>
<tr><th scope="row">1 단계</th><td>작은 카복실산 이온 둘을 문헌과 실험에 맞대기</td><td class="until">–COO⁻ 가 실험보다 0.38 eV 세게 붙는다</td><td class="state ready">끝</td></tr>
<tr><th scope="row">2 단계</th><td>PAA 토막을 반복 단위 하나에서 셋까지 늘리기</td><td class="until">{step2}</td><td class="state{' ' + state2[0] if state2[0] else ''}">{state2[1]}</td></tr>
<tr><th scope="row">3 단계</th><td>교환 에너지. PAA (–COOH, –COO⁻), PVDF, 셀룰로스</td><td class="until">@@S3@@</td><td class="state">@@T3@@</td></tr>
<tr><th scope="row">4 단계</th><td>Zn²⁺ 에서 물을 하나씩 떼는 에너지. 물만 있을 때와 바인더가 붙었을 때</td><td class="until">@@S4@@</td><td class="state">@@T4@@</td></tr>
<tr><th scope="row">5 단계</th><td>토막 겉면의 전기 퍼텐셜 (ESP) 지도</td><td class="until">@@S5@@</td><td class="state wait">@@T5@@</td></tr>
<tr><th scope="row">6 단계</th><td>I₂ 와 I₃⁻ 가 토막에 붙는 에너지</td><td class="until">@@S6@@</td><td class="state wait">@@T6@@</td></tr>
</tbody>
</table>

<h2 id="open">물어볼 것</h2>
<ul>
<li><strong>PAA</strong> — 산 그대로 쓰는지, Na⁺ 로 중화해서 쓰는지. 분자량은 얼마인지. 전해질의 pH 를 잰 값이 있으면 함께. 바인더끼리 견준 값을 어느 줄로 읽을지가 여기서 갈린다.</li>
<li><strong>H 셀 원액</strong> — I₂ 와 I⁻ 를 어떤 비로 섞는지. I₃⁻ 말고 I₅⁻ 도 볼지 정할 때 쓴다.</li>
</ul>

<h2 id="data">함께 보내는 자료</h2>
<!-- zn_pack -->
<!-- /zn_pack -->
<ul>
<li><strong>표 다섯 장 (CSV)</strong> — 길이마다의 값, 길이를 늘릴 때의 변화, Zn–O 거리, 수소 결합, 구조 목록. 엑셀이나 Origin 에서 열린다.</li>
<li><strong>구조 (CIF, XYZ)</strong> — 길이마다의 PAA 토막, 그 토막이 붙은 Zn²⁺, 토막 옆의 I₃⁻. CIF 는 VESTA 에서 바로 열린다. 결정이 아니라 분자 하나를 상자에 담은 것이라 격자 상수에는 뜻이 없다.</li>
</ul>

<h2 id="method">계산 방법</h2>
<p>프로그램은 ORCA 6.1.1, 계산 수준은 r2SCAN-3c, 주변의 물은 연속 용매 모형 SMD 다. 자유 에너지는 298 K 이고 물의 농도 55.34 M 를 넣었다. 토막은 아이소부티르산 (하나), 2,4-다이메틸글루타르산 (둘), 헵탄-2,4,6-트라이카복실산 (셋) 이고, 카복실기가 사슬의 양쪽으로 번갈아 놓인 라세모 배열이다. –COO⁻ 는 카복실기 하나만 수소를 떼었다. I₃⁻ 가 붙는 에너지는 붙은 것에서 토막과 I₃⁻ 를 따로 계산한 값을 뺀 전자 에너지다.</p>

<h2 id="refs">참고 문헌</h2>
<ol class="refs">
<li id="ref-1"><a href="https://doi.org/10.1002/aenm.70929"><em>Adv. Energy Mater.</em>, 16, e70929 (2026)</a> — PAA 껍질을 입힌 셀룰로스 분리막의 교환 에너지. 프로판산으로 PAA 를 대신했다</li>
</ol>

</main>
</body>
</html>
"""
for k, v in STATE.items():
    if k[0] == "T" and v == "끝":
        body = re.sub(rf'<td class="state(?: wait)?">@@{k}@@', f'<td class="state ready">@@{k}@@', body)
    body = body.replace(f"@@{k}@@", html.escape(v))
assert "@@" not in body
open(a.out, "w", encoding="utf-8").write(css + body)
print("✅", a.out, "·", "사슬 3" if FIX else "사슬 4", "· 가장 큰 변화", NAME[big], num(val[big], 3))
