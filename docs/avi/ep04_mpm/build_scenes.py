#!/usr/bin/env python3
"""Episode 04 (수영 재설계 MPM · 누름 → 판 올림) builder -> scenes.json (the canonical renderer input).

S4 고침 r5 (2026-12-16 · 대본 조수 · S9b r4c3 바뀐 곳 검수 review/final_flow_review_r4c3.md 의 1저자 12-16 "권고대로해" =
P2-1 s09_l02 + s09a 두 실마리 · P2-2 s12c 를 s12b · s13a 에 합침 · P3-2 s14c 강조색 · P3-4 s03b 표지 점선 테 · P3-5 s15a 질문 그림 ·
범위 밖 s10a · s11a 원판 무리 자리 · P3-1 · P3-3 = 그대로 · 고친 곳 = review/s4_fix_r5_20261216.md).
S4 고침 r4c (2026-12-16 · 대본 조수 · 독립 S4 짧은 재리뷰 review/s4_rereview_r4_20261216.md 반영 · 1저자 12-16 "ㅇㅇ 권고대로" =
Q1 s12_l07 · Q2 s14_l11b (정한 문장 그대로) · Q3 S9b P2-3 = 저자가 받아들임 · 뜻이 같은 P2-C · P3 일곱 · 고친 곳 = 고침 기록 §14).
S4 고침 r4 (2026-12-16 · 대본 조수 · S9b 최종 흐름 검수 review/final_flow_review.md 의 Q1 = 대안 A (P2-2 → P2-1 → P3-01) ·
Q2 = 빈 화면 1 · 3 · 4 · 5 · 6 · 11 화면 시각만 · 1저자 12-16 "권고대로 해" · 고친 곳 = review/s4_fix_r4_20261216.md).
지운 문장은 CUT() 로 번호만 넘긴다 (뒤 문장 번호 · 음성 원장 줄 이름이 그대로).
S4 고침 r2 (2026-12-15 · 대본 조수 · 짧은 재리뷰 review/s4_rereview_r1_20261215.md 반영 · 1저자 대본 승인 전).
그 앞 = S4 고침 r1 (같은 날 · S3 리뷰 review/s3_review_20261215.md 반영).
그 전 판 = S2 초안 (2026-12-09).  뼈대 = 12-08 검토 문서의 계획 (Codex 판 19 장 → 16 장 · 30 초 안 물음 · 표시한 알갱이
책갈피 · 교과서 가운데 줄임 · 결 = 저희 계산) + 12-09 단계 0 몫 나눔 · 길 (ii) 결정 — 장 순서 · 첫 물음 · 끝 답 = 그대로
(1저자 S2b "뼈대 그대로").  숫자마다 출처 = 같은 폴더 sources.md · 고친 곳 = review/s4_fix_r1_20261215.md · review/s4_fix_r2_20261215.md.
문장 번호: 새로 넣은 문장 = 바로 앞 문장 번호 + 'b' (예 s11_l03b) — 다른 문장 번호를 밀지 않는다 (S3 리뷰 표의 번호가 그대로 맞게).

Narration rules (스킬 §4): 귀로 듣는 글 · 문장 ≤ 40 음절 (넘으면 쉼표 자리) · 끝 꼴 세 연속 금지 · 쉼 = 뜻에 따라
(0.35 문장 끝 · 0.55 뜻 바뀜 · 0.9 문단 끝 / 물음 뒤 · 1.5 막 경계 · ± 30 %) · 숫자 · 영어는 `say` 에 읽는 꼴 ·
`say` 안에 기호 없음 · 맺음 = 서술 + 끝맺음 두 문장 (물음으로 끝내지 않음).  화면 숫자는 같은 샷의 `source` 줄과 함께.
우리 계산 화면 (data clip) 은 overlay_clips — 렌더러는 그 자리에 끝 장면 그림 (assets/*_end_crop.png) 을 깔고,
preview_overlay.py 가 렌더 뒤 같은 자리에 실제 움직이는 클립을 얹는다 (자산 = 리포 밖 · prep_assets.py).
Run:  python3 -I build_scenes.py   (writes scenes.json next to this file · PROBLEMS 가 있으면 rc 1)
"""
import json
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))
from korean_text import syllables  # noqa: E402

TITLE = "판을 올린 뒤, 가루에는 무엇이 남을까"
N_SCENES = 16

# ------------------------------------------------------------------ episode model
EP = dict(episode="ep04_mpm",
          title=TITLE,
          subtitle="눌렀다가 떼는 과정을 계산으로 따라가기",
          series="전고체 배터리 연구 노트",
          fps=30, width=1920, height=1080,
          # base_rate 6.8 = Typecast 문정 · 빠르기 1.0 의 잰 말 빠르기 (docs/video_reference/README.md · ep01 v3.4) — 미리보기 길이용
          # breath_db · breath_min_s = 문장 안 숨 줄이기 (avi_audio · ep01 값 −10 dB · 0.18 s · 1저자 12-15 "권고대로 수정해봐" 2)
          voice_model=dict(base_rate=6.8, comma_pause=0.16, lead_in=0.7, caption_lead=0.2, breath_db=-10.0, breath_min_s=0.18),
          caption_max_chars=22,
          # (S4 r4c · 재리뷰 P3-7 ㄷ) script.md 화면 칸의 '(문장 NN부터)' = 줄 이름의 번호라, 지운 번호 (CUT) · 'b' 줄 때문에 내레이션
          # 목록 번호와 어긋났다 → 줄 이름 그대로 ('(s08_l05부터)') · 이 편만 켠다 (도구 기본 = 그대로 · 다른 편 script.md 바이트 같음)
          script_shot_from="line_id",
          end_card_s=5.0,
          thumb=dict(lines=["판을 올린 뒤,", "무엇이 남을까"], highlight="남을까", size=90, y=[308, 440], obj_w=540,
                     obj_h=560, obj_right=16, obj_dy=20),
          overlay_clips=[],
          scenes=[])

_cur = {}


def scene(sid, title):
    sc = dict(id=sid, title=title, lines=[], shots=[])
    EP["scenes"].append(sc)
    _cur["sc"] = sc
    _cur["n"] = 0
    return sc


def L(text, say=None, caps=None, pause=0.4, speed=1.0, emo="차분", emph=(), memo="", hide_after=False, part=None):
    """part = None (새 번호) · 'b' · 'c' (바로 앞 문장 번호 뒤에 넣은 문장 — 번호를 밀지 않는다 · S4 r1)."""
    sc = _cur["sc"]
    if part is None:
        _cur["n"] += 1
    elif part not in ("b", "c"):
        raise SystemExit(f"part {part!r} — 'b' · 'c' 만")
    lid = f"{sc['id']}_l{_cur['n']:02d}" + (part or "")
    d = dict(id=lid, text=text, say=say or text, captions=caps, pause_after=pause, speed=speed,
             emotion=emo, emphasis=list(emph), memo=memo)
    if hide_after:
        d["hide_caption_after"] = True
    sc["lines"].append(d)
    return lid


def CUT():
    """지운 문장 자리 (S4 r4) — 번호만 하나 넘긴다.  뒤 문장 번호를 밀지 않는다 (리뷰 표 · 음성 원장의 줄 이름이 그대로 맞게)."""
    _cur["n"] += 1


def SHOT(sid, frm, elements, pre=0.35):
    sh = dict(id=sid, **{"from": frm}, pre=pre, elements=elements)
    _cur["sc"]["shots"].append(sh)
    return sh


# ------------------------------------------------------------------ element helpers (ep01 꼴)
def circle(id, x, y, r, at, fill="ink", stroke=None, sw=3, label=None, ls=30, lc=None, sub=None, anim="pop", **kw):
    d = dict(id=id, type="circle", x=x, y=y, r=r, at=at, fill=fill, stroke=stroke, sw=sw, anim=anim)
    if label:
        d.update(label=label, label_size=ls)
    if lc:
        d["label_color"] = lc
    if sub:
        d.update(sublabel=sub)
    d.update(kw)
    return d


def text(id, x, y, s, at, size=28, weight="bold", color="ink", align="center", anim="fade", **kw):
    d = dict(id=id, type="text", x=x, y=y, text=s, at=at, size=size, weight=weight, color=color, align=align, anim=anim)
    d.update(kw)
    return d


def chip(id, x, y, s, at, size=28, color="ink", stroke="ink", fill=None, **kw):
    return text(id, x, y, s, at, size=size, color=color, box=dict(stroke=stroke, fill=fill, pad_x=16, pad_y=9, radius=4, sw=2),
                **kw)


def tag(id, x, y, s, at, size=22, **kw):
    """연보라 바탕 표지 (개발 자료 · 2D 상대 비교 …) — 데이터 장면 오른쪽 위 표지와 같은 꼴."""
    return text(id, x, y, s, at, size=size, color="indigo", weight="semibold",
                box=dict(stroke=None, fill="lavfill", pad_x=14, pad_y=8, radius=2, sw=0), **kw)


def number(id, x, y, value, at, unit="", size=84, color="indigo", decimals=0, start=0.0, display=None, **kw):
    d = dict(id=id, type="number", x=x, y=y, value=value, start=start, unit=unit, size=size, color=color,
             decimals=decimals, at=at, anim="count")
    if display:
        d["display"] = display
    d.update(kw)
    return d


def src(id, s, at, y=868, x=960, align="center"):
    return dict(id=id, type="source", x=x, y=y, text=s, at=at, align=align)


def line(id, pts, at, color="ink", sw=3, arrow=None, dash=None, anim="draw", dur=0.6, **kw):
    d = dict(id=id, type="line", points=pts, at=at, color=color, sw=sw, anim=anim, dur=dur)
    if arrow:
        d["arrow"] = arrow
    if dash:
        d["dash"] = dash
    d.update(kw)
    return d


def rect(id, x, y, w, h, at, fill=None, stroke="ink", sw=2.5, radius=0, label=None, ls=28, lc=None, anim="fade", **kw):
    d = dict(id=id, type="rect", x=x, y=y, w=w, h=h, at=at, fill=fill, stroke=stroke, sw=sw, radius=radius, anim=anim)
    if label:
        d.update(label=label, label_size=ls)
    if lc:
        d["label_color"] = lc
    d.update(kw)
    return d


def bar(id, x, base, w, h, at, fill="indigo", **kw):
    """아래에서 자라는 막대 (base = 바닥 y)."""
    return rect(id, x, base - h / 2, w, h, at, fill=fill, stroke=None, anim="grow", grow_dir="y", dur=0.8, **kw)


def dots(id, pts, at, fill="indigo", stagger=0.03, anim="pop", **kw):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    d = dict(id=id, type="dots", points=[[round(p[0], 1), round(p[1], 1), p[2]] for p in pts], at=at, fill=fill,
             stagger=stagger, anim=anim, x=round(sum(xs) / len(xs), 1), y=round(sum(ys) / len(ys), 1))
    d.update(kw)
    return d


def keep(id, **kw):
    d = dict(id=id, keep=True)
    d.update(kw)
    return d


def area(id, pts, at, fill="lavfill", **kw):
    d = dict(id=id, type="area", points=[[round(a, 1), round(b, 1)] for a, b in pts], at=at, fill=fill)
    d.update(kw)
    return d


def image(id, path, x, y, at, scale=1.0, anim="fade", dur=0.4, **kw):
    d = dict(id=id, type="image", path=path, x=x, y=y, at=at, img_scale=scale, anim=anim, dur=dur)
    d.update(kw)
    return d


AM_FILL = "#DED6CF"     # 단단한 활물질 = 회색 원 (데이터 장면과 같은 색 말)


def am(id, x, y, r, at, **kw):
    return circle(id, x, y, r, at, fill=AM_FILL, stroke="grey", sw=2.5, **kw)


def head(id, s, at, y=172):
    """장면 머리 글 (명사구 · 작은 회색)."""
    return text(id, 960, y, s, at, size=28, color="grey", weight="semibold")


def ellipse_pts(cx, cy, rx, ry, n=48):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]


def scatter(n, box, r, seed, avoid=(), mind=2.3):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    pts = []
    tries = 0
    while len(pts) < n and tries < 30000:
        tries += 1
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if any(math.hypot(x - a, y - b) < mind * r for a, b, _ in pts):
            continue
        if any(math.hypot(x - a, y - b) < R + r + 6 for a, b, R in avoid):
            continue
        pts.append((x, y, r))
    return pts


def clip(cid, src_path, at, dest, shot, crop=None, scale=1.0, speed=1.0):
    """우리 계산 영상 (리포 밖 자산) — preview_overlay.py 가 렌더 뒤 이 자리에 얹는다.
    crop = 원본에서 잘라 낼 [x, y, w, h] (없으면 전체) · dest = 캔버스 왼쪽 위 [x, y] · scale = 잘라 낸 것의 배율."""
    EP["overlay_clips"].append(dict(id=cid, src=src_path, at=at, dest=list(dest), crop=list(crop) if crop else None,
                                    scale=scale, speed=speed, shot=shot))


# 데이터 장면 (1920×1080 · 종이 결 = avi_style seed 7) 의 내용 상자 — 가장자리 띠 (좌우 10 % · 위 8 %) 와 자막 띠 (y ≥ 933) 밖
CROP = [196, 90, 1528, 840]
CROP_CX, CROP_CY = CROP[0] + CROP[2] / 2, CROP[1] + CROP[3] / 2

# ============================================================================
# S01  기 — 판을 올리면 얼마나 돌아올까 (갈고리 · 물음은 30 초 안)
# ============================================================================
scene("s01", "누르고 놓으면 — 얼마나 돌아올까")
a1 = L("전고체 배터리 양극은, 가루를 아주 세게 눌러서 만듭니다.",
       caps=["전고체 배터리 양극은", "가루를 아주 세게 눌러서 만듭니다"], pause=0.4, emph=["세게"],
       memo="첫 문장 · 또박또박")
a2 = L("판을 올리면, 가루는 조금 되돌아오고요.",
       caps=["판을 올리면", "가루는 조금 되돌아오고요"], pause=0.35, speed=1.03, emph=["되돌아오고요"])
a3 = L("2026년의 한 연구가, 그 양을 쟀습니다.",
       say="이천이십육 년의 한 연구가, 그 양을 쟀습니다.",
       caps=["2026년의 한 연구가", "그 양을 쟀습니다"], pause=0.35, speed=1.02)
a4 = L("300 MPa로 누른 고체전해질 펠릿은, 두께가 약 1.6 % 되돌아왔고요.",
       say="삼백 메가파스칼로 누른 고체전해질 펠릿은, 두께가 약 일 점 육 퍼센트 되돌아왔고요.",
       caps=["300 MPa로 누른", "고체전해질 펠릿은", "두께가 약 1.6 % 되돌아왔고요"], pause=0.35, speed=0.92,
       emo="강조", emph=["일 점 육"], memo="숫자 천천히")
a5 = L("단단한 활물질 펠릿은 약 7.9 %였습니다.",
       say="단단한 활물질 펠릿은 약 칠 점 구 퍼센트였습니다.",
       caps=["단단한 활물질 펠릿은", "약 7.9 %였습니다"], pause=0.5, speed=0.92, emo="강조", emph=["칠 점 구"])
a6 = L("저자들은, 고체전해질이 눌린 만큼은 대부분 남는다고 봤어요.",
       caps=["저자들은", "고체전해질이 눌린 만큼은", "대부분 남는다고 봤어요"], pause=0.55, emph=["대부분"])
a7 = L("그럼 판을 올린 뒤, 가루에 남은 건 무엇일까요?",
       caps=["그럼 판을 올린 뒤", "가루에 남은 건 무엇일까요?"], pause=0.6, speed=0.97, emo="궁금", emph=["무엇일까요"],
       memo="이 편의 물음 · 끝 올림")
a8 = L("알갱이의 자리가 바뀐 걸까요, 모양이 바뀐 걸까요?",
       caps=["알갱이의 자리가 바뀐 걸까요", "모양이 바뀐 걸까요?"], pause=0.9, speed=0.97, emo="궁금",
       emph=["자리", "모양"], memo="두 물음을 대비")
a9 = L("오늘은 이 질문을, 실험 문헌과 저희 계산으로 따라가 보겠습니다.",
       caps=["오늘은 이 질문을", "실험 문헌과 저희 계산으로", "따라가 보겠습니다"], pause=1.5,
       emph=["저희 계산"], memo="막 경계")

_am_pos = [(780, 640, 40), (905, 690, 36), (1030, 610, 42), (1150, 676, 36), (868, 500, 34), (1105, 470, 36)]
_se_pts = scatter(46, (712, 392, 1208, 736), 11, seed=4, avoid=_am_pos)


def _squash(y, base=748.0, k=0.70):
    return base - (base - y) * k


SHOT("s01a", a1, [
    head("s01_head", "가루를 눌러 펠릿으로", "shot+0.05"),      # 첫 장면부터 그림 (빈 화면 0 · S2b 프레임 점검)
    rect("s01_pbot", 960, 760, 560, 24, "shot+0.1", fill="ink", stroke=None),
    rect("s01_ptop", 960, 352, 560, 24, "shot+0.1", fill="ink", stroke=None,
         moves=[dict(at=a1 + "~세게", dur=1.3, y=487), dict(at=a2 + "~올리면", dur=0.9, y=410)]),
    *[am(f"s01_am{i}", x, y, r, f"shot+{0.15 + 0.05 * i:.2f}",
         moves=[dict(at=a1 + "~세게", dur=1.3, y=_squash(y))]) for i, (x, y, r) in enumerate(_am_pos)],
    dots("s01_se", _se_pts, "shot+0.2", stagger=0.012, to=[[x, _squash(y)] for x, y, _ in _se_pts],
         move_dots_at=a1 + "~세게", move_dur=1.3, move_stagger=0.004),
    text("s01_l_am", 1290, 600, "활물질 (단단함)", a1 + "+1.2", size=26, color="grey", align="left"),
    text("s01_l_se", 1290, 650, "고체전해질 (무름)", a1 + "+1.4", size=26, color="indigo", align="left"),
    line("s01_back", [(1250, 520), (1250, 470)], a2 + "~조금", color="indigo", sw=4, arrow="end", dur=0.4),
    text("s01_back_t", 1290, 494, "조금 되돌아옴", a2 + "~조금", size=26, color="indigo", align="left"),
], pre=0.6)

_BASE = 780
_H79 = 360.0
SHOT("s01b", a3, [
    # (S4 r4b · 1저자 12-16 Q3 "흐린 펠릿 이어 두기") 앞 샷의 펠릿 그림 (판 둘 · 알갱이) 을 흐리게 이어 두었다가 첫 막대 ("일 점") 에서
    # 내보냄 — l03 "그 양을" 이 가리키는 그림 · 빈 화면 1 (가운데 띠가 첫 숫자까지 비던 곳).  이름 · 글 · 값 = 그대로 (흐림 = 상태 바뀜)
    *[keep(k, state="dim", out=a4 + "~일 점")
      for k in ("s01_pbot", "s01_ptop", *[f"s01_am{i}" for i in range(len(_am_pos))], "s01_se")],
    head("s01_head2", "300 MPa로 누른 뒤 놓았을 때 되돌아온 두께", a3 + "+0.1"),
    line("s01_axis", [(620, _BASE), (1300, _BASE)], a3 + "+0.3", color="ink", sw=3, dur=0.5),
    bar("s01_bar_se", 800, _BASE, 150, _H79 * 1.6 / 7.9, a4 + "~일 점"),
    bar("s01_bar_am", 1120, _BASE, 150, _H79, a5 + "~칠 점", fill="inkdim"),
    number("s01_n_se", 800, _BASE - _H79 * 1.6 / 7.9 - 34, 1.6, a4 + "~일 점", unit="%", decimals=1, size=72),
    number("s01_n_am", 1120, _BASE - _H79 - 34, 7.9, a5 + "~칠 점", unit="%", decimals=1, size=72, color="ink"),
    # 두 칸 이름 = 그 막대와 함께 (S4 r4c · 재리뷰 P2-C · 화면 시각만) — r4 가 첫 숫자 앞으로 당긴 이름이 r4b 의 흐린 펠릿
    # (활물질 + 고체전해질이 섞인 그림) 바로 아래 5–6 s 붙어 '섞인 펠릿을 쟀다' 로 읽혔다 → 고체전해질 이름 = 흐린 펠릿이 나가는
    # "일 점" (첫 막대) · 활물질 이름 = l05 "활물질".  흐린 펠릿은 그대로 (r4b 결정).
    text("s01_t_se", 800, _BASE + 36, "고체전해질 펠릿", a4 + "~일 점", size=26),
    text("s01_t_am", 1120, _BASE + 36, "활물질 펠릿 (NMC622)", a5 + "~활물질", size=26),
    chip("s01_most", 800, 560, "대부분 남는다", a6 + "~대부분", size=28, color="indigo", stroke="indigo"),
    # (S4 r6 · S9c #7 = Codex EP04-301 · 1저자 12-16 Q2 · 화면만) '놓았다' 가 완전히 뺀 것 (압력 0) 으로 읽힐 수 있었다 →
    # 카드 §3-2 · p.32832 의 최소압 110 kPa (위 피스톤 무게 + 대기압) 를 그대로
    src("s01_src", "Miß 외 · ACS Appl. Mater. Interfaces 18 (2026) · 표 S2 두께로 계산 · 단일상 펠릿 · 다이 안 · "
        "단계마다 110 kPa까지 낮춘 뒤 다시 누름 · 활물질 값은 위 끝일 수 있음", a3 + "+0.4"),
], pre=0.4)

SHOT("s01c", a7, [
    head("s01_head3", "판을 올린 뒤 남는 것", a7 + "+0.1"),
    circle("s01_q", 960, 470, 56, a7 + "~무엇일까요", fill=None, stroke="ink", sw=2.5, dash=[9, 7], label="?", ls=48, lc="ink"),
    circle("s01_o1", 560, 470, 58, a8 + "~자리", fill=None, stroke="grey", sw=2.5, dash=[8, 6]),
    circle("s01_m1", 660, 520, 58, a8 + "~자리", fill="indigo", stroke=None),
    line("s01_ar1", [(588, 488), (628, 506)], a8 + "~자리", color="ink", sw=3, arrow="end", dur=0.4),
    text("s01_t1", 610, 640, "자리가 바뀜?", a8 + "~자리", size=32),
    circle("s01_o2", 1320, 470, 58, a8 + "~모양", fill=None, stroke="grey", sw=2.5, dash=[8, 6]),
    area("s01_m2", ellipse_pts(1320, 496, 82, 34), a8 + "~모양", fill="indigo"),
    text("s01_t2", 1320, 640, "모양이 바뀜?", a8 + "~모양", size=32),
    chip("s01_c1", 800, 760, "실험 문헌", a9 + "~실험", size=28),
    chip("s01_c2", 1120, 760, "저희 계산", a9 + "~저희", size=28, color="indigo", stroke="indigo"),
])

# ============================================================================
# S02  기 — 알갱이 하나에 표시하기 (책갈피)
# ============================================================================
scene("s02", "알갱이 하나에 표시하기")
b1 = L("알갱이 하나에, 중심과 테두리를 표시해 둘게요.",
       caps=["알갱이 하나에", "중심과 테두리를 표시해 둘게요"], pause=0.4, emph=["표시"])
b2 = L("누르면, 이 알갱이에는 두 가지 일이 생길 수 있습니다.",
       caps=["누르면 이 알갱이에는", "두 가지 일이 생길 수 있습니다"], pause=0.35)
b3 = L("이웃 사이로 밀려서 자리를 옮기거나, 눌려서 납작해지는 거예요.",
       caps=["이웃 사이로 밀려서 자리를 옮기거나", "눌려서 납작해지는 거예요"], pause=0.5, emph=["자리", "납작"])
b4 = L("판을 올린 뒤 무엇이 남는지는, 두 몫을 따로 봐야 알 수 있습니다.",
       caps=["판을 올린 뒤 무엇이 남는지는", "두 몫을 따로 봐야 알 수 있습니다"], pause=0.45, emph=["따로"])
b5 = L("이 표시는, 마지막에 다시 꺼내 보겠습니다.",
       caps=["이 표시는", "마지막에 다시 꺼내 보겠습니다"], pause=1.0, emph=["마지막"])

_bed_am = [(760, 420, 52), (980, 380, 50), (1180, 450, 54), (840, 640, 54), (1110, 660, 52)]
_bed_se = scatter(15, (700, 330, 1240, 720), 19, seed=11, avoid=_bed_am + [(960, 520, 40)], mind=2.4)
SHOT("s02a", b1, [
    head("s02_head", "표시한 알갱이 하나", b1 + "+0.1"),
    *[am(f"s02_am{i}", x, y, r, b1 + f"+{0.2 + 0.05 * i:.2f}") for i, (x, y, r) in enumerate(_bed_am)],
    dots("s02_se", _bed_se, b1 + "+0.3", stagger=0.02),
    circle("s02_mark", 960, 520, 36, b1 + "~중심과", fill="indigo", stroke=None),
    circle("s02_mark_c", 960, 520, 6, b1 + "~중심과+0.2", fill="white", stroke=None),
    circle("s02_mark_ring", 960, 520, 46, b1 + "~테두리를", fill=None, stroke="ink", sw=2.5, dash=[8, 6]),
    text("s02_mark_t", 960, 600, "중심 · 테두리", b1 + "~테두리를", size=24, color="grey", weight="semibold"),
])
SHOT("s02b", b2, [
    head("s02_head2", "누르면 생기는 두 가지", b2 + "+0.1"),
    # 두 자리 (점선 = 누르기 전 알갱이) = "두 가지" 에 · 옮김 · 납작은 그 낱말에 (S4 r4 · S9b 빈 화면 3 · 화면 시각만)
    circle("s02_o1", 590, 470, 52, b2 + "~두 가지", fill=None, stroke="grey", sw=2.5, dash=[8, 6]),
    circle("s02_p1", 690, 520, 52, b3 + "~자리를", fill="indigo", stroke=None),
    circle("s02_p1c", 690, 520, 6, b3 + "~자리를", fill="white", stroke=None),
    line("s02_ar1", [(612, 486), (654, 506)], b3 + "~자리를", color="ink", sw=3, arrow="end", dur=0.4),
    text("s02_t1", 640, 650, "자리를 옮김", b3 + "~자리를", size=32),
    circle("s02_o2", 1300, 470, 52, b2 + "~두 가지+0.2", fill=None, stroke="grey", sw=2.5, dash=[8, 6]),
    area("s02_p2", ellipse_pts(1300, 494, 74, 32), b3 + "~납작해지는", fill="indigo"),
    circle("s02_p2c", 1300, 494, 6, b3 + "~납작해지는", fill="white", stroke=None),
    text("s02_t2", 1300, 650, "납작해짐", b3 + "~납작해지는", size=32),
    chip("s02_two", 960, 770, "남는 것 = 자리 몫 + 모양 몫 ?", b4 + "~두 몫", size=28, color="indigo", stroke="indigo"),
])
SHOT("s02c", b5, [
    keep("s02_o1", state="dim"), keep("s02_p1", state="dim"), keep("s02_p1c", state="dim"), keep("s02_t1", state="dim"),
    keep("s02_o2", state="dim"), keep("s02_p2", state="dim"), keep("s02_p2c", state="dim"), keep("s02_t2", state="dim"),
    chip("s02_later", 960, 770, "마지막 장면에서 다시", b5 + "~마지막", size=28),
])

# ============================================================================
# S03  승 — 무엇을 쟀는지부터 (누른 채 · 놓은 뒤)
# ============================================================================
scene("s03", "무엇을 언제 쟀나 — 누른 채 · 놓은 뒤")
c1 = L("먼저, 실험 숫자를 읽는 법부터 짚고 갈게요.",
       caps=["먼저", "실험 숫자를 읽는 법부터 짚고 갈게요"], pause=0.4, speed=1.03)
c2 = L("같은 가루라도, 누른 채로 재는지 판을 놓은 뒤에 재는지에 따라 값이 다르거든요.",
       caps=["같은 가루라도", "누른 채로 재는지", "판을 놓은 뒤에 재는지에 따라", "값이 다르거든요"], pause=0.5,
       emph=["누른 채로", "놓은 뒤에"])
c3 = L("2020년의 한 연구는, 판을 놓은 뒤의 펠릿을 쟀습니다.",
       say="이천이십 년의 한 연구는, 판을 놓은 뒤의 펠릿을 쟀습니다.",
       caps=["2020년의 한 연구는", "판을 놓은 뒤의 펠릿을 쟀습니다"], pause=0.35)
c4 = L("50 MPa로 만든 펠릿은, 상대밀도가 68.3 %였고요.",
       say="오십 메가파스칼로 만든 펠릿은, 상대밀도가 육십팔 점 삼 퍼센트였고요.",
       caps=["50 MPa로 만든 펠릿은", "상대밀도가 68.3 %였고요"], pause=0.35, speed=0.92, emo="강조", emph=["육십팔 점 삼"])
c5 = L("250 MPa로 만들면, 75.4 %까지 올라갔습니다.",
       say="이백오십 메가파스칼로 만들면, 칠십오 점 사 퍼센트까지 올라갔습니다.",
       caps=["250 MPa로 만들면", "75.4 %까지 올라갔습니다"], pause=0.5, speed=0.92, emo="강조", emph=["칠십오 점 사"])
c6 = L("이 논문의 밀도는 놓은 뒤 값뿐이라, 누르는 동안 얼마나 더 빽빽했는지는 알 수 없어요.",
       caps=["이 논문의 밀도는 놓은 뒤 값뿐이라", "누르는 동안 얼마나 더 빽빽했는지는", "알 수 없어요"], pause=0.5,
       emph=["놓은 뒤"])
c7 = L("훨씬 높은 압력으로 사방에서 누른 뒤, 압력을 낮춰 본 실험도 있는데요.",
       caps=["훨씬 높은 압력으로 사방에서 누른 뒤", "압력을 낮춰 본 실험도 있는데요"], pause=0.35, speed=1.02)
c8 = L("결정 속 탄성 변형은 되돌아갔지만, 결함으로 보이는 흔적은 대부분 남았습니다.",
       caps=["결정 속 탄성 변형은 되돌아갔지만", "결함으로 보이는 흔적은", "대부분 남았습니다"], pause=0.55,
       emph=["남았습니다"])
c9 = L("그래서 무엇을 언제 쟀는지부터, 맞춰 놓고 비교해야 합니다.",
       caps=["그래서 무엇을 언제 쟀는지부터", "맞춰 놓고 비교해야 합니다"], pause=0.95, emph=["언제"])


def _press_icon(pfx, cx, at, lifted=False):
    top_y = 446 if not lifted else 396
    return [rect(f"{pfx}_bot", cx, 600, 300, 18, at, fill="ink", stroke=None),
            rect(f"{pfx}_bed", cx, 548, 260, 86, at, fill="lavfill", stroke=None),
            rect(f"{pfx}_top", cx, top_y + 50, 300, 18, at, fill="ink", stroke=None)]


SHOT("s03a", c1, [
    head("s03_head", "같은 가루, 언제 잴까", c1 + "+0.1"),
    # 두 그림 = 샷 첫머리 · 이름 · 화살표는 그 낱말에 (S4 r4 · S9b 빈 화면 4 · 화면 시각만)
    *_press_icon("s03_i1", 640, c1 + "+0.3"),
    text("s03_t1", 640, 680, "누르는 동안 (가압 중)", c2 + "~누른", size=30),
    *_press_icon("s03_i2", 1280, c1 + "+0.5", lifted=True),
    line("s03_up", [(1460, 470), (1460, 420)], c2 + "~놓은", color="indigo", sw=4, arrow="end", dur=0.4),
    text("s03_t2", 1280, 680, "판을 놓은 뒤", c2 + "~놓은", size=30, color="indigo"),
], pre=0.4)
_DB = 790
SHOT("s03b", c3, [
    head("s03_head2", "놓은 뒤에 잰 펠릿의 상대밀도", c3 + "+0.1"),
    line("s03_axis", [(660, _DB), (1260, _DB)], c3 + "+0.3", sw=3, dur=0.5),
    bar("s03_b1", 820, _DB, 150, 4.6 * 68.3, c4 + "~육십팔", fill="inkdim"),
    bar("s03_b2", 1100, _DB, 150, 4.6 * 75.4, c5 + "~칠십오"),
    number("s03_n1", 820, _DB - 4.6 * 68.3 - 30, 68.3, c4 + "~육십팔", unit="%", decimals=1, size=64, color="ink"),
    number("s03_n2", 1100, _DB - 4.6 * 75.4 - 30, 75.4, c5 + "~칠십오", unit="%", decimals=1, size=64),
    # 두 칸 이름 = 첫 숫자 전 (첫째 = 샷 첫머리 · 둘째 = "펠릿을" — 같은 그림 5 s 넘지 않게 나눔) · 표지 "압력을 뺀 뒤의 값" =
    # l03 "판을 놓은 뒤의" 에 ('무엇을 언제 쟀나' 를 l03 에서 잇기 · 옛 자리 l06 "놓은") · 숫자 막대만 그 낱말에
    # (S4 r4 · S9b 빈 화면 5 · 화면 시각만 · 대가 = l06 동안 새 개체 없음 → 같은 그림 표지 하나)
    text("s03_l1", 820, _DB + 34, "50 MPa로 만든 펠릿", c3 + "+0.4", size=24),
    text("s03_l2", 1100, _DB + 34, "250 MPa로 만든 펠릿", c3 + "~펠릿을", size=24),
    tag("s03_tag", 1440, 300, "압력을 뺀 뒤의 값", c3 + "~놓은", size=24),
    # (S4 r5 · S9b r4c3 P3-4 · 화면만) 장 요점 문장 l06 "놓은 뒤 값뿐이라" 동안 화면이 그대로였다 → 그 표지에 점선 테 한 번
    # (표지 상자 = 글 폭 163 + 28 · 높이 46 → 테 211 × 58 · s13_tagbox 와 같은 꼴 · 표지 글 · 자리 그대로)
    rect("s03_taghl", 1440, 300, 211, 58, c6 + "~놓은", fill=None, stroke="indigo", sw=3, dash=[10, 7]),
    src("s03_src", "Doux 외 · J. Mater. Chem. A 8 (2020) 5049 · 그림 3a · 순수 Li6PS5Cl 펠릿 · 성형압을 뺀 뒤 · "
        "진밀도 분모 미인쇄", c3 + "+0.4"),
])
_lat = [(820 + 60 * i, 420 + 60 * j, 9) for j in range(3) for i in range(3)]
_lat_sq = [(820 + 60 * i * 1.06 - 10, 440 + 60 * j * 0.86, 9) for j in range(3) for i in range(3)]
SHOT("s03c", c7, [
    head("s03_head3", "압력을 낮췄을 때 — 돌아오는 것 · 남는 것", c7 + "+0.1"),
    dots("s03_lat", _lat_sq, c7 + "+0.3", fill="ink", stagger=0.02, to=[[x, y] for x, y, _ in _lat],
         move_dots_at=c8 + "~탄성", move_dur=0.9, move_stagger=0.01),
    text("s03_lt", 880, 640, "결정 속 탄성 변형", c8 + "~탄성", size=28),
    chip("s03_lc", 880, 700, "되돌아감", c8 + "~되돌아갔지만", size=26),
    circle("s03_def", 1180, 480, 46, c8 + "~결함으로", fill=None, stroke="indigo", sw=4, dash=[8, 6]),
    text("s03_dt", 1180, 640, "결함으로 보이는 흔적", c8 + "~결함으로", size=28, color="indigo"),
    chip("s03_dc", 1180, 700, "대부분 남음", c8 + "~남았습니다", size=26, color="indigo", stroke="indigo"),
    chip("s03_when", 960, 790, "비교 전에 — 무엇을, 언제 쟀나", c9 + "~언제", size=28),
    src("s03_src2", "Thompson 외 · Adv. Funct. Mater. 36 (2026) e75195 · 그림 5 · 순수 Li6PS5Cl · 사방에서 누름 (준등방 · "
        "일축 다이 아님) · 약 3.8 GPa에서 약 1.1 GPa까지 감압 (0 아님)", c7 + "+0.3"),
])

# ============================================================================
# S04  승 — 구슬 계산 (DEM) 이 보는 것 · 못 보는 것
# ============================================================================
scene("s04", "구슬 계산이 보는 것 · 못 보는 것")
d1 = L("이런 가루를 계산으로 따라가는 흔한 방법은, 알갱이를 단단한 구슬로 보는 거예요.",
       caps=["이런 가루를 계산으로 따라가는", "흔한 방법은", "알갱이를 단단한 구슬로 보는 거예요"], pause=0.4)
d2 = L("이산요소법, 줄여서 DEM이라고 부릅니다.",
       say="이산요소법, 줄여서 디이엠이라고 부릅니다.",
       caps=["이산요소법", "줄여서 DEM이라고 부릅니다"], pause=0.4, speed=0.95, emph=["이산요소법"])
d3 = L("구슬 두 개가 겹친 깊이만큼, 서로 밀어내는 힘을 계산하고요.",
       caps=["구슬 두 개가 겹친 깊이만큼", "서로 밀어내는 힘을 계산하고요"], pause=0.35, emph=["겹친 깊이"])
d4 = L("가장 깊이 눌렸던 정도를 기억해서, 판을 올릴 때 덜 되돌아오게도 합니다.",
       caps=["가장 깊이 눌렸던 정도를 기억해서", "판을 올릴 때 덜 되돌아오게도 합니다"], pause=0.5)
d5 = L("그런데 구슬은 찌그러지지 않아서, 납작해진 모양을 담아 둘 곳이 없어요.",
       caps=["그런데 구슬은 찌그러지지 않아서", "납작해진 모양을 담아 둘 곳이 없어요"], pause=0.45,
       emph=["찌그러지지"])
d6 = L("그래서 이렇게 계산한 전극을 잘라 보면, 단면에 동그라미가 그대로 남습니다.",
       caps=["그래서 이렇게 계산한 전극을", "잘라 보면", "단면에 동그라미가 그대로 남습니다"], pause=0.55,
       emph=["동그라미"])
d7 = L("변형이 20 %를 넘으면, 접촉을 점으로 볼 수 없다는 지적도 있고요.",
       say="변형이 이십 퍼센트를 넘으면, 접촉을 점으로 볼 수 없다는 지적도 있고요.",
       caps=["변형이 20 %를 넘으면", "접촉을 점으로 볼 수 없다는", "지적도 있고요"], pause=0.35, speed=0.95)
d8 = L("찌그러지는 입자로 푼 3차원 계산과 견주면, 구슬 계산은 압력이 높아질수록 벗어났습니다.",
       say="찌그러지는 입자로 푼 삼차원 계산과 견주면, 구슬 계산은 압력이 높아질수록 벗어났습니다.",
       caps=["찌그러지는 입자로 푼 3차원 계산과", "견주면 구슬 계산은", "압력이 높아질수록 벗어났습니다"], pause=0.95)

_GX0, _GY0 = 1180, 700     # 힘–겹침 그래프 원점
SHOT("s04a", d1, [
    head("s04_head", "구슬 계산 (이산요소법 · DEM)", d2 + "~이산요소법"),     # 머리 글은 이름이 나올 때 (첫 화면 = 구슬 · 빈 화면 0 · 정지 5 s 안)
    am("s04_b1", 700, 470, 120, "shot+0.3"),
    am("s04_b2", 910, 470, 120, "shot+0.45"),
    text("s04_bt", 805, 690, "단단한 구슬", d1 + "~단단한", size=24, color="grey", weight="semibold"),
    area("s04_ov", [(790, 400), (820, 470), (790, 540), (820, 470)], d3 + "~겹친", fill="indigo"),
    line("s04_ovl", [(790, 470), (820, 470)], d3 + "~겹친", color="indigo", sw=10, dur=0.3),
    text("s04_ovt", 805, 640, "겹친 깊이", d3 + "~겹친", size=26, color="indigo"),
    line("s04_ax", [(_GX0, _GY0), (_GX0 + 440, _GY0)], d3 + "~서로", sw=3, dur=0.4),
    line("s04_ay", [(_GX0, _GY0), (_GX0, _GY0 - 330)], d3 + "~서로", sw=3, dur=0.4),
    text("s04_axt", _GX0 + 220, _GY0 + 36, "겹친 깊이", d3 + "~서로", size=24, color="grey"),
    text("s04_ayt", _GX0 - 20, _GY0 - 350, "미는 힘", d3 + "~서로", size=24, color="grey", align="left"),
    line("s04_load", [(_GX0, _GY0), (_GX0 + 340, _GY0 - 280)], d3 + "~힘을", color="ink", sw=4, dur=0.8),
    line("s04_unl", [(_GX0 + 340, _GY0 - 280), (_GX0 + 250, _GY0)], d4 + "~판을", color="indigo", sw=4, dur=0.8),
    line("s04_max", [(_GX0 + 340, _GY0 - 280), (_GX0 + 340, _GY0)], d4 + "~기억해서", color="grey", sw=2, dash=[8, 6], dur=0.5),
    text("s04_maxt", _GX0 + 320, _GY0 - 312, "가장 깊이 눌렸던 정도", d4 + "~기억해서", size=24, color="grey"),
    src("s04_src0", "이력 접촉 (누를 때와 뗄 때의 기울기가 다름): Walton · Mech. Mater. 16 (1993) 239 · p.240 · 그래프는 개념 그림",
        d4 + "~가장"),
], pre=0.4)
_cut_c = scatter(30, (720, 330, 1200, 720), 30, seed=21, mind=2.15)
SHOT("s04b", d5, [
    head("s04_head2", "구슬로 계산한 전극의 단면 (개념 그림)", d5 + "+0.1"),
    rect("s04_bed", 960, 525, 520, 420, d5 + "+0.2", fill=None, stroke="grey", sw=2),
    dots("s04_cut", _cut_c, d5 + "+0.3", fill=AM_FILL, stroke="grey", sw=2, stagger=0.015),
    line("s04_cutl", [(680, 525), (1240, 525)], d6 + "~잘라", color="indigo", sw=3, dash=[12, 8], dur=0.6),
    chip("s04_round", 960, 790, "단면 = 동그라미 그대로", d6 + "~동그라미", size=30, color="indigo", stroke="indigo"),
    text("s04_why", 1440, 420, "구슬은\n찌그러지지 않는다", d5 + "~찌그러지지", size=28, color="ink", line_gap=1.4),
])
SHOT("s04c", d7, [
    head("s04_head3", "점 접촉 구슬의 한계 — 문헌", d7 + "+0.1"),
    number("s04_n20", 660, 520, 20, d7 + "~이십", unit="%", size=90, color="indigo"),
    text("s04_t20", 660, 600, "변형이 넘으면\n점 접촉으로 못 봄", d7 + "~접촉을", size=28, line_gap=1.35),
    text("s04_t3d", 1260, 470, "3차원 · 찌그러지는 입자 계산과 비교", d8 + "~찌그러지는", size=28),
    line("s04_gax", [(1060, 690), (1470, 690)], d8 + "~견주면", color="grey", sw=2, dur=0.4),       # 개념 그래프 축 (왼쪽 · 아래만)
    line("s04_gay", [(1060, 690), (1060, 505)], d8 + "~견주면", color="grey", sw=2, dur=0.4),
    text("s04_gaxt", 1478, 690, "압력 →", d8 + "~견주면", size=22, color="grey", align="left"),
    text("s04_gayt", 1046, 520, "채움 ↑", d8 + "~견주면", size=22, color="grey", align="right"),
    line("s04_ref", [(1080, 680), (1440, 540)], d8 + "~견주면", color="ink", sw=4, dur=0.8),
    line("s04_dem", [(1080, 680), (1300, 600), (1440, 520)], d8 + "~구슬", color="indigo", sw=4, dash=[10, 7], dur=0.8),
    text("s04_dl", 1460, 500, "구슬", d8 + "~구슬", size=24, color="indigo", align="left"),
    text("s04_rl", 1460, 560, "찌그러지는 입자", d8 + "~구슬", size=24, color="ink", align="left"),
    text("s04_hp", 1260, 720, "압력이 높아질수록 벌어짐", d8 + "~높아질수록", size=26, color="grey"),
    src("s04_src1", "Nguyen 외 · EPJ Web Conf. 140 (2017) 05013 · p.3 · 2D 원판 · 일반 무른 입자", d7 + "+0.3", y=852),
    src("s04_src2", "Cárdenas-Barrantes 외 · Soft Matter 18 (2022) 312 · 그림 3a · 3D 탄성 구 · 선은 개념 그림",
        d8 + "+0.1", y=886),
])

# ============================================================================
# S05  승 — 모양을 들고 다니는 계산 (물질점법 · MPM)
# ============================================================================
scene("s05", "모양을 들고 다니는 계산 — 물질점법")
e1 = L("그래서 모양을 직접 들고 다니는 계산이 필요합니다.",
       caps=["그래서 모양을 직접 들고 다니는", "계산이 필요합니다"], pause=0.4, emph=["모양"])
e2 = L("물질점법, 줄여서 MPM은, 알갱이 하나를 작은 점 여러 개로 나눠요.",
       say="물질점법, 줄여서 엠피엠은, 알갱이 하나를 작은 점 여러 개로 나눠요.",
       caps=["물질점법, 줄여서 MPM은", "알갱이 하나를", "작은 점 여러 개로 나눠요"], pause=0.4, speed=0.95,
       emph=["작은 점"])
e3 = L("점마다 무게와 속도, 그리고 얼마나 찌그러졌는지를 들고 다닙니다.",
       caps=["점마다 무게와 속도", "그리고 얼마나 찌그러졌는지를", "들고 다닙니다"], pause=0.45, emph=["찌그러졌는지"])
e4 = L("한 걸음마다, 점들이 계산용 바둑판에 힘을 모았다가 새 속도를 받아 오고요.",
       caps=["한 걸음마다", "점들이 계산용 바둑판에 힘을 모았다가", "새 속도를 받아 오고요"], pause=0.35)
e5 = L("바둑판은 걸음마다 비우고, 기록은 점이 계속 들고 가는 셈입니다.",
       caps=["바둑판은 걸음마다 비우고", "기록은 점이 계속 들고 가는 셈입니다"], pause=0.5)
e6 = L("이 방법의 출발점으로 꼽히는 1994년 연구도, 소성 같은 이력은 점에 실어 둔다고 적었어요.",
       say="이 방법의 출발점으로 꼽히는 천구백구십사 년 연구도, 소성 같은 이력은 점에 실어 둔다고 적었어요.",
       caps=["이 방법의 출발점으로 꼽히는", "1994년 연구도", "소성 같은 이력은", "점에 실어 둔다고 적었어요"], pause=0.45)
e7 = L("그래서 판을 올린 뒤에도, 기록이 점에 남습니다.",
       caps=["그래서 판을 올린 뒤에도", "기록이 점에 남습니다"], pause=0.95, emph=["남습니다"])

_mpm_pts = [(1240 + dx, 470 + dy, 6) for dx in range(-90, 91, 30) for dy in range(-90, 91, 30)
            if dx * dx + dy * dy <= 96 * 96]
SHOT("s05a", e1, [
    head("s05_head", "알갱이 하나를 보는 두 방법", e1 + "+0.1"),
    am("s05_dem", 680, 470, 115, e1 + "+0.3"),
    circle("s05_dem_c", 680, 470, 9, e1 + "+0.5", fill="ink", stroke=None),
    text("s05_dem_t", 680, 640, "구슬 계산 — 점 하나", e1 + "+0.5", size=28),
    circle("s05_mpm", 1240, 470, 115, e2 + "~물질점법", fill="lavfill", stroke="indigo", sw=3),
    dots("s05_mpm_p", _mpm_pts, e2 + "~작은", fill="indigo", stagger=0.012),
    text("s05_mpm_t", 1240, 640, "물질점법 — 작은 점 여러 개", e2 + "~작은", size=28, color="indigo"),
    chip("s05_k1", 1500, 380, "무게", e3 + "~무게와", size=24),
    chip("s05_k2", 1500, 440, "속도", e3 + "~속도", size=24),
    chip("s05_k3", 1530, 500, "찌그러진 정도", e3 + "~찌그러졌는지를", size=24, color="indigo", stroke="indigo"),
], pre=0.4)
_grid = []
for i in range(7):
    _grid.append(line(f"s05_gv{i}", [(720 + 80 * i, 300), (720 + 80 * i, 660)], e4 + "~바둑판에", color="inkdim", sw=2, dur=0.4))
for j in range(5):
    _grid.append(line(f"s05_gh{j}", [(720, 300 + 90 * j), (1200, 300 + 90 * j)], e4 + "~바둑판에", color="inkdim", sw=2, dur=0.4))
_gp = [(890, 420, 9), (930, 455, 9), (870, 470, 9), (915, 505, 9), (955, 410, 9), (980, 480, 9)]
SHOT("s05b", e4, [
    head("s05_head2", "한 걸음 — 점 → 바둑판 → 점", e4 + "+0.1"),
    *_grid,
    dots("s05_gp", _gp, e4 + "+0.2", fill="indigo", stagger=0.04),
    line("s05_p2g1", [(890, 420), (880, 390)], e4 + "~모았다가", color="indigo", sw=3, arrow="end", dur=0.3),
    line("s05_p2g2", [(980, 480), (1040, 480)], e4 + "~모았다가", color="indigo", sw=3, arrow="end", dur=0.3),
    line("s05_g2p1", [(1040, 390), (962, 405)], e4 + "~받아", color="ink", sw=3, arrow="end", dur=0.3),
    line("s05_g2p2", [(880, 570), (900, 512)], e4 + "~받아", color="ink", sw=3, arrow="end", dur=0.3),
    chip("s05_rec", 1480, 470, "기록은 점이 들고 간다", e5 + "~기록은", size=28, color="indigo", stroke="indigo"),
])
SHOT("s05c", e6, [
    head("s05_head3", "판을 올린 뒤에도 — 기록은 점에", e6 + "+0.1"),
    area("s05_flat", ellipse_pts(960, 500, 170, 78), e7 + "~올린", fill="lavfill"),
    dots("s05_flat_p", [(960 + dx * 1.45, 500 + dy * 0.62, 7) for dx in range(-100, 101, 25) for dy in range(-100, 101, 25)
                         if dx * dx + dy * dy <= 100 * 100], e7 + "~기록이", fill="indigo", stagger=0.006),
    # 처음 알갱이 (점선) = 샷 첫머리 · 납작 · 점은 그 낱말에 (S4 r4 · S9b 빈 화면 6 · 화면 시각만)
    circle("s05_orig", 960, 500, 120, e6 + "+0.3", fill=None, stroke="grey", sw=2.5, dash=[8, 6]),
    chip("s05_hist", 960, 300, "소성 같은 이력 → 점에", e6 + "~이력은", size=28),
    src("s05_src", "Sulsky 외 · Comput. Methods Appl. Mech. Eng. 118 (1994) 179 · p.180 · 이력 변수 (소성 변형률) 를 "
        "물질점에", e6 + "+0.2"),
])

# ============================================================================
# S06  승 — 한도를 넘은 만큼이 남는다 (이 편의 원리 답)
# ============================================================================
scene("s06", "한도를 넘은 만큼이 남는다")
f1 = L("그럼 점에 남는 기록은 무엇일까요?",
       caps=["그럼 점에 남는 기록은 무엇일까요?"], pause=0.7, speed=0.97, emo="궁금")
f2 = L("재료에는, 버틸 수 있는 한도가 있습니다.",
       caps=["재료에는", "버틸 수 있는 한도가 있습니다"], pause=0.35, emph=["한도"])
f3 = L("한도 안에서 누르면, 힘을 빼는 순간 원래대로 돌아오고요.",
       caps=["한도 안에서 누르면", "힘을 빼는 순간 원래대로 돌아오고요"], pause=0.35)
f4 = L("한도를 넘어 누른 몫은, 힘을 빼도 돌아오지 않습니다.",
       caps=["한도를 넘어 누른 몫은", "힘을 빼도 돌아오지 않습니다"], pause=0.5, emph=["돌아오지"])
f5 = L("그래프로 보면, 올라가던 선이 한도에서 꺾였다가, 내려올 때는 비스듬히 내려와요.",
       caps=["그래프로 보면", "올라가던 선이 한도에서 꺾였다가", "내려올 때는 비스듬히 내려와요"], pause=0.35)
f6 = L("가로축에 닿는 이 자리가 바로 남은 변형, 납작하게 남은 모양입니다.",
       caps=["가로축에 닿는 이 자리가 바로", "남은 변형, 납작하게 남은 모양입니다"], pause=0.5, emph=["남은 변형"])
f7 = L("판을 올린 뒤 모양이 남는다면, 바로 이 몫이 남은 겁니다.",
       caps=["판을 올린 뒤 모양이 남는다면", "바로 이 몫이 남은 겁니다"], pause=1.5, emph=["이 몫"], memo="막 경계")

_OX, _OY = 1060, 720
_EX, _EY = _OX + 150, _OY - 250        # 한도 (꺾이는 점)
_PX = _OX + 440                         # 판을 올리기 시작한 점
_RX = _PX - 150                         # 바닥에 닿는 점 (탄성 기울기와 나란히)
SHOT("s06a", f1, [
    head("s06_head", "누른 정도와 버티는 힘 (개념 그림)", f1 + "+0.1"),
    rect("s06_box", 600, 520, 170, 170, f1 + "+0.3", fill="lavfill", stroke="indigo", sw=3, out=f4 + "~몫은"),
    area("s06_flat", [(470, 560), (730, 560), (730, 640), (470, 640)], f4 + "~몫은", fill="lavfill"),
    rect("s06_flat_o", 600, 520, 170, 170, f4 + "~몫은", fill=None, stroke="grey", sw=2, dash=[8, 6]),
    text("s06_flat_t", 600, 700, "한도를 넘어 눌린 덩어리", f4 + "~몫은", size=24, color="grey"),
    line("s06_ax", [(_OX, _OY), (_OX + 560, _OY)], f2 + "+0.2", sw=3, dur=0.4),
    line("s06_ay", [(_OX, _OY), (_OX, _OY - 380)], f2 + "+0.2", sw=3, dur=0.4),
    text("s06_axt", _OX + 280, _OY + 38, "누른 정도", f2 + "+0.2", size=24, color="grey"),
    text("s06_ayt", _OX - 10, _OY - 400, "버티는 힘", f2 + "+0.2", size=24, color="grey", align="left"),
    line("s06_lim", [(_OX, _EY), (_OX + 540, _EY)], f2 + "~한도가", color="grey", sw=2, dash=[10, 8], dur=0.5),
    text("s06_limt", _OX + 552, _EY, "한도", f2 + "~한도가", size=26, color="grey", align="left"),
    line("s06_el", [(_OX, _OY), (_EX, _EY)], f3 + "~안에서", color="ink", sw=5, dur=0.7),
    line("s06_pl", [(_EX, _EY), (_PX, _EY)], f4 + "~넘어", color="ink", sw=5, dur=0.8),
    line("s06_un", [(_PX, _EY), (_RX, _OY)], f5 + "~내려올", color="indigo", sw=5, dur=0.8),
    line("s06_res", [(_OX, _OY + 2), (_RX, _OY + 2)], f6 + "~남은", color="indigo", sw=10, dur=0.6),
    text("s06_rest", (_OX + _RX) / 2, _OY - 30, "남은 변형", f6 + "~남은", size=26, color="indigo"),
    line("s06_rec", [(_RX, _OY + 2), (_PX, _OY + 2)], f6 + "~남은+0.4", color="grey", sw=10, dur=0.4),
    text("s06_rect", (_RX + _PX) / 2 + 30, _OY - 30, "돌아온 몫", f6 + "~남은+0.4", size=24, color="grey"),
    src("s06_src", "개념 그림 (교과서 꼴 · 재료값 없음) · 근거: Sulsky 외 1994 p.191 — 하중을 빼도 남는 소성 변형",
        f2 + "+0.2"),
], pre=0.4)
SHOT("s06b", f7, [
    circle("s06_o", 960, 480, 90, f7 + "+0.2", fill=None, stroke="grey", sw=2.5, dash=[8, 6]),
    area("s06_m", ellipse_pts(960, 510, 124, 54), f7 + "~모양이", fill="indigo"),
    chip("s06_c", 960, 680, "남는 몫 = 납작해진 모양", f7 + "~이 몫", size=30, color="indigo", stroke="indigo"),
])

# ============================================================================
# S07  전 — 가장 어려운 곳: 알갱이끼리 닿는 자리
# ============================================================================
scene("s07", "까다로운 자리 — 알갱이끼리 닿을 때")
g1 = L("그런데 MPM에는 까다로운 자리가 하나 있어요.",
       say="그런데 엠피엠에는 까다로운 자리가 하나 있어요.",
       caps=["그런데 MPM에는", "까다로운 자리가 하나 있어요"], pause=0.4, emph=["까다로운"])
g2 = L("알갱이 두 개가, 바둑판의 같은 칸에 들어오는 순간입니다.",
       caps=["알갱이 두 개가", "바둑판의 같은 칸에 들어오는 순간입니다"], pause=0.35)
g3 = L("바둑판 위의 속도 지도, 곧 속도장이 하나뿐이면, 닿은 두 알갱이가 같은 속도를 나눠 쓰게 돼요.",
       caps=["바둑판 위의 속도 지도", "곧 속도장이 하나뿐이면", "닿은 두 알갱이가", "같은 속도를 나눠 쓰게 돼요"],
       pause=0.35, emph=["같은 속도"])
g4 = L("그러면 미끄러지지도, 떨어지지도 못하고 붙어 버립니다.",
       caps=["그러면 미끄러지지도", "떨어지지도 못하고 붙어 버립니다"], pause=0.5, emph=["붙어"])
g5 = L("2000년의 한 연구는, 알갱이마다 속도장을 따로 두고, 닿을 때만 밀고 미끄러지게 했어요.",
       say="이천 년의 한 연구는, 알갱이마다 속도장을 따로 두고, 닿을 때만 밀고 미끄러지게 했어요.",
       caps=["2000년의 한 연구는", "알갱이마다 속도장을 따로 두고", "닿을 때만 밀고 미끄러지게 했어요"], pause=0.4,
       emph=["따로"])
g6 = L("부서지는 재료를 다룬 2017년 연구도, 속도장이 하나면 계면이 붙어 버릴 수 있다고 경고합니다.",
       say="부서지는 재료를 다룬 이천십칠 년 연구도, 속도장이 하나면 계면이 붙어 버릴 수 있다고 경고합니다.",
       caps=["부서지는 재료를 다룬 2017년 연구도", "속도장이 하나면 계면이", "붙어 버릴 수 있다고 경고합니다"], pause=0.5)
g7 = L("알갱이마다 따로 계산한 앞선 연구는, 2차원 무른 원판 300개를 꽉 차게 눌렀습니다.",
       say="알갱이마다 따로 계산한 앞선 연구는, 이차원 무른 원판 삼백 개를 꽉 차게 눌렀습니다.",
       caps=["알갱이마다 따로 계산한 앞선 연구는", "2차원 무른 원판 300개를", "꽉 차게 눌렀습니다"], pause=0.35)
# (S4 r4 · S9b P3-01) 옛 l09 "다만 마찰이 없는 2차원 계산이고, 배터리 재료값도 아니었습니다" 의 한정을 결과 앞으로 옮겼다
# (2차원 = l07 · 마찰 없음 · 배터리 재료값 아님 = l08 앞머리) — 장이 결과로 끝난다.  옛 l09 는 지움 (마지막 줄이라 번호 밀림 없음).
# (S4 r4c · 재리뷰 P3-6) 한정 앞머리 18 음절 뒤에 쉼표 하나 (글 · 숫자 · 앵커 그대로) · (P3-2) 승 → 전 막 경계 쉼 0.95 → 1.5 s
g8 = L("마찰이 없고, 배터리 재료값도 아닌 계산에서, 면적 채움은 0.78에서 0.97까지 올라갔어요.",
       say="마찰이 없고, 배터리 재료값도 아닌 계산에서, 면적 채움은 영 점 칠팔에서 영 점 구칠까지 올라갔어요.",
       caps=["마찰이 없고", "배터리 재료값도 아닌 계산에서", "면적 채움은 0.78에서", "0.97까지 올라갔어요"], pause=1.5,
       speed=0.92, emph=["영 점 구칠"], memo="막 경계")

_g7 = []
for i in range(8):
    _g7.append(line(f"s07_gv{i}", [(640 + 90 * i, 300), (640 + 90 * i, 660)], g1 + "+0.3", color="inkdim", sw=2, dur=0.3))
for j in range(5):
    _g7.append(line(f"s07_gh{j}", [(640, 300 + 90 * j), (1270, 300 + 90 * j)], g1 + "+0.3", color="inkdim", sw=2, dur=0.3))
SHOT("s07a", g1, [
    head("s07_head", "두 알갱이가 같은 칸에", g1 + "+0.1"),
    *_g7,
    circle("s07_a", 860, 480, 92, g2 + "~알갱이", fill="indigo", stroke=None),
    circle("s07_b", 1046, 480, 92, g2 + "~알갱이+0.15", fill="indigo", stroke=None),
    rect("s07_cell", 955, 435, 90, 90, g2 + "~같은", fill=None, stroke="ink", sw=4),
    line("s07_v1", [(800, 480), (900, 480)], g3 + "~같은", color="white", sw=6, arrow="end", dur=0.3),
    line("s07_v2", [(986, 480), (1086, 480)], g3 + "~같은", color="white", sw=6, arrow="end", dur=0.3),
    text("s07_one", 955, 690, "속도장 하나 — 같은 속도", g3 + "~하나뿐이면", size=28),
    chip("s07_stick", 1460, 480, "붙어 버림", g4 + "~붙어", size=32, color="ink"),
], pre=0.4)
SHOT("s07b", g5, [
    head("s07_head2", "알갱이마다 속도장을 따로", g5 + "+0.1"),
    circle("s07_c", 820, 480, 92, g5 + "~알갱이마다", fill="indigo", stroke=None),
    circle("s07_d", 1010, 480, 92, g5 + "~알갱이마다+0.1", fill=AM_FILL, stroke="indigo", sw=4),
    line("s07_n", [(915, 480), (870, 480)], g5 + "~밀고", color="ink", sw=5, arrow="end", dur=0.3),
    line("s07_t", [(915, 430), (915, 360)], g5 + "~미끄러지게", color="indigo", sw=5, arrow="end", dur=0.3),
    chip("s07_k1", 1400, 400, "밀기", g5 + "~밀고", size=26),
    chip("s07_k2", 1400, 470, "미끄러짐", g5 + "~미끄러지게", size=26, color="indigo", stroke="indigo"),
    chip("s07_k3", 1400, 540, "떨어짐", g5 + "~미끄러지게+0.3", size=26),
    chip("s07_warn", 960, 700, "속도장이 하나면 붙을 수 있다는 경고", g6 + "~계면이", size=26),
    src("s07_src1", "Bardenhagen 외 · Comput. Methods Appl. Mech. Eng. 187 (2000) 529 · p.531", g5 + "+0.2", y=852),
    src("s07_src2", "Homel 외 · Int. J. Numer. Meth. Engng 109 (2017) 1013 · §1 · 연화 · 손상이 있는 재료의 맥락", g6 + "+0.1",
        y=886),
])
_disks300 = scatter(54, (700, 330, 1220, 700), 21, seed=31, mind=2.05)
SHOT("s07c", g7, [
    # (S4 r6 · S9c #4 = Codex EP04-201 · 화면만) 성긴 그림 = 점 54 개 ↔ 말 · 출처 줄 = 원판 300 개 → 그림이 원판 수를 줄인 개념 그림임을
    head("s07_head3", "앞선 연구 — 알갱이마다 따로 계산한 2차원 압축 · 원판 수를 줄인 개념 그림", g7 + "+0.1"),
    rect("s07_box", 960, 515, 560, 410, g7 + "+0.2", fill=None, stroke="grey", sw=2),
    dots("s07_ds", _disks300, g7 + "+0.3", fill="lavfill", stroke="indigo", sw=2, stagger=0.01),
    number("s07_n1", 1440, 430, 0.78, g8 + "~칠팔", decimals=2, size=64, color="ink"),
    line("s07_ar", [(1440, 470), (1440, 540)], g8 + "~구칠", color="ink", sw=3, arrow="end", dur=0.3),
    number("s07_n2", 1440, 610, 0.97, g8 + "~구칠", decimals=2, size=72),
    text("s07_nt", 1440, 660, "면적 채움", g8 + "~면적", size=24, color="grey"),
    tag("s07_tag", 960, 768, "2차원 · 마찰 0 · 일반 무른 입자 · 실험 비교 없음", g8 + "~마찰이", size=24),
    src("s07_src3", "Nezamabadi 외 · Comput. Part. Mech. 9 (2022) 45 · 그림 2 · 원판 300개 · E 10 MPa · 항복 0.4 MPa",
        g7 + "+0.3"),
])

# ============================================================================
# S08  전 — 저희 계산 ① 원판 하나, 두 판 사이 · 바둑판을 두 배로
# ============================================================================
scene("s08", "저희 계산 — 원판 하나, 바둑판을 두 배로")
h1 = L("이제 저희 계산 이야기입니다.", caps=["이제 저희 계산 이야기입니다"], pause=0.4, emph=["저희"])
h2 = L("가장 작은 시험부터 했어요.", caps=["가장 작은 시험부터 했어요"], pause=0.3)
h3 = L("원판 하나를, 위아래 두 판 사이에 눌러 보는 시험이에요.",
       caps=["원판 하나를", "위아래 두 판 사이에", "눌러 보는 시험이에요"], pause=0.35)
# (S4 r4 · S9b P3-01) 저희 계산 값의 공통 한정 = 첫 숫자 앞에서 한 번 (장 끝마다 되풀이하던 '실제 펠릿 값 아님' 을 여기로 옮김)
# (S4 r4c · 재리뷰 P3-1) 자리 = l03 과 l04 사이 (옛 s08_l04b → s08_l03b · 음성 전) — l04 (판 힘을 믿을 수 있나) 와 l05 '그런데'
# (판 힘이 달라짐) 의 대조가 다시 붙는다 · 끝말 '자료예요' → '자료입니다' ('요' 세 연속 l02 · l03 · l03b 를 피함) · 뜻 · 범위 그대로
h3b = L("여기서부터 나오는 저희 값은 모두, 실제 펠릿 값이 아닌 개발 자료입니다.",
        caps=["여기서부터 나오는 저희 값은 모두", "실제 펠릿 값이 아닌 개발 자료입니다"], pause=0.5, part="b",
        emph=["개발 자료"], memo="공통 한정 · 한 번")
h4 = L("알갱이끼리 닿기 전에, 판이 받는 힘부터 믿을 수 있는지 보려는 겁니다.",
       caps=["알갱이끼리 닿기 전에", "판이 받는 힘부터 믿을 수 있는지", "보려는 겁니다"], pause=0.5)
h5 = L("그런데 바둑판, 곧 격자를 두 배로 촘촘하게 하자, 아래판이 받는 힘이 달라졌어요.",
       caps=["그런데 바둑판, 곧 격자를", "두 배로 촘촘하게 하자", "아래판이 받는 힘이 달라졌어요"], pause=0.35,
       emph=["달라졌어요"])
# (S4 r4 · S9b P2-1 대안 A) 옛 l06–l09 (판 힘 숫자 넷 · 기준 5 % · 잡힌 뒤에만 · 잡히기 전 약 4 · 3 %) 를 한 문장으로.
# 14.9 · 18 · 4.1 · 3.0 % 는 화면 막대로만 (값 · 출처 줄 그대로) · 지운 번호 l07 · l08 · l09 = CUT (뒤 번호 그대로)
h6 = L("차이는 미리 정한 기준 5 %를 넘었고, 판에 힘이 잡힌 뒤에만 커졌습니다.",
       say="차이는 미리 정한 기준 오 퍼센트를 넘었고, 판에 힘이 잡힌 뒤에만 커졌습니다.",
       caps=["차이는 미리 정한 기준 5 %를 넘었고", "판에 힘이 잡힌 뒤에만 커졌습니다"], pause=0.5, emph=["뒤에만"])
CUT()       # s08_l07 (기준 5 % → l06)
CUT()       # s08_l08 (잡힌 뒤에만 → l06)
CUT()       # s08_l09 (잡히기 전 약 4 · 3 % → 화면 회색 막대만)
h10 = L("그래서 판의 힘을 읽는 방식과, 닿기 시작하는 순간을 먼저 의심하게 됐습니다.",
        caps=["그래서 판의 힘을 읽는 방식과", "닿기 시작하는 순간을", "먼저 의심하게 됐습니다"], pause=0.45)
# (S4 r4c · 재리뷰 P3-2) 장 끝 쉼 1.5 → 0.95 s (막 경계 = s07 끝 · 여기는 전 안의 장 경계 · 다음 장이 '그래서' 로 이어 받음)
h10b = L("그 차이는 판 처리 쪽에서 오는 것으로 보였어요.",
         caps=["그 차이는 판 처리 쪽에서", "오는 것으로 보였어요"], pause=0.95, part="b", emph=["판 처리"])

_DISC_S = 0.42
_DW, _DH = 1920 * _DISC_S, 1080 * _DISC_S
_DCX, _DCY = 600, 470
clip("clip_disc", "assets/a_press_release_1080p.mp4", h2 + "+0.2", dest=[round(_DCX - _DW / 2), round(_DCY - _DH / 2)],
     shot="s08a", scale=_DISC_S, speed=1.32)
SHOT("s08a", h1, [
    head("s08_head", "저희 계산 ① — 원판 하나, 두 판 사이 (2차원)", h1 + "+0.1"),
    tag("s08_tag", 1500, 250, "개발 자료 · 개발용 재료", h1 + "+0.3"),
    rect("s08_frame", _DCX, _DCY, _DW + 8, _DH + 8, h2 + "+0.1", fill=None, stroke="grey", sw=2),
    image("s08_disc", "assets/disc_end.png", _DCX, _DCY, h2 + "+0.2", dur=0.3),     # prep_assets.py 가 0.42 배로 줄여 둔다
    text("s08_dt", _DCX, _DCY + _DH / 2 + 34, "색이 진할수록 많이 눌려 변한 자리 (누적 소성 변형)", h3 + "~원판", size=22,
         color="grey", weight="semibold"),
    tag("s08_lift", _DCX, _DCY + _DH / 2 + 82, "판 올림 = 그림용 · 검증 전", h3 + "~시험이에요", size=20),
    text("s08_q", 1390, 430, "판이 받는 힘부터\n믿을 수 있나?", h4 + "~판이", size=34, line_gap=1.4),
    # (S4 r6 · S9c #9 = agy EP04R5-P3-02 · 화면만) 영상 어디에서도 풀지 않은 약어 'LPSCl' 대신 s03 출처 줄과 같은 꼴의 이름
    src("s08_src", "저희 계산 · 원판–판 시험 · 2026-11 · 2D 물질점법 · 개발용 재료 E 10 MPa · 항복 0.4 MPa "
        "(실제 고체전해질 Li6PS5Cl 아님) · "
        "판을 올리는 부분은 그림용으로 더함 · 검증 전", h2 + "+0.2"),
], pre=0.4)
_GB = 770
_HP = 18.0          # 막대 높이 = % × _HP px
_GRP = [("16 ↔ 32칸", 760, 4.11, 14.89), ("24 ↔ 48칸", 1160, 2.97, 18.00)]
SHOT("s08b", h5, [
    head("s08_head2", "바둑판을 두 배로 — 아래판 힘의 가장 큰 차이", h5 + "+0.1"),
    line("s08_axis", [(560, _GB), (1360, _GB)], h5 + "+0.2", sw=3, dur=0.5),
    # (S4 r4) 틀 (기준 5 % 선 · 격자 이름) = "두 배로" 에 → 보라 막대 = "달라졌어요" 에 → 회색 막대 · 이름표 = l06 "잡힌 뒤에만" 에
    # (S9b 빈 화면 7 = Q1 처분: s08 을 줄여도 l05 가 남아 빈 화면이 남으므로 틀을 당김 · 화면 글 · 값 그대로)
    line("s08_5", [(560, _GB - 5 * _HP), (1360, _GB - 5 * _HP)], h5 + "~두 배로", color="ink", sw=2, dash=[10, 8], dur=0.5),
    text("s08_5t", 1380, _GB - 5 * _HP, "미리 정한 기준 5 %", h5 + "~두 배로", size=24, color="ink", align="left"),
    bar("s08_a1", 800, _GB, 110, 14.89 * _HP, h5 + "~달라졌어요"),
    bar("s08_a2", 1200, _GB, 110, 18.00 * _HP, h5 + "~달라졌어요+0.25"),
    number("s08_na1", 800, _GB - 14.89 * _HP - 26, 14.9, h5 + "~달라졌어요", unit="%", decimals=1, size=56),
    number("s08_na2", 1200, _GB - 18.00 * _HP - 26, 18.0, h5 + "~달라졌어요+0.25", unit="%", decimals=1, size=56),
    # (S4 r6 · S9c #1 = Codex EP04-202 · agy EP04R5-P2-01 · 1저자 12-16 Q2 · 화면만) ① 5 % 점선이 화면에만 있는 3.0 % 가운데를
    # 지나고 4.1 % 에 닿았다 → 두 숫자 밑의 점선만 바탕색 띠 (s08_nbh1 · s08_nbh2 · 숫자 잉크 폭 + 좌우 10 px · 높이 10 px) 로 끊는다
    # (Codex 의 '바탕색 여백' · 숫자 · 막대 · 선의 자리 · 값 그대로 · 그리는 차례 = 선 뒤 · 숫자 앞) ② 회색 막대 · 두 숫자 · 두 이름표가
    # l06 '잡힌' · '뒤에만' (샷 끝 1.5–1.8 s 전) 에 나와 다 센 숫자가 1 s 안 남짓 머물렀다 → l06 '기준' 으로 당김 (r5 실제 음성 시각
    # 4:43.6 · 다 센 숫자 약 3 s · 샷 끝 4:47.7 그대로) · 차례 (막대 · 4.1 → 3.0 · 회색 → 보라 이름표) = 그대로
    bar("s08_b1", 690, _GB, 90, 4.11 * _HP, h6 + "~기준", fill="inkdim"),
    bar("s08_b2", 1090, _GB, 90, 2.97 * _HP, h6 + "~기준", fill="inkdim"),
    rect("s08_nbh1", 690, _GB - 5 * _HP, 90, 10, h6 + "~기준", fill="bg", stroke=None),
    rect("s08_nbh2", 1090, _GB - 5 * _HP, 99, 10, h6 + "~기준+0.2", fill="bg", stroke=None),
    number("s08_nb1", 690, _GB - 4.11 * _HP - 22, 4.1, h6 + "~기준", unit="%", decimals=1, size=40, color="grey"),
    number("s08_nb2", 1090, _GB - 2.97 * _HP - 22, 3.0, h6 + "~기준+0.2", unit="%", decimals=1, size=40, color="grey"),
    text("s08_g1", 745, _GB + 34, "격자 16 ↔ 32칸", h5 + "~두 배로", size=24),
    text("s08_g2", 1145, _GB + 34, "격자 24 ↔ 48칸", h5 + "~두 배로", size=24),
    text("s08_lb", 1390, 520, "회색 = 판에 힘이 잡히기 전", h6 + "~기준", size=24, color="grey", align="left"),
    text("s08_la", 1390, 470, "보라 = 잡힌 뒤", h6 + "~기준+0.3", size=24, color="indigo", align="left"),
    src("s08_src2", "저희 계산 · 원판–판 시험 · 2026-11-26 · 격자 두 배 비교 · 아래판 응력 차 ÷ 고운 격자 최대 응력 · "
        "개발 자료", h5 + "+0.2"),
])
SHOT("s08c", h10, [
    chip("s08_s1", 760, 470, "판의 힘을 읽는 방식 ?", h10 + "~판의", size=30),      # 말 첫머리에 (빈 화면 0)
    chip("s08_s2", 1160, 470, "닿기 시작하는 순간 ?", h10 + "~닿기", size=30, color="indigo", stroke="indigo"),
    text("s08_s3", 960, 620, "먼저 의심한 두 곳", h10 + "~의심하게", size=28, color="grey"),
    chip("s08_s4", 960, 720, "차이 → 판 처리 쪽으로 보임", h10b + "~판", size=28, color="indigo", stroke="indigo"),
])

# ============================================================================
# S09  결 — 3차원 전에 확인할 것: 한 덩어리 ↔ 하나하나 (우리 데이터 장면 s14)
# ============================================================================
# (S4 r4c · 재리뷰 P3-7 ㄱ) 장 제목 (설명란 챕터) 의 '하나로' = M22 로 말에서 뺀 '하나로 줄였다' 가 남은 것 → '3차원 전에'
scene("s09", "3차원 전에 확인할 것 — 한 덩어리 ↔ 하나하나")
# (S4 r4 · S9b P2-1 대안 A) 옛 l01 (계획한 바둑판 사다리 · 출발점부터 흔들림) 은 지우고 l02 를 다리 한 문장으로
# (S9b 꼴 예 그대로 · 까닭 = 원판 하나에서 이미 격자 차가 커서 촘촘한 사다리를 건너뜀 = sources.md s09 행)
CUT()       # s09_l01
# (S4 r5 · S9b r4c3 P2-1 · 1저자 12-16 "권고대로해") '그래서' 가 앞 장 끝의 판 처리 의심을 이 확인의 까닭처럼 이었다 (s09_l01 이
# 빠지며 앞말이 바뀜) → 인과 없이 주제를 넘기는 말 (S9b 꼴 예 그대로) · 판 실마리는 s09a 화면에서 '3차원에서 다시' 로 열어 둔다
i2 = L("그런데 3차원으로 가기 전에, 알갱이끼리 닿는 쪽에서도 꼭 확인할 것이 하나 있었어요.",
       say="그런데 삼차원으로 가기 전에, 알갱이끼리 닿는 쪽에서도 꼭 확인할 것이 하나 있었어요.",
       caps=["그런데 3차원으로 가기 전에", "알갱이끼리 닿는 쪽에서도", "꼭 확인할 것이 하나 있었어요"], pause=0.45,
       emph=["닿는 쪽에서도"])
i3 = L("알갱이를 한 덩어리로 볼지, 하나하나 따로 볼지입니다.",
       caps=["알갱이를 한 덩어리로 볼지", "하나하나 따로 볼지입니다"], pause=0.45, emph=["한 덩어리", "하나하나"])
i4 = L("한 덩어리는, 전해질 알갱이들이 속도장 하나를 같이 쓰는 방식이고요.",
       caps=["한 덩어리는", "전해질 알갱이들이 속도장 하나를", "같이 쓰는 방식이고요"], pause=0.35)
i5 = L("하나하나 따로는, 알갱이마다 속도장을 두고, 닿을 때만 밀고 미끄러지고 떨어지게 합니다.",
       caps=["하나하나 따로는", "알갱이마다 속도장을 두고", "닿을 때만 밀고 미끄러지고", "떨어지게 합니다"], pause=0.45)
i5b = L("알갱이끼리 붙어 버리면, 미끄러지며 자리를 옮기는 몫부터 제대로 따라갈 수 없으니까요.",
        caps=["알갱이끼리 붙어 버리면", "미끄러지며 자리를 옮기는 몫부터", "제대로 따라갈 수 없으니까요"], pause=0.95,
        part="b", emph=["자리를"])

SHOT("s09a", i2, [
    # (S4 r4) 사다리 그림 (더 촘촘히 · …) · '출발점부터 흔들림' = 지운 l01 의 그림이라 뺌 · 머리 글의 '계획한 사다리' 도 (말에 없음)
    head("s09_head", "3차원으로 가기 전에 — 확인할 것 하나", i2 + "+0.1"),
    # (S4 r5 · S9b r4c3 P2-1 · 1저자 12-16) '원판 하나 → 확인할 것 하나' 화살표 (같은 인과를 그렸다) 대신 두 실마리를 나눠 보인다 —
    # 윗줄 (회색 · 미뤄 둔 실마리) = '판 처리 → 3차원에서 다시' (s14 의 3차원 아래판 · 윗판 처리 결정 · 같은 원인이라 하지 않음) ·
    # 아랫줄 (남보라 · 지금 볼 것) = '알갱이끼리 닿을 때 → 확인할 것 하나'.  옛 상자 s09_s1 '원판 하나' 는 뺌 · 화살표 · 칩 = 글 그대로 · 자리만
    rect("s09_pl", 640, 440, 260, 70, i2 + "+0.3", fill=None, stroke="grey", sw=2.5, label="판 처리", ls=26, lc="grey"),
    line("s09_pl_to", [(780, 440), (1180, 440)], i2 + "~삼차원으로", color="grey", sw=3, arrow="end", dur=0.5),
    text("s09_pl_3d", 1360, 440, "3차원에서 다시", i2 + "~삼차원으로", size=28, color="grey"),
    rect("s09_ct", 640, 600, 260, 70, i2 + "~알갱이끼리", fill="lavfill", stroke="indigo", sw=3, label="알갱이끼리 닿을 때",
         ls=26, lc="indigo"),
    line("s09_to", [(780, 600), (1180, 600)], i2 + "~확인할", color="ink", sw=3, arrow="end", dur=0.5),
    chip("s09_q", 1360, 600, "확인할 것 하나", i2 + "~확인할", size=32, color="indigo", stroke="indigo"),
], pre=0.4)
clip("clip_s14", "assets/s14_two_methods.mp4", i3 + "+0.0", dest=CROP[:2], shot="s09b", crop=CROP)
SHOT("s09b", i3, [
    image("s09_base", "assets/s14_end_crop.png", CROP_CX, CROP_CY, i3 + "+0.0", dur=0.2),
    # 점선 상자 = 판 테두리 (y 262–756) 만 — 아래 구운 설명 글 (y ≈ 780–840) 을 가로지르지 않게 (S4 r1)
    # (S4 r6 · S9c #3 = Codex EP04-203 · 화면만) 자막 · 말이 오른쪽 방식 ("하나하나 따로는") 을 시작하는데 점선 강조가 '닿을' 까지
    # 왼쪽에 남았다 (약 3 s) → 두 강조의 교대 닻 = l05 첫머리 '하나하나' (왼쪽 상자가 클립에 1.36 s 가려지는 것 = K8 그대로)
    rect("s09_hl0", 640, 510, 520, 516, i4 + "~속도장", fill=None, stroke="ink", sw=4, dash=[12, 8], out=i5 + "~하나하나"),
    rect("s09_hl", 1280, 510, 520, 516, i5 + "~하나하나", fill=None, stroke="indigo", sw=4, dash=[12, 8], out=i5b + "~붙어"),
    rect("s09_hl2", 640, 510, 520, 516, i5b + "~붙어", fill=None, stroke="ink", sw=4, dash=[12, 8]),
    # 칩 = 왼쪽 판 (한 덩어리) 구운 설명 글 바로 아래 — 오른쪽 판 머리 위에 있으면 오른쪽 판의 말로 읽힌다 (S4 r2)
    chip("s09_stick", 640, 840, "붙으면 → 자리 옮김을 못 따라감", i5b + "~자리를", size=24, color="indigo", stroke="indigo"),
], pre=0.3)

# ============================================================================
# S10  결 — 떼어 보니: 되돌아온 양이 '늘 붙어 있는 가짜' 와 같았다 (원판 49 개)
# ============================================================================
scene("s10", "떼어 보니 — 되돌아온 양이 늘 붙는 가짜와 같았다")
j1 = L("먼저 원판 49개를 누른 뒤, 판을 올려 봤어요.", say="먼저 원판 마흔아홉 개를 누른 뒤, 판을 올려 봤어요.",
       caps=["먼저 원판 49개를 누른 뒤", "판을 올려 봤어요"], pause=0.35)
j2 = L("비교하려고, 한 번 닿으면 절대 떨어지지 않게 만든 가짜도 같이 돌렸습니다.",
       caps=["비교하려고", "한 번 닿으면 절대 떨어지지 않게 만든", "가짜도 같이 돌렸습니다"], pause=0.4)
j3 = L("그런데 한 덩어리 계산의 되돌아온 양이, 이 가짜와 소수 여덟째 자리까지 같았어요.",
       caps=["그런데 한 덩어리 계산의", "되돌아온 양이 이 가짜와", "소수 여덟째 자리까지 같았어요"], pause=0.45,
       emph=["같았어요"])
j4 = L("앞에서 본, 닿으면 붙어 버린다는 경고가 숫자로 나온 셈입니다.",
       caps=["앞에서 본", "닿으면 붙어 버린다는 경고가", "숫자로 나온 셈입니다"], pause=0.5)
# (S4 r4 · S9b P3-01) 옛 l06 "다만 이건 2차원 안의 상대 비교라, 실제 펠릿이 되돌아오는 양은 아닙니다" 의 한정을 옮겼다 —
# '2차원 안의 상대 비교' = l05 앞머리 · '실제 펠릿 값 아님' = s08_l03b (공통 한정 · r4 의 s08_l04b) + 화면 표지 s10_tag2 그대로.
# 옛 l06 지움 (마지막 줄).
# (S4 r4c · 재리뷰 P3-4) 말로 처음 나오는 이름 '알갱이별' 에 '계산' 을 되살림 (바탕 판 꼴 · 앵커 '알갱이별' 그대로)
j5 = L("2차원 안에서 견주면, 되돌아오는 양도 알갱이별 계산보다 약 19에서 20 % 작게 나왔어요.",
       say="이차원 안에서 견주면, 되돌아오는 양도 알갱이별 계산보다 약 십구에서 이십 퍼센트 작게 나왔어요.",
       caps=["2차원 안에서 견주면", "되돌아오는 양도 알갱이별 계산보다", "약 19–20 % 작게 나왔어요"], pause=0.95,
       speed=0.95)

# (S4 r5 · S9b r4c3 범위 밖 관찰 · 화면만) 원판 무리의 오른쪽 끝 줄이 판 가운데 (x 1124) 에 놓여 무리가 판보다 162 px 왼쪽으로
# 치우쳤다 → 무리의 가운데를 판 가운데에 둔다 (그리는 쪽 좌표만 · 개수 49 · 간격 54 · 반지름 21 · 눌림 0.86 그대로)
_P10X = 1124            # 판 가운데 (s10_pb · s10_pt 와 같은 값)
_d49 = [(_P10X + 54 * (i - 3), 420 + 54 * j, 21) for j in range(7) for i in range(7)]
SHOT("s10a", j1, [
    head("s10_head", "원판 49개 — 누른 뒤 판을 올림 (2차원)", j1 + "+0.1"),
    rect("s10_pb", _P10X, 800, 460, 18, j1 + "+0.2", fill="ink", stroke=None),
    rect("s10_pt", _P10X, 372, 460, 18, j1 + "+0.2", fill="ink", stroke=None,
         moves=[dict(at=j1 + "~누른", dur=1.0, y=430), dict(at=j1 + "~올려", dur=0.8, y=360)]),
    dots("s10_d", _d49, j1 + "+0.3", fill="indigo", stagger=0.01,
         to=[[x, 790 - (790 - y) * 0.86] for x, y, _ in _d49], move_dots_at=j1 + "~누른", move_dur=1.0, move_stagger=0.0),
    text("s10_cmp", 560, 480, "비교용 가짜\n= 한 번 닿으면\n절대 안 떨어짐", j2 + "~가짜도", size=28, line_gap=1.35, color="grey"),
    tag("s10_tag", 560, 640, "개발 자료", j1 + "+0.4"),
], pre=0.4)
_SB = 760
_S_H = 220.0
SHOT("s10b", j3, [
    head("s10_head2", "판을 올린 뒤 되돌아온 양 (2차원 상대 비교)", j3 + "+0.1"),
    line("s10_axis", [(560, _SB), (1360, _SB)], j3 + "+0.2", sw=3, dur=0.4),
    bar("s10_bS", 700, _SB, 150, _S_H, j3 + "~한"),
    bar("s10_bC", 960, _SB, 150, _S_H, j3 + "~가짜와", fill="inkdim"),
    text("s10_eq", 830, _SB - _S_H / 2, "=", j3 + "~같았어요", size=60, color="ink"),
    bar("s10_bF", 1220, _SB, 150, _S_H / 0.7977, j5 + "~알갱이별"),
    text("s10_lS", 700, _SB + 34, "한 덩어리", j3 + "~한", size=26),
    text("s10_lC", 960, _SB + 34, "늘 붙는 가짜", j3 + "~가짜와", size=26),
    text("s10_lF", 1220, _SB + 34, "알갱이별 (마찰 0.5)", j5 + "~알갱이별", size=26),
    chip("s10_d8", 830, 400, "되돌아온 양 — 소수 여덟째 자리까지 같음", j3 + "~여덟째", size=26),
    number("s10_n1", 1500, 440, -20.2, j5 + "~십구", unit="%", decimals=1, size=56, color="indigo", start=0.0,
           anim="fade", display="−20.2"),      # 마이너스 기호 (세어 올라가면 하이픈이 찍힌다 · S3 P3-14)
    number("s10_n2", 1500, 580, -18.9, j5 + "~이십", unit="%", decimals=1, size=56, color="indigo", start=0.0,
           anim="fade", display="−18.9"),
    text("s10_nl1", 1500, 474, "격자 16칸", j5 + "~십구", size=22, color="grey"),
    text("s10_nl2", 1500, 614, "격자 24칸", j5 + "~이십", size=22, color="grey"),
    tag("s10_tag2", 960, 300, "2차원 상대 비교 · 실제 펠릿 값 아님", j5 + "~견주면", size=24),
    src("s10_src", "저희 계산 · 원판 49개 · 누름 → 판 올림 · 2026-12-02 · 되돌아온 양 = 한 덩어리 ÷ 알갱이별 − 1 · 개발 자료",
        j3 + "+0.2", y=852),
    # (S4 r6 · S9c #8 = Codex EP04-302 · 화면만) '위 두 값' 이 두 값 (−20.2 · −18.9 %) 보다 먼저 나왔다 → 가리키는 말 없이 그 두 값을
    # 이름으로 (격자 16 · 24칸의 두 차이 · 같은 판 속도) · −29.4 % = 16칸에서 4배 느리게 (기록 results.md 18 · 46 행 · 값 · 한정 그대로)
    src("s10_src2", "격자 16 · 24칸의 두 차이 = 같은 판 속도 · 16칸에서 판을 4배 느리게 올리면 −29.4 % (같은 방향 · 차이가 더 큼)",
        j5 + "+0.2", y=886),
])

# ============================================================================
# S11  결 — 무른 알갱이만 64 개: 같은 채움에서 누가 더 뻣뻣한가
# ============================================================================
scene("s11", "무른 원판 64개 — 같은 채움에서 누가 더 뻣뻣한가")
k1 = L("다음은 무른 전해질 원판만 64개를, 느슨하게 시작해 눌렀습니다.",
       say="다음은 무른 전해질 원판만 예순네 개를, 느슨하게 시작해 눌렀습니다.",
       caps=["다음은 무른 전해질 원판만 64개를", "느슨하게 시작해 눌렀습니다"], pause=0.4)
k1b = L("붙어 버리면, 같은 채움에서 더 뻣뻣해질까요?",
        caps=["붙어 버리면", "같은 채움에서 더 뻣뻣해질까요?"], pause=0.6, speed=0.97, emo="궁금", part="b",
        emph=["뻣뻣해질까요"])
k2 = L("같은 만큼 채워졌을 때, 바닥이 받는 압력을 두 방식으로 견줬어요.",
       caps=["같은 만큼 채워졌을 때", "바닥이 받는 압력을", "두 방식으로 견줬어요"], pause=0.35)
k3 = L("한 덩어리 쪽이 약 1.2에서 1.6배 높았어요.",
       say="한 덩어리 쪽이 약 일 점 이에서 일 점 육 배 높았어요.",
       caps=["한 덩어리 쪽이", "약 1.2–1.6배 높았어요"], pause=0.4, speed=0.92, emo="강조",
       emph=["일 점 이", "일 점 육"])
k3b = L("격자 셋, 출발 배치 셋, 채움 둘, 18번 모두 1보다 컸습니다.",
        say="격자 셋, 출발 배치 셋, 채움 둘, 열여덟 번 모두 일보다 컸습니다.",
        caps=["격자 셋, 출발 배치 셋, 채움 둘", "18번 모두 1보다 컸습니다"], pause=0.45, speed=0.95, part="b",
        emph=["열여덟 번"])
k4 = L("채움 순서도, 격자와 출발 배치 아홉 경우 모두 같았고요.",
       caps=["채움 순서도, 격자와 출발 배치", "아홉 경우 모두 같았고요"], pause=0.4)
k5 = L("마찰 없는 알갱이별 계산은, 가장 촘촘한 격자에서 약 0.95까지 채워졌어요.",
       say="마찰 없는 알갱이별 계산은, 가장 촘촘한 격자에서 약 영 점 구오까지 채워졌어요.",
       caps=["마찰 없는 알갱이별 계산은", "가장 촘촘한 격자에서", "약 0.95까지 채워졌어요"], pause=0.4, speed=0.95)
k5b = L("앞선 연구 값 약 0.97 둘레로 저희가 미리 정한 띠, 0.94에서 1.00 안이었습니다.",
        say="앞선 연구 값 약 영 점 구칠 둘레로 저희가 미리 정한 띠, 영 점 구사에서 일 점 영영 안이었습니다.",
        caps=["앞선 연구 값 약 0.97 둘레로", "저희가 미리 정한 띠", "0.94에서 1.00 안이었습니다"], pause=0.45, speed=0.95,
        part="b", emph=["미리 정한 띠"])
# (S4 r4 · S9b P3-01) 옛 l06 "다만 … 값 자체는 아직 계속 움직였어요" + l07 "그래서 이건, 순서와 방향까지만 말할 수 있는 결과입니다"
# 를 한 문장으로 — 한정 (값은 아직 계속 움직임) 을 앞에 두고 장이 '순서 · 방향' 으로 끝나게.  옛 l07 지움 (마지막 줄).
k6 = L("격자를 늘릴 때마다 값 자체는 아직 계속 움직였지만, 순서와 방향까지는 그대로였습니다.",
       caps=["격자를 늘릴 때마다", "값 자체는 아직 계속 움직였지만", "순서와 방향까지는 그대로였습니다"], pause=0.95,
       emph=["계속", "그대로였습니다"])

# (S4 r5 · S9b r4c3 범위 밖 관찰 · 화면만) s10a 와 같은 꼴 — 오른쪽 끝 줄이 판 가운데 (x 1102) 에 놓여 161 px 왼쪽으로 치우쳤다 →
# 무리의 가운데를 판 가운데에 (그리는 쪽 좌표만 · 개수 64 · 간격 46 · 흔들림 ±8 (같은 난수 차례) · 반지름 17 · 눌림 0.84 그대로)
_P11X = 1102            # 판 가운데 (s11_pb · s11_pt 와 같은 값)
_rnd = random.Random(64)
_d64 = [(_P11X + 46 * (i - 3.5) + _rnd.uniform(-8, 8), 380 + 46 * j + _rnd.uniform(-8, 8), 17) for j in range(8)
        for i in range(8)]
SHOT("s11a", k1, [
    head("s11_head", "무른 전해질 원판 64개 (2차원)", k1 + "+0.1"),
    rect("s11_pb", _P11X, 770, 420, 16, k1 + "+0.2", fill="ink", stroke=None),
    rect("s11_pt", _P11X, 350, 420, 16, k1 + "+0.2", fill="ink", stroke=None,
         moves=[dict(at=k1 + "~눌렀습니다", dur=1.0, y=410)]),
    dots("s11_d", _d64, k1 + "+0.3", fill="indigo", stagger=0.008,
         to=[[x, 760 - (760 - y) * 0.84] for x, y, _ in _d64], move_dots_at=k1 + "~눌렀습니다", move_dur=1.0),
    text("s11_q", 560, 370, "붙으면 더 뻣뻣해질까?", k1b + "~붙어", size=30, color="indigo"),
    chip("s11_m1", 560, 450, "한 덩어리", k2 + "~두", size=28),
    chip("s11_m2", 560, 530, "알갱이별 (마찰 0.5)", k2 + "~두+0.2", size=28, color="indigo", stroke="indigo"),
    text("s11_m3", 560, 610, "같은 채움에서\n바닥 압력 견주기", k2 + "~바닥이", size=24, color="grey", line_gap=1.35),
], pre=0.4)
_R = {"g12": [1.567243, 1.274162, 1.446044, 1.327374, 1.179142, 1.287818],
      "g16": [1.628248, 1.258315, 1.449507, 1.297603, 1.224574, 1.232626],
      "g20": [1.623755, 1.324902, 1.410097, 1.276363, 1.443249, 1.22475]}
_RB = 780
_RH = 260.0          # R = 1 이 260 px
_rbars = []
for gi, (g, vals) in enumerate(_R.items()):
    for k, v in enumerate(vals):
        x = 640 + gi * 300 + k * 38
        _rbars.append(bar(f"s11_r{gi}{k}", x, _RB, 26, v * _RH, k3 + f"~한+{0.3 + 0.06 * (gi * 6 + k):.2f}"))
    _rbars.append(text(f"s11_rg{gi}", 640 + gi * 300 + 95, _RB + 32, f"격자 {g[1:]}칸", k3b + "~격자", size=24))
SHOT("s11b", k3, [
    head("s11_head2", "바닥 압력 비 = 한 덩어리 ÷ 알갱이별 (마찰 0.5)", k3 + "+0.1"),
    line("s11_axis", [(600, _RB), (1500, _RB)], k3 + "+0.1", sw=3, dur=0.4),
    line("s11_one", [(600, _RB - _RH), (1500, _RB - _RH)], k3b + "~일보다", color="ink", sw=2, dash=[10, 8], dur=0.5),
    text("s11_onet", 1520, _RB - _RH, "1 (같음)", k3b + "~일보다", size=24, align="left"),
    *_rbars,
    text("s11_rng", 1480, 280, "1.18–1.63배", k3 + "~일 점 육", size=44, color="indigo", align="right"),
    text("s11_cnt", 1480, 330, "격자 3 × 출발 배치 3 × 채움 2 = 18번 모두 1보다 큼", k3b + "~열여덟", size=26, color="ink",
         align="right"),        # 막대 꼭대기 (y ≥ 357) 위에 (S4 r1 · 글이 길어져 막대와 겹치던 것)
    # (S4 r6 · S9c #5 = Codex EP04-204 · 화면만) 이 샷의 '채움' (압력 비를 잰 자리) = 처음 원판 넓이 기준 (등록 Φ_m) · 다음 샷 s11c 의
    # 채움 (순서 · 0.95 · 띠) = 변형된 넓이 기준 (Φ_d) — 두 기준을 화면 글에 붙임 (등록 preregistration.md 56–57 · 76–77 행 · 결정안 34–36 행)
    src("s11_src", "저희 계산 · 무른 원판 64개 · 2026-12-03~05 · 채움 0.86 · 0.90 (처음 원판 넓이 기준) × 출발 배치 셋 × 격자 셋 · "
        "개발 자료", k3 + "+0.2"),
])
_BX0, _BX1 = 700, 1300     # 채움 축 0.90 → 1.00


def _bx(v):
    return _BX0 + (v - 0.90) / 0.10 * (_BX1 - _BX0)


SHOT("s11c", k4, [
    head("s11_head3", "같은 압력에서 채움 순서 · 변형된 넓이 기준 · 앞선 연구와 견주기", k4 + "+0.1"),     # (S4 r6 · #5)
    chip("s11_o1", 960, 300, "알갱이별 (마찰 0)  >  알갱이별 (마찰 0.5)  >  한 덩어리", k4 + "~순서도", size=28),
    text("s11_o2", 960, 360, "9 경우 모두 같은 순서", k4 + "~아홉", size=26, color="indigo"),
    # 그리는 순서 = 목록 순서 → 띠 (뒤에 나오지만) 를 점 · 기준선보다 먼저 둔다 (띠가 덮지 않게)
    rect("s11_band", (_bx(0.94) + _bx(1.00)) / 2, 600, _bx(1.00) - _bx(0.94), 70, k5b + "~저희가", fill="lavfill",
         stroke=None),
    text("s11_bandt", (_bx(0.94) + _bx(1.00)) / 2, 520, "저희가 미리 정한 띠 0.94–1.00", k5b + "~영 점 구사", size=24,
         color="indigo"),
    line("s11_bax", [(_BX0, 600), (_BX1, 600)], k5 + "~계산은", sw=3, dur=0.4),
    dots("s11_ours", [(_bx(0.9474), 600, 11), (_bx(0.9535), 588, 11), (_bx(0.9541), 612, 11)], k5 + "~영 점", fill="ink",
         stagger=0.15),
    text("s11_ourt", _bx(0.951), 660, "저희 · 격자 20칸 · 마찰 0", k5 + "~영 점", size=22, color="grey"),
    text("s11_t90", _BX0, 640, "0.90", k5 + "~계산은", size=22, color="grey"),
    text("s11_t100", _BX1, 640, "1.00", k5 + "~계산은", size=22, color="grey"),
    line("s11_ref", [(_bx(0.97), 552), (_bx(0.97), 648)], k5b + "~앞선", color="indigo", sw=3, dash=[6, 5], dur=0.3),
    text("s11_reft", _bx(0.97), 700, "앞선 연구 ≈ 0.97", k5b + "~앞선", size=22, color="indigo"),
    chip("s11_conv", 960, 760, "값 = 격자마다 움직임 (수렴 전) · 순서 · 방향 = 그대로", k6 + "~격자를", size=26),
    rect("s11_ohl", 960, 300, 900, 64, k6 + "~순서와", fill=None, stroke="indigo", sw=4, dash=[12, 8]),
    src("s11_src2", "저희 계산 · 2026-12-05 · 채움 순서 = 같은 압력에서 · 띠 = 저희가 미리 정함 (앞선 연구 값 둘레)", k4 + "+0.2",
        y=852),
    src("s11_src3", "앞선 연구 ≈ 0.97 = Cárdenas-Barrantes 외 · Phys. Rev. E 102 (2020) 032904 · 그림 3a 삽도 판독 · "
        "2D 초탄성 원판 · 마찰 0", k5b + "~앞선", y=886),
])

# ============================================================================
# S12  결 — 단단한 활물질 목표 80 % 층: 가를 수 없었다 · 2D 를 마쳤다 (우리 데이터 장면 s17)
# ============================================================================
scene("s12", "단단한 활물질이 많으면 — 가를 수 없었다")
# (S4 r6 · S9c EP04-101 (Codex P1) · 1저자 12-16 Q1 "권고대로" · 뜻 고침 = 1저자가 정한 문안 그대로) 80 % 는 이 층의 실제 값이 아니라
# 배정의 목표 (고체 원판 면적 합 가운데 활물질 · 등록 preregistration.md 29 행 '목표 kappa_target 에 가장 가깝도록') — 실제 =
# 79.22 · 79.46 · 79.60 % (출발 배치 303 · 101 · 202 · result.json kappa_actual) → '목표' 한 낱말 · 앞머리 · 끝말 그대로
l1 = L("실제 양극에 가깝게, 단단한 활물질 넓이를 80 % 목표로 잡은 알갱이 층도 눌렀다 뗐어요.",
       say="실제 양극에 가깝게, 단단한 활물질 넓이를 팔십 퍼센트 목표로 잡은 알갱이 층도 눌렀다 뗐어요.",
       caps=["실제 양극에 가깝게", "단단한 활물질 넓이를", "80 % 목표로 잡은 알갱이 층도", "눌렀다 뗐어요"], pause=0.4)
l2 = L("판을 올리면, 두 계산 모두 조금씩 되돌아오는데요.",
       caps=["판을 올리면", "두 계산 모두 조금씩 되돌아오는데요"], pause=0.4)
l3 = L("이 출발 배치 하나만 보면, 두 방식의 되돌아옴이 달라 보입니다.",
       caps=["이 출발 배치 하나만 보면", "두 방식의 되돌아옴이 달라 보입니다"], pause=0.4)
l4 = L("하지만 출발 배치 셋으로 보면, 방향을 가를 수 없었어요.",
       caps=["하지만 출발 배치 셋으로 보면", "방향을 가를 수 없었어요"], pause=0.4, emph=["가를 수 없었어요"])
l5 = L("둘은 오차 범위 안이었고, 하나는 판정을 미뤘거든요.",
       caps=["둘은 오차 범위 안이었고", "하나는 판정을 미뤘거든요"], pause=0.4)
l6 = L("같다는 뜻이 아니라, 이 크기의 계산으로는 갈리지 않았다는 뜻입니다.",
       caps=["같다는 뜻이 아니라", "이 크기의 계산으로는", "갈리지 않았다는 뜻입니다"], pause=0.55)
# (S4 r4 · S9b 대안 A · P3-09) 옛 l07–l08b 를 "2차원은 여기서 마쳤습니다" 한 줄로 — 옛 l08 (무른 원판 64개 · 순서 · 방향 그대로) ·
# l08b (값은 수렴 전) = s11 끝 문장과 되풀이 (s15_l05 에서 다시) 라 지움.  l07 의 쉼 = 옛 l08b 의 쉼 (l09 앞 0.45 s) 그대로.
# (S4 r4c · 1저자 12-16 Q1 · 재리뷰 P2-A) "갈리지 않았다는 뜻" 바로 뒤 "2차원은 여기서 마쳤습니다" 가 '못 갈라서 마쳤다' 로 들렸다
# (마친 결정 12-06 이 층 계산 12-07 보다 앞) → 까닭은 말하지 않고 (M27 그대로) '정해 둔 끝' 만 — 1저자가 정한 문장 그대로.
l7 = L("2차원은 정해 둔 대로, 이 층 계산까지 하고 마쳤습니다.", say="이차원은 정해 둔 대로, 이 층 계산까지 하고 마쳤습니다.",
       caps=["2차원은 정해 둔 대로", "이 층 계산까지 하고 마쳤습니다"], pause=0.45, emph=["정해 둔 대로"])
CUT()       # s12_l08 · l08b (l08b = 'b' 줄이라 번호를 쓰지 않는다)
# (S4 r6 · S9c EP04-102 (Codex P1) · 1저자 12-16 Q1 "권고대로" · 뜻 고침 = 1저자가 정한 문안 그대로) 3차원은 속도장이 12 장뿐
# (활물질 16 개 = 4 장 · 전해질 2555 개 = 8 장 · 기록 w1d JSON n_fields · k_am · k_se) 이고 처음 배치에서 가까운 알갱이끼리만 장을
# 가른다 (scripts/suyoung_3d_am_benchmark.py · 그래프 색칠 cutoff_extra 0.5 · 색 = 장 번호) — 앞 s09 의 2차원 '알갱이마다 속도장
# 따로' 와 같은 말로 이어져 3차원도 알갱이마다 제 장이 있는 것처럼 들렸다 → '처음에 가까이 있던 알갱이끼리 … 구분' (이후 접촉에서
# 늘 갈린다고 하지 않음) · 앞머리 '그리고 3차원은' · 끝말 그대로 · '처음' = 낱말 검사 예외 한 자리 (아래 BANNED_WORD_OK)
l9 = L("그리고 3차원은, 처음에 가까이 있던 알갱이끼리 속도장을 구분하는 방식으로 계산하고 있어요.",
       say="그리고 삼차원은, 처음에 가까이 있던 알갱이끼리 속도장을 구분하는 방식으로 계산하고 있어요.",
       caps=["그리고 3차원은", "처음에 가까이 있던 알갱이끼리", "속도장을 구분하는 방식으로", "계산하고 있어요"], pause=1.2)

clip("clip_s17", "assets/s17_press_release.mp4", l1 + "+0.0", dest=CROP[:2], shot="s12a", crop=CROP)
SHOT("s12a", l1, [
    image("s12_base", "assets/s17_end_crop.png", CROP_CX, CROP_CY, l1 + "+0.0", dur=0.2),
], pre=0.3)
# 클립 끝 그림 (l04 무렵) 에 '배치 셋으로는 방향을 가를 수 없었다 …' 가 이미 구워져 있다 → 새 샷은 l05 부터 (S4 r1 · S3 P2-04)
_SEEDS = [(640, "배치 ① · 앞 영상", "오차 범위 안", l5 + "~둘은"), (960, "배치 ②", "오차 범위 안", l5 + "~둘은+0.25"),
          (1280, "배치 ③", "판정 미룸", l5 + "~하나는")]
_seed_el = []
for k, (x, name, verdict, at) in enumerate(_SEEDS):
    _seed_el.append(text(f"s12_sn{k}", x, 400, name, at, size=24, color="grey", weight="semibold"))
    if verdict == "판정 미룸":
        _seed_el.append(chip(f"s12_sv{k}", x, 470, verdict, at, size=30, color="grey", stroke="grey"))
    else:
        _seed_el.append(chip(f"s12_sv{k}", x, 470, verdict, at, size=30, color="indigo", stroke="indigo"))
# (S4 r5 · S9b r4c3 P2-2 · 1저자 12-16 "권고대로해" · 화면만) 옛 s12c ('2차원을 마치며' · 거의 빈 화면 9.3 s · 2 → 3차원 이음목) 를
# 없애고 합친다 — l07 = 이 샷 (출발 배치 셋 결과) 위 · l09 = 다음 장 s13a (3차원 상자 그리기) 머리.  말 · 음성 시각 = 그대로.
# 옛 머리 글 '2차원을 마치며' 는 샷과 함께 뺌 (말 l07 이 같은 뜻) · 출처 줄 s12_src = l07 에 이 샷 둘째 줄로 · 글 = 화면에 있는 것만
# (옛 글의 '격자 12 · 16 · 20칸 · 24칸 미측정 · 수렴 전' = r4 에서 뺀 격자 사다리 그림의 말 → 뺌 · '수렴 전' = s11c 칩 · s15_l05 · s15b)
SHOT("s12b", l5, [
    head("s12_head0", "출발 배치 셋 — 두 방식의 되돌아옴", l5 + "+0.1"),
    *_seed_el,
    text("s12_dir", 960, 640, "방향 = 가를 수 없음 (같다는 뜻 아님)", l6 + "~같다는", size=32, color="ink"),
    rect("s12_hl", 960, 640, 700, 64, l6 + "~같다는+0.3", fill=None, stroke="indigo", sw=4, dash=[12, 8]),
    # (S4 r6 · EP04-101 · 1저자 12-16 Q1) '활물질 80 % 층' → 분모 (고체 원판 면적) 와 '목표' 를 붙임 (1저자가 정한 글 그대로)
    src("s12_src0", "저희 계산 · 고체 원판 면적 기준 · 활물질 목표 80 % · 2026-12-07 · 출발 배치 셋 × 두 방식 × 격자 12 · 16칸 · "
        "개발 자료 · 2차원 상대 비교", l5 + "+0.2", y=852),
    src("s12_src", "저희 계산 · 2D를 마친 결정 · 2026-12-06", l7 + "+0.2", y=886),
], pre=0.3)

# ============================================================================
# S13  결 — 지금 3D: 상자 하나, 전해질은 아직 동그라미 (우리 데이터 장면 s20)
# ============================================================================
scene("s13", "지금 3차원 — 전해질은 아직 동그라미")
m1 = L("지금 그 3차원 계산입니다.", say="지금 그 삼차원 계산입니다.", caps=["지금 그 3차원 계산입니다"], pause=0.35,
       emph=["삼차원"])
m2 = L("상자는 가로세로 20, 높이 18 µm예요.",
       say="상자는 가로세로 이십, 높이 십팔 마이크로미터예요.",
       caps=["상자는 가로세로 20", "높이 18 µm예요"], pause=0.3, speed=0.93)
m2b = L("거기에 지름 6 µm 활물질 16개를 넣었어요.",
        say="거기에 지름 육 마이크로미터 활물질 열여섯 개를 넣었어요.",
        caps=["거기에 지름 6 µm 활물질", "16개를 넣었어요"], pause=0.35, speed=0.93, part="b")
m3 = L("그 사이를, 지름 1 µm 전해질 알갱이 2555개가 채웁니다.",
       say="그 사이를, 지름 일 마이크로미터 전해질 알갱이 이천오백오십오 개가 채웁니다.",
       caps=["그 사이를", "지름 1 µm 전해질 알갱이", "2555개가 채웁니다"], pause=0.35, speed=0.93)
m4 = L("300 MPa까지 누른 뒤 판을 올리고, 단면을 잘라 봤어요.",
       say="삼백 메가파스칼까지 누른 뒤 판을 올리고, 단면을 잘라 봤어요.",
       caps=["300 MPa까지 누른 뒤 판을 올리고", "단면을 잘라 봤어요"], pause=0.4)
# (S4 r4 · S9b P3-01) 옛 l08 "그리고 이 값은 판정에 쓰지 않는 개발 자료예요" (장 끝 한정) 를 값 앞으로 옮김 → 장이 '아직 동그라미' 로 끝난다
# (S4 r4c · 재리뷰 P3-5) 공통 한정 s08_l03b ('저희 값은 모두 … 개발 자료') 를 거의 같은 꼴로 되풀이해 '여기 것만 따로?' 로
# 들릴 수 있었다 → 이 장에만 붙는 '판정에 쓰지 않음' 만 ('개발 자료' = 공통 한정 + 클립에 구운 표지 그대로) · 점선 상자 앵커 '판정에' 그대로
m4b = L("이 3차원 값은, 판정에도 쓰지 않아요.", say="이 삼차원 값은, 판정에도 쓰지 않아요.",
        caps=["이 3차원 값은", "판정에도 쓰지 않아요"], pause=0.4, part="b")
m5 = L("칸으로 센 빈틈은 눌린 상태 27.8 %, 판을 올린 뒤 34.7 %였습니다.",
       say="칸으로 센 빈틈은 눌린 상태 이십칠 점 팔 퍼센트, 판을 올린 뒤 삼십사 점 칠 퍼센트였습니다.",
       caps=["칸으로 센 빈틈은", "눌린 상태 27.8 %", "판을 올린 뒤 34.7 %였습니다"], pause=0.45, speed=0.92, emo="강조")
m6 = L("그런데 전해질 알갱이는, 아직 거의 동그라미 그대로예요.",
       caps=["그런데 전해질 알갱이는", "아직 거의 동그라미 그대로예요"], pause=0.4, emph=["동그라미"])
m7 = L("찌그러져 틈을 메운 단면, 모양 몫을 보여 줄 그림은 아직 아닙니다.",
       caps=["찌그러져 틈을 메운 단면", "모양 몫을 보여 줄 그림은 아직 아닙니다"], pause=0.95, emph=["모양 몫"])
# 옛 l08 = 위 l04b 로 옮김 (마지막 줄이라 번호 밀림 없음) · l07 의 쉼 = 옛 l08 의 장 끝 쉼 0.95 s

# (S4 r5 · P2-2) 이 샷 = 앞 장의 l09 "그리고 3차원은, …" 부터 (옛 s12c 를 합침 · 말 · 음성 시각 그대로) — 상자 그리기 = l09 첫머리
# (옛 = l01 + 0.3 · 0.5 · 0.6 → l09 + 같은 값 · 같은 차례 · 간격) · 옛 s12c 칩 s12_next = 이 샷으로 옮김 (글 · 자리 · 나옴 그대로) ·
# 나감 = l01 첫머리 (같은 자리 y 760 에 l02 의 s13_dim 이 들어오기 전 · 같은 그림이 5 s 넘지 않게).  장 번호 '13 / 16' 은 이 샷
# 첫머리 (= l09 앞 쉼) 에 뜬다.
_box = [line("s13_b1", [(760, 380), (1160, 380), (1160, 700), (760, 700), (760, 380)], l9 + "+0.3", sw=3, dur=0.6),
        line("s13_b2", [(760, 380), (860, 300), (1260, 300), (1160, 380)], l9 + "+0.5", sw=3, dur=0.5),
        line("s13_b3", [(1260, 300), (1260, 620), (1160, 700)], l9 + "+0.6", sw=3, dur=0.4)]
_am16 = [(830, 470, 46), (960, 450, 46), (1090, 480, 46), (880, 600, 46), (1020, 610, 46), (1110, 640, 40)]
SHOT("s13a", l9, [
    head("s13_head", "3차원 상자 (개념 그림)", l9 + "+0.1"),
    *_box,
    # (S4 r6 · EP04-102 · 1저자 12-16 Q1) 글 = 1저자가 정한 글 그대로 (한 줄 · 폭 838 px) · 나옴 = 새 말의 '처음에' (옛 낱말
    # '알갱이마다' 가 말에서 빠짐 · 같은 자리 · 크기 · 나감 m1 첫머리 그대로)
    chip("s12_next", 960, 760, "3차원 → 처음 이웃한 알갱이끼리 속도장 구분 · 먼 알갱이는 장을 같이 씀", l9 + "~처음에", size=30,
         out=m1 + "+0.0"),
    *[am(f"s13_am{i}", x, y, r, m2b + f"~활물질+{0.08 * i:.2f}") for i, (x, y, r) in enumerate(_am16)],
    dots("s13_se", scatter(70, (775, 395, 1145, 690), 8, seed=13, avoid=_am16, mind=2.1), m3 + "~전해질", fill="indigo",
         stagger=0.01),
    text("s13_dim", 960, 760, "20 × 20 × 18 µm · 활물질 16개 (지름 6 µm) · 전해질 2555개 (지름 1 µm)", m2 + "~가로세로",
         size=24, color="grey"),
    src("s13_src", "저희 계산 · 3D 물질점법 상자 · 2026-12 · 그림은 개념 · 알갱이 수는 줄여 그림", m2 + "+0.1"),
], pre=0.4)
# (S8 r4c · 본 세션 12-16 결정) 점선 상자 s13_tagbox (닻 m4b '판정에') 가 클립 아래에 그려져 클립이 끝난 뒤에야 보였다 (4.1 s 늦음)
# → 클립을 두 조각으로 얹어 오른쪽 위 표지 칩 자리 (x ≥ 1400 · y < 160 = 클립에 구운 '개발 자료 · 판정에 쓰지 않음' 칩 · 데이터 없음) 만
#   비운다 — 그 자리는 렌더러가 깐 끝 그림 (같은 칩) 위에 점선 상자가 제때 보인다.  글 · 시각 · 음성 · 다른 개체 = 그대로
clip("clip_s20", "assets/s20_3d_section.mp4", m4 + "+0.0", dest=[CROP[0], 160], shot="s13b",
     crop=[CROP[0], 160, CROP[2], CROP[1] + CROP[3] - 160])
clip("clip_s20_top", "assets/s20_3d_section.mp4", m4 + "+0.0", dest=CROP[:2], shot="s13b",
     crop=[CROP[0], CROP[1], 1400 - CROP[0], 160 - CROP[1]])
SHOT("s13b", m4, [
    image("s13_base", "assets/s20_end_crop.png", CROP_CX, CROP_CY, m4 + "+0.0", dur=0.2),
    circle("s13_r1", 540, 410, 44, m6 + "~동그라미", fill=None, stroke="ink", sw=4, dash=[8, 6]),
    # 동그라미 = 끝 그림의 전해질 (보라) 알갱이 중심 — r3 는 회색 활물질 원판 안이었고 (재리뷰 RR1-P2-01) r2 는 중심이 빈 곳 ·
    # 회색 31 % 였다 → 둘 다 보라 알갱이 중심으로 (원 안 화소 셈 = review/s4_fix_r2_20261215.md · S4 r2)
    circle("s13_r2", 833, 490, 36, m6 + "~동그라미+0.2", fill=None, stroke="ink", sw=4, dash=[8, 6]),
    circle("s13_r3", 809, 682, 28, m6 + "~동그라미+0.4", fill=None, stroke="ink", sw=4, dash=[8, 6]),
    rect("s13_hl", 1430, 722, 300, 96, m7 + "~찌그러져", fill=None, stroke="indigo", sw=4, dash=[12, 8]),
    rect("s13_tagbox", 1556, 123, 296, 54, m4b + "~판정에", fill=None, stroke="indigo", sw=3, dash=[10, 7]),
    # 표지 = 클립에 구운 '개발 자료 · 판정에 쓰지 않음' (12-15 다시 렌더 · prep_assets.py 가 새 sha256 만 받는다) — 덧얹은 표지는 뺐다
], pre=0.35)

# ============================================================================
# S14  결 — 반 칸 옮겼더니 6 %: 차이를 셋으로 나눴다 (12-09 단계 0 · 길 (ii))
# ============================================================================
scene("s14", "반 칸 옮겼더니 — 차이를 세 몫으로")
n1 = L("3차원에서는, 계산 자체를 믿을 수 있는지부터 보고 있어요.",
       say="삼차원에서는, 계산 자체를 믿을 수 있는지부터 보고 있어요.",
       caps=["3차원에서는", "계산 자체를 믿을 수 있는지부터", "보고 있어요"], pause=0.35, emph=["믿을 수"])
n2 = L("같은 계산을 바둑판에 대해 반 칸 옮겨서 돌리면, 같은 답이 나올까요?",
       caps=["같은 계산을 바둑판에 대해", "반 칸 옮겨서 돌리면", "같은 답이 나올까요?"], pause=0.6, emo="궁금",
       emph=["반 칸"])
n3 = L("이온이 지나가기 어려운 정도, 수송 tortuosity를 보니 약 6 % 달랐습니다.",
       say="이온이 지나가기 어려운 정도, 수송 토투오시티를 보니 약 육 퍼센트 달랐습니다.",
       caps=["이온이 지나가기 어려운 정도", "수송 tortuosity를 보니", "약 6 % 달랐습니다"], pause=0.35, emph=["육 퍼센트"],
       memo="tortuosity = 토투오시티 (읽는 법 사전 후보)")
n4 = L("미리 정한 기준이 5 %였으니, 조금 넘은 거예요.", say="미리 정한 기준이 오 퍼센트였으니, 조금 넘은 거예요.",
       caps=["미리 정한 기준이 5 %였으니", "조금 넘은 거예요"], pause=0.4)
# (S4 r4 · S9b P2-2 대안 A) 옛 l05–l11 = 순서와 무관한 두 문장 (l05 · l09) 만 남김 — 새 낱말 (재는 창 · 칠하는 위치) 과 규칙 이야기
# (l10 · l11) 를 결론 앞에서 덜어냄.  지운 번호 l06 · l07 · l08 · l10 · l11 = CUT (뒤 번호 그대로).  숫자 · 출처 줄 = 그대로
# (48 · −17 % = 화면 막대 · 출처 줄만 · 69 % = 말 그대로).  l05 끝말 '봤습니다' → '봤어요' = '~니다' 세 연속 (l05 · l09 · l11b) 피함.
n5 = L("그래서 이 차이를, 세 몫으로 나눠 봤어요.", caps=["그래서 이 차이를", "세 몫으로 나눠 봤어요"], pause=0.4,
       emph=["세 몫"])
CUT()       # s14_l06 (미리 정한 순서 · 재는 창 48 % → 화면 막대만)
CUT()       # s14_l07 (재는 창 ↔ 실제 아래판 → 화면 글 s14_fl 은 l11b 에)
CUT()       # s14_l08 (칠하는 위치 · 순서를 바꾸면 방향 → 화면 막대 · 둘째 출처 줄만)
# (S4 r4c · 재리뷰 P3-3 ㄱ) '어느 순서' 가 풀이 없이 처음 나왔다 (나누는 순서가 있다는 옛 l06 · l08 을 지움) → "나누는 순서를
# 바꿔도" (뜻 같음 · 순서와 무관한 결론 그대로) · 이 줄 앵커 (`s14_nvs` · `s14_any` · `s14_src3`) = '어느' → '순서를'
n9 = L("나누는 순서를 바꿔도, 가장 큰 몫 약 69 %는 계산이 실제로 다르게 흘러간 몫이었습니다.",
       say="나누는 순서를 바꿔도, 가장 큰 몫 약 육십구 퍼센트는 계산이 실제로 다르게 흘러간 몫이었습니다.",
       caps=["나누는 순서를 바꿔도", "가장 큰 몫 약 69 %는", "계산이 실제로 다르게 흘러간 몫이었습니다"], pause=0.5,
       emph=["순서를 바꿔도", "육십구"])
CUT()       # s14_l10 (미리 정한 규칙)
CUT()       # s14_l11 (규칙으로는 정하지 못함)
# (S4 r4 · S9b P2-1 대안 A) s08 의 판 처리를 되받는 한 마디.  3차원의 아래판 · 윗판 고침 (길 ii) 과 원판 시험의 판 처리를 잇는
# 기록은 없다 (고침 기록 r4 §3).  (S4 r4c · 1저자 12-16 Q2 · 재리뷰 P2-B) r4 의 "판 처리는 원판 시험에서도 의심했던 곳인데, …" 는
# 결정 바로 앞 '~인데' 가 동기로 들리고 같은 순간 화면 글 (3차원 아래판 증상) 이 떠 두 문제가 묶였다 → 잇는 기록이 없음을 말로
# (M24 문구를 대신함 · 1저자가 정한 문장 그대로 · 화면 글 `s14_fl` · `s14_why` 그대로).
n11b = L("원판 시험 때와 같은 문제인지는 모르지만, 저희는 아래판과 윗판 처리부터 고치기로 했습니다.",
         caps=["원판 시험 때와", "같은 문제인지는 모르지만", "저희는 아래판과 윗판 처리부터", "고치기로 했습니다"], pause=1.0,
         part="b", emph=["모르지만", "처리부터"])

_gr = []
for i in range(6):
    _gr.append(line(f"s14_ga{i}", [(620 + 50 * i, 340), (620 + 50 * i, 640)], n1 + "+0.3", color="inkdim", sw=2, dur=0.3))
    _gr.append(line(f"s14_gb{i}", [(1145 + 50 * i, 340), (1145 + 50 * i, 640)], n2 + "~반", color="inkdim", sw=2, dur=0.3))
for j in range(7):
    _gr.append(line(f"s14_ha{j}", [(620, 340 + 50 * j), (870, 340 + 50 * j)], n1 + "+0.3", color="inkdim", sw=2, dur=0.3))
    _gr.append(line(f"s14_hb{j}", [(1145, 365 + 50 * j), (1395, 365 + 50 * j)], n2 + "~반", color="inkdim", sw=2, dur=0.3))
SHOT("s14a", n1, [
    head("s14_head", "같은 3차원 계산 — 원래 자리 ↔ 반 칸 옮김", n1 + "+0.1"),
    *_gr,
    rect("s14_A", 745, 490, 200, 240, n1 + "~믿을", fill="lavfill", stroke="indigo", sw=3, opacity=0.8),
    rect("s14_B", 1270, 490, 200, 240, n2 + "~반", fill="lavfill", stroke="indigo", sw=3),
    text("s14_At", 745, 690, "원래 자리", n1 + "~믿을", size=26),
    text("s14_Bt", 1270, 690, "반 칸 옮김", n2 + "~반", size=26, color="indigo"),
    line("s14_ar", [(900, 490), (1110, 490)], n2 + "~옮겨서", sw=3, arrow="end", dur=0.4),
], pre=0.4)
_WB = 640
_WH = 34.0       # 1 % = 34 px
SHOT("s14b", n3, [
    head("s14_head2", "수송 tortuosity 차이 (원래 ↔ 반 칸)", n3 + "+0.1"),
    line("s14_axis", [(700, _WB), (1220, _WB)], n3 + "+0.2", sw=3, dur=0.4),
    bar("s14_bar", 960, _WB, 180, 5.97 * _WH, n3 + "~육"),
    number("s14_n", 960, _WB - 5.97 * _WH - 30, 6.0, n3 + "~육", unit="%", decimals=1, size=72),
    # (S4 r4 · S9b 빈 화면 9 = Q1 처분: l03 · l04 가 남아 빈 화면이 남으므로) 틀 (축 · 기준 5 % 선) = 샷 첫머리 · 막대만 "육" 에
    line("s14_th", [(700, _WB - 5 * _WH), (1220, _WB - 5 * _WH)], n3 + "+0.3", color="ink", sw=2, dash=[10, 8], dur=0.5),
    text("s14_tht", 1240, _WB - 5 * _WH, "미리 정한 기준 5 %", n3 + "+0.3", size=24, align="left"),
    text("s14_def", 960, 720, "수송 tortuosity = 고체전해질 몫 × 고유 전도도 ÷ 실제 전도도 (제곱근 아님)", n3 + "~토투오시티",
         size=22, color="grey", weight="semibold"),
    src("s14_src", "저희 계산 · 3D 원래 자리 ↔ 반 칸 옮김 한 짝 · 2026-12-08 · 차이 = |원래 − 옮김| ÷ 원래 · 개발 자료",
        n3 + "+0.2", y=852),
    # (S4 r6 · S9c #2 = Codex EP04-205 · agy EP04R5-P2-02 · 화면만) 말에 없는 49 자 한정이 l04 '조금' 에 나와 1.16 s 만 보였다 →
    # 6.0 % 와 함께 (막대 · 숫자와 같은 닻 l03 '육' · 글 · 자리 그대로)
    src("s14_src1", "같은 입력의 앞선 실행은 4.4 % — 기준 5 % 가 두 실행 사이 (기준 근처의 값)", n3 + "~육", y=886),
])
_ZB = 700        # 0 % 선
_ZH = 4.0        # 1 % = 4 px
_xw, _xv, _xd = 760, 960, 1160
# (S4 r4 · S9b P2-2 = "세 몫 그림 · 규칙 그림 = 빠지거나 한 장으로") 세 몫 그림 + 결정 = 한 장 (옛 s14d 의 규칙 칩 둘 · 답 글 = 뺌 ·
# 결정 칩은 아래 칩 자리로).  막대 · 숫자 · 머리 글 · 출처 줄 두 줄 = 글 · 값 그대로 (화면 시각만 바뀜).
# 빈 화면 10 (Q1 처분: 세 몫 그림이 남으므로) = 세 칸 이름 + 0 선 = 샷 첫머리 · 막대는 "세 몫" · "육십구" 에.
# (S4 r5 · S9b r4c3 P3-2 · 1저자 12-16 · 화면만) 강조색 = 말하는 69 % 막대 · 숫자 (남보라) · 말하지 않는 48 % 막대 = 흐리게
# (남보라의 흐린 색 lav · −17 % 막대와 같은 색) · 말이 닿지 않는 화면 글 = 이 편의 버금 글 색 (회색) — 48 % 숫자 · 두 칸 이름 ·
# '반 칸 옮겨도 …' (옛 남보라 · 검정).  이미 회색 작은 글인 '순서에 따라 + / −' · '규칙으로 못 정해 저희가 고름' · −17 % 숫자 = 그대로 ·
# 칩 s14_any = 말하는 반 (흐름 몫 ≈ 69 %) 과 말하지 않는 반 (창 몫 < 절반) 이 한 개체라 그대로 (나누면 표지 글이 바뀜).
# 글 · 값 · 자리 · 시각 = 그대로 (색만).
SHOT("s14c", n5, [
    head("s14_head3", "6 % 차이를 세 몫으로 (미리 정한 순서 · 합 = 100 %)", n5 + "+0.1"),
    line("s14_z", [(640, _ZB), (1400, _ZB)], n5 + "+0.2", sw=3, dur=0.4),
    bar("s14_w", _xw, _ZB, 130, 47.7 * _ZH, n5 + "~세 몫", fill="lav"),
    number("s14_nw", _xw, _ZB - 47.7 * _ZH - 22, 48, n5 + "~세 몫", unit="%", size=48, color="grey"),
    text("s14_lw", _xw, _ZB + 34, "재는 창의 자리", n5 + "+0.3", size=24, color="grey"),
    rect("s14_v", _xv, _ZB - 47.7 * _ZH + 16.5 * _ZH / 2, 130, 16.5 * _ZH, n5 + "~세 몫+0.25", fill="lav", stroke=None),
    number("s14_nv", _xv, _ZB - 47.7 * _ZH - 22, -17, n5 + "~세 몫+0.25", unit="%", size=48, color="grey", start=0.0,
           anim="fade", display="−17"),        # 마이너스 기호 (S3 P3-14)
    text("s14_nvs", _xv, _ZB - 47.7 * _ZH - 70, "순서에 따라 + / −", n9 + "~순서를", size=20, color="grey",
         weight="semibold"),
    text("s14_lv", _xv, _ZB + 34, "칸에 칠하는 위치", n5 + "+0.4", size=24, color="grey"),
    rect("s14_d", _xd, _ZB - (31.2 + 68.8) * _ZH + 68.8 * _ZH / 2, 130, 68.8 * _ZH, n9 + "~육십구", fill="indigo",
         stroke=None),
    number("s14_nd", _xd, _ZB - 100 * _ZH - 22, 69, n9 + "~육십구", unit="%", size=48, color="indigo"),
    text("s14_ld", _xd, _ZB + 34, "계산이 다르게 흘러감", n5 + "+0.5", size=24),
    text("s14_fl", 1440, 440, "반 칸 옮겨도\n실제 아래판은 그대로", n11b + "+0.2", size=26, color="grey", line_gap=1.35,
         align="left"),
    chip("s14_any", 960, 790, "어느 순서로 나눠도: 흐름 몫 ≈ 69 % (가장 큼) · 창 몫 < 절반 (16–48 %)", n9 + "~순서를", size=24,
         color="indigo", stroke="indigo", out=n11b + "~아래판과"),
    # 결정 줄 = 칩 + 바로 붙은 작은 글 (틈 18 px · 칩 폭 446.5 + 18 + 글 폭 226.4 = 690.8 · 가운데 960 · Pretendard 로 잼)
    # 작은 글 = 결정의 까닭 (말에는 넣지 않음 · M23 · 1저자 12-16 Q2 — 승인 문구의 '1저자' 는 공개판 화면 내부 낱말 규칙 (12-08) 으로 '저희')
    chip("s14_dec", 838, 790, "결정: 아래판 · 윗판 처리부터 고침", n11b + "~아래판과", size=32, color="indigo", stroke="indigo"),
    text("s14_why", 1079, 790, "규칙으로 못 정해 저희가 고름", n11b + "~아래판과+0.4", size=20, color="grey", weight="semibold",
         align="left"),
    src("s14_src2", "저희 계산 · 몫 나눔 · 2026-12-09 · 한 짝 · 저장 상태 여덟 · 보고용 값 (판정 아님) · 개발 자료", n5 + "+0.2",
        y=852),
    src("s14_src3", "막대 = 미리 정한 순서 (창 먼저) 의 값 · 순서를 바꾸면 창 16 % · 칠하기는 부호가 바뀜 (역순 값 = ±반 칸 이동이 같다는 가정 아래) · "
        "흐름 몫은 같음", n9 + "~순서를", y=886),
])

# ============================================================================
# S15  결 — 그래서 지금 말할 수 있는 것 (검증 사다리)
# ============================================================================
scene("s15", "지금 말할 수 있는 것")
o1 = L("이제, 오늘의 질문으로 돌아가 볼게요.", caps=["이제 오늘의 질문으로 돌아가 볼게요"], pause=0.4)
o2 = L("문헌은, 무른 고체전해질이 눌린 만큼은 대부분 남고, 결정 속 흔적도 남는다고 봤습니다.",
       caps=["문헌은 무른 고체전해질이", "눌린 만큼은 대부분 남고", "결정 속 흔적도 남는다고 봤습니다"], pause=0.4,
       emph=["대부분 남고"])
o2b = L("압력을 뺀 뒤 찍은 단면 사진에서도, 고체전해질 조각이 모양이 바뀐 채 맞물린 모습이 보였고요.",
        caps=["압력을 뺀 뒤 찍은 단면 사진에서도", "고체전해질 조각이 모양이 바뀐 채", "맞물린 모습이 보였고요"], pause=0.45,
        part="b", emph=["모양이 바뀐 채"])
o3 = L("그래서 남는 것은 자리냐 모양이냐 하나가 아니라, 둘 다로 봅니다.",
       caps=["그래서 남는 것은", "자리냐 모양이냐 하나가 아니라", "둘 다로 봅니다"], pause=0.45, emph=["둘 다로"])
o3b = L("모양 몫까지 따라가려면, 물질점법 같은 계산이 필요하고요.",
        caps=["모양 몫까지 따라가려면", "물질점법 같은 계산이 필요하고요"], pause=0.45, part="b")
o4 = L("저희 계산은 2차원 무른 원판에서, 두 방식의 되돌아옴과 압력이 갈릴 수 있다는 데까지 왔습니다.",
       say="저희 계산은 이차원 무른 원판에서, 두 방식의 되돌아옴과 압력이 갈릴 수 있다는 데까지 왔습니다.",
       caps=["저희 계산은 2차원 무른 원판에서", "두 방식의 되돌아옴과 압력이", "갈릴 수 있다는 데까지 왔습니다"], pause=0.4)
o5 = L("값은 아직 수렴 전이고, 3차원은 차이가 어디서 오는지 나눠 보는 단계예요.",
       say="값은 아직 수렴 전이고, 삼차원은 차이가 어디서 오는지 나눠 보는 단계예요.",
       caps=["값은 아직 수렴 전이고", "3차원은 차이가 어디서 오는지", "나눠 보는 단계예요"], pause=0.45)
o6 = L("전해질이 찌그러져 틈을 메운 단면은, 저희 계산에서 아직 나오지 않았습니다.",
       caps=["전해질이 찌그러져 틈을 메운 단면은", "저희 계산에서 아직 나오지 않았습니다"], pause=0.45, emph=["아직"])
o7 = L("다음은 고친 3차원 계산, 그리고 찌그러진 단면을 실험 단면과 견주는 일입니다.",
       say="다음은 고친 삼차원 계산, 그리고 찌그러진 단면을 실험 단면과 견주는 일입니다.",
       caps=["다음은 고친 3차원 계산", "그리고 찌그러진 단면을", "실험 단면과 견주는 일입니다"], pause=0.95)

# (S4 r5 · S9b r4c3 P3-5 · 1저자 12-16 · 화면만) '오늘의 질문으로 돌아가' 동안 s01c 의 질문 그림 (자리가 바뀜? · ? · 모양이 바뀜?) 을
# 잠깐 다시 — 귀로 돌아오는 질문이 눈으로도 돌아오게.  s01c 와 같은 글 · 자리 · 꼴의 새 개체 (keep 은 그 사이 장에도 살려 두므로 쓰지
# 않음) · 나옴 = l01 + 0.3 (이 편의 첫 그림 자리 · '질문으로 돌아가' 내내 보이게 · 샷 머리 빈칸 0.5 s 안) · 나감 = l02 첫머리
# (왼쪽 '문헌이 본 것' 이 들어올 때).  처음 알갱이 (점선 s15_o) 는 같은 자리 둘레라 질문 그림이 나간 뒤 (l02 + 0.3) 로 —
# 옮김 화살표 · 납작 = 그대로 그 낱말에.
_QAT, _QOUT = o1 + "+0.3", o2 + "+0.0"
_q15 = [
    circle("s15_qq", 960, 470, 56, _QAT, fill=None, stroke="ink", sw=2.5, dash=[9, 7], label="?", ls=48, lc="ink", anim="fade",
           out=_QOUT),
    circle("s15_qo1", 560, 470, 58, _QAT, fill=None, stroke="grey", sw=2.5, dash=[8, 6], anim="fade", out=_QOUT),
    circle("s15_qm1", 660, 520, 58, _QAT, fill="indigo", stroke=None, anim="fade", out=_QOUT),
    line("s15_qar1", [(588, 488), (628, 506)], _QAT, color="ink", sw=3, arrow="end", dur=0.4, out=_QOUT),
    text("s15_qt1", 610, 640, "자리가 바뀜?", _QAT, size=32, out=_QOUT),
    circle("s15_qo2", 1320, 470, 58, _QAT, fill=None, stroke="grey", sw=2.5, dash=[8, 6], anim="fade", out=_QOUT),
    area("s15_qm2", ellipse_pts(1320, 496, 82, 34), _QAT, fill="indigo", out=_QOUT),
    text("s15_qt2", 1320, 640, "모양이 바뀜?", _QAT, size=32, out=_QOUT),
]
SHOT("s15a", o1, [
    head("s15_head", "오늘의 질문 — 판을 올린 뒤 남는 것", o1 + "+0.1"),
    *_q15,
    text("s15_lit", 620, 330, "문헌이 본 것", o2 + "~문헌은", size=24, color="grey", weight="semibold"),
    chip("s15_e1", 620, 400, "눌린 만큼 대부분 남음 (고체전해질 펠릿)", o2 + "~대부분", size=24),
    chip("s15_e2", 620, 470, "결정 속 흔적도 남음", o2 + "~흔적도", size=24),
    chip("s15_e3", 470, 540, "뗀 뒤 단면", o2b + "~단면", size=24),
    chip("s15_e3b", 735, 540, "모양이 바뀐 채 맞물려 보임", o2b + "~맞물린", size=24, color="indigo", stroke="indigo"),
    # 처음 알갱이 (점선) = "오늘의 질문으로" 에 · 옮김 화살표 · 납작은 그 낱말에 (S4 r4 · S9b 빈 화면 11 · 화면 시각만)
    # (S4 r5 · P3-5) 나옴 = 질문 그림이 나간 뒤 (l02 + 0.3 · 같은 자리 둘레의 s15_qo2 와 겹치지 않게)
    circle("s15_o", 1240, 430, 70, o2 + "+0.3", fill=None, stroke="grey", sw=2.5, dash=[8, 6]),
    line("s15_ar", [(1270, 452), (1306, 468)], o3 + "~자리냐", sw=3, arrow="end", dur=0.3),
    area("s15_m", ellipse_pts(1350, 480, 96, 44), o3 + "~모양이냐", fill="indigo"),
    chip("s15_two", 1300, 600, "자리 몫 + 모양 몫 — 둘 다로 봄", o3 + "~둘", size=30, color="indigo", stroke="indigo"),
    text("s15_size", 1300, 660, "몫의 크기는 아직 못 가름", o3 + "~둘+0.4", size=24, color="grey"),
    # (S4 r6 · S9c #10 = agy EP04R5-P3-03 · 화면만) 27 자가 l03b '계산이' 에 나와 1.38 s 만 보였다 → l03b 첫머리 '모양' (글 · 자리 그대로)
    text("s15_need", 1300, 730, "모양을 들고 가는 계산 (물질점법 같은) 이 필요", o3b + "~모양", size=26),
    src("s15_src", "Miß 외 · ACS Appl. Mater. Interfaces 18 (2026) · p.32834 (저자 판단) · 그림 5 (압력을 뺀 뒤 찍은 단면 · "
        "흰 선 = 저자 표시) · 단일상 펠릿", o2 + "+0.2", y=852),
    src("s15_src2", "Thompson 외 · Adv. Funct. Mater. 36 (2026) e75195 · 그림 5 · 결함 = 저자 해석 · 사방에서 누름 · 약 1.1 GPa까지 "
        "감압", o2 + "~흔적도", y=886),
], pre=0.4)
_lad = [("원판 하나", "격자 흔들림을 찾음", "done"), ("2D 무른 원판", "순서 · 방향 확인 · 값은 수렴 전", "done"),
        ("3D", "차이를 몫으로 나누는 중", "now"), ("단면 그림 · 실험 비교", "다음", "next")]
_lad_el = []
for k, (t, sub, st) in enumerate(_lad):
    x = 520 + k * 300
    at = (o4 + "~저희", o4 + "~무른", o5 + "~삼차원은", o7 + "~실험")[k]
    if st == "done":      # 본 것 = 속이 찬 원 (✓ 는 '통과' 로 읽혀 뺐다 — S3 P2-09 · 2D = 마쳤다, 통과 아님)
        _lad_el.append(circle(f"s15_c{k}", x, 470, 34, at, fill="indigo", stroke=None))
    elif st == "now":
        _lad_el.append(circle(f"s15_c{k}", x, 470, 34, at, fill="lavfill", stroke="indigo", sw=4, label="…", ls=30, lc="indigo"))
    else:
        _lad_el.append(circle(f"s15_c{k}", x, 470, 34, at, fill=None, stroke="grey", sw=3, dash=[8, 6]))
    _lad_el.append(text(f"s15_t{k}", x, 550, t, at, size=26))
    _lad_el.append(text(f"s15_s{k}", x, 594, sub, at, size=20, color="grey", weight="semibold"))
    if k:
        _lad_el.append(line(f"s15_l{k}", [(x - 262, 470), (x - 38, 470)], at, color="inkdim", sw=3, dur=0.4))
SHOT("s15b", o4, [
    head("s15_head2", "어디까지 왔나 — 단계마다 본 것", o4 + "+0.1"),
    *_lad_el,
    chip("s15_none", 960, 730, "찌그러져 틈을 메운 단면 = 아직 없음", o6 + "~찌그러져", size=28, color="indigo", stroke="indigo"),
])

# ============================================================================
# S16  결 — 앞에서 표시한 알갱이로 + 끝맺음 + 끝 화면
# ============================================================================
scene("s16", "표시한 알갱이로 돌아와서")
p1 = L("앞에서 표시해 둔 알갱이를, 다시 꺼내 보겠습니다.", caps=["앞에서 표시해 둔 알갱이를", "다시 꺼내 보겠습니다"], pause=0.4)
p2 = L("판을 올린 뒤 이 알갱이에 남는 건, 옮겨진 자리와 납작해진 모양이에요.",
       caps=["판을 올린 뒤 이 알갱이에 남는 건", "옮겨진 자리와 납작해진 모양이에요"], pause=0.4)
p3 = L("밀도 숫자 하나로는, 이 두 몫을 가를 수 없습니다.", caps=["밀도 숫자 하나로는", "이 두 몫을 가를 수 없습니다"],
       pause=0.45, emph=["가를 수 없습니다"])
p4 = L("그래서 저희는, 모양을 들고 가는 계산을 한 단계씩 믿을 수 있게 다듬는 중이에요.",
       caps=["그래서 저희는", "모양을 들고 가는 계산을", "한 단계씩 믿을 수 있게", "다듬는 중이에요"], pause=0.9)
p5 = L(f"지금까지 「{TITLE}」라는 제목으로 발표했습니다.",
       say="지금까지 판을 올린 뒤, 가루에는 무엇이 남을까, 라는 제목으로 발표했습니다.",
       caps=["지금까지 「판을 올린 뒤,", "가루에는 무엇이 남을까」라는", "제목으로 발표했습니다"], pause=0.45, emo="정리",
       memo="끝맺음 1 (스킬 §4-8)")
p6 = L("시청해 주셔서 감사합니다.", caps=["시청해 주셔서 감사합니다"], pause=0.6, emo="밝게", memo="끝맺음 2")

import avi_style as _S  # noqa: E402
_f = _S.font("extrabold", 88)
EX, EY1, EY2 = 300, 430, 552
_w_l2a = _f.getlength("가루에는 무엇이 ")
_w_hl = _f.getlength("남을까")
OBJ = "assets/pellet_illus.png"     # 편 폴더 기준 상대 경로 (자산 = 리포 밖 · prep_assets.py)
END_CARD = [
    text("end_l1", EX, EY1, "판을 올린 뒤,", p5 + "+0.2", size=88, weight="extrabold", align="left"),
    rect("end_band", EX + _w_l2a + _w_hl / 2, EY2 + 30, _w_hl + 14, 46, p5 + "+0.4", fill="lavfill", stroke=None),
    text("end_l2a", EX, EY2, "가루에는 무엇이", p5 + "+0.4", size=88, weight="extrabold", align="left"),
    text("end_l2b", EX + _w_l2a, EY2, "남을까", p5 + "+0.4", size=88, weight="extrabold", color="indigo", align="left"),
    text("end_sub", EX, 650, EP["series"] + " · 4편", p5 + "+0.6", size=30, color="grey", weight="semibold", align="left"),
    image("end_obj", OBJ, 1440, 500, p5 + "+0.5", dur=0.5),     # prep_assets.py 가 줄여 둔다
    text("end_obj_t", 1440, 712, "일러스트 (AI 생성)", p5 + "+0.7", size=20, color="grey", weight="semibold"),
]
SHOT("s16a", p1, [
    head("s16_head", "앞에서 표시한 알갱이 (개념 그림)", p1 + "+0.1"),
    *[am(f"s16_am{i}", x, y + 40, r, p1 + f"+{0.2 + 0.05 * i:.2f}") for i, (x, y, r) in enumerate(_bed_am)],
    circle("s16_ring", 960, 520, 46, p1 + "~표시해", fill=None, stroke="grey", sw=2.5, dash=[8, 6]),
    circle("s16_p", 960, 520, 36, p1 + "~표시해", fill="indigo", stroke=None,
           moves=[dict(at=p2 + "~옮겨진", dur=0.6, x=1000, y=590)], out=p2 + "~납작해진"),
    area("s16_flat", ellipse_pts(1000, 590, 62, 24), p2 + "~납작해진", fill="indigo"),
    circle("s16_c", 1000, 590, 6, p2 + "~납작해진", fill="white", stroke=None),
    line("s16_ar", [(972, 540), (992, 568)], p2 + "~옮겨진", sw=3, arrow="end", dur=0.3),
    chip("s16_dens", 1440, 470, "밀도 숫자 하나 ≠ 두 몫", p3 + "~밀도", size=28, color="indigo", stroke="indigo"),
    text("s16_step", 1440, 560, "모양을 들고 가는 계산 → 한 단계씩", p4 + "~한", size=24, color="grey"),
], pre=0.4)
SHOT("s16b", p5, END_CARD, pre=0.3)

# ------------------------------------------------------------------ 장면 번호 표지 (Codex 판에서 살림 · 1저자 12-08 "잘했다")
# 데이터 클립 샷 (끝 그림을 까는 샷) 에서 먼저 생기면 구운 표지 칩 위에 얹힌다 → 그 장의 클립 아닌 첫 샷에서 만든다 (S4 r1 · s12a)
_CLIP_SHOTS = {c["shot"] for c in EP["overlay_clips"]} - {"s08a"}     # s08a = 원판 클립 (끝 그림을 줄여 깔아 번호와 안 겹침)
# (S4 r5b · 재리뷰 r5 P3-2 · 화면만) s13a 는 앞 장의 다리 문장 s12_l09 부터 시작해 장 번호 '13 / 16' 이 s12 마지막 문장 첫머리에
# 떴다 (장 시각보다 약 5 s 앞) → 그 번호 하나만 s13 첫 문장 (s13_l01) 첫머리에 (상자 · 칩 · 머리 글 · 다른 장 번호 = 그대로)
_NAV_AT = {"s13": m1 + "+0.0"}
for k, sc in enumerate(EP["scenes"], 1):
    nid = f"nav_{sc['id']}"
    first = next((i for i, sh in enumerate(sc["shots"]) if sh["id"] not in _CLIP_SHOTS), 0)
    for si, sh in enumerate(sc["shots"]):
        if sh["id"] == "s16b" or si < first:
            continue            # 끝 화면 · 첫머리 클립 샷에는 번호를 두지 않는다
        if si == first:
            sh["elements"].append(text(nid, 1720, 120, f"{k:02d} / {N_SCENES}", _NAV_AT.get(sc["id"], "shot+0.35"), size=22,
                                       color="grey", weight="semibold", align="right"))
        else:
            sh["elements"].append(keep(nid))

# ------------------------------------------------------------------ captions: no sentence-final period
for sc in EP["scenes"]:
    for ln in sc["lines"]:
        if not ln.get("captions"):
            t = ln["text"].rstrip()
            if t.endswith("."):
                t = t[:-1]
            if len(t) > EP["caption_max_chars"]:
                raise SystemExit(f"{ln['id']}: caption over {EP['caption_max_chars']} chars without explicit caps: {t}")
            ln["captions"] = [t]

# ------------------------------------------------------------------ checks (스킬 §4 · §3-2 · §5) + write
problems = []
notes = []
# 우리만 아는 이름 · 내부 표지 (1저자 12-08 "우리만 이해되는 용어 남발 금지" · 스킬 §3-2) — 글 · 말 · 화면 글 전부
INTERNAL = re.compile(r"Wave|K02|K10|S/F|\bU[478]\b|κ|\bJ1\b|\bG1\b|\bP1\b|시드|seed|1저자|ibb|kgy|gabia|hit2|Codex|agy|Claude|"
                      r"SELF|RCA|W1E|W1D|Stage|본런|슬림|C2|F②|F00|F05|\bA-2|조수|DECISIONS|voice-auto")


# '같은 끝 꼴 세 연속' 예외 — 이 한 자리만 (줄 id 세 개가 정확히 이 순서일 때만 · 규칙 자체는 그대로)
# 1저자 12-15 (가): s16_l01 "꺼내 볼게요 → 꺼내 보겠습니다" · 장 경계 (s15 끝 → s16 첫 줄 · 1.5 s 쉼) 를 걸친 세 연속은 규칙 예외로 받는다
ENDING_RUN_OK = {("s15_l06", "s15_l07", "s16_l01")}
# '처음 · 최초 · 가장 먼저' 낱말 검사 (앞섬 · 최상급 주장 금지) 의 예외 — 이 한 자리만 (줄 id · 낱말이 정확히 이 짝일 때만 · 규칙 자체는
# 그대로).  S4 r6 · 1저자 12-16 Q1 = s12_l09 "그리고 3차원은, 처음에 가까이 있던 알갱이끼리 …" (정한 문안 그대로) 의 '처음에' =
# 계산을 시작할 때 (시간 부사 · 앞섬 주장 아님)
BANNED_WORD_OK = {("s12_l09", "처음")}


def _ending(s):
    s = s.rstrip(". ")
    if s.endswith("?"):
        return "물음"
    for e, k in (("거든요", "거든요"), ("니다", "니다"), ("죠", "죠"), ("요", "요"), ("다", "다")):
        if s.endswith(e):
            return k
    return "기타"


def _all_texts():
    for sc in EP["scenes"]:
        for ln in sc["lines"]:
            yield ln["id"], ln["text"]
            yield ln["id"], ln["say"]
            for c in ln["captions"] or []:
                yield ln["id"], c
        for sh in sc["shots"]:
            for e in sh["elements"]:
                if e.get("text"):
                    yield e["id"], e["text"]


prev = []
for sc in EP["scenes"]:
    for ln in sc["lines"]:
        s = syllables(ln["say"])
        if s > 52:
            problems.append(f"long line {ln['id']} {s} syl")
        elif s > 40 and "," not in ln["say"]:
            problems.append(f"line {ln['id']} {s} syl > 40 without a pause (comma)")
        for ch in "()/[]%·→↔=「」":
            if ch in ln["say"]:
                problems.append(f"symbol {ch!r} in say {ln['id']}")
        if re.search(r"[0-9A-Za-zµ]", ln["say"]):
            problems.append(f"digit or Latin left in say {ln['id']}: {ln['say']}")
        for c in ln["captions"] or []:
            if len(c) > EP["caption_max_chars"]:
                problems.append(f"caption >{EP['caption_max_chars']} chars {ln['id']}: {c}")
            if c.rstrip().endswith("."):
                problems.append(f"caption with final period {ln['id']}: {c}")
        if any(w in ln["text"] and (ln["id"], w) not in BANNED_WORD_OK for w in ("처음", "최초", "가장 먼저")):
            problems.append(f"banned word in {ln['id']}")
        end = _ending(ln["text"])
        prev.append((ln["id"], end))
        if (len(prev) >= 3 and prev[-1][1] == prev[-2][1] == prev[-3][1] and end != "기타"
                and tuple(p[0] for p in prev[-3:]) not in ENDING_RUN_OK):
            problems.append(f"same ending '{end}' three in a row ending at {ln['id']}")
for eid, t in _all_texts():
    m = INTERNAL.search(t)
    if m:
        problems.append(f"internal word {m.group(0)!r} in {eid}: {t}")
# 출처 줄의 날짜는 괄호에 넣지 않는다 — 공개판 검사 (webapp/video_library.py source_refs_check) 가 '(2026' 을 문헌 인용의
# 연도로 읽어 참고 문헌에 없다고 거부한다 → '저희 계산 · … · 2026-12-05 · …' 꼴 (S4 r2 · Q-C)
for sc in EP["scenes"]:
    for sh in sc["shots"]:
        for e in sh["elements"]:
            if e.get("type") == "source" and re.search(r"\(\s*(?:19|20)\d{2}-\d", e.get("text") or ""):
                problems.append(f"date in parentheses in source line {e['id']} (reads as a citation year): {e['text']}")
last = EP["scenes"][-1]["lines"]
if last[-1]["text"].rstrip().endswith("?") or not last[-2]["text"].startswith("지금까지 「" + TITLE + "」"):
    problems.append("ending must be the two closing sentences (스킬 §4-8)")
if len(EP["scenes"]) != N_SCENES:
    problems.append(f"scene count {len(EP['scenes'])} != {N_SCENES}")
for sc in EP["scenes"]:
    for ln in sc["lines"]:
        if syllables(ln["say"]) > 40:
            notes.append(f"{ln['id']} {syllables(ln['say'])} syl (쉼표 있음)")
if problems:
    print("PROBLEMS:\n  " + "\n  ".join(problems))
out = os.path.join(HERE, "scenes.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(EP, f, ensure_ascii=False, indent=1)
n_lines = sum(len(sc["lines"]) for sc in EP["scenes"])
n_syl = sum(syllables(ln["say"]) for sc in EP["scenes"] for ln in sc["lines"])
print(f"wrote {out}: scenes={len(EP['scenes'])} lines={n_lines} syllables={n_syl} clips={len(EP['overlay_clips'])}")
if notes:
    print("notes (40 음절 넘는 문장 · 쉼표로 숨 자리):\n  " + "\n  ".join(notes))
sys.exit(1 if problems else 0)
