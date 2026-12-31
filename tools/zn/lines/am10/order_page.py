#!/usr/bin/env python3
"""order_page.py <3 단계 판독 JSON> <나갈 html> <날짜 YYYY-MM-DD> --day N --where <단계 표의 글 JSON> — 물 하나를 바인더로 바꾸는 에너지를 바인더끼리 견준 N 일차 페이지를 짓는다 (그림은 표식만 두고 zn_draw.py fill 이 채운다).
order_page.py keep <db/structures/zn_step3_relaxed_날짜> <판독 JSON>=<세트>=<푼 폴더[,폴더…]> … — 세트마다 (3 단계의 앞부분 · 나머지 · 있으면 두 배로 늘린 것 · 여섯째 확인) 종마다 답이 된 구조를 한 폴더에 남긴다 (그림과 자료가 이것을 읽는다). 6 단계 (요오드종) 의 두 세트에도 그대로 쓴다.
order_page.py --selftest
페이지도 keep 도 확정 기록만 받는다 (zn_rules.py 의 accept): 못 쓰게 되었거나 · 손댔거나 · 앞 단계의 기록이 바뀌었으면 아무것도 만들지 않는다. keep 은 판독이 고른 세트 · 이름표 · 잡의 구조만 담고, 출력과 구조를 영수증과 올린 지문에 맞대 본다.
글은 판정 (zn_rank.py 의 order · 개정 10 의 규칙 = zn_rules) 의 갈래마다 다 갖고 있고, 숫자는 전부 판독 JSON 에서 온다. 여섯째 확인이 남은 짝에는 어느 쪽이 낫다는 말을 적지 않는다. PAA 의 두 배열이 갈리거나 하나만 남았으면 배열마다 적고 'PAA 는' 이라고 쓰지 않는다. 떨어진 바인더는 허락한 문장 (규칙 23) 과 본 구조의 수 다섯을 적는다. '더 낮은 꼴이 남아 있을 수 있다' 는 표지가 붙은 종이 든 값에는 별표를 단다.
⛔ 문장은 3 단계의 등록 (db/properties/zn_step3b_binder_order_prereg_2026_12_28.json 7 절) 이 허락한 것만 쓴다: 두 바인더의 차로만 말하고, 바인더 하나의 교환 에너지는 본문에 적지 않는다 (자료의 표에만 '차를 낸 재료' 로 싣는다)."""
import argparse, hashlib, html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.join(HERE, "../../..")
sys.path.insert(0, os.path.join(HERE, ".."))


TOOL = (("zn_step3a_", "zn_bind"), ("zn_step3", "zn_rank"), ("zn_step6", "zn_iodine"))      # 세트 이름의 앞 → 그 판독을 낸 도구 (무엇의 판독인지는 그 도구의 KIND)


def keep(dest, *parts):
    """답의 구조 (이완이 끝난 것) → dest/<종>.xyz + INDEX.json. 확정 기록이 고른 세트 · 이름표 · 잡의 것만 담는다. 주 꼴이 하나도 안 남은 종은 '없음' 과 까닭만 적는다. 기록이 고른 종 가운데 하나라도 못 담으면 아무것도 남기지 않는다."""
    import importlib
    import zn_chain as C_
    import zn_rules as Q
    S = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest(); no = lambda m: sys.exit(f"⛔ {m}"); idx, seals, out, recs = {}, {}, {}, []
    if os.path.exists(dest):
        no(f"이미 있다: {dest}")
    for part in parts:
        reading, root, works = part.split("="); name = os.path.basename(os.path.abspath(root)); tool = next((m for h, m in TOOL if name.startswith(h)), None)
        if not tool:
            no(f"모르는 세트다: {name}")
        try:
            d = Q.accept(reading, importlib.import_module(tool).KIND)
        except Q.Refuse as x:
            no(x)
        seal = S(os.path.join(root, "SHA256SUMS")); recs.append((os.path.basename(reading), S(reading), d)); seals[name] = seal
        if d["확정"]["세트"].get(name) != seal:
            no(f"{name}: 그 판독이 읽은 세트가 아니다 (봉인)")
        spec = {s["name"]: s for s in json.load(open(os.path.join(root, "FUNNEL.json"), encoding="utf-8"))["species"]}; rows = {r["종"]: r for r in d["종"]}; want = d["고른_구조"]
        if less := sorted(set(spec) - set(rows)):
            no(f"{name}: 기록에 이 세트의 종이 다 있지 않다 ({less[0]})")
        for n, s in spec.items():
            r, w = rows[n], want.get(n)
            if n == "iodide" and w is None:                                 # I⁻ 는 원자 하나라 남길 구조가 없다
                continue
            if r["남은_잡"]:
                no(f"{n}: 아직 안 끝났다 ({r['남은_잡'][0]})")
            if w is None and r["답"]:
                no(f"{n}: 답이 있는데 고른 구조가 기록에 없다")
            job = w and f"{n}__{w['이름표']}_{'po' if w['잡'] == 'pf' else 'opt'}"
            if w is None:
                f = None
            elif w["고른_세트"] == name:
                src = [(os.path.join(x, job, job), json.load(open(os.path.join(x, job, "receipt.json"), encoding="utf-8"))) for x in works.split(",") if os.path.exists(os.path.join(x, job, "receipt.json")) and C_.run_seal(x) == seal]
                if not src:
                    no(f"{job}: 이 세트의 폴더에 이 잡이 없다")
                if any(q.get("state") != "done" or not os.path.exists(p + "_final.xyz") or not C_.whole(p, q) for p, q in src):
                    no(f"{job}: 끝난 잡이 아니거나 출력 · 구조가 영수증이나 올린 지문과 다르다")
                if len({S(p + "_final.xyz") for p, _ in src}) > 1:
                    no(f"{job}: 폴더마다 구조가 다르다")
                f = src[0][0] + "_final.xyz"
                if w.get("구조_sha256") not in (None, S(f)):
                    no(f"{job}: 구조가 판독이 본 것과 다르다")
            elif s.get("받은_값"):                                          # 앞 단계에서 받은 종 (사슬 3 의 rr) — 봉인한 세트에 든 구조. 그것이 앞 기록이 고른 것인지는 판독이 이미 봤다 (zn_rank.received_ok)
                f = os.path.join(root, "starts", f"{n}__R1.xyz")
                if f"{S(f)}  starts/{n}__R1.xyz" not in open(os.path.join(root, "SHA256SUMS"), encoding="utf-8").read().splitlines():
                    no(f"{n}: 받은 구조가 세트의 지문과 다르다")
            else:
                continue                                                  # 답이 두 배로 늘린 세트에서 나왔다 — 그 세트를 줄 때 담는다
            if n in idx:
                no(f"{n}: 세트 둘에 다 있다")
            if f is None:
                idx[n] = {"없음": next(iter((r.get("버린_것") or {}).values()), "까닭 없음"), "세트": name}; continue
            L = open(f, encoding="utf-8").read().split("\n"); k = int(L[0]); body = "\n".join([str(k), f"{n} {job} {w['고른_세트']} ORCA 6.1.1 r2SCAN-3c {'smd18' if re.match('i2|i3|iodide', n) else 'smd'}"] + [x.rstrip() for x in L[2:2 + k]]) + "\n"
            if len(body.split("\n")) != k + 3 or any(len(x.split()) < 4 for x in body.split("\n")[2:-1]):
                no(f"{n}: 원자 수가 첫 줄과 다르다")
            out[n] = body; idx[n] = {"파일": n + ".xyz", "세트": w["고른_세트"], "이름표": w["이름표"], "잡": job, "파일_sha256": hashlib.sha256(body.encode()).hexdigest(), "원본_sha256": S(f)}
    f0, h0, last = recs[-1]
    if off := [f for f, h, _ in recs if h != h0 and h not in (last["확정"].get("받은_판독") or {}).values()]:      # 다른 때의 앞부분을 섞지 않으려는 것이다
        no(f"{f0} 이 {off[0]} 에서 나온 것이 아니다")
    if less := sorted(set(last["고른_구조"]) - set(idx)):
        no(f"기록이 고른 종 가운데 못 담은 것이 있다 — 그 세트의 폴더를 안 줬다: {' · '.join(less)}")
    os.makedirs(dest)
    for n, b in out.items():
        open(os.path.join(dest, n + ".xyz"), "w", encoding="utf-8").write(b)
    json.dump({"schema": "zn_relaxed/v1", "_설명": f"{'6 단계 (요오드종의 결합)' if any(k.startswith('zn_step6') for k in seals) else '3 단계 (교환 에너지)'} 에서 종마다 자유 에너지가 가장 낮은 구조. 에너지는 여기 없다 — 판독 JSON 이 정본이다.", "판독": {"파일": f0, "sha256": h0}, "봉인": seals, "종": idx}, open(os.path.join(dest, "INDEX.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"✅ 구조 {len(out)} 개 → {dest}" + (f" · 없는 종 {len(idx) - len(out)}" if len(idx) > len(out) else ""))


def selftest():
    import shutil, subprocess, tempfile
    import zn_rank as R0
    n = [0, 0]

    def ok(c, m):
        n[0 if c else 1] += 1; print(("  ✓ " if c else "  ⛔ ") + m)
    tmp = tempfile.mkdtemp(prefix="order_page_"); w = os.path.join(tmp, "w.json"); json.dump({k: "—" for k in ("NEXT", "S2", "S4", "T4", "S5", "T5", "S6", "T6")}, open(w, "w"))

    def page(change=None, **k):
        f, o = os.path.join(tmp, "r.json"), os.path.join(tmp, "p.html"); after = k.pop("after", None); d = R0.toy_closed(change, **k); after and after(d); json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False)
        if os.path.exists(o): os.remove(o)
        p = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), f, o, "2026-01-01", "--day", "6", "--where", w], capture_output=True, text=True)
        t = open(o, encoding="utf-8").read() if os.path.exists(o) else ""
        return p.returncode, re.sub(r"\s+", " ", re.sub("<[^>]+>", "", t[t.index("<body"):] if t else "")), p.stderr + p.stdout, t
    ALL = {"PAA –COO⁻": -0.4, "PAA –COOH": 0.0, "PVDF": 0.4, "셀룰로스": 0.2}
    BAD = ("붙잡는다", "끌어당", "무조건", "우수", "가장 좋은", "수명이 ", "전도도가")      # 등록이 금지한 말 (‘붙잡는 힘’ 이 아니라는 문장은 따로 있다)
    BLOCK = "PAA 의 –COO⁻ 와 PVDF 의 F 는 이 계산으로 갈리지 않는다"; BOTH = "PAA 로 바꾸는 것이 PVDF 로 바꾸는 것보다 유리하다. –COO⁻ 든 –COOH 든 같다"; WAITS = "확인 하나가 남아 아직 답을 적지 않는다"; NOT_SAME = "두 값이 같다는 뜻이 아니다"
    for name, k, must, no in (
            ("둘 다 유리", dict(five=ALL), [BOTH, "반복 단위 셋의 토막으로 계산하면", "차이는 –COO⁻ 에서 0.80 eV, –COOH 에서 0.30 eV", "[Zn(H₂O)₆]²⁺ 의 물 하나를 PAA 의 –COO⁻ 로 바꾸는 것이 PVDF 의 F 로 바꾸는 것보다 0.80 eV 유리하다 (반복 단위 셋의 토막, 찾아본 모양 가운데 가장 안정한 것, 계산이 흔들리는 폭 0.03 eV)", "0.70 eV 까지 덜어 내도", "Every dot passed every check"], ["갈리지 않는다. 차이", WAITS, "남은 확인은", "grey ring"]),
            ("확인 하나가 남음", dict(), [WAITS, "계산 중", "남은 확인은 첫 껍질의 물을 하나 줄여", "확인 하나가 남았다", "확인 남음", "A grey ring did not"], [BOTH, "유리하다", "유리하게"]),
            ("–COO⁻ 만", dict(five=ALL, acid=dict(e=0.32)), ["PAA 의 –COO⁻ 로 바꾸는 것이 PVDF 의 F 로 바꾸는 것보다 0.80 eV 유리하다", "PAA 의 –COOH 와 PVDF 의 F 는 이 계산으로 갈리지 않는다", "차이가 0.03 eV 로, 말하기로 한 문턱 0.05 eV 를 넘지 않는다", NOT_SAME], [BOTH]),
            ("보정이 막음", dict(coo=dict(e=-0.05)), [BLOCK, "–COO⁻ 의 값에서 0.38 eV 덜어 내면 차이가 −0.02 eV 가 된다", "막힘"], [BOTH]),
            ("반지름이 막음", dict(coo=dict(e=-0.45, rz=0.40)), [BLOCK, "반지름을 1.39 Å 으로 바꾸면 차이가 +0.05 eV 가 된다"], []),
            ("다른 방법이 막음", dict(coo=dict(e=-0.45, hy=0.6)), [BLOCK, "더 비싼 방법으로 다시 셈하면 가리키는 쪽이 바뀐다"], []),
            ("에너지와 자유 에너지", dict(coo=dict(e=0.40, g=-0.45, rz=0.40)), [BLOCK, "에너지와 자유 에너지가 서로 다른 쪽을 가리킨다"], []),
            ("황산 이온이 막음", dict(bias=0.75), [BLOCK, "황산 이온에서 어긋난 만큼 –COO⁻ 의 값에서 0.76 eV 덜어 내면", "맞닿은 쪽을 0.75 eV 더 유리하게 냈다. 어긋난 것이다", "황산 이온에서 어긋난 만큼 –COO⁻ 를 0.76 eV 덜어 냄", "황산 이온에서 어긋난 만큼 –COO⁻ 를 0.74 eV 덜어 냄"], ["0.10 eV 안에서 맞았다"]),
            ("황산 이온이 반대쪽으로 어긋남", dict(five=ALL, bias=-0.30), ["맞닿은 쪽을 0.30 eV 덜 유리하게 냈다", "황산 이온에서 어긋난 만큼 –COO⁻ 에 0.29 eV 더함", "황산 이온에서 어긋난 만큼 –COO⁻ 에 0.31 eV 더함", "이만큼을 더해도 답이 같을 때만"], ["덜어 냄 (", "–COO⁻ 를 0.31"]),
            ("황산 이온이 어긋나도 남음", dict(five=ALL, bias=0.13), [BOTH, "맞닿은 쪽을 0.13 eV 더 유리하게 냈다. 어긋난 것이다", "이만큼을 덜어 내도 답이 같을 때만"], ["0.10 eV 안에서 맞았다"]),
            ("황산 이온이 보류", dict(five=ALL, bias=0.10), ["맞는지 어긋나는지 정할 수 없다", "두 끝을 다 걸어도"], ["어긋난 것이다", "안에서 맞았다"]),
            ("배열이 갈림", dict(five=ALL, acid=dict(e=0.28, other=0.03)), ["PAA 의 –COOH 와 PVDF 의 F 는 PAA 토막의 배열에 따라 답이 다르다", "곁가지가 번갈아 놓인 배열에서는 PAA 의 –COOH 로 바꾸는 것이 0.07 eV 유리하다 (계산이 흔들리는 폭 0.03 eV)", "곁가지가 한쪽으로 나란한 배열에서는 갈리지 않는다. 차이가 0.04 eV 로", "배열에 따라 다르다", "표 여섯 장", "PAA 의 배열마다 견준 답", "0.07 · 0.04", NOT_SAME], [BOTH, "–COOH 쪽이 유리하다"]),
            ("두 배열이 같은 말", dict(five=ALL, coo=dict(e=-0.45, other=0.02), acid=dict(e=0.05, other=0.02), cell=dict(e=0.25)), [BOTH, "두 배열의 차이는 –COO⁻ 에서 0.02 eV, –COOH 에서 0.02 eV 로 계산이 흔들리는 폭 (0.04 eV, 0.04 eV) 안이라, 둘 다 견주어 같은 말일 때만 적는다", "표 여섯 장"], ["배열에 따라"]),
            ("두 배열이 다 갈리지 않음", dict(five=ALL, acid=dict(e=0.32, other=0.02)), ["곁가지가 번갈아 놓인 배열에서는 차이가 0.03 eV 로", "곁가지가 한쪽으로 나란한 배열에서는 차이가 0.01 eV 로"], [BOTH]),
            ("더 낮은 모양의 표지", dict(five=ALL, low=("pvdf_w5",)), ["더 낮은 꼴 (더 안정한 모양) 이 남아 있을 수 있다. 시작 모양을 절반만 봤으면", "−0.80*", "0.80*"], []),
            ("표지는 쓴 종에만", dict(five=ALL, low=("paa3mm_m",)), [BOTH], ["*", "남아 있을 수 있다"]),
            ("황산 이온의 표지", dict(five=ALL, bias=0.13, low=("so4_w5_out1",)), ["0.13* eV 더 유리하게", "더 낮은 꼴"], ["−0.80*"]),
            ("다섯 + 하나가 막음", dict(five={**ALL, "PAA –COO⁻": 0.5}), [BLOCK, "첫 껍질의 물을 하나 줄여 세면 차이가 +0.10 eV 가 된다"], []),
            ("마지막 확인의 모양이 PVDF 에서 안 남음", dict(five={**ALL, "PVDF": None}), [BLOCK, "첫 껍질의 물을 하나 줄인 모양이 PVDF 의 F 에서는 이완하는 동안 남지 않아, 마지막 확인을 넘지 못했다.", "남지 않음 막힘"], ["계산 중", WAITS, BOTH]),
            ("마지막 확인의 모양이 셀룰로스에서 안 남음", dict(five={**ALL, "셀룰로스": None}), [BOTH, "PVDF 의 F 와 셀룰로스의 산소", "셀룰로스의 산소에서는 이완하는 동안 남지 않아"], ["계산 중", WAITS]),
            ("마지막 확인의 모양이 둘 다 안 남음", dict(five={**ALL, "PVDF": None, "셀룰로스": None}), ["모양이 PVDF 의 F 와 셀룰로스의 산소에서는 이완하는 동안 남지 않아"], ["계산 중"]),
            ("PVDF 가 떨어짐", dict(five=ALL, gone=("pvdf",)), ["이 모델과 탐색 조건에서 PVDF 의 F 가 물 한 분자를 대신한 안정한 첫 배위권 구조를 찾지 못했다", "이완해 본 구조는 12개이고, 남은 것 0개, 토막이 떨어진 것 12개, 다른 모양이 된 것 0개, 계산이 실패한 것 0개다", "셀룰로스와 견주었다", "–COO⁻ 에서 0.57 eV", "PAA 로 바꾸는 것이 셀룰로스 로 바꾸는 것보다".replace("셀룰로스 로", "셀룰로스로"), "셀룰로스와 견주면"], ["PVDF 로 바꾸는 것보다", "PVDF 의 F 는 이 계산으로", "PVDF 토막의 F 는 이완하면", "셀룰로스 와"]),
            ("PVDF 가 유리", dict(five={**ALL, "PVDF": -0.9}, pvdf=dict(e=-1.0)), ["PVDF 의 F 로 바꾸는 것이 PAA 의 –COOH 로 바꾸는 것보다 1.05 eV 유리하다"], [BOTH]),
            ("배열 하나가 떨어짐", dict(five=ALL, gone=("paa3rr_h",)), ["–COOH 는 곁가지가 번갈아 놓인 배열에서 물 한 분자를 대신한 안정한 첫 배위권 구조를 찾지 못했다. 이완해 본 구조는 12개이고", "이것을 PAA 전체의 답으로 쓰지 않는다", "나란한 PAA 배열의 –COOH 로 바꾸는 것이 PVDF 의 F 로 바꾸는 것보다 0.24 eV 유리하다"], [BOTH, "PAA 의 –COOH"]),
            ("넓은 폭", dict(five=ALL, acid=dict(e=0.05, w=0.31)), ["문턱 0.32 eV 를 넘지 않는다", "많아야 0.31 eV 어긋났다"], [BOTH])):
        rc, t, e, raw = page(**k)
        ok(rc == 0 and all(m in t for m in must) and not any(m in t for m in [*no, *BAD]), f"갈래 — {name}" + ("" if rc == 0 and all(m in t for m in must) and not any(m in t for m in [*no, *BAD]) else f" · 없는 말 {[m for m in must if m not in t]} · 있으면 안 되는 말 {[m for m in [*no, *BAD] if m in t]} {e[-200:]}"))
        ok("@@" not in raw and raw.count("<!-- zn_draw:") == 2 and raw.count("<!-- zn_pack -->") == 1 and raw.count("<dt>") == 6 and raw.count("[Zn(H₂O)₅(PAA–COO)]⁺ + H₂O") == 1 and "잰 오차의 한계가 아니라 결론이 버티는지 보는 값이다" in t and "각을 150° 로 조여도 고른 구조는 같다" in t and "밀어내" not in t and "담갔다 말리기만 한 분리막" in t and 0 < t.index("먼저 알아 둘 말") < t.index("왜 이 값을 보나") and "None" not in t and raw.count('class="state ready">끝<') == 3 and raw.count("<tr>") == raw.count("</tr>"), f"　　 {name}: 자리와 표가 온전하다")
    t0, t1 = page()[1], page(change=lambda d: next(x for x in d["그_밖의_식"] if x["식"].startswith("이웃한")).update(G=-1.0))[1]; ok("이웃한" not in t0 and "물이 둘 나오는 식이라" in t1 and "셀룰로스의 산소로 바꾸는 것이 PVDF 의 F 로" in page(five=ALL)[1] and "산소 로" not in t0 + t1 and "PVDF 의 F 와 셀룰로스의 산소" in t0, "이웃한 –COO⁻ 둘은 셈했을 때만 말한다 · 한글로 끝나는 이름에는 조사를 붙여 쓴다")
    t2 = page(five=ALL)[1]; t3 = page(five={k: v for k, v in ALL.items() if k != "셀룰로스"})[1]; ok([x.count("남은 확인은 첫 껍질의") for x in (t0, t2, t3)] == [2, 0, 1] and "6일차 — PVDF 를 PAA 로 바꾸면 무엇이 달라지나" in t0, "남은 확인은 요약과 본문에 한 번씩만 말한다 · 셀룰로스만 남았으면 본문에만")
    rc, _, e, _ = page(hole=("pvdf",)); ok(rc != 0 and "덜 모였다: PVDF" in e, "⛔음성: 값이 덜 모인 바인더가 있으면 짓지 않는다")
    for m_ in ({"남은_것": 1}, {"떨어진_것": 5, "다른_꼴": 4, "실패": 3}, {"떨어진_것": 11, "실패": 1}, {"떨어진_것": 11, "다른_꼴": 1}, {"본_것": 0, "떨어진_것": 0}):
        rc, _, e, _ = page(five=ALL, gone=("pvdf",), change=lambda d: next(iter(d["바인더"]["PVDF"]["떨어짐"].values())).update(m_)); ok(rc != 0 and "수가 안 맞는다" in e, f"⛔음성: 하나라도 남았거나 · 다른 모양이 되었거나 · 실패했는데 떨어졌다고 적힌 기록이면 짓지 않는다 {m_}")
    # 받는 문
    no_ = lambda word, **k_: (lambda r_: r_[0] != 0 and not r_[3] and word in r_[2])(page(five=ALL, **k_))
    ok(no_("확정 기록이 아니다", after=lambda d: d.pop("확정")) and no_("못 쓰게 된", after=lambda d: d.update(무효={"까닭": "다시 읽었다"})) and no_("지문이 다르다", after=lambda d: d["바인더"]["PVDF"].update(G=9.9)) and no_("다른 규칙이나 다른 판독", after=lambda d: d["확정"].update(무엇="3 단계 앞부분")) and no_("봉인이 저장소의 것과 다르다", after=lambda d: d.update(R0.Q.close({k: x for k, x in d.items() if k != "확정"}, R0.KIND, {R0.TOY: "0" * 64}))), "⛔음성: 확정 기록이 아니거나 · 못 쓰게 되었거나 · 손댔거나 · 다른 판독이거나 · 세트의 봉인이 다르면 아무것도 짓지 않는다")
    page(five=ALL); b0 = open(os.path.join(tmp, "p.html"), "rb").read(); p = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), os.path.join(tmp, "r.json"), os.path.join(tmp, "p.html"), "2026-01-01", "--day", "6", "--where", w], capture_output=True, text=True); ok(p.returncode != 0 and "이미 있다" in p.stderr and open(os.path.join(tmp, "p.html"), "rb").read() == b0, "⛔음성: 있는 페이지를 덮어쓰지 않는다")
    t6 = page(five=ALL, change=lambda d: d["물을_사이에_둔_쌍"]["so4_w6x"].update(더_곧은_각에서도_같은_답=False))[1]; ok("각을 150° 로 조이면 고르는 구조가 달라진다" in t6 and "같다. 진한" not in t6, "물을 사이에 둔 쌍: 각을 조였을 때 고른 구조가 바뀌면 그렇게 적는다")
    t7 = page(five=ALL, change=lambda d: d["두_배로_늘린_종"].update(pvdf={"폭_eV": 0.03}))[1]; ok("0.05 eV 넘게 어긋난 토막이 1개 있어서 시작 모양을 두 배로 늘려" in t7 and "두 배로 늘려" not in t2, "시작을 두 배로 늘린 종이 있으면 적는다")
    h2 = page(five=ALL, acid=dict(e=0.28, other=0.03))[3]; ok(h2.count('<th scope="col">PAA 의 –COOH<br>번갈아 놓인 PAA 배열</th>') == 1 and h2.count('<th scope="col">PAA 의 –COOH<br>나란한 PAA 배열</th>') == 1 and h2.count('<span class="off nb">막힘</span>') >= 1 and '<th scope="col">PAA 의 –COO⁻</th>' in h2, "확인 표: PAA 의 두 배열을 다 견준 짝은 두 칸 · 막힌 칸은 색이 다르다")
    ap2 = page(five=ALL, acid=dict(e=0.28, other=0.03), change=lambda d: d["순서"][3]["배열마다"][0].update(말="아직")); ok(ap2[0] != 0 and not ap2[3] and "배열마다의 말을 모르겠다" in ap2[2], "⛔음성: 배열 하나가 '아직' 인데 갈린다고 적힌 기록이면 짓지 않는다")
    rc, _, e, _ = page(change=lambda d: d["황산_이온"].update(말="모름")); ok(rc != 0 and "덜 모였다: 황산 이온" in e, "⛔음성: 황산 이온의 확인이 없으면 짓지 않는다")
    rc, _, e, _ = page(gone=("pvdf", "cell")); ok(rc != 0 and "견줄 바인더가 없다" in e, "⛔음성: PVDF 와 셀룰로스가 다 떨어지면 손으로 본다")
    rc, _, e, _ = page(change=lambda d: d["순서"][1].update(말="갈리지 않는다", 까닭=["모르는 까닭"])); ok(rc != 0 and "모르는 까닭" in e, "⛔음성: 모르는 까닭은 그냥 옮기지 않고 멈춘다")
    rc, _, e, _ = page(change=lambda d: d["순서"][1].update(차={**d["순서"][1]["차"], "G": -0.1}), five=ALL); ok(rc != 0 and "다르다" in e, "⛔음성: 적힌 차가 바인더의 값과 안 맞으면 짓지 않는다")
    rc, _, e, _ = page(change=lambda d: d["순서"][1].update(말="뒤가 낫다"), five=ALL); ok(rc != 0 and "모르는 말이다" in e, "⛔음성: 적힌 말이 차의 부호와 다르면 짓지 않는다")
    rc, _, e, _ = page(change=lambda d: d["순서"][1].update(토막=["paa3mm_m", d["순서"][1]["토막"][1]]), five=ALL); ok(rc != 0 and "다르다" in e, "⛔음성: 짝에 적힌 토막이 바인더가 고른 토막과 다르면 짓지 않는다")
    t4 = page(five=ALL, cell=dict(e=0.25, rz=0.45))[1]; ok("셀룰로스의 산소와 PVDF 의 F 는 이 계산으로 갈리지 않는다. 물 모형에 넣는 Zn 의 반지름을 1.39 Å 으로 바꾸면 차이가 +0.10 eV 가 된다" in t4, "PVDF 가 앞에 적힌 짝은 까닭에 든 수의 부호도 우리 표의 것으로 뒤집는다")
    t5 = page(five=ALL, gone=("pvdf",))[1]; ok(t5.count("이완해 본 구조는 12개이고, 남은 것 0개, 토막이 떨어진 것 12개") == 2, "떨어진 바인더: 본 구조의 수를 요약과 모양 절에 다 적는다")
    ok("황산 이온에서 어긋난 만큼" not in t0 and "황산 이온에서 어긋난 만큼 –COO⁻ 를 0.12 eV 덜어 냄" in page(bias=0.13)[1], "확인 표: 어느 짝에도 해당 없는 확인은 줄이 없다")
    raw = page(five=ALL, acid=dict(e=0.05, w=0.31))[3]; row = re.search(r'PAA 의 –COOH 와 PVDF 의 F</th>(.*?)</tr>', raw)[1]; ok(re.sub("<[^>]+>", "|", re.sub("</?span[^>]*>", "", row)).strip("|").split("||") == ["0.30", "0.32", "갈리지 않는다"], "둘씩 견준 표: 막힌 짝은 갈리지 않는다고 적는다")
    ok("많아야 0.07 eV 어긋났다" in page(five=ALL, change=lambda d: d["값_Eh"]["zn_paa3mm_h"].update(폭=0.07))[1] and "많아야 0.02 eV 어긋났다" in t2, "훑기 폭: 종마다의 폭 가운데 가장 넓은 것 (쓰지 않은 배열의 것까지)")
    # 구조 남기기 — 만든 저장소 (세트의 봉인) · 만든 작업 폴더 (러너의 기록 · 영수증 · 출력 · 끝 구조) · 확정 기록
    import contextlib, io
    import zn_bind as B0
    import zn_chain as C0
    import zn_iodine as I0
    import zn_rules as Q0
    RP = os.path.join(tmp, "repo"); sh = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest(); SEAL = {}; js = lambda f, d: json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False)
    s2, sa, sb, sd, s6, s7 = (f"zn_step{x}_2099_01_01" for x in ("2a", "3a", "3b", "3d", "6a", "6b")); root = lambda n_: os.path.join(RP, "db/inputs", n_); IDX = lambda name: json.load(open(os.path.join(tmp, name, "INDEX.json"), encoding="utf-8"))

    def mkset(n_, names, given=()):
        os.makedirs(os.path.join(root(n_), "starts")); js(os.path.join(root(n_), "FUNNEL.json"), {"species": [{"name": x, **({"받은_값": {"G": 0.0}} if x in given else {})} for x in names]})
        for x in given:
            open(os.path.join(root(n_), "starts", x + "__R1.xyz"), "w").write("1\ny\nZn 1 0 0\n")
        open(os.path.join(root(n_), "SHA256SUMS"), "w").write("".join(f"{sh(os.path.join(root(n_), x))}  {x}\n" for x in ["FUNNEL.json"] + [f"starts/{y}__R1.xyz" for y in given])); SEAL[n_] = sh(os.path.join(root(n_), "SHA256SUMS"))

    def put(w_, set_, j_, x, state="done"):
        d = os.path.join(tmp, w_, j_); os.makedirs(d, exist_ok=True); js(os.path.join(tmp, w_, "RUNNER.json"), {"seal": SEAL[set_]}); open(os.path.join(d, j_ + ".out"), "w").write("out " + j_); open(os.path.join(d, j_ + "_final.xyz"), "w").write(f"1\nCoordinates from ORCA-job E -1.123456\nZn {x} 0 0\n")
        js(os.path.join(d, "receipt.json"), {"state": state, "out_sha256": sh(os.path.join(d, j_ + ".out")), "final_xyz_sha256": sh(os.path.join(d, j_ + "_final.xyz"))})
    row = lambda n_, tag=None, left=(), why=None: {"종": n_, "남은_잡": list(left), "답": tag and {"이름표": tag, "잡": "fq" if tag != "R1" else None}, "버린_것": {"A1": why} if why else {}}; pk = lambda set_, tag, j_="fq": {"고른_세트": set_, "이름표": tag, "잡": j_, "E": -1.0, "G": -1.0}

    def record(f, kind, names, rows_, want, parents=()):
        p = os.path.join(tmp, f); Q0.dump(p, Q0.close({"종": rows_, "고른_구조": want}, kind, {n_: SEAL[n_] for n_ in names}, parents)); return p

    def kept(name, *parts):
        b_, ac = io.StringIO(), Q0.accept; Q0.accept = lambda f_, k_, *r_: ac(f_, k_, RP)
        try:
            with contextlib.redirect_stdout(b_):
                keep(os.path.join(tmp, name), *parts)
            return 0, b_.getvalue()
        except SystemExit as x:
            return 1, str(x) + ("" if not os.path.exists(os.path.join(tmp, name)) or name == "k1" else " · 폴더가 남았다")
        finally:
            Q0.accept = ac
    for n_, names, given in ((s2, ["x"], ()), (sa, ["cell_w5", "cell"], ()), (sb, ["paa3rr_m", "pvdf_w5", "pvdf"], ("paa3rr_m",)), (sd, ["pvdf"], ()), (s6, ["i2_cell", "paa3rr_h", "iodide"], ("paa3rr_h",)), (s7, ["i3_cell", "cell"], ("cell",))):
        mkset(n_, names, given)
    put("w1", sa, "cell_w5__A2_opt", 0); put("w2", sa, "cell__B1_po", 0); put("w3", sb, "pvdf__A1_opt", 3); put("w4", sd, "pvdf__B2_opt", 4); put("w6", s6, "i2_cell__A2_opt", 5); put("w7", s7, "i3_cell__A1_opt", 6)
    wa = {"cell_w5": pk(sa, "A2"), "cell": pk(sa, "B1", "pf")}; wb = {**wa, "paa3rr_m": pk(s2, "A7"), "pvdf": pk(sb, "A1")}; ra = [row("cell_w5", "A2"), row("cell", "B1")]; rb = [row("paa3rr_m", "R1"), row("pvdf_w5", why="F 가 첫 껍질에서 나갔다"), row("pvdf", "A1")]
    fa = record("zn_step3a_reading_2099_01_01.json", B0.KIND, [sa, s2], ra, wa); fb = record("zn_step3_reading_2099_01_01.json", R0.KIND, [sb, sa, s2], rb, wb, [fa]); at_ = lambda *ws: ",".join(os.path.join(tmp, x) for x in ws); PA, PB = f"{fa}={root(sa)}={at_('w1', 'w2')}", f"{fb}={root(sb)}={at_('w3')}"
    rc, e = kept("k1", PA, PB); I = IDX("k1") if rc == 0 else {"종": {}, "봉인": {}}
    ok(rc == 0 and {k: (x.get("세트"), x.get("이름표"), x.get("잡")) for k, x in I["종"].items() if "없음" not in x} == {"cell_w5": (sa, "A2", "cell_w5__A2_opt"), "cell": (sa, "B1", "cell__B1_po"), "paa3rr_m": (s2, "A7", "paa3rr_m__A7_opt"), "pvdf": (sb, "A1", "pvdf__A1_opt")} and I["종"]["pvdf_w5"] == {"없음": "F 가 첫 껍질에서 나갔다", "세트": sb} and not os.path.exists(os.path.join(tmp, "k1", "pvdf_w5.xyz")) and "-1.123456" not in open(os.path.join(tmp, "k1", "cell.xyz")).read() and I["봉인"] == {sa: SEAL[sa], sb: SEAL[sb]} and I["판독"]["sha256"] == sh(fb), "구조 남기기: 세트 둘 · 폴더 둘 · 밀어서 다시 낸 것 · 받은 구조 (앞 세트의 이름으로) · 떨어진 종은 까닭만 · 에너지가 적힌 줄은 우리 것으로" + ("" if rc == 0 else e))
    ok(set(C0.bound(os.path.join(tmp, "k1"), json.load(open(fb, encoding="utf-8")), list(wb))) == {*wb, "pvdf_w5"}, "남긴 구조: 판독이 고른 것과 하나하나 맞는다 (그림과 자료가 다시 맞대 본다)")
    ok("이미 있다" in kept("k1", PA, PB)[1], "⛔음성: 있는 폴더에 덮어쓰지 않는다")
    ok("3 단계 (교환 에너지)" in I["_설명"] and "r2SCAN-3c smd\n" in open(os.path.join(tmp, "k1", "cell.xyz"), encoding="utf-8").read(), "남긴 구조: 어느 단계의 것이고 어느 물 모형인지 적는다")
    says = lambda word, *parts: (lambda r_: r_[0] == 1 and word in r_[1] and "폴더가 남았다" not in r_[1])(kept("kx", *parts))
    ok(says("못 담은 것이 있다 — 그 세트의 폴더를 안 줬다: cell · cell_w5", PB) and says("이 잡이 없다", PA.replace(at_("w1", "w2"), at_("w1")), PB) and says("이 잡이 없다", PA, PB.replace(at_("w3"), at_("w4"))), "⛔음성: 앞부분의 세트를 안 줬거나 · 잡이 없거나 · 다른 세트를 돌린 폴더면 아무것도 안 남긴다")
    f3 = os.path.join(tmp, "w3", "pvdf__A1_opt", "pvdf__A1_opt"); old = {x: open(f3 + x, "rb").read() for x in (".out", "_final.xyz")}; bad_ = []
    for x in old:
        open(f3 + x, "ab").write(b" "); bad_.append(says("영수증이나 올린 지문과 다르다", PA, PB)); open(f3 + x, "wb").write(old[x])
    put("w3", sb, "pvdf__A1_opt", 3, "failed"); bad_.append(says("끝난 잡이 아니거나", PA, PB)); put("w3", sb, "pvdf__A1_opt", 3); open(os.path.join(tmp, "w3", "SHA256SUMS"), "w").write(f"{'0' * 64}  pvdf__A1_opt/pvdf__A1_opt.out\n"); bad_.append(says("올린 지문과 다르다", PA, PB)); os.remove(os.path.join(tmp, "w3", "SHA256SUMS"))
    put("w3b", sb, "pvdf__A1_opt", 5); bad_.append(says("폴더마다 구조가 다르다", PA, PB.replace(at_("w3"), at_("w3", "w3b")))); ok(bad_ == [True] * 5, f"⛔음성: 출력이나 구조가 바뀌었거나 · 끝난 잡이 아니거나 · 올린 지문과 다르거나 · 폴더 둘에 다른 구조가 있으면 아무것도 안 남긴다 {bad_}")
    put("w3c", sd, "pvdf__A1_opt", 7); rc, e = kept("k3", PA, PB.replace(at_("w3"), at_("w3", "w3c"))); fw = {x: record(f"zn_step3_reading_2099_01_1{i}.json", R0.KIND, [sb, sa, s2], rb, {**wb, "pvdf": {**wb["pvdf"], "구조_sha256": x}}, [fa]) for i, x in enumerate((sh(f3 + "_final.xyz"), "0" * 64))}; q3 = [kept(f"k3{i}", PA, PB.replace(fb, f_)) for i, f_ in enumerate(fw.values())]
    ok(rc == 0 and "Zn 3" in open(os.path.join(tmp, "k3", "pvdf.xyz")).read() and q3[0][0] == 0 and q3[1][0] == 1 and "판독이 본 것과 다르다" in q3[1][1], "구조 남기기: 다른 세트를 돌린 폴더에 같은 이름의 잡이 있어도 섞이지 않는다 · ⛔음성: 구조가 판독이 적은 지문과 다르면 거부")
    g3 = os.path.join(root(sb), "starts", "paa3rr_m__R1.xyz"); b3 = open(g3, "rb").read(); open(g3, "ab").write(b" "); n1 = says("받은 구조가 세트의 지문과 다르다", PA, PB); open(g3, "wb").write(b3)
    f9 = record("zn_step3a_reading_2099_01_09.json", B0.KIND, [sa, s2], ra, {**wa, "cell": {**wa["cell"], "G": -2.0}}); n2 = says("나온 것이 아니다", PA.replace(fa, f9), PB); n3 = says("다른 판독", PA.replace(fa, fb), PB); f8 = record("a8.json", B0.KIND, [s2], ra, wa); n4 = says("읽은 세트가 아니다", PA.replace(fa, f8), PB)
    d9 = json.load(open(fb, encoding="utf-8")); d9["고른_구조"]["pvdf"]["이름표"] = "B9"; js(os.path.join(tmp, "b9.json"), d9); n5 = says("지문이 다르다", PA, PB.replace(fb, os.path.join(tmp, "b9.json"))); n6 = says("모르는 세트", PA.replace(sa, "zn_step9_2099_01_01"), PB)
    ok([n1, n2, n3, n4, n5, n6] == [True] * 6, f"⛔음성: 받은 구조가 바뀌었거나 · 다른 때의 앞부분이거나 · 다른 판독이거나 · 그 세트를 안 읽은 기록이거나 · 손댄 기록이거나 · 모르는 세트 {[n1, n2, n3, n4, n5, n6]}")
    fu, fm, fz = (record(f"{x}.json", R0.KIND, [sb, sa, s2], r_, w_, [fa]) for x, r_, w_ in (("bu", [*rb[:2], row("pvdf", "A1", ["pvdf__A1_fq"])], wb), ("bm", rb[:2], wb), ("bz", rb, {k: x for k, x in wb.items() if k != "pvdf"}))); ok(says("아직 안 끝났다", PA, PB.replace(fb, fu)) and says("다 있지 않다", PA, PB.replace(fb, fm)) and says("답이 있는데", PA, PB.replace(fb, fz)), "⛔음성: 덜 끝났거나 · 기록에 빠진 종이 있거나 · 답이 있는데 고른 구조가 안 적혔으면 멈춘다")
    fd = record("bd.json", R0.KIND, [sb, sa, s2, sd], rb, {**wb, "pvdf": pk(sd, "B2")}, [fa]); PD = f"{fd}={root(sb)}={at_('w3')}"; rc, e = kept("k2", PA, PD, f"{fd}={root(sd)}={at_('w4')}"); I2 = IDX("k2")["종"] if rc == 0 else {}; ok(rc == 0 and (I2["pvdf"]["세트"], I2["pvdf"]["잡"]) == (sd, "pvdf__B2_opt") and says("못 담은 것이 있다 — 그 세트의 폴더를 안 줬다: pvdf", PA, PD), "두 배로 늘린 세트에서 답이 나온 종은 그 세트를 줄 때 담는다 · ⛔음성: 안 주면 멈춘다" + e * bool(rc))
    w6 = {"i2_cell": pk(s6, "A2"), "paa3rr_h": pk(s2, "A3"), "i3_cell": pk(s7, "A1"), "cell": pk(sa, "B1", "pf")}; r6 = [row("i2_cell", "A2"), row("iodide", "R1"), row("paa3rr_h", "R1"), row("i3_cell", "A1"), row("cell", "R1")]; f6 = record("zn_step6_reading_2099_01_01.json", I0.KIND, [s6, s7, s2], r6, w6); P6 = (f"{f6}={root(s6)}={at_('w6')}", f"{f6}={root(s7)}={at_('w7')}"); rc, e = kept("k6", *P6); I6 = IDX("k6") if rc == 0 else {"_설명": "", "종": {}, "봉인": {}}
    ok(rc == 0 and "6 단계 (요오드종의 결합)" in I6["_설명"] and "r2SCAN-3c smd18\n" in open(os.path.join(tmp, "k6", "i2_cell.xyz"), encoding="utf-8").read() and "r2SCAN-3c smd\n" in open(os.path.join(tmp, "k6", "cell.xyz"), encoding="utf-8").read() and {k: x["세트"] for k, x in I6["종"].items()} == {k: x["고른_세트"] for k, x in w6.items()} and set(I6["봉인"]) == {s6, s7}, "구조 남기기: 두 세트를 담은 기록 (6 단계) 은 세트마다 제 종만 · 요오드가 든 종은 SMD18 이라고 적는다" + e * bool(rc))
    mkset("zn_step6b_2099_01_02", ["cell", "paa3rr_h"], ("cell", "paa3rr_h")); f7 = record("z7.json", I0.KIND, [s6, "zn_step6b_2099_01_02", s2], r6, w6); ok(says("세트 둘에 다 있다", f"{f7}={root(s6)}={at_('w6')}", f"{f7}={root('zn_step6b_2099_01_02')}={at_('w7')}"), "⛔음성: 같은 종이 두 세트에 있으면 멈춘다")
    H = page(five=ALL, gone=("pvdf",))[3]; used, listed = set(re.findall(r'href="#(ref-\d+)"', H)), re.findall(r'<li id="(ref-\d+)"', H)
    ok(used == set(listed) and len(listed) == len(set(listed)), f"참고 문헌: 부르는 것과 목록이 맞는다 {sorted(used ^ set(listed))}")
    b_ = [x for x in re.findall(r"<li>(.*?)</li>", H, re.S) if x.startswith("PVDF 가 쓸모없다는 뜻이 아니다")]; ok(len(b_) == 1 and set(re.findall(r"#(ref-\d+)", b_[0])) == {"ref-3", "ref-5", "ref-6"} and "별 도움이 안 됐다는 논문도" in b_[0], "PVDF 만 입힌 막: 도움이 됐다는 두 편과 안 됐다는 한 편을 함께 적는다")
    shutil.rmtree(tmp); print(f"통과 {n[0]} · 실패 {n[1]}"); return 1 if n[1] else 0


if "--selftest" in sys.argv:
    sys.exit(selftest())
if sys.argv[1:2] == ["keep"]:
    sys.exit(keep(*sys.argv[2:]))
ap = argparse.ArgumentParser(); ap.add_argument("reading"); ap.add_argument("out"); ap.add_argument("date"); ap.add_argument("--day", type=int, required=True); ap.add_argument("--where", required=True)
a = ap.parse_args()
import zn_rank as R  # noqa: E402
import zn_rules as RULES  # noqa: E402
if os.path.exists(a.out):
    sys.exit(f"⛔ 이미 있다: {a.out}")
try:
    r = RULES.accept(a.reading, R.KIND)
except RULES.Refuse as x:
    sys.exit(f"⛔ {x}")
T, SO, FLAG = r["바인더"], r.get("황산_이온") or {}, r["표지"][RULES.LOWER]
less = [k for k, x in T.items() if x.get("아직")] + ["황산 이온"] * (SO.get("말") not in ("맞는다", "어긋난다", "보류"))
if less or any(p["말"] == "아직" for p in r["순서"]):
    sys.exit(f"⛔ 값이 덜 모였다: {' · '.join(less) or '순서'}")
M, H_, F, C = "PAA –COO⁻", "PAA –COOH", "PVDF", "셀룰로스"
NAME = {M: "PAA 의 –COO⁻", H_: "PAA 의 –COOH", F: "PVDF 의 F", C: "셀룰로스의 산소"}        # 모두 받침이 없는 소리로 끝난다 → 는 · 와 · 로
SET_ = {"rr": "곁가지가 번갈아 놓인 배열", "mm": "곁가지가 한쪽으로 나란한 배열"}; TURN = {"rr": "번갈아 놓인 PAA 배열", "mm": "나란한 PAA 배열"}      # PAA 토막의 두 배열 (paa3rr_ · paa3mm_)
way = lambda n: (re.match(r"paa3(rr|mm)", n) or [None, None])[1]
ALONE = {k for k, x in T.items() if x["토막"] and x["떨어진_배열"]}         # 배열 하나만 남은 바인더 — 그 말은 바인더의 말이 아니라 남은 배열의 말이다 (규칙 15)
for k in ALONE & {M, H_}:
    NAME[k] = f"{TURN[way(T[k]['토막'])]}의 {k.split()[-1]}"
with_ = lambda k, j: (k if k not in NAME else NAME[k]) + ("" if NAME.get(k, k)[-1] >= "가" else " ") + j      # 한글로 끝나는 이름에는 조사를 붙여 쓴다
GONE = {k for k, x in T.items() if not x["토막"]}
REF = F if F not in GONE else C
if REF in GONE:
    sys.exit("⛔ 견줄 바인더가 없다 (PVDF 도 셀룰로스도 떨어졌다) — 글을 손으로 고친다")
PAIR = {}
for p in r["순서"]:
    if p["차"] and (p["토막"] != [T[p["앞"]]["토막"], T[p["뒤"]]["토막"]] or any(abs(p["차"][k] - (T[p["앞"]][k] - T[p["뒤"]][k])) > 1e-9 for k in R.K)):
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


who = lambda names: at_all(list(dict.fromkeys(next(k for k, ns in R.BINDERS if n in ns) for n in names)))


def why(s, sg):
    """zn_rank.compare 가 적은 까닭 하나 → 처음 보는 사람이 읽을 문장. sg = 우리 표의 부호."""
    v = lambda m, i: num(sg * float(m[i])); cut = lambda x: f"{abs(float(x)):.2f} eV {'덜어 내면' if float(x) > 0 else '더하면'}"
    for pat, f in ((r"차 ([\d.]+) eV 가 문턱 ([\d.]+) eV 를 넘지 않는다", lambda m: f"차이가 {m[1]} eV 로, 말하기로 한 문턱 {m[2]} eV 를 넘지 않는다."),
                   (r"ΔE 와 ΔG 의 부호가 다르다", lambda m: "에너지와 자유 에너지가 서로 다른 쪽을 가리킨다."),
                   (r"혼성 범함수에서 부호가 다르다", lambda m: "더 비싼 방법으로 다시 셈하면 가리키는 쪽이 바뀐다."),
                   (r"G 가 똑같은 다른 구조가 있다 \([\w · ]+\) — .+", lambda m: "자유 에너지가 똑같은 다른 구조가 있다. 확인 계산은 고른 구조로만 해서, 어느 것을 골라도 같은 답인지 볼 수 없다."),
                   (r"Zn 반지름을 1\.39 Å 로 바꾸면 차가 ([+-][\d.]+) eV 가 된다", lambda m: f"물 모형에 넣는 Zn 의 반지름을 {nb('1.39 Å')} 으로 바꾸면 차이가 {v(m, 1)} eV 가 된다."),
                   (r"–COO⁻ 를 ([+-]0\.38) eV 옮기면 차가 ([+-][\d.]+) eV 가 된다", lambda m: f"–COO⁻ 의 값에서 {cut(m[1])} 차이가 {v(m, 2)} eV 가 된다."),
                   (r"Zn 반지름을 1\.39 Å 로 바꾸고 –COO⁻ 를 ([+-]0\.30) eV 옮기면 차가 ([+-][\d.]+) eV 가 된다", lambda m: f"Zn 의 반지름을 {nb('1.39 Å')} 으로 바꾸고 –COO⁻ 의 값에서 {cut(m[1])} 차이가 {v(m, 2)} eV 가 된다."),
                   (r"황산 이온에서 잰 어긋남의 끝 ([+-][\d.]+) eV 를 –COO⁻ 에 걸면 차가 ([+-][\d.]+) eV 가 된다", lambda m: f"황산 이온에서 어긋난 만큼 –COO⁻ 의 값에서 {cut(m[1])} 차이가 {v(m, 2)} eV 가 된다."),
                   (r"다섯 \+ 둘째 껍질 하나로 세면 차가 ([+-][\d.]+) eV 가 된다", lambda m: f"첫 껍질의 물을 하나 줄여 세면 차이가 {v(m, 1)} eV 가 된다."),
                   (r"다섯 \+ 둘째 껍질 하나로 세면 차 ([+-][\d.]+) eV 가 폭 ([\d.]+) eV 를 넘지 않는다", lambda m: f"첫 껍질의 물을 하나 줄여 세면 차이가 {v(m, 1)} eV 인데, 그 셈이 흔들리는 폭 {m[2]} eV 보다 작다."),
                   (r"다섯 \+ 둘째 껍질 하나의 꼴이 이완하면 남지 않는다 \(([\w · ]+)\)", lambda m: f"첫 껍질의 물을 하나 줄인 모양이 {who(m[1].split(' · '))} 이완하는 동안 남지 않아, 마지막 확인을 넘지 못했다.")):
        m = re.fullmatch(pat, s)
        if m:
            return f(m)
    sys.exit(f"⛔ 모르는 까닭이다: {s}")


set_ = lambda names: " · ".join(SET_[way(n)] for n in names if way(n))
NONE_ = {M: "PAA 의 –COO⁻", H_: "PAA 의 –COOH", **{k: R.WHAT[n] for k, n in ((F, "pvdf"), (C, "cell"))}}
fell = lambda k: R.NONE.format(NONE_[k])                                   # 규칙 23 의 꼴로만 쓴다
FIVE = (("남은_것", "남은 것"), ("떨어진_것", "토막이 떨어진 것"), ("다른_꼴", "다른 모양이 된 것"), ("실패", "계산이 실패한 것"))


def counted(k, only=None):
    """떨어진 바인더 (또는 배열 only) → 본 구조의 수 다섯을 적은 한 문장 (규칙 5). 하나라도 남았거나 · 다른 모양이 되었거나 · 실패했으면 '떨어졌다' 고 쓸 수 없어서 멈춘다."""
    C_ = [c for n, c in (T[k].get("떨어짐") or T[k]["떨어진_배열"]).items() if c and only in (None, n)]
    if not C_:
        sys.exit(f"⛔ {k}: 떨어졌다는데 본 구조의 수가 없다")
    s = {q: sum(c[q] for c in C_) for q in C_[0]}
    if s["남은_것"] or s["다른_꼴"] or s["실패"] or not s["본_것"] or s["본_것"] != s["떨어진_것"]:
        sys.exit(f"⛔ {k}: 떨어진 구조의 수가 안 맞는다 {s}")
    return f"이완해 본 구조는 {s['본_것']}개이고, " + ", ".join(f"{w} {s[q]}개" for q, w in FIVE) + "다."


def each(p, sg):
    """갈리지 않는 까닭들 — PAA 의 두 배열을 다 견줬고 까닭이 서로 다르면 배열마다 적는다."""
    E = p.get("배열마다") or []
    if len({tuple(e["까닭"]) for e in E}) < 2:
        return [why(s, sg) for s in p["까닭"]]
    return [f"{set_(e['토막'])}에서는 " + (" ".join(why(s, sg) for s in e["까닭"]) if e["까닭"] else "확인을 다 넘는다.") for e in E]


def better(x, y, d, p=None):
    """유리하다는 한 문장. d = 우리 표의 차 (x − y) · p = 짝의 줄이면 등록이 허락한 꼴 (모형의 조건을 함께) 로 적는다."""
    win, lose = (x, y) if d < 0 else (y, x)
    return f"{'[Zn(H₂O)₆]²⁺ 의' if p else 'Zn²⁺ 를 둘러싼'} 물 하나를 {with_(win, '로')} 바꾸는 것이 {with_(lose, '로')} 바꾸는 것보다 {mag(d)} eV 유리하다" + (f" (반복 단위 셋의 토막, 찾아본 모양 가운데 가장 안정한 것, 계산이 흔들리는 폭 {p['폭']:.2f} eV)" if p else "") + "."


def say(x, y):
    """바인더 둘의 답 → (짧은 한 문장, 본문의 한 문장, 뒤따르는 문장들, 갈래). 갈래 = x · y (유리한 쪽) · 남음 · 막힘 · 배열 · 없음. 여섯째 확인이 남은 짝에는 어느 쪽이 낫다는 말도 수도 적지 않는다."""
    p, sg = pair(x, y); gone = [k for k in (x, y) if k in GONE]
    if gone:
        s = " ".join(fell(k) + "." for k in gone); return s, s, ["그래서 견줄 값이 없다."], "없음"
    both = f"{with_(x, '와')} {with_(y, '는')}"
    if p["말"] == R.LEFT:
        s = f"{both} 확인 하나가 남아 아직 답을 적지 않는다."; return s, s, [], "남음"
    if p["말"] == R.APART:                                              # PAA 의 두 배열이 서로 다른 말을 한다 → 배열마다 적는다 (규칙 15)
        L = []
        for e in p["배열마다"]:
            d = sg * e["차"]["G"]; w = f"{set_(e['토막'])}에서는 "
            if e["말"] == "갈리지 않는다":
                L.append(w + "갈리지 않는다. " + " ".join(why(s, sg) for s in e["까닭"]))
            else:
                if e["말"] != R.WIN[e["차"]["G"] > 0]:
                    sys.exit(f"⛔ {x} ↔ {y}: 배열마다의 말을 모르겠다 ({e['말']})")
                L.append(w + f"{with_(x if d < 0 else y, '로')} 바꾸는 것이 {mag(d)} eV 유리하다 (계산이 흔들리는 폭 {e['폭']:.2f} eV).")
        s = f"{both} PAA 토막의 배열에 따라 답이 다르다."; return s, s, L, "배열"
    if p["말"] == "갈리지 않는다":
        s = f"{both} 이 계산으로 갈리지 않는다."; return s, s, each(p, sg), "막힘"
    if p["말"] != R.WIN[p["차"]["G"] > 0]:
        sys.exit(f"⛔ {x} ↔ {y}: 모르는 말이다 ({p['말']})")
    d = sg * p["차"]["G"]; return better(x, y, d), better(x, y, d, p), ([f"–COO⁻ 의 값을 {p['견디는_옮김']:.2f} eV 까지 덜어 내도 이 말은 그대로다."] if p.get("견디는_옮김") else []), x if d < 0 else y


others = [k for k in (M, H_, C) if k != REF and k not in GONE]
said = {k: say(k, REF) for k in others}
top = max(r["값_Eh"][s]["폭"] for x in T.values() for n in x.get("배열") or {} for s in (n, R.cplx(n)))      # 종마다 두 묶음의 답이 어긋난 폭 가운데 가장 큰 것
paa = [k for k in (M, H_) if k in said]; kinds = [said[k][3] for k in said]
diff = lambda k: mag(pair(k, REF)[0]["차"]["G"]); OTHER = "PVDF 로" if REF == F else "셀룰로스로"
if len(paa) == 2 and all(said[k][3] == k for k in paa) and not ALONE & {M, H_}:      # 두 작용기와 견줄 배열이 모두 같은 말일 때만 'PAA' 라고 쓴다
    found = f"반복 단위 셋의 토막으로 계산하면, Zn²⁺ 를 둘러싼 물 하나를 PAA 로 바꾸는 것이 {OTHER} 바꾸는 것보다 유리하다. –COO⁻ 든 –COOH 든 같다. 차이는 –COO⁻ 에서 {diff(M)} eV, –COOH 에서 {diff(H_)} eV 다."
else:
    found = " ".join(said[k][0] for k in paa)
SAME_ = "갈리지 않는다는 것은 두 값이 같다는 뜻이 아니다. 이 계산과 탐색 범위로는 물 한 분자를 바꿀 때 어느 바인더가 더 유리한지 구분할 수 없다는 뜻이다."
LEFT = "남은 확인은 첫 껍질의 물을 하나 줄여 세어도 답이 같은지 보는 계산이다." if "남음" in kinds else ""
if any(said[k][3] in ("막힘", "배열") for k in paa):
    found += " " + SAME_
if any(said[k][3] == "남음" for k in paa):
    found += " " + LEFT
if F in GONE:
    found = fell(F) + ". " + counted(F) + " 그래서 PAA 는 셀룰로스와 견주었다. " + found
if any(k in GONE for k in (M, H_)):
    found = " ".join(f"{fell(k)}. {counted(k)}" for k in (M, H_) if k in GONE) + " " + found

shape = "붙은 바인더마다 Zn²⁺ 둘레에 물 다섯과 바인더의 원자 하나가 있다. 처음 여섯이던 물 가운데 하나를 바인더가 대신한 모양이다."
if GONE:
    shape += " " + " ".join(("PVDF 토막은" if k == F else "셀룰로스 토막은" if k == C else with_(k, "는")) + " 그림에 없다. " + fell(k) + ". " + counted(k) for k in (M, H_, F, C) if k in GONE)
arr, GAP = [], {True: [], False: []}
for k, s in ((M, "–COO⁻"), (H_, "–COOH")):
    if k not in GONE and T[k]["떨어진_배열"]:
        off = next(iter(T[k]["떨어진_배열"])); arr.append(f"{s} 는 {SET_[way(off)]}에서 물 한 분자를 대신한 안정한 첫 배위권 구조를 찾지 못했다. {counted(k, off)} 그래서 {SET_[way(T[k]['토막'])]}의 값만 있고, 이것을 PAA 전체의 답으로 쓰지 않는다.")
    elif k not in GONE:
        GAP[T[k]["겹침"]].append((s, T[k]["배열_차"], T[k]["배열_폭"]))
for near, L in GAP.items():
    if L:
        w = f"{L[0][0]} 에서 두 배열의 차이는 {L[0][1]:.2f} eV 로 계산이 흔들리는 폭 ({L[0][2]:.2f} eV)" if len(L) == 1 else "두 배열의 차이는 " + ", ".join(f"{s} 에서 {d:.2f} eV" for s, d, _ in L) + " 로 계산이 흔들리는 폭 (" + ", ".join(f"{b:.2f} eV" for *_, b in L) + ")"
        arr.append(w + (" 안이라, 둘 다 견주어 같은 말일 때만 적는다." if near else " 보다 커서, 유리한 쪽만 썼다."))
ARR = "PAA 토막은 곁가지가 번갈아 놓인 배열과 한쪽으로 나란한 배열 두 가지를 다 계산했다. " + " ".join(arr) if arr else ""
TWICE = r["두_배로_늘린_종"]
if TWICE:
    ARR += (" " if ARR else "") + f"두 묶음의 답이 {RULES.LIMIT:g} eV 넘게 어긋난 토막이 {len(TWICE)}개 있어서 시작 모양을 두 배로 늘려 한 번 더 찾았다. 값은 두 번 가운데 낮은 것을, 폭은 늘린 뒤의 것을 썼다."
STARS = []                                                              # 표지 (규칙 8 · 22) — 그 종이 든 모든 표에 따라간다


def star(species):
    """값에 든 종 가운데 '더 낮은 꼴이 남아 있을 수 있다' 가 붙은 것이 있으면 별표."""
    on = [n for n in species if n in FLAG]; STARS.extend(FLAG[n] for n in on)
    return "<sup>*</sup>" if on else ""


star_of = lambda ns: star(R.marked(r, ns))                                # 토막 (들) 의 착물 · 토막 · 다섯 + 하나까지

MV = list(R.MOVED.values())
LAB = {"자유 에너지": "자유 에너지 (오늘의 답)", "에너지": "에너지만", "다른 방법": "더 비싼 방법 (ωB97X-D4)", "Zn 반지름": f"Zn 의 반지름을 {nb('1.39 Å')} 으로", MV[0]: "–COO⁻ 를 0.38 eV 덜어 냄", MV[1]: "–COO⁻ 에 0.38 eV 더함", MV[2]: f"반지름 {nb('1.39 Å')} · –COO⁻ 를 0.30 eV 덜어 냄", MV[3]: f"반지름 {nb('1.39 Å')} · –COO⁻ 에 0.30 eV 더함",
       **{f"황산 이온 {m}": f"황산 이온에서 어긋난 만큼 –COO⁻ {'를' if e > 0 else '에'} {abs(e):.2f} eV {'덜어 냄' if e > 0 else '더함'}" for m, e in zip("①②", SO["옮길_두_끝_eV"] or (0.0, 0.0))}, "다섯 + 하나": "첫 껍질의 물을 하나 줄여 셈"}
assert list(LAB) == list(R.CHECKS), "확인의 차례가 도구와 다르다"
cols = [(k, e, pair(k, REF)[1], NAME[k] + (f"<br>{TURN[way(e['토막'][pair(k, REF)[1] < 0])]}" if len(E_) > 1 else "")) for k in others for E_ in [pair(k, REF)[0].get("배열마다") or [pair(k, REF)[0]]] for e in E_]      # 견준 짝마다 한 칸 — PAA 의 두 배열을 다 견줬으면 둘 다
BLOCKED = '<span class="off nb">막힘</span>'; WAIT = '<span class="wait nb">계산 중</span>'
rows = []
for n in LAB:
    got = [(c, next(((x, y) for m, x, y in c[1]["확인"] if m == n), None)) for c in cols]
    if all(g is None for _, g in got):
        continue                                                          # 어느 짝에도 해당 없는 확인은 줄도 없다
    cell = []
    for (k, e, sg, lab), g in got:
        x, y = g or (None, None)
        cell.append(f'<td data-k="{lab.replace("<br>", ", ")}" class="num">' + ("—" if g is None else (WAIT if e["말"] == R.LEFT else "—") if x is None and y is None else "남지 않음 " + BLOCKED if x is None else num(sg * x) + star_of(e["토막"]) + ("" if y else " " + BLOCKED)) + "</td>")
    rows.append(f'<tr><th scope="row">{LAB[n]}</th>' + "".join(cell) + "</tr>")
CHECKS = "\n".join(rows)
HEAD = "".join(f'<th scope="col">{lab}</th>' for *_, lab in cols)

rows = []
for x, y in ((M, F), (H_, F), (M, C), (H_, C), (F, C), (M, H_)):
    *_, kind = say(x, y); p = pair(x, y)[0]; E_ = p.get("배열마다") if kind == "배열" else None
    ans = {"없음": "견줄 값이 없다", "막힘": '<span class="off">갈리지 않는다</span>', "남음": '<span class="wait">확인 하나가 남았다</span>', "배열": '<span class="off">배열에 따라 다르다</span>'}.get(kind) or f"{NAME[kind]} 쪽이 유리하다"
    if kind == "없음":
        d_, w_ = "—", "—"
    else:                                                                 # 배열에 따라 갈리면 두 배열의 수를 다 적는다 (번갈아 · 나란한 차례)
        E_ = sorted(E_ or [p], key=lambda e: [way(n) == "mm" for n in e["토막"]]); d_, w_ = " · ".join(mag(e["차"]["G"]) for e in E_) + star_of([n for e in E_ for n in e["토막"]]), " · ".join(dict.fromkeys(mag(e["문턱"]) for e in E_))
    rows.append(f'<tr><th scope="row">{with_(x, "와")} {NAME[y]}</th><td data-k="차이 (eV)" class="num">{d_}</td><td data-k="문턱 (eV)" class="num">{w_}</td><td data-k="답">{ans}</td></tr>')
PAIRS = "\n".join(rows)
BEND = [x for n, x in r["물을_사이에_둔_쌍"].items() if n.startswith("so4")]
SULF = "황산 이온으로도 방법을 확인했다. 진한 ZnSO₄ 용액에서는 황산 이온이 Zn²⁺ 에 맞닿은 쌍과 물 하나를 사이에 둔 쌍이 44 대 56 이다" + ' <a class="ref" href="#ref-3">[3]</a>. ' + {
    "맞는다": "우리 계산은 이 비와 0.10 eV 안에서 맞았다@.",
    "어긋난다": f"우리 계산은 맞닿은 쪽을 {mag(SO['d_eV'])}@ eV {'더' if SO['d_eV'] < 0 else '덜'} 유리하게 냈다. 어긋난 것이다. 그만큼 우리 값을 고치지는 않는다. 대신 –COO⁻ 가 낀 짝은 이만큼을 {'덜어 내도' if SO['d_eV'] < 0 else '더해도'} 답이 같을 때만 순서를 말한다.",
    "보류": f"우리 계산과의 차이는 {mag(SO['d_eV'])}@ eV 인데, 셈이 흔들리는 폭까지 넣으면 맞는지 어긋나는지 정할 수 없다. 그래서 –COO⁻ 가 낀 짝은 그 차이의 두 끝을 다 걸어도 답이 같을 때만 순서를 말한다."}[SO["말"]].replace("@", star(("so4_w5_out1", "so4_w6x")))
SULF += " 물을 사이에 둔 쌍은 첫 껍질의 물이 황산 이온과 수소 결합한 것만 셌다 (H 와 O 사이 2.5 Å 아래, 각 130° 위). " + ("각을 150° 로 조여도 고른 구조는 같다." if BEND and all(x["더_곧은_각에서도_같은_답"] for x in BEND) else "각을 150° 로 조이면 고르는 구조가 달라진다. 그 기준에서는 이 확인의 값이 바뀔 수 있다.")
SIX = any(len(x.get("쓰는_배열") or []) > 1 for x in T.values())          # 배열을 둘 다 견준 짝이 있으면 표가 하나 는다 (zn_pack.py)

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
<dt>문턱</dt><dd>이보다 작은 차이는 말하지 않기로 값을 보기 전에 정한 선. 전하가 같은 짝은 0.05 eV, 다른 짝은 0.10 eV 이고, 계산이 흔들리는 폭이 더 넓으면 그 폭을 쓴다.</dd>
<dt>eV</dt><dd>에너지의 단위. 0.05 eV 가 다르면 실온에서 평형 상수가 일곱 배쯤 달라진다.</dd>
</dl>"""
FIGNOTE = "A filled dot passed every check. A grey ring did not, or still waits for its last check, so no order is claimed for it." if {"막힘", "남음", "배열"} & set(kinds) else "Every dot passed every check."
EVERY = {say(p["앞"], p["뒤"])[3] for p in r["순서"]}; PENDING = "남음" in EVERY
TWO = "<li>이웃한 –COO⁻ 둘이 Zn²⁺ 하나에 함께 붙는 계산도 했다. 물이 둘 나오는 식이라 위의 값과 견줄 수 없어 자료의 표에만 실었다.</li>\n" if any(x["식"].startswith("이웃한") and x["G"] is not None for x in r["그_밖의_식"]) else ""

body = f"""<body>
<main>

<h1>Zn 분리막 바인더 계산 {a.day}일차 — <span class="nb">PVDF 를</span> <span class="nb">PAA 로</span> 바꾸면 무엇이 달라지나</h1>
<p class="byline"><time datetime="{a.date}">{a.date}</time> · Zn–I₂ 전지 · MOF-808 분리막의 바인더 PVDF 와 PAA 비교</p>

<section class="summary" aria-label="요약">
<p><strong>한 것.</strong> 아연 이온 (Zn²⁺) 은 물 분자 여섯 개를 두르고 다닌다. 그 가운데 하나를 바인더가 대신할 때 에너지가 얼마나 드는지 계산했다. PAA 의 –COO⁻ 와 –COOH, PVDF, 셀룰로스를 똑같은 방법으로 계산해 견주었다.</p>
<p><strong>나온 것.</strong> {found}</p>
<p><strong>아직 모르는 것.</strong> 요오드 (I₂ 와 I₃⁻) 가 바인더에 닿는 것이 물속에 따로 있는 것보다 유리한지. 분리막 안에서 –COOH 와 –COO⁻ 가 어떤 비로 섞여 있는지.</p>
<p><strong>다음에 할 것.</strong> @@NEXT@@</p>
<p><strong>물어볼 것.</strong> {a.day - 1}일차와 같다. PAA 를 산 그대로 쓰는지 Na⁺ 로 중화해서 쓰는지, 분자량과 전해질의 pH, H 셀 원액의 I₂ 와 I⁻ 의 비.</p>
</section>

{WORDS}

<h2 id="why">왜 이 값을 보나</h2>
<p>바인더는 MOF 알갱이를 셀룰로스에 붙이는 풀이다. 분리막이 전해질에 잠기면 바인더도 Zn²⁺ 와 만난다. PAA 에는 산소를 가진 카복실기가 줄줄이 달려 있고, PVDF 에서 Zn²⁺ 에 닿을 수 있는 것은 F 뿐이다. 물 하나를 대신하기에 어느 쪽이 유리한지 견주면, 바인더를 바꿀 때 Zn²⁺ 를 둘러싼 물이 달라질 수 있는지 알 수 있다.</p>
<p class="eq">[Zn(H₂O)₆]²⁺ + 바인더 → [Zn(H₂O)₅(바인더)]²⁺ + H₂O<br>[Zn(H₂O)₆]²⁺ + PAA–COO⁻ → [Zn(H₂O)₅(PAA–COO)]⁺ + H₂O</p>
<p>위는 전하가 없는 –COOH, PVDF, 셀룰로스의 식이고, 아래는 음전하를 띤 –COO⁻ 의 식이다.</p>
<p>선행 연구 <a class="ref" href="#ref-1">[1]</a> 는 같은 식을 작은 분자의 –COO⁻, –COOH, –OH 로 계산했다. PVDF 의 F 로 계산한 값은 찾지 못했다. 바인더를 모아 정리한 리뷰 <a class="ref" href="#ref-2">[2]</a> 는 PVDF 에 Zn²⁺ 와 배위할 극성기가 없다고 적었다.</p>

<h2 id="shapes">Zn²⁺ 에 붙은 모양</h2>
<figure>
<!-- zn_draw:binders -->
<!-- /zn_draw -->
<figcaption>Figure 1. Binder fragments that replace one of the six water molecules on Zn²⁺, relaxed in water. All are drawn at one scale.</figcaption>
</figure>
<p>{shape}</p>
<p>종마다 시작 모양을 수백 개씩 만들어 가장 안정한 것을 골랐다. 두 묶음으로 나눠 따로 찾았고, 두 답은 많아야 {top:.2f} eV 어긋났다.{' ' + ARR if ARR else ''}</p>

<h2 id="against">{'PVDF 와' if REF == F else '셀룰로스와'} 견주면</h2>
<figure>
<!-- zn_draw:against -->
<!-- /zn_draw -->
<figcaption>Figure 2. Free energy of replacing one water with each binder, minus the same energy for {'PVDF' if REF == F else 'cellulose'}. Negative means more favourable than {'PVDF' if REF == F else 'cellulose'}. Bands were fixed beforehand as too close to call. The thin line under each dot spans the values found in the checks below. {FIGNOTE}</figcaption>
</figure>
<p>아래의 차이는 모두 분자 덩어리와 연속 용매 (r2SCAN-3c · SMD) 로 계산한 것이다.</p>
{chr(10).join('<p>' + ' '.join([said[k][1], *said[k][2]]) + '</p>' for k in others)}{chr(10) + '<p>' + LEFT + '</p>' if LEFT else ''}

<h2 id="checks">조건을 바꿔도 같은 답인가</h2>
<p>어느 쪽이 유리한지는 아래의 확인을 모두 넘을 때만 적는다. 이 규칙은 값을 보기 전에 정했다. 표의 값은 {NAME[REF]} 의 교환 에너지를 뺀 차이 (eV) 다. 음수면 그 바인더 쪽을, 양수면 {NAME[REF]} 쪽을 가리킨다.</p>
<table class="values">
<thead><tr><th scope="col">확인</th>{HEAD}</tr></thead>
<tbody>
{CHECKS}
</tbody>
</table>
<p>‘막힘’ 은 부호가 바뀌거나 차이가 문턱 안으로 들어온 것이다. 하나라도 막히면 갈리지 않는다고 적는다. –COO⁻ 의 값은 0.38 eV (반지름을 바꾸면 0.30 eV) 씩 두 쪽으로 옮겨 본다. 아세트산 이온에서 우리 계산과 실험 <a class="ref" href="#ref-4">[4]</a> 이 어긋난 크기에서 가져온 수다 (2일차). 잰 오차의 한계가 아니라 결론이 버티는지 보는 값이다.</p>
<p>{SULF}</p>@@NOTES1@@

<h2 id="pairs">둘씩 모두 견준 답</h2>
<table class="values">
<thead><tr><th scope="col">견준 둘</th><th scope="col">차이 (eV)</th><th scope="col">문턱 (eV)</th><th scope="col">답</th></tr></thead>
<tbody>
{PAIRS}
</tbody>
</table>@@NOTES2@@{chr(10) + '<p>' + SAME_ + '</p>' if {'막힘', '배열'} & EVERY else ''}

<h2 id="limits">이 값이 말하지 않는 것</h2>
<ul>
<li>Zn²⁺ 를 붙잡는 힘이 아니다. 물과 자리를 바꿀 때 어느 쪽이 유리한지를 본 것이다.</li>
<li>토막 하나의 값이다. 분리막에 바인더가 얼마나 있는지, 젖은 막 안에서 어떻게 엉켜 있는지는 들어 있지 않다.</li>
<li>–COOH 와 –COO⁻ 의 비는 pH 가 정한다. 우리 전해질에서 잰 값이 없어서 둘을 섞은 값은 내지 않았다. 아크릴산 고분자를 입힌 다른 분리막에서는 pH 5.1 에서 –COO⁻ 의 몫이 제타 전위로 63 %, 적정으로 56 % 쯤이었다 (1 M Zn(OTf)₂ 전해질) <a class="ref" href="#ref-1">[1]</a>.</li>
<li>PAA 의 약점은 들어 있지 않다. 바인더를 정리한 리뷰는 PAA 가 산성이라 아연을 부식시킬 수 있고 물에서 붓기 쉽다고 적는다 <a class="ref" href="#ref-2">[2]</a>. 막의 산성과 붓는 정도는 실험으로 봐야 한다.</li>
<li>PVDF 가 쓸모없다는 뜻이 아니다. 알갱이 없이 PVDF 만 입힌 분리막으로도 Zn 대칭 셀이 훨씬 오래갔다는 논문이 둘 있다. 면 분리막에서는 231 h 가 2810 h 넘게 (1 mA/cm²) <a class="ref" href="#ref-5">[5]</a>, 유리섬유에서는 약 150 h 가 1300 h 넘게 (0.5 mA/cm²) 늘었다 <a class="ref" href="#ref-6">[6]</a>. 별 도움이 안 됐다는 논문도 하나 있다 (0.2 mA/cm² 에서 150 h 뒤 흔들림) <a class="ref" href="#ref-3">[3]</a>. 세 편 모두 까닭을 재지 않았고, 이 표의 값으로 그 수명을 설명할 수도 없다.</li>
<li>바인더는 MOF 알갱이를 붙이는 일도 하는데, 그 몫은 여기서 계산하지 않았다.</li>
<li>전지의 수명이나 이온 전도도를 이 값만으로 설명하지 않는다.</li>
{TWO}</ul>

<h2 id="status">지금 어디까지 왔나</h2>
<table class="steps">
<thead><tr><th scope="col">단계</th><th scope="col">하는 계산</th><th scope="col">나온 것과 남은 것</th><th scope="col">지금</th></tr></thead>
<tbody>
<tr><th scope="row">0 단계</th><td>물만 두른 Zn²⁺</td><td class="until">미리 정한 기준 넷을 다 통과했다</td><td class="state ready">끝</td></tr>
<tr><th scope="row">1 단계</th><td>작은 카복실산 이온 둘을 문헌과 실험에 맞대기</td><td class="until">–COO⁻ 가 실험보다 0.38 eV 세게 붙는 것으로 나왔다</td><td class="state ready">끝</td></tr>
<tr><th scope="row">2 단계</th><td>PAA 토막을 얼마나 길게 잡을지 정하기</td><td class="until">@@S2@@</td><td class="state ready">끝</td></tr>
<tr><th scope="row">3 단계</th><td><strong>교환 에너지.</strong> PAA, PVDF, 셀룰로스</td><td class="until">{'오늘 읽었다. 남은 확인 하나를 계산하고 있다' if PENDING else '오늘 나왔다'}</td>{'<td class="state wait">확인 남음</td>' if PENDING else '<td class="state ready">오늘</td>'}</tr>
<tr><th scope="row">4 단계</th><td><strong>단계별 탈용매화 에너지.</strong> 물만 있을 때와 –COO⁻ 가 붙었을 때</td><td class="until">@@S4@@</td><td class="state">@@T4@@</td></tr>
<tr><th scope="row">5 단계</th><td><strong>ESP 지도</strong></td><td class="until">@@S5@@</td><td class="state">@@T5@@</td></tr>
<tr><th scope="row">6 단계</th><td><strong>요오드종 결합 에너지.</strong> I₂ 와 I₃⁻</td><td class="until">@@S6@@</td><td class="state">@@T6@@</td></tr>
</tbody>
</table>

<h2 id="open">물어볼 것</h2>
<ul>
<li><strong>PAA</strong> — 산 그대로 쓰는지, Na⁺ 로 중화해서 쓰는지. 분자량은 얼마인지. 전해질의 pH 를 잰 값이 있으면 함께. –COOH 와 –COO⁻ 가운데 어느 쪽 값을 앞에 놓고 읽을지가 이 답에서 갈린다.</li>
<li><strong>H 셀 원액</strong> — I₂ 와 I⁻ 를 어떤 비로 섞는지. I₂ 가 많으면 I₅⁻ 도 계산에 넣는다.</li>
<li><strong>바인더만 입힌 막</strong> — PVDF 만, PAA 만 입힌 분리막과, 바인더 없이 같은 용매에 담갔다 말리기만 한 분리막을 같은 셀에서 잰 값이 있는지. 바인더나 용매만으로도 셀이 버티는 시간이 달라질 수 있어서, 이 대조가 있어야 MOF-808 의 몫과 바인더의 몫을 가를 수 있다.</li>
</ul>

<h2 id="data">함께 보내는 자료</h2>
<!-- zn_pack -->
<!-- /zn_pack -->
<ul>
<li><strong>표 {'여섯' if SIX else '다섯'} 장 (CSV)</strong> — 바인더 둘씩 견준 답, 확인마다의 차이, 바인더마다의 교환 에너지와 그 밖의 식,{' PAA 의 배열마다 견준 답,' if SIX else ''} Zn 과 산소·F 사이의 거리, 구조 목록. 엑셀이나 Origin 에서 열린다. 바인더 하나의 교환 에너지는 차이를 낸 재료로만 싣는다.</li>
<li><strong>구조 (CIF, XYZ)</strong> — 바인더 토막과, 그 토막이 붙은 Zn²⁺. CIF 는 VESTA 에서 바로 열린다. 결정이 아니라 분자 하나를 상자에 담은 것이라 격자 상수에는 뜻이 없다.</li>
</ul>

<h2 id="method">계산 방법</h2>
<p>프로그램은 ORCA 6.1.1, 계산 수준은 r2SCAN-3c, 물 모형은 SMD 다. 더 비싼 방법으로 다시 셈한 것은 ωB97X-D4/def2-TZVPP 다. 자유 에너지는 298 K 이고, 나온 물이 물속에 섞이는 몫 (55.34 M) 을 넣었다. PAA 토막은 헵탄-2,4,6-트라이카복실산, PVDF 토막은 2,2,4,4,6,6-헥사플루오로헵탄, 셀룰로스 토막은 포도당 고리 둘을 이은 메틸 4-O-메틸-β-셀로비오사이드다. –COO⁻ 는 카복실기 셋 가운데 하나만 수소를 떼었다.</p>

<h2 id="refs">참고 문헌</h2>
<ol class="refs">
<li id="ref-1"><a href="https://doi.org/10.1002/aenm.70929"><em>Adv. Energy Mater.</em>, 16, e70929 (2026)</a> — PAA 껍질을 입힌 셀룰로스 분리막의 교환 에너지</li>
<li id="ref-2"><a href="https://doi.org/10.1080/19475411.2026.2742896"><em>Int. J. Smart Nano Mater.</em>, 17, 2742896 (2026)</a> — 수계 아연 전지에 쓰는 바인더를 정리한 리뷰 (표 3)</li>
<li id="ref-3"><a href="https://doi.org/10.1002/adma.202004240"><em>Adv. Mater.</em>, 32, 2004240 (2020)</a> — 진한 ZnSO₄ 용액에서 황산 이온이 Zn²⁺ 에 맞닿은 몫을 Raman 으로 잰 것. PVDF 만으로 만든 막의 대칭 셀도 있다 (SI 그림 S15)</li>
<li id="ref-4"><a href="https://doi.org/10.1016/j.abb.2016.04.010"><em>Arch. Biochem. Biophys.</em>, 611, 3 (2016)</a> — 아연과 아세트산 이온의 결합 상수 (표 1)</li>
<li id="ref-5"><a href="https://doi.org/10.1039/d5nr03114a"><em>Nanoscale</em>, 17, 26157 (2025)</a> — PVDF 만 입힌 면 분리막 (그림 2)</li>
<li id="ref-6"><a href="https://doi.org/10.1016/j.jallcom.2026.190891"><em>J. Alloys Compd.</em>, 1081, 190891 (2026)</a> — PVDF 만 입힌 유리섬유 분리막 (그림 3)</li>
</ol>

</main>
</body>
</html>
"""
for k, v in json.load(open(a.where, encoding="utf-8")).items():
    if k[0] == "T" and v == "끝":
        body = body.replace(f'<td class="state">@@{k}@@', f'<td class="state ready">@@{k}@@')
    body = body.replace(f"@@{k}@@", html.escape(v))
said_ = lambda: "\n<p>* 더 낮은 꼴 (더 안정한 모양) 이 남아 있을 수 있다." + (" 시작 모양을 절반만 봤으면 지금의 답을 놓쳤을 것이다." if any("앞선 절반" in x for x in STARS) else "") + (" 빠른 방법이 매긴 차례와 정밀한 계산의 차례가 잘 맞지 않았다." if any("값싼 점수" in x for x in STARS) else "") + "</p>"
for k in ("@@NOTES1@@", "@@NOTES2@@"):                                   # 별표가 나온 표마다 그 밑에 한 번 — 표만 떼어 가도 따라가게
    i = body.index(k); body = body.replace(k, said_() if "<sup>*</sup>" in body[body.rindex("<h2", 0, i):i] else "")
assert "@@" not in body, re.findall("@@[A-Z0-9]+@@", body)
open(a.out, "w", encoding="utf-8").write(css + body)
print("✅", a.out, "·", " · ".join(f"{k}: {said[k][3]}" for k in others))
