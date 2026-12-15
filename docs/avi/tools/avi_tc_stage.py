#!/usr/bin/env python3
"""Typecast 무대 폴더 (스킬 §16 #7 · 작업 폴더 v3_N/tc_stage/ 를 손으로 만들던 일) — 도구.

  python3 -I avi_tc_stage.py plan   EP_DIR [--lines id,…]                (무엇을 옮기고 무엇을 만들지 · 파일 안 씀)
  python3 -I avi_tc_stage.py build  EP_DIR STAGE_DIR [--lines id,…]      (무대 폴더를 만든다 · API 호출 0)
  python3 -I avi_tc_stage.py import STAGE_DIR [--dry]                   (무대에서 만든 판을 편 폴더로 · 원장 합침)

왜 (v3.2 · docs/handoff_avi_skill_20261125.md §6): build_scenes.py 의 문장 id 는 장면 안 자리 차례 (s05_l03 …) 라 승인 대본에 한 문장을
끼우면 뒤 문장 id 가 다 밀린다 → 원장 (id 열쇠) 으로는 글 · 앞뒤가 그대로인 판까지 '다시 만들 줄' 이 된다.  v3.2 는 앞뒤 문장만 넣은
무대 폴더를 판마다 손으로 만들어 우회했다.  이 도구가 그 일을 한다:
  plan   — 원장의 판 (상태 ok · 파일 해시 · 목소리 · 모델 같음) 을 지금 대본 줄에 글로 맞춘다:
           keep (같은 id · 글 · 앞뒤 그대로) · move (다른 id 로 밀림 · 글 · 앞뒤 그대로 = 옮기면 끝) ·
           move_text (글만 같음 · 앞뒤 문맥이 바뀜 = 옮기되 다시 만들 줄) · stale (같은 id · 문맥만 바뀜) · new (새 글) ·
           hand (원장에 없는 파일 = 손 판 · 건드리지 않음).  만들 줄 (targets) = move_text · stale · new (--lines 로 좁힘).
  build  — 무대 = 만들 줄 + 그 앞뒤 문장만 (편 차례 그대로 · 겹치면 이어 붙임) → STAGE/scenes.json · tts_typecast.tsv (자리 차례 id) ·
           stage.json (무대 id ↔ 편 id · 만들 줄의 smart 문맥 해시 = 편과 같음을 확인 · 편 scenes · 시트 · 원장 해시).  API 호출 0.
  (그다음) python3 -I avi.py typecast STAGE --run --lines <stage.json 의 만들 줄>   — 무대 원장에 판 · 호출이 쌓인다.
  import — 편이 무대를 만든 뒤 그대로인지 (해시) · 만들 줄이 다 만들어졌는지 (원장 · 해시 · 글 · 문맥) 확인 → 편 audio_in 에서
           옮김 (두 단계 이름 바꾸기 · takes/ 판도) · 바뀌는 옛 판은 audio_in/replaced/ 로 (지우지 않음) · 무대 판 → 편 id 로 ·
           편 원장 = 옮긴 줄 열쇠 바꿈 + 무대 줄 + 무대 호출 (한 원장 · 글자 예산 AVI-06) + imports 기록 · line_gain.json 열쇠도 옮김.
           같은 무대를 두 번 들이지 않는다.  들인 뒤에도 남은 '다시 만들 줄' (예: --lines 로 뺀 이웃) 은 보고 (stale_after) — voice-auto 가
           다시 만든다 (스킬 §7-1 3: 앞뒤 문장이 바뀐 줄 = 다시).
내부 자료 편 (internal) 은 무대를 만들지 않는다 (avi_typecast.guard).
"""
import hashlib
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import avi_typecast as TC  # noqa: E402

SCHEMA = "avi-tc-stage/1"
_TAKE_KEYS = ("text", "mode", "preset", "tempo")


def _sha(p):
    return TC._sha(p) if os.path.isfile(p) else None


def _ledger(d):
    p = os.path.join(d, "audio_in", "typecast_ledger.json")
    if not os.path.exists(p):
        return dict(lines={}, calls=[]), p
    led = json.load(open(p, encoding="utf-8"))
    led.setdefault("lines", {})
    led.setdefault("calls", [])
    return led, p


def _load(ep_dir, timeline=None):
    ep = json.load(open(os.path.join(ep_dir, "scenes.json"), encoding="utf-8"))
    TC.guard(ep_dir, ep)
    rows = TC.plan(ep_dir, ep)                          # 시트 ↔ scenes.json (다르면 SystemExit)
    if timeline:
        tl = json.load(open(timeline, encoding="utf-8"))
        got = [(d["id"], d.get("say") or d.get("text")) for d in tl.get("lines", [])]
        if got != [(r["id"], r["text"]) for r in rows]:
            raise SystemExit("timeline.json 이 지금 대본 (scenes.json · 시트) 과 다르다 — `avi.py plan` 을 다시 돌린 뒤 무대를 만든다")
    return ep, rows


def plan(ep_dir, lines=None, timeline=None):
    """→ dict(rows, status, keep, moves, moves_text, stale, new, hand, targets, orphans, need)."""
    ep, rows = _load(ep_dir, timeline)
    name = ep["episode"].split("_")[0]
    led, _ = _ledger(ep_dir)

    def path(i):
        return os.path.join(ep_dir, "audio_in", f"{name}_{i}.wav")
    old = {}
    for i, e in led["lines"].items():
        p = path(i)
        if (e.get("status") == "ok" and e.get("sha256") and os.path.isfile(p) and e["sha256"] == _sha(p)
                and e.get("voice_id") == TC.VOICE_ID and e.get("model") == TC.MODEL):
            old[i] = e
    hand = [r["id"] for r in rows if os.path.isfile(path(r["id"])) and r["id"] not in led["lines"]]

    def exact(e, r):
        return all(e.get(k) == r[k] for k in _TAKE_KEYS) and e.get("ctx") == r["ctx"]

    def text_only(e, r):
        return all(e.get(k) == r[k] for k in _TAKE_KEYS)
    status, src, used = {}, {}, set()
    for r in rows:                                      # 1 같은 id · 그대로
        e = old.get(r["id"])
        if e and exact(e, r):
            status[r["id"]], src[r["id"]] = "keep", r["id"]
            used.add(r["id"])
    for want, kind in ((exact, "move"), (None, "stale"), (text_only, "move_text")):
        for r in rows:                                  # 2 다른 id 에 그대로 · 3 같은 id 에 글만 · 4 다른 id 에 글만
            if r["id"] in status or r["id"] in hand:
                continue
            if kind == "stale":
                e = old.get(r["id"])
                if e and r["id"] not in used and text_only(e, r):
                    status[r["id"]], src[r["id"]] = "stale", r["id"]
                    used.add(r["id"])
                continue
            cand = [i for i in sorted(old) if i not in used and i != r["id"] and want(old[i], r)]
            if cand:
                status[r["id"]], src[r["id"]] = kind, cand[0]
                used.add(cand[0])
    for r in rows:
        if r["id"] not in status:
            status[r["id"]] = "hand" if r["id"] in hand else "new"
    need = [r["id"] for r in rows if status[r["id"]] in ("move_text", "stale", "new")]
    if lines:
        unknown = [i for i in lines if i not in status]
        if unknown:
            raise SystemExit(f"없는 문장 id: {unknown}")
        bad = [i for i in lines if status[i] == "hand"]
        if bad:
            raise SystemExit(f"손 판 (원장에 없는 파일) 자리는 무대로 다시 만들지 않는다 — {bad} (1저자)")
        targets = [r["id"] for r in rows if r["id"] in set(lines)]
    else:
        targets = need
    mv = [[src[r["id"]], r["id"]] for r in rows if status[r["id"]] == "move"]
    mvt = [[src[r["id"]], r["id"]] for r in rows if status[r["id"]] == "move_text"]
    into_hand = [n for _, n in mv + mvt if n in hand] + [i for i in targets if i in hand]
    if into_hand:
        raise SystemExit(f"손 판 자리로 옮기거나 덮을 수 없다 — {into_hand} (1저자)")
    return dict(episode=ep["episode"], name=name, rows=rows, status=status,
                keep=[r["id"] for r in rows if status[r["id"]] == "keep"], moves=mv, moves_text=mvt,
                stale=[r["id"] for r in rows if status[r["id"]] == "stale"], new=[r["id"] for r in rows if status[r["id"]] == "new"],
                hand=hand, need=need, targets=targets, orphans=sorted(i for i in old if i not in used))


def _summary(p):
    return {k: p[k] for k in ("keep", "moves", "moves_text", "stale", "new", "hand", "need", "targets", "orphans")}


def build(ep_dir, stage_dir, lines=None, timeline=None):
    """무대 폴더를 만든다 (API 호출 0) → stage.json 내용."""
    import avi_tts
    p = plan(ep_dir, lines=lines, timeline=timeline)
    if not p["targets"]:
        raise SystemExit("만들 줄이 없다 — 무대가 필요 없다 (옮길 줄만 있으면 import 대신 plan 의 moves 를 본다)")
    if os.path.exists(stage_dir) and os.listdir(stage_dir):
        raise SystemExit(f"무대 폴더가 비어 있지 않다 — {stage_dir}")
    rows = p["rows"]
    idx = {r["id"]: k for k, r in enumerate(rows)}
    win = sorted({j for t in p["targets"] for j in (idx[t] - 1, idx[t], idx[t] + 1) if 0 <= j < len(rows)})
    sel = [rows[j] for j in win]
    ep = json.load(open(os.path.join(ep_dir, "scenes.json"), encoding="utf-8"))
    rest = ep["episode"].split("_", 1)[1] if "_" in ep["episode"] else "ep"
    sep = dict(episode=f"{p['name']}stage_{rest}", title=f"{ep.get('title', '')} (무대)", scenes=[dict(id="s01", title="무대", shots=[], lines=[
        dict(id=f"s01_l{k + 1:02d}", text=r["text"], say=r["text"], pause_after=r["pause"], speed=r["speed"], emotion=r["emotion"])
        for k, r in enumerate(sel)])])
    mp = [dict(stage=f"s01_l{k + 1:02d}", episode=r["id"], target=r["id"] in set(p["targets"]), text=r["text"]) for k, r in enumerate(sel)]
    os.makedirs(stage_dir, exist_ok=True)
    with open(os.path.join(stage_dir, "scenes.json"), "w", encoding="utf-8") as f:
        json.dump(sep, f, ensure_ascii=False, indent=1)
    avi_tts.export_typecast(sep, os.path.join(stage_dir, "tts_typecast.tsv"))
    srows = {r["id"]: r for r in TC.plan(stage_dir, sep)}
    ectx = {r["id"]: r["ctx"] for r in rows}
    bad = [x["stage"] for x in mp if x["target"] and srows[x["stage"]]["ctx"] != ectx[x["episode"]]]
    if bad:
        shutil.rmtree(stage_dir, ignore_errors=True)
        raise SystemExit(f"무대 문맥이 편과 다르다 (도구 결함) — {bad}")
    _, lp = _ledger(ep_dir)
    man = dict(schema=SCHEMA, episode_dir=os.path.abspath(ep_dir), episode=p["episode"], name=p["name"], stage_episode=sep["episode"],
               built=time.strftime("%Y-%m-%d %H:%M:%S"), map=mp, ctx={x["episode"]: ectx[x["episode"]] for x in mp if x["target"]},
               hashes=dict(scenes=_sha(os.path.join(ep_dir, "scenes.json")), sheet=_sha(os.path.join(ep_dir, "tts_typecast.tsv")),
                           ledger=_sha(lp)), **_summary(p),
               next=f"python3 -I avi.py typecast {stage_dir} --run --lines {','.join(x['stage'] for x in mp if x['target'])}")
    body = json.dumps(man, ensure_ascii=False, indent=1)
    with open(os.path.join(stage_dir, "stage.json"), "w", encoding="utf-8") as f:
        f.write(body + "\n")
    return man


def _stage_id(stage_dir):
    return hashlib.sha256(open(os.path.join(stage_dir, "stage.json"), "rb").read()).hexdigest()


def import_stage(stage_dir, dry=False):
    """무대에서 만든 판을 편 폴더로 들인다 → 보고 dict (imported · moved · replaced · stale_after · chars)."""
    m = json.load(open(os.path.join(stage_dir, "stage.json"), encoding="utf-8"))
    if m.get("schema") != SCHEMA:
        raise SystemExit(f"stage.json 꼴이 {SCHEMA} 가 아니다")
    ep_dir, name, sid = m["episode_dir"], m["name"], _stage_id(stage_dir)
    led, lp = _ledger(ep_dir)
    if any(x.get("stage_id") == sid for x in led.get("imports", [])):
        raise SystemExit(f"이미 들인 무대다 — {os.path.basename(os.path.abspath(stage_dir))} (두 번 들이지 않는다)")
    now = dict(scenes=_sha(os.path.join(ep_dir, "scenes.json")), sheet=_sha(os.path.join(ep_dir, "tts_typecast.tsv")), ledger=_sha(lp))
    changed = [k for k in now if now[k] != m["hashes"].get(k)]
    if changed:
        raise SystemExit(f"편의 {', '.join(changed)} 가 무대를 만든 뒤 바뀌었다 — 무대를 다시 만든다 (build)")
    sep = json.load(open(os.path.join(stage_dir, "scenes.json"), encoding="utf-8"))
    TC.guard(ep_dir, json.load(open(os.path.join(ep_dir, "scenes.json"), encoding="utf-8")))
    sname = sep["episode"].split("_")[0]
    sled, _ = _ledger(stage_dir)
    tg = [x for x in m["map"] if x["target"]]
    for x in tg:
        e = sled["lines"].get(x["stage"])
        f = os.path.join(stage_dir, "audio_in", f"{sname}_{x['stage']}.wav")
        good = (e and e.get("status") == "ok" and os.path.isfile(f) and e.get("sha256") == _sha(f) and e.get("text") == x["text"]
                and e.get("ctx") == m["ctx"][x["episode"]] and e.get("voice_id") == TC.VOICE_ID and e.get("model") == TC.MODEL)
        if not good:
            raise SystemExit(f"무대에서 아직 만들지 않은 줄 (또는 원장 · 해시 · 글 · 문맥이 다른 판) — 무대 {x['stage']} = 편 {x['episode']} · "
                             f"먼저: {m.get('next')}")
    targets = {x["episode"] for x in tg}
    file_moves = [tuple(v) for v in m["moves"]] + [tuple(v) for v in m["moves_text"] if v[1] not in targets]
    drop = [tuple(v) for v in m["moves_text"] if v[1] in targets]
    src_ids = {o for o, _ in file_moves} | {o for o, _ in drop}
    dests = {n for _, n in file_moves} | targets
    ein = os.path.join(ep_dir, "audio_in")

    def ep_path(i):
        return os.path.join(ein, f"{name}_{i}.wav")
    occupied = sorted(i for i in dests if i not in src_ids and os.path.exists(ep_path(i)))
    rep = dict(stage=os.path.basename(os.path.abspath(stage_dir)), imported=[x["episode"] for x in tg], moved=[list(v) for v in file_moves],
               replaced=[], dry=bool(dry), chars=sum(int(c.get("chars") or 0) for c in sled["calls"]))
    if dry:
        rep["would_replace"] = occupied + [o for o, _ in drop]
        return rep
    rdir = os.path.join(ein, "replaced")
    tkd = os.path.join(ein, "takes")

    def takes_of(i):
        return sorted(fn for fn in (os.listdir(tkd) if os.path.isdir(tkd) else []) if fn.startswith(f"{i}_t") and fn.endswith(".wav"))

    def to_replaced(i, why):
        if not os.path.exists(ep_path(i)):
            return
        os.makedirs(rdir, exist_ok=True)
        dst = os.path.join(rdir, f"{name}_{i}__{_sha(ep_path(i))[:12]}.wav")
        os.replace(ep_path(i), dst)
        for fn in takes_of(i):
            os.makedirs(os.path.join(rdir, "takes"), exist_ok=True)
            os.replace(os.path.join(tkd, fn), os.path.join(rdir, "takes", fn))
        rep["replaced"].append(dict(id=i, file=os.path.basename(dst), why=why))
    for i in occupied:
        to_replaced(i, "새 판이 이 자리에 들어옴")
    for o, n in drop:
        to_replaced(o, f"글만 같은 옛 판 ({n} 로 다시 만든 판이 대신함)")
    tmp = []
    for o, n in file_moves:                              # 두 단계 (사슬 · 맞바꿈도 안전)
        tp = os.path.join(ein, f".stage_tmp_{o}.wav")
        os.replace(ep_path(o), tp)
        tk = []
        for fn in takes_of(o):
            tk.append((os.path.join(tkd, f".stage_tmp_{fn}"), fn[len(o):]))
            os.replace(os.path.join(tkd, fn), tk[-1][0])
        tmp.append((o, n, tp, tk))
    for o, n, tp, tk in tmp:
        os.replace(tp, ep_path(n))
        for tpath, suffix in tk:
            os.replace(tpath, os.path.join(tkd, f"{n}{suffix}"))
    for x in tg:
        f = os.path.join(stage_dir, "audio_in", f"{sname}_{x['stage']}.wav")
        shutil.copy2(f, ep_path(x["episode"]) + ".part")
        os.replace(ep_path(x["episode"]) + ".part", ep_path(x["episode"]))
    lines = dict(led["lines"])
    moved = {n: lines.pop(o) for o, n in file_moves if o in lines}
    for o, _ in drop:
        lines.pop(o, None)
    for i in occupied:
        lines.pop(i, None)
    lines.update(moved)
    st_map = {x["stage"]: x["episode"] for x in m["map"]}
    for x in tg:
        e = dict(sled["lines"][x["stage"]])
        e["stage"] = dict(stage=rep["stage"], stage_id=sid, stage_line=x["stage"], imported=time.strftime("%Y-%m-%d %H:%M:%S"))
        lines[x["episode"]] = e
    led["lines"] = lines
    for c in sled["calls"]:
        c2 = dict(c)
        c2["id"] = st_map.get(c.get("id"), c.get("id"))
        c2["stage"] = rep["stage"]
        led["calls"].append(c2)
    led.setdefault("imports", []).append(dict(stage_id=sid, stage=rep["stage"], at=time.strftime("%Y-%m-%d %H:%M:%S"),
                                             imported=rep["imported"], moved=rep["moved"], replaced=[r["id"] for r in rep["replaced"]],
                                             chars=rep["chars"]))
    os.makedirs(ein, exist_ok=True)
    with open(lp + ".part", "w", encoding="utf-8") as f:
        json.dump(led, f, ensure_ascii=False, indent=1)
    os.replace(lp + ".part", lp)
    gp = os.path.join(ein, "line_gain.json")              # 문장 이득도 판을 따라 옮긴다 (sha 에 묶여 있어 다른 판에는 안 붙는다)
    if os.path.exists(gp) and file_moves:
        g = json.load(open(gp, encoding="utf-8"))
        mv = {o: g.pop(o) for o, _ in file_moves if o in g}
        for o, n in file_moves:
            if o in mv:
                g[n] = mv[o]
        with open(gp, "w", encoding="utf-8") as f:
            json.dump(g, f, ensure_ascii=False, indent=1)
    ep = json.load(open(os.path.join(ep_dir, "scenes.json"), encoding="utf-8"))
    _, todo, stale = TC.run(ep_dir, ep, run_all=True, dry=True)
    rep["stale_after"] = sorted(r["id"] for r in todo + stale)
    return rep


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

        # 12-15 (ep04 · 시험 먼저): 끼운 문장 id ('…_l01b' · build_scenes.py 가 다른 번호를 밀지 않으려고 쓰는 꼴) — 시트의 '문장 번호'
        # 칸은 장면 안 자리 차례라서, 무대 plan 이 '시트 ↔ scenes.json 어긋남' 으로 멈추지 않고 실제 id 로 새 줄을 세야 한다
        def part_ids():
            import avi_tts
            e6 = os.path.join(root, "ep6")
            os.makedirs(e6)
            tx = (("s01", "s01_l01", A), ("s01", "s01_l01b", X), ("s01", "s01_l02", B), ("s02", "s02_l01", D))
            ep6 = dict(episode="ep94_stage", title="무대 시험", scenes=[dict(id=sid, title=sid, shots=[], lines=[
                dict(id=i, text=t, say=t, pause_after=0.45, speed=1.0, emotion="차분") for s_, i, t in tx if s_ == sid])
                for sid in ("s01", "s02")])
            with open(os.path.join(e6, "scenes.json"), "w", encoding="utf-8") as f:
                json.dump(ep6, f, ensure_ascii=False)
            avi_tts.export_typecast(ep6, os.path.join(e6, "tts_typecast.tsv"))
            return plan(e6)["new"] == ["s01_l01", "s01_l01b", "s01_l02", "s02_l01"]
        check("★ 끼운 문장 id ('…_l01b' · 12-15 ep04): 무대 plan = 실제 id 로 새 줄 넷 (시트 ↔ scenes.json 어긋남으로 멈추지 않음)", part_ids)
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
        p = plan(a.ep, lines=ids, timeline=a.timeline)
        print(json.dumps(dict(episode=p["episode"], **_summary(p)), ensure_ascii=False, indent=1))
    elif a.cmd == "build":
        print(json.dumps(build(a.ep, a.stage, lines=ids, timeline=a.timeline), ensure_ascii=False, indent=1))
    else:
        print(json.dumps(import_stage(a.stage, dry=a.dry), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
