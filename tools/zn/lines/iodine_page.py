#!/usr/bin/env python3
"""iodine_page.py <6 단계 판독 JSON> <나갈 html> <날짜 YYYY-MM-DD> --day N --where <단계 표의 글 JSON> — I₂ 와 I₃⁻ 가 바인더에 붙는지 본 N 일차 페이지를 짓는다 (그림은 표식만 두고 zn_draw.py fill 이 채운다 · 구조는 order_page.py keep 이 남긴다).
iodine_page.py --selftest
글은 판정 (zn_iodine.py 의 word · pair · tri) 의 갈래마다 다 갖고 있고, 숫자는 전부 판독 JSON 에서 온다. 아직인 줄이나 손으로 볼 줄이 하나라도 있으면 짓지 않는다. 적힌 말은 여기서 한 번 더 셈해 맞대 본다.
⛔ 문장은 6 단계의 등록 (db/properties/zn_step6_iodine_prereg_2026_12_28.json 7 절) 이 허락한 것만 쓴다: 떨어진 것을 밀어냈다고 쓰지 않는다 · 막을 지나는 양과 수명을 이 값으로 말하지 않는다 · 사슬 둘의 줄로 순서를 말하지 않는다 · 용매 없는 문헌 값과 한 표에 놓지 않는다."""
import argparse, html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.join(HERE, "../../..")
sys.path.insert(0, os.path.join(HERE, ".."))
import zn_iodine as I  # noqa: E402

ION = {"i3": "I₃⁻", "i2": "I₂"}
NAME = {"pvdf": "PVDF", "paa3rr_h": "–COOH 꼴의 PAA", "paa3rr_m": "–COO⁻ 꼴의 PAA", "zn_paa3rr_m": "Zn²⁺ 가 붙은 PAA", "cell": "셀룰로스"}      # 모두 받침이 없는 소리로 끝난다 → 는 · 와 · 가
LAB = {"에너지": "에너지", "자유 에너지": "자유 에너지", "다른 방법": "더 비싼 방법", "Zn 반지름": '<span class="nb">Zn 반지름</span> <span class="nb">1.39 Å</span>', "–COO⁻ 보정": "–COO⁻ 를 0.38 eV 옮김"}
MAIN = (("pvdf", "paa3rr_h"), ("pvdf", "paa3rr_m"), ("pvdf", "zn_paa3rr_m"))      # 채정의 물음 — PVDF 를 PAA 로 바꾸면
ZN = ("paa3rr_m", "zn_paa3rr_m")
num = lambda x: ("+" if x > 0 else "−") + f"{abs(x):.2f}" if f"{abs(x):.2f}" != "0.00" else "0.00"
mag = lambda x: f"{abs(x):.2f}"
nb = lambda x: '<span class="nb">' + x + "</span>"
with_ = lambda s, j: s + ("" if "가" <= s[-1] <= "힣" else " ") + j               # 한글로 끝나는 이름에는 조사를 붙여 쓴다
many = lambda ks, j: with_(", ".join(NAME[k] for k in ks), j) if ks else ""


def stop(m):
    sys.exit("⛔ " + m)


def ready(r):
    """판독이 페이지를 지을 만큼 모였고, 적힌 말이 지금 규칙의 말과 같은가 → (토막마다의 줄, 짝마다의 줄)."""
    T = {(t["X"], t["토막"]): t for t in r["토막"]}; P = {(p["X"], p["앞"], p["뒤"]): p for p in r["짝"]}
    if set(T) != {(x, p) for x in ION for p in NAME} or len(P) != 20:
        stop("토막이나 짝이 빠졌다")
    late = [f"{ION[x]} · {NAME[p]}: {t['말']}" for (x, p), t in T.items() if t["말"] in ("아직", "손으로 본다")] + ["I₂ + I⁻ → I₃⁻"] * (not r["기준"])
    if late:
        stop("값이 덜 모였거나 손으로 볼 것이 있다: " + " · ".join(late))
    old = r["앞_단계와의_차_eV"]
    if set(old) != set(ION) or any(abs(v) > 0.001 for v in old.values()):
        stop(f"홀로인 요오드종이 앞 단계의 것과 다르다 (0.001 eV 넘게): {old} — 멈추고 사용자에게 묻는 때다")
    off = {k: round(v, 3) for k, v in r["SMD18_차_eV"].items() if abs(v) > 0.01}
    if off:
        stop(f"요오드가 없는 토막인데 SMD18 로 바꾸니 0.01 eV 넘게 다르다: {off} — 두 물 모형은 여기서 같아야 한다. 손으로 본다")
    for (x, p), t in T.items():
        if I.word(t["결합"], p, x) != {k: t[k] for k in ("말", "문턱", "까닭")}:
            stop(f"{x}_{p}: 적힌 말이 값과 안 맞는다")
    for (x, p, q), t in P.items():
        if I.pair(T[x, p]["결합"], T[x, q]["결합"], p, q) != {k: t[k] for k in ("차", "문턱", "말", "까닭")}:
            stop(f"{x} · {p} ↔ {q}: 적힌 짝이 값과 안 맞는다")
    return T, P


def match(s, table):
    for pat, f in table:
        m = re.fullmatch(pat, s)
        if m:
            return f(m)
    stop(f"모르는 까닭이다: {s}")


def why_one(s, b):
    """zn_iodine.word 가 적은 까닭 하나 → 처음 보는 사람이 읽을 문장. b = 그 결합의 값."""
    v = lambda x: num(float(x)); tight = "자유 에너지" if (b["G"] >= b["E"]) == (b["E"] < 0) else "에너지"      # 두 값 가운데 문턱에 가까운 쪽
    return match(s, ((r"혼성 범함수에서는 [양음]수다", lambda m: "그런데 더 비싼 방법으로 다시 셈하면 부호가 뒤집힌다."),
                     (r"Zn 반지름을 1\.39 Å 로 바꾸면 ([+-][\d.]+) eV 가 된다", lambda m: f"그런데 물 모형에 넣는 Zn 의 반지름을 {nb('1.39 Å')} 으로 바꾸면 {tight}가 {v(m[1])} eV 가 된다."),
                     (r"–COO⁻ 를 0\.38 eV 옮기면 ([+-][\d.]+) eV 가 된다", lambda m: f"그런데 우리 방법이 –COO⁻ 를 세게 잡는 몫 0.38 eV 를 덜어 내면 {tight}가 {v(m[1])} eV 가 된다."),
                     (r"닿으면 전자 에너지는 ([+-][\d.]+) eV 인데 자유 에너지는 ([+-][\d.]+) eV 다 — .+", lambda m: f"닿으면 에너지는 {mag(float(m[1]))} eV 내려가지만 자유 에너지는 {v(m[2])} eV 다. 붙어 있다고 할 만큼 내려가지 않는다."),
                     (r"전자 에너지의 차 ([+-][\d.]+) eV 가 문턱 ([\d.]+) eV 안이다", lambda m: f"닿을 때의 에너지가 {v(m[1])} eV 로, 말하기로 한 문턱 {m[2]} eV 안이다."),
                     (r"전자 에너지는 ([+-][\d.]+) eV 인데 자유 에너지는 ([+-][\d.]+) eV 다", lambda m: f"닿으면 에너지는 {mag(float(m[1]))} eV 올라가는데 자유 에너지는 {v(m[2])} eV 다. 두 값이 같은 답을 주지 않는다.")))


def say(x, p, t):
    """토막 하나의 답 → (답, 뒤따르는 문장들, 갈래). 페이지에서는 '토막 — 답. 까닭' 으로 놓인다."""
    b, k = t["결합"], t["말"]
    if "없음" in b:
        return "이완하면 떨어진다. 이 자리에는 붙지 않는다.", [f"고른 시작 모양이 모두 {nb('5 Å')} 밖으로 갔다. 떨어졌다는 것이 밀어낸다는 뜻은 아니다."], "떨어진다"
    both = lambda way: f"닿으면 에너지는 {mag(b['E'])} eV, 자유 에너지는 {mag(b['G'])} eV {way}."
    if k == "붙는다":
        out = [both("내려간다")]
    elif k == "밀려난다":
        out = [both("올라간다")]
    else:
        base = [both("내려간다" if b["E"] < 0 else "올라간다")] if any(s.startswith(("혼성", "Zn 반지름", "–COO⁻")) for s in t["까닭"]) else []
        out = base + [w if i == 0 or not w.startswith("그런데 ") else w[4:] for i, w in enumerate(why_one(s, b) for s in t["까닭"])]
    if ((b.get("점수") or {}).get("말") or "").startswith("더"):
        out.append("시작 모양을 줄 세운 값싼 점수가 이 짝에서는 덜 맞아서, 더 낮은 모양이 남아 있을 수 있다.")
    return "붙는지 밀려나는지 가르지 못한다." if k == "가르지 못한다" else k + ".", out, k


def gather(x, said):
    """요약에 쓰는 말 — 같은 답끼리 묶는다."""
    g = {k: [p for p in NAME if said[x, p][2] == k] for k in ("붙는다", "밀려난다", "가르지 못한다", "떨어진다")}; me = f"{ION[x]} 는 "
    if len(g["가르지 못한다"]) == 5:
        return f"{ION[x]} 가 붙는지 밀려나는지는 다섯 토막 어디에서도 가르지 못했다."
    if len(g["떨어진다"]) == 5:
        return f"{ION[x]} 는 이완하면 다섯 토막 모두에서 떨어진다."
    out = [f"{many(g['붙는다'], '에')} 붙는다."] * bool(g["붙는다"]) + [f"{many(g['밀려난다'], '에서')} 밀려난다."] * bool(g["밀려난다"])
    out += [f"{many(g['떨어진다'], '에서')}는 이완하면 떨어진다."] * bool(g["떨어진다"]) + [f"{many(g['가르지 못한다'], '에서')}는 붙는지 밀려나는지 가르지 못한다."] * bool(g["가르지 못한다"])
    return me + " ".join(out)


def low(t):
    """짝의 줄 → (낮은 쪽, 높은 쪽) · 안 갈리면 None."""
    return {"앞이 더 낮다": (t["앞"], t["뒤"]), "뒤가 더 낮다": (t["뒤"], t["앞"])}.get(t["말"])


def why_two(s, t):
    """zn_iodine.pair 가 적은 까닭 하나 → 문장. 차의 부호는 쓰지 않고, 줄었는지 뒤집혔는지로 적는다."""
    def moved(x):
        return "낮은 쪽이 바뀐다" if float(x) * t["차"]["E"] <= 0 else f"차이가 {mag(float(x))} eV 로 줄어 문턱을 넘지 못한다"
    return match(s, ((r"차 ([\d.]+) eV 가 문턱 ([\d.]+) eV 를 넘지 않는다", lambda m: f"차이가 {m[1]} eV 로, 말하기로 한 문턱 {m[2]} eV 를 넘지 않는다."),
                     (r"ΔE 와 ΔG 의 부호가 다르다", lambda m: "에너지와 자유 에너지가 서로 다른 쪽을 가리킨다."),
                     (r"혼성 범함수에서 부호가 다르다", lambda m: "더 비싼 방법으로 다시 셈하면 낮은 쪽이 바뀐다."),
                     (r"Zn 반지름을 1\.39 Å 로 바꾸면 차가 ([+-][\d.]+) eV 가 된다", lambda m: f"물 모형에 넣는 Zn 의 반지름을 {nb('1.39 Å')} 으로 바꾸면 {moved(m[1])}."),
                     (r"–COO⁻ 를 0\.38 eV 옮기면 차가 ([+-][\d.]+) eV 가 된다", lambda m: f"우리 방법이 –COO⁻ 를 세게 잡는 몫 0.38 eV 를 덜어 내면 {moved(m[1])}.")))


def compare(x, p, q, P, said):
    """바인더 둘의 답 → 한 문단. 값이 없으면 까닭만."""
    t = P[x, p, q]; w = low(t)
    if t["말"] == "셈하지 않는다":
        return f"{with_(NAME[p], '와')} {with_(NAME[q], '는')} {ION[x]} 로 견줄 값이 없다. {many([k for k in (p, q) if said[x, k][2] == '떨어진다'], '에서')} {ION[x]} 가 떨어졌기 때문이다."
    if w and (p, q) == ZN and w[0] == ZN[1]:
        return f"–COO⁻ 에 Zn²⁺ 가 붙으면 {ION[x]} 와의 결합 에너지가 {mag(t['차']['E'])} eV 낮아진다."
    if w:
        return f"{ION[x]} 의 결합 에너지는 {with_(NAME[w[0]], '가')} {NAME[w[1]]} 보다 {mag(t['차']['E'])} eV 낮다."
    return f"{with_(NAME[p], '와')} {with_(NAME[q], '는')} {ION[x]} 의 결합 에너지로 갈리지 않는다. " + " ".join(why_two(s, t) for s in t["까닭"])


def style(day):
    css = open(os.path.join(REPO, "docs/collab/zn_day02_2026_12_24.html"), encoding="utf-8").read(); css = css[:css.index("<body")]
    swap = lambda a, b: css.replace(a, b) if a in css else stop(f"2일차 페이지의 꼴이 바뀌었다: {a[:60]}")
    css = swap("<title>Zn 분리막 바인더 계산 2일차</title>", f"<title>Zn 분리막 바인더 계산 {day}일차</title>")
    css = swap("table.checks th:first-child { width: 42%; }\ntable.checks th:nth-child(2), table.checks th:nth-child(3) { width: 21%; }", "table.values th:first-child { width: 34%; }")
    css = swap("table.steps th, table.steps td, table.checks th:first-child { width: 100%; }", "table.steps th, table.steps td, table.values td, table.values th:first-child { width: 100%; }")
    got = "\n".join(m for m in open(os.path.join(REPO, "docs/collab/zn_day03_2026_12_29.html"), encoding="utf-8").read().split("<body")[0].split("\n") if "a.get" in m)
    return swap("</style>", got + """
dl.words { display: grid; grid-template-columns: 8.2rem 1fr; gap: .6rem 1rem; margin: 1rem 0; }
dl.words dt { font-weight: 650; }
dl.words dd { margin: 0; min-width: 0; }
ul.answers li { margin-bottom: .55rem; }
@media (max-width: 600px) { dl.words { grid-template-columns: 1fr; gap: .1rem; } dl.words dd { margin-bottom: .75rem; } td.na { display: none; } }
</style>""") if "a.get {" in got else stop("3일차 페이지에 내려받기 단추의 꼴이 없다")


WORDS = """<h2 id="words">먼저 알아 둘 말</h2>
<dl class="words">
<dt>I₃⁻</dt><dd>I₂ 에 I⁻ 가 하나 붙은 음이온. I₂ 보다 물에 잘 녹아서, 양극에서 나온 요오드가 물속을 다닐 때 흔히 이 꼴이 된다.</dd>
<dt>토막</dt><dd>고분자 사슬을 짧게 자른 것. 긴 사슬은 통째로 계산할 수 없어서 대신 쓴다.</dd>
<dt>PAA 의 세 꼴</dt><dd>카복실기에 수소가 달려 있으면 –COOH, 수소가 떨어져 음전하를 띠면 –COO⁻ 다. ‘Zn²⁺ 가 붙은 PAA’ 는 그 –COO⁻ 에 물 다섯을 두른 Zn²⁺ 가 붙은 것이다.</dd>
<dt>결합 에너지</dt><dd>요오드와 토막이 따로 있을 때와 닿아 있을 때의 에너지 차이. 음수면 닿아 있는 쪽이 낮다. 이 페이지에서 ‘에너지’ 라고만 쓴 것도 이 값이다.</dd>
<dt>자유 에너지</dt><dd>결합 에너지에 온도와 농도의 몫을 넣은 값. 둘이 하나로 묶이면 움직일 자유를 잃어서, 대개 결합 에너지보다 높다.</dd>
<dt>문턱</dt><dd>이보다 작은 값은 말하지 않기로 계산하기 전에 정한 폭. 토막도 요오드도 전하가 없으면 0.05 eV, 한쪽이라도 전하를 띠면 0.10 eV 다.</dd>
<dt>붙는다</dt><dd>에너지와 자유 에너지가 둘 다 문턱보다 더 내려갈 때만 쓰는 말. 둘 다 문턱보다 더 올라가면 ‘밀려난다’, 나머지는 ‘가르지 못한다’ 로 적는다.</dd>
<dt>eV</dt><dd>에너지의 단위. 0.05 eV 가 다르면 실온에서 평형 상수가 일곱 배쯤 달라진다.</dd>
</dl>"""


def body(r, date, day):
    T, P = ready(r); said = {k: say(*k, t) for k, t in T.items()}; left = {x: [p for p in NAME if said[x, p][2] != "떨어진다"] for x in ION}
    wide = max((T[x, p]["결합"]["폭"] for x in ION for p in left[x]), default=None)
    # 요약
    vs = [(q, P["i3", "pvdf", q]) for _, q in MAIN]; parts = [f"{with_(NAME[q], '에서')} {mag(t['차']['E'])} eV {'낮' if low(t)[0] == q else '높'}" for q, t in vs if low(t)]
    found = [gather("i3", said), gather("i2", said)]
    if parts:
        found.append("PVDF 와 견주면 I₃⁻ 의 결합 에너지는 " + "고, ".join(parts) + "다.")
    elif all(t["말"] == "갈리지 않는다" for _, t in vs):
        found.append("PVDF 와 PAA 는 I₃⁻ 의 결합 에너지로 갈리지 않는다.")
    z = P[("i3", *ZN)]
    if low(z) and low(z)[0] == ZN[1]:
        found.append(compare("i3", *ZN, P, said))
    # 요오드종마다의 절
    fig, part = 0, {}
    for x, en, word in (("i3", "I₃⁻", "iodide"), ("i2", "I₂", "iodine")):
        s = [f'<h2 id="{x}">{ION[x]} 는 붙나</h2>']
        if left[x]:
            s.append(f"""<figure>
<!-- zn_draw:touch_{word} -->
<!-- /zn_draw -->
<figcaption>Figure {fig + 1}. {en} next to each binder fragment, relaxed in water. The contact written below each shape is the tightest one. All are drawn at one scale.</figcaption>
</figure>
<figure>
<!-- zn_draw:held_{word} -->
<!-- /zn_draw -->
<figcaption>Figure {fig + 2}. Energy and free energy change when {en} touches each binder fragment. Negative means lower than when they are apart. Bands were fixed beforehand as too close to call.</figcaption>
</figure>"""); fig += 2
        s.append('<ul class="answers">\n' + "\n".join(f"<li><strong>{NAME[p]}</strong> — " + " ".join([said[x, p][0], *said[x, p][1]]) + "</li>" for p in NAME) + "\n</ul>")
        part[x] = "\n".join(s)
    # 둘씩
    cell = lambda t: "견줄 값이 없다" if t["말"] == "셈하지 않는다" else "갈리지 않는다" if not low(t) else f"{with_(NAME[low(t)[0]], '가')} {mag(t['차']['E'])} eV 낮다"
    ks = list(NAME); pairs = "\n".join(f'<tr><th scope="row">{with_(NAME[p], "와")} {NAME[q]}</th>' + "".join(f'<td data-k="{ION[x]}">{cell(P[x, p, q])}</td>' for x in ION) + "</tr>" for i, p in enumerate(ks) for q in ks[i + 1:])
    main = "".join(f"\n<p>{compare('i3', p, q, P, said)}</p>" for p, q in (*MAIN, ZN) if (p, q) == ZN or not low(P["i3", p, q]))
    # 확인
    rows = []
    for x in ION:
        for p in NAME:
            t = T[x, p]; c = I.checks(t["결합"], p, x) if p in left[x] else None
            rows.append(f'<tr><th scope="row">{with_(ION[x], "와")} {NAME[p]}</th>' + ("".join(f'<td data-k="{re.sub("<[^>]+>", "", LAB[n])}" class="num{" na" * (v is None)}">{"—" if v is None else num(v) + ("" if y else " " + nb("막힘"))}</td>' for n, v, y in c) if c else f'<td data-k="에너지">떨어짐</td>' + "".join(f'<td data-k="{re.sub("<[^>]+>", "", LAB[n])}" class="num na">—</td>' for n in list(LAB)[1:])) + "</tr>")
    checks = "\n".join(rows); g = r["기준"]
    gauge = "I₂ 와 I⁻ 가 만나 I₃⁻ 가 되는 반응은 물속에서 잰 값이 있다" + ' <a class="ref" href="#ref-3">[3]</a>. ' + f"자유 에너지로 {num(g['잰_값'])} eV 다. 우리 방법은 {num(g['ΔG'])} eV 를 냈다. " + (
        "0.10 eV 안에서 맞아서, 같은 토막의 I₂ 와 I₃⁻ 를 나란히 놓고 볼 수 있다." if g["된다"] else "0.10 eV 넘게 어긋나서, I₂ 의 값과 I₃⁻ 의 값은 서로 견주지 않는다. 같은 요오드종에서 바인더끼리만 견준다.")
    d2, d1 = r["사슬_둘"]["둘이_감쌀_때 (2 L + I₃⁻)"], r["사슬_둘"]["둘째_사슬을_더할_때"]; two = ""
    if d2 is not None or r["사슬_둘"]["까닭"]:
        two = '\n<h2 id="two">사슬 둘이 감싸면</h2>\n<p>–COOH 꼴의 PAA 사슬 둘이 I₃⁻ 를 양쪽에서 감싸는 모양도 하나 계산했다. ' + (
            "이완하는 동안 그 모양이 남지 않아 값을 내지 않았다." if d2 is None else f"따로 있을 때보다 에너지가 {mag(d2)} eV {'낮다' if d2 < 0 else '높다'}." + (f" 사슬 하나가 이미 닿아 있을 때 둘째 사슬이 더하는 몫은 {num(d1)} eV 다." if d1 is not None else "")
            + " 시작 모양을 하나만 보았고 사슬끼리의 수소 결합도 섞여 있어서, 이 값으로는 붙는지 말하지 않는다.") + "</p>\n"
    s6 = "오늘 나왔다"
    return f"""<body>
<main>

<h1>Zn 분리막 바인더 계산 {day}일차 — <span class="nb">I₂ 와</span> <span class="nb">I₃⁻ 는</span> 바인더에 붙나</h1>
<p class="byline"><time datetime="{date}">{date}</time> · Zn–I₂ 전지 · MOF-808 분리막의 바인더 PVDF 와 PAA 비교</p>

<section class="summary" aria-label="요약">
<p><strong>한 것.</strong> 물속의 I₂ 와 I₃⁻ 가 바인더에 닿으면 에너지가 내려가는지 올라가는지 계산했다. PVDF, PAA 의 세 꼴, 셀룰로스를 똑같은 방법으로 계산했다.</p>
<p><strong>나온 것.</strong> {' '.join(found)}</p>
<p><strong>아직 모르는 것.</strong> 이온이 가득한 전해질에서 음전하가 얼마나 가려지는지. 요오드가 분리막을 지나는 양과 속도. 분리막 안에서 –COOH 와 –COO⁻ 가 어떤 비로 섞여 있는지.</p>
<p><strong>다음에 할 것.</strong> @@NEXT@@</p>
<p><strong>물어볼 것.</strong> {day - 1}일차와 같다. PAA 를 산 그대로 쓰는지 Na⁺ 로 중화해서 쓰는지, 분자량과 전해질의 pH, H 셀 원액의 I₂ 와 I⁻ 의 비.</p>
</section>

{WORDS}

<h2 id="why">왜 이 값을 보나</h2>
<p>충전한 양극에서는 I₂ 가 생기고, I₂ 는 I⁻ 를 만나 I₃⁻ 가 된다. 이 요오드가 분리막을 지나 아연 음극에 닿으면 저장한 전기를 그만큼 잃는다. 분리막의 바인더가 요오드를 붙드는지 밀어내는지에 따라 지나가는 길이 달라질 수 있다.</p>
<p>물음은 둘이다. 음전하를 띤 –COO⁻ 는 같은 음전하의 I₃⁻ 를 밀어내나. 전해질에 가득한 Zn²⁺ 가 그 –COO⁻ 에 붙으면 답이 바뀌나.</p>
<p class="eq">바인더 + I₃⁻ → 바인더·I₃⁻</p>
<p>선행 연구 둘은 바인더 쪽의 전하에 따라 I₃⁻ 의 에너지가 크게 달라진다고 했다. MOF 에 카복실기를 달면 −0.93 eV 에서 +0.41 eV 로 바뀌었고 <a class="ref" href="#ref-1">[1]</a>, 음전하, 중성, 양전하인 바인더에서는 +0.94, −0.69, −3.24 eV 였다 <a class="ref" href="#ref-2">[2]</a>. 둘 다 물을 넣지 않은 계산이다. 물은 전하끼리 당기고 미는 힘을 크게 줄이므로 우리는 물속에서 계산했고, 크기를 이 값들과 견주지 않는다.</p>

{part['i3']}

{part['i2']}

<p>짝마다 시작 모양을 수백 개씩 만들어 가장 안정한 것을 골랐다. {'두 묶음으로 나눠 따로 찾았고, 두 답은 많아야 ' + f'{wide:.2f}' + ' eV 어긋났다.' if wide is not None else '두 묶음으로 나눠 따로 찾았다.'}</p>

<h2 id="pairs">바인더끼리 견주면</h2>
<p>같은 요오드종에서 두 토막의 결합 에너지를 뺀 차이다. 낮다는 말은 붙는다는 말과 다르다. 그 토막에 붙는지는 위의 답을 본다.</p>
<table class="values">
<thead><tr><th scope="col">견준 둘</th><th scope="col">I₃⁻</th><th scope="col">I₂</th></tr></thead>
<tbody>
{pairs}
</tbody>
</table>{main}

<h2 id="checks">조건을 바꿔도 같은 답인가</h2>
<p>‘붙는다’ 와 ‘밀려난다’ 는 아래의 확인을 모두 넘을 때만 적는다. 이 규칙은 계산하기 전에 정했다. 값의 단위는 eV 이고, 음수면 닿아 있는 쪽이 낮다.</p>
<table class="values">
<thead><tr><th scope="col">닿은 둘</th>{''.join(f'<th scope="col">{v}</th>' for v in LAB.values())}</tr></thead>
<tbody>
{checks}
</tbody>
</table>
<p>‘막힘’ 은 값이 문턱을 넘지 못했거나 부호가 바뀐 것이다. 오른쪽 두 칸은 에너지와 자유 에너지 가운데 문턱에 가까운 쪽을 옮긴 값이다. –COO⁻ 를 0.38 eV 옮기는 까닭은 2일차에 있다. 우리 방법은 아세트산 이온을 실험 <a class="ref" href="#ref-4">[4]</a> 보다 그만큼 세게 붙는 것으로 낸다. 그래서 맨 –COO⁻ 에 붙는다는 말은 그만큼 덜어 내도 남아야 한다.</p>
<p>{gauge}</p>
{two}
<h2 id="limits">이 값이 말하지 않는 것</h2>
<ul>
<li>PAA 가 요오드의 이동을 막는다는 것을 보인 계산이 아니다. 분리막을 지나는 양이나 속도는 계산하지 않았다.</li>
<li>밀어내는 힘의 크기가 아니다. 2 M ZnSO₄ 에 가득한 이온들이 전하를 가리는 몫은 모형에 들어 있지 않다.</li>
<li>요오드 하나와 토막 하나의 값이다. 젖은 분리막 안에서 사슬이 엉킨 모양은 들어 있지 않다.</li>
<li>자가 방전이나 용량, 수명을 이 값으로 설명하지 않는다.</li>
<li>PAA 는 곁가지가 양쪽으로 번갈아 놓인 배열 하나로만 계산했다. I₅⁻ 와, MOF 에 붙는 요오드는 계산하지 않았다.</li>
</ul>

<h2 id="status">지금 어디까지 왔나</h2>
<table class="steps">
<thead><tr><th scope="col">단계</th><th scope="col">하는 계산</th><th scope="col">나온 것과 남은 것</th><th scope="col">지금</th></tr></thead>
<tbody>
<tr><th scope="row">0 단계</th><td>물만 두른 Zn²⁺</td><td class="until">미리 정한 기준 넷을 다 통과했다</td><td class="state ready">끝</td></tr>
<tr><th scope="row">1 단계</th><td>작은 카복실산 이온 둘을 문헌과 실험에 맞대기</td><td class="until">–COO⁻ 가 실험보다 0.38 eV 세게 붙는 것으로 나왔다</td><td class="state ready">끝</td></tr>
<tr><th scope="row">2 단계</th><td>PAA 토막을 얼마나 길게 잡을지 정하기</td><td class="until">반복 단위 셋으로 정했다</td><td class="state ready">끝</td></tr>
<tr><th scope="row">3 단계</th><td><strong>교환 에너지.</strong> PAA, PVDF, 셀룰로스</td><td class="until">@@S3@@</td><td class="state">@@T3@@</td></tr>
<tr><th scope="row">4 단계</th><td><strong>단계별 탈용매화 에너지.</strong> 물만 있을 때와 –COO⁻ 가 붙었을 때</td><td class="until">@@S4@@</td><td class="state">@@T4@@</td></tr>
<tr><th scope="row">5 단계</th><td><strong>ESP 지도</strong></td><td class="until">@@S5@@</td><td class="state">@@T5@@</td></tr>
<tr><th scope="row">6 단계</th><td><strong>요오드종 결합 에너지.</strong> I₂ 와 I₃⁻</td><td class="until">{s6}</td><td class="state ready">오늘</td></tr>
</tbody>
</table>

<h2 id="open">물어볼 것</h2>
<ul>
<li><strong>H 셀 원액</strong> — I₂ 와 I⁻ 를 어떤 비로 섞는지. I₂ 가 많으면 I₅⁻ 도 계산에 넣는다.</li>
<li><strong>PAA</strong> — 산 그대로 쓰는지, Na⁺ 로 중화해서 쓰는지. 분자량은 얼마인지. 전해질의 pH 를 잰 값이 있으면 함께. 세 꼴 가운데 어느 값을 앞에 놓고 읽을지가 이 답에서 갈린다.</li>
</ul>

<h2 id="data">함께 보내는 자료</h2>
<!-- zn_pack -->
<!-- /zn_pack -->
<ul>
<li><strong>표 다섯 장 (CSV)</strong> — 토막마다의 결합 에너지와 답, 바인더 둘씩 견준 답, 확인마다의 값, 닿은 원자와 거리, 구조 목록. 엑셀이나 Origin 에서 열린다.</li>
<li><strong>구조 (CIF, XYZ)</strong> — 바인더 토막, 홀로인 I₂ 와 I₃⁻, 그리고 둘이 닿은 모양. CIF 는 VESTA 에서 바로 열린다. 결정이 아니라 분자를 상자에 담은 것이라 격자 상수에는 뜻이 없다.</li>
</ul>

<h2 id="method">계산 방법</h2>
<p>프로그램은 ORCA 6.1.1, 계산 수준은 r2SCAN-3c 다. 물 모형은 SMD 이고, 요오드의 반지름을 고친 SMD18 <a class="ref" href="#ref-5">[5]</a> 을 모든 항에 썼다. 더 비싼 방법으로 다시 셈한 것은 ωB97X-D4/def2-TZVPP 다. 자유 에너지는 298 K, 1 M 의 값이다. PAA 토막은 헵탄-2,4,6-트라이카복실산, PVDF 토막은 2,2,4,4,6,6-헥사플루오로헵탄, 셀룰로스 토막은 포도당 고리 둘을 이은 메틸 4-O-메틸-β-셀로비오사이드다. –COO⁻ 는 카복실기 셋 가운데 하나만 수소를 떼었다.</p>

<h2 id="refs">참고 문헌</h2>
<ol class="refs">
<li id="ref-1"><a href="https://doi.org/10.1002/adfm.202410712"><em>Adv. Funct. Mater.</em>, 34, 2410712 (2024)</a> — 카복실기를 단 MOF 분리막과 I₃⁻ 의 결합 에너지</li>
<li id="ref-2"><a href="https://doi.org/10.1002/cssc.71068"><em>ChemSusChem</em>, 19, e71068 (2026)</a> — 전하가 다른 바인더 셋과 I₂, I₃⁻ 의 흡착 에너지</li>
<li id="ref-3"><a href="https://doi.org/10.1007/BF00650374"><em>J. Solution Chem.</em>, 13, 673 (1984)</a> — I₂ 와 I⁻ 가 I₃⁻ 가 되는 평형 상수를 잰 것</li>
<li id="ref-4"><a href="https://doi.org/10.1016/j.abb.2016.04.010"><em>Arch. Biochem. Biophys.</em>, 611, 3 (2016)</a> — 아연과 아세트산 이온의 결합 상수 (표 1)</li>
<li id="ref-5"><a href="https://doi.org/10.1002/chem.201803652"><em>Chem. Eur. J.</em>, 24, 15983 (2018)</a> — 브로민과 요오드의 반지름을 고친 물 모형 (SMD18)</li>
</ol>

</main>
</body>
</html>
"""


def selftest():
    import shutil, subprocess, tempfile
    n = [0, 0]

    def ok(c, m):
        n[0 if c else 1] += 1; print(("  ✓ " if c else "  ⛔ ") + m)
    tmp = tempfile.mkdtemp(prefix="iodine_page_"); w = os.path.join(tmp, "w.json"); json.dump({k: "—" for k in ("NEXT", "S3", "T3", "S4", "T4", "S5", "T5")}, open(w, "w"))

    def page(change=None, **k):
        f, o = os.path.join(tmp, "r.json"), os.path.join(tmp, "p.html"); d = I.toy(**k); change and change(d); json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False)
        if os.path.exists(o): os.remove(o)
        p = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), f, o, "2026-01-01", "--day", "9", "--where", w], capture_output=True, text=True)
        t = open(o, encoding="utf-8").read() if os.path.exists(o) else ""
        return p.returncode, re.sub(r"\s+", " ", re.sub("<[^>]+>", "", t[t.index("<body"):] if t else "")), p.stderr + p.stdout, t
    BAD = ("셔틀", "밀어냈다", "투과", "붙잡", "우수", "가장 좋은", "억제", "더 세게 붙", "None", "nan", "안에서는 는", "PAA에", "PVDF에", "셀룰로스 에", "셀룰로스 는", "셀룰로스 가", "셀룰로스 와")
    UN = " — 붙는지 밀려나는지 가르지 못한다."
    five = lambda x, **q: {f"{x}_{p}": dict(q) for p in NAME}
    for name, k, must, no in (
            ("바탕", {}, ["I₃⁻ 는 Zn²⁺ 가 붙은 PAA 에 붙는다. PVDF, –COOH 꼴의 PAA, –COO⁻ 꼴의 PAA, 셀룰로스에서는 붙는지 밀려나는지 가르지 못한다.", "I₂ 가 붙는지 밀려나는지는 다섯 토막 어디에서도 가르지 못했다.", "Zn²⁺ 가 붙은 PAA — 붙는다. 닿으면 에너지는 0.42 eV, 자유 에너지는 0.17 eV 내려간다.",
                       "PVDF 와 견주면 I₃⁻ 의 결합 에너지는 –COOH 꼴의 PAA 에서 0.06 eV 낮고, –COO⁻ 꼴의 PAA 에서 0.21 eV 높고, Zn²⁺ 가 붙은 PAA 에서 0.24 eV 낮다.", "–COO⁻ 에 Zn²⁺ 가 붙으면 I₃⁻ 와의 결합 에너지가 0.45 eV 낮아진다.",
                       "PVDF" + UN + " 닿으면 에너지는 0.18 eV 내려가지만 자유 에너지는 +0.12 eV 다.", "닿을 때의 에너지가 +0.03 eV 로, 말하기로 한 문턱 0.10 eV 안이다.",
                       "닿으면 에너지는 0.62 eV, 자유 에너지는 0.30 eV 내려간다. 그런데 우리 방법이 –COO⁻ 를 세게 잡는 몫 0.38 eV 를 덜어 내면 자유 에너지가 +0.08 eV 가 된다.", "우리 방법은 −0.15 eV 를 냈다. 0.10 eV 안에서 맞아서", "따로 있을 때보다 에너지가 0.35 eV 낮다. 사슬 하나가 이미 닿아 있을 때 둘째 사슬이 더하는 몫은 −0.11 eV 다.",
                       "두 답은 많아야 0.02 eV 어긋났다"], ["밀려난다. 닿으면", "떨어진다", "더 낮은 모양이", "서로 견주지 않는다"]),
            ("다 못 가름", dict(i3_zn_paa3rr_m=dict(g=-0.04)), ["I₃⁻ 가 붙는지 밀려나는지는 다섯 토막 어디에서도 가르지 못했다.", "Zn²⁺ 가 붙은 PAA" + UN + " 닿으면 에너지는 0.42 eV 내려가지만 자유 에너지는 −0.04 eV 다. 붙어 있다고 할 만큼 내려가지 않는다."], ["PAA 에 붙는다.", "PAA — 붙는다."]),
            ("밀려남", dict(i3_paa3rr_m=dict(e=0.33, g=0.57)), ["I₃⁻ 는 Zn²⁺ 가 붙은 PAA 에 붙는다. –COO⁻ 꼴의 PAA 에서 밀려난다. PVDF, –COOH 꼴의 PAA, 셀룰로스에서는", "–COO⁻ 꼴의 PAA — 밀려난다. 닿으면 에너지는 0.33 eV, 자유 에너지는 0.57 eV 올라간다.", "결합 에너지가 0.75 eV 낮아진다"], []),
            ("비싼 방법이 막음", dict(i3_zn_paa3rr_m=dict(hy=0.05)), ["닿으면 에너지는 0.42 eV, 자유 에너지는 0.17 eV 내려간다. 그런데 더 비싼 방법으로 다시 셈하면 부호가 뒤집힌다.", "+0.05 막힘"], ["PAA 에 붙는다."]),
            ("반지름이 막음", dict(i3_zn_paa3rr_m=dict(rz=-0.20)), ["그런데 물 모형에 넣는 Zn 의 반지름을 1.39 Å 으로 바꾸면 자유 에너지가 +0.05 eV 가 된다."], ["PAA 에 붙는다."]),
            ("둘이 막음", dict(i3_zn_paa3rr_m=dict(rz=-0.20, hy=0.05)), ["그런데 더 비싼 방법으로 다시 셈하면 부호가 뒤집힌다. 물 모형에 넣는 Zn 의 반지름을"], ["부호가 뒤집힌다. 그런데"]),
            ("에너지만 올라감", dict(i3_paa3rr_m=dict(e=0.30, g=0.05)), ["닿으면 에너지는 0.30 eV 올라가는데 자유 에너지는 +0.05 eV 다. 두 값이 같은 답을 주지 않는다."], ["PAA 에서 밀려난다"]),
            ("맨 이온에 붙음", dict(i2_paa3rr_m=dict(e=-0.95, g=-0.60)), ["I₂ 는 –COO⁻ 꼴의 PAA 에 붙는다. PVDF"], []),
            ("하나가 떨어짐", dict(gone=("i3_paa3rr_m",)), ["–COO⁻ 꼴의 PAA 에서는 이완하면 떨어진다.", "–COO⁻ 꼴의 PAA — 이완하면 떨어진다. 이 자리에는 붙지 않는다. 고른 시작 모양이 모두 5 Å 밖으로 갔다. 떨어졌다는 것이 밀어낸다는 뜻은 아니다.", "PVDF 와 –COO⁻ 꼴의 PAA 는 I₃⁻ 로 견줄 값이 없다. –COO⁻ 꼴의 PAA 에서 I₃⁻ 가 떨어졌기 때문이다.", "떨어짐"], ["결합 에너지가 0.45"]),
            ("다 떨어짐", dict(gone=tuple(f"i2_{p}" for p in NAME)), ["I₂ 는 이완하면 다섯 토막 모두에서 떨어진다."], ["Figure 3"]),
            ("PVDF 와 안 갈림", dict(i3_pvdf=dict(e=-0.24), i3_paa3rr_m=dict(e=-0.20, g=0.1), i3_zn_paa3rr_m=dict(e=-0.30, g=0.0)), ["PVDF 와 PAA 는 I₃⁻ 의 결합 에너지로 갈리지 않는다.", "PVDF 와 –COOH 꼴의 PAA 는 I₃⁻ 의 결합 에너지로 갈리지 않는다. 차이가 0.00 eV 로, 말하기로 한 문턱 0.05 eV 를 넘지 않는다."], ["PVDF 와 견주면"]),
            ("짝의 까닭", dict(i3_paa3rr_h=dict(e=-0.60, g=0.20, hy=-0.05), i3_zn_paa3rr_m=dict(rz=-0.10)), ["에너지와 자유 에너지가 서로 다른 쪽을 가리킨다. 더 비싼 방법으로 다시 셈하면 낮은 쪽이 바뀐다.", "물 모형에 넣는 Zn 의 반지름을 1.39 Å 으로 바꾸면 낮은 쪽이 바뀐다."], []),
            ("짝의 보정", dict(i3_paa3rr_m=dict(e=-0.60, g=-0.20)), ["우리 방법이 –COO⁻ 를 세게 잡는 몫 0.38 eV 를 덜어 내면 차이가 0.04 eV 로 줄어 문턱을 넘지 못한다."], []),
            ("Zn 이 높임", dict(i3_paa3rr_m=dict(e=-1.2, g=-0.9)), ["I₃⁻ 의 결합 에너지는 –COO⁻ 꼴의 PAA 가 Zn²⁺ 가 붙은 PAA 보다 0.78 eV 낮다."], ["낮아진다"]),
            ("잰 값과 어긋남", dict(tri=-0.40), ["우리 방법은 −0.40 eV 를 냈다. 0.10 eV 넘게 어긋나서, I₂ 의 값과 I₃⁻ 의 값은 서로 견주지 않는다."], ["나란히 놓고"]),
            ("점수가 덜 맞음", dict(mark=("i2_paa3rr_h",)), ["–COOH 꼴의 PAA" + UN + " 닿으면 에너지는 0.22 eV 내려가지만 자유 에너지는 +0.07 eV 다. 붙어 있다고 할 만큼 내려가지 않는다. 시작 모양을 줄 세운 값싼 점수가 이 짝에서는 덜 맞아서, 더 낮은 모양이 남아 있을 수 있다."], []),
            ("사슬 둘이 안 남음", dict(two=None), ["이완하는 동안 그 모양이 남지 않아 값을 내지 않았다."], ["둘째 사슬이 더하는"]),
            ("넓은 폭", dict(i3_zn_paa3rr_m=dict(w=0.31)), ["많아야 0.31 eV 어긋났다", "자유 에너지는 −0.17 eV 다"], ["PAA 에 붙는다."])):
        rc, t, e, raw = page(**k); miss, bad = [m for m in must if m not in t], [m for m in [*no, *BAD] if m in t]
        ok(rc == 0 and not miss and not bad, f"갈래 — {name}" + ("" if rc == 0 and not miss and not bad else f" · 없는 말 {miss} · 있으면 안 되는 말 {bad} {e[-300:]}"))
        gone = len(k.get("gone", ())) == 5
        ok("@@" not in raw and raw.count("<!-- zn_draw:") == (2 if gone else 4) and raw.count("<!-- zn_pack -->") == 1 and raw.count("<dt>") == 8 and raw.count('class="state ready">끝<') == 3 and raw.count("<tr>") == raw.count("</tr>") == 30 and raw.count("<li>") == raw.count("</li>") - 5
           and 0 < t.index("먼저 알아 둘 말") < t.index("왜 이 값을 보나") and "9일차 — I₂ 와 I₃⁻ 는 바인더에 붙나" in t, f"　　 {name}: 자리와 표가 온전하다")
    t0 = page()[1]; ok("점수" not in t0, "점수의 기록이 없는 판독 (앞 판의 도구) 도 읽는다")
    ok(t0.count("–COO⁻ 에 Zn²⁺ 가 붙으면 I₃⁻ 와의 결합 에너지가") == 2 and "I₃⁻ 의 결합 에너지는 –COOH 꼴의 PAA 가 PVDF 보다" not in t0, "Zn²⁺ 의 몫은 요약과 본문에 한 번씩 · 표에 있는 짝은 글로 되풀이하지 않는다")
    ok(page(i3_paa3rr_m=dict(e=-1.2, g=-0.9))[1].count("–COO⁻ 꼴의 PAA 가 Zn²⁺ 가 붙은 PAA 보다 0.78 eV 낮다") == 1, "Zn²⁺ 가 붙어 오히려 높아졌으면 본문에만 적는다")
    t1 = page(gone=("i3_pvdf",))[1]; ok("결합 에너지로 갈리지 않는다" not in t1 and "PVDF 와 견주면" not in t1 and t1.count("PVDF 에서 I₃⁻ 가 떨어졌기 때문이다") == 3, "PVDF 에서 떨어지면 견줄 값이 없다고만 적는다")
    ok("Zn 의 반지름을 1.39 Å 으로 바꾸면 에너지가 +0.05 eV 가 된다." in page(i3_zn_paa3rr_m=dict(e=0.40, g=0.50, rz=0.05))[1], "올라간 결합은 두 값 가운데 낮은 쪽을 옮겨 본 것이라고 적는다")
    ok("Zn 의 반지름을 1.39 Å 으로 바꾸면 차이가 0.05 eV 로 줄어 문턱을 넘지 못한다." in page(i3_pvdf=dict(e=-0.60, g=-0.30), i3_zn_paa3rr_m=dict(rz=-0.55))[1], "차이가 줄어든 것을 뒤집혔다고 적지 않는다")
    ok("따로 있을 때보다 에너지가 0.20 eV 높다." in page(two=0.2)[1], "사슬 둘: 올라간 값은 높다고 적는다")
    say_ = {k: "—" for k in ("NEXT", "S3", "S4", "T4", "S5", "T5")}; json.dump({**say_, "T3": "끝"}, open(w, "w")); a_ = page(); json.dump(say_, open(w, "w")); b_ = page(); json.dump({**say_, "T3": "—"}, open(w, "w"))
    ok(a_[3].count('class="state ready">끝<') == 4 and b_[0] == 1 and "글이 빈 자리: ['@@T3@@']" in b_[2] and not b_[3], "단계 표: 끝난 단계는 색을 달리 하고, 글이 빠진 자리가 있으면 짓지 않는다")
    for name, k, word in (("안 끝난 종", dict(hole=("i3_cell",)), "덜 모였거나"), ("손으로 볼 종", dict(hand=("i2_pvdf",)), "손으로 볼 것이"), ("홀로인 요오드종이 달라짐", dict(old=0.0021), "앞 단계의 것과 다르다"),
                          ("고친 말", dict(change=lambda d: d["토막"][0].update(말="붙는다", 까닭=[])), "적힌 말이 값과"), ("고친 짝", dict(change=lambda d: d["짝"][0].update(말="앞이 더 낮다")), "적힌 짝이 값과"),
                          ("기준이 없음", dict(change=lambda d: d.update(기준=None)), "I₂ + I⁻"), ("빠진 토막", dict(change=lambda d: d["토막"].pop()), "빠졌다"), ("두 물 모형이 어긋남", dict(change=lambda d: d["SMD18_차_eV"].update(cell=-0.02)), "SMD18 로 바꾸니")):
        rc, _, e, raw = page(**k); ok(rc == 1 and word in e and not raw, f"⛔음성: {name} → 짓지 않는다")
    rc, _, e, raw = page(change=lambda d: d["SMD18_차_eV"].update(cell=0.004, pvdf=0.0004)); ok(rc == 0 and raw and "⚠ cell: SMD18 로 바꾸면 +0.0040 eV 다르다" in e and "⚠ pvdf" not in e, "두 물 모형이 0.001 eV 넘게 다르면 짓되 알린다")
    try:
        why_one("모르는 말", {"E": -1.0, "G": -1.0}); ok(False, "모르는 까닭")
    except SystemExit as x:
        ok("모르는 까닭" in str(x), "⛔음성: 모르는 까닭은 그냥 옮기지 않고 멈춘다")
    shutil.rmtree(tmp); print(f"통과 {n[0]} · 실패 {n[1]}"); return 1 if n[1] else 0


def main():
    if "--selftest" in sys.argv:
        return selftest()
    ap = argparse.ArgumentParser(); ap.add_argument("reading"); ap.add_argument("out"); ap.add_argument("date"); ap.add_argument("--day", type=int, required=True); ap.add_argument("--where", required=True)
    a = ap.parse_args(); r = json.load(open(a.reading, encoding="utf-8")); b = body(r, a.date, a.day)
    for k, v in json.load(open(a.where, encoding="utf-8")).items():
        if k[0] == "T" and v == "끝":
            b = b.replace(f'<td class="state">@@{k}@@', f'<td class="state ready">@@{k}@@')
        b = b.replace(f"@@{k}@@", html.escape(v))
    if "@@" in b:
        stop(f"글이 빈 자리: {sorted(set(re.findall('@@[A-Z0-9]+@@', b)))}")
    open(a.out, "w", encoding="utf-8").write(style(a.day) + b)
    print("✅", a.out, "·", " · ".join(f"{ION[t['X']]} {NAME[t['토막']]}: {t['말']}" for t in r["토막"]))
    for m in [f"⚠ {k}: SMD18 로 바꾸면 {v:+.4f} eV 다르다" for k, v in r["SMD18_차_eV"].items() if abs(v) > 0.001] + ["⚠ 사슬 둘의 값이 없다 — 그 절을 뺐다"] * (r["사슬_둘"]["둘이_감쌀_때 (2 L + I₃⁻)"] is None and not r["사슬_둘"]["까닭"]):
        print(m)
    return 0


if __name__ == "__main__":
    sys.exit(main())
