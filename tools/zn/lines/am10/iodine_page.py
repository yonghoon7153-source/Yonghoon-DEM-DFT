#!/usr/bin/env python3
"""iodine_page.py <6 단계의 확정 기록> <나갈 html> <날짜 YYYY-MM-DD> --day N --where <단계 표의 글 JSON> — I₂ · I₃⁻ 와 바인더의 접촉이 유리한지 본 N 일차 페이지를 짓는다 (그림은 표식만 두고 zn_draw.py fill 이 채운다 · 구조는 order_page.py keep 이 남긴다).
iodine_page.py --selftest
글은 판정 (zn_iodine.py 의 word · pair · tri · 개정 10 의 규칙 = zn_rules) 의 갈래마다 다 갖고 있고, 숫자는 전부 판독 JSON 에서 온다. 확정 기록만 받고, 적힌 말은 여기서 한 번 더 셈해 맞대 본다.
'더 낮은 꼴이 남아 있을 수 있다' 는 표지가 붙은 종이 든 값에는 별표를 단다. 요오드가 갈라지거나 토막과 결합한 진 후보의 수는 답을 미룬 줄에도 적고, 모르면 '재지 않았다' 고 적는다.
보류인 줄은 까닭이 '훑기 폭을 못 쟀다' 나 '떨어진 것과 다른 것이 섞였다' 일 때만 그대로 싣는다. 못 낸 단일점 · 접촉 기록 · 앞 단계와 다른 홀로인 요오드는 고치거나 사용자에게 물은 뒤에 짓는다.
⛔ 문장은 6 단계의 등록 (db/properties/zn_step6_iodine_prereg_2026_12_28.json 의 '추가_기록_2026_12_31_개정_10') 이 허락한 것만 쓴다: '밀려난다 · 밀어낸다' 를 쓰지 않는다 · 떨어진 것은 '이어지는 접촉을 찾지 못했다' 와 센 수로만 · 막을 지나는 양과 수명을 이 값으로 말하지 않는다 · 사슬 둘의 줄로 순서를 말하지 않는다 · 용매 없는 문헌 값과 한 표에 놓지 않는다."""
import argparse, html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.join(HERE, "../../..")
sys.path.insert(0, os.path.join(HERE, ".."))
import zn_iodine as I  # noqa: E402
import zn_rules as Q  # noqa: E402

ION = {"i3": "I₃⁻", "i2": "I₂"}
NAME = {"pvdf": "PVDF", "paa3rr_h": "–COOH 꼴의 PAA", "paa3rr_m": "–COO⁻ 꼴의 PAA", "zn_paa3rr_m": "Zn²⁺ 가 붙은 PAA", "cell": "셀룰로스"}      # 모두 받침이 없는 소리로 끝난다 → 는 · 와 · 가
LAB = {"에너지": "에너지", "자유 에너지": "자유 에너지", "다른 방법": "더 비싼 방법", "Zn 반지름": '<span class="nb">Zn 반지름</span> <span class="nb">1.39 Å</span>', "–COO⁻ 보정": "–COO⁻ 를 0.38 eV 덜어 냄"}
STAY = ("훑기 폭을 못 쟀다", "남은 구조가 없는데 다 떨어진 것도 아니다")      # 이 까닭의 보류만 페이지에 그대로 싣는다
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
    old = r["앞_단계와의_차_eV"]
    if set(old) != set(ION) or any(not Q.real(v) or abs(v) > Q.IODINE for v in old.values()):
        stop(f"홀로인 요오드종이 앞 단계의 것과 다르다 (0.001 eV 넘게): {old} — 멈추고 사용자에게 묻는 때다")
    fix = [f"{ION[x]} · {NAME[p]}: {t['까닭'][0]}" for (x, p), t in T.items() if t["말"] == I.HOLD and not t["까닭"][0].startswith(STAY)] + ["I₂ + I⁻ → I₃⁻ 의 값이 없다"] * (not r["기준"])
    if fix:
        stop("고치거나 손으로 볼 것이 있다: " + " / ".join(fix))
    off = {k: round(v, 3) for k, v in r["SMD18_차_eV"].items() if abs(v) > 0.01}
    if off:
        stop(f"요오드가 없는 토막인데 SMD18 로 바꾸니 0.01 eV 넘게 다르다: {off} — 두 물 모형은 여기서 같아야 한다. 손으로 본다")
    for (x, p), t in T.items():
        if I.word(t["결합"], p, x, r["G 가 똑같은 다른 구조"]) != {k: t[k] for k in ("말", "문턱", "까닭")}:
            stop(f"{x}_{p}: 적힌 말이 값과 안 맞는다")
        if t["함께_적는_말"] != I.beside(x, t["말"], p):
            stop(f"{x}_{p}: 함께 적을 말이 규칙과 다르다")
        n = t["결합"].get("수")
        if t["말"] == I.NONE and (not n or n["떨어진_것"] != n["본_것"] or not n["본_것"] or n["남은_것"] or n["다른_꼴"] or n["실패"]):
            stop(f"{x}_{p}: 떨어졌다는데 센 수가 안 맞는다 {n}")
    for (x, p, q), t in P.items():
        if I.pair(T[x, p]["결합"], T[x, q]["결합"], p, q, x, r["G 가 똑같은 다른 구조"]) != {k: t[k] for k in ("차", "폭", "문턱", "말", "까닭")}:
            stop(f"{x} · {p} ↔ {q}: 적힌 짝이 값과 안 맞는다")
        if t["함께_적는_말"] != I.beside(x, t["말"], p, q):
            stop(f"{x} · {p} ↔ {q}: 함께 적을 말이 규칙과 다르다")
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
                     (r"–COO⁻ 를 0\.38 eV 옮기면 ([+-][\d.]+) eV 가 된다", lambda m: f"그런데 –COO⁻ 쪽에서 0.38 eV 를 덜어 내 보면 {tight}가 {v(m[1])} eV 가 된다."),
                     (r"G 가 똑같은 다른 구조가 있다 .+", lambda m: "그런데 자유 에너지가 똑같은 다른 모양이 있다. 확인 계산은 고른 모양으로만 해서, 어느 것을 골라도 같은 답인지 볼 수 없다."),
                     (r"닿으면 전자 에너지는 ([+-][\d.]+) eV 인데 자유 에너지는 ([+-][\d.]+) eV 다 — .+", lambda m: f"닿으면 에너지는 {mag(float(m[1]))} eV 내려가지만 자유 에너지는 {v(m[2])} eV 다. 닿은 쪽이 유리하다고 할 만큼 내려가지 않는다."),
                     (r"전자 에너지의 차 ([+-][\d.]+) eV 가 문턱 ([\d.]+) eV 안이다", lambda m: f"닿을 때의 에너지가 {v(m[1])} eV 로, 말하기로 한 문턱 {m[2]} eV 안이다."),
                     (r"전자 에너지는 ([+-][\d.]+) eV 인데 자유 에너지는 ([+-][\d.]+) eV 다", lambda m: f"닿으면 에너지는 {mag(float(m[1]))} eV 올라가는데 자유 에너지는 {v(m[2])} eV 다. 두 값이 같은 답을 주지 않는다.")))


def lost_(b):
    """진 후보에서 요오드가 갈라진 것 · 토막과 결합한 것 (규칙 19) → 한 문장이나 빈 글."""
    a, c = b.get("갈라진_것"), b.get("반응한_것")
    if a is None and b.get("수"):
        return "요오드가 갈라진 모양이 몇이었는지는 앞 단계에서 따로 재지 않았다."
    got = [f"{w} 것이 {k}개" for k, w in ((a, "요오드가 갈라진"), (c, "토막과 화학 결합을 한")) if k]
    return f"이완해 본 모양 가운데 {', '.join(got)} 있어서 뺐다." if got else ""


UNSURE = "음이온 둘이 맞닿은 쪽에서 물 모형이 얼마나 틀리는지는 따로 재지 않았다."


def say(x, p, t):
    """토막 하나의 답 → (답, 뒤따르는 문장들, 갈래). 페이지에서는 '토막 — 답. 까닭' 으로 놓인다."""
    b, k, n = t["결합"], t["말"], t["결합"].get("수") or {}
    if k == I.NONE:
        return "이어지는 접촉을 찾지 못했다.", [f"이완해 본 모양은 {n['본_것']}개이고, 남은 것 {n['남은_것']}개, {nb('5 Å')} 밖으로 떨어진 것 {n['떨어진_것']}개, 다른 모양이 된 것 {n['다른_꼴']}개, 계산이 실패한 것 {n['실패']}개다. 떨어졌다는 것만으로 서로 민다고 말할 수는 없다."], k
    if k == I.HOLD:
        why = "시작 모양을 두 번 따로 찾았는데 한 번에서만 닿은 모양이 남아서, 이 값이 얼마나 확실한지 재지 못했다." if t["까닭"][0].startswith(STAY[0]) else f"이완해 본 모양 {n['본_것']}개 가운데 {n['떨어진_것']}개는 {nb('5 Å')} 밖으로 떨어졌고, " + ", ".join(f"{w} {n[q]}개" for q, w in (("다른_꼴", "다른 모양이 된 것이"), ("실패", "계산이 제대로 안 끝난 것이")) if n[q]) + " 섞여 있다."
        return "답을 미룬다.", [why] + [y for y in [lost_(b)] if y], k
    both = lambda way: f"닿으면 에너지는 {mag(b['E'])} eV, 자유 에너지는 {mag(b['G'])} eV {way}."
    if k == I.GOOD:
        out = [both("내려간다")]
    elif k == I.BAD:
        out = [both("올라간다"), "닿은 모양이 남기는 했다. 밀어내는 힘을 잰 것은 아니다."] + [UNSURE] * bool(t["함께_적는_말"])
    else:
        base = [both("내려간다" if b["E"] < 0 else "올라간다")] if any(s.startswith(("혼성", "Zn 반지름", "–COO⁻", "G 가 똑같은")) for s in t["까닭"]) else []
        out = base + [w if i == 0 or not w.startswith("그런데 ") else w[4:] for i, w in enumerate(why_one(s, b) for s in t["까닭"])]
    if lost_(b):
        out.append(lost_(b))
    if t["표지"]:
        out.append("더 낮은 꼴 (더 안정한 모양) 이 남아 있을 수 있다.")
    return "유리한지 불리한지 가르지 못했다." if k == I.EVEN else k + ".", out, k


def gather(x, said):
    """요약에 쓰는 말 — 같은 답끼리 묶는다."""
    g = {k: [p for p in NAME if said[x, p][2] == k] for k in (I.GOOD, I.BAD, I.EVEN, I.NONE, I.HOLD)}; me = f"{ION[x]} 와 바인더의 접촉은 "
    if len(g[I.EVEN]) == 5:
        return f"{ION[x]} 와 바인더의 접촉이 유리한지 불리한지는 다섯 토막 어디에서도 가르지 못했다."
    if len(g[I.NONE]) == 5:
        return f"{ION[x]} 와 이어지는 접촉은 다섯 토막 어디에서도 찾지 못했다."
    L = [(I.GOOD, "유리하다"), (I.BAD, "불리하다"), (I.EVEN, "유리한지 불리한지 가르지 못했다"), (I.NONE, "찾지 못했다"), (I.HOLD, "답을 미룬다")]
    return me + " ".join(f"{many(g[k], '에서는' if i else '에서')} {w}." for i, (k, w) in enumerate(q for q in L if g[q[0]]))


def low(t):
    """짝의 줄 → (더 유리한 쪽, 덜 유리한 쪽) · 안 갈리면 None."""
    return {I.FRONT: (t["앞"], t["뒤"]), I.BACK: (t["뒤"], t["앞"])}.get(t["말"])


def why_two(s, t):
    """zn_iodine.pair 가 적은 까닭 하나 → 문장. 차의 부호는 쓰지 않고, 줄었는지 뒤집혔는지로 적는다."""
    def moved(x):
        return "유리한 쪽이 바뀐다" if float(x) * t["차"]["E"] <= 0 else f"차이가 {mag(float(x))} eV 로 줄어 문턱을 넘지 못한다"
    return match(s, ((r"차 ([\d.]+) eV 가 문턱 ([\d.]+) eV 를 넘지 않는다", lambda m: f"차이가 {m[1]} eV 로, 말하기로 한 문턱 {m[2]} eV 를 넘지 않는다."),
                     (r"ΔE 와 ΔG 의 부호가 다르다", lambda m: "에너지와 자유 에너지가 서로 다른 쪽을 가리킨다."),
                     (r"혼성 범함수에서 부호가 다르다", lambda m: "더 비싼 방법으로 다시 셈하면 유리한 쪽이 바뀐다."),
                     (r"Zn 반지름을 1\.39 Å 로 바꾸면 차가 ([+-][\d.]+) eV 가 된다", lambda m: f"물 모형에 넣는 Zn 의 반지름을 {nb('1.39 Å')} 으로 바꾸면 {moved(m[1])}."),
                     (r"–COO⁻ 를 0\.38 eV 옮기면 차가 ([+-][\d.]+) eV 가 된다", lambda m: f"–COO⁻ 쪽에서 0.38 eV 를 덜어 내 보면 {moved(m[1])}."),
                     (r"Zn 반지름을 1\.39 Å 로 바꾸고 –COO⁻ 를 0\.30 eV 옮기면 차가 ([+-][\d.]+) eV 가 된다", lambda m: f"Zn 의 반지름을 {nb('1.39 Å')} 으로 바꾸고 –COO⁻ 쪽에서 0.30 eV 를 덜어 내 보면 {moved(m[1])}."),
                     (r"(Zn 반지름을 1\.39 Å 로 바꾸면|–COO⁻ 를 0\.38 eV 옮기면|Zn 반지름을 1\.39 Å 로 바꾸고 –COO⁻ 를 0\.30 eV 옮기면) 자유 에너지의 차가 [+-][\d.]+ eV 가 되어 부호가 바뀐다", lambda m: {"Z": f"물 모형에 넣는 Zn 의 반지름을 {nb('1.39 Å')} 으로 바꾸면", "–": "–COO⁻ 쪽에서 0.38 eV 를 덜어 내 보면", "고": f"Zn 의 반지름을 {nb('1.39 Å')} 으로 바꾸고 –COO⁻ 쪽에서 0.30 eV 를 덜어 내 보면"}["고" if "바꾸고" in m[1] else m[1][0]] + " 자유 에너지가 가리키는 쪽이 바뀐다."),
                     (r"G 가 똑같은 다른 구조가 있다 .+", lambda m: "자유 에너지가 똑같은 다른 모양이 있다. 확인 계산은 고른 모양으로만 해서, 어느 것을 골라도 같은 답인지 볼 수 없다.")))


scope = lambda t: f"반복 단위 셋의 토막, 곁가지가 번갈아 놓인 PAA, 계산이 흔들리는 폭 {t['폭']:.2f} eV"      # 등록이 허락한 문장에 붙는 조건


def compare(x, p, q, P, said, beside=True):
    """바인더 둘의 답 → 한 문단. 값이 없으면 까닭만. beside = 함께 적을 말을 여기서 붙이나 (요약에서는 끝에 한 번만 적는다)."""
    t = P[x, p, q]; w = low(t); tail = (" " + UNSURE) * bool(beside and t["함께_적는_말"]) + " 더 낮은 꼴 (더 안정한 모양) 이 남아 있을 수 있는 짝이다." * bool(t["표지"])
    if t["말"] == I.HOLD:
        return f"{with_(NAME[p], '와')} {with_(NAME[q], '는')} {ION[x]} 로 견주지 않는다. {many([k for k in (p, q) if said[x, k][2] == I.HOLD], '에서')} 답을 미뤘기 때문이다."
    if t["말"] == I.SKIP:
        return f"{with_(NAME[p], '와')} {with_(NAME[q], '는')} {ION[x]} 로 견줄 값이 없다. {many([k for k in (p, q) if said[x, k][2] == I.NONE], '에서')} {ION[x]} 와 이어지는 접촉을 찾지 못했기 때문이다."
    if w and (p, q) == ZN and w[0] == ZN[1]:
        return f"–COO⁻ 에 Zn²⁺ 가 붙으면 {ION[x]} 와의 결합 에너지가 {mag(t['차']['E'])} eV 낮아진다 ({scope(t)})." + tail
    if w:
        return f"{ION[x]} 와의 접촉은 {with_(NAME[w[0]], '가')} {NAME[w[1]]} 보다 {mag(t['차']['E'])} eV 유리하다 ({scope(t)})." + tail
    return f"{with_(NAME[p], '와')} {with_(NAME[q], '는')} {ION[x]} 와의 접촉으로 갈리지 않는다. " + " ".join(why_two(s, t) for s in t["까닭"]) + tail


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
<dt>문턱</dt><dd>이보다 작은 값은 말하지 않기로 계산하기 전에 정한 폭. 토막도 요오드도 전하가 없으면 0.05 eV, 한쪽이라도 전하를 띠면 0.10 eV 다. 시작 모양을 두 번 따로 찾아 나온 어긋남이 더 넓으면 그것을 쓴다.</dd>
<dt>접촉이 유리하다</dt><dd>에너지와 자유 에너지가 둘 다 문턱보다 더 내려갈 때만 쓰는 말. 둘 다 문턱보다 더 올라가면 ‘불리하다’, 이완한 모양이 모두 떨어지면 ‘이어지는 접촉을 찾지 못했다’, 나머지는 ‘가르지 못했다’ 로 적는다.</dd>
<dt>eV</dt><dd>에너지의 단위. 0.05 eV 가 다르면 실온에서 평형 상수가 일곱 배쯤 달라진다.</dd>
</dl>"""


def body(r, date, day):
    T, P = ready(r); said = {k: say(*k, t) for k, t in T.items()}; left = {x: [p for p in NAME if said[x, p][2] not in (I.NONE, I.HOLD)] for x in ION}; even = {x: [p for p in left[x] if T[x, p]["말"] == I.EVEN] for x in ION}
    wide = max((w for x in ION for p in left[x] for w in T[x, p]["결합"]["폭들"]), default=None)
    # 요약
    found = ["아래는 분자 덩어리와 연속 용매 (r2SCAN-3c · SMD18) 로 계산한 것이다.", gather("i3", said), gather("i2", said)]; STAR = False
    for x in ION:                                                         # PVDF 와 견준 것 — I₃⁻ 도 I₂ 도
        vs = [(q, P[x, "pvdf", q]) for _, q in MAIN]; parts = [f"{with_(NAME[q], '에서')} {mag(t['차']['E'])}{'*' * bool(t['표지'])} eV {'더' if low(t)[0] == q else '덜'} 유리하" for q, t in vs if low(t)]; STAR |= any(t["표지"] for _, t in vs if low(t))
        if parts:
            found.append(f"PVDF 와 견주면 {ION[x]} 와의 접촉은 " + "고, ".join(parts) + "다.")
        elif all(t["말"] == I.TIE for _, t in vs):
            found.append(f"PVDF 와 PAA 는 {ION[x]} 와의 접촉으로 갈리지 않는다.")
    z = P[("i3", *ZN)]
    if low(z) and low(z)[0] == ZN[1]:
        found.append(compare("i3", *ZN, P, said, beside=False))
    if T["i3", I.ION]["함께_적는_말"] or any(P["i3", *k]["함께_적는_말"] for k in (("pvdf", I.ION), ZN)):      # 요약에 적힌 말 가운데 –COO⁻ 와 I₃⁻ 가 맞닿은 쪽이 불리하다 · 덜 유리하다는 것이 있다
        found.append("–COO⁻ 와 I₃⁻ 처럼 " + UNSURE)
    if STAR:
        found.append("(* 더 낮은 꼴, 곧 더 안정한 모양이 남아 있을 수 있다.)")
    # 요오드종마다의 절
    fig, part = 0, {}
    for x, en, word in (("i3", "I₃⁻", "iodide"), ("i2", "I₂", "iodine")):
        s = [f'<h2 id="{x}">{ION[x]} 와 바인더의 접촉</h2>']
        if left[x]:
            mark_ = " An asterisk marks a fragment for which a lower-energy shape may remain." * any(T[x, p]["표지"] for p in left[x]); s.append(f"""<figure>
<!-- zn_draw:touch_{word} -->
<!-- /zn_draw -->
<figcaption>Figure {fig + 1}. {en} next to each binder fragment, relaxed in water. The contact written below each shape is the tightest one. All are drawn at one scale.{mark_}</figcaption>
</figure>
<figure>
<!-- zn_draw:held_{word} -->
<!-- /zn_draw -->
<figcaption>Figure {fig + 2}. Energy and free energy change when {en} touches each binder fragment. Negative means lower than when they are apart. Bands were fixed beforehand as too close to call. {'Every contact shown passed every check.' if not even[x] else 'The dots are grey because no claim is made for any of these contacts.' if len(even[x]) == len(left[x]) else 'A coloured dot marks a contact that passed every check. A grey dot marks one for which no claim is made.'}{mark_}</figcaption>
</figure>"""); fig += 2
        s.append('<ul class="answers">\n' + "\n".join(f"<li><strong>{NAME[p]}</strong> — " + " ".join([said[x, p][0], *said[x, p][1]]) + "</li>" for p in NAME) + "\n</ul>")
        part[x] = "\n".join(s)
    # 둘씩
    star = lambda t: "*" * bool(t["표지"]); note = '\n<p>* 더 낮은 꼴 (더 안정한 모양) 이 남아 있을 수 있다.</p>'
    cell = lambda t: ("미룬다" if t["말"] == I.HOLD else "견줄 값이 없다" if t["말"] == I.SKIP else "갈리지 않는다" if not low(t) else f"{with_(NAME[low(t)[0]], '가')} {mag(t['차']['E'])} eV 유리하다") + star(t)
    ks = list(NAME); pairs = "\n".join(f'<tr><th scope="row">{with_(NAME[p], "와")} {NAME[q]}</th>' + "".join(f'<td data-k="{ION[x]}">{cell(P[x, p, q])}</td>' for x in ION) + "</tr>" for i, p in enumerate(ks) for q in ks[i + 1:])
    main = "".join(f"\n<p>{compare('i3', p, q, P, said)}</p>" for p, q in (*MAIN, ZN) if (p, q) == ZN or not low(P["i3", p, q]))
    # 확인
    rows = []
    for x in ION:
        for p in NAME:
            t = T[x, p]; c = I.checks(t["결합"], p, x) if p in left[x] else None
            rows.append(f'<tr><th scope="row">{with_(ION[x], "와")} {NAME[p]}{star(t)}</th>' + ("".join(f'<td data-k="{re.sub("<[^>]+>", "", LAB[n])}" class="num{" na" * (v is None)}">{"—" if v is None else num(v) + ("" if y else ' <span class="off nb">막힘</span>')}</td>' for n, v, y in c) if c else f'<td data-k="에너지">{nb("미룸" if t["말"] == I.HOLD else "떨어짐")}</td>' + "".join(f'<td data-k="{re.sub("<[^>]+>", "", LAB[n])}" class="num na">—</td>' for n in list(LAB)[1:])) + "</tr>")
    checks = "\n".join(rows); g = r["기준"]
    gauge = "I₂ 와 I⁻ 가 만나 I₃⁻ 가 되는 반응은 물속에서 잰 값이 있다" + ' <a class="ref" href="#ref-3">[3]</a>. ' + f"자유 에너지로 {num(g['잰_값'])} eV 다. 우리 방법은 {num(g['ΔG'])} eV 를 냈다. " + (
        "0.10 eV 안에서 맞아서, 같은 토막의 I₂ 와 I₃⁻ 를 나란히 놓고 볼 수 있다." if g["된다"] else "0.10 eV 넘게 어긋나서, I₂ 의 값과 I₃⁻ 의 값은 서로 견주지 않는다. 같은 요오드종에서 바인더끼리만 견준다.")
    d2, d1 = r["사슬_둘"]["둘이_감쌀_때 (2 L + I₃⁻)"], r["사슬_둘"]["둘째_사슬을_더할_때"]; two = ""
    if d2 is not None or r["사슬_둘"]["까닭"]:
        two = '\n<h2 id="two">사슬 둘이 감싸면</h2>\n<p>–COOH 꼴의 PAA 사슬 둘이 I₃⁻ 를 양쪽에서 감싸는 모양도 하나 계산했다. ' + (
            "이완하는 동안 그 모양이 남지 않아 값을 내지 않았다." if d2 is None else f"따로 있을 때보다 에너지가 {mag(d2)} eV {'낮다' if d2 < 0 else '높다'}." + (f" 사슬 하나가 이미 닿아 있을 때 둘째 사슬이 더하는 몫은 {num(d1)} eV 다." if d1 is not None else "")
            + " 시작 모양을 하나만 보았고 사슬끼리의 수소 결합도 섞여 있어서, 이 값으로는 유리한지 말하지 않는다.") + "</p>\n"
    s6 = "오늘 나왔다"; W2 = [t["폭"] for t in P.values() if t["폭"] is not None]; flag = lambda L: note if any(t["표지"] for t in L) else ""
    near_ = "\n<p>I₃⁻ 칸에서 –COO⁻ 꼴의 PAA 가 덜 유리하다고 적은 짝에서는, " + UNSURE + "</p>" if any(t["함께_적는_말"] for t in P.values()) else ""
    same_ = "\n<p>갈리지 않는다는 것은 두 값이 같다는 뜻이 아니다. 이 계산과 탐색 범위로는 어느 쪽의 접촉이 더 유리한지 구분할 수 없다는 뜻이다.</p>" if any(t["말"] == I.TIE for t in P.values()) else ""
    gap2 = f"\n<p>두 값을 뺄 때 거는 폭은 많아야 {max(W2):.2f} eV 다. 시작 모양을 두 번 따로 찾아 나온 어긋남을 모은 것이고, 이 폭이 문턱보다 넓은 짝에서는 이 폭을 문턱으로 썼다.</p>" if W2 else ""
    return f"""<body>
<main>

<h1>Zn 분리막 바인더 계산 {day}일차 — <span class="nb">요오드와</span> <span class="nb">바인더의</span> 접촉은 유리한가</h1>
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
<p>충전한 양극에서는 I₂ 가 생기고, I₂ 는 I⁻ 를 만나 I₃⁻ 가 된다. 이 요오드가 분리막을 지나 아연 음극에 닿으면 저장한 전기를 그만큼 잃는다. 요오드가 분리막의 바인더에 닿았을 때 안정한지에 따라 지나가는 길이 달라질 수 있다.</p>
<p>물음은 둘이다. 음전하를 띤 –COO⁻ 와 같은 음전하의 I₃⁻ 가 닿는 것은 불리한가. 전해질에 가득한 Zn²⁺ 가 그 –COO⁻ 에 붙으면 답이 바뀌나.</p>
<p class="eq">바인더 + I₃⁻ → 바인더·I₃⁻</p>
<p>선행 연구 둘은 바인더 쪽의 전하에 따라 I₃⁻ 의 에너지가 크게 달라진다고 했다. MOF 에 카복실기를 달면 −0.93 eV 에서 +0.41 eV 로 바뀌었고 <a class="ref" href="#ref-1">[1]</a>, 음전하, 중성, 양전하인 바인더에서는 +0.94, −0.69, −3.24 eV 였다 <a class="ref" href="#ref-2">[2]</a>. 둘 다 물을 넣지 않은 계산이다. 물은 전하 사이의 힘을 크게 줄이므로 우리는 물속에서 계산했고, 크기를 이 값들과 견주지 않는다.</p>

{part['i3']}

{part['i2']}

<p>짝마다 시작 모양을 수백 개씩 만들어 가장 안정한 것을 골랐다. {'두 묶음으로 나눠 따로 찾았고, 두 답은 많아야 ' + f'{wide:.2f}' + ' eV 어긋났다.' if wide is not None else '두 묶음으로 나눠 따로 찾았다.'}</p>

<h2 id="pairs">바인더끼리 견주면</h2>
<p>같은 요오드종에서 두 토막의 결합 에너지를 뺀 차이다. 한쪽이 더 유리하다는 말은 그 접촉이 유리하다는 말과 다르다. 유리한지는 위의 답을 본다.</p>
<table class="values">
<thead><tr><th scope="col">견준 둘</th><th scope="col">I₃⁻</th><th scope="col">I₂</th></tr></thead>
<tbody>
{pairs}
</tbody>
</table>{flag(P.values())}{near_}{same_}{gap2}{main}

<h2 id="checks">조건을 바꿔도 같은 답인가</h2>
<p>‘유리하다’ 와 ‘불리하다’ 는 아래의 확인을 모두 넘을 때만 적는다. 이 규칙은 값을 보기 전에 정했다. 값의 단위는 eV 이고, 음수면 닿아 있는 쪽이 낮다.</p>
<table class="values">
<thead><tr><th scope="col">닿은 둘</th>{''.join(f'<th scope="col">{v}</th>' for v in LAB.values())}</tr></thead>
<tbody>
{checks}
</tbody>
</table>{flag(T.values())}
<p>‘막힘’ 은 값이 문턱을 넘지 못했거나 부호가 바뀐 것이다. 오른쪽 두 칸은 에너지와 자유 에너지 가운데 문턱에 가까운 쪽을 옮긴 값이다. –COO⁻ 에서 0.38 eV 를 덜어 내는 것은 답이 버티는지 흔들어 보는 것이다. 우리 방법이 아연과 아세트산 이온의 결합을 실험 <a class="ref" href="#ref-4">[4]</a> 보다 그만큼 세게 냈기 때문에 (2일차) 그 크기를 빌렸고, 요오드에서 잰 어긋남은 아니다. 맨 –COO⁻ 와의 접촉이 유리하다는 말과 다른 토막보다 더 유리하다는 말은, 가정한 이 흔들림을 덜어 내도 남을 때만 쓴다. 잰 오차의 한계가 아니라 결론이 버티는지 보는 값이다.</p>
<p>{gauge}</p>
{two}
<h2 id="limits">이 값이 말하지 않는 것</h2>
<ul>
<li>PAA 가 요오드의 이동을 막는다는 것을 보인 계산이 아니다. 분리막을 지나는 양이나 속도는 계산하지 않았다.</li>
<li>접촉이 불리하다거나 찾지 못했다는 말은 밀어내는 힘을 쟀다는 뜻이 아니다. 2 M ZnSO₄ 에 가득한 이온들이 전하를 가리는 몫도 모형에 들어 있지 않다.</li>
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
<li><strong>표 다섯 장 (CSV)</strong> — 토막마다의 결합 에너지와 답과 본 모양의 수, 바인더 둘씩 견준 답, 확인마다의 값, 닿은 원자와 거리, 구조 목록. 엑셀이나 Origin 에서 열린다.</li>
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

    def page(change=None, seal=True, **k):
        f, o = os.path.join(tmp, "r.json"), os.path.join(tmp, "p.html"); after = k.pop("after", None); d = I.toy_closed(change, **k); after and after(d); json.dump(d if seal else {a_: b_ for a_, b_ in d.items() if a_ != "확정"}, open(f, "w", encoding="utf-8"), ensure_ascii=False)
        if os.path.exists(o): os.remove(o)
        p = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), f, o, "2026-01-01", "--day", "9", "--where", w], capture_output=True, text=True)
        t = open(o, encoding="utf-8").read() if os.path.exists(o) else ""
        return p.returncode, re.sub(r"\s+", " ", re.sub("<[^>]+>", "", t[t.index("<body"):] if t else "")), p.stderr + p.stdout, t
    BAD = ("셔틀", "밀려", "밀어낸다", "밀어냈다", "투과", "붙잡", "우수", "가장 좋은", "억제", "더 세게 붙", "에 붙는다", "None", "nan", "안에서는 는", "PAA에", "PVDF에", "셀룰로스 에", "셀룰로스 는", "셀룰로스 가", "셀룰로스 와")
    UN = " — 유리한지 불리한지 가르지 못했다."
    five = lambda x, **q: {f"{x}_{p}": dict(q) for p in NAME}
    for name, k, must, no in (
            ("바탕", {}, ["I₃⁻ 와 바인더의 접촉은 Zn²⁺ 가 붙은 PAA 에서 유리하다. PVDF, –COOH 꼴의 PAA, –COO⁻ 꼴의 PAA, 셀룰로스에서는 유리한지 불리한지 가르지 못했다.", "I₂ 와 바인더의 접촉이 유리한지 불리한지는 다섯 토막 어디에서도 가르지 못했다.", "Zn²⁺ 가 붙은 PAA — 접촉이 유리하다. 닿으면 에너지는 0.42 eV, 자유 에너지는 0.17 eV 내려간다.",
                       "PVDF 와 견주면 I₃⁻ 와의 접촉은 –COOH 꼴의 PAA 에서 0.06 eV 더 유리하고, –COO⁻ 꼴의 PAA 에서 0.21 eV 덜 유리하고, Zn²⁺ 가 붙은 PAA 에서 0.24 eV 더 유리하다.", "PVDF 와 PAA 는 I₂ 와의 접촉으로 갈리지 않는다.", "–COO⁻ 에 Zn²⁺ 가 붙으면 I₃⁻ 와의 결합 에너지가 0.45 eV 낮아진다 (반복 단위 셋의 토막, 곁가지가 번갈아 놓인 PAA, 계산이 흔들리는 폭 0.03 eV).",
                       "아래는 분자 덩어리와 연속 용매 (r2SCAN-3c · SMD18) 로 계산한 것이다.", "요오드가 갈라진 모양이 몇이었는지는 앞 단계에서 따로 재지 않았다.", "두 값이 같다는 뜻이 아니다", "A coloured dot marks a contact that passed every check. A grey dot marks", "가정한 이 흔들림을 덜어 내도 남을 때만 쓴다. 잰 오차의 한계가 아니라",
                       "PVDF" + UN + " 닿으면 에너지는 0.18 eV 내려가지만 자유 에너지는 +0.12 eV 다. 닿은 쪽이 유리하다고 할 만큼 내려가지 않는다.", "닿을 때의 에너지가 +0.03 eV 로, 말하기로 한 문턱 0.10 eV 안이다.",
                       "닿으면 에너지는 0.62 eV, 자유 에너지는 0.30 eV 내려간다. 그런데 –COO⁻ 쪽에서 0.38 eV 를 덜어 내 보면 자유 에너지가 +0.08 eV 가 된다.", "우리 방법은 −0.15 eV 를 냈다. 0.10 eV 안에서 맞아서", "따로 있을 때보다 에너지가 0.35 eV 낮다. 사슬 하나가 이미 닿아 있을 때 둘째 사슬이 더하는 몫은 −0.11 eV 다.",
                       "두 답은 많아야 0.02 eV 어긋났다", "두 값을 뺄 때 거는 폭은 많아야 0.03 eV 다", "요오드에서 잰 어긋남은 아니다", "계산이 흔들리는 폭 0.03 eV). –COO⁻ 와 I₃⁻ 처럼 " + UNSURE, "계산이 흔들리는 폭 0.03 eV). " + UNSURE, "I₃⁻ 칸에서 –COO⁻ 꼴의 PAA 가 덜 유리하다고 적은 짝에서는, " + UNSURE], ["접촉이 불리하다. 닿으면", "떨어짐", "남아 있을 수", "서로 견주지 않는다", "미룬다", "*", "asterisk"]),
            ("다 못 가름", dict(i3_zn_paa3rr_m=dict(g=-0.04)), ["I₃⁻ 와 바인더의 접촉이 유리한지 불리한지는 다섯 토막 어디에서도 가르지 못했다.", "Zn²⁺ 가 붙은 PAA" + UN + " 닿으면 에너지는 0.42 eV 내려가지만 자유 에너지는 −0.04 eV 다."], ["PAA 에서 유리하다.", "PAA — 접촉이"]),
            ("불리함", dict(i3_paa3rr_m=dict(e=0.33, g=0.57)), ["I₃⁻ 와 바인더의 접촉은 Zn²⁺ 가 붙은 PAA 에서 유리하다. –COO⁻ 꼴의 PAA 에서는 불리하다. PVDF, –COOH 꼴의 PAA, 셀룰로스에서는", "–COO⁻ 꼴의 PAA — 접촉이 불리하다. 닿으면 에너지는 0.33 eV, 자유 에너지는 0.57 eV 올라간다. 닿은 모양이 남기는 했다. 밀어내는 힘을 잰 것은 아니다. " + UNSURE, "결합 에너지가 0.75 eV 낮아진다"], []),
            ("비싼 방법이 막음", dict(i3_zn_paa3rr_m=dict(hy=0.05)), ["닿으면 에너지는 0.42 eV, 자유 에너지는 0.17 eV 내려간다. 그런데 더 비싼 방법으로 다시 셈하면 부호가 뒤집힌다.", "+0.05 막힘"], ["PAA 에서 유리하다."]),
            ("반지름이 막음", dict(i3_zn_paa3rr_m=dict(rz=-0.20)), ["그런데 물 모형에 넣는 Zn 의 반지름을 1.39 Å 으로 바꾸면 자유 에너지가 +0.05 eV 가 된다."], ["PAA 에서 유리하다."]),
            ("둘이 막음", dict(i3_zn_paa3rr_m=dict(rz=-0.20, hy=0.05)), ["그런데 더 비싼 방법으로 다시 셈하면 부호가 뒤집힌다. 물 모형에 넣는 Zn 의 반지름을"], ["부호가 뒤집힌다. 그런데"]),
            ("같은 자유 에너지", dict(same=("i3_zn_paa3rr_m",)), ["자유 에너지는 0.17 eV 내려간다. 그런데 자유 에너지가 똑같은 다른 모양이 있다. 확인 계산은 고른 모양으로만 해서", "Zn²⁺ 가 붙은 PAA 는 I₃⁻ 와의 접촉으로 갈리지 않는다. 자유 에너지가 똑같은 다른 모양이 있다."], ["PAA 에서 유리하다.", "낮아진다"]),
            ("옮긴 뒤의 자유 에너지", dict(i3_paa3rr_m=dict(e=-1.0, g=-0.10), i3_zn_paa3rr_m=dict(e=-0.30, g=0.10)), ["–COO⁻ 쪽에서 0.38 eV 를 덜어 내 보면 자유 에너지가 가리키는 쪽이 바뀐다."], []),
            ("에너지만 올라감", dict(i3_paa3rr_m=dict(e=0.30, g=0.05)), ["닿으면 에너지는 0.30 eV 올라가는데 자유 에너지는 +0.05 eV 다. 두 값이 같은 답을 주지 않는다."], ["PAA 에서는 불리하다"]),
            ("맨 이온에 유리", dict(i2_paa3rr_m=dict(e=-0.95, g=-0.60)), ["I₂ 와 바인더의 접촉은 –COO⁻ 꼴의 PAA 에서 유리하다. PVDF"], []),
            ("하나가 떨어짐", dict(gone=("i3_paa3rr_m",)), ["–COO⁻ 꼴의 PAA 에서는 찾지 못했다.", "–COO⁻ 꼴의 PAA — 이어지는 접촉을 찾지 못했다. 이완해 본 모양은 12개이고, 남은 것 0개, 5 Å 밖으로 떨어진 것 12개, 다른 모양이 된 것 0개, 계산이 실패한 것 0개다. 떨어졌다는 것만으로 서로 민다고 말할 수는 없다.", "PVDF 와 –COO⁻ 꼴의 PAA 는 I₃⁻ 로 견줄 값이 없다. –COO⁻ 꼴의 PAA 에서 I₃⁻ 와 이어지는 접촉을 찾지 못했기 때문이다.", "떨어짐"], ["결합 에너지가 0.45", UNSURE]),
            ("다 떨어짐", dict(gone=tuple(f"i2_{p}" for p in NAME)), ["I₂ 와 이어지는 접촉은 다섯 토막 어디에서도 찾지 못했다."], ["Figure 3"]),
            ("폭을 못 잼", dict(blind=("i3_zn_paa3rr_m",)), ["Zn²⁺ 가 붙은 PAA 에서는 답을 미룬다.", "PVDF 와 Zn²⁺ 가 붙은 PAA미룬다", "Zn²⁺ 가 붙은 PAA — 답을 미룬다. 시작 모양을 두 번 따로 찾았는데 한 번에서만 닿은 모양이 남아서, 이 값이 얼마나 확실한지 재지 못했다.", "PVDF 와 Zn²⁺ 가 붙은 PAA 는 I₃⁻ 로 견주지 않는다. Zn²⁺ 가 붙은 PAA 에서 답을 미뤘기 때문이다.", "미룸", "미룬다"], ["0.42", "결합 에너지가 0.45", "떨어짐"]),
            ("섞임", dict(mixed=("i3_pvdf",)), ["PVDF — 답을 미룬다. 이완해 본 모양 12개 가운데 10개는 5 Å 밖으로 떨어졌고, 다른 모양이 된 것이 2개 섞여 있다. 이완해 본 모양 가운데 요오드가 갈라진 것이 2개 있어서 뺐다."], ["PVDF 와 견주면 I₃⁻"]),
            ("PVDF 와 안 갈림", dict(i3_pvdf=dict(e=-0.24), i3_paa3rr_m=dict(e=-0.20, g=0.1), i3_zn_paa3rr_m=dict(e=-0.30, g=0.0)), ["PVDF 와 PAA 는 I₃⁻ 와의 접촉으로 갈리지 않는다.", "PVDF 와 –COOH 꼴의 PAA 는 I₃⁻ 와의 접촉으로 갈리지 않는다. 차이가 0.00 eV 로, 말하기로 한 문턱 0.05 eV 를 넘지 않는다."], ["PVDF 와 견주면 I₃⁻", UNSURE]),
            ("짝의 까닭", dict(i3_paa3rr_h=dict(e=-0.60, g=0.20, hy=-0.05), i3_zn_paa3rr_m=dict(rz=-0.10)), ["에너지와 자유 에너지가 서로 다른 쪽을 가리킨다. 더 비싼 방법으로 다시 셈하면 유리한 쪽이 바뀐다.", "물 모형에 넣는 Zn 의 반지름을 1.39 Å 으로 바꾸면 유리한 쪽이 바뀐다."], []),
            ("짝의 보정", dict(i3_paa3rr_m=dict(e=-0.60, g=-0.20)), ["–COO⁻ 쪽에서 0.38 eV 를 덜어 내 보면 차이가 0.04 eV 로 줄어 문턱을 넘지 못한다."], []),
            ("짝의 두 보정", dict(i3_paa3rr_m=dict(e=-1.0, g=-0.8), i3_zn_paa3rr_m=dict(rz=-0.65)), ["Zn 의 반지름을 1.39 Å 으로 바꾸고 –COO⁻ 쪽에서 0.30 eV 를 덜어 내 보면 차이가 0.05 eV 로 줄어 문턱을 넘지 못한다."], ["낮아진다"]),
            ("Zn 이 높임", dict(i3_paa3rr_m=dict(e=-1.2, g=-0.9)), ["I₃⁻ 와의 접촉은 –COO⁻ 꼴의 PAA 가 Zn²⁺ 가 붙은 PAA 보다 0.78 eV 유리하다 (반복 단위 셋의 토막"], ["낮아진다", UNSURE]),
            ("잰 값과 어긋남", dict(tri=-0.40), ["우리 방법은 −0.40 eV 를 냈다. 0.10 eV 넘게 어긋나서, I₂ 의 값과 I₃⁻ 의 값은 서로 견주지 않는다."], ["나란히 놓고"]),
            ("표지", dict(mark=("i2_paa3rr_h",)), ["–COOH 꼴의 PAA" + UN + " 닿으면 에너지는 0.22 eV 내려가지만 자유 에너지는 +0.07 eV 다. 닿은 쪽이 유리하다고 할 만큼 내려가지 않는다. 더 낮은 꼴 (더 안정한 모양) 이 남아 있을 수 있다.", "I₂ 와 –COOH 꼴의 PAA*", "* 더 낮은 꼴 (더 안정한 모양) 이 남아 있을 수 있다.", "at one scale. An asterisk marks", "for any of these contacts. An asterisk marks"], ["(* 더 낮은", "I₃⁻ 와 –COOH 꼴의 PAA*"]),
            ("토막의 표지", dict(mark=("zn_paa3rr_m",)), ["I₃⁻ 와 Zn²⁺ 가 붙은 PAA*", "I₂ 와 Zn²⁺ 가 붙은 PAA*", "Zn²⁺ 가 붙은 PAA 가 0.24 eV 유리하다*", "계산이 흔들리는 폭 0.03 eV). 더 낮은 꼴 (더 안정한 모양) 이 남아 있을 수 있는 짝이다.", "Zn²⁺ 가 붙은 PAA 에서 0.24* eV 더 유리하다", "(* 더 낮은 꼴, 곧 더 안정한 모양이 남아 있을 수 있다.)"], []),
            ("갈라진 진 후보", dict(split={"i3_cell": 3}), ["이완해 본 모양 가운데 요오드가 갈라진 것이 3개 있어서 뺐다."], []),
            ("토막과 결합한 진 후보", dict(split={"i2_cell": 1}, joined={"i2_cell": 2}), ["이완해 본 모양 가운데 요오드가 갈라진 것이 1개, 토막과 화학 결합을 한 것이 2개 있어서 뺐다."], []),
            ("사슬 둘이 안 남음", dict(two=None), ["이완하는 동안 그 모양이 남지 않아 값을 내지 않았다."], ["둘째 사슬이 더하는"]),
            ("넓은 폭", dict(i3_zn_paa3rr_m=dict(w=0.31)), ["많아야 0.31 eV 어긋났다", "자유 에너지는 −0.17 eV 다", "두 값을 뺄 때 거는 폭은 많아야 0.32 eV 다"], ["PAA 에서 유리하다."])):
        rc, t, e, raw = page(**k); miss, bad = [m for m in must if m not in t], [m for m in [*no, *BAD] if m in t]
        ok(rc == 0 and not miss and not bad, f"갈래 — {name}" + ("" if rc == 0 and not miss and not bad else f" · 없는 말 {miss} · 있으면 안 되는 말 {bad} {e[-300:]}"))
        gone = len(k.get("gone", ())) == 5
        ok("@@" not in raw and raw.count("<!-- zn_draw:") == (2 if gone else 4) and raw.count("<!-- zn_pack -->") == 1 and raw.count("<dt>") == 8 and raw.count('class="state ready">끝<') == 3 and raw.count("<tr>") == raw.count("</tr>") == 30 and raw.count("<li>") == raw.count("</li>") - 5 and raw.count("이 남아 있을 수 있다.</p>") == 2 * bool(k.get("mark"))
           and 0 < t.index("먼저 알아 둘 말") < t.index("왜 이 값을 보나") and "9일차 — 요오드와 바인더의 접촉은 유리한가" in t, f"　　 {name}: 자리와 표가 온전하다")
    t0 = page()[1]
    ok(t0.count("–COO⁻ 에 Zn²⁺ 가 붙으면 I₃⁻ 와의 결합 에너지가") == 2 and "I₃⁻ 와의 접촉은 –COOH 꼴의 PAA 가 PVDF 보다" not in t0, "Zn²⁺ 의 몫은 요약과 본문에 한 번씩 · 표에 있는 짝은 글로 되풀이하지 않는다")
    ok([t0.count(UNSURE), page(i3_paa3rr_m=dict(e=0.33, g=0.57))[1].count(UNSURE), page(i2_paa3rr_m=dict(e=0.33, g=0.57), i3_paa3rr_m=dict(e=-1.2, g=-0.9))[1].count(UNSURE)] == [3, 4, 0] and t0.split("아직 모르는 것.")[0].count(UNSURE) == 1, "재지 않았다는 말: 요약에 한 번 · 표 아래 한 번 · 그 말 옆마다 · I₂ 와의 접촉에는 붙지 않는다")
    ok(page(i3_paa3rr_m=dict(e=-1.2, g=-0.9))[1].count("–COO⁻ 꼴의 PAA 가 Zn²⁺ 가 붙은 PAA 보다 0.78 eV 유리하다") == 1, "Zn²⁺ 가 붙어 오히려 높아졌으면 본문에만 적는다")
    t1 = page(gone=("i3_pvdf",))[1]; ok("I₃⁻ 와의 접촉으로 갈리지 않는다. 차이" not in t1 and "PVDF 와 PAA 는 I₃⁻" not in t1 and "PVDF 와 견주면 I₃⁻" not in t1 and t1.count("PVDF 에서 I₃⁻ 와 이어지는 접촉을 찾지 못했기 때문이다") == 3, "PVDF 에서 떨어지면 견줄 값이 없다고만 적는다")
    ok("Zn 의 반지름을 1.39 Å 으로 바꾸면 에너지가 +0.05 eV 가 된다." in page(i3_zn_paa3rr_m=dict(e=0.40, g=0.50, rz=0.05))[1], "올라간 결합은 두 값 가운데 낮은 쪽을 옮겨 본 것이라고 적는다")
    ok("Zn 의 반지름을 1.39 Å 으로 바꾸면 차이가 0.05 eV 로 줄어 문턱을 넘지 못한다." in page(i3_pvdf=dict(e=-0.60, g=-0.30), i3_zn_paa3rr_m=dict(rz=-0.55))[1], "차이가 줄어든 것을 뒤집혔다고 적지 않는다")
    ok("따로 있을 때보다 에너지가 0.20 eV 높다." in page(two=0.2)[1], "사슬 둘: 올라간 값은 높다고 적는다")
    say_ = {k: "—" for k in ("NEXT", "S3", "S4", "T4", "S5", "T5")}; json.dump({**say_, "T3": "끝"}, open(w, "w")); a_ = page(); json.dump(say_, open(w, "w")); b_ = page(); json.dump({**say_, "T3": "—"}, open(w, "w"))
    ok(a_[3].count('class="state ready">끝<') == 4 and b_[0] == 1 and "글이 빈 자리: ['@@T3@@']" in b_[2] and not b_[3], "단계 표: 끝난 단계는 색을 달리 하고, 글이 빠진 자리가 있으면 짓지 않는다")
    for name, k, word in (("확정 기록이 아님", dict(seal=False), "확정 기록이 아니다"), ("못 낸 단일점", dict(broken=("cell",)), "고치거나 손으로 볼 것"), ("홀로인 요오드종이 달라짐", dict(change=lambda d: d["앞_단계와의_차_eV"].update(i2=0.0021)), "앞 단계의 것과 다르다"), ("못 쓰게 된 기록", dict(after=lambda d: d.update(무효={"까닭": "x"})), "못 쓰게 된"), ("손댄 기록", dict(after=lambda d: d["토막"][0].update(문턱=9.0)), "지문이 다르다"), ("앞 단계와의 차가 빈칸", dict(change=lambda d: d["앞_단계와의_차_eV"].update(i2=None)), "앞 단계의 것과 다르다"),
                          ("고친 말", dict(change=lambda d: d["토막"][0].update(말=I.GOOD, 까닭=[])), "적힌 말이 값과"), ("고친 짝", dict(change=lambda d: d["짝"][0].update(말=I.FRONT)), "적힌 짝이 값과"), ("빠뜨린 말", dict(change=lambda d: next(t for t in d["짝"] if t["함께_적는_말"]).update(함께_적는_말=[])), "함께 적을 말이 규칙과"), ("줄에서 빠뜨린 말", dict(i3_paa3rr_m=dict(e=0.33, g=0.57), change=lambda d: next(t for t in d["토막"] if t["함께_적는_말"]).update(함께_적는_말=[])), "함께 적을 말이 규칙과"), ("엉뚱한 데 붙은 말", dict(change=lambda d: d["토막"][0].update(함께_적는_말=[I.TOUCH])), "함께 적을 말이 규칙과"), ("고친 폭", dict(change=lambda d: d["짝"][0].update(폭=0.0)), "적힌 짝이 값과"), ("안 맞는 수", dict(gone=("i3_cell",), change=lambda d: d["토막"][4]["결합"]["수"].update(남은_것=1, 떨어진_것=11)), "센 수가 안 맞는다"), ("다른 꼴이 섞인 수", dict(gone=("i3_cell",), change=lambda d: d["토막"][4]["결합"]["수"].update(실패=1)), "센 수가 안 맞는다"),
                          ("기준이 없음", dict(change=lambda d: d.update(기준=None)), "I₂ + I⁻"), ("빠진 토막", dict(change=lambda d: d["토막"].pop()), "빠졌다"), ("두 물 모형이 어긋남", dict(change=lambda d: d["SMD18_차_eV"].update(cell=-0.02)), "SMD18 로 바꾸니")):
        rc, _, e, raw = page(**k); ok(rc == 1 and word in e and not raw, f"⛔음성: {name} → 짓지 않는다")
    rc, _, e, raw = page(change=lambda d: d["SMD18_차_eV"].update(cell=0.004, pvdf=0.0004)); ok(rc == 0 and raw and "⚠ cell: SMD18 로 바꾸면 +0.0040 eV 다르다" in e and "⚠ pvdf" not in e, "두 물 모형이 0.001 eV 넘게 다르면 짓되 알린다")
    page(); b0 = open(os.path.join(tmp, "p.html"), "rb").read(); p_ = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), os.path.join(tmp, "r.json"), os.path.join(tmp, "p.html"), "2026-01-01", "--day", "9", "--where", w], capture_output=True, text=True); ok(p_.returncode == 1 and "이미 있다" in p_.stderr and open(os.path.join(tmp, "p.html"), "rb").read() == b0, "⛔음성: 있는 페이지를 덮어쓰지 않는다")
    ok("Every contact shown passed every check." in page(**{f"i3_{p}": dict(e=-0.95, g=-0.60) for p in NAME})[1], "그림 설명: 다 유리하면 회색 점의 설명이 없다")
    try:
        why_one("모르는 말", {"E": -1.0, "G": -1.0}); ok(False, "모르는 까닭")
    except SystemExit as x:
        ok("모르는 까닭" in str(x), "⛔음성: 모르는 까닭은 그냥 옮기지 않고 멈춘다")
    shutil.rmtree(tmp); print(f"통과 {n[0]} · 실패 {n[1]}"); return 1 if n[1] else 0


def main():
    if "--selftest" in sys.argv:
        return selftest()
    ap = argparse.ArgumentParser(); ap.add_argument("reading"); ap.add_argument("out"); ap.add_argument("date"); ap.add_argument("--day", type=int, required=True); ap.add_argument("--where", required=True)
    a = ap.parse_args()
    try:
        r = Q.accept(a.reading, I.KIND)                                   # 개정 10 의 확정 기록만
    except Q.Refuse as x:
        stop(str(x))
    if os.path.exists(a.out):
        stop(f"이미 있다: {a.out}")
    b = body(r, a.date, a.day)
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
