#!/usr/bin/env python3
"""S5 · S8 장면 점검기 (스킬 §8 · hj01 인계 교훈 행 18 · §16 #10 'S5 검사기 옮기기' — 방법만, 남의 코드는 옮기지 않았다).

  python3 -I scene_check.py EP_DIR [--timing EP_DIR/audio/timing.json | --timeline EP_DIR/timeline.json]
                                   [--video preview.mp4 --fps 2] [--out OUT_DIR]
  python3 -I scene_check.py --selftest

두 겹으로 본다 (둘 다 PIL 없이 돈다):
  계획 (scenes.json + 시간표) — 렌더러 (avi_render.schedule) 와 같은 규칙으로 개체마다 나타남 · 사라짐 · 흐림 · 옮김 시각을 풀어
      ① 닻 (anchor) 못 풂 · 같은 id (keep 없이) · 없는 개체 keep · 같은 샷 / 문장 id   ② 샷 끝난 뒤 나옴 · 샷 끝 0.6 s 안에 나와 사라짐 ·
      샷 끝난 뒤 사라짐 / 흐림 / 옮김 (ep01 final_check §3 과 같은 기준)   ③ 말하는 중 그림 개체 0 이 1 s 넘게 (출처 줄만 = 빈 화면)
      ④ 같은 그림 5 s 넘게 (움직임 0 · 말하는 동안 · 끝 화면 빼고)   ⑤ 숫자 개체가 있는 샷에 출처 줄 없음   ⑥ 자막 22 자 넘음 · 마침표 ·
      말보다 늦음 · 말하는데 자막 없음 · 자기 문장 말과 안 겹침 (final_check §2)   ⑦ 가장자리 띠 (좌우 10 % · 위 8 %) · 자막 띠와 겹침 ·
      샷이 바뀌는 0.3 s 안에 사라지는 개체 자리에 새 개체 (페이드 겹침) — 개체 크기 = 사양에서 어림 (PIL 이 있으면 글꼴로 잰 글 폭)
      ⑧ 화면 글 문장꼴   ⑨ 장 카드 (avi_card · 카드 길이 · 겹침 꼴 제목 ≥ 1.5 s · 앞 쉼 ≤ 1.2 s)   ⑩ 썸네일 1280×720 · 2 s 안 되는 샷
  프레임 (--video · 렌더한 미리보기 / 최종판) — ffmpeg 로 fps 장씩 뽑아 numpy 로: 같은 그림 5 s · 한 장만 튐 · 빈 화면 1 s (말 / 쉼) ·
      가장자리 띠 (ep01 qa_frames.py 와 같은 문턱).
걸림 무게 (hj01 교훈 행 18) = 막음 (다음 단계로 못 감 · 종료 코드 1) · 다듬기 (고칠 곳) · 표지 (사람이 판단).
보고 = OUT_DIR/scene_check.md · scene_check.json (기본 OUT_DIR = EP_DIR/qa — 리포 밖 작업 폴더에서 돌린다).
범위 (AVI-07): 계획 점검 = 모든 개체 · 자막 (어림 크기) · 프레임 점검 = 뽑은 장 사이의 30 fps 한 프레임은 범위 밖 · 썸네일 320×180
가독 · 개체끼리 겹침 = 미측정 (눈으로).
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import avi_timeline as T  # noqa: E402

WEIGHTS = ("막음", "다듬기", "표지")
INF = float("inf")
try:                                                    # 렌더하는 기계 = 같은 값 · 글꼴로 잰 글 폭 (없으면 어림 · 같은 숫자)
    import avi_style as _S
    W, H = _S.W, _S.H
    CAP_TOP = _S.CAPTION["cy"] - _S.CAPTION["box_h"] / 2
    BG = tuple(_S.BG)
except Exception:                                       # noqa: BLE001 — PIL 이 없는 기계 (avi_style 은 PIL 을 부른다)
    _S = None
    W, H = 1920, 1080
    CAP_TOP = 976 - 86 / 2                              # = avi_style.CAPTION cy − box_h / 2 (y 933 @1080)
    BG = (247, 237, 228)
EDGE_X, EDGE_TOP = 0.10, 0.08                           # 스킬 §8 ④ 가장자리 띠 (좌우 10 % · 위 8 %)
OUT_DUR = 0.3                                           # 렌더러: 사라짐 0.3 s · 흐림 0.3 s
FLASH_S, BRIEF_S = 0.6, 1.0                             # ep01 final_check §3
BLANK_S = 1.0                                           # ep01 qa_frames ⑤
STATIC_S = 5.0                                          # 스킬 §8 ① (레퍼런스 = 5 s 넘는 정지 0 · 끝 화면 빼고)
SHORT_SHOT_S = 2.0
CAP_MAX = 22
IN_DUR = {"dots": 0.25, "number": 0.9, "line": 0.6}
CARD_REF_S = (3.8, 4.5)                                 # 레퍼런스 장 카드 (docs/video_reference/README.md)
CARD_TITLE_MIN_S, CARD_LEAD_MAX_S = 1.5, 1.2            # hj01 교훈 행 17 (겹침 꼴)
#: 화면 글 문장꼴 = 서술로 끝나는 글 (마침표 · 느낌표 · '~니다 · ~어요 · ~죠' 꼴).  물음 (~까? · ~나?) 은 레퍼런스의 절 머리 꼴이라 세지 않고 ·
#: 한글이 없는 글 (예: '?' 한 자) 은 기호라 세지 않는다.
_SENT_END = re.compile(r"[.!]\s*$|(?:니다|어요|아요|에요|예요|죠|지요)[.!]?\s*$")
_HANGUL = re.compile(r"[가-힣]")
_NUM_IN_TEXT = re.compile(r"\d")


def _item(items, code, weight, what, t=None, shot=None, elem=None):
    items.append(dict(code=code, weight=weight, t=round(t, 2) if isinstance(t, (int, float)) and math.isfinite(t) else None,
                      shot=shot, elem=elem, what=what))


# ------------------------------------------------------------------ 개체 크기 (어림)
def _tw(text, size, weight="bold"):
    if _S is not None:
        try:
            return float(_S.font(weight, size).getlength(text))
        except Exception:                               # noqa: BLE001
            pass
    w = 0.0
    for ch in text:
        o = ord(ch)
        if ch == " ":
            w += 0.28
        elif 0xAC00 <= o <= 0xD7A3 or 0x3130 <= o <= 0x318F or 0x4E00 <= o <= 0x9FFF:
            w += 1.0
        elif ch.isalnum():
            w += 0.58
        else:
            w += 0.40
    return w * size


def _png_size(path):
    try:
        with open(path, "rb") as f:
            head = f.read(24)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
    except OSError:
        pass
    return None


def bbox(spec, x=None, y=None, scale=1.0):
    """사양 → (x0, y0, x1, y1) 어림 — 렌더러와 같은 꼴: 사양 자리 (pivot = 사양 x · y · 없으면 0) 에서 그린 상자를 pivot 둘레로 (사양 scale ×
    scale) 만큼 키우고 (x, y) 로 옮긴다 (avi_render.blit · Dots.draw_into).  글 폭 = 글꼴 (PIL) 또는 어림 · 못 정하면 None."""
    px, py = float(spec.get("x", 0.0)), float(spec.get("y", 0.0))
    b = _bbox0(spec)
    if b is None:
        return None
    x = px if x is None else x
    y = py if y is None else y
    s = float(spec.get("scale", 1.0)) * scale
    return (x + (b[0] - px) * s, y + (b[1] - py) * s, x + (b[2] - px) * s, y + (b[3] - py) * s)


def _bbox0(spec):
    """사양 자리 · 크기 1 의 상자."""
    t = spec.get("type")
    x, y = float(spec.get("x", 0.0)), float(spec.get("y", 0.0))
    sc = 1.0
    if t == "circle":
        r = (float(spec.get("r", 0)) + float(spec.get("sw", 3))) * sc
        return (x - r, y - r, x + r, y + r)
    if t in ("text", "source"):
        size = float(spec.get("size", 22 if t == "source" else 28)) * sc
        lines = str(spec.get("text", "")).split("\n")
        wmax = max(_tw(ln, size, spec.get("weight", "bold")) for ln in lines)
        lh = size * float(spec.get("line_gap", 1.32))
        n = len(lines)
        y0, y1 = y - (n - 1) / 2 * lh - size * 0.6, y + (n - 1) / 2 * lh + size * 0.6
        al = spec.get("align", "center")
        x0 = x - wmax / 2 if al == "center" else (x - wmax if al == "right" else x)
        return (x0, y0, x0 + wmax, y1)
    if t == "number":
        size = float(spec.get("size", 78)) * sc
        dec = int(spec.get("decimals", 0))
        txt = spec.get("display") or f"{float(spec.get('value', 0)):.{dec}f}"
        us = size * 0.42
        tw = _tw(str(txt), size) + (_tw(spec.get("unit", ""), us) + size * 0.06 if spec.get("unit") else 0) + \
            (_tw(spec.get("prefix", ""), us) + size * 0.08 if spec.get("prefix") else 0)
        al = spec.get("align", "center")
        lx = x - tw / 2 if al == "center" else (x - tw if al == "right" else x)
        return (lx, y - size * 0.9, lx + tw, y + size * 0.35)
    if t == "rect":
        w_, h_ = float(spec.get("w", 0)) * sc, float(spec.get("h", 0)) * sc
        return (x - w_ / 2, y - h_ / 2, x + w_ / 2, y + h_ / 2)
    if t in ("line", "area"):
        pts = spec.get("points") or []
        if not pts:
            return None
        sw = float(spec.get("sw", 3)) + (float(spec.get("arrow_size", 18)) if spec.get("arrow") else 0)
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return (min(xs) - sw, min(ys) - sw, max(xs) + sw, max(ys) + sw)
    if t == "dots":
        pts = spec.get("points") or []
        if not pts:
            return None
        return (min(p[0] - p[2] for p in pts), min(p[1] - p[2] for p in pts), max(p[0] + p[2] for p in pts), max(p[1] + p[2] for p in pts))
    if t == "group" and spec.get("bbox"):
        b = spec["bbox"]
        return (b[0], b[1], b[2], b[3])
    if t == "mixer":
        r = float(spec.get("r", 0)) * sc
        return (x - r, y - r, x + r, y + r)
    if t == "person":
        s = float(spec.get("size", 60)) * sc
        return (x - s * 0.5, y - s * 0.75, x + s * 0.5, y + s * 0.75)
    if t == "image" and isinstance(spec.get("path"), str):
        wh = _png_size(spec["path"])
        if wh:
            return (x - wh[0] * sc / 2, y - wh[1] * sc / 2, x + wh[0] * sc / 2, y + wh[1] * sc / 2)
    return None


def _overlap(a, b):
    if a is None or b is None:
        return 0.0
    w_ = min(a[2], b[2]) - max(a[0], b[0])
    h_ = min(a[3], b[3]) - max(a[1], b[1])
    return w_ * h_ if (w_ > 0 and h_ > 0) else 0.0


def _area(a):
    return max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1]) if a else 0.0


# ------------------------------------------------------------------ 계획 — 렌더러와 같은 규칙의 시각
class _E:
    def __init__(self, spec, shot):
        self.spec, self.id, self.kind, self.shot = spec, spec.get("id"), spec.get("type"), shot
        self.t_in, self.t_out = None, INF
        self.dur = float(spec.get("dur", IN_DUR.get(self.kind, 0.3)))
        self.dims, self.moves, self.spins, self.kept, self.move_dots = [], [], [], [], None
        self.pos = (float(spec.get("x", 0.0)), float(spec.get("y", 0.0)), 1.0)

    def positions(self):
        out = [self.pos]
        x, y, s = self.pos
        for (_, _, mx, my, ms) in sorted(self.moves):
            x, y, s = mx, my, ms
            out.append((x, y, s))
        return out

    def end(self):
        return self.t_out + OUT_DUR if self.t_out < INF else INF


def schedule(ep, tl, items):
    """개체마다 시각 (avi_render.schedule 과 같은 규칙: at 기본 'shot+0.3' · keep 이 없으면 다음 샷 시작에 사라짐 · out · dim · undim ·
    moves · keep 의 move_at · dim_at · spin).  닻을 못 풀면 '막음' 을 적고 그 시각 = 샷 시작."""
    reg, alive, order = {}, [], []
    for shot in tl["shots"]:
        ts = shot["t_start"]

        def res(anchor, eid, key, default="shot+0.0"):
            a_ = anchor if anchor is not None else default
            try:
                return T.resolve(a_, tl, shot)
            except (ValueError, KeyError, TypeError, IndexError) as ex:
                _item(items, "anchor", "막음", f"닻 '{a_}' ({key}) 을 못 푼다 — {type(ex).__name__}: {ex}", ts, shot["id"], eid)
                return ts
        here = []
        for spec in shot.get("elements", []):
            eid = spec.get("id")
            if spec.get("keep"):
                if eid not in reg:
                    _item(items, "keep_unknown", "막음", f"keep '{eid}' — 앞 샷에 그런 개체가 없다", ts, shot["id"], eid)
                    continue
                el = reg[eid]
                el.t_out = INF
                el.kept.append((shot["id"], spec))
                if any(k in spec for k in ("x", "y", "scale")):
                    lx, ly, ls = el.positions()[-1]
                    el.moves.append((res(spec.get("move_at"), eid, "move_at"), float(spec.get("move_dur", 0.55)),
                                     float(spec.get("x", lx)), float(spec.get("y", ly)), float(spec.get("scale", ls))))
                if spec.get("state") in ("dim", "normal"):
                    el.dims.append(res(spec.get("dim_at"), eid, "dim_at"))
                if spec.get("out"):
                    el.t_out = res(spec["out"], eid, "out")
                for sp in spec.get("spin") or []:
                    el.spins.append((res(sp[0], eid, "spin"), res(sp[1], eid, "spin")))
                if spec.get("move_dots_at") and el.kind == "dots":
                    el.move_dots = res(spec["move_dots_at"], eid, "move_dots_at")
                here.append(el)
                continue
            if eid in reg:
                _item(items, "dup_id", "막음", f"같은 id '{eid}' 를 keep 없이 다시 씀 (렌더러가 멈춘다)", ts, shot["id"], eid)
                continue
            el = _E(spec, shot)
            el.t_in = res(spec.get("at"), eid, "at", "shot+0.3")
            for k in ("dim", "undim"):
                if spec.get(k):
                    el.dims.append(res(spec[k], eid, k))
            if spec.get("out"):
                el.t_out = res(spec["out"], eid, "out")
            for mv in spec.get("moves") or []:
                lx, ly, ls = el.positions()[-1]
                el.moves.append((res(mv.get("at"), eid, "moves"), float(mv.get("dur", 0.55)), float(mv.get("x", lx)),
                                 float(mv.get("y", ly)), float(mv.get("scale", 1.0))))
            for sp in spec.get("spin") or []:
                el.spins.append((res(sp[0], eid, "spin"), res(sp[1], eid, "spin")))
            if el.kind == "dots" and spec.get("move_dots_at"):
                el.move_dots = res(spec["move_dots_at"], eid, "move_dots_at")
            reg[eid] = el
            order.append(el)
            here.append(el)
        for el in alive:
            if el not in here and el.t_out >= INF:
                el.t_out = ts
        alive = here
    return order


def _union(iv):
    out = []
    for a, b in sorted(iv):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def _gaps(iv, lo, hi):
    """[lo, hi] 안에서 iv (합집합) 가 덮지 않는 구간."""
    out, t = [], lo
    for a, b in _union(iv):
        if b <= lo:
            continue
        if a > t:
            out.append((t, min(a, hi)))
        t = max(t, b)
        if t >= hi:
            break
    if t < hi:
        out.append((t, hi))
    return [(a, b) for a, b in out if b > a]


def _shot_at(tl, t):
    for sh in tl["shots"]:
        if sh["t_start"] <= t < sh["t_end"]:
            return sh["id"]
    return tl["shots"][-1]["id"] if tl["shots"] else None


def check_plan(ep, tl, ep_dir=None):
    """계획 점검 → dict(items, counts, shots, elements, duration, scope)."""
    items = []
    lids, sids = {}, {}
    for sc in ep["scenes"]:
        for ln in sc["lines"]:
            if ln["id"] in lids:
                _item(items, "dup_line", "막음", f"같은 문장 id '{ln['id']}' 가 두 번", None, None, ln["id"])
            lids[ln["id"]] = ln
        for sh in sc.get("shots", []):
            if sh["id"] in sids:
                _item(items, "dup_shot", "막음", f"같은 샷 id '{sh['id']}' 가 두 번", None, sh["id"])
            sids[sh["id"]] = sh
    els = schedule(ep, tl, items)
    shots = {sh["id"]: sh for sh in tl["shots"]}
    lines = tl["lines"]
    total = tl["duration"]
    # ② 샷 끝 (ep01 final_check §3)
    for el in els:
        sh = el.shot
        if el.t_in >= sh["t_end"]:
            _item(items, "after_shot", "막음", f"샷이 끝난 뒤 {el.t_in - sh['t_end']:.2f} s 에야 나옴", el.t_in, sh["id"], el.id)
        elif sh["t_end"] - el.t_in < FLASH_S and not el.kept:
            _item(items, "flash", "막음", f"샷 끝 {sh['t_end'] - el.t_in:.2f} s 전에 나와 바로 사라짐 (< {FLASH_S:g} s)", el.t_in, sh["id"], el.id)
        elif sh["t_end"] - el.t_in < BRIEF_S and not el.kept:
            _item(items, "brief", "표지", f"샷 끝 {sh['t_end'] - el.t_in:.2f} s 전에 나옴 (< {BRIEF_S:g} s)", el.t_in, sh["id"], el.id)
        own = [(k, T.resolve(el.spec[k], tl, sh)) for k in ("dim", "undim", "out") if el.spec.get(k) and _ok_anchor(el.spec[k], tl, sh)]
        own += [("moves", T.resolve(mv["at"], tl, sh)) for mv in el.spec.get("moves") or [] if _ok_anchor(mv.get("at"), tl, sh)]
        for k, tt in own:
            if tt >= sh["t_end"] + 0.01:
                _item(items, "late_change", "막음", f"{k} 가 샷이 끝난 뒤 ({tt - sh['t_end']:+.2f} s)", tt, sh["id"], el.id)
        for sid_, kspec in el.kept:
            ksh = shots.get(sid_)
            for k in ("move_at", "dim_at"):
                if kspec.get(k) and _ok_anchor(kspec[k], tl, ksh):
                    tt = T.resolve(kspec[k], tl, ksh)
                    if tt >= ksh["t_end"]:
                        _item(items, "late_change", "막음", f"keep {k} 가 샷이 끝난 뒤 ({tt - ksh['t_end']:+.2f} s)", tt, sid_, el.id)
    # ③ 빈 화면 (그림 개체 = 출처 줄 빼고) · ④ 같은 그림
    vis = [(el.t_in, el.end()) for el in els if el.kind != "source"]
    for a, b in _gaps(vis, 0.0, total):
        if b - a >= BLANK_S:
            talk = any(ln["t0"] < b and ln["t1"] > a for ln in lines)
            _item(items, "blank_speech" if talk else "blank_pause", "막음" if talk else "표지",
                  f"그림 개체 0 인 화면 {b - a:.2f} s ({'말하는 중' if talk else '쉼'} · 출처 줄만이면 빈 화면)", a, _shot_at(tl, a))
    act = []
    for el in els:
        n = len(el.spec.get("points") or []) if el.kind == "dots" else 0
        act.append((el.t_in, el.t_in + el.dur + n * float(el.spec.get("stagger", 0.03))))
        if el.t_out < INF:
            act.append((el.t_out, el.t_out + OUT_DUR))
        act += [(t, t + OUT_DUR) for t in el.dims]
        act += [(t, t + d) for (t, d, *_r) in el.moves]
        act += [(a, b) for a, b in el.spins]
        if el.move_dots is not None:
            act.append((el.move_dots, el.move_dots + float(el.spec.get("move_dur", 0.9)) + n * float(el.spec.get("move_stagger", 0.02))))
    speech_end = max((ln["t1"] for ln in lines), default=0.0)
    for a, b in _gaps(act, 0.0, speech_end):
        if b - a > STATIC_S:
            _item(items, "static", "표지", f"같은 그림 {b - a:.1f} s (움직임 0 · 말하는 동안 · 지루함 = 1저자 판단)", a, _shot_at(tl, a))
    # ⑤ 숫자 개체가 있는 샷에 출처 줄
    for sh in tl["shots"]:
        here = [el for el in els if el.shot["id"] == sh["id"]] + [el for el in els if any(s_ == sh["id"] for s_, _ in el.kept)]
        nums = [el for el in here if el.kind == "number"]
        srcs = [el for el in here if el.kind == "source"]
        if nums and not srcs:
            _item(items, "number_no_source", "막음", f"숫자 개체 ({', '.join(str(e.id) for e in nums)}) 가 있는데 이 샷에 출처 줄이 없다",
                  sh["t_start"], sh["id"], nums[0].id)
        txt = [el for el in here if el.kind == "text" and _NUM_IN_TEXT.search(str(el.spec.get("text", "")))]
        if txt and not srcs and not nums:
            _item(items, "number_text", "표지", f"숫자가 든 화면 글 ({', '.join(str(e.id) for e in txt)}) — 출처 줄이 필요한 숫자인지",
                  sh["t_start"], sh["id"], txt[0].id)
    # ⑥ 자막 (ep01 final_check §2)
    caps, lid = tl["captions"], tl["lid"]
    cmax = int(ep.get("caption_max_chars", CAP_MAX))
    for c in caps:
        if len(c["text"]) > cmax:
            _item(items, "caption_long", "막음", f"자막 {len(c['text'])} 자 (> {cmax}) '{c['text']}'", c["on"], _shot_at(tl, c["on"]))
        if c["text"].rstrip().endswith(".") or re.search(r"\.(?!\d)", c["text"].replace("...", "")):
            _item(items, "caption_period", "막음", f"마침표가 든 자막 '{c['text']}'", c["on"], _shot_at(tl, c["on"]))
        ln = lid.get(c["line"])
        if ln and not (c["on"] < ln["t1"] and c["off"] > ln["t0"]):
            _item(items, "caption_off_speech", "막음", f"자기 문장의 말과 겹치지 않는 자막 '{c['text']}'", c["on"], _shot_at(tl, c["on"]))
    first = {}
    for c in caps:
        first.setdefault(c["line"], c)
    for i, c in first.items():
        if i in lid and c["on"] > lid[i]["t0"] + 1e-6:
            _item(items, "caption_late", "막음", f"문장 첫 자막이 말보다 {c['on'] - lid[i]['t0']:.2f} s 늦음", c["on"], _shot_at(tl, c["on"]))
    for ln in lines:
        cs = sorted([c for c in caps if c["line"] == ln["id"]], key=lambda c: c["on"])
        t = ln["t0"]
        for c in cs:
            if c["on"] > t + 0.15:
                _item(items, "caption_gap", "막음", f"말하는데 자막이 없는 틈 {c['on'] - t:.2f} s", t, _shot_at(tl, t))
            t = max(t, c["off"])
        if t < ln["t1"] - 0.15:
            _item(items, "caption_gap", "막음", f"말하는데 자막이 없는 틈 {ln['t1'] - t:.2f} s", t, _shot_at(tl, t))
    # ⑦ 가장자리 띠 · 자막 띠 · 페이드 겹침
    cap_iv = _union([(c["on"], c["off"]) for c in caps])
    for el in els:
        boxes = [bbox(el.spec, x, y, s) for (x, y, s) in el.positions()]
        boxes = [b for b in boxes if b is not None]
        if not boxes:
            continue
        if el.kind != "source" and any(b[0] < EDGE_X * W or b[2] > (1 - EDGE_X) * W or b[1] < EDGE_TOP * H for b in boxes):
            _item(items, "edge", "다듬기", f"가장자리 띠 (좌우 {EDGE_X:.0%} · 위 {EDGE_TOP:.0%}) 에 걸침", el.t_in, el.shot["id"], el.id)
        if any(b[3] > CAP_TOP for b in boxes) and any(a < el.end() and b > el.t_in for a, b in cap_iv):
            _item(items, "caption_cover", "다듬기", f"자막 띠 (y ≥ {CAP_TOP:.0f}) 와 겹침 · 자막이 있는 동안", el.t_in, el.shot["id"], el.id)
    for k, sh in enumerate(tl["shots"]):
        if k == 0:
            continue
        ts = sh["t_start"]
        going = [el for el in els if el.t_out == ts and el.t_in < ts]
        coming = [el for el in els if el.shot["id"] == sh["id"] and el.t_in < ts + OUT_DUR]
        for a_ in going:
            ba = bbox(a_.spec, *a_.positions()[-1])
            for b_ in coming:
                bb = bbox(b_.spec, *b_.positions()[0])
                ov = _overlap(ba, bb)
                if ov > 0.2 * max(1.0, min(_area(ba), _area(bb))):
                    _item(items, "fade_overlap", "다듬기", f"사라지는 '{a_.id}' (0.3 s) 자리에 '{b_.id}' 가 {b_.t_in - ts:.2f} s 에 나옴",
                          b_.t_in, sh["id"], b_.id)
    # ⑧ 화면 글 문장꼴
    for el in els:
        tx_ = str(el.spec.get("text", "")).strip()
        if el.kind == "text" and not el.spec.get("card") and _HANGUL.search(tx_) and _SENT_END.search(tx_):
            _item(items, "sentence_form", "다듬기", f"화면 글이 문장꼴 '{el.spec.get('text')}' (화면 = 명사구 · 문장은 말과 자막)",
                  el.t_in, el.shot["id"], el.id)
    # ⑨ 장 카드 (avi_card)
    for k, sh in enumerate(tl["shots"]):
        if sh.get("card") == "full":
            d_ = sh["t_end"] - sh["t_start"]
            if not (CARD_REF_S[0] - 1e-6 <= d_ <= CARD_REF_S[1] + 1e-6):
                _item(items, "card_len", "표지", f"장 카드 {d_:.2f} s (레퍼런스 {CARD_REF_S[0]:g}–{CARD_REF_S[1]:g} s)", sh["t_start"], sh["id"])
    for el in els:
        if str(el.id).endswith("_card_title") and el.spec.get("card") == "overlay":
            v_ = min(el.t_out, el.shot["t_end"]) - el.t_in
            if v_ < CARD_TITLE_MIN_S - 1e-6:
                _item(items, "card_title_short", "다듬기", f"겹침 꼴 장 카드 제목 {v_:.2f} s (< {CARD_TITLE_MIN_S:g} s)", el.t_in, el.shot["id"], el.id)
    for k, ln in enumerate(lines):
        if k and (lid.get(ln["id"]) or {}).get("card_before") == "overlay" and lines[k - 1]["pause"] > CARD_LEAD_MAX_S + 1e-9:
            _item(items, "card_lead", "다듬기", f"겹침 꼴 장 카드 앞 쉼 {lines[k - 1]['pause']:.2f} s (> {CARD_LEAD_MAX_S:g} s)",
                  lines[k - 1]["t1"], _shot_at(tl, ln["t0"]))
    # ⑩ 샷 길이 · 썸네일
    for sh in tl["shots"]:
        if sh["t_end"] - sh["t_start"] < SHORT_SHOT_S and sh.get("card") != "full":
            _item(items, "short_shot", "표지", f"샷 {sh['t_end'] - sh['t_start']:.2f} s (< {SHORT_SHOT_S:g} s)", sh["t_start"], sh["id"])
    if ep_dir:
        th = os.path.join(ep_dir, "thumbnail.png")
        wh = _png_size(th) if os.path.exists(th) else None
        if not os.path.exists(th):
            _item(items, "thumb_missing", "표지", "thumbnail.png 없음 (S8 에서 만든다)")
        elif wh != (1280, 720):
            _item(items, "thumb_size", "막음", f"썸네일 {wh} — 1280×720 이 아니다 (스킬 §12)")
    items.sort(key=lambda it: (WEIGHTS.index(it["weight"]), it["t"] if it["t"] is not None else -1))
    counts = {w: sum(1 for it in items if it["weight"] == w) for w in WEIGHTS}
    return dict(items=items, counts={w: n for w, n in counts.items() if n}, shots=len(tl["shots"]), elements=len(els),
                duration=round(total, 2), font_metrics=_S is not None,
                scope=("계획 = 모든 개체 · 자막 (개체 크기 = " + ("글꼴로 잰 글 폭" if _S is not None else "사양에서 어림 — PIL 없음") + ")"))


def _ok_anchor(anchor, tl, shot):
    try:
        T.resolve(anchor, tl, shot)
        return True
    except (ValueError, KeyError, TypeError, IndexError):
        return False


# ------------------------------------------------------------------ 프레임 (렌더한 영상)
def frames_check(frames, times, lines=None, fps=2.0):
    """프레임 [H×W×3 uint8] · 시각 → dict(items, counts, frames) — ep01 qa_frames.py 와 같은 문턱 (작은 그림이면 띠 화소 문턱을 넓이로 줄인다)."""
    import numpy as np
    items = []
    if not frames:
        return dict(items=items, counts={}, frames=0)
    arrs = [np.asarray(f, dtype=np.float64) for f in frames]
    h, w = arrs[0].shape[:2]
    bg = np.array(BG, np.float64)
    half = 0.5 / fps
    content = [a[: int(0.80 * h)] for a in arrs]
    diff = [float(np.abs(content[i] - content[i - 1]).mean()) for i in range(1, len(content))]
    st = None
    for i, d in enumerate(diff + [99.0]):
        if d < 0.05 and st is None:
            st = i
        if d >= 0.05 and st is not None:
            if times[i] - times[st] > STATIC_S:
                _item(items, "f_static", "표지", f"같은 그림 {times[i] - times[st]:.1f} s (프레임)", times[st])
            st = None
    for i in range(1, len(arrs) - 1):
        if np.abs(arrs[i - 1] - arrs[i + 1]).mean() < 0.3 and np.abs(arrs[i] - arrs[i - 1]).mean() > 1.5:
            _item(items, "f_flicker", "막음", "한 장만 튐 (앞뒤 장은 같음)", times[i])
    ink = []
    for a in arrs:
        m = np.abs(a - bg).sum(axis=2) > 60
        m[int(0.77 * h):] = False
        ink.append(float(m.mean()))
    st = None
    for i, v in enumerate([x < 0.0015 for x in ink] + [False]):
        if v and st is None:
            st = i
        if not v and st is not None:
            r0, r1 = times[st] - half, times[i - 1] + half
            if r1 - r0 >= BLANK_S:
                talk = any(ln["t0"] < r1 and ln["t1"] > r0 for ln in lines or [])
                _item(items, "f_blank_speech" if talk else "f_blank_pause", "막음" if talk else "표지",
                      f"빈 화면 {r1 - r0:.1f} s (프레임 · {'말하는 중' if talk else '쉼'})", r0)
            st = None
    cap_y0 = int(CAP_TOP / H * h)
    lim = 40.0 * (w * h) / (640.0 * 360.0)
    for i, a in enumerate(arrs):
        m = np.abs(a - bg).sum(axis=2) > 60
        m[max(0, cap_y0 - 4):] = False
        band = np.zeros_like(m)
        band[:, : int(EDGE_X * w)] = True
        band[:, int((1 - EDGE_X) * w):] = True
        band[: int(EDGE_TOP * h), :] = True
        n = int((m & band).sum())
        if n > lim:
            _item(items, "f_edge", "다듬기", f"가장자리 띠에 그림 {n} 화소 (프레임)", times[i])
    counts = {wt: sum(1 for it in items if it["weight"] == wt) for wt in WEIGHTS}
    return dict(items=items, counts={k: v for k, v in counts.items() if v}, frames=len(arrs))


def decode_frames(video, fps=2.0, width=320, t0=0.0, t1=None):
    """ffmpeg → numpy 프레임 (PIL 없이) · 시각 = t0 + (k + 0.5) / fps (ffmpeg fps 필터 · ep01 qa_frames 실측)."""
    import numpy as np
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                    "-of", "json", video], capture_output=True, text=True, check=True).stdout)
    w0, h0 = pr["streams"][0]["width"], pr["streams"][0]["height"]
    hh = max(2, int(round(width * h0 / w0 / 2)) * 2)
    cmd = ["ffmpeg", "-v", "error", "-threads", "1", "-ss", f"{t0:.3f}"] + (["-to", f"{t1:.3f}"] if t1 is not None else []) + \
        ["-i", video, "-vf", f"fps={fps},scale={width}:{hh}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (width * hh * 3)
    arr = np.frombuffer(raw[: n * width * hh * 3], np.uint8).reshape(n, hh, width, 3)
    return [arr[k] for k in range(n)], [t0 + (k + 0.5) / fps for k in range(n)]


# ------------------------------------------------------------------ 실행 · 보고
def timing_from_timeline(timeline, out_path):
    """timeline.json (avi.py plan 출력 · 실제 음성 시각이면 그 시각) → audio/timing.json 꼴 (avi_timeline.build 가 읽는 꼴)."""
    tl = json.load(open(timeline, encoding="utf-8"))
    lines = [dict(id=d["id"], t0=d["t0"], t1=d["t1"], pause_after=d.get("pause", d.get("pause_after", 0.4))) for d in tl["lines"]]
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(dict(lines=lines, total=(tl.get("summary") or {}).get("duration_s"), source=os.path.basename(timeline)), f,
                  ensure_ascii=False)
    return out_path


def _md(rep):
    L = [f"# 장면 점검 — {rep['episode']} ({rep['timing']})", "",
         f"> {rep['scope']} · 샷 {rep['shots']} · 개체 {rep['elements']} · 길이 {rep['duration']} s"
         + (f" · 프레임 {rep['frames']} 장 ({rep['fps']:g} fps · 뽑은 장 사이의 30 fps 한 프레임은 범위 밖)" if rep.get("frames") else
            " · 프레임 점검 = 안 함 (--video 없음)") + " · 미측정 = 썸네일 320×180 가독 · 개체끼리 겹침 (눈으로)", "",
         "- 걸림: " + (" · ".join(f"{w} {n}" for w, n in rep["counts"].items()) or "없음") + f" · 종료 코드 {rep['rc']}", ""]
    if rep["items"]:
        L += ["| 무게 | 시각 | 샷 | 개체 | 무엇 | 코드 |", "|---|---|---|---|---|---|"]
        for it in rep["items"]:
            t = it["t"]
            tt = f"{int(t // 60)}:{t % 60:04.1f}" if isinstance(t, (int, float)) else "—"
            L.append(f"| {it['weight']} | {tt} | {it['shot'] or '—'} | {it['elem'] or '—'} | {str(it['what']).replace('|', '/')} | "
                     f"{it['code']} |")
    return "\n".join(L) + "\n"


def run(ep_dir, timing=None, timeline=None, video=None, fps=2.0, out=None):
    """편 폴더 점검 → 보고 dict (+ rc: 막음이 있으면 1) · OUT_DIR/scene_check.md · .json."""
    ep = T.load(os.path.join(ep_dir, "scenes.json"))
    tmp = None
    src = "말 빠르기 모형 (S5 · 무음 미리보기)"
    try:
        if timeline and not timing:
            tmp = tempfile.mkdtemp(prefix="scenechk_")
            timing = timing_from_timeline(timeline, os.path.join(tmp, "timing.json"))
            src = f"시간표 {os.path.basename(timeline)} 의 문장 시각"
        elif timing:
            src = f"음성 시각 {os.path.basename(timing)}"
        tl = T.build(ep, timing)
        rep = check_plan(ep, tl, ep_dir=ep_dir)
        rep.update(episode=ep.get("episode"), timing=src, frames=0, fps=fps)
        if video:
            fr, ts = decode_frames(video, fps=fps)
            f_ = frames_check(fr, ts, [dict(id=ln["id"], t0=ln["t0"], t1=ln["t1"]) for ln in tl["lines"]], fps=fps)
            rep["items"] += f_["items"]
            rep["items"].sort(key=lambda it: (WEIGHTS.index(it["weight"]), it["t"] if it["t"] is not None else -1))
            rep["counts"] = {w: n for w in WEIGHTS for n in [sum(1 for it in rep["items"] if it["weight"] == w)] if n}
            rep.update(frames=f_["frames"], video=os.path.basename(video))
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    rep["rc"] = 1 if rep["counts"].get("막음") else 0
    out = out or os.path.join(ep_dir, "qa")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "scene_check.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out, "scene_check.md"), "w", encoding="utf-8") as f:
        f.write(_md(rep))
    rep["out"] = out
    return rep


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
    # 렌더러 대조의 시각 비교 (PIL 없이) — 렌더러는 '안 사라짐' 을 1e9 로 (avi_render.INF), 이 점검기는 inf 로 적는다.
    # 12-08 PIL 있는 환경에서 처음 돌린 대조가 바로 이것 하나로 '다름 8' 을 냈다 (끝 화면 개체 6 · 시험 편 2 · 나머지 400 개 같음).
    check("렌더러 대조의 시각 비교: '안 사라짐' = 렌더러 1e9 ↔ 점검기 inf 같음 · 5 s ↔ 1e9 다름 · 1e-12 차 같음 · 0.001 차 다름",
          lambda: _same_t(INF, 1e9) and _same_t(1e9, INF) and not _same_t(5.0, 1e9) and not _same_t(INF, 5.0)
          and _same_t(3.0, 3.0 + 1e-12) and not _same_t(3.0, 3.001))
    rc_ok, rc_msg = _render_consistency(ep01)
    sk = rc_msg if rc_ok is None else None
    if rc_ok is not None:
        ok.append((f"★ {rc_msg}", rc_ok))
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


#: '안 사라짐' — 렌더러는 avi_render.INF = 1e9 로, 이 점검기는 inf 로 적는다.  이 값 넘는 시각끼리는 같은 '안 사라짐' 으로 본다.
NEVER_T = 1e8


def _same_t(a, b, tol=1e-9):
    """두 개체 시각이 같은가 (렌더러 대조용) — '안 사라짐' (≥ NEVER_T · inf) 끼리는 같고, 그 밖은 차 ≤ tol."""
    if a is None or b is None:
        return a is None and b is None
    if a >= NEVER_T or b >= NEVER_T:
        return a >= NEVER_T and b >= NEVER_T
    return abs(a - b) <= tol


def _render_consistency(ep01):
    """렌더러 (avi_render.schedule) 와 이 점검기의 개체 시각 (나타남 · 사라짐) 이 같은가 — PIL 이 있는 기계에서만.
    → (None, 까닭) = 미측정 · (True / False, 글)."""
    try:
        import avi_render as R                                       # PIL
    except Exception as ex:                                          # noqa: BLE001
        return None, f"렌더러 시각 대조 = 미측정 ({type(ex).__name__} — 이 기계에 PIL 이 없다 · 렌더하는 기계에서 다시)"
    eps = [demo_ep()]
    if os.path.exists(os.path.join(ep01, "scenes.json")):
        eps.append(T.load(os.path.join(ep01, "scenes.json")))
    bad = n = 0
    for ep in eps:
        tl = T.build(ep)
        mine = {el.id: (el.t_in, el.t_out) for el in schedule(ep, tl, [])}
        for el in R.schedule(ep, tl):
            n += 1
            a = mine.get(el.id)
            if a is None or not _same_t(a[0], el.t_in) or not _same_t(a[1], el.t_out):
                bad += 1
        bad += len(set(mine) - {el.id for el in R.schedule(ep, tl)})          # 점검기에만 있는 개체도 다름
    return bad == 0, f"렌더러 (avi_render.schedule) ↔ 점검기 개체 시각 (나타남 · 사라짐) 같음 — 편 {len(eps)} · 개체 {n} · 다름 {bad}"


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
