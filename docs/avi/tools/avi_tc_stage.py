#!/usr/bin/env python3
"""Typecast 무대 폴더 (스킬 §16 #7 · 작업 폴더 v3_N/tc_stage/ 를 손으로 만들던 일) — 도구.

  python3 -I avi_tc_stage.py plan   EP_DIR [--lines id,…]                (무엇을 옮기고 무엇을 만들지 · 파일 안 씀)
  python3 -I avi_tc_stage.py build  EP_DIR STAGE_DIR [--lines id,…]      (무대 폴더를 만든다 · API 호출 0)
  python3 -I avi_tc_stage.py import STAGE_DIR [--dry]                   (무대에서 만든 판을 편 폴더로 · 원장 합침)

(시험 먼저 판 — 구현 전.  아래 selftest 가 정한 것을 다음 커밋이 채운다.)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import avi_typecast as TC  # noqa: E402

TODO = "시험 먼저 — 구현 전 (12-08)"


def plan(ep_dir, lines=None, timeline=None):
    raise NotImplementedError(TODO)


def build(ep_dir, stage_dir, lines=None, timeline=None):
    raise NotImplementedError(TODO)


def import_stage(stage_dir, dry=False):
    raise NotImplementedError(TODO)


# ------------------------------------------------------------------ selftest
def _write_ep(d, scenes, episode="ep94_stage", title="무대 시험"):
    """scenes = [(장면 id, [글 …])] → 자리 차례 id (build_scenes.py 의 L() 처럼) · scenes.json + tts_typecast.tsv."""
    import avi_tts
    ep = dict(episode=episode, title=title, scenes=[dict(id=sid, title=sid, shots=[], lines=[
        dict(id=f"{sid}_l{k + 1:02d}", text=t, say=t, pause_after=0.45, speed=1.0, emotion="차분")
        for k, t in enumerate(ts)]) for sid, ts in scenes])
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "scenes.json"), "w", encoding="utf-8") as f:
        json.dump(ep, f, ensure_ascii=False)
    avi_tts.export_typecast(ep, os.path.join(d, "tts_typecast.tsv"))
    return ep


def selftest():
    import hashlib
    import io
    import shutil
    import struct
    import tempfile
    import wave
    ok = []

    def check(name, fn):
        try:
            ok.append((name, bool(fn())))
        except BaseException as ex:                                 # noqa: BLE001 — a crash (or SystemExit) is a FAIL
            ok.append((f"{name}  [{type(ex).__name__}: {ex}]", False))
    base = os.path.join(os.path.dirname(HERE), "selftest")
    os.makedirs(base, exist_ok=True)
    root = tempfile.mkdtemp(prefix="tcstage_", dir=base)
    n_call = [0]
    calls = []

    def api(r):
        """가짜 Typecast — 호출마다 다른 바이트 (글 · 호출 번호를 머리에)."""
        calls.append(dict(r))
        n_call[0] += 1
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(32000)
            w.writeframes(struct.pack("<h", n_call[0] % 30000) * int(0.5 * 32000))
        return 200, "audio/wav", buf.getvalue()

    def made(d, ep):
        return TC.run(d, ep, run_all=True, dry=False, caller=api, sleep=lambda s: None)[0]

    def todo(d, ep):
        s, td, stale = TC.run(d, ep, run_all=True, dry=True)
        return sorted(r["id"] for r in td + stale)

    def sha(p):
        return hashlib.sha256(open(p, "rb").read()).hexdigest()
    try:
        A, B, C, D, E, X = ("가 문장입니다.", "나 문장이에요.", "다 문장이죠.", "라 문장입니다.", "마 문장이에요.", "끼운 문장입니다.")
        e = os.path.join(root, "ep")
        ep0 = _write_ep(e, [("s01", [A, B, C]), ("s02", [D, E])])
        made(e, ep0)
        led0 = json.load(open(os.path.join(e, "audio_in", "typecast_ledger.json"), encoding="utf-8"))
        sha_C = sha(os.path.join(e, "audio_in", "ep94_s01_l03.wav"))
        sha_D = sha(os.path.join(e, "audio_in", "ep94_s02_l01.wav"))
        chars0 = sum(c["chars"] for c in led0["calls"])
        ep1 = _write_ep(e, [("s01", [A, X, B, C]), ("s02", [D, E])])      # 승인 대본에 한 문장 끼움 → s01 뒤쪽 id 가 밀린다
        st = {}
        check("고치기 전 꼴 재현: 끼우면 자리 차례 id 가 밀려 원장 판정으로는 s01 의 네 줄이 다 '다시 만들 줄' (C 는 글 · 앞뒤가 그대로인데도)",
              lambda: todo(e, ep1) == ["s01_l01", "s01_l02", "s01_l03", "s01_l04"])
        check("★ plan: C (옛 s01_l03) = 글 · 앞뒤가 같은 판 → 새 s01_l04 로 옮김 · B (옛 s01_l02) = 글만 같음 (앞 문장이 X 로 바뀜) → "
              "s01_l03 으로 옮기되 다시 만들 줄 · 만들 줄 = 새 X + 문맥이 바뀐 A · B · 그대로 = s02",
              lambda: (st.__setitem__("p", plan(e)) or True) and st["p"]["moves"] == [["s01_l03", "s01_l04"]]
              and st["p"]["moves_text"] == [["s01_l02", "s01_l03"]]
              and st["p"]["targets"] == ["s01_l01", "s01_l02", "s01_l03"] and st["p"]["keep"] == ["s02_l01", "s02_l02"])
        s = os.path.join(root, "stage")

        def built():
            m = build(e, s)
            sep = json.load(open(os.path.join(s, "scenes.json"), encoding="utf-8"))
            rows = TC.plan(s, sep)
            epr = {r["id"]: r for r in TC.plan(e, ep1)}
            mp = {x["stage"]: x["episode"] for x in m["map"]}
            tg = [x["stage"] for x in m["map"] if x["target"]]
            return ([r["text"] for r in rows] == [A, X, B, C] and len(tg) == 3
                    and all(r["ctx"] == epr[mp[r["id"]]]["ctx"] for r in rows if r["id"] in tg)
                    and not os.path.exists(os.path.join(s, "audio_in")) and not calls[len(led0["calls"]):])
        check("★ build: 무대 = 만들 줄 + 그 앞뒤 문장만 (A X B C · 장면 s02 없음) · 만들 줄의 smart 문맥 해시 = 편과 같음 · API 호출 0", built)
        n_before = len(calls)

        def stage_made():
            sep = json.load(open(os.path.join(s, "scenes.json"), encoding="utf-8"))
            tg = [x["stage"] for x in json.load(open(os.path.join(s, "stage.json"), encoding="utf-8"))["map"] if x["target"]]
            r = TC.run(s, sep, ids=tg, dry=False, caller=api, sleep=lambda s_: None)[0]
            return r["made"] == tg and len(calls) == n_before + 3
        check("무대에서 만들 줄 셋만 Typecast (가짜 API · 무대 원장)", stage_made)
        check("★ import: 옮김 (C → s01_l04 · 바이트 그대로) · 만든 판 셋 → 편 id · 바뀐 옛 판은 audio_in/replaced/ 에 둠 · "
              "편 원장 = 무대 호출까지 한 원장 (글자 합) · 그 뒤 편에서 다시 만들 줄 0",
              lambda: (st.__setitem__("i", import_stage(s)) or True)
              and sha(os.path.join(e, "audio_in", "ep94_s01_l04.wav")) == sha_C
              and sha(os.path.join(e, "audio_in", "ep94_s02_l01.wav")) == sha_D and todo(e, ep1) == []
              and len(os.listdir(os.path.join(e, "audio_in", "replaced"))) == 2
              and sum(c["chars"] for c in json.load(open(os.path.join(e, "audio_in", "typecast_ledger.json"),
                                                         encoding="utf-8"))["calls"]) == chars0 + sum(len(t) for t in (A, X, B)))

        def again():
            try:
                import_stage(s)
                return False
            except SystemExit as ex:
                return "이미" in str(ex)
        check("★ 같은 무대를 두 번 들이면 거부 (이미 들임)", again)
        # --lines: 끼운 문장 X 만 (v3.2 손 우회와 같은 범위) → A · B 는 문맥이 바뀐 채 남아 voice-auto 가 다시 만든다 (그 사실을 보고)
        e2 = os.path.join(root, "ep2")
        ep20 = _write_ep(e2, [("s01", [A, B, C]), ("s02", [D, E])])
        made(e2, ep20)
        ep21 = _write_ep(e2, [("s01", [A, X, B, C]), ("s02", [D, E])])
        s2 = os.path.join(root, "stage2")

        def only_x():
            build(e2, s2, lines=["s01_l02"])
            sep = json.load(open(os.path.join(s2, "scenes.json"), encoding="utf-8"))
            tg = [x["stage"] for x in json.load(open(os.path.join(s2, "stage.json"), encoding="utf-8"))["map"] if x["target"]]
            TC.run(s2, sep, ids=tg, dry=False, caller=api, sleep=lambda s_: None)
            r = import_stage(s2)
            return len(tg) == 1 and todo(e2, ep21) == ["s01_l01", "s01_l03"] and sorted(r["stale_after"]) == ["s01_l01", "s01_l03"]
        check("★ --lines s01_l02 (끼운 문장만): 들인 뒤 남은 '문맥 바뀜' 두 줄을 보고에 적는다 (voice-auto 가 다시 만든다)", only_x)
        # fail-closed
        e3 = os.path.join(root, "ep3")
        _write_ep(e3, [("s01", [A, B, C])])
        made(e3, json.load(open(os.path.join(e3, "scenes.json"), encoding="utf-8")))
        _write_ep(e3, [("s01", [A, X, B, C])])
        s3 = os.path.join(root, "stage3")

        def changed_after_build():
            build(e3, s3)
            _write_ep(e3, [("s01", [A, X, B, C, E])])
            try:
                import_stage(s3, dry=True)
                return False
            except SystemExit as ex:
                return "바뀌" in str(ex)
        check("★ 무대를 만든 뒤 편 대본이 바뀌면 들이기 거부 (scenes.json · 원장 해시)", changed_after_build)
        e4 = os.path.join(root, "ep4")
        _write_ep(e4, [("s01", [A, B])])
        made(e4, json.load(open(os.path.join(e4, "scenes.json"), encoding="utf-8")))
        _write_ep(e4, [("s01", [A, X, B])])
        s4 = os.path.join(root, "stage4")

        def not_made():
            build(e4, s4)
            try:
                import_stage(s4)
                return False
            except SystemExit as ex:
                return "만들지 않" in str(ex)
        check("★ 무대에서 만들 줄을 아직 안 만들었으면 들이기 거부", not_made)

        def internal():
            e5 = os.path.join(root, "internal", "ep5")
            _write_ep(e5, [("s01", [A, B])])
            try:
                build(e5, os.path.join(root, "stage5"))
                return False
            except SystemExit:
                return not os.path.exists(os.path.join(root, "stage5"))
        check("내부 자료 편 (폴더 이름 internal) = 무대를 만들지 않는다", internal)
    finally:
        shutil.rmtree(root, ignore_errors=True)
    for name_, good_ in ok:
        print(("PASS " if good_ else "FAIL ") + name_)
    return all(g for _, g in ok)


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("plan"); p.add_argument("ep"); p.add_argument("--lines"); p.add_argument("--timeline")
    p = sub.add_parser("build"); p.add_argument("ep"); p.add_argument("stage"); p.add_argument("--lines"); p.add_argument("--timeline")
    p = sub.add_parser("import"); p.add_argument("stage"); p.add_argument("--dry", action="store_true")
    sub.add_parser("selftest")
    a = ap.parse_args(argv)
    if a.cmd == "selftest" or a.cmd is None:
        return 0 if selftest() else 1
    ids = [x.strip() for x in a.lines.split(",") if x.strip()] if getattr(a, "lines", None) else None
    if a.cmd == "plan":
        print(json.dumps(plan(a.ep, lines=ids, timeline=a.timeline), ensure_ascii=False, indent=1))
    elif a.cmd == "build":
        print(json.dumps(build(a.ep, a.stage, lines=ids, timeline=a.timeline), ensure_ascii=False, indent=1))
    else:
        print(json.dumps(import_stage(a.stage, dry=a.dry), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
