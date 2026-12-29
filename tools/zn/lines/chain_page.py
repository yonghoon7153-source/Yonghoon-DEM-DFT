#!/usr/bin/env python3
"""chain_page.py <사슬 판독 JSON> <나갈 html> <날짜 YYYY-MM-DD> --day N --kept <폴더> … — 사슬 길이의 판독을 N 일차 페이지로 짓는다 (그림 표식만 두고, 그림은 zn_draw.py fill 이 채운다).
판정이 '사슬 3 으로 굳힌다' 와 '사슬 4 를 더한다' 두 갈래의 글을 다 갖고 있다. '아직' 이면 짓지 않는다. 숫자는 전부 판독 JSON 에서 온다."""
import argparse, html, json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../docs/collab/zn_day02_2026_12_24.html")

ap = argparse.ArgumentParser(); ap.add_argument("reading"); ap.add_argument("out"); ap.add_argument("date"); ap.add_argument("--where", default=""); ap.add_argument("--kept", required=True); ap.add_argument("--day", type=int, required=True)
a = ap.parse_args()
d = json.load(open(a.reading, encoding="utf-8")); T, D, say = d["표_eV"], d["변화_2→3_eV"], d["말"]
if say.startswith("아직"):
    sys.exit("판정이 아직이다: " + say)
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


for n, c in ((1, "zn_paa1_m"), (2, "zn_paa2r_m"), (3, "zn_paa3rr_m")):      # 아래 '모양' 절의 문장이 고른 구조에 맞나
    hb = touch(c)
    assert ("물", "이온") in hb or ("물", "산") in hb, (c, hb)
    assert n == 1 or ("산", "이온") in hb, (c, hb)

UNIT = {1: "하나", 2: "둘", 3: "셋"}
rows = []
for n in (1, 2, 3):
    H, M = T[f"사슬 {n} –COOH"], T[f"사슬 {n} –COO⁻"]
    bind = lambda r: "붙지 않는다" if r["I3_결합_E"] is None else num(r["I3_결합_E"])
    rows.append(f'<tr><th scope="row">{UNIT[n]}</th><td data-k="자리 바꾸기 –COOH (eV)" class="num">{num(H["교환_ΔG"])}</td><td data-k="자리 바꾸기 –COO⁻ (eV)" class="num">{num(M["교환_ΔG"])}</td>'
                f'<td data-k="I₃⁻ 붙기 –COOH (eV)" class="num">{bind(H)}</td><td data-k="I₃⁻ 붙기 –COO⁻ (eV)" class="num">{bind(M)}</td></tr>')
VALUES = "\n".join(rows)

if FIX:
    found = f'둘에서 셋으로 늘릴 때 다섯 값이 모두 정해 둔 문턱 {LIMIT:g} eV 안에서 움직였다. 가장 많이 움직인 것은 {NAME[big]}로 {num(val[big], 3)} eV 다. 앞으로의 계산은 반복 단위 셋으로 한다.'
    read = [f'둘에서 셋으로 늘릴 때의 변화가 다섯 값 모두 {LIMIT:g} eV 안이다. 가장 많이 움직인 것도 {num(val[big], 3)} eV 다. 그래서 토막의 길이는 반복 단위 셋으로 정했다. PVDF 토막도 여기에 등뼈의 길이를 맞춘다.',
            '여기까지 말할 수 있다. 넷은 계산하지 않았으므로 ‘더 늘려도 변하지 않는다’ 고는 적지 않는다.']
    nxt = "3 단계의 나머지인 PVDF 와 PAA 의 교환 에너지를 구한다. 두 바인더를 처음으로 견주는 계산이다."
    step2 = "반복 단위 셋으로 정했다"
    state2 = ("ready", "끝")
else:
    found = f'둘에서 셋으로 늘릴 때 다섯 값 가운데 {len(over)} 개가 정해 둔 문턱 {LIMIT:g} eV 를 넘게 움직였다. 셋으로는 모자랄 수 있어, 미리 정한 대로 넷을 더 계산한다.'
    lines = " ".join(f'{NAME[k]}{"는" if not wa(NAME[k]) else "은"} {num(D[k], 3)} eV 움직였다.' if not isinstance(D[k], str) else f'{NAME[k]}{"는" if not wa(NAME[k]) else "은"} 한쪽 길이에서만 나왔다.' for k in over)
    read = [f'문턱을 넘은 것은 {len(over)} 개다. {lines}', '결과를 보고 문턱을 넓히지 않는다. 계산 전에 적어 둔 대로 반복 단위 넷을 더해, 셋에서 넷으로 늘릴 때의 변화로 다시 정한다. PVDF 토막의 길이는 PAA 에 맞추기 때문에 그 뒤에 계산한다.']
    nxt = "반복 단위 넷인 PAA 를 계산한다. 그 결과로 길이를 정한 뒤 PVDF 와 견준다."
    step2 = "넷을 더 계산해 길이를 정한다"
    state2 = ("", "계산 중")
if drift:
    read.append(" ".join(f'{NAME[k]}: {"두 길이에서 다 붙어 있지 않았다" if "둘 다" in D[k] else "한 길이에서만 붙어 있었다"}.' for k in drift))

if wide:
    (nm, w), = wide.items() if len(wide) == 1 else [next(iter(wide.items()))]
    twice = f' 한 곳은 처음에 0.07 eV 어긋나서 시작 모양을 두 배로 늘려 다시 했고, 어긋남이 {w["폭_eV"]:.2f} eV 가 되었다.' + (" 문턱보다 커서 이 값에는 그만큼의 폭이 붙는다." if w["폭_eV"] > LIMIT else "")
else:
    twice = ""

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
<p>세 토막 모두 Zn²⁺ 둘레에 산소가 여섯이다. 물 다섯과 카복실산 이온의 산소 하나다. 사슬이 길어져도 Zn²⁺ 에 직접 닿는 것은 그대로다. 달라지는 것은 그 바깥이다. 단위가 둘 이상이면 이웃한 –COOH 가 –COO⁻ 와 수소 결합을 한다.</p>

<h2 id="values">길이마다의 값</h2>
<table class="values">
<thead><tr><th scope="col" rowspan="2">반복 단위</th><th scope="colgroup" colspan="2">물과 자리를 바꾸는 자유 에너지 (eV)</th><th scope="colgroup" colspan="2">I₃⁻ 가 붙는 에너지 (eV)</th></tr>
<tr><th scope="col">–COOH</th><th scope="col">–COO⁻</th><th scope="col">–COOH</th><th scope="col">–COO⁻</th></tr></thead>
<tbody>
{VALUES}
</tbody>
</table>
<p>둘 다 음수일수록 붙는 쪽이 유리하다. 이 표만으로 결론을 말하지는 않는다. 까닭은 셋이다.</p>
<ul>
<li>–COO⁻ 는 우리 방법에서 실험보다 0.38 eV 세게 붙는 것으로 나온다. 2일차에 아세트산 이온으로 확인했다. 그만큼 덜어 내고 읽어야 한다.</li>
<li>견줄 PVDF 의 값이 아직 없다.</li>
<li>I₃⁻ 가 붙는지 밀려나는지는 6 단계에서 정해 둔 확인을 마친 뒤에 말한다. 여기의 값은 빠진 확인이 있다.</li>
</ul>
<p>토막은 여러 모양으로 접힌다. 시작 모양을 두 묶음으로 나눠 따로 계산했고, 두 묶음의 답은 {top:.2f} eV 안에서 맞았다.{twice}</p>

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
STATE = json.load(open(a.where, encoding="utf-8")) if a.where else {k: "—" for k in ("S3", "T3", "S4", "T4", "S5", "T5", "S6", "T6")}
for k, v in STATE.items():
    body = body.replace(f"@@{k}@@", html.escape(v))
assert "@@" not in body
open(a.out, "w", encoding="utf-8").write(css + body)
print("✅", a.out, "·", "사슬 3" if FIX else "사슬 4", "· 가장 큰 변화", NAME[big], num(val[big], 3))
