#!/usr/bin/env python3
"""S5 · S8 장면 점검기 (스킬 §8 · hj01 인계 교훈 행 18 · §16 #10 'S5 검사기 옮기기' — 방법만, 남의 코드는 옮기지 않았다).

  python3 -I scene_check.py EP_DIR [--timing EP_DIR/audio/timing.json | --timeline EP_DIR/timeline.json]
                                   [--video preview.mp4 --fps 2] [--out OUT_DIR]
  python3 -I scene_check.py --selftest

(시험 먼저 판 — 구현 전.  아래 selftest 가 정한 것을 다음 커밋이 채운다.)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import avi_timeline as T  # noqa: E402

WEIGHTS = ("막음", "다듬기", "표지")
TODO = "시험 먼저 — 구현 전 (12-08)"


def check_plan(ep, tl, ep_dir=None):
    raise NotImplementedError(TODO)


def frames_check(frames, times, lines=None, fps=2.0):
    raise NotImplementedError(TODO)


def decode_frames(video, fps=2.0, width=320, t0=0.0, t1=None):
    raise NotImplementedError(TODO)


def timing_from_timeline(timeline, out_path):
    raise NotImplementedError(TODO)


def run(ep_dir, timing=None, timeline=None, video=None, fps=2.0, out=None):
    raise NotImplementedError(TODO)


# ------------------------------------------------------------------ selftest
def demo_ep():
    """시험용 편 (두 장 · 문장 다섯 · 샷 다섯) — 걸림이 없어야 하는 판."""
    def L(i, text, caps, pause):
        return dict(id=i, text=text, say=text, captions=caps, pause_after=pause, speed=1.0)
    s01 = dict(id="s01", title="물음", lines=[
        L("s01_l01", "가루를 섞으면 무엇이 달라질까요?", ["가루를 섞으면", "무엇이 달라질까요?"], 0.6),
        L("s01_l02", "큰 알갱이는 작은 알갱이보다 여섯 배 큽니다.", ["큰 알갱이는 작은 알갱이보다", "여섯 배 큽니다"], 0.45),
        L("s01_l03", "그래서 섞기가 어렵습니다.", ["그래서 섞기가 어렵습니다"], 1.2)], shots=[
        dict(id="s01a", **{"from": "s01_l01"}, pre=0.4, elements=[
            dict(id="c_am", type="circle", x=760, y=480, r=150, at="s01_l01+0.2", fill="ink"),
            dict(id="c_se", type="circle", x=1160, y=500, r=60, at="s01_l01~무엇이", fill="indigo"),
            dict(id="t_q", type="text", x=960, y=760, text="섞기의 물음", size=30, at="s01_l01+0.5")]),
        dict(id="s01b", **{"from": "s01_l02"}, pre=0.35, elements=[
            dict(id="c_am", keep=True, x=700, y=470, scale=0.8),
            dict(id="n_ratio", type="number", x=1200, y=520, value=6, unit="배", size=82, at="s01_l02~여섯", anim="count"),
            dict(id="t_ratio", type="text", x=1200, y=640, text="지름 비", size=30, at="s01_l02~여섯+0.3"),
            dict(id="src_a", type="source", x=960, y=868, text="Hayakawa 외, Adv. Powder Technol. 33, 103705 (2022)",
                 at="s01_l02", align="center")]),
        dict(id="s01c", **{"from": "s01_l03"}, pre=0.35, elements=[
            dict(id="t_hard", type="text", x=960, y=480, text="섞기가 어려움", size=44, at="s01_l03+0.2"),
            dict(id="c_x", type="circle", x=960, y=640, r=40, at="s01_l03~어렵습니다", fill="indigo")])])
    s02 = dict(id="s02", title="원리", lines=[
        L("s02_l01", "다음으로 원리를 봅니다.", ["다음으로 원리를 봅니다"], 0.45),
        L("s02_l02", "끝으로 정리합니다.", ["끝으로 정리합니다"], 1.0)], shots=[
        dict(id="s02a", **{"from": "s02_l01"}, pre=0.35, elements=[
            dict(id="c_b", type="circle", x=960, y=500, r=120, at="s02_l01+0.2", fill="ink"),
            dict(id="t_b", type="text", x=960, y=700, text="원리", size=30, at="s02_l01~원리를")]),
        dict(id="s02b", **{"from": "s02_l02"}, pre=0.35, elements=[
            dict(id="t_end", type="text", x=960, y=500, text="정리", size=44, at="s02_l02+0.1"),
            dict(id="c_end", type="circle", x=960, y=650, r=30, at="s02_l02$+0.2", fill="indigo")])])
    return dict(episode="ep90_check", title="점검 시험", fps=30, width=1920, height=1080,
                voice_model=dict(base_rate=7.2, comma_pause=0.16, lead_in=0.7, caption_lead=0.2), caption_max_chars=22,
                end_card_s=2.0, scenes=[s01, s02])


def _el(ep, eid):
    for sc in ep["scenes"]:
        for sh in sc["shots"]:
            for e in sh["elements"]:
                if e.get("id") == eid and not e.get("keep"):
                    return e
    raise KeyError(eid)


def _shot(ep, sid):
    return next(sh for sc in ep["scenes"] for sh in sc["shots"] if sh["id"] == sid)


def _line(ep, lid):
    return next(ln for sc in ep["scenes"] for ln in sc["lines"] if ln["id"] == lid)


def selftest():
    import copy
    import shutil
    import subprocess
    import tempfile
    import numpy as np
    ok = []

    def check(name, fn):
        try:
            ok.append((name, bool(fn())))
        except BaseException as ex:                                 # noqa: BLE001 — a crash (or SystemExit) is a FAIL
            ok.append((f"{name}  [{type(ex).__name__}: {ex}]", False))

    def plan(ep):
        return check_plan(ep, T.build(ep))

    def codes(rep, weight=None):
        return {it["code"] for it in rep["items"] if weight is None or it["weight"] == weight}
    good = demo_ep()
    st = {}
    check("시험 편 (걸림 없어야 하는 판) = 막음 0 · 다듬기 0 · 보고 꼴 (items · counts · 무게 셋)",
          lambda: (st.__setitem__("g", plan(good)) or True) and st["g"]["counts"].get("막음", 0) == 0
          and st["g"]["counts"].get("다듬기", 0) == 0 and set(st["g"]["counts"]) <= set(WEIGHTS)
          and all(set(it) >= {"code", "weight", "t", "shot", "what"} for it in st["g"]["items"]))

    def mut(fn):
        ep = copy.deepcopy(good)
        fn(ep)
        return plan(ep)
    cases = [
        ("anchor", "막음", "닻 못 풂 (낱말이 문장에 없음)", lambda ep: _el(ep, "n_ratio").__setitem__("at", "s01_l02~없는낱말")),
        ("dup_id", "막음", "같은 id 를 keep 없이 다시 씀", lambda ep: _el(ep, "t_hard").__setitem__("id", "t_q")),
        ("keep_unknown", "막음", "keep 이 없는 개체를 가리킴", lambda ep: _shot(ep, "s01b")["elements"].insert(
            0, dict(id="c_nope", keep=True, x=10, y=10))),
        ("dup_shot", "막음", "같은 샷 id 두 번", lambda ep: _shot(ep, "s02b").__setitem__("id", "s02a")),
        ("after_shot", "막음", "샷이 끝난 뒤에야 나옴", lambda ep: _el(ep, "c_se").__setitem__("at", "s01_l02+1.0")),
        ("flash", "막음", "샷 끝 0.6 s 안에 나와 바로 사라짐", lambda ep: _el(ep, "c_x").__setitem__("at", "s01_l03$+0.6")),
        ("late_change", "막음", "샷이 끝난 뒤에 사라짐 (out)", lambda ep: _el(ep, "t_q").__setitem__("out", "s01_l02+0.5")),
        ("number_no_source", "막음", "숫자 장면에 출처 줄 없음", lambda ep: _shot(ep, "s01b")["elements"].pop()),
        ("caption_long", "막음", "자막 22 자 넘음", lambda ep: _line(ep, "s01_l02").__setitem__(
            "captions", ["큰 알갱이는 작은 알갱이보다 여섯 배 큽니다"])),
        ("caption_period", "막음", "마침표로 끝나는 자막", lambda ep: _line(ep, "s02_l02").__setitem__("captions", ["끝으로 정리합니다."])),
        ("blank_speech", "막음", "말하는 중 빈 화면 1 s 넘게",
         lambda ep: [_el(ep, i).__setitem__("at", "s01_l03$+0.1") for i in ("t_hard", "c_x")]),
        ("edge", "다듬기", "가장자리 띠 (왼쪽 10 %) 에 개체", lambda ep: _el(ep, "c_b").__setitem__("x", 120)),
        ("caption_cover", "다듬기", "자막 띠와 겹치는 개체", lambda ep: _el(ep, "t_b").__setitem__("y", 960)),
        ("sentence_form", "다듬기", "화면 글이 문장꼴", lambda ep: _el(ep, "t_end").__setitem__("text", "이것이 정리입니다.")),
        ("fade_overlap", "다듬기", "샷이 바뀌는 0.3 s 안에 사라지는 개체 자리에 새 개체", lambda ep: _shot(ep, "s01b")["elements"].insert(
            1, dict(id="t_new", type="text", x=1160, y=500, text="새 글", size=30, at="shot+0.05"))),
        ("static", "표지", "같은 그림 5 s 넘게 (말하는 동안)", lambda ep: _line(ep, "s01_l03").__setitem__("pause_after", 6.5)),
    ]
    for code, w, what, fn in cases:
        check(f"★ 변이 — {what} = '{code}' ({w})",
              lambda fn=fn, code=code, w=w: code in codes(mut(fn), w))
    check("★ 막음이 있으면 run 의 종료 코드 1 · 없으면 0 (보고 = scene_check.md · scene_check.json)", lambda: _run_rc(good, mut))
    # 프레임 (렌더한 미리보기) 분석 — 합성 그림 (2 fps · 64×36)
    bg = np.array([247, 237, 228], np.uint8)
    blank = np.tile(bg, (36, 64, 1))

    def drawn(x0, x1, y0=8, y1=20, c=(26, 20, 16)):
        f = blank.copy()
        f[y0:y1, x0:x1] = c
        return f
    seq = ([drawn(20, 30)] * 14 + [drawn(20, 30), drawn(34, 44), drawn(20, 30)] + [drawn(40, 50)] * 2
           + [blank] * 4 + [drawn(1, 5)] * 3 + [drawn(20, 30, c=(78, 68, 226))] * 2)
    times = [(k + 0.5) / 2.0 for k in range(len(seq))]
    lines_ = [dict(id="x1", t0=0.0, t1=12.5)]
    check("★ 프레임: 같은 그림 7 s = 'f_static' (표지) · 한 장만 튐 = 'f_flicker' (막음) · 빈 화면 2 s (말하는 중) = 'f_blank_speech' "
          "(막음) · 왼쪽 띠 = 'f_edge' (다듬기)",
          lambda: (lambda r: {"f_static", "f_flicker", "f_blank_speech", "f_edge"} <= {it["code"] for it in r["items"]}
                   and {it["code"]: it["weight"] for it in r["items"]}["f_flicker"] == "막음")(frames_check(seq, times, lines_)))

    def decoded():
        if not shutil.which("ffmpeg"):
            return True
        d = tempfile.mkdtemp(prefix="scenechk_")
        try:
            p = os.path.join(d, "t.mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0xF7EDE4:s=320x180:d=7:r=10",
                            "-vf", "drawbox=x=120:y=40:w=60:h=40:color=0x1A1410:t=fill:enable='lt(t,6)'",
                            "-pix_fmt", "yuv420p", p], check=True)
            fr, ts = decode_frames(p, fps=2.0, width=160)
            r = frames_check(fr, ts, [dict(id="x", t0=0.0, t1=7.0)])
            return len(fr) == 14 and abs(ts[0] - 0.25) < 1e-6 and "f_static" in {it["code"] for it in r["items"]}
        finally:
            shutil.rmtree(d, ignore_errors=True)
    check("★ 프레임 뽑기 (ffmpeg → numpy · PIL 없이): 7 s 영상 2 fps = 14 장 · 첫 장 시각 0.25 s · 6 s 정지 = f_static", decoded)
    # 실제 자료 — 리포 ep01 (9:22.9 판 글 · 실제 음성 시각 = timeline.json)
    ep01 = os.path.join(os.path.dirname(HERE), "ep01_mixer")

    def real():
        if not os.path.exists(os.path.join(ep01, "scenes.json")):
            return True
        d = tempfile.mkdtemp(prefix="scenechk_")
        try:
            tp = timing_from_timeline(os.path.join(ep01, "timeline.json"), os.path.join(d, "timing.json"))
            ep = T.load(os.path.join(ep01, "scenes.json"))
            r = check_plan(ep, T.build(ep, tp), ep_dir=ep01)
            st["ep01"] = r
            bad = {"anchor", "dup_id", "keep_unknown", "dup_shot", "dup_line", "caption_long", "caption_period"}
            return r["shots"] == 37 and r["elements"] > 300 and not (codes(r) & bad)
        finally:
            shutil.rmtree(d, ignore_errors=True)
    check("★ 실제 자료 (리포 ep01 · 실제 음성 시각): 샷 37 · 개체 300 넘게 · 닻 · id · 자막 22 자 · 마침표 걸림 0 (렌더된 판)", real)
    sk = _render_consistency(ep01)
    for name_, good_ in ok:
        print(("PASS " if good_ else "FAIL ") + name_)
    if sk:
        print("SKIP " + sk)
    if st.get("ep01"):
        print("ep01:", json.dumps(st["ep01"]["counts"], ensure_ascii=False))
    return all(g for _, g in ok)


def _run_rc(good, mut):
    import copy
    import shutil
    import tempfile
    d = tempfile.mkdtemp(prefix="scenechk_")
    try:
        bad = copy.deepcopy(good)
        _el(bad, "n_ratio")["at"] = "s01_l02~없는낱말"
        rcs = []
        for k, ep in enumerate((good, bad)):
            e = os.path.join(d, f"e{k}")
            os.makedirs(e)
            with open(os.path.join(e, "scenes.json"), "w", encoding="utf-8") as f:
                json.dump(ep, f, ensure_ascii=False)
            rep = run(e, out=os.path.join(e, "qa"))
            rcs.append(rep["rc"])
            if not (os.path.exists(os.path.join(e, "qa", "scene_check.md")) and os.path.exists(os.path.join(e, "qa", "scene_check.json"))):
                return False
        return rcs == [0, 1]
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _render_consistency(ep01):
    """렌더러 (avi_render.schedule) 와 이 점검기의 개체 시각이 같은가 — PIL 이 있는 기계에서만 (없으면 SKIP 까닭)."""
    try:
        import avi_render as R                                       # noqa: F401  (PIL)
    except Exception as ex:                                          # noqa: BLE001
        return f"렌더러 시각 대조 = 미측정 ({type(ex).__name__} — 이 기계에 PIL 이 없다 · 렌더하는 기계에서 다시)"
    return None


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ep", nargs="?")
    ap.add_argument("--timing")
    ap.add_argument("--timeline")
    ap.add_argument("--video")
    ap.add_argument("--fps", type=float, default=2.0)
    ap.add_argument("--out")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return 0 if selftest() else 1
    if not a.ep:
        ap.error("EP_DIR required")
    rep = run(a.ep, timing=a.timing, timeline=a.timeline, video=a.video, fps=a.fps, out=a.out)
    return rep["rc"]


if __name__ == "__main__":
    sys.exit(main())
