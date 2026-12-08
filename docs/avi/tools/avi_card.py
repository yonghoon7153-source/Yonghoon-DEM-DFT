#!/usr/bin/env python3
"""장 카드 빌더 (스킬 §16 #10 '장 카드 · 빌더' · 레퍼런스 장 카드 = docs/video_reference/README.md · hj01 인계 교훈 행 17).

build_scenes.py 에서 (scenes.json 을 쓰기 전에):
    import avi_card
    rep = avi_card.apply_cards(EP, mode="full", music=True)       # 또는 mode="overlay" (hj01 겹침 꼴)
    for w in rep["warnings"]: print("⚠", w)

두 꼴:
  full    — 레퍼런스 장 카드 (docs/video_reference/README.md: 3.8–4.5 s · 점 줄 + 명사구 제목 · 그동안 자막 없이 음악만).
            그 장 맨 앞에 카드 샷 (<장>_card · card='full') 을 넣고, 앞 장 끝 문장의 쉼 = 0.4 s (자막 숨김 뒤) + 카드 4.0 s +
            그 장 첫 샷의 pre 로 늘린다.  그 장 첫 문장 card_before='full' → avi_audio 3 s 침묵 게이트가 이 자리를 빼고 따로 잰다.
            ⚠ 음악 없이 쓰면 카드마다 4 s 넘는 침묵 (hj01 교훈 행 17: 기준 영상과 어긋나 겹침 꼴로 바꿨다) → music=False 면 알림.
  overlay — hj01 겹침 꼴: 그 장 첫 샷 맨 앞에 카드 개체 (점 줄 + 제목 · 화면 위쪽) 를 얹고 제목 ≥ 1.5 s 뒤 사라진다.  쉼은 그대로
            (앞 쉼 > 1.2 s 면 알림 — 고치지 않는다 · 대본 조수가 정한다) · card_before='overlay'.
점 줄 = 카드 수만큼 · 지난 장 = 채운 동그라미 · 지금 장 = 빈 동그라미가 0.5 s 뒤 채워짐 · 다음 장 = 빈 동그라미 (1저자 · hj01).
제목 = 장면 제목 (titles={장 id: 글} 로 바꿈 · 명사구로 — 낱말은 대본 조수 몫).  첫 장은 기본으로 카드 없음 (scenes= 로 고른다).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import avi_timeline as T  # noqa: E402

CARD_FULL_S = 4.0                       # 레퍼런스 장 카드 3.8–4.5 s 의 가운데쯤
CARD_REF_S = (3.8, 4.5)
CARD_OVERLAY_TITLE_MIN_S = 1.5          # hj01 교훈 행 17: 겹침 꼴 = 제목 ≥ 1.5 s · 앞 침묵 ≤ 1.2 s
CARD_OVERLAY_LEAD_MAX_S = 1.2
CARD_LEAD_S = 0.4                       # 앞 말 끝 → 카드 (앞 장 끝 자막이 0.35 s 에 숨은 뒤)
CARD_IN = 0.3                           # 카드 개체 = 샷 시작 0.3 s 뒤 (사라지는 앞 개체와 겹치지 않게 · 렌더러 기본 at 과 같음)
CARD_FILL_S = 0.5                       # 지금 장 점이 채워지는 때 (카드 개체가 나온 뒤)
W = 1920
LAYOUT = {"full": dict(dots_y=480, title_y=570, size=60, r=11, gap=44),
          "overlay": dict(dots_y=150, title_y=212, size=40, r=9, gap=36)}


def card_elements(sid, k, n, title, at, fill_at=None, out=None, mode="full"):
    """장 카드 개체 — 점 n 개 (k = 지금 장 · 1 부터) + 제목.  id = <장>_card_dot<j> · <장>_card_fill<k> · <장>_card_title (전역 유일)."""
    lay = LAYOUT[mode]
    x0 = W / 2 - (n - 1) * lay["gap"] / 2
    els = []
    for j in range(1, n + 1):
        x = round(x0 + (j - 1) * lay["gap"], 1)
        if j < k:
            els.append(dict(id=f"{sid}_card_dot{j}", type="circle", x=x, y=lay["dots_y"], r=lay["r"], fill="indigo", stroke=None,
                            sw=3, at=at, anim="fade", card=mode))
        else:
            els.append(dict(id=f"{sid}_card_dot{j}", type="circle", x=x, y=lay["dots_y"], r=lay["r"], fill=None, stroke="indigo",
                            sw=3, at=at, anim="fade", card=mode))
        if j == k:
            els.append(dict(id=f"{sid}_card_fill{j}", type="circle", x=x, y=lay["dots_y"], r=lay["r"], fill="indigo", stroke=None,
                            sw=3, at=fill_at or at, anim="pop", card=mode))
    els.append(dict(id=f"{sid}_card_title", type="text", x=W / 2, y=lay["title_y"], text=title, size=lay["size"], weight="bold",
                    color="ink", align="center", at=at, anim="fade", card=mode))
    if out:
        for e in els:
            e["out"] = out
    return els


def apply_cards(ep, mode="full", scenes=None, titles=None, full_s=CARD_FULL_S, music=False):
    """ep (scenes.json 꼴 dict) 에 장 카드를 넣는다 (제자리) → dict(mode, cards, warnings).  이미 카드가 있으면 ValueError."""
    if mode not in LAYOUT:
        raise ValueError(f"mode = full · overlay — {mode!r}")
    scs = ep["scenes"]
    if any(sh.get("card") or any(e.get("card") for e in sh.get("elements", [])) for sc in scs for sh in sc.get("shots", [])) or \
            any(ln.get("card_before") for sc in scs for ln in sc["lines"]):
        raise ValueError("이미 장 카드가 있다 — 두 번 붙이지 않는다 (build_scenes.py 를 다시 돌려 새로 만든다)")
    ids = [sc["id"] for sc in scs]
    targets = list(scenes) if scenes is not None else ids[1:]
    unknown = [s for s in targets if s not in ids]
    if unknown:
        raise ValueError(f"없는 장면: {unknown}")
    if mode == "full" and ids[0] in targets:
        raise ValueError("첫 장에는 full 카드를 넣지 않는다 (앞 문장이 없다) — overlay 로")
    rep = dict(mode=mode, cards=[], warnings=[])
    n = len(targets)
    for k, sid in enumerate(targets, 1):
        i = ids.index(sid)
        sc = scs[i]
        if not sc["lines"] or not sc.get("shots"):
            raise ValueError(f"{sid}: 문장 · 샷이 없는 장면에는 카드를 넣지 못한다")
        first = sc["lines"][0]
        prev = scs[i - 1]["lines"][-1] if i > 0 else None
        title = (titles or {}).get(sid) or sc.get("title") or sid
        pre0 = float(sc["shots"][0].get("pre", 0.35))
        if mode == "full":
            pre = round(full_s + pre0, 3)
            els = card_elements(sid, k, n, title, at=f"shot+{CARD_IN:g}", fill_at=f"shot+{CARD_IN + CARD_FILL_S:g}", mode="full")
            sc["shots"].insert(0, {"id": f"{sid}_card", "from": first["id"], "pre": pre, "card": "full", "elements": els})
            prev["pause_after"] = round(CARD_LEAD_S + full_s + pre0, 3)
            first["card_before"] = "full"
            rep["cards"].append(dict(scene=sid, shot=f"{sid}_card", title=title, card_s=full_s, gap_s=prev["pause_after"]))
            if not music:
                rep["warnings"].append(f"{sid}: 음악 없는 장 카드 = {prev['pause_after']:.2f} s 침묵 (3 s 침묵 게이트는 이 자리를 빼고 따로 "
                                       "재지만, 레퍼런스 카드는 그동안 음악을 깐다 · hj01 = 겹침 꼴로 바꿈) — 음악 · 꼴 = 1저자")
        else:
            sh0 = sc["shots"][0]
            X = round(max(CARD_OVERLAY_TITLE_MIN_S - pre0 + CARD_IN, 0.8) + 0.2, 2)
            els = card_elements(sid, k, n, title, at=f"shot+{CARD_IN:g}", fill_at=f"shot+{CARD_IN + CARD_FILL_S:g}",
                                out=f"{first['id']}+{X:g}", mode="overlay")
            sh0["elements"][0:0] = els
            first["card_before"] = "overlay"
            rep["cards"].append(dict(scene=sid, shot=sh0["id"], title=title, out=f"{first['id']}+{X:g}"))
            if prev is not None and float(prev.get("pause_after", 0.45)) > CARD_OVERLAY_LEAD_MAX_S + 1e-9:
                rep["warnings"].append(f"{sid}: 겹침 꼴 장 카드 앞 쉼 {float(prev['pause_after']):.2f} s > {CARD_OVERLAY_LEAD_MAX_S:g} s "
                                       "(hj01: 앞 침묵 ≤ 1.2 s) — 쉼 값은 고치지 않았다 (대본 조수가 정한다)")
    if mode == "overlay":                       # 말 빠르기 모형 시각으로 한 번 대 본다 (실제 음성 시각은 장면 점검 S8 이 다시)
        tl = T.build(ep)
        shots = {s["id"]: s for s in tl["shots"]}
        for c in rep["cards"]:
            sh = shots[c["shot"]]
            t_in = sh["t_start"] + CARD_IN
            t_out = T.resolve(c["out"], tl, sh)
            if t_out >= sh["t_end"] - 0.05:
                rep["warnings"].append(f"{c['scene']}: 카드 제목이 사라지기 전에 샷이 끝난다 (모형 시각 {sh['t_end'] - t_in:.2f} s) — 샷을 길게")
            elif t_out - t_in < CARD_OVERLAY_TITLE_MIN_S:
                rep["warnings"].append(f"{c['scene']}: 카드 제목 {t_out - t_in:.2f} s < {CARD_OVERLAY_TITLE_MIN_S:g} s")
    return rep


# ------------------------------------------------------------------ selftest
def demo_ep():
    """세 장 · 장마다 두 문장 · 샷 하나 (장 카드를 붙일 판)."""
    scs = []
    texts = (("s01", "물음", ("가루를 섞으면 무엇이 달라질까요?", "섞는 법만 바꿔도 결과가 다릅니다.")),
             ("s02", "붙는 힘", ("작은 가루는 무게보다 붙는 힘이 셉니다.", "그래서 서로 뭉칩니다.")),
             ("s03", "정리", ("오늘 본 것을 정리합니다.", "여기까지입니다.")))
    for sid, title, (a, b) in texts:
        lines = [dict(id=f"{sid}_l01", text=a, say=a, captions=[a.rstrip(".?")[:22]], pause_after=0.45, speed=1.0),
                 dict(id=f"{sid}_l02", text=b, say=b, captions=[b.rstrip(".?")[:22]], pause_after=0.45, speed=1.0)]
        shots = [dict(id=f"{sid}a", **{"from": f"{sid}_l01"}, pre=0.35, elements=[
            dict(id=f"{sid}_c", type="circle", x=960, y=520, r=120, at=f"{sid}_l01+0.2", fill="ink"),
            dict(id=f"{sid}_t", type="text", x=960, y=720, text=title, size=34, at=f"{sid}_l01+0.4")])]
        scs.append(dict(id=sid, title=title, lines=lines, shots=shots))
    return dict(episode="ep91_card", title="카드 시험", fps=30, width=1920, height=1080,
                voice_model=dict(base_rate=7.2, comma_pause=0.16, lead_in=0.7, caption_lead=0.2), caption_max_chars=22,
                end_card_s=2.0, scenes=scs)


def selftest():
    import scene_check as C
    ok = []

    def check(name, fn):
        try:
            ok.append((name, bool(fn())))
        except BaseException as ex:                                 # noqa: BLE001 — a crash (or SystemExit) is a FAIL
            ok.append((f"{name}  [{type(ex).__name__}: {ex}]", False))
    st = {}
    ep = demo_ep()
    check("full: 둘째 · 셋째 장 앞에 장 카드 샷 (id <장>_card · card='full' · 그 장 첫 문장에서) · 카드 둘 · 음악 있음 = 알림 없음",
          lambda: (st.__setitem__("r", apply_cards(ep, mode="full", music=True)) or True)
          and [c["scene"] for c in st["r"]["cards"]] == ["s02", "s03"] and not st["r"]["warnings"]
          and ep["scenes"][1]["shots"][0]["id"] == "s02_card" and ep["scenes"][1]["shots"][0]["card"] == "full"
          and ep["scenes"][1]["shots"][0]["from"] == "s02_l01" and ep["scenes"][0]["shots"][0].get("card") is None)
    check("full: 앞 장 끝 문장의 쉼 = 카드 길이 + 앞뒤 여유 · 그 장 첫 문장 card_before='full' (3 s 침묵 게이트가 이 자리를 뺀다)",
          lambda: abs(ep["scenes"][0]["lines"][-1]["pause_after"] - (CARD_FULL_S + 0.75)) < 1e-9
          and ep["scenes"][1]["lines"][0].get("card_before") == "full" and ep["scenes"][0]["lines"][0].get("card_before") is None)

    def timing_ok():
        tl = T.build(ep)
        sh = {s["id"]: s for s in tl["shots"]}
        prev_end = tl["lid"]["s01_l02"]["t1"]
        c = sh["s02_card"]
        dur = c["t_end"] - c["t_start"]
        caps_on = [x for x in tl["captions"] if x["on"] < c["t_end"] - 0.01 and x["off"] > c["t_start"] + 0.05]
        return abs(c["t_start"] - (prev_end + 0.4)) < 0.02 and abs(dur - CARD_FULL_S) < 0.02 and not caps_on
    check("★ full: 카드 샷 = 앞 말 끝 0.4 s 뒤부터 4.0 s (레퍼런스 3.8–4.5 s) · 그동안 자막 없음", timing_ok)

    def dots_ok():
        els = {e["id"]: e for e in ep["scenes"][1]["shots"][0]["elements"]}
        els3 = {e["id"]: e for e in ep["scenes"][2]["shots"][0]["elements"]}
        hollow = [e for e in els.values() if e.get("type") == "circle" and not e.get("fill") and e.get("stroke")]
        title = [e for e in els.values() if e.get("type") == "text"]
        return (len(hollow) == 2 and "s02_card_fill1" in els and "s03_card_dot1" in els3 and els3["s03_card_dot1"].get("fill")
                and "s03_card_fill2" in els3 and len(title) == 1 and title[0]["text"] == "붙는 힘")
    check("★ 점 줄 = 카드 수만큼 · 빈 동그라미 → 닿을 때 채움 (지금 장 점이 채워짐 · 지난 장 = 채움 · 다음 장 = 빈) · 제목 = 장 제목", dots_ok)
    check("★ full 카드 붙인 편 = 장면 점검 막음 0 · 카드 길이 걸림 없음",
          lambda: (lambda r: r["counts"].get("막음", 0) == 0 and "card_len" not in {i["code"] for i in r["items"]})(
              C.check_plan(ep, T.build(ep))))

    def twice():
        try:
            apply_cards(ep, mode="full", music=True)
            return False
        except ValueError as ex:
            return "이미" in str(ex)
    check("같은 편에 두 번 붙이면 거부 (이미 장 카드)", twice)
    ep_m = demo_ep()
    check("full + 음악 없음 = 알림 (4 s 넘는 침묵 · 겹침 꼴 권고 · 1저자)",
          lambda: any("음악" in w and "침묵" in w for w in apply_cards(ep_m, mode="full", music=False)["warnings"]))
    ep2 = demo_ep()
    ep2["scenes"][1]["lines"][0]["text"] = ep2["scenes"][1]["lines"][0]["say"] = "작은 가루는 무게보다 붙는 힘이 셉니다."

    def overlay_ok():
        r = apply_cards(ep2, mode="overlay", titles={"s02": "붙는 힘의 크기"})
        sh = ep2["scenes"][1]["shots"][0]
        ids = [e["id"] for e in sh["elements"]]
        tl = T.build(ep2)
        shot = next(s for s in tl["shots"] if s["id"] == sh["id"])
        tt = next(e for e in sh["elements"] if e["id"] == "s02_card_title")
        t_in, t_out = T.resolve(tt["at"], tl, shot), T.resolve(tt["out"], tl, shot)
        return (not r["warnings"] and sh["id"] == "s02a" and ids[0].startswith("s02_card") and tt["text"] == "붙는 힘의 크기"
                and t_out - t_in >= CARD_OVERLAY_TITLE_MIN_S - 1e-6 and ep2["scenes"][0]["lines"][-1]["pause_after"] == 0.45
                and ep2["scenes"][1]["lines"][0].get("card_before") == "overlay")
    check("★ overlay (hj01 겹침 꼴): 그 장 첫 샷 맨 앞에 카드 개체 · 제목 ≥ 1.5 s · 앞 쉼은 그대로 (≤ 1.2 s) · card_before='overlay'", overlay_ok)
    check("★ overlay 편 = 장면 점검 막음 0", lambda: C.check_plan(ep2, T.build(ep2))["counts"].get("막음", 0) == 0)
    ep3 = demo_ep()
    ep3["scenes"][0]["lines"][-1]["pause_after"] = 1.6
    check("overlay + 앞 쉼 1.6 s (> 1.2 s) = 알림 (고치지 않음 · 대본 조수가 정한다)",
          lambda: any("1.2" in w for w in apply_cards(ep3, mode="overlay")["warnings"])
          and ep3["scenes"][0]["lines"][-1]["pause_after"] == 1.6)
    for name_, good_ in ok:
        print(("PASS " if good_ else "FAIL ") + name_)
    return all(g for _, g in ok)


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(0 if selftest() else 1)
    print(__doc__)
