#!/usr/bin/env python3
"""esp_page.py <5 단계 판독 JSON> <나갈 html> <날짜 YYYY-MM-DD> --day N --where <단계 표의 글 JSON> --maps <zn_esp.py maps 의 폴더> — 바인더 겉면의 정전 퍼텐셜 지도를 싣는 N 일차 페이지를 짓는다.
esp_page.py --selftest
숫자는 전부 판독 JSON 에서 오고, 순서를 말해도 되는지는 여기서 한 번 더 셈해 (zn_esp.order) 적힌 말과 맞대 본다. 네 토막이 다 없거나 · 배좌 사이가 20 kcal/mol 보다 벌어졌으면 (등록 4 절 — 사용자에게 묻는 때) 짓지 않는다.
확정 기록 (개정 10 · zn_rules) 만 받고, 그림은 그 판독으로 그린 것 (MAPS.json) 만 받는다. 모양 하나에서만 보인 자리는 범위를 적지 않고 예라고 적으며, 견주는 두 자리 가운데 하나라도 그러면 어느 쪽이 더 음인지 말하지 않는다 (규칙 20).
'더 낮은 꼴이 남아 있을 수 있다' 가 붙은 종의 토막에는 별표를 단다. 극값만 봤으므로 겉면의 얼마가 음인지 · 이온이 어디로 먼저 가는지는 적지 않는다.
⛔ 문장은 5 단계의 등록 (db/properties/zn_step5_esp_prereg_2026_12_28.json 7 절) 이 허락한 것만 쓴다: 두 자리의 값을 나란히 적는 한 문장, 조건 다섯이 다 맞을 때만 'PAA –COOH 의 C=O 쪽이 더 음이다'. 더 음인 곳에 더 세게 붙는다고 쓰지 않는다 ·
   –COO⁻ 와 중성 토막을 한 줄에 세우지 않는다 · 반대로 PVDF 쪽이 더 음이라고 나오면 등록에 그 문장이 없으므로 짓지 않고 묻는다."""
import argparse, base64, html, json, os, re, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.join(HERE, "../../..")
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import zn_esp as Z  # noqa: E402
import zn_rules as Q  # noqa: E402
import iodine_page as B  # noqa: E402  (글꼴 · 조사 · 나르는 규칙을 같이 쓴다)

NAME = {"pvdf": "PVDF", "paa_h": "–COOH 꼴의 PAA", "cell": "셀룰로스", "paa_m": "–COO⁻ 꼴의 PAA"}
SITE = {"F: C–F": "F", "O: COOH, C=O": "C=O 의 산소", "O: COOH, O–H": "O–H 의 산소", "O: COO⁻": "–COO⁻ 의 산소", "O: C–OH": "–OH 의 산소", "O: C–O–C": "C–O–C 의 산소",
        "H: COOH, O–H": "O–H 의 수소", "H: C–OH": "–OH 의 수소", "H: C–H": "C–H 의 수소", "C: C": "탄소"}
ALT = {"pvdf": "PVDF fragment", "paa_h": "PAA fragment with three –COOH groups", "cell": "cellulose fragment of two glucose rings", "paa_m": "PAA fragment with one –COO⁻ group and a net charge of −1"}
stop, nb, with_ = B.stop, B.nb, B.with_
num = lambda x: ("+" if round(x) > 0 else "−" if round(x) < 0 else "") + str(abs(round(x)))
spread = lambda r, n: ONE if n < Q.SHAPES else "모양을 바꿔도 같다" if round(r[0]) == round(r[1]) else "모양에 따라 " + nb(span(r))      # n = 본 모양의 수
ONE = "모양 하나에서만 본 예"
span = lambda r: num(r[0]) if round(r[0]) == round(r[1]) else f"{num(r[0])} … {num(r[1])}"


def ready(r):
    """판독이 페이지를 지을 만큼 모였고 적힌 말이 값과 맞는가."""
    if set(r["토막"]) != set(NAME) or set(r["표"]) != set(NAME):
        stop(f"토막이 다 모이지 않았다: 없는 것 {sorted(set(NAME) - set(r['표']))}")
    w, why = Z.order({"main": r["표"], "iso": r["표_0.002"], "hybrid": r["표_혼성"]}, *Z.ASK, r["G 가 똑같은 다른 구조"])
    if (w, why) != (r["순서"]["말"], r["순서"]["까닭"]):
        stop(f"적힌 순서가 값과 안 맞는다: {r['순서']} ↔ {w} {why}")
    far = [[list(x) for x in v] for v in Z.wide(r["표"], Z.ASK)]
    if far != [r["벌어진_것"], r["크게_달라지는_자리"]]:
        stop(f"적힌 배좌 사이의 폭이 값과 안 맞는다: {far}")
    if Z.lone(r["표"]) != r["한_배좌에서만_본_자리"]:
        stop("적힌 '한 배좌에서만 본 자리' 가 값과 안 맞는다")
    if any(d["배좌"][g]["창_안"] == r["표"][g]["창_밖의_대표"] or sum(x["창_안"] for x in d["배좌"].values()) != r["표"][g]["배좌"] for g, d in r["토막"].items()):
        stop("센 배좌의 수가 목록과 안 맞는다")
    if far[0]:
        stop(f"배좌 사이가 {Z.WIDE:g} kcal/mol 보다 벌어졌다 — 멈추고 사용자에게 묻는 때다: {far[0]}")
    if w == "값이 다 있지 않다":
        stop("견줄 두 자리의 값이 다 있지 않다")
    if w == Z.ASKS:
        stop(f"등록에 이 답의 문장이 없다 ({' · '.join(why)}) — 사용자에게 묻는다")
    if w not in (Z.NONE, "paa_h 쪽이 더 음이다"):
        stop(f"모르는 말이다: {w}")
    return w == "paa_h 쪽이 더 음이다", why


def end(r, g, k):
    """토막의 대표 배좌에서 가장 음인 (양인) 곳 → (자리 이름, 값, 배좌 사이, 본 모양의 수, 그 자리가 보인 모양의 수)."""
    c, i = r["표"][g][k], 0 if k == "V_s,min" else 1
    at = [s for s, v in r["배좌"][g]["자리"].items() if v[i] is not None and abs(v[i] - c["값"]) < 0.005]
    if len(at) != 1 or at[0] not in SITE:
        stop(f"{g}: 가장 {'음' if not i else '양'}인 곳의 자리를 모르겠다 {at}")
    return SITE[at[0]], c["값"], c["배좌_사이"], r["표"][g]["배좌"], r["표"][g]["자리"][at[0]][("낮은", "높은")[i]]["보인_배좌"]


def picture(folder, n, alt):
    b = open(os.path.join(folder, n + ".png"), "rb").read(); w, h = struct.unpack(">II", b[16:24])
    return f'<img alt="{alt}" width="{w}" height="{h}" src="data:image/png;base64,{base64.b64encode(b).decode()}">'


def style(day):
    css = B.style(day)
    return css.replace("</style>", """.esp { background: #ffffff; display: grid; grid-template-columns: repeat(3, 1fr); gap: 4px 12px; padding: 14px 10px 10px; border-radius: 8px; color: #1f2937; }
.esp.one { grid-template-columns: minmax(0, 28rem); justify-content: center; }
.esp.one div:not(.bar) { width: min(100%, 15rem); justify-self: center; }
.esp div { margin: 0; min-width: 0; text-align: center; font-weight: 650; }
.esp img { display: block; width: 100%; height: auto; margin-top: .2rem; }
.esp .bar { grid-column: 1 / -1; justify-self: center; width: min(100%, 28rem); }
@media (max-width: 600px) { .esp { grid-template-columns: 1fr; gap: 14px; } .esp div:not(.bar) { width: min(100%, 17rem); justify-self: center; } }
</style>""")


WORDS = """<h2 id="words">먼저 알아 둘 말</h2>
<dl class="words">
<dt>정전 퍼텐셜</dt><dd>분자 곁의 한 점에 +1 전하를 놓았을 때 그 전하가 느끼는 에너지. 음수면 양전하의 에너지가 낮아지는 곳이고, 양수면 음전하의 에너지가 낮아지는 곳이다. 영어로 줄여 ESP 라고 한다.</dd>
<dt>겉면</dt><dd>전자 밀도가 0.001 e/bohr³ 인 면. 분자가 차지하는 부피를 이 면까지로 보는 것이 관례다 <a class="ref" href="#ref-1">[1]</a>.</dd>
<dt>토막</dt><dd>고분자 사슬을 짧게 자른 것. 긴 사슬은 통째로 계산할 수 없어서 대신 쓴다.</dd>
<dt>모양</dt><dd>같은 토막이라도 사슬을 돌리면 생기는 여러 꼴. 겉면의 값은 모양에 따라 조금씩 다르다.</dd>
<dt>kcal/mol</dt><dd>에너지의 단위. 23 kcal/mol 이 1 eV 다.</dd>
</dl>"""


def body(r, date, day, pics):
    try:
        Z.drawn(pics, r)                                                  # 이 판독으로 그린 그림이고, 그린 뒤에 안 바뀌었나
    except Q.Refuse as x:
        stop(str(x))
    yes, why = ready(r); T = r["표"]; many = {g: x["배좌"] for g, x in T.items()}
    lo, hi = {g: end(r, g, "V_s,min") for g in NAME}, {g: end(r, g, "V_s,max") for g in NAME}
    A, F = (T[g]["자리"].get(s, {}).get("낮은") or {"값": None, "배좌_사이": None, "보인_배좌": 0} for g, s in Z.ASK)      # PAA 의 C=O 쪽 · PVDF 의 F 쪽
    star = {g: "*" * Z.flagged(r, g) for g in NAME}; mark = "\n<p>* 더 낮은 꼴 (더 안정한 모양) 이 남아 있을 수 있다.</p>"; val = lambda c: "극값 없음" if c["값"] is None else num(c["값"])      # noqa: E731
    WHO = {"pvdf": ("PVDF 의 F 쪽", F), "paa_h": ("PAA 의 C=O 쪽", A)}; seen_ = [(n, c["값"], star[g]) for g, (n, c) in WHO.items() if c["값"] is not None]; blind = [n for n, c in WHO.values() if c["값"] is None]
    both = ("견주는 두 자리의 값은 " if not blind else "") + ", ".join(f"{n}{'이' if not blind else '은'} {num(v)}{k} kcal/mol" for n, v, k in seen_) + (" 이다" if seen_ else "") + (". " if seen_ and blind else "") + (f"{'과 '.join(blind)}에서는 가장 안정한 모양의 겉면에 극값이 없다" if blind else "")
    more = [f"{NAME[g]} 에서 가장 음인 곳은 견주는 자리가 아니라 {lo[g][0]} 쪽 ({num(lo[g][1])}) 이다." for g, (_, c) in WHO.items() if c["값"] is None or lo[g][1] < c["값"]]
    big = "PAA –COOH 의 C=O 쪽 겉면이 PVDF 의 F 쪽보다 더 음이다."
    REASON = {"배좌의 범위가 겹친다": "토막의 모양을 바꾸면 두 값의 범위가 겹친다", "차가 5 kcal/mol 을 넘지 않는다": f"차이가 {abs(A['값'] - F['값']):.0f} kcal/mol 로, 말하기로 한 문턱 5 kcal/mol 을 넘지 않는다" if not blind and abs(A["값"] - F["값"]) < 4.5 else "차이가 말하기로 한 문턱 5 kcal/mol 을 넘지 않는다",
              Z.SAMEG: "자유 에너지가 똑같은 다른 모양이 있는데 확인은 고른 모양으로만 해서, 어느 것을 골라도 같은 답인지 볼 수 없다", Z.NOSPOT: "가장 안정한 모양에 그 자리의 극값이 없어서 견줄 값이 없다" if blind else "조건을 바꾼 계산에서 그 자리의 극값을 찾지 못했다",
              "등치면 0.002 에서 순서가 다르다": "겉면을 조금 안쪽으로 잡으면 차례가 바뀐다", "혼성 범함수의 밀도에서 순서가 다르다": "더 비싼 방법으로 다시 셈하면 차례가 바뀐다"}
    alone = [WHO[g][0] for g, _ in Z.ASK if WHO[g][1]["보인_배좌"] < Q.SHAPES]
    REASON[Z.LONE] = f"{alone[0]}과 {alone[1]}을 저마다 모양 둘 이상에서 보지 못해서, 모양을 바꿔도 그런지 알 수 없다" if len(alone) > 1 else f"{''.join(alone)}을 모양 둘 이상에서 보지 못해서, 모양을 바꿔도 그런지 알 수 없다"
    if set(why) - set(REASON):
        stop(f"모르는 까닭이다: {why}")
    no = "둘 가운데 어느 쪽이 더 음인지는 이 계산으로 가르지 못한다. " + " ".join(REASON[w] + "." for w in why)
    iso, hyb = ([(r[k][g]["자리"].get(s, {}).get("낮은") or {"값": None}) for g, s in Z.ASK] for k in ("표_0.002", "표_혼성")); rng = lambda c: "—" if c["배좌_사이"] is None else span(c["배좌_사이"])      # noqa: E731
    rows = [("모양 둘 이상에서 보았다", f"{A['보인_배좌']} 개", f"{F['보인_배좌']} 개", Z.LONE, True), ("모양을 바꿔도 두 범위가 겹치지 않는다", rng(A), rng(F), "배좌의 범위가 겹친다", not alone and not blind), ("차이가 5 kcal/mol 보다 크다", val(A), val(F), "차가 5 kcal/mol 을 넘지 않는다", not blind),
            *[(w, val(c[0]), val(c[1]), k, None if any(x["값"] is None for x in c) else not blind) for w, c, k in (("겉면을 0.002 e/bohr³ 로 바꿔도 차례가 같다", iso, "등치면 0.002 에서 순서가 다르다"), ("더 비싼 방법의 전자 밀도로도 차례가 같다", hyb, "혼성 범함수의 밀도에서 순서가 다르다"))]]
    off = '<span class="off">막힘</span>'      # 끝 칸 = 시험할 수 있었나 (None = 그 표에 극값이 없어 막혔다)
    tests = "\n".join(f'<tr><th scope="row">{a}</th><td data-k="PAA 의 C=O 쪽" class="num">{b}</td><td data-k="PVDF 의 F 쪽" class="num">{c}</td><td data-k="넘었나">{off if k in why or can is None else "넘음" if can else "—"}</td></tr>' for a, b, c, k, can in rows)
    ends = "\n".join(f'<tr><th scope="row">{NAME[g]}{star[g]}</th>' + "".join(f'<td data-k="{h}">{s} 쪽 {nb(num(v))}<br><small>{spread(q, n)}{"" if m >= Q.SHAPES or n < Q.SHAPES else ". 이 자리는 " + ONE + "다"}</small></td>' for h, (s, v, q, n, m) in (("가장 음인 곳", lo[g]), ("가장 양인 곳", hi[g]))) + "</tr>" for g in ("pvdf", "paa_h", "cell"))
    every = "\n".join(f'<tr><th scope="row">{NAME[g]}{star[g]} — {SITE[s]}</th><td data-k="대표 모양" class="num">{"그 모양에는 없다" if c["값"] is None else num(c["값"])}</td><td data-k="모양에 따라" class="num">{span(c["배좌_사이"]) if c["보인_배좌"] >= Q.SHAPES else "하나에서만 " + span(c["배좌_사이"]) if c["값"] is None else "하나에서만 보였다" if c["배좌_사이"][0] == c["배좌_사이"][1] else "둘 이상에서 보지 못했다"}</td></tr>'
                      for g in NAME for s in sorted(T[g]["자리"], key=list(SITE).index) for k, c in T[g]["자리"][s].items() if (k == "낮은") == (s[0] in "OF"))
    bone = r["배좌"]["pvdf"]["등뼈"]; seen = sorted({v["등뼈"] for v in r["배좌"].values() if v["토막"] == "pvdf"})
    shape = f"PVDF 는 결정에서 사슬이 꺾인 α 꼴 (TGTG′) 과 곧게 편 β 꼴 (TTTT) 이 있다. 찾아본 모양 가운데 자유 에너지가 가장 낮은 것은 {bone} 다" + (f". 함께 본 모양은 {', '.join(s for s in seen if s != bone)} 다." if len(seen) > 1 else ".")
    loose = "" if not r["크게_달라지는_자리"] else f"<p>모양에 따라 {Z.WIDE:g} kcal/mol 넘게 달라지는 자리가 있다. {', '.join(NAME[g] + ' 에서 ' + SITE[s] for g, s, _ in r['크게_달라지는_자리'])}. 이 자리의 값은 한 숫자로 옮기지 말고 범위로 적어야 한다.</p>\n"
    m, mm = lo["paa_m"], hi["paa_m"]
    ion = ("이 등치면에서는 어디나 퍼텐셜이 음이다." if mm[1] < 0 else "이 등치면에는 음과 양의 퍼텐셜이 모두 나타난다.") + f" 가장 음인 곳은 {m[0]} 쪽으로 {num(m[1])}{star['paa_m']} kcal/mol 이다. 토막 전체의 전하가 −1 이라 겉면 어디서나 값이 내려간다. 그래서 전하가 없는 위의 셋과는 눈금도 값도 견주지 않는다."
    away = [NAME[g] for g in ("pvdf", "paa_h", "cell") if T[g]["창_밖의_대표"]]; aside = f" {', '.join(away)} 에서는 앞의 값을 낸 모양의 전자 에너지가 가장 낮은 모양보다 0.10 eV 넘게 높아서, 모양의 수에는 넣지 않았다." if away else ""
    one_ = lambda n, c, g: f"{n}은 {num(c['값'])}{star[g]} ({spread(c['배좌_사이'], c['보인_배좌'])})"      # noqa: E731
    say2 = (one_("PVDF 의 F 쪽", F, "pvdf") + ", " + one_("PAA –COOH 의 C=O 쪽", A, "paa_h") + " kcal/mol 이다") if not blind else both
    an = " An asterisk marks a fragment for which a lower-energy shape may remain." if any(star[g] for g in ("pvdf", "paa_h", "cell")) else ""
    pair_star = mark if star["pvdf"] or star["paa_h"] else ""
    return f"""<body>
<main>

<h1>Zn 분리막 바인더 계산 {day}일차 — 바인더 겉면의 정전 퍼텐셜 지도</h1>
<p class="byline"><time datetime="{date}">{date}</time> · Zn–I₂ 전지 · MOF-808 분리막의 바인더 PVDF 와 PAA 비교</p>

<section class="summary" aria-label="요약">
<p><strong>한 것.</strong> PVDF, PAA, 셀룰로스 토막의 겉면에서 전기적으로 어디가 음이고 어디가 양인지 계산해 색으로 칠했다. 셋 다 겉면을 똑같이 정하고 색 눈금도 하나로 맞췄다.</p>
<p><strong>나온 것.</strong> {both}. {big if yes else no}{' ' + ' '.join(more) if more else ''} 이 등치면에서 본 정전 퍼텐셜의 분포다. 실제 결합이나 이온이 다가가는 차례는 이 지도만으로 알 수 없다.{' (* 더 낮은 꼴, 곧 더 안정한 모양이 남아 있을 수 있다.)' if pair_star else ''}</p>
<p><strong>아직 모르는 것.</strong> 분리막 안에서 사슬이 실제로 어떤 모양으로 놓이는지. 물과 이온에 둘러싸였을 때 이 성격이 얼마나 가려지는지.</p>
<p><strong>다음에 할 것.</strong> @@NEXT@@</p>
</section>

{WORDS}

<h2 id="why">왜 이 지도를 보나</h2>
<p>Zn²⁺ 같은 양이온의 에너지는 겉면의 음인 곳에서, I⁻ 와 I₃⁻ 같은 음이온의 에너지는 양인 곳에서 낮아진다. 지도는 바인더의 어느 자리가 음이고 어느 자리가 양인지를 보여 준다.</p>
<p>이것만으로 이온이 붙는지는 알 수 없다. 이온이 붙으려면 두르고 있던 물을 내놓아야 하고, 다가온 이온은 바인더의 전자까지 끌어당긴다. 그 몫은 이 지도에 없다. 물과 자리를 바꾸는 에너지는 3단계의 교환 에너지로 보고, 여기서는 자리만 본다.</p>

<h2 id="maps">전하가 없는 세 토막</h2>
<figure>
<div class="esp">
{chr(10).join(f'<div>{Z.EN[g]}{star[g]}{picture(pics, g, f"Electrostatic potential map of a {ALT[g]}, front above and back below.")}</div>' for g in ("pvdf", "paa_h", "cell"))}
<div class="bar">{picture(pics, "bar_0", "Color scale from −50 (red) to +50 kcal/mol (blue).")}</div>
</div>
<figcaption>Figure 1. Electrostatic potential on the 0.001 e/bohr³ electron density surface of three neutral fragments, front above and back below. Red is negative and blue is positive. Dots mark the most negative and the most positive point. All share one size scale and one color scale.{an}</figcaption>
</figure>
<table class="values">
<thead><tr><th scope="col">토막</th><th scope="col">가장 음인 곳</th><th scope="col">가장 양인 곳</th></tr></thead>
<tbody>
{ends}
</tbody>
</table>{mark if any(star[g] for g in ("pvdf", "paa_h", "cell")) else ''}
<p>단위는 kcal/mol 이다. 앞의 값은 찾아본 모양 가운데 자유 에너지가 가장 낮은 것의 값이고, 아래의 작은 글은 물속에서 비슷하게 안정한 모양들의 범위다. 모양은 PVDF {many['pvdf']} 개, PAA {many['paa_h']} 개, 셀룰로스 {many['cell']} 개를 보았다.{aside}</p>
<p>{shape}</p>

<h2 id="pair">PAA 와 PVDF 를 견주면</h2>
<p>같은 겉면, 같은 눈금에서 {say2}. 어느 쪽이 더 음이라고 쓰려면 아래 다섯을 다 넘어야 한다. 이 규칙은 계산하기 전에 정했다.</p>
<table class="values">
<thead><tr><th scope="col">미리 정한 조건</th><th scope="col">PAA 의 C=O 쪽</th><th scope="col">PVDF 의 F 쪽</th><th scope="col">넘었나</th></tr></thead>
<tbody>
{tests}
</tbody>
</table>
{pair_star}
<p>{'다섯을 다 넘었다. ' + big if yes else no + ' 두 값이 같다는 뜻은 아니다.'}</p>

<h2 id="ion">음전하를 띤 –COO⁻</h2>
<figure>
<div class="esp one">
<div>{Z.EN['paa_m']}{star['paa_m']}{picture(pics, "paa_m", f"Electrostatic potential map of a {ALT['paa_m']}, front above and back below.")}</div>
<div class="bar">{picture(pics, "bar_-1", "Color scale of this map, wider than the scale of Figure 1.")}</div>
</div>
<figcaption>Figure 2. The same map (0.001 e/bohr³ surface) for PAA with one –COO⁻ group and a net charge of −1. Dots mark {'the most and the least negative point' if mm[1] < 0 else 'the most negative and the most positive point'}. The color scale is wider than in Figure 1, so colors cannot be compared between the two figures.{' An asterisk marks a fragment for which a lower-energy shape may remain.' if star['paa_m'] else ''}</figcaption>
</figure>
<p>{ion}</p>{mark if star['paa_m'] else ''}

<h2 id="limits">이 지도가 말하지 않는 것</h2>
<ul>
<li>붙는 세기가 아니다. 더 음인 곳에 Zn²⁺ 가 더 세게 붙는다고 읽을 수 없다.</li>
<li>물속의 퍼텐셜이 아니다. 구조는 물속에서 이완했지만 지도는 물을 뺀 전자 밀도로 그렸다.</li>
<li>PVDF 가 이온과 상관없는 비극성 물질이라는 뜻이 아니다. PVDF 의 겉면에도 {num(lo['pvdf'][1])} 에서 {num(hi['pvdf'][1])} kcal/mol 까지의 값이 함께 있다. 그렇다고 PVDF 를 입힌 막이 음전하를 띤다는 뜻도 아니다. 여기서 계산한 PVDF 토막에는 알짜 전하가 없다.</li>
<li>사슬 여럿이 모여 만드는 면과 MOF-808 의 지도는 계산하지 않았다.</li>
</ul>
<p>바인더 셋의 지도를 그린 앞선 논문은 전하가 서로 다른 바인더를 저마다 다른 눈금으로 칠했다 <a class="ref" href="#ref-3">[3]</a>. 그러면 같은 색이 다른 값이 되고, 값의 차례도 전하의 차례를 따라간다. 여기서는 전하가 같은 것끼리만 한 눈금에 놓았다.</p>

<h2 id="status">지금 어디까지 왔나</h2>
<table class="steps">
<thead><tr><th scope="col">단계</th><th scope="col">하는 계산</th><th scope="col">나온 것과 남은 것</th><th scope="col">지금</th></tr></thead>
<tbody>
<tr><th scope="row">0 단계</th><td>물만 두른 Zn²⁺</td><td class="until">미리 정한 기준 넷을 다 통과했다</td><td class="state ready">끝</td></tr>
<tr><th scope="row">1 단계</th><td>작은 카복실산 이온 둘을 문헌과 실험에 맞대기</td><td class="until">–COO⁻ 가 실험보다 0.38 eV 세게 붙는 것으로 나왔다</td><td class="state ready">끝</td></tr>
<tr><th scope="row">2 단계</th><td>PAA 토막을 얼마나 길게 잡을지 정하기</td><td class="until">반복 단위 셋으로 정했다</td><td class="state ready">끝</td></tr>
<tr><th scope="row">3 단계</th><td><strong>교환 에너지.</strong> PAA, PVDF, 셀룰로스</td><td class="until">@@S3@@</td><td class="state">@@T3@@</td></tr>
<tr><th scope="row">4 단계</th><td><strong>단계별 탈용매화 에너지.</strong> 물만 있을 때와 –COO⁻ 가 붙었을 때</td><td class="until">@@S4@@</td><td class="state">@@T4@@</td></tr>
<tr><th scope="row">5 단계</th><td><strong>ESP 지도</strong></td><td class="until">오늘 나왔다</td><td class="state ready">오늘</td></tr>
<tr><th scope="row">6 단계</th><td><strong>요오드종 결합 에너지.</strong> I₂ 와 I₃⁻</td><td class="until">@@S6@@</td><td class="state">@@T6@@</td></tr>
</tbody>
</table>

<h2 id="data">함께 보내는 자료</h2>
<!-- zn_pack -->
<!-- /zn_pack -->
<ul>
<li><strong>표 네 장 (CSV)</strong> — 자리마다의 값과 범위, 모양마다의 값, 두 자리를 견준 조건 다섯, 구조 목록. 엑셀이나 Origin 에서 열린다.</li>
<li><strong>구조 (CIF, XYZ)</strong> — 지도를 그린 네 토막. CIF 는 VESTA 에서 바로 열린다. 결정이 아니라 분자를 상자에 담은 것이라 격자 상수에는 뜻이 없다.</li>
<li><strong>그림과 cube</strong> — 원고에 쓸 300 dpi 그림 두 장과, 지도를 다른 눈금이나 다른 각도로 다시 그릴 때 쓰는 cube 파일은 용량이 커서 따로 보낸다.</li>
</ul>

<h2 id="method">계산 방법</h2>
<p>구조는 앞 단계에서 물속 (ORCA 6.1.1, r2SCAN-3c, SMD) 에서 이완한 것이다. 그 구조를 그대로 두고 물을 뺀 r2SCAN/def2-mTZVPP 전자 밀도를 PySCF 2.15.1 로 구해 겉면에서 퍼텐셜을 셈했다 <a class="ref" href="#ref-2">[2]</a>. 더 비싼 방법은 ωB97X-D4/def2-TZVPP 의 전자 밀도다. 모양은 물속 전자 에너지가 가장 낮은 것에서 0.10 eV 안에 든 것을 모두 보았고, 앞에 적은 값은 자유 에너지가 가장 낮은 모양의 것이다. 두 값을 견주는 말은 이 토막과 찾아본 모양의 범위에서만 한 것이다. PAA 는 곁가지가 놓이는 배열 둘을 합쳐 보았다. PAA 토막은 헵탄-2,4,6-트라이카복실산, PVDF 토막은 2,2,4,4,6,6-헥사플루오로헵탄, 셀룰로스 토막은 메틸 4-O-메틸-β-셀로비오사이드다.</p>
<details>
<summary>자리마다의 값 모두 보기</summary>
<p>산소와 F 는 그 자리에서 가장 낮은 값, 수소와 탄소는 가장 높은 값이다. 단위는 kcal/mol 이다.{' 모양 하나에서만 보인 자리의 값은 예로만 싣는다.' if r['한_배좌에서만_본_자리'] else ''}</p>
<table class="values">
<thead><tr><th scope="col">토막과 자리</th><th scope="col">대표 모양</th><th scope="col">모양에 따라</th></tr></thead>
<tbody>
{every}
</tbody>
</table>
{loose}</details>

<h2 id="refs">참고 문헌</h2>
<ol class="refs">
<li id="ref-1"><a href="https://doi.org/10.1021/ja00260a006"><em>J. Am. Chem. Soc.</em>, 109, 7968 (1987)</a> — 분자의 겉면을 0.001 e/bohr³ 로 잡는 까닭</li>
<li id="ref-2"><a href="https://doi.org/10.1002/wcms.1326"><em>WIREs Comput. Mol. Sci.</em>, 7, e1326 (2017)</a> — 겉면의 정전 퍼텐셜을 읽는 법과 한계를 정리한 글</li>
<li id="ref-3"><a href="https://doi.org/10.1002/cssc.71068"><em>ChemSusChem</em>, 19, e71068 (2026)</a> — 전하가 다른 바인더 셋의 지도</li>
</ol>

</main>
</body>
</html>
"""


def build(reading, out, date, day, where, pics):
    try:
        r = Q.accept(reading, Z.KIND)                                      # 개정 10 의 확정 기록만
    except Q.Refuse as x:
        stop(str(x))
    W = json.load(open(where, encoding="utf-8"))
    t = style(day) + body(r, date, day, pics)
    for k in ("NEXT", "S3", "T3", "S4", "T4", "S6", "T6"):
        if not W.get(k):
            stop(f"단계 표의 글이 비었다: {k}")
        if k[0] == "T" and W[k] == "끝":
            t = t.replace(f'<td class="state">@@{k}@@', f'<td class="state ready">@@{k}@@')
        t = t.replace(f"@@{k}@@", html.escape(W[k]))
    if re.search(r"@@|\bNone\b|\bnan\b", re.sub(r"base64,[A-Za-z0-9+/=]+", "", t)):
        stop("빈자리가 남았다")
    if os.path.exists(out):
        stop(f"이미 있다: {out}")
    open(out, "w", encoding="utf-8").write(t)
    print(f"✅ {out} · {len(t) / 1e6:.1f} MB · {r['순서']['말']}")


def selftest():
    import shutil, subprocess, tempfile
    n = [0, 0]

    def ok(c, m):
        n[0 if c else 1] += 1; print(("  ✓ " if c else "  ⛔ ") + m)
    tmp = tempfile.mkdtemp(prefix="esp_page_"); w, pics = os.path.join(tmp, "w.json"), os.path.join(tmp, "maps")
    json.dump({k: "—" for k in ("NEXT", "S3", "T3", "S4", "T4", "S6", "T6")}, open(w, "w"))
    def page(change=None, seal=True, pic=None, **k):
        f, o = os.path.join(tmp, "r.json"), os.path.join(tmp, "p.html"); d = Z.toy_closed(change, **k); json.dump(d if seal else {a_: b_ for a_, b_ in d.items() if a_ != "확정"}, open(f, "w", encoding="utf-8"), ensure_ascii=False)
        shutil.rmtree(pics, ignore_errors=True); Z.toy_maps(pics, d); pic and pic(pics)
        if os.path.exists(o): os.remove(o)
        p = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), f, o, "2026-01-01", "--day", "8", "--where", w, "--maps", pics], capture_output=True, text=True)
        t = open(o, encoding="utf-8").read() if os.path.exists(o) else ""
        return p.returncode, re.sub(r"\s+", " ", re.sub("<[^>]+>", "", re.sub("<br>", " ", t[t.index("<body"):] if t else ""))), p.stderr + p.stdout, t
    BAD = ("붙잡", "끌어당기는 힘이 더", "더 강하", "우수", "가장 좋은", "친수", "None", "nan", "@@")
    YES, NO = "PAA –COOH 의 C=O 쪽 겉면이 PVDF 의 F 쪽보다 더 음이다.", "둘 가운데 어느 쪽이 더 음인지는 이 계산으로 가르지 못한다."
    for name, k, must, no in (
            ("넷을 다 넘음", {}, [YES, "아래 다섯을 다 넘어야", "다섯을 다 넘었다.", "모양 둘 이상에서 보았다3 개3 개넘음", "PVDF 의 F 쪽은 −21 (모양에 따라 −28 … −17), PAA –COOH 의 C=O 쪽은 −35 (모양에 따라 −38 … −33) kcal/mol 이다", "견주는 두 자리의 값은 PVDF 의 F 쪽이 −21 kcal/mol, PAA 의 C=O 쪽이 −35 kcal/mol 이다. PAA –COOH", "실제 결합이나 이온이 다가가는 차례는 이 지도만으로 알 수 없다.", "on the 0.001 e/bohr³ electron density surface of three neutral", "The same map (0.001 e/bohr³ surface) for PAA with one –COO⁻ group and a net charge of −1. Dots mark the most and the least negative point.", "PVDFF 쪽 −21 모양에 따라 −28 … −17", "0.002 e/bohr³ 로 바꿔도 차례가 같다−38−24넘음", "전자 밀도로도 차례가 같다−36−23넘음", "자유 에너지가 가장 낮은 것은 TGTG′ 다. 함께 본 모양은 TTTT 다.", "이 등치면에서는 어디나 퍼텐셜이 음이다. 가장 음인 곳은 –COO⁻ 의 산소 쪽으로 −160 kcal/mol 이다."], [NO, "막힘", "거의 다 음", "예로만", "하나에서만", "*", "asterisk", "견주는 자리가 아니라", "가장 음인 값은", "끌린다", "창 밖"]),
            ("다른 자리가 더 음임", dict(hydroxyl=(-42, -43, -41)), [YES, "견주는 두 자리의 값은 PVDF 의 F 쪽이 −21 kcal/mol, PAA 의 C=O 쪽이 −35 kcal/mol 이다.", "–COOH 꼴의 PAA 에서 가장 음인 곳은 견주는 자리가 아니라 O–H 의 산소 쪽 (−42) 이다."], ["가장 음인 값은"]),
            ("표지", dict(mark=("pvdf", "paa3rr_m")), [YES, "PVDF*F 쪽 −21", "PVDF 의 F 쪽이 −21* kcal/mol, PAA 의 C=O 쪽이 −35 kcal/mol", "PVDF 의 F 쪽은 −21* (모양에 따라", "–COO⁻ 의 산소 쪽으로 −160* kcal/mol", "* 더 낮은 꼴 (더 안정한 모양) 이 남아 있을 수 있다.", "(* 더 낮은 꼴, 곧 더 안정한 모양이 남아 있을 수 있다.)", "An asterisk marks a fragment for which a lower-energy shape may remain."], ["PAA*F", "셀룰로스*"]),
            ("같은 자유 에너지", dict(same=("paa_h",)), [NO, "자유 에너지가 똑같은 다른 모양이 있는데 확인은 고른 모양으로만 해서", "두 값이 같다는 뜻은 아니다."], [YES]),
            ("대표가 창 밖", dict(high=("pvdf",)), [YES, "PVDF 2 개", "PVDF 에서는 앞의 값을 낸 모양의 전자 에너지가 가장 낮은 모양보다 0.10 eV 넘게 높아서, 모양의 수에는 넣지 않았다."], []),
            ("창 안에 하나뿐", dict(high=("paa_h", "paa_h__A2")), [NO, "PAA 의 C=O 쪽을 모양 둘 이상에서 보지 못해서", "보았다1 개3 개막힘"], [YES]),
            ("확인에 극값이 없음", dict(blank=(("iso", "pvdf"),)), [NO, "조건을 바꾼 계산에서 그 자리의 극값을 찾지 못했다.", "0.002 e/bohr³ 로 바꿔도 차례가 같다−38극값 없음막힘", "전자 밀도로도 차례가 같다−36−23넘음"], [YES]),
            ("대표에 극값이 없음", dict(blank=(("main", "paa_h"),), hydroxyl=(-42, -43, -41)), [NO, "–COOH 꼴의 PAA 에서 가장 음인 곳은 견주는 자리가 아니라 O–H 의 산소 쪽 (−42) 이다.", "보았다0 개3 개막힘", "두 범위가 겹치지 않는다—−28 … −17—", "0.002 e/bohr³ 로 바꿔도 차례가 같다−38−24—", "PVDF 의 F 쪽은 −21 kcal/mol 이다. PAA 의 C=O 쪽에서는 가장 안정한 모양의 겉면에 극값이 없다.", "가장 안정한 모양에 그 자리의 극값이 없어서 견줄 값이 없다.", "PAA 의 C=O 쪽을 모양 둘 이상에서 보지 못해서"], [YES, "None"]),
            ("범위가 겹침", dict(f=(-21, -34, -17)), [NO, "토막의 모양을 바꾸면 두 값의 범위가 겹친다."], [YES, "다섯을 다 넘었다"]),
            ("차가 작음", dict(f=(-31, -32, -30), a=(-35, -36, -34)), [NO, "차이가 4 kcal/mol 로, 말하기로 한 문턱 5 kcal/mol 을 넘지 않는다."], [YES, "겹친다"]),
            ("차가 문턱에 바짝", dict(f=(-30.2, -31, -30), a=(-35.1, -36, -34)), [NO, "차이가 말하기로 한 문턱 5 kcal/mol 을 넘지 않는다."], [YES, "차이가 5 kcal/mol 로"]),
            ("다른 겉면이 막음", dict(iso=(-24, -26)), [NO, "겉면을 조금 안쪽으로 잡으면 차례가 바뀐다."], [YES]),
            ("다른 방법이 막음", dict(hybrid=(-22, -23)), [NO, "더 비싼 방법으로 다시 셈하면 차례가 바뀐다."], [YES]),
            ("양인 곳이 있는 –COO⁻", dict(ion_top=3.0), ["이 등치면에는 음과 양의 퍼텐셜이 모두 나타난다.", "Dots mark the most negative and the most positive point. The color scale is wider"], ["어디나 퍼텐셜이 음", "least negative"]),
            ("모양이 하나뿐", dict(f=(-21, -21, -21), alone=True), [NO, "PVDF 의 F 쪽을 모양 둘 이상에서 보지 못해서, 모양을 바꿔도 그런지 알 수 없다.", "모양 둘 이상에서 보았다3 개1 개막힘", "두 범위가 겹치지 않는다−38 … −33−21—", "차이가 5 kcal/mol 보다 크다−35−21넘음", "자유 에너지가 가장 낮은 것은 TGTG′ 다.", "PVDF 1 개", "PVDFF 쪽 −21 모양 하나에서만 본 예C–H 의 수소 쪽 +31 모양 하나에서만 본 예", "PVDF 의 F 쪽은 −21 (모양 하나에서만 본 예), PAA", "PVDF — F−21하나에서만 보였다", "값은 예로만 싣는다"], [YES, "함께 본 모양", "넘게 달라지는", "모양을 바꿔도 같다"]),
            ("모양은 셋인데 한 자리가 하나에서만", dict(once=[("paa_h", "O: COOH, C=O")]), [NO, "PAA 의 C=O 쪽을 모양 둘 이상에서 보지 못해서", "모양 둘 이상에서 보았다1 개3 개막힘", "–COOH 꼴의 PAAC=O 의 산소 쪽 −35 모양에 따라 −38 … −33. 이 자리는 모양 하나에서만 본 예다", "PAA –COOH 의 C=O 쪽은 −35 (모양 하나에서만 본 예) kcal/mol"], [YES]),
            ("두 자리가 다 하나에서만", dict(alone=True, f=(-21, -21, -21), once=[("paa_h", "O: COOH, C=O")]), [NO, "PAA 의 C=O 쪽과 PVDF 의 F 쪽을 저마다 모양 둘 이상에서 보지 못해서", "보았다1 개1 개막힘"], [YES]),
            ("모양을 바꿔도 같음", dict(f=(-21, -21, -21)), [YES, "PVDF 의 F 쪽은 −21 (모양을 바꿔도 같다), PAA"], ["예로만", "하나에서만"]),
            ("견주지 않는 자리가 하나에서만", dict(once=[("cell", "O: C–OH")]), [YES, "셀룰로스— –OH 의 산소−42하나에서만 보였다".replace("스—", "스 —"), "값은 예로만 싣는다"], [NO]),
            ("견주지 않는 자리가 벌어짐", dict(hydroxyl=(-12, -33, -11)), [YES, "모양에 따라 20 kcal/mol 넘게 달라지는 자리가 있다. –COOH 꼴의 PAA 에서 O–H 의 산소. 이 자리의 값은 한 숫자로 옮기지 말고"], [])):
        rc, t, e, raw = page(**k); miss, extra = [m for m in must if m not in t], [m for m in [*no, *BAD] if m in t]
        ok(rc == 0 and not miss and not extra, f"갈래 — {name}" + ("" if rc == 0 and not miss and not extra else f" · 없는 말 {miss} · 있으면 안 되는 말 {extra} {e[-300:]}"))
        ok(raw.count("<img ") == 6 and raw.count("<tr") == raw.count("</tr>") and raw.count("<!-- zn_pack -->") == 1 and raw.count("<dt>") == 5 and raw.count("<figcaption>") == 2 and raw.count('class="off"') == len(re.findall(">막힘<", raw)), f"　　 {name}: 그림 여섯과 표가 온전하다")
    rc, _, e, _ = page(seal=False); ok(rc != 0 and "확정 기록이 아니다" in e, "⛔음성: 확정 기록이 아니면 짓지 않는다")
    rc, _, e, _ = page(alone=True, change=lambda d: d.update(한_배좌에서만_본_자리=[])); ok(rc != 0 and "값과 안 맞는다" in e, "⛔음성: 모양 하나에서만 본 자리를 빠뜨린 판독으로는 짓지 않는다")
    ok(page(iso=(-24, -26))[3].count(">막힘<") == 1 and page(f=(-31, -36, -30), a=(-35, -36, -30))[3].count(">막힘<") == 2, "막힌 조건만 표에 '막힘' 이다")
    rc, _, e, _ = page(a=(-15, -16, -14), iso=(-16, -24), hybrid=(-14, -23)); ok(rc != 0 and "등록에 이 답의 문장이 없다" in e and "pvdf 쪽이 더 음이다" in e, "⛔음성: PVDF 쪽이 더 음이라고 나오면 짓지 않고 묻는다")
    rc, _, e, _ = page(change=lambda d: d["표"]["pvdf"].update(창_밖의_대표=True)); r1 = rc != 0 and "목록과 안 맞는다" in e; rc, _, e, _ = page(change=lambda d: d["토막"]["cell"]["배좌"].pop("cell__A2")); ok(r1 and rc != 0 and "목록과 안 맞는다" in e, "⛔음성: 센 배좌의 수가 목록과 다르면 짓지 않는다")
    for name, f_, word in (("다른 판독으로 그린 그림", lambda p: Q.dump(os.path.join(p, "MAPS.json"), {**json.load(open(os.path.join(p, "MAPS.json"), encoding="utf-8")), "판독": "0" * 64}), "이 판독으로 그린 그림이 아니다"), ("그린 뒤에 바뀐 그림", lambda p: shutil.copy(os.path.join(p, "pvdf.png"), os.path.join(p, "cell.png")), "그린 뒤에 바뀌었거나"), ("기록이 없는 그림", lambda p: os.remove(os.path.join(p, "MAPS.json")), "이 판독으로 그린 그림이 아니다")):
        rc, _, e, raw = page(pic=f_); ok(rc != 0 and word in e and not raw, f"⛔음성: {name} → 짓지 않는다")
    rc, _, e, _ = page(f=(-21, -40, -17)); ok(rc != 0 and "묻는 때다" in e, "⛔음성: 배좌 사이가 20 을 넘으면 짓지 않는다")
    rc, _, e, _ = page(hydroxyl=(-12, -33, -11), change=lambda d: d.update(크게_달라지는_자리=[])); ok(rc != 0 and "폭이 값과 안 맞는다" in e, "⛔음성: 크게 달라지는 자리를 빠뜨린 판독으로는 짓지 않는다")
    rc, _, e, _ = page(change=lambda d: d["순서"].update(말=Z.NONE)); ok(rc != 0 and "값과 안 맞는다" in e, "⛔음성: 적힌 순서가 값과 다르면 짓지 않는다")
    rc, _, e, _ = page(change=lambda d: (d["표"].pop("cell"), d["토막"].pop("cell"))); ok(rc != 0 and "모이지 않았다" in e and "cell" in e, "⛔음성: 토막이 하나라도 빠지면 짓지 않는다")
    rc, _, e, _ = page(change=lambda d: d["배좌"]["pvdf"]["자리"].update({"H: 떨어짐": [-21.0, None]})); ok(rc != 0 and "자리를 모르겠다" in e, "⛔음성: 가장 음인 곳의 이름을 모르면 짓지 않는다")
    rc, _, e, _ = page(change=lambda d: d["배좌"]["pvdf"]["자리"].update({"F: 모름": d["배좌"]["pvdf"]["자리"].pop("F: C–F")})); ok(rc != 0 and "자리를 모르겠다" in e, "⛔음성: 처음 보는 자리 이름이면 짓지 않는다")
    ok(page()[1].count("O–H 의 산소") == 1 and "–COOH 꼴의 PAA — O–H 의 산소−12" in page()[1], "자리마다의 표: 산소와 F 는 낮은 값만, 수소와 탄소는 높은 값만 한 줄씩")
    json.dump({"NEXT": "a < b & c", "S3": "—", "T3": "끝", "S4": "—", "T4": "끝", "S6": "—", "T6": "하는 중"}, open(w, "w")); raw = page()[3]; ok("a &lt; b &amp; c" in raw and raw.count('<td class="state ready">끝<') == 5 and '<td class="state">하는 중<' in raw, "단계 표: 글은 그대로 글자로 넣고, 끝난 단계는 색을 달리 한다")
    b0 = open(os.path.join(tmp, "p.html"), "rb").read(); p_ = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), os.path.join(tmp, "r.json"), os.path.join(tmp, "p.html"), "2026-01-01", "--day", "8", "--where", w, "--maps", pics], capture_output=True, text=True); ok(p_.returncode != 0 and "이미 있다" in p_.stderr and open(os.path.join(tmp, "p.html"), "rb").read() == b0, "⛔음성: 있는 페이지를 덮어쓰지 않는다")
    json.dump({"NEXT": "x"}, open(w, "w")); rc, _, e, _ = page(); ok(rc != 0 and "비었다" in e, "⛔음성: 단계 표의 글이 비면 짓지 않는다")
    shutil.rmtree(tmp); print(f"  esp_page selftest: ⭕ {n[0]} · ⛔ {n[1]}")
    return 1 if n[1] else 0


def main():
    if "--selftest" in sys.argv:
        return selftest()
    ap = argparse.ArgumentParser(); ap.add_argument("reading"); ap.add_argument("out"); ap.add_argument("date"); ap.add_argument("--day", type=int, required=True); ap.add_argument("--where", required=True); ap.add_argument("--maps", required=True); a = ap.parse_args()
    build(a.reading, a.out, a.date, a.day, a.where, a.maps); return 0


if __name__ == "__main__":
    sys.exit(main())
