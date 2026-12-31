#!/usr/bin/env python3
"""strip_page.py <4 단계 판독 JSON> <나갈 html> <날짜 YYYY-MM-DD> --day N --where <단계 표의 글 JSON> — 물을 하나씩 떼는 에너지를 N 일차 페이지로 짓는다 (그림은 표식만 두고 zn_draw.py fill 이 채운다).
strip_page.py --selftest
strip_page.py keep <4 단계 판독 JSON> <세트> <푼 작업 폴더> <db/structures/zn_step4_relaxed_날짜> — 종마다 답이 된 구조를 남긴다 (그림이 이것을 읽는다).
글은 판정의 갈래마다 다 갖고 있고, 숫자는 전부 판독 JSON 에서 온다. 판정이 '아직' 이거나 빈 칸이 있으면 짓지 않는다. 적힌 판정은 값에서 다시 내서 맞대 본다.
개정 10 의 규칙 21 (12-31): 첫 물을 떼는 물음은 여기서 멈춘다. 답은 '용매 모형에 따라 부호가 바뀌어 방향을 정할 수 없었다' 이고, 다시 확인한다는 말을 쓰지 않는다."""
import argparse, hashlib, html, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.join(HERE, "../../..")
sys.path.insert(0, os.path.join(HERE, ".."))
import zn_rules as Q  # noqa: E402
import zn_strip as P_  # noqa: E402  (첫 단계의 판정을 값에서 다시 낸다)


def keep(reading, root, work, dest):
    """답의 구조 (이완이 끝난 것) → dest/<종>.xyz + INDEX.json. work = 푼 폴더 (여럿이면 쉼표로). 올린 지문의 목록과 다르거나 · 구조가 없거나 · 폴더 둘에 있으면 거부한다."""
    d = json.load(open(reading, encoding="utf-8")); S = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest(); idx = {}; works = work.split(",")
    lists = {w: {x[66:].rstrip("\n"): x[:64] for x in open(os.path.join(w, "SHA256SUMS"), encoding="utf-8")} if os.path.exists(os.path.join(w, "SHA256SUMS")) else {} for w in works}
    if os.path.exists(dest):
        sys.exit(f"⛔ 이미 있다: {dest}")
    os.makedirs(dest)
    for r in d["종"]:
        n, a = r["종"], r.get("답")
        if r["남은_잡"] or not a:
            sys.exit(f"⛔ {n}: 끝난 답이 없다")
        job = f"{n}__{a['이름표']}_{'po' if a.get('잡') == 'pf' else 'opt'}"; at = [w for w in works if os.path.exists(os.path.join(w, job, job + "_final.xyz"))]
        if len(at) > 1:
            sys.exit(f"⛔ {job}: 폴더 둘에 있다")
        f, sums = (os.path.join(at[0], job, job + "_final.xyz"), lists[at[0]]) if at else ("", {})
        if not at:                                          # 앞 단계에서 받은 종 (물 다섯 + –COO⁻ · 물 · 맨 Zn) 은 세트에 든 구조
            f = os.path.join(root, "starts", f"{n}__{a['이름표']}.xyz"); job = "받은 구조"
        elif sums and sums.get(f"{job}/{job}_final.xyz") != S(f):
            sys.exit(f"⛔ {job}: 구조가 올린 지문과 다르다")
        L = open(f, encoding="utf-8").read().split("\n"); k = int(L[0]); body = "\n".join([str(k), f"{n} {job if job != '받은 구조' else 'received'} {d['세트']} ORCA 6.1.1 r2SCAN-3c smd"] + [x.rstrip() for x in L[2:2 + k]]) + "\n"
        if len(body.split("\n")) != k + 3 or any(len(x.split()) < 4 for x in body.split("\n")[2:-1]):
            sys.exit(f"⛔ {n}: 원자 수가 첫 줄과 다르다")
        open(os.path.join(dest, n + ".xyz"), "w", encoding="utf-8").write(body); idx[n] = {"파일": n + ".xyz", "잡": job, "파일_sha256": hashlib.sha256(body.encode()).hexdigest(), "원본_sha256": S(f)}
    json.dump({"schema": "zn_relaxed/v1", "_설명": "4 단계 (물을 하나씩 떼기) 에서 종마다 자유 에너지가 가장 낮은 구조. 에너지는 여기 없다 — 판독 " + os.path.basename(reading), "세트": d["세트"], "봉인": d["봉인"], "종": idx}, open(os.path.join(dest, "INDEX.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"✅ 구조 {len(idx)} 개 → {dest}")


def toy(first=(-0.22, -0.22, -0.22, -0.22, -0.11), wide=0.02, gas_hole=None, said=None):
    """만든 판독 (시험용) — first = 첫 물의 차 (물속 E · G · Zn 1.39 Å · 혼성 · 곁)."""
    sys.path.insert(0, os.path.join(HERE, "..")); import zn_strip as Z
    K = ("기체E", "물속E", "물속G", "반지름E", "혼성E"); far = []
    for line, n0, g in (("바인더 없음", 6, [1.25, 1.31, 1.92, 2.58, 3.93, 4.41]), ("–COO⁻ 있음", 5, [0.74, 0.88, 1.31, 1.72, 2.36])):
        tot = 0.0
        for i, e in enumerate(g):
            r = {"줄": line, "물": [n0 - i, n0 - i - 1], **dict.fromkeys(K, 0.6 + 0.2 * i), "기체E": None if gas_hole == (line, n0 - i) else e, "폭": [0.0, 0.0], "토막_산소": [None, None] if n0 == 6 else [1 if n0 - i > 3 else 2, 1 if n0 - i > 4 else 2]}
            tot = None if None in (tot, r["기체E"]) else tot + e; far.append(dict(r, 누적={"기체E": tot}))
    d = {"먼": dict(zip(K, (-0.5, *first[:4]))), "곁": dict.fromkeys(K, first[4])}
    return {"세트": "s", "봉인": "0" * 64, "종": [], "표": {"먼": far, "곁": [], "첫_단계의_차 (–COO⁻ 있음 − 없음)": d, "첫_단계_종의_가장_넓은_훑기_폭": wide, "첫_단계의_말": said or Z.verdict(d, wide)}}


def selftest():
    import re, shutil, subprocess, tempfile
    n = [0, 0]

    def ok(c, m):
        n[0 if c else 1] += 1; print(("  ✓ " if c else "  ⛔ ") + m)
    tmp = tempfile.mkdtemp(prefix="strip_page_"); w = os.path.join(tmp, "w.json")
    json.dump({k: "—" for k in ("NEXT", "S2", "T2", "S3", "T3", "S5", "T5", "S6", "T6")}, open(w, "w"))

    def page(**k):
        f, o = os.path.join(tmp, "r.json"), os.path.join(tmp, "p.html"); json.dump(toy(**k), open(f, "w", encoding="utf-8"), ensure_ascii=False)
        if os.path.exists(o): os.remove(o)
        p = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), f, o, "2026-01-01", "--day", "4", "--where", w], capture_output=True, text=True)
        t = open(o, encoding="utf-8").read() if os.path.exists(o) else ""
        return p.returncode, re.sub(r"\s+", " ", re.sub("<[^>]+>", "", t[t.index("<body"):] if t else "")), p.stderr + p.stdout, t
    BAD = ("한 번 더 확인", "확인한 뒤", "아직 모른다", "장벽이다", "활성화 에너지는", "무조건", "우수", "가장 좋은")
    for name, k, must, no in (
            ("작은 차이", dict(first=(-0.05, -0.06, -0.05, -0.05, -0.02)), ["가르지 못했다. 차이가 작다.", "차이가 작다. 물속의 에너지로 −0.05 eV, 자유 에너지로 −0.06 eV"], ["더 쉽게 떨어진다. 카복실기"]),
            ("엇갈린 두 값", dict(first=(-0.15, 0.03, -0.05, -0.05, -0.02)), ["서로 다른 쪽을 가리킨다", "두 값이 엇갈린다"], ["차이가 작다"]),
            ("반지름", dict(first=(-0.22, -0.20, 0.05, -0.22, -0.11)), ["돕는지는 용매 모형에 따라 부호가 바뀌어 방향을 정할 수 없었다. 기본 설정에서는 첫 물이 0.22 eV 쉽게 떨어지지만, 계산에 넣는 Zn 의 크기를 작게 잡으면 0.05 eV 어렵게 떨어진다", "이 물음은 여기서 멈춘다", "0.22 eV 쉽다", "차이가 +0.05 eV 가 된다"], ["다섯 조건에서 모두"]),
            ("다른 방법", dict(first=(-0.22, -0.20, -0.2, -0.04, -0.11)), ["계산법을 바꾸면 답이 바뀐다", "차이가 −0.04 eV"], ["다섯 조건에서 모두"]),
            ("뗀 물의 자리", dict(first=(-0.22, -0.20, -0.2, -0.24, 0.04)), ["떼어 낸 물을 어디에 두느냐", "차이가 +0.04 eV 로 부호가 뒤집힌다"], ["다섯 조건에서 모두"]),
            ("쉽게", dict(first=(-0.22, -0.20, -0.18, -0.24, -0.04)), ["첫 물이 더 쉽게 떨어진다. 카복실기가 하나뿐인 토막에서 본 것이라", "차이는 0.18–0.24 eV"], ["가르지 못했다"]),
            ("어렵게", dict(first=(0.22, 0.22, 0.22, 0.22, 0.04)), ["첫 물이 더 어렵게 떨어진다. 카복실기가", "차이는 0.22 eV 다"], ["가르지 못했다"]),
            ("넓은 훑기 폭", dict(first=(-0.22, -0.20, -0.2, -0.24, -0.1), wide=0.21), ["문턱 0.21 eV", "차이가 작다"], ["다섯 조건에서 모두"])):
        rc, t, _, raw = page(**k)
        ok(rc == 0 and all(m in t for m in must) and not any(m in t for m in [*no, *BAD]), f"갈래 — {name}")
        ok("핵심. 아연 이온은 물을 벗을수록 다음 물을 떼기 어렵다. 첫 물에 1.25 eV, 마지막 물에 4.41 eV 가 든다" in t and "PAA 가 PVDF 보다 낫다고 말할 수 없다" in t and t.index("핵심.") < t.index("한 것.") and "첫 물은 1.25 eV, 마지막 물은 4.41 eV" in t and "모두 15.4 eV" in t and "물이 셋 남았을 때부터 산소 두 개로" in t and "@@" not in raw and raw.count("<!-- zn_draw:") == 3 and raw.count("<!-- zn_pack -->") == 1, f"　　 {name}: 값과 자리가 다 들어 있다")
    ok(raw.count("<dt>") == 7 and 0 < t.index("먼저 알아 둘 말") < t.index("왜 물을 떼는 에너지를 보나") and "dl.words {" in raw, "낱말 풀이가 본문 앞에 있다")
    rc, t, _, _ = page(gas_hole=("–COO⁻ 있음", 2))
    ok(rc == 0 and "모양이 바뀐 것이다" in t, "빈 칸 하나는 까닭을 적고 비운다")
    rc, _, e, _ = page(gas_hole=("바인더 없음", 3)); ok(rc != 0 and "너무 비었다" in e, "⛔음성: 물만의 줄에 빈 칸이 있으면 짓지 않는다")
    rc, _, e, _ = page(gas_hole=("–COO⁻ 있음", 5)); ok(rc != 0 and "너무 비었다" in e, "⛔음성: 첫 단계의 칸이 비면 짓지 않는다")
    for name, k in (("음수인 폭", dict(wide=-0.05)), ("수가 아닌 값", dict(first=(-0.22, float("nan"), -0.2, -0.2, -0.1), said="Zn 반지름에 따라 바뀐다 — 가르지 못한다")), ("값과 다른 판정", dict(said="갈리지 않는다 (문턱 0.10 eV)"))):
        rc, _, e, raw_ = page(**k); ok(rc != 0 and not raw_ and ("음수" in e or "안 맞는다" in e), f"⛔음성: {name} → 짓지 않는다")
    rc, _, e, _ = page(first=(None, -0.2, -0.2, -0.2, -0.1)); ok(rc != 0 and "판정이 아직" in e, "⛔음성: 덜 모인 판독은 짓지 않는다")
    # 구조 남기기 — 지문이 다르거나 덜 끝난 종은 거부
    wk, st = os.path.join(tmp, "work"), os.path.join(tmp, "set", "starts"); os.makedirs(st)
    H = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
    for j in ("w6__A2_opt", "zn__R1_x"):
        os.makedirs(os.path.join(wk, j))
    a_ = os.path.join(wk, "w6__A2_opt", "w6__A2_opt_final.xyz"); open(a_, "w").write("1\nCoordinates from ORCA-job x E -1779.123456\nZn 0 0 0\n"); open(os.path.join(st, "zn__R1.xyz"), "w").write("1\ny\nZn 1 0 0\n")
    sums = lambda h: open(os.path.join(wk, "SHA256SUMS"), "w").write(f"{h}  w6__A2_opt/w6__A2_opt_final.xyz\n")
    d = {"세트": "s", "봉인": "0" * 64, "종": [{"종": "w6", "남은_잡": [], "답": {"이름표": "A2", "잡": "fq"}}, {"종": "zn", "남은_잡": [], "답": {"이름표": "R1", "잡": None}}]}

    def kept(name, doc, wk=wk):
        r = os.path.join(tmp, "k.json"); json.dump(doc, open(r, "w", encoding="utf-8"), ensure_ascii=False)
        p = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "keep", r, os.path.join(tmp, "set"), wk, os.path.join(tmp, name)], capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr
    sums(H(a_)); rc, e = kept("k1", d); I = json.load(open(os.path.join(tmp, "k1", "INDEX.json"), encoding="utf-8"))["종"] if rc == 0 else {}
    ok(rc == 0 and I["w6"]["잡"] == "w6__A2_opt" and I["zn"]["잡"] == "받은 구조" and open(os.path.join(tmp, "k1", "w6.xyz")).read() == "1\nw6 w6__A2_opt s ORCA 6.1.1 r2SCAN-3c smd\nZn 0 0 0\n" and I["w6"]["원본_sha256"] == H(a_), "구조 남기기: 이완한 것과 받은 것 · 에너지가 적힌 둘째 줄은 우리 것으로")
    ok("이미 있다" in kept("k1", d)[1], "⛔음성: 있는 폴더에 덮어쓰지 않는다")
    wk2 = os.path.join(tmp, "work2"); os.makedirs(os.path.join(wk2, "x")); rc, e = kept("k4", d, wk2 + "," + wk); shutil.copytree(os.path.join(wk, "w6__A2_opt"), os.path.join(wk2, "w6__A2_opt")); rc2, e2 = kept("k5", d, wk2 + "," + wk); ok(rc == 0 and rc2 != 0 and "폴더 둘에" in e2 and os.path.exists(os.path.join(tmp, "k4", "w6.xyz")), "구조 남기기: 푼 폴더가 여럿이면 다 본다 · ⛔음성: 같은 잡이 폴더 둘에 있으면 거부")
    sums("0" * 64); rc, e = kept("k2", d); ok(rc != 0 and "지문과 다르다" in e, "⛔음성: 올린 지문과 다른 구조")
    sums(H(a_)); rc, e = kept("k3", {**d, "종": [{**d["종"][0], "남은_잡": ["w6__A2_fq"]}]}); ok(rc != 0 and "끝난 답이 없다" in e, "⛔음성: 덜 끝난 종")
    shutil.rmtree(tmp); print(f"통과 {n[0]} · 실패 {n[1]}"); return 1 if n[1] else 0


if "--selftest" in sys.argv:
    sys.exit(selftest())
if sys.argv[1:2] == ["keep"]:
    sys.exit(keep(*sys.argv[2:6]))
ap = argparse.ArgumentParser(); ap.add_argument("reading"); ap.add_argument("out"); ap.add_argument("date"); ap.add_argument("--day", type=int, required=True); ap.add_argument("--where", required=True)
a = ap.parse_args()
t = json.load(open(a.reading, encoding="utf-8"))["표"]; say = t["첫_단계의_말"]; D = t["첫_단계의_차 (–COO⁻ 있음 − 없음)"]
if say.startswith("아직"):
    sys.exit("판정이 아직이다: " + say)
try:                                                                      # 폭은 음수가 아닌 수 · 값은 유한한 수 (개정 10 의 규칙 3) · 적힌 판정은 값에서 다시 나온 것과 같아야 한다
    if Q.width(t["첫_단계_종의_가장_넓은_훑기_폭"], "첫 단계") is None or not all(Q.real(D[q][k]) for q, k in (("먼", "물속E"), ("먼", "물속G"), ("먼", "반지름E"), ("먼", "혼성E"), ("곁", "물속E"))) or P_.verdict(D, t["첫_단계_종의_가장_넓은_훑기_폭"]) != say:
        sys.exit("⛔ 첫 단계의 값에 수가 아닌 것이 있거나, 적힌 판정이 값과 안 맞는다")
except Q.Refuse as x:
    sys.exit(f"⛔ {x}")
W, C = ({r["물"][0]: r for r in t["먼"] if r["줄"] == k} for k in ("바인더 없음", "–COO⁻ 있음"))
assert list(W) == [6, 5, 4, 3, 2, 1] and list(C) == [5, 4, 3, 2, 1], (list(W), list(C))
thr = max(0.10, t["첫_단계_종의_가장_넓은_훑기_폭"]); E, G, R, H, N = D["먼"]["물속E"], D["먼"]["물속G"], D["먼"]["반지름E"], D["먼"]["혼성E"], D["곁"]["물속E"]
num = lambda x, k=2: ("+" if x > 0 else "−") + f"{abs(x):.{k}f}" if f"{abs(x):.{k}f}" != "0." + "0" * k else "0." + "0" * k
mag = lambda x: f"{abs(x):.2f}"
nb = lambda x: '<span class="nb">' + x + "</span>"
gas = lambda L: [L[n]["기체E"] for n in L]
hole = [(k, n) for k, L in (("물만", W), ("–COO⁻", C)) for n in L if L[n]["기체E"] is None]
if None in (C[5]["기체E"], W[1]["누적"]["기체E"]) or len(hole) > 3:      # 물만의 줄은 합까지 쓰니 한 칸도 비면 안 된다
    sys.exit(f"⛔ 용매를 뺀 칸이 너무 비었다 ({hole}) — 까닭을 보고 글을 손으로 고친 뒤에 짓는다")
have = lambda L: [x for x in gas(L) if x is not None]
up = all(y > x for x, y in zip(have(W), have(W)[1:])); less = all(C[n]["기체E"] < W[n]["기체E"] for n in C if None not in (C[n]["기체E"], W[n]["기체E"]))
EMPTY = f"<p>용매 없이 셈한 칸 가운데 비어 있는 것은, 용매를 빼고 다시 이완하는 사이에 모양이 바뀐 것이다. 물이 떨어지거나 수소가 옮겨 가면 같은 단계의 값이 아니어서 비워 둔다.</p>" if hole else ""
way = "더 쉽게" if E < 0 else "더 어렵게"; easy = "쉽다" if E < 0 else "어렵다"

if say.startswith("갈리지 않는다"):
    short = "–COO⁻ 가 붙어 있으면 첫 물이 더 쉽게 떨어지는지는 가르지 못했다. " + ("차이가 작다." if E * G > 0 else "에너지와 자유 에너지가 서로 다른 쪽을 가리킨다.")
    read = [f"{'차이가 작다' if E * G > 0 else '두 값이 엇갈린다'}. 물속의 에너지로 {num(E)} eV, 자유 에너지로 {num(G)} eV 다. 둘이 같은 쪽으로 {thr:.2f} eV 를 넘어야 말하기로 했는데 그렇지 않다. 이 계산으로는 –COO⁻ 가 첫 물을 떼기 쉽게 하는지 가르지 못한다."]
elif say.startswith("Zn 반지름"):
    read = [f"기본 설정에서는 –COO⁻ 가 붙은 쪽이 {mag(E)} eV {easy}. 그런데 물 모형에 넣는 Zn 의 반지름을 {nb('2.10 Å')} 에서 {nb('1.39 Å')} 으로 바꾸면 차이가 {num(R)} eV 가 된다.",
            "두 반지름은 프로그램마다 달리 쓰는 값이고, 어느 쪽이 실제 물에 더 가까운지는 이 계산으로 알 수 없다. 그래서 어느 쪽이 쉬운지 적지 않고, 이 물음은 여기서 멈춘다. 가르려면 둘레의 물까지 원자로 넣은 더 큰 계산을 새로 정해야 한다."]
elif say.startswith("범함수"):
    short = "–COO⁻ 가 붙어 있으면 첫 물이 더 쉽게 떨어지는지는 가르지 못했다. 계산법을 바꾸면 답이 바뀐다."
    read = [f"기본 계산에서는 –COO⁻ 가 붙은 쪽이 {mag(E)} eV {easy}. 같은 구조를 더 비싼 방법 (ωB97X-D4) 으로 다시 셈하면 차이가 {num(H)} eV 가 되어 {thr:.2f} eV 를 넘지 못한다.", "두 방법이 다른 답을 주므로 어느 쪽이 쉬운지 적지 않는다."]
elif say.startswith("뗀 물을"):
    short = "–COO⁻ 가 붙어 있으면 첫 물이 더 쉽게 떨어지는지는 가르지 못했다. 떼어 낸 물을 어디에 두느냐에 답이 바뀐다."
    read = [f"떼어 낸 물을 멀리 보내면 –COO⁻ 가 붙은 쪽이 {mag(E)} eV {easy}. 바로 곁에 (둘째 껍질에) 두면 차이가 {num(N)} eV 로 부호가 뒤집힌다.", "떼어 낸 물이 어디까지 가는지는 이 계산이 정하지 못한다. 그래서 어느 쪽이 쉬운지 적지 않는다."]
elif say.startswith("–COO⁻ 가 붙어 있으면 첫 물이 " + way):
    lo, hi = sorted(abs(x) for x in (E, G, R, H))[0], sorted(abs(x) for x in (E, G, R, H))[-1]
    short = f"–COO⁻ 가 붙어 있으면 첫 물이 {way} 떨어진다. 카복실기가 하나뿐인 토막에서 본 것이라, 사슬에서도 그런지는 말하지 않는다."
    read = [f"다섯 조건에서 모두 –COO⁻ 가 붙은 쪽이 {easy}. 떼어 낸 물을 멀리 보낸 네 조건에서 차이는 {f'{lo:.2f}' if f'{lo:.2f}' == f'{hi:.2f}' else f'{lo:.2f}–{hi:.2f}'} eV 다.", "카복실기가 하나뿐인 짧은 토막의 결과다. 사슬에서도 그런지는 말하지 않는다."]
else:
    sys.exit("모르는 판정: " + say)

key = [f"{'아연 이온은 물을 벗을수록 다음 물을 떼기 어렵다. ' if up else ''}첫 물에 {gas(W)[0]:.2f} eV, 마지막 물에 {gas(W)[-1]:.2f} eV 가 든다 (용매 없이 셈한 값). 값을 옮겨 쓸 때는 이 숫자를 쓴다.",
       f"PAA 의 –COO⁻ 가 이것을 돕는지는 용매 모형에 따라 부호가 바뀌어 방향을 정할 수 없었다. 기본 설정에서는 첫 물이 {mag(E)} eV {'쉽게' if E < 0 else '어렵게'} 떨어지지만, 계산에 넣는 Zn 의 크기를 작게 잡으면 {mag(R)} eV {'쉽게' if R < 0 else '어렵게'} 떨어진다. 어느 설정이 맞는지 이 계산으로는 알 수 없어서 이 물음은 여기서 멈춘다." if say.startswith("Zn 반지름") else short,
       "이 결과만으로 PAA 가 PVDF 보다 낫다고 말할 수 없다. PVDF 를 넣은 계산이 아니다. 두 바인더를 견주는 값 (교환 에너지) 은 3 단계에서 나온다."]
head = f"{'첫 물은' if up else '첫 물을 떼는 데'} {gas(W)[0]:.2f} eV, 마지막 물은 {gas(W)[-1]:.2f} eV 가 든다"
teeth = {n: C[n]["토막_산소"][0] for n in C}; teeth[0] = C[1]["토막_산소"][1]
two = [n for n in (5, 4, 3, 2, 1, 0) if teeth[n] == 2]
WORD = {0: "하나도 없을", 1: "하나", 2: "둘", 3: "셋", 4: "넷", 5: "다섯"}
if not two:
    bite = "–COO⁻ 는 물이 다 빠질 때까지 산소 하나로만 붙어 있다."
elif two == list(range(two[0], -1, -1)) and two[0] < 5:
    bite = f"–COO⁻ 는 처음에 산소 하나로 붙어 있다가, 물이 {WORD[two[0]]}{' 때' if two[0] == 0 else ' 남았을 때'}부터 산소 두 개로 붙는다. 물이 비운 자리를 –COO⁻ 가 채우는 것이다."
else:
    bite = "–COO⁻ 가 산소 하나로 붙는지 둘로 붙는지는 물의 수에 따라 오락가락한다. 두 꼴의 에너지가 비슷하다는 뜻이다."

rows = []
for n in (6, 5, 4, 3, 2, 1):
    cell = lambda L, k: "—" if n not in L or L[n][k] is None else f"{L[n][k]:.2f}" if k == "기체E" else num(L[n][k])
    rows.append(f'<tr><th scope="row"><span class="nb">{n} → {n - 1}</span></th>' + "".join(f'<td data-k="{lab}, {who}" class="num">{cell(L, k)}</td>' for k, lab in (("기체E", "용매 없이 (eV)"), ("물속E", "물속 에너지 (eV)"), ("물속G", "물속 자유 에너지 (eV)")) for who, L in (("물만", W), ("–COO⁻", C))) + "</tr>")
TABLE = "\n".join(rows)

css = open(os.path.join(REPO, "docs/collab/zn_day02_2026_12_24.html"), encoding="utf-8").read(); css = css[:css.index("<body")].replace("<title>Zn 분리막 바인더 계산 2일차</title>", f"<title>Zn 분리막 바인더 계산 {a.day}일차</title>"); assert f"{a.day}일차" in css
css = css.replace("table.checks th:first-child { width: 42%; }\ntable.checks th:nth-child(2), table.checks th:nth-child(3) { width: 21%; }", "table.values thead th[colspan] { border-bottom: none; padding-bottom: .1rem; }")
css = css.replace("</style>", "\n".join(m for m in open(os.path.join(REPO, "docs/collab/zn_day03_2026_12_29.html"), encoding="utf-8").read().split("<body")[0].split("\n") if "a.get" in m) + "\n</style>"); assert "a.get {" in css
WCSS = """dl.words { display: grid; grid-template-columns: 8.2rem 1fr; gap: .6rem 1rem; margin: 1rem 0; }
dl.words dt { font-weight: 650; }
dl.words dd { margin: 0; min-width: 0; }
@media (max-width: 600px) { dl.words { grid-template-columns: 1fr; gap: .1rem; } dl.words dd { margin-bottom: .75rem; } }
.summary ol { margin: .3rem 0 .75rem; }
.summary li { margin: .3rem 0; }"""
css = css.replace("</style>", WCSS + "\n</style>")
css = css.replace("table.steps th, table.steps td, table.checks th:first-child { width: 100%; }", "table.steps th, table.steps td, table.values td { width: 100%; }"); assert "table.checks" not in css and css.count("table.values") == 2, css.count("table.values")

WORDS = """<h2 id="words">먼저 알아 둘 말</h2>
<dl class="words">
<dt>탈용매화</dt><dd>이온을 둘러싼 용매 분자를 벗겨 내는 것. 여기서는 Zn²⁺ 에 붙은 물을 하나씩 떼면서 본다.</dd>
<dt>–COO⁻</dt><dd>PAA 에 줄줄이 달린 카복실기 (–COOH) 에서 수소가 떨어져 음전하를 띤 꼴. 산소로 Zn²⁺ 에 붙는다.</dd>
<dt>토막</dt><dd>고분자 사슬을 짧게 자른 것. 긴 사슬은 통째로 계산할 수 없어서 대신 쓴다. 오늘은 카복실기가 하나인 토막이다.</dd>
<dt>물 모형</dt><dd>Zn²⁺ 에 직접 붙은 물만 원자로 넣고, 그 바깥의 물은 고른 배경으로 대신하는 방법. 계산이 빨라지는 대신 값이 흔들린다.</dd>
<dt>용매 없이, 물속</dt><dd>‘용매 없이’ 는 그 배경까지 뺀 값, ‘물속’ 은 배경을 넣은 값이다. 용매 없이 셈하면 배경의 설정에 흔들리지 않지만, 전하끼리 당기는 힘이 실제보다 크게 나온다.</dd>
<dt>자유 에너지</dt><dd>에너지에 298 K 의 열운동과, 떨어진 물이 자유로워지는 몫까지 더한 값. 물이 떨어지는 쪽이 유리한지는 이 값으로 본다.</dd>
<dt>eV, Å</dt><dd>에너지와 길이의 단위. 0.05 eV 가 다르면 실온에서 평형 상수가 일곱 배쯤 달라진다. 1 Å 은 0.1 nm 다.</dd>
</dl>"""

body = f"""<body>
<main>

<h1>Zn 분리막 바인더 계산 {a.day}일차 — Zn²⁺ 에서 물을 하나씩 떼는 에너지</h1>
<p class="byline"><time datetime="{a.date}">{a.date}</time> · Zn–I₂ 전지 · MOF-808 분리막의 바인더 PVDF 와 PAA 비교</p>

<section class="summary" aria-label="요약">
<p><strong>핵심.</strong></p>
<ol>
{chr(10).join("<li>" + k + "</li>" for k in key)}
</ol>
<p><strong>한 것.</strong> 아연 이온 (Zn²⁺) 은 물속에서 물 분자 여섯 개에 둘러싸여 있다. 전극에 붙어 아연 금속이 되려면 이 물을 벗어야 한다. 물을 하나씩 뗄 때마다 에너지가 얼마나 드는지 계산했다. PAA 의 –COO⁻ 하나가 붙어 있을 때와 없을 때를 나란히 했다.</p>
<p><strong>다음에 할 것.</strong> @@NEXT@@</p>
<p><strong>물어볼 것.</strong> {a.day - 1}일차와 같다. PAA 를 산 그대로 쓰는지 Na⁺ 로 중화해서 쓰는지, 분자량과 전해질의 pH, H 셀 원액의 I₂ 와 I⁻ 의 비.</p>
</section>

{WORDS}

<h2 id="why">왜 물을 떼는 에너지를 보나</h2>
<p>전해질 속의 Zn²⁺ 는 물 여섯 개를 두르고 다닌다. 아연 표면에서 전자를 받으려면 그 물을 하나씩 내려놓아야 한다. 이 값이 작을수록 물을 쉽게 벗는다.</p>
<p>분리막의 바인더가 여기에 끼어들 수 있다. PAA 의 –COO⁻ 가 물 하나를 대신해 Zn²⁺ 에 붙어 있으면 남은 물이 더 쉽게 떨어질지 모른다. 그래서 물만 두른 Zn²⁺ 와 –COO⁻ 하나가 붙은 Zn²⁺ 를 똑같은 방법으로 계산했다.</p>
<p class="eq">[Zn(H₂O)₆]²⁺ → [Zn(H₂O)₅]²⁺ + H₂O</p>
<p>이 값은 물을 떼기 전과 뗀 뒤의 에너지 차이다. 떼는 도중에 넘어야 하는 고개 (장벽) 는 아니다.</p>

<h2 id="shapes">물이 줄어드는 모습</h2>
<figure>
<!-- zn_draw:stripped -->
<!-- /zn_draw -->
<figcaption>Figure 1. Zn²⁺ losing water, alone (top) and with one –COO⁻ group (bottom). All six were relaxed in water and are drawn at one scale.</figcaption>
</figure>
<p>종마다 시작 모양을 수백 개씩 만들어 가장 안정한 것을 골랐다. 물이 모두 Zn²⁺ 에 직접 붙어 있는 모양끼리만 견준다. {bite}</p>

<h2 id="steps">{'물이 줄수록 떼기 어려워진다' if up else '단계마다 드는 에너지'}</h2>
<figure>
<!-- zn_draw:strip_steps -->
<!-- /zn_draw -->
<figcaption>Figure 2. Energy to remove one water molecule at each step, calculated without solvent.</figcaption>
</figure>
<p>둘레의 물 (용매) 을 빼고 셈한 값이다. {head}. 여섯을 다 떼는 데 드는 에너지는 모두 {W[1]["누적"]["기체E"]:.1f} eV 다.{' 물이 적게 남을수록 남은 물이 Zn²⁺ 의 전하를 저마다 더 크게 나눠 갖기 때문이다.' if up else ''}</p>
{'<p>–COO⁻ 가 붙어 있으면 같은 단계의 값이 모두 더 작다. –COO⁻ 의 음전하가 Zn²⁺ 의 전하를 일부 지워서 물을 붙잡는 힘이 약해지기 때문이다. 다만 용매를 뺀 계산에서는 전하의 효과가 실제보다 크게 나온다. 전해질 안에서도 그런지는 아래에서 따로 본다.</p>' if less else ''}

<h2 id="first">–COO⁻ 가 있으면 첫 물이 더 쉽게 떨어지나</h2>
<p>물속에서의 답은 첫 물에서만 말한다. 물이 둘 이상 빠지면 Zn²⁺ 가 드러나서, 물 모형에 넣는 Zn 의 반지름 하나에 값이 크게 흔들린다. 첫 물도 조건을 바꿔 가며 다섯 번 셈해서 같은 답이 나올 때만 결론으로 쓴다. 이 규칙과 문턱 {thr:.2f} eV 는 계산하기 전에 정했다.</p>
<figure>
<!-- zn_draw:strip_first -->
<!-- /zn_draw -->
<figcaption>Figure 3. Energy to remove the first water with one –COO⁻ attached, minus the same energy without it, under five conditions. Negative means easier with –COO⁻. The band was fixed beforehand as too close to call. For the last row only the sign counts.</figcaption>
</figure>
{chr(10).join('<p>' + x + '</p>' for x in read)}

<h2 id="table">단계마다의 값</h2>
<table class="values">
<thead><tr><th scope="col" rowspan="2">물의 수</th><th scope="colgroup" colspan="2">용매 없이 (eV)</th><th scope="colgroup" colspan="2">물속 에너지 (eV)</th><th scope="colgroup" colspan="2">물속 자유 에너지 (eV)</th></tr>
<tr><th scope="col">물만</th><th scope="col">–COO⁻</th><th scope="col">물만</th><th scope="col">–COO⁻</th><th scope="col">물만</th><th scope="col">–COO⁻</th></tr></thead>
<tbody>
{TABLE}
</tbody>
</table>
<p>값을 옮겨 쓸 때는 용매 없이 셈한 칸을 쓴다. 물속 칸은 둘째 물부터 참고로만 싣는다. 맨 Zn²⁺ 에 가까워질수록 물 모형에 넣은 Zn 의 반지름에 값이 끌려다니기 때문이다. 자유 에너지는 298 K 이고, 떨어져 나온 물이 물속에 섞이는 몫을 넣었다.</p>
{EMPTY}

<h2 id="status">지금 어디까지 왔나</h2>
<table class="steps">
<thead><tr><th scope="col">단계</th><th scope="col">하는 계산</th><th scope="col">나온 것과 남은 것</th><th scope="col">나오는 때</th></tr></thead>
<tbody>
<tr><th scope="row">0 단계</th><td>물만 두른 Zn²⁺</td><td class="until">미리 정한 기준 넷을 다 통과했다</td><td class="state ready">끝</td></tr>
<tr><th scope="row">1 단계</th><td>작은 카복실산 이온 둘을 문헌과 실험에 맞대기</td><td class="until">–COO⁻ 가 실험보다 0.38 eV 세게 붙는 것으로 나왔다</td><td class="state ready">끝</td></tr>
<tr><th scope="row">2 단계</th><td>PAA 토막을 얼마나 길게 잡을지 정하기</td><td class="until">@@S2@@</td><td class="state">@@T2@@</td></tr>
<tr><th scope="row">3 단계</th><td><strong>교환 에너지.</strong> PAA, PVDF, 셀룰로스</td><td class="until">@@S3@@</td><td class="state">@@T3@@</td></tr>
<tr><th scope="row">4 단계</th><td><strong>단계별 탈용매화 에너지.</strong> 물만 있을 때와 –COO⁻ 가 붙었을 때</td><td class="until">오늘 나왔다</td><td class="state ready">오늘</td></tr>
<tr><th scope="row">5 단계</th><td><strong>ESP 지도</strong></td><td class="until">@@S5@@</td><td class="state">@@T5@@</td></tr>
<tr><th scope="row">6 단계</th><td><strong>요오드종 결합 에너지.</strong> I₂ 와 I₃⁻</td><td class="until">@@S6@@</td><td class="state">@@T6@@</td></tr>
</tbody>
</table>
<p>날짜는 어림이다.</p>

<h2 id="open">물어볼 것</h2>
<ul>
<li><strong>PAA</strong> — 산 그대로 쓰는지, Na⁺ 로 중화해서 쓰는지. 분자량은 얼마인지. 전해질의 pH 를 잰 값이 있으면 함께. –COOH 와 –COO⁻ 가운데 어느 쪽 값을 앞에 놓고 읽을지가 이 답에서 갈린다.</li>
<li><strong>H 셀 원액</strong> — I₂ 와 I⁻ 를 어떤 비로 섞는지. I₂ 가 많으면 I₅⁻ 도 계산에 넣는다.</li>
</ul>

<h2 id="data">함께 보내는 자료</h2>
<!-- zn_pack -->
<!-- /zn_pack -->
<ul>
<li><strong>표 네 장 (CSV)</strong> — 단계마다의 에너지, 첫 물의 차이를 다섯 조건에서 견준 값, Zn–O 거리, 구조 목록. 엑셀이나 Origin 에서 열린다.</li>
<li><strong>구조 열일곱 개 (CIF, XYZ)</strong> — 물이 여섯에서 하나로 줄어드는 Zn²⁺, –COO⁻ 가 함께 붙은 Zn²⁺, 떼어 낸 물이 둘째 껍질에 남은 것. CIF 는 VESTA 에서 바로 열린다. 결정이 아니라 분자 하나를 상자에 담은 것이라 격자 상수에는 뜻이 없다.</li>
</ul>

<h2 id="method">계산 방법</h2>
<p>프로그램은 ORCA 6.1.1, 계산 수준은 r2SCAN-3c, 물 모형은 SMD 다. –COO⁻ 는 아이소부티르산 이온 (카복실기 하나) 으로 대신했다. 용매 없이 셈한 값은 물속에서 고른 구조를 용매 없이 다시 이완한 것이다. 물속 값에서 Zn 의 반지름은 ORCA 의 SMD 가 쓰는 <span class="nb">2.10 Å</span> 이고, 확인할 때 <span class="nb">1.39 Å</span> 으로 바꿨다. 두 번째 방법은 ωB97X-D4/def2-TZVPP 단일점이다. Zn²⁺ 에 붙은 물은 Zn–O 거리가 <span class="nb">2.60 Å</span> 보다 짧은 것으로 셌다.</p>
<p>둘레의 물을 원자로 넣지 않은 계산이다. 전해질의 황산 이온과 이온 세기도 들어 있지 않다. 실험에서 온도를 바꿔 재는 활성화 에너지와는 다른 양이라 나란히 놓지 않는다.</p>

</main>
</body>
</html>
"""
for k, v in json.load(open(a.where, encoding="utf-8")).items():
    body = body.replace(f"@@{k}@@", html.escape(v))
assert "@@" not in body, body[body.index("@@"):][:40]
open(a.out, "w", encoding="utf-8").write(css + body); print("✅", a.out, "·", say)
