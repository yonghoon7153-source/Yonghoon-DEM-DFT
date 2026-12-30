#!/usr/bin/env python3
"""order_page.py <3 단계 판독 JSON> <나갈 html> <날짜 YYYY-MM-DD> --day N --where <단계 표의 글 JSON> — 물 하나를 바인더로 바꾸는 에너지를 바인더끼리 견준 N 일차 페이지를 짓는다 (그림은 표식만 두고 zn_draw.py fill 이 채운다).
order_page.py keep <db/structures/zn_step3_relaxed_날짜> <판독 JSON>=<세트>=<푼 폴더[,폴더…]> … — 세트 둘 (3 단계의 앞부분 · 나머지 · 있으면 여섯째 확인까지 셋) 에서 종마다 답이 된 구조를 한 폴더에 남긴다 (그림이 이것을 읽는다). 6 단계 (요오드종) 의 두 세트에도 그대로 쓴다.
order_page.py --selftest
글은 판정 (zn_rank.py 의 order) 의 갈래마다 다 갖고 있고, 숫자는 전부 판독 JSON 에서 온다. 값이 덜 모인 바인더가 있으면 짓지 않는다.
⛔ 문장은 3 단계의 등록 (db/properties/zn_step3b_binder_order_prereg_2026_12_28.json 7 절) 이 허락한 것만 쓴다: 두 바인더의 차로만 말하고, 바인더 하나의 교환 에너지는 본문에 적지 않는다 (자료의 표에만 '차를 낸 재료' 로 싣는다)."""
import argparse, hashlib, html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.join(HERE, "../../..")
sys.path.insert(0, os.path.join(HERE, ".."))


def keep(dest, *parts):
    """답의 구조 (이완이 끝난 것) → dest/<종>.xyz + INDEX.json. 주 꼴이 하나도 안 남은 종은 '없음' 과 까닭만 적는다. 올린 지문과 다르거나 · 덜 끝났거나 · 같은 종이 세트 둘에 있으면 거부한다."""
    S = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest(); idx, seals, out = {}, {}, {}
    if os.path.exists(dest):
        sys.exit(f"⛔ 이미 있다: {dest}")
    for part in parts:
        reading, root, works = part.split("="); d = json.load(open(reading, encoding="utf-8")); seals[d["세트"]] = d["봉인"]
        for r in d["종"]:
            n, a = r["종"], r.get("답")
            if n in idx:
                sys.exit(f"⛔ {n}: 세트 둘에 다 있다")
            if r["남은_잡"]:
                sys.exit(f"⛔ {n}: 아직 안 끝났다 ({r['남은_잡'][0]})")
            if not a:
                idx[n] = {"없음": next(iter((r.get("버린_것") or {}).values()), "까닭 없음"), "세트": d["세트"]}; continue
            job = f"{n}__{a['이름표']}_{'po' if a.get('잡') == 'pf' else 'opt'}"; got = [(w, os.path.join(w, job, job + "_final.xyz")) for w in works.split(",") if os.path.exists(os.path.join(w, job, job + "_final.xyz"))]
            if len({S(f) for _, f in got}) > 1:
                sys.exit(f"⛔ {job}: 폴더마다 구조가 다르다")
            if not got:                                                    # 앞 단계에서 받은 종 (사슬 3 의 rr) 은 세트에 든 구조
                f, job = os.path.join(root, "starts", f"{n}__{a['이름표']}.xyz"), "받은 구조"
            else:
                w, f = got[0]; up = os.path.join(w, "SHA256SUMS"); sums = {x[66:].rstrip("\n"): x[:64] for x in open(up, encoding="utf-8")} if os.path.exists(up) else {}
                if sums and sums.get(f"{job}/{job}_final.xyz") != S(f):
                    sys.exit(f"⛔ {job}: 구조가 올린 지문과 다르다")
            L = open(f, encoding="utf-8").read().split("\n"); k = int(L[0]); body = "\n".join([str(k), f"{n} {job if job != '받은 구조' else 'received'} {d['세트']} ORCA 6.1.1 r2SCAN-3c {'smd18' if re.match('i2|i3|iodide', n) else 'smd'}"] + [x.rstrip() for x in L[2:2 + k]]) + "\n"
            if len(body.split("\n")) != k + 3 or any(len(x.split()) < 4 for x in body.split("\n")[2:-1]):
                sys.exit(f"⛔ {n}: 원자 수가 첫 줄과 다르다")
            out[n] = body; idx[n] = {"파일": n + ".xyz", "잡": job, "세트": d["세트"], "파일_sha256": hashlib.sha256(body.encode()).hexdigest(), "원본_sha256": S(f)}
    os.makedirs(dest)
    for n, b in out.items():
        open(os.path.join(dest, n + ".xyz"), "w", encoding="utf-8").write(b)
    json.dump({"schema": "zn_relaxed/v1", "_설명": f"{'6 단계 (요오드종의 결합)' if any(k.startswith('zn_step6') for k in seals) else '3 단계 (교환 에너지)'} 에서 종마다 자유 에너지가 가장 낮은 구조. 에너지는 여기 없다 — 판독 JSON 이 정본이다.", "봉인": seals, "종": idx}, open(os.path.join(dest, "INDEX.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"✅ 구조 {len(out)} 개 → {dest}" + (f" · 없는 종 {len(idx) - len(out)}" if len(idx) > len(out) else ""))


def selftest():
    import shutil, subprocess, tempfile
    import zn_rank as R0
    n = [0, 0]

    def ok(c, m):
        n[0 if c else 1] += 1; print(("  ✓ " if c else "  ⛔ ") + m)
    tmp = tempfile.mkdtemp(prefix="order_page_"); w = os.path.join(tmp, "w.json"); json.dump({k: "—" for k in ("NEXT", "S4", "T4", "S5", "T5", "S6", "T6")}, open(w, "w"))

    def page(change=None, **k):
        f, o = os.path.join(tmp, "r.json"), os.path.join(tmp, "p.html"); d = R0.toy(**k); change and change(d); json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False)
        if os.path.exists(o): os.remove(o)
        p = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), f, o, "2026-01-01", "--day", "6", "--where", w], capture_output=True, text=True)
        t = open(o, encoding="utf-8").read() if os.path.exists(o) else ""
        return p.returncode, re.sub(r"\s+", " ", re.sub("<[^>]+>", "", t[t.index("<body"):] if t else "")), p.stderr + p.stdout, t
    ALL = {"PAA –COO⁻": -0.4, "PAA –COOH": 0.0, "PVDF": 0.4, "셀룰로스": 0.2}
    BAD = ("붙잡는다", "끌어당", "무조건", "우수", "가장 좋은", "수명이 ", "전도도가")      # 등록이 금지한 말 (‘붙잡는 힘’ 이 아니라는 문장은 따로 있다)
    BLOCK = "PAA 의 –COO⁻ 와 PVDF 의 F 는 이 계산으로 갈리지 않는다"
    for name, k, must, no in (
            ("둘 다 유리", dict(five=ALL), ["PAA 는 –COO⁻ 든 –COOH 든 PVDF 보다 유리하다", "0.80 eV 유리하다", "0.30 eV 유리하다", "0.70 eV 까지 덜어 내도"], ["갈리지 않는다. 차이", "아직 결론으로"]),
            ("확인 하나가 남음", dict(), ["유리하게 나왔다", "아직 결론으로 적지 않는다", "계산 중"], ["PAA 는 –COO⁻ 든 –COOH 든"]),
            ("–COO⁻ 만", dict(five=ALL, acid=dict(e=0.32)), ["PAA 의 –COO⁻ 로 바꾸는 것이 PVDF 의 F 로 바꾸는 것보다 0.80 eV 유리하다", "PAA 의 –COOH 와 PVDF 의 F 는 이 계산으로 갈리지 않는다", "차이가 0.03 eV 로, 말하기로 한 문턱 0.05 eV 를 넘지 않는다"], ["PAA 는 –COO⁻ 든"]),
            ("보정이 막음", dict(coo=dict(e=-0.05)), [BLOCK, "0.38 eV 를 덜어 내면 차이가 −0.02 eV 가 된다", "막힘"], ["PAA 는 –COO⁻ 든"]),
            ("반지름이 막음", dict(coo=dict(e=-0.45, rz=0.40)), [BLOCK, "반지름을 1.39 Å 으로 바꾸면 차이가 +0.05 eV 가 된다"], []),
            ("다른 방법이 막음", dict(coo=dict(e=-0.45, hy=0.6)), [BLOCK, "더 비싼 방법으로 다시 셈하면 유리한 쪽이 바뀐다"], []),
            ("에너지와 자유 에너지", dict(coo=dict(e=0.40, g=-0.45, rz=0.40)), [BLOCK, "에너지와 자유 에너지가 서로 다른 쪽을 가리킨다"], []),
            ("황산 이온이 막음", dict(bias=0.75), [BLOCK, "황산 이온으로 잰 치우침 0.75 eV 만큼", "0.75 eV 더 유리하게"], []),
            ("다섯 + 하나가 막음", dict(five={**ALL, "PAA –COO⁻": 0.5}), [BLOCK, "첫 껍질의 물을 하나 줄여 세면 차이가 +0.10 eV 가 된다"], []),
            ("마지막 확인의 모양이 PVDF 에서 안 남음", dict(five={**ALL, "PVDF": None}), [BLOCK, "첫 껍질의 물을 하나 줄인 모양이 PVDF 의 F 에서는 이완하는 동안 남지 않아, 마지막 확인을 넘지 못했다.", "남지 않음 막힘"], ["계산 중", "아직 결론으로", "PAA 는 –COO⁻ 든"]),
            ("마지막 확인의 모양이 셀룰로스에서 안 남음", dict(five={**ALL, "셀룰로스": None}), ["PAA 는 –COO⁻ 든 –COOH 든 PVDF 보다 유리하다", "PVDF 의 F 와 셀룰로스의 산소", "셀룰로스의 산소에서는 이완하는 동안 남지 않아"], ["계산 중", "아직 결론으로"]),
            ("마지막 확인의 모양이 둘 다 안 남음", dict(five={**ALL, "PVDF": None, "셀룰로스": None}), ["모양이 PVDF 의 F 와 셀룰로스의 산소에서는 이완하는 동안 남지 않아"], ["계산 중"]),
            ("PVDF 가 떨어짐", dict(five=ALL, gone=("pvdf",)), ["PVDF 토막의 F 는 이완하면 Zn²⁺ 의 첫 껍질에서 떨어진다", "셀룰로스와 견주었다", "0.57 eV 유리하다"], ["PVDF 보다 유리하다", "PVDF 의 F 는 이 계산으로"]),
            ("PVDF 가 유리", dict(five={**ALL, "PVDF": -0.9}, pvdf=dict(e=-1.0)), ["PVDF 의 F 로 바꾸는 것이 PAA 의 –COOH 로 바꾸는 것보다 1.05 eV 유리하다"], ["PAA 는 –COO⁻ 든"]),
            ("배열 하나가 떨어짐", dict(five=ALL, gone=("paa3rr_h",)), ["–COOH 는 배열 하나가 이완하면 Zn²⁺ 에서 떨어져 남은 배열만 썼다"], []),
            ("넓은 폭", dict(five=ALL, acid=dict(e=0.05, w=0.31)), ["문턱 0.31 eV 를 넘지 않는다", "많아야 0.31 eV 어긋났다"], ["PAA 는 –COO⁻ 든"])):
        rc, t, e, raw = page(**k)
        ok(rc == 0 and all(m in t for m in must) and not any(m in t for m in [*no, *BAD]), f"갈래 — {name}" + ("" if rc == 0 and all(m in t for m in must) and not any(m in t for m in [*no, *BAD]) else f" · 없는 말 {[m for m in must if m not in t]} · 있으면 안 되는 말 {[m for m in [*no, *BAD] if m in t]} {e[-200:]}"))
        ok("@@" not in raw and raw.count("<!-- zn_draw:") == 2 and raw.count("<!-- zn_pack -->") == 1 and raw.count("<dt>") == 6 and 0 < t.index("먼저 알아 둘 말") < t.index("왜 이 값을 보나") and "None" not in t and raw.count('class="state ready">끝<') == 3 and raw.count("<tr>") == raw.count("</tr>"), f"　　 {name}: 자리와 표가 온전하다")
    t0, t1 = page()[1], page(change=lambda d: next(x for x in d["그_밖의_식"] if x["식"].startswith("이웃한")).update(G=-1.0))[1]; ok("이웃한" not in t0 and "물이 둘 나오는 식이라" in t1 and "셀룰로스의 산소로 바꾸는 것이 PVDF 의 F 로" in t0 and "산소 로" not in t0 + t1 and "PVDF 의 F 와 셀룰로스의 산소" in t0, "이웃한 –COO⁻ 둘은 셈했을 때만 말한다 · 한글로 끝나는 이름에는 조사를 붙여 쓴다")
    t2 = page(five=ALL)[1]; t3 = page(five={k: v for k, v in ALL.items() if k != "셀룰로스"})[1]; ok([x.count("아직 결론으로 적지 않는다") for x in (t0, t2, t3)] == [2, 0, 1] and "6일차 — PVDF 를 PAA 로 바꾸면 무엇이 달라지나" in t0, "남은 확인은 요약과 본문에 한 번씩만 말한다 · 셀룰로스만 남았으면 본문에만")
    rc, _, e, _ = page(hole=("pvdf",)); ok(rc != 0 and "덜 모였다" in e, "⛔음성: 값이 덜 모인 바인더가 있으면 짓지 않는다")
    rc, _, e, _ = page(gone=("pvdf", "cell")); ok(rc != 0 and "견줄 바인더가 없다" in e, "⛔음성: PVDF 와 셀룰로스가 다 떨어지면 손으로 본다")
    rc, _, e, _ = page(change=lambda d: d["순서"][1].update(말="갈리지 않는다", 까닭=["모르는 까닭"])); ok(rc != 0 and "모르는 까닭" in e, "⛔음성: 모르는 까닭은 그냥 옮기지 않고 멈춘다")
    rc, _, e, _ = page(change=lambda d: d["순서"][1]["차"].update(G=-0.1), five=ALL); ok(rc != 0 and "다르다" in e, "⛔음성: 적힌 차가 바인더의 값과 안 맞으면 짓지 않는다")
    # 구조 남기기
    wk, st = [os.path.join(tmp, x) for x in ("w1", "w2")], os.path.join(tmp, "set", "starts"); os.makedirs(st); H = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
    put = lambda w_, j, x: (os.makedirs(os.path.join(w_, j), exist_ok=True), open(os.path.join(w_, j, j + "_final.xyz"), "w").write(f"1\nCoordinates from ORCA-job E -1.123456\nZn {x} 0 0\n"))
    put(wk[0], "cell_w5__A2_opt", 0); put(wk[1], "cell__B1_opt", 0); open(os.path.join(st, "paa3rr_m__R1.xyz"), "w").write("1\ny\nZn 1 0 0\n")
    sums = lambda bad=False: [open(os.path.join(w_, "SHA256SUMS"), "w").write(f"{'0' * 64 if bad else H(os.path.join(w_, j, j + '_final.xyz'))}  {j}/{j}_final.xyz\n") for w_, j in ((wk[0], "cell_w5__A2_opt"), (wk[1], "cell__B1_opt"))]
    rec = lambda n_, tag=None, left=(), why=None: {"종": n_, "남은_잡": list(left), "답": tag and {"이름표": tag, "잡": "fq" if tag != "R1" else None}, "버린_것": {"A1": why} if why else {}}
    A = {"세트": "sa", "봉인": "a" * 64, "종": [rec("cell_w5", "A2"), rec("cell", "B1")]}; B_ = {"세트": "sb", "봉인": "b" * 64, "종": [rec("paa3rr_m", "R1"), rec("pvdf_w5", why="F 가 첫 껍질에서 나갔다")]}

    def kept(name, a_, b_):
        fs = []
        for x, d in (("a", a_), ("b", b_)):
            f = os.path.join(tmp, f"k{x}.json"); json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False); fs.append(f"{f}={os.path.join(tmp, 'set')}={','.join(wk)}")
        p = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "keep", os.path.join(tmp, name), *fs], capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
    sums(); rc, e = kept("k1", A, B_); I = json.load(open(os.path.join(tmp, "k1", "INDEX.json"), encoding="utf-8")) if rc == 0 else {"종": {}}
    ok(rc == 0 and [I["종"][x].get("잡") for x in ("cell_w5", "cell", "paa3rr_m")] == ["cell_w5__A2_opt", "cell__B1_opt", "받은 구조"] and I["종"]["pvdf_w5"]["없음"] == "F 가 첫 껍질에서 나갔다" and not os.path.exists(os.path.join(tmp, "k1", "pvdf_w5.xyz")) and "-1.123456" not in open(os.path.join(tmp, "k1", "cell.xyz")).read() and I["봉인"] == {"sa": "a" * 64, "sb": "b" * 64}, "구조 남기기: 세트 둘 · 폴더 둘 · 받은 구조 · 떨어진 종은 까닭만 · 에너지가 적힌 줄은 우리 것으로")
    ok("이미 있다" in kept("k1", A, B_)[1], "⛔음성: 있는 폴더에 덮어쓰지 않는다")
    six = "6 단계 (요오드종의 결합)"; ok("3 단계 (교환 에너지)" in I["_설명"] and "r2SCAN-3c smd\n" in open(os.path.join(tmp, "k1", "cell.xyz"), encoding="utf-8").read(), "남긴 구조: 어느 단계의 것이고 어느 물 모형인지 적는다")
    put(wk[0], "i2_cell__A2_opt", 5); sums(); open(os.path.join(wk[0], "SHA256SUMS"), "a").write(f"{H(os.path.join(wk[0], 'i2_cell__A2_opt', 'i2_cell__A2_opt_final.xyz'))}  i2_cell__A2_opt/i2_cell__A2_opt_final.xyz\n"); rc, e = kept("k6", {"세트": "zn_step6a_2026_01_01", "봉인": "c", "종": [rec("i2_cell", "A2")]}, B_); I6 = json.load(open(os.path.join(tmp, "k6", "INDEX.json"), encoding="utf-8")) if rc == 0 else {"_설명": ""}
    ok(rc == 0 and six in I6["_설명"] and "r2SCAN-3c smd18\n" in open(os.path.join(tmp, "k6", "i2_cell.xyz"), encoding="utf-8").read(), "남긴 구조: 요오드가 든 종은 SMD18 이라고 적는다 (6 단계)")
    ok("세트 둘에 다 있다" in kept("k2", A, {**B_, "종": A["종"]})[1] and "아직 안 끝났다" in kept("k3", A, {**B_, "종": [rec("pvdf", "A1", ["pvdf__A1_fq"])]})[1] and not os.path.exists(os.path.join(tmp, "k3")), "⛔음성: 같은 종이 두 세트에 있거나 덜 끝났으면 아무것도 안 남긴다")
    sums(True); ok("지문과 다르다" in kept("k4", A, B_)[1], "⛔음성: 올린 지문과 다른 구조"); sums(); put(wk[1], "cell_w5__A2_opt", 5); ok("구조가 다르다" in kept("k5", A, B_)[1], "⛔음성: 폴더 둘에 다른 구조가 있으면 고르지 않는다")
    shutil.rmtree(tmp); print(f"통과 {n[0]} · 실패 {n[1]}"); return 1 if n[1] else 0


if "--selftest" in sys.argv:
    sys.exit(selftest())
if sys.argv[1:2] == ["keep"]:
    sys.exit(keep(*sys.argv[2:]))
ap = argparse.ArgumentParser(); ap.add_argument("reading"); ap.add_argument("out"); ap.add_argument("date"); ap.add_argument("--day", type=int, required=True); ap.add_argument("--where", required=True)
a = ap.parse_args()
import zn_rank as R  # noqa: E402
r = json.load(open(a.reading, encoding="utf-8")); T, BIAS = r["바인더"], r["치우침_황산"]
less = [k for k, x in T.items() if "아직" in x] + ["황산 이온"] * (BIAS is None)
if less or any(p["말"] == "아직" for p in r["순서"]):
    sys.exit(f"⛔ 값이 덜 모였다: {' · '.join(less) or '순서'}")
M, H_, F, C = "PAA –COO⁻", "PAA –COOH", "PVDF", "셀룰로스"
NAME = {M: "PAA 의 –COO⁻", H_: "PAA 의 –COOH", F: "PVDF 의 F", C: "셀룰로스의 산소"}        # 모두 받침이 없는 소리로 끝난다 → 는 · 와 · 로
with_ = lambda k, j: (k if isinstance(k, str) and k not in NAME else NAME[k]) + ("" if NAME.get(k, k)[-1] >= "가" else " ") + j      # 한글로 끝나는 이름에는 조사를 붙여 쓴다
GONE = {k for k, x in T.items() if not x["토막"]}
REF = F if F not in GONE else C
if REF in GONE:
    sys.exit("⛔ 견줄 바인더가 없다 (PVDF 도 셀룰로스도 떨어졌다) — 글을 손으로 고친다")
PAIR = {}
for p in r["순서"]:
    if p["차"] and any(abs(p["차"][k] - (T[p["앞"]][k] - T[p["뒤"]][k])) > 1e-9 for k in R.K):
        sys.exit(f"⛔ {p['앞']} ↔ {p['뒤']}: 적힌 차가 바인더의 값과 다르다")
    PAIR[p["앞"], p["뒤"]] = p
num = lambda x, k=2: ("+" if x > 0 else "−") + f"{abs(x):.{k}f}" if f"{abs(x):.{k}f}" != "0." + "0" * k else "0." + "0" * k
mag = lambda x: f"{abs(x):.2f}"
nb = lambda x: '<span class="nb">' + x + "</span>"
fix = lambda s: s.replace("-", "−")


def pair(x, y):
    """→ (판독의 줄, 부호) — 부호는 '차 = x − y' 가 되게."""
    return (PAIR[x, y], 1) if (x, y) in PAIR else (PAIR[y, x], -1)


at_all = lambda ks: " ".join(with_(k, "와" if i < len(ks) - 1 else "에서는") for i, k in enumerate(ks))      # 바인더 하나나 둘 → '… 에서는'


def why(s, sg):
    """zn_rank.order 가 적은 까닭 하나 → 처음 보는 사람이 읽을 문장. sg = 우리 표의 부호."""
    v = lambda m, i: num(sg * float(m[i]))
    for pat, f in ((r"차 ([\d.]+) eV 가 문턱 ([\d.]+) eV 를 넘지 않는다", lambda m: f"차이가 {m[1]} eV 로, 말하기로 한 문턱 {m[2]} eV 를 넘지 않는다."),
                   (r"ΔE 와 ΔG 의 부호가 다르다", lambda m: "에너지와 자유 에너지가 서로 다른 쪽을 가리킨다."),
                   (r"혼성 범함수에서 부호가 다르다", lambda m: "더 비싼 방법으로 다시 셈하면 유리한 쪽이 바뀐다."),
                   (r"Zn 반지름을 1\.39 Å 로 바꾸면 차가 ([+-][\d.]+) eV 가 된다", lambda m: f"물 모형에 넣는 Zn 의 반지름을 {nb('1.39 Å')} 으로 바꾸면 차이가 {v(m, 1)} eV 가 된다."),
                   (r"–COO⁻ 를 \+0\.38 eV 옮기면 차가 ([+-][\d.]+) eV 가 된다", lambda m: f"–COO⁻ 가 실험보다 세게 붙는 것으로 나오는 몫 0.38 eV 를 덜어 내면 차이가 {v(m, 1)} eV 가 된다."),
                   (r"–COO⁻ 를 ([+-][\d.]+) eV 옮기면 차가 ([+-][\d.]+) eV 가 된다", lambda m: f"황산 이온으로 잰 치우침 {mag(float(m[1]))} eV 만큼 –COO⁻ 의 값을 옮기면 차이가 {v(m, 2)} eV 가 된다."),
                   (r"다섯 \+ 둘째 껍질 하나로 세면 차가 ([+-][\d.]+) eV 가 된다", lambda m: f"첫 껍질의 물을 하나 줄여 세면 차이가 {v(m, 1)} eV 가 된다."),
                   (r"다섯 \+ 둘째 껍질 하나의 꼴이 이완하면 남지 않는다 \(([\w · ]+)\)", lambda m: f"첫 껍질의 물을 하나 줄인 모양이 {at_all([next(k for k, ns in R.BINDERS if n in ns) for n in m[1].split(' · ')])} 이완하는 동안 남지 않아, 마지막 확인을 넘지 못했다.")):
        m = re.fullmatch(pat, s)
        if m:
            return f(m)
    sys.exit(f"⛔ 모르는 까닭이다: {s}")


def say(x, y):
    """바인더 둘의 답 → (한 문장, 뒤따르는 문장들, 갈래). 갈래 = x · y (유리한 쪽) · 남음 · 막힘 · 없음."""
    p, sg = pair(x, y); gone = [k for k in (x, y) if k in GONE]
    if gone:
        return " ".join(f"{with_('PVDF 토막의 F' if k == F else k, '는')} 이완하면 Zn²⁺ 의 첫 껍질에서 떨어진다." for k in gone), ["견줄 값이 없다."], "없음"
    d = sg * p["차"]["G"]; win, lose = (x, y) if d < 0 else (y, x); head = f"Zn²⁺ 를 둘러싼 물 하나를 {with_(win, '로')} 바꾸는 것이 {with_(lose, '로')} 바꾸는 것보다 {mag(d)} eV 유리하"
    if p["말"] == "갈리지 않는다":
        return f"{with_(x, '와')} {with_(y, '는')} 이 계산으로 갈리지 않는다.", [why(s, sg) for s in p["까닭"]], "막힘"
    if p["말"].endswith("셈이 남았다"):
        return head + "게 나왔다.", [], "남음"
    assert p["말"] == ("앞이 낫다" if p["차"]["G"] < 0 else "뒤가 낫다"), p["말"]
    return head + "다.", ([f"–COO⁻ 의 값을 {p['견디는_옮김']:.2f} eV 까지 덜어 내도 이 말은 그대로다."] if p.get("견디는_옮김") else []), win


others = [k for k in (M, H_, C) if k != REF and k not in GONE]
said = {k: say(k, REF) for k in others}
top = max(x["폭"] for x in T.values() if x["토막"])
paa = [k for k in (M, H_) if k in said]
diff = lambda k: mag(pair(k, REF)[0]["차"]["G"])
if len(paa) == 2 and all(said[k][2] == k for k in paa):
    found = f"PAA 는 –COO⁻ 든 –COOH 든 {'PVDF' if REF == F else '셀룰로스'} 보다 유리하다. Zn²⁺ 를 둘러싼 물 하나를 –COO⁻ 로 바꾸면 {diff(M)} eV, –COOH 로 바꾸면 {diff(H_)} eV 유리하다."
else:
    found = " ".join(said[k][0] for k in paa)
LEFT = "확인 하나가 남아 아직 결론으로 적지 않는다. 첫 껍질의 물을 하나 줄여 세어도 같은 쪽인지 보는 계산이다." if any(s[2] == "남음" for s in said.values()) else ""
if any(said[k][2] == "남음" for k in paa):
    found += " " + LEFT
if F in GONE:
    found = "PVDF 토막의 F 는 이완하면 Zn²⁺ 의 첫 껍질에서 떨어진다. 물 하나를 대신해 붙어 있는 모양이 남지 않아, PAA 는 셀룰로스와 견주었다. " + found
if any(k in GONE for k in (M, H_)):
    found = " ".join(f"{with_(k, '는')} 이완하면 Zn²⁺ 의 첫 껍질에서 떨어진다." for k in (M, H_) if k in GONE) + " " + found

shape = "붙은 바인더마다 Zn²⁺ 둘레에 물 다섯과 바인더의 원자 하나가 있다. 처음 여섯이던 물 가운데 하나를 바인더가 대신한 모양이다."
if GONE:
    shape += " " + " ".join(("PVDF 토막은" if k == F else with_(k, "는")) + " 그림에 없다. 이완하면 Zn²⁺ 에서 떨어져 이런 모양이 하나도 남지 않았다." for k in (M, H_, F, C) if k in GONE)
arr = []
for k, s in ((M, "–COO⁻"), (H_, "–COOH")):
    if k in GONE:
        continue
    arr.append(f"{s} 는 배열 하나가 이완하면 Zn²⁺ 에서 떨어져 남은 배열만 썼다." if T[k]["떨어진_배열"] else f"{s} 에서 두 배열의 차이는 {T[k]['배열_차']:.2f} eV 다.")
ARR = "PAA 토막은 곁가지가 놓인 배열이 두 가지다. 둘 다 계산해 유리한 쪽을 썼다. " + " ".join(arr) if arr else ""

LAB = {"자유 에너지": "자유 에너지 (오늘의 답)", "에너지": "에너지만", "다른 방법": "더 비싼 방법 (ωB97X-D4)", "Zn 반지름": f"Zn 의 반지름을 {nb('1.39 Å')} 으로", "–COO⁻ 보정": "–COO⁻ 를 0.38 eV 덜어 냄", "황산 이온 보정": "황산 이온에서 잰 만큼 옮김", "다섯 + 하나": "첫 껍질의 물을 하나 줄여 셈"}
col = {k: {n: (x, y) for n, x, y in R.checks(pair(k, REF)[0], T, BIAS)} for k in others}
BLOCKED = '<span class="nb">막힘</span>'
rows = []
for n in LAB:
    if n == "황산 이온 보정" and all(col[k][n][0] is None for k in others):
        continue                                                          # 치우침이 없으면 그 줄도 없다
    cell = []
    for k in others:
        x, y = col[k][n]; sg = pair(k, REF)[1]
        cell.append(f'<td data-k="{NAME[k]}" class="num">' + ("계산 중" if x is None and n == "다섯 + 하나" and said[k][2] == "남음" else "남지 않음 " + BLOCKED if x is None and y is False else "—" if x is None else num(sg * x) + ("" if y else " " + BLOCKED)) + "</td>")
    rows.append(f'<tr><th scope="row">{LAB[n]}</th>' + "".join(cell) + "</tr>")
CHECKS = "\n".join(rows)
HEAD = "".join(f'<th scope="col">{NAME[k]}</th>' for k in others)

rows = []
for x, y in ((M, F), (H_, F), (M, C), (H_, C), (F, C), (M, H_)):
    s, _, kind = say(x, y); p = pair(x, y)[0]
    ans = {"없음": "견줄 값이 없다", "막힘": "갈리지 않는다", "남음": "확인 하나가 남았다"}.get(kind) or f"{NAME[kind]} 쪽이 유리하다"
    rows.append(f'<tr><th scope="row">{with_(x, '와')} {NAME[y]}</th><td data-k="차이 (eV)" class="num">{"—" if kind == "없음" else mag(p["차"]["G"])}</td><td data-k="문턱 (eV)" class="num">{"—" if kind == "없음" else mag(p["문턱"])}</td><td data-k="답">{ans}</td></tr>')
PAIRS = "\n".join(rows)
SULF = "황산 이온으로도 방법을 확인했다. 진한 ZnSO₄ 용액에서는 황산 이온이 Zn²⁺ 에 맞닿은 쌍과 물 하나를 사이에 둔 쌍이 44 대 56 이다" + ' <a class="ref" href="#ref-3">[3]</a>. ' + (
    "우리 계산은 이 비와 0.10 eV 안에서 맞았다." if not BIAS else f"우리 계산은 맞닿은 쪽을 {mag(BIAS)} eV {'더' if BIAS > 0 else '덜'} 유리하게 냈다. 그래서 –COO⁻ 의 값을 그만큼 옮겨서도 견주었다.")

css = open(os.path.join(REPO, "docs/collab/zn_day02_2026_12_24.html"), encoding="utf-8").read(); css = css[:css.index("<body")].replace("<title>Zn 분리막 바인더 계산 2일차</title>", f"<title>Zn 분리막 바인더 계산 {a.day}일차</title>"); assert f"{a.day}일차" in css
css = css.replace("table.checks th:first-child { width: 42%; }\ntable.checks th:nth-child(2), table.checks th:nth-child(3) { width: 21%; }", "table.values th:first-child { width: 34%; }")
css = css.replace("</style>", "\n".join(m for m in open(os.path.join(REPO, "docs/collab/zn_day03_2026_12_29.html"), encoding="utf-8").read().split("<body")[0].split("\n") if "a.get" in m) + "\n</style>"); assert "a.get {" in css
WCSS = """dl.words { display: grid; grid-template-columns: 8.2rem 1fr; gap: .6rem 1rem; margin: 1rem 0; }
dl.words dt { font-weight: 650; }
dl.words dd { margin: 0; min-width: 0; }
@media (max-width: 600px) { dl.words { grid-template-columns: 1fr; gap: .1rem; } dl.words dd { margin-bottom: .75rem; } }"""
css = css.replace("</style>", WCSS + "\n</style>")
css = css.replace("table.steps th, table.steps td, table.checks th:first-child { width: 100%; }", "table.steps th, table.steps td, table.values td, table.values th:first-child { width: 100%; }"); assert "table.checks" not in css and css.count("table.values") == 3, css.count("table.values")

WORDS = """<h2 id="words">먼저 알아 둘 말</h2>
<dl class="words">
<dt>자리 바꾸기</dt><dd>Zn²⁺ 를 둘러싼 물 하나가 나가고 바인더의 원자 하나가 그 자리에 들어가는 것. 그때의 에너지 변화가 교환 에너지다.</dd>
<dt>–COOH 와 –COO⁻</dt><dd>PAA 에 줄줄이 달린 카복실기의 두 꼴이다. 수소가 달려 있으면 –COOH, 수소가 떨어져 음전하를 띠면 –COO⁻ 다.</dd>
<dt>토막</dt><dd>고분자 사슬을 짧게 자른 것. 긴 사슬은 통째로 계산할 수 없어서 대신 쓴다. PAA 와 PVDF 는 등뼈의 길이를 맞추었다.</dd>
<dt>차이</dt><dd>두 바인더의 교환 에너지를 뺀 값. 오늘의 답은 모두 이 차이로 말한다. 두 계산에 똑같이 든 잘못은 뺄 때 지워진다.</dd>
<dt>문턱</dt><dd>이보다 작은 차이는 말하지 않기로 계산하기 전에 정한 값. 전하가 같은 짝은 0.05 eV, 다른 짝은 0.10 eV 다.</dd>
<dt>eV</dt><dd>에너지의 단위. 0.05 eV 가 다르면 실온에서 평형 상수가 일곱 배쯤 달라진다.</dd>
</dl>"""
against = "PVDF" if REF == F else "셀룰로스"
TWO = "<li>이웃한 –COO⁻ 둘이 Zn²⁺ 하나에 함께 붙는 계산도 했다. 물이 둘 나오는 식이라 위의 값과 견줄 수 없어 자료의 표에만 실었다.</li>\n" if any(x["식"].startswith("이웃한") and x["G"] is not None for x in r["그_밖의_식"]) else ""

body = f"""<body>
<main>

<h1>Zn 분리막 바인더 계산 {a.day}일차 — <span class="nb">PVDF 를</span> <span class="nb">PAA 로</span> 바꾸면 무엇이 달라지나</h1>
<p class="byline"><time datetime="{a.date}">{a.date}</time> · Zn–I₂ 전지 · MOF-808 분리막의 바인더 PVDF 와 PAA 비교</p>

<section class="summary" aria-label="요약">
<p><strong>한 것.</strong> 아연 이온 (Zn²⁺) 은 물 분자 여섯 개를 두르고 다닌다. 그 가운데 하나를 바인더가 대신할 때 에너지가 얼마나 드는지 계산했다. PAA 의 –COO⁻ 와 –COOH, PVDF, 셀룰로스를 똑같은 방법으로 계산해 견주었다.</p>
<p><strong>나온 것.</strong> {found}</p>
<p><strong>아직 모르는 것.</strong> 바인더가 요오드를 붙드는지 밀어내는지. 분리막 안에서 –COOH 와 –COO⁻ 가 어떤 비로 섞여 있는지.</p>
<p><strong>다음에 할 것.</strong> @@NEXT@@</p>
<p><strong>물어볼 것.</strong> {a.day - 1}일차와 같다. PAA 를 산 그대로 쓰는지 Na⁺ 로 중화해서 쓰는지, 분자량과 전해질의 pH, H 셀 원액의 I₂ 와 I⁻ 의 비.</p>
</section>

{WORDS}

<h2 id="why">왜 이 값을 보나</h2>
<p>바인더는 MOF 알갱이를 셀룰로스에 붙이는 풀이다. 분리막이 전해질에 잠기면 바인더도 Zn²⁺ 와 만난다. PAA 에는 산소를 가진 카복실기가 줄줄이 달려 있고, PVDF 에서 Zn²⁺ 에 닿을 수 있는 것은 F 뿐이다. 물 하나를 대신하기에 어느 쪽이 유리한지 견주면, 바인더를 바꿀 때 Zn²⁺ 를 둘러싼 물이 달라질 수 있는지 알 수 있다.</p>
<p class="eq">[Zn(H₂O)₆]²⁺ + 바인더 → [Zn(H₂O)₅(바인더)]²⁺ + H₂O</p>
<p>선행 연구 <a class="ref" href="#ref-1">[1]</a> 는 같은 식을 작은 분자의 –COO⁻, –COOH, –OH 로 계산했다. PVDF 의 F 로 계산한 값은 찾지 못했다. 바인더를 모아 정리한 리뷰 <a class="ref" href="#ref-2">[2]</a> 는 PVDF 에 Zn²⁺ 와 배위할 극성기가 없다고 적었다.</p>

<h2 id="shapes">Zn²⁺ 에 붙은 모양</h2>
<figure>
<!-- zn_draw:binders -->
<!-- /zn_draw -->
<figcaption>Figure 1. Binder fragments that replace one of the six water molecules on Zn²⁺, relaxed in water. All are drawn at one scale.</figcaption>
</figure>
<p>{shape}</p>
<p>종마다 시작 모양을 수백 개씩 만들어 가장 안정한 것을 골랐다. 두 묶음으로 나눠 따로 찾았고, 두 답은 많아야 {top:.2f} eV 어긋났다.{' ' + ARR if ARR else ''}</p>

<h2 id="against">{against} 와 견주면</h2>
<figure>
<!-- zn_draw:against -->
<!-- /zn_draw -->
<figcaption>Figure 2. Free energy of replacing one water with each binder, minus the same energy for {'PVDF' if REF == F else 'cellulose'}. Negative means more favourable than {'PVDF' if REF == F else 'cellulose'}. Bands were fixed beforehand as too close to call. The thin line under each dot spans the values found in the checks below.</figcaption>
</figure>
{chr(10).join('<p>' + ' '.join([said[k][0], *said[k][1]]) + '</p>' for k in others)}{chr(10) + '<p>' + LEFT + '</p>' if LEFT else ''}

<h2 id="checks">조건을 바꿔도 같은 답인가</h2>
<p>어느 쪽이 유리한지는 아래의 확인을 모두 넘을 때만 적는다. 이 규칙은 계산하기 전에 정했다. 표의 값은 {NAME[REF]} 의 교환 에너지를 뺀 차이 (eV) 이고, 음수면 그 바인더가 유리하다.</p>
<table class="values">
<thead><tr><th scope="col">확인</th>{HEAD}</tr></thead>
<tbody>
{CHECKS}
</tbody>
</table>
<p>‘막힘’ 은 부호가 바뀌거나 차이가 문턱 안으로 들어온 것이다. 하나라도 막히면 갈리지 않는다고 적는다. –COO⁻ 를 0.38 eV 덜어 내는 까닭은 2일차에 있다. 우리 방법은 아세트산 이온을 실험 <a class="ref" href="#ref-4">[4]</a> 보다 그만큼 세게 붙는 것으로 낸다.</p>
<p>{SULF}</p>

<h2 id="pairs">둘씩 모두 견준 답</h2>
<table class="values">
<thead><tr><th scope="col">견준 둘</th><th scope="col">차이 (eV)</th><th scope="col">문턱 (eV)</th><th scope="col">답</th></tr></thead>
<tbody>
{PAIRS}
</tbody>
</table>

<h2 id="limits">이 값이 말하지 않는 것</h2>
<ul>
<li>Zn²⁺ 를 붙잡는 힘이 아니다. 물과 자리를 바꿀 때 어느 쪽이 유리한지를 본 것이다.</li>
<li>토막 하나의 값이다. 분리막에 바인더가 얼마나 있는지, 젖은 막 안에서 어떻게 엉켜 있는지는 들어 있지 않다.</li>
<li>–COOH 와 –COO⁻ 의 비는 pH 가 정한다. 우리 전해질에서 잰 값이 없어서 둘을 섞은 값은 내지 않았다. 아크릴산 고분자를 입힌 다른 분리막에서는 pH 5.1 의 1 M Zn(OTf)₂ 속에서 절반 남짓 (56 – 63 %) 이 –COO⁻ 였다 <a class="ref" href="#ref-1">[1]</a>.</li>
<li>PAA 의 약점은 들어 있지 않다. 바인더를 정리한 리뷰는 PAA 가 산성이라 아연을 부식시킬 수 있고 물에서 붓기 쉽다고 적는다 <a class="ref" href="#ref-2">[2]</a>. 막의 산성과 붓는 정도는 실험으로 봐야 한다.</li>
<li>전지의 수명이나 이온 전도도를 이 값만으로 설명하지 않는다.</li>
{TWO}</ul>

<h2 id="status">지금 어디까지 왔나</h2>
<table class="steps">
<thead><tr><th scope="col">단계</th><th scope="col">하는 계산</th><th scope="col">나온 것과 남은 것</th><th scope="col">지금</th></tr></thead>
<tbody>
<tr><th scope="row">0 단계</th><td>물만 두른 Zn²⁺</td><td class="until">미리 정한 기준 넷을 다 통과했다</td><td class="state ready">끝</td></tr>
<tr><th scope="row">1 단계</th><td>작은 카복실산 이온 둘을 문헌과 실험에 맞대기</td><td class="until">–COO⁻ 가 실험보다 0.38 eV 세게 붙는 것으로 나왔다</td><td class="state ready">끝</td></tr>
<tr><th scope="row">2 단계</th><td>PAA 토막을 얼마나 길게 잡을지 정하기</td><td class="until">반복 단위 셋으로 정했다</td><td class="state ready">끝</td></tr>
<tr><th scope="row">3 단계</th><td><strong>교환 에너지.</strong> PAA, PVDF, 셀룰로스</td><td class="until">{'오늘 나왔다. 남은 확인 하나를 계산하고 있다' if any(x[2] == '남음' for x in said.values()) else '오늘 나왔다'}</td><td class="state ready">오늘</td></tr>
<tr><th scope="row">4 단계</th><td><strong>단계별 탈용매화 에너지.</strong> 물만 있을 때와 –COO⁻ 가 붙었을 때</td><td class="until">@@S4@@</td><td class="state">@@T4@@</td></tr>
<tr><th scope="row">5 단계</th><td><strong>ESP 지도</strong></td><td class="until">@@S5@@</td><td class="state">@@T5@@</td></tr>
<tr><th scope="row">6 단계</th><td><strong>요오드종 결합 에너지.</strong> I₂ 와 I₃⁻</td><td class="until">@@S6@@</td><td class="state">@@T6@@</td></tr>
</tbody>
</table>

<h2 id="open">물어볼 것</h2>
<ul>
<li><strong>PAA</strong> — 산 그대로 쓰는지, Na⁺ 로 중화해서 쓰는지. 분자량은 얼마인지. 전해질의 pH 를 잰 값이 있으면 함께. –COOH 와 –COO⁻ 가운데 어느 쪽 값을 앞에 놓고 읽을지가 이 답에서 갈린다.</li>
<li><strong>H 셀 원액</strong> — I₂ 와 I⁻ 를 어떤 비로 섞는지. I₂ 가 많으면 I₅⁻ 도 계산에 넣는다.</li>
</ul>

<h2 id="data">함께 보내는 자료</h2>
<!-- zn_pack -->
<!-- /zn_pack -->
<ul>
<li><strong>표 다섯 장 (CSV)</strong> — 바인더 둘씩 견준 답, 확인마다의 차이, 바인더마다의 교환 에너지와 그 밖의 식, Zn 과 산소·F 사이의 거리, 구조 목록. 엑셀이나 Origin 에서 열린다. 바인더 하나의 교환 에너지는 차이를 낸 재료로만 싣는다.</li>
<li><strong>구조 (CIF, XYZ)</strong> — 바인더 토막과, 그 토막이 붙은 Zn²⁺. CIF 는 VESTA 에서 바로 열린다. 결정이 아니라 분자 하나를 상자에 담은 것이라 격자 상수에는 뜻이 없다.</li>
</ul>

<h2 id="method">계산 방법</h2>
<p>프로그램은 ORCA 6.1.1, 계산 수준은 r2SCAN-3c, 물 모형은 SMD 다. 더 비싼 방법으로 다시 셈한 것은 ωB97X-D4/def2-TZVPP 다. 자유 에너지는 298 K 이고, 나온 물이 물속에 섞이는 몫 (55.34 M) 을 넣었다. PAA 토막은 헵탄-2,4,6-트라이카복실산, PVDF 토막은 2,2,4,4,6,6-헥사플루오로헵탄, 셀룰로스 토막은 포도당 고리 둘을 이은 메틸 4-O-메틸-β-셀로비오사이드다. –COO⁻ 는 카복실기 셋 가운데 하나만 수소를 떼었다.</p>

<h2 id="refs">참고 문헌</h2>
<ol class="refs">
<li id="ref-1"><a href="https://doi.org/10.1002/aenm.70929"><em>Adv. Energy Mater.</em>, 16, e70929 (2026)</a> — PAA 껍질을 입힌 셀룰로스 분리막의 교환 에너지</li>
<li id="ref-2"><a href="https://doi.org/10.1080/19475411.2026.2742896"><em>Int. J. Smart Nano Mater.</em>, 17, 2742896 (2026)</a> — 수계 아연 전지에 쓰는 바인더를 정리한 리뷰 (표 3)</li>
<li id="ref-3"><a href="https://doi.org/10.1002/adma.202004240"><em>Adv. Mater.</em>, 32, 2004240 (2020)</a> — 진한 ZnSO₄ 용액에서 황산 이온이 Zn²⁺ 에 맞닿은 몫을 Raman 으로 잰 것</li>
<li id="ref-4"><a href="https://doi.org/10.1016/j.abb.2016.04.010"><em>Arch. Biochem. Biophys.</em>, 611, 3 (2016)</a> — 아연과 아세트산 이온의 결합 상수 (표 1)</li>
</ol>

</main>
</body>
</html>
"""
for k, v in json.load(open(a.where, encoding="utf-8")).items():
    if k[0] == "T" and v == "끝":
        body = body.replace(f'<td class="state">@@{k}@@', f'<td class="state ready">@@{k}@@')
    body = body.replace(f"@@{k}@@", html.escape(v))
assert "@@" not in body, re.findall("@@[A-Z0-9]+@@", body)
open(a.out, "w", encoding="utf-8").write(css + body)
print("✅", a.out, "·", " · ".join(f"{k}: {said[k][2]}" for k in others))
